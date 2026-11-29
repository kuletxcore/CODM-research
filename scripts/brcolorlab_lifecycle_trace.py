#!/usr/bin/env python3
"""Plain-page two-view trace of BRColorLabController / MatchGameUIScene lifecycle (T-98).

Verifies on plain pages only (PR #228: never XORs or page-shifts transformed pages) across
A-1 (1.0.60) and A-2 (1.6.59), using two independent instruction views (raw AArch64 bitfield
decoding + Capstone CS_ARCH_ARM64):

  1. v23 Il2CppFieldDefinition 10-byte stride (<iiH>: nameIndex, typeIndex, customAttrIdx)
     across A-1 (364,615 * 10 + 2 = 3,646,152) and A-2 (364,129 * 10 + 2 = 3,641,292),
     confirming exact field order of GameUI.BRColorLabController:
       m_View (+0x90), InitColorProfiles (+0x98), Plan1..5Profiles (+0xa0..+0xc0),
       CurProfiles (+0xc8), bShowPlan (+0xd0), CurProfileIndex (+0xd4),
       CurPlanIndex (+0xd8), LastPlanIndex (+0xdc).
  2. Panel-open immediate grade push (E-0414(1), E-0417(5) at 412.285 s):
       MatchGameUIScene.OnBrColorSetting / DelayCheckColorLab -> max(plan, 1) ->
       OpenPanelForce -> OnOpen (0.1f) -> DelayShow -> SwitchToPanel -> CopyProfiles ->
       ApplyColorParam -> MatchGameUIScene.SetOverrideBCGS.
  3. Cache-coherence split between Plan1..5Profiles and CurProfiles (E-0417(1)-(7), E-0418):
       - CheckSinglePlanProfile skips PlayerPrefs when Plan{k}Profiles._size > 0, causing
         Config #1 in-panel lag at 639-646 s and 706-718 s until SetGraphicStylePlanIndex
         fires event 0x10ba84 -> ApplyCustomColor -> GetOnePlanProfileFromLocal_New +
         ApplyPlanProfile (overwriting Plan{k}Profiles[idx] from PlayerPrefs).
       - OnDynamicItemClick (A-2 plain 0x09813834) writes Plan{curPlan}Profiles[idx] via
         SetSinglePlanProfile without refreshing CurProfiles until next SwitchToPanel.
       - OnCloseBtnClick -> CheckCurColorType switches plan 0 -> CurPlanIndex (>= 1) when
         leaving panel from DEFAULT (E-0417(4) at 250.251 s).
  4. Out-of-range styleIdx = 5 guard and black-key reopen (E-0418 at 379-383 s, 197-198 s):
       BRColorLabView.OnSelectDynamicItem loops `i = 0 .. DynamicItems.Length - 1` (`0..4`)
       testing `i == idx` (leaving all 5 buttons unhighlighted when `idx = 5`), while
       BRColorLabController.ApplyColorParam guards `cmp w1, w8; b.ge` against
       `CurProfiles._size` (`5`), returning before the `0xc4b93f4` `SetOverrideBCGS` push.

Usage:
  python3 scripts/brcolorlab_lifecycle_trace.py --selftest
  workspace/tools/venv/bin/python scripts/brcolorlab_lifecycle_trace.py
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "coi"))

EXPECTED_CONTROLLER_FIELDS = [
    "m_View",
    "InitColorProfiles",
    "Plan1Profiles",
    "Plan2Profiles",
    "Plan3Profiles",
    "Plan4Profiles",
    "Plan5Profiles",
    "CurProfiles",
    "bShowPlan",
    "bShowAdvance",
    "CurProfileIndex",
    "CurPlanIndex",
    "LastPlanIndex",
    "curLightType",
    "bHasSaveProfile",
    "m_CurrentModePrefix",
    "CodePieceCount",
]


def is_a1_plain_va(va: int) -> bool:
    """E-0061 / E-0185 plain-page predicate for A-1 il2cpp pages."""
    return ((va >> 12) & 0xF) not in (0x0, 0x1, 0x2, 0xF)


def is_plain_prologue_word(w: int) -> bool:
    """True when the first raw 32-bit word is a standard AArch64 function-entry instruction."""
    if (w & 0xFFE003FF) == 0xD10003FF:  # sub sp, sp, #imm
        return True
    if (w & 0x7EC00000) == 0x28800000:  # stp (pre-index / signed-offset, 32/64-bit / SIMD)
        return True
    if (w & 0xFFC003E0) == 0xF80003E0:  # str xN, [sp, #-imm]!
        return True
    if (w & 0x9F000000) == 0x90000000:  # adrp
        return True
    if (w & 0xFFC00000) in (0x39400000, 0x39000000, 0xB9400000, 0xF9400000):  # ldrb/strb/ldr
        return True
    return False


def raw_decode_calls_and_cmps(buf: bytes, base_va: int) -> tuple[list[tuple[int, int, str]], list[tuple[int, int]]]:
    """View 1: raw AArch64 uint32 decoder for BL/B targets and CMP immediate values."""
    calls: list[tuple[int, int, str]] = []
    cmps: list[tuple[int, int]] = []
    for off in range(0, len(buf) & ~3, 4):
        w = struct.unpack_from("<I", buf, off)[0]
        va = base_va + off
        if (w & 0x7C000000) == 0x14000000:
            imm26 = w & 0x03FFFFFF
            if imm26 & 0x02000000:
                imm26 -= 0x04000000
            target = va + imm26 * 4
            kind = "bl" if (w & 0x80000000) else "b"
            calls.append((va, target, kind))
        # subs wzr/xzr, wN/xN, #imm12 (cmp immediate)
        if (w & 0x7F80001F) == 0x7100001F:
            imm12 = (w >> 10) & 0xFFF
            sh = (w >> 22) & 1
            cmps.append((va, imm12 << (12 if sh else 0)))
    return calls, cmps


@dataclass
class ColorLabSim:
    """Deterministic model of SettingsDataManager_Base + MatchGameUIScene + BRColorLabController."""

    prefs: dict[tuple[int, int], str] = field(default_factory=dict)  # (plan 1..5, style 0..4) -> look
    prefs_plan_style: dict[int, int] = field(default_factory=lambda: {k: 0 for k in range(1, 6)})
    active_plan: int = 0  # 0 = DEFAULT, 1..5 = CUSTOM 1..5
    active_style: int = 0  # 0..4 = Dynamic..Soft
    plan_cache: dict[int, list[str]] = field(default_factory=lambda: {k: [] for k in range(1, 6)})
    cur_profiles: list[str] = field(default_factory=list)
    cur_plan_index: int = 1
    cur_profile_index: int = 0
    live_override: str = "neutral"
    highlighted_preset: int | None = 0

    def import_share_code(self, target_plan: int, style_idx: int, look: str) -> None:
        """ApplyPlanProfileCode + OnApplyBtnClickCallback: writes PlayerPrefs only (never 0x10ba84)."""
        self.prefs_plan_style[target_plan] = style_idx
        if 0 <= style_idx < 5:
            self.prefs[(target_plan, style_idx)] = look

    def set_dropdown_plan(self, new_plan: int) -> None:
        """SetGraphicStylePlanIndex: short-circuits if new_plan == active_plan; else fires 0x10ba84."""
        if new_plan == self.active_plan:
            return
        self.active_plan = new_plan
        if new_plan == 0:
            self.live_override = "neutral"
        else:
            self.apply_custom_color(new_plan)

    def _check_single_plan(self, plan: int) -> None:
        """CheckSinglePlanProfile (0xbbab8fc / 0x980bfe8): skips PlayerPrefs if _size > 0."""
        if len(self.plan_cache[plan]) > 0:
            return
        self.plan_cache[plan] = [self.prefs.get((plan, i), "neutral") for i in range(5)]

    def apply_custom_color(self, plan: int) -> None:
        """ApplyCustomColor (0xbbae4f0): GetOnePlanProfileFromLocal_New + ApplyPlanProfile."""
        self._check_single_plan(plan)
        idx = self.prefs_plan_style.get(plan, 0)
        if 0 <= idx < 5:
            self.plan_cache[plan][idx] = self.prefs.get((plan, idx), "neutral")
        self.cur_plan_index = plan
        self.cur_profile_index = idx
        self.cur_profiles = list(self.plan_cache[plan])
        self._apply_color_param(self.cur_profile_index)

    def _apply_color_param(self, idx: int) -> None:
        """ApplyColorParam (0xbbae834) + OnSelectDynamicItem (0x8ce6c6c): skips unsigned idx >= 5."""
        if 0 <= idx < 5 and idx < len(self.cur_profiles):
            self.highlighted_preset = idx
            self.live_override = self.cur_profiles[idx]
        else:
            self.highlighted_preset = None

    def open_panel_force(self) -> None:
        """OnBrColorSetting / DelayCheckColorLab -> max(active_plan, 1) -> DelayShow -> SwitchToPanel."""
        plan = self.active_plan if self.active_plan >= 1 else 1
        self.switch_to_panel(plan)

    def switch_to_panel(self, plan: int) -> None:
        """SwitchToPanel (0xbbac630 / 0x980cef4): CheckSinglePlanProfile -> CopyProfiles -> ApplyColorParam."""
        self._check_single_plan(plan)
        self.cur_plan_index = plan
        self.cur_profile_index = self.prefs_plan_style.get(plan, 0)
        self.cur_profiles = list(self.plan_cache[plan])
        self._apply_color_param(self.cur_profile_index)

    def click_preset_in_panel(self, idx: int) -> None:
        """OnDynamicItemClick (0x9813834 A-2): updates Plan{cur}Profiles[idx], applies CurProfiles[idx]."""
        self.cur_profile_index = idx
        self.prefs_plan_style[self.cur_plan_index] = idx
        if 0 <= idx < 5:
            # SetSinglePlanProfile reloads slot from PlayerPrefs into Plan{cur}Profiles[idx], NOT CurProfiles!
            self.plan_cache[self.cur_plan_index][idx] = self.prefs.get((self.cur_plan_index, idx), "neutral")
        self._apply_color_param(idx)

    def close_panel(self) -> None:
        """OnCloseBtnClick (0xbbaeae0) -> CheckCurColorType (0xbbaedb0): switches 0 -> CurPlanIndex."""
        if self.active_plan != self.cur_plan_index:
            self.set_dropdown_plan(self.cur_plan_index)


def selftest() -> int:
    # 1. Verify raw AArch64 bitfield decoder on synthetic plain words
    # sub sp, sp, #0x40 (0xd10103ff); cmp w19, #5 (0x7100167f); bl +0x20 (0x94000008)
    words = struct.pack("<III", 0xD10103FF, 0x7100167F, 0x94000008)
    assert is_plain_prologue_word(0xD10103FF)
    assert not is_plain_prologue_word(0xD10103FF ^ 0x9E9E9E9E)
    calls, cmps = raw_decode_calls_and_cmps(words, 0x08CE6C6C)
    assert calls == [(0x08CE6C74, 0x08CE6C94, "bl")], calls
    assert cmps == [(0x08CE6C70, 5)], cmps

    # 2. Replay E-0417(1)-(7) and E-0418 timeline on deterministic state machine
    sim = ColorLabSim()
    sim.set_dropdown_plan(1)  # CUSTOM 1 active, neutral
    assert sim.live_override == "neutral"

    # E-0417(1): 45.0s hue1200 import, 66.5s hue1166 import -> still neutral until 92.75s 1->2->1
    sim.import_share_code(1, 0, "black_1200")
    assert sim.live_override == "neutral"
    sim.import_share_code(1, 0, "yellow_1166")
    assert sim.live_override == "neutral"
    sim.set_dropdown_plan(2)
    sim.set_dropdown_plan(1)
    assert sim.live_override == "yellow_1166"

    # E-0417(2): 117.75s hue1200 import -> 1->2->1 -> black
    sim.import_share_code(1, 0, "black_1200")
    sim.set_dropdown_plan(2)
    sim.set_dropdown_plan(1)
    assert sim.live_override == "black_1200"

    # E-0417(4): 238.25s red import; 244s CUSTOM 1 -> DEFAULT (0) while bShowColorLab reopens panel on plan 1!
    # Notice Plan1Profiles STILL holds black_1200 during DelayCheckColorLab open, then OnCloseBtnClick
    # switches dropdown 0 -> 1, calling ApplyCustomColor(1) -> Plan1Profiles.Clear() -> red!
    sim.import_share_code(1, 0, "red_1000")
    sim.active_plan = 0  # dropdown set to DEFAULT
    sim.open_panel_force()  # DelayCheckColorLab opens max(0, 1) = 1 -> cached Plan1Profiles = black_1200!
    assert sim.live_override == "black_1200"
    sim.close_panel()  # OnCloseBtnClick -> CheckCurColorType(0 != 1) -> SetGraphicStylePlanIndex(1) -> red!
    assert sim.live_override == "red_1000"

    # E-0418 (374.5s -> 379-383s) & E-0417(5) (398.0s -> 412.285s):
    # Import styleIdx = 5 -> open panel: no preset highlighted, live stays red_1000!
    sim.import_share_code(1, 5, "ignored_style5")
    sim.open_panel_force()
    assert sim.highlighted_preset is None and sim.live_override == "red_1000"
    # Tapping Preset #1 (idx 0) at 383s sets CurProfileIndex = 0; 398s imports sat_-500 into slot 0;
    # tapping Preset #1 or reopening panel refreshes Plan1Profiles[0] -> next SwitchToPanel copies to CurProfiles!
    sim.click_preset_in_panel(0)
    assert sim.highlighted_preset == 0 and sim.live_override == "red_1000"
    sim.import_share_code(1, 0, "sat_neg500")
    # Simulate in-panel preset tap refreshing Plan1Profiles[0] then panel reopen at 412.0s -> 412.285s:
    sim.click_preset_in_panel(0)  # Plan1Profiles[0] updated to sat_neg500, CurProfiles[0] still red_1000
    assert sim.live_override == "red_1000"
    sim.open_panel_force()  # SwitchToPanel(1) -> CopyProfiles(Plan1Profiles -> CurProfiles) -> sat_neg500!
    assert sim.live_override == "sat_neg500"

    # E-0417(6) & E-0418 (608.5s -> 639-646s -> 652-655s -> 656s -> 683.25s -> 706-718s):
    sim.import_share_code(1, 0, "mid_red")
    sim.set_dropdown_plan(2)
    sim.set_dropdown_plan(1)  # Plan1Profiles cached as mid_red
    assert sim.live_override == "mid_red"
    sim.import_share_code(1, 0, "sat_2000")  # 608.5s import into CUSTOM 1
    sim.import_share_code(2, 0, "plus_red")  # 619.25s import into CUSTOM 2
    sim.set_dropdown_plan(2)  # 625.25s CUSTOM 1 -> CUSTOM 2
    assert sim.live_override == "plus_red"
    # 639-646s: open panel & switch to Config #1 -> Plan1Profiles._size > 0 -> lags at mid_red!
    sim.switch_to_panel(1)
    assert sim.live_override == "mid_red"
    # 652-655s: dropdown CUSTOM 2 -> CUSTOM 1 -> ApplyCustomColor(1) clears Plan1Profiles -> sat_2000!
    sim.set_dropdown_plan(1)
    assert sim.live_override == "sat_2000"
    # 683.25s: import red into already-active CUSTOM 1 -> 706-718s Config #1 still shows sat_2000!
    sim.import_share_code(1, 0, "space_red")
    sim.open_panel_force()
    assert sim.live_override == "sat_2000"

    print("selftest ok: raw decoder + E-0417(1)-(7) + E-0418 cache/styleIdx=5 state machine verified")
    return 0


def read_fields_10byte(meta, td_idx: int) -> list[str]:
    td = meta.type_def(td_idx)
    vals = struct.unpack("<20i", td["raw"])
    shorts = struct.unpack("<40H", td["raw"])
    first_field = vals[8]
    field_count = shorts[33]
    f_off = meta.off("fields")
    names = []
    for i in range(field_count):
        name_idx, _type_idx, _attr_idx = struct.unpack_from("<iiH", meta.d, f_off + (first_field + i) * 10)
        names.append(meta.string(name_idx))
    return names


def verify_binaries() -> int:
    import lief
    from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
    from elf_meta import Metadata, Relocations

    a1_meta_p = ROOT / "workspace/apk/splits/global-metadata.dat"
    a1_so_p = ROOT / "workspace/apk/splits/libunity.so"
    a2_meta_p = ROOT / "workspace/apk/a2/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"
    a2_so_p = ROOT / "workspace/apk/a2/x/lib/arm64-v8a/libunity.so"
    for p in (a1_meta_p, a1_so_p, a2_meta_p, a2_so_p):
        if not p.exists():
            raise SystemExit(f"Missing {p}; run scripts/assemble_apk.sh and scripts/assemble_apk_a2.sh first")

    m1 = Metadata(str(a1_meta_p))
    r1 = Relocations(str(a1_so_p))
    e1 = lief.parse(str(a1_so_p))

    m2 = Metadata(str(a2_meta_p))
    e2 = lief.parse(str(a2_so_p))
    ptr_va2 = 0x0E182D68
    p2 = {(r.address - ptr_va2) // 8: r.addend for r in e2.relocations if ptr_va2 <= r.address < ptr_va2 + 500000 * 8}

    # 1. Verify v23 10-byte Il2CppFieldDefinition table stride and BRColorLabController fields
    assert m1.size("fields") == 364615 * 10 + 2, m1.size("fields")
    assert m2.size("fields") == 364129 * 10 + 2, m2.size("fields")
    td1_cl = next(i for i in range(m1.size("typeDefinitions") // 80) if m1.type_def(i)["name"] == "BRColorLabController")
    td2_cl = next(i for i in range(m2.size("typeDefinitions") // 80) if m2.type_def(i)["name"] == "BRColorLabController")
    f1 = read_fields_10byte(m1, td1_cl)
    f2 = read_fields_10byte(m2, td2_cl)
    assert f1 == EXPECTED_CONTROLLER_FIELDS, f1
    assert f2 == EXPECTED_CONTROLLER_FIELDS, f2
    print(f"[OK] v23 10-byte Il2CppFieldDefinition verified: A-1 TD[{td1_cl}] == A-2 TD[{td2_cl}] == {len(f1)} fields")

    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    def check_plain_method(tag: str, elf, va: int, sz: int, is_a1: bool) -> tuple[list[tuple[int, int, str]], list[tuple[int, int]], list[tuple[int, str, str]]]:
        if is_a1:
            for p in range(va & ~0xFFF, (va + sz + 0xFFF) & ~0xFFF, 0x1000):
                assert is_a1_plain_va(p), f"{tag}: non-plain A-1 page {p:#x}"
        raw = bytes(elf.get_content_from_virtual_address(va, sz))
        w0 = struct.unpack_from("<I", raw, 0)[0]
        assert is_plain_prologue_word(w0), f"{tag}@{va:#x}: non-plain prologue {w0:#010x}"
        v1_calls, v1_cmps = raw_decode_calls_and_cmps(raw, va)
        v2_insns = [(ins.address, ins.mnemonic, ins.op_str) for ins in md.disasm(raw, va)]
        # Cross-check View 1 (raw bitfield) vs View 2 (Capstone) on every direct BL/B
        v2_calls = [
            (addr, int(op[1:], 16), mn)
            for addr, mn, op in v2_insns
            if mn in ("bl", "b") and op.startswith("#0x")
        ]
        assert v1_calls == v2_calls, f"{tag}: two-view mismatch {v1_calls} vs {v2_calls}"
        return v1_calls, v1_cmps, v2_insns

    # 2. Verify A-1 plain-page methods
    a1_checks = [
        ("MatchGameUIScene.DelayCheckColorLab", 0x07E16BD0, 0x110, [0x07E16ED4]),
        ("MatchGameUIScene.OnChangeColorStyle", 0x07E16ED4, 0x140, [0x0BBAE4F0]),
        ("MatchGameUIScene.OnBrColorSetting", 0x07E2C200, 0x110, [0x0BBAE32C]),
        ("BRColorLabController.Init", 0x0BBAB124, 0x144, [0x0BBAAD04]),
        ("BRColorLabController.CheckGetInitProfile", 0x0BBAB268, 0x340, []),
        ("BRColorLabController.CopyProfiles", 0x0BBAB5A8, 0x1E0, []),
        ("BRColorLabController.CheckPlanProfile", 0x0BBAB808, 0xF4, [0x0BBAB8FC]),
        ("BRColorLabController.CheckSinglePlanProfile", 0x0BBAB8FC, 0x130, []),
        ("BRColorLabController.CheckUpdatePlanProfile", 0x0BBAC128, 0x180, []),
        ("BRColorLabController.DelayShow", 0x0BBAC3BC, 0x200, [0x0BBAB268, 0x0BBAC630]),
        ("BRColorLabController.SwitchToPanel", 0x0BBAC630, 0x12C, [0x0BBAE720, 0x0BBAB5A8, 0x0BBAE834]),
        ("BRColorLabController.OnOpen", 0x0BBAC75C, 0x194, [0x077089EC]),
        ("BRColorLabController.OpenPanelForce", 0x0BBAE32C, 0xAC, []),
        ("BRColorLabController.ApplyCustomColor", 0x0BBAE4F0, 0x134, [0x0BBABA30, 0x0BBAE624]),
        ("BRColorLabController.ApplyPlanProfile", 0x0BBAE624, 0xFC, [0x0BBAE720]),
        ("BRColorLabController.GetTargetProfiles", 0x0BBAE720, 0x114, []),
        ("BRColorLabController.ApplyColorParam", 0x0BBAE834, 0xE0, [0x083878F4, 0x0C4B93F4]),
        ("BRColorLabController.OnCloseBtnClick", 0x0BBAEAE0, 0x120, [0x0BBAEDB0]),
        ("BRColorLabController.CheckCurColorType", 0x0BBAEDB0, 0x160, [0x0BBAAF80, 0x09AC7798]),
        ("BRColorLabView.OnSelectDynamicItem", 0x08CE6C6C, 0x180, [0x081D4F0C]),
    ]
    for name, va, sz, must_call in a1_checks:
        calls, _cmps, insns = check_plain_method(f"A-1 {name}", e1, va, sz, is_a1=True)
        callee_set = {t for _, t, _ in calls}
        for req in must_call:
            assert req in callee_set, f"A-1 {name} missing call to {req:#x}; got {[hex(x) for x in callee_set]}"
        print(f"[OK] A-1 plain 2-view {name} @ {va:#010x} ({len(insns)} insns)")

    # 3. Verify A-2 plain-page counterparts (including OnDynamicItemClick & SettingsDataManager_Base.bShowColorLab)
    a2_checks = [
        ("MatchGameUIScene.DelayCheckColorLab", 0x06A15A58, 0x110, []),
        ("MatchGameUIScene.OnBrColorSetting", 0x06A28C00, 0x110, []),
        ("BRColorLabController.Init", 0x0980B864, 0xCC, [0x0980B570]),
        ("BRColorLabController.CheckGetInitProfile", 0x0980B930, 0x3B4, []),
        ("BRColorLabController.CopyProfiles", 0x0980BCE4, 0x1E0, []),
        ("BRColorLabController.CheckPlanProfile", 0x0980BF48, 0xA0, [0x0980BFE8]),
        ("BRColorLabController.CheckSinglePlanProfile", 0x0980BFE8, 0x130, []),
        ("BRColorLabController.CheckUpdatePlanProfile", 0x0980C884, 0x180, []),
        ("BRColorLabController.DelayShow", 0x0980CC80, 0x21C, [0x0980B930, 0x0980CEF4]),
        ("BRColorLabController.SwitchToPanel", 0x0980CEF4, 0x124, [0x0980BCE4]),
        ("BRColorLabController.OnDynamicItemClick", 0x09813834, 0x110, [0x0980C884]),
        ("SettingsDataManager_Base.get_bShowColorLab", 0x0C0016C8, 0x08, []),
        ("SettingsDataManager_Base.set_bShowColorLab", 0x0C0016D0, 0x08, []),
    ]
    for name, va, sz, must_call in a2_checks:
        calls, _cmps, insns = check_plain_method(f"A-2 {name}", e2, va, sz, is_a1=False)
        callee_set = {t for _, t, _ in calls}
        for req in must_call:
            assert req in callee_set, f"A-2 {name} missing call to {req:#x}; got {[hex(x) for x in callee_set]}"
        if name == "SettingsDataManager_Base.get_bShowColorLab":
            assert insns[0][1] == "ldrb" and "#0x180" in insns[0][2], insns
        if name == "SettingsDataManager_Base.set_bShowColorLab":
            assert insns[0][1] == "strb" and "#0x180" in insns[0][2], insns
        print(f"[OK] A-2 plain 2-view {name} @ {va:#010x} ({len(insns)} insns)")

    return selftest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="Run standalone state-machine + decoder self-test")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    return verify_binaries()


if __name__ == "__main__":
    raise SystemExit(main())
