#!/usr/bin/env python3
"""Regression test for E-0307's `.rodata` page census. Needs the A-1.10 `libunity.so`.

    workspace/tools/venv/bin/python scripts/test_rodata_pages.py

The census is the evidence, so it is pinned: if a future build or a changed threshold moves these
numbers, the failure is the point. No file is written.
"""
import sys

LIB = "workspace/apk/x/lib/arm64-v8a/libunity.so"
TARGET_PAGE = 0x311000
EXPECT_PAGES = 2255
EXPECT_ENCRYPTED = 139
EXPECT_RUNS = 43


def census(path=LIB):
    import lief
    img = open(path, "rb").read()
    elf = lief.ELF.parse(path)
    ro = [s for s in elf.sections if s.name == ".rodata"][0]

    def vaoff(va):
        for seg in elf.segments:
            if (seg.type == lief.ELF.Segment.TYPE.LOAD
                    and seg.virtual_address <= va < seg.virtual_address + seg.physical_size):
                return seg.file_offset + (va - seg.virtual_address)
        raise ValueError(hex(va))

    rows = []
    for page in range(ro.virtual_address, ro.virtual_address + ro.size, 0x1000):
        data = img[vaoff(page):vaoff(page) + 0x1000]
        if len(data) < 0x1000:
            continue
        rows.append((page, len(set(data)), data.count(0)))
    enc = [r for r in rows if r[1] > 200 and r[2] < 40]
    runs = []
    for page, _, _ in enc:
        if runs and page == runs[-1][1] + 0x1000:
            runs[-1][1] = page
        else:
            runs.append([page, page])
    return rows, enc, runs


def main():
    rows, enc, runs = census()
    checks = (
        ("total .rodata pages", len(rows), EXPECT_PAGES),
        ("encrypted-like pages", len(enc), EXPECT_ENCRYPTED),
        ("contiguous runs", len(runs), EXPECT_RUNS),
    )
    bad = 0
    for name, got, want in checks:
        ok = got == want
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: {got} (expected {want})")
    inrun = any(a <= TARGET_PAGE <= b for a, b in runs)
    print(f"{'ok  ' if inrun else 'FAIL'} T-41 page {TARGET_PAGE:#x} inside a run")
    bad += not inrun
    # the page holding the known ACES constants (E-0294: .rodata 0x3bdd84/0x3beb78) must read as
    # plain data, not as one of the encrypted-like pages
    # the census walks from .rodata's own start (0x30e0e0), so its page grid is offset by 0xe0
    aces_page = 0x30E0E0 + ((0x3BD000 - 0x30E0E0) // 0x1000) * 0x1000
    plain = [r for r in rows if r[0] == aces_page]
    ok = bool(plain) and plain[0][2] > 100
    print(f"{'ok  ' if ok else 'FAIL'} {aces_page:#x} zero-byte count "
          f"{plain[0][2] if plain else 'n/a'} (page holding the ACES constants)")
    bad += not ok
    print("\nall page-census checks passed" if not bad else f"\n{bad} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
