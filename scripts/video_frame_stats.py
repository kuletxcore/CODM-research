#!/usr/bin/env python3
"""Per-frame colour statistics for owner gameplay videos (colour-filter research only).

Reads RGB PNG stills (e.g. from `ffmpeg -vf fps=1/10 -pix_fmt rgb24 f%03d.png`) and prints,
for a crop of each still, Rec.709 luma (Y') mean and percentiles, the share of pixels at
or below 16 / at or above 235 (8-bit full-range PNG values), mean HSV saturation, mean
R-G and B-G casts, the number of distinct Y' codes in the crop, and a render-scale hint:
the RMS residual (in Y' codes) after a Lanczos down/up round trip at scales 0.5, 0.67,
0.75 and 0.9. Detail the source never had is lost by no round trip, so a residual that
stays small down to some scale suggests the frame was rendered at or below that scale
of the output (before encoder smoothing, which also lowers every residual).

Usage:
  python3 scripts/video_frame_stats.py --crop x0,y0,x1,y1 frame1.png [frame2.png ...]
  python3 scripts/video_frame_stats.py --selftest
Outputs go to stdout only; frames stay in workspace/ or a scratch directory.
"""
import argparse
import sys

import numpy as np
from PIL import Image


def lap_var(y):
    l = (-4 * y[1:-1, 1:-1] + y[:-2, 1:-1] + y[2:, 1:-1] + y[1:-1, :-2] + y[1:-1, 2:])
    return float(l.var())


SCALES = (0.5, 0.67, 0.75, 0.9)


def stats(rgb):
    a = rgb.astype(np.float64)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = a.max(-1), a.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    h, w = y.shape
    yi = Image.fromarray(y.astype(np.float32), mode="F")
    res = {}
    for sc in SCALES:
        d = yi.resize((max(1, round(w * sc)), max(1, round(h * sc))), Image.LANCZOS)
        u = np.asarray(d.resize((w, h), Image.LANCZOS), dtype=np.float64)
        res[f"rt{sc}"] = float(np.sqrt(((u - y)[4:-4, 4:-4] ** 2).mean()))
    return {
        "Y_mean": y.mean(), "Y_p1": np.percentile(y, 1), "Y_p50": np.percentile(y, 50),
        "Y_p99": np.percentile(y, 99), "le16_pct": 100 * (y <= 16).mean(),
        "ge235_pct": 100 * (y >= 235).mean(), "sat": sat.mean(),
        "RminusG": (r - g).mean(), "BminusG": (b - g).mean(),
        "Y_codes": len(np.unique(np.round(y).astype(int))),
        "lapvar": lap_var(y), **res,
    }


def selftest():
    rng = np.random.default_rng(0)
    noise = rng.integers(0, 256, (64, 64, 3), dtype=np.uint8)
    s = stats(noise)
    big = np.asarray(Image.fromarray(noise[:32, :32]).resize((64, 64), Image.LANCZOS))
    b = stats(big)
    assert b["rt0.5"] < 0.5 * s["rt0.5"], (b, s)
    grey = np.full((16, 16, 3), 128, np.uint8)
    t = stats(grey)
    assert abs(t["Y_mean"] - 128) < 1e-9 and t["sat"] == 0 and t["Y_codes"] == 1
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--crop", help="x0,y0,x1,y1 in pixels")
    ap.add_argument("frames", nargs="*")
    o = ap.parse_args()
    if o.selftest:
        selftest()
        return
    keys = None
    for f in o.frames:
        im = np.asarray(Image.open(f).convert("RGB"))
        if o.crop:
            x0, y0, x1, y1 = map(int, o.crop.split(","))
            im = im[y0:y1, x0:x1]
        s = stats(im)
        if keys is None:
            keys = list(s)
            print("frame\t" + "\t".join(keys))
        print(f + "\t" + "\t".join(f"{s[k]:.3f}" for k in keys))


if __name__ == "__main__":
    sys.exit(main())
