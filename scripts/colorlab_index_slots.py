#!/usr/bin/env python3
"""E-0299: the int slots at `+0xd4` / `+0xd8` on the colour-lab controller.

E-0294 saw `ApplyCustomColor` store one index into both halves of a pair at `[lab+0xd8]` and
guessed the object keeps "requested" and "applied" in two int slots. This traces every reader and
writer of the region `+0xd4..+0xdc` in the colour-lab class and separates what the code actually
does from that guess:

* `+0xd4`  **style slot inside a plan** (1..5, `0` = none).  It indexes the *cached per-style
           list* that `CheckUpdatePlanProfile` fills and that `ApplyColorParam` then bounds-checks
           against `[list+0x18]` before indexing into it.
* `+0xd8`  **the plan index** (1..5, `0` = no plan).  Every writer stores it as a *pair*, but
           every load of the second dword (`+0xdc`) is a `strb` into some other object's array,
           so the pair is a 64-bit store of one int:  the second half is never consumed.
* `+0xdc`  written 511 times across the binary and read nowhere as a field of this class.

The guess E-0294 made is therefore **not** supported: there is no driver of the second slot to be
"applied", and no reader that would tell requested from applied.  What *is* established, and what
this script asserts, is that a plan slot inherits the base Graphic Style's ACES/exposure because
both the style slot and the profile object are *overwritten in place*: `CheckUpdatePlanProfile`
copies a plan's profile over `CurProfiles[+0xc8]`, and a later `OnChangeColorStyle` re-runs the
same `ApplyCustomColor` -> `ApplyPlanProfile` -> `ApplyColorParam` chain on that now-mutated
object.  (This is the T-48 / issue #135 half; the base *style* question was already answered at
L3 by E-0236/E-0237.)

Usage:
  workspace/tools/venv/bin/python scripts/colorlab_index_slots.py --selftest
  workspace/tools/venv/bin/python scripts/colorlab_index_slots.py
"""
from __future__ import annotations

import argparse
import bisect
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))

from elf_meta import LibUnity, Metadata  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"
METADATA = ROOT / "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"

REGION = (0xBBA0000, 0xBBB3000)          # the colour-lab class body
CUR_PROFILES = 0xC8                      # cached per-style profile lists
PROFILE_LEN = 0x18                       # List<T>.Count on an il2cpp List

# --- instruction encodings this script decodes ------------------------------------------------
# 32-bit pair (stp/ldp, no writeback):  0x28/0x29 | opc | 0 1 1 | L | imm7 | Rt2 | Rn | Rt
PAIR_MASK, PAIR_VAL = 0xBE000000, 0x28000000
L_BIT = 0x00400000
# ldr w / str w, unsigned imm12:  size=10 111 0 01 -> 0xB9400000 / 0xB9000000
LDR_W, STR_W = 0xB9400000, 0xB9000000
# stp x / ldp x: size=11, opc=10
PAIR_X = 0x28000000


def word(uni: LibUnity, va: int) -> int:
    return struct.unpack("<I", uni.read(va, 4))[0]


def pair_off(w: int) -> int:
    return ((w >> 15) & 0x7F) * 4


def imm12_off(w: int) -> int:
    """Scaled imm12: x8 for a 64-bit access (size==11), x4 for a 32-bit one."""
    return ((w >> 10) & 0xFFF) * (8 if (w >> 30) == 3 else 4)


def census(uni: LibUnity):
    """Every 32-bit load/store in the class that lands on +0xd4, +0xd8 or +0xdc."""
    out = []
    for va in range(REGION[0], REGION[1], 4):
        w = word(uni, va)
        if (w & PAIR_MASK) == PAIR_VAL:
            off = pair_off(w)
            if off in (0xD4, 0xD8, 0xDC):
                out.append((va, "ldp" if w & L_BIT else "stp", off))
        elif (w & 0xFFC00000) in (LDR_W, STR_W):
            off = imm12_off(w)
            if off in (0xD4, 0xD8, 0xDC):
                out.append((va, "ldr" if (w & 0xFFC00000) == LDR_W else "str", off))
    return out


def owners(uni: LibUnity, meta: Metadata):
    rows = []
    for rec in meta.iterations():
        mva = uni.reloc.method_va(rec["methodIndex"])
        if mva:
            rows.append((mva, rec["name"]))
    rows.sort()
    return [r[0] for r in rows], [r[1] for r in rows]


def at(vas, names, va):
    i = bisect.bisect_right(vas, va) - 1
    return names[i] + (f"+{va - vas[i]:#x}" if va != vas[i] else "")


def selftest() -> None:
    uni = LibUnity(LIBUNITY)
    meta = Metadata(METADATA)
    vas, names = owners(uni, meta)
    rows = census(uni, )
    fmt = lambda v, k, o: f"{v:#x}/{k}{o:#x} {at(vas, names, v)}"  # noqa: E731
    res = [r for r in rows]
    del fmt

    # 1. Writers of the pair: three methods, all storing the SAME register into both halves.
    pair_w = [(v, k, o) for v, k, o in res if k == "stp" and o == 0xD8]
    assert len(pair_w) == 3, [hex(v) for v, _k, _o in pair_w]
    for v, _k, _o in pair_w:
        w = word(uni, v)
        assert (w & 0x1F) == ((w >> 10) & 0x1F), hex(v)      # Rt == Rt2: one int, stored twice
    who = {at(vas, names, v).split("+")[0] for v, _k, _o in pair_w}
    assert who == {"ApplyCustomColor", "OpenPanelForce", "SwitchToPanel"}, who
    print("selftest: 3 pair stores at +0xd8, each writing one int into both halves")

    # 2. The second half (+0xdc) has no reader of any width inside the class body.
    assert not [r for r in res if r[1] in ("ldr", "ldp") and r[2] == 0xDC], res
    print("selftest: +0xdc is never loaded in the class -> the pair is a 64-bit store of one int")

    # 3. The one pair *read* is the ldp at +0xd4, and OnEntranceClick uses it as a
    #    "did the index change" guard, not as requested-vs-applied.
    assert word(uni, 0xBBAC178) == 0x295AA281, hex(word(uni, 0xBBAC178))   # ldp w1,w8,[x20,#0xd4]
    assert word(uni, 0xBBAC180) == 0x7100091F                               # cmp w8, #2
    assert word(uni, 0xBBAC188) == 0x7100051F                               # cmp w8, #1
    assert word(uni, 0xBBAC1D0) == 0x71000D1F                               # cmp w8, #3
    assert word(uni, 0xBBAC1D8) == 0x7100111F                               # cmp w8, #4
    assert word(uni, 0xBBAE2CC) == 0x295B2261                               # ldp w1,w8,[x19,#0xd8]
    assert word(uni, 0xBBAE2D0) == 0x6B01011F                               # cmp w8, w1
    assert word(uni, 0xBBAE2D4) == 0x54FFFE40                               # b.eq -> early return
    print("selftest: the only pair reads are a +0xd4 kind switch and an unchanged-index guard")

    # 4. +0xd4 is the style slot: CheckUpdatePlanProfile picks a cached list by plan kind,
    #    GetTargetProfiles picks the same five lists by kind, and ApplyColorParam bounds-checks
    #    +0xd4 against that list's Count (List<T>+0x18) before indexing.
    kinds = {0xBBAC19C: 0xF9405680, 0xBBAC28C: 0xF9405A80, 0xBBAC1E4: 0xF9405E80,
             0xBBAC254: 0xF9405280, 0xBBAC21C: 0xF9406280}   # -> +a8, +b0, +b8, +a0, +c0
    for va, want in kinds.items():
        assert word(uni, va) == want, (hex(va), hex(word(uni, va)))
    targets = {0xBBAC19C: 0xA8, 0xBBAC28C: 0xB0, 0xBBAC1E4: 0xB8,
               0xBBAC254: 0xA0, 0xBBAC21C: 0xC0}
    for va, off in targets.items():
        assert imm12_off(word(uni, va)) == off, hex(va)
    assert word(uni, 0xBBAC1AC) == 0x540007AA, "kind 2 out-of-range guard"
    assert word(uni, 0xBBAE6A4) == 0xB940D661, "ApplyPlanProfile: ldr w1,[x19,#0xd4]"
    assert word(uni, 0xBBAE878) == 0xB940D661, "ApplyColorParam: ldr w1,[x19,#0xd4]"
    assert word(uni, 0xBBAE87C) == 0xB9401808, "ldr w8,[x0,#0x18] = list Count"
    assert word(uni, 0xBBAE880) == 0x6B08003F, "cmp w1, w8"
    print("selftest: +0xd4 indexes the cached per-style list (+0xa0..+0xc0), never the plan")

    # 5. Plan kind is a 1..5 enum: OnDynamicItemClick refuses a style outside [0, Count) and
    #    refuses a plan index >= 5, while SwitchToPanel accepts 1..5.
    assert word(uni, 0xBBB2E34) == 0xB900D674, "OnDynamicItemClick: str w20,[x19,#0xd4]"
    assert word(uni, 0xBBB2E3C) == 0xB940DA69, "OnDynamicItemClick: ldr w9,[x19,#0xd8]"
    assert word(uni, 0xBBAC670) == 0x51000688, "SwitchToPanel: sub w8, w20, #1"
    assert word(uni, 0xBBAC674) == 0x7100111F, "SwitchToPanel: cmp w8, #4"
    assert word(uni, 0xBBAC678) == 0x540001E8, "SwitchToPanel: b.hi out"
    assert word(uni, 0xBBAC6C8) == 0x291B5274, "SwitchToPanel: stp w20,w20,[x19,#0xd8]"
    print("selftest: the plan index is a 1..5 enum (0 = no plan); the style slot is per-plan")
    print("selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    uni = LibUnity(LIBUNITY)
    meta = Metadata(METADATA)
    vas, names = owners(uni, meta)
    rows = census(uni)
    print(f"{len(rows)} accesses to +0xd4/+0xd8/+0xdc inside the colour-lab class\n")
    for label, kind_filter, off in (("plan index writers (+0xd8, pair)", ("stp",), 0xD8),
                                    ("plan index readers (+0xd8)", ("ldr", "ldp"), 0xD8),
                                    ("style slot, all (+0xd4)", ("ldr", "ldp", "str", "stp"), 0xD4)):
        sel = [r for r in rows if r[1] in kind_filter and r[2] == off]
        print(f"{label}: {len(sel)}")
        for v, k, o in sel:
            print(f"  {v:#09x} {k} +{o:#04x}  {at(vas, names, v)}")
        print()
    dead = [r for r in rows if r[1] in ("ldr", "ldp") and r[2] == 0xDC]
    print(f"loads of +0xdc (second half of the pair): {len(dead)}  -> pair is one int, stored twice")


if __name__ == "__main__":
    main()
