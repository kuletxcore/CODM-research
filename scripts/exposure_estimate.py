#!/usr/bin/env python3
"""Per-screenshot exposure estimate for the Uber grade (docs/PARITY_ENDSTATE.md step 5).

    python3 scripts/exposure_estimate.py --selftest
    python3 scripts/exposure_estimate.py --normal N.jpg --graded G.jpg --base CODE --code CODE \\
        [--crop X,Y,W,H] [--shift 0|auto|DY,DX] [--band-luma jfif|709] [--json]
    python3 scripts/exposure_estimate.py --video CLIP.mp4 --t0 S --t1 S --crop X,Y,W,H \\
        --base CODE [--code CODE] [--shift auto] ...

Model (E-0466, E-0481, E-0494, E-0501). The source still was rendered with --base at an unknown
exposure E: byte = enc(aces(E * key_base(L_raw) * c_raw)). Inverting the shader transfer at the
centre of each byte gives E * key_base * c_raw; dividing by the base key gives E * c_raw. For a
candidate E the raw scene c_raw = that / E is graded with --code by the exact float32 Uber block
(scripts/uber_precision_model.py: uber_block, bit-identical to grade_reference.py) with exposure E
after the key, and compared with the graded still. Without --code the script scores the copy
(graded predicted by source) as an A-A control.

Fit. E minimises the mean absolute channel error (the Laplace maximum-likelihood fit; --loss
huber for a Huber loss) over unclipped pixels, on a 241-point log grid over [0.5, 2] refined with
a 0.05 % grid around the minimum. Clip mask: the ACES shoulder is not invertible, so pixels whose
source has any channel at or above --clip-src (default 232, display 0.91: scene luma >= ~1) or
whose graded still has any channel at or above --clip-dst (default 250) are left out of the fit.
Confidence interval: per-block loss curves (--block px squares) resampled with replacement
(--boot draws); the 2.5/97.5 % quantiles of the bootstrap argmin.

The x2 ambiguity. The grade loss usually has one basin; any secondary local minimum within 10 %
of the best loss is listed. The R11G11B10F lattice cue (E-0498) is used only for lossless input
(--lattice on, or auto for PNG/PPM/BMP sources): the share of source channels (bytes 13-234)
whose byte interval divided by E' and the base key contains a lattice point, over E' on a
3,001-point log grid. The lattice is invariant under x2, so its peaks are combined with a prior
that is flat on [1.0, 1.6] (the range seen so far, E-0501) and log-normal (sigma 0.15) outside.

Reports: E, its interval, the MAE curve, and per Y' band (<85, 85-169, >=170, by the source's
luma) MAE and signed RGB error (prediction - actual) at the fitted E and at E = 1, over all
pixels and over unclipped pixels, with a block-bootstrap 95 % interval on each signed mean.
Reads images from workspace/ only and prints numbers only (rule 2).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402
import uber_precision_model as M  # noqa: E402

BANDS = (('Y<85', 0, 85), ('Y85-169', 85, 170), ('Y>=170', 170, 256))
PRIOR_LO, PRIOR_HI, PRIOR_SIGMA = 1.0, 1.6, 0.15
LOSSLESS_EXT = ('.png', '.ppm', '.bmp', '.tif', '.tiff')


# ---------------------------------------------------------------- inputs

def load_image(path, crop):
    from PIL import Image
    rgb = np.asarray(Image.open(path).convert('RGB'))
    if crop:
        x0, y0, w, h = crop
        rgb = rgb[y0:y0 + h, x0:x0 + w]
    return np.ascontiguousarray(rgb)


def load_video_frame(path, t, crop, ffmpeg='ffmpeg'):
    """As scripts/owner_frame_parity.py decode_crop: ffmpeg rgb24, crop before any scaling."""
    x, y, w, h = crop
    cmd = [ffmpeg, '-nostdin', '-v', 'error', '-threads', '1', '-ss', str(t), '-i', path,
           '-filter_threads', '1', '-vf', f'format=rgb24,crop={w}:{h}:{x}:{y}',
           '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.uint8).reshape(h, w, 3).copy()


def luma(rgb, kind):
    rgb = rgb.astype(np.float64)
    if kind == 'jfif':     # t102_exact_fit.py / E-0501
        return np.clip(np.floor(0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2] + 0.5), 0, 255)
    k = G.PARAMS['luma709']['value']   # calibrate_footage.py / E-0423, E-0447
    f = np.float32
    return (f(k[0]) * rgb[..., 0].astype(f) + f(k[1]) * rgb[..., 1].astype(f) + f(k[2]) * rgb[..., 2].astype(f))


def phase_shift(a, b):
    import calibrate_footage as cal
    return cal.phase_shift(a, b)


def overlap(a, b, dy, dx):
    h, w = a.shape[:2]
    ya, yb = (dy, 0) if dy >= 0 else (0, -dy)
    xa, xb = (dx, 0) if dx >= 0 else (0, -dx)
    hh, ww = h - abs(dy), w - abs(dx)
    return a[ya:ya + hh, xa:xa + ww], b[yb:yb + hh, xb:xb + ww]


# ---------------------------------------------------------------- model

def base_is_gain(u):
    return u['key0'][3] == 1 and np.all(u['key0'][:3] > 0) and not np.any(u['key1']) and not np.any(u['key2'])


def raw_from_source(disp_lin, ub, E, iters=12):
    """c_raw from enc^-1 aces^-1 of the source (= E * key_base(L_raw) * c_raw, saturation 1).

    A constant-gain base divides out exactly; otherwise (e.g. Shadows tint 9) solve the fixed
    point c = g / (E * k(L(c))) per pixel, which converges because k varies slowly with L.
    """
    if base_is_gain(ub):
        return disp_lin / (E * ub['key0'][None, :3])
    if not (ub['key0'][3] == 1 and ub['key1'][3] == 0 and ub['key2'][3] == 0):
        raise SystemExit('--base has a non-unit saturation; its source cannot be inverted per pixel')
    c709 = np.array(M.SHADER_LUMA709)
    c = disp_lin / (E * ub['key0'][None, :3])
    for _ in range(iters):
        L = c @ c709
        w1 = np.clip(L * ub['lerp'][0] + ub['lerp'][1], 0, 1)
        w2 = np.clip(L * ub['lerp'][2] + ub['lerp'][3], 0, 1)
        k = ub['key0'][None, :3] + ub['key1'][None, :3] * w1[:, None] + ub['key2'][None, :3] * w2[:, None]
        c = disp_lin / (E * k)
    return c


class Pair:
    """Source/graded crops (H,W,3 uint8), aligned, with the per-pixel bookkeeping."""

    def __init__(self, src, dst, base, code, band_luma='709', clip_src=232, clip_dst=250, block=32,
                 f16=False):
        assert src.shape == dst.shape
        self.h, self.w = src.shape[:2]
        s = src.reshape(-1, 3).astype(np.int64)
        self.dst = dst.reshape(-1, 3).astype(np.int64)
        self.src = s
        self.band_y = luma(src, band_luma).reshape(-1)
        self.clip = (s.max(axis=1) >= clip_src) | (self.dst.max(axis=1) >= clip_dst)
        packed = (s[:, 0] << 16) | (s[:, 1] << 8) | s[:, 2]
        uniq, self.back = np.unique(packed, return_inverse=True)
        self.urgb = np.stack([(uniq >> 16) & 255, (uniq >> 8) & 255, uniq & 255], axis=1).astype(float)
        self.ub = M.shader_uniforms(base)
        self.disp_lin = M._inverse_display(self.urgb, self.ub['pack'])     # = E * key_base * c_raw
        self.code = code
        self.u = None if code is None else M.shader_uniforms(code)
        self.f16 = f16
        by, bx = np.arange(self.h) // block, np.arange(self.w) // block
        nbx = (self.w + block - 1) // block
        self.blk = (by[:, None] * nbx + bx[None, :]).reshape(-1)
        self.nblk = int(self.blk.max()) + 1

    def predict(self, E):
        if self.u is None:
            return self.src
        raw = raw_from_source(self.disp_lin, self.ub, E)
        out = M.uber_block(raw, dict(self.u, exposure=float(E)), 'f16' if self.f16 else 'f32',
                           fused=bool(self.f16))
        return M.to8_gpu(out)[self.back]

    def block_loss(self, E, loss='l1', delta=4.0):
        """Per-block (sum of loss over unclipped channels) and per-block channel counts."""
        d = np.abs(self.predict(E) - self.dst).astype(np.float64)
        if loss == 'huber':
            d = np.where(d <= delta, 0.5 * d * d / delta, d - 0.5 * delta)
        keep = ~self.clip
        per_px = d.sum(axis=1)
        return (np.bincount(self.blk[keep], per_px[keep], minlength=self.nblk),
                np.bincount(self.blk[keep], np.full(int(keep.sum()), 3.0), minlength=self.nblk))


def hud_mask(pair, same=4, change=15, grow=3, Es=(1.0, 1.3, 1.6)):
    """HUD drawn after the grade (E-0531): unchanged between frames (<= `same` levels in every
    channel) where the model predicts a G or B change > `change` at every E in `Es`, dilated by
    `grow` px. Heuristic and partly circular: it can also drop ungraded-looking scene pixels."""
    if pair.u is None:
        return np.zeros(len(pair.dst), bool)
    chg = np.min([np.abs(pair.predict(E) - pair.src)[:, 1:].max(1) for E in Es], axis=0)
    m = ((np.abs(pair.dst - pair.src).max(1) <= same) & (chg > change)).reshape(pair.h, pair.w)
    for _ in range(grow):
        n = m.copy()
        n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]
        m = n
    return m.reshape(-1)


def scan(pair, grid, loss):
    curves, counts = [], None
    for E in grid:
        s, n = pair.block_loss(E, loss)
        curves.append(s)
        counts = n
    return np.array(curves), counts          # (len(grid), nblk), (nblk,)


def local_minima(grid, y, rel=0.10, sep=0.05, keep=5):
    """Distinct basins (minima more than `sep` apart in ln E) within `rel` of the best loss."""
    best = y.min()
    idx = [i for i in range(1, len(y) - 1) if y[i] <= y[i - 1] and y[i] <= y[i + 1]]
    idx += [i for i in (0, len(y) - 1) if y[i] == best]
    idx = sorted((i for i in idx if y[i] <= best * (1 + rel)), key=lambda i: y[i])
    out = []
    for i in idx:
        if all(abs(np.log(grid[i] / grid[j])) > sep for j in out):
            out.append(i)
    return [[round(float(grid[i]), 4), round(float(y[i]), 4)] for i in out[:keep]]


def identified(grid, y, rel=0.002):
    """False when the loss varies by less than `rel` (relative) over the prior window: the code
    does not depend on E there (Simple/Highlights plateaus, E-0481), so E_hat is arbitrary."""
    w = (grid >= PRIOR_LO) & (grid <= PRIOR_HI)
    return bool((y[w].max() - y[w].min()) > rel * y[w].min())


def log_prior(E):
    le = np.log(np.asarray(E, dtype=float))
    lo, hi = np.log(PRIOR_LO), np.log(PRIOR_HI)
    d = np.where(le < lo, lo - le, np.where(le > hi, le - hi, 0.0))
    return -0.5 * (d / PRIOR_SIGMA) ** 2


def lattice_cue(src_flat, base, samples=20000, seed=0):
    """E-0498's alignment score on a lossless source, with the prior applied to its peaks."""
    rng = np.random.default_rng(seed)
    S0 = src_flat[rng.choice(len(src_flat), min(samples, len(src_flat)), replace=False)].astype(float)
    ub = M.shader_uniforms(base)
    if not base_is_gain(ub):
        return {'skipped': 'base is not a constant gain'}
    wb = ub['key0'][:3]
    lo = M._inverse_display(np.clip(S0 - 0.5, 0, 255), ub['pack']) / wb
    hi = M._inverse_display(np.clip(S0 + 0.5, 0, 255), ub['pack']) / wb
    use = (S0 > 12) & (S0 < 235)
    mb = np.broadcast_to(np.array([6, 6, 5]), S0.shape)[use]
    grid = np.exp(np.linspace(np.log(0.5), np.log(2.0), 3001))
    score = np.empty(len(grid))
    for i, e in enumerate(grid):
        a, b = lo[use] / e, hi[use] / e
        step = 2.0 ** (np.floor(np.log2(np.maximum(a, 1e-12))) - mb)
        score[i] = np.mean(np.ceil(a / step) * step <= b)
    med = float(np.median(score))
    # posterior-like ranking: alignment contrast (score above the median) times the prior
    contrast = np.maximum(score - med, 0)
    post = np.log(np.maximum(contrast, 1e-12)) + log_prior(grid)
    peaks = [i for i in np.argsort(score)[::-1][:12]]
    return {'channels_used': int(use.sum()), 'median_score': round(med, 4),
            'top_peaks': [[round(float(grid[i]), 4), round(float(score[i]), 4)] for i in peaks[:4]],
            'E_with_prior': round(float(grid[int(np.argmax(post))]), 4)}


def band_stats(pred, dst, band_y, keep, blk, nblk, rng, boot):
    out = {}
    err = (pred - dst).astype(np.float64)
    for name, lo, hi in BANDS:
        m = (band_y >= lo) & (band_y < hi) & keep
        n = int(m.sum())
        if not n:
            continue
        e = err[m]
        row = {'n': n, 'mae': round(float(np.abs(e).mean()), 3),
               'signed_rgb': [round(float(v), 2) for v in e.mean(axis=0)]}
        if boot:
            bs = np.stack([np.bincount(blk[m], e[:, c], minlength=nblk) for c in range(3)], axis=1)
            bn = np.bincount(blk[m], minlength=nblk).astype(float)
            occ = np.flatnonzero(bn)
            draws = rng.choice(occ, size=(boot, len(occ)))
            means = bs[draws].sum(axis=1) / bn[draws].sum(axis=1)[:, None]
            row['signed_ci95'] = [[round(float(a), 2), round(float(b), 2)]
                                  for a, b in zip(np.percentile(means, 2.5, axis=0), np.percentile(means, 97.5, axis=0))]
        out[name] = row
    e = err[keep]
    out['all'] = {'n': int(keep.sum()), 'mae': round(float(np.abs(e).mean()), 3),
                  'signed_rgb': [round(float(v), 2) for v in e.mean(axis=0)]}
    return out


def report_at(pair, E, rng, boot):
    pred = pair.predict(E)
    allpx = np.ones(len(pair.dst), bool)
    return {'E': round(float(E), 4),
            'all_pixels': band_stats(pred, pair.dst, pair.band_y, allpx, pair.blk, pair.nblk, rng, boot),
            'unclipped': band_stats(pred, pair.dst, pair.band_y, ~pair.clip, pair.blk, pair.nblk, rng, boot)}


def estimate(pair, loss='l1', boot=1000, seed=0, steps=241, fit_mask=True):
    rng = np.random.default_rng(seed)
    res = {'pixels': int(len(pair.dst)), 'clipped_pct': round(100 * float(pair.clip.mean()), 2),
           'distinct_source_rgb': int(len(pair.urgb))}
    if pair.u is None:
        res['control'] = report_at(pair, 1.0, rng, boot)
        return res
    saved = pair.clip
    if not fit_mask:
        pair.clip = np.zeros_like(saved)
    coarse = np.exp(np.linspace(np.log(0.5), np.log(2.0), steps))
    cs, cnt = scan(pair, coarse, loss)
    i0 = int(np.argmin(cs.sum(axis=1)))
    fine = coarse[i0] * np.exp(np.linspace(-0.012, 0.012, 49))
    fs, _ = scan(pair, fine, loss)
    grid = np.concatenate([coarse, fine])
    curves = np.concatenate([cs, fs])
    order = np.argsort(grid)
    grid, curves = grid[order], curves[order]
    total = curves.sum(axis=1) / cnt.sum()
    best = int(np.argmin(total))
    occ = np.flatnonzero(cnt)
    draws = rng.choice(occ, size=(boot, len(occ)))
    bmins = np.array([grid[np.argmin(curves[:, d].sum(axis=1))] for d in draws])
    lp = log_prior(grid)
    pair.clip = saved
    res.update({
        'loss': loss, 'fit_on': 'unclipped' if fit_mask else 'all',
        'E_identified': identified(grid, total),
        'E_hat': round(float(grid[best]), 4),
        'E_ci95': [round(float(np.percentile(bmins, 2.5)), 4), round(float(np.percentile(bmins, 97.5)), 4)],
        'loss_at_E_hat': round(float(total[best]), 4),
        'loss_at_E1': round(float(np.interp(0.0, np.log(grid), total)), 4),
        'local_minima_within_10pct': local_minima(grid, total),
        'prior_logweight_at_E_hat': round(float(lp[best]), 3),
        'loss_curve': [[round(float(grid[j]), 3), round(float(total[j]), 3)] for j in range(0, len(grid), 12)],
    })
    res['at_E_hat'] = report_at(pair, grid[best], rng, boot)
    res['at_E1'] = report_at(pair, 1.0, rng, boot)
    return res


# ---------------------------------------------------------------- selftest

def selftest():
    rng = np.random.default_rng(3)
    h, w = 96, 160
    # smooth-ish lattice scene: blocks of similar colour plus noise, luma spread 0.005..3
    base_lum = np.exp(rng.uniform(np.log(0.005), np.log(3.0), size=(h // 8, w // 8)))
    scene = np.kron(base_lum, np.ones((8, 8)))[..., None] * np.exp(rng.normal(0, 0.25, size=(h, w, 3)))
    scene = M._lattice(scene.reshape(-1, 3))
    base = G.NEUTRAL_CODE
    code = M.CODES['mid-red']
    for E_true in (1.3, 1.05):
        src = M.to8_gpu(M.uber_block(scene, dict(M.shader_uniforms(base), exposure=E_true), 'f32', fused=False))
        dst = M.to8_gpu(M.uber_block(scene, dict(M.shader_uniforms(code), exposure=E_true), 'f32', fused=False))
        p = Pair(src.reshape(h, w, 3).astype(np.uint8), dst.reshape(h, w, 3).astype(np.uint8), base, code, block=16)
        r = estimate(p, boot=200, steps=121)
        assert abs(r['E_hat'] / E_true - 1) < 0.01, ('grade fit', E_true, r['E_hat'])
        assert r['E_ci95'][0] <= E_true * 1.01 and r['E_ci95'][1] >= E_true * 0.99, r['E_ci95']
        assert r['at_E_hat']['unclipped']['all']['mae'] < 0.2, r['at_E_hat']['unclipped']['all']
        assert r['E_identified'] and len(r['local_minima_within_10pct']) == 1, r['local_minima_within_10pct']
        lat = lattice_cue(src, base)
        assert abs(lat['E_with_prior'] / E_true - 1) < 0.005, ('lattice', E_true, lat)
    # a Simple-only code is E-invariant (E-0481): the fit must say E is not identified
    simple = M.CODES['simple-sat-neg500']
    dst = M.to8_gpu(M.uber_block(scene, dict(M.shader_uniforms(simple), exposure=1.3), 'f32', fused=False))
    r = estimate(Pair(src.reshape(h, w, 3).astype(np.uint8), dst.reshape(h, w, 3).astype(np.uint8), base, simple,
                      block=16), boot=20, steps=61)
    assert not r['E_identified'], r['loss_curve']
    # an A-A control of identical frames scores zero
    c = Pair(src.reshape(h, w, 3).astype(np.uint8), src.reshape(h, w, 3).astype(np.uint8), base, None)
    assert estimate(c, boot=10)['control']['all_pixels']['all']['mae'] == 0
    # a non-gain base (Shadows tint 9) inverts by fixed point to within float noise
    nb = '0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_0_0_0_1000_0_0_0_1000'
    ub = M.shader_uniforms(nb)
    g = M.uber_block(scene, dict(ub, exposure=1.2), 'f64')
    y = np.clip(g, 1e-6, 1.0)
    back = raw_from_source(M._inverse_display(y * 255.0, ub['pack']), ub, 1.2)
    ok = (y.max(axis=1) < 0.9) & (y.min(axis=1) > 0.02)
    assert np.allclose(back[ok], scene[ok], rtol=1e-6), 'fixed-point base inverse'
    print('selftest ok')


# ---------------------------------------------------------------- CLI

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--normal', help='source still (graded with --base)')
    ap.add_argument('--graded', help='graded still')
    ap.add_argument('--video', help='clip; with --t0 (source) and --t1 (graded) in seconds')
    ap.add_argument('--t0', type=float)
    ap.add_argument('--t1', type=float)
    ap.add_argument('--base', default=G.NEUTRAL_CODE, help='code live in the source still')
    ap.add_argument('--code', help='code live in the graded still; omit for an A-A control')
    ap.add_argument('--crop', help='x,y,w,h')
    ap.add_argument('--shift', default='0', help="'0', 'auto' (luma phase correlation) or 'dy,dx'")
    ap.add_argument('--band-luma', choices=('709', 'jfif'), default='709')
    ap.add_argument('--clip-src', type=int, default=232)
    ap.add_argument('--clip-dst', type=int, default=250)
    ap.add_argument('--no-mask', action='store_true', help='fit on all pixels (E-0501 did)')
    ap.add_argument('--no-hud-mask', action='store_true',
                    help='keep pixels that look like HUD drawn after the grade (masked by default, E-0531)')
    ap.add_argument('--loss', choices=('l1', 'huber'), default='l1')
    ap.add_argument('--block', type=int, default=32)
    ap.add_argument('--boot', type=int, default=1000)
    ap.add_argument('--steps', type=int, default=241)
    ap.add_argument('--lattice', choices=('auto', 'on', 'off'), default='auto')
    ap.add_argument('--f16', action='store_true')
    ap.add_argument('--json', action='store_true', help='full JSON (default: same, compact)')
    a = ap.parse_args(argv)
    if a.selftest:
        selftest()
        return 0
    crop = tuple(int(v) for v in a.crop.split(',')) if a.crop else None
    if a.video:
        if crop is None or a.t0 is None or a.t1 is None:
            ap.error('--video needs --crop, --t0 and --t1')
        src, dst = load_video_frame(a.video, a.t0, crop), load_video_frame(a.video, a.t1, crop)
        lossless = False
    else:
        if not (a.normal and a.graded):
            ap.error('--normal and --graded, or --video')
        src, dst = load_image(a.normal, crop), load_image(a.graded, crop)
        lossless = a.normal.lower().endswith(LOSSLESS_EXT) and a.graded.lower().endswith(LOSSLESS_EXT)
    if a.shift == 'auto':
        dy, dx = phase_shift(src, dst)
    else:
        dy, dx = (0, 0) if a.shift == '0' else (int(v) for v in a.shift.split(','))
    src, dst = overlap(src, dst, dy, dx)
    pair = Pair(src, dst, a.base, a.code, a.band_luma, a.clip_src, a.clip_dst, a.block, a.f16)
    hud = np.zeros(len(pair.dst), bool) if a.no_hud_mask else hud_mask(pair)
    pair.clip = pair.clip | hud
    res = {'shift_dy_dx': [dy, dx], 'hud_masked_pct': round(100 * float(hud.mean()), 2), 'base': a.base, 'code': a.code, 'band_luma': a.band_luma,
           'device': 'f16-fused' if a.f16 else 'f32'}
    res.update(estimate(pair, a.loss, a.boot, steps=a.steps, fit_mask=not a.no_mask))
    use_lat = a.lattice == 'on' or (a.lattice == 'auto' and lossless)
    res['lattice'] = lattice_cue(pair.src, a.base) if use_lat else {'skipped': 'lossy input (codec noise breaks lattice alignment, E-0498)'}
    print(json.dumps(res, indent=1 if a.json else None))
    return 0


if __name__ == '__main__':
    sys.exit(main())
