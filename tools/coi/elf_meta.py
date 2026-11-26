#!/usr/bin/env python3
"""Read A-1.1's `global-metadata.dat` and A-1.2's `libunity.so` without REA.

Reproduces two layouts already recorded in Evidence.md, and nothing else:

* **E-0086**: this build's v23 metadata uses non-stock record sizes
  (parameters 10 B, properties 12 B, fields 12 B, type definitions 80 B,
  methods 42 B) and carries two extra (offset, size) header tables at slots
  23 and 24, after `fieldRefs`.
* **E-0043**: a method row's `+4` word is `methodIndex`, and a method's code
  address is the relocated pointer stored at VA `0xf4c9848 + 8 * methodIndex`.
  Rows and `methodIndex` are *not* the same number, so everything here goes
  through the pointer table.

The `R_AARCH64_RELATIVE` addends come from LIEF, which decodes this binary's
APS2-packed `.rela.dyn` (1,743,329 relative relocations); a hand-rolled
`Elf64_Rela` read of `.rela.dyn` produces garbage, which is why the raw table
is not used here.

Nothing in this file patches, runs, repacks or uploads anything: it reads the
two files out of `workspace/` and prints names, offsets and immediates.

Usage (inside `workspace/`):

    python3 tools/coi/elf_meta.py --apk-dir workspace/apk/splits loadexport
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
from pathlib import Path

METHOD_STRIDE = 42
PARAM_STRIDE = 10
FIELD_STRIDE = 12
TYPEDEF_STRIDE = 80
POINTER_TABLE_VA = 0xF4C9848

# Header (offset, size) pairs by index, as found in this build (E-0086).
PAIR = {
    "stringLiteralEntry": 0,
    "stringLiteralData": 1,
    "string": 2,
    "events": 3,
    "properties": 4,
    "methods": 5,
    "parameterDefaultValues": 6,
    "fieldDefaultValues": 7,
    "fieldAndParameterDefaultValueData": 8,
    "fieldMarshaledSizes": 9,
    "parameters": 10,
    "fields": 11,
    "genericParameters": 12,
    "genericParameterConstraints": 13,
    "genericContainers": 14,
    "nestedTypes": 15,
    "interfaces": 16,
    "vtableMethods": 17,
    "interfaceOffsets": 18,
    "typeDefinitions": 19,
    "images": 20,
    "assemblies": 21,
    "extraTableA": 23,
    "extraTableB": 24,
}

META_SANITY = 0xFAB11BAF


class Metadata:
    """Minimal reader for the trimmed v23 layout (E-0086)."""

    def __init__(self, path):
        self.path = str(path)
        self.d = Path(path).read_bytes()
        sanity, version = struct.unpack_from("<II", self.d, 0)
        if sanity != META_SANITY:
            raise SystemExit(f"{path}: not a global-metadata.dat (sanity {sanity:#x})")
        self.version = version
        self.pairs = [struct.unpack_from("<II", self.d, 0x08 + i * 8) for i in range(40)]

    def off(self, key):
        return self.pairs[PAIR[key]][0]

    def size(self, key):
        return self.pairs[PAIR[key]][1]

    def string(self, index):
        if index < 0:
            return None
        start = self.off("string") + index
        end = self.d.find(b"\x00", start)
        if end < 0:
            return None
        try:
            return self.d[start:end].decode("utf-8")
        except UnicodeDecodeError:
            return None

    # -- tables -----------------------------------------------------------
    def method_count(self):
        return self.size("methods") // METHOD_STRIDE

    def method_row(self, row):
        # Field offsets per E-0043 (parameterStart@+12, token@+16 always 0x06xxxxxx,
        # declaringType@+20, range 1..53129); E-0324 found this unpack previously shifted
        # those three labels one int32 short (reading parameterStart from +8, token from +12,
        # declaringType from +16 -- i.e. what used to be returned as `declaringType` was really
        # the method's own token). `_unknown8` is read but not yet identified.
        nameIndex, methodIndex, _unknown8, parameterStart, token, declaringType = struct.unpack_from(
            "<iiiiii", self.d, self.off("methods") + row * METHOD_STRIDE
        )
        return dict(
            row=row, nameIndex=nameIndex, methodIndex=methodIndex,
            parameterStart=parameterStart, token=token, declaringType=declaringType,
            name=self.string(nameIndex),
        )

    def iterations(self):
        for row in range(self.method_count()):
            yield self.method_row(row)

    def type_def(self, index):
        o = self.off("typeDefinitions") + index * TYPEDEF_STRIDE
        nameIndex, namespaceIndex = struct.unpack_from("<ii", self.d, o)
        return dict(
            index=index, name=self.string(nameIndex), namespace=self.string(namespaceIndex),
            raw=self.d[o:o + TYPEDEF_STRIDE],
        )

    # -- string literals (E-0062's table, not its list machinery) ----------
    def literal(self, index):
        base, size = self.off("stringLiteralEntry"), self.size("stringLiteralEntry")
        if not (0 <= index < size // 8):
            return None
        length, offset = struct.unpack_from("<II", self.d, base + index * 8)
        if not (0 < length < 400):
            return None
        data = self.off("stringLiteralData") + offset
        try:
            return self.d[data:data + length].decode("utf-8")
        except UnicodeDecodeError:
            return None


class Relocations:
    """`R_AARCH64_RELATIVE` addends from LIEF (APS2-packed table)."""

    def __init__(self, libunity):
        try:
            import lief  # noqa: F401
        except ImportError:
            raise SystemExit(
                "LIEF is needed for the relocation table: pip install lief "
                "(the raw .rela.dyn is APS2-packed and does not parse as Elf64_Rela)"
            )
        import lief
        binary = lief.ELF.parse(str(libunity))
        self.addends = {
            r.address: r.addend
            for r in binary.relocations
            if str(r.type).endswith("RELATIVE")
        }

    def __len__(self):
        return len(self.addends)

    def method_va(self, method_index):
        return self.addends.get(POINTER_TABLE_VA + 8 * method_index)


class LibUnity:
    """The `il2cpp` section of A-1.2, with E-0061's page transform applied on read."""

    def __init__(self, libunity, section_va=0x450D0DC, section_size=0xAB32554):
        self.path = str(libunity)
        self.va = section_va
        self.size = section_size
        self.d = Path(libunity).read_bytes()
        if len(self.d) < section_va + section_size:
            raise SystemExit(f"{libunity}: too short for the il2cpp section")
        self.reloc = Relocations(libunity)

    def page_is_transformed(self, page_va):
        return ((page_va >> 12) & 0xF) in (0x0, 0x1, 0x2, 0xF)

    def read(self, va, length):
        """Read `length` bytes at VA, undoing the 4-in-16 page XOR 0x9E (E-0061)."""
        out = bytearray()
        pos = va
        end = va + length
        while pos < end:
            page = pos & ~0xFFF
            chunk = min(end, page + 0x1000) - pos
            raw = self.d[pos:pos + chunk]
            if self.page_is_transformed(page):
                raw = bytes(b ^ 0x9E for b in raw)
            out += raw
            pos += chunk
        return bytes(out)

    def f32(self, va):
        return struct.unpack("<f", self.read(va, 4))[0]

    def u32(self, va):
        return struct.unpack("<I", self.read(va, 4))[0]

    def cstr(self, va, limit=256):
        raw = self.read(va, limit)
        return raw.split(b"\x00", 1)[0].decode("utf-8", "replace")


def default_paths(apk_dir):
    apk_dir = Path(apk_dir)
    return (
        apk_dir / "lib/libunity.so" if False else apk_dir / "libunity.so",
        apk_dir / "global-metadata.dat",
    )


def resolve_arguments(args):
    """Accept either a split directory or the two files."""
    if args.libunity and args.metadata:
        return Path(args.libunity), Path(args.metadata)
    if not args.apk_dir:
        raise SystemExit("give --apk-dir (with extracted libunity.so + global-metadata.dat) "
                         "or both --libunity and --metadata")
    d = Path(args.apk_dir)
    cands = [
        (d / "libunity.so", d / "global-metadata.dat"),
        (d / "lib/arm64-v8a/libunity.so",
         d / "assets/bin/Data/Managed/Metadata/global-metadata.dat"),
    ]
    for lib, meta in cands:
        if lib.exists() and meta.exists():
            return lib, meta
    raise SystemExit(f"{d}: could not find libunity.so and global-metadata.dat")


def cmd_names(args):
    libunity, metadata = resolve_arguments(args)
    meta = Metadata(metadata)
    uni = LibUnity(libunity)
    hits = []
    for rec in meta.iterations():
        if rec["name"] and args.pattern.lower() in rec["name"].lower():
            hits.append((rec["row"], rec["name"], uni.reloc.method_va(rec["methodIndex"])))
    print(f"# {metadata} v{meta.version}: {meta.method_count()} rows")
    print(f"# {libunity}: {len(uni.reloc)} relative relocations")
    print(f"# {len(hits)} methods matching {args.pattern!r}")
    for row, name, va in hits:
        print(f"row {row:6d}  VA {('0x%x' % va) if va else '        -'}  {name}")


def cmd_loadexport(args):
    """The one question this tool was written for (T-31)."""
    libunity, metadata = resolve_arguments(args)
    meta = Metadata(metadata)
    uni = LibUnity(libunity)
    print("== load/export sites for the exposure property names")
    for name in ("LoadExposure", "SaveExposure", "ExportExposure", "GetCurrentPlayerKey"):
        rows = [r for r in meta.iterations() if r["name"] == name]
        print(f"  {name}: {len(rows)} row(s)")
        for r in rows[:20]:
            va = uni.reloc.method_va(r["methodIndex"])
            print(f"    row {r['row']} VA {('0x%x' % va) if va else '-'}")


def cmd_literals(args):
    libunity, metadata = resolve_arguments(args)
    meta = Metadata(metadata)
    total = meta.size("stringLiteralEntry") // 8
    found = 0
    for i in range(total):
        s = meta.literal(i)
        if s and args.pattern in s:
            found += 1
            print(f"literal {i}: {s!r}")
    print(f"# {found}/{total} literals contain {args.pattern!r}")


def cmd_methods(args):
    """List every method whose code sits at or after --va, stopping after --count."""
    libunity, metadata = resolve_arguments(args)
    meta = Metadata(metadata)
    uni = LibUnity(libunity)
    va0 = int(args.va, 0)
    rows = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va and va0 <= va < va0 + args.window:
            rows.append((va, rec["row"], rec["name"], rec["declaringType"]))
    rows.sort()
    print(f"# {len(rows)} method VAs in [{hex(va0)}, {hex(va0 + args.window)})")
    for va, row, name, dt in rows:
        print(f"VA {hex(va)}  row {row:6d}  declaringType {dt}  {name}")


def cmd_floats(args):
    libunity, _ = resolve_arguments(args)
    uni = LibUnity(libunity)
    for a in args.va:
        va = int(a, 0)
        print("  ".join(f"{hex(va + 4 * i)}={uni.f32(va + 4 * i):.6g}" for i in range(args.count)))


def cmd_disasm(args):
    libunity, _ = resolve_arguments(args)
    uni = LibUnity(libunity)
    try:
        import capstone
        from capstone.arm64 import ARM64_OP_MEM
    except ImportError:
        raise SystemExit("pip install capstone (5.0.7 was used for the entries)")
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    for a in args.va:
        va = int(a, 0)
        print(f"== {hex(va)}")
        regs = {}
        for ins in md.disasm(uni.read(va, args.length), va):
            note = ""
            if ins.mnemonic == "adrp":
                regs[ins.operands[0].reg] = ins.operands[1].imm & ~0xFFF
            for op in ins.operands:
                if op.type == ARM64_OP_MEM and op.mem.base in regs:
                    eff = regs[op.mem.base] + op.mem.disp
                    note = f"  # [{hex(eff)}]"
                    if 0 <= eff <= len(uni.d) - 4 and "ldr" in ins.mnemonic and ins.mnemonic != "ldrb" and ins.mnemonic != "ldrh":
                        note += f" = {uni.f32(eff):.6g}"
            print(f"  {ins.address:x}: {ins.mnemonic:8s} {ins.op_str}{note}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apk-dir", help="extracted split dir (libunity.so + global-metadata.dat)")
    ap.add_argument("--libunity")
    ap.add_argument("--metadata")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("names", help="methods whose name contains a substring")
    p.add_argument("pattern")
    p.set_defaults(func=cmd_names)

    p = sub.add_parser("loadexport", help="exposure load/export call sites")
    p.set_defaults(func=cmd_loadexport)

    p = sub.add_parser("literals", help="string literals containing a substring")
    p.add_argument("pattern")
    p.set_defaults(func=cmd_literals)

    p = sub.add_parser("methods", help="method VAs inside a window")
    p.add_argument("--va", required=True)
    p.add_argument("--window", type=lambda s: int(s, 0), default=0x10000)
    p.set_defaults(func=cmd_methods)

    p = sub.add_parser("floats", help="read float32 constants at VAs")
    p.add_argument("va", nargs="+")
    p.add_argument("--count", type=int, default=4)
    p.set_defaults(func=cmd_floats)

    p = sub.add_parser("disasm", help="annotated Capstone disassembly at VAs")
    p.add_argument("va", nargs="+")
    p.add_argument("--length", type=lambda s: int(s, 0), default=0x120)
    p.set_defaults(func=cmd_disasm)

    args = ap.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
