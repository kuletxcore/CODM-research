#!/usr/bin/env python3
"""T-97: score actual companion CPU painters on pinned, private owner captures.

    python scripts/owner_frame_parity.py --media-dir workspace/parity/media \
        --companion pr47=/path/to/src/lib/codm.ts --companion candidate=/other/codm.ts

Read-only; no downloads. Supply the joined files under the aliases below. Writes numeric
JSON to stdout, no frames. Dependencies: Python 3.11+, numpy, ffmpeg and Node >=22.18.
See docs/SCREENSHOT_PARITY.md for the controls, baseline assumptions and reproduction.
"""
import argparse
import hashlib
import json
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np

import calibrate_footage as cal

# (joined SHA-256, original-frame crop x0,y0,x1,y1), before any downsampling.
MEDIA = {
    'test': ('51cdbd7481a24086e17c8c4839d5f0bea97cb3c80bb54253e9a573d2ef50a50c', (300, 200, 1000, 560)),
    'mid': ('7d7e72a064a8778ee31b3a1e8d72e832375d02db7841da45abb7f310d919d2ff', (400, 150, 2100, 1100)),
    'high': ('441a077596c4a2aa582574dc7649d803383041912d550b70c17e3b985232c03f', (160, 160, 2120, 1300)),
}
RESET = '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000'


def at(fields):
    code = RESET.split('_')
    for index, value in fields.items():
        code[index] = str(value)
    return '_'.join(code)


# None = unchanged-look control: predict the later frame by copying the earlier one,
# not by applying an already-baked non-neutral grade a second time.
CASES = {
    'door-control-before': ('test', 558, 556, None),
    'door-control-after': ('test', 558, 560, None),
    'simple-sat-neg500': ('test', 558, 425, at({9: -500})),
    'simple-red': ('test', 13, 260, at({7: 1000})),
    'mid-red': ('test', 558, 590, at({15: 1000})),
    'mid-cyan': ('mid', 12.5, 41, '0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000'),
    'mid-control-before': ('mid', 12.5, 12.75, None),
    'mid-control-after': ('mid', 41, 41.25, None),
    'high-red': ('high', 24, 31.5, at({19: 1000, 21: 2000})),
    'high-blue': ('high', 24, 45.5, at({18: 625, 19: 1000, 21: 0})),
    'high-sat': ('high', 24, 28, at({21: 2000})),
    'high-control': ('high', 24, 24.25, None),
}


def sha256(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def pack(rgb):
    r, g, b = rgb.reshape(-1, 3).astype(np.uint64).T
    return (r << 16) | (g << 8) | b


def rgb24(word):
    return [(int(word) >> s) & 255 for s in (16, 8, 0)]


def triplet_ceiling(off, on):
    """Best possible exact count for *any* deterministic per-RGB painter on this one pair.

    For each distinct OFF triplet choose its most frequent aligned ON triplet. Even this
    in-sample lookup cannot score the other targets for that same OFF value. This is not a
    bound on the real game's HDR shader, a spatial/temporal predictor or unseen captures.
    """
    pairs, counts = np.unique((pack(off) << 24) | pack(on), return_counts=True)
    inputs = pairs >> 24  # sorted by input, then output
    starts = np.r_[0, np.flatnonzero(np.diff(inputs)) + 1]
    totals = np.add.reduceat(counts, starts)
    best = np.maximum.reduceat(counts, starts)
    result = {'exact_upper_count': int(best.sum()), 'distinct_inputs': len(starts)}
    i = int(np.argmax(totals - best))
    if totals[i] > best[i]:
        start, stop = starts[i], starts[i + 1] if i + 1 < len(starts) else len(pairs)
        winners = start + np.argsort(-counts[start:stop], kind='stable')[:2]
        result['witness'] = {'off': rgb24(inputs[start]), 'occurrences': int(totals[i]),
                             'top_on': [[rgb24(pairs[j]), int(counts[j])] for j in winners]}
    return result


def decode_crop(ffmpeg, directory, clip, time):
    x, y, right, bottom = MEDIA[clip][1]
    w, h = right - x, bottom - y
    cmd = [ffmpeg, '-nostdin', '-v', 'error', '-threads', '1', '-ss', str(time), '-i',
           str(directory / f'{clip}.mp4'), '-filter_threads', '1', '-vf', f'format=rgb24,crop={w}:{h}:{x}:{y}',
           '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1']
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.uint8).reshape(h, w, 3)


def summary(pred, on, off):
    metrics = cal.pixel_metrics(pred, on)
    metrics['bands'] = {name: {'n': n, 'signed': s[0].round(3).tolist(), 'abs': s[1].round(3).tolist(),
                               'p95': s[2].tolist()} for name, n, s in cal.errors(pred, on, off) if n}
    return metrics


def pool(cases, name):
    """Only accepted, graded pairs; distinguish a mean of scores from a pixel-weighted score."""
    graded = {label: c for label, c in cases.items() if c['code'] is not None}
    rejected = [label for label, c in graded.items() if c['models'][name].get('rejected')]
    scored = [c for label, c in graded.items() if label not in rejected]
    if not scored:
        return {'graded_pairs': 0, 'rejected': rejected}
    stats = [c['models'][name] for c in scored]
    n = sum(s['pixels'] for s in stats)
    mae = sum(s['abs_sum'] for s in stats) / (3 * n)
    return {'graded_pairs': len(scored), 'rejected': rejected, 'pixels': n,
            'exact_rgb': sum(s['exact_rgb'] for s in stats),
            'exact_upper_count': sum(c['ceiling']['exact_upper_count'] for c in scored),
            'pixel_weighted_mae': mae, 'pixel_weighted_similarity_pct': 100 * (1 - mae / 255),
            'equal_pair_similarity_pct': sum(s['normalized_mae_similarity_pct'] for s in stats) / len(stats)}


def selftest():
    off = np.uint8([[[0, 3, 4]] * 3 + [[255, 0, 0]] * 2])
    on = np.uint8([[[5, 6, 7], [5, 6, 7], [5, 6, 8], [0, 0, 0], [0, 0, 0]]])
    bound = triplet_ceiling(off, on)
    assert bound == {'exact_upper_count': 4, 'distinct_inputs': 2, 'witness': {
        'off': [0, 3, 4], 'occurrences': 3, 'top_on': [[[5, 6, 7], 2], [[5, 6, 8], 1]]}}
    assert triplet_ceiling(off, off)['exact_upper_count'] == 5
    assert cal.pixel_metrics(on, on)['exact_rgb'] == 5
    # A 1-pixel total miss and a 5-pixel exact pair have macro similarity 50%, not 83.33%.
    black = np.zeros((1, 1, 3), dtype=np.uint8)
    def pair(metrics):
        return {'code': RESET, 'models': {'test': metrics}, 'ceiling': {'exact_upper_count': metrics['pixels']}}
    pooled = pool({'hit': pair(cal.pixel_metrics(on, on)), 'miss': pair(cal.pixel_metrics(black, black + 255)),
                   'skip': {'code': RESET, 'models': {'test': {'rejected': True}}}, 'control': {'code': None}}, 'test')
    assert (pooled['graded_pairs'], pooled['rejected'], pooled['exact_rgb'], pooled['pixels']) == (2, ['skip'], 5, 6)
    assert pooled['equal_pair_similarity_pct'] == 50 and np.isclose(pooled['pixel_weighted_similarity_pct'], 100 * 5 / 6)
    # Even without footage noise: two HDR greys clip to the same reset byte but a
    # legal target darkens them to different triplets. Use the scalar forward model.
    def draw(code, level):
        u = cal.gr.uniforms_from_code(cal.gr.parse_code(code))
        disp = cal.gr.grade_display_from_linear((level,) * 3, u)
        return [min(255, int(v * 255 + 0.5)) for v in disp]
    assert draw(RESET, 8) == draw(RESET, 16) == [255, 255, 255]
    assert [draw(at({8: -900}), v) for v in (8, 16)] == [[225, 223, 225], [242, 241, 242]]
    print('per-RGB ceiling, clipped-HDR witness and exact-match controls passed')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--media-dir', type=Path)
    p.add_argument('--companion', metavar='NAME=PATH', action='append', default=[])
    p.add_argument('--ffmpeg', default='ffmpeg')
    p.add_argument('--case', choices=CASES, action='append')
    p.add_argument('--selftest', action='store_true')
    args = p.parse_args()
    if args.selftest:
        return selftest()
    if not (args.media_dir and args.companion):
        p.error('--media-dir and at least one --companion NAME=/path/to/codm.ts are required')
    modules = {}
    for spec in args.companion:
        name, sep, path = spec.partition('=')
        if not (sep and name and Path(path).is_file()) or name in modules or name == 'identity':
            p.error(f'invalid or duplicate companion: {spec!r}')
        modules[name] = Path(path)
    cases = args.case or list(CASES)
    clips = {CASES[k][0] for k in cases}
    for clip in clips:
        if sha256(args.media_dir / f'{clip}.mp4') != MEDIA[clip][0]:
            p.error(f'wrong joined SHA-256: {clip}.mp4')
    data = {'modules': {k: sha256(v) for k, v in modules.items()},
            'ffmpeg': subprocess.check_output([args.ffmpeg, '-version'], text=True).splitlines()[0],
            'media': {k: MEDIA[k] for k in sorted(clips)}, 'cases': {}}

    @lru_cache(maxsize=4)
    def frame(clip, time):
        return decode_crop(args.ffmpeg, args.media_dir, clip, time)

    for label in cases:
        clip, t0, t1, code = CASES[label]
        raw, target = frame(clip, t0), frame(clip, t1)
        # One transform per pair, computed without consulting any painter.
        shift = cal.phase_shift(raw, target)
        off, on = cal.overlap(raw, target, *shift)
        ceiling = triplet_ceiling(off, on)
        results = {}
        for name, module in (modules.items() if code else [('identity', None)]):
            if code:
                try:
                    pred = cal.predict_webapp(off, code, str(module), harness=cal.RGB_HARNESS)
                except subprocess.CalledProcessError as e:
                    if e.returncode != 65:
                        raise  # do not misclassify a broken tool as a rejected share code
                    results[name] = {'rejected': True}
                    continue
            else:
                pred = off
            results[name] = summary(pred, on, off)
            assert results[name]['exact_rgb'] <= ceiling['exact_upper_count']
        data['cases'][label] = {'clip': clip, 'times': [t0, t1], 'code': code, 'shift_dy_dx': shift,
                                'ceiling': ceiling, 'models': results}
    data['pool'] = {name: pool(data['cases'], name) for name in modules}
    print(json.dumps(data, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
