# nanoDecide

The smallest complete accelerator for a decision model, from a PyTorch file to a circuit board you designed. In the spirit of nanoGPT, every layer is small enough to read in one sitting

## Docs

1. [Overview](docs/01-overview.md): the spirit and the one lesson, prefill vs decode
2. [Models](docs/02-models.md): the 0.8B stepping stone, the 4B end goal, FPGA sizes and your own chip
3. [Architecture](docs/03-architecture.md): number formats, the code stack and the three-layer demo
4. [Plan](docs/04-plan.md): one week in Shenzhen, then the next year
5. [Market day](docs/05-market.md): what to buy at Huaqiangbei, in English and Chinese
6. [Board test](docs/06-board-test.md): toolchain setup and how to test each board at the stall
7. [Decision models vs diffusion transformers](docs/07-diffusion.md)
8. [Related projects](docs/08-related.md)

## Guides

- [Linux setup](guides/linux-setup.md): the FPGA toolchain on a Debian or Ubuntu machine, tested
- [macOS setup](guides/macos-setup.md): the FPGA toolchain on a Mac with Apple Silicon
- [macOS check](guides/macos-check.sh): `bash guides/macos-check.sh` checks the Mac toolchain and writes `mac-check.log`

Each guide lists every use of `sudo` and every change outside the project folder. The tools go into `tools/`, which git ignores

## Context for Claude Code

Start with [docs/06-board-test.md](docs/06-board-test.md). It lists the boards, the test for each board, and how each test links to the rest of the plan. Give it to Claude Code first, then add the doc or the guide for the task at hand

The repo holds only docs so far. The code parts in [docs/03-architecture.md](docs/03-architecture.md) do not exist yet

## Read the docs as a web page

```bash
uv run python -m http.server 8000
```

Then open http://localhost:8000. `index.html` lists the docs and renders them. Browsers block `fetch` on `file://` pages, so open it through the server
