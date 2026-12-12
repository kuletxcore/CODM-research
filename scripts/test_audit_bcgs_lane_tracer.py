#!/usr/bin/env python3
"""Synthetic tests of the audit harness itself (not of CODM)."""
import tempfile
import unittest
from pathlib import Path

from audit_bcgs_lane_tracer import audit, load_tracer


class AuditTests(unittest.TestCase):
    def test_constant_tracer_fails_all_sensitivity_checks(self):
        checks = audit(lambda b: {"out1": "unchanged"})["checks"]
        self.assertTrue(checks.pop("baseline_supported"))
        self.assertFalse(any(checks.values()))

    def test_rejecting_everything_is_not_success(self):
        def reject(b):
            raise ValueError("unsupported")
        self.assertFalse(audit(reject)["checks"]["baseline_supported"])

    def test_full_lane_tracer_passes_synthetic_contract(self):
        def trace(b):
            result = {}
            for ins in b.dis(0, 0):
                if ins.mnemonic == "b" or ins.op_str == "#0xdead":
                    raise ValueError("unsupported")
                if ins.mnemonic == "stp":
                    result[ins.op_str.split("[", 1)[1]] = ins.op_str.split("[", 1)[0]
            return result
        self.assertTrue(all(audit(trace)["checks"].values()))

    def test_loader_does_not_execute_module_statements(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trusted.py"
            path.write_text('raise RuntimeError("module executed")\n'
                            'def trace_lanes(b, va=CALC_UNIFORMS):\n'
                            '    return {"value": va}\n', encoding="utf-8")
            self.assertEqual(load_tracer(path)(None), {"value": 0})

    def test_loader_requires_unique_function(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trusted.py"
            path.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_tracer(path)


if __name__ == "__main__":
    unittest.main()
