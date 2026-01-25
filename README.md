# RISC-V Core Extension with Custom Rotate Instruction

## Project Description
This project extends a baseline RV32I RISC-V processor core by adding a custom rotate instruction implemented at the RTL level. The instruction performs bitwise circular shifts on 32-bit registers, enabling efficient implementation of cryptographic, DSP, and bit-manipulation algorithms that are inefficient using standard shift instructions.

The design includes instruction decode modification, ALU datapath integration, and verification using a Verilog testbench.

---

## Custom Rotate Instruction

### Description
The custom instruction performs a 32-bit circular rotate operation. Unlike logical shifts that discard shifted bits, the rotate operation wraps the shifted-out bits back into the opposite end.

**Example:**
- **Rotate Right**: bits shifted out from LSB re-enter at MSB.

### Features
- ✅ 32-bit rotate operation (single cycle)
- ✅ Integrated into ALU datapath
- ✅ Uses RISC-V custom opcode space (`CUSTOM-0`)
- ✅ Reduces instruction count versus software implementation
- ✅ Suitable for cryptography and low-level bit manipulation

---

## How to Simulate / Use

### Steps

#### 1. Clone the repository
```bash
git clone https://github.com/Ad1thh/RISCV_Custom_Instruction.git
cd RISCV_Custom_Instruction
```

#### 2. Open in Vivado
- **Vivado version**: 2024.2 or later
- Open the project file `RISCV_Custom_Instruction.xpr` or add all RTL source files manually

#### 3. Run simulation
- Set the top module and testbench
- Run behavioral simulation
- Verify correct register writeback and waveform behavior

#### 4. Using the Instruction
The rotate instruction is encoded using a custom RISC-V opcode and tested through a Verilog testbench by driving the instruction fields and observing the output register values.

---

## Prerequisites

- ✅ Vivado 2024.2 or later
- ✅ Verilog HDL
- ✅ Basic understanding of RISC-V ISA
- ✅ (Optional) GTKWave for waveform analysis

---

## Project Structure

```
RISCV_Custom_Instruction/
├── firmware/              # Firmware hex files for simulation
├── RISCV_Custom_Instruction.xpr  # Vivado project file
├── testbench_behav.wcfg   # Waveform configuration
├── Simulation_Part-1.png  # Simulation screenshot 1
├── Simulation_Part-2.png  # Simulation screenshot 2
└── README.md              # This file
```

---

## Simulation Screenshots

The project includes simulation screenshots demonstrating the custom rotate instruction in action:
- `Simulation_Part-1.png` - Initial simulation waveforms
- `Simulation_Part-2.png` - Detailed instruction execution

---

## Author

**Adithyan B**  
GitHub: [@Ad1thh](https://github.com/Ad1thh)

---

## License

This project is open-source and available for educational and research purposes.

---

## Acknowledgments

Based on the PicoRV32 RISC-V core implementation.
