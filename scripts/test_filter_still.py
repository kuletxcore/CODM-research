"""Synthetic-only tests; run in a venv with Pillow and optional pillow-jxl-plugin."""
import os
import tempfile
import unittest
try:
    from PIL import Image
    import filter_still as f
except ImportError:
    Image = None
    f = None

APEX = '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000'
N = f.g.NEUTRAL_CODE if f else ''


@unittest.skipIf(f is None, 'Pillow is not installed')
class StillTests(unittest.TestCase):
    def test_game_gamma_neutral_lifts_bytes_0_to_3(self):
        im = Image.new('RGBA', (8, 1))
        im.putdata([(i, i, i, 10 + i) for i in range(8)])
        out = f.transform(im, f.code_values(N), transfer='game-gamma')
        self.assertEqual([px[0] for px in out.getdata()], [4, 4, 4, 4, 4, 5, 6, 7])
        self.assertEqual([px[3] for px in out.getdata()], list(range(10, 18)))
        colour = Image.new('RGBA', (2, 1))
        colour.putdata([(100, 70, 30, 255), (255, 255, 255, 99)])
        kept = f.transform(colour, f.code_values(N), transfer='game-gamma')
        self.assertEqual(list(kept.getdata()), [(100, 70, 30, 255), (255, 255, 255, 99)])

    def test_target_changes_colour_and_preserves_alpha(self):
        im = Image.new('RGBA', (1,1), (125,90,50,42))
        out = f.transform(im, f.code_values(APEX))
        self.assertNotEqual(out.getpixel((0,0))[:3], (125,90,50))
        self.assertEqual(out.getpixel((0,0))[3], 42)

    def test_curve_independent_evidence(self):
        self.assertAlmostEqual(f.curve(.18), .2668981341, places=8)
        self.assertAlmostEqual(f.inverse_tone(f.curve(.18)), .18, places=9)
        self.assertEqual(f.inverse_tone(f.FLOOR), 0)
        self.assertAlmostEqual(f.srgb_decode(f.srgb_encode(.18)), .18, places=12)

    def test_negative_uber_curve_and_nonnegative_inverse(self):
        # Independent float32 shader-model check; the inverse still selects the
        # nonnegative branch, not a negative solution of this non-monotone curve.
        for x in (-0.2, -0.06, -0.001, 0.18, 1.0):
            self.assertAlmostEqual(f.curve(x), f.g.aces_curve((x,))[0], places=5)
        self.assertGreater(f.curve(-0.2), f.FLOOR)
        self.assertAlmostEqual(f.inverse_tone(f.curve(-0.2)),
                               f.inverse_tone(f.g.aces_curve((-0.2,))[0]), places=5)
        self.assertGreater(f.inverse_tone(f.curve(-0.2)), 0)

    def test_legal_saturation_can_bounce_negative_lanes(self):
        vals = f.code_values(N)
        vals[9] = 2000  # Simple saturation 100 on the panel
        im = Image.new('RGBA', (1, 1), (200, 30, 30, 42))
        self.assertEqual(f.transform(im, vals).getpixel((0, 0)), (224, 73, 80, 42))

    def test_validation(self):
        for bad in ('1_2', N.replace('_30_', '_3.0_'), N.replace('_30_', '_3000000000_')):
            with self.assertRaises(ValueError): f.code_values(bad)
        with self.assertRaises(ValueError): f.transform(Image.new('RGB',(1,1)), f.code_values(N), source_exposure=0)

    def test_file_formats_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d,'source.png')
            Image.new('RGB',(2,2),(120,70,50)).save(src)
            formats = ['png','jpg','webp']
            Image.init()
            if 'JXL' in Image.SAVE and 'JXL' in Image.OPEN: formats.append('jxl')
            for ext in formats:
                out = os.path.join(d,'output.'+ext)
                self.assertEqual(f.main([src,out,'--code',APEX]),0,ext)
                with Image.open(out) as im: self.assertEqual(im.size,(2,2))
                with open(out,'rb') as inp: before = inp.read()
                self.assertEqual(f.main([src,out,'--code',APEX]),2)
                with open(out,'rb') as inp: self.assertEqual(inp.read(),before)

    def test_alpha_jpeg_and_icc_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d,'a.png'); out = os.path.join(d,'a.jpg')
            Image.new('RGBA',(1,1),(5,6,7,0)).save(src)
            self.assertEqual(f.main([src,out,'--code',N]),2)
            self.assertFalse(os.path.exists(out))
            profiled = os.path.join(d,'icc.png')
            Image.new('RGB',(1,1)).save(profiled, icc_profile=b'test')
            self.assertEqual(f.main([profiled,out,'--code',N]),2)
            self.assertEqual(f.main([profiled,out,'--code',N,'--assume-srgb']),0)


if __name__ == '__main__': unittest.main()
