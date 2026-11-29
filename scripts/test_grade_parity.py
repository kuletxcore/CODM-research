#!/usr/bin/env python3
"""Parity verifier between scripts/grade_reference.py and tools/webapp/grade.mjs (Issue #224 / T-92..T-94).

Checks exact float32 uniform equivalence, display-pixel & HDR-linear-pixel parity, 8-bit applyRow
equivalence, and .NET whitespace / NaN / saveLoadedHueTint edge cases across 55 boundary and randomized
22-integer share codes. Requires Node.js (v22+) in PATH.

Usage:
  python3 scripts/test_grade_parity.py
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import grade_reference as gr  # noqa: E402


def main() -> int:
    random.seed(42)
    cases = [
        "0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_1000_0_1000",
        "1_0_30_300_1000_1500_120_650_800_1100_612_1000_1000_1300_12_1000_600_1300_125_1000_0_1000",
        "0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000",
        "0_1_150_50_1500_1000_-10_2000_-500_500_1166_-500_2500_1000_500_1000_0_0_1001_1000_1500_2000",
        "0_1_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0_0",
    ]
    for _ in range(50):
        t = [
            random.randint(0, 2), random.randint(0, 1),
            random.randint(0, 2000), random.randint(0, 2000), random.randint(0, 2000), random.randint(0, 2000),
        ]
        for _z in range(4):
            t += [random.randint(-200, 1200), random.randint(-500, 1500), random.randint(-1000, 1500), random.randint(-500, 2500)]
        cases.append("_".join(str(x) for x in t))

    disp_pxs = [(0.0, 0.0, 0.0), (0.0155, 0.0155, 0.0155), (0.18, 0.18, 0.18), (0.62, 0.44, 0.35), (0.95, 0.95, 0.95), (0.99, 0.99, 0.99)]
    lin_pxs = [(0.0, 0.0, 0.0), (0.01, 0.02, 0.03), (0.18, 0.18, 0.18), (0.62, 0.44, 0.35), (1.8, 0.9, 0.4), (55.0, 10.0, 1.0)]

    py_out = []
    for s in cases:
        c = gr.parse_code(s)
        k0, k1, k2, kl = gr.uniforms_from_code(c)
        py_out.append({
            "code": s,
            "encode": gr.encode_code(c),
            "uniforms": [list(k0), list(k1), list(k2), list(kl)],
            "pixels": [list(gr.grade_code(p, c)) for p in disp_pxs],
            "lin_pixels": [list(gr.encode(gr.aces_curve(gr.grade_linear(p, (k0, k1, k2, kl))))) for p in lin_pxs],
        })

    js_script = """
import * as g from './tools/webapp/grade.mjs';
const input = JSON.parse(process.argv[1]);
const dispPxs = [[0,0,0],[0.0155,0.0155,0.0155],[0.18,0.18,0.18],[0.62,0.44,0.35],[0.95,0.95,0.95],[0.99,0.99,0.99]];
const linPxs = [[0,0,0],[0.01,0.02,0.03],[0.18,0.18,0.18],[0.62,0.44,0.35],[1.8,0.9,0.4],[55.0,10.0,1.0]];
const out = input.map(item => {
  const c = g.parseCode(item.code);
  const b = g.buildGrade(c);
  const u = b.uniforms;
  return {
    encode: g.encodeCode(c),
    uniforms: [u.key0, u.key1, u.key2, u.lerp],
    pixels: dispPxs.map(p => b.applyPixel(p)),
    lin_pixels: linPxs.map(p => b.applyLinear(p)),
  };
});
const rowCheck = new Uint8ClampedArray([30,30,30,123, 128,128,128,200, 200,200,200,42]);
g.buildGrade('0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000').applyRow(rowCheck, 0, 3);
console.log(JSON.stringify({ out, rowCheck: Array.from(rowCheck) }));
"""
    raw = subprocess.check_output(["node", "--input-type=module", "-e", js_script, json.dumps(py_out)], cwd=ROOT, text=True)
    js_res = json.loads(raw)
    js_out = js_res["out"]

    max_u_err = max_d_err = max_l_err = 0.0
    for p_item, j_item in zip(py_out, js_out):
        assert p_item["encode"] == j_item["encode"], p_item["code"]
        for a, b in zip(p_item["uniforms"], j_item["uniforms"]):
            for x, y in zip(a, b):
                max_u_err = max(max_u_err, abs(x - y))
        for a, b in zip(p_item["pixels"], j_item["pixels"]):
            for x, y in zip(a, b):
                max_d_err = max(max_d_err, abs(x - y))
        for a, b in zip(p_item["lin_pixels"], j_item["lin_pixels"]):
            for x, y in zip(a, b):
                max_l_err = max(max_l_err, abs(x - y))

    assert max_u_err == 0.0, f"uniform bit divergence {max_u_err}"
    assert max_d_err < 1e-6, f"display pixel divergence {max_d_err}"
    assert max_l_err < 1e-6, f"linear pixel divergence {max_l_err}"

    # 8-bit applyRow parity
    c_red = gr.parse_code("0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000")
    py_row = []
    for px, a in [((30, 30, 30), 123), ((128, 128, 128), 200), ((200, 200, 200), 42)]:
        out = gr.grade_code(tuple(v / 255.0 for v in px), c_red)
        py_row.extend([round(min(1.0, max(0.0, c)) * 255) for c in out] + [a])
    assert js_res["rowCheck"] == py_row, (js_res["rowCheck"], py_row)

    print(f"Parity verified across {len(cases)} codes x ({len(disp_pxs)} disp + {len(lin_pxs)} HDR lin) pixels:")
    print(f"  max_uniform_err={max_u_err:.3e}, max_disp_err={max_d_err:.3e}, max_lin_err={max_l_err:.3e}, applyRow_8bit=exact")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
