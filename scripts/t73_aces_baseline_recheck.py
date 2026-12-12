#!/usr/bin/env python3
"""T-73: recompute E-0349's neutral-baseline numbers with the corrected ACES upload scale.

PR #183's `neutral_baseline_experiment.py` used the repo's `grade_reference.aces_curve`,
which (before PR #189 / E-0323) multiplied the *stored* profile coefficients by a
denominator of 0.14 without applying E-0056's upload scale.  This script runs the
exact same synthetic cases twice: once with that old curve, once with the corrected
curve (stored quadruple x 0.14, float32 at each step).  Nothing here is an in-game
observation: all numbers are model-to-model display levels (L2).

Usage:
    python3 scripts/t73_aces_baseline_recheck.py --selftest
    python3 scripts/t73_aces_baseline_recheck.py

Reads only scripts/grade_reference.py in this repo; no game files, packs,
footage, images or client execution.
"""
from __future__ import annotations

import sys

import grade_reference as g

NEUTRAL = g.parse_code(g.NEUTRAL_CODE)
APEX = g.parse_code("0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000")
WARM = g.parse_code("0_1_30_300_1000_1500_156_130_240_700_190_130_-40_980_131_310_220_900_0_0_0_1000")
SCENES = ((0.18, 0.18, 0.18), (0.30, 0.18, 0.10), (0.08, 0.24, 0.45))
CASES = (("neutral", NEUTRAL, 6500), ("apex", APEX, 6500), ("warm", WARM, 6500),
         ("neutral@4500K-source", NEUTRAL, 4500), ("neutral@11000K-source", NEUTRAL, 11000))
REFERENCE_CURVE = g.aces_curve  # whatever grade_reference ships; restored after each run


def OLD_CURVE(rgb, aces=None, scale=None, white_point=None, epsilon=None):
    """The pre-E-0323 reference: *stored* quadruple with the shader's +0.14 denominator.

    Written out explicitly because grade_reference.aces_curve now carries the E-0323 fix,
    so aliasing it would make the "old" run identical to the corrected one.
    """
    P = g.PARAMS
    aces = aces if aces is not None else P["aces_pack"]["value"]
    scale = scale if scale is not None else P["aces_scale"]["value"]
    white_point = white_point if white_point is not None else P["white_point"]["value"]
    epsilon = epsilon if epsilon is not None else P["white_point_epsilon"]["value"]
    pack = tuple(g.f32(v) for v in aces)
    top = g.f32(white_point + epsilon)
    out = []
    for x in rgb:
        x = g.f32(x)
        if x > top:
            x = top
        num = g.f32(x * g.f32(g.f32(pack[0] * x) + pack[1]))
        den = g.f32(g.f32(g.f32(x * g.f32(g.f32(pack[2] * x) + pack[3]))) + g.f32(scale))
        y = g.f32(num / den) if den != 0.0 else 0.0
        out.append(g.f32(max(y, g.f32(1e-4))))
    return tuple(out)


def corrected_curve(rgb, aces=None, scale=None, white_point=None, epsilon=None):
    """E-0056: uploaded pack = stored quadruple x 0.14, then the shader rational."""
    P = g.PARAMS
    aces = aces if aces is not None else P["aces_pack"]["value"]
    scale = scale if scale is not None else P["aces_scale"]["value"]
    white_point = white_point if white_point is not None else P["white_point"]["value"]
    epsilon = epsilon if epsilon is not None else P["white_point_epsilon"]["value"]
    pack = tuple(g.f32(g.f32(v) * g.f32(scale)) for v in aces)
    top = g.f32(white_point + epsilon)
    out = []
    for x in rgb:
        x = g.f32(x)
        if x > top:
            x = top
        num = g.f32(x * g.f32(g.f32(pack[0] * x) + pack[1]))
        den = g.f32(g.f32(g.f32(x * g.f32(g.f32(pack[2] * x) + pack[3]))) + scale)
        y = g.f32(num / den) if den != 0.0 else 0.0
        out.append(g.f32(max(y, g.f32(1e-4))))
    return tuple(out)


def experiment(scene, target, source_temperature=6500.0, temperature=6500.0):
    """Identical to PR #183's E-0349 experiment; g.aces_curve selects the curve."""
    n = g.uniforms_from_code(NEUTRAL, source_temperature)
    target_u = g.uniforms_from_code(target, temperature)
    source = g.grade_display_from_linear(scene, n)
    truth = g.grade_display_from_linear(scene, target_u)
    recovered = tuple(g.inverse_aces(c) for c in g.decode(source))
    naive = g.grade_display_from_linear(recovered, target_u)
    wb = g.white_balance(source_temperature)
    scene_recovered = tuple(g.f32(c / w) for c, w in zip(recovered, wb))
    corrected = g.grade_display_from_linear(scene_recovered, target_u)
    return source, truth, naive, corrected


def rows(curve):
    g.aces_curve = curve
    out = []
    for name, target, source_temperature in CASES:
        for scene in SCENES:
            source, truth, naive, corrected = experiment(scene, target, source_temperature)
            levels = lambda x: tuple(round(255.0 * (a - b), 4) for a, b in zip(x, truth))
            out.append((name, scene, levels(naive), levels(corrected)))
    g.aces_curve = REFERENCE_CURVE
    return out


def selftest():
    assert abs(corrected_curve((0.18,) * 3)[0] - 0.266898) < 5e-7, corrected_curve((0.18,) * 3)
    assert abs(OLD_CURVE((0.18,) * 3)[0] - 0.424011) < 5e-7, OLD_CURVE((0.18,) * 3)
    # Neutral target, neutral source, mid-grey: E-0349's headline row.
    old = rows(OLD_CURVE)
    new = rows(corrected_curve)
    assert len(old) == len(new) == 15
    assert tuple(round(x, 4) for x in old[0][3]) == (0.0, 0.0, 0.0)
    assert max(abs(x - y) for o, n in zip(old, new)
               for x, y in zip(o[2], n[2])) > 0.01
    print("selftest: x=0.18 old 0.424011 -> corrected 0.266898; 15 E-0349 rows recomputed")
    return 0


def main():
    old = rows(OLD_CURVE)
    new = rows(corrected_curve)
    print("E-0349 rows, corrected-minus-truth in 8-bit display levels (unquantized)")
    print(f"{'case':22s} {'scene':20s} {'old naive':>26s} {'new naive':>26s} {'old fixed':>26s} {'new fixed':>26s}")
    for o, n in zip(old, new):
        fmt = lambda v: "(" + ",".join(f"{x:+.4f}" for x in v) + ")"
        print(f"{o[0]:22s} {str(o[1]):20s} {fmt(o[2]):>26s} {fmt(n[2]):>26s} {fmt(o[3]):>26s} {fmt(n[3]):>26s}")
    max_shift = max(abs(x - y) for o, n in zip(old, new)
                    for x, y in zip(o[2], n[2]))
    max_fixed = max(abs(x) for _, _, _, fixed in new for x in fixed)
    print(f"max |new naive - old naive| = {max_shift:.4f} levels; "
          f"max |new corrected - truth| = {max_fixed:.6f} levels")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())
