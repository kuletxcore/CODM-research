"""Synthetic controls only; no game frames are read or written."""
import binascii
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib

import compare_models as model
from score_filter_crop import PNG_SIGNATURE, ROOT, RGBImage, read_rgb_png, score, settings

NEUTRAL = '0_1_30_300_1000_1500' + '_0_0_0_1000' * 4
WORKSPACE = ROOT / 'workspace'


def chunk(name, data):
    return (struct.pack('>I', len(data)) + name + data
            + struct.pack('>I', binascii.crc32(name + data) & 0xffffffff))


def encode_rgb_png(width, height, pixels, filters=(0,)):
    """Create a minimal synthetic RGB PNG; supports every PNG row-filter type."""
    stride = width * 3
    if len(pixels) != height * stride:
        raise ValueError('synthetic pixel byte count mismatch')
    raw = bytearray()
    previous = bytes(stride)
    for y in range(height):
        row = pixels[y * stride:(y + 1) * stride]
        filter_type = filters[y % len(filters)]
        raw.append(filter_type)
        for i, value in enumerate(row):
            left = row[i - 3] if i >= 3 else 0
            above = previous[i]
            upper_left = previous[i - 3] if i >= 3 else 0
            if filter_type == 0:
                predictor = 0
            elif filter_type == 1:
                predictor = left
            elif filter_type == 2:
                predictor = above
            elif filter_type == 3:
                predictor = (left + above) // 2
            elif filter_type == 4:
                predictor = paeth(left, above, upper_left)
            else:
                raise ValueError('invalid synthetic PNG filter')
            raw.append((value - predictor) & 0xff)
        previous = row
    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    return (PNG_SIGNATURE + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw))
            + chunk(b'IEND', b''))


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def save_png(path, width, height, pixels, filters=(0,)):
    path.write_bytes(encode_rgb_png(width, height, pixels, filters))


class CalibrationTest(unittest.TestCase):
    def test_single_channel_error(self):
        src = RGBImage(2, 1, bytes((80, 100, 120, 80, 100, 120)))
        dst = RGBImage(2, 1, bytes((80, 100, 120, 80, 112, 120)))
        result = score(src, dst, NEUTRAL)
        self.assertEqual(result['pixels'], 2)
        for row in result['scores'].values():
            self.assertEqual(row, {'mae_rgb': [0, 6, 0], 'mae': 2, 'max_abs': 12})

    def test_non_neutral_observation(self):
        code = '0_1_45_145_308_408' + '_0_0_0_1000' * 2 + '_250_700_-100_1500_500_300_100_800'
        groups, ranges = settings(code)
        self.assertEqual(groups['midtones'], (90, 70, 45, 75))
        self.assertEqual(ranges['highlight'], (308, 408))
        px = (242, 220, 210)
        expected = model.fl_grade(tuple(value / 255 for value in px), groups, ranges)
        target = RGBImage(1, 1, bytes(round(value * 255) for value in expected))
        result = score(RGBImage(1, 1, bytes(px)), target, code)['scores']
        self.assertEqual(result['filter_lab_B']['max_abs'], 0)
        self.assertGreater(result['code_A']['mae'], 0)
        self.assertGreater(result['unchanged']['mae'], 0)

    def test_profile_value_is_not_an_enable_flag(self):
        baseline = settings(NEUTRAL)
        parts = NEUTRAL.split('_')
        for value in ('0', '-2147483648', '2147483647'):
            parts[1] = value
            with self.subTest(profile_value=value):
                self.assertEqual(settings('_'.join(parts)), baseline)
        parts[1] = '2147483648'
        with self.assertRaises(ValueError):
            settings('_'.join(parts))

    def test_png_filters_and_cli_control(self):
        WORKSPACE.mkdir(exist_ok=True)
        pixels = bytes((5, 40, 200, 21, 35, 190,
                        16, 44, 210, 28, 52, 180,
                        32, 48, 160, 41, 55, 150,
                        50, 65, 140, 62, 75, 130,
                        80, 90, 120, 91, 102, 111))
        with tempfile.TemporaryDirectory(prefix='crop-cal-', dir=WORKSPACE) as tmp:
            png = Path(tmp) / 'filters.png'
            encoded = encode_rgb_png(2, 5, pixels, filters=(0, 1, 2, 3, 4))
            png.write_bytes(encoded)
            self.assertEqual(read_rgb_png(png).pixels, pixels)

            corrupt = Path(tmp) / 'bad-crc.png'
            corrupt_bytes = bytearray(encoded)
            corrupt_bytes[-1] ^= 1
            corrupt.write_bytes(corrupt_bytes)
            with self.assertRaisesRegex(ValueError, 'CRC'):
                read_rgb_png(corrupt)

            non_rgb = Path(tmp) / 'rgba.png'
            rgba_header = struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0)
            non_rgb.write_bytes(PNG_SIGNATURE + chunk(b'IHDR', rgba_header))
            with self.assertRaisesRegex(ValueError, 'truecolor RGB'):
                read_rgb_png(non_rgb)

            ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
            idat = chunk(b'IDAT', zlib.compress(bytes((0, 80, 100, 120))))
            animated = Path(tmp) / 'animated.png'
            animated.write_bytes(PNG_SIGNATURE + ihdr + chunk(b'acTL', bytes(8)) + idat + chunk(b'IEND', b''))
            with self.assertRaisesRegex(ValueError, 'animated PNGs'):
                read_rgb_png(animated)

            split_idat = Path(tmp) / 'split-idat.png'
            split_idat.write_bytes(PNG_SIGNATURE + ihdr + idat + chunk(b'vpAg', b'')
                                   + idat + chunk(b'IEND', b''))
            with self.assertRaisesRegex(ValueError, 'consecutive'):
                read_rgb_png(split_idat)

            before = bytes((80, 100, 120, 80, 100, 120))
            observed = bytes((80, 100, 120, 80, 112, 120))
            neutral_path = Path(tmp) / 'neutral.png'
            graded_path = Path(tmp) / 'graded.png'
            save_png(neutral_path, 2, 1, before)
            save_png(graded_path, 2, 1, observed)
            result = subprocess.run(
                [sys.executable, str(ROOT / 'scripts/score_filter_crop.py'),
                 str(neutral_path), str(graded_path), '--code', NEUTRAL],
                cwd=ROOT, check=True, capture_output=True, text=True)
            output = json.loads(result.stdout)
            expected = {'mae_rgb': [0.0, 6.0, 0.0], 'mae': 2.0, 'max_abs': 12}
            self.assertEqual(output['pixels'], 2)
            for row in output['scores'].values():
                self.assertEqual(row, expected)

    def test_reject_unsupported_inputs(self):
        for code in (NEUTRAL[2:], NEUTRAL.replace('_300_', '_30_'),
                     NEUTRAL.replace('0_1_', '5_1_', 1)):
            with self.subTest(code=code), self.assertRaises(ValueError):
                settings(code)
        with self.assertRaises(ValueError):
            score(RGBImage(1, 1, bytes((1, 2, 3))), RGBImage(2, 1, bytes(6)), NEUTRAL)
        with self.assertRaises(ValueError):
            read_rgb_png(Path(__file__))


if __name__ == '__main__':
    unittest.main()
