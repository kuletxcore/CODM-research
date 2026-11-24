#!/usr/bin/env python3
"""Reproduce E-0185: the page-XOR census and the method-map anchor check for A-1.2.

Reads A-1's code splits from workspace/apk/splits/ (rebuild them with
scripts/assemble_apk.sh), extracts libunity.so and global-metadata.dat into
workspace/apk/x/ if they are not there yet, and prints counts only. It never
writes a decoded file and quotes at most a handful of instruction words, so its
output is safe to paste into an Evidence entry; the binaries stay in workspace/
(AGENTS.md rule 2).

What it checks:
  1. E-0061's page predicate over every 4 KiB page of the `il2cpp` section, by
     comparing Capstone's linear-sweep length for the stored page and for the
     page XOR 0x9E. A page agrees when the XOR form wins iff its
     (VA & 0xF000) is one of 0x0000, 0x1000, 0x2000, 0xF000. The census reads
     the *stored* bytes; the anchor check (2) reads the decoded copy.
  2. The method map: the `mov w0,#imm` that precedes each method's first
     `bl #0x446695c` (the string-literal guard) must equal the list index
     E-0062 publishes for GetPlanProfileCode and ApplyPlanProfileCode.

Deps: pip install lief capstone  (see docs/PREPWORK.md §5)
Usage: python3 scripts/verify_il2cpp_pages.py [--anchor-only]
"""
import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(ROOT, "workspace", "apk", "splits")
X = os.path.join(ROOT, "workspace", "apk", "x")
SO = os.path.join(X, "lib/arm64-v8a/libunity.so")
META = os.path.join(X, "assets/bin/Data/Managed/Metadata/global-metadata.dat")

BASE, SIZE = 0x450D0DC, 0xAB32554          # il2cpp section: sh_addr == sh_offset
XOR_PAGES = (0x0000, 0x1000, 0x2000, 0xF000)
GUARD = 0x446695C
# E-0062's published literal-list indices, used as the anchor.
ANCHORS = ((0xBBB088C, 0x76F5, "GetPlanProfileCode"),
           (0xBBB17D8, 0x76EB, "ApplyPlanProfileCode"))


def extract():
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    if not os.path.exists(SO):
        with zipfile.ZipFile(os.path.join(SPLITS, "split_config.arm64_v8a.apk")) as z:
            z.extract("lib/arm64-v8a/libunity.so", X)
    if not os.path.exists(META):
        with zipfile.ZipFile(os.path.join(SPLITS, "base.apk")) as z:
            z.extract("assets/bin/Data/Managed/Metadata/global-metadata.dat", X)


def main():
    if not os.path.exists(SO) or not os.path.exists(META):
        try:
            extract()
        except FileNotFoundError:
            sys.exit("run scripts/assemble_apk.sh first, then re-run this script")
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    except ImportError:
        sys.exit("needs capstone: pip install lief capstone")

    data = open(SO, "rb").read()
    stored = data[BASE:BASE + SIZE]
    # E-0061's rule, applied to whole aligned pages so byte i of `code` is VA BASE+i.
    code = bytearray(stored)
    for off in range(0, len(code), 0x1000):
        if ((BASE + off) & 0xF000) in XOR_PAGES:
            code[off:off + 0x1000] = bytes(c ^ 0x9E for c in code[off:off + 0x1000])
    code = bytes(code)
    sec = stored
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    # 1. full-section census
    if "--anchor-only" not in sys.argv:
        pages = len(sec) // 0x1000
        xor_class = xor_win = plain_class = plain_win = 0
        bad = []
        for p in range(pages):
            va = BASE + p * 0x1000
            chunk = sec[p * 0x1000:(p + 1) * 0x1000]
            flipped = bytes(c ^ 0x9E for c in chunk)
            sp = sum(1 for _ in md.disasm(chunk, va))
            sx = sum(1 for _ in md.disasm(flipped, va))
            is_xor = (va & 0xF000) in XOR_PAGES
            if is_xor:
                xor_class += 1
                xor_win += sx > sp
            else:
                plain_class += 1
                plain_win += sp > sx
            if (sx > sp) != is_xor:
                bad.append(hex(va))
        print("pages                 %d" % pages)
        print("XOR-class pages       %d   predicted key wins: %d" % (xor_class, xor_win))
        print("plain-class pages     %d   predicted key wins: %d" % (plain_class, plain_win))
        print("contradicting pages   %d   %s" % (len(bad), ", ".join(bad[:8])))

    # 2. anchor: the mov w0,#imm before the guard call must equal E-0062's index
    print("anchor check (E-0062 literal-list indices):")
    for va, want, name in ANCHORS:
        got = None
        for k in range(40):
            w = struct.unpack("<I", code[va - BASE + 4 * k:va - BASE + 4 * k + 4])[0]
            if (w >> 26) == 0x25:                       # bl
                imm = w & 0x3FFFFFF
                if imm & 0x2000000:
                    imm -= 0x4000000
                if va + 4 * k + imm * 4 == GUARD:
                    prev = struct.unpack("<I", code[va - BASE + 4 * (k - 1):va - BASE + 4 * k])[0]
                    got = (prev >> 5) & 0xFFFF if (prev & 0x1F) == 0 else None
                break
        ok = got == want
        print("  %#010x %-22s want #%#06x got %s  %s"
              % (va, name, want, ("#%#06x" % got) if got is not None else "n/a",
                 "ok" if ok else "MISMATCH"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
