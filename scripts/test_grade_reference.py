#!/usr/bin/env python3
"""Regression tests for scripts/grade_reference.py. No game bytes, no APK, no network.

    python3 scripts/test_grade_reference.py          # or: python3 -m unittest discover -s scripts -p 'test_grade*'

Every assertion is either a fact already recorded in Evidence.md (cited inline) or a property
the model must have for a preview to be trustworthy. If a constant changes, one of these fails
and says which claim it belonged to.
"""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402

NEUTRAL = G.parse_code(G.NEUTRAL_CODE)
APEX = G.parse_code(
    "0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000")


class CodecTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertEqual(G.encode_code(NEUTRAL), G.NEUTRAL_CODE)

    def test_part_count_is_exact(self):
        with self.assertRaises(ValueError):
            G.parse_code("_".join(["0"] * 21))
        with self.assertRaises(ValueError):
            G.parse_code("_".join(["0"] * 23))
        with self.assertRaises(ValueError):        # trailing '_' makes 23 parts
            G.parse_code(G.NEUTRAL_CODE + "_")

    def test_grammar_matches_the_game_not_filter_lab(self):
        # E-0151: [ws][+|-]digits[ws] inside Int32. E-0150: no range checks at parse time.
        self.assertEqual(G.parse_code(G.NEUTRAL_CODE.replace("_1_", "_ 1 _")),
                         G.parse_code(G.NEUTRAL_CODE))
        self.assertEqual(G.parse_code("+" + G.NEUTRAL_CODE)[0], 0)
        for bad in ("1.5", "1e3", "NaN", "", "0x10"):
            parts = G.NEUTRAL_CODE.split("_")
            parts[6] = bad
            with self.assertRaises(ValueError, msg=bad):
                G.parse_code("_".join(parts))

    def test_grammar_is_ascii_digits_and_signs_only_but_dotnet_whitespace(self):
        """T-72 / E-0346: the digit/sign bytes in E-0151 are ASCII-only; the whitespace skip
        calls a function named IsWhiteSpace, so it is wider than ASCII space. Using plain
        Python `int(str)` for this field (the pre-E-0346 shape of `parse_code`) over-accepts
        Unicode decimal digits that the game's byte-range check cannot reach; verify the fixed
        parser rejects them, and separately accepts the extra whitespace characters."""
        accepted_ws = ("\u00a0", "\u0085", "\u1680", "\u180e", "\u2000", "\u2028", "\u2029",
                       "\u202f", "\u205f", "\u3000")
        for ws in accepted_ws:
            parts = G.NEUTRAL_CODE.split("_")
            parts[6] = f"{ws}123{ws}"
            self.assertEqual(G.parse_code("_".join(parts))[6], 123, msg=repr(ws))
        rejected = ("\u0660\u0661\u0662",  # Arabic-Indic digits
                    "\uff11\uff12\uff13",  # fullwidth digits
                    "\u0966\u0967\u0968",  # Devanagari digits
                    "\u2212123",           # Unicode minus sign U+2212
                    "\uff0b123",           # fullwidth plus
                    "\u200b123",           # zero-width space is not whitespace
                    "\ufeff123")           # ZWNBSP/BOM is not whitespace either
        for bad in rejected:
            parts = G.NEUTRAL_CODE.split("_")
            parts[6] = bad
            with self.assertRaises(ValueError, msg=repr(bad)):
                G.parse_code("_".join(parts))

    def test_no_range_check_but_late_clamp(self):
        # field 2 = Range0 = 9999 parses, and only the shader-side clamp bounds it (E-0158)
        parts = G.NEUTRAL_CODE.split("_")
        parts[2] = "9999"
        vals = G.parse_code("_".join(parts))
        self.assertEqual(vals[2], 9999)
        d, m0, m1, b0 = G.range_keys(*vals[2:6])
        self.assertLessEqual(d, 5.0)


class RangeTests(unittest.TestCase):
    def test_default_range_key_lerp(self):
        # E-0186 / E-0212: the defaults 30/300/1000/1500 give (3.7037, -0.1111, 2, -2)
        d, m0, m1, b0 = G.range_keys(30, 300, 1000, 1500)
        self.assertAlmostEqual(d, 0.03, places=6)
        self.assertAlmostEqual(m0, 0.30, places=6)
        self.assertAlmostEqual(m1, 1.00, places=6)
        self.assertAlmostEqual(b0, 1.50, places=6)
        got = G.key_lerp(30, 300, 1000, 1500)
        for a, b in zip(got, (3.7037, -0.1111, 2.0, -2.0)):
            self.assertAlmostEqual(a, b, places=3)

    def test_each_ramp_divides_its_own_offset(self):
        # E-0186: separate fdiv instructions at 0x9983258 (.y) and 0x9983268 (.w).
        # Move the exact 5/8..1 interval from the bright ramp to the dark ramp.
        # Its offset is -5/3, rounded to 0xbfd55555; multiplying -5/8 by the
        # already rounded slope (8/3) would give the adjacent word 0xbfd55556.
        for bounds, words in (
            ((125, 250, 625, 1000), "41000000 bf800000 402aaaab bfd55555"),  # 8, -1, 8/3, -5/3
            ((625, 1000, 1250, 1500), "402aaaab bfd55555 40800000 c0a00000"),  # 8/3, -5/3, 4, -5
        ):
            with self.subTest(bounds=bounds):
                expected = struct.unpack(">4f", bytes.fromhex(words))
                self.assertEqual(G.key_lerp(*bounds), expected)

    def test_upper_clamp_is_five_before_the_repair(self):
        # E-0158/E-0212: (bri, sat, min, max) <= (1, 2, 5, 5) is applied first; the +0.01 repair
        # runs afterwards and is NOT re-clamped, so an all-equal code lands on .../5.01/5.02
        d, m0, m1, b0 = G.range_keys(9000, 9000, 9000, 9000)
        self.assertEqual(d, 5.0)
        self.assertAlmostEqual(m0, 5.01, places=4)
        self.assertAlmostEqual(m1, 5.02, places=4)
        self.assertAlmostEqual(b0, 5.03, places=4)

    def test_repair_is_ge_triggered_and_adds_0_01(self):
        # E-0212: `if !(d < m0) m0 = d + 0.01`, then the same for m1 and b0, in that order
        d, m0, m1, b0 = G.range_keys(500, 500, 500, 500)
        self.assertEqual(d, 0.5)
        self.assertAlmostEqual(m0, 0.51, places=6)
        self.assertAlmostEqual(m1, 0.52, places=6)
        self.assertAlmostEqual(b0, 0.53, places=6)
        self.assertTrue(d < m0 < m1 < b0)

    def test_repair_can_push_past_the_clamp(self):
        # E-0212: nothing is re-clamped after the repair, so a repaired 5.0 becomes 5.01
        d, m0, m1, b0 = G.range_keys(5000, 5000, 5000, 5000)
        self.assertGreater(b0, 5.0)

    def test_inverted_share_code_is_repaired_not_rejected(self):
        # the import path has no range checks (E-0150); the shader side repairs (E-0212)
        got = G.key_lerp(1500, 1000, 300, 30)
        self.assertTrue(all(map(lambda v: v == v, got)))     # no NaN from a zero denominator


class KeyTests(unittest.TestCase):
    def test_neutral_groups_have_unit_saturation(self):
        # E-0046: sat key = 2 * panel/100, so panel 50 -> 1000 raw -> 1.0
        col, bri, sat = G.color_key((0, 0, 0, 1000), tinted_zone=True)
        self.assertEqual(sat, 1.0)
        self.assertEqual(bri, 0.0)
        self.assertAlmostEqual(G.luma601(col), G.luma601((1.0, 1.0, 1.0)), places=5)

    def test_tint_zero_is_white_for_any_hue(self):
        # E-0157: HSVToRGB returns white whenever S == 0, whatever H is
        for hue in (0, 250, 999, 1000, -400):
            self.assertEqual(G.hsv_to_rgb(hue / 1000.0, 0.0), (1.0, 1.0, 1.0))

    def test_hue_wraps_in_minus_one_to_one(self):
        # E-0157: sectors -1..6 wrap (so -166..1166 raw is a full turn and a bit),
        # beyond that the switch falls through and the colour is black.
        self.assertNotEqual(G.hsv_to_rgb(-0.10, 1.0), (0.0, 0.0, 0.0))
        self.assertNotEqual(G.hsv_to_rgb(1.10, 1.0), (0.0, 0.0, 0.0))
        self.assertEqual(G.hsv_to_rgb(-0.20, 1.0), (0.0, 0.0, 0.0))
        self.assertEqual(G.hsv_to_rgb(1.20, 1.0), (0.0, 0.0, 0.0))

    def test_swatch_geometry(self):
        # E-0044: eight swatches 45 deg apart; Red@100 and Orange@0 are the same colour
        self.assertEqual(len(G.SWATCHES), 8)
        red = G.swatch_color(0)
        self.assertAlmostEqual(red[0], 1.0, places=6)
        self.assertAlmostEqual(red[1], 0.0, places=6)
        # HSVToRGB(125/1000) must equal the index-1 swatch, which is what makes them collide
        self.assertEqual(G.hsv_to_rgb(0.125, 1.0), G.swatch_color(1))

    def test_zone_colour_darkens_by_its_own_rec601_luma(self):
        # E-0046: zone key = colour * L601(colour); Simple skips that factor
        tinted, _, _ = G.color_key((176, 1000, 0, 1000), tinted_zone=True)
        plain, _, _ = G.color_key((176, 1000, 0, 1000), tinted_zone=False)
        self.assertLess(G.luma601(tinted), G.luma601(plain))
        # exactly the Rec.601 luma of the tint colour, which is what makes a zone dim
        self.assertAlmostEqual(G.luma601(tinted), G.luma601(plain) * G.luma601(plain), places=5)

    def test_brightness_is_applied_once(self):
        # E-0046 + E-0178: each key's own (1+b) is applied by ApplyMasterOnRuntimeData, once.
        # A group at bri=+1000 must be double the same group at bri=0.
        a = G.uniforms_from_code(G.parse_code(G.NEUTRAL_CODE))
        parts = G.NEUTRAL_CODE.split("_")
        parts[10 + 2] = "1000"          # Dark2 = Shadows brightness
        b = G.uniforms_from_code(G.parse_code("_".join(parts)))
        for i in range(3):
            self.assertAlmostEqual(b[0][i] / a[0][i], 2.0, places=4)

    def test_constrain_clamps_brightness_and_saturation(self):
        # E-0158: (bri, sat) <= (1, 2); the lower bound is A-2's (-1, 0)
        col, bri, sat = G.constrain_key(((1.0, 1.0, 1.0), 5.0, 9.0))
        self.assertEqual((bri, sat), (1.0, 2.0))
        col, bri, sat = G.constrain_key(((1.0, 1.0, 1.0), -5.0, -9.0))
        self.assertEqual((bri, sat), (-1.0, 0.0))

    def test_nan_passes_the_vector_clamp(self):
        # fcmgt is false for NaN both ways, so a NaN lane survives ConstrainValue
        self.assertNotEqual(G.constrain(float("nan"), -1.0, 1.0), 1.0)


def _raw_cct(kelvin):
    """`cct_to_rgb` without the `[0, 1]` clamp, so a test can see which lane binds (E-0304)."""
    K = G.f32(kelvin)
    if K > 40000.0:
        K = G.f32(40000.0)
    t = G.f32(1.0) if K < 1000.0 else G.f32(K / 1000.0)
    if t < 6.57:
        return (1.0,
                G.f32(G.f32(-399.809 + G.f32(414.271 * t) + G.f32(111.543 * G.f32(t * t))) /
                      G.f32(2779.24 + G.f32(164.143 * t) + G.f32(84.7356 * G.f32(t * t)))),
                G.f32(G.f32(348.963 - G.f32(523.53 * t) + G.f32(183.62 * G.f32(t * t))) /
                      G.f32(2848.82 - G.f32(214.52 * t) + G.f32(78.8614 * G.f32(t * t)))))
    return (G.f32(G.f32(1.35651 + G.f32(0.216422 * t) + G.f32(0.000633715 * G.f32(t * t))) /
                  G.f32(-3.24223 + G.f32(0.918711 * t))),
            G.f32(G.f32(1370.38 + G.f32(734.616 * t) + G.f32(0.689955 * G.f32(t * t))) /
                  G.f32(-4625.69 + G.f32(1699.87 * t))),
            1.0)


class WhiteBalanceTests(unittest.TestCase):
    def test_remap_anchors(self):
        # E-0172's algebra: 6500 is the fixed point; the shift is subtracted on both sides
        self.assertAlmostEqual(G.white_balance_temperature(6500.0), 6500.0, places=3)
        self.assertAlmostEqual(G.white_balance_temperature(0.0), 15000.0, places=3)
        self.assertAlmostEqual(G.white_balance_temperature(15000.0), 0.0, places=3)
        # the branch switch at 6500 is continuous: both forms vanish there
        self.assertAlmostEqual(G.white_balance_temperature(6499.999),
                               G.white_balance_temperature(6500.001), places=2)
        # direction, which is the usable part of E-0172: below 6500 comes out above 6500
        self.assertGreater(G.white_balance_temperature(5800.0), 6500.0)
        self.assertLess(G.white_balance_temperature(7000.0), 6500.0)

    def test_remap_is_monotone_and_continuous_over_the_whole_span(self):
        # E-0303/E-0304: the map is strictly decreasing for every integer Kelvin in the
        # advertised span, so the white balance never reverses direction.
        prev = G.white_balance_temperature(G.TEMPERATURE_SPAN[0])
        for t in range(1, 15001):
            cur = G.white_balance_temperature(t)
            self.assertLess(cur, prev, f"not decreasing at {t} K")
            prev = cur

    def test_dead_band_above_the_callee_floor(self):
        # E-0304: the callee's `K < 1000 -> t = 1` guard pins every temperature past 13692 to the
        # same white-balance vector, so the top of the slider cannot change a pixel.
        for t in (13693, 14000, 15000):
            self.assertEqual(G.white_balance(t), G.white_balance(15000), f"{t} K")
        self.assertNotEqual(G.white_balance(13692), G.white_balance(13693))
        self.assertTrue(G.white_balance_temperature(13693) < 1000.0)
        self.assertTrue(G.white_balance_temperature(13692) >= 1000.0)
        self.assertAlmostEqual(G.white_balance(G.TEMPERATURE_LAST_USEFUL)[0], 3.0880, places=3)

    def test_channel_clamp_windows(self):
        # E-0304: only red ever hits the 1.0 ceiling, and only blue ever hits the 0.0 floor.
        hi = [t for t in range(15001)
              if any(c > 1.0 for c in _raw_cct(G.white_balance_temperature(t)))]
        lo = [t for t in range(15001)
              if any(c < 0.0 for c in _raw_cct(G.white_balance_temperature(t)))]
        self.assertEqual((min(hi), max(hi)), (6434, 6446))
        self.assertEqual((min(lo), max(lo)), (12662, 13610))
        # inside the 13 K window the clamped red equals blue to 6 decimals, as observed
        for t in range(6436, 6445):
            wb = G.white_balance(t)
            self.assertAlmostEqual(wb[0], wb[2], places=6, msg=f"{t} K")

    def test_useful_range_of_a_mid_grey(self):
        # Recomputed after fixing ACES coefficient scaling; E-0304 used the older model.
        code = G.parse_code(G.NEUTRAL_CODE)
        base = [c * 255 for c in G.grade_code((0.25, 0.25, 0.25), code, temperature=6500)]
        def spread(t):
            out = [c * 255 for c in G.grade_code((0.25, 0.25, 0.25), code, temperature=t)]
            return max(abs(a - b) for a, b in zip(out, base))
        self.assertLessEqual(spread(6400), 1.01)
        self.assertLessEqual(spread(6700), 1.06)
        self.assertGreater(spread(6300), 1.0)
        self.assertLessEqual(spread(7150), 3.61)
        self.assertGreater(spread(7300), 3.0)

    def test_shipped_profile_temperatures(self):
        # E-0172's table, byte-confirmed in both arms by E-0303 (which withdraws E-0296's reading
        # of the branch): a lower master temperature gives a redder vector after the CCT
        # conversion, and 6500 K is the map's fixed point.
        table = {5800: 7415.384766, 6200: 6892.307617, 6500: 6500.0,
                 6800: 6270.588379, 7000: 6117.646973}
        for kelvin, want in table.items():
            self.assertAlmostEqual(G.white_balance_temperature(kelvin), want, places=2,
                                   msg=f"{kelvin} K")
        # a lower master temperature ends up cooler: more blue relative to red (b itself can
        # saturate at its 1.0 clamp, so compare the b/r ratio)
        def b_over_r(k):
            rgb = G.cct_to_rgb(G.white_balance_temperature(k))
            return rgb[2] / rgb[0]
        self.assertGreater(b_over_r(5800.0), b_over_r(7000.0))
        # and the luma-normalised multiplier keeps its Rec.601 mean at 1
        for kelvin in (5800, 6200, 6500, 6800, 7000):
            self.assertAlmostEqual(G.luma601(G.white_balance(kelvin)), 1.0, places=5)

    def test_cct_fit_reproduces_e_0209_at_6500(self):
        # E-0209's own CCT column maps the shipped 6500 K to 6500 K, so that row is the one
        # the formula and the table agree on, and it is the row that matters (it is the default).
        rgb = G.cct_to_rgb(6500.0)
        nb = G.white_balance(6500.0)
        for i, want in enumerate((1.0, 0.94336, 0.98279)):
            self.assertAlmostEqual(rgb[i], want, places=4, msg=f"rgb {i}")
        for i, want in enumerate((1.0365, 0.9778, 1.0187)):
            self.assertAlmostEqual(nb[i], want, places=4, msg=f"norm {i}")

    def test_6500_is_not_identity(self):
        # The headline of H-13: even the shipped neutral temperature moves the image.
        nb = G.white_balance(6500.0)
        self.assertNotAlmostEqual(nb[0], 1.0, places=3)
        self.assertGreater(nb[0], 1.0)      # red up
        self.assertLess(nb[1], 1.0)         # green down


class UniformTests(unittest.TestCase):
    def test_neutral_code_composes_to_the_white_balance_only(self):
        k0, k1, k2, _ = G.uniforms_from_code(NEUTRAL)
        nb = G.white_balance(6500.0)
        for i in range(3):
            self.assertAlmostEqual(k0[i], nb[i], places=5)
            self.assertEqual(k1[i], 0.0)        # E-0178: Simple cancels out of the deltas
            self.assertEqual(k2[i], 0.0)
        self.assertEqual(k0[3], 1.0)
        self.assertEqual(k1[3], 0.0)
        self.assertEqual(k2[3], 0.0)

    def test_simple_saturation_cancels_in_the_delta_alpha_lanes(self):
        # docs/HOW_IT_WORKS.md §3 / E-0178: Simple's saturation is folded in as w + w_s - 1 on
        # every band, so it cancels in key1Delta.w and key2Delta.w and stays an offset in key0.w
        k0a, a1, a2, _ = G.uniforms_from_code(APEX)
        parts = G.encode_code(APEX).split("_")
        parts[9] = "1500"                       # only Simple's saturation changes
        k0b, b1, b2, _ = G.uniforms_from_code(G.parse_code("_".join(parts)))
        self.assertAlmostEqual(a1[3], b1[3], places=6)
        self.assertAlmostEqual(a2[3], b2[3], places=6)
        self.assertNotAlmostEqual(k0a[3], k0b[3], places=3)

    def test_simple_colour_is_a_global_factor(self):
        # E-0178: ApplyMasterOnRuntimeData depends only on the master key, so changing the
        # Simple group rescales each band's colour by the same factor. Set every band's tint to
        # 0 and saturation neutral so only the colour term is left, then compare the ratios.
        base = ["0", "1", "30", "300", "1000", "1500"] + ["0", "0", "0", "1000"] * 4
        one = list(base)
        one[6:10] = ["125", "1000", "0", "1000"]        # Simple: Orange, full tint
        two = list(base)
        two[6:10] = ["250", "1000", "0", "1000"]        # Simple: Yellow, full tint
        k0a, _, _, _ = G.uniforms_from_code(G.parse_code("_".join(one)))
        k0b, _, _, _ = G.uniforms_from_code(G.parse_code("_".join(two)))
        ratio = [k0b[i] / k0a[i] for i in range(3) if abs(k0a[i]) > 1e-3]
        want = [G.swatch_color(2)[i] / G.swatch_color(1)[i] for i in range(3)
                if abs(G.swatch_color(1)[i]) > 1e-3]
        for r, w in zip(ratio, want):
            self.assertAlmostEqual(r, w, places=3)

    def test_apex_matches_the_documented_table_without_white_balance(self):
        # docs/HOW_IT_WORKS.md §3's Apex row is the no-white-balance composition:
        #   key0 (1.137, 1.166, 0.883, 0.980), key1Delta (0.254, 0.141, -0.042, 0.040),
        #   key2Delta (-0.159, -0.068, 0.238, -0.020)
        with_gain = G.uniforms_from_code(APEX, temperature=None)
        for got, want in zip(with_gain[0], (1.137, 1.166, 0.883, 0.980)):
            self.assertAlmostEqual(got, want, places=2)
        for got, want in zip(with_gain[1], (0.254, 0.141, -0.042, 0.040)):
            self.assertAlmostEqual(got, want, places=2)
        for got, want in zip(with_gain[2], (-0.159, -0.068, 0.238, -0.020)):
            self.assertAlmostEqual(got, want, places=2)
        # ... and the shipped build's row is different, which is the point
        shipped = G.uniforms_from_code(APEX)
        self.assertNotAlmostEqual(shipped[0][0], 1.137, places=3)


class ShaderFormTests(unittest.TestCase):
    def test_band_weights_are_linear_ramps_in_linear_luma(self):
        # E-0050: w = saturate(L*lerp.x + lerp.y), not smoothstep; E-0047: handles in linear light
        lerp = G.key_lerp(30, 300, 1000, 1500)
        self.assertEqual(G._sat(0.0 * lerp[0] + lerp[1]), 0.0)      # black is fully Shadows
        mid = (0.15 * lerp[0] + lerp[1])
        self.assertAlmostEqual(mid, (0.15 - 0.03) / 0.27, places=4)
        self.assertEqual(G._sat(1.0 * lerp[2] + lerp[3]), 0.0)      # L<=0.5 never reaches Bright
        self.assertAlmostEqual(G._sat(1.25 * lerp[2] + lerp[3]), 0.5, places=4)

    def test_saturation_lerps_towards_luma(self):
        # E-0050: rgb*k.w - (L*k.w - L) == lerp(L, rgb, k.w)
        uniforms = ((1.0, 1.0, 1.0, 0.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0),
                    (0.0, 0.0, 0.0, 0.0))
        out = G.grade_linear((0.9, 0.2, 0.1), uniforms, exposure=1.0)
        L = G.luma709((0.9, 0.2, 0.1))
        for c in out:
            self.assertAlmostEqual(c, L, places=6)

    def test_exposure_is_clamped_at_zero(self):
        # E-0050: max(_ExposueOffsetValue + _CameraExposure, 0)
        uniforms = ((1.0, 1.0, 1.0, 1.0), (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.0),
                    (0.0, 0.0, 0.0, 0.0))
        self.assertEqual(G.grade_linear((0.5, 0.5, 0.5), uniforms, exposure=-2.0), (0.0, 0.0, 0.0))
        self.assertEqual(G.grade_linear((0.5, 0.5, 0.5), uniforms, exposure=1.0), (0.5, 0.5, 0.5))

    def test_aces_uses_the_shipped_pack_and_scale(self):
        # E-0189 + E-0166: coefficients 17.9285/0.214285/17.3571/4.21428, scale 0.14,
        # white point 50 + 0.001. Grey 0.18 must land on the Narkowicz curve, not on sRGB.
        P = G.PARAMS["aces_pack"]["value"]
        x = 0.18
        # Independent stored-coefficient form after cancelling the common upload scale.
        want = (x * (P[0] * x + P[1])) / (x * (P[2] * x + P[3]) + 1.0)
        self.assertAlmostEqual(G.aces_curve((x,))[0], want, places=6)
        self.assertAlmostEqual(G.aces_curve((0.18,))[0], 0.2668989, places=5)

    def test_aces_clamps_at_white_point_plus_epsilon(self):
        # SetACESParam uploads 50 + 0.001f (E-0166); the Uber text adds 0.00100000005 again
        # before the min() (E-0494), so the clamp sits at float32(50.001f + 0.001f).
        out = G.aces_curve((100.0,))
        top = G.aces_curve((G.f32(G.f32(50.0 + G.f32(0.001)) + G.f32(0.001)),))
        self.assertEqual(out, top)
        self.assertNotEqual(out, G.aces_curve((50.001,)))

    def test_inverse_aces_round_trips(self):
        for lin in (0.0, 0.001, 0.05, 0.18, 0.5, 1.0, 4.0):
            y = G.aces_curve((lin,))[0]
            self.assertAlmostEqual(G.inverse_aces(y), lin, places=4, msg=str(lin))

    def test_encode_is_gamma_2_2_not_piecewise_srgb(self):
        # E-0224: no sRGB surface on GLES3/Vulkan, so the only encode is the shader's power.
        self.assertAlmostEqual(G.encode((0.5,))[0], 0.5 ** G.PARAMS["inv_gamma"]["value"],
                               places=7)

    def test_encode_exponent_is_the_shader_literal_not_one_over_2_2(self):
        # E-0494: every Uber grade program writes `* 0.45449999`, which HLSLcc's %.9g makes
        # float32(0.4545) = 0x3ee8b439; float32(1/2.2) = 0x3ee8ba2f would print 0.454545468.
        self.assertEqual(G.u32(G.PARAMS["inv_gamma"]["value"]), 0x3EE8B439)
        self.assertEqual("%.9g" % G.f32(0.4545), "0.45449999")
        self.assertEqual("%.9g" % G.f32(1.0 / 2.2), "0.454545468")
        # 16 float32 steps apart, and the shader's constant gives the brighter encode
        self.assertEqual(G.u32(G.f32(1.0 / 2.2)) - G.u32(G.f32(0.4545)), 0x3EE8BA2F - 0x3EE8B439)
        self.assertGreater(G.encode((0.11,))[0], G.f32(G.f32(0.11) ** G.f32(1.0 / 2.2)))
        self.assertNotAlmostEqual(G.encode((0.05,))[0], 1.055 * 0.05 ** (1 / 2.4) - 0.055,
                                  places=3)


class EndToEndTests(unittest.TestCase):
    def test_neutral_code_is_near_identity_on_a_screenshot(self):
        """The gate a preview must pass: a neutral code barely moves an already-graded frame.

        With the display transfer undone, the ACES inverse applied and everything re-applied,
        only the shipped white balance (E-0209) should show: red up, green down, by a percent.
        """
        for name in ("midtone_grey", "bright_grey", "skin", "sky", "foliage"):
            px = G.COLORS[name]
            out = G.grade_code(px, NEUTRAL)
            # A copy of the pixel satisfies |delta| < 4 and hides a dropped white balance.
            self.assertGreater(out[0], px[0], msg=f"{name} red")
            self.assertLess(out[1], px[1], msg=f"{name} green")
            for i in range(3):
                self.assertLess(abs(out[i] - px[i]) * 255, 4.0, msg=f"{name} channel {i}")
        black = G.grade_code((0.0, 0.0, 0.0), NEUTRAL)
        self.assertEqual([int(c * 255 + 0.5) for c in black], [4, 4, 4])

    def test_skipping_the_screenshot_inverse_changes_the_output(self):
        """The trap: a preview that feeds display values in as if they were linear light."""
        out = G.grade_code((0.25, 0.25, 0.25), NEUTRAL, undo_existing_curve=False)
        self.assertLess(out[0], 0.245)

    def test_apex_look_moves_colour_the_expected_way(self):
        px = (0.45, 0.45, 0.45)
        out = G.grade_code(px, APEX)
        self.assertGreater(out[0], out[2])      # warm look: red over blue

    def test_grade_is_deterministic_and_pure(self):
        a = G.grade_code(G.COLORS["skin"], APEX)
        b = G.grade_code(G.COLORS["skin"], APEX)
        self.assertEqual(a, b)
        self.assertEqual(G.COLORS["skin"], (0.62, 0.44, 0.35))

    def test_output_is_in_range_for_legal_codes(self):
        for code in (G.NEUTRAL_CODE, G.encode_code(APEX)):
            for px in G.COLORS["grey_ramp"]:
                out = G.grade_code(px, G.parse_code(code))
                for c in out:
                    self.assertGreaterEqual(c, 0.0)
                    # ACES + the 1/2.2 encode can land a hair above 1.0; a preview must clamp
                    # at the very end, not inside the grade (the game's RT clamps on write).
                    self.assertLess(c, 1.01)


class Float32Tests(unittest.TestCase):
    def test_f32_is_round_to_nearest_float32(self):
        self.assertEqual(G.u32(G.f32(0.1)), 0x3DCCCCCD)
        self.assertEqual(G.u32(G.f32(1.0 / 2.2)), 0x3EE8BA2F)

    def test_save_truncates_toward_zero(self):
        # E-0161: SaveToLocal_New / SaveColorKeyToPrefs multiply by 1000f and use fcvtzs
        self.assertEqual(G.trunc_i32(G.f32(G.f32(0.251) * 1000.0)), 250)
        self.assertEqual(G.trunc_i32(G.f32(G.f32(-0.251) * 1000.0)), -250)

    def test_round_trip_loses_fifteen_scalars(self):
        # E-0161: HSV -> RGB -> HSV + fcvtzs(x*1000f) moves 15 scalars in [-1000..2000] by one
        drifted = [n for n in range(-1000, 2001)
                   if G.trunc_i32(G.f32(G.f32(n / 1000.0) * 1000.0)) != n]
        self.assertEqual(len(drifted), 15)
        self.assertIn(251, drifted)
        self.assertIn(1022, drifted)


if __name__ == "__main__":
    unittest.main(verbosity=1)
