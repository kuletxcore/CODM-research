#!/usr/bin/env python3
"""Reproducible model vectors for out-of-panel imported Tint values (T-70 / issue #190).

This is a synthetic arithmetic check, not a game capture or an independent implementation of
A-1. The code path and constants are cited in Evidence.md (E-0046, E-0050/E-0051, E-0150,
E-0157/E-0257); the computation reuses the dependency-free reference in grade_reference.py.
Only the middle group's hue/tint fields are changed from the exported neutral code. The test
keeps the source pixel scene-linear so it exercises the renderer path directly, without the
screenshot-inversion assumptions.

Run: python3 scripts/t70_out_of_range_tint.py [--selftest]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grade_reference as grade  # noqa: E402

PIXEL = (0.4, 0.4, 0.4)  # synthetic scene-linear mid-grey; default Range selects Midtones
# Display vectors follow the shader's encode exponent float32(0.4545) (E-0494); with float32(1/2.2)
# they were (0.5621519089, 0.5991906524, 0.6105127931) and (0.8234657645, 0.8773608804,
# 0.8827433586). The pre-ACES lanes moved by under 2e-7 with the fmadd-order white balance (E-0495).
CASES = (
    # A >1 HSV saturation produces a negative red key lane at the 180-degree sector.
    ("tint_1500_hue_500", 500, 1500,
     (-0.5, 1.0, 1.0),
     (-0.1143251881, 0.2157001793, 0.2247153521),
     (0.5621842742, 0.5992212892, 0.6105428934)),
    # A negative Tint is accepted and extrapolates beyond white in the HSV conversion.
    ("tint_minus500_hue_0", 0, -500,
     (1.0, 1.5, 1.5),
     (0.5599135756, 0.7923022509, 0.8254163861),
     (0.8234817386, 0.8773723245, 0.8827543855)),
)


def fvec_close(got, expected, tol=2e-7):
    return len(got) == len(expected) and all(abs(a - b) <= tol for a, b in zip(got, expected))


def aces_uploaded_curve(rgb):
    """E-0056 form: scale stored coefficients before the shader's +0.14 denominator.

    The checked-in reference on this base mixes the stored pack with the uploaded denominator;
    T-71 / PR #189 corrects that independently. Keep this small implementation local so these
    vectors do not depend on (or silently inherit) that stale reference path.
    """
    params = grade.PARAMS
    scale = grade.f32(params["aces_scale"]["value"])
    pack = tuple(grade.f32(grade.f32(v) * scale) for v in params["aces_pack"]["value"])
    top = grade.f32(grade.f32(params["white_point"]["value"])
                    + grade.f32(params["white_point_epsilon"]["value"]))
    out = []
    for channel in rgb:
        x = grade.f32(channel)
        if x > top:
            x = top
        num = grade.f32(x * grade.f32(grade.f32(pack[0] * x) + pack[1]))
        den = grade.f32(grade.f32(x * grade.f32(grade.f32(pack[2] * x) + pack[3])) + scale)
        y = grade.f32(num / den) if den != 0.0 else 0.0
        out.append(max(y, grade.f32(1e-4)))
    return tuple(out)


def evaluate(hue: int, tint: int):
    values = grade.parse_code(grade.NEUTRAL_CODE)
    values[14:16] = [hue, tint]  # Middle hue/tint; other 20 fields remain neutral/default.
    key = grade.color_key(values[14:18], tinted_zone=True)
    uniforms = grade.uniforms_from_code(values)
    before_aces = grade.grade_linear(PIXEL, uniforms)
    after_aces = aces_uploaded_curve(before_aces)
    display = grade.encode(after_aces)
    return {
        "code": grade.encode_code(values),
        "hsv": grade.hsv_to_rgb(hue / 1000.0, tint / 1000.0, 1.0),
        "middle_key_rgb": key[0],
        "pre_aces": before_aces,
        "post_aces": after_aces,
        "display": display,
    }


def selftest() -> None:
    for name, hue, tint, hsv_expected, pre_expected, display_expected in CASES:
        result = evaluate(hue, tint)
        assert fvec_close(result["hsv"], hsv_expected), (name, result["hsv"])
        assert fvec_close(result["pre_aces"], pre_expected), (name, result["pre_aces"])
        assert fvec_close(result["display"], display_expected), (name, result["display"])
        assert grade.parse_code(result["code"])[14:16] == [hue, tint]
    # The >1 Tint case carries a negative red lane into the rational ACES curve; with the
    # corrected uploaded pack, that particular negative input maps to positive display output.
    # The negative Tint case extrapolates above 1 before the tone curve.
    over = evaluate(500, 1500)
    assert over["pre_aces"][0] < 0 and over["post_aces"][0] > 0.0
    signed = evaluate(0, -500)
    assert min(signed["middle_key_rgb"]) > 1.0
    assert all(math.isfinite(x) for case in CASES for x in evaluate(case[1], case[2])["display"])


def main() -> int:
    if "--selftest" in sys.argv:
        selftest()
        print("T-70 model vectors: PASS (2 out-of-panel Tint cases)")
        return 0
    selftest()
    for name, hue, tint, *_ in CASES:
        result = evaluate(hue, tint)
        print(json.dumps({"case": name, "linear_input": PIXEL, **result}, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
