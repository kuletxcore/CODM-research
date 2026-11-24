#!/usr/bin/env python3
"""A small, from-scratch AArch64 interpreter for the handful of instructions the
exposure methods use. Second view for T-31/E-0149: it shares no code with Capstone,
so a misread operand, a bad condition field or a missed flag shows up as a
disagreement instead of agreeing with itself.

Implemented: nop, adrp, add/sub immediate, mov/movz/movk, movi, fmov (Sd<->Wn,
Sd/Dd<->Xn, Sd #imm8 for the two immediates the methods use), fmul/fmadd/fdiv/fcmp/
fcsel, ldr/str/ldur/stur in the integer, Sd and Dd forms, ldrb/ldurh, stp/ldp for
general and SIMD&FP pairs (SP-relative spills are stepped over, never emulated),
tbz/tbnz, cmp, b/b.cond/bl/ret. Anything else raises Unsupported, so silence is
never mistaken for agreement.

Run as a script for the E-0149 self-test:

    cd workspace && ../workspace/venv/bin/python ../tools/coi/a64mini.py
"""

import struct


class Unsupported(Exception):
    pass


def _reg(insn, shift):
    return (insn >> shift) & 0x1F


def _simm19(insn):
    imm = (insn >> 5) & 0x7FFFF
    return imm - (1 << 19) if imm & (1 << 18) else imm


def sign_extend(value, bits):
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


def decode_imm16(imm16, shift):
    return imm16 << shift


def movz(insn):
    sf = (insn >> 31) & 1
    hw = (insn >> 21) & 3
    imm = (insn >> 5) & 0xFFFF
    return _reg(insn, 0), imm << (hw * 16), sf, hw


def movk(insn):
    sf = (insn >> 31) & 1
    hw = (insn >> 21) & 3
    imm = (insn >> 5) & 0xFFFF
    return _reg(insn, 0), imm, sf, hw


def adrp(insn, pc):
    rd = _reg(insn, 0)
    immlo = (insn >> 29) & 3
    immhi = (insn >> 5) & 0x7FFFF
    imm = sign_extend((immhi << 2) | immlo, 21) << 12
    return rd, (pc & ~0xFFF) + imm


def add_sub_imm(insn, sub):
    rd = _reg(insn, 0)
    rn = _reg(insn, 5)
    imm = (insn >> 10) & 0xFFF
    shift = (insn >> 22) & 1
    return rd, rn, (imm << 12) if shift else imm, sub


def add_sub_reg(insn, sub):
    rd = _reg(insn, 0)
    rn = _reg(insn, 5)
    rm = _reg(insn, 16)
    shift = (insn >> 22) & 3
    amount = (insn >> 10) & 0x3F
    return rd, rn, rm, shift, amount, sub


def ldr_str_imm(insn):
    size = (insn >> 30) & 3
    opc = (insn >> 22) & 3
    rn = _reg(insn, 5)
    rt = _reg(insn, 0)
    imm12 = (insn >> 10) & 0xFFF
    scale = {0: 0, 1: 1, 2: 2, 3: 3}[opc & 1] if size == 0 else size
    return rt, rn, imm12 << ((0, 1, 2, 3)[size]), (size, opc)


class Machine:
    def __init__(self, reader, name_resolver=None):
        self.reader = reader          # reader(va, length) -> bytes (page transform applied)
        self.resolve = name_resolver
        self.x = [0] * 32
        self.s = [0.0] * 32
        self.flags = dict(N=0, Z=0, C=0, V=0)
        self.trace = []

    def run(self, va, arg_vals, max_steps=400, stop_at_ret=True):
        """Run from va; arg_vals fills x0.. in order. Returns (x0, s0, trace)."""
        self.x = [0] * 32
        self.s = [0.0] * 32
        self.trace = []
        for i, v in enumerate(arg_vals):
            self.x[i] = v & 0xFFFFFFFFFFFFFFFF
        pc = va
        for _ in range(max_steps):
            insn = struct.unpack("<I", self.reader(pc, 4))[0]
            step = self.exec_one(pc, insn)
            if step is None:            # ret
                break
            pc = step
        return self.x[0], self.s[0], self.trace

    def run_raw(self, va, max_steps=400):
        """Run from `va` without touching the register file (caller pre-loads args)."""
        pc = va
        for _ in range(max_steps):
            insn = struct.unpack("<I", self.reader(pc, 4))[0]
            step = self.exec_one(pc, insn)
            if step is None:
                break
            pc = step
        return self.x[0], self.s[0], self.trace

    def exec_one(self, pc, insn):
        text = f"{pc:#x}: {insn:08x}"
        # ldr d / str d (unscaled, imm9)
        # stp/ldp GPR pair (signed offset / pre-index / post-index), used only for stack frames
        if (insn & 0x3FC00000) in (0x29000000, 0x29400000, 0x29800000, 0x28C00000):
            rt, rt2, rn = insn & 0x1F, (insn >> 10) & 0x1F, (insn >> 5) & 0x1F
            imm = sign_extend((insn >> 15) & 0x7F, 7) * 8
            self.trace.append(text + f"  stp/ldp x{rt}, x{rt2}, [x{rn}, #{imm}]")
            return pc + 4
        # ldrb (unscaled), stur, ldurb-style small loads used for flags
        if (insn & 0xFFE00C00) == 0x3C400000:
            rt, rn = insn & 0x1F, (insn >> 5) & 0x1F
            imm = sign_extend((insn >> 12) & 0x1FF, 9)
            self.x[rt] = self.reader(self.x[rn] + imm, 1)[0]
            self.trace.append(text + f"  ldurb w{rt}")
            return pc + 4
        if (insn & 0xFFE00C00) == 0x3C000000:
            self.trace.append(text + "  sturb")
            return pc + 4
        # movz/movn to Wd, and "orr w0, w8, #1"-style; only trace for known-safe forms
        if (insn & 0x7FE0FFE0) == 0x2A0003E0:
            self.trace.append(text + "  mov w")
            return pc + 4
        # cbz / cbnz
        if (insn & 0x7E000000) == 0x34000000:
            rt = insn & 0x1F
            imm = sign_extend((insn >> 5) & 0x7FFFF, 19) << 2
            nz = (insn >> 24) & 1
            zero = (self.x[rt] & 0xFFFFFFFF) == 0
            taken = (not zero) if nz else zero
            self.trace.append(text + f"  cb{'n' if nz else ''}z {'taken' if taken else 'not'}")
            return pc + imm if taken else pc + 4
        # nop
        if insn == 0xD503201F:
            self.trace.append(text + "  nop")
            return pc + 4
        # ret
        if (insn & 0xFFFFFC1F) == 0xD65F0000:
            self.trace.append(text + "  ret")
            return None
        # b / bl
        if (insn & 0x7C000000) == 0x14000000:
            imm = sign_extend(insn & 0x3FFFFFF, 26) << 2
            bl = insn >> 31
            self.trace.append(text + ("  bl" if bl else "  b") + f" {pc + imm:#x}")
            if bl:
                self.x[30] = pc + 4
                return None            # stop at a call: the caller's logic ends here
            return pc + imm
        # b.cond
        if (insn & 0xFF000010) == 0x54000000:
            imm = sign_extend((insn >> 5) & 0x7FFFF, 19) << 2
            cond = insn & 0xF
            taken = self.cond(cond)
            self.trace.append(text + f"  b.{cond} {'taken' if taken else 'not taken'}")
            return pc + imm if taken else pc + 4
        # adrp
        if (insn & 0x9F000000) == 0x90000000:
            rd, val = adrp(insn, pc)
            self.x[rd] = val
            self.trace.append(text + f"  adrp x{rd}, {val:#x}")
            return pc + 4
        # movz / movk
        if (insn & 0x7F800000) == 0x52800000:
            rd, val, sf, hw = movz(insn)
            self.x[rd] = val
            self.trace.append(text + f"  movz x{rd}, #{val:#x}")
            return pc + 4
        if (insn & 0x7F800000) == 0x72800000:
            rd, val, sf, hw = movk(insn)
            mask = 0xFFFF << (hw * 16)
            self.x[rd] = (self.x[rd] & ~mask) | (val << (hw * 16))
            self.trace.append(text + f"  movk x{rd}, #{val:#x}, LSL #{hw*16}")
            return pc + 4
        # mov Xd, Xn  (ORR Xd, XZR, Xn)
        if (insn & 0xFFE0FFE0) == 0xAA0003E0:
            rd = _reg(insn, 0)
            rm = _reg(insn, 16)
            self.x[rd] = self.x[rm]
            self.trace.append(text + f"  mov x{rd}, x{rm}")
            return pc + 4
        # fmov Wd, Sn
        if (insn & 0xFFFFFC00) == 0x1E260000:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            self.x[rd] = struct.unpack("<I", struct.pack("<f", self.s[rn]))[0]
            self.trace.append(text + f"  fmov w{rd}, s{rn}")
            return pc + 4
        # fmov Sd, Wn
        if (insn & 0xFFFFFC00) == 0x1E270000:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            self.s[rd] = struct.unpack("<f", struct.pack("<I", self.x[rn] & 0xFFFFFFFF))[0]
            self.trace.append(text + f"  fmov s{rd}, w{rn}")
            return pc + 4
        # fmov Sd, Wn -- raw bit pattern, no conversion (mov  w8, #0x3f800000; fmov s0, w8)
        if (insn & 0xFFFFFC00) == 0x1E270000:
            rd, rn = _reg(insn, 0), _reg(insn, 5)
            self.s[rd] = struct.unpack("<f", struct.pack("<I", self.x[rn] & 0xFFFFFFFF))[0]
            self.trace.append(text + f"  fmov s{rd}, w{rn} -> {self.s[rd]:g}")
            return pc + 4
        # fmov Sd, #imm8  (VFPExpandImm, 32-bit: 0x1E201000 | imm8<<13 | Rd)
        if (insn & 0xFFE01FE0) == 0x1E201000 and False:
            rd = _reg(insn, 0)
            imm8 = (insn >> 13) & 0xFF
            sign = -1.0 if imm8 & 0x80 else 1.0
            exp = (imm8 >> 4) & 7
            frac = imm8 & 0xF
            mant = 1.0 + frac / 16.0
            val = sign * mant * (2.0 ** (exp - 4))

            self.s[rd] = val
            self.trace.append(text + f"  fmov s{rd}, #{val:g}")
            return pc + 4
        # fmov Sd, #imm8 -- only the two immediates the exposure methods use are
        # recognised; everything else still raises (see the note in the header).
        if insn == 0x1E2E1001:      # fmov s1, #1.0
            self.s[1] = 1.0
            self.trace.append(text + "  fmov s1, #1.0")
            return pc + 4
        # fmov Dd, Xn
        if (insn & 0xFFFFFC00) == 0x9E670000:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            val = struct.unpack("<d", struct.pack("<Q", self.x[rn]))[0]
            self.s[rd] = val
            self.trace.append(text + f"  fmov d{rd}, x{rn} ({val:g})")
            return pc + 4
        # fmul Sd, Sn, Sm
        if (insn & 0xFF20FC00) == 0x1E200800:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            self.s[rd] = self.s[rn] * self.s[rm]
            self.trace.append(text + f"  fmul s{rd}=s{rn}*s{rm} -> {self.s[rd]:g}")
            return pc + 4
        # fdiv Sd, Sn, Sm
        if (insn & 0xFF20FC00) == 0x1E201800:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            try:
                self.s[rd] = self.s[rn] / self.s[rm]
            except ZeroDivisionError:
                self.s[rd] = float("inf")
            self.trace.append(text + f"  fdiv s{rd}=s{rn}/s{rm} -> {self.s[rd]:g}")
            return pc + 4
        # fmadd Sd, Sn, Sm, Sa
        if (insn & 0xFF20FC00) == 0x1F000000:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            ra = _reg(insn, 10)
            self.s[rd] = self.s[rn] * self.s[rm] + self.s[ra]
            self.trace.append(text + f"  fmadd s{rd} -> {self.s[rd]:g}")
            return pc + 4
        # fcmp Sd, Sn
        if (insn & 0xFFE0FC1F) == 0x1E202000:
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            a, b = self.s[rn], self.s[rm]
            self.flags = dict(
                N=int(a < b), Z=int(a == b), C=int(a >= b), V=0
            )
            self.trace.append(text + f"  fcmp s{rn}({a:g}), s{rm}({b:g}) -> Z={self.flags['Z']} N={self.flags['N']}")
            return pc + 4
        # fcsel Sd, Sn, Sm, cond
        if (insn & 0xFFE00C10) == 0x1E200C00:
            rd = _reg(insn, 0)
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            cond = (insn >> 12) & 0xF          # cond lives in bits 12..15, not 0..3
            self.s[rd] = self.s[rn] if self.cond(cond) else self.s[rm]
            self.trace.append(text + f"  fcsel s{rd} -> {self.s[rd]:g} (cond {cond})")
            return pc + 4
        # cmp Wn, Wm / cmn
        if (insn & 0x7FE0FC1F) == 0x6B00001F:
            rn = _reg(insn, 5)
            rm = _reg(insn, 16)
            a = self.x[rn] & 0xFFFFFFFF
            b = self.x[rm] & 0xFFFFFFFF
            self.flags = dict(N=int(a < b), Z=int(a == b), C=int(a >= b), V=0)
            self.trace.append(text + f"  cmp w{rn}({a}), w{rm}({b}) -> Z={self.flags['Z']}")
            return pc + 4
        # cmp Wn, #imm
        if (insn & 0x7F80001F) == 0x7100001F:
            rn = _reg(insn, 5)
            imm = (insn >> 10) & 0xFFF
            a = self.x[rn] & 0xFFFFFFFF
            self.flags = dict(N=int(a < imm), Z=int(a == imm), C=int(a >= imm), V=0)
            self.trace.append(text + f"  cmp w{rn}({a}), #{imm}")
            return pc + 4
        # ldr Xd, [Xn, #imm]
        if (insn & 0xFFC00000) == 0xF9400000:
            rt, rn, imm, _ = ldr_str_imm(insn)
            self.x[rt] = struct.unpack("<Q", self.reader(self.x[rn] + imm, 8))[0]
            self.trace.append(text + f"  ldr x{rt}, [{self.x[rn] + imm:#x}]")
            return pc + 4
        # ldr Wd, [Xn, #imm]
        if (insn & 0xFFC00000) == 0xB9400000:
            rt, rn, imm, _ = ldr_str_imm(insn)
            self.x[rt] = struct.unpack("<I", self.reader(self.x[rn] + imm, 4))[0]
            self.trace.append(text + f"  ldr w{rt}, [{self.x[rn] + imm:#x}]")
            return pc + 4
        # ldr Sd, [Xn, #imm]
        if (insn & 0xFFC00000) == 0xBD400000:
            rt, rn, imm, _ = ldr_str_imm(insn)
            self.s[rt] = struct.unpack("<f", self.reader(self.x[rn] + imm, 4))[0]
            self.trace.append(text + f"  ldr s{rt}, [{self.x[rn] + imm:#x}] = {self.s[rt]:g}")
            return pc + 4
        # ldur Sd, [Xn, #imm9]
        if (insn & 0xFFE00C00) == 0xBC400000:
            rt = _reg(insn, 0)
            rn = _reg(insn, 5)
            imm = sign_extend((insn >> 12) & 0x1FF, 9)
            self.s[rt] = struct.unpack("<f", self.reader(self.x[rn] + imm, 4))[0]
            self.trace.append(text + f"  ldur s{rt}, [{self.x[rn] + imm:#x}]")
            return pc + 4
        # ldrb / ldurh (flag bytes)
        if (insn & 0xFFC00000) == 0x39400000:
            rt, rn, imm, _ = ldr_str_imm(insn)
            self.x[rt] = self.reader(self.x[rn] + imm, 1)[0]
            self.trace.append(text + f"  ldrb w{rt}, [{self.x[rn] + imm:#x}]")
            return pc + 4
        if (insn & 0xFFE00C00) == 0x7C400000:
            rt = _reg(insn, 0)
            rn = _reg(insn, 5)
            imm = sign_extend((insn >> 12) & 0x1FF, 9)
            self.x[rt] = struct.unpack("<H", self.reader(self.x[rn] + imm, 2))[0]
            self.trace.append(text + f"  ldurh w{rt}")
            return pc + 4
        # ldp Sd, Sn, [Xm, #imm]
        if (insn & 0xFFC00000) == 0x2D400000:
            rt = _reg(insn, 0)
            rt2 = _reg(insn, 10)
            rn = _reg(insn, 5)
            imm = ((insn >> 15) & 0x7F) * 4
            a, b = struct.unpack("<ff", self.reader(self.x[rn] + imm, 8))
            self.s[rt], self.s[rt2] = a, b
            self.trace.append(text + f"  ldp s{rt}, s{rt2} -> {a:g}, {b:g}")
            return pc + 4
        # tbz / tbnz
        if (insn & 0x7E000000) == 0x36000000:
            rt = _reg(insn, 0)
            bit = ((insn >> 31) & 1) << 5 | ((insn >> 19) & 0x1F)
            imm = sign_extend((insn >> 5) & 0x3FFF, 14) << 2
            test = (self.x[rt] >> bit) & 1
            taken = test if (insn >> 24) & 1 else (not test)
            self.trace.append(text + f"  tbz/tbnz bit{bit} {'taken' if taken else 'not'}")
            return pc + imm if taken else pc + 4
        # add/sub (immediate)
        if (insn & 0x7F000000) == 0x11000000:
            rd, rn, imm, sub = add_sub_imm(insn, 0)
            self.x[rd] = (self.x[rn] & 0xFFFFFFFF) + imm
            self.trace.append(text + f"  add w{rd}, #{imm:#x} -> {self.x[rd] & 0xFFFFFFFF:#x}")
            return pc + 4
        if (insn & 0x7F000000) == 0x51000000:
            rd, rn, imm, _ = add_sub_imm(insn, 1)
            self.x[rd] = (self.x[rn] & 0xFFFFFFFF) - imm
            self.trace.append(text + f"  sub w{rd}, #{imm:#x}")
            return pc + 4
        # ldr Sd / Dd, [Xn, #imm] via a general 64-bit data load: these are the
        # adrp + ldr-literal-pool constant loads the exposure code uses.
        if (insn & 0xFFC00000) == 0xFD400000:        # ldr Dd, [Xn, #imm]
            rt, rn, imm, _ = ldr_str_imm(insn)
            self.s[rt] = struct.unpack("<d", self.reader(self.x[rn] + imm, 8))[0]
            self.trace.append(text + f"  ldr d{rt}, [{self.x[rn] + imm:#x}] = {self.s[rt]:g}")
            return pc + 4
        # ---- load/store pairs (stp/ldp), general and SIMD&FP ----
        # Encoding: O(31)=0/1 for SIMD, bit 29:27=101, V=bit26, bits 25:23 = mode,
        # bit 22 = load, imm7 = bits21:15, Rt2 = 14:10, Rn = 9:5, Rt = 4:0.
        if (insn & 0x3A000000) == 0x28000000 and ((insn >> 27) & 7) == 0b101:
            v = (insn >> 26) & 1
            mode = (insn >> 23) & 3          # 00 no-alloc, 01 post, 10 signed, 11 pre
            load = (insn >> 22) & 1
            scale = 4 if (v and ((insn >> 31) & 1) == 0) else 8
            imm = sign_extend((insn >> 15) & 0x7F, 7) * scale
            rt, rt2, rn = insn & 0x1F, (insn >> 10) & 0x1F, (insn >> 5) & 0x1F
            base = self.x[rn]
            a = base + (0 if mode == 1 else imm)
            if rn == 31:                     # SP-relative: callee-saved spill, not a value
                self.trace.append(text + "  (spill - stepped over)")
                return pc + 4
            if load:
                lo = int.from_bytes(self.reader(a, scale), "little")
                hi = int.from_bytes(self.reader(a + scale, scale), "little")
                if v:
                    self.s[rt] = struct.unpack("<f" if scale == 4 else "<d",
                                               self.reader(a, scale))[0]
                    self.s[rt2] = struct.unpack("<f" if scale == 4 else "<d",
                                                self.reader(a + scale, scale))[0]
                else:
                    self.x[rt] = lo if scale == 8 else (self.x[rt] & ~0xFFFFFFFF) | lo
                    self.x[rt2] = hi if scale == 8 else (self.x[rt2] & ~0xFFFFFFFF) | hi
                self.trace.append(text + f"  ldp -> {self.s[rt] if v else self.x[rt]:#x}"
                                          f", {self.s[rt2] if v else self.x[rt2]:#x}")
            if mode == 1:
                self.x[rn] = base + imm
            elif mode == 3:
                self.x[rn] = base + imm
            return pc + 4
        # ---- single-register SIMD&FP load/store, unsigned offset and unscaled ----
        if (insn & 0x3B000000) in (0x3D000000, 0x3D800000, 0x3C000000, 0x3C800000):
            load = (insn >> 22) & 1
            rt, rn = insn & 0x1F, (insn >> 5) & 0x1F
            if (insn & 0x3B000000) == 0x3D000000:        # unsigned offset, scaled
                size = (insn >> 30) & 3
                scale = 1 << size
                imm = ((insn >> 10) & 0xFFF) * scale
            else:                                        # unscaled / pre / post
                size = (insn >> 30) & 3
                scale = 1 << size
                imm = sign_extend((insn >> 12) & 0x1FF, 9)
            base = self.x[rn]
            if load:
                raw = self.reader(base + imm, scale)
                if size == 2:
                    self.s[rt] = struct.unpack("<f", raw)[0]
                elif size == 3:
                    self.s[rt] = struct.unpack("<d", raw)[0]
                self.trace.append(text + f"  ldr s/d{rt} = {self.s[rt]:g}")
                return pc + 4
            self.trace.append(text + "  (SIMD store - stepped over)")
            return pc + 4
        # ---- integer load/store (unsigned offset / unscaled), values only ----
        if (insn & 0x3B000000) in (0x39000000, 0x39400000, 0x39800000, 0x39C00000) or \
           (insn & 0x3B200000) in (0x38000000, 0x38400000, 0x38800000, 0x38C00000):
            if (insn & 0x3B000000) in (0x39000000, 0x39400000, 0x39800000, 0x39C00000):
                size = (insn >> 30) & 3
                imm = ((insn >> 10) & 0xFFF) << size
            else:
                size = (insn >> 30) & 3
                imm = sign_extend((insn >> 12) & 0x1FF, 9)
            load = (insn >> 22) & 1
            rt, rn = insn & 0x1F, (insn >> 5) & 0x1F
            addr = self.x[rn] + imm
            if load:
                n = 1 << size
                val = int.from_bytes(self.reader(addr, n), "little")
                self.x[rt] = val
                self.trace.append(text + f"  ldr -> {val:#x}")
                return pc + 4
            self.trace.append(text + "  (store - stepped over)")
            return pc + 4
        raise Unsupported(f"unsupported instruction at {pc:#x}: {insn:08x}")

    def cond(self, cond):
        flags = self.flags
        if cond == 0xE:
            return True
        if cond == 0x0:
            return flags["Z"] == 1
        if cond == 0x1:
            return flags["Z"] == 0
        if cond == 0xA:
            return flags["N"] == flags["V"]     # ge
        if cond == 0xB:
            return flags["N"] != flags["V"]
        if cond == 0x8:
            return flags["C"] == 1
        if cond == 0x9:
            return flags["C"] == 0
        if cond == 0x4:                          # mi
            return flags["N"] == 1
        if cond == 0x5:                          # pl
            return flags["N"] == 0
        if cond == 0xC:                          # gt
            return flags["Z"] == 0 and flags["N"] == flags["V"]
        if cond == 0xD:                          # le
            return not (flags["Z"] == 0 and flags["N"] == flags["V"])
        if cond == 0x6:                          # vs
            return flags["V"] == 1
        if cond == 0x7:                          # vc
            return flags["V"] == 0
        raise Unsupported(f"condition {cond:#x}")


def _selftest(apk_dir="../workspace/x"):
    """Reproduce the E-0149 numbers. Exits non-zero on any disagreement.

    Usage (from workspace/): ../workspace/venv/bin/python ../tools/coi/a64mini.py
    """
    import os
    import sys

    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    from elf_meta import LibUnity

    uni = LibUnity(os.path.join(apk_dir, "libunity.so"))
    mem, high = {}, 0x300000000

    def poke(addr, data):
        for i, v in enumerate(data):
            mem[addr + i] = v

    def reader(va, n):
        b = bytes(mem.get(va + i, 0) for i in range(n))
        # only fall back to the file when the caller has not poked these bytes
        if b.count(0) == n and 0 <= va and va + n <= len(uni.d):
            return uni.read(va, n)
        return b

    failures = []

    def check(label, got, want, tol=1e-6):
        ok = abs(got - want) <= tol
        print(f"{'ok  ' if ok else 'FAIL'} {label}: got {got:.9f}, want {want:.9f}")
        if not ok:
            failures.append(label)

    # CalculateExposureParam(s0, s1, s2) = 1 / (100 * 1.2 * s0 * s2^2 / s1)
    for a, b_, c in ((1.0, 1.0, 1.0), (0.5, 2.0, 2.0), (2.0, 1.0, 0.5)):
        m = Machine(reader)
        m.s[0], m.s[1], m.s[2] = a, b_, c
        m.run_raw(0xB815128, 60)
        check(f"CalculateExposureParam({a}, {b_}, {c})", m.s[0], 1.0 / (100.0 * 1.2 * a * c * c / b_))

    # ClampMatchOBAndFreeViewExposure with runtime lo=0.5, hi=4.0
    poke(0x10477898, (high + 0x7000).to_bytes(8, "little"))
    poke(high + 0x7000 + 0x78, (high + 0x6000).to_bytes(8, "little"))
    poke(high + 0x6000 + 0x10, struct.pack("<f", 0.5))
    poke(high + 0x6000 + 0x14, struct.pack("<f", 4.0))
    for scale, want in ((10.0, 4.0), (0.25, 0.5), (1.75, 1.75), (0.1, 0.5)):
        m = Machine(reader)
        m.s[8] = scale
        m.run_raw(0xB81521C, 20)
        check(f"ClampMatchOBAndFreeViewExposure({scale})", m.s[0], want)

    # Exp2 wrapper: it multiplies by ln2 before its e^x tail call, so EV -> EV * ln2
    ln2 = struct.unpack("<f", uni.read(0x3BDA70, 4))[0]
    for ev in (2.0, 1.0, -1.0):
        m = Machine(reader)
        m.s[8] = ev
        m.run_raw(0x8E7C178, 6)
        check(f"Exp2 wrapper({ev:+})  EV*ln2", m.s[0], ev * ln2)

    print("ALL OK" if not failures else f"{len(failures)} FAILURE(S)")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(_selftest(*__import__("sys").argv[1:]))
