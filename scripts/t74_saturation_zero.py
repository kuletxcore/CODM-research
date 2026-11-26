#!/usr/bin/env python3
"""T-74: Saturation 0 does not remove a zone's tint in the shipped single-key grade.

Code-derived facts (E-0046, E-0176-E-0178, E-0050):

    zone key.w = zone.saturation                  (raw/1000)
    key.w      = zone.saturation + simple.saturation - 1
    rgb        = lerp(L, rgb, key.w)              (luma-preserving)
    rgb        = key.rgb * rgb                    (tint + brightness)

With the neutral Simple saturation of 1 and a zone saturation of 0, `key.w` is 0:
the first operation replaces the pixel by its Rec.709 luma L, then the *still
nonzero* key.rgb multiplies that grey.  This script computes the uploaded keys
and display values for a concrete share code, with the shipped 6500 K white
balance and the corrected ACES upload scale (E-0056/E-0324).  It uses no game
files, packs, footage or client execution; outputs are model predictions (L2
arithmetic on L3 code facts), not game observations.

Usage:
    python3 scripts/t74_saturation_zero.py --selftest
    python3 scripts/t74_saturation_zero.py
"""
from __future__ import annotations

import sys

import grade_reference as g
from t73_aces_baseline_recheck import corrected_curve

# Neutral code, with only the Midtones group changed.
# Field order per group: hue, tint, brightness, saturation (E-0180).
MID_TINTED = (500, 1000, 0, 0)      # cyan sector in this reference, Saturation 0
MID_NEUTRAL = (500, 0, 0, 1000)     # control: same hue, no tint, neutral saturation
PATCHES = ((0.4, 0.4, 0.4), (0.1, 0.4, 0.4), (0.4, 0.2, 0.1))


def with_mid(group):
    code = list(g.parse_code(g.NEUTRAL_CODE))
    code[14:18] = list(group)
    return code


def key_at(uniforms, patch):
    """The shader's per-pixel interpolated vec4 before the saturation multiply."""
    L = g.f32(g.luma709(patch))
    lerp = uniforms[3]
    w1 = g._sat(g.f32(g.f32(L * lerp[0]) + lerp[1]))
    w2 = g._sat(g.f32(g.f32(L * lerp[2]) + lerp[3]))
    return tuple(
        g.f32(g.f32(uniforms[0][i] + g.f32(uniforms[1][i] * w1)) + g.f32(uniforms[2][i] * w2))
        for i in range(4)
    )


def report():
    g.aces_curve = corrected_curve
    codes = (("sat0+tint", with_mid(MID_TINTED)),
             ("sat100+tint0", with_mid(MID_NEUTRAL)),
             ("neutral", g.parse_code(g.NEUTRAL_CODE)))
    for name, code in codes:
        u = g.uniforms_from_code(code)
        print(f"# {name}: code(14:18)={code[14:18]}")
        for patch in PATCHES:
            k = key_at(u, patch)
            disp = g.grade_display_from_linear(patch, u)
            print(f"  scene={patch} key=({', '.join(f'{x:.5f}' for x in k)}) "
                  f"display8=({', '.join(f'{255 * x:.2f}' for x in disp)})")
    return codes


def selftest():
    g.aces_curve = corrected_curve
    codes = report()
    tinted = g.uniforms_from_code(codes[0][1])
    # At the grey patch the Midtones band is fully open and Highlights closed,
    # so the composed alpha lane is exactly the Midtones saturation: 0.
    key = key_at(tinted, PATCHES[0])
    assert abs(key[3]) < 1e-6, key
    assert abs(key[0]) < 1e-6 and key[1] > 0.5 and key[2] > 0.5, key
    d = [255 * x for x in g.grade_display_from_linear(PATCHES[0], tinted)]
    assert d[1] > 150 and d[2] > 150 and d[0] < 10, d
    # The grey patch with no tint or saturation change stays essentially grey
    # apart from the shipped 6500 K white-balance vector (E-0302).
    neutral = g.uniforms_from_code(codes[2][1])
    d0 = [255 * x for x in g.grade_display_from_linear(PATCHES[0], neutral)]
    assert max(d0) - min(d0) < 4.0, d0
    print("selftest passed: key.w = 0 with Saturation 0, tint multiplier survives")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else (report() or 0))
