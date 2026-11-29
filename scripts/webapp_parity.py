#!/usr/bin/env python3
"""T-97 / issue #236: exact parity of the web app's painter, and the neutral-baseline error.

Two questions, one harness, no footage needed:

  1. **Does the shipped painter reproduce the game?** Build a synthetic *ground truth* pair with
     `grade_reference.py`'s forward model (the code-derived one):
         OFF = encode(aces(WB6500 * S))                 # a neutral-code screenshot of scene S
         ON  = encode(aces(grade_linear(S, C)))         # the same scene under code C
     then run the web app's painter on OFF and compare its output code-for-code with ON. Reported
     as an exact-match percentage, max and mean |error|, and per luma band. This is the "exact RGB
     matches" half of the issue; the complement (100 - mean |e|/255) is printed too, but it hides a
     two-code error and an exact match equally well, which is the point.

  2. **Does undoing the neutral gain first help?** The source screenshot already carries the
     neutral code's grade, which is the shipped 6500 K white balance (1.0365, 0.9778, 1.0187). The
     shipped painter divides that out of the *keys* but not out of the *pixel*, so its luma and its
     saturation fold run on a white-balanced colour instead of the scene's. The `neutral-undo`
     variant divides the decoded pixel by the same per-channel gain first, which is what the
     shader structure requires (the game computes `L = luma(rgb)` from the scene, before any key).
     Neither variant is tuned on the data: both are fixed by the code.

Where this replaces the issue's footage step: the owner clip N-lKP61yytc is not in this repo
snapshot (`evidence/media/owner-video-new-code-testing-*/` holds only `README.md` and
`SHA256SUMS`; the joined MP4 is not present), so the frame-pair rerun cannot be repeated here.
The synthetic pair is strictly stronger for question 1 -- it isolates the painter from
registration, encoder noise and the unknown baseline -- and the harness is the same one
`calibrate_footage.py --model webapp` runs on frames when they are restored.

Usage:
  node --version                                   # needs >= 22.6 for --experimental-strip-types
  workspace/.venv/bin/python scripts/webapp_parity.py \
      --webapp workspace/generator/src/lib/codm.ts
  workspace/.venv/bin/python scripts/webapp_parity.py --selftest
"""
from __future__ import annotations

import argparse
import json
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as gr  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HARNESS = os.path.join(ROOT, 'scripts', 'webapp_grade.mjs')
BANDS = ((0, 85, "Y'<85"), (85, 170, "85<=Y'<170"), (170, 256, "Y'>=170"))

CODES = {
    'neutral': '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000',
    # E-0444, the owner's Midtones/share-export recording
    'owner-midtones': '0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000',
    # E-0403, Kith's on-screen settings
    'kith': '0_1_30_300_1000_1500_0_0_0_1000_612_50_1000_1300_12_10_600_1300_125_10_0_600',
    # E-0423's Midtones red tint 1000
    'midtones-red': '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000',
    # a full-strength Simple saturation, where the negative lanes live (E-0409)
    'simple-sat-max': '0_1_30_300_1000_1500_0_0_0_2000_0_0_0_1000_0_0_0_1000_0_0_0_1000',
}


def scene_grid(n_random=64, seed=7):
    """A fixed set of scene-linear colours: greys, saturated patches, and a seeded random set."""
    px = []
    for i in range(17):
        px.append((i / 16.0,) * 3)
    for v in (0.05, 0.15, 0.35, 0.6, 0.9):
        for c in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (0, 1, 1), (1, 0, 1)):
            px.append(tuple(v * x for x in c))
    px += [(0.62, 0.44, 0.35), (0.35, 0.55, 0.85), (0.22, 0.35, 0.15), (0.98, 0.98, 0.98)]
    rnd = random.Random(seed)
    for _ in range(n_random):
        px.append(tuple(rnd.random() for _ in range(3)))
    return px


def quantise(linear):
    """Forward model: tone curve, display encode, 8-bit. Uint8ClampedArray rounds half to even."""
    disp = gr.encode(gr.aces_curve(linear))
    return tuple(min(255, max(0, int(round(c * 255)))) for c in disp)


def ground_truth(values, scene):
    wb = gr.white_balance()
    off = quantise(tuple(gr.f32(gr.f32(c) * wb[i]) for i, c in enumerate(scene)))
    on = quantise(gr.grade_linear(scene, gr.uniforms_from_code(values)))
    return off, on


NEUTRAL_VALUES = [int(x) for x in
                  '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000'.split('_')]


def preview_uniforms(values):
    """`previewKeys` from the web app, rebuilt from the reference: absolute keys / neutral keys."""
    f = gr.f32

    def bands(v):
        k0, k1, k2, lerp = gr.uniforms_from_code(v)
        shadow = tuple(k0[i] for i in range(4))
        mid = tuple(f(k0[i] + k1[i]) for i in range(3)) + (f(k0[3] + k1[3]),)
        high = tuple(f(mid[i] + k2[i]) for i in range(3)) + (f(mid[3] + k2[3]),)
        return shadow, mid, high, lerp

    a = bands(values)
    n = bands(NEUTRAL_VALUES)
    rel = []
    for i in range(3):
        rel.append(tuple(f(a[i][j] / n[i][j]) if j < 3 else a[i][j] for j in range(4)))
    sh, mi, hi = rel
    key0 = sh
    key1 = tuple(f(mi[j] - sh[j]) for j in range(4))
    key2 = tuple(f(hi[j] - mi[j]) for j in range(4))
    return key0, key1, key2, a[3]


def paint_relative(values, off_pixel):
    """The code-derived model with the web app's own convention: relative keys, no baseline undo.

    This is the structural twin of `applyGrade` written in Python. If the web app's numbers match
    this and not the game, the difference is the convention, not a bug in the app.
    """
    rel = preview_uniforms(values)
    lin = tuple(gr.inverse_aces(c) for c in gr.decode(tuple(v / 255.0 for v in off_pixel)))
    return quantise_linear(gr.grade_linear(lin, rel))


def quantise_linear(linear):
    disp = gr.encode(gr.aces_curve(linear))
    return tuple(min(255, max(0, int(round(c * 255)))) for c in disp)


def paint_absolute(values, off_pixel):
    """The same convention as `neutral-undo`, written with the reference model: the parity twin."""
    wb = gr.white_balance()
    lin = tuple(gr.f32(gr.inverse_aces(c) / wb[i])
                for i, c in enumerate(gr.decode(tuple(v / 255.0 for v in off_pixel))))
    return quantise_linear(gr.grade_linear(lin, gr.uniforms_from_code(values)))


def run_harness(webapp, code, pixels, variant):
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, 'in.rgb')
        outp = os.path.join(td, 'out.rgb')
        with open(inp, 'wb') as f:
            f.write(bytes(v for px in pixels for v in px))
        cmd = ['node', '--experimental-strip-types', HARNESS, webapp, code, inp, outp,
               '--variant', variant]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit('harness failed (%d):\n%s\n%s' % (r.returncode, r.stdout, r.stderr))
        raw = open(outp, 'rb').read()
    return [tuple(raw[i:i + 3]) for i in range(0, len(raw), 3)]


def stats(pred, truth, offs):
    """Exact-match %, max|e|, mean|e|, and the per-band breakdown on the OFF luma."""
    n = len(pred) * 3
    exact = sum(1 for p, t in zip(pred, truth) for a, b in zip(p, t) if a == b)
    errs = [abs(a - b) for p, t in zip(pred, truth) for a, b in zip(p, t)]
    bands = {name: [] for _, _, name in BANDS}
    for p, t, o in zip(pred, truth, offs):
        y = gr.encode(gr.decode(tuple(c / 255.0 for c in o)))  # display luma of the OFF pixel
        L = (0.2126 * y[0] + 0.7152 * y[1] + 0.0722 * y[2]) * 255
        for lo, hi, name in BANDS:
            if lo <= L < hi:
                bands[name].extend(abs(a - b) for a, b in zip(p, t))
                break
    return {
        'exact_pct': 100.0 * exact / n,
        'max': max(errs),
        'mean': sum(errs) / n,
        'fixed': 100.0 - (sum(errs) / n) / 255.0 * 100.0,
        'bands': {k: (sum(v) / len(v) if v else 0.0) for k, v in bands.items()},
        'n': n,
    }


def run(webapp, quiet=False):
    scenes = scene_grid()
    rows = []
    for name, code in CODES.items():
        values = [int(x) for x in code.split('_')]
        offs, ons = [], []
        for s in scenes:
            o, n = ground_truth(values, s)
            offs.append(o)
            ons.append(n)
        shipped = run_harness(webapp, code, offs, 'shipped')
        undo = run_harness(webapp, code, offs, 'neutral-undo')
        rel = [paint_relative(values, o) for o in offs]
        abso = [paint_absolute(values, o) for o in offs]
        rows.append((name, code, stats(shipped, ons, offs), stats(undo, ons, offs),
                     stats(rel, ons, offs), stats(abso, ons, offs)))
        if not quiet:
            print('%-14s %s' % (name, code))
            for label, st in (('shipped     ', rows[-1][2]), ('neutral-undo', rows[-1][3]),
                              ('model-relative', rows[-1][4]),
                              ('model-absolute', rows[-1][5])):
                b = st['bands']
                print('   %s exact %5.1f%%  max %3d  mean %5.2f  (100-|e|/255 %5.1f)  '
                      'bands %4.2f/%4.2f/%4.2f'
                      % (label, st['exact_pct'], st['max'], st['mean'], st['fixed'],
                         b["Y'<85"], b["85<=Y'<170"], b["Y'>=170"]))
    return rows


def selftest():
    print('selftest: the ground-truth pair and the divergence mechanism')
    values = [int(x) for x in CODES['simple-sat-max'].split('_')]
    # 1. the neutral code's forward grade is the white-balance multiply alone
    wb = gr.white_balance()
    assert gr.uniforms_from_code([int(x) for x in CODES['neutral'].split('_')])[0][:3] == wb
    # 2. a pure grey under the saturation code keeps zero chroma, so the two variants agree there
    s = (0.4, 0.4, 0.4)
    off, on = ground_truth(values, s)
    # a grey pixel has no chroma to fold, so the code changes nothing but the shipped WB
    assert max(abs(a - b) for a, b in zip(off, on)) <= 1, (off, on)
    # 3. a saturated colour differs, which is the mechanism the variants disagree on
    s = (0.5, 0.05, 0.02)
    off, on = ground_truth(values, s)
    assert abs(on[0] - on[2]) >= 20, on
    print('   neutral key = WB6500 =', tuple(round(x, 4) for x in wb))
    print('   grey 0.4  OFF %s  ON %s' % (off, on))
    print('   red  0.5  OFF %s  ON %s' % (off, on))
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--webapp', default=os.path.join(ROOT, 'workspace/generator/src/lib/codm.ts'))
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not os.path.exists(a.webapp):
        raise SystemExit('missing %s (clone kuletxcore/CODM-share-code-generator at the branch '
                         'under test into workspace/generator)' % a.webapp)
    rows = run(a.webapp)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump([{'name': n, 'code': c, 'shipped': s, 'neutral_undo': u,
                        'model_relative': m, 'model_absolute': a}
                       for n, c, s, u, m, a in rows], f, indent=2)
        print('wrote', a.json)
    # The claim this script exists for: the shipped painter *is* the relative-key model, and the
    # neutral-undo variant *is* the absolute model. If a later edit breaks either identity, the
    # parity numbers stop meaning what the Evidence entry says.
    for name, code, shipped, undo, rel, abso in rows:
        for a, b in ((shipped, rel), (undo, abso)):
            # same painter to within one code on the odd pixel (f32 reconstruction order)
            assert abs(a['max'] - b['max']) <= 1 and abs(a['mean'] - b['mean']) < 0.01, (name, a, b)
    print('\nok   shipped == model-relative and neutral-undo == model-absolute on every code')
    s_best = max(r[2]['exact_pct'] for r in rows)
    u_best = max(r[3]['exact_pct'] for r in rows)
    print('\nbest case: shipped %.1f %% exact, neutral-undo %.1f %% exact' % (s_best, u_best))


if __name__ == '__main__':
    main()
