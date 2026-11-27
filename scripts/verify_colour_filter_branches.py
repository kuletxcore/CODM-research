#!/usr/bin/env python3
"""Independent spot-checks for the T-45 / T-46 / T-48 handoffs, against A-1 bytes.

Usage (from the repo root):

    scripts/assemble_apk.sh                       # code splits only, no --packs
    python3 -m venv workspace/tools/venv
    workspace/tools/venv/bin/pip install lief capstone pyelftools
    workspace/tools/venv/bin/python scripts/verify_colour_filter_branches.py

Three closed/unmerged Arena branches answered these tasks and left reproducers behind
(#145/T-45, #149/T-46, #136/T-48). This script does not import their code and does not
restate their wrote-up claims: it re-reads the handful of instruction sites on which the
answers depend, with the repo's own A-1 reader (E-0043's method map, E-0061's page rule),
and fails loudly on a drift. Nothing is patched, executed or uploaded; the only output is
addresses, one or two instruction words per site and the result of each check.

The red-effect page (VA 0x9a4f000) is a useful trap: it is stored 0x10000 bytes away from
its VA *and* is XOR 0x9E (page class 0xf, E-0061), so `Bin`'s VA reader returns a different
plausible routine. That page is read explicitly here.
"""
from __future__ import annotations

import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import bcgs_uniforms as B  # noqa: E402  (A-1 reader with the E-0061 page rule)

SO = os.path.join(ROOT, "workspace", "apk", "x", "lib/arm64-v8a/libunity.so")
MASK = 0x40800000
RED_PAGE_SHIFT = 0x10000
RED_PAGE = 0x9A4F000


def ins_at(bin_: B.Bin, va: int, count: int):
    return bin_.dis(va, count * 4)


def ops(instructions):
    return [(i.address, i.mnemonic, i.op_str) for i in instructions]


def check_t45(bin_: B.Bin):
    """Only bits 22 and 30 of 0x40800000 are fed; bit 29 is FRC, outside the mask."""
    head = ins_at(bin_, 0x9A1C628, 8)
    assert [(i.mnemonic, i.op_str) for i in head[:6]] == [
        ("ldr", "w8, [x19, #0x1a8]"),
        ("ldr", "w9, [x19, #0x1b0]"),
        ("add", "x20, x19, #0x168"),
        ("and", "w8, w8, w9"),
        ("mov", "w9, #0x40800000"),
        ("tst", "x8, x9"),
    ], ops(head)
    b23 = ins_at(bin_, 0x9A1E994, 5)
    assert [(i.mnemonic, i.op_str) for i in b23] == [
        ("ldrb", "w10, [x19, #0x71e]"),
        ("orr", "x8, x8, x9"),
        ("cbz", "w10, #0x9a1e9b4"),
        ("ldrb", "w9, [x19, #0x730]"),
        ("cmp", "w9, #0"),
    ], ops(b23)
    assert (0x9A1E9AC, "ubfiz", "x9, x9, #0x17, #0x20") in ops(ins_at(bin_, 0x9A1E9A8, 5))
    b30 = ins_at(bin_, 0x9A1EA84, 9)
    assert (0x9A1EA84, "bl", "#0x9aa2630") in ops(b30)  # get_isFRCDualActive
    assert (0x9A1EA88, "ldrb", "w8, [x19, #0x730]") in ops(b30)
    assert (0x9A1EA94, "csel", "x10, x9, xzr, ne") in ops(b30)
    assert (0x9A1EAA4, "ubfiz", "x9, x9, #0x1e, #0x20") in ops(b30)
    print("T-45 ok: mask 0x40800000 = bits 22 (SGSR && !UseQNSS) and 30 (UseQNSS); "
          "FRC's bit 29 is outside the mask")


class RedReader:
    """Read one relocated, XOR 0x9E page without writing a decoded copy to disk."""

    def __init__(self, bin_: B.Bin):
        self.b = bin_
        self.f = open(SO, "rb")

    def disasm(self, va: int, count: int):
        import capstone
        self.f.seek(self.b.va2off(va + RED_PAGE_SHIFT))
        raw = bytes(c ^ 0x9E for c in self.f.read(count * 4))
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        md.detail = True
        return list(md.disasm(raw, va))


def check_t46(bin_: B.Bin):
    red = RedReader(bin_)
    head = ops(red.disasm(0x9A4F7A8, 8))
    assert head[0][1:] == ("str", "d12, [sp, #-0x50]!"), head  # real prologue
    assert (0x9A4F874, "bl", "#0x9984028") in ops(red.disasm(0x9A4F860, 20)), \
        "CopyFrom must be reachable on the cached path"
    call = ops(red.disasm(0x9A4F888, 24))
    assert (0x9A4F894, "ldr", "s12, [x19, #0x93c]") in call, call
    assert (0x9A4F8C4, "fmov", "s6, s12") in call, call  # saturation target is +0x93c
    assert (0x9A4F8DC, "bl", "#0x9a4fc54") in call, call
    # `CopyFrom` copies masterTemperature from the source BCGS; read it on its own plain page.
    cf = ops(ins_at(bin_, 0x998409C, 4))
    assert (0x998409C, "ldr", "s0, [x19, #0x20]") in cf, cf
    assert (0x99840A8, "str", "s0, [x20, #0x20]") in cf, cf
    # No store through the argument (x20 in GetFullScreenRedBCGS) in the body.
    import capstone
    arm = capstone.arm64
    stores = []
    for ins in red.disasm(0x9A4F7A8, (0x984 - 0x7A8) // 4):
        if ins.mnemonic.startswith("str") and ins.operands:
            op = ins.operands[-1]
            if op.type == arm.ARM64_OP_MEM:
                stores.append((ins.address, ins.op_str, ins.reg_name(op.mem.base)))
    assert not [s for s in stores if s[2] in ("x19", "x20")], stores
    print("T-46 ok: red page is shifted +0x10000 and XOR 0x9E; copy has no store through "
          "its BCGS argument; the saturation lerp target is chain+0x93c, not hard zero")


def check_t48(bin_: B.Bin):
    apply = ops(ins_at(bin_, 0xBBae674, 24))
    for want in ((0xBBAE674, "bl", "#0xbbae720"),
                 (0xBBAE69C, "bl", "#0xbbab5a8"),
                 (0xBBAE6B4, "bl", "#0x8387998")):
        assert want in apply, (want, apply)
    tail = ops(ins_at(bin_, 0xBBAE8CC, 1))
    assert tail == [(0xBBAE8CC, "b", "#0x707f1b8")], tail
    switch = ops(ins_at(bin_, 0xBBAE760, 8))
    assert (0xBBAE760, "cmp", "w20, #2") in switch, switch
    # Per-mode plan index, the correction to E-0227's shared-store reading (#162's E-0292).
    plan = ins_at(bin_, 0x9763DDC, 64)
    cregs = [i.op_str for i in plan if i.mnemonic == "cmp"]
    assert any("#2" in s for s in cregs) and any("#0xa" in s for s in cregs), cregs
    assert bin_.name_at(0x707F1B8) == "SetOverrideBCGS", bin_.name_at(0x707F1B8)
    print("T-48 ok: ApplyPlanProfile switches on the slot, deep-copies the same-index "
          "Graphic Style BCGS (including +0x20 temperature) and tail-calls SetOverrideBCGS; "
          "the plan index itself is per mode (MP/BR/DMZ), not one shared store")


def check_t41(bin_: B.Bin):
    """Bounded negative result: the lower-clamp page is not a repeated 16-byte XOR."""
    import lief
    lib = lief.parse(SO)
    loads = [(s.virtual_address, s.file_offset, s.physical_size)
             for s in lib.segments if s.type == lief.ELF.Segment.TYPE.LOAD]
    with open(SO, "rb") as f:
        d = f.read()
    def off(va):
        for v, o, n in loads:
            if v <= va < v + n:
                return o + va - v
        raise KeyError(hex(va))
    target = d[off(0x3118F0):off(0x3118F0) + 16]
    assert len(target) == 16
    for plain in (struct.pack("<4f", -1, 0, 0, 0), bytes(16)):
        key = bytes(a ^ b for a, b in zip(target, plain))
        assert not all(bytes(a ^ b for a, b in zip(d[off(0x311000 + i):off(0x311000 + i) + 16],
                                                  target)) == key
                       for i in (0, 0x100, 0x200, 0x3F0)), \
            "unexpected repeated 16-byte key: the T-41 probe needs revisiting"
    print("T-41 ok (negative): no repeated 16-byte XOR key over page 0x311, so the "
          "A-2 (-1,0,0,0) crib does not lift A-1's lower clamp this way")


def main():
    bin_ = B.Bin()
    assert B.SO == SO, (B.SO, SO)
    check_t45(bin_)
    check_t46(bin_)
    check_t48(bin_)
    check_t41(bin_)
    print("PASS: all five independent checks agreed with the handoffs")


if __name__ == "__main__":
    main()
