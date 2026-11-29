"""Tests for the synthetic neutral-source round trip, not a game screenshot (E-0349)."""
import unittest
import grade_reference as g
import neutral_baseline_experiment as e


class BaselineExperimentTests(unittest.TestCase):
    def test_neutral_source_matches_neutral_truth(self):
        for scene in e.SCENES:
            source, truth, naive, corrected = e.experiment(scene, e.NEUTRAL)
            self.assertEqual(source, truth)
            self.assertGreater(max(abs(a - b) for a, b in zip(naive, truth)) * 255, 0.1)
            self.assertLess(max(abs(a - b) for a, b in zip(corrected, truth)) * 255, 0.001)

    def test_non_neutral_target(self):
        for target in (e.APEX, e.WARM):
            for scene in e.SCENES:
                _, truth, naive, corrected = e.experiment(scene, target)
                self.assertGreater(max(abs(a - b) for a, b in zip(naive, truth)) * 255, 0.1)
                self.assertLess(max(abs(a - b) for a, b in zip(corrected, truth)) * 255, 0.001)

    def test_baseline_is_not_identity(self):
        wb = g.white_balance()
        self.assertTrue(all(w > 0 for w in wb))
        self.assertGreater(max(abs(w - 1) for w in wb), 0.01)

    def test_wrong_baseline_still_leaves_error(self):
        """Dividing out the *wrong* temperature must not 'fix' the picture.

        This is the guard against reading the correction as a generic screenshot inverse: a
        source graded at 4500 K corrected with the 6500 K vector stays visibly off.
        """
        scene = (0.18, 0.18, 0.18)
        source, truth, _, _ = e.experiment(scene, e.NEUTRAL, source_temperature=4500.0)
        recovered = tuple(g.inverse_aces(c) for c in g.decode(source))
        target_u = g.uniforms_from_code(e.NEUTRAL)
        wrong = g.grade_display_from_linear(
            tuple(g.f32(c / w) for c, w in zip(recovered, g.white_balance(6500.0))), target_u)
        self.assertGreater(max(abs(a - b) for a, b in zip(wrong, truth)) * 255, 0.5)

    def test_headline_numbers(self):
        """Pinned deltas, so a model change cannot silently rewrite the entry.

        E-0349 published (1.8013, -1.1519, 0.9348) / (1.6381, -1.1156, 0.9791) /
        (0.9178, -0.8377, 0.4999) with the pre-E-0323 ACES curve; after that fix the same
        cases gave (2.5638, -1.6081, 1.3232) / (2.4254, -1.6263, 1.3362) / (1.3588, -1.2202,
        0.6814) (E-0344, recorded in E-0383). The shader's encode exponent float32(0.4545)
        (E-0494) and the disassembled fmadd order of the white balance (E-0495) move the first
        two cases in the fourth decimal, to the values below (recorded in E-0495); the warm case
        (-1.22016) still rounds to its earlier values.
        """
        published = {
            "neutral": (2.5637, -1.608, 1.3232),
            "apex": (2.4252, -1.6262, 1.3361),
            "warm": (1.3588, -1.2202, 0.6814),
        }
        for name, target, temp in e.CASES[:3]:
            _, _, naive, _ = e.experiment((0.18, 0.18, 0.18), target, temp)
            _, truth, _, _ = e.experiment((0.18, 0.18, 0.18), target, temp)
            got = tuple(round(255.0 * (a - b), 4) for a, b in zip(naive, truth))
            self.assertEqual(got, published[name])


if __name__ == "__main__":
    unittest.main()
