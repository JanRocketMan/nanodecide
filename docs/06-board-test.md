# Board test

This file tells you how to set up the toolchain, how to test each board at the stall before you pay, and how to test it again in the first week. Each test links to a part of the bigger plan. Give this file to Claude Code as context first

## The boards

| Board | Chip | Role in nanoDecide | Toolchain |
| --- | --- | --- | --- |
| Kintex-7 325T core board, 2 GB DDR3 | XC7K325T | Main board. It runs the full model, it is the accelerator layer of the demo, and it drives the exhibit modules | openXC7: source build on the Linux server, or the binary package on Linux or the Mac |
| Colorlight i9+ | XC7A50T (Artix-7) | Week-one learning board. It runs the tiny debug model on Day 5 and the streaming demo, with weights sent from the host over Ethernet | openXC7 binary package |

## Toolchain setup (before the flight)

GitHub downloads can be slow in China, so install everything before you leave

The setup guides list each step, each use of `sudo` and each change outside the project:

- [Linux setup](../guides/linux-setup.md): the server builds the Kintex-7 bitstreams from a source build of openXC7, runs simulation, and programs the boards over USB
- [macOS setup](../guides/macos-setup.md): the Mac runs simulation, programs the boards, and places and routes Artix-7 and Kintex-7 designs with the openXC7 binary package

### Check before you leave

- [ ] `yosys -V`, `nextpnr-xilinx --version` and `openFPGALoader --help` run on the Mac
- [ ] The smoke test passes on the server
- [ ] A Kintex-7 325T bitstream builds on the server
- [ ] The laptop is charged, and you have the USB-C hub and the Ethernet adapter

## At the stall

You cannot return a board at a stall. These checks find a dead board, the wrong chip or missing memory before you pay. They take about 10 minutes per board and need only the Mac, not the server

Buy the FT2232H programmer and the cables first

### Expected values

| Board | Chip marking | `openFPGALoader --detect` model | JTAG IDCODE (from memory) |
| --- | --- | --- | --- |
| Kintex-7 325T | XC7K325T | xc7k325t | 0x3651093 |
| Colorlight i9+ | XC7A50T | xc7a50t | 0x362c093 |

The IDCODE values are from memory. The first hex digit is the silicon revision and can differ. The model name that `openFPGALoader` prints is the quicker check

### Steps

1. **Look at the board.** Read the chip marking. Count the DDR3 chips and read their part numbers: 2 GB on a 64-bit bus is usually four 4 Gb (512 MB) chips. Find the Ethernet jack, the JTAG header and the I/O headers
2. **Power it on.** Use the supply of the seller. Check with the multimeter that its voltage matches the label on the board. The power LED lights. If the FPGA gets too hot to touch within a minute, do not buy the board
3. **Read the JTAG ID.** Connect the FT2232H to the JTAG header (TCK, TMS, TDI, TDO, GND) and run:

   ```bash
   openFPGALoader -c ft2232 --detect
   ```

   The model and the IDCODE must match the table above
4. **Run the factory demo.** Many boards ship with a demo in flash: LEDs blink, and the Ethernet link LED lights when you connect a cable to the Mac. Ask the seller to run their test program, and their DDR3 test if they have one
5. **Get the documents.** Ask for the schematic and the pin constraint file (XDC). Without them you cannot map the pins, and that blocks the Day 1 blink
6. **Decide.** Buy only if all the checks below pass

### Checklist per board

- [ ] The chip marking matches the table
- [ ] The DDR3 chips add up to the expected size (Kintex-7: 2 GB)
- [ ] The power LED lights, and the chip does not overheat
- [ ] `openFPGALoader --detect` prints the expected model
- [ ] The factory demo runs, and the Ethernet link LED lights
- [ ] The seller sends the schematic and the pin constraint file
- [ ] Kintex-7 only: at least 40 free 3.3 V I/O pins on headers
- [ ] You have a receipt

## First evening (hotel)

1. **Blink an LED on each board**, with the pins from the constraint file of the seller
   - i9+, on the Mac: the openXC7 flow from the [distribution README](https://github.com/openXC7/distribution), with the part from the chip marking
   - Kintex-7: build on the server, copy the bitstream to the Mac, and program it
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
- Each test result goes back into the docs as a measured number, per the "Measure it" rule in [Overview](01-overview.md)
