#!/usr/bin/env python3
"""T-92..T-94 share-code edge-case battery (issue #224) with a webapp-mirror parity check.

E-0412/E-0413 (ported from closed PR #225, branch arena/7fd4686d-codm-research) quote model
vectors for edge-case share codes, but E-0414 item 6 records that "the 15 codes are not listed
in the entry, so they can't be re-run as a set". This script restores reproducibility:

  * CODES below reconstructs the battery from the codes the owner's "New code testing" clip
    actually imported (E-0416, typed strings) plus the cases E-0412/E-0413 name in text. The
    original session's exact 15-code list was never recorded, so this is a superset that covers
    every code and every vector those entries quote.
  * EXPECT holds the vectors quoted in E-0412/E-0413 (and the unported branch E-0408's hue
    vectors, which E-0414 item 7 folded into the H-2 record). Quoted values are asserted at
    their published rounding; exact float32 values are printed alongside.
  * The same battery runs through the webapp mirror `tools/webapp/grade.mjs` (the Filter Lab
    port target) via Node, and the two implementations are compared lane by lane at 1e-6.

Scope note: these are predictions of the code-derived reference model (and its JS mirror),
checked against the A-1 L3 rules the model encodes (E-0151, E-0157, E-0158, E-0212, E-0326,
E-0346). They are L2 tooling facts, not game observations. In-game outcomes for the same
codes are E-0416, E-0419, E-0420.

Usage:
    python3 scripts/t92_t94_edge_battery.py --selftest   # assertions + Python/JS parity
    python3 scripts/t92_t94_edge_battery.py              # print the full table
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402

NEUTRAL_GROUPS = ["0_0_0_1000"] * 4
DEFAULT_RANGE = (30, 300, 1000, 1500)


def code(master="0_0_0_1000", dark="0_0_0_1000", mid="0_0_0_1000", bright="0_0_0_1000",
         f0=0, f1=1, r=DEFAULT_RANGE, as_string=True):
    """Build one 22-field code. Group order in the code is (hue, tint, bri, sat) (E-0180)."""
    vals = [f0, f1] + list(r) + [int(x) for g in (master, dark, mid, bright) for x in g.split("_")]
    return G.encode_code(vals) if as_string else vals


# ------------------------------------------------------------------------------------------
# The reconstructed battery. `src` says where each case comes from.
# ------------------------------------------------------------------------------------------
CODES = {
    # -- the owner-clip codes (E-0416), elisions filled with neutral groups --
    "neutral": (G.NEUTRAL_CODE, "E-0416 t=25.75 (also grade_reference.NEUTRAL_CODE)"),
    "ref-red": (code(master="0_1000_0_1000"), "E-0416 t=238.25 pattern; E-0412's 'ref-red' baseline"),
    "hue1200_tint100": (code(master="1200_1000_0_1000"), "E-0416 t=45.0/117.75/185.0/211.75; E-0412 (1)"),
    "hue1166_tint100": (code(master="1166_1000_0_1000"), "E-0416 t=66.5; E-0412 (2)"),
    "field1_0": (code(master="0_1000_0_1000", f1=0), "E-0416 t=293.25 (`0_0_30_300_...`); E-0412 (3)"),
    "preset5": (code(master="0_1000_0_1000", f0=5), "E-0416 t=329.75/374.5; E-0412 (4)"),
    "simple_sat_neg500": (code(master="0_0_0_-500"), "E-0416 t=398.0; E-0412 (5)"),
    "highlights_red": (code(bright="0_1000_0_1000"), "E-0416 t=448.0/486.25 pattern; E-0412 (6)"),
    "range3000_3500": (code(r=(30, 300, 3000, 3500), bright="0_1000_0_1000"), "E-0416 t=510.5/535.5; E-0412 (6)"),
    "midtones_red": (code(mid="0_1000_0_1000"), "E-0416 t=547.5; E-0412 context"),
    "simple_sat2000": (code(master="0_0_0_2000"), "E-0416 t=608.5"),
    "simple2000_mid2000": (code(master="0_0_0_2000", mid="0_0_0_2000"), "E-0412 (7), 'test 10b' (not in the clip)"),
    "plus_zero": ("+0_1_30_300_1000_1500_" + "_".join(["0_1000_0_1000"] + ["0_0_0_1000"] * 3),
                  "E-0416 t=619.25; E-0412 (8)"),
    "space_field": ("0_1_ 30_300_1000_1500_" + "_".join(["0_1000_0_1000"] + ["0_0_0_1000"] * 3),
                    "E-0416 t=683.25 (space after the second `_`); E-0412 (8)"),
    "leading_zeros": ("0_1_0030_300_1000_1500_" + "_".join(["0_1000_0_1000"] + ["0_0_0_1000"] * 3),
                      "E-0416 t=691.25; E-0412 (8)"),
    # -- E-0413's own cases (the Simple vs band asymmetry and the Range edges) --
    "simple_bri3000": (code(master="0_0_3000_1000"), "E-0413"),
    "shadows_bri3000": (code(dark="0_0_3000_1000"), "E-0413"),
    "simple_bri_neg2000": (code(master="0_0_-2000_1000"), "E-0413"),
    "shadows_bri_neg2000": (code(dark="0_0_-2000_1000"), "E-0413"),
    "simple_sat3000": (code(master="0_0_0_3000"), "E-0413"),
    "shadows_sat3000": (code(dark="0_0_0_3000"), "E-0413"),
    "range_neg500": (code(r=(-500, 300, 1000, 1500)), "E-0413"),
    "range1000_300": (code(r=(1000, 300, 1000, 1500)), "E-0413"),
    # -- T-92's hue-window cases (branch E-0408, folded into H-2 by E-0414 (7)) --
    "hue1200_tint0": (code(master="1200_0_0_1000"), "branch E-0408 (not ported; E-0414 (7))"),
    "hue_neg166": (code(master="-166_1000_0_1000"), "branch E-0408"),
    "hue_neg167": (code(master="-167_1000_0_1000"), "branch E-0408"),
    "hue1000": (code(master="1000_1000_0_1000"), "branch E-0408"),
    "hue1001": (code(master="1001_1000_0_1000"), "branch E-0408"),
}

# Pixel probes used by the quoted vectors. E-0413's "-0.4146" row is a graded pixel
# (0.4 grey x -1 x WB), not key0: the entry's wording is loose (see the new entry).
PIXEL_A = (0.6, 0.3, 0.2)     # E-0412 (5)'s coloured pixel
PIXEL_B = (0.4, 0.4, 0.4)     # E-0413's grey 0.4 pixel
PIXEL_C = (0.02, 0.02, 0.02)  # E-0413's L=0.02 pixel

# Parser battery (E-0413's set, against the E-0151/E-0346 grammar the reference parsers use).
_PAD_TAIL = "_0_0_0_1000_0_0_0_1000_0_0_0_1000"  # three neutral groups = 12 fields
_HEAD = "0_1_30_300_1000_1500_"                  # six fields, trailing separator
PARSER_ACCEPT = {
    "tab_pad": _HEAD + "\t0\t_0_0_1000" + _PAD_TAIL,
    "nbsp_pad": _HEAD + "\u00a00\u00a0_0_0_1000" + _PAD_TAIL,
    "nel_pad": _HEAD + "\u00850\u0085_0_0_1000" + _PAD_TAIL,
}
PARSER_REJECT = {
    # field 6 = 2147483648 overflows Int32 (the game's style-1 TryParse fails it too).
    "int32_overflow": "0_1_30_300_1000_1500_2147483648_0_0_1000" + _PAD_TAIL,
    # a doubled separator inserts an empty part: 23 parts, like a trailing '_' (E-0413).
    "double_separator": G.NEUTRAL_CODE.replace("_", "__", 1),
    "trailing_separator": G.NEUTRAL_CODE + "_",
    "zwsp_pad": _HEAD + "\u200b0\u200b_0_0_1000" + _PAD_TAIL,
    "bom_pad": _HEAD + "\ufeff0\ufeff_0_0_1000" + _PAD_TAIL,
}


def approx(a, b, tol):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def py_results():
    """Evaluate the whole battery with scripts/grade_reference.py."""
    out = {"uniforms": {}, "pixels": {}, "parser": {}}
    for name, (c, _src) in CODES.items():
        vals = G.parse_code(c)
        u = G.uniforms_from_code(vals)
        out["uniforms"][name] = [list(v) for v in u]
        px = {}
        for pname, p in (("A", PIXEL_A), ("B", PIXEL_B), ("C", PIXEL_C)):
            lin = G.grade_linear(p, u)
            px[pname] = {"linear": list(lin), "aces": list(G.aces_curve(lin)),
                         "display": list(G.encode(G.aces_curve(lin)))}
        out["pixels"][name] = px
    for name, c in PARSER_ACCEPT.items():
        try:
            out["parser"][name] = {"accept": True, "values": G.parse_code(c)}
        except ValueError as e:
            out["parser"][name] = {"accept": False, "error": str(e)}
    for name, c in PARSER_REJECT.items():
        try:
            out["parser"][name] = {"accept": True, "values": G.parse_code(c)}
        except ValueError as e:
            out["parser"][name] = {"accept": False, "error": str(e)}
    return out


def js_results():
    """The same battery through the webapp mirror tools/webapp/grade.mjs."""
    here = os.path.dirname(os.path.abspath(__file__))
    driver = os.path.join(here, "..", "tools", "webapp", "t92_t94_edge_battery.mjs")
    payload = {"codes": {k: v[0] for k, v in CODES.items()},
               "pixels": {"A": list(PIXEL_A), "B": list(PIXEL_B), "C": list(PIXEL_C)},
               "accept": PARSER_ACCEPT, "reject": PARSER_REJECT}
    r = subprocess.run(["node", driver], input=json.dumps(payload), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"node driver failed: {r.stderr}")
    return json.loads(r.stdout)


def run_checks(res, tag):
    """Assert every vector E-0412/E-0413 quote (at their published rounding)."""
    u = res["uniforms"]
    px = res["pixels"]
    ok = True

    def check(label, cond, detail=""):
        nonlocal ok
        status = "ok  " if cond else "FAIL"
        if not cond:
            ok = False
        print(f"  {status} [{tag}] {label} {detail}")

    check("E-0412 (1): hue1200 tint100 -> key0 (0,0,0,1)",
          approx(u["hue1200_tint100"][0], (0, 0, 0, 1), 1e-9), str(u["hue1200_tint100"][0]))
    check("E-0412 (2): hue1166 tint100 -> key0 (1.0365,0.9739,0,1)",
          approx(u["hue1166_tint100"][0], (1.0365, 0.9739, 0, 1), 5e-4), str(u["hue1166_tint100"][0]))
    check("E-0412 (3): field1=0 -> same uniforms as ref-red",
          u["field1_0"] == u["ref-red"] or all(approx(a, b, 0) for a, b in zip(u["field1_0"], u["ref-red"])))
    check("E-0412 (4): preset=5 parses and grades (no ProfileIdx gate in the model)",
          approx(u["preset5"][0], u["ref-red"][0], 0))
    check("E-0412 (5): Simple sat -500 -> key0.w = -0.5",
          abs(u["simple_sat_neg500"][0][3] - (-0.5)) < 1e-9, str(u["simple_sat_neg500"][0][3]))
    check("E-0412 (5): grey-coloured pixel (0.6,0.3,0.2) -> linear (0.2434,0.3763,0.4429)",
          approx(px["simple_sat_neg500"]["A"]["linear"], (0.2434, 0.3763, 0.4429), 5e-4),
          str(px["simple_sat_neg500"]["A"]["linear"]))
    # E-0412 (6): default-Range Highlights is zero for L <= 1; Range 3000/3500 pushes it past 3.
    lerp_def = u["highlights_red"][3]
    w2 = lambda L, l: max(0.0, min(1.0, L * l[2] + l[3]))
    check("E-0412 (6): default Range w2 == 0 at L=1, > 0 at L=1.5",
          w2(1.0, lerp_def) == 0 and w2(1.5, lerp_def) > 0)
    lerp_35 = u["range3000_3500"][3]
    check("E-0412 (6): keyLerp (3.7037,-0.1111,2,-6) and w2 == 0 at L=3, > 0 at L=3.5",
          approx(lerp_35, (3.7037, -0.1111, 2, -6), 5e-4) and w2(3.0, lerp_35) == 0 and w2(3.5, lerp_35) > 0,
          str(lerp_35))
    # E-0412 (7): W = key0.w + key1.w at mid luma = 3 vs 2; grey is invariant to W.
    w_mid = lambda uu: uu[0][3] + uu[1][3]
    check("E-0412 (7): W(mid) = 3 for Simple2000+Mid2000 vs 2 for Simple2000 alone",
          abs(w_mid(u["simple2000_mid2000"]) - 3) < 1e-6 and abs(w_mid(u["simple_sat2000"]) - 2) < 1e-6,
          f"{w_mid(u['simple2000_mid2000'])} vs {w_mid(u['simple_sat2000'])}")
    grey_a = px["simple2000_mid2000"]["B"]
    grey_b = px["simple_sat2000"]["B"]
    # E-0412 (7)'s "identical on grey" is exact in real arithmetic (rgb == L on grey makes the
    # saturation lerp the identity for any W); in float32 the luma dot leaves a last-bit
    # residual that W amplifies, so compare at display-noise scale and print the residual.
    grey_d = max(abs(x - y) for k in ("linear", "aces", "display") for x, y in zip(grey_a[k], grey_b[k]))
    check("E-0412 (7): both codes grade grey 0.4 identically (float32 residual below 1e-5)",
          grey_d < 1e-5, f"max residual {grey_d:.3e}")
    for name in ("plus_zero", "space_field", "leading_zeros"):
        check(f"E-0412 (8): {name} -> same uniforms as ref-red",
              all(approx(a, b, 0) for a, b in zip(u[name], u["ref-red"])))
    check("E-0413: Simple bri 3000 -> key0 (4.146,3.9112,4.0746,1)",
          approx(u["simple_bri3000"][0], (4.146, 3.9112, 4.0746, 1), 5e-4), str(u["simple_bri3000"][0]))
    check("E-0413: Shadows bri 3000 caps at (2.073,...)",
          approx(u["shadows_bri3000"][0], (2.073, 1.9556, 2.0373, 1), 5e-4), str(u["shadows_bri3000"][0]))
    lin_b = px["simple_bri_neg2000"]["B"]["linear"]
    check("E-0413: Simple bri -2000 on grey 0.4 -> linear (-0.4146,-0.3911,-0.4075)",
          approx(lin_b, (-0.4146, -0.3911, -0.4075), 5e-4), str(lin_b))
    aces_b = px["simple_bri_neg2000"]["B"]["aces"]
    check("E-0413: ... bounces through ACES to (1.3383,1.3248,1.3348)",
          approx(aces_b, (1.3383, 1.3248, 1.3348), 5e-4), str(aces_b))
    disp_b = px["simple_bri_neg2000"]["B"]["display"]
    check("E-0413: ... display > 1.13 (clipped white in 8-bit)",
          all(d > 1.13 for d in disp_b), str(disp_b))
    check("E-0413: Shadows bri -2000 -> key0.rgb = 0 (bri clamps to -1)",
          approx(u["shadows_bri_neg2000"][0], (0, 0, 0, 1), 1e-9))
    check("E-0413: Shadows bri -2000 on L=0.02 -> linear 0 (ACES floor 1e-4)",
          approx(px["shadows_bri_neg2000"]["C"]["linear"], (0, 0, 0), 1e-9))
    check("E-0413: Simple sat 3000 -> W 3 (uncapped) vs Shadows sat 3000 -> W(dark) 2 (capped at 2)",
          abs(u["simple_sat3000"][0][3] - 3) < 1e-6 and abs(u["shadows_sat3000"][0][3] - 2) < 1e-6,
          f"W(dark) simple={u['simple_sat3000'][0][3]} shadows={u['shadows_sat3000'][0][3]}")
    check("E-0413: Range -500 clamps to 0 (keyLerp (3.3333,0,2,-2): d = 0)",
          approx(u["range_neg500"][3], (3.3333, 0, 2, -2), 5e-4),
          str(u["range_neg500"][3]))
    check("E-0413: Range 1000_300 repairs to keyLerp (100.0001,-100.0001,2.0833,-2.125)",
          approx(u["range1000_300"][3], (100.0001, -100.0001, 2.0833, -2.125), 5e-4),
          str(u["range1000_300"][3]))
    # T-92 (branch E-0408; E-0414 (7)): the hue window and the S=0 arm.
    check("T-92: hue1200 tint0 -> neutral white key0 (S=0 short-circuit)",
          approx(u["hue1200_tint0"][0], u["neutral"][0], 1e-9))
    check("T-92: hue -166 tint100 -> (1.0365,0,1.0146,1) magenta-red",
          approx(u["hue_neg166"][0], (1.0365, 0, 1.0146, 1), 5e-4), str(u["hue_neg166"][0]))
    check("T-92: hue -167 tint100 -> black",
          approx(u["hue_neg167"][0], (0, 0, 0, 1), 1e-9))
    check("T-92: hue 1000 -> pure red key0 (1.0365,0,0,1)",
          approx(u["hue1000"][0], (1.0365, 0, 0, 1), 5e-4))
    check("T-92: hue 1001 -> (1.0365,0.0059,0,1)",
          approx(u["hue1001"][0], (1.0365, 0.0059, 0, 1), 5e-4))
    # Parser set.
    for name in PARSER_ACCEPT:
        got = res["parser"][name]
        check(f"E-0413 parser: accepts {name}", got.get("accept") is True, str(got)[:60])
    for name in PARSER_REJECT:
        got = res["parser"][name]
        check(f"E-0413 parser: rejects {name}", got.get("accept") is False, str(got)[:60])
    return ok


def run_parity(py, js):
    """Compare the two implementations lane by lane at 1e-6 (same contract as grade.test.mjs)."""
    ok = True
    worst = 0.0

    def walk(a, b, path):
        nonlocal ok, worst
        if isinstance(a, dict):
            if set(a) != set(b):
                ok = False
                print(f"  FAIL [parity] key set differs at {path}")
                return
            for k in a:
                walk(a[k], b[k], f"{path}.{k}")
        elif isinstance(a, list):
            if len(a) != len(b):
                ok = False
                print(f"  FAIL [parity] length differs at {path}")
                return
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{path}[{i}]")
        elif isinstance(a, bool) or isinstance(b, bool):
            if a != b:
                ok = False
                print(f"  FAIL [parity] {path}: {a!r} != {b!r}")
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
            d = abs(a - b)
            worst = max(worst, d)
            if d > 1e-6:
                ok = False
                print(f"  FAIL [parity] {path}: {a} != {b} (|d|={d})")
        else:
            if a != b:
                ok = False
                print(f"  FAIL [parity] {path}: {a!r} != {b!r}")

    walk(py["uniforms"], js["uniforms"], "uniforms")
    walk(py["pixels"], js["pixels"], "pixels")
    for name, exp in py["parser"].items():
        got = js["parser"].get(name, {})
        if exp.get("accept") != got.get("accept"):
            ok = False
            print(f"  FAIL [parity] parser.{name}: accept {exp.get('accept')} != {got.get('accept')}")
        elif exp.get("accept") and exp.get("values") != got.get("values"):
            ok = False
            print(f"  FAIL [parity] parser.{name}: parsed values differ")
    print(f"  {'ok  ' if ok else 'FAIL'} [parity] Python vs webapp mirror, worst |d| = {worst:.3e} "
          f"(tol 1e-6) over {len(py['uniforms'])} codes")
    return ok


def main(argv):
    py = py_results()
    if "--json" in argv:
        print(json.dumps(py, indent=1))
        return 0
    print("T-92..T-94 edge battery — scripts/grade_reference.py (Python reference)")
    ok = run_checks(py, "py")
    js = None
    try:
        js = js_results()
    except FileNotFoundError:
        print("  SKIP [parity] node not available")
    except RuntimeError as e:
        ok = False
        print(f"  FAIL [parity] {e}")
    if js is not None:
        if "--js-only-table" in argv:
            print(json.dumps(js, indent=1))
        ok = run_parity(py, js) and ok
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
