# Architecture

## Number formats

Weights and activations use the OCP microscaling (MX) formats, where each block of 32 values shares one 8-bit power-of-two scale. The FPGA's hard multipliers are integer-only, so the format is built up in two steps

1. **MXINT8 first.** Int8 elements map directly onto the DSP blocks, and the shared scale costs one 8-bit exponent add per block. This gets the array running on Day 2
2. **MXFP8 (E4M3) second, in month 1.** A drop-in processing element built from logic: a 4×4-bit mantissa multiply, an exponent add, then an alignment shift into a roughly 40-bit fixed-point accumulator per block
3. **Compare the two.** Decision accuracy and calibration from `sim.py`, against logic usage and clock speed from synthesis. Expect the alignment shifters, not the multipliers, to dominate the area of MXFP8

## The stack

Eight parts, each checked against the one above it. Only `model.py` exists so far

| Part | What it holds |
| --- | --- |
| `model.py` | Runs decider-0.8b in plain PyTorch: the Qwen3.5 trunk and the linear readout. A tiny random config of the same architecture checks it against transformers. Next: MXINT8 and MXFP8 weights |
| `compile.py` | A six-instruction ISA (load weights, stream tokens, matmul, vector op, and so on). Emits one straight-line schedule per prompt length |
| `sim.py` | Cycle-level simulator and roofline plot. The golden reference for the hardware |
| `rtl/` | Weight-stationary systolic array, vector unit (requantize, RMSNorm, softmax, activation), Gated DeltaNet scan unit, scratchpad, sequencer, weight-streaming DMA. Tested with cocotb |
| `fpga/` | Open-toolchain builds: openXC7 for the Kintex-7 (built from source) and the ACX750. A host sends prompts over Ethernet |
| `pcb/` | KiCad carrier board for the Kintex-7 core module: power, gigabit Ethernet, JTAG, and a socket for your Tiny Tapeout chip |
| `modules/` | KiCad boards for the three discrete-transistor exhibit modules, generated from the same RTL through Yosys and a cell-to-transistor script |
| `asic/` | The processing-element array as a Tiny Tapeout tile |

## The demo: three layers

The demo shows the computation as a hierarchy you can see. A host drives the model, the FPGA computes it, and discrete-transistor modules show single units zoomed in. Each layer maps to a part of a GPU

| Layer | Hardware | What it does | GPU equivalent |
| --- | --- | --- | --- |
| Host | Raspberry Pi 5 or a laptop | Tokenizes the prompt, sends the `compile.py` schedule and reads back the decision. Runs the schema head at first | CPU, driver and kernel launch |
| Accelerator | Kintex-7 FPGA with DDR3 | Runs the full model: systolic array, vector unit, scan unit, scratchpad, sequencer and weight DMA | One SM plus the memory system, with a static sequencer in place of the warp schedulers |
| Exhibit modules | Discrete-transistor PCBs | Each one computes a small piece of real work for one unit, slowly and visibly | Tensor core, SFU and CUDA core |

The modules add no speed. They run at a few kHz, so the FPGA sends each one a small piece of real work, such as one 2×2 weight tile of a layer, and checks the result against its own. LEDs on every register show the data move

| Module | What it computes | Size (my estimate) | GPU equivalent |
| --- | --- | --- | --- |
| Tensor core | A 2×2 weight-stationary array of 4-bit processing elements, one per board. Weights stay, activations move right, partial sums move down | 4 boards, about 1,100 transistors each | Tensor core |
| Exp | 2^f for the fraction f of the input, from a 16-entry diode-matrix table. The FPGA scales the input by log2(e) and applies the integer part as a shift | 1 board, about 300 parts | SFU, which also uses a table plus interpolation |
| FMA | An MXFP8 (E4M3) multiply-add: mantissa multiply, exponent add, alignment shift, fixed-point accumulate | 2-3 boards, about 2,000-3,000 transistors | CUDA core (FP32 FMA) |

The FMA module also makes the MXFP8 area claim visible: the alignment shifter should take more transistors than the multiplier

Each module starts as RTL in `rtl/`. Yosys maps it to a small cell library (NAND, NOR, flip-flop, mux), and a script expands each cell into its transistors and writes the KiCad netlist. The same RTL also goes to the FPGA and to the Tiny Tapeout tile, so one design exists as LUTs, as transistors you can touch, and as silicon
