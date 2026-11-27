#!/usr/bin/env python3
"""Dense per-frame look timeline for a local video (read-only research aid).

Decodes every frame (or every frame at --fps) with ffmpeg, downscaled by
--scale, and writes one TSV row per frame with the presentation time and
look statistics on the full frame and on each --crop:

  Y'  mean of Rec.709 luma on full-range 8-bit RGB
  sat mean HSV saturation (max-min)/max
  RG  mean(R) - mean(G),  BG  mean(B) - mean(G)
  d   mean absolute luma difference to the previous output frame (full frame)

Crops are given in source-pixel coordinates x0,y0,x1,y1 and scaled with
the frame. --events prints runs where d exceeds --cut (scene cuts) so a
reader can extract full-resolution stills at those times for reading.

Nothing is written outside the paths given; no frames are saved.
"""
import argparse
import re
import subprocess
import sys

import numpy as np


def stats(rgb):
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = f.max(axis=2)
    mn = f.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0.0)
    return y, (float(y.mean()), float(sat.mean()),
               float(r.mean() - g.mean()), float(b.mean() - g.mean()))


def parse_crop(s, scale):
    x0, y0, x1, y1 = (int(v) for v in s.split(","))
    return tuple(int(round(v / scale)) for v in (x0, y0, x1, y1))


def probe_size(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
        check=True, capture_output=True, text=True).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def run(path, scale, fps, crops, out):
    w, h = probe_size(path)
    ow, oh = w // scale, h // scale
    vf = f"scale={ow}:{oh}:flags=area"
    if fps:
        vf = f"fps={fps}," + vf
    vf += ",showinfo"
    cmd = ["ffmpeg", "-v", "info", "-nostats", "-i", path, "-vf", vf,
           "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    import threading
    times = []
    pat = re.compile(rb"pts_time:\s*([0-9.]+)")

    def reader():
        for line in p.stderr:
            m = pat.search(line)
            if m:
                times.append(float(m.group(1)))
    th = threading.Thread(target=reader, daemon=True)
    th.start()
    hdr = ["i", "t", "d", "Y", "sat", "RG", "BG"]
    for k in range(len(crops)):
        hdr += [f"c{k}_Y", f"c{k}_sat", f"c{k}_RG", f"c{k}_BG"]
    out.write("\t".join(hdr) + "\n")
    rows = []
    n = ow * oh * 3
    prev = None
    i = 0
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(oh, ow, 3)
        y, s = stats(fr)
        d = float(np.abs(y - prev).mean()) if prev is not None else 0.0
        prev = y
        vals = [d, *s]
        for (x0, y0, x1, y1) in crops:
            vals += list(stats(fr[y0:y1, x0:x1])[1])
        rows.append((i, vals))
        i += 1
    p.wait()
    th.join(timeout=5)
    for i, vals in rows:
        t = times[i] if i < len(times) else float("nan")
        out.write(f"{i}\t{t:.3f}\t" + "\t".join(f"{v:.3f}" for v in vals) + "\n")
    return len(rows)


def events(tsv, cut):
    lines = open(tsv).read().split("\n")
    hdr = lines[0].split("\t")
    di, ti = hdr.index("d"), hdr.index("t")
    for ln in lines[1:]:
        if not ln:
            continue
        c = ln.split("\t")
        if float(c[di]) >= cut:
            print(f"{c[ti]}\td={float(c[di]):.1f}\t" + "\t".join(c[3:7]))


def selftest():
    a = np.zeros((4, 4, 3), np.uint8)
    a[..., 0] = 200
    a[..., 1] = 100
    a[..., 2] = 50
    y, (ym, sat, rg, bg) = stats(a)
    assert abs(ym - (0.2126 * 200 + 0.7152 * 100 + 0.0722 * 50)) < 1e-3
    assert abs(sat - 0.75) < 1e-6 and rg == 100.0 and bg == -50.0
    assert parse_crop("300,150,1800,700", 8) == (38, 19, 225, 88)
    g = np.full((2, 2, 3), 128, np.uint8)
    assert stats(g)[1][1] == 0.0
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("video", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--scale", type=int, default=8)
    ap.add_argument("--fps", type=float, default=0, help="0 = every frame")
    ap.add_argument("--crop", action="append", default=[])
    ap.add_argument("-o", "--out")
    ap.add_argument("--events", help="TSV from an earlier run")
    ap.add_argument("--cut", type=float, default=20.0)
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if a.events:
        events(a.events, a.cut)
        return
    if not a.video or not a.out:
        ap.error("video and -o required")
    crops = [parse_crop(c, a.scale) for c in a.crop]
    with open(a.out, "w") as f:
        n = run(a.video, a.scale, a.fps, crops, f)
    print(f"{n} frames -> {a.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
