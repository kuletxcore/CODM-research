#!/usr/bin/env python3
"""Approximate CODM-style grading of a still image, not an in-game reconstruction.

Requires Pillow. For JPEG XL additionally install pillow-jxl-plugin. See
 docs/STATIC_IMAGE_FILTER.md for assumptions, limitations and examples.
"""
import argparse
import math
import os
import re
import sys

from PIL import Image, ImageOps
import grade_reference as g
from screenshot_inverse_studies import A, B, C, D, FLOOR, WHITE, WB

try:
    import pillow_jxl  # noqa: F401 - registers JPEG XL with Pillow
except ImportError:
    pass

FORMATS = {'.png': 'PNG', '.jpg': 'JPEG', '.jpeg': 'JPEG', '.webp': 'WEBP', '.jxl': 'JXL'}


def code_values(code):
    """Accept a conservative panel-like subset, not all game import inputs."""
    parts = code.split('_')
    if len(parts) != 22 or any(not re.fullmatch(r'[+-]?[0-9]+', p) for p in parts):
        raise ValueError('expected 22 ASCII decimal integer fields separated by underscores')
    vals = list(map(int, parts))
    if any(x < -(2**31) or x >= 2**31 for x in vals):
        raise ValueError('field outside Int32')
    if not 0 <= vals[0] <= 4 or not all(0 <= x <= 5000 for x in vals[2:6]):
        raise ValueError('profile index or range outside supported bounds')
    for i in (6, 10, 14, 18):
        h, t, b, s = vals[i:i+4]
        if not (0 <= h <= 1000 and 0 <= t <= 1000 and -1000 <= b <= 1000 and 0 <= s <= 2000):
            raise ValueError('only panel-like hue/tint/brightness/saturation values are supported')
    return vals


def srgb_decode(v):
    return v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


def srgb_encode(v):
    v = max(0.0, v)
    return 12.92*v if v <= .0031308 else 1.055*(v**(1/2.4))-.055


def curve(x):
    """Uber's tone curve: clamped from above only (E-0409).

    There is no lower clamp before the rational fit. A lane driven negative by the
    saturation fold or a dark key goes through as-is, turns positive again below
    x = -0.0119522 and reaches the top of the display range at x <= -0.241658, so a
    strongly negative lane displays bright rather than black. Clamping to >= 0 here
    used to move such pixels by up to 255 codes (E-0455 / scripts/still_negative_channels.py).
    """
    x = min(x, WHITE)
    return max(x*(A*x+B)/(x*(C*x+D)+1.0), FLOOR)


def inverse_tone(y):
    # A representative is chosen at either plateau; information is unrecoverable.
    if y <= FLOOR:
        return 0.0
    if y >= curve(WHITE):
        return WHITE
    lo, hi = 0.0, WHITE
    for _ in range(48):
        m = (lo+hi)/2
        if curve(m) < y:
            lo = m
        else:
            hi = m
    return (lo+hi)/2


def byte(v):
    return min(255, max(0, math.floor(v*255 + .5)))


def transform(image, values, transfer='srgb', baseline='neutral', source_exposure=1., target_exposure=1.):
    """Return RGBA image, keeping alpha; unpremultiplied encoded RGB is graded.

    transfer selects the assumed transfer for both source and result. Inverse ACES
    is only a model assumption for arbitrary photos, not an observed property.
    """
    if transfer not in ('srgb', 'game-gamma') or baseline not in ('neutral', 'none'):
        raise ValueError('unknown transfer or source baseline')
    if not all(math.isfinite(v) and v > 0 for v in (source_exposure, target_exposure)):
        raise ValueError('exposures must be positive finite numbers')
    image = image.convert('RGBA')
    # For a known unchanged baseline the exact replacement is the source, including
    # clipped pixels. This also avoids inventing values where inversion is ambiguous.
    if (baseline == 'neutral' and values[2:] == g.parse_code(g.NEUTRAL_CODE)[2:]
            and source_exposure == target_exposure):
        return image.copy()
    decode = srgb_decode if transfer == 'srgb' else lambda v: v ** (1/g.PARAMS['inv_gamma']['value'])
    encode = srgb_encode if transfer == 'srgb' else lambda v: max(v, 0.0) ** g.PARAMS['inv_gamma']['value']
    # 256-entry channel inverse LUT: only this separable inverse is cached. The
    # luma-coupled grade below must be evaluated per pixel, not per channel.
    inverse = [inverse_tone(decode(i/255)) for i in range(256)]
    uniforms = g.uniforms_from_code(values)
    factors = WB if baseline == 'neutral' else (1., 1., 1.)
    pixels = bytearray()
    for r, gr, b, alpha in image.getdata():
        scene = tuple(inverse[v]/(factors[i]*source_exposure) for i, v in enumerate((r, gr, b)))
        graded = g.grade_linear(scene, uniforms, target_exposure)
        pixels.extend((*[byte(encode(curve(v))) for v in graded], alpha))
    return Image.frombytes('RGBA', image.size, bytes(pixels))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', help='input JPEG, PNG, WebP, or JPEG XL')
    p.add_argument('output', help='new output file; extension selects format')
    p.add_argument('--code', required=True, help='22-integer target share code')
    p.add_argument('--transfer', choices=('srgb','game-gamma'), default='srgb', help='assumed input/output transfer (default: srgb)')
    p.add_argument('--baseline', choices=('neutral','none'), default='neutral', help='assumed source grade, not automatically detected')
    p.add_argument('--source-exposure', type=float, default=1.)
    p.add_argument('--target-exposure', type=float, default=1.)
    p.add_argument('--assume-srgb', action='store_true', help='discard an embedded ICC profile and treat pixels as sRGB (no profile conversion)')
    args = p.parse_args(argv)
    try:
        vals = code_values(args.code)
        fmt = FORMATS.get(os.path.splitext(args.output)[1].lower())
        if fmt is None:
            raise ValueError('output must end in .png, .jpg, .jpeg, .webp, or .jxl')
        Image.init()
        if fmt not in Image.SAVE:
            raise ValueError(f'{fmt} encoder unavailable; install Pillow codec support (pillow-jxl-plugin for JXL)')
        with Image.open(args.input) as src:
            if src.format not in FORMATS.values():
                raise ValueError(f'unsupported input format: {src.format}')
            if src.info.get('icc_profile') and not args.assume_srgb:
                raise ValueError('embedded ICC profile present; convert to sRGB first or explicitly pass --assume-srgb')
            if getattr(src, 'n_frames', 1) != 1:
                raise ValueError('animated/multiframe images are not supported')
            if src.width * src.height > 20_000_000:
                raise ValueError('image exceeds 20 megapixels')
            image = ImageOps.exif_transpose(src)
            out = transform(image, vals, args.transfer, args.baseline, args.source_exposure, args.target_exposure)
        if fmt == 'JPEG':
            if out.getchannel('A').getextrema() != (255, 255):
                raise ValueError('JPEG cannot preserve transparency; use PNG, WebP or JXL')
            out = out.convert('RGB')
        options = {'quality': 95} if fmt == 'JPEG' else {'lossless': True} if fmt == 'WEBP' else {}
        # Exclusive create prevents overwriting the input or any existing output.
        with open(args.output, 'xb') as f:
            try:
                out.save(f, format=fmt, **options)
            except Exception:
                f.close()
                os.unlink(args.output)
                raise
        print(f'Wrote {args.output}; approximate model, not an in-game match.', file=sys.stderr)
        return 0
    except (OSError, ValueError) as e:
        print(f'error: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
