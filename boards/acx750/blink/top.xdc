# Pins from ACX750_CB_PIN.xdc, as quoted by github.com/1404496757-dby/FPGA-learn (constraints/acx750.xdc)
set_property PACKAGE_PIN W19 [get_ports clk]
set_property PACKAGE_PIN U22 [get_ports {led[0]}]
set_property PACKAGE_PIN V22 [get_ports {led[1]}]
set_property IOSTANDARD LVCMOS33 [get_ports clk]
set_property IOSTANDARD LVCMOS33 [get_ports {led[0]}]
set_property IOSTANDARD LVCMOS33 [get_ports {led[1]}]
create_clock -period 20.000 [get_ports clk]
