"""Neutral share-code round trip: bytes 0-3 become 4; bytes >= 4 stay.

The tone curve floors at 1e-4, so the encode cannot emit display bytes 0-3
(E-0546). A copy of the input fails this file. That copy was added for the
golden reset case in 414200e and for filter_still in f8be629.
"""
import base64
import unittest

import numpy as np

import grade_reference as G
import uber_precision_model as U


def _neutral_grey_bytes():
    px = np.arange(256, dtype=np.uint8).reshape(-1, 1).repeat(3, axis=1)
    lut = U.webapp_inverse_lut()
    u = U.shader_uniforms(G.NEUTRAL_CODE)
    scene = U.r32(lut[px.astype(int)] / u["key0"][:3])
    return U.to8_canvas(U.uber_block(scene, u, "f32", fused=False))[:, 0]


class NeutralByteFloorTests(unittest.TestCase):
    def test_shader_path_lifts_0_to_3_and_keeps_the_rest(self):
        got = _neutral_grey_bytes()
        self.assertEqual(got[:8].tolist(), [4, 4, 4, 4, 4, 5, 6, 7])
        self.assertTrue(np.array_equal(got[4:], np.arange(4, 256)))

    def test_golden_reset_runs_the_block_instead_of_copying(self):
        fixture = U.golden(n_random_codes=0, n_pixels=256)
        raw = np.frombuffer(
            base64.b64decode(next(c["out"] for c in fixture["cases"] if c["name"] == "reset")),
            dtype=np.uint8,
        ).reshape(-1, 3)[:, 0]
        self.assertEqual(
            raw[:8].tolist(),
            [4, 4, 4, 4, 4, 5, 6, 7],
            "golden()'s reset case copied the input, so bytes 0-3 stayed 0-3. "
            "Delete that copy and run uber_block: the 1e-4 floor lifts them to 4 (E-0546).",
        )
        self.assertTrue(np.array_equal(raw, _neutral_grey_bytes()))


if __name__ == "__main__":
    unittest.main()
