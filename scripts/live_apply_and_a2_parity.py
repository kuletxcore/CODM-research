#!/usr/bin/env python3
"""T-89 / T-90 (issues #220, #221): verify the mid-match share-code live-update
path (E-0407) and post-parse A-1 / A-2 cross-build parity (E-0408).

Reads only the git-ignored code-split extractions in ``workspace/apk/splits/``
(A-1, ``scripts/assemble_apk.sh``) and ``workspace/apk/a2/x/`` (A-2) (no asset packs, no footage, nothing executed, no game bytes
committed).

Usage:
    python3 scripts/live_apply_and_a2_parity.py --selftest
    workspace/tools/venv/bin/python scripts/live_apply_and_a2_parity.py
"""

import hashlib
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

A1_META_HASH = "4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4"
A1_SO_HASH = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"
A2_META_HASH = "0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5"
A2_SO_HASH = "4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111"

EVENT_LIVE_RELOAD = 0x10BA84
EVENT_BASE_REG = 0x10B5D5
EVENT_BASE_IMM = 0x4AF
EVENT_REFRESH_IN_GAME = 0x10A877
EVENT_REFRESH_OUT_GAME = 0x10B7A2

A1_USAGE_TABLE_BASE = 0x10423D90
A1_ONCHANGE_SLOT_IDX = 0x18070
A1_ONCHANGE_SLOT_VA = 0x104E4110
A1_ONCHANGE_ROW_IDX = 472782
A1_ONCHANGE_LIST_IDX = 0x2793E


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def f32_from_u32(u: int) -> float:
    return struct.unpack("<f", struct.pack("<I", u))[0]


def selftest() -> int:
    assert EVENT_BASE_REG + EVENT_BASE_IMM == EVENT_LIVE_RELOAD
    assert A1_USAGE_TABLE_BASE + A1_ONCHANGE_SLOT_IDX * 8 == A1_ONCHANGE_SLOT_VA
    assert abs(f32_from_u32(0x3FCCCCCD) - 1.6) < 1e-6
    assert abs(f32_from_u32(0x45CB2000) - 6500.0) < 1e-6
    assert abs(f32_from_u32(0x3D4CCCCD) - 0.05) < 1e-6
    assert abs(f32_from_u32(0x3F800000) - 1.0) < 1e-6
    print("live_apply_and_a2_parity selftest passed (6 checks)")
    return 0


def run_full() -> int:
    from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
    import lief
    from tools.coi.elf_meta import LibUnity, Metadata

    a1_meta_p = os.path.join(ROOT, "workspace/apk/splits/global-metadata.dat")
    a1_so_p = os.path.join(ROOT, "workspace/apk/splits/libunity.so")
    a2_meta_p = os.path.join(ROOT, "workspace/apk/a2/x/assets/bin/Data/Managed/Metadata/global-metadata.dat")
    a2_so_p = os.path.join(ROOT, "workspace/apk/a2/x/lib/arm64-v8a/libunity.so")

    for path, want in (
        (a1_meta_p, A1_META_HASH),
        (a1_so_p, A1_SO_HASH),
        (a2_meta_p, A2_META_HASH),
        (a2_so_p, A2_SO_HASH),
    ):
        assert os.path.exists(path), f"missing {path}"
        assert sha256_file(path) == want, f"SHA-256 mismatch for {path}"

    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    # --- A-1 verification (E-0407 + BCGS..ctor) ---
    meta1 = Metadata(a1_meta_p)
    lib1 = LibUnity(a1_so_p)
    tn1 = {}
    for ti in range(meta1.size("typeDefinitions") // 80):
        td = meta1.type_def(ti)
        tn1[ti] = f"{td['namespace']}.{td['name']}" if td["namespace"] else td["name"]

    v2n1 = {}
    for mr in meta1.iterations():
        va = lib1.reloc.method_va(mr["methodIndex"])
        if va:
            v2n1[va] = f"{tn1.get(mr['declaringType'], mr['declaringType'])}.{mr['name']}"

    # 1. Verify metadataUsageList 0x2793e maps destSlot 0x18070 (0x104e4110) -> OnChangeColorStyle row 472782
    hdr_off, ent_off = 0x33CE204, 0x3565E88
    st, cnt = struct.unpack_from("<IH", meta1.d, hdr_off + 6 * A1_ONCHANGE_LIST_IDX)
    found_pair = None
    for k in range(cnt):
        slot, enc = struct.unpack_from("<II", meta1.d, ent_off + 8 * (st + k))
        if (enc >> 29) == 3 and (enc & 0x1FFFFFFF) == A1_ONCHANGE_ROW_IDX:
            found_pair = (st + k, slot)
    assert found_pair == (564735, A1_ONCHANGE_SLOT_IDX), f"unexpected pair: {found_pair}"

    # Verify RegisterGameUIEventHandler loads [0x104e4110] at 0x7e145d4 and passes 0x10b5d5+0x4af at 0x7e14624
    ins_slot = list(md.disasm(lib1.read(0x7E145D4, 4), 0x7E145D4))[0]
    ins_evt = list(md.disasm(lib1.read(0x7E14624, 4), 0x7E14624))[0]
    assert ins_slot.mnemonic == "ldr" and "#0x110" in ins_slot.op_str, ins_slot
    assert ins_evt.mnemonic == "add" and "#0x4af" in ins_evt.op_str, ins_evt

    # 2. Verify A-1 OnApplyBtnClickCallback (both Popup & Mobile) call ApplyPlanProfileCode + NotifyRefreshSettingData only
    for label, va, length in (
        ("Popup.OnApplyBtnClickCallback", 0xE69D800, 0x200),
        ("Mobile.OnApplyBtnClickCallback", 0xE7B2F58, 0x200),
    ):
        raw = lib1.read(va, length)
        callees = []
        for off in range(0, len(raw), 4):
            ins = list(md.disasm(raw[off : off + 4], va + off))
            if ins and ins[0].mnemonic in ("bl", "b") and ins[0].op_str.startswith("#"):
                t = int(ins[0].op_str[1:], 16)
                if t in v2n1:
                    callees.append(v2n1[t])
        assert "GameUI.BRColorLabController.ApplyPlanProfileCode" in callees, label
        assert "GameSettings.CommonSettingFunction.NotifyRefreshSettingData" in callees, label
        assert not any("SendUIEvent" in c or "OnChangeColorStyle" in c or "ApplyCustomColor" in c for c in callees), label

    # 3. Verify A-1 BRColorLabView..ctor .rodata pools
    assert struct.unpack_from("<2i", lib1.read(0x3BD008, 8), 0) == (8, 45)
    assert struct.unpack_from("<4f", lib1.read(0x31A1E0, 16), 0) == (0.125, 2.0, -1.0, 1.0)

    # --- A-2 verification (E-0407 + E-0408) ---
    meta2 = Metadata(a2_meta_p)
    so2 = open(a2_so_p, "rb").read()
    elf2 = lief.parse(a2_so_p)
    segs2 = [
        (s.virtual_address, s.virtual_address + s.virtual_size, s.file_offset, s.physical_size)
        for s in elf2.segments
        if s.type == lief.ELF.Segment.TYPE.LOAD
    ]

    def va2off2(va: int):
        for v0, v1, f0, fsz in segs2:
            if v0 <= va < v0 + fsz:
                return f0 + (va - v0)
        return None

    ptr_va = 0xE182D68
    a2_ptrs = {
        (rel.address - ptr_va) // 8: rel.addend
        for rel in elf2.relocations
        if ptr_va <= rel.address < ptr_va + 500000 * 8
    }
    tn2 = {}
    for ti in range(meta2.size("typeDefinitions") // 80):
        td = meta2.type_def(ti)
        tn2[ti] = f"{td['namespace']}.{td['name']}" if td["namespace"] else td["name"]
    v2n2 = {}
    for mr in meta2.iterations():
        va = a2_ptrs.get(mr["methodIndex"])
        if va:
            v2n2[va] = f"{tn2.get(mr['declaringType'], mr['declaringType'])}.{mr['name']}"

    def a2_calls(va: int, length: int, shift: int = 0, xflag: bool = False):
        fo = va2off2(va + shift)
        raw = so2[fo : fo + length]
        if xflag:
            raw = bytes(b ^ 0x19 for b in raw)
        out = []
        for off in range(0, len(raw), 4):
            ins = list(md.disasm(raw[off : off + 4], va + off))
            if ins and ins[0].mnemonic in ("bl", "b") and ins[0].op_str.startswith("#"):
                t = int(ins[0].op_str[1:], 16)
                if t in v2n2:
                    out.append(v2n2[t])
        return out

    # A-2 Track 1 parity
    c_mob2 = a2_calls(0x93F84B0, 0x1D0, 0, False)
    assert "GameUI.BRColorLabController.ApplyPlanProfileCode" in c_mob2
    assert "GameSettings.CommonSettingFunction.NotifyRefreshSettingData" in c_mob2
    c_pop2 = a2_calls(0xC7B06E0, 0x1A0, 0x20000, True)
    assert "GameUI.BRColorLabController.ApplyPlanProfileCode" in c_pop2
    assert "GameSettings.CommonSettingFunction.NotifyRefreshSettingData" in c_pop2
    assert "GameEngine.EventManager.SendUIEvent" in a2_calls(0xD0E6D40, 0x138, 0, False)
    for setter_va in (0xBFF4C78, 0xBFF4F6C, 0xBFF5260):
        assert "GameEngine.EventManager.SendUIEvent" in a2_calls(setter_va, 0x1F0, 0, False)
    c_occ2 = a2_calls(0x6A15D64, 0x138, 0, False)
    assert "GameUI.BRColorLabController.ApplyCustomColor" in c_occ2
    assert "GameEngine.PlayerCamera.SetOverrideBCGS" in c_occ2

    # A-2 Track 5 (.rodata + BCGS + SimpleACES + BRColorLabView) parity
    assert struct.unpack_from("<2i", so2, va2off2(0x69FC48)) == (8, 45)
    assert struct.unpack_from("<4f", so2, va2off2(0x6A7E00)) == (0.125, 2.0, -1.0, 1.0)
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AAFB4))[0] - 0.1) < 1e-6
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AA80C))[0] - 0.01) < 1e-6
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AAC50))[0] - 1.6) < 1e-6
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AA810))[0] - 0.05) < 1e-6
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AA5BC))[0] - 6500.0) < 1e-6
    assert abs(struct.unpack_from("<f", so2, va2off2(0x6AA794))[0] - 15000.0) < 1e-6
    aces_q = struct.unpack_from("<4f", so2, va2off2(0x6A23B0))
    assert tuple(round(v, 2) for v in aces_q) == (60.9, 18.4, 70.74, 28.8), aces_q

    c_calc2 = a2_calls(0x9BCB7A4, 0x230, 0, False)
    assert "BCGSColorGradingSetting.ConstrainKeys" in c_calc2
    assert "BCGSColorGradingSetting.ApplyMasterOnRuntimeData" in c_calc2
    assert "BCGSColorGradingSetting.CaculateRuntimeKeyLerpValue" in c_calc2
    c_am2 = a2_calls(0x9BCB5E8, 0x1B0, 0, False)
    assert "BCGSColorGradingSetting.WhiteBalanceToColorTemperature" in c_am2
    assert "UnityEngine.Mathf.CorrelatedColorTemperatureToRGB" in c_am2

    print("A-1 + A-2 full verification passed (E-0407 & E-0408 all assertions OK)")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(run_full())
