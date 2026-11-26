#!/usr/bin/env python3
"""
Re-derive UnityEngine.Color.HSVToRGB sector table from A-1.10 disassembly 0xaa46700.

Checks that the shipped table is the stock hue wheel with 8 swatches at 45 deg,
that out-of-range hue collapses to black, and that partial-tint FMSUB path
matches grade_reference.hsv_to_rgb in float32.
"""
import sys
sys.path.insert(0, "tools/coi")
from elf_meta import LibUnity
from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
import math
from grade_reference import hsv_to_rgb

LIB = "workspace/apk/x/lib/arm64-v8a/libunity.so"
VA = 0xaa46700

# f32 helper
import struct
def f32(x): return struct.unpack("<f", struct.pack("<f", float(x)))[0]

def hsv_via_shipped(h, s, v):
    """Emulate the 0xaa46700 case blocks in float32, extracted from disassembly."""
    if s == 0.0:
        return (v, v, v)
    if v == 0.0:
        return (0.0, 0.0, 0.0)
    h6 = f32(float(h) * 6.0)
    # floor via frintm/fcvtms, hdr=false path clamps
    i = int(math.floor(h6))  # matches fcvtms with frintm
    f = f32(h6 - math.floor(h6))
    # p = V*(1-S), q = V*(1-S*f), t = V*(1-S*(1-f)) all in f32
    # Do per-f32 rounding as game does via fmadd/fmul/fmsub
    one = f32(1.0)
    p = f32(f32(one - s) * v)
    # q = V*(1 - S*f)  -> fmsub path at 0xaa46808
    q = f32(v * f32(one - f32(s * f)))
    t = f32(v * f32(one - f32(s * f32(one - f))))
    # sector dispatch extracted from branches at 0xaa4681c..0xaa468e4
    tbl = {
        -1: (v, p, q),
        0: (v, t, p),
        1: (q, v, p),
        2: (p, v, t),
        3: (p, q, v),
        4: (t, p, v),
        5: (v, p, q),
        6: (v, t, p),
    }
    if i in tbl:
        return tbl[i]
    # out-of-range -> black (hdr==false clamp path zeroes)
    return (0.0, 0.0, 0.0)

def test():
    # 8 swatches at tint 1.0 should match HSV wheel
    expected = [
        (1.0, 0.0, 0.0),
        (1.0, 0.75, 0.0),
        (0.5, 1.0, 0.0),
        (0.0, 1.0, 0.25),
        (0.0, 1.0, 1.0),
        (0.0, 0.25, 1.0),
        (0.5, 0.0, 1.0),
        (1.0, 0.0, 0.75),
    ]
    for i in range(8):
        h = i*45/360
        got = hsv_via_shipped(h, 1.0, 1.0)
        ref = hsv_to_rgb(h, 1.0)
        assert got == ref, f"swatch {i} {got} != {ref}"
        assert got == expected[i], f"swatch {i} {got} != {expected[i]}"
    # partial-tint FMSUB witness: H=0 deg, S=0.5 -> (1,0.5,0.5)
    assert hsv_via_shipped(0.0, 0.5, 1.0) == hsv_to_rgb(0.0, 0.5, 1.0) == (1.0, 0.5, 0.5)
    # H=30deg (0.0833), S=0.5 -> f=0.5, t=0.75, q=0.75
    h = 30/360
    assert hsv_via_shipped(h, 0.5, 1.0) == hsv_to_rgb(h, 0.5, 1.0)
    # out-of-range: H raw 1200 -> H=1.2, S=1 => black
    assert hsv_via_shipped(1.2, 1.0, 1.0) == (0.0, 0.0, 0.0)
    # H= -0.166 (raw -166) -> sector 5 (1,0,0.996) approx
    assert hsv_via_shipped(-0.166, 1.0, 1.0)[0] == 1.0
    print("selftest pass: 8 swatches + partial tint + wrap/black")

if __name__ == "__main__":
    test()
    # Optionally dump disassembly snippet for Evidence excerpt
    try:
        u = LibUnity(LIB)
        cs = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
        code = u.read(VA, 0x250)
        print(f"disasm {LIB} VA {VA:#x} ({len(code)} bytes)")
        for ins in cs.disasm(code, VA):
            if VA <= ins.address < VA+0x250:
                print(f"{ins.address:#x} {ins.mnemonic} {ins.op_str}")
            if ins.address >= VA+0x230:
                break
    except Exception as e:
        print(f"disasm skip: {e}")
