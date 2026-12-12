#!/usr/bin/env python3
"""Synthetic screenshot inverse studies; no game files. See issue #186–188.

Uses E-0080's stored-coefficient form (denominator 1), not the unscaled
shader-coefficient implementation in grade_reference.py (see #184/#189).
Outputs are model calculations, not game or screenshot measurements.
"""
import math
import grade_reference as g

A, B, C, D = g.PARAMS['aces_pack']['value']
WB = g.white_balance()
NEUTRAL = g.uniforms_from_code(g.parse_code(g.NEUTRAL_CODE))
APEX = g.uniforms_from_code(g.parse_code(
    '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000'))
FLOOR = 1e-4
WHITE = 50.001
GAMMA = g.PARAMS['inv_gamma']['value']


def tone(x):
    x = min(x, WHITE)
    return max(x * (A*x+B) / (x*(C*x+D)+1), FLOOR)


def display(x):
    return tone(x) ** GAMMA


def invert_display(y):
    """Return one inverse only for the strictly invertible interior."""
    if not math.isfinite(y) or y <= 0:
        raise ValueError('outside invertible domain')
    if y <= display(0.0) or y >= display(WHITE):
        raise ValueError('floor or white-point plateau')
    v = y ** (1/GAMMA)
    lo, hi = 0.0, WHITE
    for _ in range(80):
        m = (lo + hi) / 2
        if tone(m) < v:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def render(scene, uniforms, exposure=1):
    return tuple(display(c) for c in g.grade_linear(scene, uniforms, exposure))


def recover_neutral_source(source, exposure=1):
    return tuple(invert_display(c) / (w*exposure) for c, w in zip(source, WB))


def q8(x):
    # Synthetic output encoding: clamp and round to nearest, ties upward.
    return min(255, max(0, math.floor(x*255+0.5))) / 255


def quantify():
    """256 greys and three RGB patches; report display error and noninvertible samples."""
    scenes = [(i/255,)*3 for i in range(256)] + [(0.3,0.18,0.10), (0.08,0.24,0.45), (0.8,0.1,0.4), (0.0,0.0,0.0), (8.0,8.0,8.0), (60.0,60.0,60.0)]
    results = []
    for scene in scenes:
        source = render(scene, NEUTRAL)
        q = tuple(q8(c) for c in source)
        try:
            # Endpoint bytes are clipped/ambiguous; refuse to assert a unique inverse.
            if any(c == 0 or c == 1 for c in q):
                raise ValueError('clipped output code')
            recovered = recover_neutral_source(q)
        except ValueError:
            results.append((scene, None))
            continue
        truth = render(scene, APEX)
        result = render(recovered, APEX)
        results.append((scene, max(abs(a-b)*255 for a,b in zip(truth,result))))
    return results


def exposure_example():
    scene = (0.12, 0.22, 0.35)
    scene2 = tuple(2*x for x in scene)
    s1 = render(scene, NEUTRAL, 2)
    s2 = render(scene2, NEUTRAL, 1)
    target1 = render(scene, APEX, 2)
    target2 = render(scene2, APEX, 1)
    same_exposure1 = render(scene, APEX, 1)
    same_exposure2 = render(scene2, APEX, 1)
    return s1, s2, target1, target2, same_exposure1, same_exposure2


def main():
    rows = quantify()
    errors = [(e,s) for s,e in rows if e is not None]
    print('quantization samples', len(rows), 'noninvertible', len(rows)-len(errors),
          'maximum 8-bit channel error / scene', max(errors))
    print('exposure ambiguity source1 source2 target1 target2 target-same-exposure1/2')
    for row in exposure_example():
        print(tuple(round(x*255, 5) for x in row))
    print('collision: when effective saturation is zero, any equal-luma RGB pair has equal output')


if __name__ == '__main__':
    main()
