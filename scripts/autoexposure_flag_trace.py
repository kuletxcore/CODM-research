#!/usr/bin/env python3
"""T-32 / E-0289, E-0290: who sets chain effect bit 9, and where the AE pass sits in a frame.

Answers two things from A-1.2, with no assets and nothing executed:

1. `CODPostEffectChain.UpdateFlag` (`0x9a1e638`) rebuilds the per-frame effect mask at `+0x1a8`
   from zero. Bit 9 (`0x200`) is the only bit taken from a call: `UseComputeShaderForAutoExposure()`
   (`0x9a1ee00`) = `ShouldUseAutoExposureInCurrentQuality()` (`0x9a3add0`, profile
   `exposure+0xec` > 4) && `BeAbleToUseComputeShaderForAutoExposure()` (`0x9a3ae30`, device fit).
   The same boolean is stored to `+0xd8` (`isCSAE`), and `Update` (`0x9a301a0`) re-derives `+0xd8`
   each frame as bit 9 of `mask & disableMask`.

2. In `CODPostEffectChain.Update` the `isCSAE` read and `UpdateFlag` come before `UpdateEffectRT`
   and `UpdateParam` (the BCGS key apply), which come before `SetupCommandBuffer` — the call that
   records the compute histogram pass (E-0217). So the frame is metered against the previous
   frame's graded output.

Usage:
  workspace/tools/venv/bin/python scripts/autoexposure_flag_trace.py --selftest
  workspace/tools/venv/bin/python scripts/autoexposure_flag_trace.py            # full report
"""
from __future__ import annotations

import argparse
import bisect
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))

from elf_meta import LibUnity, Metadata  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"
METADATA = ROOT / "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"

UPDATE_FLAG = 0x9A1E638
UPDATE_FLAG_END = 0x9A1EDE0          # next metadata method start: SetEffectType
USE_CSAE = 0x9A1EE00          # UseComputeShaderForAutoExposure (0x9a1eea0 is get_UseSSAO)
SHOULD_USE = 0x9A3ADD0
BE_ABLE = 0x9A3AE30
CHAIN_UPDATE = 0x9A301A0
CHAIN_UPDATE_END = 0x9A30B68         # next: UpdateDLSSSupport
UPDATE_PARAM = 0x9A31C60
SETUP_CMD_BUFFER = 0x9A2D37C
USE_SSAO = 0x9A1EEA0           # get_UseSSAO, feeds bit 24 in the same block
UPDATE_EFFECT_RT = 0x9A1B9D0
AE_COMMAND_BUFFER = 0x9A22110        # SetupWorldCommandBuffer (metadata VA: guard + tail b)
AE_COMMAND_BUFFER_COPY = 0x9A52110   # its real body, stored at +0x30000 (E-0061 page rule + relocation)
AE_PASS = 0x9A25B3C                  # DoAutoExposureComputeShaderPass ...
AE_PASS_COPY = 0x9A55B3C             # ... and the copy the body actually calls
SETUP_POST_ALL = 0x9A2D494
BIT9_MASK = 0x200
FLAG_WORD = 0x1A8
IS_CSAE = 0xD8

# Update's call order, as (site, target, why). Built from decoded BLs; asserted in --selftest.
ORDER_BEFORE_FLAG = [0x9A2FFCC, 0x9A311F8, 0x9A317D4, 0x9A2FCC8]   # checks + PWR, all before the +0xd8 write
ORDER_AFTER_FLAG = [0x9A1B9D0, 0x9A31C60, 0x9A2D37C]                # EffectRT, UpdateParam, SetupCommandBuffer


def bl_target(w: int, pc: int) -> int:
    assert (w >> 26) == 0b100101, hex(w)
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return pc + imm * 4


def bls(uni: LibUnity, lo: int, hi: int) -> list[tuple[int, int]]:
    out = []
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w >> 26) == 0b100101:
            out.append((va, bl_target(w, va)))
    return out


def flag_writers(uni: LibUnity, lo: int, hi: int, disp: int) -> list[tuple[int, str]]:
    """`str`/`strb` to `[reg, #disp]` inside a method, ignoring frame slots."""
    out = []
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w & 0x3FC00000) != 0x39000000:
            continue
        if ((w >> 10) & 0xFFF) << ((w >> 30) & 3) != disp:
            continue
        rn = (w >> 5) & 0x1F
        if rn in (29, 31):
            continue
        out.append((va, f"[x{rn}, #{disp:#x}]"))
    return out


def method_table(uni: LibUnity, meta: Metadata) -> tuple[list[int], list]:
    rows = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va:
            rows.append((va, rec["name"]))
    rows.sort()
    return [r[0] for r in rows], rows


def owner(vas: list[int], rows: list, va: int) -> str:
    i = bisect.bisect_right(vas, va) - 1
    start, name = rows[i]
    return name if va == start else f"{name}+{va - start:#x}"


def selftest() -> None:
    uni = LibUnity(LIBUNITY)

    # 1. bit 9 is the only mask bit taken from a call, and the same call feeds +0xd8
    calls = dict(bls(uni, UPDATE_FLAG, UPDATE_FLAG_END))
    sites = sorted(s for s, t in calls.items() if t == USE_CSAE)
    assert sites == [0x9A1E6B8], [hex(v) for v in sites]
    # bit 9 is ORed in from w20 (that call's result); the neighbouring call in the same block
    # feeds bit 24 and is get_UseSSAO -- the pair is easy to swap, so pin both
    assert USE_SSAO in calls.values()
    assert 0x9A1E9C4 in [s for s, t in calls.items() if t == USE_SSAO]
    # the early call keeps the answer in w20 and stores it to +0xd8; the late one builds bit 9
    site = 0x9A1E9C4
    assert struct.unpack("<I", uni.read(0x9A1E6C0, 4))[0] == 0x1200000B, "and w11, w0, #1 expected"
    words = struct.unpack("<10I", uni.read(site + 4, 0x28))
    assert words[0] == 0x52A02008, hex(words[0])            # mov w8, #0x1000000
    assert words[1] == 0x7200001F, hex(words[1])            # tst w0, #1
    mov_w9 = words[2]
    assert (mov_w9 & 0xFFE0001F) == 0x52800009, hex(mov_w9)  # movz w9, #imm
    assert ((mov_w9 >> 5) & 0xFFFF) == BIT9_MASK, ((mov_w9 >> 5) & 0xFFFF)
    assert words[3] == 0x9A9F1108, hex(words[3])            # csel x8, x8, xzr, ne
    assert words[6] == 0x9A9F1129, hex(words[6])            # csel x9, x9, xzr, ne
    assert words[7] == 0xAA090108, hex(words[7])            # orr x8, x8, x9
    print(f"selftest: UpdateFlag builds mask bit 9 (0x{BIT9_MASK:x}) from w20 = UseComputeShaderForAutoExposure() "
          f"called @0x9a1e6b8; the neighbouring call @{site:#x} is get_UseSSAO (bit 24)")

    # 2. the same value is stored to +0xd8 in UpdateFlag
    d8 = flag_writers(uni, UPDATE_FLAG, UPDATE_FLAG_END, IS_CSAE)
    assert [va for va, _ in d8] == [0x9A1E6C8], [hex(v) for v in d8]
    print("selftest: UpdateFlag stores it to +0xd8 (isCSAE) at 0x9a1e6c8")

    # 3. UseComputeShaderForAutoExposure short-circuits on ShouldUse and tail-calls BeAble
    w0 = struct.unpack("<I", uni.read(USE_CSAE, 4))[0]
    cs = dict(bls(uni, USE_CSAE, USE_CSAE + 0x74))
    should_sites = [s for s, t in cs.items() if t == SHOULD_USE]
    assert should_sites == [0x9A1EE20], [hex(v) for v in should_sites]
    # `tbz w0,#0` -> return 0, else tail `b 0x9a3ae30`
    body = struct.unpack("<5I", uni.read(0x9A1EE24, 0x14))
    assert (body[0] & 0xFF00001F) == 0x36000000, hex(body[0])     # tbz w0, #0
    tail = struct.unpack("<I", uni.read(0x9A1EE30, 4))[0]
    assert (tail >> 26) == 0b000101, hex(tail)
    assert (USE_CSAE + 0x30 + (((tail & 0x03FFFFFF) - (1 << 26) if tail & 0x02000000 else tail & 0x03FFFFFF) * 4)) == BE_ABLE
    print("selftest: UseComputeShaderForAutoExposure = ShouldUseAutoExposureInCurrentQuality() && BeAble()")

    # 4. Update re-derives +0xd8 from bit 9 of the effective mask, and writes it before UpdateFlag
    d8u = flag_writers(uni, CHAIN_UPDATE, CHAIN_UPDATE_END, IS_CSAE)
    assert [va for va, _ in d8u] == [0x9A30430], [hex(v) for v in d8u]
    pre = uni.read(0x9A3041C, 0x18)
    pw = struct.unpack("<6I", pre)
    assert pw[4] == 0x53092508, hex(pw[4])                     # ubfx w8, w8, #9, #1
    assert pw[5] == 0x39036268, hex(pw[5])                     # strb w8, [x19, #0xd8]
    print("selftest: Update derives +0xd8 as ubfx(mask&disable, #9, #1) at 0x9a3042c")

    # 5. call order inside Update
    u_calls = [t for _, t in bls(uni, CHAIN_UPDATE, CHAIN_UPDATE_END)]
    pos = {}
    for t in ORDER_BEFORE_FLAG + [UPDATE_FLAG] + ORDER_AFTER_FLAG:
        assert t in u_calls, hex(t)
        pos[t] = u_calls.index(t)
    assert max(pos[t] for t in ORDER_BEFORE_FLAG) < pos[UPDATE_FLAG] < min(pos[t] for t in ORDER_AFTER_FLAG), pos
    assert pos[UPDATE_EFFECT_RT] < pos[UPDATE_PARAM] < pos[SETUP_CMD_BUFFER], pos
    print(f"selftest: Update order ok -> checks {[hex(t) for t in ORDER_BEFORE_FLAG]} < UpdateFlag "
          f"< EffectRT < UpdateParam < SetupCommandBuffer")

    # 6. the AE pass is called from the relocated SetupWorldCommandBuffer body, not from its
    #    metadata VA, and SetupCommandBuffer reaches it through SetupPostAllCommandBuffer
    body = [s for s, t in bls(uni, AE_COMMAND_BUFFER_COPY, AE_COMMAND_BUFFER_COPY + 0x4000) if t == AE_PASS_COPY]
    assert body == [0x9A5241C], [hex(v) for v in body]
    swb = [t for _, t in bls(uni, AE_COMMAND_BUFFER, AE_COMMAND_BUFFER + 0x5C)]
    assert AE_PASS not in swb, swb          # the metadata VA is a guard + log + tail b, no AE call
    assert AE_PASS not in [t for _, t in bls(uni, AE_COMMAND_BUFFER, AE_COMMAND_BUFFER + 0xEFC)]
    scb = dict(bls(uni, SETUP_CMD_BUFFER, SETUP_CMD_BUFFER + 0x118))
    assert SETUP_POST_ALL in scb.values()
    assert AE_COMMAND_BUFFER in scb.values()
    assert [s for s, t in scb.items() if t == SETUP_POST_ALL][0] > [s for s, t in scb.items() if t == AE_COMMAND_BUFFER][0]
    # the isCSAE byte is consumed immediately after the AE call
    assert struct.unpack("<I", uni.read(0x9A5243C, 4))[0] == 0x39436268     # ldrb w8,[x19,#0xd8]
    print("selftest: AE pass lives in SetupWorldCommandBuffer@+0x30000 and is reached via SetupPostAllCommandBuffer")
    print("selftest: OK")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return

    uni = LibUnity(LIBUNITY)
    vas, rows = method_table(uni, Metadata(METADATA))
    print("== 1. every writer of the chain flag word (+0x1a8) in UpdateFlag\n")
    for va, op in flag_writers(uni, UPDATE_FLAG, UPDATE_FLAG_END, FLAG_WORD):
        print(f"  {va:#x}  str {op}   {owner(vas, rows, va)}")
    print("\n== 2. Update's calls that matter, in order\n")
    for site, tgt in bls(uni, CHAIN_UPDATE, CHAIN_UPDATE_END):
        name = owner(vas, rows, tgt)
        if tgt in (UPDATE_FLAG, UPDATE_EFFECT_RT, UPDATE_PARAM, SETUP_CMD_BUFFER):
            print(f"  {site:#x}  -> {tgt:#x}  {name}")
    print("\n== 3. decision\n")
    print("""  Update(chain):
    0x9a3041c  isCSAE = bit 9 of (chain+0x1a8 & chain+0x1b0)   <- last frame's mask
    0x9a30444  UpdateFlag()                                    <- rebuilds the mask for this frame
    0x9a305dc  UpdateEffectRT()
    0x9a305e8  UpdateParam()                                   <- BCGS keys for this frame
    0x9a305f0  SetupCommandBuffer()  ->  SetupWorldCommandBuffer() -> AE histogram pass
  Because the mask is rebuilt after it is read, the exposure the frame is metered with belongs
  to the previous frame.""")


if __name__ == "__main__":
    main()
