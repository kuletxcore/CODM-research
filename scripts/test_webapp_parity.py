#!/usr/bin/env python3
"""Regression for scripts/webapp_parity.py (T-97).

These tests need the pinned snapshots in git-ignored workspace/webapp-pinned/ and Node 22.18+;
when they are absent (a fresh clone, CI) the whole module skips. Nothing here reads game bytes.
"""
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import webapp_parity as wp  # noqa: E402

HAVE = all(os.path.exists(p) for p in wp.PINNED.values()) and os.path.exists(wp.HARNESS)


@unittest.skipUnless(HAVE, "pinned web-app snapshots or harness not present")
class ParityTests(unittest.TestCase):
    def test_neutral_code_is_identity_in_the_grounded_reference(self):
        """The default code's only effect is the white-balance multiply, so undoing it is exact.

        The exception is the tone curve's 1e-4 floor: a black pixel re-encodes to 1e-4 ** 0.4545
        = 4/255, which is the model's documented floor (E-0455), not a painter difference.
        """
        off = wp.grid()
        ref = wp.predict_reference(off, wp.NEUTRAL, "neutral")
        err = np.abs(ref.astype(int) - off.astype(int))
        self.assertLessEqual(err.mean(), 0.1)
        for ch in range(3):
            zero = off[..., ch] == 0
            self.assertLessEqual(err[..., ch][~zero].max(), 1)
            self.assertLessEqual(err[..., ch][zero].max(), 4, "the ACES floor, per channel")

    def test_not_undoing_the_neutral_gain_is_a_small_but_consistent_offset(self):
        """T-97 question (1): the size of the error, before any curve is involved."""
        off = wp.grid()
        a = wp.predict_reference(off, wp.code(sat_simple=0), "neutral")
        b = wp.predict_reference(off, wp.code(sat_simple=0), "none")
        mean = np.abs(a.astype(int) - b.astype(int)).mean()
        self.assertGreater(mean, 0.5, "the two conventions should differ on this grid")
        self.assertLess(mean, 4.0, "the offset is a few codes, not a different look")

    def test_research_painter_matches_the_reference_on_the_grounded_grid(self):
        """The research painter reproduces the game keys to well under a code on average.

        Its remaining outliers are the near-clip pixels where its game-key path writes
        (L + (r-L)*ks)*k without the game's negative-lane handling (E-0461): bound the mean
        tightly and the worst case loosely so that fix, when it lands, is visible here.
        """
        off = wp.grid()
        for c in (wp.code(tint_highlights=1000), wp.code(bri_simple=1000),
                  wp.code(tint_simple=1000), wp.code(tint_midtones=1000)):
            ref = wp.predict_reference(off, c, "neutral")
            app = wp.predict_app(off, c, "research")
            self.assertIsNotNone(app)
            e = np.abs(app.astype(int) - ref.astype(int))
            self.assertLessEqual(e.mean(), 0.6, c)
            self.assertLessEqual(e.max(), 70, c)

    def test_deployed_main_diverges_on_zone_tints(self):
        """The deployed painter (48d28a9) is the legacy smoothstep/Reinhard fit, not the game keys.

        Its Midtones tint residual is the largest found on the synthetic grid; assert it stays
        large so that a future deploy of a game-key painter is noticed here rather than being
        silently absorbed by a loose bound (E-0459).
        """
        off = wp.grid()
        c = wp.code(tint_midtones=1000)
        ref = wp.predict_reference(off, c, "neutral")
        app = wp.predict_app(off, c, "main")
        self.assertIsNotNone(app)
        self.assertGreater(np.abs(app.astype(int) - ref.astype(int)).mean(), 10.0)

    def test_main_accepts_no_negative_simple_saturation(self):
        """The deployed build's decode() refuses Simple sat -500 outright.

        E-0459: this is why the live site can be scored on six graded pairs and the branch on
        seven. It is a decode-side refusal, not the painter's `satGain` (E-0456).
        """
        off = wp.grid()
        self.assertIsNone(wp.predict_app(off, wp.code(sat_simple=-500), "main"))


if __name__ == "__main__":
    unittest.main()
