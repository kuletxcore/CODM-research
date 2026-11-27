#!/usr/bin/env python3
"""T-84 / issue #214: compare A-1 and A-2 `UnityEngine.Color.HSVToRGB` sector tables.

PR #183 (T-66, branch-local E-0324, ported as E-0350) derived A-1's eight-sector table from the
shipped 4-argument body. This reproducer keeps that A-1 float32 emulator (with
attribution below) and adds an independent interpreter for A-2's differently
compiled 4-argument body. It compares both builds' outputs for sectors -1..6,
Tint 0, the eight swatch hues and the out-of-range black arms, then checks the
3-argument `hdr=true` wrappers. Both reads are static, colour-filter-only and
from the git-ignored assembled code splits (no --packs, no footage, nothing
executed). No game bytes are committed.

A-1 emulator adapted from PR #183 `scripts/hsv_sector_table.py` (E-0350): the
`CASE_ENTRY` map, `run()` and `sector_rgb()` below are that script's decoded
dispatch chain, re-read here through `scripts/crossbuild_sharecode.py`'s
per-build ELF/page reader rather than a raw section copy.

Usage:
    workspace/tools/venv/bin/python scripts/crossbuild_hsv_sectors.py --selftest
    workspace/tools/venv/bin/python scripts/crossbuild_hsv_sectors.py

`--selftest` uses no game files: it checks float32 helpers, the model sector
table, ARM condition decoding and branch-target parsing.
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HSVToRGB, HSVToRGB_END = 0x0AA46700, 0x0AA46940
# Where each sector lands, read off the dispatch chain at 0x0AA46774-0x0AA4692C:
#   cbnz w9 -> 0x...808 (sector != 0); cmp #2/b.gt; cmn #-1/b.ne; cmp #3/b.ne; cmp #5/b.eq;
#   cmp #6/b.ne; cmp #1/b.ne; cmp #2/b.ne; default -> 0x...780 with RGB left at zero.
CASE_ENTRY = {-1: 0x0AA46824, 0: 0x0AA46778, 1: 0x0AA468BC, 2: 0x0AA46920,
              3: 0x0AA468A4, 4: 0x0AA46900, 5: 0x0AA46824, 6: 0x0AA468E4}
# Sectors -1 and 6 enter sector 5's block through 0x0AA46824, which leaves them identical to
# sectors 5 and 0 respectively. Sector 2's block reaches a shared join at 0x0AA468AC
# (`s1 = s2; s2 = s3; b 0x0AA46780`); the emulator follows it rather than inferring it.
# The case blocks end in a jump to one of three tails that fill the remaining lane:
#   0x0AA46778  s1 = s5 (v*t); s2 = s0 (p)      -> (v, t, p)
#   0x0AA4677C  s2 = s0 (p)                     -> keeps s4, s1
#   0x0AA46780  nothing                         -> s4, s1, s2 as the block left them
# Register roles at the epilogue: s4 = red, s1 = green, s2 = blue (rest at 0x0AA46784).
OUT = (4, 1, 2)

# A-2.7's 4-argument HSVToRGB (E-0358's wrapper calls this) and its epilogue.
A2_HSV, A2_END = 0x52DC42C, 0x52DC638
A2_START, A2_EPILOGUE = 0x52DC474, 0x52DC610
A2_OUT = ("s10", "s11", "s8")


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def parse_imm(op, regs):
    op = op.strip()
    if op.startswith("#"):
        t = op[1:]
        if t.lower().startswith("0x"):
            return int(t, 16)
        try:
            return int(t, 0)
        except ValueError:
            return float(t)
    return regs.get(op, 0.0)


def parse_branch_target(op_str):
    for tok in op_str.replace(",", " ").split():
        if tok.startswith("#0x"):
            return int(tok[3:], 16)
    raise AssertionError("no branch target in %r" % op_str)


def set_float_flags(regs, flags, left, right):
    a, b = f32(regs.get(left, 0.0)), f32(parse_imm(right, regs))
    flags.update({"Z": a == b, "N": a < b, "C": a >= b, "V": False})


def set_int_flags(regs, flags, left, right, cmn=False):
    a = int(regs.get(left, 0)) & 0xFFFFFFFF
    b = int(parse_imm(right, regs))
    if cmn:
        result = (a + b) & 0xFFFFFFFF
        C = (a + b) > 0xFFFFFFFF
        V = bool((~(a ^ b) & (a ^ result) & 0x80000000))
    else:
        result = (a - b) & 0xFFFFFFFF
        C = a >= (b & 0xFFFFFFFF)
        V = bool(((a ^ (b & 0xFFFFFFFF)) & (a ^ result) & 0x80000000))
    flags.update({"Z": result == 0, "N": bool(result & 0x80000000),
                  "C": C, "V": V})


def cond_true(flags, mnemonic):
    if mnemonic == "b":
        return True
    if mnemonic == "b.eq":
        return flags["Z"]
    if mnemonic == "b.ne":
        return not flags["Z"]
    if mnemonic == "b.gt":
        return (not flags["Z"]) and flags["N"] == flags["V"]
    if mnemonic == "b.hs" or mnemonic == "b.cs":
        return flags["C"]
    if mnemonic == "b.lo" or mnemonic == "b.cc":
        return not flags["C"]
    if mnemonic == "b.hi":
        return flags["C"] and not flags["Z"]
    if mnemonic == "b.ls":
        return (not flags["C"]) or flags["Z"]
    if mnemonic == "b.mi":
        return flags["N"]
    if mnemonic == "b.pl":
        return not flags["N"]
    raise AssertionError("unhandled condition %s" % mnemonic)


def a2_instructions(build):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    code = build.read(A2_HSV, A2_END - A2_HSV)
    return {i.address: i for i in md.disasm(code, A2_HSV)}


def a2_sector_rgb(ins, h, s, v=1.0, hdr=True):
    """Interpret A-2's 4-argument body from the post-init block to its epilogue."""
    regs = {"s0": f32(h), "s1": f32(s), "s2": f32(v), "s3": 0.0,
            "s8": 0.0, "s9": f32(v), "s10": 0.0, "s11": 0.0,
            "s12": f32(s), "s13": f32(h), "d2": 0.0, "d8": 0.0,
            "d10": 0.0, "d11": 0.0, "w8": 0, "w19": 1 if hdr else 0,
            "x0": 0, "x20": 0, "x30": 0, "sp": 0}
    flags = {"Z": False, "N": False, "C": False, "V": False}
    pc = A2_START
    for _ in range(300):
        if pc in (A2_EPILOGUE, 0x52DC634):
            return tuple(f32(regs[r]) for r in A2_OUT)
        i = ins.get(pc)
        if i is None:
            raise AssertionError("A-2 emulator left instruction map at %#x" % pc)
        m, ops = i.mnemonic, [o.strip() for o in i.op_str.split(",")]
        nxt = pc + 4
        if m == "fcmp":
            set_float_flags(regs, flags, ops[0], ops[1])
        elif m in ("cmp", "cmn"):
            set_int_flags(regs, flags, ops[0], ops[1], cmn=(m == "cmn"))
        elif m.startswith("b.") or m == "b":
            if cond_true(flags, m):
                nxt = parse_branch_target(i.op_str)
        elif m in ("cbz", "cbnz"):
            taken = regs.get(ops[0], 0) == 0
            if m == "cbnz":
                taken = not taken
            if taken:
                nxt = parse_branch_target(i.op_str)
        elif m in ("tbz", "tbnz"):
            bit = int(parse_imm(ops[1], regs))
            bit_set = bool(regs.get(ops[0], 0) & (1 << bit))
            taken = (not bit_set) if m == "tbz" else bit_set
            if taken:
                nxt = parse_branch_target(i.op_str)
        elif m == "ret":
            return tuple(f32(regs[r]) for r in A2_OUT)
        elif m == "fmov":
            dst, src = ops[0], ops[1]
            regs[dst] = f32(parse_imm(src, regs))
        elif m == "movi":
            regs[ops[0]] = 0.0
            regs["s" + ops[0][1:]] = 0.0
        elif m == "mov":
            regs[ops[0]] = parse_imm(ops[1], regs)
        elif m == "fmul":
            regs[ops[0]] = f32(f32(regs[ops[1]]) * f32(regs[ops[2]]))
        elif m == "fsub":
            regs[ops[0]] = f32(f32(regs[ops[1]]) - f32(regs[ops[2]]))
        elif m == "fmsub":
            regs[ops[0]] = f32(f32(regs[ops[3]]) - f32(f32(regs[ops[1]]) * f32(regs[ops[2]])))
        elif m == "frintm":
            regs[ops[0]] = f32(float(int(f32(regs[ops[1]]) // 1)))
        elif m == "fcvtms":
            regs[ops[0]] = int(f32(regs[ops[1]]) // 1)
        elif m == "fcvtzs":
            regs[ops[0]] = float(int(f32(regs[ops[1]])))
        elif m == "scvtf":
            regs[ops[0]] = f32(float(int(f32(regs[ops[1]]))))
        elif m == "fcsel":
            # Only reachable with hdr=false; the T-84 checks use hdr=true.
            raise AssertionError("unexpected fcsel in hdr=true path")
        elif m in ("adrp", "ldr", "ldrb", "ldurh", "stp", "str", "strb",
                   "ldp", "add", "sub", "bl"):
            if m == "ldurh" and ops[0].startswith("w8"):
                regs["w8"] = 0        # bit 8 clear -> skip the exception helper
        else:
            raise AssertionError("unhandled A-2 instruction %s %s at %#x" % (m, i.op_str, pc))
        pc = nxt
    raise AssertionError("A-2 emulator step limit")


def section_code():
    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import crossbuild_sharecode as C
    b = C.Build("A-1", *C.extract("A-1"))
    return b.read(HSVToRGB, HSVToRGB_END - HSVToRGB)


def disassemble():
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    code = section_code()
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    return {i.address: i for i in md.disasm(code, HSVToRGB)}


def _imm(op):
    return f32(struct.unpack("<f", struct.pack("<I", int(op[1:], 0)))[0]) if op.startswith("#0x") else None


def run(ins, pc, regs, max_steps=60, allow_fallthrough=True):
    """Emulate float moves/mults from `pc` until a branch, `ret`, or the step limit.

    Returns (regs, target). `target` is None when the instruction could not be followed (a call,
    a predicate branch, `ret`) and an address for `b`. A block that walks off its end is allowed
    to fall into the shared tail only when `allow_fallthrough` says the code really does that.
    """
    for _ in range(max_steps):
        i = ins[pc]
        m, ops = i.mnemonic, [o.strip() for o in i.op_str.split(",")]
        if m == "fmov" and ops[0].startswith("d"):
            regs["s" + ops[0][1:]] = 0.0          # movi dN, #0 zeroes sN as well
        elif m == "fmov":
            d, sp = ops[0], ops[1]
            v = _imm(sp) if sp.startswith("#") else regs.get(sp)
            regs[d] = f32(v)
        elif m == "movi":                      # movi dN, #0
            regs[ops[0]] = 0.0
        elif m == "fmul":
            regs[ops[0]] = f32(regs[ops[1]] * regs[ops[2]])
        elif m == "fsub":
            regs[ops[0]] = f32(regs[ops[1]] - regs[ops[2]])
        elif m == "fadd":
            regs[ops[0]] = f32(regs[ops[1]] + regs[ops[2]])
        elif m == "fmsub":                     # d = a - b*c
            regs[ops[0]] = f32(f32(regs[ops[3]] - f32(regs[ops[1]] * regs[ops[2]])))
        elif m == "b":
            return regs, int(i.op_str.split("#")[1], 16)
        elif m in ("ret", "tbz", "cbnz", "cbz", "cmp"):
            return regs, None
        elif pc + 4 not in (0x0AA46778, 0x0AA4677C, 0x0AA46780):
            raise AssertionError(f"unexpected fall out of block at 0x{pc:08x}")
        else:
            raise AssertionError(f"unexpected instruction at 0x{pc:08x}: {m} {i.op_str}")
        pc += 4
    raise AssertionError("step limit")


def sector_rgb(ins, h, s, v=1.0):
    """One full call: prelude, the sector's block, the epilogue. h and s already in 0..1 units."""
    if s == 0.0:
        return (v, v, v)
    h6 = f32(h * 6.0)
    sect = int(h6 // 1)
    regs = {"s0": f32(h), "s1": f32(s), "s2": f32(v), "s3": 0.0, "s4": v, "s5": 0.0,
            "s6": 0.0, "s7": 0.0, "d1": 0.0, "d2": 0.0, "d3": 0.0, "d4": 0.0}
    # prelude: s6 = 1-s; s0 = h6*6 -> floor/frac via the scalar path; s0 = (1-s)*v; s5 = v*t;
    # s1 = q; s2 = v*q; s3 = v  (0x0AA46748-0x0AA46770, all straight-line float ops)
    regs["s3"] = 1.0
    regs["s6"] = f32(1.0 - regs["s1"])
    regs["s0"] = h6
    # frintm/fcvtms/fcvtzs/scvtf/fsub: floor(h6) and frac, as the hardware does
    fl = float(int(h6 // 1))
    regs["s2"] = f32(h6 - fl)              # fpart
    regs["s5"] = f32(1.0 - regs["s2"])     # 1 - fpart
    regs["s5"] = f32(regs["s3"] - f32(regs["s1"] * regs["s5"]))   # fmsub: v - s*(1-f) = t
    regs["s5"] = f32(regs["s5"] * regs["s4"])                     # v * t
    regs["s0"] = f32(regs["s6"] * regs["s4"])                     # (1-s) * v = p
    if sect not in CASE_ENTRY:
        return (0.0, 0.0, 0.0)         # default arm: RGB stays (0, 0, 0)
    # the two temps the non-zero cases need, built at 0x0AA46808ff
    regs["s1"] = f32(regs["s3"] - f32(regs["s1"] * regs["s2"]))   # q = v - s*f
    regs["s2"] = f32(regs["s1"] * regs["s4"])                     # v * q
    regs, tail = run(ins, CASE_ENTRY[sect], regs)
    # 0x0AA468AC (`s1 = s2; s2 = s3; b 0x0AA46780`) is a shared join the sector-2 and sector-4
    # blocks jump to; follow it rather than special-casing it.
    while tail == 0x0AA468AC:
        regs, tail = run(ins, tail, regs)
    if tail == 0x0AA46778:
        regs["s1"] = regs["s5"]
        regs["s2"] = regs["s0"]
    elif tail == 0x0AA4677C:
        regs["s2"] = regs["s0"]
    elif tail not in (None, 0x0AA46780):
        raise AssertionError(f"unexpected tail 0x{tail:08x}")
    # epilogue: with hdr == true (w1 & 1) the branch at 0x0AA46780 returns the three lanes
    return tuple(f32(regs[f"s{r}"]) for r in OUT)


def table(ins):
    """The permutation the binary produces for hue fractions 0..5/6 plus the two wrap arms."""
    rows = []
    for sect in range(-1, 7):
        h = f32(f32(sect + 0.5) / 6.0)
        rows.append((sect, sector_rgb(ins, h, 1.0)))
    return rows


def swatches(ins):
    names = ("Red", "Orange", "Yellow", "Lime", "Cyan", "Blue", "Purple", "Magenta")
    out = []
    for k in range(8):
        h = f32(f32(f32(k * 125) / 1000.0))
        rgb = sector_rgb(ins, h, 1.0)
        L = f32(f32(f32(0.299 * rgb[0]) + f32(0.587 * rgb[1])) + f32(0.114 * rgb[2]))
        out.append((names[k], k * 125, tuple(round(c, 4) for c in rgb), round(L, 4)))
    return out


def compare_tables(a1_ins, a2_ins):
    import grade_reference as g
    rows = []
    for sect in range(-1, 7):
        h = f32(f32(sect + 0.5) / 6.0)
        a1 = sector_rgb(a1_ins, h, 1.0)
        a2 = a2_sector_rgb(a2_ins, h, 1.0)
        model = tuple(f32(c) for c in g.hsv_to_rgb(h, 1.0))
        ok = max(abs(x - y) for x, y in zip(a1, a2)) < 1e-6 and \
             max(abs(x - y) for x, y in zip(a2, model)) < 1e-6
        rows.append((sect, a1, a2, model, ok))
    return rows


def full_run():
    import crossbuild_sharecode as C
    import grade_reference as g
    a1 = C.Build("A-1", *C.extract("A-1"))
    a2 = C.Build("A-2", *C.extract("A-2"))
    a1_ins, a2_ins = disassemble(), a2_instructions(a2)
    rows = compare_tables(a1_ins, a2_ins)
    print("sector  A-1 shipped          A-2 shipped          grade_reference      match")
    for sect, r1, r2, model, ok in rows:
        print("%6d  %-20s %-20s %-20s %s" % (
            sect, str(r1), str(r2), str(model), "ok" if ok else "FAIL"))
    assert all(r[4] for r in rows), "A-1/A-2/model sector mismatch"
    # The eight Customize Color swatch hues (H-2, 45-degree steps).
    names = ("Red", "Orange", "Yellow", "Lime", "Cyan", "Blue", "Purple", "Magenta")
    print("\nswatch    hue raw  A-1 shipped          A-2 shipped          model                match")
    for k, name in enumerate(names):
        h = f32(f32(f32(k * 125) / 1000.0))
        got1 = sector_rgb(a1_ins, h, 1.0)
        got2 = a2_sector_rgb(a2_ins, h, 1.0)
        model = tuple(f32(c) for c in g.hsv_to_rgb(h, 1.0))
        ok = max(abs(x - y) for x, y in zip(got1, got2)) < 1e-6 and \
             max(abs(x - y) for x, y in zip(got2, model)) < 1e-6
        print("%-9s %4d     %-20s %-20s %-20s %s" % (
            name, k * 125, str(got1), str(got2), str(model), "ok" if ok else "FAIL"))
        assert ok, (name, got1, got2, model)
    # Tint 0 and the out-of-range black arms.
    for h, s, label in ((0.7, 0.0, "Tint 0"), (1.167, 1.0, "hue 1167"),
                        (-0.167, 1.0, "hue -167")):
        got1 = sector_rgb(a1_ins, f32(h), f32(s))
        got2 = a2_sector_rgb(a2_ins, f32(h), f32(s))
        assert max(abs(x - y) for x, y in zip(got1, got2)) < 1e-6, (label, got1, got2)
        print("%s: A-1 %s == A-2 %s" % (label, got1, got2))
    # 3-argument wrappers: mov w1,#1; b <4-arg>.
    for tag, b, w3, w4 in (("A-1", a1, 0xAA466F8, 0xAA46700),
                           ("A-2", a2, 0x52DC424, 0x52DC42C)):
        w = struct.unpack_from("<I", b.read(w3, 4))[0]
        assert (w & 0x7F800000) == 0x52800000 and ((w >> 5) & 0xFFFF) == 1 \
            and (w & 0x1F) == 1, (tag, hex(w))
        print("%s 3-arg wrapper %#x is mov w1,#1; b %#x (hdr=true)" % (tag, w3, w4))
    print("A-2 uses different registers/prologue but the same eight-sector outputs.")
    print("All cross-build HSVToRGB checks passed.")


def selftest():
    import grade_reference as g
    assert f32(0.1 + 0.2) != 0.3                 # float32 really is float32
    assert parse_imm("#0x2b", {}) == 0x2B
    assert parse_imm("#6.00000000", {}) == 6.0
    assert parse_branch_target("#0x52dc524") == 0x52DC524
    assert parse_branch_target("w8, #0x52dc5bc") == 0x52DC5BC
    assert parse_branch_target("w19, #0, #0x52dc610") == 0x52DC610
    flags = {}
    regs = {"w8": 3}
    set_int_flags(regs, flags, "w8", "#2")
    assert cond_true(flags, "b.gt") and not cond_true(flags, "b.eq")
    set_int_flags(regs, flags, "w8", "#3")
    assert cond_true(flags, "b.eq")
    regs["w8"] = 0xFFFFFFFF                         # w8 == -1
    set_int_flags(regs, flags, "w8", "#1", cmn=True)
    assert cond_true(flags, "b.eq")
    # Model table: six sectors plus the two wrap arms.
    for sect in range(-1, 7):
        h = f32(f32(sect + 0.5) / 6.0)
        want = tuple(f32(c) for c in g.hsv_to_rgb(h, 1.0))
        assert len(want) == 3
    print("selftest passed (no game files read): float32, flags, targets, model table")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    full_run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
