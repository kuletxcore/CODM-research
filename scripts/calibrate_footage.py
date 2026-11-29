#!/usr/bin/env python3
"""Pixel calibration harness (T-34): code-derived grade model vs paired owner frames.

Given a share code and two stills of the same view -- OFF (graded by a known baseline code,
by default the all-neutral code) and ON (graded by CODE) -- this predicts ON from OFF with
scripts/grade_reference.py's model and reports the per-channel error of the prediction:

  1. OFF display value -> scene-linear: decode (x ** 2.2), then the inverse tone curve
     (a 256-entry table built from grade_reference.inverse_aces; 8-bit inputs only).
  2. Undo the baseline grade. Only baselines whose uniforms are a luma-independent
     per-channel gain with saturation 1 can be undone exactly (the neutral code is: its only
     effect is the shipped white-balance multiply); anything else is refused.
  3. Grade with CODE (grade_reference.grade_linear, vectorised in float32), re-apply the tone
     curve and the display encode, quantise to 8 bits.
  4. Optionally align ON to OFF by an integer shift (phase correlation) before comparing,
     since owner footage is hand-held: the camera drifts between the two moments.

Reported: per-channel mean signed error (pred - on), mean absolute error, p95 absolute error,
for the whole crop and for three luma bands of the OFF frame (Y' < 85, 85..169, >= 170).
Also reports exact RGB triplets, denominator and scalar RGB MAE after alignment. The complement
of normalized MAE is a similarity score, not a fraction of matching pixels.

The OFF frame's exposure and any scene change between the two moments are not modelled, so
these numbers measure model + footage mismatch together. This is a calibration harness, not
an L4 match.

--model webapp predicts ON with the Filter Lab web app's own applyGrade instead. The web app takes
the OFF still as a neutral-code screenshot and handles the baseline itself, so --baseline does not
apply. Set CODM_WEBAPP_CODM to a trusted, local copy of the generator's src/lib/codm.ts. By default
we use tools/webapp/paint-rgb.mjs to call its decode and applyGrade (Node 22.18+); override the
adapter with CODM_WEBAPP_HARNESS if needed. A rejected code is not rendered or scored.

Usage:
  python3 scripts/calibrate_footage.py --code CODE --off off.png --on on.png \\
      [--crop x0,y0,x1,y1] [--baseline CODE] [--align] [--step N] [--model reference|webapp|both] [--json]
  python3 scripts/calibrate_footage.py --selftest
Frames stay in workspace/ or a scratch directory; nothing here writes images.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as gr  # noqa: E402

NEUTRAL = "0_1_0_330_660_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000"
BANDS = ((0, 85, "Y'<85"), (85, 170, "85<=Y'<170"), (170, 256, "Y'>=170"))
F = np.float32
RGB_HARNESS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "webapp", "paint-rgb.mjs")


def _inverse_table():
    out = np.zeros(256, dtype=F)
    top = None
    for v in range(256):
        lin = gr.decode((v / 255.0,))[0]
        try:
            out[v] = gr.inverse_aces(lin)
            top = out[v]
        except ValueError:
            out[v] = top  # at or above the curve's asymptote: no unique inverse, hold the last
    return out


_INV = None


def inverse_display(img8):
    global _INV
    if _INV is None:
        _INV = _inverse_table()
    return _INV[img8]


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
    g = F(gr.PARAMS["inv_gamma"]["value"])
    return np.power(np.maximum(lin, 0).astype(F), g)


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


def baseline_gain(code_values):
    key0, key1, key2, _ = gr.uniforms_from_code(code_values)
    if any(abs(v) > 1e-6 for v in key1 + key2) or abs(key0[3] - 1.0) > 1e-6:
        raise ValueError("baseline is not a pure per-channel gain; it cannot be undone exactly")
    if min(key0[:3]) <= 0:
        raise ValueError("baseline gain has a zero channel")
    return np.asarray(key0[:3], dtype=F)


def predict(off8, code_values, baseline_values=None):
    lin = inverse_display(off8)
    if baseline_values is not None:
        lin = lin / baseline_gain(baseline_values)
    g = grade_np(lin, gr.uniforms_from_code(code_values))
    disp = encode_np(aces_np(g))
    return np.clip(np.floor(disp * 255.0 + 0.5), 0, 255).astype(np.uint8)


def phase_shift(a, b, max_shift=64):
    """Integer (dy, dx) for overlap(a, b, dy, dx) to pair matching pixels (luma phase correlation)."""
    A = np.fft.fft2(luma_np(a.astype(F)) - luma_np(a.astype(F)).mean())
    B = np.fft.fft2(luma_np(b.astype(F)) - luma_np(b.astype(F)).mean())
    R = A * np.conj(B)
    r = np.fft.ifft2(R / (np.abs(R) + 1e-9)).real
    h, w = r.shape
    r[max_shift:h - max_shift, :] = -np.inf
    r[:, max_shift:w - max_shift] = -np.inf
    dy, dx = np.unravel_index(np.argmax(r), r.shape)
    if dy > h // 2:
        dy -= h
    if dx > w // 2:
        dx -= w
    return int(dy), int(dx)


def overlap(a, b, dy, dx):
    h, w = a.shape[:2]
    ya, yb = (dy, 0) if dy >= 0 else (0, -dy)
    xa, xb = (dx, 0) if dx >= 0 else (0, -dx)
    hh, ww = h - abs(dy), w - abs(dx)
    return a[ya:ya + hh, xa:xa + ww], b[yb:yb + hh, xb:xb + ww]


def errors(pred8, on8, off8):
    e = pred8.astype(np.int32) - on8.astype(np.int32)
    y = luma_np(off8.astype(F))
    rows = []
    for lo, hi, name in ((0, 256, "all"),) + BANDS:
        m = (y >= lo) & (y < hi)
        n = int(m.sum())
        if n == 0:
            rows.append((name, 0, None))
            continue
        sub = e[m]
        rows.append((name, n, (sub.mean(0), np.abs(sub).mean(0), np.percentile(np.abs(sub), 95, axis=0))))
    return rows


def pixel_metrics(pred8, on8):
    """All three channels must match at one coordinate. Keep additive counts for pooling."""
    if pred8.shape != on8.shape or pred8.ndim != 3 or pred8.shape[-1] != 3 or not pred8.size:
        raise ValueError("expected two nonempty, identically shaped RGB crops")
    if pred8.dtype != np.uint8 or on8.dtype != np.uint8:
        raise ValueError("exact RGB metrics require uint8, not unquantized predictions")
    delta = np.abs(pred8.astype(np.int16) - on8.astype(np.int16))
    n = delta.size // 3
    total = int(delta.sum(dtype=np.int64))
    mae = total / (3 * n)
    return {"pixels": n, "exact_rgb": int(np.all(delta == 0, axis=-1).sum()),
            "abs_sum": total, "mae": mae, "normalized_mae_similarity_pct": 100 * (1 - mae / 255)}


def predict_webapp(off8, code, codm=None, harness=None):
    import subprocess
    import tempfile
    codm = codm or os.environ.get("CODM_WEBAPP_CODM")
    if not codm:
        raise SystemExit("--model webapp needs CODM_WEBAPP_CODM (see the docstring)")
    harness = harness or os.environ.get("CODM_WEBAPP_HARNESS") or RGB_HARNESS
    scratch = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workspace")
    with tempfile.TemporaryDirectory(dir=scratch) as d:
        src, dst = os.path.join(d, "in.rgb"), os.path.join(d, "out.rgb")
        np.ascontiguousarray(off8, dtype=np.uint8).tofile(src)
        subprocess.run(["node", "--no-warnings", "--experimental-strip-types", harness, codm, code, src, dst],
                       check=True)
        return np.fromfile(dst, dtype=np.uint8).reshape(off8.shape)


def load(path, crop, step):
    from PIL import Image
    a = np.asarray(Image.open(path).convert("RGB"))
    if crop:
        x0, y0, x1, y1 = crop
        a = a[y0:y1, x0:x1]
    if step > 1:
        h, w = (a.shape[0] // step) * step, (a.shape[1] // step) * step
        a = a[:h, :w].reshape(h // step, step, w // step, step, 3).mean((1, 3))
        a = np.floor(a + 0.5).astype(np.uint8)
    return a


def report(code, off8, on8, baseline, align, model="reference", as_json=False):
    if off8.shape != on8.shape:
        raise ValueError("OFF and ON must have the same cropped dimensions before alignment")
    if model == "both":
        return [report(code, off8, on8, baseline, align, m, as_json) for m in ("reference", "webapp")]
    if model == "webapp":
        pred = predict_webapp(off8, code)
    else:
        pred = predict(off8, gr.parse_code(code), gr.parse_code(baseline) if baseline else None)
    dy = dx = 0
    if align:
        dy, dx = phase_shift(off8, on8)
    p, o = overlap(pred, on8, dy, dx)
    f, _ = overlap(off8, on8, dy, dx)
    metrics = pixel_metrics(p, o)
    if as_json:
        import json
        rows = {name: None if st is None else {"n": int(n), "signed": [round(float(v), 2) for v in st[0]],
                                               "abs": [round(float(v), 2) for v in st[1]],
                                               "p95": [round(float(v), 1) for v in st[2]]}
                for name, n, st in errors(p, o, f)}
        print(json.dumps({"model": model, "code": code, "shift": [dy, dx], "bands": rows, **metrics}))
        return rows
    print(f"model     {model}")
    print(f"code      {code}")
    print(f"baseline  {'companion source assumption' if model == 'webapp' else baseline or '(none: OFF treated as ungraded)'}")
    print(f"shift     dy={dy} dx={dx}  overlap {p.shape[1]}x{p.shape[0]}")
    print(f"exact RGB {metrics['exact_rgb']}/{metrics['pixels']}  MAE {metrics['mae']:.3f} codes"
          f"  normalized MAE similarity {metrics['normalized_mae_similarity_pct']:.3f}%")
    for lbl, img in (("off", f), ("on", o), ("pred", p)):
        m = img.reshape(-1, 3).mean(0)
        print(f"mean {lbl:<5} R {m[0]:6.1f} G {m[1]:6.1f} B {m[2]:6.1f}  Y' {luma_np(img.astype(F)).mean():6.1f}")
    print("band          n      signed(R,G,B)          |e|(R,G,B)          p95|e|(R,G,B)")
    for name, n, s in errors(p, o, f):
        if s is None:
            print(f"{name:<11} {n:>6}  -")
            continue
        sg, ab, p95 = s
        print(f"{name:<11} {n:>6}  {sg[0]:6.1f} {sg[1]:6.1f} {sg[2]:6.1f}   "
              f"{ab[0]:6.1f} {ab[1]:6.1f} {ab[2]:6.1f}   {p95[0]:5.0f} {p95[1]:5.0f} {p95[2]:5.0f}")


def selftest():
    rng = np.random.default_rng(34)
    off_lin = rng.uniform(0.002, 3.0, size=(48, 64, 3)).astype(F)
    neutral = gr.parse_code(NEUTRAL)
    off8 = np.clip(np.floor(encode_np(aces_np(grade_np(off_lin, gr.uniforms_from_code(neutral)))) * 255 + 0.5),
                   0, 255).astype(np.uint8)
    # 1. identity: predicting the baseline code itself from a baseline frame returns it (+-1 code)
    same = predict(off8, neutral, neutral)
    assert np.abs(same.astype(int) - off8.astype(int)).max() <= 1, "identity round trip"
    # 2. vectorised grade agrees with grade_reference's scalar path on random pixels
    code = gr.parse_code("0_1_30_300_1000_1500_0_232_403_1531_250_169_552_1175_0_0_0_1000_0_0_0_1000")
    u = gr.uniforms_from_code(code)
    for _ in range(50):
        px = tuple(float(v) for v in rng.uniform(0, 4, 3))
        ref = gr.encode(gr.aces_curve(gr.grade_linear(px, u)))
        got = encode_np(aces_np(grade_np(np.asarray(px, dtype=F)[None], u)))[0]
        assert np.allclose(ref, got, atol=2e-6), (ref, got)
    # 3. a synthetic ON frame graded with CODE is predicted to within the 8-bit round trip; a
    # gain above 1 stretches one OFF code over several ON codes, so this is the harness's floor
    on8 = np.clip(np.floor(encode_np(aces_np(grade_np(off_lin, u))) * 255 + 0.5), 0, 255).astype(np.uint8)
    pred = predict(off8, code, neutral)
    lows = luma_np(off8.astype(F)) < 230  # the curve's shoulder loses inverse precision
    err = np.abs(pred.astype(int) - on8.astype(int))[lows]
    assert err.mean() < 1.5 and np.percentile(err, 95) <= 6, (err.mean(), np.percentile(err, 95))
    # 4. alignment recovers a known shift
    big = np.clip(np.floor(encode_np(aces_np(rng.uniform(0, 2, (96, 128, 3)).astype(F))) * 255), 0, 255).astype(np.uint8)
    a, b = big[8:88, 10:120], big[5:85, 14:124]
    dy, dx = phase_shift(a, b)
    oa, ob = overlap(a, b, dy, dx)
    assert (dy, dx) == (-3, 4) and np.array_equal(oa, ob), (dy, dx)
    # 5. a non-gain baseline is refused
    try:
        baseline_gain(code)
    except ValueError:
        pass
    else:
        raise AssertionError("non-gain baseline accepted")
    # A one-channel miss is a whole-triplet miss, not one third of an exact pixel.
    black = np.zeros((1, 2, 3), dtype=np.uint8)
    probe = black.copy()
    probe[0, 1, 2] = 255
    metrics = pixel_metrics(black, probe)
    assert (metrics["exact_rgb"], metrics["pixels"], metrics["abs_sum"], metrics["mae"]) == (1, 2, 255, 42.5)
    assert np.isclose(metrics["normalized_mae_similarity_pct"], 100 * 5 / 6)
    print(f"selftest ok (synthetic quantisation floor: mean |e| {err.mean():.2f}, p95 {np.percentile(err, 95):.0f})")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--code")
    ap.add_argument("--off")
    ap.add_argument("--on")
    ap.add_argument("--baseline", default=NEUTRAL, help="code grading OFF; 'none' to treat OFF as ungraded")
    ap.add_argument("--crop", type=lambda s: tuple(int(v) for v in s.split(",")))
    ap.add_argument("--step", type=int, default=1, help="box-average by N before modelling")
    ap.add_argument("--align", action="store_true")
    ap.add_argument("--model", choices=["reference", "webapp", "both"], default="reference")
    ap.add_argument("--json", action="store_true", help="one JSON line per model instead of the table")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.code and a.off and a.on):
        ap.error("--code, --off and --on are required")
    base = None if a.baseline.lower() == "none" else a.baseline
    report(a.code, load(a.off, a.crop, a.step), load(a.on, a.crop, a.step), base, a.align, a.model, a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
