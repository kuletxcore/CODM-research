#!/usr/bin/env python3
"""Audit Customize Color (BRColorLabController / BRColorLabView) mode scoping,
neutral-tint (0 -> 10) slider readback, and Reset/Save/tab-switch state transitions.

 Modes:
   python3 scripts/brcolorlab_state_audit.py --selftest
       Run deterministic unit tests on synthetic ARM64 encodings, float32 UI
       round-trip maths, and controller state transitions (no game files read).

   python3 scripts/brcolorlab_state_audit.py
       Verify all T-57 claims directly against workspace/extracted/a1/ (A-1.9,
       A-1.10) and, if present, workspace/extracted/a2/ (A-2.6, A-2.7).
"""

from __future__ import annotations

import argparse
import colorsys
import math
import pathlib
import struct
import sys
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parent.parent
A1_META = ROOT / "workspace/extracted/a1/global-metadata.dat"
A1_SO = ROOT / "workspace/extracted/a1/libunity.so"
A2_META = ROOT / "workspace/extracted/a2/global-metadata.dat"
A2_SO = ROOT / "workspace/extracted/a2/libunity.so"


def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", float(x)))[0]


def fcvtzs_1000(x: float) -> int:
    prod = f32(f32(x) * f32(1000.0))
    return int(math.trunc(prod))


def decode_str64_imm(word: int) -> tuple[str, int, int, int] | None:
    """Decode 64-bit integer STR Xt, [Xn, #imm] across unsigned-offset,
    pre-indexed, and post-indexed ARM64 forms (independent of Capstone)."""
    if (word & 0xFFC00000) == 0xF9000000:
        imm12 = ((word >> 10) & 0xFFF) * 8
        rn = (word >> 5) & 0x1F
        rt = word & 0x1F
        return ("unsigned_offset", rt, rn, imm12)
    if (word & 0xFFE00C00) == 0xF8000C00:
        imm9 = (word >> 12) & 0x1FF
        if imm9 & 0x100:
            imm9 -= 0x200
        rn = (word >> 5) & 0x1F
        rt = word & 0x1F
        return ("pre_index", rt, rn, imm9)
    if (word & 0xFFE00C00) == 0xF8000400:
        imm9 = (word >> 12) & 0x1FF
        if imm9 & 0x100:
            imm9 -= 0x200
        rn = (word >> 5) & 0x1F
        rt = word & 0x1F
        return ("post_index", rt, rn, imm9)
    return None


def unity_hsv_to_rgb_hdr(h: float, s: float, v: float) -> tuple[float, float, float]:
    """Exact IEEE-754 float32 mirror of UnityEngine.Color.HSVToRGB (0xaa46700)."""
    h, s, v = f32(h), f32(s), f32(v)
    if s == 0.0:
        return (v, v, v)
    if v == 0.0:
        return (0.0, 0.0, 0.0)
    h6 = f32(h * f32(6.0))
    sector = int(math.floor(h6))
    frac = f32(h6 - f32(float(int(math.trunc(f32(math.floor(h6)))))))
    p = f32(f32(f32(1.0) - s) * v)
    q = f32(f32(f32(1.0) - f32(s * frac)) * v)
    t = f32(f32(f32(1.0) - f32(s * f32(f32(1.0) - frac))) * v)
    m = sector % 6
    if m == 0:
        return (v, t, p)
    if m == 1:
        return (q, v, p)
    if m == 2:
        return (p, v, t)
    if m == 3:
        return (p, q, v)
    if m == 4:
        return (t, p, v)
    return (v, p, q)


def unity_rgb_to_hsv(r: float, g: float, b: float) -> tuple[float, float, float]:
    """Exact IEEE-754 float32 mirror of UnityEngine.Color.RGBToHSV (0xaa46548)."""
    r, g, b = f32(r), f32(g), f32(b)
    if b > g and b > r:
        v = b
        if v == 0.0:
            return (0.0, 0.0, 0.0)
        mn = g if r > g else r
        d = f32(v - mn)
        if d == 0.0:
            return (0.0, 0.0, v)
        s = f32(d / v)
        h = f32(f32(f32(r - g) / d + f32(4.0)) / f32(6.0))
    elif g > r:
        v = g
        if v == 0.0:
            return (0.0, 0.0, 0.0)
        mn = r if b > r else b
        d = f32(v - mn)
        if d == 0.0:
            return (0.0, 0.0, v)
        s = f32(d / v)
        h = f32(f32(f32(b - r) / d + f32(2.0)) / f32(6.0))
    else:
        v = r
        if v == 0.0:
            return (0.0, 0.0, 0.0)
        mn = b if g > b else g
        d = f32(v - mn)
        if d == 0.0:
            return (0.0, 0.0, v)
        s = f32(d / v)
        h = f32(f32(f32(g - b) / d) / f32(6.0))
    if h < 0.0:
        h = f32(h + f32(1.0))
    return (h, s, v)


@dataclass
class ColorKeyModel:
    r: float = 1.0
    g: float = 1.0
    b: float = 1.0
    bri: float = 0.0
    sat: float = 1.0
    range_x: float = 0.0
    range_y: float = 1.6

    def copy(self) -> "ColorKeyModel":
        return ColorKeyModel(
            self.r, self.g, self.b, self.bri, self.sat, self.range_x, self.range_y
        )

    def to_prefs_quad(self) -> tuple[int, int, int, int]:
        h, s, _ = unity_rgb_to_hsv(self.r, self.g, self.b)
        return (
            fcvtzs_1000(h),
            fcvtzs_1000(s),
            fcvtzs_1000(self.bri),
            fcvtzs_1000(self.sat),
        )


@dataclass
class ZoneSliders:
    swatch_idx: int = 0
    hue_bar: float = 0.0
    tint_bar: float = 0.01
    sat_bar: float = 0.5
    bri_bar: float = 0.5

    def load_from_key(self, key: ColorKeyModel) -> None:
        """Model BRColorLabView.OnColorProfileChange (0x8ce6050):
        Slider.Set(value, sendCallback=False) parks TintBar in [0.01f, 1.0f]
        without firing controller change callbacks."""
        h, s, _ = unity_rgb_to_hsv(key.r, key.g, key.b)
        idx = int(math.trunc(f32(f32(h * f32(360.0)) / f32(45.0))))
        if idx >= 8:
            idx = 7
        if idx < 0:
            idx = 0
        self.swatch_idx = idx
        hue_local = f32(f32(h - f32(idx * f32(0.125))) / f32(0.125))
        self.hue_bar = min(max(hue_local, 0.0), 1.0)
        self.tint_bar = min(max(s, f32(0.01)), 1.0)
        self.sat_bar = min(max(f32(key.sat / f32(2.0)), 0.0), 1.0)
        self.bri_bar = min(max(f32(f32(key.bri + f32(1.0)) / f32(2.0)), 0.0), 1.0)

    def read_back_key(self, prev_range: tuple[float, float]) -> ColorKeyModel:
        """Model GetMasterColorKey (0x8ce67f0) / GetCurAdvanceColorKey (0x8ce6910)."""
        h = f32(f32(f32(self.hue_bar + float(self.swatch_idx)) * f32(45.0)) / f32(360.0))
        s = f32(self.tint_bar)
        r, g, b = unity_hsv_to_rgb_hdr(h, s, 1.0)
        bri = f32(f32(self.bri_bar * f32(2.0)) - f32(1.0))
        sat = f32(self.sat_bar * f32(2.0))
        return ColorKeyModel(r, g, b, bri, sat, prev_range[0], prev_range[1])


@dataclass
class ProfileModel:
    master: ColorKeyModel = field(default_factory=lambda: ColorKeyModel(range_x=0.0, range_y=1.6))
    dark: ColorKeyModel = field(default_factory=lambda: ColorKeyModel(range_x=0.0, range_y=0.03))
    middle: ColorKeyModel = field(default_factory=lambda: ColorKeyModel(range_x=0.3, range_y=1.0))
    bright: ColorKeyModel = field(default_factory=lambda: ColorKeyModel(range_x=1.5, range_y=1.6))

    def copy(self) -> "ProfileModel":
        return ProfileModel(
            self.master.copy(), self.dark.copy(), self.middle.copy(), self.bright.copy()
        )


class ControllerStateModel:
    """Exact state-machine model of BRColorLabController's working copy,
    5 plan lists, clean flags (+0xe8), and mode-prefixed PlayerPrefs."""

    def __init__(self, mode: str = "BR") -> None:
        self.mode_prefix = {"MP": "MP_", "DMZ": "DMZ_", "BR": ""}[mode]
        self.init_profiles = [ProfileModel() for _ in range(5)]
        self.plan_profiles = {
            p: [prof.copy() for prof in self.init_profiles] for p in range(1, 6)
        }
        self.cur_profiles = [prof.copy() for prof in self.init_profiles]
        self.clean_flags = [1, 1, 1, 1, 1]  # +0xe8 byte[], initialized to 1 in Init()
        self.cur_plan = 1
        self.cur_style = 0
        self.prefs: dict[str, int] = {}

    def plan_key(self, plan: int) -> str:
        return f"{self.mode_prefix}PlanProfiles{plan}"

    def dirty_profile(self) -> None:
        self.clean_flags[self.cur_plan - 1] = 0

    def switch_to_panel(self, plan: int) -> None:
        # SwitchToPanel (0xbbac630): copies PlanProfiles{plan} -> CurProfiles
        # without saving CurProfiles to the previous plan or touching clean_flags.
        self.cur_plan = plan
        self.cur_profiles = [p.copy() for p in self.plan_profiles[plan]]

    def on_dynamic_item_click(self, style_idx: int) -> None:
        # OnDynamicItemClick (0xbbb2de0): saves and restores clean_flags[cur_plan - 1].
        saved_clean = self.clean_flags[self.cur_plan - 1]
        self.cur_style = style_idx
        self.clean_flags[self.cur_plan - 1] = saved_clean

    def on_base_save_click(self) -> None:
        # OnBaseSaveBtnClick -> SaveCurProfiles (0xbbaf16c) -> SaveToLocal_New (0xbbafcd0)
        key = self.plan_key(self.cur_plan)
        self.prefs[key] = self.cur_style
        self.prefs[f"{key}_Profile{self.cur_style}"] = 1
        prof = self.cur_profiles[self.cur_style]
        for gname, ck in (
            ("Master", prof.master),
            ("Dark", prof.dark),
            ("Middle", prof.middle),
            ("Bright", prof.bright),
        ):
            for idx, val in enumerate(ck.to_prefs_quad()):
                self.prefs[f"{key}_{gname}{idx}"] = val
        self.plan_profiles[self.cur_plan] = [p.copy() for p in self.cur_profiles]
        self.clean_flags[self.cur_plan - 1] = 1

    def on_reset_click(self) -> None:
        # OnResetBtnClick (0xbbb3020): resets PlanProfiles{cur_plan} and CurProfiles
        # from InitColorProfiles and sets clean_flags[cur_plan - 1] = 1, without
        # writing or deleting any PlayerPrefs keys.
        self.plan_profiles[self.cur_plan] = [p.copy() for p in self.init_profiles]
        self.cur_profiles = [p.copy() for p in self.plan_profiles[self.cur_plan]]
        self.clean_flags[self.cur_plan - 1] = 1

    def close_needs_save_prompt(self) -> bool:
        return self.clean_flags[self.cur_plan - 1] == 0


def run_selftest() -> int:
    checks: list[tuple[str, bool]] = []

    # 1. ARM64 pre-indexed store vs unsigned-offset store at +0xf0
    #    0xf9007a60 = str x0, [x19, #0xf0]   (unsigned offset, as in .ctor)
    #    0xf80f0e60 = str x0, [x19, #0xf0]!  (pre-indexed, as in Init @ 0xbbab1e4)
    #    0xf80f0d00 = str x0, [x8, #0xf0]!   (pre-indexed, as in CheckPlanProfile @ 0xbbab838)
    u_off = decode_str64_imm(0xF9007A60)
    pre_19 = decode_str64_imm(0xF80F0E60)
    pre_8 = decode_str64_imm(0xF80F0D00)
    checks.append(("ARM64 unsigned STR [x19,#0xf0]", u_off == ("unsigned_offset", 0, 19, 0xF0)))
    checks.append(("ARM64 pre-index STR [x19,#0xf0]!", pre_19 == ("pre_index", 0, 19, 0xF0)))
    checks.append(("ARM64 pre-index STR [x8,#0xf0]!", pre_8 == ("pre_index", 0, 8, 0xF0)))

    # 2. Neutral group untouched vs Brightness-only edit vs Range-only edit
    neutral = ColorKeyModel()  # white (1,1,1), bri=0, sat=1
    sliders = ZoneSliders()
    sliders.load_from_key(neutral)
    checks.append(("OnColorProfileChange parks neutral TintBar at 0.01f", sliders.tint_bar == f32(0.01)))
    checks.append(("Untouched neutral key saves as 0_0_0_1000", neutral.to_prefs_quad() == (0, 0, 0, 1000)))

    # Simulate user moving ONLY Brightness to +0.20 (bri_bar = 0.60) in a neutral group
    sliders.bri_bar = f32(0.60)
    mutated = sliders.read_back_key((neutral.range_x, neutral.range_y))
    quad = mutated.to_prefs_quad()
    l601 = 0.299 * mutated.r + 0.587 * mutated.g + 0.114 * mutated.b
    g_bits = struct.unpack("<I", struct.pack("<f", mutated.g))[0]
    checks.append(("Brightness-only edit sets in-memory RGB=(1, 0x3f7d70a4, 0x3f7d70a4)", g_bits == 0x3F7D70A4))
    checks.append(("HSVToRGB->RGBToHSV->fcvtzs(s*1000f) saves 0.01f floor as 0_9", quad[:2] == (0, 9)))
    checks.append(("Brightness-only edit preserves bri=200, sat=1000", quad[2:] == (200, 1000)))
    checks.append(("Promoted 1% red tint dims Rec.601 zone luma to ~0.99299", abs(l601 - 0.99299) < 1e-5))

    # 3. Mode prefix scoping across MP, DMZ, BR
    c_mp = ControllerStateModel("MP")
    c_dmz = ControllerStateModel("DMZ")
    c_br = ControllerStateModel("BR")
    checks.append(
        (
            "Three distinct mode prefixes (MP_, DMZ_, bare)",
            (c_mp.plan_key(2), c_dmz.plan_key(2), c_br.plan_key(2))
            == ("MP_PlanProfiles2", "DMZ_PlanProfiles2", "PlanProfiles2"),
        )
    )

    # 4. SwitchToPanel drops unsaved CurProfiles edits while leaving clean_flags[prev-1] == 0
    c_br.cur_profiles[0].master.bri = f32(0.5)
    c_br.dirty_profile()
    c_br.switch_to_panel(2)
    c_br.switch_to_panel(1)
    checks.append(
        (
            "SwitchToPanel(2)->SwitchToPanel(1) reverts unsaved CurProfiles edit",
            c_br.cur_profiles[0].master.bri == 0.0,
        )
    )
    checks.append(
        (
            "SwitchToPanel leaves Plan 1 clean_flag dirty (0)",
            c_br.clean_flags[0] == 0 and c_br.close_needs_save_prompt(),
        )
    )

    # 5. OnDynamicItemClick preserves clean_flag, so style-only switch stays clean (1)
    c_style = ControllerStateModel("MP")
    c_style.on_dynamic_item_click(3)
    checks.append(
        (
            "OnDynamicItemClick(3) leaves clean plan marked clean (no close prompt)",
            c_style.cur_style == 3 and not c_style.close_needs_save_prompt(),
        )
    )

    # 6. OnResetBtnClick resets memory & marks clean without updating PlayerPrefs
    c_rst = ControllerStateModel("DMZ")
    c_rst.cur_profiles[0].dark.bri = f32(0.4)
    c_rst.dirty_profile()
    c_rst.on_base_save_click()
    saved_before_reset = dict(c_rst.prefs)
    c_rst.on_reset_click()
    checks.append(
        (
            "OnResetBtnClick restores memory to InitColorProfiles and marks clean",
            c_rst.cur_profiles[0].dark.bri == 0.0 and not c_rst.close_needs_save_prompt(),
        )
    )
    checks.append(
        (
            "OnResetBtnClick leaves previously saved PlayerPrefs untouched",
            c_rst.prefs == saved_before_reset and c_rst.prefs["DMZ_PlanProfiles1_Dark2"] == 400,
        )
    )

    failed = 0
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
        if not ok:
            failed += 1
    print(f"\nSelftest summary: {len(checks) - failed}/{len(checks)} passed")
    return 1 if failed else 0


def audit_live_binaries() -> int:
    if not (A1_META.is_file() and A1_SO.is_file()):
        print("A-1 workspace binaries not found; run scripts/assemble_apk.sh first.", file=sys.stderr)
        return 2

    sys.path.insert(0, str(ROOT / "scripts"))
    import bcgs_uniforms  # type: ignore

    bcgs_uniforms.META = str(A1_META)
    bcgs_uniforms.SO = str(A1_SO)
    b = bcgs_uniforms.Bin()

    print("=== Live A-1.9 + A-1.10 verification (Capstone + raw ARM64 bitfields) ===")
    # 1. Pre-indexed write-barrier stores to m_CurrentModePrefix (+0xf0)
    for label, fn_va, store_va, expected_rn in [
        ("BRColorLabController..ctor", 0xBBAA92C, 0xBBAAC28, 9),
        ("BRColorLabController.Init", 0xBBAB124, 0xBBAB1E4, 19),
        ("BRColorLabController.CheckPlanProfile", 0xBBAB808, 0xBBAB838, 8),
    ]:
        ins = b.dis(store_va, 4)[0]
        word = struct.unpack("<I", bytes(ins.bytes))[0]
        dec = decode_str64_imm(word)
        print(f"  {label:40s} @ {store_va:#010x}: word={word:#010x}  {ins.mnemonic} {ins.op_str}  decoded={dec}")
        assert dec is not None and dec[2] == expected_rn and dec[3] == 0xF0

    # 2. GetCurrentModePrefix literal list 0x76f3
    mul_off = struct.unpack_from("<i", b.meta, 0xC0)[0]
    mup_off = struct.unpack_from("<i", b.meta, 0xC8)[0]
    sl_off = struct.unpack_from("<i", b.meta, 0x08)[0]
    sld_off = struct.unpack_from("<i", b.meta, 0x10)[0]
    start, count = struct.unpack_from("<IH", b.meta, mul_off + 0x76F3 * 6)
    lits = []
    for i in range(count):
        _, enc = struct.unpack_from("<II", b.meta, mup_off + (start + i) * 8)
        if ((enc >> 29) & 7) == 5:
            idx = enc & 0x1FFFFFFF
            ln, doff = struct.unpack_from("<Ii", b.meta, sl_off + idx * 8)
            lits.append(b.meta[sld_off + doff : sld_off + doff + ln].decode("utf-8", "replace"))
    print(f"  GetCurrentModePrefix (list 0x76f3) string literals: {lits}")
    assert set(lits) == {"MP_", "DMZ_"}

    # 3. OnColorProfileChange 0.01f floor (.rodata 0x3be190) and Slider.Set(v, sendCallback=false)
    b.f.seek(b.va2off(0x3BE190))
    ro_raw = b.f.read(4)
    ro_u32 = struct.unpack("<I", ro_raw)[0]
    ro_f32 = struct.unpack("<f", ro_raw)[0]
    print(f"  A-1.10 .rodata 0x3be190: u32={ro_u32:#010x} float32={ro_f32!r}")
    assert ro_u32 == 0x3C23D70A

    ins_map = {ins.address: f"{ins.mnemonic} {ins.op_str}" for ins in b.dis(0x8CE6050, 0x620)}
    for addr in (0x8CE6224, 0x8CE622C, 0x8CE62F4, 0x8CE62F8, 0x8CE630C, 0x8CE661C):
        print(f"  OnColorProfileChange @ {addr:#010x}: {ins_map.get(addr)}")
    assert "#0x120]" in ins_map[0x8CE6224] and "w1, wzr" in ins_map[0x8CE622C]
    assert "#0x190]" in ins_map[0x8CE62F8] and "w1, wzr" in ins_map[0x8CE661C]

    # 4. SaveToLocal_New unconditional 4-group SaveColorKeyToPrefs calls (0xbbb0038..0xbbb0090)
    save_ins = {ins.address: f"{ins.mnemonic} {ins.op_str}" for ins in b.dis(0xBBB0030, 0x70)}
    save_calls = [a for a, s in sorted(save_ins.items()) if s == "bl #0xbbb01e8"]
    print(f"  SaveToLocal_New -> SaveColorKeyToPrefs call sites: {[hex(x) for x in save_calls]}")
    assert save_calls == [0xBBB004C, 0xBBB0064, 0xBBB007C, 0xBBB0094]

    # 5. RegisterDelegates list 0x770a: shared Reset/Save wired; OnAdvancedResetClick/SaveClick unwired stubs
    TD_OFF, M_OFF = 0x2FB3214, 0xC9F148
    r_start, r_cnt = struct.unpack_from("<IH", b.meta, mul_off + 0x770A * 6)
    wired_methods = []
    for i in range(r_cnt):
        _, enc = struct.unpack_from("<II", b.meta, mup_off + (r_start + i) * 8)
        if ((enc >> 29) & 7) == 3:
            val = enc & 0x1FFFFFFF
            nm_off = struct.unpack_from("<i", b.meta, M_OFF + val * 42)[0]
            wired_methods.append(b.ident(nm_off))
    print(f"  RegisterDelegates (list 0x770a) wired handlers ({len(wired_methods)}): "
          f"Reset={'OnResetBtnClick' in wired_methods}, BaseSave={'OnBaseSaveBtnClick' in wired_methods}, "
          f"AdvReset={'OnAdvancedResetClick' in wired_methods}, AdvSave={'OnAdvancedSaveClick' in wired_methods}")
    assert "OnResetBtnClick" in wired_methods and "OnBaseSaveBtnClick" in wired_methods
    assert "OnAdvancedResetClick" not in wired_methods and "OnAdvancedSaveClick" not in wired_methods
    assert b.dis(0xBBB3370, 4)[0].mnemonic == "ret"
    assert b.dis(0xBBB33C4, 4)[0].mnemonic == "ret"

    # 6. Cross-check A-2.6 + A-2.7 if available
    if A2_META.is_file() and A2_SO.is_file():
        import lief  # type: ignore

        d2 = A2_SO.read_bytes()
        elf2 = lief.ELF.parse(str(A2_SO))
        segs2 = [
            (s.virtual_address, s.virtual_address + s.physical_size, s.file_offset)
            for s in elf2.segments
            if str(s.type).endswith("LOAD")
        ]

        def va2off2(va: int) -> int:
            for lo, hi, off in segs2:
                if lo <= va < hi:
                    return off + (va - lo)
            raise ValueError(hex(va))

        w_init2 = struct.unpack_from("<I", d2, va2off2(0x980B91C))[0]
        w_chk2 = struct.unpack_from("<I", d2, va2off2(0x980BF88))[0]
        ro2 = struct.unpack_from("<I", d2, va2off2(0x6AA80C))[0]
        print("\n=== Cross-check A-2.6 + A-2.7 ===")
        print(f"  A-2 Init @ 0x980b91c: {decode_str64_imm(w_init2)}")
        print(f"  A-2 CheckPlanProfile @ 0x980bf88: {decode_str64_imm(w_chk2)}")
        print(f"  A-2 .rodata 0x6aa80c: {ro2:#010x}")
        assert decode_str64_imm(w_init2) == ("pre_index", 0, 19, 0xF0)
        assert decode_str64_imm(w_chk2) == ("pre_index", 0, 8, 0xF0)
        assert ro2 == 0x3C23D70A

    print("\nAll live binary assertions passed.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true", help="run unit tests without game files")
    args = ap.parse_args()
    if args.selftest:
        return run_selftest()
    rc = run_selftest()
    if rc != 0:
        return rc
    print()
    return audit_live_binaries()


if __name__ == "__main__":
    raise SystemExit(main())
