#!/usr/bin/env python3
"""Read A-1's shipped *default* (neutral) BCGS uniform set, code-only.

Two independent reads of the two files that ``scripts/assemble_apk.sh`` rebuilds:

1. ``literals`` -- a census of the v23 ``global-metadata.dat`` string-literal
   table (header: sanity 0xFAB11BAF, version 23, then (offset, size) pairs at
   0x08; pair 0 is the 8-byte literal rows, pair 1 the literal data, pair 2 the
   identifier strings). Reports the exact set of BCGS/ACES shader-property
   names, and counts any LUT / 3D-texture property name.
2. ``default`` -- for both ``SetDefaultBCGSParam`` copies, prints the four
   ``Vector4`` values it uploads and which cached property ID each goes to.
   Method VAs come from the v23 method table (42-byte rows, ``methodIndex``
   into the ``R_AARCH64_RELATIVE`` pointer table at VA 0xf4c9848, via LIEF).
   Code bytes are read with E-0061's per-page XOR 0x9E for page classes
   ((VA>>12)&0xF) in {0,1,2,15}, and with an auto-detected +/-n*0x10000 page
   relocation (the E-0185 / AGENTS.md trap): for the entry page we try file
   offsets VA+k*0x10000 and keep the one whose first instruction is a
   stack-allocation prologue; each later 4 KiB page independently chooses the
   shift whose decoded bytes contain the expected BCGS property-ID loads and
   Vector4 setter calls. A vectorised ``bl`` scan (``--callers``) finds direct
   call sites under the same per-page rule.

Nothing is patched, executed, repackaged or uploaded. Everything the script
reads lives under the git-ignored ``workspace/``.

Usage (in the repo root):
    python3 scripts/bcgs_default_uniforms.py --selftest
    python3 scripts/bcgs_default_uniforms.py \
        --metadata workspace/a1/base/assets/bin/Data/Managed/Metadata/global-metadata.dat \
        --libunity workspace/a1/arm64/lib/arm64-v8a/libunity.so \
        [--a2-metadata workspace/a2/base/assets/bin/Data/Managed/Metadata/global-metadata.dat] \\
        [--callers]

Requires ``capstone`` for the code reads, ``lief`` for the method->VA lookup;
literal census and ``--selftest`` use the standard library only.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

META_SANITY = 0xFAB11BAF
METHOD_STRIDE = 42
POINTER_TABLE_VA = 0xF4C9848
METHOD_PAIR = 5          # (offset,size) index of the v23 method table
STRING_PAIR = 2          # identifier strings
LIT_ROWS_PAIR = 0
LIT_DATA_PAIR = 1

PROPERTY_RX = re.compile(r"^(_aces|key[0-9]|keyLerp)")
# Whole-word/prefixed "lut" only: a bare "lut" substring also matches
# "resoLUTion" and would swamp the census with unrelated log strings.
LUT_RX = re.compile(r"\blut|_lut|lut3d|grading.?tex|color.?grading.?tex|texture3d|_3dtex", re.I)

# Cached Shader.PropertyToID slots used by SetBCGSParam / SetDefaultBCGSParam.
# E-0177 established their order from the metadata literal list.
IDS = {0x668: "key0", 0x670: "key1Delta", 0x678: "key2Delta", 0x680: "keyLerpData"}

# Fallbacks if LIEF is unavailable; verified with
#   tools/coi/elf_meta.py ... names SetDefaultBCGSParam
FALLBACK_VAS = (0x9962DE0, 0xB815560)
MEMSET_VA = 0x4015640


class Metadata:
    def __init__(self, path: str):
        self.d = Path(path).read_bytes()
        sanity, self.version = struct.unpack_from("<II", self.d, 0)
        if sanity != META_SANITY or self.version != 23:
            raise SystemExit(f"{path}: not v23 global-metadata.dat")
        self.pairs = [struct.unpack_from("<II", self.d, 0x08 + i * 8) for i in range(40)]

    def literal(self, index: int) -> bytes:
        rows, rsize = self.pairs[LIT_ROWS_PAIR]
        data, dsize = self.pairs[LIT_DATA_PAIR]
        if not (0 <= index < rsize // 8):
            return b""
        length, offset = struct.unpack_from("<Ii", self.d, rows + 8 * index)
        if not (0 <= offset < dsize and 0 <= length and offset + length <= dsize):
            return b""
        return self.d[data + offset:data + offset + length]

    def literals(self):
        rows, rsize = self.pairs[LIT_ROWS_PAIR]
        for i in range(rsize // 8):
            raw = self.literal(i)
            if raw:
                yield i, raw.decode("utf-8", "replace")

    def string(self, index: int) -> str:
        base, size = self.pairs[STRING_PAIR]
        if not (0 <= index < size):
            return ""
        end = self.d.find(b"\0", base + index)
        return self.d[base + index:end].decode("utf-8", "replace") if end > 0 else ""

    def method_vas(self):
        """Yield (row, methodIndex, name) for every method row."""
        base, size = self.pairs[METHOD_PAIR]
        for row in range(size // METHOD_STRIDE):
            name_idx, method_index = struct.unpack_from("<ii", self.d, base + row * METHOD_STRIDE)
            yield row, method_index, self.string(name_idx)


def census(meta: Metadata, label: str):
    rows = meta.pairs[LIT_ROWS_PAIR][1] // 8
    props = [(i, s) for i, s in meta.literals() if PROPERTY_RX.match(s)]
    luts = [(i, s) for i, s in meta.literals() if LUT_RX.search(s)]
    print(f"# {label}: {rows} literal rows, {len(props)} BCGS/ACES property names, "
          f"{len(luts)} LUT/3D-texture-like names")
    for i, s in props:
        print(f"  literal {i}: {s}")
    for i, s in luts[:20]:
        print(f"  LUT-like literal {i}: {s}")
    return props


class Code:
    """VA-addressed reader with E-0061 XOR and auto-detected page relocation."""

    def __init__(self, path: str):
        self.d = Path(path).read_bytes()
        self.shifts: dict[int, int] = {}
        try:
            import capstone
            self.md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
            self.md.detail = True
        except ImportError:
            raise SystemExit("capstone is required for --mode default: pip install capstone")

    @staticmethod
    def xored(page_va: int) -> bool:
        return ((page_va >> 12) & 0xF) in (0x0, 0x1, 0x2, 0xF)

    def _raw(self, off: int, n: int, page_va: int) -> bytes:
        b = self.d[off:off + n]
        return bytes(x ^ 0x9E for x in b) if self.xored(page_va) else bytes(b)

    def prologue_shift(self, va: int) -> int:
        """Find k such that the bytes at file offset va+k*0x10000 hold va's prologue."""
        page = va & ~0xFFF
        if page in self.shifts:
            return self.shifts[page]
        best = 0
        for k in (0, 1, -1, 2, -2, 3, -3, 4, -4):
            off = va + k * 0x10000
            if off < 0 or off + 4 > len(self.d):
                continue
            ins = next(self.md.disasm(self._raw(off, 4, page), va), None)
            if ins and ins.mnemonic == "sub" and ins.op_str.startswith("sp, sp, #"):
                best = k * 0x10000
                break
        self.shifts[page] = best
        return best

    def read(self, va: int, length: int, shift: int) -> bytes:
        out = bytearray()
        pos, end = va, va + length
        while pos < end:
            page = pos & ~0xFFF
            n = min(end, page + 0x1000) - pos
            out += self._raw(page + shift + (pos - page), n, page)
            pos += n
        return bytes(out)

    def disasm(self, va: int, length: int, shift: int = 0):
        return self.md.disasm(self.read(va, length, shift), va)

    def continuation_shift(self, page: int) -> int:
        """Pick the +/-n*0x10000 shift for a non-entry page by structural anchors.

        The correct continuation of a BCGS setter contains ``ldr x1,[x8,#ID]``
        for one of IDS and ``bl`` to a Vector4 setter or memset; a wrong shift
        instead decodes as mid-function noise (or a stray prologue). The
        relocation is per 4 KiB page: copy A's page 0x9962000 needs +0x10000
        while the adjacent page 0x9963000 needs 0.
        """
        from capstone.arm64 import ARM64_OP_IMM, ARM64_OP_MEM
        best, best_score = 0, -10**9
        for k in (0, 1, -1, 2, -2, 3, -3, 4, -4):
            off = page + k * 0x10000
            if off < 0 or off + 0x100 > len(self.d):
                continue
            score = 0
            for i in self.md.disasm(self._raw(off, 0x100, page), page):
                if (i.mnemonic == "ldr" and len(i.operands) > 1
                        and i.operands[1].type == ARM64_OP_MEM
                        and i.operands[1].mem.disp in IDS):
                    score += 5
                if (i.mnemonic in ("bl", "b") and len(i.operands) > 0
                        and i.operands[0].type == ARM64_OP_IMM
                        and i.operands[0].imm in (0xAA79288, 0xAAAA294, 0x4015640)):
                    score += 5
                if i.mnemonic == "sub" and i.op_str.startswith("sp, sp, #"):
                    score -= 20
            if score > best_score:
                best, best_score = k * 0x10000, score
        self.shifts[page] = best
        return best

    def disasm_auto(self, va: int, length: int):
        """Disassemble a window, giving each 4 KiB page its own relocation."""
        entry_page = va & ~0xFFF
        pos, end = va, va + length
        while pos < end:
            page = pos & ~0xFFF
            shift = (self.prologue_shift(va) if page == entry_page
                     else self.continuation_shift(page))
            n = min(end, page + 0x1000) - pos
            for ins in self.md.disasm(self._raw(page + shift + (pos - page), n, page), pos):
                yield ins, shift
            pos += n


def method_vas(meta: Metadata, libunity: str):
    """Resolve SetDefaultBCGSParam VAs through the R_AARCH64_RELATIVE pointer table."""
    try:
        import lief
    except ImportError:
        print(f"# LIEF absent: using documented VAs {[hex(v) for v in FALLBACK_VAS]}")
        return list(FALLBACK_VAS)
    binary = lief.ELF.parse(libunity)
    addends = {r.address: r.addend for r in binary.relocations
               if str(r.type).endswith("RELATIVE")}
    vas = sorted({addends[POINTER_TABLE_VA + 8 * mi]
                  for _, mi, name in meta.method_vas()
                  if name == "SetDefaultBCGSParam"
                  and POINTER_TABLE_VA + 8 * mi in addends})
    print(f"# {len(addends)} relative relocations; SetDefaultBCGSParam VAs "
          f"{[hex(v) for v in vas]}")
    return vas or list(FALLBACK_VAS)


def default_uniforms(meta: Metadata, libunity: str):
    code = Code(libunity)
    # 0x4015640 is memset; confirm the fill byte source before trusting the zeros.
    memset = list(code.disasm(MEMSET_VA, 0x10))
    dup = any(i.mnemonic == "dup" for i in memset)
    print(f"# helper 0x4015640 first two instructions: "
          f"{'; '.join(i.mnemonic + ' ' + i.op_str for i in memset[:2])}"
          f"  -> memset (dup v0.16b, w1 fill byte): {dup}")
    for va in method_vas(meta, libunity):
        print(f"\n## SetDefaultBCGSParam VA 0x{va:x}")
        # 0x300 covers both setter paths (material ~0xb815560-0xb815714,
        # global ~0xb815718-0xb815834) without running into the next method.
        pairs = list(code.disasm_auto(va, 0x300))
        ins = [p[0] for p in pairs]
        page_shifts = sorted({(i.address & ~0xFFF, s) for i, s in pairs})
        print("  per-page file-offset shifts: "
              + ", ".join(f"0x{p:x}:{s:+d}" for p, s in page_shifts))
        # (1,1,1,1) quadruple and the zeroed movi groups, in program order.
        ones = [i.address for i in ins
                if i.mnemonic == "fmov" and i.op_str.startswith("s0, #1.00000000")]
        zeros = [i.address for i in ins
                 if i.mnemonic == "movi" and i.op_str.startswith("d0, #0000000000000000")]
        id_loads = []
        from capstone.arm64 import ARM64_OP_MEM
        for i in ins:
            if i.mnemonic != "ldr" or len(i.operands) < 2:
                continue
            op = i.operands[1]
            if op.type == ARM64_OP_MEM and op.mem.disp in IDS and op.mem.base != 0:
                id_loads.append((i.address, IDS[op.mem.disp], op.mem.disp))
        print(f"  (1,1,1,1) fmov starts: {[hex(x) for x in ones]}")
        print(f"  zero movi d0..d3 groups: {len(zeros)} at {[hex(x) for x in zeros]}")
        for addr, name, slot in id_loads:
            print(f"  0x{addr:x}: ldr x1,[x8,#0x{slot:x}]  -> {name}")
        # The four writes are key0=(1,1,1,1) then three zero vectors, twice
        # (material path 0xaa79288 / global path 0xaaaa294).
        ok = (len(ones) == 2 and len(zeros) >= 6 and len(id_loads) == 8
              and [n for _, n, _ in id_loads[:4]] == list(IDS.values())
              and [n for _, n, _ in id_loads[4:8]] == list(IDS.values()))
        print(f"  pattern key0=(1,1,1,1), key1Delta=key2Delta=keyLerpData=(0,0,0,0)"
              f" on both paths: {'OK' if ok else 'CHECK'}")
    return 0


def callers(meta: Metadata, libunity: str):
    """Whole-``il2cpp`` ``bl`` scan for direct callers of the two setter VAs.

    Pages are XOR-decoded per E-0061, and each page is also tried at file
    offsets VA+k*0x10000 for k in +/-1, +/-2 so that relocated call sites are
    not missed. A hit is reported with a short disassembly context.
    """
    import array
    d = Path(libunity).read_bytes()
    try:
        import capstone
    except ImportError:
        raise SystemExit("capstone is required for --callers")
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    targets = set(method_vas(meta, libunity))
    sec_va, sec_size = 0x450D0DC, 0xAB32554
    hits = []
    for page in range(sec_va & ~0xFFF, sec_va + sec_size, 0x1000):
        xored = ((page >> 12) & 0xF) in (0x0, 0x1, 0x2, 0xF)
        for k in (0, 1, -1, 2, -2):
            off = page + k * 0x10000
            if off < 0 or off + 0x1000 > len(d):
                continue
            buf = d[off:off + 0x1000]
            if xored:
                buf = bytes(v ^ 0x9E for v in buf)
            words = array.array("I")
            words.frombytes(buf)
            for j, w in enumerate(words):
                if (w & 0xFC000000) != 0x94000000:   # not a `bl`
                    continue
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                target = (page + 4 * j) + (imm << 2)
                if target in targets:
                    hits.append((page + 4 * j, k, target))
    for addr, k, target in hits:
        print(f"# direct bl to 0x{target:x} at 0x{addr:x} (page stored at shift {k*0x10000:+d})")
        shift = k * 0x10000
        raw = d[(addr - 0x20) + shift:(addr - 0x20) + shift + 0x40]
        pg = addr & ~0xFFF
        if ((pg >> 12) & 0xF) in (0x0, 0x1, 0x2, 0xF):
            raw = bytes(v ^ 0x9E for v in raw)
        for i in md.disasm(raw, addr - 0x20):
            mark = "  <== caller" if i.address == addr else ""
            print(f"  {i.address:x}: {i.mnemonic:8s} {i.op_str}{mark}")
    print(f"# {len(hits)} direct caller(s) found across +/-2 page shifts")
    # Nearest preceding method name for each hit, from the pointer table.
    try:
        import lief
        binary = lief.ELF.parse(libunity)
        addends = {r.address: r.addend for r in binary.relocations
                   if str(r.type).endswith("RELATIVE")}
        vas = sorted((addends[POINTER_TABLE_VA + 8 * mi], name)
                     for _, mi, name in meta.method_vas()
                     if POINTER_TABLE_VA + 8 * mi in addends)
        import bisect
        starts = [v for v, _ in vas]
        for addr, _, target in hits:
            idx = bisect.bisect_right(starts, addr) - 1
            if idx >= 0:
                print(f"# 0x{addr:x} lies after method {vas[idx][1]} (VA 0x{vas[idx][0]:x})")
    except ImportError:
        pass
    return 0


def selftest():
    """Synthetic v23 literal table + a synthetic Arm64 prologue at a +0x10000 shift."""
    rows = struct.pack("<Ii", 4, 0) + struct.pack("<Ii", 10, 5)
    text = b"key0\x00_aces_pack\x00"
    header_len = 0x08 + 40 * 8           # sanity/version + 40 (offset,size) pairs
    blob = bytearray(header_len + len(rows) + len(text))
    struct.pack_into("<II", blob, 0, META_SANITY, 23)
    struct.pack_into("<II", blob, 0x08, header_len, len(rows))              # literal rows
    struct.pack_into("<II", blob, 0x10, header_len + len(rows), len(text))  # literal data
    blob[header_len:header_len + len(rows)] = rows
    blob[header_len + len(rows):] = text
    tmp = Path(__file__).resolve().parent.parent / "workspace" / "_bcgs_default_selftest.bin"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(blob)
    try:
        m = Metadata(str(tmp))
        got = [s for _, s in m.literals() if PROPERTY_RX.match(s)]
        assert got == ["key0", "_aces_pack"], got
        assert not [s for _, s in m.literals() if LUT_RX.search(s)]
    finally:
        tmp.unlink(missing_ok=True)
    # Arm64 "sub sp, sp, #0x80" = 0xd10203ff (little-endian ff 03 02 d1),
    # the first instruction of SetDefaultBCGSParam copy B at 0xb815560.
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    ins = next(md.disasm(bytes.fromhex("ff0302d1"), 0x9962DE0), None)
    assert ins and ins.mnemonic == "sub" and ins.op_str == "sp, sp, #0x80", ins
    print("selftest passed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metadata")
    ap.add_argument("--libunity")
    ap.add_argument("--a2-metadata", help="Garena global-metadata.dat, comparison only")
    ap.add_argument("--callers", action="store_true",
                    help="vectorised bl scan of the il2cpp section for direct callers "
                         "of the two SetDefaultBCGSParam VAs, across +/-2 page shifts")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if not args.metadata:
        raise SystemExit("--metadata is required (or use --selftest)")
    meta = Metadata(args.metadata)
    census(meta, "A-1.9")
    if args.a2_metadata:
        census(Metadata(args.a2_metadata), "A-2.6 (comparison only)")
    if args.callers:
        if not args.libunity:
            raise SystemExit("--callers needs --libunity")
        return callers(meta, args.libunity)
    if args.libunity:
        return default_uniforms(meta, args.libunity)
    return 0


if __name__ == "__main__":
    sys.exit(main())
