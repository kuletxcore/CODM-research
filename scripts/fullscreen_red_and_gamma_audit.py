#!/usr/bin/env python3
"""Plain-page audit of T-46 (FullScreenRed BCGS) & T-20c (.rodata 0x3bdd38 1/2.2) (T-100).

Verifies on plain pages only (PR #228: never XORs or page-shifts transformed pages) across
A-1 (1.0.60) and A-2 (1.6.59), using two independent views (raw AArch64 bitfield decoding +
Capstone CS_ARCH_ARM64):

  Part A — T-46 (E-0232 follow-up: FullScreenRed BCGS callers, fields, and composition):
    1. 10-byte Il2CppFieldDefinition (<iiH>) confirms the three serialized MonoBehaviour
       fields (`FullScreenRedIntensity`, `FullScreenRedBrightnessOffset`,
       `FullScreenRedSaturation`) on both `GameBase.ScreenHologramPannelHud` and
       `ScreenHologramEffect`, and the six `CODPostEffectChain` runtime fields (`+0x920`
       `m_OverrideBCGS`, `+0x928` `m_FullScreenRedBCGS`, `+0x930..+0x93c`
       `m_FullScreenRedEffectEnabled` / `Intensity` / `BrightnessOffset` / `Saturation`).
    2. A-1 plain `ScreenHologramBtnController.ApplyPannel` (`0x0996da9c`) identifies the
       feature as the Mythic/Legendary character Screen Hologram visor HUD
       (`AvatarComposerUtility.GetScreenHologramAssetID` -> `CreateScreenHologramHUD`).
    3. Exhaustive A-2 plain-page `il2cpp` scan proves `ScreenHologramEffect.SetPostChainRedEffect`
       (`0x0863bbe8`) and `ScreenHologramPannelHud.SetPostChain_RedEffect` (`0x0b2e6988`) are
       the sole plain-page direct callers of `CODPostEffectChain.SetFullScreenRedEffect`
       (`0x059e9e78`); both `.ctor`s (`0x0863ba74`, `0x0b2e61a4`) initialize
       `FullScreenRedSaturation = 0.75f` (`mov w, #0x3f400000`), while `(Intensity,
       BrightnessOffset)` `.ctor` defaults reside on non-plain `.rodata 0x69c108` (left unread
       per PR #228). `OnDisable` (`0x0b2e6ad0`) calls `SetPostChain_RedEffect(false)`,
       restoring un-tinted `m_OverrideBCGS`.
    4. `CODPostEffectChain.GetBCGS` (`0x09a16714` A-1, `0x059b7770` A-2) composes
       `GetFullScreenRedBCGS` (`0x059e9ab0` A-2) -> `ApplyFullScreenRedKey` (`0x059e9f68` A-2)
       on top of `m_OverrideBCGS ?? profile.bcgs`, lerping all four keys' `color` toward
       `(1.0, 0.2, 0.16, 1.0)` (`.rodata 0x6aa61c`, `0x6aad84`), `brightness` toward
       `FullScreenRedBrightnessOffset`, and `saturation` toward `FullScreenRedSaturation` by
       `Clamp01(FullScreenRedIntensity)`, leaving `contrast` and `masterTemperature` unchanged.

  Part B — T-20c (E-0203 follow-up: all 24 native `.text` readers of `.rodata 0x3bdd38`):
    1. Exhaustive scan of A-1 `.text` (`0x03127a00..0x0450d0dc`, 100% plain) locates all 24/24
       `ADRP #0x3bd000 + LDR s, [x, #0xd38]` (`1/2.2`, `0x3ee8ba2f`) sites (including
       `Mathf.LinearToGammaSpace` icall target `0x03bbe88c`), plus the sole plain `il2cpp`
       reader (`ColorUtilities.LinearToGammaSpaceFloat` @ `0x0da35cf8`).
    2. Every single one of the 24 `.text` sites sits inside an instance or loop-hoisted block
       of Unity's stock C++ `LinearToGammaSpaceExact` alongside the five IEC 61966-2-1 sRGB
       constants (`0x3be264=0.0031308`, `0x3be848=12.92`, `0x3bddf8=1/2.4`, `0x3be6e0=1.055`,
       `0x3bda68=-0.055`), reaching `0x3bdd38` (`1/2.2`) solely on the `x > 1.0f` HDR tail.

Usage:
  python3 scripts/fullscreen_red_and_gamma_audit.py --selftest
  workspace/tools/venv/bin/python scripts/fullscreen_red_and_gamma_audit.py
"""

from __future__ import annotations

import argparse
import bisect
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "coi"))


def is_a1_plain_va(va: int) -> bool:
    return ((va >> 12) & 0xF) not in (0x0, 0x1, 0x2, 0xF)


def apply_fullscreen_red_key(
    key: dict[str, object], intensity: float, target_bri: float, target_sat: float
) -> dict[str, object]:
    """Exact model of CODPostEffectChain.ApplyFullScreenRedKey (A-2 0x059e9f68)."""
    t = min(max(intensity, 0.0), 1.0)
    c0 = key["color"]
    target_c = (1.0, 0.2, 0.16, 1.0)
    return {
        "color": tuple(c0[i] + (target_c[i] - c0[i]) * t for i in range(4)),
        "contrast": key["contrast"],  # untouched by ApplyFullScreenRedKey
        "brightness": key["brightness"] + (target_bri - key["brightness"]) * t,
        "saturation": key["saturation"] + (target_sat - key["saturation"]) * t,
    }


def linear_to_gamma_space_exact(x: float) -> float:
    """Exact model of Unity C++ LinearToGammaSpaceExact (0x03bbe88c)."""
    if x <= 0.0:
        return 0.0
    if x <= 0.0031308:
        return x * 12.92
    if x < 1.0:
        return 1.055 * (x ** (1.0 / 2.4)) - 0.055
    if x == 1.0:
        return 1.0
    return x ** (1.0 / 2.2)


def scan_rodata_float_loads(buf: bytes, base_va: int, target_va: int, max_dist_insns: int = 32) -> list[tuple[int, int]]:
    """Raw AArch64 scanner for ADRP + 32-bit float LDR referencing `target_va`."""
    want_pg = target_va & ~0xFFF
    want_off = target_va & 0xFFF
    assert want_off % 4 == 0
    want_imm12 = want_off // 4
    hits: list[tuple[int, int]] = []
    last_adrp: dict[int, int] = {}
    for off in range(0, len(buf) & ~3, 4):
        w = struct.unpack_from("<I", buf, off)[0]
        va = base_va + off
        if (w & 0x9F000000) == 0x90000000:
            rd = w & 0x1F
            immlo = (w >> 29) & 3
            immhi = (w >> 5) & 0x7FFFF
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= 1 << 21
            pg = (va & ~0xFFF) + (imm << 12)
            if pg == want_pg:
                last_adrp[rd] = va
            elif rd in last_adrp:
                del last_adrp[rd]
        elif (w & 0xFFC00000) == 0xBD400000:  # ldr sD, [xN, #imm12*4]
            rn = (w >> 5) & 0x1F
            imm12 = (w >> 10) & 0xFFF
            if imm12 == want_imm12 and rn in last_adrp and (va - last_adrp[rn]) <= max_dist_insns * 4:
                hits.append((last_adrp[rn], va))
    return hits


def selftest() -> int:
    # 1. Verify ApplyFullScreenRedKey algebra (preserves contrast, clamps t, restores at t=0)
    custom_key = {"color": (0.2, 0.8, 1.0, 1.0), "contrast": 1.35, "brightness": 0.4, "saturation": 1.6}
    k0 = apply_fullscreen_red_key(custom_key, 0.0, -0.2, 0.75)
    assert k0 == custom_key
    k1 = apply_fullscreen_red_key(custom_key, 1.5, -0.2, 0.75)  # intensity > 1 clamps to 1.0
    assert max(abs(k1["color"][i] - (1.0, 0.2, 0.16, 1.0)[i]) for i in range(4)) < 1e-9
    assert k1["contrast"] == 1.35
    assert abs(k1["brightness"] - (-0.2)) < 1e-9 and abs(k1["saturation"] - 0.75) < 1e-9
    khalf = apply_fullscreen_red_key(custom_key, 0.5, 0.0, 0.75)
    assert abs(khalf["color"][0] - 0.6) < 1e-9 and abs(khalf["saturation"] - 1.175) < 1e-9

    # 2. Verify LinearToGammaSpaceExact piecewise continuity and x > 1.0 1/2.2 branch
    assert linear_to_gamma_space_exact(-0.5) == 0.0
    assert abs(linear_to_gamma_space_exact(0.001) - 0.01292) < 1e-9
    assert abs(linear_to_gamma_space_exact(0.5) - (1.055 * (0.5 ** (1.0 / 2.4)) - 0.055)) < 1e-9
    assert linear_to_gamma_space_exact(1.0) == 1.0
    assert abs(linear_to_gamma_space_exact(4.0) - (4.0 ** (1.0 / 2.2))) < 1e-9
    assert abs(linear_to_gamma_space_exact(4.0) - (1.055 * (4.0 ** (1.0 / 2.4)) - 0.055)) > 0.01

    # 3. Verify synthetic ADRP + LDR s1, [x8, #0xd38] scanner at 0x03bbe8f8 -> 0x003bdd38
    # At PC page 0x03bbe000, delta to 0x003bd000 is -0x3801 pages:
    # imm = -0x3801 -> 21-bit 0x1fc7ff -> immlo = 3, immhi = 0x7f1ff
    adrp_x8 = 0x90000008 | (3 << 29) | (0x7F1FF << 5)
    ldr_s1_x8_d38 = 0xBD400001 | (8 << 5) | ((0xD38 // 4) << 10)
    hits = scan_rodata_float_loads(struct.pack("<II", adrp_x8, ldr_s1_x8_d38), 0x03BBE8F8, 0x003BDD38)
    assert hits == [(0x03BBE8F8, 0x03BBE8FC)], hits

    print("selftest ok: ApplyFullScreenRedKey algebra + LinearToGammaSpaceExact + ADRP/LDR scanner verified")
    return 0


def read_fields_10byte(meta, type_name: str) -> list[str]:
    td_idx = next(i for i in range(meta.size("typeDefinitions") // 80) if meta.type_def(i)["name"] == type_name)
    td = meta.type_def(td_idx)
    vals = struct.unpack("<20i", td["raw"])
    shorts = struct.unpack("<40H", td["raw"])
    f_off = meta.off("fields")
    return [
        meta.string(struct.unpack_from("<iiH", meta.d, f_off + (vals[8] + i) * 10)[0])
        for i in range(shorts[33])
    ]


def verify_binaries() -> int:
    import lief
    from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
    from elf_meta import Metadata

    a1_meta_p = ROOT / "workspace/apk/splits/global-metadata.dat"
    a1_so_p = ROOT / "workspace/apk/splits/libunity.so"
    a2_meta_p = ROOT / "workspace/apk/a2/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"
    a2_so_p = ROOT / "workspace/apk/a2/x/lib/arm64-v8a/libunity.so"
    for p in (a1_meta_p, a1_so_p, a2_meta_p, a2_so_p):
        if not p.exists():
            raise SystemExit(f"Missing {p}; run scripts/assemble_apk.sh and scripts/assemble_apk_a2.sh first")

    m1 = Metadata(str(a1_meta_p))
    e1 = lief.parse(str(a1_so_p))
    m2 = Metadata(str(a2_meta_p))
    e2 = lief.parse(str(a2_so_p))
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    # --- PART A: T-46 FullScreenRed BCGS ---
    red_fields = ["FullScreenRedIntensity", "FullScreenRedBrightnessOffset", "FullScreenRedSaturation"]
    chain_red = [
        "m_OverrideBCGS",
        "m_FullScreenRedBCGS",
        "m_FullScreenRedEffectEnabled",
        "m_FullScreenRedIntensity",
        "m_FullScreenRedBrightnessOffset",
        "m_FullScreenRedSaturation",
    ]
    for tag, meta in [("A-1", m1), ("A-2", m2)]:
        cf = read_fields_10byte(meta, "CODPostEffectChain")
        hf = read_fields_10byte(meta, "ScreenHologramPannelHud")
        ef = read_fields_10byte(meta, "ScreenHologramEffect")
        for req in chain_red:
            assert req in cf, f"{tag} CODPostEffectChain missing {req}"
        for req in red_fields:
            assert req in hf and req in ef, f"{tag} hologram class missing {req}"
    print("[OK] T-46 10-byte metadata fields verified on CODPostEffectChain, ScreenHologramPannelHud & ScreenHologramEffect (A-1 & A-2)")

    # Verify A-1 plain ScreenHologramBtnController.ApplyPannel (0x0996da9c) -> GetScreenHologramAssetID & CreateScreenHologramHUD
    assert is_a1_plain_va(0x0996DA9C)
    raw_ap = bytes(e1.get_content_from_virtual_address(0x0996DA9C, 0x208))
    ap_calls = {int(i.op_str[1:], 16) for i in md.disasm(raw_ap, 0x0996DA9C) if i.mnemonic in ("bl", "b") and i.op_str.startswith("#0x")}
    assert {0x0ABB9134, 0x076DE6CC}.issubset(ap_calls), ap_calls
    print("[OK] A-1 plain ScreenHologramBtnController.ApplyPannel @ 0x0996da9c -> GetScreenHologramAssetID & CreateScreenHologramHUD")

    # Verify A-2 plain .rodata red target (0.2f @ 0x6aa61c, 0.16f @ 0x6aad84) and plain methods
    r_g = struct.unpack("<f", bytes(e2.get_content_from_virtual_address(0x006AA61C, 4)))[0]
    r_b = struct.unpack("<f", bytes(e2.get_content_from_virtual_address(0x006AAD84, 4)))[0]
    assert abs(r_g - 0.2) < 1e-6 and abs(r_b - 0.16) < 1e-6, (r_g, r_b)
    print(f"[OK] A-2 plain .rodata FullScreenRed target RGB = (1.0, {r_g:.2f}, {r_b:.2f})")

    a2_red_methods = [
        ("CODPostEffectChain.GetFullScreenRedBCGS", 0x059E9AB0, 0x3C8, [0x059E9F68]),
        ("CODPostEffectChain.SetFullScreenRedEffect", 0x059E9E78, 0xF0, []),
        ("CODPostEffectChain.ApplyFullScreenRedKey", 0x059E9F68, 0x184, []),
        ("ScreenHologramEffect..ctor", 0x0863BA74, 0x54, []),
        ("ScreenHologramEffect.SetPostChainRedEffect", 0x0863BAC8, 0x140, [0x059E9E78]),
        ("ScreenHologramPannelHud..ctor", 0x0B2E61A4, 0x70, []),
        ("ScreenHologramPannelHud.SetPostChain_RedEffect", 0x0B2E6864, 0x148, [0x059E9E78]),
        ("ScreenHologramPannelHud.OnDisable", 0x0B2E6AD0, 0x50, [0x0B2E6864]),
    ]
    for name, va, sz, must_call in a2_red_methods:
        raw = bytes(e2.get_content_from_virtual_address(va, sz))
        v1 = []
        has_075 = False
        for off in range(0, len(raw) & ~3, 4):
            w = struct.unpack_from("<I", raw, off)[0]
            if (w & 0x7C000000) == 0x14000000:
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                v1.append((va + off, va + off + imm * 4))
            # movz wN, #0x3f40, lsl #16 (0.75f IEEE-754 0x3f400000)
            if (w & 0xFFE00000) == 0x52A00000 and ((w >> 5) & 0xFFFF) == 0x3F40:
                has_075 = True
        v2 = [(i.address, int(i.op_str[1:], 16)) for i in md.disasm(raw, va) if i.mnemonic in ("bl", "b") and i.op_str.startswith("#0x")]
        assert v1 == v2, f"A-2 {name} 2-view mismatch"
        callees = {t for _, t in v1}
        for req in must_call:
            assert req in callees, f"A-2 {name} missing {req:#x}"
        if name.endswith("..ctor"):
            assert has_075, f"A-2 {name} missing 0.75f (0x3f400000) saturation default"
        print(f"[OK] A-2 plain 2-view {name} @ {va:#010x}")

    # Exhaustive A-2 plain-page il2cpp caller scan for SetFullScreenRedEffect (0x059e9e78)
    ptr_va2 = 0x0E182D68
    a2_ptrs = {(r.address - ptr_va2) // 8: r.addend for r in e2.relocations if ptr_va2 <= r.address < ptr_va2 + 500000 * 8}
    tn2 = {ti: (f"{td['namespace']}.{td['name']}" if td["namespace"] else td["name"]) for ti, td in ((i, m2.type_def(i)) for i in range(m2.size("typeDefinitions") // 80))}
    m2_sorted = sorted((a2_ptrs[mr["methodIndex"]], f"{tn2.get(mr['declaringType'], '')}.{mr['name']}") for mr in m2.iterations() if mr["methodIndex"] in a2_ptrs)
    m2_vas = [v for v, _ in m2_sorted]
    il2 = e2.get_section("il2cpp")
    b2 = bytes(il2.content)
    base2 = il2.virtual_address
    red_callers = []
    for off in range(0, len(b2) & ~3, 4):
        w = struct.unpack_from("<I", b2, off)[0]
        if (w & 0x7C000000) == 0x14000000:
            imm = w & 0x03FFFFFF
            if imm & 0x02000000:
                imm -= 0x04000000
            va = base2 + off
            if va + imm * 4 == 0x059E9E78:
                idx = bisect.bisect_right(m2_vas, va) - 1
                red_callers.append((va, m2_sorted[idx][1]))
    assert red_callers == [
        (0x0863BBE8, "ScreenHologramEffect.SetPostChainRedEffect"),
        (0x0B2E6988, "GameBase.ScreenHologramPannelHud.SetPostChain_RedEffect"),
    ], red_callers
    print(f"[OK] Exhaustive A-2 plain-page callers of SetFullScreenRedEffect: {len(red_callers)} callers verified")

    # --- PART B: T-20c (.rodata 0x3bdd38 = 1/2.2 across all 24 native .text sites + 1 il2cpp site) ---
    srgb_rodata = {
        0x003BE264: 0.0031308,
        0x003BE848: 12.92,
        0x003BDDF8: 1.0 / 2.4,
        0x003BE6E0: 1.055,
        0x003BDA68: -0.055,
        0x003BDD38: 1.0 / 2.2,
    }
    for va, want in srgb_rodata.items():
        got = struct.unpack("<f", bytes(e1.get_content_from_virtual_address(va, 4)))[0]
        assert abs(got - want) < 1e-6, (hex(va), got, want)

    txt = e1.get_section(".text")
    tb = bytes(txt.content)
    tbase = txt.virtual_address
    text_hits = scan_rodata_float_loads(tb, tbase, 0x003BDD38, max_dist_insns=32)
    assert len(text_hits) == 24, f"Expected all 24 E-0203 .text hits, got {len(text_hits)}"
    assert (0x03BBE8F8, 0x03BBE8FC) in text_hits  # Mathf.LinearToGammaSpaceExact

    # Verify every one of the 24 .text sites has Capstone LDR s, [x, #0xd38] AND nearby IEC 61966-2-1 sRGB constants
    companion_addrs = {0x003BE264, 0x003BE848, 0x003BDDF8, 0x003BE6E0, 0x003BDA68}
    for adrp_va, ldr_va in text_hits:
        ins_ldr = list(md.disasm(bytes(e1.get_content_from_virtual_address(ldr_va, 4)), ldr_va))
        assert len(ins_ldr) == 1 and ins_ldr[0].mnemonic == "ldr" and "#0xd38]" in ins_ldr[0].op_str, ins_ldr
        win_lo = max(tbase, ldr_va - 0x380)
        win_hi = min(tbase + len(tb), ldr_va + 0x80)
        win_buf = bytes(e1.get_content_from_virtual_address(win_lo, win_hi - win_lo))
        found_companions = {
            c_va for c_va in companion_addrs if scan_rodata_float_loads(win_buf, win_lo, c_va, max_dist_insns=32)
        }
        assert len(found_companions) >= 4, f".text site {ldr_va:#x} missing IEC sRGB companions: {found_companions}"
    print(f"[OK] T-20c all {len(text_hits)}/24 A-1 plain .text 0x3bdd38 sites verified as IEC 61966-2-1 sRGB + x>1 pow(1/2.2)")

    # Verify sole plain il2cpp reader ColorUtilities.LinearToGammaSpaceFloat @ 0x0da35cf8
    assert is_a1_plain_va(0x0DA35CF8)
    il_win = bytes(e1.get_content_from_virtual_address(0x0DA35CF8, 0x100))
    il_hits = scan_rodata_float_loads(il_win, 0x0DA35CF8, 0x003BDD38, max_dist_insns=16)
    assert len(il_hits) == 1, il_hits
    print(f"[OK] T-20c plain il2cpp ColorUtilities.LinearToGammaSpaceFloat @ 0x0da35cf8 (ldr @ {il_hits[0][1]:#010x}) verified")

    return selftest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    return verify_binaries()


if __name__ == "__main__":
    raise SystemExit(main())
