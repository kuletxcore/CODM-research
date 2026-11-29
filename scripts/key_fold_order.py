#!/usr/bin/env python3
"""E-0495: the float32 operation order of the CPU key path, read from A-1.10 `libunity.so`.

    scripts/assemble_apk.sh && unzip -o workspace/apk/splits/split_config.arm64_v8a.apk \
        lib/arm64-v8a/libunity.so -d workspace/apk/a1
    workspace/tools/venv/bin/pip install capstone
    workspace/tools/venv/bin/python scripts/key_fold_order.py [--so PATH]
    python3 scripts/key_fold_order.py --selftest        # no game files: model-only checks

Disassembles (Capstone) three plain `il2cpp`/`.text` bodies and checks the instruction
sequences a bit-exact port depends on:

  0x348e2b4  CorrelatedColorTemperatureToRGB (native)  every polynomial = 2 x fmadd on float32
             .rodata coefficients, then fdiv (the 23 coefficients are read back and compared)
  0x9983720  ColorKey.GetRuntimeKeyValue                fmul g*0.587; fmadd r*0.299; fmadd
             b*0.114; fdiv 1/L; fdiv c/(1/L); fadd bri+1; fmul (1+bri)*c
  0x998337c  BCGSColorGradingSetting.ApplyMasterOnRuntimeData   wb = cct/L (fmadd luma);
             (wb*m.c)*(1+m.bri), then key*that; sat + (m.sat - 1)

then checks that scripts/grade_reference.py reproduces that order (white balance at 6500 K and
the neutral key0 to the last bit). Prints a short report; quotes no more than it needs.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_SHA256 = '7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9'
# 6500 K white balance with the fused order (computed exactly, see selftest).
WB6500 = (1.0364930629730225, 0.9777886271476746, 1.0186551809310913)
RODATA = {  # name -> .rodata VA of the float32 coefficient (VA == file offset in A-1.10)
    'split': 0x3be0e0, 'g0': 0x3bdf70, 'g1': 0x3bd7ec, 'g2': 0x3bdd48, 'gd0': 0x3bd8dc,
    'gd1': 0x3be3d0, 'gd2': 0x3bd740, 'r0': 0x3bea50, 'r1': 0x3bde08, 'r2': 0x3be3c8,
    'rd0': 0x3bdf6c, 'rd1': 0x3be1a8, 'G0': 0x3be3cc, 'G1': 0x3be274, 'G2': 0x3bd6a0,
    'Gd0': 0x3be334, 'Gd1': 0x3bdd44, 'b0': 0x3bdecc, 'b1': 0x3be1ac, 'b2': 0x3bd7f0,
    'bd0': 0x3bd7f4, 'bd1': 0x3be7bc, 'bd2': 0x3bec44,
}
EXPECT = {  # function -> mnemonic sequence of its float arithmetic (in order)
    'CCT 0x348e2b4': (0x348e2b4, 0x348e444, ['fdiv', 'fmul', 'fmadd', 'fmadd', 'fmadd', 'fmadd',
                     'fdiv', 'fmadd', 'fmadd', 'fmadd', 'fdiv', 'fmadd', 'fmadd', 'fmadd', 'fdiv',
                     'fmadd', 'fmadd', 'fmadd', 'fmadd', 'fdiv']),
    'GetRuntimeKeyValue 0x9983720': (0x9983734, 0x9983794, ['fmul', 'fmadd', 'fmadd', 'fdiv',
                     'fdiv', 'fdiv', 'fdiv', 'fadd', 'fmul', 'fmul', 'fmul']),
    'ApplyMasterOnRuntimeData 0x998337c': (0x9983404, 0x9983478, ['fmul', 'fmadd', 'fmadd',
                     'fdiv', 'fdiv', 'fmul', 'fdiv', 'fadd', 'fmul', 'fadd', 'fmul', 'fmul',
                     'fmul', 'fmul', 'fmul', 'fmul', 'fadd', 'fmul']),
}
ARITH = {'fadd', 'fsub', 'fmul', 'fdiv', 'fmadd', 'fmsub', 'fnmadd', 'fnmsub'}


def disasm(so):
    import capstone
    import hashlib
    data = open(so, 'rb').read()
    if hashlib.sha256(data).hexdigest() != SO_SHA256:
        raise SystemExit('not A-1.10 libunity.so')
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    report = {}
    for name, (lo, hi, want) in EXPECT.items():
        got = [i.mnemonic for i in md.disasm(data[lo:hi], lo) if i.mnemonic in ARITH]
        report[name] = ('ok' if got == want else f'MISMATCH {got}')
    coeff = {k: struct.unpack('<f', data[v:v + 4])[0] for k, v in RODATA.items()}
    report['23 coefficients == grade_reference._CCT'] = all(
        coeff[k] == G._CCT[k] for k in RODATA)
    return report


def selftest():
    from fractions import Fraction
    # fma32 is exact rounding of a*b+c, ties to even, including double-rounding traps
    a = G.f32(1 + 2 ** -12)
    assert G.fma32(a, a, 0.0) == G.f32(1 + 2 ** -11)
    assert G.fma32(a, a, 2 ** -60) == G.f32(1 + 2 ** -11 + 2 ** -23)
    assert G.round_f32_exact(Fraction(1) + Fraction(1, 2 ** 24)) == 1.0
    # the reference reproduces the fused-order white balance and folds it into key0 unchanged
    assert G.white_balance(6500.0) == WB6500, G.white_balance(6500.0)
    k0 = G.uniforms_from_code(G.parse_code(G.NEUTRAL_CODE))[0]
    assert tuple(k0[:3]) == WB6500 and k0[3] == 1.0
    # unfused products with double coefficients (the pre-E-0495 reading) give other bits
    t = G.f32(6.5)
    t2 = G.f32(t * t)
    old_g = G.f32(G.f32(G.f32(-399.809 + G.f32(414.271 * t)) + G.f32(111.543 * t2)) /
                  G.f32(G.f32(2779.24 + G.f32(164.143 * t)) + G.f32(84.7356 * t2)))
    new_g = G.cct_to_rgb(6500.0)[1]
    assert old_g != new_g, 'expected the last-bit difference E-0495 reports'
    print('selftest ok: fma32 ties, 6500 K white balance', WB6500)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--so', default=os.path.join(ROOT, 'workspace/apk/a1/lib/arm64-v8a/libunity.so'))
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    selftest()
    if a.selftest:
        return 0
    for k, v in disasm(a.so).items():
        print(f'{k:48s} {v}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
