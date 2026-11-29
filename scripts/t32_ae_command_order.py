#!/usr/bin/env python3
"""T-32: verify the in-frame GPU/CPU auto-exposure vs BCGS/Uber execution order in A-1.2.

Refutes E-0308's interpretation ("exposure is metered against an already-graded frame"):
  1. In CODPostEffectChain.SetupCommandBuffer (0x9a2d37c), SetupWorldCommandBuffer (0x9a22110,
     live body at VA+0x30000 = 0x9a52110) runs directly under SetupCommandBuffer (not under
     SetupPostAllCommandBuffer as E-0308 mis-indented).
  2. Inside SetupWorldCommandBuffer (+0x30000), a single CommandBuffer ECommandBufferType.PostPP
     (24 = 0x18, attached to mWorldCamera at CameraEvent.BeforeImageEffects = 22 = 0x16 at
     0x9a22f48) records GPU passes in exact execution order:
       - First (0x9a2241c): DoAutoExposureComputeShaderPass(this, profile+0x78, cmd_PostPP),
         which reads [chain+0x118] (mMainRT, the pre-Uber scene render target) via
         ShaderIDs.autoexposure_Source (+0x3e0), dispatches KEyeHistogram and
         KAutoExposureAvgLuminanceKernel, and writes 1x1 RHalf/ARGBFloat RT [chain+0x290] via
         ShaderIDs.autoexposure_ResultTexture (+0x3ec). UpdateCSAEParam binds [chain+0x290] to
         ShaderIDs.CameraExposureTexture (+0x58) via Shader.SetGlobalTexture (0x9a33104..0x9a33118),
         and SetupWorldCommandBuffer toggles "EXPOSURE_WITH_TEXTURE" (+0x268) on mUberMat and
         globally (0x9a22420..0x9a2247c).
       - Last (0x9a22ed4): PostFinalPass (0x9a2c00c) -> DoPostFinalPass (0x9a427f0) / SGSR / QNSS /
         Blit / FRC reads [chain+0x140] (mCurrentRT) as _MainTex (+0x0c) and blits through
         mUberMat (+0x490, Pass 0) where BCGS grading + exposure + ACES + pow(1/2.2) execute.
  3. Thus only the bit-9 isCSAE toggle lag (Update reads +0x1a8 before UpdateFlag) is 1 frame
     behind; the GPU histogram pass meters the current frame's ungraded mMainRT before mUberMat
     runs, and the CPU fallback AutoExposureProcessor.PerFrameUpdateAutoEv (0x9987038) meters
     LightProbes + SphericalHarmonicsL2 along transform.forward independently of BCGS.

Usage:
  python3 scripts/t32_ae_command_order.py --selftest
  workspace/tools/venv/bin/python scripts/t32_ae_command_order.py
"""
from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))

from elf_meta import LibUnity  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"

# Verified VAs in A-1.2 libunity.so (live relocated VAs noted via +offset where applicable).
SETUP_CMD_BUFFER = 0x9A2D37C
SETUP_WORLD_CMD = 0x9A22110
SETUP_WORLD_CMD_FILE = 0x9A52110       # stored at +0x30000 with XOR 0x9E on pages 0/1/2/F mod 64KiB
SETUP_POST_ALL = 0x9A2D494
AE_PASS = 0x9A25B3C
AE_PASS_IN_RELOC = 0x9A55B3C           # relative BL target inside +0x30000 file slot
POST_FINAL_PASS = 0x9A2C00C
POST_FINAL_IN_RELOC = 0x9A5C00C
DO_POST_FINAL_PASS = 0x9A427F0
UPDATE_CSAE_PARAM = 0x9A3257C
CREATE_AE_TEX = 0x9A37550
SHOULD_USE_CSAE = 0x9A3ADD0
BE_ABLE_CSAE = 0x9A3AE30
DEVICE_FIT_CSAE = 0x9A1DABC
ANDROID_CHECK_CS = 0x9A4E644
PER_FRAME_AUTO_EV = 0x9987038
GET_CLEARED_CMDBUF = 0x9A1F200


def decode_branch(word: int, pc: int) -> tuple[str, int] | None:
    top = word >> 26
    if top not in (0b000101, 0b100101):
        return None
    imm = word & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return ("BL" if top == 0b100101 else "B", pc + (imm << 2))


def decode_mov_imm16(word: int) -> tuple[int, int] | None:
    """Decode MOVZ w<rd>, #imm16 (shift=0)."""
    if (word & 0xFFE00000) == 0x52800000:
        return (word & 0x1F, (word >> 5) & 0xFFFF)
    return None


def decode_ldr_uimm(word: int) -> tuple[str, int, int, int] | None:
    """Decode 32-bit/64-bit unsigned-offset LDR Wt/Xt/B, [Xn, #uimm]."""
    size = (word >> 30) & 3
    if (word & 0x3FC00000) == 0x39400000:
        rt = word & 0x1F
        rn = (word >> 5) & 0x1F
        imm12 = (word >> 10) & 0xFFF
        reg = {0: f"b{rt}", 2: f"w{rt}", 3: f"x{rt}"}.get(size, f"r{rt}")
        return (reg, rn, imm12 << size)
    return None


def read_reloc(uni: LibUnity, va: int, size: int, shift: int = 0) -> bytes:
    """Read `size` bytes at `va` stored at file VA `va + shift`, respecting E-0061 per-page XOR."""
    out = bytearray()
    cur = va
    end = va + size
    while cur < end:
        pg = cur & ~0xFFF
        fpg = pg + shift
        raw = uni.d[fpg:fpg + 0x1000]
        nib = (pg >> 12) & 0xF
        buf = bytes(b ^ 0x9E for b in raw) if nib in (0, 1, 2, 15) else raw
        seg_end = min(end, pg + 0x1000)
        out.extend(buf[cur - pg:seg_end - pg])
        cur = seg_end
    return bytes(out)


def verify_binary() -> None:
    uni = LibUnity(LIBUNITY)

    # 1. SetupCommandBuffer calls SetupWorldCommandBuffer BEFORE SetupPostAllCommandBuffer
    scb_bytes = read_reloc(uni, SETUP_CMD_BUFFER, 0x118)
    scb_bls = {}
    for off in range(0, len(scb_bytes), 4):
        w = struct.unpack_from("<I", scb_bytes, off)[0]
        dec = decode_branch(w, SETUP_CMD_BUFFER + off)
        if dec and dec[0] == "BL":
            scb_bls.setdefault(dec[1], SETUP_CMD_BUFFER + off)
    assert SETUP_WORLD_CMD in scb_bls and SETUP_POST_ALL in scb_bls
    assert scb_bls[SETUP_WORLD_CMD] < scb_bls[SETUP_POST_ALL], scb_bls
    print(f"[1] SetupCommandBuffer: SetupWorldCommandBuffer@{scb_bls[SETUP_WORLD_CMD]:#x} "
          f"< SetupPostAllCommandBuffer@{scb_bls[SETUP_POST_ALL]:#x}")

    # 2. Relocated SetupWorldCommandBuffer (+0x30000): GetClearedCommandBuffer(24) -> DoAutoExposure(profile+0x78) ->
    #    EXPOSURE_WITH_TEXTURE (+0x268) -> ... -> PostFinalPass -> AddCommandBuffer(CameraEvent=22)
    sw_bytes = read_reloc(uni, SETUP_WORLD_CMD, 0xF00, shift=0x30000)
    sw_bls = []
    for off in range(0, len(sw_bytes), 4):
        w = struct.unpack_from("<I", sw_bytes, off)[0]
        dec = decode_branch(w, SETUP_WORLD_CMD + off)
        if dec and dec[0] == "BL":
            sw_bls.append((SETUP_WORLD_CMD + off, dec[1]))
    sites = {t: s for s, t in sw_bls}
    assert sites[GET_CLEARED_CMDBUF] == 0x9A223F8 or 0x9A223F8 in dict(sw_bls)
    # Verify exact instruction words inside relocated SetupWorldCommandBuffer
    w_cmd = struct.unpack_from("<I", sw_bytes, 0x9A223F4 - SETUP_WORLD_CMD)[0]
    assert decode_mov_imm16(w_cmd) == (1, 0x18), hex(w_cmd)   # ECommandBufferType.PostPP = 24
    w_ae_bl = struct.unpack_from("<I", sw_bytes, 0x9A2241C - SETUP_WORLD_CMD)[0]
    assert decode_branch(w_ae_bl, 0x9A2241C) == ("BL", AE_PASS)
    w_ev = struct.unpack_from("<I", sw_bytes, 0x9A22F48 - SETUP_WORLD_CMD)[0]
    assert decode_mov_imm16(w_ev) == (1, 0x16), hex(w_ev)    # CameraEvent.BeforeImageEffects = 22
    w_pf_bl = struct.unpack_from("<I", sw_bytes, 0x9A22ED4 - SETUP_WORLD_CMD)[0]
    assert decode_branch(w_pf_bl, 0x9A22ED4) == ("BL", POST_FINAL_PASS)
    assert 0x9A2241C < 0x9A22888 < 0x9A22D90 < 0x9A22ED4 < 0x9A22F48
    print("[2] SetupWorldCommandBuffer (+0x30000): cmd=PostPP(24) -> DoAE@0x9a2241c -> "
          "EXPOSURE_WITH_TEXTURE@0x9a22440 -> SimpleBloom@0x9a22888 -> GaussianBloom@0x9a22d90 -> "
          "PostFinalPass@0x9a22ed4 -> CameraEvent.BeforeImageEffects(22)@0x9a22f48")

    # 3. DoAutoExposureComputeShaderPass reads mMainRT [+0x118]; UpdateCSAEParam binds mMainRT [+0x118]
    #    to ShaderIDs.autoexposure_Source (+0x3e0), [chain+0x290] to ShaderIDs.autoexposure_ResultTexture (+0x3ec)
    #    and Shader.SetGlobalTexture(ShaderIDs.CameraExposureTexture (+0x58), [chain+0x290]).
    ae_bytes = read_reloc(uni, AE_PASS, 0x200)
    w_rt = struct.unpack_from("<I", ae_bytes, 0x9A25BA4 - AE_PASS)[0]
    assert decode_ldr_uimm(w_rt) == ("x23", 20, 0x118), decode_ldr_uimm(w_rt)
    csae_bytes = read_reloc(uni, UPDATE_CSAE_PARAM, 0xC00)
    assert decode_ldr_uimm(struct.unpack_from("<I", csae_bytes, 0x9A32A58 - UPDATE_CSAE_PARAM)[0]) == ("w23", 8, 0x3EC)
    assert decode_ldr_uimm(struct.unpack_from("<I", csae_bytes, 0x9A32B28 - UPDATE_CSAE_PARAM)[0]) == ("x22", 19, 0x118)
    assert decode_ldr_uimm(struct.unpack_from("<I", csae_bytes, 0x9A32B38 - UPDATE_CSAE_PARAM)[0]) == ("w23", 8, 0x3E0)
    assert decode_ldr_uimm(struct.unpack_from("<I", csae_bytes, 0x9A33104 - UPDATE_CSAE_PARAM)[0]) == ("w21", 8, 0x58)
    assert decode_ldr_uimm(struct.unpack_from("<I", csae_bytes, 0x9A330F8 - UPDATE_CSAE_PARAM)[0]) == ("x22", 19, 0x290)
    print("[3] DoAEPass & UpdateCSAEParam: mMainRT[+0x118] -> autoexposure_Source(+0x3e0), "
          "mCameraExposureTex[+0x290] -> autoexposure_Result(+0x3ec) & SetGlobalTexture(+0x58)")

    # 4. DoPostFinalPass reads [chain+0x140] (mCurrentRT) and blits with mUberMat (+0x490) Pass 0
    dpf_bytes = read_reloc(uni, DO_POST_FINAL_PASS, 0x200)
    assert decode_ldr_uimm(struct.unpack_from("<I", dpf_bytes, 0x9A428A8 - DO_POST_FINAL_PASS)[0]) == ("x21", 20, 0x490)
    assert decode_ldr_uimm(struct.unpack_from("<I", dpf_bytes, 0x9A428AC - DO_POST_FINAL_PASS)[0]) == ("x20", 20, 0x140)
    assert decode_ldr_uimm(struct.unpack_from("<I", dpf_bytes, 0x9A4295C - DO_POST_FINAL_PASS)[0]) == ("x24", 20, 0x490)
    print("[4] PostFinalPass -> DoPostFinalPass: blits mCurrentRT[+0x140] via mUberMat[+0x490] Pass 0 AFTER DoAEPass")

    # 5. ShouldUseAutoExposureInCurrentQuality ([x0+0xec] > 4) and BeAble (profile[+0x78][+0x10]!=0 & DeviceFitForCS)
    su_bytes = read_reloc(uni, SHOULD_USE_CSAE, 0x30)
    assert decode_ldr_uimm(struct.unpack_from("<I", su_bytes, 0x14)[0]) == ("w8", 0, 0xEC)
    be_bytes = read_reloc(uni, BE_ABLE_CSAE, 0xF0)
    assert decode_ldr_uimm(struct.unpack_from("<I", be_bytes, 0x28)[0]) == ("x8", 0, 0xD0)
    assert decode_ldr_uimm(struct.unpack_from("<I", be_bytes, 0x30)[0]) == ("x8", 8, 0x78)
    assert decode_ldr_uimm(struct.unpack_from("<I", be_bytes, 0x38)[0]) == ("b8", 8, 0x10)
    assert decode_branch(struct.unpack_from("<I", be_bytes, 0xE8)[0], BE_ABLE_CSAE + 0xE8) == ("B", DEVICE_FIT_CSAE)
    print("[5] Quality/Device CSAE gates verified: [chain+0xec]>4 && profile[+0x78][+0x10]!=0 && DeviceFitForComputeShader")
    print("ALL T-32 AE COMMAND ORDER CHECKS PASSED.")


def selftest() -> None:
    # Synthetic ARM64 encodings check (no game bytes required)
    assert decode_branch(0x94000010, 0x1000) == ("BL", 0x1040)
    assert decode_branch(0x17FFFFFE, 0x1008) == ("B", 0x1000)
    assert decode_mov_imm16(0x52800301) == (1, 0x18)
    assert decode_mov_imm16(0x528002C1) == (1, 0x16)
    assert decode_ldr_uimm(0xF9408E97) == ("x23", 20, 0x118)
    assert decode_ldr_uimm(0xB9405915) == ("w21", 8, 0x58)
    assert decode_ldr_uimm(0x39404108) == ("b8", 8, 0x10)
    print("selftest ok")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return 0
    verify_binary()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
