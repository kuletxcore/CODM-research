#!/usr/bin/env python3
"""T-85 / issue #216: compare A-1 and A-2 `UnityEngine.Color.RGBToHSV` bodies.

T-84 / E-0365–E-0366 showed that both builds' 4-argument `HSVToRGB` bodies
produce the same forward eight-sector wheel. This reproducer asks the inverse
question: does the Garena build reopen a stored colour key through the same
float32 `RGBToHSV` decision tree as the global build, including the private
`RGBToHSVHelper`? It resolves both method pairs from each build's own metadata
rows, disassembles the two 320-byte main bodies and two 112-byte helper bodies
with Capstone, and interprets their float32 instructions against cube corners,
a deterministic RGB grid, the eight H-2 swatches, a 0..1 hue sweep, the
hue-1.0 wrap and Tint 0. Both builds' outputs are compared with the exact A-1
float32 mirror in `scripts/brcolorlab_state_audit.py::unity_rgb_to_hsv`.

Static, colour-filter-only reads from the git-ignored assembled code splits
(no --packs, no shaders/LUTs/`.pak`, no footage, no modified client, nothing
executed). No game bytes are committed. The A-2 ELF/page reader reuses
`scripts/crossbuild_sharecode.py` (E-0061 / E-0207 XOR and E-0359 `+0x10000`
relocation rules).

Usage:
    workspace/tools/venv/bin/python scripts/crossbuild_rgbtohsv.py --selftest
    workspace/tools/venv/bin/python scripts/crossbuild_rgbtohsv.py

`--selftest` uses no game files: it checks float32 helpers, ARM condition
decoding, branch-target parsing, the model's cube corners/wrap, and the helper
input mapping.
"""
import hashlib
import itertools
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


def f32(x):
    return struct.unpack("<f", struct.pack("<f", float(x)))[0]


def parse_imm(op, regs):
    op = op.strip()
    if op.startswith("#"):
        t = op[1:]
        if t.lower().startswith("0x"):
            return int(t, 16)
        try:
            return int(t, 0)
        except ValueError:
            return f32(float(t))
    return regs.get(op, 0.0)


def parse_branch_target(op_str):
    for tok in op_str.replace(",", " ").split():
        if tok.startswith("#0x"):
            return int(tok[3:], 16)
    raise AssertionError("no branch target in %r" % op_str)


def set_float_flags(regs, flags, left, right):
    a, b = f32(regs.get(left, 0.0)), f32(parse_imm(right, regs))
    # No NaN inputs are used; V stays clear, C is a>=b, N is a<b, Z is a==b.
    flags.update({"Z": a == b, "N": a < b, "C": a >= b, "V": False})


def cond_true(flags, mnemonic):
    if mnemonic == "b":
        return True
    if mnemonic == "b.eq":
        return flags["Z"]
    if mnemonic == "b.ne":
        return not flags["Z"]
    if mnemonic == "b.le":
        return flags["Z"] or flags["N"] != flags["V"]
    if mnemonic == "b.gt":
        return (not flags["Z"]) and flags["N"] == flags["V"]
    if mnemonic == "b.pl":
        return not flags["N"]
    raise AssertionError("unhandled condition %s" % mnemonic)


def instructions(build, name):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    va = build.va_of(name)
    end = build.method_end(va)
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    return va, end, {i.address: i for i in md.disasm(build.read(va, end - va), va)}


def run(ins, va, inputs):
    """Interpret one RGBToHSV/RGBToHSVHelper body; inputs map to s0..sN."""
    regs = {"s0": 0.0, "s1": 0.0, "s2": 0.0, "s3": 0.0, "s4": 0.0,
            "d0": 0.0, "d1": 0.0, "d2": 0.0, "wzr": 0.0}
    for k, value in enumerate(inputs):
        regs["s%d" % k] = f32(value)
    out = {"x1": 0.0, "x2": 0.0, "x3": 0.0}   # H, S, V
    flags = {"Z": False, "N": False, "C": False, "V": False}
    pc = va
    for _ in range(300):
        i = ins.get(pc)
        if i is None:
            raise AssertionError("left instruction map at %#x" % pc)
        m, ops = i.mnemonic, [o.strip() for o in i.op_str.split(",")]
        nxt = pc + 4
        if m == "fcmp":
            set_float_flags(regs, flags, ops[0], ops[1])
        elif m.startswith("b.") or m == "b":
            if cond_true(flags, m):
                nxt = parse_branch_target(i.op_str)
        elif m == "ret":
            return tuple(f32(out[r]) for r in ("x1", "x2", "x3"))
        elif m == "fmov":
            regs[ops[0]] = f32(parse_imm(ops[1], regs))
        elif m == "movi":
            regs[ops[0]] = 0.0
            if ops[0].startswith("d"):          # movi dN also zeroes sN
                regs["s" + ops[0][1:]] = 0.0
        elif m == "fsub":
            regs[ops[0]] = f32(f32(regs[ops[1]]) - f32(regs[ops[2]]))
        elif m == "fadd":
            regs[ops[0]] = f32(f32(regs[ops[1]]) + f32(regs[ops[2]]))
        elif m == "fdiv":
            regs[ops[0]] = f32(f32(regs[ops[1]]) / f32(regs[ops[2]]))
        elif m == "fcsel":
            chosen = ops[1] if cond_true(flags, "b." + ops[3]) else ops[2]
            regs[ops[0]] = f32(regs[chosen])
        elif m == "str":
            reg, addr = ops[0], ops[1].strip("[]")
            out[addr] = f32(regs.get(reg, 0.0))
        else:
            raise AssertionError("unhandled %s %s at %#x" % (m, i.op_str, pc))
        pc = nxt
    raise AssertionError("step limit")


def helper_inputs(rgb):
    """(hueOffset, maxChannel, c1, c2) for RGBToHSVHelper, per E-0160's A-1 body."""
    r, g, b = (f32(x) for x in rgb)
    if b > g and b > r:
        return (f32(4.0), b, r, g)
    if g > r:
        return (f32(2.0), g, b, r)
    return (0.0, r, g, b)


def max_delta(a, b):
    return max(abs(x - y) for x, y in zip(a, b))


def cases():
    import brcolorlab_state_audit as M
    out = []
    # Deterministic RGB grid: every dominant-channel and tie arm.
    for rgb in itertools.product((0.0, 0.25, 0.5, 0.75, 1.0), repeat=3):
        out.append(rgb)
    # Eight H-2 swatches from the shipped forward wheel.
    for k in range(8):
        h = f32(f32(k * 125) / 1000.0)
        out.append(M.unity_hsv_to_rgb_hdr(h, 1.0, 1.0))
    # Hue sweep at four tints, plus explicit hue-1.0 wrap and Tint 0.
    for k in range(1001):
        h = f32(k / 1000.0)
        for s in (0.0, f32(0.01), 0.5, 1.0):
            out.append(M.unity_hsv_to_rgb_hdr(h, s, 1.0))
    out.append(M.unity_hsv_to_rgb_hdr(1.0, 0.5, 1.0))     # Hue 1000 wrap
    out.append(M.unity_hsv_to_rgb_hdr(0.7, 0.0, 1.0))     # Tint 0 / achromatic
    return out


def check_pair(label, a1, a2, model):
    ok = max_delta(a1, a2) < 1e-6 and max_delta(a2, model) < 1e-6
    assert ok, (label, a1, a2, model)
    return ok


def full_run():
    import crossbuild_sharecode as C
    import brcolorlab_state_audit as M
    builds = {t: C.Build(t, *C.extract(t)) for t in ("A-1", "A-2")}
    views = {}
    for tag, b in builds.items():
        for name, size in (("RGBToHSV", 0x140), ("RGBToHSVHelper", 0x70)):
            va, end, ins = instructions(b, name)
            assert end - va == size, (tag, name, hex(end - va))
            assert b.calls(va, end) == {}, (tag, name, "unexpected BL")
            views[(tag, name)] = (va, end, ins)
        print("%s libunity.so sha256 %s" % (tag, hashlib.sha256(b.so).hexdigest()))
        print("%s metadata sha256   %s" % (tag, hashlib.sha256(b.meta).hexdigest()))
    print("A-1 RGBToHSV %#x / helper %#x; A-2 RGBToHSV %#x / helper %#x" % (
        views[("A-1", "RGBToHSV")][0], views[("A-1", "RGBToHSVHelper")][0],
        views[("A-2", "RGBToHSV")][0], views[("A-2", "RGBToHSVHelper")][0]))

    all_cases = cases()
    main_ok = helper_ok = 0
    print("\nswatch  RGB                     A-1 H/S/V                         A-2 H/S/V                         model H/S/V")
    for idx, rgb in enumerate(all_cases):
        model = tuple(f32(x) for x in M.unity_rgb_to_hsv(*rgb))
        a1 = run(views[("A-1", "RGBToHSV")][2], views[("A-1", "RGBToHSV")][0], rgb)
        a2 = run(views[("A-2", "RGBToHSV")][2], views[("A-2", "RGBToHSV")][0], rgb)
        check_pair(("main", idx, rgb), a1, a2, model)
        main_ok += 1
        hi = helper_inputs(rgb)
        h1 = run(views[("A-1", "RGBToHSVHelper")][2], views[("A-1", "RGBToHSVHelper")][0], hi)
        h2 = run(views[("A-2", "RGBToHSVHelper")][2], views[("A-2", "RGBToHSVHelper")][0], hi)
        check_pair(("helper", idx, rgb), h1, h2, model)
        helper_ok += 1
        if idx < 8 + 125 and idx >= 125:      # the eight swatch rows
            print("%-7s %-24s %-34s %-34s %s" % (
                idx - 124, str(rgb), str(a1), str(a2), str(model)))
    print("\nmain body: %d cases, helper body: %d cases; A-1 == A-2 == A-1 float32 model" % (
        main_ok, helper_ok))
    # Named boundary rows for the handoff.
    for label, h, s in (("Hue 1000 wrap", 1.0, 0.5), ("Tint 0", 0.7, 0.0)):
        rgb = M.unity_hsv_to_rgb_hdr(f32(h), f32(s), 1.0)
        a1 = run(views[("A-1", "RGBToHSV")][2], views[("A-1", "RGBToHSV")][0], rgb)
        a2 = run(views[("A-2", "RGBToHSV")][2], views[("A-2", "RGBToHSV")][0], rgb)
        model = tuple(f32(x) for x in M.unity_rgb_to_hsv(*rgb))
        check_pair(label, a1, a2, model)
        print("%s: RGB %s -> A-1 %s == A-2 %s == model %s" % (
            label, rgb, a1, a2, model))
    print("A-2 uses different branch layout but the same float32 inverse and helper.")
    print("All cross-build RGBToHSV checks passed.")


def selftest():
    import brcolorlab_state_audit as M
    assert f32(0.1 + 0.2) != 0.3
    assert parse_imm("#0x2b", {}) == 0x2B
    assert parse_imm("#6.00000000", {}) == 6.0
    assert parse_branch_target("#0x52dc524") == 0x52DC524
    assert parse_branch_target("w8, #0x52dc5bc") == 0x52DC5BC
    flags = {"Z": False, "N": False, "C": False, "V": False}
    regs = {"s0": 1.0}
    set_float_flags(regs, flags, "s0", "#0.5")
    assert cond_true(flags, "b.gt") and not cond_true(flags, "b.le")
    set_float_flags(regs, flags, "s0", "#1.0")
    assert cond_true(flags, "b.eq") and cond_true(flags, "b.pl")
    set_float_flags(regs, flags, "s0", "#2.0")
    assert cond_true(flags, "b.ne") and cond_true(flags, "b.le")
    # Model's cube corners, hue-1.0 wrap, achromatic readback.
    assert M.unity_rgb_to_hsv(1.0, 0.0, 0.0) == (0.0, 1.0, 1.0)
    assert M.unity_rgb_to_hsv(0.0, 1.0, 0.0)[0] == f32(1.0 / 3.0)
    assert M.unity_rgb_to_hsv(1.0, 0.75, 0.0)[0] == 0.125
    wrap = M.unity_hsv_to_rgb_hdr(1.0, 0.5, 1.0)
    assert M.unity_rgb_to_hsv(*wrap)[0] == 0.0
    assert M.unity_rgb_to_hsv(1.0, 1.0, 1.0) == (0.0, 0.0, 1.0)
    # Helper's dominant-channel input mapping.
    assert helper_inputs((1.0, 0.75, 0.0)) == (0.0, 1.0, 0.75, 0.0)
    assert helper_inputs((0.0, 1.0, 0.25)) == (2.0, 1.0, 0.25, 0.0)
    assert helper_inputs((0.0, 0.25, 1.0)) == (4.0, 1.0, 0.0, 0.25)
    print("selftest passed (no game files read): float32, flags, targets, model, helper mapping")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    full_run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
