#!/usr/bin/env python3
"""Verify the literals `scripts/grade_reference.py` ships against A-1.10 itself.

Run after `scripts/assemble_apk.sh` (it reads the two splits out of `workspace/apk/splits/`):

    python3 scripts/grade_reference_dump.py

It prints, for every constant the reference model uses, the VA, the raw bytes and the float32
value, and fails if a value differs from `grade_reference.PARAMS`. That way the model's numbers
are reproducible from the artifact and not just asserted in a comment.

Reads A-1.10 (`lib/arm64-v8a/libunity.so`) and A-1.9 (`global-metadata.dat`) from
`workspace/` only; prints no game bytes beyond the float words it verifies (rule 2).
"""

from __future__ import annotations

import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(ROOT, "workspace", "apk", "splits")
X = os.path.join(ROOT, "workspace", "apk", "x")
SO = os.path.join(X, "lib", "arm64-v8a", "libunity.so")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402

# (name in PARAMS, VA, array length) -- all on plain .rodata pages, or .text for the mov immediate
SCALARS = (
    ("aces_scale", 0x3BDD84, 1),
    ("white_point_epsilon", 0x3BEB78, 1),
    ("inv_gamma", 0x3BDD38, 1),
    ("range_repair", 0x3BE190, 1),
    ("constrain_upper", 0x314AF0, 4),
    ("aces_pack", 0x31BE30, 4),
)
def f32_round(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


WHITE_POINT_VA = 0x998AE5C       # mov w9, #0x42480000 inside RuntimeData.Default()


def extract() -> None:
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    if not os.path.exists(SO):
        with zipfile.ZipFile(os.path.join(SPLITS, "split_config.arm64_v8a.apk")) as z:
            z.extract("lib/arm64-v8a/libunity.so", X)


def va2off(f, va: int) -> int:
    """A-1.10 maps VA == file offset for .rodata (E-0166); assert that before trusting it."""
    return va


def main() -> int:
    if not os.path.exists(os.path.join(SPLITS, "split_config.arm64_v8a.apk")):
        print("A-1.2 not assembled: run scripts/assemble_apk.sh first", file=sys.stderr)
        return 2
    extract()
    import lief  # only for the PT_LOAD check, so this tool needs the venv

    lib = lief.parse(SO)
    loads = [(s.virtual_address, s.file_offset, s.physical_size)
             for s in lib.segments if s.type == lief.ELF.Segment.TYPE.LOAD]

    def off(va):
        for v, o, n in loads:
            if v <= va < v + n:
                return o + (va - v)
        raise KeyError(hex(va))

    bad = 0
    with open(SO, "rb") as f:
        print(f"{'constant':22s} {'VA':>10s}  {'hex words':40s} float32")
        for name, va, n in SCALARS:
            f.seek(off(va))
            raw = f.read(4 * n)
            words = struct.unpack("<%df" % n, raw)
            hexes = tuple("0x%08x" % w for w in struct.unpack("<%dI" % n, raw))
            want = G.PARAMS[name]["value"]
            want = want if isinstance(want, tuple) else (want,)
            ok = all(a == float(f32_round(b)) for a, b in zip(words, want))
            bad += 0 if ok else 1
            print(f"{name:22s} {hex(va):>10s}  {' '.join(hexes):40s} "
                  f"{' '.join(repr(w) for w in words)}  {'ok' if ok else 'MISMATCH'}")
            if "hex" in G.PARAMS[name]:
                recorded = G.PARAMS[name]["hex"]
                recorded = recorded if isinstance(recorded, tuple) else (recorded,)
                if tuple(recorded) != hexes:
                    print(f"  PARAMS hex says {recorded}, artifact says {hexes}")
                    bad += 1
        # the 50.0f white point, as a movz immediate
        f.seek(off(WHITE_POINT_VA))
        w = struct.unpack("<I", f.read(4))[0]
        imm = ((w >> 5) & 0xFFFF) << ((w >> 21) & 3) * 16
        val = struct.unpack("<f", struct.pack("<I", imm))[0]
        ok = val == G.PARAMS["white_point"]["value"]
        bad += 0 if ok else 1
        print(f"{'white_point':22s} {hex(WHITE_POINT_VA):>10s}  {'0x%08x' % imm:40s} {val!r}"
              f"  {'ok' if ok else 'MISMATCH'}")

    print()
    print("All literals match grade_reference.PARAMS." if not bad
          else f"{bad} literal(s) disagree with grade_reference.PARAMS.")
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
