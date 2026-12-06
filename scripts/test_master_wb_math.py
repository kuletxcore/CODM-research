#!/usr/bin/env python3
"""Guard: scripts/master_wb_math.py folds Simple + white balance in grade_reference's order.

    python3 scripts/test_master_wb_math.py     # no game bytes, no APK, no network

E-0495 fixes the operation order of ApplyMasterOnRuntimeData that grade_reference.apply_master
follows: `(gain * band_col) * ((wb * simple_col) * simple_gain)`. float32 multiplication is not
associative, so a different order moves keys by up to ~5e-7 and flips about 1 in 64,800 8-bit
channels. master_wb_math.py is the worksheet that prints those uniforms from the disassembly, so
its fold must agree with the reference to the last bit. Comparisons here are on the float32 bit
pattern, not on a tolerance.
"""

import os
import random
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402
import master_wb_math as M  # noqa: E402

APEX = G.parse_code(
    "0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000")
TEMPERATURES = (None, 3000.0, 5800.0, 6500.0, 7000.0, 10000.0)


def bits(values):
    """float32 bit patterns, so a one-ulp difference fails."""
    flat = []
    for v in values:
        flat.extend(v if isinstance(v, (tuple, list)) else (v,))
    return [struct.unpack("<I", struct.pack("<f", x))[0] for x in flat]


def random_codes(n=200, seed=20261206):
    rng = random.Random(seed)
    codes = [list(G.parse_code(G.NEUTRAL_CODE)), list(APEX)]
    for _ in range(n):
        code = [0, 1, 0, 0, 0, 0] + [0] * 16
        for base in (6, 10, 14, 18):
            code[base:base + 4] = [rng.randint(0, 1000), rng.randint(0, 1000),
                                   rng.randint(-1000, 1000), rng.randint(0, 2000)]
        codes.append(code)
    return codes


class MasterFoldMatchesReference(unittest.TestCase):
    def setUp(self):
        # the worksheet's white balance needs game-derived coefficients; the reference's does not,
        # so feed the worksheet the reference's vector and test only the fold.
        self._wb = M.white_balance
        M.white_balance = lambda t, coeffs: (None, None, G.white_balance(t))

    def tearDown(self):
        M.white_balance = self._wb

    def test_apply_master_is_bit_identical_to_reference(self):
        rng = random.Random(7)
        for _ in range(5000):
            col = tuple(G.f32(rng.random()) for _ in range(3))
            m_col = tuple(G.f32(rng.random()) for _ in range(3))
            wb = tuple(G.f32(0.8 + 0.5 * rng.random()) for _ in range(3))
            bri, m_bri = G.f32(rng.uniform(-1, 1)), G.f32(rng.uniform(-1, 1))
            sat, m_sat = G.f32(rng.uniform(0, 2)), G.f32(rng.uniform(0, 2))
            want = G.apply_master((col, bri, sat), (m_col, m_bri, m_sat), wb)
            # worksheet takes the band already multiplied by (1 + bri), and master as (col, bri, sat)
            band = (tuple(G.f32(c * G.f32(1.0 + bri)) for c in col), sat)
            got = M.apply_master(band, (m_col, m_bri, m_sat), wb)
            self.assertEqual(bits(got[0]), bits(want[0]), (col, m_col, wb, bri, m_bri))
            self.assertEqual(bits([got[1]]), bits([want[1]]))

    def test_uniforms_are_bit_identical_to_reference(self):
        for code in random_codes():
            for temperature in TEMPERATURES:
                with self.subTest(code=G.encode_code(code), temperature=temperature):
                    # None = white balance off: the reference takes None, the worksheet a flag
                    ref = G.uniforms_from_code(code, temperature)
                    got = M.uniforms(code, temperature or 6500.0, {},
                                     with_wb=temperature is not None)
                    for name, g_key, r_key in zip(("key0", "key1Delta", "key2Delta"),
                                                  got[:3], ref[:3]):
                        self.assertEqual(bits(g_key), bits(r_key), name)


if __name__ == "__main__":
    unittest.main()
