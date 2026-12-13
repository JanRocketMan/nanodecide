#!/usr/bin/env bash
# Checks that the Mac is ready for market day: tools, programmer cables, chip IDs,
# and two full builds with the openXC7 binary package (i9+ and Kintex-7 325T).
# Run it from the project folder:  bash guides/macos-check.sh
# It writes mac-check.log in the project folder. Send that file.
set -u
R=$PWD
exec > >(tee "$R/mac-check.log") 2>&1
export PATH="$PATH:$R/tools/openxc7/bin:$R/tools/oss-cad-suite/bin"
XRAY=$R/tools/openxc7/share/nextpnr/external/prjxray-db
WORK=$(mktemp -d)
FAILS=0

check() {
    echo
    echo "== $1"
    if bash -c "$2"; then echo "PASS: $1"; else echo "FAIL: $1"; FAILS=$((FAILS + 1)); fi
}

echo "macOS $(sw_vers -productVersion 2>/dev/null), $(uname -m), $(date)"
echo "Project: $R"

check "yosys" "yosys -V"
check "nextpnr-xilinx" "nextpnr-xilinx --version"
check "fasm2frames and xc7frames2bit" "command -v fasm2frames && command -v xc7frames2bit"
check "openFPGALoader" "openFPGALoader --Version"
check "verilator" "verilator --version"
check "cocotb in the project venv" "uv run cocotb-config --version"
check "cables ft2232 and cmsisdap" \
    "openFPGALoader --list-cables | grep -E '^ft2232 ' && openFPGALoader --list-cables | grep -E '^cmsisdap '"
check "chip IDs xc7a50t, xc7k325t, xc7k420t, xc7k480t" \
    "openFPGALoader --list-fpga | grep -E ' (xc7a50t|xc7k325t|xc7k420t|xc7k480t) ' && \
     [ \$(openFPGALoader --list-fpga | grep -cE ' (xc7a50t|xc7k325t|xc7k420t|xc7k480t) ') -eq 4 ]"
check "prjxray databases for the parts" \
    "ls -d $XRAY/artix7/xc7a50tfgg484-1 $XRAY/kintex7/xc7k325tffg676-1 $XRAY/kintex7/xc7k325tffg900-2"

# A blinky with test pins: the bitstreams prove the flow only. Do not program them
printf 'module blinky(input wire clk, output wire led);\n reg [24:0] c = 0;\n always @(posedge clk) c <= c + 1;\n assign led = c[24];\nendmodule\n' \
    > "$WORK/blinky.v"

# Colorlight i9+: XC7A50T, package FGG484. Test pins K4 (clk) and L16 (led)
mkdir -p "$WORK/i9"
printf 'set_property LOC K4 [get_ports clk]\nset_property IOSTANDARD LVCMOS33 [get_ports clk]\nset_property LOC L16 [get_ports led]\nset_property IOSTANDARD LVCMOS33 [get_ports led]\n' \
    > "$WORK/i9/blinky.xdc"
check "i9+ build (xc7a50tfgg484-1)" "cd $WORK/i9 && \
    yosys -q -p 'synth_xilinx -flatten -abc9 -arch xc7 -top blinky; write_json blinky.json' ../blinky.v && \
    nextpnr-xilinx --device xc7a50tfgg484-1 -o xdc=blinky.xdc -o fasm=blinky.fasm --json blinky.json > pnr.log 2>&1 && \
    fasm2frames --part xc7a50tfgg484-1 --db-root $XRAY/artix7 blinky.fasm > blinky.frames && \
    xc7frames2bit --part_file $XRAY/artix7/xc7a50tfgg484-1/part.yaml --part_name xc7a50tfgg484-1 \
        --frm_file blinky.frames --output_file blinky.bit && \
    ls -l blinky.bit || { tail -20 pnr.log; false; }"

# Kintex-7 325T backup build: XC7K325T, package FFG676. Test pins F22 (clk) and J26 (led)
mkdir -p "$WORK/k7"
printf 'set_property LOC F22 [get_ports clk]\nset_property IOSTANDARD LVCMOS33 [get_ports clk]\nset_property LOC J26 [get_ports led]\nset_property IOSTANDARD LVCMOS33 [get_ports led]\n' \
    > "$WORK/k7/blinky.xdc"
check "Kintex-7 325T build (xc7k325tffg676-1)" "cd $WORK/k7 && \
    yosys -q -p 'synth_xilinx -flatten -abc9 -arch xc7 -top blinky; write_json blinky.json' ../blinky.v && \
    nextpnr-xilinx --device xc7k325tffg676-1 -o xdc=blinky.xdc -o fasm=blinky.fasm --json blinky.json > pnr.log 2>&1 && \
    fasm2frames --part xc7k325tffg676-1 --db-root $XRAY/kintex7 blinky.fasm > blinky.frames && \
    xc7frames2bit --part_file $XRAY/kintex7/xc7k325tffg676-1/part.yaml --part_name xc7k325tffg676-1 \
        --frm_file blinky.frames --output_file blinky.bit && \
    ls -l blinky.bit || { tail -20 pnr.log; false; }"

echo
echo "Build files: $WORK"
echo "Result: $FAILS failed"
echo "Log: $R/mac-check.log"
