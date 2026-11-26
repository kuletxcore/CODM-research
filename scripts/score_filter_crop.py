#!/usr/bin/env python3
"""Score registered, pre-cropped RGB PNGs. See docs/CROP_CALIBRATION.md."""
from contextlib import contextmanager
import argparse
import json
from pathlib import Path
import re

from PIL import Image

import compare_models as model


def settings(code):
    """Read the panel-domain subset both models can use without range repair."""
    if not re.fullmatch(r'-?[0-9]{1,5}(?:_-?[0-9]{1,5}){21}', code):
        raise ValueError('expected 22 underscore-separated decimal integers')
    preset, enabled, s0, s1, h0, h1, *fields = map(int, code.split('_'))
    if not (0 <= preset <= 4 and enabled == 1):
        raise ValueError('only enabled custom grades with preset 0..4 are supported')
    if not (0 <= s0 and s0 + 10 <= s1 <= h0 - 10 and h0 <= 1000 and h0 + 10 <= h1 <= 5000):
        raise ValueError('unsupported Range: need ordered handles/edges with gaps of at least 10')
    groups = {}
    for i, name in enumerate(('simple', 'shadows', 'midtones', 'highlights')):
        hue, tint, bri, sat = fields[i*4:i*4+4]
        if not (0 <= hue <= 1000 and 0 <= tint <= 1000 and -1000 <= bri <= 1000 and 0 <= sat <= 2000):
            raise ValueError(f'{name}: value outside supported panel domain')
        groups[name] = (hue * 360 / 1000, tint / 10, bri / 20 + 50, sat / 20)
    return groups, {'shadow': (s0, s1), 'highlight': (h0, h1)}


def display_byte(x):
    return int(255 * model.clamp(x) + 0.5)


def score(before, observed, code):
    groups, ranges = settings(code)
    if before.mode != 'RGB' or observed.mode != 'RGB' or before.size != observed.size:
        raise ValueError('expected equal-sized RGB crops; no conversion or resizing is performed')
    uniforms = model.code_uniforms(*model.keys(groups), ranges)
    # ACES inverse depends only on the input byte, not the grade or pixel position.
    inverse = [model.aces_inv_channel((i / 255)**(1 / 0.4545)) for i in range(256)]
    totals = {name: [0, 0, 0] for name in ('unchanged', 'code_A', 'filter_lab_B')}
    peak = dict.fromkeys(totals, 0)
    width, height = before.size
    src, dst = before.load(), observed.load()
    for y in range(height):
        for x in range(width):
            px, target = src[x, y], dst[x, y]
            a = model.code_grade(tuple(inverse[v] for v in px), uniforms)
            b = model.fl_grade(tuple(v / 255 for v in px), groups, ranges)
            for name, predicted in (('unchanged', px), ('code_A', map(display_byte, a)),
                                    ('filter_lab_B', map(display_byte, b))):
                for ch, value in enumerate(predicted):
                    err = abs(value - target[ch])
                    totals[name][ch] += err
                    peak[name] = max(peak[name], err)
    n = width * height
    return {'width': width, 'height': height, 'pixels': n, 'share_code': code,
            'scores': {k: {'mae_rgb': [s / n for s in sums], 'mae': sum(sums) / (3*n),
                           'max_abs': peak[k]} for k, sums in totals.items()}}


@contextmanager
def open_crop(path):
    with path.open('rb') as stream:
        # Pillow also exposes 16-bit truecolour PNGs as RGB, reduced to 8 bits.
        header = stream.read(26)
        if header[:8] != b'\x89PNG\r\n\x1a\n' or header[12:16] != b'IHDR' or header[24:26] != bytes((8, 2)):
            raise ValueError('expected an 8-bit truecolour RGB PNG')
        stream.seek(0)
        with Image.open(stream, formats=['PNG']) as image:
            if image.is_animated or 'transparency' in image.info:
                raise ValueError('expected one opaque crop')
            yield image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('neutral', type=Path, help='neutral reference crop')
    parser.add_argument('observed', type=Path, help='graded crop of exactly the same scene pixels')
    parser.add_argument('--code', required=True, help='grade used in the observed crop')
    args = parser.parse_args()
    try:
        with open_crop(args.neutral) as before, open_crop(args.observed) as after:
            print(json.dumps(score(before, after, args.code), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
