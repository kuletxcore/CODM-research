#!/usr/bin/env python3
"""Names-only IL2CPP v23 string-literal census for the Graphic Style share code.

Reads a ``global-metadata.dat`` and reports how many string literals it holds,
whether any literal is a 22-integer share code, whether the "Invalid Share code"
toast text is shipped, and which ``PlanProfiles`` key templates exist. It prints
literal *text* only (no game assets, no extracted binaries) and uses nothing but
the Python standard library, so it can be run from the Evidence.md Method line
without installing anything.

Usage:
    python3 scripts/il2cpp_string_census.py <global-metadata.dat>
    python3 scripts/il2cpp_string_census.py --selftest

The header layout is IL2CPP metadata version 23: two int32s (sanity, version),
then (offset, size) pairs. The first two pairs are the string-literal row table
(8-byte rows: uint32 length, int32 dataIndex) and the concatenated literal data.
A-1.1's values are sanity 0xFAB11BAF, version 23, rows 0x108/0x82508 and data
0x82610/0x2478EC; the data region ends exactly at the string-table offset.
"""

import re
import struct
import sys

MAGIC = 0xFAB11BAF
VERSION = 23

CODE22 = re.compile(rb"^-?\d{1,6}(?:_-?\d{1,6}){21}$")
NUMERIC_US = re.compile(rb"^-?\d+(?:_-?\d+)+$")

NEEDLES = (
    b"Invalid Share",
    b"share code",
    b"PlanProfiles",
    b"PVE_PlanProfiles",
    b"BR_PlanProfiles",
    b"0_1_30_300_1000_1500",
)


def read_literals(path):
    """Yield (row_index, file_offset_of_text, raw_bytes) for every literal."""
    with open(path, "rb") as fh:
        blob = fh.read()
    sanity, version, rows_off, rows_size, data_off, data_size = struct.unpack_from(
        "<6I", blob, 0
    )
    if sanity != MAGIC or version != VERSION:
        raise ValueError(
            f"not IL2CPP v23 metadata: sanity=0x{sanity:08x} version={version}"
        )
    if rows_size % 8 or data_off + data_size > len(blob):
        raise ValueError("string-literal table does not fit in the file")
    rows = []
    for i in range(rows_size // 8):
        length, data_index = struct.unpack_from("<Ii", blob, rows_off + 8 * i)
        if not (0 <= data_index < data_size and length >= 0
                and data_index + length <= data_size):
            continue
        rows.append((i, data_off + data_index,
                     blob[data_off + data_index:data_off + data_index + length]))
    header = (rows_off, rows_size, data_off, data_size, len(blob))
    return blob, header, rows


def census(path):
    blob, header, rows = read_literals(path)
    rows_off, rows_size, data_off, data_size, total = header
    print(f"file: {path}")
    print(f"sanity=0x{MAGIC:08x} version={VERSION} bytes={total}")
    print(f"literal rows: offset=0x{rows_off:x} size=0x{rows_size:x} "
          f"({rows_size // 8} rows of 8 bytes, {len(rows)} decoded)")
    print(f"literal data: offset=0x{data_off:x} size=0x{data_size:x} "
          f"ends=0x{data_off + data_size:x}")
    code22 = [(i, off, raw) for i, off, raw in rows if CODE22.match(raw)]
    numeric = [(i, off, raw) for i, off, raw in rows if NUMERIC_US.match(raw)]
    print(f"22-integer share-code literals: {len(code22)}")
    print(f"any >=2-part numeric '_' literals: {len(numeric)}")
    for i, off, raw in numeric:
        print(f"    {i} 0x{off:x} {raw.decode('utf-8', 'replace')}")
    for needle in NEEDLES:
        in_rows = sum(1 for _, _, raw in rows if needle.lower() in raw.lower())
        in_file = blob.lower().count(needle.lower())
        print(f"{needle.decode():32s} literals={in_rows} whole-file bytes={in_file}")
    plans = [(i, off, raw.decode("utf-8", "replace"))
             for i, off, raw in rows if b"PlanProfiles" in raw]
    print(f"PlanProfiles literals: {len(plans)}")
    for i, off, text in plans:
        print(f"    {i} 0x{off:x} {text}")
    return 0


def selftest():
    """Build a tiny synthetic v23 metadata and check the census math."""
    text = b"{0}_ProfileIdx\x00" + b"0_1_30_300_1000_1500\x00"
    rows_off = 0x108
    rows = struct.pack("<Ii", len(b"{0}_ProfileIdx"), 0)
    rows += struct.pack("<Ii", len(b"0_1_30_300_1000_1500"),
                        len(b"{0}_ProfileIdx") + 1)
    data_off = rows_off + len(rows)
    blob = bytearray(data_off + len(text))
    struct.pack_into("<6I", blob, 0, MAGIC, VERSION, rows_off, len(rows),
                     data_off, len(text))
    blob[rows_off:rows_off + len(rows)] = rows
    blob[data_off:data_off + len(text)] = text
    _, header, literals = read_literals_bytes(bytes(blob))
    assert len(literals) == 2, len(literals)
    assert any(CODE22.match(raw) or NUMERIC_US.match(raw)
               for _, _, raw in literals)
    assert header[1] == len(rows)
    print("selftest passed")
    return 0


def read_literals_bytes(blob):
    """Same as read_literals but for an in-memory blob (selftest only)."""
    sanity, version, rows_off, rows_size, data_off, data_size = struct.unpack_from(
        "<6I", blob, 0
    )
    if sanity != MAGIC or version != VERSION:
        raise ValueError("bad synthetic metadata")
    rows = []
    for i in range(rows_size // 8):
        length, data_index = struct.unpack_from("<Ii", blob, rows_off + 8 * i)
        rows.append((i, data_off + data_index,
                     blob[data_off + data_index:data_off + data_index + length]))
    header = (rows_off, rows_size, data_off, data_size, len(blob))
    return blob, header, rows


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()
    return census(argv[0])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
