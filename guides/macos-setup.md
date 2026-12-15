# macOS setup

This guide installs the FPGA toolchain for nanoDecide on a Mac with Apple Silicon. With it, the Mac can run simulation, program boards over USB, and place and route designs for the Artix-7 and the Kintex-7 325T

This guide is not tested on a Mac. It follows the openXC7 and oss-cad-suite release notes of 2026-11-27. The [Linux guide](linux-setup.md) is tested

## What you get

All the tools go into `tools/` in the project. Git ignores this folder

| Folder | What it holds |
| --- | --- |
| `tools/openxc7` | The openXC7 binary package: nextpnr-xilinx, `fasm2frames`, `xc7frames2bit` and the device databases for Artix-7, Kintex-7, Spartan-7 and Zynq-7000 |
| `tools/oss-cad-suite` | yosys, Verilator, Icarus Verilog and `openFPGALoader` |

The openXC7 binary package for the Mac supports the Kintex-7 325T (`ffg676` and `ffg900`) since release 2026-11-27. It does not support the 420T or the 480T: build those on the Linux server. It has no `fpga-as`, and the openXC7 demo Makefiles use `fpga-as`. To build them as on Linux, do the [optional source build](#7-optional-build-openxc7-from-source)

## Security review: what the setup changes outside the project

Only the steps in this table write outside the project folder or use `sudo`. All other steps write only to `tools/` and `.venv/`

| Step | Writes to | `sudo` | Why |
| --- | --- | --- | --- |
| [1. Homebrew](#1-homebrew-uv-and-jj) | `/opt/homebrew` | Yes, once | The Homebrew installer asks for your password to make `/opt/homebrew`. Skip it if you have Homebrew |
| [1. Homebrew](#1-homebrew-uv-and-jj) | `/Library/Developer/CommandLineTools` | Yes, once | The Homebrew installer installs the Xcode Command Line Tools if they are missing. They give `git` and the compilers |
| [1. uv and jj](#1-homebrew-uv-and-jj) | `/opt/homebrew` | No | `brew install uv jj` |
| [2. Project](#2-get-the-project-and-the-python-packages) | `~/.cache/uv` | No | uv caches the downloaded Python packages |
| [6. Other apps](#6-other-apps) | `/Applications` | Maybe | PulseView and KiCad. macOS can ask for an admin password when you drag an app there |
| [7. Source build](#7-optional-build-openxc7-from-source) | `/opt/homebrew` | No | The installer runs `brew install` for its build packages |
| [7. Source build](#7-optional-build-openxc7-from-source) | `~/Library/Caches/pip` | No | The installer runs `pip` in its own venv in `tools/openxc7/venv`, and pip caches the downloads |
| [7. Source build](#7-optional-build-openxc7-from-source) | `/private/var/tmp/_bazel_$USER` | No | Bazel builds `fpga-as` and keeps its downloads and build output there. You can delete it after the build |

USB programming on macOS needs no driver, no rules file and no `sudo`

### What the setup downloads

| Source | What | Pinned |
| --- | --- | --- |
| `brew.sh` | Homebrew installer | No |
| `github.com/openXC7/distribution` releases | openXC7 binary package | Yes, by the release date. `SHA256SUMS` checks the download |
| `github.com/YosysHQ/oss-cad-suite-build` releases | oss-cad-suite | Yes, by the release date |
| `pypi.org` | Python packages for `uv sync` | `uv.lock` pins them |

The optional source build downloads the same sources as the Linux source build. See the download table in the [Linux guide](linux-setup.md#what-the-setup-downloads)

## 1. Homebrew, uv and jj

If you do not have Homebrew, install it from [brew.sh](https://brew.sh). Then:

```bash
brew install uv jj
```

## 2. Get the project and the Python packages

```bash
jj git clone <repo-url> nanodecide
cd nanodecide
uv sync
```

`uv sync` makes `.venv` in the project, with cocotb and pytest

## 3. Install openXC7 and oss-cad-suite into `tools/`

Each openXC7 release names the oss-cad-suite release that it was tested with. Release `2026-11-27` needs oss-cad-suite `2026-11-22`. For a newer release, read its release text on the [openXC7 releases](https://github.com/openXC7/distribution/releases) page

From the project folder:

```bash
mkdir -p tools/openxc7 && cd tools
curl -LO https://github.com/openXC7/distribution/releases/download/2026-11-27/openxc7-toolchain-darwin-arm64-20261127.tgz
curl -LO https://github.com/openXC7/distribution/releases/download/2026-11-27/SHA256SUMS
shasum -a 256 -c --ignore-missing SHA256SUMS
tar xzf openxc7-toolchain-darwin-arm64-20261127.tgz -C openxc7
curl -LO https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-11-22/oss-cad-suite-darwin-arm64-20261122.tgz
tar xzf oss-cad-suite-darwin-arm64-20261122.tgz
rm openxc7-toolchain-darwin-arm64-20261127.tgz oss-cad-suite-darwin-arm64-20261122.tgz SHA256SUMS
```

Download with `curl`, not with a browser. A browser marks the files as quarantined, and macOS then refuses to run the tools. If you used a browser, clear the mark with `xattr -dr com.apple.quarantine openxc7 oss-cad-suite`

## 4. Set up each shell

From the project folder:

```bash
export PATH="$PATH:$PWD/tools/openxc7/bin:$PWD/tools/oss-cad-suite/bin"
```

Put both folders last on `PATH`, after the project `.venv`. Both packages have their own Python. If one of them comes first, it replaces the project Python, and cocotb fails with `Unexpected sys.executable value`. For the same reason, do not `source` the oss-cad-suite `environment` script

Check the tools. From the project folder:

```bash
bash guides/macos-check.sh
```

The script checks the tools, the cables `ft2232` and `digilent_hs2`, and the chip IDs. Then it builds a bitstream for the ACX750 (`xc7a35tfgg484-2`) and for the Kintex-7 325T (`xc7k325tffg676-1`), with test pins. Do not program these bitstreams. The last line must be `Result: 0 failed`. The script writes `mac-check.log` in the project folder

To build by hand, use the flow of the [openXC7 distribution README](https://github.com/openXC7/distribution). For the Kintex-7 325T:

```bash
P=xc7k325tffg676-1
DB=$PWD/tools/openxc7/share/nextpnr/external/prjxray-db/kintex7
yosys -p 'synth_xilinx -flatten -abc9 -arch xc7 -top top; write_json top.json' top.v
nextpnr-xilinx --device $P -o xdc=top.xdc -o fasm=top.fasm --json top.json
fasm2frames --part $P --db-root $DB top.fasm > top.frames
xc7frames2bit --part_file $DB/$P/part.yaml --part_name $P --frm_file top.frames --output_file top.bit
```

For the ACX750, use `P=xc7a35tfgg484-2` and `artix7` in place of `kintex7`

`uv run pytest` runs the model test in `tests/`. It needs no download

## 5. Program a board

Connect the programmer of the board, then:

```bash
openFPGALoader --scan-usb
openFPGALoader -c <cable> --detect
openFPGALoader -c <cable> top.bit
```

`<cable>` is `ft2232` or `digilent_hs2` for an FTDI programmer (vendor ID 0403). [Board test](../docs/06-board-test.md) tells you how to find it

To program a bitstream that the Linux server built, copy it first:

```bash
scp server:~/nanodecide/build/top.bit .
```

## 6. Other apps

- Logic analyzer: [Sipeed SLogic](https://github.com/sipeed/SLogic/releases/latest). It includes PulseView with an Apple Silicon build
- PCB design: [KiCad for macOS](https://www.kicad.org/download/macos/)

## 7. Optional: build openXC7 from source

Do this only if you want `fpga-as` and the demo Makefile flow on the Mac, for example as a backup when SSH to the server is slow. It replaces step 3 for openXC7, but you still need oss-cad-suite for simulation and programming. Install the source build into its own folder:

```bash
mkdir -p tools && cd tools
curl -L https://github.com/openXC7/toolchain-installer/archive/refs/heads/main.tar.gz | tar xz
cd toolchain-installer-main
INSTALL_PREFIX="$PWD/../openxc7-src" ./toolchain-sources-builder.sh all
source ../openxc7-src/export.sh
bash tests/smoke-toolchain.sh
```

The installer runs `brew install` for the packages in `BREW_DEPENDENCIES` at the top of its script. It does not use `sudo` on macOS. Then use `source tools/openxc7-src/export.sh` in place of `tools/openxc7/bin` in step 4
