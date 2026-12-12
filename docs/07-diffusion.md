# Decision models vs diffusion transformers

Both avoid autoregressive decode, so both are compute-bound and can share the same core: the systolic array, vector unit and MX number formats. They differ in which special units sit around that core

| | Decision model (Clef) | Diffusion transformer (MiniMax H3) |
| --- | --- | --- |
| Passes per request | One forward pass | One pass per denoising step: 6 for the distilled H3-Image, more for video |
| Attention | Hybrid and causal: 48 Gated DeltaNet layers, 16 full-attention | Full bidirectional softmax attention in all 50 layers |
| Special unit needed | A chunked scan for the recurrent state of DeltaNet | A tiled attention engine (online softmax) with large on-chip buffers |
| Sequence length | Hundreds to thousands of text tokens | Very long for video latents; attention cost grows with the square of it |
| Other stages | A small joint schema head | Out of scope: the text encoder and VAEs run on separate units. Timestep modulation (adaLN) is precomputed per step |
| Size | 27B backbone | 33B DiT, of which about 19B touch every token |
| Latency target | Milliseconds | Seconds to minutes |

The DiT of H3 is a uniform stack of standard blocks, so it maps more directly onto today's GPUs, which are built around matrix multiplies and softmax attention. The DeltaNet layers of Clef need a scan that GPUs run less naturally. The catch for DiTs is long video sequences, where quadratic attention can outweigh the matrix multiplies

## The latent stage in numbers

The denoising loop is the cleanest compute-bound workload: 50 identical blocks, run once per step, with no scan and no causal mask. The figures below are my estimates from the published H3-Image shapes (hidden 5376, attention inner dim 7168, SwiGLU FFN 14336, 50 layers)

- **Per-token weights: about 19.3B.** Each block holds about 385M parameters in its attention projections and FFN. The remaining roughly 13B are adaLN modulation weights, which depend only on the timestep. Precompute them per step on the host and they never touch the accelerator
- **Linear layers: about 39 GFLOP per token per step.** Attention adds about 1.4 MFLOP per token for every token in the sequence, so it matches the linear layers at roughly 27,000 tokens
- **Images: matmul-dominated.** At 32×32 pixels per token, a 1024×1024 image is about 1,024 tokens: roughly 41 TFLOP per step, with attention about 4%. A 4096×4096 image is about 16,384 tokens: roughly 1 PFLOP per step, with attention about 38%
- **Video: attention-dominated.** Past about 27,000 tokens, attention outweighs everything else
- **One pass per step.** H3 is CFG-distilled, so there is no second unconditional pass. H3-Image runs 6 steps

What this means for the hardware:

- **Bandwidth is not the bottleneck.** Each step reuses every weight across thousands of tokens. At 8 bits, the 19 GB of weights is a capacity requirement, not a bandwidth one
- **On-chip SRAM sizes the attention tiles.** Tiled attention reloads each key/value tile once per query tile, so larger query tiles on-chip mean fewer DRAM trips. Bidirectional attention needs no mask, which makes the engine simpler than a causal one
- **The sequencer gets a step loop.** Between steps, the update to the latents is a cheap elementwise operation, plus loading the precomputed modulation values of that step

For nanoDecide, a tiny DiT is a natural second target: keep the shared core, then add a repeat-N-steps loop to the sequencer and a tiled attention engine. The text encoder and VAE stay off the accelerator

Sources: [MiniMax-H3-Image model card](https://huggingface.co/MiniMaxAI/MiniMax-H3-Image); [minimax-h3-mlx port, architecture notes](https://github.com/PipeNetwork/minimax-h3-mlx); [Clef on Tenstorrent, backbone layer counts](https://huggingface.co/tt-hous/clef)
