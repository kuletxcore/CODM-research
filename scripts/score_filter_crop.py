#!/usr/bin/env python3
"""Score registered, pre-cropped RGB PNGs. See docs/CROP_CALIBRATION.md."""
import argparse
import binascii
from dataclasses import dataclass
import json
from pathlib import Path
import re
import struct
import zlib

import compare_models as model


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT / 'workspace'
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'
MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_DIMENSION = 8192
MAX_PIXELS = 4_000_000
INT32_MIN = -(2**31)
INT32_MAX = 2**31 - 1


@dataclass(frozen=True)
class RGBImage:
    """Decoded 8-bit RGB pixels; no color-profile conversion is performed."""

    width: int
    height: int
    pixels: bytes

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValueError('image dimensions must be positive')
        if len(self.pixels) != self.width * self.height * 3:
            raise ValueError('RGB byte count does not match image dimensions')

    @property
    def size(self):
        return self.width, self.height


def settings(code):
    """Read the panel-domain subset both models can use without range repair."""
    if not isinstance(code, str):
        raise ValueError('expected a string with 22 underscore-separated Int32 fields')
    parts = code.split('_')
    if len(parts) != 22:
        raise ValueError('expected 22 underscore-separated Int32 fields')
    values = []
    for part in parts:
        token = part.strip()
        if not re.fullmatch(r'[+-]?[0-9]+', token):
            raise ValueError('expected 22 underscore-separated Int32 fields')
        try:
            value = int(token)
        except ValueError as exc:
            raise ValueError('share-code fields must fit signed Int32') from exc
        if not INT32_MIN <= value <= INT32_MAX:
            raise ValueError('share-code fields must fit signed Int32')
        values.append(value)
    preset, _profile_value, s0, s1, h0, h1, *fields = values
    if not 0 <= preset <= 4:
        raise ValueError('ProfileIdx must be in 0..4 for this model')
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
    if not isinstance(before, RGBImage) or not isinstance(observed, RGBImage) or before.size != observed.size:
        raise ValueError('expected equal-sized decoded RGB crops; no conversion or resizing is performed')
    uniforms = model.code_uniforms(*model.keys(groups), ranges)
    # ACES inverse depends only on the input byte, not the grade or pixel position.
    inverse = [model.aces_inv_channel((i / 255)**(1 / 0.4545)) for i in range(256)]
    totals = {name: [0, 0, 0] for name in ('unchanged', 'code_A', 'filter_lab_B')}
    peak = dict.fromkeys(totals, 0)
    for offset in range(0, len(before.pixels), 3):
        px = before.pixels[offset:offset+3]
        target = observed.pixels[offset:offset+3]
        a = model.code_grade(tuple(inverse[v] for v in px), uniforms)
        b = model.fl_grade(tuple(v / 255 for v in px), groups, ranges)
        for name, predicted in (('unchanged', px), ('code_A', map(display_byte, a)),
                                ('filter_lab_B', map(display_byte, b))):
            for channel, value in enumerate(predicted):
                error = abs(value - target[channel])
                totals[name][channel] += error
                peak[name] = max(peak[name], error)
    n = before.width * before.height
    return {'width': before.width, 'height': before.height, 'pixels': n, 'share_code': code,
            'scores': {name: {'mae_rgb': [value / n for value in sums],
                              'mae': sum(sums) / (3*n), 'max_abs': peak[name]}
                       for name, sums in totals.items()}}


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_rgb(raw, width, height):
    stride = width * 3
    expected = height * (stride + 1)
    if len(raw) != expected:
        raise ValueError('PNG decompressed byte count does not match dimensions')
    output = bytearray(width * height * 3)
    previous = bytearray(stride)
    source_offset = 0
    target_offset = 0
    for _ in range(height):
        filter_type = raw[source_offset]
        source_offset += 1
        filtered = raw[source_offset:source_offset + stride]
        source_offset += stride
        row = bytearray(stride)
        if filter_type == 0:
            row[:] = filtered
        elif filter_type in (1, 2, 3, 4):
            for i, value in enumerate(filtered):
                left = row[i - 3] if i >= 3 else 0
                above = previous[i]
                upper_left = previous[i - 3] if i >= 3 else 0
                if filter_type == 1:
                    predictor = left
                elif filter_type == 2:
                    predictor = above
                elif filter_type == 3:
                    predictor = (left + above) // 2
                else:
                    predictor = _paeth(left, above, upper_left)
                row[i] = (value + predictor) & 0xff
        else:
            raise ValueError(f'unsupported PNG filter type {filter_type}')
        output[target_offset:target_offset + stride] = row
        target_offset += stride
        previous = row
    return bytes(output)


def read_rgb_png(path):
    """Read a small, non-interlaced, 8-bit truecolor PNG from ignored workspace/."""
    try:
        image_path = Path(path).expanduser().resolve(strict=True)
        image_path.relative_to(WORKSPACE.resolve())
    except (OSError, ValueError) as exc:
        raise ValueError('crop PNGs must be readable files under ignored workspace/') from exc
    if not image_path.is_file():
        raise ValueError('crop PNGs must be regular files')
    if image_path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError('PNG exceeds the 64 MiB input limit')

    width = height = None
    seen_ihdr = seen_idat = seen_plte = False
    idat_ended = False
    idat = bytearray()
    with image_path.open('rb') as stream:
        if stream.read(8) != PNG_SIGNATURE:
            raise ValueError('expected a PNG file')
        while True:
            size_bytes = stream.read(4)
            if len(size_bytes) != 4:
                raise ValueError('PNG is missing its IEND chunk')
            length = struct.unpack('>I', size_bytes)[0]
            tag = stream.read(4)
            if len(tag) != 4 or any(not (65 <= b <= 90 or 97 <= b <= 122) for b in tag):
                raise ValueError('invalid PNG chunk type')
            if length > MAX_FILE_BYTES:
                raise ValueError('PNG chunk exceeds the input limit')
            data = stream.read(length)
            crc_bytes = stream.read(4)
            if len(data) != length or len(crc_bytes) != 4:
                raise ValueError('truncated PNG chunk')
            expected_crc = struct.unpack('>I', crc_bytes)[0]
            if binascii.crc32(tag + data) & 0xffffffff != expected_crc:
                raise ValueError('PNG chunk CRC mismatch')
            if seen_idat and tag not in (b'IDAT', b'IEND'):
                idat_ended = True

            if not seen_ihdr:
                if tag != b'IHDR':
                    raise ValueError('PNG IHDR must be the first chunk')
                if length != 13:
                    raise ValueError('invalid PNG IHDR length')
                width, height, depth, color_type, compression, filtering, interlace = struct.unpack('>IIBBBBB', data)
                if depth != 8 or color_type != 2 or compression != 0 or filtering != 0 or interlace != 0:
                    raise ValueError('expected a non-interlaced 8-bit truecolor RGB PNG')
                if (width == 0 or height == 0 or width > MAX_DIMENSION or height > MAX_DIMENSION
                        or width * height > MAX_PIXELS):
                    raise ValueError('PNG dimensions exceed the crop limits')
                seen_ihdr = True
            elif tag == b'IHDR':
                raise ValueError('PNG may contain only one IHDR chunk')
            elif tag == b'IDAT':
                if idat_ended:
                    raise ValueError('PNG IDAT chunks must be consecutive')
                seen_idat = True
                idat.extend(data)
            elif tag == b'PLTE':
                if seen_idat or seen_plte or length == 0 or length > 768 or length % 3:
                    raise ValueError('invalid PNG PLTE chunk')
                seen_plte = True
            elif tag == b'tRNS':
                raise ValueError('transparent PNGs are not supported')
            elif tag in (b'acTL', b'fcTL', b'fdAT'):
                raise ValueError('animated PNGs are not supported')
            elif tag == b'IEND':
                if length != 0 or not seen_idat:
                    raise ValueError('invalid PNG IEND chunk')
                if stream.read(1):
                    raise ValueError('unexpected data after PNG IEND')
                break
            else:
                if seen_idat:
                    idat_ended = True
                # Unknown critical chunks change pixel interpretation and are rejected.
                if not (tag[0] & 0x20):
                    raise ValueError(f'unsupported critical PNG chunk {tag.decode("ascii")}')

    expected = height * (width * 3 + 1)
    decoder = zlib.decompressobj()
    try:
        raw = decoder.decompress(bytes(idat), expected + 1)
    except zlib.error as exc:
        raise ValueError('invalid PNG image data') from exc
    if (len(raw) != expected or not decoder.eof or decoder.unused_data or decoder.unconsumed_tail):
        raise ValueError('PNG decompressed byte count does not match dimensions')
    return RGBImage(width, height, _unfilter_rgb(raw, width, height))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('neutral', type=Path, help='neutral reference crop under workspace/')
    parser.add_argument('observed', type=Path, help='graded crop of the same scene pixels under workspace/')
    parser.add_argument('--code', required=True, help='grade used in the observed crop')
    args = parser.parse_args()
    try:
        before = read_rgb_png(args.neutral)
        observed = read_rgb_png(args.observed)
        print(json.dumps(score(before, observed, args.code), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
