#!/usr/bin/env python3
"""T-65: audit the corpus's *negative* results with sweeps that cannot silently stop.

Why this exists
---------------
Several colour-filter conclusions are absences: "no reader of `.rodata 0x3bdd38`"
(E-0166), "the Narkowicz literals occur nowhere in the binary" (E-0057, E-0077).
A handoff on the T-44 branch (PR #167, E-0306, closed unmerged) reported that a
default Capstone *linear* sweep over a whole section decoded **1,412 instructions
of ~5.2 M and returned a clean zero**: one undecodable byte ends the sweep and the
"not found" that follows never raises. This script re-tests those absences with
three methods that do not depend on sweep continuity:

  (1) a resynchronising sweep (advance 4 bytes on failure) over a fixed window,
      reported beside the naive sweep on the *same* window, so the trap is visible;
  (2) byte-exact `adrp`+`ldr` pairing: every `adrp` word is paired with a later
      `ldr` word that uses the same base register, and the effective VA is compared
      with the target set. This needs no disassembly at all;
  (3) byte-exact `movz`/`movk` immediate rebuilding, for constants that a compiler
      may build rather than load.

Every hit is attributed to a method through E-0043's pointer table
(`methodPointers` at VA `0xf4c9848`, rows from A-1.1's v23 method table, E-0086),
so "who reads this" is answerable without naming methods from a code index.

Positive controls (asserted by --selftest) keep the scans honest: the three
Rec.601 luma words E-0046 quotes must come back from `GetRuntimeKeyValue`, and the
`0.14`/`0.001` words E-0056 quotes must come back from the four `SetACESParam`
bodies. A scanner that silently fails cannot pass those.

Output is counts, VAs and at most a couple of instruction words per hit, so it is
safe to paste into an Evidence entry. The binaries stay in `workspace/` (rule 2):
nothing here writes a decoded file, patches, repacks or executes anything.

Deps: pip install lief capstone numpy   (lief only for E-0043's relocation table)
Usage:
    python3 scripts/il2cpp_sweep_audit.py --selftest
    python3 scripts/il2cpp_sweep_audit.py --targets
    python3 scripts/il2cpp_sweep_audit.py --imm
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
import zipfile
from bisect import bisect_right

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(ROOT, "workspace", "apk", "splits")
BASE_APK = os.path.join(SPLITS, "base.apk")
ARM_APK = os.path.join(SPLITS, "split_config.arm64_v8a.apk")
SO = os.path.join(SPLITS, "libunity.so")
META = os.path.join(SPLITS, "global-metadata.dat")

# il2cpp section: sh_addr == sh_offset in this build (E-0043's layout note).
BASE, SIZE = 0x450D0DC, 0xAB32554
XOR_PAGES = (0x0, 0x1, 0x2, 0xF)
XOR_WORD = 0x9E9E9E9E  # byte-wise 0x9E on all four lanes

# A-1.10's `il2cpp` target constants, with the entry that names each one.
TARGETS = {
    0x3BDD38: "1/2.2 encode (E-0166; float32 0x3EE8BA2F)",
    0x3BDD84: "ACES 0.14 (E-0056)",
    0x3BEB78: "ACES white-point 0.001 (E-0056)",
    0x3BD828: "Rec.601 red 0.299 (E-0046)",
    0x3BE64C: "Rec.601 green 0.587 (E-0046)",
    0x3BE360: "Rec.601 blue 0.114 (E-0046)",
    0x3BEB74: "neighbour of 0.001 (control)",
    0x31BE30: "ACES defaults group (E-0189)",
    0x31BE40: "ACES defaults group +16 (E-0189)",
    0x3118F0: "ConstrainValue lower bound (T-41, not chased here)",
}

def _f32(value: float) -> int:
    """The exact float32 bit pattern of a decimal literal (never hand-typed)."""
    return struct.unpack("<I", struct.pack("<f", value))[0]


F32 = {
    "2.51": _f32(2.51),
    "0.03": _f32(0.03),
    "2.43": _f32(2.43),
    "0.59": _f32(0.59),
    "0.14": _f32(0.14),
    "1/2.2": _f32(1 / 2.2),
    "0.001": _f32(0.001),
    "17.9285": _f32(17.9285),      # RuntimeData.Default() group, .rodata 0x31be30
    "0.214285": _f32(0.214285),
    "17.3571": _f32(17.3571),
    "4.21428": _f32(4.21428),
}


# Output-encoding constants: the sRGB piecewise pair plus plain 1/2.2 (E-0213,
# E-0224) and the ST2084 PQ five (E-0228). All are checked for a second copy.
TRANSFER = {
    "srgb_0.0031308": _f32(0.0031308),
    "srgb_1/2.4": _f32(1 / 2.4),
    "srgb_1.055": _f32(1.055),
    "srgb_12.92": _f32(12.92),
    "srgb_-0.055": _f32(-0.055),
    "plain_1/2.2": _f32(1 / 2.2),
    "pq_0.1593017578125": _f32(0.1593017578125),
    "pq_78.84375": _f32(78.84375),
    "pq_0.8359375": _f32(0.8359375),
    "pq_18.8515625": _f32(18.8515625),
    "pq_18.6875": _f32(18.6875),
}


# --------------------------------------------------------------------------- io
def ensure_inputs():
    if not (os.path.exists(SO) and os.path.exists(META)):
        if not (os.path.exists(BASE_APK) and os.path.exists(ARM_APK)):
            raise SystemExit("run scripts/assemble_apk.sh first (workspace/apk/splits)")
        for apk, member in ((BASE_APK, "assets/bin/Data/Managed/Metadata/global-metadata.dat"),
                            (ARM_APK, "lib/arm64-v8a/libunity.so")):
            with zipfile.ZipFile(apk) as z, z.open(member) as src, open(
                    os.path.join(SPLITS, os.path.basename(member)), "wb") as dst:
                dst.write(src.read())
    return SO, META


def load_section():
    """The `il2cpp` section as uint32 words with E-0061's page rule applied."""
    import numpy as np

    ensure_inputs()
    with open(SO, "rb") as fh:
        fh.seek(BASE)
        raw = fh.read(SIZE)
    if len(raw) != SIZE:
        raise SystemExit("libunity.so is shorter than the il2cpp section")
    words = np.frombuffer(raw, dtype="<u4").copy()
    # Page class is a property of the *VA*, and the section does not start on a page
    # boundary (BASE & 0xfff == 0xdc), so a per-chunk `i >> 10` would be 55 words out.
    # 55 words is ~0.3% of the section: enough to corrupt a handful of instructions
    # silently, which is the same failure mode this script exists to catch.
    chunk = 1 << 21  # 2 M words
    for start in range(0, words.size, chunk):
        n = min(chunk, words.size - start)
        va = BASE + 4 * (start + np.arange(n, dtype=np.int64))
        klass = (va >> 12) & 0xF
        mask = np.isin(klass, np.array(XOR_PAGES, dtype=np.int64))
        if mask.any():
            words[start:start + n][mask] ^= np.uint32(XOR_WORD)
    return words


# ------------------------------------------------------------- instruction bits
def adrp_target(w, pc):
    """(rd, page_va) for an `adrp`, else None. Decoded from the word, not a sweep."""
    if (w & 0x9F000000) != 0x90000000:
        return None
    rd = w & 0x1F
    immlo = (w >> 29) & 3
    immhi = (w >> 5) & 0x7FFFF
    imm = (immhi << 2) | immlo
    if imm & (1 << 20):
        imm -= 1 << 21
    return rd, ((pc & ~0xFFF) + (imm << 12)) & ((1 << 64) - 1)


# LDR/STR (immediate, SIMD&FP), unsigned offset: size 00=s, 01=d, 11=q.
LDR_FP = {0xBD400000: 4, 0xFD400000: 8, 0x3DC00000: 16}
# LDUR (unscaled, SIMD&FP): signed 9-bit byte offset.
LDUR_FP = {0xBC400000: 4, 0xFC400000: 8, 0x3CC00000: 16}
# LDP (SIMD&FP) loads two registers from one base.
LDP_FP = {0x2D400000: 4, 0x6D400000: 8, 0xAD400000: 16}
ADD_IMM = 0x91000000  # ADD Xd, Xn, #imm12{, lsl #12}


def ldr_simm(w):
    """(rt, rn, byte_offset) for a `ldr s/d/q, [xn, #uimm]` (unsigned offset)."""
    key = w & 0xFFC00000
    if key in LDR_FP:
        return w & 0x1F, (w >> 5) & 0x1F, ((w >> 10) & 0xFFF) * LDR_FP[key]
    return None


def ldur_simm(w):
    key = w & 0xFFC00000
    if key in LDUR_FP:
        off = (w >> 12) & 0x1FF
        if off & 0x100:
            off -= 0x200
        return w & 0x1F, (w >> 5) & 0x1F, off
    return None


def ldp_simm(w):
    key = w & 0xFFC00000
    if key in LDP_FP:
        return w & 0x1F, (w >> 5) & 0x1F, ((w >> 15) & 0x7F) * LDP_FP[key]
    return None


def add_imm(w):
    """(rd, rn, value) for `add xd, xn, #imm12{, lsl #12}`."""
    if (w & 0xFF800000) == ADD_IMM:
        rd, rn = w & 0x1F, (w >> 5) & 0x1F
        imm = (w >> 10) & 0xFFF
        if (w >> 22) & 1:
            imm <<= 12
        return rd, rn, imm
    return None


def movz(w):
    if (w & 0x7F800000) in (0x52800000, 0xD2800000):
        return w & 0x1F, (w >> 5) & 0xFFFF, (w >> 21) & 3, bool(w >> 31)
    return None


def movk(w):
    if (w & 0x7F800000) in (0x72800000, 0xF2800000):
        return w & 0x1F, (w >> 5) & 0xFFFF, (w >> 21) & 3, bool(w >> 31)
    return None


def is_bl(w):
    return (w & 0xFC000000) == 0x94000000


def bl_target(w, pc):
    imm = w & 0x3FFFFFF
    if imm & (1 << 25):
        imm -= 1 << 26
    return (pc + (imm << 2)) & ((1 << 64) - 1)


# ------------------------------------------------------------------- sweeps
def sweep(words, window_bytes, resync):
    """Capstone sweep over the first `window_bytes` of the section.

    resync=False reproduces the trap: the first undecodable word ends the sweep.
    resync=True advances 4 bytes and continues. Returns (decoded, undecodable).
    """
    import capstone

    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    limit = min(window_bytes, words.size * 4) // 4
    i, decoded, bad = 0, 0, 0
    while i < limit:
        pc = BASE + 4 * i
        got = 0
        for _ in md.disasm(words[i:i + 16].tobytes(), pc):
            got += 1
        if got:
            decoded += got
            i += got
        else:
            bad += 1
            if not resync:
                break
            i += 1
    return decoded, bad


# ------------------------------------------------------- byte-exact scanners
def _adrp_table(words):
    """(positions, per-register position lists, per-position page) for every `adrp`."""
    import numpy as np

    apos = np.nonzero((words & 0x9F000000) == 0x90000000)[0]
    w = words[apos].astype(np.uint64)
    immlo = (w >> 29) & 3
    immhi = (w >> 5) & 0x7FFFF
    imm = ((immhi << 2) | immlo).astype(np.int64)
    imm = np.where(imm & (1 << 20), imm - (1 << 21), imm)
    pc = (BASE + 4 * apos.astype(np.int64))
    page = (pc & ~0xFFF) + (imm << 12)
    rd = (words[apos] & 0x1F).astype(np.uint8)
    per_reg = [apos[rd == r] for r in range(32)]
    return apos, per_reg, dict(zip(apos.tolist(), page.tolist()))


def _nearest(table, reg, pos, window=64):
    """Position of the nearest `adrp` for `reg` at or before `pos`, within `window`."""
    import numpy as np

    _, per_reg, _ = table
    arr = per_reg[reg]
    if arr.size == 0:
        return None
    i = int(np.searchsorted(arr, pos)) - 1
    if i < 0:
        return None
    p = int(arr[i])
    return p if pos - p <= window else None


def find_pairs(words, target_vas, window=64):
    """Every load whose address resolves to one of `target_vas`.

    Resolution is "nearest preceding `adrp` for the same base register, optionally
    through one `add` immediate". The *nearest* definition wins, so one load can
    never be credited to two different addresses (the bug a naive lookahead has).
    Loads are prefiltered by their byte offset: a load can only reach a target if
    its offset equals `target - page` for some page the code actually forms, and a
    load offsets is at most 16380, so the candidate offset set is tiny.
    """
    import numpy as np

    table = _adrp_table(words)
    pages = sorted(set(table[2].values()))
    targets = list(target_vas)

    # Candidate (page, offset) pairs that can land on a target.
    cand_off = set()
    for t in targets:
        for p in pages:
            d = t - p
            if -512 <= d < 0x4000:
                cand_off.add(d)
    cand_off = np.array(sorted(cand_off), dtype=np.int64)
    if cand_off.size == 0:
        return []

    n = words.size
    hits = []
    kinds = [(0xBD400000, 4, "u"), (0xFD400000, 8, "u"), (0x3DC00000, 16, "u"),
             (0xBC400000, 4, "s"), (0xFC400000, 8, "s"), (0x3CC00000, 16, "s"),
             (0x2D400000, 4, "p"), (0x6D400000, 8, "p"), (0xAD400000, 16, "p")]
    for key, size, form in kinds:
        pos = np.nonzero((words & 0xFFC00000) == key)[0]
        if pos.size == 0:
            continue
        w = words[pos].astype(np.int64)
        rn = (w >> 5) & 0x1F
        if form == "u":
            off = ((w >> 10) & 0xFFF) * size
        elif form == "s":
            off = (w >> 12) & 0x1FF
            off = np.where(off & 0x100, off - 0x200, off)
        else:
            off = ((w >> 15) & 0x7F) * size
        keep = np.isin(off, cand_off)
        for j, r, o in zip(pos[keep].tolist(), rn[keep].tolist(), off[keep].tolist()):
            base_val = None
            a = _nearest(table, r, j, window)
            if a is not None:
                base_val = table[2][a]
            # one `add Xd, Xn, #imm` between the adrp and the load
            for k in range(1, 9):
                if j - k < 0:
                    break
                ad = add_imm(int(words[j - k]))
                if ad and ad[0] == r:
                    src = _nearest(table, ad[1], j - k, window)
                    if src is not None:
                        base_val = table[2][src] + ad[2]
                    break
            if base_val is None:
                continue
            va = base_val + o
            if va in target_vas:
                hits.append((BASE + 4 * j, va, int(words[j]), None))
    hits.sort()
    return hits


def find_immediates(words, wanted, span=8):
    """Every movz/movk run that builds one of `wanted` (32-bit float bit patterns)."""
    import numpy as np

    mz = (((words & 0x7F800000) == 0x52800000) |
          ((words & 0x7F800000) == 0xD2800000))
    pos = np.nonzero(mz)[0]
    want = set(wanted)
    hits = []
    for i0 in pos:
        i0 = int(i0)
        reg = None
        value = 0
        for j in range(i0, min(i0 + span, words.size)):
            w = int(words[j])
            z = movz(w)
            if z and (reg is None or z[0] == reg):
                reg, imm, hw, sf = z
                value = imm << (16 * hw)
                if (value & 0xFFFFFFFF) in want:
                    hits.append((BASE + 4 * i0, value & 0xFFFFFFFF, j - i0 + 1))
                continue
            k = movk(w)
            if k and reg is not None and k[0] == reg:
                hw = k[2]
                value = (value & ~(0xFFFF << (16 * hw))) | (k[1] << (16 * hw))
                if (value & 0xFFFFFFFF) in want:
                    hits.append((BASE + 4 * i0, value & 0xFFFFFFFF, j - i0 + 1))
                continue
            break
    return hits


# ------------------------------------------------------------------ attribution
class MethodMap:
    """VA -> method name, from E-0043's pointer table and A-1.1's method rows."""

    def __init__(self, meta_path=META, lib=SO):
        sys.path.insert(0, os.path.join(ROOT, "tools", "coi"))
        from elf_meta import Metadata, LibUnity

        meta = Metadata(meta_path)
        uni = LibUnity(lib)
        rows = []
        for rec in meta.iterations():
            va = uni.reloc.method_va(rec["methodIndex"])
            if va:
                rows.append((va, rec["name"] or "?"))
        rows.sort()
        self.vas = [va for va, _ in rows]
        self.names = [name for _, name in rows]

    def at(self, va, span=0x4000):
        """The method whose first VA is the closest one at or below `va`."""
        i = bisect_right(self.vas, va) - 1
        if i < 0:
            return None
        start = self.vas[i]
        nxt = self.vas[i + 1] if i + 1 < len(self.vas) else 1 << 62
        if va - start > span or va >= nxt:
            return f"{self.names[i]}?+0x{va - start:x}"
        return self.names[i]


# ---------------------------------------------------------------------- reports
def report_pairs(words, mm, targets=None, label=""):
    targets = TARGETS if targets is None else targets
    hits = find_pairs(words, set(targets))
    by_target = {}
    for pc, va, aw, lw in hits:
        by_target.setdefault(va, []).append((pc, aw, lw))
    print(f"== adrp+ldr readers {label}")
    for va in sorted(targets):
        got = by_target.get(va, [])
        print(f"  {va:#08x}  {targets[va]:48s}  readers={len(got)}")
        for pc, aw, lw in got[:12]:
            who = mm.at(pc) if mm else "?"
            print(f"      {pc:#x}  ldr from {va:#x}  -> {who}")
        if len(got) > 12:
            print(f"      … {len(got) - 12} more")
    return by_target


def report_immediates(words, wanted=None, mm=None):
    wanted = F32 if wanted is None else wanted
    hits = find_immediates(words, set(wanted.values()))
    by_val = {}
    for pc, value, nwords in hits:
        by_val.setdefault(value, []).append((pc, nwords))
    print("== movz/movk immediates")
    for name, bits in sorted(wanted.items(), key=lambda kv: kv[1]):
        got = by_val.get(bits, [])
        where = ""
        if got and mm:
            where = " | ".join(sorted({(mm.at(pc) or "?") for pc, _ in got})[:4])
        print(f"  {name:10s} {bits:#010x}  builds={len(got)}  {where}")
    return by_val


def cmd_targets(args):
    words = load_section()
    mm = MethodMap()
    report_pairs(words, mm)


def load_file_words():
    """Every 4-aligned word of `libunity.so`, raw: covers the native code too."""
    import numpy as np

    ensure_inputs()
    with open(SO, "rb") as fh:
        data = np.fromfile(fh, dtype="<u4")
    return data


def cmd_imm(args):
    """`movz`/`movk` rebuild scan over the native .text *and* the managed section.

    Instruction encodings are always 4-aligned, so an aligned sweep is complete for
    this question (unlike the word search, which needs all four phases).
    """
    mm = MethodMap()
    native = load_file_words()
    print("== movz/movk immediates, native .text (raw, whole file)")
    report_immediates(native, None, mm)
    decoded = load_section()
    print("== movz/movk immediates, managed il2cpp section (E-0061 rule applied)")
    report_immediates(decoded, None, mm)


def cmd_switch(args):
    words = load_section()
    win = args.window
    naive, _ = sweep(words, win, resync=False)
    resync, bad = sweep(words, win, resync=True)
    print(f"== {args.window_name} window {win:#x} bytes")
    print(f"  naive  sweep: {naive} instructions decoded, stops at the first undecodable word")
    print(f"  resync sweep: {resync} instructions decoded, {bad} undecodable words skipped")


def cmd_selftest(args):
    words = load_section()
    win = 0x800000
    naive, _ = sweep(words, win, resync=False)
    resync, bad = sweep(words, win, resync=True)
    print(f"naive={naive} resync={resync} bad_words={bad} window={win:#x}")
    assert naive < 2000, f"the trap did not reproduce: naive decoded {naive}"
    assert resync > 100 * max(naive, 1), "resync did not beat naive"

    # Regression guard for the page-boundary bug: with `i >> 10` page classes the
    # section is 55 words out at every boundary and this call site is XOR-corrupted.
    i = (0xE7B3040 - BASE) // 4
    w = int(words[i])
    assert (w & 0xFC000000) == 0x94000000, f"0xe7b3040 is not a `bl`: {w:#x}"
    assert bl_target(w, 0xE7B3040) == 0xBBB17D8, "page-boundary decode is wrong"

    mm = MethodMap()
    hits = find_pairs(words, {0x3BD828, 0x3BE64C, 0x3BE360})
    found = {}
    for pc, va, _, _ in hits:
        found.setdefault(va, set()).add(mm.at(pc))
    print("rec601 readers:", {hex(k): sorted(v) for k, v in found.items()})
    for va in (0x3BD828, 0x3BE64C, 0x3BE360):
        assert va in found, f"positive control failed: no reader of {va:#x} (E-0046)"
        assert any(n and "GetRuntimeKeyValue" in n for n in found[va]), \
            f"positive control failed: {va:#x} readers are {found[va]}"

    aces = find_pairs(words, {0x3BDD84})
    names = {mm.at(pc) for pc, _, _, _ in aces}
    print("0.14 readers:", len(aces), sorted(n for n in names if n))
    assert len(aces) == 4, f"expected exactly four 0.14 readers (E-0056), got {len(aces)}"
    assert names == {"SetACESParam"}, f"0.14 readers are {names}"

    imm = find_immediates(words, {F32[k] for k in ("2.51", "0.03", "2.43", "0.59", "0.14")})
    print("narkowicz/0.14 immediate builds:", len(imm))
    assert not [h for h in imm if h[1] in (F32["2.51"], F32["2.43"], F32["0.59"], F32["0.14"])], \
        "an ACES coefficient was built as an immediate"

    # E-0180's two published call sites of ApplyPlanProfileCode: the caller scan must
    # find exactly those two, or it is under-decoding.
    import numpy as np
    pos = np.nonzero((words & 0xFC000000) == 0x94000000)[0]
    sites = [BASE + 4 * int(i) for i in pos.tolist()
             if bl_target(int(words[i]), BASE + 4 * i) == 0xBBB17D8]
    ok, bad = verify_with_capstone(words, find_pairs(words, {0x3BD828, 0x3BE64C, 0x3BE360, 0x3BDD84}))
    print(f"capstone second view: {len(ok)} verified, {len(bad)} failed", [hex(b) for b in bad])
    assert not bad, "the scanner and Capstone disagree on a reader"
    print("ApplyPlanProfileCode call sites:", [hex(x) for x in sites])
    assert sites == [0xE69D8E0, 0xE7B3040], f"caller scan disagrees with E-0180: {sites}"
    print("selftest OK")


def verify_with_capstone(words, hits, window=8):
    """Second view: re-derive each hit with Capstone's own decode of the same words.

    The byte-exact scanner pairs an `adrp` with a load by hand. This walks the
    instructions before each hit with Capstone and checks that the hit's last
    instruction is a load whose base register still holds an `adrp` page plus its own
    displacement — a decode that shares no bit-manipulation with the scanner.
    Returns (verified, failed) lists of PCs.
    """
    import capstone
    from capstone.arm64 import ARM64_OP_MEM

    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    ok, bad = [], []
    for pc, va, _, _ in hits:
        start = pc - 4 * window
        regs = {}
        hit_va = None
        for ins in md.disasm(words[(start - BASE) // 4:(pc - BASE) // 4 + 1].tobytes(), start):
            if ins.mnemonic == "adrp":
                regs[ins.operands[0].reg] = ins.operands[1].imm
                continue
            for op in ins.operands:
                if op.type == ARM64_OP_MEM:
                    eff = regs.get(op.mem.base, 0) + op.mem.disp
                    if ins.address == pc:
                        hit_va = eff
                    regs[op.mem.base] = eff
        (ok if hit_va == va else bad).append(pc)
    return ok, bad


CODE_RE = rb"(?<![0-9_])[-+]?\d{1,4}(?:_[-+]?\d{1,4}){21}(?![0-9_])"


def cmd_literals(args):
    """Does a 22-integer share-code string ship anywhere in A-1.9 or A-1.10?

    Tests E-0076/E-0164 ("the game ships no such code") byte-exactly over both whole
    files and over the metadata literal table, and reports the literal census figure
    E-0250 quotes so a reader can see both come from the same table.
    """
    import re

    sys.path.insert(0, os.path.join(ROOT, "tools", "coi"))
    from elf_meta import Metadata

    pat = re.compile(CODE_RE)
    for label, path in (("libunity.so", SO), ("global-metadata.dat", META)):
        with open(path, "rb") as f:
            data = f.read()
        hits = [m.group().decode() for m in pat.finditer(data)]
        print(f"  {label:22s} {len(data):>10d} bytes  matches={len(hits)}")
        for h in hits[:10]:
            print("      ", h)

    meta = Metadata(META)
    n = meta.size("stringLiteralEntry") // 8
    anchored = re.compile(r"^[-+]?\d+(_[-+]?\d+){21}$")
    codes, deep = [], []
    for i in range(n):
        lit = meta.literal(i)
        if not lit:
            continue
        if anchored.match(lit.strip()):
            codes.append(lit)
        if lit.count("_") >= 20:
            deep.append((i, lit))
    print(f"  literal table          {n:>10d} rows   22-int matches={len(codes)}  rows with 20+ underscores={len(deep)}")
    for i, lit in deep[:5]:
        print(f"       [{i}] {lit[:80]!r}")
    return 0


def cmd_census(args):
    """Caller census for a method-name regex: every method's `bl` and `b` site count.

    Answers "which colour-filter methods have no direct caller" as a set rather than one
    VA at a time, so an absence claim cannot be made about one method while its
    neighbours were never checked.
    """
    import re
    import numpy as np

    words = load_section()
    mm = MethodMap()
    pat = re.compile(args.census, re.I)
    names = mm.names
    rows = sorted({(va, n) for va, n in zip(mm.vas, names) if n and pat.search(n)})
    targets = {va for va, _ in rows}
    counts = {va: [0, 0] for va in targets}
    for slot, opcode in enumerate((0x94000000, 0x14000000)):
        pos = np.nonzero((words & 0xFC000000) == opcode)[0]
        for i in pos.tolist():
            tgt = bl_target(int(words[i]), BASE + 4 * i)
            if tgt in counts:
                counts[tgt][slot] += 1
    print(f"== caller census for /{args.census}/: {len(rows)} methods")
    print(f"{'VA':>12}  {'bl':>4} {'b':>4}  method")
    for va, n in rows:
        if args.zero_only and (counts[va][0] or counts[va][1]):
            continue
        print(f"{va:#12x}  {counts[va][0]:4d} {counts[va][1]:4d}  {n}")
    silent = sum(1 for va in targets if not any(counts[va]))
    print(f"# {silent}/{len(targets)} have no direct `bl` and no tail `b`")


def cmd_words(args):
    """Byte-exact float32 word search over the whole `libunity.so` (no disassembly).

    VA == file offset in this build (E-0204's layout note for A-1), so a hit offset
    is also the constant's VA. Four passes, one per byte-phase, so an unaligned
    store cannot hide a constant.
    """
    import numpy as np

    ensure_inputs()
    if args.set == "f32":
        wanted = F32
    elif args.set == "transfer":
        wanted = TRANSFER
    else:
        wanted = {k: int(v, 0) for k, v in (kv.split("=") for kv in args.set.split(","))}
    with open(SO, "rb") as fh:
        data = np.fromfile(fh, dtype=np.uint8)
    print(f"== byte-exact 4-byte word search, {data.size} bytes (VA == file offset)")
    for name, bits in sorted(wanted.items(), key=lambda kv: kv[1]):
        pat = np.frombuffer(struct.pack("<I", bits), dtype=np.uint8)
        total, first = 0, None
        for phase in range(4):
            n = (data.size - phase) // 4
            if n <= 0:
                continue
            view = data[phase:phase + 4 * n].reshape(n, 4)
            hit = np.nonzero((view == pat).all(axis=1))[0]
            total += hit.size
            if hit.size and first is None:
                first = phase + 4 * int(hit[0])
        print(f"  {name:10s} {bits:#010x}  occurrences={total:5d}  first_offset={('0x%x' % first) if first is not None else '-'}")


def cmd_bl(args):
    """Byte-exact caller scan: `bl` (direct call) and `b` (tail call) separately.

    A `bl`-only scan misses tail calls, and a "no direct caller" note in the corpus
    is weaker than it sounds for that reason. Reporting the two forms apart keeps
    the distinction visible.
    """
    import numpy as np

    words = load_section()
    mm = MethodMap()
    targets = {int(v, 0) for v in args.va}
    forms = (("bl", 0x94000000), ("b ", 0x14000000))
    print(f"== caller scan over il2cpp ({words.size} words)")
    out = {}
    for label, opcode in forms:
        pos = np.nonzero((words & 0xFC000000) == opcode)[0]
        hits = {t: [] for t in targets}
        for i in pos.tolist():
            tgt = bl_target(int(words[i]), BASE + 4 * i)
            if tgt in hits:
                hits[tgt].append(BASE + 4 * i)
        print(f"  {label}: {pos.size} sites")
        for t in sorted(targets):
            got = hits[t]
            print(f"    {t:#x}  {label} sites={len(got)}")
            for pc in got[:24]:
                print(f"        {pc:#x}  in {mm.at(pc)}")
        out[label] = hits
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="sweep trap + positive controls")
    ap.add_argument("--targets", action="store_true", help="adrp+ldr readers of the grade's constants")
    ap.add_argument("--imm", action="store_true", help="movz/movk immediate builds")
    ap.add_argument("--words", action="store_true", help="byte-exact float32 word search in libunity.so")
    ap.add_argument("--literals", action="store_true",
                    help="byte-exact search for a 22-integer share-code string in both artifacts")
    ap.add_argument("--census", metavar="REGEX",
                    help="caller census (bl/b counts) for every method name matching REGEX")
    ap.add_argument("--zero-only", action="store_true", help="census: print only methods with no caller")
    ap.add_argument("--set", default="f32",
                    help='f32 (default), transfer, or "name=0xXXXXXXXX,name2=0xXXXXXXXX"')
    ap.add_argument("--bl", action="store_true", help="direct `bl` call sites of --va targets")
    ap.add_argument("--va", nargs="+", default=[],
                    help="target VAs for --bl")
    ap.add_argument("--window", type=lambda s: int(s, 0), default=0x800000)
    ap.add_argument("--window-name", default="first")
    args = ap.parse_args(argv)
    if args.selftest:
        return cmd_selftest(args)
    if args.imm:
        return cmd_imm(args)
    if args.literals:
        return cmd_literals(args)
    if args.census:
        return cmd_census(args)
    if args.words:
        return cmd_words(args)
    if args.bl:
        return cmd_bl(args)
    if args.targets:
        return cmd_targets(args)
    return cmd_switch(args)


if __name__ == "__main__":
    main()
