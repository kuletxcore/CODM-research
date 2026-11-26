#!/usr/bin/env python3
"""T-43 / E-0293, E-0294: what consumes HasCustomColorProfile, and what the colour lab does to the grade.

Findings, each asserted:

1. `HasCustomColorProfile` (`0x7e17018`) has no direct BL caller. It is a per-player save query:
   `IsInPVPGame ? GetCurrentPlayerBool(singleton, key) : IsInOpenWorldGame`.
2. Its sibling `DelayCheckColorLab` (`0x7e16bd0`) is the thing that acts: dirty-flagged on
   `[manager+0x180]`, it clears the flag and tail-calls `OnChangeColorStyle` (`0x7e16ed4`).
3. `OnChangeColorStyle` reads `GetGraphicStylePlanIndex` and, at index >= 1, tail-calls
   `ApplyCustomColor` (`0xbbae4f0`); below 1 it tail-calls `SetOverrideBCGS` (`0x707f1b8`).
4. `ApplyCustomColor` is a no-op below index 1, and on the live path stores the index into a
   `[lab+0xd8]` *pair* (`stp w19, w19, [x20, #0xd8]`) before `CheckGetInitProfile`.

Usage:
  workspace/tools/venv/bin/python scripts/colorlab_consumer_trace.py --selftest
  workspace/tools/venv/bin/python scripts/colorlab_consumer_trace.py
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

HAS_CUSTOM_COLOR = 0x7E17018
DELAY_CHECK = 0x7E16BD0
ON_CHANGE_STYLE = 0x7E16ED4
GET_MODE_TYPE = 0x7E16D7C
IS_OPEN_WORLD = 0x71322D4
IS_PVP = 0x71338B4
GET_PLAYER_BOOL = 0x9AC79BC
APPLY_CUSTOM_COLOR = 0xBBAE4F0
CHECK_GET_INIT = 0xBBAB268
SET_OVERRIDE_BCGS = 0x707F1B8
GET_PLAN_INDEX = 0x9763DDC

TABLES = [  # (label, lo, hi)
    ("HasCustomColorProfile", HAS_CUSTOM_COLOR, 0x7E1713C),
    ("DelayCheckColorLab", DELAY_CHECK, GET_MODE_TYPE),
    ("OnChangeColorStyle", ON_CHANGE_STYLE, HAS_CUSTOM_COLOR),
    ("ApplyCustomColor", APPLY_CUSTOM_COLOR, 0xBBAE624),
]


def bl_target(w: int, pc: int) -> int:
    assert (w >> 26) == 0b100101, hex(w)
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return pc + imm * 4


def bls(uni: LibUnity, lo: int, hi: int) -> dict[int, int]:
    out = {}
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w >> 26) == 0b100101:
            out[va] = bl_target(w, va)
    return out


def tails(uni: LibUnity, lo: int, hi: int) -> dict[int, int]:
    """Unconditional `b` targets (the tail-call idiom this code uses everywhere)."""
    out = {}
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w >> 26) == 0b000101:
            imm = w & 0x03FFFFFF
            if imm & 0x02000000:
                imm -= 0x04000000
            out[va] = va + imm * 4
    return out


def owner_of(uni: LibUnity, meta: Metadata, va: int) -> str:
    rows = []
    for rec in meta.iterations():
        mva = uni.reloc.method_va(rec["methodIndex"])
        if mva:
            rows.append((mva, rec["name"]))
    rows.sort()
    vas = [r[0] for r in rows]
    i = bisect.bisect_right(vas, va) - 1
    start, name = rows[i]
    return name if va == start else f"{name}+{va - start:#x}"


def selftest() -> None:
    uni = LibUnity(LIBUNITY)

    # 1. HasCustomColorProfile is a query: two engine predicates, then a per-player bool
    hc = bls(uni, HAS_CUSTOM_COLOR, 0x7E1713C)
    assert IS_OPEN_WORLD in hc.values() and IS_PVP in hc.values(), hc.values()
    h = tails(uni, HAS_CUSTOM_COLOR, 0x7E1713C)
    assert GET_PLAYER_BOOL in h.values(), [hex(t) for t in h.values()]
    print("selftest: HasCustomColorProfile = IsInPVPGame ? GetCurrentPlayerBool(...) : IsInOpenWorldGame")

    # ...and nothing calls it directly, which is why the earlier handoff stalled here
    lo, hi = uni.va, uni.va + uni.size
    hits = []
    for start in range(lo, hi, 1 << 22):
        end = min(hi, start + (1 << 22))
        for va in range(start, end, 4):
            w = struct.unpack("<I", uni.read(va, 4))[0]
            if (w >> 26) == 0b100101 and bl_target(w, va) == HAS_CUSTOM_COLOR:
                hits.append(va)
    assert hits == [], [hex(v) for v in hits]
    print("selftest: no direct caller of HasCustomColorProfile anywhere in il2cpp")

    # 2. DelayCheckColorLab is the actor, and its cleanup path clears a dirty byte
    d = tails(uni, DELAY_CHECK, GET_MODE_TYPE)
    assert ON_CHANGE_STYLE in d.values(), [hex(t) for t in d.values()]
    body = uni.read(DELAY_CHECK, GET_MODE_TYPE - DELAY_CHECK)
    words = struct.unpack(f"<{len(body) // 4}I", body)
    # `strb wzr, [x8, #0x180]` at 0x7e16c78
    assert struct.unpack("<I", uni.read(0x7E16C78, 4))[0] == 0x3906011F
    print("selftest: DelayCheckColorLab clears [manager+0x180] and tail-calls OnChangeColorStyle")

    # 3. OnChangeColorStyle dispatches on the plan index
    oc = bls(uni, ON_CHANGE_STYLE, HAS_CUSTOM_COLOR)
    assert GET_PLAN_INDEX in oc.values(), oc.values()
    t = tails(uni, ON_CHANGE_STYLE, HAS_CUSTOM_COLOR)
    assert APPLY_CUSTOM_COLOR in t.values(), [hex(x) for x in t.values()]
    assert SET_OVERRIDE_BCGS in t.values(), [hex(x) for x in t.values()]
    print("selftest: OnChangeColorStyle -> ApplyCustomColor (index >= 1) / SetOverrideBCGS (index < 1)")

    # 4. ApplyCustomColor's gate and its pair store
    g = struct.unpack("<5I", uni.read(0xBBAE534, 0x14))
    assert g[0] == 0x7100067F, hex(g[0])   # cmp w19, #1
    assert g[1] == 0x540000AA, hex(g[1])   # b.ge
    stp = struct.unpack("<I", uni.read(0xBBAE550, 4))[0]
    # stp w19, w19, [x20, #0xd8]: pair store, so Rt=w19 and the disp field is 0xd8/8
    assert (stp & 0xFFC00000) == 0x29000000, hex(stp)
    assert ((stp >> 15) & 0x7F) * 4 == 0xD8, hex(stp)   # 32-bit pair: imm7 scales by 4
    assert (stp & 0x1F) == 19 and ((stp >> 10) & 0x1F) == 19, hex(stp)
    print("selftest: ApplyCustomColor no-ops below index 1 and stores the index as a [lab+0xd8] pair")
    print("selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return

    uni = LibUnity(LIBUNITY)
    meta = Metadata(METADATA)
    for label, lo, hi in TABLES:
        print(f"== {label}")
        for site, tgt in sorted(bls(uni, lo, hi).items()):
            print(f"   bl  {site:#x} -> {tgt:#x}  {owner_of(uni, meta, tgt)}")
        for site, tgt in sorted(tails(uni, lo, hi).items()):
            print(f"   b   {site:#x} -> {tgt:#x}  {owner_of(uni, meta, tgt)}")
        print()
    print("Chain: DelayCheckColorLab -> OnChangeColorStyle -> ApplyCustomColor (index >= 1)")
    print("                                    \\-> SetOverrideBCGS      (index <  1)")


if __name__ == "__main__":
    main()
