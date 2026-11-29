#!/usr/bin/env python3
"""E-0501: score #239's Garena screenshots with the exact float32 Uber model (T-102 follow-up).

    workspace/tools/venv/bin/python scripts/t102_exact_fit.py --normal N.jpg --red R.jpg \\
        --base CODE --target NAME=CODE [--target NAME=CODE ...] [--crop X,Y,W,H] [--f16]

Known-source prediction. The normal frame was graded with --base, a constant-gain code (Simple
fields only: zero band deltas, unit saturation), so inverting the shader transfer at the centre of
each byte and dividing by E * key0 recovers the scene up to 8-bit and JPEG rounding. Each target
code is rendered with the Uber block in float32 (bit-identical to scripts/grade_reference.py), or
binary16 with --f16, for exposures E on a log grid over [0.5, 2]. Exposure enters after band
selection (E-0466), so E matters only through the band luma.

Scores on one crop, with no registration (shift 0, as the owner's tool found):
- exact RGB triplets and MAE, overall and by the normal frame's Rec.709 Y' band;
- the JPEG luma channel. These files use quantiser 1 for luma, so luma survives almost
  losslessly while chroma is 4:2:0.

Reads images from workspace/ only and prints numbers only (rule 2).
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uber_precision_model as M  # noqa: E402

BANDS = (('Y<85', 0, 85), ('Y85-169', 85, 170), ('Y>=170', 170, 256))


def load(path, crop):
    from PIL import Image
    im = Image.open(path)
    rgb = np.asarray(im.convert('RGB'))
    ycc = Image.open(path)
    ycc.draft('YCbCr', ycc.size)            # libjpeg output in YCbCr: decoded luma, no RGB round trip
    y = np.asarray(ycc)[:, :, 0] if ycc.mode == 'YCbCr' else None
    if crop:
        x0, y0, w, h = crop
        rgb = rgb[y0:y0 + h, x0:x0 + w]
        y = None if y is None else y[y0:y0 + h, x0:x0 + w]
    return rgb.reshape(-1, 3).astype(np.int64), (None if y is None else y.reshape(-1).astype(np.int64))


def jfif_y(rgb):
    return np.clip(np.floor(0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2] + 0.5), 0, 255)


def ceiling(off, on):
    """In-sample best exact count of any per-RGB lookup OFF -> ON (as owner_frame_parity.py)."""
    pk = lambda a: (a[:, 0] << 16) | (a[:, 1] << 8) | a[:, 2]  # noqa: E731
    pairs, counts = np.unique((pk(off) << 24) | pk(on), return_counts=True)
    starts = np.r_[0, np.flatnonzero(np.diff(pairs >> 24)) + 1]
    return int(np.maximum.reduceat(counts, starts).sum())


def score(pred, red, band_y, y_red):
    d = np.abs(pred - red)
    out = {'exact_rgb_pct': round(100 * float(np.mean(np.all(d == 0, axis=1))), 3),
           'mae': round(float(d.mean()), 3),
           'signed_rgb': [round(float(v), 2) for v in (pred - red).mean(axis=0)]}
    for name, lo, hi in BANDS:
        m = (band_y >= lo) & (band_y < hi)
        if m.any():
            out[name] = {'n': int(m.sum()), 'mae': round(float(d[m].mean()), 3),
                         'signed_rgb': [round(float(v), 2) for v in (pred[m] - red[m]).mean(axis=0)]}
    if y_red is not None:
        dy = np.abs(jfif_y(pred) - y_red)
        out['luma'] = {'within1_pct': round(100 * float(np.mean(dy <= 1)), 2),
                       'exact_pct': round(100 * float(np.mean(dy == 0)), 2), 'mae': round(float(dy.mean()), 3)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--normal', required=True)
    ap.add_argument('--red', required=True)
    ap.add_argument('--base', required=True, help='code live in the normal frame')
    ap.add_argument('--target', action='append', required=True, metavar='NAME=CODE')
    ap.add_argument('--crop', help='x,y,w,h')
    ap.add_argument('--f16', action='store_true', help='binary16 device (fused multiply-add)')
    ap.add_argument('--steps', type=int, default=61)
    a = ap.parse_args(argv)
    crop = tuple(int(v) for v in a.crop.split(',')) if a.crop else None
    normal, _ = load(a.normal, crop)
    red, y_red = load(a.red, crop)
    u0 = M.shader_uniforms(a.base)
    if not (u0['key0'][3] == 1 and np.all(u0['key0'][:3] > 0) and not np.any(u0['key1']) and not np.any(u0['key2'])):
        raise SystemExit('--base is not a constant-gain code; its source cannot be inverted per pixel')
    band_y = jfif_y(normal)
    packed = (normal[:, 0] << 16) | (normal[:, 1] << 8) | normal[:, 2]
    uniq, back = np.unique(packed, return_inverse=True)
    urgb = np.stack([(uniq >> 16) & 255, (uniq >> 8) & 255, uniq & 255], axis=1).astype(float)
    disp_inv = M._inverse_display(urgb, u0['pack']) / u0['key0'][None, :3]   # = E * scene
    grid = np.exp(np.linspace(np.log(0.5), np.log(2.0), a.steps))
    res = {'pixels': int(len(normal)), 'distinct_normal_rgb': int(len(uniq)),
           'per_rgb_ceiling_pct': round(100 * ceiling(normal, red) / len(normal), 2),
           'unchanged': score(normal, red, band_y, y_red), 'device': 'f16-fused' if a.f16 else 'f32', 'targets': {}}
    for spec in a.target:
        name, _, code = spec.partition('=')
        rows = []
        for E in grid:
            u = dict(M.shader_uniforms(code), exposure=float(E))
            out = M.uber_block(disp_inv / E, u, 'f16' if a.f16 else 'f32', fused=bool(a.f16))
            pred = M.to8_gpu(out)[back]
            rows.append((float(E), score(pred, red, band_y, y_red)))
        best = min(rows, key=lambda r: r[1]['mae'])
        at1 = min(rows, key=lambda r: abs(r[0] - 1.0))
        res['targets'][name] = {'code': code, 'E=1': at1[1], 'best_E': round(best[0], 4), 'at_best_E': best[1],
                                'mae_curve': [[round(E, 3), r['mae']] for E, r in rows[::max(1, a.steps // 12)]]}
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    sys.exit(main())
