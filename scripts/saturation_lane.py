#!/usr/bin/env python3
"""T-67: the exact saturation lane of `ColorKey` keys, from the shipped instructions.

Answers issue #175 without executing the client and without asset packs:

1. `GetRuntimeKeyValue` (`0x9983720`) gives each key `rgb = (1+b) * (colour / L601(colour))`
   and `w = saturation`, stored at `+0x30`..`+0x3c`.
2. `CalculateShaderUniformData` (`0x9983504`) adds the master to each band, by calling
   `ApplyMasterOnRuntimeData` (`0x998337c`) once per band with the *band* as `this` and the
   master's three floats in `s0..s3`.
3. `ApplyMasterOnRuntimeData` ends in a single `fadd`, not a clamp:
   `w_out = (w_band + master_sat) - 1` (`0x9983450` `fmov s4, #-1.0`, `0x9983470` `fadd s3, s8, s4`),
   and its RGB lanes multiply in the master's white balance with no saturating step.

So the composed lane is *not* capped; `scripts/grade_reference.py` is right and the cap that
generator PR #44 applies does not exist in the shipped CPU path. The panel's own reaches are
`band 0..2` (saturation `2 * slider`) and `master 0..2`, so `w` spans `-1..3`.

Reads `workspace/apk/x/lib/arm64-v8a/libunity.so`; prints instruction words only.
Deps: capstone. Usage: python3 scripts/saturation_lane.py [--selftest]
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO = os.path.join(ROOT, "workspace", "apk", "x", "lib", "arm64-v8a", "libunity.so")
BASE, SIZE = 0x450D0DC, 0xAB32554
XOR_PAGES = (0x0000, 0x1000, 0x2000, 0xF000)      # E-0061
GET_RUNTIME_KEY = 0x9983720
APPLY_MASTER = 0x998337C
CALC_UNIFORMS = 0x9983504
CONSTRAIN = 0x9983110
# The two `.rodata` vectors ConstrainValue loads (upper bound and lower bound).
UPPER, LOWER = 0x314AF0, 0x3118F0


def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def section_code():
    data = open(SO, "rb").read()
    code = bytearray(data[BASE:BASE + SIZE])
    for off in range(0, len(code), 0x1000):
        if ((BASE + off) & 0xF000) in XOR_PAGES:
            code[off:off + 0x1000] = bytes(c ^ 0x9E for c in code[off:off + 0x1000])
    return bytes(code)


def disasm(start, end):
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    code = section_code()
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    return list(md.disasm(code[start - BASE:end - BASE], start))


def lane_samples():
    """Composed saturation for panel-reachable band/master pairs (no clamp anywhere)."""
    rows = []
    for band in (0, 500, 1000, 1500, 2000):
        for master in (0, 500, 1000, 2000):
            w_band = f32(band / 1000.0)                # ConstrainValue caps at 2.0 (E-0212)
            w_master = f32(master / 1000.0)
            rows.append((band, master, f32(f32(w_band + w_master) - 1.0)))
    return rows


def main():
    if not os.path.exists(SO):
        sys.exit("missing workspace/apk/x/lib/arm64-v8a/libunity.so; run scripts/assemble_apk.sh "
                 "and then python3 scripts/verify_il2cpp_pages.py")
    print("ApplyMasterOnRuntimeData: the lane tail (no clamp after the add)")
    for i in disasm(0x9983444, 0x9983478):
        print(f"0x{i.address:08x}  {i.bytes.hex():<8} {i.mnemonic:<6} {i.op_str}")
    print("\nGetRuntimeKeyValue: w = saturation is a plain store, not a clamp")
    for i in disasm(0x9983774, 0x9983790):
        print(f"0x{i.address:08x}  {i.bytes.hex():<8} {i.mnemonic:<6} {i.op_str}")
    print("\nCalculateShaderUniformData: one ApplyMasterOnRuntimeData call per band")
    for i in disasm(0x998354c, 0x9983668):
        if i.mnemonic == "bl":
            print(f"0x{i.address:08x}  bl       {i.op_str}")
    print("\ncomposed band saturation  (band, master) -> w = band + master - 1")
    for band, master, w in lane_samples():
        print(f"  ({band:4d}, {master:4d}) -> {w:+.3f}")


def selftest() -> int:
    """Check the three structural claims by reading the instruction stream, not a model."""
    bad = 0
    tail = disasm(0x9983444, 0x9983478)
    ops = {i.address: i.op_str for i in tail}
    mn = {i.address: i.mnemonic for i in tail}
    checks = [
        ("no saturating clamp in the lane tail",
         not any(i.mnemonic in ("fmin", "fmax", "fcsel", "fcvtms", "scvtf") for i in tail)),
        ("the lane tail ends in fadd with a #-1.0 bias loaded just before",
         ops.get((0x9983470), "").strip() == "s3, s8, s4"
         and ops.get((0x9983450), "").strip() == "s4, #-1.00000000"),
        ("RGB lanes multiply by white balance and divide by its Rec.601 luma",
         any(i.mnemonic == "fdiv" and i.op_str.startswith("s0, s0, s3") for i in disasm(0x9983430, 0x9983440))
         and any(i.mnemonic == "fmul" and i.op_str.startswith("s0, s0, s5") for i in disasm(0x9983438, 0x9983440))),
        ("GetRuntimeKeyValue stores saturation unmodified at +0x38",
         any(i.mnemonic == "stp" and i.op_str == "s2, s3, [x0, #0x38]" for i in disasm(0x9983774, 0x9983790))),
        ("CalculateShaderUniformData calls ApplyMasterOnRuntimeData three times",
         sum(1 for i in disasm(CALC_UNIFORMS, CALC_UNIFORMS + 0x180)
             if i.mnemonic == "bl" and i.op_str == "#0x998337c") == 3),
        ("ConstrainValue's upper bound vector is (1, 2, 5, 5)",
         struct.unpack("<4f", open(SO, "rb").read()[UPPER:UPPER + 16]) == (1.0, 2.0, 5.0, 5.0)),
    ]
    for name, ok in checks:
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
        bad += not ok
    print("saturation-lane selftest", "passed" if not bad else f"FAILED ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else (main() or 0))
