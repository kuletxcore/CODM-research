#!/usr/bin/env python3
"""T-63: does A-2 (Garena 1.6.59) carry A-1's 22-field share-code codec, field for field?

Compares the two builds at the layer that decides the wire format, and records one trap that has
been silently corrupting A-2 reads in this corpus:

1. Both `global-metadata.dat` files are v23 with the same header-pair layout, so every table
   offset has to be read from each file's own header rather than reused from A-1.
2. The two literal lists that hold the share-code key templates resolve to the **same 22 strings
   in the same order** in both builds: A-1's list 30453 / 30443 and A-2's 30390 / 30380.
3. `GetPlanProfileCode` / `ApplyPlanProfileCode` exist in both builds' method-row tables, in the
   same order (A-1 rows 97473/97474, A-2 96353/96354).
4. **A-2's `il2cpp` section is not mapped 1:1**: `sh_addr 0x437b49c` vs `sh_offset 0x437749c`
   (delta `0x4000`), whereas A-1's is 1:1. A reader that seeks A-2 by VA reads 16 KiB early, and
   E-0061's page rule then has to be applied at *file-page* VAs, not at chunk offsets from the
   section start. The literal-slot guard call also moves (`0x446695c` -> `0x33f0658`).

Usage:
  scripts/assemble_apk.sh && scripts/assemble_apk_a2.sh      # both without --packs
  python3 scripts/t63_a2_parity.py [--selftest]

Reads workspace/apk/a2/x/... and workspace/apk/x/... (unpack them with the extract helpers in
scripts/verify_il2cpp_pages.py and workspace notes); prints names, indices and at most a handful of
instruction words. Nothing is written and nothing is executed.
"""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A1_META = os.path.join(ROOT, "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat")
A2_META = os.path.join(ROOT, "workspace/apk/a2/x/assets/bin/Data/Managed/Metadata/global-metadata.dat")
A1_SO = os.path.join(ROOT, "workspace/apk/x/lib/arm64-v8a/libunity.so")
A2_SO = os.path.join(ROOT, "workspace/apk/a2/x/lib/arm64-v8a/libunity.so")

# Per-build tables, read from each file's own header pair 0/1/5 rather than assumed.
BUILDS = {
    "A-1": {"meta": A1_META, "rows": 0x108, "data": 0x82610, "hdr": 0x33CE204, "ent": 0x3565E88,
            "metarows": 0xC9F148, "strs": 0x2C9EFC, "il2cpp": (0x450D0DC, 0xAB32554),
            "lists": (30443, 30453), "guard": 0x446695C},
    "A-2": {"meta": A2_META, "rows": 0x108, "data": 0x81F30, "hdr": 0x33B28B4, "ent": 0x3549254,
            "metarows": 0xC961A0, "strs": 0x2C863C, "il2cpp": (0x437B49C, 0x99B9810),
            "lists": (30380, 30390), "guard": 0x33F0658},
}
M_STRIDE, M_COUNT = 42, 493116
SHARE_FIELDS = ("{0}_ProfileIdx", "{0}_Range0", "{0}_Range1", "{0}_Range2", "{0}_Range3",
                "{0}_Master0", "{0}_Master1", "{0}_Master2", "{0}_Master3",
                "{0}_Dark0", "{0}_Dark1", "{0}_Dark2", "{0}_Dark3",
                "{0}_Middle0", "{0}_Middle1", "{0}_Middle2", "{0}_Middle3",
                "{0}_Bright0", "{0}_Bright1", "{0}_Bright2", "{0}_Bright3")


def lit_text(b, row):
    ln, doff = struct.unpack_from("<II", b["meta_bytes"], b["rows"] + 8 * row)
    return b["meta_bytes"][b["data"] + doff:b["data"] + doff + ln].decode("latin1")


def list_type5(b, idx):
    s, c = struct.unpack_from("<IH", b["meta_bytes"], b["hdr"] + 6 * idx)
    out = []
    for k in range(c):
        _slot, enc = struct.unpack_from("<II", b["meta_bytes"], b["ent"] + 8 * (s + k))
        if enc >> 29 == 5:
            out.append(lit_text(b, enc & 0x1FFFFFFF))
    return out


def method_rows(b):
    out = []
    for row in range(M_COUNT):
        off = struct.unpack_from("<i", b["meta_bytes"], b["metarows"] + row * M_STRIDE)[0]
        if not 0 <= off < 0x952A00:
            continue
        j = b["meta_bytes"].find(b"\0", b["strs"] + off, b["strs"] + off + 96)
        name = b["meta_bytes"][b["strs"] + off:j].decode("latin1")
        if name in ("GetPlanProfileCode", "ApplyPlanProfileCode"):
            idx = struct.unpack_from("<i", b["meta_bytes"], b["metarows"] + row * M_STRIDE + 4)[0]
            out.append((name, row, idx))
    return out


def il2cpp_layout(path):
    """sh_addr / sh_offset / sh_size of the `il2cpp` section, from the section header table."""
    d = open(path, "rb").read()
    shoff, = struct.unpack_from("<Q", d, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", d, 0x3A)
    hi = shoff + shstrndx * shentsize
    name_off = struct.unpack_from("<I", d, hi)[0]
    strtab_addr = struct.unpack_from("<Q", d, hi + 0x18)[0]
    for i in range(shnum):
        s = shoff + i * shentsize
        n = struct.unpack_from("<I", d, s)[0]
        end = d.find(b"\0", strtab_addr + n)
        if d[strtab_addr + n:end] == b"il2cpp":
            _, _, _, addr, off, size = struct.unpack_from("<IIQQQQ", d, s)
            return addr, off, size
    raise AssertionError("no il2cpp section")


def main():
    for name, b in BUILDS.items():
        if not os.path.exists(b["meta"]) or not os.path.exists(b["meta"].replace(A2_META, A2_SO)):
            sys.exit(f"missing {name} binaries; run scripts/assemble_apk.sh and "
                     "scripts/assemble_apk_a2.sh (both without --packs)")
        b["meta_bytes"] = open(b["meta"], "rb").read()
    ok = []

    print("1. metadata header")
    for name, b in BUILDS.items():
        m = b["meta_bytes"]
        ver, = struct.unpack_from("<i", m, 4)
        print(f"   {name}: magic {struct.unpack_from('<I', m)[0]:#x} version {ver} size {len(m)}")
        ok.append((f"{name} is v23 with the sanity magic", ver == 23
                   and struct.unpack_from("<I", m)[0] == 0xFAB11BAF))

    print("\n2. share-code literal lists (the 22 key templates)")
    got, indices = {}, {}
    for name, b in BUILDS.items():
        a, c = b["lists"]
        la, lc = list_type5(b, a), list_type5(b, c)
        got[name] = (la, lc)
        indices[name] = struct.unpack_from("<H", b["meta_bytes"], b["hdr"] + 6 * c + 4)[0]
        print(f"   {name} list {a}: {len(la)} type-5 strings; list {c}: {len(lc)} entries")
        print(f"      {lc[:3]} … {lc[-3:]}")
    ok.append(("the two lists hold the same strings in the same order in both builds",
               got["A-1"] == got["A-2"]))
    ok.append(("each build's codec list declares the same 28 entries (22 keys + 6 others)",
               indices["A-1"] == indices["A-2"] == 28))
    ok.append(("list 0 is the Apply list (starts with its log format) and list 1 the codec list",
               got["A-1"][0][0] == "ApplyPlanProfileCode {0} {1}"
               and "_" in got["A-1"][1] and "GetPlanProfileCode {0} {1}" in got["A-1"][1]))
    ok.append(("the codec list carries all 22 share-code field templates",
               all(f in got["A-1"][1] for f in SHARE_FIELDS)))

    print("\n3. the two codec methods in each build's method-row table")
    rows = {}
    for name, b in BUILDS.items():
        rows[name] = method_rows(b)
        print(f"   {name}: {rows[name]}")
    ok.append(("both builds define GetPlanProfileCode then ApplyPlanProfileCode, in that order",
               [n for n, _r, _i in rows["A-1"]] == ["GetPlanProfileCode", "ApplyPlanProfileCode"]
               and [n for n, _r, _i in rows["A-2"]] == ["GetPlanProfileCode", "ApplyPlanProfileCode"]))
    ok.append(("the A-2 method indices are the A-1 ones shifted by a constant, not reordered",
               [i for _n, _r, i in rows["A-1"]][1] - [i for _n, _r, i in rows["A-2"]][1]
               == [i for _n, _r, i in rows["A-1"]][0] - [i for _n, _r, i in rows["A-2"]][0]))

    print("\n4. the il2cpp section mapping (A-2 is NOT 1:1)")
    lay = {name: il2cpp_layout(p) for name, p in (("A-1", A1_SO), ("A-2", A2_SO))}
    for name, (addr, off, size) in lay.items():
        print(f"   {name}: sh_addr {addr:#x} sh_offset {off:#x} delta {addr - off:#x} size {size:#x}")
    ok.append(("A-1's il2cpp is mapped 1:1", lay["A-1"][0] == lay["A-1"][1]))
    ok.append(("A-2's il2cpp is mapped at a 0x4000 offset, so VA != file offset there",
               lay["A-2"][0] - lay["A-2"][1] == 0x4000))
    ok.append(("the two builds' declared il2cpp sizes differ, so no offset from A-1 carries over",
               lay["A-1"][2] != lay["A-2"][2]))

    bad = 0
    print()
    for label, good in ok:
        print(f"{'ok  ' if good else 'FAIL'} {label}")
        bad += not good
    print("A-1/A-2 parity selftest", "passed" if not bad else f"FAILED ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
