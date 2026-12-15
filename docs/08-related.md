# Related projects

Existing community work mostly stops at matrix multiplies or small MLPs. The angle of nanoDecide is a complete transformer decision model, end to end

## Tiny TPUs and systolic arrays

- [tiny-tpu](https://github.com/tiny-tpu-v2/tiny-tpu): a minimal TPU modeled on Google's TPU v1 and v2, with an MNIST demo and an ASIC-ready variant using OpenLane
- [tinytinyTPU](https://github.com/Alanma23/tinytinyTPU-co): a 2×2 systolic array in SystemVerilog, deployed on FPGA, with cocotb tests and an open-toolchain build
- [tiny-tpu (deaneeth)](https://github.com/deaneeth/tiny-tpu): a 4×4 weight-stationary int8 array compiled to WebAssembly and visualized live in the browser
- [tinyTPU (jofrfu)](https://github.com/jofrfu/tinyTPU): an earlier TPU-style design with a unified buffer and a matrix multiply unit
- [Educational TPU (wrapped_etpu)](https://github.com/tucanae47/wrapped_etpu): a 3×3 systolic array wrapped for an open-PDK chip shuttle

## Decision models

- [Cloudflare Clef on Hugging Face](https://huggingface.co/Cloudflare/clef): the 27B decision model and its joint schema head code
- [Clef in NVIDIA NeMo AutoModel](https://docs.nvidia.com/nemo/automodel/model-coverage/decision-models/cloudflare/clef): how to post-train the head on a frozen backbone, or with LoRA adapters
- [decider-0.8b](https://huggingface.co/Mapika/decider-0.8b): the nanoDecide 0.8B model. Qwen3.5-0.8B with a linear readout at an answer slot
- [mini-clef](https://huggingface.co/kgptalkie/mini-clef): a 0.8B text-only adaptation of Clef trained on a Mac. Not used: its head has attention layers, and it is a short teaching run
- [clef-vision-0.8b](https://huggingface.co/FluidInference/clef-vision-0.8b): Clef-flash distilled into a 0.8B backbone with the same API
- [Clef on Tenstorrent](https://huggingface.co/tt-hous/clef): a port to non-GPU hardware, with notes on prefill caching and where the head runs
- [pplx-decider (System One Models)](https://systemonemodels.org/models/pplx-decider/): Perplexity's Decider v1.3 (27B) and Flash v1.3 (4B), the end-goal model, with release history
- [pplx-decider-v1.3, MLX 4-bit](https://huggingface.co/mlx-community/pplx-decider-v1.3-4bit): a 4-bit community port with accuracy checks. Useful evidence that 4-bit weights hold up

## Tools and silicon

- [Tiny Tapeout](https://tinytapeout.com/chips/): shared shuttles for small digital designs on open process kits
- [openXC7 toolchain-installer](https://github.com/openXC7/toolchain-installer): the open toolchain for Xilinx 7-series FPGAs, with Kintex-7 support when built from source
- [openXC7 distribution](https://github.com/openXC7/distribution): binary packages for Artix-7, Spartan-7 and Zynq-7000, including Apple Silicon
- [openXC7 demo-projects](https://github.com/openXC7/demo-projects): demo projects for Series 7 boards, including Kintex-7

## Discrete-transistor builds

- [MOnSter 6502](https://monster6502.com): a transistor-for-transistor copy of the 6502 CPU on one large PCB. The model for the exhibit modules
- [Megaprocessor](https://hackaday.com/2016/04/30/megaprocessor-is-a-macro-microprocessor): a room-sized 16-bit CPU built from discrete transistors. The upper limit of what one person can build

## Background reading

- [nanoGPT](https://github.com/karpathy/nanoGPT) and [nanochat](https://github.com/karpathy/nanochat): the spirit this project borrows
- [Inside NVIDIA GPUs: anatomy of high-performance matmul kernels](https://www.aleksagordic.com/blog/matmul): tiling, roofline and pipelining, the GPU-side view of the same ideas
