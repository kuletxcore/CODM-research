#!/usr/bin/env python3
"""Reproduce E-0010's record counts for an A-1 asset-pack data file (names, counts and offsets only).

Usage: python3 scripts/pak_records.py workspace/packs/<pack>/assets/AssetBundle/<dir>/AssetBundle_base_0.pak

Standard library only. Reads the file and prints counts; writes nothing and quotes no content.
The pack must already be assembled into workspace/ with scripts/assemble_apk.sh --packs and unzipped there.
"""
import collections
import math
import mmap
import re
import struct
import sys

# 16-byte record header: tag 0x10, LE u32 length, 04 00 03 00, 0x4000. DOTALL so a 0x0A in the
# length field still matches (E-0017).
HEADER = re.compile(rb"\x10\x00\x00\x00(....)\x04\x00\x03\x00\x00\x40\x00\x00", re.S)
MAGICS = {"UnityFS": b"UnityFS\x00", "zstd": b"\x28\xb5\x2f\xfd", "lz4frame": b"\x04\x22\x4d\x18",
          "PNG": b"\x89PNG", "KTX": b"\xabKTX", "CAB-": b"CAB-"}
SAMPLE = 4096        # entropy window in bytes
SAMPLES = 200        # windows, evenly spaced from offset 0 (step = max(4096, size // 200))


def entropy(block):
    counts = collections.Counter(block)
    n = len(block)
    return abs(-sum(c / n * math.log2(c / n) for c in counts.values())) if n else 0.0


def main(path):
    with open(path, "rb") as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        size = len(m)
        records = [(x.start(), struct.unpack("<I", x.group(1))[0]) for x in HEADER.finditer(m)]
        tags = collections.Counter(m[h + 16:h + 18].hex() for h, _ in records)
        gaps = collections.Counter(b - (a + 16 + la) for (a, la), (b, _) in zip(records, records[1:]))
        lengths = [la for _, la in records]
        print(f"file: {size:,} bytes; header bytes 0-7: {m[:8].hex(' ')}")
        print(f"records: {len(records):,}; tags at +16: {dict(tags.most_common(4))}")
        if lengths:
            print(f"length min/max/mean: {min(lengths)}/{max(lengths)}/{sum(lengths) / len(lengths):.0f}")
        top = sum(c for g, c in gaps.items() if 28 <= g <= 31)
        print(f"gap after stated length, 28-31 bytes: {top:,} of {max(len(records) - 1, 0):,}")
        for name, sig in MAGICS.items():
            count, i = 0, m.find(sig)
            while i != -1:
                count += 1
                i = m.find(sig, i + 1)
            print(f"magic {name}: {count:,}")
        step = max(SAMPLE, size // SAMPLES)
        ents = sorted(entropy(m[o:o + SAMPLE]) for o in range(0, size, step))
        print(f"entropy over {len(ents)} x {SAMPLE}-byte windows every {step:,} bytes: "
              f"min {ents[0]:.2f}, median {ents[len(ents) // 2]:.2f}, max {ents[-1]:.2f} bits/byte")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
