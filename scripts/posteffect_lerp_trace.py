#!/usr/bin/env python3
"""Reproduce the T-47 findings: who advances the profile-lerp fraction behind
`CODPostEffectChain+0xe0`, and whether a frame can be graded mid-blend.

Usage (inside the repo, after `scripts/assemble_apk.sh` without `--packs`):

    python3 -m venv workspace/tools/venv && workspace/tools/venv/bin/pip install lief capstone
    workspace/tools/venv/bin/python scripts/posteffect_lerp_trace.py --selftest
    workspace/tools/venv/bin/python scripts/posteffect_lerp_trace.py --markdown

Each check exists because a hand read got it wrong or could not settle it:

 1. `GetBCGS` (`0x9a16714`) reads `s1 = [[this+0xe0]+0x10]` and compares it with `1.0`:
    `b.lt` leaves for `get_LerpProfile` (`0x998bd18`, the shared live profile), the
    fall-through loads `[[this+0xe0]+0x18]` (the *target*), and a null lerp object loads
    `[this+0xd0]`. So the fraction's polarity decides whether a partial blend hands the
    grade the shared live profile or the target.
 2. `ApplyPostEffectProfile` (`0x9a16a9c`) stores nothing at displacement `0x10` at all, so
    switching Graphic Style or applying a share code never starts (or stops) a ramp; it
    copies the live profile into `get_LerpProfile()` and sets `TargetProfile`.
 3. The fraction is advanced in one place: the post-effect-style/trigger-zone component's
    own code. `Update` (`0x9904c00`) computes `t = clamp01([this+0x78] + deltaTime/[cfg+0x14])`
    on the entering branch and `[this+0x78] - deltaTime/[cfg+0x14]` on the leaving one, then
    calls its `Lerp` (`0x99053f4`), which publishes `t` at `<profile>+0xe0+0x10` (`0x9905a4c`)
    and calls `DoLerp` (`0x99061dc`).
 4. `DoLerp` calls `BCGSColorGradingSetting.Lerp(dst = get_LerpProfile()->[+0x20], a, b, t)`
    once per frame (`0x9906858`), i.e. the blend is over the raw colour keys, not over the
    four uploaded uniforms.

Method: LIEF for the relocation table, Capstone for instructions, `tools/coi/elf_meta.py`
for E-0061's page rule. Cross-references are decoded from real `bl` encodings over the
whole de-XORed `il2cpp` section, not from a byte pattern. The script prints addresses,
mnemonics and float constants only; binaries stay in the git-ignored `workspace/` (rule 2).
Nothing is patched, executed, repacked or uploaded.
"""

from __future__ import annotations

import argparse
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tools", "coi"))

SPLITS = os.path.join(ROOT, "workspace", "apk", "splits")
X = os.path.join(ROOT, "workspace", "apk", "x")
SO = os.path.join(X, "lib", "arm64-v8a", "libunity.so")
META = os.path.join(X, "assets", "bin", "Data", "Managed", "Metadata", "global-metadata.dat")

SECTION_VA, SECTION_SIZE = 0x450D0DC, 0xAB32554   # the `il2cpp` section (E-0043)

GET_BCGS = 0x9A16714                 # CODPostEffectChain.GetBCGS
GET_LERP_PROFILE = 0x998BD18         # get_LerpProfile: the shared live profile
APPLY_PROFILE = 0x9A16A9C            # CODPostEffectChain.ApplyPostEffectProfile
COMPONENT_UPDATE = 0x9904C00         # advances the fraction both ways, then publishes
COMPONENT_LERP = 0x99053F4           # publishes the fraction and calls DoLerp
DO_LERP = 0x99061DC                  # blends the colour keys each frame
BCGS_LERP = 0x99837D4                # BCGSColorGradingSetting.Lerp


def extract():
    if os.path.exists(SO) and os.path.exists(META):
        return
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    with zipfile.ZipFile(os.path.join(SPLITS, "split_config.arm64_v8a.apk")) as z:
        z.extract("lib/arm64-v8a/libunity.so", X)
    with zipfile.ZipFile(os.path.join(SPLITS, "base.apk")) as z:
        z.extract("assets/bin/Data/Managed/Metadata/global-metadata.dat", X)


def load():
    extract()
    from elf_meta import LibUnity
    return LibUnity(SO)


def insns(uni, va, length):
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    return list(md.disasm(uni.read(va, length), va))


def bl_targets(uni, va, length):
    """(site, target) for every direct `bl` inside [va, va+length)."""
    out = []
    for ins in insns(uni, va, length):
        if ins.mnemonic != "bl":
            continue
        for op in ins.operands:
            if op.type == 1:  # ARM64_OP_IMM
                out.append((ins.address, op.imm))
    return out


def callers(uni, targets):
    """Every direct `bl` to each target VA, over the whole de-XORed section (E-0061)."""
    import numpy as np
    hits = {t: [] for t in targets}
    chunk = 4 << 20
    for base in range(SECTION_VA, SECTION_VA + SECTION_SIZE, chunk):
        n = min(chunk, (SECTION_VA + SECTION_SIZE) - base)
        buf = bytearray(uni.d[base:base + n])
        for page in range(base & ~0xFFF, base + n, 0x1000):
            if ((page >> 12) & 0xF) in (0, 1, 2, 15):
                a, b = max(page, base) - base, min(page + 0x1000, base + n) - base
                buf[a:b] = bytes(x ^ 0x9E for x in buf[a:b])
        words = np.frombuffer(bytes(buf), dtype="<u4")
        pos = np.nonzero(((words >> 26) & 0x3F) == 0b100101)[0].astype(np.int64)
        if not len(pos):
            continue
        imm = (words[pos] & 0x03FFFFFF).astype(np.int64)
        imm = np.where(imm >= 0x02000000, imm - 0x04000000, imm)
        tgt = base + pos * 4 + imm * 4
        for t in targets:
            for s in pos[tgt == t]:
                hits[t].append(int(base + int(s) * 4))
    return hits


def stores_at(uni, va, length, disps=(0x10,), floats_only=True):
    import capstone
    from capstone.arm64 import ARM64_OP_MEM
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    out = []
    for ins in md.disasm(uni.read(va, length), va):
        if not ins.mnemonic.startswith("str") and not ins.mnemonic.startswith("stp"):
            continue
        if floats_only and not ins.op_str.startswith("s"):
            continue
        for op in ins.operands:
            if op.type == ARM64_OP_MEM and op.mem.disp in disps:
                if "[sp" in ins.op_str or "[x29" in ins.op_str:  # a stack slot, not a field
                    continue
                out.append((ins.address, ins.mnemonic, ins.op_str))
    return out


def owner_map(uni):
    import bisect
    from elf_meta import Metadata
    meta = Metadata(META)
    rows = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va:
            rows.append((va, rec["name"]))
    rows.sort()
    return rows, [r[0] for r in rows]


def owner(rows, vas, va):
    import bisect
    i = bisect.bisect_right(vas, va) - 1
    return (rows[i][1], rows[i][0]) if i >= 0 else ("?", 0)


def selftest(uni):
    rows, vas = owner_map(uni)
    for va, want in ((GET_BCGS, "GetBCGS"), (APPLY_PROFILE, "ApplyPostEffectProfile"),
                     (COMPONENT_UPDATE, "Update"), (COMPONENT_LERP, "Lerp"),
                     (DO_LERP, "DoLerp"), (BCGS_LERP, "Lerp"),
                     (GET_LERP_PROFILE, "get_LerpProfile")):
        name, start = owner(rows, vas, va)
        assert start == va and name == want, f"{va:#x}: expected {want}, got {name} at {start:#x}"
        print(f"selftest: {va:#x} -> {name}")

    # 1. GetBCGS's branch on the fraction.
    branch = [i for i in insns(uni, GET_BCGS, 0x60)
              if i.mnemonic == "b.lt" or (i.mnemonic == "ldr" and "#0x18]" in i.op_str)]
    assert any(i.mnemonic == "b.lt" and i.op_str.endswith("0x9a16824") for i in branch), branch
    print("selftest: GetBCGS b.lt -> 0x9a16824 (get_LerpProfile) while t < 1")

    # 2. ApplyPostEffectProfile must not write the fraction.
    writes = stores_at(uni, APPLY_PROFILE, 0x270, (0x10,), floats_only=False)
    assert writes == [], writes
    print("selftest: ApplyPostEffectProfile stores nothing at +0x10")

    # 3. The one float store at +0x10 in the component's Lerp.
    w = stores_at(uni, COMPONENT_LERP, 0x660, (0x10,))
    assert [x[0] for x in w] == [0x9905A4C], w
    print("selftest: the component's Lerp publishes the fraction at 0x9905a4c")

    # 4. Both directions of the ramp live in Update.
    mnem = {i.mnemonic for i in insns(uni, COMPONENT_UPDATE, 0x800)}
    assert "fadd" in mnem and "fsub" in mnem, mnem
    print("selftest: Update contains both fadd and fsub over deltaTime/[cfg+0x14]")

    hits = callers(uni, [APPLY_PROFILE, DO_LERP, BCGS_LERP])
    print(f"selftest: callers -> ApplyPostEffectProfile {len(hits[APPLY_PROFILE])}, "
          f"DoLerp {len(hits[DO_LERP])}, BCGS.Lerp {len(hits[BCGS_LERP])}")
    print("selftest: OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--markdown", action="store_true", help="print an Evidence-ready excerpt block")
    args = ap.parse_args()
    uni = load()
    if args.selftest:
        selftest(uni)
        return

    rows, vas = owner_map(uni)
    excerpt = []

    def show(va, length, lo=None, hi=None, keep=None, indent="  "):
        for i in insns(uni, va, length):
            if lo is not None and not (lo <= i.address <= hi):
                continue
            if keep and not keep(i):
                continue
            line = f"0x{i.address:x}  {i.mnemonic:8s} {i.op_str}"
            print(indent + line)
            excerpt.append(line)

    print("== 1. GetBCGS: the fraction at [[this+0xe0]+0x10] picks the profile")
    show(GET_BCGS, 0x160, 0x9A16740, 0x9A16764,
         keep=lambda i: i.mnemonic in ("ldr", "fmov", "fcmp", "b.lt", "b", "cbz"))

    print("\n== 2. ApplyPostEffectProfile: copies the live profile, sets the target, no fraction")
    for site, tgt in bl_targets(uni, APPLY_PROFILE, 0x270):
        if tgt in (GET_LERP_PROFILE, 0x98FD13C, 0x998BEA0, 0x9904A60):
            line = (f"0x{site:x}  bl 0x{tgt:x}  {owner(rows, vas, tgt)[0]}")
            print("  " + line)
            excerpt.append(line)

    print("\n== 3. the ramp: Update advances it, the component's Lerp publishes it")
    show(COMPONENT_UPDATE, 0x800, 0x9904E60, 0x9904EB0)
    show(COMPONENT_UPDATE, 0x800, 0x9905344, 0x9905388)
    show(COMPONENT_LERP, 0x660, 0x9905A4C, 0x9905A50,
         keep=lambda i: i.mnemonic in ("str", "ldp", "ret"))

    print("\n== 4. DoLerp blends the keys and calls BCGS.Lerp once per frame")
    for site, tgt in bl_targets(uni, DO_LERP, 0x800):
        if tgt in (BCGS_LERP, GET_LERP_PROFILE):
            line = f"0x{site:x}  bl 0x{tgt:x}  {owner(rows, vas, tgt)[0]}"
            print("  " + line)
            excerpt.append(line)

    print("\n== 5. cross-references")
    hits = callers(uni, [APPLY_PROFILE, DO_LERP, BCGS_LERP, GET_LERP_PROFILE])
    for t, sites in hits.items():
        print(f"  {t:#x} {owner(rows, vas, t)[0]}: {len(sites)} direct callers")
        for s in sorted(sites)[:14]:
            print(f"    bl {s:#x}  ({owner(rows, vas, s)[0]})")

    if args.markdown:
        # The excerpt for Evidence.md stays inside the 15-line rule and keeps the lines a
        # reader needs to re-derive the claim: the branch, the store, and the two directions.
        wanted = ("0x9a16740", "0x9a16744", "0x9a16748", "0x9a1674c", "0x9a16750",
                  "0x9a16754", "0x9a16758", "0x9904e60", "0x9904e64", "0x9904e8c",
                  "0x9904e9c", "0x9904eb0", "0x9905368", "0x9905374", "0x9905a4c")
        by_addr = {line.split()[0]: line for line in excerpt}
        print("\n```")
        for a in wanted:
            if a in by_addr:
                print(by_addr[a])
        print("```")


if __name__ == "__main__":
    main()
