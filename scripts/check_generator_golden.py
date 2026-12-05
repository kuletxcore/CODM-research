"""T-119: check Filter Lab's committed grade golden file (generator src/lib/uberGolden.json)
against the research model, scripts/uber_precision_model.py (unfused, as the file's schema says).

Usage: python3 scripts/check_generator_golden.py <generator-checkout>/src/lib/uberGolden.json
Maths only; no game bytes. Exits 1 on any byte difference.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uber_precision_model as U

g = json.load(open(sys.argv[1]))
x = U.r32(np.array(g['inputs']))
stats, codes = {}, set()
with np.errstate(all='ignore'):
    for c in g['cases']:
        codes.add(c['code'])
        u = U.shader_uniforms(c['code'])
        kd = max(float(np.max(np.abs(np.array(a) - np.array(b))))
                 for a, b in zip(c['keys'], (u['key0'], u['key1'], u['key2'], u['lerp'])))
        u['exposure'] = c['exposure']
        p = c['precision']
        d = U.uber_block(x, u, 'f32' if p == 'f32' else 'f16', fused=False, highp_input=(p == 'f16-highp-input'))
        o = np.where(np.isnan(d), 0, np.floor(np.clip(np.nan_to_num(d), 0, 1) * 255 + 0.5))
        diff = np.abs(o - np.array(c['out']))
        s = stats.setdefault(p, {'channels': 0, 'off': 0, 'worst': 0, 'key_abs_max': 0.0})
        s['channels'] += diff.size; s['off'] += int((diff > 0).sum())
        s['worst'] = max(s['worst'], int(diff.max())); s['key_abs_max'] = max(s['key_abs_max'], kd)
print(json.dumps({'cases': len(g['cases']), 'codes': len(codes), 'inputs': len(g['inputs']), 'by_precision': stats}, indent=1))
sys.exit(1 if any(s['off'] for s in stats.values()) else 0)
