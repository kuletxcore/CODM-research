#!/usr/bin/env python3
"""Classify every 16 KiB block of libunity.so .rodata as stored plain, XOR 0x9E, XOR 0x19, or neither.

Companion to E-0227 (A-1 lower-clamp page 0x311). Reads the .so from workspace/ and prints
counts only: no game bytes are written to stdout or to disk.

Usage:
  workspace/tools/venv/bin/python scripts/rodata_block_census.py [--so PATH] [--page VA]

Default PATH is workspace/apk/x/lib/arm64-v8a/libunity.so (as extracted by scripts/bcgs_uniforms.py).
--page adds a per-page byte-histogram report (entropy, chi-square, zero share) for that VA.
"""
import argparse
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SO = os.path.join(ROOT, 'workspace', 'apk', 'x', 'lib/arm64-v8a/libunity.so')

# .rodata of A-1.2 (E-0061, lief section table): VA == file offset for the first PT_LOAD
RODATA_VA, RODATA_SZ = 0x30e0e0, 0x8ce5e0
KEYS = (0x9E, 0x19)          # E-0061 (A-1 code) and E-0207 (A-2) keys
PLAIN_MIN = 0.25             # zero-byte share that counts as "reads as data"


def zero_share(buf):
    return buf.count(0) / len(buf)


def classify(block):
    pages = [block[i * 0x1000:(i + 1) * 0x1000] for i in range(4)]
    raw = min(zero_share(p) for p in pages)
    xor = {k: min(zero_share(bytes(c ^ k for c in p)) for p in pages) for k in KEYS}
    if raw >= PLAIN_MIN:
        return 'plain', raw
    for k in KEYS:
        if xor[k] >= PLAIN_MIN:
            return 'xor%02x' % k, xor[k]
    return 'neither', max([raw] + list(xor.values()))


def page_report(data, va):
    p = data[va:va + 0x1000]
    n = len(p)
    hist = [0] * 256
    for b in p:
        hist[b] += 1
    ent = -sum((v / n) * math.log2(v / n) for v in hist if v)
    chi = sum(((v - n / 256) ** 2) / (n / 256) for v in hist)
    print('page %#x: entropy %.4f bits/byte, chi2 %.1f, distinct bytes %d, zero share %.4f'
          % (va, ent, chi, sum(1 for v in hist if v), zero_share(p)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--so', default=DEFAULT_SO)
    ap.add_argument('--page', type=lambda s: int(s, 0), default=None)
    args = ap.parse_args()
    if not os.path.exists(args.so):
        raise SystemExit('missing %s: run scripts/assemble_apk.sh, then '
                         'workspace/tools/venv/bin/python scripts/bcgs_uniforms.py once' % args.so)
    with open(args.so, 'rb') as f:
        data = f.read()
    counts = {}
    neither = []
    for blk in range(RODATA_VA & ~0x3FFF, RODATA_VA + RODATA_SZ, 0x4000):
        if blk < RODATA_VA or blk + 0x4000 > RODATA_VA + RODATA_SZ:
            continue    # partial first and last blocks are skipped, not guessed at
        kind, score = classify(data[blk:blk + 0x4000])
        counts[kind] = counts.get(kind, 0) + 1
        if kind == 'neither':
            neither.append(blk)
    total = sum(counts.values())
    print('.rodata 16 KiB blocks scanned: %d' % total)
    for k in sorted(counts):
        print('  %-8s %d' % (k, counts[k]))
    print('neither (%d): %s' % (len(neither), ' '.join('%#x' % b for b in neither)))
    if args.page is not None:
        page_report(data, args.page)


if __name__ == '__main__':
    main()
