# RISC-V Custom Instruction — Rotate Right (`ROR`) on PicoRV32

An RV32I RTL extension based on the **PicoRV32** processor core (`picorv32_axi` / `picorv32_core`) that adds a custom 32-bit circular **Rotate Right (`ror`)** instruction (`instr_ror`) and verifies execution using AMD/Xilinx **Vivado 2024.2** behavioral simulation (XSim) targeting an Artix-7 device (`xc7a100tcsg324-3`).

> [!NOTE]
> **Missing RTL & Testbench Dependency:** [RISCV_Custom_Instruction.xpr](RISCV_Custom_Instruction.xpr) currently references `../picorv32-main/picorv32.v` and `../picorv32-main/testbench.v` outside this repository directory. Those modified Verilog source files are not yet committed here and must be present at that relative path (or moved into the repo) before running simulation from a fresh clone.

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
- **Example Encoding (`firmware/firmware.hex`):** `0x4220D1B3` → `ror x3, x1, x2` (`funct7=0x21`, `rs2=x2`, `rs1=x1`, `funct3=0x5`, `rd=x3`, `opcode=0x33`)

---

## Test Firmware

### Committed Hex File (`firmware/firmware.hex`)

| Word Index | Machine Code | Decoded Instruction | Notes |
| :---: | :---: | :--- | :--- |
| `0` | `80000093` | `addi x1, x0, -2048` | Loads `0xFFFFF800` into `x1` |
| `1` | `00400113` | `addi x2, x0, 4` | Loads shift amount `4` into `x2` |
| `2` | `4220D1B3` | `ror x3, x1, x2` | Custom rotate-right instruction |
| `3` | `00000013` | `nop` (`addi x0, x0, 0`) | Pipeline padding |
| `4` | `0000006F` | `jal x0, 0` | Halt loop |

### Waveform Verification Program (`mem/memory[0..12]`)

The simulation captures (`Simulation_Part-1.png` and `Simulation_Part-2.png`) execute a 13-instruction sequence comparing baseline RV32I operations (`add`, `sll`, `srl`) with `ror`:

| Word Index | Machine Code | Decoded Instruction | Observed Register Writeback |
| :---: | :---: | :--- | :--- |
| `0` | `00500093` | `addi x1, x0, 5` | `x1 = 0x00000005` (`5`) |
| `1` | `00700113` | `addi x2, x0, 7` | `x2 = 0x00000007` (`7`) |
| `2` | `002081b3` | `add x3, x1, x2` | `x3 = 0x0000000C` (`12`) |
| `3` | `00100213` | `addi x4, x0, 1` | `x4 = 0x00000001` (`1`) |
| `4` | `00400293` | `addi x5, x0, 4` | `x5 = 0x00000004` (`4`) |
| `5` | `00521333` | `sll x6, x4, x5` | `x6 = 0x00000010` (`16`) |
| `6` | `02000393` | `addi x7, x0, 32` | `x7 = 0x00000020` (`32`) |
| `7` | `00200413` | `addi x8, x0, 2` | `x8 = 0x00000002` (`2`) |
| `8` | `0083d4b3` | `srl x9, x7, x8` | `x9 = 0x00000008` (`8`) |
| `9` | `80000537` | `lui x10, 0x80000` | `x10 = 0x80000000` |
| `10` | `00400593` | `addi x11, x0, 4` | `x11 = 0x00000004` (`4`) |
| `11` | `42b5d633` | `ror x12, x11, x11` | `instr_ror` asserted; `x12 = 0x00800000` in waveform |
| `12` | `0000006f` | `jal x0, 0` | Halt loop |

---

## Simulation Waveforms

Waveforms are pre-configured in [testbench_behav.wcfg](testbench_behav.wcfg) under hierarchy `/testbench/top/uut/picorv32_core` and `/testbench/top/mem`.

### Instruction Decode, Register File & Memory Contents

Shows instruction fetch over AXI (`mem_axi_rdata`), `mem/memory[0..12]`, decode strobes (`instr_sll`, `instr_srl`, `instr_ror`), and resulting `cpuregs` values:

![Simulation Part 1 — Instruction Decode and Register File](Simulation_Part-1.png)

### CPU FSM States, ALU I/O & Writeback

Shows `clk`, `resetn`, `cpu_state[7:0]` (`FETCH = 0x40`, `DECODE/LD_RS1 = 0x20`, `EXECUTE = 0x08`, `SHIFT = 0x04`), `reg_op1`, `reg_op2`, `alu_out`, `cpuregs_rs1`, `cpuregs_rs2`, `cpuregs_write`, and `cpuregs_wrdata`:

![Simulation Part 2 — CPU FSM and ALU Datapath](Simulation_Part-2.png)

---

## Repository Structure

```text
RISC-V-Custom-Instruction/
├── firmware/
│   └── firmware.hex              # Machine-code test program (5 instructions)
├── RISCV_Custom_Instruction.xpr  # AMD/Xilinx Vivado 2024.2 project (Part: xc7a100tcsg324-3)
├── testbench_behav.wcfg          # Vivado XSim waveform configuration
├── Simulation_Part-1.png         # Waveform capture: instructions, decode flags & cpuregs
├── Simulation_Part-2.png         # Waveform capture: FSM states, ALU I/O & writeback
├── .gitignore                    # Ignores Vivado build/sim caches while tracking HDL/hex/wcfg
├── GITHUB_SETUP_GUIDE.md         # Initial repository push guide
└── README.md                     # Project documentation
```

External files currently referenced by `RISCV_Custom_Instruction.xpr` (not yet in this repo):
- `../picorv32-main/picorv32.v`
- `../picorv32-main/testbench.v`

---

## How to Run Simulation (Vivado)

### Prerequisites
- **AMD/Xilinx Vivado:** `2024.2` or later (XSim)
- **Modified PicoRV32 Sources:** `picorv32.v` and `testbench.v` containing the `instr_ror` decode/ALU extension and AXI testbench wrapper (`testbench` → `top` → `uut` + `mem`)

### Steps
1. Clone this repository:
   ```bash
   git clone https://github.com/Ad1thh/RISC-V-Custom-Instruction.git
   cd RISC-V-Custom-Instruction
   ```
2. Place `picorv32.v` and `testbench.v` in `../picorv32-main/` relative to the repository root (or add them inside the repo and update the source paths in `RISCV_Custom_Instruction.xpr`).
3. Open `RISCV_Custom_Instruction.xpr` in Vivado `2024.2+`.
4. Ensure `testbench` is set as the top module for `sim_1`, and load `testbench_behav.wcfg` if not attached automatically.
5. Run **Flow Navigator → Simulation → Run Behavioral Simulation** and verify `instr_ror`, `alu_out`, and `cpuregs` transitions.

---

## Author & Acknowledgments

- **Author:** Adithyan B ([@Ad1thh](https://github.com/Ad1thh))
- **Base Core:** Built on [YosysHQ PicoRV32](https://github.com/YosysHQ/picorv32).
- **License:** No `LICENSE` file is currently included in this repository (upstream PicoRV32 is released under the ISC License).
