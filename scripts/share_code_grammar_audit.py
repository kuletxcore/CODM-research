#!/usr/bin/env python3
"""T-72 (issue #185): does either reference share-code parser accept/reject strings the
documented game grammar disagrees with?

No game bytes are read here. The ground truth is E-0151's disassembly of the share-code field
parser in A-1.2 `libunity.so` (`0xa93cf68`/`0xa93c344`/`0xa93ee10`):

  - digits and sign are raw byte-range compares against ASCII '0'-'9' (0x30-0x39), '+' (0x2b)
    and '-' (0x2d) -- this part is L3, read byte for byte in E-0151.
  - the leading/trailing skip instead calls a function the disassembly names `IsWhiteSpace`.
    T-75 (issue #200, E-0347/E-0348) independently confirmed via the metadata method table
    (declaring type `System.Char`, not disassembly naming alone) and re-disassembled that
    callee's full body: it is structurally the documented `System.Char.IsWhiteSpace` set (ASCII
    whitespace plus NEL U+0085, NBSP U+00A0, Ogham space mark U+1680, the U+2000-U+200A run,
    line/paragraph separators U+2028/U+2029, U+202F, U+205F and the ideographic space U+3000) --
    a Unicode-category (Zs/Zl/Zp) test plus two literal exceptions (U+0085, U+205F), now L3 for
    control-flow shape. The exact byte contents of the runtime category table for the extended
    BMP code points were not read (lazily-initialized at runtime; see E-0348), so that part
    remains L2.

It then runs the same field strings through:
  - `GAME_GRAMMAR` (the oracle above),
  - `scripts/grade_reference.py`'s `parse_code` (Python reference),
  - `tools/webapp/grade.mjs`'s `parseCode` (JavaScript reference, via Node, if available),
  - plain Python `int(str)` (shown only as a baseline, since that is what the Python reference
    used before E-0346),
and reports any case where a reference disagrees with the oracle.

Usage:
    python3 scripts/share_code_grammar_audit.py --selftest   # oracle self-checks
    python3 scripts/share_code_grammar_audit.py              # full matrix + divergence report
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import grade_reference as G  # noqa: E402

NEUTRAL = "0_1_30_300_1000_1500_" + "_".join(["0_0_0_1000"] * 4)
GRADE_MJS = os.path.join(ROOT, "tools", "webapp", "grade.mjs")

# --------------------------------------------------------------------------------------------
# Ground truth (E-0151 digit/sign bytes at L3; IsWhiteSpace's control-flow shape is L3 per
# E-0348, its runtime category-table contents remain L2 -- see module docstring)
# --------------------------------------------------------------------------------------------
DOTNET_WHITESPACE = (
    "\t\n\x0b\x0c\r "
    "\x85\xa0\u1680\u180e"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000"
)
GAME_GRAMMAR = re.compile(
    "^[" + DOTNET_WHITESPACE + "]*([+-]?[0-9]+)[" + DOTNET_WHITESPACE + "]*$"
)


def oracle(field: str) -> tuple[bool, int | None]:
    m = GAME_GRAMMAR.match(field)
    if not m:
        return False, None
    v = int(m.group(1), 10)
    if not -2**31 <= v < 2**31:
        return False, None
    return True, v


# --------------------------------------------------------------------------------------------
# Test matrix: (label, field_string, expected_accept, expected_value_or_None)
# --------------------------------------------------------------------------------------------
CASES: list[tuple[str, str, bool, int | None]] = [
    ("plain", "123", True, 123),
    ("ascii leading/trailing space", " 123 ", True, 123),
    ("ascii tab", "\t123\t", True, 123),
    ("leading plus", "+123", True, 123),
    ("leading minus", "-123", True, -123),
    ("mixed ascii ws + sign", "  +123  ", True, 123),
    ("leading zeros", "007", True, 7),
    ("nbsp padding (dotnet ws, not ASCII/JS trim)", "\u00a0123\u00a0", True, 123),
    ("NEL padding (dotnet ws, not JS trim)", "\u0085123\u0085", True, 123),
    ("line separator padding (dotnet ws)", "\u2028123\u2028", True, 123),
    ("paragraph separator padding (dotnet ws)", "\u2029123\u2029", True, 123),
    ("ogham space mark padding (dotnet ws)", "\u1680123\u1680", True, 123),
    ("ideographic space padding (dotnet ws)", "\u3000123\u3000", True, 123),
    ("en quad padding (dotnet ws)", "\u2000123\u2000", True, 123),
    ("zero-width space is not whitespace", "\u200b123", False, None),
    ("ZWNBSP/BOM is not dotnet whitespace (JS trim() disagrees)", "\ufeff123\ufeff", False, None),
    ("word joiner is not whitespace", "\u2060123", False, None),
    ("arabic-indic digits are not ASCII digits", "\u0660\u0661\u0662", False, None),
    ("fullwidth digits are not ASCII digits", "\uff11\uff12\uff13", False, None),
    ("devanagari digits are not ASCII digits", "\u0966\u0967\u0968", False, None),
    ("unicode minus sign is not ASCII '-'", "\u2212123", False, None),
    ("fullwidth plus is not ASCII '+'", "\uff0b123", False, None),
    ("hyphen (U+2010) is not ASCII '-'", "\u2010123", False, None),
    ("int32 max", "2147483647", True, 2147483647),
    ("int32 max + 1 overflows", "2147483648", False, None),
    ("int32 min", "-2147483648", True, -2147483648),
    ("int32 min - 1 overflows", "-2147483649", False, None),
    ("empty field", "", False, None),
    ("lone plus", "+", False, None),
    ("lone minus", "-", False, None),
    ("double sign", "--5", False, None),
    ("mixed sign", "+-5", False, None),
    ("decimal point", "1.5", False, None),
    ("exponent form", "1e3", False, None),
    ("NaN literal (as text)", "NaN", False, None),
    ("hex prefix", "0x10", False, None),
    ("thousands separator", "1,000", False, None),
    ("embedded internal space", "1 2", False, None),
    ("trailing non-digit after number", "123a", False, None),
    ("leading non-digit before number", "a123", False, None),
]


def run_python(field: str) -> tuple[bool, int | None]:
    code = NEUTRAL.split("_")
    code[6] = field
    try:
        v = G.parse_code("_".join(code))[6]
        return True, v
    except ValueError:
        return False, None


def run_python_bare_int(field: str) -> tuple[bool, int | None]:
    """What `parse_code` did before E-0346 (`int(field.strip(), 10)`), shown for contrast only."""
    try:
        v = int(field.strip(), 10)
        return (-2**31 <= v < 2**31), (v if -2**31 <= v < 2**31 else None)
    except ValueError:
        return False, None


def run_js_batch(fields: list[str]) -> list[tuple[bool, int | None]]:
    if not os.path.isfile(GRADE_MJS):
        return [(None, None)] * len(fields)  # type: ignore[list-item]
    script = f"""
import {{ parseCode }} from {json.dumps(GRADE_MJS)};
const NEUTRAL = {json.dumps(NEUTRAL)};
const fields = {json.dumps(fields)};
const out = [];
for (const field of fields) {{
  const parts = NEUTRAL.split('_');
  parts[6] = field;
  try {{
    const v = parseCode(parts.join('_'));
    out.push([true, v[6]]);
  }} catch (e) {{
    out.push([false, null]);
  }}
}}
process.stdout.write(JSON.stringify(out));
"""
    try:
        res = subprocess.run(
            ["node", "--input-type=module", "-e", script],
            capture_output=True, text=True, timeout=30, check=True,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        print(f"warning: could not run Node for the JS reference ({exc}); skipping it", file=sys.stderr)
        return [(None, None)] * len(fields)  # type: ignore[list-item]
    return [tuple(x) for x in json.loads(res.stdout)]  # type: ignore[misc]


def selftest() -> int:
    checks = {
        "ascii digits/sign only, dotnet whitespace": oracle(" 123 ") == (True, 123),
        "NEL accepted": oracle("\u0085123") == (True, 123),
        "arabic-indic digit rejected": oracle("\u0660\u0661\u0662")[0] is False,
        "unicode minus rejected": oracle("\u2212123")[0] is False,
        "zwsp not whitespace": oracle("\u200b123")[0] is False,
        "feff not whitespace": oracle("\ufeff123")[0] is False,
        "int32 max accepted": oracle("2147483647") == (True, 2147483647),
        "int32 max+1 rejected": oracle("2147483648")[0] is False,
        "empty rejected": oracle("")[0] is False,
        "lone sign rejected": oracle("+")[0] is False,
        "every CASES row matches its own oracle() call": all(
            oracle(field) == (expect_ok, expect_v) for _, field, expect_ok, expect_v in CASES
        ),
    }
    failed = [k for k, v in checks.items() if not v]
    for k, v in checks.items():
        print(f"{'ok  ' if v else 'FAIL'} {k}")
    if failed:
        return 1
    print(f"oracle self-test passed ({len(checks)} checks, {len(CASES)} matrix rows)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    fields = [c[1] for c in CASES]
    js_results = run_js_batch(fields)
    divergences = 0
    print(f"{'case':55} {'oracle':>8} {'py-ref':>8} {'js-ref':>8} {'py-int()':>9}")
    for (label, field, expect_ok, expect_v), (js_ok, js_v) in zip(CASES, js_results):
        py_ok, py_v = run_python(field)
        bare_ok, bare_v = run_python_bare_int(field)
        row_mismatch = (py_ok != expect_ok or py_v != expect_v
                         or (js_ok is not None and (js_ok != expect_ok or js_v != expect_v)))
        mark = "DIVERGE" if row_mismatch else "match  "
        if row_mismatch:
            divergences += 1
        js_cell = "n/a" if js_ok is None else ("ok" if js_ok == expect_ok and js_v == expect_v else f"{js_ok}/{js_v}")
        print(f"{mark} {label:47} {str((expect_ok, expect_v)):>8} "
              f"{('ok' if py_ok == expect_ok and py_v == expect_v else f'{py_ok}/{py_v}'):>8} "
              f"{js_cell:>8} {('ok' if bare_ok == expect_ok and bare_v == expect_v else f'{bare_ok}/{bare_v}'):>9}")
    print()
    print(f"{divergences} divergence(s) from the oracle out of {len(CASES)} cases "
          f"(py-int() column is the pre-E-0346 Python behaviour, shown for contrast only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
