# Components

These are the parts that nanoDecide uses. Each item has a short Chinese search term, for example for Taobao (淘宝). The FPGA resource figures are datasheet values from memory. Items marked "check" are not confirmed yet: see [Board test](06-board-test.md)

## FPGA boards

| Board | Chip | DSP / block RAM / LUT6 | DDR3 | Role | Search for |
| --- | --- | --- | --- | --- | --- |
| Xiaomeige (小梅哥) ACX750 standard kit: ACX750-CORE core board on the ACX750-CB base board | XC7A35T-2FGG484, part `xc7a35tfgg484-2` | 90 / 50 BRAM36 (1.8 Mb) / 20.8K | 1 GB (check) | Learning board: the first blink and the tiny debug model | 小梅哥 ACX750 |
| PuZhi (璞致) PZ-K7325T-FH-KFB, board only | XC7K325T, package FFG676 or FFG900 (check), speed grade (check) | 840 / 445 BRAM36 (16 Mb) / 204K | Size not known (check). 2 GB or more is needed for the 4B model at 4 bits | Main board: the full model, the accelerator layer of the demo, and the bus to the exhibit modules | 璞致 PZ-K7325T 开发板 |

### ACX750

- **Peripherals:** HDMI out, RJ45 Ethernet, 2× SFP, PCIe edge connector, 8-digit 7-segment display, LEDs, keys, DIP switches, camera header, USB-C
- **Programmer:** a separate JTAG cable in the kit, a Digilent JTAG-HS2 clone with a USB-C port. It has an FT232H chip (USB ID 0403:6014) and works with `openFPGALoader -c digilent_hs2`. JTAG IDCODE of the FPGA: 0x362d093
- **Configuration flash:** Macronix MX25L12833F, 128 Mb (16 MB)
- **In the kit:** power supply, USB-C cable, HDMI cable, Ethernet cable, SFP DAC cable, 5 jumper wires
- **Pin files:** the XDC constraint files of the vendor example projects

### PZ-K7325T-FH-KFB

- **Peripherals:** FMC-HPC, HDMI (4K at 30 fps), PCIe, SFP. No RJ45 port is listed, so the Ethernet host link goes through SFP (check)
- **Programmer:** USB-JTAG on the board. Its chip is not known (check)
- **Power:** the board-only version may come without a power adapter. Read the input voltage on the board before you connect a supply
- **Pin files:** the XDC constraint files of the vendor example projects
- **Exhibit modules:** they need about 40 free 3.3 V I/O pins. FMC pins often run at 1.8 V or 2.5 V, so check the I/O voltage of the headers

## Tools

| Item | Why you need it | Search for |
| --- | --- | --- |
| Logic analyzer, 8 channels, 24 MHz | Shows the real signals on the pins, such as the host link or the bus to an exhibit module, when hardware does not match simulation. A CY7C68013A analyzer works with PulseView (sigrok). A Sipeed SLogic has a native Apple Silicon build | 逻辑分析仪 8通道 24M |
| Multimeter with continuity beep and auto-range | Checks the supply voltage and the power rails, and finds bad joints on your own PCBs | 万用表 自动量程 |

## Cables

| Item | Why you need it | Search for |
| --- | --- | --- |
| Jumper wires, female-female and male-female | The logic analyzer, the transistor kit and the exhibit modules | 杜邦线 |
| USB cables to fit the boards | Power and JTAG | USB 数据线 |
| Ethernet cable, Cat5e or Cat6 | The gigabit host link | 网线 六类 |
| USB hub | More USB ports on a laptop | USB 集线器 |
| USB-C gigabit Ethernet adapter | For a laptop without an Ethernet port | Type-C 千兆网卡 |

## Demo host

| Item | Why you need it | Search for |
| --- | --- | --- |
| Raspberry Pi 5, 2 GB | The host layer of the demo. It sends prompts and the schedule and reads back the decisions, so the demo runs without a laptop | 树莓派5 2GB |
| Official 27 W USB-C power supply | Weaker supplies cause power warnings | 树莓派5 官方电源 27W |
| microSD card, 32 GB | The operating system | TF卡 32GB |

## Transistor starter kit

The first step toward the exhibit modules: build a gate and an adder from single transistors, and test a small diode table like the one in the exp module. Use through-hole parts (直插, TO-92), not SMD (贴片)

| Item | Qty | Search for |
| --- | --- | --- |
| Breadboard | 1 | 面包板 |
| 2N7000 N-channel MOSFET | 20 | 2N7000 直插 |
| BS250 P-channel MOSFET | 20 | BS250 直插 |
| 1N4148 diode | 20 | 1N4148 直插 |
| LEDs | 1 pack | LED 发光二极管 直插 |
| Resistor assortment | 1 pack | 电阻包 直插 |
| Breadboard power module | 1 | 面包板电源模块 |

## Optional

Not part of this build, but useful

| Item | Why | Search for |
| --- | --- | --- |
| FT2232H module | An open programmer, if a board's own JTAG cable does not work with `openFPGALoader`. It needs 3.3 V JTAG | FT2232H 模块 |
| Hot-air rework station with temperature control | Replaces or fixes parts on your own PCBs | 热风枪 拆焊台 |
| Kintex-7 420T or 480T board, at least 4 GB DDR3 | 1,680 or 1,920 DSP slices, about 2× and 2.3× the 325T, so the 4B model runs in about 2-4 s per 512-token prompt in place of 5-9 s. Many are retired accelerator cards: get one only with a schematic and a pin constraint file | Kintex-7 480T 开发板 DDR3 4GB |

## If you use another Kintex-7 board

- **Package.** The openXC7 database has the 325T only in the FFG676 and FFG900 packages. Build for `xc7k325tffg676-1` or `xc7k325tffg900-2`, whatever the speed grade on the chip. A 325T in another package, such as FBG676, has no database. The 420T and 480T are in the database in the FFG901 and FFG1156 packages, at all speed grades, but only in the openXC7 source build
- **Memory.** 2 GB or more of 64-bit DDR3, or a DDR3 SODIMM slot. Boards with 256 MB, like the QMTECH core board, cannot hold the 4B model
- **Host link.** Gigabit Ethernet, on the board or on a matching carrier
- **I/O.** At least 40 free 3.3 V I/O pins on headers for the exhibit modules
- **Documents.** A schematic and a pin constraint file. Without them you cannot map the pins, and the first blink is blocked

The PCBs need no bare chips: JLCPCB sources and assembles them

## Sources

- [Xilinx 7 series overview (DS180)](https://eng.auburn.edu/~nelson/courses/elec4200/FPGA/ds180_7Series_Overview.pdf): DSP and block RAM per chip
