"""decider-0.8b in one file: a Qwen3.5 trunk that reads the prompt once, and a linear readout at each answer slot.

Prefill only: no KV cache and no sampling. Every weight is read once per prompt.

    uv run hf download Mapika/decider-0.8b --local-dir weights/decider-0.8b
    uv run python model.py weights/decider-0.8b

Prompt format and readout follow https://huggingface.co/Mapika/decider-0.8b (decider/prompt.py, decider/model.py).
"""

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import torch
import torch.nn.functional as F
from safetensors.torch import load_file
from tokenizers import Tokenizer

LETTERS = "ABCDEFGHIJ"


@dataclass
class Config:
    layer_types: list[str]  # "linear_attention" (Gated DeltaNet) or "full_attention"
    hidden_size: int = 1024
    intermediate_size: int = 3584
    num_attention_heads: int = 8
    num_key_value_heads: int = 2
    head_dim: int = 256
    rotary_dim: int = 64  # RoPE turns only the first quarter of each head
    rope_theta: float = 1e7
    linear_num_key_heads: int = 16
    linear_num_value_heads: int = 16
    linear_key_head_dim: int = 128
    linear_value_head_dim: int = 128
    linear_conv_kernel_dim: int = 4
    rms_norm_eps: float = 1e-6

    @classmethod
    def from_json(cls, path: Path) -> "Config":
        c = json.loads(path.read_text())
        c = c.get("text_config", c)
        rotary_dim = int(c["head_dim"] * c["rope_parameters"]["partial_rotary_factor"])
        fields = cls.__dataclass_fields__.keys() - {"rotary_dim", "rope_theta"}
        return cls(**{k: c[k] for k in fields}, rotary_dim=rotary_dim, rope_theta=c["rope_parameters"]["rope_theta"])


# ---- building blocks. x is [T, hidden] for one prompt; all math in float32


def rms_norm(x: torch.Tensor, weight: torch.Tensor, eps: float) -> torch.Tensor:
    """Qwen3.5 stores the norm scale as (weight + 1), so a zero weight means identity."""
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps) * (1 + weight)


def rope(x: torch.Tensor, theta: float, rotary_dim: int) -> torch.Tensor:
    """Rotary position embedding on the first rotary_dim channels of each head. x is [heads, T, head_dim]."""
    T = x.shape[1]
    inv_freq = 1.0 / theta ** (torch.arange(0, rotary_dim, 2, dtype=torch.float32) / rotary_dim)
    angles = torch.arange(T, dtype=torch.float32)[:, None] * inv_freq  # [T, rotary_dim/2]
    cos, sin = angles.cos().repeat(1, 2), angles.sin().repeat(1, 2)
    rot, keep = x[..., :rotary_dim], x[..., rotary_dim:]
    half = rotary_dim // 2
    rotated = torch.cat([-rot[..., half:], rot[..., :half]], -1)
    return torch.cat([rot * cos + rotated * sin, keep], -1)


def attention(x: torch.Tensor, w: dict, c: Config) -> torch.Tensor:
    """Causal softmax attention with grouped KV heads, per-head q/k norms and a sigmoid output gate."""
    T, hd = x.shape[0], c.head_dim
    q, gate = (x @ w["q_proj.weight"].T).view(T, -1, 2 * hd).chunk(2, -1)  # each query head carries its own gate
    k = (x @ w["k_proj.weight"].T).view(T, -1, hd)
    v = (x @ w["v_proj.weight"].T).view(T, -1, hd)
    q = rope(rms_norm(q, w["q_norm.weight"], c.rms_norm_eps).transpose(0, 1), c.rope_theta, c.rotary_dim)
    k = rope(rms_norm(k, w["k_norm.weight"], c.rms_norm_eps).transpose(0, 1), c.rope_theta, c.rotary_dim)
    group = c.num_attention_heads // c.num_key_value_heads
    k, v = k.repeat_interleave(group, 0), v.transpose(0, 1).repeat_interleave(group, 0)
    out = F.scaled_dot_product_attention(q, k, v, is_causal=True)  # [heads, T, hd]
    out = out.transpose(0, 1).reshape(T, -1) * torch.sigmoid(gate.reshape(T, -1))
    return out @ w["o_proj.weight"].T


def gated_delta_net(x: torch.Tensor, w: dict, c: Config) -> torch.Tensor:
    """Gated DeltaNet: linear attention with a fixed-size state per head, updated one token at a time.

    For each head the state S is a [key_dim, value_dim] matrix. At token t:
        S = exp(g_t) * S                          forget a little (g_t <= 0)
        S = S + beta_t * k_t (v_t - S^T k_t)^T    delta rule: write only what S does not already predict
        o_t = S^T q_t
    This is the plain recurrent form. Hardware and fast kernels use the chunked form, which gives the same result.
    """
    T = x.shape[0]
    nk, nv, dk, dv = c.linear_num_key_heads, c.linear_num_value_heads, c.linear_key_head_dim, c.linear_value_head_dim
    qkv = x @ w["in_proj_qkv.weight"].T  # [T, 2*nk*dk + nv*dv]
    # depthwise causal convolution over the last 4 tokens, per channel
    kernel = w["conv1d.weight"]  # [channels, 1, 4]
    qkv = F.silu(F.conv1d(qkv.T[None], kernel, padding=kernel.shape[-1] - 1, groups=qkv.shape[1])[0, :, :T].T)
    q, k, v = qkv.split([nk * dk, nk * dk, nv * dv], -1)
    # eps inside the root, as in the reference
    l2norm = lambda x: x * torch.rsqrt(x.pow(2).sum(-1, keepdim=True) + 1e-6)
    q = l2norm(q.view(T, nk, dk)).repeat_interleave(nv // nk, 1) * dk**-0.5
    k = l2norm(k.view(T, nk, dk)).repeat_interleave(nv // nk, 1)
    v = v.view(T, nv, dv)
    beta = torch.sigmoid(x @ w["in_proj_b.weight"].T)  # [T, nv] write strength
    g = -w["A_log"].exp() * F.softplus(x @ w["in_proj_a.weight"].T + w["dt_bias"])  # [T, nv] log decay

    S = torch.zeros(nv, dk, dv)
    out = torch.empty(T, nv, dv)
    for t in range(T):
        S = S * g[t].exp()[:, None, None]
        delta = (v[t] - torch.einsum("hkv,hk->hv", S, k[t])) * beta[t][:, None]
        S = S + k[t][:, :, None] * delta[:, None, :]
        out[t] = torch.einsum("hkv,hk->hv", S, q[t])

    # per-head RMS norm (plain weight, no +1), then a SiLU gate from the input
    z = x @ w["in_proj_z.weight"].T
    out = out * torch.rsqrt(out.pow(2).mean(-1, keepdim=True) + c.rms_norm_eps) * w["norm.weight"]
    out = out.reshape(T, -1) * F.silu(z)
    return out @ w["out_proj.weight"].T


def mlp(x: torch.Tensor, w: dict) -> torch.Tensor:
    return (F.silu(x @ w["gate_proj.weight"].T) * (x @ w["up_proj.weight"].T)) @ w["down_proj.weight"].T


def trunk(ids: list[int], w: dict, c: Config) -> torch.Tensor:
    """Token ids -> final hidden state of every token, [T, hidden]."""
    x = w["embed_tokens.weight"][torch.tensor(ids)]
    for i, kind in enumerate(c.layer_types):
        lw = {k.removeprefix(f"layers.{i}."): v for k, v in w.items() if k.startswith(f"layers.{i}.")}
        h = rms_norm(x, lw["input_layernorm.weight"], c.rms_norm_eps)
        if kind == "linear_attention":
            x = x + gated_delta_net(h, {k.removeprefix("linear_attn."): v for k, v in lw.items()}, c)
        else:
            x = x + attention(h, {k.removeprefix("self_attn."): v for k, v in lw.items()}, c)
        x = x + mlp(
            rms_norm(x, lw["post_attention_layernorm.weight"], c.rms_norm_eps),
            {k.removeprefix("mlp."): v for k, v in lw.items()},
        )
    return rms_norm(x, w["norm.weight"], c.rms_norm_eps)


# ---- the decider: prompt, readout and answers


def load(folder: Path) -> tuple[dict, Config, Tokenizer, float]:
    """Weights in float32, config, tokenizer, and the fitted softmax temperature."""
    w = {k.removeprefix("model.language_model."): v.float() for k, v in load_file(folder / "model.safetensors").items()}
    temperature = json.loads((folder / "decider_config.json").read_text())["temperature"]
    return w, Config.from_json(folder / "config.json"), Tokenizer.from_file(str(folder / "tokenizer.json")), temperature


def options_of(question: dict) -> list[str]:
    """The option lines the model reads. Score questions (isolated levels in the reference) are not supported here."""
    if question["type"] == "noul":
        return ["no", "yes"]
    criteria = question["criteria"]
    if len(criteria) > len(LETTERS):
        raise ValueError(f"at most {len(LETTERS)} options")
    return [name if not desc else f"{name}: {desc}" for name, desc in criteria.items()]


def prompt(tok: Tokenizer, state: str, question: dict) -> list[int]:
    """State first, then the question and its lettered options. The answer slot is the last token, " (".

    The parts are tokenized separately, as in the reference, because the token ids at the joins depend on it."""
    enc = lambda s: tok.encode(s, add_special_tokens=False).ids
    lines = "".join(f"\n({LETTERS[j]}) {o}" for j, o in enumerate(options_of(question)))
    return enc("Context:\n" + state) + enc(f"\n\nQuestion: {question['instructions']}\nOptions:{lines}\nAnswer: (")


@torch.inference_mode()
def decide(folder: Path, state: str, questions: dict) -> dict:
    """One forward pass per question. The readout is the tied embedding rows of the letters A, B, ..."""
    w, c, tok, temperature = load(folder)
    letters = [tok.encode(L, add_special_tokens=False).ids[0] for L in LETTERS]
    answers = {}
    for qid, q in questions.items():
        n = len(options_of(q))
        h = trunk(prompt(tok, state, q), w, c)[-1]
        p = torch.softmax(w["embed_tokens.weight"][letters[:n]] @ h / temperature, -1).tolist()
        names = ["false", "true"] if q["type"] == "noul" else list(q["criteria"])
        answers[qid] = {name: round(x, 4) for name, x in zip(names, p)}
    return answers


if __name__ == "__main__":
    state = "I was charged twice for order A-104. Please refund the duplicate."
    questions = {
        "team": {
            "type": "choice",
            "instructions": "Which team should handle this?",
            "criteria": {"billing": "Charges, invoices, refunds", "technical": "Bugs, outages", "other": None},
        },
        "refund_requested": {"type": "noul", "instructions": "Does the customer ask for a refund?"},
    }
    print(json.dumps(decide(Path(sys.argv[1]), state, questions), indent=2))
