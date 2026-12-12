#!/usr/bin/env python3
"""T-101: test whether the weak, non-uniform OFF grade explains the cyan Midtones residual.

Private, fixed crop and frames from E-0444–47. No fitting; only the source-code assumption
changes. Positive, channelwise nondecreasing gain and S=1 are *sufficient*, not necessary,
conditions for this inverse. This does not invert ACES clipping, video or arbitrary grades.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import calibrate_footage as cal
import owner_frame_parity as frames


def undo_monotone(post, uniforms):
    """Invert post_i = scene_i * g_i(L) on nonnegative linear inputs (exposure one).

    L = sum_i w_i * post_i / g_i(L). RHS is nonincreasing, L is increasing;
    [0, sum_i w_i*post_i/g_i(0 or lower bound)] brackets the unique root.
    g_i >= k0_i > 0 since both deltas and clamped ramp weights are nonnegative.
    """
    u = np.asarray(uniforms, dtype=np.float64)
    post = np.asarray(post)
    if u.shape != (4, 4) or not np.isfinite(u).all():
        raise ValueError('expected finite key0, deltas and ramp')
    if post.ndim < 1 or post.shape[-1] != 3 or not np.isfinite(post).all() or (post < 0).any():
        raise ValueError('expected nonnegative finite linear RGB')
    k0, d1, d2, ramp = u
    if (k0[3], d1[3], d2[3]) != (1, 0, 0) or min(k0[:3]) <= 0 or (u[1:3, :3] < 0).any() or min(ramp[::2]) <= 0:
        raise ValueError('requires S=1 and positive, channelwise nondecreasing gains and rising ramps')
    w = np.asarray(cal.gr.PARAMS['luma709']['value'], dtype=np.float64)

    def gain(luma):
        return (k0[:3] + d1[:3] * np.clip(luma * ramp[0] + ramp[1], 0, 1)[:, None]
                + d2[:3] * np.clip(luma * ramp[2] + ramp[3], 0, 1)[:, None])

    rgb = post.reshape(-1, 3)
    result = np.empty(rgb.shape, dtype=cal.F)
    for start in range(0, len(rgb), 65536):  # bound the double-precision scratch space
        part = rgb[start:start + 65536]
        weighted = w * part
        hi = (weighted / k0[:3]).sum(axis=1)
        lo = np.zeros_like(hi)
        for _ in range(32):
            mid = (lo + hi) / 2
            below = mid < (weighted / gain(mid)).sum(axis=1)
            lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
        result[start:start + len(part)] = part / gain((hi + lo) / 2)
    return result.reshape(post.shape)


def render(scene, uniforms):
    disp = cal.encode_np(cal.aces_np(cal.grade_np(scene, uniforms)))
    return np.clip(np.floor(disp * 255 + 0.5), 0, 255).astype(np.uint8)


def source_uniforms(simple, shadows):
    return cal.gr.uniforms_from_code(cal.gr.parse_code(frames.at({2: 50, 3: 150, 4: 1000, 5: 1100,
                                                                 7: simple, 11: shadows})))


def selftest():
    rng = np.random.default_rng(101)
    # Include all three bands and points on either side of both ramp endpoints.
    scene = np.vstack([rng.uniform(0, 2, (512, 3)), np.repeat([[v] for v in
        (0, .049, .05, .051, .149, .15, .151, .999, 1, 1.001, 1.099, 1.1, 1.101)], 3, axis=1)]).astype(cal.F)
    u = np.array(source_uniforms(23, 9))
    # Nonzero second delta too: the inferred source happens to have only one active ramp.
    for d2 in ([0, 0, 0], [.05, .1, .15]):
        u[2, :3] = d2
        post = cal.grade_np(scene, u)
        recovered = undo_monotone(post, u)
        assert np.max(np.abs(recovered - scene)) < 1e-6
        assert np.max(np.abs(cal.grade_np(recovered, u) - post)) < 1e-6
    for row, ch, val in [(0, 3, 0), (1, 3, 1), (2, 3, -1), (0, 0, 0), (1, 1, -.01),
                         (2, 2, -.01), (3, 0, 0), (3, 2, -1), (0, 1, np.nan)]:
        bad = u.copy(); bad[row, ch] = val
        try:
            undo_monotone(scene, bad)
        except ValueError:
            continue
        raise AssertionError(f'accepted unsupported uniforms {row, ch, val}')
    print('two-ramp linear round trips and out-of-domain refusals passed')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--media-dir', type=Path)
    p.add_argument('--ffmpeg', default='ffmpeg')
    p.add_argument('--selftest', action='store_true')
    args = p.parse_args()
    if args.selftest:
        return selftest()
    if not args.media_dir or frames.sha256(args.media_dir / 'mid.mp4') != frames.MEDIA['mid'][0]:
        p.error('supply the verified mid.mp4 via --media-dir')
    clip, t0, t1, code = frames.CASES['mid-cyan']
    raw, target = (frames.decode_crop(args.ffmpeg, args.media_dir, clip, t) for t in (t0, t1))
    shift = cal.phase_shift(raw, target)
    off, on = cal.overlap(raw, target, *shift)
    post = cal.inverse_display(off)
    target_u = cal.gr.uniforms_from_code(cal.gr.parse_code(code))
    bright = cal.luma_np(off.astype(cal.F)) >= 170
    out = {'shift_dy_dx': shift, 'runs': {}}
    for label, simple, shadows in [('reset', 0, 0), ('simple-only', 23, 0), ('inferred', 23, 9)]:
        u = source_uniforms(simple, shadows)
        if shadows == 0:
            scene = post / np.asarray(u[0][:3], dtype=cal.F)  # existing constant-gain inverse
        else:
            scene = undo_monotone(post, u)
        pred = render(scene, target_u)
        out['runs'][label] = frames.summary(pred, on, off)
        if label == 'simple-only':
            approx = pred
        elif label == 'inferred':
            delta = pred.astype(np.int16) - approx.astype(np.int16)
            out['inferred_minus_simple_only'] = {
                'changed_rgb': int(np.any(delta, axis=2).sum()), 'max_abs_byte': int(np.abs(delta).max()),
                'bright_n': int(bright.sum()), 'bright_changed': int(np.any(delta[bright], axis=1).sum()),
                'bright_min_scene_luma': float(cal.luma_np(scene)[bright].min())}
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
