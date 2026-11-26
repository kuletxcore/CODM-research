#!/usr/bin/env python3
"""Colour-lab follow-up (E-0295): how the plan index is scoped per mode.

`GetGraphicStylePlanIndex(manager, mode)` is the single lookup every Customize Color
caller goes through, and it is a 3-way multiplexer over *separate* per-mode player-int
fields, not one shared index:

    mode 1  -> PvpGraphicStylePlanIndex  (+0x70)
    mode 2  -> BrGraphicStylePlanIndex   (+0x78)
    mode 10 -> DMZGraphicStylePlanIndex  (+0x80)
    other   -> 0 (no plan)

Each getter lazily reads its own `GetCurrentPlayerInt` key when the cached byte in the
field is clear, and each setter writes the same key through `SetCurrentPlayerInt`.
`MatchGameUIScene.GetCurrentGameModeType` produces the mode argument
(1 in a PVP game, 10 when the game-mode object's virtual returns true, else 2), and
`DelayCheckColorLab` forwards exactly that value.

Usage:
  workspace/tools/venv/bin/python scripts/plan_index_modes.py --selftest
  workspace/tools/venv/bin/python scripts/plan_index_modes.py
"""
from __future__ import annotations

import argparse
import bisect
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))

from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM  # noqa: E402
from capstone.arm64 import (  # noqa: E402
    ARM64_INS_BL, ARM64_INS_BLR, ARM64_INS_MOV, ARM64_INS_MOVZ, ARM64_OP_IMM, ARM64_OP_REG,
    ARM64_REG_W1, ARM64_REG_X1,
)

from elf_meta import LibUnity, Metadata  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"
METADATA = ROOT / "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"

GET_INDEX = 0x9763DDC
SET_INDEX = 0x9763E74
IS_PLAN_EXIST = 0x9763C70
MODE_GETTERS = [(1, 0x97635F8, 0x70), (2, 0x9763820, 0x78), (10, 0x9763A48, 0x80)]
MODE_SETTERS = [(1, 0x97636A0, 0x70), (2, 0x97638C8, 0x78), (10, 0x9763AF0, 0x80)]
MODE_TYPE = 0x7E16D7C
DELAY_CHECK = 0x7E16BD0
ON_CHANGE_STYLE = 0x7E16ED4
GET_PLAYER_INT = 0x9AC7810
SET_PLAYER_INT = 0x9AC74D8
IS_PVP = 0x71338B4
GET_GAME_INFO = 0x7131D68


def word(uni: LibUnity, va: int) -> int:
    return struct.unpack("<I", uni.read(va, 4))[0]


def bl_target(uni: LibUnity, va: int) -> int | None:
    w = word(uni, va)
    if (w >> 26) != 0b100101:
        return None
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return va + imm * 4


def b_target(uni: LibUnity, va: int) -> int | None:
    w = word(uni, va)
    if (w >> 26) != 0b000101:
        return None
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return va + imm * 4


def bcond_target(uni: LibUnity, va: int) -> int | None:
    """Target of a `b.cond` (imm19, scaled by 4)."""
    w = word(uni, va)
    if (w & 0xFF000010) != 0x54000000:
        return None
    imm = (w >> 5) & 0x7FFFF
    if imm & 0x40000:
        imm -= 0x80000
    return va + imm * 4


def b_or_bl(uni: LibUnity, lo: int, hi: int) -> dict[int, int]:
    """Both unconditional tail branches and calls, which is how these dispatchers jump."""
    out = {}
    for va in range(lo, hi, 4):
        t = b_target(uni, va)
        if t is None:
            t = bl_target(uni, va)
        if t is not None:
            out[va] = t
    return out


def bls(uni: LibUnity, lo: int, hi: int) -> dict[int, int]:
    out = {}
    for va in range(lo, hi, 4):
        t = bl_target(uni, va)
        if t is not None:
            out[va] = t
    return out


def w1_const(uni: LibUnity, call_va: int, window: int = 0x100) -> int | None:
    """The constant a caller last wrote to `w1` before `call_va`, or None if it forwarded a value.

    The window is deliberately wide: these are il2cpp hot-dispatch prologues, so the last writer of
    w1 can be twenty instructions back, and a fixed-size backward scan gives false "forwarded" answers.
    """
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    md.detail = True
    start = call_va - window
    last = None
    for ins in md.disasm(uni.read(start, window), start):
        if ins.address >= call_va:
            break
        if ins.id in (ARM64_INS_BL, ARM64_INS_BLR):
            last = None            # a call clobbers w1: only post-call writes count
            continue
        if ins.id == ARM64_INS_MOVZ:
            last = int(ins.operands[1].imm) if ins.operands[1].type == ARM64_OP_IMM else None
        elif ins.id == ARM64_INS_MOV and len(ins.operands) == 2 and ins.operands[0].type == ARM64_OP_REG \
                and ins.operands[0].reg in (ARM64_REG_W1, ARM64_REG_X1) and ins.operands[1].type == ARM64_OP_IMM:
            last = int(ins.operands[1].imm)
    return last


def names(uni: LibUnity, meta: Metadata) -> tuple[list[int], list[str]]:
    rows = []
    for rec in meta.iterations():
        mva = uni.reloc.method_va(rec["methodIndex"])
        if mva:
            rows.append((mva, rec["name"]))
    rows.sort()
    return [r[0] for r in rows], [r[1] for r in rows]


def full_scan(uni: LibUnity, targets: dict[int, str]):
    """Every `bl`/`b` in the section that lands on one of `targets`."""
    hits = []
    lo, hi = uni.va, uni.va + uni.size
    for start in range(lo, hi, 1 << 22):
        end = min(hi, start + (1 << 22))
        buf = uni.read(start, end - start)
        n = len(buf) // 4
        for i, w in enumerate(struct.unpack(f"<{n}I", buf)):
            op = w & 0xFC000000
            if op not in (0x94000000, 0x14000000):
                continue
            imm = w & 0x03FFFFFF
            if imm & 0x02000000:
                imm -= 0x04000000
            va = start + i * 4
            tgt = va + imm * 4
            if tgt in targets:
                hits.append((va, op == 0x94000000, targets[tgt]))
    return sorted(hits)


def selftest() -> None:
    uni = LibUnity(LIBUNITY)
    meta = Metadata(METADATA)
    vas, mnames = names(uni, meta)

    def name_of(va: int) -> str:
        i = bisect.bisect_right(vas, va) - 1
        return mnames[i] if va == vas[i] else f"{mnames[i]}+{va - vas[i]:#x}"

    # 1. The entry point is a 3-way switch on the mode argument.
    assert name_of(GET_INDEX) == "GetGraphicStylePlanIndex", name_of(GET_INDEX)
    def cmp_w1(va: int) -> int:
        w = word(uni, va)
        assert (w & 0xFFC0001F) == 0x7100001F, hex(w)     # cmp w1, #imm12
        assert ((w >> 5) & 0x1F) == 1, hex(w)
        return (w >> 10) & 0xFFF

    assert cmp_w1(0x9763DF4) == 10, hex(word(uni, 0x9763DF4))      # cmp w1, #0xa -> DMZ
    # each `b.eq` lands on a one-instruction trampoline that tail-branches to the getter
    assert bcond_target(uni, 0x9763DF8) == 0x9763E18                            # -> DMZ
    assert cmp_w1(0x9763DFC) == 2, hex(word(uni, 0x9763DFC))       # cmp w1, #2  -> BR
    assert bcond_target(uni, 0x9763E00) == 0x9763E14
    assert b_target(uni, 0x9763E14) == 0x9763820                                # -> BR
    assert cmp_w1(0x9763E04) == 1, hex(word(uni, 0x9763E04))       # cmp w1, #1  -> PVP
    assert bcond_target(uni, 0x9763E08) == 0x9763E1C
    assert b_target(uni, 0x9763E1C) == 0x97635F8                                # -> PVP
    assert b_target(uni, 0x9763E18) == 0x9763A48                                # -> DMZ
    assert word(uni, 0x9763E0C) == 0x2A1F03E0, hex(word(uni, 0x9763E0C))   # mov w0, wzr
    print("selftest: GetGraphicStylePlanIndex = switch(mode) { 1 -> PVP, 2 -> BR, 10 -> DMZ, else 0 }")

    # 2. Each arm is its own per-mode getter, with its own field.
    for mode, va, off in MODE_GETTERS:
        assert name_of(va) in ("get_PvpGraphicStylePlanIndex",
                               "get_BrGraphicStylePlanIndex",
                               "get_DMZGraphicStylePlanIndex"), name_of(va)
        body = uni.read(va, 0xA8)
        words = struct.unpack("<42I", body)
        # the cached value is written with `stur x8, [x19, #off]` (unscaled imm9, so the offset is literal)
        sturs = [w for w in words if (w & 0xFFE00C00) == 0xF8000000]
        assert any((w >> 12) & 0x1FF == off for w in sturs), [hex(w) for w in sturs]
        calls = bls(uni, va, va + 0xA8)
        assert GET_PLAYER_INT in calls.values(), [hex(t) for t in calls.values()]
    print("selftest: three separate fields (+0x70 PVP, +0x78 BR, +0x80 DMZ), each lazily read")
    print("           through GetCurrentPlayerInt, not one shared index")

    # 3. The setter is the same 3-way switch, and each arm persists its own player-int key.
    sw = {k: v for k, v in b_or_bl(uni, SET_INDEX, SET_INDEX + 0xA8).items()}
    assert set(sw.values()) >= {v for _, v, _ in MODE_SETTERS}, [hex(t) for t in sw.values()]
    for mode, va, _ in MODE_SETTERS:
        site = next(k for k, v in sw.items() if v == va)
        assert word(uni, site - 4) == 0x2A0203E1, hex(word(uni, site - 4))   # mov w1, w2
    for mode, va, off in MODE_SETTERS:
        call = bls(uni, va, va + 0x180)
        assert SET_PLAYER_INT in call.values(), (hex(va), [hex(t) for t in call.values()])
        words = struct.unpack("<96I", uni.read(va, 0x180))
        stores = [w for w in words if (w & 0xFFC00000) == 0xF9000000]
        assert any(((w >> 10) & 0xFFF) * 8 == off for w in stores), (hex(va), [hex(w) for w in stores])
    print("selftest: SetGraphicStylePlanIndex switches to a per-mode setter, and each persists")
    print("           through SetCurrentPlayerInt and caches the value in its own field")

    # 4. The mode argument: 1 for a PVP game, 10 when the mode object's virtual says so, else 2.
    m_calls = bls(uni, MODE_TYPE, MODE_TYPE + 0x158)
    assert IS_PVP in m_calls.values(), [hex(t) for t in m_calls.values()]
    assert GET_GAME_INFO in m_calls.values(), [hex(t) for t in m_calls.values()]
    assert word(uni, 0x7E16DEC) == 0x52800020, hex(word(uni, 0x7E16DEC))   # mov w0, #1
    assert word(uni, 0x7E16E78) == 0x52800140, hex(word(uni, 0x7E16E78))   # mov w0, #0xa
    assert word(uni, 0x7E16E80) == 0x52800040, hex(word(uni, 0x7E16E80))   # mov w0, #2
    print("selftest: GetCurrentGameModeType = IsInPVPGame ? 1 : (modeObject.vtbl+0x710 ? 10 : 2)")

    # 5. DelayCheckColorLab forwards that value into the lookup, then tail-calls OnChangeColorStyle.
    d_calls = bls(uni, DELAY_CHECK, DELAY_CHECK + 0x1AC)
    assert MODE_TYPE in d_calls.values(), [hex(t) for t in d_calls.values()]
    assert GET_INDEX in d_calls.values(), [hex(t) for t in d_calls.values()]
    assert b_target(uni, 0x7E16C94) == ON_CHANGE_STYLE
    print("selftest: DelayCheckColorLab feeds GetCurrentGameModeType(this) into the lookup,")
    print("           then tail-calls OnChangeColorStyle(this, null)")

    # 6. Callers of the lookup split into 'forward the live mode' and 'pin a literal mode'.
    hits = full_scan(uni, {GET_INDEX: "get", SET_INDEX: "set", IS_PLAN_EXIST: "exist"})
    consts = {(site, kind): w1_const(uni, site) for site, _is_bl, kind in hits}
    # the match-side pair forwards GetCurrentGameModeType's result
    assert consts[(0x7E16CE8, "get")] is None and consts[(0x7E16F5C, "get")] is None
    # the colour-lab UI itself hard-codes BR (2) ...
    br_sites = (0xE557D60, 0xE557F70, 0xE557FA8, 0xE557FE0, 0xE558018, 0xE558050,
                0xE5582C4, 0xE558478, 0xE5586E8, 0xE558820, 0xE558860)
    for site in br_sites:
        arg = next(v for (s_, _k), v in consts.items() if s_ == site)
        assert arg == 2, (hex(site), arg)
    # ... the tab-index callbacks use DMZ (10) and MP (1) for their own rows,
    assert consts[(0xED499C4, "get")] == 10 and consts[(0xED4AC30, "set")] == 10
    assert consts[(0xE55D6B4, "set")] == 1
    print(f"selftest: {len(hits)} call sites; match-side paths forward the live mode,")
    print("           the colour-lab UI pins 2 (BR), the tab callbacks use 10 (DMZ) and 1 (MP)")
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
    vas, mnames = names(uni, meta)

    def name_of(va: int) -> str:
        i = bisect.bisect_right(vas, va) - 1
        return mnames[i] if va == vas[i] else f"{mnames[i]}+{va - vas[i]:#x}"

    print("mode -> field")
    for mode, va, off in MODE_GETTERS:
        print(f"  {mode:>2} -> +{off:#04x}  {name_of(va)}")
    print("  else -> 0 (no plan)\n")
    print("call sites (mode in w1 where it is a literal)")
    for site, is_bl, kind in full_scan(uni, {GET_INDEX: "Get", SET_INDEX: "Set", IS_PLAN_EXIST: "Exists"}):
        arg = w1_const(uni, site)
        print(f"  {site:#09x} {'bl' if is_bl else 'b '} {kind:6s} w1={'#' + str(arg) if arg is not None else '?'}"
              f"   {name_of(site)}")


if __name__ == "__main__":
    main()
