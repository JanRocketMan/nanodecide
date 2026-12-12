# Plan

## One week in Shenzhen

By the end of the week, a tiny same-architecture debug model runs end to end on an open-toolchain board, and one layer of the 0.8B model runs on the Kintex-7, timed against the estimate

- [ ] **Before the flight:** set up the toolchain on the Mac and the Linux server, as in [Board test](06-board-test.md). Export the 0.8B model and a tiny same-architecture config, and write a NumPy MXINT8 golden reference
- [ ] **Day 1, Huaqiangbei (华强北):** buy the boards and tools from [Market day](05-market.md), and test each board at the stall as in [Board test](06-board-test.md). Blink an LED with openXC7 on the i9+ and on the Kintex-7
- [ ] **Day 2, the MAC:** one processing element, then a 4×4 weight-stationary MXINT8 array, bit-exact against NumPy
- [ ] **Day 3, talk to it:** scratchpad, sequencer and a host link (UART first, then gigabit Ethernet with LiteEth). The laptop sends a matrix and gets the product back
- [ ] **Day 4, vector unit:** requantize, RMSNorm, lookup-table softmax, activation, and the Gated DeltaNet scan. One layer bit-exact in simulation
- [ ] **Day 5, first decision:** the tiny debug model on the i9+. A prompt goes in, option probabilities come out
- [ ] **Day 6, measure:** port the array to the Kintex-7 and run one 0.8B layer with weights streamed from DDR3. Plot cycles against prompt length, and prefill vs decode
- [ ] **Day 7, plan the board:** draft the KiCad schematic, pick parts from the JLCPCB library, and buy spare chips and connectors. JLCPCB is in Shenzhen, so an early order may arrive before you leave

## After you leave

The next year goes from the full 0.8B model, to the 4B Decider Flash on the biggest FPGA, to a decision from your own silicon

1. **Month 1, the flagship run:** the full 0.8B model end to end on the Kintex-7, with decisions that match PyTorch. Then the MXFP8 processing element
2. **Months 1-2, PCB rev A:** lay out the Kintex-7 carrier board in KiCad. Order from JLCPCB with assembly by uploading Gerbers, the BOM and the placement file. Order five boards, have two assembled
3. **Months 2-3, bring-up:** power rails first, then the JTAG ID, flash, and a memory test. Run the 0.8B model on your own board
4. **Months 3-5, exhibit modules:** the tensor core module first, as one PE board and then the 2×2 array. Then the exp module, then the FMA module. Each one plugs into the Kintex-7 and checks its results against the FPGA
5. **Months 3-4, silicon:** harden the processing-element array as a Tiny Tapeout tile, at about €70 per tile. Manufacturing takes six to nine months, with up to a year to delivery
6. **Later, rev B:** mount your chip on your board, with the FPGA as glue. Distill your own 0.8B model from Clef-flash
7. **Months 4-6, the 4B run:** Decider Flash v1.3, text-only, at 4 bits on the largest board you can get: a Kintex-7 480T with the open flow, or a second-hand Virtex UltraScale+ with paid Vivado. Match Perplexity's reference probabilities
8. **Months 6-12, your chip:** tape out the compute tile on GF180MCU through wafer.space. Mount it on the carrier board, with the FPGA streaming weights from DDR, and run the 4B model on it
