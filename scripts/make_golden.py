"""Golden vectors for T-107/T-114: share code -> uniforms + 8-bit Uber output on a fixed linear-RGB grid (maths only, no game bytes). Usage: python3 scripts/make_golden.py [out.json]"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G
import uber_precision_model as U

N = [0, 0, 0, 0]
def code(rng=(30, 300, 1000, 1500), s=(0, 0, 0, 1000), d=(0, 0, 0, 1000), m=(0, 0, 0, 1000), b=(0, 0, 0, 1000)):
    return '_'.join(map(str, (0, 1) + tuple(rng) + tuple(s) + tuple(d) + tuple(m) + tuple(b)))
codes = {'neutral': code(), 'range-500_1000_600_700': code((500, 1000, 600, 700)),
         'range-600_700_200_300': code((600, 700, 200, 300), m=(500, 800, 0, 1000)),
         'range-equal': code((400, 400, 400, 400), d=(600, 900, 0, 1000)),
         'range-zero': code((0, 0, 0, 0), b=(100, 500, 0, 1000)),
         'range-max': code((5000, 5000, 5000, 5000), m=(300, 1000, 200, 1500)),
         'range-over': code((9000, 100, 7000, 50), s=(0, 0, 300, 1000))}
for gi, g in enumerate('sdmb'):
    for fi, (fname, vals) in enumerate([('hue', (1000, 500)), ('tint', (1000,)), ('bri', (-1000, 1000)),
                                         ('sat', (-1000, 0, 2000) if g == 's' else (0, 2000))]):
        for v in vals:
            grp = [0, 0, 0, 1000]; grp[fi] = v
            if fname == 'hue': grp[1] = 1000
            codes[f'{g}-{fname}-{v}'] = code(**{g: tuple(grp)})
rng = np.random.default_rng(107)
for i in range(16):
    r = lambda lo, hi: int(rng.integers(lo, hi + 1))
    gs = [(r(0, 1000), r(0, 1000), r(-1000, 1000), r(-1000 if z == 0 else 0, 2000)) for z in range(4)]
    codes[f'random-{i:02d}'] = code((r(0, 2000), r(0, 2000), r(0, 2000), r(0, 2000)), *gs)
lv = [0.0, 0.002, 0.01, 0.03, 0.08, 0.18, 0.35, 0.6, 1.0, 2.0, 5.0, 20.0]
grid = [(a, a, a) for a in lv] + [(r_, g_, b_) for r_ in (0.01, 0.2, 1.5) for g_ in (0.01, 0.2, 1.5) for b_ in (0.01, 0.2, 1.5)]
x = U.r32(np.array(grid))
cases = []
for name, c in codes.items():
    vals = G.parse_code(c)
    k0, k1, k2, kl = G.uniforms_from_code(vals)
    u = U.shader_uniforms(c)
    disp = U.uber_block(x, u, 'f32', fused=False)
    cases.append({'name': name, 'code': c, 'key0': k0, 'key1Delta': k1, 'key2Delta': k2, 'keyLerp': kl,
                  'rangeKeys': G.range_keys(*vals[2:6]),
                  'display': disp.tolist(), 'out8': U.to8_canvas(disp).tolist()})
json.dump({'about': 'T-107 golden: research float32 model, maths only', 'grid': x.tolist(), 'cases': cases},
          open(sys.argv[1] if len(sys.argv) > 1 else 'workspace/t107/golden.json', 'w'))
print(len(cases), 'cases')
