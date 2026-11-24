#!/usr/bin/env python3
"""Synthetic contract audit for the *closed, unmerged* PR #91 lane tracer.

Usage: python3 scripts/audit_bcgs_lane_tracer.py workspace/bcgs_prior.py
Exit 1 means a contract failed, not that the game's uniform mapping is false.
No APKs, game instructions, or third-party modules are read. The supplied Python
file must be trusted contributor code. Only its trace_lanes function is compiled;
its imports, module statements and main are not executed.
"""
import argparse
import ast
import json
from pathlib import Path
from types import SimpleNamespace


def load_tracer(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"), filename=str(path))
    matches = [n for n in tree.body if isinstance(n, ast.FunctionDef)
               and n.name == "trace_lanes"]
    if len(matches) != 1:
        raise ValueError("expected exactly one top-level trace_lanes function")
    # Synthetic, deliberately distinct addresses: no native code is involved.
    namespace = dict(CALC_UNIFORMS=0, GET_RUNTIME=0x100, APPLY_MASTER=0x200,
                     BANDS={0x28: "dark", 0x30: "middle", 0x38: "bright"})
    module = ast.Module(body=matches, type_ignores=[])
    exec(compile(module, str(path), "exec"), namespace)
    return namespace["trace_lanes"]


class Instructions:
    def __init__(self, rows):
        self.rows = [SimpleNamespace(address=i * 4, mnemonic=m, op_str=o)
                     for i, (m, o) in enumerate(rows)]

    def dis(self, va, n):
        return self.rows


def audit(trace):
    prefix = [("ldr", "x0, [x21, #0x28]"), ("bl", "#0x100")]
    stores = [("stp", "s0, s1, [x23]"),
              ("stp", "s2, s3, [x23, #8]")]

    def run(rows):
        try:
            return {"result": trace(Instructions(rows))}
        except Exception as exc:
            # Rejection is acceptable for a deliberately unsupported operation.
            return {"rejected": type(exc).__name__}

    baseline = run(prefix + stores)
    unknown = run(prefix + [("bl", "#0xdead")] + stores)
    branch = run(prefix + [("b", "#0xdead")] + stores)
    # Change *only* the low pair. A complete four-lane result must change.
    low_pair = run(prefix + [("stp", "s3, s2, [x23]")]
                   + stores[1:])
    checks = {
        "unknown_call_rejected_or_tainted": unknown != baseline,
        "unsupported_branch_rejected_or_tainted": branch != baseline,
        "low_output_pair_retained": low_pair != baseline,
        "baseline_supported": "result" in baseline,
    }
    return {"checks": checks, "baseline": baseline, "unknown_call": unknown,
            "unsupported_branch": branch, "changed_low_pair": low_pair}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="trusted contributor tracer source")
    args = parser.parse_args()
    report = audit(load_tracer(args.source))
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if all(report["checks"].values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
