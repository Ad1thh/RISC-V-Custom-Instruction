#!/usr/bin/env python3
"""Generate self-checking RV32I + custom ROR verification firmware (firmware.hex & test_ror.S)."""

from pathlib import Path

REG_NAMES = {i: f"x{i}" for i in range(32)}


def mask(val: int, bits: int) -> int:
    return val & ((1 << bits) - 1)


def enc_r(funct7: int, rs2: int, rs1: int, funct3: int, rd: int, opcode: int = 0x33) -> int:
    return (
        (mask(funct7, 7) << 25)
        | (mask(rs2, 5) << 20)
        | (mask(rs1, 5) << 15)
        | (mask(funct3, 3) << 12)
        | (mask(rd, 5) << 7)
        | mask(opcode, 7)
    )


def enc_i(imm: int, rs1: int, funct3: int, rd: int, opcode: int = 0x13) -> int:
    return (
        (mask(imm, 12) << 20)
        | (mask(rs1, 5) << 15)
        | (mask(funct3, 3) << 12)
        | (mask(rd, 5) << 7)
        | mask(opcode, 7)
    )


def enc_s(imm: int, rs2: int, rs1: int, funct3: int, opcode: int = 0x23) -> int:
    imm12 = mask(imm, 12)
    return (
        (((imm12 >> 5) & 0x7F) << 25)
        | (mask(rs2, 5) << 20)
        | (mask(rs1, 5) << 15)
        | (mask(funct3, 3) << 12)
        | ((imm12 & 0x1F) << 7)
        | mask(opcode, 7)
    )


def enc_b(offset: int, rs2: int, rs1: int, funct3: int, opcode: int = 0x63) -> int:
    assert offset % 2 == 0
    imm = mask(offset, 13)
    b12 = (imm >> 12) & 1
    b10_5 = (imm >> 5) & 0x3F
    b4_1 = (imm >> 1) & 0xF
    b11 = (imm >> 11) & 1
    return (
        (b12 << 31)
        | (b10_5 << 25)
        | (mask(rs2, 5) << 20)
        | (mask(rs1, 5) << 15)
        | (mask(funct3, 3) << 12)
        | (b4_1 << 8)
        | (b11 << 7)
        | mask(opcode, 7)
    )


def enc_u(imm20: int, rd: int, opcode: int = 0x37) -> int:
    return (mask(imm20, 20) << 12) | (mask(rd, 5) << 7) | mask(opcode, 7)


def enc_j(offset: int, rd: int, opcode: int = 0x6F) -> int:
    assert offset % 2 == 0
    imm = mask(offset, 21)
    b20 = (imm >> 20) & 1
    b10_1 = (imm >> 1) & 0x3FF
    b11 = (imm >> 11) & 1
    b19_12 = (imm >> 12) & 0xFF
    return (
        (b20 << 31)
        | (b10_1 << 21)
        | (b11 << 20)
        | (b19_12 << 12)
        | (mask(rd, 5) << 7)
        | mask(opcode, 7)
    )


def load_imm32(rd: int, val32: int) -> list[tuple[int, str]]:
    val32 &= 0xFFFFFFFF
    low12 = val32 & 0xFFF
    high20 = (val32 >> 12) & 0xFFFFF
    if low12 >= 0x800:
        high20 = (high20 + 1) & 0xFFFFF
        low12_signed = low12 - 0x1000
    else:
        low12_signed = low12

    if high20 == 0 and low12 < 0x800:
        return [(enc_i(low12_signed, 0, 0x0, rd), f"addi x{rd}, x0, {low12_signed}")]
    if low12 == 0:
        return [(enc_u(high20, rd), f"lui  x{rd}, 0x{high20:05x}")]
    return [
        (enc_u(high20, rd), f"lui  x{rd}, 0x{high20:05x}"),
        (enc_i(low12_signed, rd, 0x0, rd), f"addi x{rd}, x{rd}, {low12_signed}"),
    ]


class Program:
    def __init__(self) -> None:
        self.items: list[tuple[str, object]] = []
        self.labels: dict[str, int] = {}
        self.pc = 0

    def label(self, name: str) -> None:
        self.labels[name] = self.pc

    def add(self, word: int, asm: str) -> None:
        self.items.append(("insn", (self.pc, word, asm)))
        self.pc += 4

    def bne_label(self, rs1: int, rs2: int, target: str) -> None:
        self.items.append(("bne", (self.pc, rs1, rs2, target)))
        self.pc += 4

    def jal_label(self, rd: int, target: str) -> None:
        self.items.append(("jal", (self.pc, rd, target)))
        self.pc += 4

    def li(self, rd: int, val32: int) -> None:
        for w, asm in load_imm32(rd, val32):
            self.add(w, asm)

    def check_eq(self, got_reg: int, expected: int, tmp_reg: int = 31) -> None:
        self.li(tmp_reg, expected)
        self.bne_label(got_reg, tmp_reg, "fail")

    def build(self) -> list[tuple[int, int, str]]:
        out: list[tuple[int, int, str]] = []
        for kind, payload in self.items:
            if kind == "insn":
                out.append(payload)  # type: ignore[arg-type]
            elif kind == "bne":
                pc, rs1, rs2, target = payload  # type: ignore[misc]
                off = self.labels[target] - pc
                out.append((pc, enc_b(off, rs2, rs1, 0x1), f"bne  x{rs1}, x{rs2}, {target}"))
            elif kind == "jal":
                pc, rd, target = payload  # type: ignore[misc]
                off = self.labels[target] - pc
                out.append((pc, enc_j(off, rd), f"jal  x{rd}, {target}"))
        return out


def build_program() -> list[tuple[int, int, str]]:
    p = Program()

    # Baseline RV32I arithmetic and shift sanity checks
    p.li(1, 5)
    p.li(2, 7)
    p.add(enc_r(0x00, 2, 1, 0x0, 3), "add  x3, x1, x2")
    p.check_eq(3, 12)

    p.li(4, 1)
    p.li(5, 4)
    p.add(enc_r(0x00, 5, 4, 0x1, 6), "sll  x6, x4, x5")
    p.check_eq(6, 16)

    p.li(7, 32)
    p.li(8, 2)
    p.add(enc_r(0x00, 8, 7, 0x5, 9), "srl  x9, x7, x8")
    p.check_eq(9, 8)

    # Custom ROR test 1: 0x80000000 ror 4 == 0x08000000
    p.li(10, 0x80000000)
    p.li(11, 4)
    p.add(enc_r(0x21, 11, 10, 0x5, 12), "ror  x12, x10, x11")
    p.check_eq(12, 0x08000000)

    # Custom ROR test 2: 0x12345678 ror 8 == 0x78123456
    p.li(13, 0x12345678)
    p.li(14, 8)
    p.add(enc_r(0x21, 14, 13, 0x5, 15), "ror  x15, x13, x14")
    p.check_eq(15, 0x78123456)

    # Custom ROR test 3: shamt == 0 (0xDEADBEEF ror 0 == 0xDEADBEEF)
    p.li(16, 0xDEADBEEF)
    p.li(17, 0)
    p.add(enc_r(0x21, 17, 16, 0x5, 18), "ror  x18, x16, x17")
    p.check_eq(18, 0xDEADBEEF)

    # Custom ROR test 4: shamt modulo-32 masking (36 & 31 == 4; 0x0000000F ror 36 == 0xF0000000)
    p.li(19, 0x0000000F)
    p.li(20, 36)
    p.add(enc_r(0x21, 20, 19, 0x5, 21), "ror  x21, x19, x20")
    p.check_eq(21, 0xF0000000)

    # Custom ROR test 5: shamt == 31 (0x00000001 ror 31 == 0x00000002)
    p.li(22, 0x00000001)
    p.li(23, 31)
    p.add(enc_r(0x21, 23, 22, 0x5, 24), "ror  x24, x22, x23")
    p.check_eq(24, 0x00000002)

    # Custom ROR test 6: rd == x0 must remain zero
    p.add(enc_r(0x21, 11, 10, 0x5, 0), "ror  x0, x10, x11")
    p.check_eq(0, 0)

    # Print "PASS\n" to MMIO 0x10000000 and write 123456789 to 0x20000000
    p.li(28, 0x10000000)
    for ch in "PASS\n":
        p.li(29, ord(ch))
        p.add(enc_s(0, 29, 28, 0x2), "sw   x29, 0(x28)")

    p.li(28, 0x20000000)
    p.li(29, 123456789)
    p.add(enc_s(0, 29, 28, 0x2), "sw   x29, 0(x28)")
    p.add(0x00100073, "ebreak")

    p.label("fail")
    p.li(28, 0x10000000)
    for ch in "FAIL\n":
        p.li(29, ord(ch))
        p.add(enc_s(0, 29, 28, 0x2), "sw   x29, 0(x28)")
    p.add(0x00100073, "ebreak")

    return p.build()


def main() -> None:
    fw_dir = Path(__file__).resolve().parent
    insns = build_program()

    hex_lines = [f"{word:08x}" for _, word, _ in insns]
    (fw_dir / "firmware.hex").write_text("\n".join(hex_lines) + "\n", encoding="ascii")

    asm_lines = [
        "# Self-checking RV32I + custom ROR verification program",
        "# Generated by firmware/gen_firmware.py",
        "# Custom ROR encoding: funct7=0x21, funct3=0x5, opcode=0x33 (.insn r 0x33, 5, 0x21, rd, rs1, rs2)",
        "",
        ".section .text",
        ".globl _start",
        "_start:",
    ]
    for pc, word, asm in insns:
        asm_lines.append(f"    {asm:<28} # 0x{pc:04x}: {word:08x}")
    (fw_dir / "test_ror.S").write_text("\n".join(asm_lines) + "\n", encoding="ascii")
    print(f"Generated {len(insns)} instructions -> firmware.hex & test_ror.S")


if __name__ == "__main__":
    main()
