# Board test

This file tells you how to set up the toolchain, how to test each board at the stall before you pay, and how to test it again in the first week. Each test links to a part of the bigger plan. Give this file to Claude Code as context first

## The boards

| Board | Chip | Role in nanoDecide | Toolchain |
| --- | --- | --- | --- |
| Kintex-7 325T core board, 2 GB DDR3 | XC7K325T, package FFG676 or FFG900 | Main board. It runs the full model, it is the accelerator layer of the demo, and it drives the exhibit modules | openXC7: source build on the Linux server, or the binary package on Linux or the Mac |
| Optional: Kintex-7 420T or 480T board, at least 4 GB DDR3 | XC7K420T or XC7K480T, package FFG901 or FFG1156 | The 4B run, about 2× faster than the 325T. Buy only with a schematic and a pin constraint file | openXC7 source build on the Linux server only |
| Colorlight i9+ | XC7A50T (Artix-7) | Week-one learning board. It runs the tiny debug model on Day 5 and the streaming demo, with weights sent from the host over Ethernet | openXC7 binary package |

## Toolchain setup (before the flight)

GitHub downloads can be slow in China, so install everything before you leave

The setup guides list each step, each use of `sudo` and each change outside the project:

- [Linux setup](../guides/linux-setup.md): the server builds the Kintex-7 bitstreams from a source build of openXC7, runs simulation, and programs the boards over USB
- [macOS setup](../guides/macos-setup.md): the Mac runs simulation, programs the boards, and places and routes Artix-7 and Kintex-7 designs with the openXC7 binary package

### Check before you leave

- [ ] `bash guides/macos-check.sh` passes on the Mac. It checks the tools, the cables and the chip IDs, and builds an i9+ and a Kintex-7 325T bitstream
- [ ] The smoke test passes on the server
- [ ] A Kintex-7 325T bitstream builds on the server (about 3 min the first time, with the chip database)
- [ ] The laptop is charged, and you have the USB-C hub and the Ethernet adapter

## At the stall

You cannot return a board at a stall. These checks find a dead board, the wrong chip or missing memory before you pay. They take about 10 minutes per board and need only the Mac, not the server

Buy the FT2232H programmer and the cables first

### Expected values

| Board | Chip marking | Programmer | Command | Model it must print | JTAG IDCODE |
| --- | --- | --- | --- | --- | --- |
| Kintex-7 325T | XC7K325T-xFFG676 or -xFFG900 | FT2232H on the JTAG header | `openFPGALoader -c ft2232 --detect` | xc7k325t | 0x3651093 |
| Kintex-7 420T | XC7K420T-xFFG901 or -xFFG1156 | FT2232H on the JTAG header | `openFPGALoader -c ft2232 --detect` | xc7k420t | 0x3752093 |
| Kintex-7 480T | XC7K480T-xFFG901 or -xFFG1156 | FT2232H on the JTAG header | `openFPGALoader -c ft2232 --detect` | xc7k480t | 0x3751093 |
| Colorlight i9+ | XC7A50T | USB-C on the extension board (DAPLink) | `openFPGALoader -c cmsisdap --detect` | xc7a50t | 0x362c093 |

The IDCODE values come from the chip table of openFPGALoader v1.2.0. The first hex digit is the silicon revision and can differ. The model name that `openFPGALoader` prints is the quicker check. The `x` in the chip marking is the speed grade

The openXC7 database has the 325T only in the FFG676 and FFG900 packages. A 325T in another package, such as FBG676, has no database, so do not buy it

### Steps

1. **Look at the board.** Read the chip marking. Count the DDR3 chips and read their part numbers: 2 GB on a 64-bit bus is usually four 4 Gb (512 MB) chips, and 4 GB is eight 4 Gb chips or four 8 Gb chips. Find the Ethernet jack, the JTAG header and the I/O headers
2. **Power it on.** Use the supply of the seller. Check with the multimeter that its voltage matches the label on the board. The power LED lights. If the FPGA gets too hot to touch within a minute, do not buy the board
3. **Read the JTAG ID** with the command from the table. Add `-f` to also see the flash chip. openFPGALoader has no default cable for `colorlight-i9+`, so always pass `-c cmsisdap`

   For the Kintex-7, first measure the VREF pin of the JTAG header to GND. It must be 3.3 V for a plain FT2232H. If it is 1.8 V or 2.5 V, ask the seller for their JTAG cable. Then connect channel A: AD0 to TCK, AD1 to TDI, AD2 to TDO, AD3 to TMS, and GND to GND. Plug the FT2232H into the Mac alone first and run `openFPGALoader --scan-usb` to see it
4. **Run the factory demo.** Many boards ship with a demo in flash: LEDs blink, and the Ethernet link LED lights when you connect a cable to the Mac. Ask the seller to run their test program, and their DDR3 test if they have one
5. **Get the documents.** Ask for the schematic and the pin constraint file (XDC). Without them you cannot map the pins, and that blocks the Day 1 blink
6. **Decide.** Buy only if all the checks below pass

### Checklist per board

- [ ] The chip marking and the package match the table
- [ ] The DDR3 chips add up to the expected size (325T: 2 GB, 420T or 480T: at least 4 GB)
- [ ] The power LED lights, and the chip does not overheat
- [ ] Kintex-7: the JTAG header is at 3.3 V
- [ ] `openFPGALoader --detect` prints the expected model
- [ ] The factory demo runs, and the Ethernet link LED lights
- [ ] The seller sends the schematic and the pin constraint file
- [ ] Kintex-7 only: at least 40 free 3.3 V I/O pins on headers
- [ ] You have a receipt

## First evening (hotel)

1. **Blink an LED on each board**, with the pins from the constraint file of the seller
   - i9+, on the Mac: the openXC7 flow from the [distribution README](https://github.com/openXC7/distribution) for the part xc7a50tfgg484 with the speed grade from the chip marking, then `openFPGALoader -c cmsisdap top.bit`
   - Kintex-7 325T: build on the server for the part `xc7k325tffg676-1` or `xc7k325tffg900-2`, whatever the speed grade on the chip. The database has only these two parts. Copy the bitstream to the Mac, then `openFPGALoader -c ft2232 top.bit`
   - 420T or 480T: the same, on the server only, for the part from the chip marking, for example `xc7k480tffg901-2`. The Mac package cannot build these chips
2. **Test the server.** Check that SSH works from the hotel network, and time one Kintex-7 build
3. **If a board fails**, go back to the stall the next day with the receipt

## Tests in the first week and what they unlock

| Test | When | What it proves | What depends on it |
| --- | --- | --- | --- |
| JTAG ID | At the stall | The board is alive and has the correct chip | Everything |
| LED blink | Day 1 | The toolchain, the pin map and the clock work | All RTL after it |
| Ethernet with LiteEth | Day 3 | The host link works | The host layer of the demo, weight streaming on the i9+ |
| DDR3 test with LiteDRAM | Day 6 | 2 GB of weights fit and stream | The 0.8B layer, the 4B model |
| DDR3 bandwidth | Day 6 | The real ridge point | The roofline table in [Overview](01-overview.md) |
| 3.3 V header pins toggle | Months 3-5 | The modules can connect | The exhibit modules in [Architecture](03-architecture.md) |

## How this links to the bigger project

The board test is step zero of the three-layer demo in [Architecture](03-architecture.md). The Kintex-7 is the accelerator layer, the host (Mac or Raspberry Pi) is the top layer, and the I/O headers carry the bus to the exhibit modules. The DDR3 measurement replaces the assumed numbers in the roofline table. Later, the same JTAG and memory tests are the bring-up steps for your own carrier board in [Plan](04-plan.md)

## Notes for Claude Code

- The repo holds docs only. The first code tasks are the NumPy MXINT8 golden reference in `sim.py`, then one processing element in `rtl/` with cocotb tests
- The toolchain is in `tools/`, which git ignores. See [Linux setup](../guides/linux-setup.md), with its notes for the Claude Code sandbox
- The Mac programs the Kintex-7 with `openFPGALoader -c ft2232` and the Colorlight i9+ with `openFPGALoader -c cmsisdap`
- Each test result goes back into the docs as a measured number, per the "Measure it" rule in [Overview](01-overview.md)
