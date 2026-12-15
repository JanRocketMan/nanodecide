# Board test

This file tells you how to set up the toolchain, how to test each board when it arrives, and what each test unlocks in the bigger plan. Give this file to Claude Code as context first

## The boards

The parts are in [Components](05-components.md)

| Board | Chip | Role in nanoDecide | Toolchain |
| --- | --- | --- | --- |
| PuZhi PZ-K7325T-FH-KFB | XC7K325T, package FFG676 or FFG900 | Main board. It runs the full model, it is the accelerator layer of the demo, and it drives the exhibit modules | openXC7: source build on the Linux server, or the binary package on Linux or the Mac |
| Xiaomeige ACX750, 1 GB DDR3 | XC7A35T (Artix-7), package FGG484 | Learning board. It runs the tiny debug model on Day 5 | openXC7 binary package |
| Optional: Kintex-7 420T or 480T board, at least 4 GB DDR3 | XC7K420T or XC7K480T, package FFG901 or FFG1156 | The 4B run, about 2× faster than the 325T | openXC7 source build on the Linux server only |

## Toolchain setup

The setup guides list each step, each use of `sudo` and each change outside the project:

- [Linux setup](../guides/linux-setup.md): the server builds the Kintex-7 bitstreams from a source build of openXC7, runs simulation, and programs the boards over USB
- [macOS setup](../guides/macos-setup.md): the Mac runs simulation, programs the boards, and places and routes Artix-7 and Kintex-7 designs with the openXC7 binary package

### Check before the boards arrive

- [x] `bash guides/macos-check.sh` passes on the Mac. It checks the tools, the cables and the chip IDs, and builds an ACX750 and a Kintex-7 325T bitstream
- [x] The smoke test passes on the server
- [x] A Kintex-7 325T bitstream builds on the server (about 3 min the first time, with the chip database)

## When a board arrives

These checks find a dead board, the wrong chip or missing memory in about 10 minutes per board. They need only the Mac, not the server

### Expected values

| Board | Chip marking | Programmer | Command | Model it must print | JTAG IDCODE |
| --- | --- | --- | --- | --- | --- |
| Kintex-7 325T | XC7K325T-xFFG676 or -xFFG900 | USB-JTAG on the board | `openFPGALoader --scan-usb`, then `--detect` with the cable it finds | xc7k325t | 0x3651093 |
| Kintex-7 420T | XC7K420T-xFFG901 or -xFFG1156 | Depends on the board | `openFPGALoader -c <cable> --detect` | xc7k420t | 0x3752093 |
| Kintex-7 480T | XC7K480T-xFFG901 or -xFFG1156 | Depends on the board | `openFPGALoader -c <cable> --detect` | xc7k480t | 0x3751093 |
| ACX750 | XC7A35T-2FGG484 | JTAG-HS2 clone from the kit (FT232H, 0403:6014) | `openFPGALoader -c digilent_hs2 --detect` | xc7a35 | 0x362d093 |

The IDCODE values come from the chip table of openFPGALoader v1.2.0. The first hex digit is the silicon revision and can differ. The model name that `openFPGALoader` prints is the quicker check. The `x` in the chip marking is the speed grade

### Steps

1. **Look at the board.** Read the chip marking. For the Kintex-7, the package selects the openXC7 part: `xc7k325tffg676-1` or `xc7k325tffg900-2`, whatever the speed grade on the chip. A 325T in another package, such as FBG676, has no database. Count the DDR3 chips and read their part numbers: 2 GB on a 64-bit bus is usually four 4 Gb (512 MB) chips, and 4 GB is eight 4 Gb chips or four 8 Gb chips
2. **Power it on.** Read the input voltage on the board, and check the supply with the multimeter before you connect it. The power LED lights. If the FPGA gets too hot to touch within a minute, switch it off
3. **Find the programmer.** Plug in the board or the JTAG cable alone and run `openFPGALoader --scan-usb`. An FTDI chip (vendor ID 0403) works with `-c ft2232` or `-c digilent_hs2`. If `openFPGALoader` cannot use the programmer, use Vivado Lab Edition for the load step only, or an FT2232H module (see [Components](05-components.md))
4. **Read the JTAG ID** with the command from the table. To see the flash chip, add `-f --fpga-part <part>` without the speed grade, for example `--fpga-part xc7a35tfgg484`. This loads a helper bitstream into the FPGA but does not write the flash. Power-cycle the board before step 5
5. **Run the factory demo.** Many boards ship with a demo in flash: LEDs blink, and the Ethernet or SFP link LED lights when you connect a cable
6. **Get the documents.** Get the schematic and the pin constraint files (XDC) from the vendor example projects. Without them you cannot map the pins, and that blocks the first blink

### Checklist per board

- [ ] The chip marking and the package match the table
- [ ] The DDR3 chips add up to the expected size (ACX750: 1 GB, 325T: 2 GB or more, 420T or 480T: at least 4 GB)
- [ ] The power LED lights, and the chip does not overheat
- [ ] `openFPGALoader --detect` prints the expected model
- [ ] The factory demo runs, and the link LED lights
- [ ] You have the schematic and the pin constraint files
- [ ] Kintex-7 only: at least 40 free 3.3 V I/O pins on headers

## First blink

Blink an LED on each board, with the pins from the vendor constraint file

- ACX750, on the Mac: the openXC7 flow from the [distribution README](https://github.com/openXC7/distribution) for the part `xc7a35tfgg484-2` (the speed grade from the chip marking), then `openFPGALoader -c <cable> top.bit`
- Kintex-7 325T: build on the server for the part `xc7k325tffg676-1` or `xc7k325tffg900-2`. The database has only these two parts. Copy the bitstream to the Mac, then `openFPGALoader -c <cable> top.bit`
- 420T or 480T: the same, on the server only, for the part from the chip marking, for example `xc7k480tffg901-2`. The Mac package cannot build these chips

## Tests in the first week and what they unlock

| Test | When | What it proves | What depends on it |
| --- | --- | --- | --- |
| JTAG ID | When the board arrives | The board is alive and has the correct chip | Everything |
| LED blink | Day 1 | The toolchain, the pin map and the clock work | All RTL after it |
| Ethernet with LiteEth | Day 3 | The host link works | The host layer of the demo |
| DDR3 test with LiteDRAM | Day 6 | The weights fit and stream | The 0.8B layer, the 4B model |
| DDR3 bandwidth | Day 6 | The real ridge point | The roofline table in [Overview](01-overview.md) |
| 3.3 V header pins toggle | Months 3-5 | The modules can connect | The exhibit modules in [Architecture](03-architecture.md) |

## How this links to the bigger project

The board test is step zero of the three-layer demo in [Architecture](03-architecture.md). The Kintex-7 is the accelerator layer, the host (Mac or Raspberry Pi) is the top layer, and the I/O headers carry the bus to the exhibit modules. The DDR3 measurement replaces the assumed numbers in the roofline table. Later, the same JTAG and memory tests are the bring-up steps for your own carrier board in [Plan](04-plan.md)

## Notes for Claude Code

- `model.py` runs decider-0.8b in PyTorch. The next code tasks are the MXINT8 golden reference, then one processing element in `rtl/` with cocotb tests
- The toolchain is in `tools/`, which git ignores. See [Linux setup](../guides/linux-setup.md), with its notes for the Claude Code sandbox
- The Mac programs the boards with `openFPGALoader`. The ACX750 cable is `digilent_hs2`. The cable name for the Kintex-7 is not confirmed yet
- Each test result goes back into the docs as a measured number, per the "Measure it" rule in [Overview](01-overview.md)
