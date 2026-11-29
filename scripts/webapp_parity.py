#!/usr/bin/env python3
"""Accuracy audit: the companion web app's painters against the code-derived reference (T-97).

The Filter Lab web app (kuletxcore/CODM-share-code-generator) paints screenshots, so its
accuracy is a per-pixel question that can be asked without more footage: take a grid of pixels,
grade each one with (a) the reference model built from the binary evidence in
scripts/grade_reference.py and (b) the app's own pinned `applyGrade`, and report how far apart
they are. Two pinned revisions are scored, because they are different painters:

  main      the branch the public site deploys (GitHub Pages deployment 8137596610, 2026-11-29)
  research  branch `research`, CI green, not deployed

Both are snapshot copies in workspace/webapp-pinned/<rev>/codm.ts and run through
workspace/audit/harness.mjs with `node --experimental-strip-types`; this script does not fetch
anything. workspace/ is git-ignored, so a checkout without the snapshots exits with a message.

Reported per case, with no fitting or tuning:
  * exact   -- share of pixels whose R, G and B all equal the reference's
  * within1 -- share within one 8-bit code on every channel
  * maeNorm -- mean absolute channel error normalised by 255 (0 = identical)
  * signed  -- mean (app - reference), per channel, to show the direction of any bias

The reference is the same pixel model E-0451-E-0453 used against owner footage; it is not a
tuned curve and not an L4 claim. Inputs here are synthetic, so this measures painter-vs-painter
agreement everywhere the model is defined, not agreement with a particular device frame.

Usage:
  python3 scripts/webapp_parity.py                 # table for both revisions
  python3 scripts/webapp_parity.py --json          # one JSON object per case
  python3 scripts/webapp_parity.py --revision main
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import grade_reference as gr  # noqa: E402

F = np.float32
PINNED = {rev: os.path.join(ROOT, "workspace", "webapp-pinned", rev, "codm.ts")
          for rev in ("main", "research")}
HARNESS = os.path.join(ROOT, "tools", "webapp", "paint-rgb.mjs")
NEUTRAL = "0_1_30_300_1000_1500_" + "_".join(["0_0_0_1000"] * 4)


# -- reference model, vectorised (identical maths to grade_reference.grade_code) ---------------

def inverse_table():
    out = np.zeros(256, dtype=F)
    top = None
    for v in range(256):
        lin = gr.decode((v / 255.0,))[0]
        try:
            out[v] = gr.inverse_aces(lin)
            top = out[v]
        except ValueError:
            out[v] = top
    return out


INV = inverse_table()


def aces_np(x):
    P = gr.PARAMS
    scale = F(P["aces_scale"]["value"])
    pack = [F(F(v) * scale) for v in P["aces_pack"]["value"]]
    top = F(F(P["white_point"]["value"]) + F(P["white_point_epsilon"]["value"]))
    x = np.minimum(x.astype(F), top)
    num = x * (pack[0] * x + pack[1])
    den = x * (pack[2] * x + pack[3]) + scale
    return np.maximum((num / den).astype(F), F(1e-4))


def encode_np(lin):
    return np.power(np.maximum(lin, 0).astype(F), F(gr.PARAMS["inv_gamma"]["value"]))


def luma_np(rgb):
    k = gr.PARAMS["luma709"]["value"]
    return (F(k[0]) * rgb[..., 0] + F(k[1]) * rgb[..., 1] + F(k[2]) * rgb[..., 2]).astype(F)


def grade_np(lin, uniforms, exposure=1.0):
    key0, key1, key2, lerp = (np.asarray(u, dtype=F) for u in uniforms)
    L = luma_np(lin)[..., None]
    w1 = np.clip(L * lerp[0] + lerp[1], 0, 1)
    w2 = np.clip(L * lerp[2] + lerp[3], 0, 1)
    k = key0 + key1 * w1 + key2 * w2
    out = k[..., 3:4] * lin - (L * k[..., 3:4] - L)
    out = k[..., :3] * out
    return (max(exposure, 0.0) * out).astype(F)


def predict_reference(off8, code, baseline="neutral"):
    """Reference grade of a screenshot the game rendered with `NEUTRAL` (default code).

    The neutral code's only effect is the shipped white-balance multiply (E-0453: the neutral
    keys are exactly rgb/Rec.601 of the 6500 K fit), so the frame is ACES(wb * scene) encoded.
    baseline="neutral" (grounded) divides that gain back out of the *input* before grading, the
    same place the game's own inverse would have to; baseline="none" grades the frame as if it
    were ungraded scene light, which applies the gain twice -- the error T-97 question (1) is
    about. Both are the same maths as scripts/calibrate_footage.py's `predict`, vectorised.
    """
    lin = INV[off8]
    if baseline == "none":
        u = gr.uniforms_from_code(gr.parse_code(code))
        return np.clip(np.floor(encode_np(aces_np(grade_np(lin, u))) * 255 + 0.5), 0, 255).astype(np.uint8)
    u = gr.uniforms_from_code(gr.parse_code(code))
    n0, _, _, _ = gr.uniforms_from_code(gr.parse_code(NEUTRAL))
    lin = lin / np.asarray(n0[:3], dtype=F)
    return np.clip(np.floor(encode_np(aces_np(grade_np(lin, u))) * 255 + 0.5), 0, 255).astype(np.uint8)


def predict_app(off8, code, revision="main"):
    path = PINNED[revision]
    if not os.path.exists(path):
        raise SystemExit(f"missing snapshot {path}; workspace/ is git-ignored (see module docstring)")
    scratch = os.path.join(ROOT, "workspace")
    with tempfile.TemporaryDirectory(dir=scratch) as d:
        src, dst = os.path.join(d, "in.rgb"), os.path.join(d, "out.rgb")
        np.ascontiguousarray(off8, dtype=np.uint8).tofile(src)
        r = subprocess.run(["node", "--no-warnings", "--experimental-strip-types", HARNESS,
                            path, code, src, dst], capture_output=True)
        if r.returncode == 65:
            return None  # the pinned build's decode() rejects the code
        if r.returncode != 0:
            raise RuntimeError(r.stderr.decode()[-400:])
        return np.fromfile(dst, dtype=np.uint8).reshape(off8.shape)


# -- cases ------------------------------------------------------------------------------------

def code(**kw):
    f = [0, 1, 30, 300, 1000, 1500, 0, 0, 0, 1000, 0, 0, 0, 1000, 0, 0, 0, 1000, 0, 0, 0, 1000]
    for name, v in kw.items():
        fld, zone = name.split("_")
        i = ["hue", "tint", "bri", "sat"].index(fld)
        f[{"simple": 6, "shadows": 10, "midtones": 14, "highlights": 18}[zone] + i] = v
    return "_".join(map(str, f))


CASES = {
    "neutral (identity)": NEUTRAL,
    "Simple tint 100": code(tint_simple=1000),
    "Simple sat 0": code(sat_simple=0),
    "Simple sat 2000": code(sat_simple=2000),
    "Simple sat -500": code(sat_simple=-500),
    "Simple bri -1000": code(bri_simple=-1000),
    "Simple bri 1000": code(bri_simple=1000),
    "Simple hue 500": code(hue_simple=500),
    "Shadows tint 100": code(tint_shadows=1000),
    "Midtones tint 100": code(tint_midtones=1000),
    "Highlights tint 100": code(tint_highlights=1000),
    "Shadows bri 1000": code(bri_shadows=1000),
    "Midtones sat 0": code(sat_midtones=0),
    "Highlights bri -1000": code(bri_highlights=-1000),
    "Range 3000/3500": "0_1_30_300_3000_3500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000",
    "Range 0/100": "0_1_0_100_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000",
}


def grid():
    """A 64x32 patch: every luma step, a red/green cross, plus skin and sky swatches."""
    xs = np.linspace(0, 255, 32).astype(np.uint8)
    g = np.zeros((32, 32, 3), np.uint8)
    g[..., 0] = xs[:, None]
    g[..., 1] = xs[None, :]
    g[..., 2] = ((xs[:, None].astype(int) + xs[None, :]) // 2).astype(np.uint8)
    g[16:, 16:] = 255  # a saturated corner for the range tests
    swatch = np.array([[[158, 112, 89]] * 16 + [[89, 140, 217]] * 16] * 4, np.uint8)
    return np.concatenate([g, swatch], 0)


def metrics(pred, ref):
    e = pred.astype(np.int32) - ref.astype(np.int32)
    return {
        "exact": round(float((np.abs(e).max(axis=2) == 0).mean()), 4),
        "within1": round(float((np.abs(e).max(axis=2) <= 1).mean()), 4),
        "maeNorm": round(float(np.abs(e).mean()) / 255.0, 5),
        "signed": [round(float(v), 2) for v in e.reshape(-1, 3).mean(0)],
        "p95": float(np.percentile(np.abs(e), 95)),
    }


def run(revision, as_json):
    off8 = grid()
    out = []
    for name, c in CASES.items():
        ref = predict_reference(off8, c, "neutral")     # grounded: neutral gain divided out
        ref_no_undo = predict_reference(off8, c, "none")  # what not undoing it costs
        app = predict_app(off8, c, revision)
        if app is None:
            row = {"case": name, "revision": revision, "status": "app rejected the code"}
        else:
            row = {"case": name, "revision": revision, "status": "ok",
                   **metrics(app, ref),
                   "no_undo_mae": round(float(np.abs(ref_no_undo.astype(np.int32)
                                                    - ref.astype(np.int32)).mean()) / 255.0, 5)}
        out.append(row)
        if not as_json:
            if row["status"] != "ok":
                print(f"{name:<22} {row['status']}")
            else:
                print(f"{name:<22} exact {row['exact']*100:5.1f}%  within1 {row['within1']*100:5.1f}%  "
                      f"MAE {row['maeNorm']:.5f}  signed {row['signed']}  "
                      f"(no-undo MAE {row['no_undo_mae']:.5f})")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--revision", choices=["main", "research", "both"], default="both")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    revs = ("main", "research") if a.revision == "both" else (a.revision,)
    rows = []
    for rev in revs:
        if not a.json:
            print(f"== {rev}   (reference = neutral gain divided out of the input, as the game's "
                  f"inverse must; no-undo column = the same grade applied to the gain twice)")
        rows += run(rev, a.json)
    if a.json:
        for r in rows:
            print(json.dumps(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
