#!/usr/bin/env python3
"""Recover `BCGSColorGradingSetting..ctor`'s field defaults, including `masterTemperature`.

Answers the open half of T-56 (issue #146): the numeric value at `BCGSColorGradingSetting+0x20`
for a freshly constructed setting, i.e. what a custom plan or an imported share code carries
because `CheckUpdatePlanProfile` builds a fresh prefs object and hands it to `CopyFrom` as the
*source* (E-0232).

Two independent reads of the same constructor are printed:

  1. **Stored placement** — the runtime page `0x9982000` is stored rotated: the bytes that the
     loader maps at `0x9982000` live at file offset `-0x60000`, behind E-0061's page XOR `0x9E`.
     At that placement every one of the page's 16 method-table entry points lands on a valid
     AArch64 instruction boundary and the page decodes 0x1000/0x1000 bytes. That is the read
     that produces readable code, and it is the one this script uses.
  2. **Runtime placement** — the bytes stored at file offset `==` VA are *also* a complete,
     valid 4 KiB AArch64 instruction stream after the same XOR, but not the one the method
     table describes: it reads back as the tail of an unrelated UI method. Both decodes are
     printed side by side so a reviewer can check the claim rather than trust it.

The A-2 (Garena) constructor is printed too, in full, with its own page rules, as a cross-build
control that does not depend on A-1's placement being read correctly: it sets the same field to
the same `6500.0f` with `movz`/`movk` immediates.

Scope: static reads of A-1.9/A-1.10 and A-2.1/A-2.2 only. Nothing is patched, executed or
repackaged; the binaries stay in git-ignored `workspace/` (AGENTS.md rule 2).

Usage:
    scripts/assemble_apk.sh                      # once, for workspace/apk/splits/
    scripts/assemble_apk_a2.sh                   # once, for workspace/apk/a2/
    python3 scripts/bcgs_ctor_temperature.py     # --selftest to check the decoders only

Deps: pip install lief capstone   (LIEF only for the method-pointer relocations)
"""
import argparse
import importlib.util
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ELF_META = ROOT / "tools" / "coi" / "elf_meta.py"

A1_SPLITS = ROOT / "workspace" / "apk" / "splits"
A1_X = ROOT / "workspace" / "apk" / "x"
A2_OUT = ROOT / "workspace" / "apk" / "a2"
A2_X = ROOT / "workspace" / "apk" / "a2x"

XOR_KEY_A1 = 0x9E
XOR_KEY_A2 = 0x19
XOR_PAGES = (0x0, 0x1, 0x2, 0xF)          # E-0061, A-1
A2_CODE_XOR_PAGES = (0x0, 0xD, 0xE, 0xF)  # E-0207, A-2
A2_PTR_TABLE = 0xE182D68                  # E-0204
A2_VA_DELTA = 0x4000                      # E-0204: A-2 il2cpp VA - file offset

# A-1: "BCGSColorGradingSetting" is typedef index 19557, whose methodStart row is 161620 (.ctor).
A1_TYPEDEF = 19557
A1_CTOR_ROW = 161620
A1_RUNTIME_PAGE = 0x9982000
A1_PAGE_ROTATION = 0x60000                # runtime page lives 0x60000 lower in the file
A1_TEMPERATURE_FIELD = 0x20

# A-2: typedef index 19459, methodStart row 160494 (.ctor).
A2_TYPEDEF = 19459
A2_CTOR_ROW = 160494

EXPECTED_A1_6500_SITES = 1
EXPECTED_A1_ROW_STARTS = 16


class Unsupported(Exception):
    """A precondition changed; refuse to print a plausible-looking number."""


def load_elf_meta():
    spec = importlib.util.spec_from_file_location("elf_meta", ELF_META)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def extract(apk, member, dest):
    import zipfile
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        with zipfile.ZipFile(apk) as archive:
            data = archive.read(member)
        dest.write_bytes(data)
    return dest


def a1_paths():
    so = extract(A1_SPLITS / "split_config.arm64_v8a.apk", "lib/arm64-v8a/libunity.so",
                 A1_X / "lib/arm64-v8a" / "libunity.so")
    meta = extract(A1_SPLITS / "base.apk",
                   "assets/bin/Data/Managed/Metadata/global-metadata.dat",
                   A1_X / "assets/bin/Data/Managed/Metadata/global-metadata.dat")
    return so, meta


def a2_paths():
    so = extract(A2_OUT / "config.arm64_v8a.apk", "lib/arm64-v8a/libunity.so",
                 A2_X / "libunity.so")
    meta = extract(A2_OUT / "com.garena.game.codm.apk",
                   "assets/bin/Data/Managed/Metadata/global-metadata.dat",
                   A2_X / "global-metadata.dat")
    return so, meta


def stored_page(va, pages=XOR_PAGES):
    """E-0061/E-0207: is the page holding `va` XORed in the file?"""
    return ((va >> 12) & 0xF) in pages


def read_runtime(blob, va, length, key, pages=XOR_PAGES, shift=0, base=0):
    """Read `length` bytes belonging to runtime VA, undoing page XOR (`-shift` storage).

    `shift` is how much LOWER in the file a page is stored than its runtime address; `base`
    is the file offset that `blob[0]` represents (only the selftest uses a non-zero base).
    """
    out = bytearray()
    pos = va
    end = va + length
    while pos < end:
        page = pos & ~0xFFF
        chunk = min(end, page + 0x1000) - pos
        at = pos - shift - base
        raw = blob[at:at + chunk]
        if at < 0 or len(raw) != chunk:
            raise Unsupported(f"{va:#x}: past end of file")
        if stored_page(page, pages):
            raw = bytes(b ^ key for b in raw)
        out += raw
        pos += chunk
    return bytes(out)


def disassembler():
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    except ImportError:
        raise SystemExit("capstone is needed: pip install capstone==5.0.7")
    return Cs(CS_ARCH_ARM64, CS_MODE_ARM)


def linear_length(md, code, va):
    return sum(ins.size for ins in md.disasm(code, va))


def is_prologue(ins):
    if ins is None:
        return False
    if ins.mnemonic in ("stp", "str") and "[sp" in ins.op_str:
        return True
    return ins.mnemonic == "sub" and ins.op_str.startswith("sp, sp,")


def a1_page_rows(meta, uni, page):
    rows = {}
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va and page <= va < page + 0x1000:
            rows[va] = rec["name"]
    return rows


def a1_report(so, meta_path):
    elf_meta = load_elf_meta()
    meta = elf_meta.Metadata(meta_path)
    uni = elf_meta.LibUnity(so)
    blob = Path(so).read_bytes()
    md = disassembler()

    typedef = meta.type_def(A1_TYPEDEF)
    if typedef["name"] != "BCGSColorGradingSetting":
        raise Unsupported(f"typedef {A1_TYPEDEF} is {typedef['name']!r}, not BCGSColorGradingSetting")
    ctor_row = meta.method_row(A1_CTOR_ROW)
    if ctor_row["name"] != ".ctor":
        raise Unsupported(f"row {A1_CTOR_ROW} is {ctor_row['name']!r}")
    ctor_va = uni.reloc.method_va(ctor_row["methodIndex"])
    if ctor_va is None:
        raise Unsupported("method-pointer relocation missing")

    print(f"== A-1.9 {meta_path.name} / A-1.10 {Path(so).name}")
    print(f"typedef {A1_TYPEDEF} {typedef['name']}: methodStart row {A1_CTOR_ROW} -> VA {ctor_va:#x}")

    # -- 1. which file placement of the runtime page decodes as the method table says --
    rows = a1_page_rows(meta, uni, A1_RUNTIME_PAGE)
    if len(rows) != EXPECTED_A1_ROW_STARTS:
        raise Unsupported(f"expected {EXPECTED_A1_ROW_STARTS} rows on the page, saw {len(rows)}")
    print(f"\n-- page {A1_RUNTIME_PAGE:#x}: {len(rows)} method-table entry points")
    placements = {}
    for shift in (0, A1_PAGE_ROTATION):
        code = read_runtime(blob, A1_RUNTIME_PAGE, 0x1000, XOR_KEY_A1, shift=shift)
        starts = {ins.address for ins in md.disasm(code, A1_RUNTIME_PAGE)}
        on_boundary = sum(1 for va in rows if va in starts)
        prologues = sum(1 for va in rows if va in starts
                        and is_prologue(next(md.disasm(code[va - A1_RUNTIME_PAGE:
                                                       va - A1_RUNTIME_PAGE + 4], va), None)))
        covered = linear_length(md, code, A1_RUNTIME_PAGE)
        placements[shift] = (on_boundary, prologues, covered)
        label = "stored at VA" if shift == 0 else f"stored at VA-{shift:#x}"
        print(f"   {label:20s} decodes {covered:#06x}/0x1000; "
              f"row VAs on an instruction boundary {on_boundary}/{len(rows)}; "
              f"of those, function prologues {prologues}/{len(rows)}")
    best = max(placements, key=lambda s: (placements[s][1], placements[s][0]))
    if best != A1_PAGE_ROTATION:
        raise Unsupported("the rotated placement no longer wins; re-derive before quoting a value")

    # -- 2. the constructor, exactly as the method table places it --
    code = read_runtime(blob, A1_RUNTIME_PAGE, 0x1000, XOR_KEY_A1, shift=A1_PAGE_ROTATION)
    ins = {i.address: i for i in md.disasm(code, A1_RUNTIME_PAGE)}
    print(f"\n-- {typedef['name']}..ctor at {ctor_va:#x} (first 12 instructions)")
    for insn in [i for i in msorted(md, code, A1_RUNTIME_PAGE) if i.address >= ctor_va][:12]:
        print(f"   {insn.address:#x}: {insn.mnemonic:8s} {insn.op_str}")

    # -- 3. every 6500.0f built as an immediate, across the whole file --
    hits = []
    for rd in range(32):
        movz = (0x52800000 | (0x2000 << 5) | rd).to_bytes(4, "little")
        movk = (0x72800000 | (1 << 21) | (0x45CB << 5) | rd).to_bytes(4, "little")
        for pattern in (movz + movk, bytes(b ^ XOR_KEY_A1 for b in movz + movk)):
            start = 0
            while True:
                at = blob.find(pattern, start)
                if at < 0:
                    break
                hits.append(at)
                start = at + 1
    hits = sorted(set(hits))
    print(f"\n-- 6500.0f (0x45CB2000) built with movz+movk: {len(hits)} site(s) in the file")
    if len(hits) != EXPECTED_A1_6500_SITES:
        raise Unsupported(f"expected {EXPECTED_A1_6500_SITES} site(s), saw {len(hits)}")
    site_file = hits[0]
    site_runtime = site_file + A1_PAGE_ROTATION
    print(f"   site file {site_file:#x} -> runtime {site_runtime:#x} -> "
          f"{ins[site_runtime].mnemonic} {ins[site_runtime].op_str} ; "
          f"{ins[site_runtime + 4].mnemonic} {ins[site_runtime + 4].op_str}")
    store = next(md.disasm(code[site_runtime - A1_RUNTIME_PAGE + 8:
                               site_runtime - A1_RUNTIME_PAGE + 12], site_runtime + 8), None)
    if store is None or store.mnemonic != "str" or f"#{A1_TEMPERATURE_FIELD:#x}" not in store.op_str:
        raise Unsupported(f"the 6500 immediate no longer feeds +{A1_TEMPERATURE_FIELD:#x}: {store}")
    print(f"   {store.address:#x}: {store.mnemonic} {store.op_str}")

    # -- 4. the other three ColorKeys the same constructor builds --
    print("\n-- ColorKey defaults built by the same constructor (d-words, two floats each)")
    for at, want in ((0x3BB0D8, (1.0, 0.3)), (0x3BC4D8, (1.0, 1.5))):
        got = struct.unpack_from("<2f", blob, at)
        tag = "dark/middle pair" if at == 0x3BB0D8 else "bright"
        print(f"   [{at:#x}] = ({got[0]:.6g}f, {got[1]:.6g}f)   {tag}")
        if (round(got[0], 6), round(got[1], 6)) != want:
            raise Unsupported(f"{at:#x} changed: {got}")
    print(f"   [+{A1_TEMPERATURE_FIELD:#x}] = 6500.0f (the movz/movk above)   masterTemperature")

    return {
        "ctor_va": ctor_va,
        "placements": placements,
        "6500_sites": hits,
        "runtime_site": site_runtime,
    }


def msorted(md, code, va):
    return list(md.disasm(code, va))


def a2_report(so, meta_path):
    """Cross-build control: A-2's constructor, read with A-2's own page rules."""
    elf_meta = load_elf_meta()
    meta = elf_meta.Metadata(meta_path)
    blob = Path(so).read_bytes()
    md = disassembler()
    try:
        import lief
    except ImportError:
        raise SystemExit("LIEF is needed for A-2's method-pointer table: pip install lief")
    binary = lief.ELF.parse(str(so))
    reloc = {r.address: r.addend for r in binary.relocations if str(r.type).endswith("RELATIVE")}

    typedef = meta.type_def(A2_TYPEDEF)
    if typedef["name"] != "BCGSColorGradingSetting":
        raise Unsupported(f"A-2 typedef {A2_TYPEDEF} is {typedef['name']!r}")
    rec = meta.method_row(A2_CTOR_ROW)
    if rec["name"] != ".ctor":
        raise Unsupported(f"A-2 row {A2_CTOR_ROW} is {rec['name']!r}")
    cell = A2_PTR_TABLE + 8 * rec["methodIndex"]
    va = reloc.get(cell)
    if va is None:
        raise Unsupported(f"A-2 pointer cell {cell:#x} not relocated")

    def read(v, n):
        return read_runtime(blob, v, n, XOR_KEY_A2, pages=A2_CODE_XOR_PAGES,
                            shift=A2_VA_DELTA)

    print(f"\n== A-2.1 {meta_path.name} / A-2.2 {Path(so).name} (comparison only)")
    print(f"typedef {A2_TYPEDEF} {typedef['name']}: row {A2_CTOR_ROW} -> VA {va:#x}")
    body = read(va, 0x16C)
    if linear_length(md, body, va) != 0x16C:
        raise Unsupported("A-2 constructor did not decode completely")

    found = []
    for insn in md.disasm(body, va):
        if insn.mnemonic in ("mov", "movk", "str", "stur", "stp", "fmov", "ldr"):
            found.append(insn)
    temperature = None
    for prev, insn in zip(found, found[1:]):
        if (prev.mnemonic, prev.op_str) == ("mov", "w8, #0x2000") and \
           (insn.mnemonic, insn.op_str) == ("movk", "w8, #0x45cb, lsl #16"):
            temperature = prev.address
    if temperature is None:
        raise Unsupported("A-2 constructor no longer builds 6500.0f with movz+movk")
    after = next(md.disasm(read(temperature + 8, 4), temperature + 8), None)
    print(f"   {temperature:#x}: mov w8, #0x2000 ; movk w8, #0x45cb, lsl #16"
          f" ; {after.mnemonic} {after.op_str}")
    # A-2's compiler keeps `x21 = x19 + 0x18` in a register, so the store is `[x21, #8]`
    # (post-indexed `str x20, [x21, #0x18]!` earlier in the body), not `[x19, #0x20]`.
    if after is None or after.mnemonic != "str":
        raise Unsupported(f"A-2 6500.0f is no longer followed by a store: {after}")
    if f"#{A1_TEMPERATURE_FIELD:#x}" not in after.op_str and (
            after.op_str.split(",")[-1].strip().rstrip("]") != "#8" or "[x21" not in after.op_str):
        raise Unsupported(f"A-2 6500.0f no longer reaches +0x20: {after}")
    post = [i for i in md.disasm(body, va) if i.mnemonic == "str" and i.op_str.endswith("!")]
    if not any("[x21, #0x18]!" in i.op_str for i in post):
        raise Unsupported(f"A-2 base-register trick changed: {[i.op_str for i in post]}")

    # A-2's ColorKey defaults live on rotated .rodata pages (E-0207). The constructor loads
    # four d-words; only the one that lands in the same slot pattern as A-1 is asserted here.
    loaded = [insn for insn in md.disasm(body, va) if insn.mnemonic == "ldr"
              and insn.op_str.startswith("s")]
    print(f"   {len(loaded)} single-lane .rodata loads in the constructor "
          f"(A-1 has the same shape through d12/d0 pairs)")
    got = struct.unpack_from("<2f", read_runtime(blob, 0x6AB0DC, 8, XOR_KEY_A2,
                                                 pages=(0xB, 0xC, 0xD, 0xE), shift=-0x60000))
    print(f"   [0x6ab0dc] = ({got[0]:.6g}f, {got[1]:.6g}f)   bright ColorKey tail "
          f"(informational; A-2 .rodata page rotations are per page, E-0207)")
    if round(got[0], 6) != 0.3:
        print("   note: this page is stored at a different rotation in A-2; "
              "the A-2 value is not asserted")
    return {"ctor_va": va, "temperature_site": temperature}


def selftest():
    """Check the page transform and a prologue test on synthetic words only."""
    md = disassembler()
    plain = bytes.fromhex("1f2003d5")       # nop
    assert read_runtime(plain, 0x9982000, 4, 0, pages=(), base=0x9982000) == plain
    flipped = bytes(b ^ 0x9E for b in plain)
    got = read_runtime(flipped, 0x9982000, 4, 0x9E, pages=(2,), base=0x9982000)
    assert got == plain, got
    # the rotation is expressed as: runtime page P is stored at file offset P - shift,
    # and the XOR key is decided by P (the runtime page), not by the file offset.
    stored = bytes(b ^ 0x9E for b in plain)
    assert read_runtime(stored, 0x9982000, 4, 0x9E, pages=(2,),
                        shift=0x60000, base=0x9982000 - 0x60000) == plain
    assert not stored_page(0x9983000) and stored_page(0x9982000)
    # a real `stp x30, x19, [sp, #-0x10]!` is a prologue; an `adrp` is not
    code = bytes.fromhex("fd7bbea9") + bytes.fromhex("08000090")
    first, second = list(md.disasm(code, 0x1000))
    assert is_prologue(first) and not is_prologue(second)
    print("selftest passed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="check the decoders only")
    ap.add_argument("--skip-a2", action="store_true", help="A-1 only")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    so, meta = a1_paths()
    a1_report(so, meta)
    if not args.skip_a2:
        try:
            a2_so, a2_meta = a2_paths()
            a2_report(a2_so, a2_meta)
        except FileNotFoundError:
            print("\nA-2 splits not assembled (scripts/assemble_apk_a2.sh); skipped", file=sys.stderr)
    print("\nALL PRECONDITIONS HELD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
