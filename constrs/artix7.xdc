# Artix-7 (xc7a100tcsg324-3) timing constraint for picorv32_axi (100 MHz target clock)
create_clock -period 10.000 -name sys_clk -waveform {0.000 5.000} [get_ports clk]
