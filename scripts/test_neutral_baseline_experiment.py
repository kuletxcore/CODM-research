"""Tests for the synthetic neutral-source round trip, not a game screenshot."""
import unittest
import grade_reference as g
import neutral_baseline_experiment as e


class BaselineExperimentTests(unittest.TestCase):
    def test_neutral_source_matches_neutral_truth(self):
        for scene in e.SCENES:
            source, truth, naive, corrected = e.experiment(scene, e.NEUTRAL)
            self.assertEqual(source, truth)
            self.assertGreater(max(abs(a-b) for a, b in zip(naive, truth))*255, 0.1)
            self.assertLess(max(abs(a-b) for a, b in zip(corrected, truth))*255, 0.001)

    def test_non_neutral_target(self):
        for scene in e.SCENES:
            _, truth, naive, corrected = e.experiment(scene, e.APEX)
            self.assertGreater(max(abs(a-b) for a, b in zip(naive, truth))*255, 0.1)
            self.assertLess(max(abs(a-b) for a, b in zip(corrected, truth))*255, 0.001)

    def test_baseline_is_not_identity(self):
        wb = g.white_balance()
        self.assertTrue(all(w > 0 for w in wb))
        self.assertGreater(max(abs(w-1) for w in wb), 0.01)


if __name__ == '__main__':
    unittest.main()
