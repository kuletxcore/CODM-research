#!/usr/bin/env python3
"""Shifted-placement caller scan for the ACES value writers (ported T-18 Q4 census).

The maintained sweep (`il2cpp_sweep_audit.py --bl`) reads code at VA == file offset
with the XOR page class only, so it misses callers stored on pages relocated by
+-0x10000, +-0x20000 or -0x60000 (E-0383 item 17). This scan decodes every word of
`libunity.so` at each placement, plain and XOR 0x9E, keeps `bl`/`b` words whose
target is one of the writers, then checks each hit by disassembling the +-4 words
around it at the same placement: a real call site decodes coherently, a chance
match does not.

  python3 scripts/aces_writer_shiftscan.py [--so PATH]
"""
import argparse
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = {
    0x43EB270: "RuntimeData.Set",
    0x43EB258: "RuntimeData..ctor",
    0x998AF08: "SimpleACESSetting.ConstrainParameter",
    0x998AE40: "RuntimeData.Default",
    0x998B108: "SimpleACESSetting.Lerp",
    0x998B2B4: "SimpleACESSetting.CopyFrom",
}
SHIFTS = (0, 0x10000, -0x10000, 0x20000, -0x20000, -0x60000)
XOR_WORD = 0x9E9E9E9E


def coherent(md, words, f, key, va):
    blob = (words[f - 4:f + 5] ^ np.uint32(key)).tobytes()
    return len(list(md.disasm(blob, va - 16))) == 9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", default=os.path.join(ROOT, "workspace", "apk", "x", "lib", "arm64-v8a", "libunity.so"))
    args = ap.parse_args()
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    raw = np.fromfile(args.so, dtype="<u4")
    tv = np.array(list(TARGETS), dtype=np.int64)
    fidx = np.arange(raw.size, dtype=np.int64)
    counts = {t: 0 for t in TARGETS}
    for s in SHIFTS:
        for key in (0, XOR_WORD):
            w = raw ^ np.uint32(key) if key else raw
            op = (w >> 26).astype(np.int64)
            imm = (w & 0x3FFFFFF).astype(np.int64)
            imm = np.where(imm & 0x2000000, imm - 0x4000000, imm)
            va = fidx * 4 - s
            tgt = va + imm * 4
            hit = ((op == 0x25) | (op == 0x05)) & np.isin(tgt, tv)
            for f in np.nonzero(hit)[0]:
                c, t = int(va[f]), int(tgt[f])
                kind = "bl" if op[f] == 0x25 else "b"
                ok = coherent(md, raw, int(f), key, c)
                if ok:
                    counts[t] += 1
                print(f"shift {s:+#08x} {'xor' if key else 'plain':5} {kind:2} {hex(c)} -> {TARGETS[t]}"
                      f" {'coherent' if ok else 'noise'}")
    print("\ncoherent call sites per writer:")
    for t, name in TARGETS.items():
        print(f"  {name}: {counts[t]}")


if __name__ == "__main__":
    main()
