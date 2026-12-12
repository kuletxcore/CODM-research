#!/usr/bin/env python3
"""Verify T-98..T-100 (#237) and T-43 (#130) across A-1 (1.0.60) and A-2 (1.6.59).

Usage:
  python3 scripts/plain_page_verify_a1_a2.py --selftest   # no game files needed
  workspace/tools/venv/bin/python scripts/plain_page_verify_a1_a2.py --binary
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import grade_reference as g  # noqa: E402

A1_SO_SHA256 = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"
A1_META_SHA256 = "4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4"
A2_SO_SHA256 = "4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111"
A2_META_SHA256 = "0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5"


def run_selftest():
    """Algebraic checks for T-99: Simple exposure invariance vs Midtones ramp shift."""
    # 1. Simple-only (e.g. Simple sat = -500 -> k.w = -0.5, key1 = key2 = 0)
    vals_simple = list(g.parse_code(g.NEUTRAL_CODE))
    vals_simple[9] = -500
    u_simple = g.uniforms_from_code(vals_simple)
    assert u_simple[1] == (0.0, 0.0, 0.0, 0.0) and u_simple[2] == (0.0, 0.0, 0.0, 0.0)
    for c_scene in ((0.2, 0.15, 0.1), (0.6, 0.5, 0.35), (0.05, 0.08, 0.12)):
        for exp in (0.7, 1.0, 1.45, 2.2):
            # Post-exposure neutral-graded pixel (without WB, i.e., E * c_scene):
            c_post = tuple(v * exp for v in c_scene)
            out_scene = g.grade_linear(c_scene, u_simple, exposure=exp)
            # In post-exposure space (exposure=1.0), Simple-only agrees up to float32 rounding:
            out_post = g.grade_linear(c_post, u_simple, exposure=1.0)
            for a, b in zip(out_scene, out_post):
                assert abs(a - b) < 1e-6, f"Simple invariance failed: {a} vs {b}"

    # 2. Midtones tint (1000) shifts effective band transition in post-exposure space by E:
    vals_mid = list(g.parse_code(g.NEUTRAL_CODE))
    vals_mid[14] = 0
    vals_mid[15] = 1000  # Midtones red tint 1000
    u_mid = g.uniforms_from_code(vals_mid)
    rx, ry, _, _ = u_mid[3]
    # Pick scene pixel at midpoint of dark->mid ramp (L_scene = 0.165, w1 = 0.5):
    c_scene = (0.165, 0.165, 0.165)
    out_e1 = g.grade_linear(c_scene, u_mid, exposure=1.0)
    out_e145 = g.grade_linear(tuple(v * 1.45 for v in c_scene), u_mid, exposure=1.0)
    # Using post-exposure luma with exposure=1.0 wrongly evaluates w1 at 1.45 * 0.165 = 0.23925:
    w1_true = max(0.0, min(1.0, 0.165 * rx + ry))
    w1_post = max(0.0, min(1.0, (0.165 * 1.45) * rx + ry))
    assert abs(w1_true - 0.5) < 1e-3
    assert w1_post > 0.77
    assert out_e145[1] / 1.45 < out_e1[1], "Post-exposure evaluation over-applies Midtones green drop"
    print("T-99 algebraic selftest passed: Simple-only exposure invariant; Midtones ramp shifts by E.")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_v23_fields(meta_bytes: bytes, type_idx: int):
    pairs = [struct.unpack_from("<II", meta_bytes, 8 + 8 * i) for i in range(40)]
    str_off = pairs[2][0]
    td_off = pairs[19][0]
    fld_off = pairs[11][0]

    def ident(off: int) -> str:
        end = meta_bytes.find(b"\0", str_off + off)
        return meta_bytes[str_off + off : end].decode("utf-8", "replace")

    r = struct.unpack_from("<16i", meta_bytes, td_off + type_idx * 80)
    u16 = struct.unpack_from("<8H", meta_bytes, td_off + type_idx * 80 + 64)
    fstart, fcount = r[8], u16[1]
    out = []
    for k in range(fcount):
        name_off, type_index, token = struct.unpack_from("<iiH", meta_bytes, fld_off + (fstart + k) * 10)
        out.append((k, ident(name_off), type_index, token))
    return out


def _is_plain_page(va: int) -> bool:
    return (va & 0xF000) not in (0x0000, 0x1000, 0x2000, 0xF000)


def _va_to_off(elf, va: int) -> int:
    for seg in elf.segments:
        if seg.type == elf.segments[0].type.LOAD:
            if seg.virtual_address <= va < seg.virtual_address + seg.physical_size:
                return seg.file_offset + (va - seg.virtual_address)
    raise KeyError(hex(va))


def _disasm_plain(md, so_bytes: bytes, elf, start_va: int, count: int = 80):
    assert _is_plain_page(start_va), f"Expected plain page at {start_va:#x}"
    off = _va_to_off(elf, start_va)
    return list(md.disasm(so_bytes[off : off + count * 4], start_va))


def _branch_targets(insns):
    tgts = []
    for ins in insns:
        if ins.mnemonic in ("b", "bl") and ins.op_str.startswith("#"):
            tgts.append((ins.address, ins.mnemonic, int(ins.op_str[1:], 16)))
    return tgts


def verify_binary():
    import capstone
    import lief

    a1_dir = ROOT / "workspace/extracted/a1"
    a2_dir = ROOT / "workspace/extracted/a2"
    for p, expected in (
        (a1_dir / "libunity.so", A1_SO_SHA256),
        (a1_dir / "global-metadata.dat", A1_META_SHA256),
        (a2_dir / "libunity.so", A2_SO_SHA256),
        (a2_dir / "global-metadata.dat", A2_META_SHA256),
    ):
        assert p.exists(), f"Missing {p}"
        got = _sha256(p)
        assert got == expected, f"SHA-256 mismatch for {p}: {got} != {expected}"

    so1 = (a1_dir / "libunity.so").read_bytes()
    m1 = (a1_dir / "global-metadata.dat").read_bytes()
    so2 = (a2_dir / "libunity.so").read_bytes()
    elf1 = lief.parse(str(a1_dir / "libunity.so"))
    elf2 = lief.parse(str(a2_dir / "libunity.so"))
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)

    # 1. T-100 metadata field names on A-1 CODPostEffectChain (dt=19522)
    flds = _parse_v23_fields(m1, 19522)
    by_idx = {idx: name for idx, name, _, _ in flds}
    expected_fields = {
        395: "m_OverrideBCGS",
        396: "m_FullScreenRedBCGS",
        397: "m_FullScreenRedEffectEnabled",
        398: "m_FullScreenRedIntensity",
        399: "m_FullScreenRedBrightnessOffset",
        400: "m_FullScreenRedSaturation",
    }
    for idx, name in expected_fields.items():
        assert by_idx.get(idx) == name, f"A-1 field {idx}: {by_idx.get(idx)} != {name}"

    # 2. A-1 plain-page checks (T-98, T-99, T-100)
    assert any(t == 0xbbae32c for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0x7e16bd0, 90)))  # DelayCheckColorLab -> OpenPanelForce
    assert any(t == 0xbbae4f0 for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0x7e16d78, 150)))  # OnChangeColorStyle -> ApplyCustomColor
    assert any(t == 0xbbae32c for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0x7e2c200, 90)))  # OnShowBRColorLab -> OpenPanelForce
    assert any(t == 0x8ce6c6c for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0xbbac3bc, 90)))  # DelayShow -> OnSelectDynamicItem
    assert any(t == 0x707f1b8 for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0xbbae834, 60)))  # ApplyColorParam -> SetOverrideBCGS
    assert any(t == 0xbbaedb0 for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0xbbaeae0, 80)))  # OnCloseBtnClick -> CheckCurColorType
    assert any(t == 0x9ac7798 for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0xbbaedb0, 90)))  # CheckCurColorType -> HasCurrentPlayerKey
    assert any(t == 0x99657c8 for _, _, t in _branch_targets(_disasm_plain(md, so1, elf1, 0x996517c, 90)))  # OpenOnePassToneMapping -> SetExposureParam

    # A-1 .text .rodata 0x3bdd38 (1/2.2) readers -> powf (0x4015a44)
    assert struct.unpack("<f", so1[_va_to_off(elf1, 0x3bdd38) : _va_to_off(elf1, 0x3bdd38) + 4])[0] == struct.unpack("<f", b"\x2f\xba\xe8\x3e")[0]
    t1 = next(s for s in elf1.sections if s.name == ".text")
    t1_buf = so1[t1.file_offset : t1.file_offset + t1.size]
    a1_1_22_sites = 0
    for off in range(0, len(t1_buf) - 24, 4):
        w = struct.unpack_from("<I", t1_buf, off)[0]
        if (w & 0x9F000000) == 0x90000000:
            imm = (((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3)
            if imm & (1 << 20):
                imm -= 1 << 21
            pc = t1.virtual_address + off
            if (pc & ~0xFFF) + (imm << 12) == 0x3bd000:
                rd = w & 0x1F
                for k in range(1, 7):
                    w2 = struct.unpack_from("<I", t1_buf, off + k * 4)[0]
                    if (w2 & 0xFFC00000) == 0xBD400000 and ((w2 >> 5) & 0x1F) == rd and ((w2 >> 10) & 0xFFF) * 4 == 0xd38:
                        insns = list(md.disasm(t1_buf[off : off + 200], pc))
                        assert any(t == 0x4015a44 for _, _, t in _branch_targets(insns)), f"Non-powf 1/2.2 reader at {pc:#x}"
                        a1_1_22_sites += 1
                        break
    assert a1_1_22_sites == 24, f"Expected 24 A-1 .text 1/2.2 readers, got {a1_1_22_sites}"

    # 3. A-2 plain-page checks (T-98, T-99, T-100/T-46, T-43)
    # T-46 callers -> SetFullScreenRedEffect (0x59e9e78)
    sh_ef = _disasm_plain(md, so2, elf2, 0x863bac8, 85)
    sh_hud = _disasm_plain(md, so2, elf2, 0xb2e6864, 85)
    assert any(t == 0x59e9e78 for _, _, t in _branch_targets(sh_ef)), "ScreenHologramEffect missing SetFullScreenRedEffect"
    assert any(t == 0x59e9e78 for _, _, t in _branch_targets(sh_hud)), "ScreenHologramPannelHud missing SetFullScreenRedEffect"
    # GetBCGS (0x59b7770) -> GetFullScreenRedBCGS (0x59e9ab0); SetBCGSParam (0x8b7cde8) -> GetBCGS + CalculateShaderUniformData (0x9bcb7a4)
    assert any(t == 0x59e9ab0 for _, _, t in _branch_targets(_disasm_plain(md, so2, elf2, 0x59b7770, 80)))
    sb_tgts = [t for _, _, t in _branch_targets(_disasm_plain(md, so2, elf2, 0x8b7cde8, 90))]
    assert 0x59e9e70 in sb_tgts and 0x59b7770 in sb_tgts and 0x9bcb7a4 in sb_tgts
    # GetFullScreenRedBCGS (0x59e9ab0) -> ApplyFullScreenRedKey (0x59e9f68) x4 (master, dark, middle, bright)
    apply_calls = [a for a, _, t in _branch_targets(_disasm_plain(md, so2, elf2, 0x59e9ab0, 160)) if t == 0x59e9f68]
    assert len(apply_calls) == 4, f"Expected 4 ApplyFullScreenRedKey calls, got {len(apply_calls)}"

    # A-2 T-43 HasCustomColorProfile (0x6a15e9c) plain & 0 static callers / raw u64 refs
    hccp_a2 = _disasm_plain(md, so2, elf2, 0x6a15e9c, 70)
    assert any(t == 0x8012e88 for _, _, t in _branch_targets(hccp_a2)), "A-2 HasCustomColorProfile missing IsInOpenWorldGame"
    assert so2.find(struct.pack("<Q", 0x6a15e9c)) == -1, "Unexpected raw u64 ref to A-2 HasCustomColorProfile"

    # A-2 .text inline 0x3ee8ba2f -> 0x43798f4 (XOR 0x19 -> .plt 0xdd34e40 -> powf)
    t2 = next(s for s in elf2.sections if s.name == ".text")
    t2_buf = so2[t2.file_offset : t2.file_offset + t2.size]
    a2_1_22_sites = 0
    for off in range(0, len(t2_buf) - 16, 4):
        w = struct.unpack_from("<I", t2_buf, off)[0]
        if (w & 0xFFFFFFE0) == 0x529745e0:
            rd = w & 0x1F
            if any(struct.unpack_from("<I", t2_buf, off + k * 4)[0] == (0x72a7dd00 | rd) for k in range(1, 5)):
                pc = t2.virtual_address + off
                insns = list(md.disasm(t2_buf[off : off + 36], pc))
                assert any(t == 0x43798f4 for _, _, t in _branch_targets(insns)), f"A-2 1/2.2 site {pc:#x} unexpected target"
                a2_1_22_sites += 1
    assert a2_1_22_sites == 16, f"Expected 16 A-2 .text 1/2.2 sites, got {a2_1_22_sites}"

    print(
        "A-1 & A-2 plain-page checks passed: "
        f"T-98/T-99 plain paths verified, T-100/T-46 callers verified, "
        f"1/2.2->powf (A-1={a1_1_22_sites}, A-2={a2_1_22_sites}), A-2 T-43 verified."
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--selftest", action="store_true", help="Run algebraic T-99 checks without game files")
    p.add_argument("--binary", action="store_true", help="Verify A-1 & A-2 plain pages and metadata")
    args = p.parse_args()
    if args.selftest or not args.binary:
        run_selftest()
    if args.binary:
        verify_binary()


if __name__ == "__main__":
    main()
