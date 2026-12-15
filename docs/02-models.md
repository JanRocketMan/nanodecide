# Models

## Stepping stone: a 0.8B decision model

nanoDecide runs [decider-0.8b](https://huggingface.co/Mapika/decider-0.8b): Qwen3.5-0.8B-Base, fine-tuned for typed decisions on 1.47M examples, with a fitted temperature. `model.py` runs it in plain PyTorch. Smaller models are only for debugging

The head is a linear readout, the same shape as the head of Decider Flash. The prompt ends in an answer slot, `Answer: (`, and the probabilities are a softmax over the embedding rows of the option letters A, B, C, ... at that slot. It is one small matrix-vector product, so it runs on-chip from the start

We do not use mini-clef. Its head is a 16M-parameter joint schema head with attention layers, the head shape of Clef but not of Decider Flash, and mini-clef is a 16-minute teaching run on 800 examples

The weight counts come from the checkpoint. The other figures are my estimates

- **About 0.5B weights do matmul work.** The checkpoint holds 0.75B weights, but 0.25B of them are the token embedding, which is only a lookup. The readout uses only the rows of the option letters
- **About 1 GFLOP per token**, so roughly 0.5 TFLOP for a 512-token prompt
- **About 0.5 GB of matmul weights at 8 bits**, half that at 4 bits. This is too big for on-chip RAM, so weights live in on-board DDR3 or stream in from the host
- **The dataflow:** hold the activations of the whole prompt on-chip and stream each weight past them exactly once per forward pass. This is the prefill thesis made physical
- **Units needed:** the matmul array, the vector unit, a chunked-scan unit for the 18 Gated DeltaNet layers, and softmax attention for the 6 full-attention layers. The readout uses the matmul array

| Board | Role | Where weights live | Rough time per 512-token prompt |
| --- | --- | --- | --- |
| PuZhi PZ-K7325T (Kintex-7 325T) | Main board | On-board DDR3 | About 1-3 s |
| Xiaomeige ACX750 (Artix-7 35T), 1 GB DDR3 | Week-one learning board | On-board DDR3 | About 20 s |

The times assume every DSP is busy every cycle, so real runs will be slower. The workflow follows nanochat: tiny configurations of the same architecture for bit-exact debugging in seconds, and the full 0.8B model as the flagship run on the same hardware and compiler

## End goal: Decider Flash v1.3 (4B)

The target is [pplx-decider-flash-v1.3](https://systemonemodels.org/models/pplx-decider/), released by Perplexity on 12 November 2026 under Apache 2.0. It is built on Qwen3.5-4B (4.5B parameters per Hugging Face, including the vision encoder) and distilled from the 27B Decider v1.3. Two things make it hardware-friendly:

- **The head is a single linear readout.** It reads the hidden state at one marker token and maps it to the requested probabilities, so it is one small matrix-vector product, easy to put on-chip
- **4-bit works.** A community MLX 4-bit conversion already exists, with accuracy checks against the original

Scope it to text-only decisions first. Leave out the vision encoder and the new Locate span-extraction mode until later

### Can it run on an FPGA? Yes

My estimates, not measurements: roughly 3.5B weights do matmul work, so about 7 GFLOP per token, or about 3.6 TFLOP for a 512-token prompt. Weights are about 2-2.3 GB at 4 bits and 4-4.5 GB at 8 bits, so the board needs at least 4 GB of DRAM to be comfortable

| FPGA | DSP slices (approx.) | Toolchain | Rough time per 512-token prompt |
| --- | --- | --- | --- |
| Kintex-7 325T | 840 | openXC7, built from source, free | About 5-9 s |
| Kintex-7 420T | 1,680 | openXC7, built from source, free | About 2.5-4.5 s |
| Kintex-7 480T | 1,920 | openXC7, built from source, free | About 2-4 s |
| Virtex UltraScale+ VU9P | 6,840 | Vivado, paid tier | About 0.3 s |
| Virtex UltraScale+ VU13P | 12,288 | Vivado, paid tier | About 0.15 s |

The times assume every DSP is busy every cycle. The Virtex UltraScale+ parts often turn up cheaply second-hand in China as retired crypto-mining or accelerator boards. They need the paid Vivado tier (about $1,200-1,800 a year), there is no mature open flow for them yet, and Vivado runs only on x86 Linux and Windows. The largest Kintex-7 boards are the biggest you can drive with a fully open toolchain. The openXC7 source build supports the Kintex-7 325T, 420T and 480T. Its binary package (release 2026-11-27) supports only the 325T

### Your own chip

The prefill thesis is what makes a home-made chip viable. Required weight bandwidth is compute divided by about twice the prompt length, so a slow chip needs very little: a 50 GOPS chip running 512-token prompts needs only about 50 MB/s of 8-bit weights. The chip does not need its own DRAM controller

- **Architecture:** your chip is a compute tile (systolic array, vector unit, scan unit, on-chip SRAM) on your carrier board. An FPGA beside it holds the DDR, streams weights over a simple parallel bus, and runs the gigabit Ethernet host link. This is how Google's first TPU worked: a host-attached accelerator
- **Process:** GF180MCU through wafer.space, about $3,000-8,000 for 1,000 dies, with the fully open OpenROAD flow. At 180 nm, expect roughly a 16×16 to 32×32 MXINT8 array at around 100 MHz (my rough estimate). That is about 50-200 GOPS, or roughly 20-70 s per 512-token prompt for the 4B model. Slow, but a real decision from your own silicon
- **Practice first:** a Tiny Tapeout tile to learn the flow, then the GF180 run
- **Beyond a side project:** advanced nodes through TSMC shuttle brokers cost far more and need commercial EDA tools, so they are out of scope
