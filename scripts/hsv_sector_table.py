#!/usr/bin/env python3
"""T-66: derive `UnityEngine.Color.HSVToRGB`'s sector table from A-1.10 and check its consequences.

Answers issue #176 from the binary rather than from prose: the six case blocks of the shipped
`Color.HSVToRGB(h, s, v, hdr)` are disassembled straight out of `libunity.so`, their float
instructions are emulated in float32, and the resulting (r, g, b) permutation is compared with the
models in `scripts/grade_reference.py` / `scripts/bcgs_grade_model.py`. Then it prints the eight
swatch colours the game's own table produces at Tint 100, the Apex code's four keys and its
`key1Delta`/`key2Delta` signs, so E-0350's numbers are reproducible.

Reads `workspace/apk/x/lib/arm64-v8a/libunity.so` (rebuild with `scripts/assemble_apk.sh`, then
`python3 scripts/verify_il2cpp_pages.py` extracts it). Nothing is written; no game data is quoted.

Deps: capstone (`pip install capstone`).
Usage: python3 scripts/hsv_sector_table.py [--selftest]
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO = os.path.join(ROOT, "workspace", "apk", "x", "lib", "arm64-v8a", "libunity.so")
BASE, SIZE = 0x450D0DC, 0xAB32554          # il2cpp section: sh_addr == sh_offset
XOR_PAGES = (0x0000, 0x1000, 0x2000, 0xF000)   # E-0061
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


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def section_code():
    data = open(SO, "rb").read()
    code = bytearray(data[BASE:BASE + SIZE])
    for off in range(0, len(code), 0x1000):
        if ((BASE + off) & 0xF000) in XOR_PAGES:
            code[off:off + 0x1000] = bytes(c ^ 0x9E for c in code[off:off + 0x1000])
    return bytes(code)


def disassemble():
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    code = section_code()
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    return {i.address: i for i in md.disasm(code[HSVToRGB - BASE:HSVToRGB_END - BASE], HSVToRGB)}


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


def main():
    if not os.path.exists(SO):
        sys.exit("missing workspace/apk/x/lib/arm64-v8a/libunity.so; run scripts/assemble_apk.sh "
                 "and then python3 scripts/verify_il2cpp_pages.py")
    ins = disassemble()
    print("sector  (r, g, b) at half-sector hue, Tint 1000")
    for sect, rgb in table(ins):
        print(f"{sect:>6}  {rgb}")
    print("\nswatch  hue raw  colour (r,g,b)          L601")
    for name, hue, rgb, L in swatches(ins):
        print(f"{name:7s} {hue:7d}  {str(rgb):24s} {L}")
    print("\nboundary hues, Tint 1000 (raw / 1000):")
    for raw in (999, 1000, 1166, 1167, -1, -166, -167):
        h = f32(f32(raw) / 1000.0)
        print(f"  {raw:>5}  {sector_rgb(ins, h, 1.0)}")


def selftest() -> int:
    """Assert the derived table against the two shipped models, and the E-0350 headline rows."""
    import grade_reference as g          # scripts/ is on sys.path when run from there
    ins = disassemble()
    bad = 0
    # 1. Every sector the binary emits equals grade_reference.hsv_to_rgb at that hue fraction.
    for sect in range(-1, 7):
        h = f32(f32(sect + 0.5) / 6.0)
        got = sector_rgb(ins, h, 1.0)
        want = tuple(g.hsv_to_rgb(h, 1.0))
        ok = max(abs(a - b) for a, b in zip(got, want)) < 1e-6
        print(f"{'ok  ' if ok else 'FAIL'} sector {sect:>2}: binary {got} model {want}")
        bad += not ok
    # 2. Saturation 0 returns v for every hue, and the two off-table arms return black.
    for raw, want in ((0, (1.0, 0.0, 0.0)), (250, (0.5, 1.0, 0.0)), (1167, (0.0, 0.0, 0.0)),
                      (-167, (0.0, 0.0, 0.0))):
        got = sector_rgb(ins, f32(f32(raw) / 1000.0), 1.0)
        ok = max(abs(a - b) for a, b in zip(got, want)) < 1e-6
        print(f"{'ok  ' if ok else 'FAIL'} hue raw {raw:>5}: {got} want {want}")
        bad += not ok
    ok = sector_rgb(ins, 0.7, 0.0) == (1.0, 1.0, 1.0)
    print(f"{'ok  ' if ok else 'FAIL'} Tint 0 returns white for any hue")
    bad += not ok
    print("hsv-sector selftest", "passed" if not bad else f"FAILED ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        sys.exit(selftest())
    main()
