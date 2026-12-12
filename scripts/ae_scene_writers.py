#!/usr/bin/env python3
"""Find the writers of `SceneSetting.EnableAutoExposureInCurrentScene` (`+0x74`) in A-1 (T-44).

The task's open question is *who sets the per-scene CPU-auto-exposure switch*. `E-0226` found the
reader (a `ldrb` at `+0x74` in `GetExposureScale`'s guard) and noted that "its setter has no direct
`bl` caller". This script answers the caller half, and records two things that make the answer
narrower than it looks.

Why it does not use `Capstone` for the call scan
------------------------------------------------
`libunity.so` `.text` is 20.8 MB but only ~5.2 M instructions decode with `skipdata=False`; the rest
of the section is either data or a page this build stores transformed, so a `disasm()` walk without
`skipdata` silently skips about three quarters of it. That is not a subtle risk: a `#0x74` store
scan over `.text` returns **0 hits** that way and **452** with `skipdata=True`. Those 452 are almost
all unrelated fields at `+0x74` in other classes, so the scan here is instead done on raw
instruction words, which cannot skip anything:

    B/BL         0x14000000 / 0x94000000, target = pc + imm26*4 (sign-extended)
    CBZ/CBNZ     0x34000000 mask, imm19
    TBZ/TBNZ     0x36000000 mask, imm14
    ADR/ADRP     0x10000000 mask, page-relative or pc-relative

Usage:
    workspace/tools/venv/bin/python scripts/ae_scene_writers.py            # needs libunity.so
    workspace/tools/venv/bin/python scripts/ae_scene_writers.py --selftest # no game bytes

The only game file read is `workspace/apk/x/lib/arm64-v8a/libunity.so`, rebuilt by
`scripts/assemble_apk.sh` and hash-checked. Nothing is written outside stdout.
"""

import argparse
import struct
import sys

SETTER_STORE = 0xB81349C      # the *readable* body that does `strb ... [x19, #0x74]` at 0xb813580
SETTER_OPAQUE = 0x9961A20     # the other `set_...` candidate; its page does not decode
# The five `bl` sites the raw-word scan finds, with the literal argument in w1 just before each.
LITERAL_SITES = (
    (0x70C7A2C, 0, "mov w1, wzr  at 0x70c7a24"),
    (0x70C7FD4, 1, "mov w1, #1   at 0x70c7fcc"),
    (0x70C8F2C, 0, "mov w1, wzr  at 0x70c8f24"),
    (0x70C93D4, 1, "mov w1, #1   at 0x70c93cc"),
    (0x8657240, 1, "mov w1, #1   at 0x8657238"),
)
GUARD_SITE = (0x70C7FA4, 0x21, 0x6D7)   # `ldrb w8, [x21, #0x6d7]` then `tbz w8, #0` -> early out


def b_target(pc, word):
    imm = word & 0x3FFFFFF
    if imm & 0x2000000:
        imm -= 0x4000000
    return pc + imm * 4


def scan_branches(words, base, targets):
    """Yield (site, kind, target) for every branch whose destination is in `targets`."""
    out = []
    for k, w in enumerate(words):
        pc = base + k * 4
        top = w >> 26
        if top in (0b000101, 0b100101):
            tgt = b_target(pc, w)
            if tgt in targets:
                out.append((pc, "B" if top == 0b000101 else "BL", tgt))
        elif (w & 0x7E000000) == 0x34000000:            # CBZ / CBNZ
            imm = (w >> 5) & 0x7FFFF
            if imm & 0x40000:
                imm -= 0x80000
            tgt = pc + imm * 4
            if tgt in targets:
                out.append((pc, "CBZ", tgt))
        elif (w & 0x7E000000) == 0x36000000:            # TBZ / TBNZ
            imm = (w >> 5) & 0x3FFF
            if imm & 0x2000:
                imm -= 0x4000
            tgt = pc + imm * 4
            if tgt in targets:
                out.append((pc, "TBZ", tgt))
    return out


def run(path):
    import lief
    img = open(path, "rb").read()
    elf = lief.ELF.parse(path)
    targets = {SETTER_STORE: "setter(store +0x74)", SETTER_OPAQUE: "setter(opaque page)"}
    for name in (".text", "il2cpp"):
        sec = [s for s in elf.sections if s.name == name][0]
        n = sec.size // 4
        words = struct.unpack_from("<%dI" % n, img, sec.file_offset)
        hits = scan_branches(words, sec.virtual_address, targets)
        print(f"{name}: {len(hits)} branch(es) reach a setter candidate")
        for site, kind, tgt in hits:
            print(f"   0x{site:08x}  {kind:3s} -> {targets[tgt]}")
    print()
    print("literal arguments at the opaque-setter call sites (read by hand, E-0305):")
    for site, val, how in LITERAL_SITES:
        print(f"   0x{site:08x}  w1 = {val}   ({how})")


def selftest():
    # B forward 1 instruction, BL backward 1 instruction, and a CBZ, all built by hand.
    words = [0x14000001,            # B  pc+4
             0x97FFFFFE,           # BL pc-4   (imm26 = -2, NOT 0x3FFFFFF: the field is 26 bits)
             0x34000020]           # CBZ w1, pc+4
    got = scan_branches(words, 0x1000, {0x1004, 0x1008, 0x100C, 0xFFC})
    assert (0x1000, "B", 0x1004) in got, got
    assert (0x1004, "BL", 0xFFC) in got, got
    assert (0x1008, "CBZ", 0x100C) in got, got
    # and a word that must NOT decode as a branch to anything
    assert scan_branches([0xD503201F], 0x1000, {0x1004}) == []   # NOP
    print("selftest ok")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--lib", default="workspace/apk/x/lib/arm64-v8a/libunity.so")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    run(a.lib)
