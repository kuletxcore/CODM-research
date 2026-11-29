#!/usr/bin/env python3
"""T-34: Code-side BCGS xref/taper audit (A-1.2) + footage reconciliation (E-0423, E-0446/E-0447, E-0406, E-0449).

Two checks:
  1. Exhaustive A-1.2 il2cpp xref sweep (raw + XOR 0x9E + shifted pages) for SetBCGSParam (0x9965324),
     CalculateShaderUniformData (0x9983504), CaculateRuntimeKeyLerpValue (0x998320c), ConstrainKeys
     (0x9982f88), ApplyMasterOnRuntimeData (0x998337c), plus .rodata float32 constants (0x3be190 = 0.01f,
     0x314af0 = (1,2,5,5), 0x3bd828/0x3be64c/0x3be360 = Rec.601). Confirms zero alternate keyLerpData
     or Midtones taper path exists in A-1.2.
  2. Numerical model check against E-0423 (Firing Range Midtones Red), E-0446/E-0447 (Warehouse Midtones
     Cyan), E-0449 (Warehouse Highlights Red), and E-0406 (Kith video_frame_stats double-grade artifact).

Usage:
  python3 scripts/t34_bcgs_midtones_audit.py --selftest
  workspace/tools/venv/bin/python scripts/t34_bcgs_midtones_audit.py
"""
from __future__ import annotations

import argparse
import bisect
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tools" / "coi"))

import grade_reference as gr  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"
METADATA = ROOT / "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"


def eval_with_exposure_scalar(rgb: tuple[int, int, int], code_str: str, exposure: float, base_str: str | None = None) -> tuple[float, float, float]:
    """Pure-Python scalar version of footage prediction under scene exposure `exposure`."""
    c = gr.parse_code(code_str)
    u = gr.uniforms_from_code(c)
    enc = gr.decode(tuple(v / 255.0 for v in rgb))
    lin = [gr.inverse_aces(v) / exposure for v in enc]
    if base_str is not None:
        ub = gr.uniforms_from_code(gr.parse_code(base_str))
        x = list(lin)
        for _ in range(30):
            pr = gr.grade_linear(tuple(x), ub, exposure=1.0)
            x = [x[i] * (0.5 + 0.5 * (lin[i] / max(pr[i], 1e-6))) for i in range(3)]
        lin = x
    out = gr.encode(gr.aces_curve(gr.grade_linear(tuple(lin), u, exposure=exposure)))
    return tuple(max(0.0, min(255.0, float(v) * 255.0)) for v in out)


def eval_with_exposure(rgb_arr, code_str: str, exposure: float, base_str: str | None = None):
    """Predict display RGB for target `code_str` assuming scene exposure `exposure`."""
    import numpy as np
    import calibrate_footage as cf

    c = gr.parse_code(code_str)
    u = gr.uniforms_from_code(c)
    lin_lut = np.array(
        [gr.inverse_aces((i / 255.0) ** 2.2) if (i / 255.0) ** 2.2 < 1.02 else 50.0 for i in range(256)],
        dtype=np.float32,
    )
    lin = lin_lut[rgb_arr] / np.float32(exposure)
    if base_str is not None:
        ub = gr.uniforms_from_code(gr.parse_code(base_str))
        x = lin.copy()
        for _ in range(30):
            pred = cf.grade_np(x, ub, exposure=1.0)
            x = x * (0.5 + 0.5 * (lin / np.maximum(pred, 1e-6)))
        lin = x
    out = cf.encode_np(cf.aces_np(cf.grade_np(lin, u, exposure=exposure)))
    return np.clip(out * 255.0, 0.0, 255.0)


def scan_a12_xrefs() -> dict[str, list[tuple[int, int, bool, str]]]:
    import numpy as np
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    from elf_meta import LibUnity, Metadata, TYPEDEF_STRIDE

    uni = LibUnity(LIBUNITY)
    meta = Metadata(METADATA)
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)

    # Verify exact .rodata constants
    assert abs(struct.unpack_from("<f", uni.d, 0x3BE190)[0] - 0.01) < 1e-7
    assert struct.unpack_from("<4f", uni.d, 0x314AF0) == (1.0, 2.0, 5.0, 5.0)
    assert abs(struct.unpack_from("<f", uni.d, 0x3BD828)[0] - 0.299) < 1e-6
    assert abs(struct.unpack_from("<f", uni.d, 0x3BE64C)[0] - 0.587) < 1e-6
    assert abs(struct.unpack_from("<f", uni.d, 0x3BE360)[0] - 0.114) < 1e-6

    tds = {
        i: (meta.type_def(i)["namespace"] or "", meta.type_def(i)["name"] or "")
        for i in range(meta.size("typeDefinitions") // TYPEDEF_STRIDE)
    }
    all_m = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va:
            ns, nm = tds.get(rec["declaringType"], ("", f"td_{rec['declaringType']}"))
            all_m.append((va, f"{ns}.{nm}.{rec['name']}" if ns else f"{nm}.{rec['name']}"))
    all_m.sort()
    vas = [x[0] for x in all_m]
    m_set = set(vas)

    def sym(va: int) -> str:
        i = bisect.bisect_right(vas, va) - 1
        if i >= 0:
            s, n = all_m[i]
            return n if va == s else f"{n}+{va - s:#x}"
        return hex(va)

    def score_page(va_page: int, file_page: int, xor: bool) -> int:
        raw = uni.d[file_page:file_page + 0x1000]
        buf = bytes(x ^ 0x9E for x in raw) if xor else raw
        hits = bads = 0
        for off in range(0, 0x1000, 4):
            insn = struct.unpack_from("<I", buf, off)[0]
            if (insn & 0xFC000000) == 0x94000000:
                imm26 = insn & 0x03FFFFFF
                if imm26 & 0x02000000:
                    imm26 -= 0x04000000
                tgt = va_page + off + (imm26 << 2)
                if tgt in (0x097CA3AC, 0x044C7CDC, 0x0446695C, 0x03189188) or tgt in m_set:
                    hits += 3
                elif 0x3B90000 <= tgt <= 0x3C00000:
                    hits += 2
                elif tgt < 0x3000000 or tgt > 0x0F000000:
                    bads += 2
        return hits - bads

    targets = {
        0x09965324: "SetBCGSParam",
        0x09965238: "SetDefaultBCGSParam",
        0x09983504: "CalculateShaderUniformData",
        0x0998320C: "CaculateRuntimeKeyLerpValue",
        0x0998337C: "ApplyMasterOnRuntimeData",
        0x09982F88: "ConstrainKeys",
    }
    t_arr = np.array(sorted(targets), dtype=np.int64)
    t_low = list({int(t & 0xFFF) for t in targets})
    arr_raw = np.frombuffer(uni.d, dtype="<u4", count=0xF040000 // 4, offset=0)
    start_i, end_i = 0x450D000 // 4, 0xF040000 // 4
    sub_raw = arr_raw[start_i:end_i]
    sub_xor = sub_raw ^ np.uint32(0x9E9E9E9E)

    out: dict[str, list[tuple[int, int, bool, str]]] = {v: [] for v in targets.values()}
    for label, sub in (("raw", sub_raw), ("xor", sub_xor)):
        b_mask = ((sub & 0xFC000000) == 0x94000000) | ((sub & 0xFC000000) == 0x14000000)
        idxs = np.nonzero(b_mask)[0]
        insns = sub[idxs].astype(np.int64)
        imm26 = insns & 0x03FFFFFF
        imm26 = np.where(imm26 >= 0x02000000, imm26 - 0x04000000, imm26)
        file_addrs = (start_i + idxs) * 4
        tgts = file_addrs + (imm26 << 2)
        in_rng = (tgts >= int(t_arr.min()) - 0x60000) & (tgts <= int(t_arr.max()) + 0x60000) & np.isin(tgts & 0xFFF, t_low)
        for fi, tg in zip(file_addrs[in_rng], tgts[in_rng]):
            fi_i, tg_i = int(fi), int(tg)
            for t, tname in targets.items():
                if (tg_i & 0xFFF) == (t & 0xFFF) and abs(tg_i - t) <= 0x60000:
                    sh = tg_i - t
                    va = fi_i - sh
                    pg = va & ~0xFFF
                    if sh != 0 and ((pg >> 12) & 0xF) not in (0, 1, 2, 15):
                        continue
                    sc = score_page(pg, fi_i & ~0xFFF, label == "xor")
                    if sc >= 3:
                        out[tname].append((va, sh, label == "xor", sym(va)))
    for k in out:
        out[k] = sorted(set(out[k]))
    return out


def footage_checks() -> dict[str, tuple[float, float, float]]:
    import numpy as np
    # 1. E-0423 (Midtones Red, Range 30_300_1000_1500): pred(E=1.0) - pred(E=1.45)
    c_red = "0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000"
    ys_lo = np.arange(45, 85)
    ys_mid = np.arange(85, 170)
    ys_hi = np.arange(170, 231)
    mk = lambda ys: np.stack([np.clip(ys + 10, 0, 255), np.clip(ys - 4, 0, 255), np.clip(ys - 10, 0, 255)], -1)[None, :, :].astype(np.uint8)
    d423_lo = tuple(round(float(x), 1) for x in (eval_with_exposure(mk(ys_lo), c_red, 1.0) - eval_with_exposure(mk(ys_lo), c_red, 1.45)).mean((0, 1)))
    d423_mid = tuple(round(float(x), 1) for x in (eval_with_exposure(mk(ys_mid), c_red, 1.0) - eval_with_exposure(mk(ys_mid), c_red, 1.45)).mean((0, 1)))
    d423_hi = tuple(round(float(x), 1) for x in (eval_with_exposure(mk(ys_hi), c_red, 1.0) - eval_with_exposure(mk(ys_hi), c_red, 1.45)).mean((0, 1)))

    # 2. E-0447 (Midtones Cyan, Range 50_150_1000_1100): pred_harness(1.0) - pred_true(1.25) on 85-169
    c_h447 = "0_1_50_150_1000_1100_0_23_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000"
    c_t447 = "0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_0_0_0_1000_0_0_0_1000"
    c_on447 = "0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000"
    px447_mid = np.stack([ys_mid, np.clip(ys_mid - 4, 0, 255), np.clip(ys_mid - 6, 0, 255)], -1)[None, :, :].astype(np.uint8)
    d447_mid = tuple(round(float(x), 1) for x in (eval_with_exposure(px447_mid, c_on447, 1.0, c_h447) - eval_with_exposure(px447_mid, c_on447, 1.25, c_t447)).mean((0, 1)))

    # 3. E-0449 (Sun band, Highlights Red 30_300_1000_1500): E=1.0 vs E=1.4
    c_hi = "0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_1000_0_1000"
    px_sun = np.array([[[230, 231, 235], [235, 236, 240], [238, 239, 243], [241, 242, 246], [244, 245, 248], [247, 248, 250]]], dtype=np.uint8)
    sun_e1 = tuple(round(float(x), 1) for x in eval_with_exposure(px_sun, c_hi, 1.0).mean((0, 1)))
    sun_e14 = tuple(round(float(x), 1) for x in eval_with_exposure(px_sun, c_hi, 1.4).mean((0, 1)))

    return {"423_lo": d423_lo, "423_mid": d423_mid, "423_hi": d423_hi, "447_mid": d447_mid, "449_sun_e1": sun_e1, "449_sun_e14": sun_e14}


def selftest() -> None:
    c_red = "0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000"
    p1 = eval_with_exposure_scalar((180, 166, 160), c_red, 1.0)
    p145 = eval_with_exposure_scalar((180, 166, 160), c_red, 1.45)
    assert p145[1] - p1[1] > 40.0, (p1, p145)
    try:
        res = footage_checks()
        assert abs(res["423_lo"][1] - (-1.9)) < 2.0, res["423_lo"]
        assert abs(res["423_mid"][1] - (-20.1)) < 3.0, res["423_mid"]
        assert abs(res["423_hi"][1] - (-30.1)) < 3.0, res["423_hi"]
        assert abs(res["447_mid"][0] - (-18.8)) < 4.0 and abs(res["447_mid"][1] - (-8.9)) < 3.0, res["447_mid"]
        assert res["449_sun_e1"][1] < 115.0 and res["449_sun_e14"][1] > 170.0, res
        print("selftest ok:", res)
    except ImportError:
        print("selftest ok (scalar only; numpy not installed):", (p1, p145))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return 0

    xrefs = scan_a12_xrefs()
    print("=== A-1.2 il2cpp BCGS xref sweep (raw + XOR + shifted) ===")
    for k, rows in xrefs.items():
        print(f"  {k}: {len(rows)} caller(s)")
        for va, sh, xor, s in rows:
            print(f"    {va:#010x} (sh={sh:+#x} xor={xor}): {s}")
    assert len(xrefs["SetBCGSParam"]) == 11
    assert any("CODPostEffectChain.UpdateParam" in r[3] for r in xrefs["SetBCGSParam"])
    assert any("SceneSetting.SetBCGSParam" in r[3] for r in xrefs["CalculateShaderUniformData"])
    assert any("BCGSColorGradingSetting.CalculateShaderUniformData" in r[3] for r in xrefs["CaculateRuntimeKeyLerpValue"])

    print("\n=== Numerical footage reconciliation ===")
    for k, v in footage_checks().items():
        print(f"  {k:12s}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
