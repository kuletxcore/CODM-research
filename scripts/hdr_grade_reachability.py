#!/usr/bin/env python3
"""Issue #51 file half: which render-target formats can hand the Uber grade luma above 1.0.

The Highlights band is `saturate(2L - 2)` on the default Range, so it can only fire if the pixel
that *reaches the grade* has Rec.709 luma above 1.0. That is decided before any shading, by the
format of the scene target:

  CheckShouldUseHDR  (0x9a16958) -> bool
      mDeviceLevel < 4                -> false
      UseOnePassWithHigh == 1         -> false
      mDeviceLevel == 4               -> InLobby || UseOnePassWithHigh
      mDeviceLevel > 4                -> true
  CheckRTFormat      (0x9a16628)
      HDR allowed -> 0x16 (RGB111110Float) if the device supports it, else 8 (RGBAFloat) or 7 (RGHalf)
      HDR denied  -> 2 (ARGBHalf) if the device supports it, else 7 (RGHalf)
      the result goes to mRTFormat (+0x1c) and to a second copy at +0x65c

The two RT helpers in this class take their format in *different* argument slots, which is the
trap that makes the two call sites look inconsistent:

  CreateScreenRT(0x9a1a5f4)  w4 = format   -> MainRT (+0x118) gets mRTFormat
  CreateRT      (0x9a14a54)  w5 = format   -> TonemappingRT (+0x168) gets 0 (ARGB32)

Usage:
  workspace/tools/venv/bin/python scripts/hdr_grade_reachability.py --selftest
  workspace/tools/venv/bin/python scripts/hdr_grade_reachability.py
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

CHECK_SHOULD_USE_HDR = 0x9A16958
CHECK_RT_FORMAT = 0x9A16628
CREATE_SCREEN_RT = 0x9A1A5F4
CREATE_RT = 0x9A14A54
UPDATE_RT = 0x9A193E0
UPDATE_EFFECT_RT = 0x9A1B9D0
FORCE_UPDATE_BCGS = 0x9A35BC4

RGB111110_FLOAT = 0x16
ARGB_HALF = 0x02
RGBA_FLOAT = 0x08
RG_HALF = 0x07


def word(uni: LibUnity, va: int) -> int:
    return struct.unpack("<I", uni.read(va, 4))[0]


def bcond_target(uni: LibUnity, va: int) -> int:
    w = word(uni, va)
    assert (w & 0xFF000010) == 0x54000000, f"{va:#x}: {w:#x} is not b.cond"
    imm = (w >> 5) & 0x7FFFF
    if imm & 0x40000:
        imm -= 0x80000
    return va + imm * 4


def tbz_target(uni: LibUnity, va: int) -> int:
    """Target of `tbz` (b5 in bit 31, b40 in bits 19-23, imm14 in bits 5-18)."""
    w = word(uni, va)
    assert (w & 0x7E000000) == 0x36000000, f"{va:#x}: {w:#x} is not tbz"
    imm = (w >> 5) & 0x3FFF
    if imm & 0x2000:
        imm -= 0x4000
    return va + imm * 4


def movz(uni: LibUnity, va: int) -> int:
    w = word(uni, va)
    assert (w & 0xFFC00000) == 0x52800000, f"{va:#x}: {w:#x} is not movz"
    return (w >> 5) & 0xFFFF


def bl_target(uni: LibUnity, va: int) -> int:
    w = word(uni, va)
    assert (w >> 26) == 0b100101, f"{va:#x}: {w:#x} is not bl"
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return va + imm * 4


def selftest() -> None:
    uni = LibUnity(LIBUNITY)

    # 1. CheckShouldUseHDR: device level, one-pass override, lobby exemption.
    assert word(uni, 0x9A1696C) == 0xB940EC08, hex(word(uni, 0x9A1696C))   # ldr w8, [x0, #0xec]
    assert word(uni, 0x9A16970) == 0x7100111F, hex(word(uni, 0x9A16970))   # cmp w8, #4
    assert bcond_target(uni, 0x9A16974) == 0x9A16984                        # b.lt -> return 0
    assert word(uni, 0x9A16978) == 0xB9420409, hex(word(uni, 0x9A16978))   # ldr w9, [x0, #0x204]
    assert word(uni, 0x9A1697C) == 0x7100053F, hex(word(uni, 0x9A1697C))   # cmp w9, #1
    assert bcond_target(uni, 0x9A16980) == 0x9A1698C                        # b.ne -> level test
    assert word(uni, 0x9A16984) == 0x2A1F03E0 and word(uni, 0x9A16988) == 0xD65F03C0
    assert word(uni, 0x9A1698C) == 0x7100111F, hex(word(uni, 0x9A1698C))   # cmp w8, #4 (level 4)
    assert bcond_target(uni, 0x9A16990) == 0x9A169A8                        # b.ne -> return 1
    assert word(uni, 0x9A16994) == 0x3943A008, hex(word(uni, 0x9A16994))   # ldrb w8, [x0, #0xe8]
    assert word(uni, 0x9A16998) == 0x2A080128, hex(word(uni, 0x9A16998))   # orr w8, w9, w8
    assert word(uni, 0x9A1699C) == 0x7100011F, hex(word(uni, 0x9A1699C))   # cmp w8, #0
    assert word(uni, 0x9A169A0) == 0x1A9F07E0, hex(word(uni, 0x9A169A0))   # cset w0, ne
    assert movz(uni, 0x9A169A8) == 1                                        # mov w0, #1
    print("selftest: HDR needs mDeviceLevel >= 5, or == 4 with InLobby || UseOnePassWithHigh")

    # 2. CheckRTFormat: 0x16 when HDR is allowed, else ARGBHalf, each with the 8/2/7 fallbacks.
    assert bl_target(uni, 0x9A1664C) == CHECK_SHOULD_USE_HDR
    assert movz(uni, 0x9A16650) == RGB111110_FLOAT                          # mov w8, #0x16
    assert word(uni, 0x9A16654) == 0xB9001E68, hex(word(uni, 0x9A16654))   # str w8, [x19, #0x1c]
    assert tbz_target(uni, 0x9A16658) == 0x9A166C4                          # tbz w0 -> non-HDR path
    assert movz(uni, 0x9A16680) == RGBA_FLOAT                               # mov w0, #8
    assert movz(uni, 0x9A16688 + 4) == RG_HALF                              # mov w21, #7
    assert movz(uni, 0x9A166A8) == ARGB_HALF                                # mov w0, #2
    w = word(uni, 0x9A166CC)                                                # str w20, [x19, #0x65c]
    assert (w & 0xFFC00000) == 0xB9000000 and ((w >> 10) & 0xFFF) * 4 == 0x65C, hex(w)
    print("selftest: CheckRTFormat -> 0x16 (HDR) | 2 (ARGBHalf) | 7 (RGHalf), copied to +0x65c")

    # 3. The two RT helpers take the format in different slots (w4 vs w5).
    assert word(uni, 0x9A14A74) == 0x2A0503F6, hex(word(uni, 0x9A14A74))   # mov w22, w5
    assert word(uni, 0x9A14B98) == 0x2A1603E4, hex(word(uni, 0x9A14B98))   # mov w4, w22 -> ctor
    assert bl_target(uni, 0x9A14BA4) == 0xAAA2474                           # RenderTexture.ctor
    assert word(uni, 0x9A1A624) == 0x2A0403F9, hex(word(uni, 0x9A1A624))   # mov x25, x4 (w4 kept)
    print("selftest: CreateRT passes w5 as the RT format, CreateScreenRT passes w4")

    # 4. MainRT (the graded scene target) is created with mRTFormat; TonemappingRT is ARGB32.
    assert word(uni, 0x9A19B28) == 0xB9401E64, hex(word(uni, 0x9A19B28))   # ldr w4, [x19, #0x1c]
    assert bl_target(uni, 0x9A19B60) == CREATE_SCREEN_RT
    w = word(uni, 0x9A19B68)                                                # str x0, [x19, #0x118]
    assert (w & 0xFFC00000) == 0xF9000000 and ((w >> 10) & 0xFFF) * 8 == 0x118, hex(w)
    w = word(uni, 0x9A1C650)                                                # ldr x4, [x8, #0xc10] = TonemappingRT
    assert (w & 0xFFC00000) == 0xF9400000 and ((w >> 10) & 0xFFF) * 8 == 0xC10, hex(w)
    assert word(uni, 0x9A1C65C) == 0x2A1F03E5, hex(word(uni, 0x9A1C65C))   # mov w5, wzr -> ARGB32
    assert bl_target(uni, 0x9A1C664) == CREATE_RT
    print("selftest: MainRT(+0x118) format = mRTFormat; TonemappingRT(+0x168) format = 0 (ARGB32)")

    # 5. The bloom/AE working RTs are float-capable too, so nothing in the chain is 8-bit there.
    assert word(uni, 0x9A1C744) == 0x528001A5, hex(word(uni, 0x9A1C744))   # mov w5, #0xd
    assert bl_target(uni, 0x9A1C74C) == CREATE_RT
    assert movz(uni, 0x9A1C488) == 4                                       # mov w4, #4 (RFloat)
    assert bl_target(uni, 0x9A1C4A0) == CREATE_SCREEN_RT
    assert movz(uni, 0x9A26530) == 2                                       # AE RT, ARGBHalf
    assert bl_target(uni, 0x9A26544) == CREATE_SCREEN_RT
    print("selftest: bloom/AE scratch RTs are RFloat/ARGBHalf, not 8-bit")
    print("selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    print("mDeviceLevel -> HDR allowed -> mRTFormat")
    print("  < 4        -> no  -> 2 (ARGBHalf), or 7 (RGHalf) if unsupported")
    print("  = 4        -> InLobby || UseOnePassWithHigh -> 0x16 (RGB111110Float)")
    print("  > 4        -> yes -> 0x16 (RGB111110Float)")
    print()
    print("The BCGS grade runs only when mRTFormat == 0x16 (E-0096, E-0102); on the other")
    print("formats the forward shaders take the one-pass tone-map path, so the Highlights")
    print("band is not evaluated at all there.")


if __name__ == "__main__":
    main()
