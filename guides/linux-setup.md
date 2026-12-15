# Linux setup

This guide installs the FPGA toolchain for nanoDecide on a Debian or Ubuntu machine. With it, the machine can build bitstreams for the Kintex-7 325T and the Artix-7, run simulation, and program boards over USB

Tested on Ubuntu 24.04 on 2026-12-13. The smoke test passed, and the Kintex-7 325T demo built to a bitstream

## What you get

All the tools go into `tools/` in the project. Git ignores this folder

| Folder | What it holds | Size |
| --- | --- | --- |
| `tools/openxc7` | openXC7 built from source: yosys, nextpnr-xilinx, prjxray, the device database, `fpga-as` | 1.5 GB |
| `tools/toolchain-installer-main` | The openXC7 installer and the source trees it builds. You can delete it after the build | 2.8 GB |
| `tools/oss-cad-suite` | Verilator, Icarus Verilog and `openFPGALoader` | 2.3 GB |
| `tools/demo-projects-main` | openXC7 demo projects, to test the flow | 360 MB |

## Security review: what the setup changes outside the project

Only the steps in this table write outside the project folder or use `sudo`. All other steps write only to `tools/` and `.venv/`

| Step | Writes to | `sudo` | Why |
| --- | --- | --- | --- |
| [2. Build packages](#2-install-the-build-packages-sudo) | `/usr` (apt) | Yes | Compilers, Boost, Eigen, Tcl and other libraries to compile yosys, nextpnr and prjxray |
| [7. USB access](#7-usb-access-for-the-programmer-sudo) | `/etc/udev/rules.d/99-openfpgaloader.rules` | Yes | Lets a normal user open the FPGA programmers over USB |
| [7. USB access](#7-usb-access-for-the-programmer-sudo) | `/etc/group` (your user joins `plugdev`) | Yes | The udev rules give the USB devices to the `plugdev` group |
| [1. uv](#1-get-the-project-and-the-python-packages) | `~/.local/bin`, `~/.cache/uv` | No | Only if uv is not installed. The cache holds the downloaded Python packages |
| [3. openXC7](#3-build-openxc7-into-tools) | `~/.cache/pip` | No | The installer runs `pip` in its own venv in `tools/openxc7/venv`, and pip caches the downloads |
| [3. openXC7](#3-build-openxc7-into-tools) | `~/.cache/bazel` (about 500 MB) | No | Bazel builds `fpga-as` and keeps its downloads and build output there. You can delete it after the build |

The installer script has two more `sudo` calls, both in its `run_as_root` function. You can make sure that it never runs them:

- `apt-get install` of the build packages that it finds missing. Do step 2 first, and it finds none
- `mkdir` and `chown` of the install folder, if it cannot make the folder. It can always make `tools/openxc7`, because the folder is in your project

To find all the `sudo` calls in the installer, run `grep -n run_as_root tools/toolchain-installer-main/toolchain-sources-builder.sh`

### What the setup downloads

| Source | What | Pinned |
| --- | --- | --- |
| `github.com/openXC7/toolchain-installer` | The installer script | No, the `main` branch. Read it before you run it |
| `github.com/YosysHQ/yosys`, `github.com/openXC7/nextpnr`, `github.com/openXC7/prjxray`, `github.com/openXC7/prjxray-db`, `github.com/lromor/fpga-assembler` | Tool sources and their submodules | Yes, by the commits at the top of the installer script (`YOSYS_HASH` and the others) |
| `github.com/bazelbuild/bazel` releases | Bazel, to build `fpga-as` | Yes, the script checks its SHA-256 |
| `bcr.bazel.build` and the URLs of the Bazel modules | Build dependencies of `fpga-as` | By the module versions in `fpga-assembler` |
| `pypi.org` | Python packages, for the installer venv and for `uv sync` | `uv.lock` pins the project packages |
| `github.com/YosysHQ/oss-cad-suite-build` releases | oss-cad-suite | Yes, by the release date you pick |
| `github.com/openXC7/demo-projects` | Demo projects | No, the `main` branch |
| `raw.githubusercontent.com/trabucayre/openFPGALoader` | udev rules file | No, the `master` branch. Read it before you copy it to `/etc` |

## 1. Get the project and the Python packages

If you do not have uv, install it. This writes to `~/.local/bin`:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then:

```bash
jj git clone <repo-url> nanodecide
cd nanodecide
uv sync
```

`uv sync` makes `.venv` in the project, with cocotb and pytest

## 2. Install the build packages (sudo)

This is the package list of the openXC7 installer:

```bash
sudo apt-get update
sudo apt-get install -y build-essential git ca-certificates curl cmake pkg-config bison flex gawk \
    python3 python3-dev python3-venv default-jre-headless uuid-dev \
    libboost-filesystem-dev libboost-iostreams-dev libboost-thread-dev \
    libboost-program-options-dev libboost-python-dev libeigen3-dev \
    libreadline-dev zlib1g-dev tcl-dev libffi-dev graphviz xdot pypy3
```

If the installer changes its list, use the new list from `APT_DEPENDENCIES` at the top of its script

To skip this step and all of its `sudo` use, you can use the openXC7 binary package for `linux-x86-64` instead of a source build. The steps are the same as in the [macOS guide](macos-setup.md#3-install-openxc7-and-oss-cad-suite-into-tools). This guide did not test the binary package on Linux. The package has no `fpga-as`, and the demo Makefiles use `fpga-as`

## 3. Build openXC7 into `tools/`

From the project folder:

```bash
mkdir -p tools && cd tools
curl -L https://github.com/openXC7/toolchain-installer/archive/refs/heads/main.tar.gz | tar xz
cd toolchain-installer-main
INSTALL_PREFIX="$PWD/../openxc7" ./toolchain-sources-builder.sh all
```

The script builds with all CPU cores. To use fewer, set `JOBS`, for example `JOBS=16`

The Kintex-7 chip databases need a lot of memory. On the test server, the first build for the 420T or the 480T used up to 13.6 GB of RAM. Use a machine with at least 16 GB

## 4. Check the build

```bash
source ../openxc7/export.sh
bash tests/smoke-toolchain.sh
```

The last line must be `PASS: synthesis, chip database generation, place/route, FASM, fpga-as parity and bitstream generation`

Then build a Kintex-7 325T design. Run this from `tools/`:

```bash
curl -L https://github.com/openXC7/demo-projects/archive/refs/heads/main.tar.gz | tar xz
cd demo-projects-main/blinky-qmtech
make
```

This makes `blinky.bit`. The first build makes the 325T chip database. On the test server, the database and place and route took about 3 minutes

Do not program this bitstream into your own board. It uses the pins of the QMTech board

The database has the 325T only as `xc7k325tffg676-1` and `xc7k325tffg900-2`. Build for one of these two parts, whatever the speed grade on the chip. The 420T and the 480T are in the database in the FFG901 and FFG1156 packages, at all speed grades. On the test server, a blinky for `xc7k420tffg901-1` and for `xc7k480tffg901-1` each built in about 4.5 minutes, including the chip database

## 5. Install oss-cad-suite for simulation and programming

Pick a release on the [oss-cad-suite releases](https://github.com/YosysHQ/oss-cad-suite-build/releases) page. This guide used `2026-12-12`. From `tools/`:

```bash
curl -LO https://github.com/YosysHQ/oss-cad-suite-build/releases/download/2026-12-12/oss-cad-suite-linux-x64-20261212.tgz
tar xzf oss-cad-suite-linux-x64-20261212.tgz
rm oss-cad-suite-linux-x64-20261212.tgz
```

## 6. Set up each shell

From the project folder:

```bash
source tools/openxc7/export.sh
export PATH="$PATH:$PWD/tools/oss-cad-suite/bin"
```

- `export.sh` puts openXC7 first on `PATH`, so `make` uses the yosys that the installer built
- Put oss-cad-suite last on `PATH`, after the project `.venv`. Do not `source` its `environment` script: then its own Python replaces the project Python, and cocotb fails with `Unexpected sys.executable value`

Run the tests with `uv run pytest`. The model test in `tests/` needs no download

## 7. USB access for the programmer (sudo)

Read the rules file first, then:

```bash
sudo curl -L -o /etc/udev/rules.d/99-openfpgaloader.rules \
    https://raw.githubusercontent.com/trabucayre/openFPGALoader/master/99-openfpgaloader.rules
sudo udevadm control --reload-rules
sudo udevadm trigger
sudo usermod -a -G plugdev $USER
```

Log out and in again, so that the group change applies. Then connect the programmer again and run:

```bash
openFPGALoader --scan-usb
openFPGALoader -c <cable> --detect
openFPGALoader -c <cable> top.bit
```

`<cable>` is `ft2232` or `digilent_hs2` for an FTDI programmer (vendor ID 0403). [Board test](../docs/06-board-test.md) tells you how to find it

## Notes for Claude Code in its sandbox

The Claude Code sandbox on the test server has these limits. Do the steps they block yourself, in a normal terminal

- **`.venv` is read-only.** Run `uv sync` yourself
- **The sandbox does not show the dpkg database.** The installer thinks that all packages are missing and calls `sudo`, which fails. To skip its package check, run step 3 as:

  ```bash
  INSTALL_PREFIX="$PWD/../openxc7" bash -c 'source toolchain-sources-builder.sh; check_dependencies() { :; }; set -eo pipefail; main all'
  ```

- **The proxy blocks `bcr.bazel.build`.** The `fpga-as` part of step 3 fails. Build it yourself:

  ```bash
  cd tools/toolchain-installer-main
  INSTALL_PREFIX="$PWD/../openxc7" ./toolchain-sources-builder.sh fpga-as
  ```

- **The sandbox does not show USB devices.** Run `openFPGALoader` yourself
