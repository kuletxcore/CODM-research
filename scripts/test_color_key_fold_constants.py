"""color_key_fold must use the shader constants from grade_reference, not a second spelling.

0.2126 was pasted as the shader luma in 9f32a3d. The range repair stayed a float64
0.01 after 614e03b moved the reference to float32 0.01f (E-0548).
"""
import unittest

import color_key_fold as F
import grade_reference as G


class ShaderConstantTests(unittest.TestCase):
    def test_luma_weights_are_the_shader_triple(self):
        self.assertEqual(F.LUMA709, G.PARAMS["luma709"]["value"])
        self.assertNotEqual(F.LUMA709[0], 0.2126)

    def test_grade_uses_those_weights(self):
        code = F.with_fields(F.NEUTRAL, mid_hue=0, mid_tint=1000, mid_sat=2000, simple_sat=0)
        uni = F.uniforms(code, F.WB_OFF)
        px = (0.08, 0.02, 0.02)
        w = G.PARAMS["luma709"]["value"]
        L = w[0] * px[0] + w[1] * px[1] + w[2] * px[2]
        k = F.key_at(uni, L)
        z = k[3]
        expect = [max(k[i] * ((1.0 - z) * L + z * px[i]), 1e-4) for i in range(3)]
        self.assertEqual(
            F.grade(px, uni),
            expect,
            "grade() is not using grade_reference.PARAMS['luma709']. "
            "Use that triple (0.2125, 0.7154, 0.0721), not 0.2126.",
        )

    def test_range_repair_matches_the_float32_reference(self):
        self.assertEqual(
            F.uniforms(F.NEUTRAL)[3],
            G.key_lerp(30, 300, 1000, 1500),
            "keyLerp drifted from grade_reference.key_lerp. "
            "Call that function; do not add a float64 0.01.",
        )
        parts = F.NEUTRAL.split("_")
        parts[2:6] = ["0", "0", "0", "0"]
        self.assertEqual(F.uniforms("_".join(parts))[3], G.key_lerp(0, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
