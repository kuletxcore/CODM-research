"""Colour-key and porting controls. All inputs are synthetic; no APK needed."""
import json
from pathlib import Path
import unittest

import bcgs_grade_model as legacy
from color_key_convergence import census as convergence_census, orbit
from color_key_roundtrip import save_pair, save_rgb
import grade_reference as g
import master_wb_math as wb

CASES = json.loads((Path(__file__).resolve().parents[1] / 'tools/webapp/color-key-cases.json').read_text())
APEX = '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000'


def folded_uniforms(values):
    return (g.uniforms_from_code(values), legacy.uniforms(values),
            wb.uniforms(values, 6500, {}, with_wb=False))


class ColorKeyChecks(unittest.TestCase):
    def test_sector_permutations(self):
        for h, s, rgb in CASES['hueTintRGB']:
            with self.subTest(hue=h, tint=s):
                for convert in (g.hsv_to_rgb, legacy.hsv_to_rgb):
                    self.assertEqual(list(convert(g.f32(h / 1000), g.f32(s / 1000), 1)), rgb)

    def test_hsv_fused_subtract(self):
        # E-0324: rounding s*x before subtracting from 1 gives ...002 instead.
        for convert in (g.hsv_to_rgb, legacy.hsv_to_rgb):
            green = convert(g.f32(1 / 1000), g.f32(140 / 1000), 1)[1]
            self.assertEqual(g.u32(green), 0x3f5c6003)

    def test_apex_delta_signs_in_both_models(self):
        values = g.parse_code(APEX)
        for uniforms in (legacy.uniforms(values), g.uniforms_from_code(values)):
            for got, want in zip(uniforms[:3], [(1.178, 1.140, .899), (.263, .138, -.043), (-.165, -.066, .243)]):
                for channel, rounded in zip(got[:3], want):
                    self.assertAlmostEqual(channel, rounded, delta=.00051)

    def test_apex_identity_wb_is_a_separate_control(self):
        got = g.uniforms_from_code(g.parse_code(APEX), temperature=None)
        for v, want in zip(got[:3], [(1.137, 1.166, .883), (.254, .141, -.042), (-.159, -.068, .238)]):
            for channel, rounded in zip(v[:3], want):
                self.assertAlmostEqual(channel, rounded, delta=.00051)

    def test_saturation_extremes_and_band_differences(self):
        for case in CASES['fold']:
            values = g.parse_code(g.NEUTRAL_CODE)
            values[9::4] = case['raw']
            for uniforms in folded_uniforms(values):
                self.assertEqual([v[3] for v in uniforms[:3]], case['alpha'], case['name'])

    def test_saturation_operation_order(self):
        values = g.parse_code(g.NEUTRAL_CODE)
        values[13] = 1  # neutral Simple must preserve this input bit for bit
        for uniforms in folded_uniforms(values):
            self.assertEqual(g.u32(uniforms[0][3]), 0x3a83126f)
        band = g.f32(1 / 1000)
        self.assertEqual(g.u32(g.f32(band + 1) - 1), 0x3a831400)  # reassociation control

    def test_constrain_is_on_bands_not_master(self):
        # Distinguish which input is capped at this stage, not an import/UI verdict.
        values = g.parse_code(g.NEUTRAL_CODE)
        for master, dark, folded in [(1000, 2100, 2.), (2100, 1000, g.f32(2.1))]:
            values[9], values[13] = master, dark
            for uniforms in folded_uniforms(values):
                self.assertEqual(uniforms[0][3], folded)

    def test_cross_pair_repair(self):
        for case in CASES['range']:
            a, b, c, d = g.key_lerp(*case['raw'])
            L = case['atLuma']
            self.assertEqual([min(1, max(0, L * x + y)) for x, y in [(a, b), (c, d)]], case['ramps'])
        for actual, want in zip(g.range_keys(600, 700, 200, 300), (.6, .7, .71, .72)):
            self.assertAlmostEqual(actual, want, places=6)

    def test_unchanged_key_save(self):
        for pair, saved in [((125, 77), (125, 77)), ((190, 130), (189, 130)),
                            ((720, 247), (720, 246)), ((499, 251), (498, 250)),
                            ((333, 0), (0, 0)), ((1000, 500), (0, 500))]:
            self.assertEqual(save_pair(*pair), saved)
        self.assertEqual(save_pair(999, 1), (999, 0))
        self.assertEqual(save_pair(*save_pair(999, 1)), (0, 0))

    def test_reloading_saved_integers_is_not_resaving_the_same_rgb(self):
        self.assertEqual(list(orbit((999, 3))), [(h, 3) for h in range(999, 915, -1)])
        rgb = g.hsv_to_rgb(.999, .003)
        self.assertEqual([save_rgb(rgb) for _ in range(3)], [(998, 3)] * 3)
        self.assertEqual(list(orbit((1000, 16))), [(1000, 16), (0, 15), (0, 14), (0, 13)])
        self.assertEqual(list(orbit((999, 1))), [(999, 1), (999, 0), (0, 0)])

    def test_convergence_population(self):
        stats = convergence_census()
        canonical, achrom, full = (stats[k] for k in ('canonical', 'achromatic', 'full_turn'))
        self.assertEqual(sum(canonical.depths.values()), 1_000_000)
        self.assertEqual([canonical.depths[d] for d in (0, 1, 2, 83)], [696466, 205766, 62262, 1])
        self.assertEqual(canonical.longest, (83, (999, 3), (916, 3)))
        self.assertEqual(canonical.hue_drop, canonical.longest)
        self.assertEqual(canonical.tint_drop, (3, (0, 16), (0, 13)))
        self.assertEqual((canonical.ends_white, full.ends_white), (2000, 2))
        self.assertEqual(achrom.depths, {0: 1, 1: 1000})
        self.assertEqual(full.depths, {1: 955, 2: 40, 3: 5})

    def test_pre_simple_band_words_with_independent_substitutions(self):
        kr, kg, kb = g.PARAMS['luma601']['value']
        for case in CASES['bandPrecision']:
            h, t = case['h'], case['t']
            swatch = g.hsv_to_rgb(h / 1000, t / 1000)
            want = [int(word, 16) for word in case['rgb']]
            lum = g.luma601(swatch)
            split = g.f32(g.f32(g.f32(kr * swatch[0]) + g.f32(kg * swatch[1])) + g.f32(kb * swatch[2]))
            self.assertEqual(g.u32(lum), int(case['luma'], 16))
            self.assertEqual(g.u32(split), int(case['splitLuma'], 16))
            self.assertEqual(g.u32(g.f32(swatch[0] * lum)), int(case['multiplyRed'], 16))
            group = (h, t, 0, 1000)
            for rgb in (g.color_key(group, True)[0], legacy.color_key(group, True)[:3],
                        wb.band_key(h / 1000, t / 1000, 0, 1, zone=True)[0]):
                self.assertEqual([g.u32(v) for v in rgb], want)
            self.assertEqual(g.color_key(group, False)[0], swatch)  # Simple is not a zone
        self.assertEqual(g.color_key((1167, 500, 0, 1000), True)[0], (0., 0., 0.))

    def test_whole_grade_channel_lookup_requires_independence(self):
        linear = ((.25, .125, .125), (.25, .75, .75))
        pixels = ((128, 64, 64), (128, 192, 192))
        for sat, reds in [(500, [.2509765625, .55859375]), (1000, [.3125, .3125])]:
            v = g.parse_code(g.NEUTRAL_CODE)
            v[8:10] = [250, sat]   # non-identity RGB gain even for the W=1 control
            u = g.uniforms_from_code(v, temperature=None)
            self.assertEqual(u[:3], ((1.25, 1.25, 1.25, sat/1000), (0.,)*4, (0.,)*4))
            self.assertEqual([g.grade_linear(rgb, u)[0] for rgb in linear], reds)
            out = [round(255 * g.grade_code([x/255 for x in p], v, temperature=None)[0]) for p in pixels]
            self.assertEqual(out[0] == out[1], sat == 1000)  # not a golden for a specific ACES profile


if __name__ == '__main__':
    unittest.main()
