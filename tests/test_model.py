import torch
from transformers.models.qwen3_5.configuration_qwen3_5 import Qwen3_5TextConfig
from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5TextModel

import model as M


def test_tiny_trunk_matches_transformers():
    """A tiny random Qwen3.5 (3 Gated DeltaNet layers + 1 attention layer) gives the same hidden states as transformers.

    100 tokens cross the 64-token chunks of the reference DeltaNet, and 2 key heads serve 4 value heads."""
    torch.manual_seed(0)
    c = M.Config(
        layer_types=["linear_attention"] * 3 + ["full_attention"],
        hidden_size=64,
        intermediate_size=128,
        num_attention_heads=4,
        num_key_value_heads=2,
        head_dim=32,
        rotary_dim=8,
        linear_num_key_heads=2,
        linear_num_value_heads=4,
        linear_key_head_dim=16,
        linear_value_head_dim=16,
    )
    hf = Qwen3_5TextModel(
        Qwen3_5TextConfig(
            vocab_size=1000,
            layer_types=c.layer_types,
            num_hidden_layers=4,
            hidden_size=c.hidden_size,
            intermediate_size=c.intermediate_size,
            num_attention_heads=c.num_attention_heads,
            num_key_value_heads=c.num_key_value_heads,
            head_dim=c.head_dim,
            linear_num_key_heads=c.linear_num_key_heads,
            linear_num_value_heads=c.linear_num_value_heads,
            linear_key_head_dim=c.linear_key_head_dim,
            linear_value_head_dim=c.linear_value_head_dim,
            rope_parameters={
                "rope_type": "default",
                "rope_theta": c.rope_theta,
                "partial_rotary_factor": 0.25,
                "mrope_section": [1, 1, 2],
                "mrope_interleaved": True,
            },
        )
    ).eval()
    # norms start at identity in transformers: randomize them so a wrong (1 + weight) convention shows up
    for name, p in hf.named_parameters():
        if "norm" in name:
            p.data.normal_(0, 0.5)
    ids = torch.randint(0, 1000, (100,)).tolist()

    with torch.inference_mode():
        expected = hf(input_ids=torch.tensor([ids])).last_hidden_state[0]
        got = M.trunk(ids, {k: v.float() for k, v in hf.state_dict().items()}, c)

    err = (got - expected).abs().max().item()
    assert err < 1e-4, f"max abs difference {err} against transformers"
