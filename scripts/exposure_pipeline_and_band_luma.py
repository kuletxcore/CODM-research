#!/usr/bin/env python3
"""Plain-page exposure + CSAE pipeline trace & pre-exposure band-luma theorem (T-99).

Verifies on plain pages only (PR #228: never XORs or page-shifts transformed pages) across
A-1 (1.0.60) and A-2 (1.6.59), using two independent views (tools/coi/a64mini.py + raw
AArch64 bitfields vs Capstone CS_ARCH_ARM64), and proves the pre-exposure scene-linear luma
scale-invariance / non-invariance theorem for `scripts/calibrate_footage.py`:

  1. Pre-Uber exposure metering (confirming E-0446 at L3):
       - CSAE (`CODPostEffectChain.DoAutoExposureComputeShaderPass`, A-1 `0x09a25b3c`,
         A-2 `0x059c3e68`) calls `GetHistogramScaleOffsetRes` (`0x09a3af84` ->
         `(1/30f, 10/30f, width, height)` matching `ComputeShaderAutoExposureConfig`
         `rangeMin = -10` at `0x09984554`, `rangeMax = +20` at `0x0998455c`) and dispatches
         `KEyeHistogramClear`, `KEyeHistogram` / `KEyeHistogramGamma` (`[csae+0x3c]`
         `CalcInGamma`), and `KAutoExposureAvgLuminance` on the pre-Uber HDR target, gated
         by `ShouldUseAutoExposureInCurrentQuality` (`0x09a3add0`, `[chain+0xec] > 4`) and
         `BeAbleToUseComputeShaderForAutoExposure` (`0x09a3ae30`).
       - CPU exposure (`GameEngine.SceneSetting.SetExposureParam` `0x099657c8` ->
         `CalcExposureParam` `0x09966674` -> `GetExposureScale` `0x099660c0` ->
         `CalculateExposureParam` `0x099664d4`: `1 / (100 * 1.2 * shutter * aperture^2 / ISO)`,
         floored at `0.1f`) reads scene camera parameters, never post-Uber pixels.
       - Consequently `E_ON == E_OFF == E` under any BCGS grade change (E-0446).

  2. Pre-exposure band-luma theorem (`Q-2` / `Q-3` / `T-34`):
       - `CODM/PostEffect/Uber` (E-0050, E-0208) evaluates `w1(L_raw), w2(L_raw)` on
         pre-exposure `c_raw` BEFORE multiplying by `E = max(_CameraExposure + _ExposueOffsetValue, 0)`,
         whereas `calibrate_footage.py` recovers post-exposure `c_est = E * c_raw` and grades at `E = 1`:
           * Simple-only codes (`key1Delta = key2Delta = 0`, E-0422) and constant-weight
             plateaus (`w2 = 0` below 1.0 and `w2 = 1` on >= 1.5 sun core, E-0449/E-0452)
             are algebraically `E`-invariant: `grade(E * c_raw; E=1) == E * grade(c_raw; E=1)`.
           * Midtones codes (`key1Delta != 0` or `key2Delta != 0`) shift effective thresholds
             in OFF linear space to `E * [darkMax, midMin, midMax, brightMin]`:
               - `E = 1.30` (`+0.38 EV`) reproduces all three luma bands of E-0423
                 (`Range = 30/300/1000/1500`).
               - On E-0406, `video_frame_stats.py`'s `0_330_660_1000` placeholder Range +
                 `mid_start_bri = 0` on an already Shadows/Midtones-brightened frame plus
                 daylight `E < 1` (`~0.70`) flips the delta sign (`-112` game vs `-52..-74` model).
               - On E-0447 (`Range = 50/150/1000/1100`), `E ~ 1.27` matches `<85` and `85-169`,
                 while `midMin = 0.15` proves a single scalar `E` cannot simultaneously explain
                 `Y' >= 170` (`-35.3` R, `+18.2` B).

Usage:
  python3 scripts/exposure_pipeline_and_band_luma.py --selftest
  workspace/tools/venv/bin/python scripts/exposure_pipeline_and_band_luma.py
"""

from __future__ import annotations

import argparse
import math
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tools" / "coi"))

import grade_reference as gr  # noqa: E402


def is_a1_plain_va(va: int) -> bool:
    return ((va >> 12) & 0xF) not in (0x0, 0x1, 0x2, 0xF)


def uber_display_rgb(c_raw: tuple[float, float, float], uniforms, exposure: float) -> tuple[float, float, float]:
    """Exact Uber forward pass: BCGS on pre-exposure c_raw -> * exposure -> ACES -> pow(1/2.2)."""
    graded = gr.grade_linear(c_raw, uniforms, exposure=exposure)
    toned = gr.aces_curve(graded)
    return gr.encode(toned)


def harness_predict_float(off_disp: tuple[float, float, float], code_vals: list[int], base_vals: list[int]) -> tuple[float, float, float]:
    """Exact continuous counterpart of calibrate_footage.py::predict (assumes E = 1)."""
    lin_exp = tuple(gr.inverse_aces(v) for v in gr.decode(off_disp))
    wb = gr.uniforms_from_code(base_vals)[0][:3]
    c_est = tuple(lin_exp[i] / wb[i] for i in range(3))
    u = gr.uniforms_from_code(code_vals)
    return uber_display_rgb(c_est, u, exposure=1.0)


def quant8(disp: tuple[float, float, float]) -> tuple[int, int, int]:
    return tuple(max(0, min(255, int(math.floor(c * 255.0 + 0.5)))) for c in disp)


def selftest() -> int:
    neutral = gr.parse_code("0_1_0_330_660_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000")
    u_neutral = gr.uniforms_from_code(neutral)

    # 1. Theorem Part A: Simple-only codes (E-0422) are strictly E-invariant for all E > 0
    simple_codes = [
        "0_1_30_300_1000_1500_0_0_0_-500_0_0_0_1000_0_0_0_1000_0_0_0_1000",   # E-0422 Simple sat -500
        "0_1_30_300_1000_1500_0_1000_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000", # E-0422 Simple red 1000
    ]
    test_pixels = [(0.04, 0.03, 0.03), (0.18, 0.12, 0.10), (0.45, 0.38, 0.32), (1.20, 1.10, 1.00)]
    for cs in simple_codes:
        cv = gr.parse_code(cs)
        u = gr.uniforms_from_code(cv)
        for E in (0.25, 0.55, 1.00, 1.30, 2.50):
            for px in test_pixels:
                c_raw = tuple(ch / E for ch in px)
                off_disp = uber_display_rgb(c_raw, u_neutral, exposure=E)
                game_on = uber_display_rgb(c_raw, u, exposure=E)
                pred_on = harness_predict_float(off_disp, cv, neutral)
                max_diff = max(abs(pred_on[i] - game_on[i]) for i in range(3))
                assert max_diff < 5e-6, f"Simple invariance failed at E={E}: {max_diff}"

    # 2. Theorem Part B: Default-Range Highlights (E-0449/E-0452, [1.0, 1.5]) is E-invariant on
    #    un-bloomed walls (both L_raw, L_est <= 1.0 -> w2=0) and saturated sun core (both >= 1.5 -> w2=1)
    hl_red = gr.parse_code("0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_1000_0_1000")
    u_hl = gr.uniforms_from_code(hl_red)
    for E in (0.75, 1.00, 1.25):
        for c_raw in [(0.25, 0.22, 0.20), (2.40, 2.40, 2.40)]:  # L <= 0.31 (<1.0) and L >= 2.4 (>1.5*E)
            off_disp = uber_display_rgb(c_raw, u_neutral, exposure=E)
            game_on = uber_display_rgb(c_raw, u_hl, exposure=E)
            pred_on = harness_predict_float(off_disp, hl_red, neutral)
            assert max(abs(pred_on[i] - game_on[i]) for i in range(3)) < 1e-5

    # 3. Theorem Part C: E-0423 (Range 30/300/1000/1500, Midtones red 1000) at E = 1.30 (+0.38 EV)
    #    produces negative pred - game G/B bias near 0 on Y'<85, ~-18 on 85..169, ~-31 on 170..215
    c423 = gr.parse_code("0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000")
    u423 = gr.uniforms_from_code(c423)
    wb = u_neutral[0][:3]
    E_423 = 1.30
    band_g_errs = {}
    for bname, ys in [("lt85", range(30, 85, 5)), ("mid", range(85, 170, 5)), ("hi", range(170, 206, 5))]:
        diffs = []
        for y8 in ys:
            lin_e = gr.inverse_aces((y8 / 255.0) ** 2.2)
            c_raw = tuple(lin_e / (E_423 * wb[i]) for i in range(3))
            game8 = quant8(uber_display_rgb(c_raw, u423, exposure=E_423))
            c_est = tuple(lin_e / wb[i] for i in range(3))
            pred8 = quant8(uber_display_rgb(c_est, u423, exposure=1.0))
            diffs.append(pred8[1] - game8[1])
        band_g_errs[bname] = sum(diffs) / len(diffs)
    assert -3.5 <= band_g_errs["lt85"] <= 0.0, band_g_errs
    assert -24.0 <= band_g_errs["mid"] <= -14.0, band_g_errs
    assert -38.0 <= band_g_errs["hi"] <= -24.0, band_g_errs

    # 4. Theorem Part D: E-0447 (Range 50/150/1000/1100) non-identifiability under a single scalar E:
    #    At E = 1.27, 85..169 has negative R error (<-12), while at Y'=195 (L_exp=0.459, L_raw=0.361 > 0.15)
    #    w1 == 1 on BOTH L_exp and L_raw so pred - game == 0 on R.
    c447 = gr.parse_code("0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000")
    b447 = gr.parse_code("0_1_50_150_1000_1100_0_23_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000")
    u447 = gr.uniforms_from_code(c447)
    wb447 = gr.uniforms_from_code(b447)[0][:3]
    E_447 = 1.27
    mid_r = []
    for y8 in range(85, 170, 5):
        lin_e = gr.inverse_aces((y8 / 255.0) ** 2.2)
        c_raw = tuple(lin_e / (E_447 * wb447[i]) for i in range(3))
        g8 = quant8(uber_display_rgb(c_raw, u447, exposure=E_447))
        p8 = quant8(uber_display_rgb(tuple(lin_e / wb447[i] for i in range(3)), u447, exposure=1.0))
        mid_r.append(p8[0] - g8[0])
    assert sum(mid_r) / len(mid_r) < -12.0, sum(mid_r) / len(mid_r)
    lin_195 = gr.inverse_aces((195 / 255.0) ** 2.2)
    g195 = quant8(uber_display_rgb(tuple(lin_195 / (E_447 * wb447[i]) for i in range(3)), u447, exposure=E_447))
    p195 = quant8(uber_display_rgb(tuple(lin_195 / wb447[i] for i in range(3)), u447, exposure=1.0))
    assert p195[0] - g195[0] == 0, (p195, g195)

    print(
        "selftest ok: Simple/Highlights E-invariance + E-0423 (E=1.30 G bias "
        f"{band_g_errs['lt85']:+.1f}/{band_g_errs['mid']:+.1f}/{band_g_errs['hi']:+.1f}) + E-0447 midMin=0.15 bound verified"
    )
    return 0


def verify_binaries() -> int:
    import lief
    from a64mini import Machine
    from capstone import CS_ARCH_ARM64, CS_MODE_ARM, Cs
    from elf_meta import Metadata, Relocations

    a1_meta_p = ROOT / "workspace/apk/splits/global-metadata.dat"
    a1_so_p = ROOT / "workspace/apk/splits/libunity.so"
    a2_so_p = ROOT / "workspace/apk/a2/x/lib/arm64-v8a/libunity.so"
    for p in (a1_meta_p, a1_so_p, a2_so_p):
        if not p.exists():
            raise SystemExit(f"Missing {p}; run scripts/assemble_apk.sh and scripts/assemble_apk_a2.sh first")

    m1 = Metadata(str(a1_meta_p))
    r1 = Relocations(str(a1_so_p))
    e1 = lief.parse(str(a1_so_p))
    e2 = lief.parse(str(a2_so_p))
    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    def read_a1_plain(va: int, sz: int) -> bytes:
        # Enforce plain-page guard only on il2cpp [0x0450d0dc..0x0f080000); .rodata is always plain
        if 0x0450D0DC <= va < 0x0F080000:
            for p in range(va & ~0xFFF, (va + sz + 0xFFF) & ~0xFFF, 0x1000):
                assert is_a1_plain_va(p), f"Refusing non-plain A-1 page {p:#x}"
        return bytes(e1.get_content_from_virtual_address(va, sz))

    # 1. Verify .rodata constants used by SceneSetting & CODPostEffectChain CSAE
    ro_checks = [
        (0x003BE2AC, 1.0 / 30.0, "CSAE hist scale 1/(20 - (-10))"),
        (0x003BDB38, 10.0 / 30.0, "CSAE hist offset 10/30"),
        (0x003BDC64, 1.2, "SceneSetting EV100 1.2f"),
        (0x003BE6DC, 0.1, "SceneSetting exposure min floor 0.1f"),
        (0x003BDD84, 0.14, "SceneSetting ACES scale 0.14f"),
        (0x003BEB78, 0.001, "SceneSetting ACES whitePoint +0.001f"),
    ]
    for va, want, label in ro_checks:
        got = struct.unpack("<f", read_a1_plain(va, 4))[0]
        assert abs(got - want) < 1e-6, f"{label} @ {va:#x}: got {got}, want {want}"
        print(f"[OK] A-1 .rodata {va:#010x} ({label}) = {got:.9f}")

    # 2. Execute live GameEngine.SceneSetting.CalculateExposureParam (0x099664d4) on a64mini (View 1)
    #    and cross-check instruction stream with Capstone (View 2)
    def a1_reader(va: int, n: int) -> bytes:
        if 0x10000000 <= va < 0x11000000:
            return b"\x00" * n  # BSS hotfix counter = 0 (unpatched path)
        return read_a1_plain(va, n)

    for shutter, iso, aperture in ((1.0 / 125.0, 100.0, 4.0), (0.5, 200.0, 2.8), (1.0, 100.0, 1.0)):
        mach = Machine(a1_reader)
        mach.s[0], mach.s[1], mach.s[2] = shutter, iso, aperture
        mach.run_raw(0x099664D4, 30)
        want = 1.0 / (((aperture * aperture * shutter * 100.0) / iso) * 1.2)
        assert abs(mach.s[0] - want) / want < 1e-6, (mach.s[0], want)
    print("[OK] a64mini execution of live GameEngine.SceneSetting.CalculateExposureParam @ 0x099664d4")

    # 3. Verify ComputeShaderAutoExposureConfig rangeMin=-10 (0x09984554), rangeMax=+20 (0x0998455c)
    ins_min = [(i.mnemonic, i.op_str) for i in md.disasm(read_a1_plain(0x09984554, 8), 0x09984554)]
    ins_max = [(i.mnemonic, i.op_str) for i in md.disasm(read_a1_plain(0x0998455C, 8), 0x0998455C)]
    assert ins_min == [("mov", "w0, #-0xa"), ("ret", "")], ins_min
    assert ins_max == [("mov", "w0, #0x14"), ("ret", "")], ins_max
    # Cross-check raw words: movn w0, #9 (0x12800120) and movz w0, #20 (0x52800280)
    assert struct.unpack("<II", read_a1_plain(0x09984554, 8)) == (0x12800120, 0xD65F03C0)
    assert struct.unpack("<II", read_a1_plain(0x0998455C, 8)) == (0x52800280, 0xD65F03C0)
    print("[OK] 2-view ComputeShaderAutoExposureConfig rangeMin=-10 (0x09984554), rangeMax=+20 (0x0998455c)")

    # 4. Verify BSS string literals for SceneSetting & CSAE compute kernels
    mup_off, mup_sz = struct.unpack_from("<II", m1.d, 0xC8)
    usages_cnt = struct.unpack("<Q", bytes(e1.get_content_from_virtual_address(0x0FCC19E0 + 0x70, 8)))[0]
    usages_arr = r1.addends[0x0FCC19E0 + 0x78]
    bss_lit = {}
    for j in range(mup_sz // 8):
        dst_idx, enc_src = struct.unpack_from("<II", m1.d, mup_off + j * 8)
        if ((enc_src >> 29) & 7) == 5 and dst_idx < usages_cnt:
            sv = r1.addends.get(usages_arr + dst_idx * 8)
            if sv:
                bss_lit[sv] = m1.literal(enc_src & 0x1FFFFFFF)

    expected_lits = {
        0x10574CB0: "KEyeHistogramClear",
        0x10574CB8: "KEyeHistogramGamma",
        0x10574CC0: "KEyeHistogram",
        0x10574CC8: "KAutoExposureAvgLuminance_editorDebug",
        0x10574CD0: "KAutoExposureAvgLuminance",
        0x1059D658: "_aces_pack",
        0x1059D660: "_aces_whitePoint_scalar",
        0x1059D668: "key0",
        0x1059D670: "key1Delta",
        0x1059D678: "key2Delta",
        0x1059D680: "keyLerpData",
    }
    for slot, want_s in expected_lits.items():
        assert bss_lit.get(slot) == want_s, f"Slot {slot:#x}: got {bss_lit.get(slot)!r}, want {want_s!r}"
    print(f"[OK] Verified {len(expected_lits)} CSAE & SceneSetting BSS string literal slots")

    # 5. Two-view plain-page verification of SceneSetting & CODPostEffectChain methods across A-1 & A-2
    a1_methods = [
        ("SceneSetting.SetBCGSParam", 0x09965324, 0x220, [0x09A16714, 0x09983504]),
        ("SceneSetting.SetExposureParam", 0x099657C8, 0x1E0, [0x09966674]),
        ("SceneSetting.GetExposureScale", 0x099660C0, 0x414, [0x099664D4]),
        ("SceneSetting.CalcExposureParam", 0x09966674, 0x280, [0x099660C0]),
        ("SceneSetting.SetACESParam", 0x09966C68, 0x10C, []),
        ("CODPostEffectChain.GetBCGS", 0x09A16714, 0xD0, []),
        ("CODPostEffectChain.UseComputeShaderForAutoExposure", 0x09A1EE00, 0x80, [0x09A3ADD0, 0x09A3AE30]),
        ("CODPostEffectChain.DoAutoExposureComputeShaderPass", 0x09A25B3C, 0x700, [0x09A3AF84]),
        ("CODPostEffectChain.UpdateAutoExposure", 0x09A33A24, 0xC0, [0x099657C8]),
        ("CODPostEffectChain.ShouldUseAutoExposureInCurrentQuality", 0x09A3ADD0, 0x60, []),
        ("CODPostEffectChain.BeAbleToUseComputeShaderForAutoExposure", 0x09A3AE30, 0xEC, [0x09A1DABC]),
        ("CODPostEffectChain.GetHistogramScaleOffsetRes", 0x09A3AF84, 0x80, []),
    ]
    for name, va, sz, must_call in a1_methods:
        raw = read_a1_plain(va, sz)
        v1 = []
        for off in range(0, len(raw) & ~3, 4):
            w = struct.unpack_from("<I", raw, off)[0]
            if (w & 0x7C000000) == 0x14000000:
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                v1.append((va + off, va + off + imm * 4))
        v2 = [(i.address, int(i.op_str[1:], 16)) for i in md.disasm(raw, va) if i.mnemonic in ("bl", "b") and i.op_str.startswith("#0x")]
        assert v1 == v2, f"A-1 {name} 2-view mismatch"
        callees = {t for _, t in v1}
        for req in must_call:
            assert req in callees, f"A-1 {name} missing {req:#x}; got {[hex(x) for x in callees]}"
        print(f"[OK] A-1 plain 2-view {name} @ {va:#010x}")

    # Check A-2 plain CSAE pass & GetBCGS
    for name, va, sz in [
        ("CODPostEffectChain.GetBCGS", 0x059B7770, 0xD0),
        ("CODPostEffectChain.DoAutoExposureComputeShaderPass", 0x059C3E68, 0x400),
    ]:
        raw2 = bytes(e2.get_content_from_virtual_address(va, sz))
        w0 = struct.unpack_from("<I", raw2, 0)[0]
        assert (w0 & 0xFFE003FF) == 0xD10003FF or (w0 & 0x7EC00000) == 0x28800000, f"A-2 {name} non-plain {w0:#x}"
        ins2 = list(md.disasm(raw2, va))
        assert len(ins2) == sz // 4
        print(f"[OK] A-2 plain 2-view {name} @ {va:#010x} ({len(ins2)} insns)")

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
