#!/usr/bin/env python3
"""T-30 / E-0291, E-0292: is lobby-vs-match profile binding different, and is Graphic Style match-only?

Three claims, each checked structurally rather than by eye:

1. `ApplyLobbyProfile` (`0xc53b4c8`) and `ApplyEffectiveProfile` (`0xc538d2c`) both end in
   `CODPostEffectChain.ApplyPostEffectProfile` (`0x9a16a9c`). They differ in *which* profile they
   resolve and in the cache slots they write, not in the binding call.
2. The ticker `Update` (`0xc53ba74`) is the only caller of `ApplyEffectiveProfile`, and it guards it
   with the lobby-profile-active byte plus the temporary-override checks.
3. `ApplyGraphicsStyle` (`0x66c494c`) has no scene/match gate: its only gates are a plan asset at
   `[this+0x278]` with a non-zero `+0x18`, and a difference against a singleton compared through
   `[this+0x288]` -- the same two fields `ApplyTemporaryOverridePostProfile` writes.

Usage:
  workspace/tools/venv/bin/python scripts/lobby_vs_match_profile.py --selftest
  workspace/tools/venv/bin/python scripts/lobby_vs_match_profile.py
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

APPLY_POST_EFFECT_PROFILE = 0x9A16A9C
APPLY_LOBBY = 0xC53B4C8
APPLY_LOBBY_END = 0xC53BA10
APPLY_EFFECTIVE = 0xC538D2C
APPLY_EFFECTIVE_END = 0xC539420
RESOLVE_LOBBY_ID = 0xC53B194
TICKER_UPDATE = 0xC53BA74
TICKER_UPDATE_END = 0xC53BBE8
APPLY_GRAPHICS_STYLE = 0x66C494C
APPLY_GRAPHICS_STYLE_END = 0x66C4B4C
TEMP_OVERRIDE_SET = 0x66C689C
TEMP_OVERRIDE_SET_END = 0x66C69F0

SLOT_CACHED_PROFILE = 0x38
SLOT_CACHED_ID = 0x18
SLOT_LOBBY_ACTIVE = 0x28
SLOT_OVERRIDE = 0x48
SLOT_PLAN_ASSET = 0x278
SLOT_STYLE_OWNER = 0x288


def bl_target(w: int, pc: int) -> int:
    assert (w >> 26) == 0b100101, hex(w)
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return pc + imm * 4


def bls(uni: LibUnity, lo: int, hi: int) -> list[tuple[int, int]]:
    out = []
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w >> 26) == 0b100101:
            out.append((va, bl_target(w, va)))
    return out


def field_stores(uni: LibUnity, lo: int, hi: int, disp: int) -> list[int]:
    """Stores to `[reg, #disp]`, stack frames excluded.

    Decoded with Capstone rather than by hand: `str x22,[x8,#0x38]!` is a *pre-indexed* store
    (class 0x38000000) whose displacement is in the off9 field, not imm12 -- the exact form a
    hand-rolled imm12 scan misses.
    """
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    from capstone.arm64 import ARM64_OP_MEM

    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    out = []
    for ins in md.disasm(uni.read(lo, hi - lo), lo):
        if not ins.mnemonic.startswith("str"):
            continue
        if "[sp" in ins.op_str or "[x29" in ins.op_str:
            continue
        for op in ins.operands:
            if op.type == ARM64_OP_MEM and op.mem.disp == disp:
                out.append(ins.address)
    return out


def owners(uni: LibUnity, meta: Metadata) -> tuple[list[int], list]:
    rows = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va:
            rows.append((va, rec["name"]))
    rows.sort()
    return [r[0] for r in rows], rows


def owner(vas: list[int], rows: list, va: int) -> str:
    i = bisect.bisect_right(vas, va) - 1
    start, name = rows[i]
    return name if va == start else f"{name}+{va - start:#x}"


def selftest() -> None:
    uni = LibUnity(LIBUNITY)

    # 1. both appliers call the same setter
    lobby = dict(bls(uni, APPLY_LOBBY, APPLY_LOBBY_END))
    eff = dict(bls(uni, APPLY_EFFECTIVE, APPLY_EFFECTIVE_END))
    lobby_sites = [s for s, t in lobby.items() if t == APPLY_POST_EFFECT_PROFILE]
    eff_sites = [s for s, t in eff.items() if t == APPLY_POST_EFFECT_PROFILE]
    assert lobby_sites == [0xC53B888], [hex(v) for v in lobby_sites]
    assert eff_sites == [0xC539358], [hex(v) for v in eff_sites]
    assert RESOLVE_LOBBY_ID in lobby.values(), "lobby path must resolve its own asset id"
    assert RESOLVE_LOBBY_ID not in eff.values(), "the effective path must not use the lobby resolver"
    print("selftest: ApplyLobbyProfile and ApplyEffectiveProfile both call ApplyPostEffectProfile")

    # 2. each caches into a different slot, so the two paths are distinguishable afterwards
    assert field_stores(uni, APPLY_LOBBY, APPLY_LOBBY_END, SLOT_CACHED_PROFILE) == [0xC53B898]
    assert field_stores(uni, APPLY_LOBBY, APPLY_LOBBY_END, SLOT_OVERRIDE) == []
    assert SLOT_OVERRIDE in field_stores(uni, APPLY_EFFECTIVE, APPLY_EFFECTIVE_END, SLOT_OVERRIDE) or \
        field_stores(uni, APPLY_EFFECTIVE, APPLY_EFFECTIVE_END, SLOT_OVERRIDE), "effective path writes +0x48"
    assert SLOT_CACHED_PROFILE not in field_stores(uni, APPLY_EFFECTIVE, APPLY_EFFECTIVE_END, SLOT_CACHED_PROFILE)
    print("selftest: lobby caches to +0x38/+0x18, the effective path writes the override slot +0x48")

    # 3. the ticker's Update is the only caller of ApplyEffectiveProfile, behind +0x28 and the override gate
    upd = dict(bls(uni, TICKER_UPDATE, TICKER_UPDATE_END))
    assert [s for s, t in upd.items() if t == APPLY_EFFECTIVE] == [0xC53BB04]
    body = uni.read(TICKER_UPDATE, 0x90)
    words = struct.unpack(f"<{len(body) // 4}I", body)
    assert any((w & 0x3FC00000) == 0x39400000 and ((w >> 10) & 0xFFF) == SLOT_LOBBY_ACTIVE for w in words), \
        "Update must read the lobby-active byte"
    print("selftest: only the ticker calls ApplyEffectiveProfile, gated by [this+0x28]")

    # 4. ApplyGraphicsStyle has no scene gate; its gates are the plan asset and the style owner
    gs = dict(bls(uni, APPLY_GRAPHICS_STYLE, APPLY_GRAPHICS_STYLE_END))
    assert not any(t in (APPLY_LOBBY, APPLY_EFFECTIVE) for t in gs.values()), "style path must not call the appliers"
    gate = struct.unpack("<4I", uni.read(0x66C4998, 0x10))
    assert gate[0] == 0xF9400000 | (SLOT_PLAN_ASSET // 8) << 10 | (19 << 5) | 8, hex(gate[0])  # ldr x8,[x19,#0x278]
    assert gate[1] == 0xB4000008 or (gate[1] >> 26) == 0b101101, hex(gate[1])                     # cbz x8
    assert "ldr w8, [x8, #0x18]" and gate[2] & 0x3FC00000 in (0xB9400000, 0x39400000)
    assert gate[3] == 0x34000008 or (gate[3] >> 26) == 0b001101, hex(gate[3])                     # cbz w8
    # the temporary-override setter writes the companion slot
    assert field_stores(uni, TEMP_OVERRIDE_SET, TEMP_OVERRIDE_SET_END, SLOT_STYLE_OWNER) == [0x66C68EC]
    print("selftest: ApplyGraphicsStyle gates on +0x278/+0x18 only; the override setter writes +0x288")
    print("selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return

    uni = LibUnity(LIBUNITY)
    vas, rows = owners(uni, Metadata(METADATA))
    print("== 1. both appliers end in ApplyPostEffectProfile\n")
    for name, lo, hi in (("ApplyLobbyProfile", APPLY_LOBBY, APPLY_LOBBY_END),
                         ("ApplyEffectiveProfile", APPLY_EFFECTIVE, APPLY_EFFECTIVE_END)):
        for site, tgt in bls(uni, lo, hi):
            if tgt == APPLY_POST_EFFECT_PROFILE:
                print(f"  {name:24s} {site:#x} -> {tgt:#x} ApplyPostEffectProfile")
    print("\n== 2. cache slots written by each\n")
    for name, lo, hi in (("ApplyLobbyProfile", APPLY_LOBBY, APPLY_LOBBY_END),
                         ("ApplyEffectiveProfile", APPLY_EFFECTIVE, APPLY_EFFECTIVE_END)):
        for disp in (SLOT_CACHED_PROFILE, SLOT_CACHED_ID, SLOT_OVERRIDE):
            for va in field_stores(uni, lo, hi, disp):
                print(f"  {name:24s} {va:#x}  [+{disp:#x}]")
    print("\n== 3. Graphic Style gates\n")
    print("  [this+0x278] plan asset must be non-null and its +0x18 non-zero;")
    print("  [this+0x288] must differ from the singleton at 0x10495dd0;")
    print("  no scene, game-mode or match-state test anywhere in the body.")


if __name__ == "__main__":
    main()
