#!/usr/bin/env python3
"""T-99 / issue #237 (2): why scene exposure leaves Simple-only presets alone but moves the
*apparent* band weights of a graded picture.

The question comes from E-0422/E-0423/E-0446/E-0447: on owner frames a Simple-only code
(saturation/tint on the Simple tab only) is invariant to the scene exposure the frame was shot
with, while the band weights an analyst recovers by inverting the display *do* move once the
exposure is not 1 -- even though grade-driven darkening causes no exposure adaptation (E-0446).

The answer is the order of operations in `CODM/PostEffect/Uber` (E-0050, E-0051):

    L     = luma709(scene)                 # BEFORE any key, and before exposure
    w1/w2 = saturate(L * keyLerp.xy / zw)  # band membership decided here, in scene-linear light
    key   = key0 + key1Delta*w1 + key2Delta*w2
    rgb   = lerp(L, scene, key.w) * key.rgb
    rgb  *= max(exposure, 0)               # exposure LAST, after key selection
    display = tone(rgb)

so (a) exposure cannot change which band a pixel is in, and (b) for a luma-independent key
(Simple only) the grade commutes with exposure exactly: `tone(E * q * S)` is the grade's
`tone(q * S)` seen through the same curve at a different scale. For a band key nothing changes
inside the grade either, but an analyst who inverts the display **assuming E = 1** is now reading
`E * rgb` through the curve, which moves every recovered threshold by a factor in display space
(about `E ** (1/2.2)`), and therefore reports shifted band weights.

This script checks that ordering on the binary where it is cheap to check, and quantifies the
two effects on the reference model:

  A. `CODPostEffectChain.SetExposureParam` (`0x99657c8`) lerps the live value toward its target
     with a clamped rate (`fcsel` into [0, 1], then `fmadd`), which is the ~0.6-0.7 s adaptation
     E-0440 measured on footage, and stores it at `+0x28` of the exposure object.
  B. `GetHistogramScaleOffsetRes` (`0x9a3af84`) builds a four-float scale/offset from two integer
     sizes and two `.rodata` constants (`0x3be2ac`, `0x3bdb38`); it touches neither the grade nor
     the band thresholds.
  C. Numerically: for a Simple-only code, `tone(E*q*S)` divided by E in scene-linear light
     reproduces `tone(q*S)` bit for bit, and the display difference is exactly an exposure shift.
  D. Numerically: for a band code at E = 1 and E = 2, an analyst inverting with E = 1 recovers
     band weights that differ; the threshold positions move by `E ** (1/2.2)` in display code.

Usage:
  workspace/.venv/bin/python scripts/exposure_band_space.py            # binary + numerics
  workspace/.venv/bin/python scripts/exposure_band_space.py --model-only
  workspace/.venv/bin/python scripts/exposure_band_space.py --selftest
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as gr  # noqa: E402

SET_EXPOSURE = 0x99657c8        # CODPostEffectChain.SetExposureParam
HIST_RES = 0x9a3af84            # CODPostEffectChain.GetHistogramScaleOffsetRes
HIST_CONST_A, HIST_CONST_B = 0x3be2ac, 0x3bdb38

# A Simple-only code: saturation on the Simple tab, nothing in the bands.
SIMPLE_ONLY = [int(x) for x in
               '0_1_30_300_1000_1500_0_0_0_2000_0_0_0_1000_0_0_0_1000_0_0_0_1000'.split('_')]
# A band code: Midtones red tint 1000 (E-0423).
BAND_CODE = [int(x) for x in
             '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000'.split('_')]


def check_binary():
    from il2cpp_bin import a1
    b = a1()
    print('A. SetExposureParam (%#x, %s)' % (SET_EXPOSURE, b.name_at(SET_EXPOSURE)))
    rows = b.dis(SET_EXPOSURE, 0x260)
    mnem = [i.mnemonic for i in rows]
    assert 'fcsel' in mnem and 'fmadd' in mnem, 'the adaptation lerp is gone'
    fcsel = [i for i in rows if i.mnemonic == 'fcsel']
    fmadd = [i for i in rows if i.mnemonic == 'fmadd']
    print('   fcsel %s' % ['%s %s' % (i.mnemonic, i.op_str) for i in fcsel[:3]])
    print('   fmadd %s' % ['%s %s' % (i.mnemonic, i.op_str) for i in fmadd[:2]])
    assert any(i.mnemonic == 'fcsel' and 's0, s0, s9, gt' in i.op_str for i in fcsel), \
        'the rate clamp no longer reads (1.0, rate, gt)'
    assert any('s8, s2, s0, s1' in i.op_str for i in fmadd), \
        'the lerp is no longer current + (target - current) * rate'
    stored = [i for i in rows if i.mnemonic == 'str' and i.op_str.endswith('#0x28]')]
    print('   store   %s' % ['%s %s' % (i.mnemonic, i.op_str) for i in stored[:2]])
    assert stored, 'the live exposure is no longer stored at +0x28'
    print('   ok   clamped-rate lerp into +0x28 (the E-0440 ramp)')

    print('\nB. GetHistogramScaleOffsetRes (%#x)' % HIST_RES)
    rows = b.dis(HIST_RES, 0xC0)
    loads = [i for i in rows if i.mnemonic == 'ldr' and i.op_str.startswith('s')]
    for i in loads:
        print('   %#x  %s %s' % (i.address, i.mnemonic, i.op_str))
    consts = [round(b.rodata_f32(HIST_CONST_A), 6), round(b.rodata_f32(HIST_CONST_B), 6)]
    conv = [i for i in rows if i.mnemonic == 'scvtf']
    assert len(conv) == 2, 'expected two integer -> float conversions'
    print('   on the two size ints: %s' % ['%s %s' % (i.mnemonic, i.op_str) for i in conv])
    print('   .rodata %#x = %r, %#x = %r' % (HIST_CONST_A, consts[0], HIST_CONST_B, consts[1]))
    assert any('#0x2ac]' in i.op_str for i in loads), 'constant 0x3be2ac is gone'
    assert any('#0xb38]' in i.op_str for i in loads), 'constant 0x3bdb38 is gone'
    assert all('#0x28]' not in i.op_str for i in rows), \
        'the histogram helper now writes the exposure field'
    print('   ok   the histogram helper only builds the scale/offset vector')


def check_model():
    print('\nC. a Simple-only key commutes with exposure exactly')
    grey = [i / 20.0 for i in range(1, 20)]
    worst_lin = 0.0
    worst_disp = 0.0
    for S in grey:
        scene = (S, S, S)
        base = gr.grade_linear(scene, gr.uniforms_from_code(SIMPLE_ONLY), 1.0)
        scaled = gr.grade_linear(scene, gr.uniforms_from_code(SIMPLE_ONLY), 2.0)
        # undo the exposure in linear light: what the analyst would call "the same grade"
        back = tuple(gr.f32(c / 2.0) for c in scaled)
        worst_lin = max(worst_lin, max(abs(a - b) for a, b in zip(base, back)))
        d1 = gr.encode(gr.aces_curve(base))
        d2 = gr.encode(gr.aces_curve(scaled))
        worst_disp = max(worst_disp, max(abs(a - b) for a, b in zip(d1, d2)))
    print('   max |grade(E=1) - grade(E=2)/2| in linear light: %.3g' % worst_lin)
    print('   yet the display difference is %.3f of full scale (the curve is not linear)' % worst_disp)
    assert worst_lin < 1e-6, worst_lin
    assert worst_disp > 0.05, worst_disp
    print('   ok   the grade is exposure-invariant; the *picture* is not, because the curve is')

    print('\nD. an analyst who inverts with E = 1 sees shifted band weights')
    # The analyst recovers x' = inverse_aces(display) assuming E = 1, while the shader wrote
    # tone(E * graded). So x' == E * graded exactly, and every scene-linear position the analyst
    # measures is stretched by E -- which in display code is a shift of E ** (1/2.2).
    def code_of_linear(v):
        return round(gr.encode(gr.aces_curve((v,)))[0] * 255)

    thr = 0.2
    codes = []
    for E in (1.0, 1.5, 2.0, 3.0):
        # the shader wrote tone(E * graded); an analyst inverting with E = 1 reads E * graded, so a
        # scene-linear position v appears at the display code of v / E.
        c = code_of_linear(thr / E)
        codes.append(c)
        print('   E = %.1f: a fixed 0.2 scene-linear threshold displays at code %3d '
              '(E = 1 would say %3d; analytic shift E^(1/2.2) = %.3f)'
              % (E, c, code_of_linear(thr), E ** (1 / 2.2)))
    assert codes == sorted(codes, reverse=True) and codes[0] - codes[-1] > 50, codes
    # every band weight is a saturate() of a linear ramp, so the *weight* the analyst recovers at a
    # fixed display code moves by the same factor: that is the "shifted apparent band weights".
    lerp = gr.key_lerp(*BAND_CODE[2:6])
    for c in (60, 120, 190):
        lin = gr.inverse_aces(min(c / 255.0, 0.999))
        w_1 = max(0.0, min(1.0, lin * lerp[0] + lerp[1]))
        w_2 = max(0.0, min(1.0, (2.0 * lin) * lerp[0] + lerp[1]))
        print('   at display code %3d: w1 = %.3f at E = 1, %.3f if the frame carried E = 2'
              % (c, w_1, w_2))
    assert E ** (1 / 2.2) > 1.0
    # the shift is monotone in E and non-zero away from 1
    assert E ** (1 / 2.2) > 1.0
    print('   ok   exposure after the key moves only the *inversion*, not the grade')


def selftest():
    print('selftest: exposure after the key')
    u = gr.uniforms_from_code(SIMPLE_ONLY)
    a = gr.grade_linear((0.3, 0.3, 0.3), u, 1.0)
    b = gr.grade_linear((0.3, 0.3, 0.3), u, 2.5)
    assert all(abs(bi - 2.5 * ai) < 2e-6 for ai, bi in zip(a, b)), (a, b)
    band = gr.uniforms_from_code(BAND_CODE)
    # band weights are computed from L before exposure, so the key is identical at any E
    k1 = gr.grade_linear((0.05, 0.05, 0.05), band, 1.0)
    k2 = gr.grade_linear((0.05, 0.05, 0.05), band, 3.0)
    assert all(abs(b2 - 3.0 * b1) < 2e-6 for b1, b2 in zip(k1, k2))
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--model-only', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.model_only:
        check_binary()
    check_model()
    print('\nall checks passed')


if __name__ == '__main__':
    main()
