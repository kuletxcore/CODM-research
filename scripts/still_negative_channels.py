#!/usr/bin/env python3
"""T-96 / issue #234: does the still-image prototype carry the tone curve's negative-lane response?

E-0409 established that `CODM/PostEffect/Uber`'s tone curve is *unclamped below zero*: a lane
driven negative by saturation above 1 (legal on the Simple tab) or by a dark key goes through
`x(ax+b)/(x(cx+d)+e)` as-is, turns positive again below `x = -0.0119522`, and reaches the top
of the 8-bit range at `x <= -0.241658`. A strongly negative lane therefore comes out *bright*,
not black.

`scripts/filter_still.py` models the same curve, but its `curve()` clamps the input to
`[0, WHITE]` before the rational fit, so every negative lane becomes `curve(0) = 1e-4` and
displays as 4/255 instead of up to 255/255. This script:

  A. Re-derives E-0409's three landmarks on the reference curve (`grade_reference.aces_curve`)
     so the comparison below is anchored to the published numbers.
  B. Shows the two curves agree everywhere above zero (within one 8-bit code: the prototype
     uses the stored coefficients unscaled, an algebraically equal re-association) and differ
     only below zero, where the legacy form is a flat 4/255.
  C. Quantifies how often a *panel-valid* setting reaches the negative branch: a census over
     the Simple tab's hue x tint x saturation x brightness grid on a scene-linear grey ramp,
     reporting how many (setting, grey) pairs produce a negative pre-ACES lane and how negative.
  D. Runs the end-to-end transform on a synthetic picture with the legacy and the corrected
     curve and reports the per-pixel 8-bit difference.
  E. Asserts `filter_still.curve` now *is* the unclamped form (the fix), so a regression fails
     loudly. `--legacy` prints the pre-fix numbers from the recorded legacy shape without
     touching the module.

Usage:
  workspace/.venv/bin/python scripts/still_negative_channels.py
  workspace/.venv/bin/python scripts/still_negative_channels.py --selftest   # no Pillow needed
"""
from __future__ import annotations

import argparse
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as gr  # noqa: E402

FLOOR, WHITE = 1e-4, 50.001
# the floor's own display code: 1e-4 ** (1/2.2) * 255 = 3.9 -> 4
FLOOR_CODE = 4
A, B, C, D = gr.PARAMS['aces_pack']['value']
inv_gamma = gr.PARAMS['inv_gamma']['value']


def legacy_curve(x: float) -> float:
    """The pre-fix `filter_still.curve`: input clamped to [0, WHITE] first."""
    x = min(max(x, 0.0), WHITE)
    return max(x * (A * x + B) / (x * (C * x + D) + 1.0), FLOOR)


def prototype_curve(x: float) -> float:
    """The shipped `filter_still.curve`, imported so the check cannot drift from the module."""
    import filter_still
    return filter_still.curve(x)


def uber_curve(x: float) -> float:
    return gr.aces_curve((x,))[0]


def code(v: float) -> float:
    """Display value -> 8-bit code, as the still writer quantises it (floor(v*255 + 0.5))."""
    return math.floor(v * 255 + 0.5)


def check_landmarks():
    print('A. E-0409 landmarks on the reference curve')
    lo = -0.0119522
    print('   curve(%.7f) = %.6g  (the floor crossing, E-0409)' % (lo, uber_curve(lo)))
    assert abs(uber_curve(lo) - FLOOR) < 2e-4, uber_curve(lo)
    v200 = code(uber_curve(-0.2) ** inv_gamma)
    print('   curve(-0.2)      = %.6f -> %d/255  (E-0409: 229)' % (uber_curve(-0.2), v200))
    assert v200 == 229, v200
    clip = -0.241658
    print('   curve(%.6f)  = %.6f -> %d/255  (E-0409: clip at the top)'
          % (clip, uber_curve(clip), code(uber_curve(clip) ** inv_gamma)))
    assert code(uber_curve(clip) ** inv_gamma) >= 255
    # And it is *not* monotone below zero: that is the whole point of the bounce.
    assert uber_curve(-0.5) > uber_curve(-0.05)
    print('   ok   negative lanes bounce positive and clip; the curve is not monotone below 0')


def check_parity_above_zero():
    print('\nB. agreement above zero, divergence below')
    worst = 0
    for i in range(0, 2551):
        x = i / 250.0
        a = code(legacy_curve(x) ** inv_gamma)
        b = code(uber_curve(x) ** inv_gamma)
        worst = max(worst, abs(a - b))
    print('   |legacy - reference| over x in [0, 10.2], 2501 steps: <= %d code(s)' % worst)
    assert worst <= 1, worst
    print('   x        legacy   reference')
    for x in (-0.3, -0.24, -0.2, -0.12, -0.05, -0.012, 0.0, 0.5):
        print('   %-8.3f %-8d %d' % (x, code(legacy_curve(x) ** inv_gamma),
                                     code(uber_curve(x) ** inv_gamma)))
    assert code(legacy_curve(-0.2) ** inv_gamma) == FLOOR_CODE
    assert code(uber_curve(-0.2) ** inv_gamma) == 229
    assert code(FLOOR ** inv_gamma) == FLOOR_CODE
    print('   ok   below zero the legacy curve is a flat 4/255; the reference reaches 229')


def negative_lane_census():
    """How often a panel-valid setting drives a lane negative, and how far.

    A grey pixel cannot go negative through the saturation fold: `lerp(L, rgb, k)` returns L
    when rgb == L. It takes a *chromatic* pixel, whose complement channels sit below L, for a
    factor above 1 to push them past zero (E-0409's mechanism).
    """
    print('\nC. panel-valid settings that reach the negative branch (Simple tab)')
    pixels = {
        'red 0.5': (0.5, 0.0, 0.0), 'green 0.5': (0.0, 0.5, 0.0), 'blue 0.5': (0.0, 0.0, 0.5),
        'orange 0.4/0.2': (0.4, 0.2, 0.0), 'skin 0.62/0.44/0.35': (0.62, 0.44, 0.35),
        'sky 0.35/0.55/0.85': (0.35, 0.55, 0.85), 'foliage': (0.22, 0.35, 0.15),
        'grey 0.5': (0.5, 0.5, 0.5),
    }
    worst = None
    n_cases = 0
    n_neg = 0
    hit_settings = set()
    for hue_step in range(8):
        for tint in (0, 50, 100):
            for sat in (50, 60, 70, 80, 90, 100):
                for bri in (25, 50, 100):
                    vals = [0, 1, 30, 300, 1000, 1500,
                            int(round(hue_step * 125)), tint * 10, (bri - 50) * 20, sat * 20,
                            0, 0, 0, 1000, 0, 0, 0, 1000, 0, 0, 0, 1000]
                    u = gr.uniforms_from_code(vals)
                    n_cases += 1
                    for name, px in pixels.items():
                        out = gr.grade_linear(px, u)
                        m = min(out)
                        if m < 0.0:
                            n_neg += 1
                            hit_settings.add((hue_step, tint, sat, bri))
                            if worst is None or m < worst[0]:
                                worst = (m, hue_step, tint, sat, bri, name, out)
    print('   %d settings x %d pixels: %d pairs go negative, from %d distinct settings'
          % (n_cases, len(pixels), n_neg, len(hit_settings)))
    if worst:
        m, hs, tint, sat, bri, name, out = worst
        print('   most negative lane: %.4f  (swatch %d, tint %d, sat %d, bri %d, pixel %s)'
              % (m, hs, tint, sat, bri, name))
        print('   graded pre-ACES lanes %s' % (tuple(round(v, 4) for v in out),))
        print('   legacy display code %d vs reference %d'
              % (code(legacy_curve(m) ** inv_gamma), code(uber_curve(m) ** inv_gamma)))
    assert n_neg > 0, 'no panel-valid setting reached the negative branch: revisit E-0409'
    return worst


def check_transform():
    print('\nD. end-to-end transform on a synthetic picture (legacy clamp vs the fix)')
    try:
        from PIL import Image
        import filter_still as fs
    except ImportError as e:  # pragma: no cover
        print('   skipped (%s)' % e)
        return
    # Chromatic patches at several brightnesses: the census's negative-lane trigger.
    cols = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (128, 255, 0), (0, 128, 255),
            (255, 255, 0), (0, 255, 255), (255, 0, 255), (200, 140, 90), (16, 16, 16)]
    img = Image.new('RGB', (len(cols), 8))
    px = img.load()
    for y in range(8):
        for x, c in enumerate(cols):
            f = (y + 1) / 8.0
            px[x, y] = tuple(int(v * f) for v in c)
    # The census's worst panel-valid setting: Simple red at saturation 100 with no tint.
    vals = [0, 1, 30, 300, 1000, 1500, 0, 0, 1000, 2000, 0, 0, 0, 1000,
            0, 0, 0, 1000, 0, 0, 0, 1000]
    orig = fs.curve
    try:
        fs.curve = legacy_curve
        legacy = list(fs.transform(img, vals, 'srgb', 'neutral').getdata())
        fs.curve = uber_curve
        fixed = list(fs.transform(img, vals, 'srgb', 'neutral').getdata())
    finally:
        fs.curve = orig
    diffs = [max(abs(a - b) for a, b in zip(l[:3], f[:3])) for l, f in zip(legacy, fixed)]
    mx = max(diffs)
    nz = sum(1 for d in diffs if d)
    print('   pixels differing: %d / %d; largest |difference|: %d code(s)'
          % (nz, len(diffs), mx))
    i = diffs.index(mx)
    print('   worst pixel: input %s legacy %s fixed %s'
          % (img.getdata()[i], legacy[i][:3], fixed[i][:3]))
    assert mx >= 100, 'expected a large divergence once a lane goes negative, saw %d' % mx
    print('   ok   the lower clamp (not the transfer assumption) moves a pixel by %d codes' % mx)


def check_fix():
    print('\nE. the shipped prototype now uses the unclamped curve')
    import filter_still as fs
    for x in (-0.5, -0.241658, -0.2, -0.0119522, 0.0, 0.25, 1.0, 12.0):
        p, u = fs.curve(x), uber_curve(x)
        print('   curve(%+.7f) prototype %.6f reference %.6f' % (x, p, u))
        assert abs(p - u) <= 1e-3 * max(1.0, abs(u)), (x, p, u)
    # The fix must not disturb the inverse: its search interval is [0, WHITE].
    for v in (0.0, 0.05, 0.2, 0.5, 0.9):
        y = fs.curve(v)
        assert abs(fs.inverse_tone(y) - v) < 2e-3, (v, y, fs.inverse_tone(y))
    print('   ok   forward curve matches Uber and inverse_tone still inverts it')


def selftest():
    print('selftest: curve landmarks from their definitions (no binary, no Pillow)')
    assert abs(uber_curve(-0.0119522) - FLOOR) < 2e-4
    assert code(uber_curve(-0.2) ** inv_gamma) == 229
    assert code(FLOOR ** inv_gamma) == FLOOR_CODE
    assert code(legacy_curve(-0.2) ** inv_gamma) == FLOOR_CODE
    assert uber_curve(-0.5) > uber_curve(-0.05)
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    check_landmarks()
    check_parity_above_zero()
    negative_lane_census()
    check_transform()
    check_fix()
    print('\nall checks passed')


if __name__ == '__main__':
    main()
