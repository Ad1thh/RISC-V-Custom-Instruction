# RISC-V Custom Instruction — Rotate Right (`ROR`) on PicoRV32

[![RTL Simulation](https://github.com/Ad1thh/RISC-V-Custom-Instruction/actions/workflows/sim.yml/badge.svg)](https://github.com/Ad1thh/RISC-V-Custom-Instruction/actions/workflows/sim.yml)

An RV32I RTL extension based on the **PicoRV32** processor core (`picorv32_axi` / `picorv32_core`) that adds a custom 32-bit circular **Rotate Right (`ror`)** instruction (`instr_ror`) in [rtl/picorv32.v](rtl/picorv32.v), verified with a self-checking AXI testbench ([tb/testbench.v](tb/testbench.v)) and AMD/Xilinx **Vivado** behavioral simulation (XSim) targeting Artix-7 (`xc7a100tcsg324-3`).

---

## Custom Instruction Specification (`ror`)

Unlike logical right shift (`srl`), which fills vacated upper bits with zeros, `ror` performs a 32-bit circular right rotation where bits shifted out of the LSB wrap around into the MSB.

```text
31        25 24    20 19    15 14  12 11     7 6       0
+-----------+--------+--------+------+--------+---------+
|  funct7   |  rs2   |  rs1   |funct3|   rd   | opcode  |
+-----------+--------+--------+------+--------+---------+
|  0100001  |  rs2   |  rs1   | 101  |   rd   | 0110011 |
|  (0x21)   | shamt  |  src   | (5)  |  dest  |  (OP)   |
+-----------+--------+--------+------+--------+---------+
```

| Field | Bits | Value | Description |
| :--- | :--- | :--- | :--- |
| `opcode` | `[6:0]` | `7'b0110011` (`0x33`) | Standard RISC-V R-type `OP` |
| `rd` | `[11:7]` | `0..31` | Destination register |
| `funct3` | `[14:12]` | `3'b101` (`0x5`) | Shared shift-right `funct3` (`srl`/`sra`) |
| `rs1` | `[19:15]` | `0..31` | Source operand to rotate |
| `rs2` | `[24:20]` | `0..31` | Register holding rotate amount (`rs2[4:0]`) |
| `funct7` | `[31:25]` | `7'b0100001` (`0x21`) | Distinguishes custom `ror` from `srl` (`0x00`) and `sra` (`0x20`) |

- **Assembly Syntax:** `ror rd, rs1, rs2`
- **Semantics:** `rd = (rs1 >> shamt) | (rs1 << ((32 - shamt) & 31))` where `shamt = rs2[4:0]`
- **Example Encoding:** `0x42B55633` → `ror x12, x10, x11` (`funct7=0x21`, `rs2=x11`, `rs1=x10`, `funct3=0x5`, `rd=x12`, `opcode=0x33`)

---

## RTL Implementation Summary

Changes in [rtl/picorv32.v](rtl/picorv32.v):
- **Decode (`instr_ror`):** Decodes `is_alu_reg_reg && funct3 == 3'b101 && funct7 == 7'b0100001`, resets `instr_ror` on `!resetn`, excludes `instr_ror` from `instr_trap`, and maps `"ror"` in `new_ascii_instr` for simulation trace visibility.
- **Single-Cycle ALU Execution (`alu_ror`):** Computes circular right rotation across `reg_op1` and `reg_op2[4:0]` (with explicit `shamt == 0` bypass) for both `TWO_CYCLE_ALU = 0` and `TWO_CYCLE_ALU = 1`, routing `alu_ror` to `alu_out` in `cpu_state_exec` regardless of `BARREL_SHIFTER`.

---

## Self-Checking Verification Firmware

The verification program in [firmware/test_ror.S](firmware/test_ror.S) and [firmware/firmware.hex](firmware/firmware.hex) is generated reproducibly by [firmware/gen_firmware.py](firmware/gen_firmware.py) (75 RV32I + `ror` instructions):

| Test Case | Instruction / Operation | Expected Result |
| :--- | :--- | :--- |
| Baseline `add` | `5 + 7` | `0x0000000C` |
| Baseline `sll` | `1 << 4` | `0x00000010` |
| Baseline `srl` | `32 >> 2` | `0x00000008` |
| `ror` MSB wrap | `0x80000000` ROR `4` | `0x08000000` |
| `ror` byte wrap | `0x12345678` ROR `8` | `0x78123456` |
| `ror` zero shift | `0xDEADBEEF` ROR `0` | `0xDEADBEEF` |
| `ror` mod-32 mask | `0x0000000F` ROR `36` (`shamt=4`) | `0xF0000000` |
| `ror` `shamt = 31` | `0x00000001` ROR `31` | `0x00000002` |
| `ror` to `x0` | `ror x0, x10, x11` | `0x00000000` |

On success, firmware prints `PASS` to UART MMIO (`0x1000_0000`), writes `123456789` to `0x2000_0000`, and executes `ebreak`:
```text
PASS
TRAP after 210 clock cycles
ALL TESTS PASSED.
```

---

## Simulation Waveforms

Waveforms are pre-configured in [testbench_behav.wcfg](testbench_behav.wcfg) under `/testbench/top/uut/picorv32_core` and `/testbench/top/mem`.

### Instruction Decode, Register File & Memory Contents

![Simulation Part 1 — Instruction Decode and Register File](Simulation_Part-1.png)

### CPU FSM States, ALU I/O & Writeback

![Simulation Part 2 — CPU FSM and ALU Datapath](Simulation_Part-2.png)

---

## Repository Structure

```text
RISC-V-Custom-Instruction/
├── .github/workflows/
│   └── sim.yml                   # CI workflow (firmware regeneration check + Icarus Verilog sim)
├── constrs/
│   └── artix7.xdc                # 100 MHz clock constraint for Artix-7 (xc7a100tcsg324-3)
├── firmware/
│   ├── firmware.hex              # Self-checking machine-code hex image (75 instructions)
│   ├── gen_firmware.py           # Reproducible Python assembler/hex generator
│   └── test_ror.S                # Annotated RV32I + ROR assembly source
├── rtl/
│   └── picorv32.v                # Modified PicoRV32 core with custom instr_ror support
├── scripts/
│   ├── create_project.tcl        # Vivado Tcl script to rebuild the project cleanly
│   ├── run_sim.sh                # Icarus Verilog (iverilog/vvp) CLI simulation script
│   └── run_xsim.ps1              # Vivado XSim (xvlog/xelab/xsim) PowerShell runner
├── tb/
│   └── testbench.v               # PicoRV32 AXI4-Lite self-checking testbench
├── RISCV_Custom_Instruction.xpr  # Vivado 2024.2+ project (Part: xc7a100tcsg324-3)
├── testbench_behav.wcfg          # Vivado XSim waveform configuration
├── Simulation_Part-1.png         # Waveform capture: instruction decode & cpuregs
├── Simulation_Part-2.png         # Waveform capture: FSM states, ALU I/O & writeback
├── LICENSE                       # ISC License
└── README.md                     # Project documentation
```

---

## How to Run Simulation

### Option 1: Vivado XSim CLI (Windows PowerShell)
```powershell
git clone https://github.com/Ad1thh/RISC-V-Custom-Instruction.git
cd RISC-V-Custom-Instruction
.\scripts\run_xsim.ps1
```
*(Pass `-VivadoBin "C:\path\to\Vivado\bin"` if Vivado is installed in another location, or `-Gui` to inspect waveforms in XSim with `testbench_behav.wcfg`.)*

### Option 2: Vivado GUI (`2024.2+`)
1. Open `RISCV_Custom_Instruction.xpr` directly in Vivado (or run `vivado -mode batch -source scripts/create_project.tcl`).
2. Click **Flow Navigator → Simulation → Run Behavioral Simulation**.

### Option 3: Icarus Verilog (Linux / macOS / CI)
```bash
bash scripts/run_sim.sh
```

### Regenerating Firmware Hex
```bash
python3 firmware/gen_firmware.py
```

---

## Author & Acknowledgments

- **Author:** Adithyan B ([@Ad1thh](https://github.com/Ad1thh))
- **Base Core:** Built on [YosysHQ PicoRV32](https://github.com/YosysHQ/picorv32).
- **License:** Released under the [ISC License](LICENSE).
