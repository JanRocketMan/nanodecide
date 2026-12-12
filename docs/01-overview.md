# Overview

nanoDecide is the smallest complete accelerator for a decision model, from a PyTorch file to a circuit board you designed. In the spirit of nanoGPT, every layer is small enough to read in one sitting. The end goal is Perplexity's 4B Decider Flash v1.3, first on the biggest FPGA you can get and then on a chip you had made. A ~0.8B model, the same scale as nanochat's 561M model, is the stepping stone

## The spirit

- **Readable.** One idea per file. No framework you cannot open
- **Prefill only.** No KV-cache loop and no sampling, so each prompt length compiles to one static schedule
- **Open all the way down.** Verilog to bitstream with open tools: openXC7 (Yosys and nextpnr-xilinx) for the Artix-7 and Kintex-7. The exhibit modules and the chip are open down to the transistors
- **Measure it.** Every claim ends in a cycle count or a plot

## The one lesson

Prefill reads each weight once and reuses it for every token in the prompt, so cheap, slow memory is enough once prompts are long. Decode reads every weight again for each new token, so it waits on memory

With 8-bit weights (MXINT8 or MXFP8), each weight byte feeds about 2 operations per prompt token. Divide the board's compute by its memory bandwidth to get the ridge point. Past the ridge, add multipliers, not bandwidth

Example board (illustrative assumption, replace it with your Day 6 measurements): about 25 GOPS at 8 bits with 0.2 GB/s HyperRAM gives a ridge of about 125 operations per byte

| Prompt tokens | Ops per weight byte | Bottleneck |
| --- | --- | --- |
| 1 (decode) | 2 | Memory |
| 32 | 64 | Memory |
| 64 | 128 | Compute |
| 512 | 1,024 | Compute |
