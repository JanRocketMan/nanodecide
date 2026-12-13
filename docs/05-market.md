# Market day

The core kit costs about $235-835 (¥1,570-5,640) at Huaqiangbei (华强北). All prices are approximate and use 1 USD ≈ 6.8 CNY. Check the rate in Alipay before you pay

## Before you go

1. Link your foreign card to Alipay or WeChat Pay before you land. Most stalls do not take cards
2. Install Taobao. If a stall does not stock a board, order it there for next-day delivery to your hotel
3. Set up your laptop as in [Board test](06-board-test.md), so you can test boards at the stall
4. Go to Huaqiangbei (华强北) in Futian district. Start at SEG Plaza (赛格广场)
5. Show the Chinese names below on your phone. Bargaining is normal
6. Ask for a receipt (收据) or a formal invoice (发票) if you need one for expenses

## Shopping list

Buy the FT2232H programmer and the cables first. You need them to test the boards at the stall

| Item | Why you need it | Ask for | Qty | USD | CNY | Check before you pay |
| --- | --- | --- | --- | --- | --- | --- |
| Kintex-7 325T core board, 2 GB 64-bit DDR3 (main board) | Runs the full model. It is the accelerator layer of the demo, and it drives the exhibit modules | Kintex-7 325T 核心板，DDR3 2GB 64位，带千兆网口 | 1 | 150-650 | 1,000-4,400 | See [Board test](06-board-test.md). Chip reads XC7K325T, package FFG676 or FFG900, for example XC7K325T-2FFG676I. Other packages, such as FBG676, are not in the openXC7 database. Ask if the chip is new (全新) or pulled (拆机); pulled is fine if it passes your test. 2 GB of 64-bit DDR3, not 256 MB. Gigabit Ethernet and a power supply included. At least 40 free 3.3 V I/O pins on headers. JTAG header at 3.3 V. Schematic and pin constraint file included |
| Colorlight i9+ (XC7A50T), plus one extension board | Week-one learning board. It runs the tiny debug model on Day 5 and the streaming demo, with weights sent from the host over Ethernet. It uses the same openXC7 flow as the Kintex-7 | Colorlight i9+ FPGA 开发板 + 扩展板 | 1 | 40-80 | 270-540 | Chip reads XC7A50T. The extension board fits the module and has a USB programmer (DAPLink). The Ethernet ports light up when connected |
| FT2232H JTAG programmer | Loads designs into the Kintex-7. The Colorlight i9+ uses the USB programmer on the extension board | FT2232H JTAG 下载器 | 1 | 10-20 | 70-140 | Chip reads FT2232H. 3.3 V I/O. The cable fits the JTAG header of the Kintex-7 board |
| Logic analyzer, 8 channels, 24 MHz | Shows the real signals on the pins, such as the host link or the bus to an exhibit module, when hardware does not match simulation | 逻辑分析仪 8通道 24M | 1 | 5-15 | 35-100 | Uses a CY7C68013A chip, so it works with PulseView (sigrok). A Sipeed SLogic is a better choice on a Mac, because its software has a native Apple Silicon build |
| Multimeter | Checks power rails during board bring-up and finds bad joints on your own PCBs | 万用表 | 1 | 15-40 | 100-270 | Continuity beep and auto-range |
| Jumper wires, USB cables, Ethernet cable, USB hub, USB-C gigabit Ethernet adapter | Connect everything: Ethernet for the host link, USB for power and JTAG, jumpers for the logic analyzer and the exhibit modules. The MacBook has no Ethernet port | 杜邦线, USB 数据线, 网线, USB 集线器, Type-C 千兆网卡 | 1 set | 15-30 | 100-200 | Cat5e or Cat6 cable for gigabit. Female-female and male-female jumpers. USB cables match the ports of the boards |
| **Core total** | | | | **235-835** | **1,570-5,640** | |
| Optional: Kintex-7 420T or 480T board, at least 4 GB DDR3 | Runs the 4B model about 2× faster than the 325T, with room for its weights. Buy it in addition to the 325T, and only if it has documents | Kintex-7 420T 或 480T 开发板，DDR3 4GB，带原理图和约束文件 | 1 | 70-300 | 480-2,040 | See [Board test](06-board-test.md). Chip reads XC7K420T or XC7K480T, package FFG901 or FFG1156. At least 4 GB of DDR3 or a SODIMM slot. Schematic and pin constraint file included: many of these are retired accelerator boards without them. JTAG header at 3.3 V. Gigabit Ethernet |
| Optional: Raspberry Pi 5, 2 GB, with power supply and microSD card (demo host) | The host layer of the demo. It sends prompts and the schedule and reads back decisions, so the demo runs without your laptop | 树莓派 5 2GB + 官方电源 27W + TF卡 32GB | 1 | about 85 | about 580 | The official 27 W USB-C supply. Weaker supplies cause power warnings |
| Optional: transistor starter kit: breadboard, 20× 2N7000 (N-MOSFET), 20× BS250 (P-MOSFET), 20× 1N4148 diodes, LEDs, resistors, breadboard power module | The first step toward the exhibit modules. You build a gate and an adder from single transistors, and test a small diode table like the one in the exp module | 面包板, 2N7000 MOS管, BS250 MOS管, 1N4148 二极管, LED 发光二极管, 电阻包, 面包板电源模块 | 1 set | 10-25 | 70-170 | Through-hole parts (直插, TO-92), not SMD (贴片) |
| Optional: hot-air rework station | Replaces or fixes parts on your carrier board and exhibit-module boards | 热风枪 / 拆焊台 | 1 | 30-100 | 200-680 | Temperature control and a nozzle set |
| **Total with optional items** | | | | **430-1,345** | **2,900-9,080** | |

The Kintex-7 range is wide: ALINX lists its AC7K325B core board at about $614, and Taobao boards with pulled chips cost less. Used XC7K480T boards with 4 GB sell on eBay for about $72-95, without documents. Prices other than the ALINX list price are my estimates. Skip bare chips for the PCBs: JLCPCB sources and assembles them

## The main board: Kintex-7 325T

The main board is a Xilinx Kintex-7 325T board with 2 GB of 64-bit DDR3, such as the ALINX AC7K325B core board. Avoid boards with only 256 MB of DDR3, like the QMTECH core board: they cannot hold the 4B model. It has roughly 840 DSP slices and 16 Mb of block RAM, about seven times the multipliers of the i9+ and six times its on-chip memory (figures from memory)

openXC7 supports the Kintex-7 325T, 420T and 480T when you build it from source, so no Vivado license is needed. Its binary package for the Mac (release 2026-11-27) supports only the 325T. The Kintex-7 flow is less mature than the Artix-7 flow, so expect rougher edges. The openXC7 database has the 325T only in the FFG676 and FFG900 packages, so check the chip marking. Build for `xc7k325tffg676-1` or `xc7k325tffg900-2`, whatever the speed grade on the chip: the database has only these two parts. Make sure the board has 2 GB of 64-bit DDR3 (or a DDR3 SODIMM slot) and gigabit Ethernet, on the core board or a matching carrier. It also needs at least 40 free 3.3 V I/O pins on headers for the exhibit modules

## Optional: a Kintex-7 420T or 480T board

Buy the 325T first. Then look for a 420T or 480T board. It has 1,680 or 1,920 DSP slices, about 2× and 2.3× the 325T, so it runs the 4B model in about 2-4 s per 512-token prompt instead of 5-9 s. The 4B model needs 2-2.3 GB of weights at 4 bits, so the board needs at least 4 GB of DDR3

Buy it only if the seller gives you the schematic and the pin constraint file. Many of these boards are retired accelerator cards without documents, and then the Day 1 blink is blocked. The openXC7 source build on the server supports these chips in the FFG901 and FFG1156 packages, at all speed grades. The binary package on the Mac does not

## Phrases for the stalls

Dev boards are often sold through the Taobao shop of a stall rather than kept on the counter

| English | Chinese | Pinyin |
| --- | --- | --- |
| Where are FPGA dev boards sold? | 哪里有卖FPGA开发板的？ | Nǎlǐ yǒu mài FPGA kāifābǎn de? |
| Do you have a Kintex-7 325T core board with 2 GB of DDR3? | 有 Kintex-7 325T、DDR3 2GB 的核心板吗？ | Yǒu Kintex-7 325T, DDR3 2GB de héxīnbǎn ma? |
| Do you have a Kintex-7 420T or 480T board with 4 GB of DDR3? | 有 Kintex-7 420T 或 480T、DDR3 4GB 的开发板吗？ | Yǒu Kintex-7 420T huò 480T, DDR3 4GB de kāifābǎn ma? |
| I want one Colorlight i9+ (XC7A50T). | 我要一个 Colorlight i9+（XC7A50T）。 | Wǒ yào yí ge Colorlight i9+ (XC7A50T). |
| Is the chip new or pulled? | 芯片是全新的还是拆机的？ | Xīnpiàn shì quánxīn de háishi chāijī de? |
| Is the JTAG interface 3.3 V? | JTAG 接口是 3.3V 的吗？ | JTAG jiēkǒu shì 3.3V de ma? |
| Does it include the extension board and programmer? | 带扩展板和下载器吗？ | Dài kuòzhǎnbǎn hé xiàzàiqì ma? |
| Does it include the power supply? | 带电源吗？ | Dài diànyuán ma? |
| Can you send me the schematic and the pin constraint file? | 可以发一下原理图和引脚约束文件吗？ | Kěyǐ fā yíxià yuánlǐtú hé yǐnjiǎo yuēshù wénjiàn ma? |
| Can you run your test program for me? | 可以运行一下你们的测试程序吗？ | Kěyǐ yùnxíng yíxià nǐmen de cèshì chéngxù ma? |
| I want through-hole parts, not SMD. | 我要直插的，不要贴片的。 | Wǒ yào zhíchā de, bú yào tiēpiàn de. |
| Can I test it here? | 可以现场测试一下吗？ | Kěyǐ xiànchǎng cèshì yíxià ma? |
| How much? Can you go a bit lower? | 多少钱？能便宜一点吗？ | Duōshǎo qián? Néng piányi yìdiǎn ma? |
| If it is not in stock, does your Taobao shop have it? | 没有现货的话，你们淘宝店有吗？ | Méiyǒu xiànhuò de huà, nǐmen Táobǎo diàn yǒu ma? |
| Can I pay with Alipay? | 可以用支付宝吗？ | Kěyǐ yòng Zhīfùbǎo ma? |
| Can I add you on WeChat? | 可以加个微信吗？ | Kěyǐ jiā ge Wēixìn ma? |
| Can you give me a receipt? | 可以开收据吗？ | Kěyǐ kāi shōujù ma? |

## Sources

- [ALINX AC7K325B listing (FPGA Developer board catalog)](https://boards.fpgadeveloper.com/soms/AC7K325B): list price about $614, 2 GB of 64-bit DDR3
- [eBay: used XC7K480T board with 4 GB](https://www.ebay.com/itm/156930536107): about $72-95
- [Xilinx 7 series overview (DS180)](https://eng.auburn.edu/~nelson/courses/elec4200/FPGA/ds180_7Series_Overview.pdf): DSP and block RAM per chip
- [Wise USD to CNY converter](https://wise.com/us/currency-converter/usd-to-cny-rate): the exchange rate. Rates differ between sources
- [Raspberry Pi 5 prices after the April 2026 increase](https://liliputing.com/?p=198888)
- [Colorlight i5 module and board combo, about $50 (2021)](https://tomverbeure.github.io/2021/01/22/The-Colorlight-i5-as-FPGA-development-board.html)
