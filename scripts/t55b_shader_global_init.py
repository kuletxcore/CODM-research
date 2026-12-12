#!/usr/bin/env python3
"""T-55b (colour-filter scope): which code installs A-1's default BCGS uniforms?

Three questions, all from static A-1.9/A-1.10 reads (no packs, no execution):

1. ``SceneSetting.InitShaderGlobalValue`` (0x9962a00) -- who calls it?
2. In what order does it upload the default grade / exposure / ACES values?
3. Is the second ``SetDefaultBCGSParam`` body (0xb815560, LookDevEnvConfig)
   reachable from a direct call in ``il2cpp``?

Method starts come from the v23 metadata + relocated pointer table (E-0043,
E-0086).  The important correction to a naive branch scan is E-0322 item 6:
pages are stored at ``VA + k*0x10000`` with E-0061's XOR on page classes
0/1/2/15, so an unshifted instruction stream can decode a *different* page's
bytes with a plausible PC.  Here each 4 KiB page gets one shift, chosen by
requiring its first method to start with a stack prologue; branch words are
then read only at that shift.  A raw all-shifts scan is also printed so the
false positive can be seen and explained.

Usage (from the repo root, after scripts/assemble_apk.sh and extraction):
    workspace/tools/venv/bin/python scripts/t55b_shader_global_init.py --selftest
    workspace/tools/venv/bin/python scripts/t55b_shader_global_init.py \
        --metadata workspace/a1/base/assets/bin/Data/Managed/Metadata/global-metadata.dat \
        --libunity workspace/a1/arm64/lib/arm64-v8a/libunity.so

Requires capstone and lief; nothing is written into the repo and no game file
is committed, patched, packed or executed.
"""
from __future__ import annotations

import argparse
import array
import bisect
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))
from elf_meta import LibUnity, Metadata  # noqa: E402

IL2CPP_VA = 0x450D0DC
IL2CPP_SIZE = 0xAB32554
PAGE = 0x1000
SHIFTS = (0, 0x10000, -0x10000, 0x20000, -0x20000, 0x30000, -0x30000)
TARGETS = {
    0x9962A00: "SceneSetting.InitShaderGlobalValue",
    0xB8136A4: "LookDevEnvConfig.InitShaderGlobalValue",
    0x9962DE0: "SceneSetting.SetDefaultBCGSParam",
    0xB815560: "LookDevEnvConfig.SetDefaultBCGSParam",
}
# One startup block, read at 0x9962c00..0x9962c54 (shift +0x10000 on page 0x9962000).
STARTUP_CALLS = (
    0xAAAA3CC, 0x9962DE0, 0x996310C, 0x998BC3C,
    0x99631EC, 0x9963354, 0x996353C,
)


def xored(page: int) -> bool:
    return ((page >> 12) & 0xF) in (0, 1, 2, 15)


def read_page(d: bytes, page: int, shift: int) -> bytes:
    off = page + shift
    if off < 0 or off + PAGE > len(d):
        return b""
    raw = d[off:off + PAGE]
    return bytes(b ^ 0x9E for b in raw) if xored(page) else raw


def prologue(md, word: bytes, va: int) -> bool:
    ins = next(md.disasm(word[:4], va), None)
    if ins is None:
        return False
    if ins.mnemonic == "sub" and ins.op_str.startswith("sp, sp, #"):
        return True
    if ins.mnemonic == "str" and ins.op_str.startswith("x30, [sp, #-"):
        return True
    return ins.mnemonic == "stp" and "sp" in ins.op_str


def method_table(meta: Metadata, uni: LibUnity):
    rows = []
    for rec in meta.iterations():
        o = meta.off("methods") + rec["row"] * 42
        declaring = struct.unpack_from("<i", meta.d, o + 20)[0]
        va = uni.reloc.method_va(rec["methodIndex"])
        if not va:
            continue
        if 0 <= declaring < meta.size("typeDefinitions") // 80:
            t = meta.type_def(declaring)
            name = f"{(t['namespace'] or '')}.{t['name']}.{rec['name']}"
        else:
            name = rec["name"]
        rows.append((va, name))
    rows.sort()
    return rows


def branch_target(word: int, pc: int) -> int | None:
    op = word >> 26
    if op not in (0b100101, 0b000101):       # bl, b (tail call)
        return None
    imm = word & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return pc + (imm << 2)


def page_shifts(d: bytes, md, rows) -> tuple[dict[int, int], list[tuple[int, int, str]]]:
    """One shift per page, pinned by the stack prologue of its first method."""
    first: dict[int, tuple[int, str]] = {}
    for va, name in rows:
        if IL2CPP_VA <= va < IL2CPP_VA + IL2CPP_SIZE:
            first.setdefault(va & ~0xFFF, (va, name))
    shifts: dict[int, int] = {}
    rejected: list[tuple[int, int, str]] = []
    for page, (va, name) in first.items():
        ok = []
        for k in SHIFTS:
            buf = read_page(d, page, k)
            if buf and prologue(md, buf[va - page:va - page + 4], va):
                ok.append(k)
        if len(ok) == 1:
            shifts[page] = ok[0]
        else:
            shifts[page] = 0
            rejected.append((page, len(ok), name))
    return shifts, rejected


def scan(d: bytes, md, shifts: dict[int, int], rows, targets) -> list[tuple[int, str, int, str]]:
    """Direct bl/tail-b callers, on prologue-validated pages only."""
    hits = []
    starts = [v for v, _ in rows]
    for page in range(IL2CPP_VA & ~0xFFF, IL2CPP_VA + IL2CPP_SIZE, PAGE):
        buf = read_page(d, page, shifts.get(page, 0))
        if len(buf) != PAGE:
            continue
        words = array.array("I")
        words.frombytes(buf)
        for j, word in enumerate(words):
            pc = page + 4 * j
            t = branch_target(word, pc)
            if t in targets:
                i = bisect.bisect_right(starts, pc) - 1
                owner = f"{rows[i][1]} + 0x{pc - rows[i][0]:x}" if i >= 0 else "?"
                hits.append((pc, owner, t, targets[t]))
    return hits


def scan_all_shifts(d: bytes, targets) -> list[tuple[int, int, str]]:
    """Diagnostic: the same words read at *every* shift (includes false positives)."""
    out = []
    for page in range(IL2CPP_VA & ~0xFFF, IL2CPP_VA + IL2CPP_SIZE, PAGE):
        for k in SHIFTS:
            buf = read_page(d, page, k)
            if len(buf) != PAGE:
                continue
            words = array.array("I")
            words.frombytes(buf)
            for j, word in enumerate(words):
                t = branch_target(word, page + 4 * j)
                if t in targets:
                    out.append((page + 4 * j, k, targets[t]))
    return out


def report(meta: Metadata, uni: LibUnity, libunity: Path):
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    d = libunity.read_bytes()
    rows = method_table(meta, uni)
    names = [v for v, _ in rows]
    by_va = dict(rows)
    shifts, rejected = page_shifts(d, md, rows)
    pages_with_methods = len(set(v & ~0xFFF for v in names))
    print(f"# {len(rows)} methods, {pages_with_methods} method-bearing il2cpp pages, "
          f"{len(rejected)} pages without a unique prologue shift (read at 0)")
    for va, label in TARGETS.items():
        print(f"# {label}: VA 0x{va:x} = {by_va.get(va, 'no metadata row')}")
    hits = scan(d, md, shifts, rows, TARGETS)
    print(f"# prologue-validated direct callers: {len(hits)}")
    for pc, owner, target, label in hits:
        print(f"  0x{pc:x} -> 0x{target:x} {label}  in {owner}")
    allhits = scan_all_shifts(d, TARGETS)
    print(f"# unvalidated all-shift words: {len(allhits)} (page-copy false positives included)")
    for pc, k, label in allhits:
        print(f"  0x{pc:x} shift {k:+} -> {label}")
    # The 0x9962c00 block is on page 0x9962000, whose pinned shift is +0x10000.
    shift = shifts.get(0x9962000, 0)
    base = 0x9962C00
    buf = read_page(d, base & ~0xFFF, shift)[(base & 0xFFF):(base & 0xFFF) + 0x60]
    calls = []
    for ins in md.disasm(buf, base):
        if ins.mnemonic in ("bl", "b"):
            calls.append(ins.operands[0].imm)
    print(f"# InitShaderGlobalValue tail block (page shift {shift:+#x}): "
          + " -> ".join(f"0x{c:x}" for c in calls))
    assert calls[:7] == list(STARTUP_CALLS), [hex(c) for c in calls]
    print("# order: Shader.SetGlobalTexture -> SetDefaultBCGSParam -> SetDefaultExposureParam"
          " -> CODPostEffectProfile.get_Default -> SetACESParam -> OnePassUniformToggle"
          " -> InitShaderKeywordMismatchTable")
    setter_hits = [h for h in hits if h[2] in (0xB815560, 0x9962DE0)]
    assert [h[0] for h in setter_hits] == [0x9962C1C], setter_hits
    init_hits = [h for h in hits if h[2] == 0x9962A00]
    assert [(h[0], h[1]) for h in init_hits] == [(0x66B3558, 'GameEngine.SystemSetting.Init + 0x294')], init_hits
    return 0


def selftest():
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    # E-0061 XOR must be undone before a prologue or a branch can be recognised.
    word = struct.pack("<I", 0xD10203FF)         # sub sp, sp, #0x30
    assert prologue(md, word, 0x9962A00)
    assert not prologue(md, bytes(b ^ 0x9E for b in word), 0x9962A00)
    assert branch_target(0x94000002, 0x66B3558) == 0x66B3560
    assert branch_target(0x14000047, 0x99628E4) == 0x9962A00
    assert branch_target(0xD61F0000, 0) is None  # br = indirect, not a caller
    print("selftest passed")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--metadata", default="workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat")
    ap.add_argument("--libunity", default="workspace/apk/x/lib/arm64-v8a/libunity.so")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    return report(Metadata(args.metadata), LibUnity(args.libunity), Path(args.libunity))


if __name__ == "__main__":
    sys.exit(main())
