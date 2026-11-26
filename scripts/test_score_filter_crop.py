"""Synthetic controls only; never read or write game frames."""
import unittest

from PIL import Image

import compare_models as model
from score_filter_crop import score, settings

NEUTRAL = '0_1_30_300_1000_1500' + '_0_0_0_1000' * 4


class CalibrationTest(unittest.TestCase):
    def test_single_channel_error(self):
        src = Image.new('RGB', (2, 1), (80, 100, 120))
        dst = src.copy()
        dst.putpixel((1, 0), (80, 112, 120))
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
        expected = model.fl_grade(tuple(v/255 for v in px), groups, ranges)
        dst = Image.new('RGB', (1, 1), tuple(round(v*255) for v in expected))
        scores = score(Image.new('RGB', dst.size, px), dst, code)['scores']
        self.assertEqual(scores['filter_lab_B']['max_abs'], 0)
        self.assertGreater(scores['code_A']['mae'], 0)
        self.assertGreater(scores['unchanged']['mae'], 0)

    def test_reject_unsupported_input(self):
        for code in (NEUTRAL[2:], NEUTRAL.replace('_300_', '_30_'), NEUTRAL.replace('0_1_', '0_0_', 1)):
            with self.subTest(code=code), self.assertRaises(ValueError):
                settings(code)
        for other in (Image.new('RGB', (2, 1)), Image.new('RGBA', (1, 1))):
            with self.assertRaises(ValueError):
                score(Image.new('RGB', (1, 1)), other, NEUTRAL)


if __name__ == '__main__':
    unittest.main()
