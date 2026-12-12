#!/usr/bin/env python3
"""Synthetic interpreter tests; no APK is needed and no app instructions copied."""
import unittest
from types import SimpleNamespace

from bcgs_native_trace import LaneTrace, Unsupported

CALLS = {0x100: "raw", 0x200: "master", 0x300: "subtract", 0x400: "range"}


def ins(m, o, address=0):
    return SimpleNamespace(mnemonic=m, op_str=o, address=address)


def initialise(trace, band="0x28"):
    trace.step(ins("ldr", f"x0, [x21, #{band}]"))
    trace.step(ins("bl", "#0x100"))


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.trace = LaneTrace(CALLS, {0x40: 0x80})

    def test_unknown_call_rejected(self):
        with self.assertRaises(Unsupported):
            self.trace.step(ins("bl", "#0xdead"))

    def test_unconditional_branch_rejected(self):
        with self.assertRaises(Unsupported):
            self.trace.step(ins("b", "#0xdead"))

    def test_unknown_instruction_rejected(self):
        with self.assertRaises(Unsupported):
            self.trace.step(ins("fneg", "s0, s0"))

    def test_guard_requires_exact_site_target_and_known_band(self):
        initialise(self.trace)
        # x0 is call-clobbered here, not a known pointer.
        with self.assertRaises(Unsupported):
            self.trace.step(ins("cbz", "x0, #0x80", 0x40))
        self.trace.step(ins("ldr", "x0, [x21, #0x28]"))
        with self.assertRaises(Unsupported):
            self.trace.step(ins("cbz", "x0, #0x84", 0x40))
        self.trace.step(ins("cbz", "x0, #0x80", 0x40))
        self.assertEqual(self.trace.preconditions, ["dark"])

    def test_all_four_lanes_retained(self):
        initialise(self.trace)
        self.trace.step(ins("stp", "s0, s1, [x23]"))
        self.trace.step(ins("stp", "s2, s3, [x23, #8]"))
        self.assertEqual([self.trace.outputs[("out0", off)] for off in (0, 4, 8, 12)],
                         [f"raw(dark)[{i}]" for i in range(4)])

    def test_low_pair_change_is_visible(self):
        initialise(self.trace)
        self.trace.step(ins("stp", "s3, s2, [x23]"))
        self.trace.step(ins("stp", "s2, s3, [x23, #8]"))
        self.assertEqual(self.trace.outputs[("out0", 0)], "raw(dark)[3]")

    def test_overlap_rejected(self):
        initialise(self.trace)
        self.trace.step(ins("stp", "s0, s1, [x23]"))
        with self.assertRaises(Unsupported):
            self.trace.step(ins("stp", "s2, s3, [x23, #4]"))

    def test_out_of_range_store_rejected(self):
        initialise(self.trace)
        with self.assertRaises(Unsupported):
            self.trace.step(ins("stp", "s0, s1, [x23, #0x10]"))

    def test_incomplete_outputs_rejected(self):
        with self.assertRaises(Unsupported):
            self.trace.run([])

    def test_full_output_coverage(self):
        for reg, field in (("x23", "0x28"), ("x22", "0x30"), ("x20", "0x38")):
            initialise(self.trace, field)
            self.trace.step(ins("stp", f"s0, s1, [{reg}]"))
            self.trace.step(ins("stp", f"s2, s3, [{reg}, #8]"))
        self.trace.step(ins("mov", "x0, x21"))
        self.trace.step(ins("bl", "#0x400"))
        self.trace.step(ins("stp", "s0, s1, [x19]"))
        self.trace.step(ins("stp", "s2, s3, [x19, #8]"))
        result = self.trace.run([])
        self.assertEqual(len(result), 4)
        self.assertTrue(all(len(v) == 4 for v in result.values()))
        self.assertEqual(result["out3"], [f"range[{i}]" for i in range(4)])

    def test_calls_clobber_volatile_float_but_preserve_s8(self):
        initialise(self.trace)
        self.trace.step(ins("fmov", "s8, s0"))
        self.trace.step(ins("fmov", "s16, s0"))
        initialise(self.trace, "0x30")
        self.assertEqual(self.trace.s["s8"], "raw(dark)[0]")
        with self.assertRaises(Unsupported):
            self.trace.step(ins("fmov", "s9, s16"))

    def test_calls_clobber_x0_and_require_reloading_pointer(self):
        initialise(self.trace)
        with self.assertRaises(Unsupported):
            self.trace.step(ins("bl", "#0x100"))

    def test_stack_pair_order_round_trip(self):
        initialise(self.trace)
        self.trace.step(ins("stp", "s1, s0, [sp, #8]"))
        initialise(self.trace, "0x30")
        self.trace.step(ins("ldp", "s0, s1, [sp, #8]"))
        self.assertEqual(self.trace.s["s0"], "raw(dark)[1]")
        self.assertEqual(self.trace.s["s1"], "raw(dark)[0]")

    def test_unknown_stack_read_rejected(self):
        with self.assertRaises(Unsupported):
            self.trace.step(ins("ldp", "s0, s1, [sp]"))

    def test_different_width_stack_overwrite_invalidates_old_value(self):
        initialise(self.trace)
        self.trace.step(ins("stp", "s0, s1, [sp]"))
        self.trace.step(ins("stp", "x19, x20, [sp]"))
        with self.assertRaises(Unsupported):
            self.trace.step(ins("ldp", "s0, s1, [sp]"))

    def test_master_keeps_whole_input_tuple(self):
        initialise(self.trace)
        self.trace.step(ins("fmov", "s0, s3"))
        self.trace.step(ins("mov", "x0, x21"))
        self.trace.step(ins("bl", "#0x200"))
        self.assertIn("'raw(dark)[3]', 'raw(dark)[1]'", self.trace.s["s0"])
        self.assertTrue(self.trace.s["s3"].endswith("[3]"))

    def test_subtraction_has_correct_lane_order(self):
        initialise(self.trace)
        for i in range(4):
            self.trace.step(ins("fmov", f"s{i+4}, s{i}"))
        # No call between the copies: s4..s7 remain valid.
        self.trace.step(ins("bl", "#0x300"))
        for i in range(4):
            self.assertEqual(self.trace.s[f"s{i}"],
                             f"(raw(dark)[{i}] - raw(dark)[{i}])")


if __name__ == "__main__":
    unittest.main()
