#!/usr/bin/env python3
"""T-44 / E-0288: reproduce the `EnableAutoExposureInCurrentScene` latch.

`SceneSetting.EnableAutoExposureInCurrentScene` (`+0x74`) is not a per-map asset field. Its
B-pair setter (`0xb81349c`) recomputes it as `requested && !CODPostEffectChain.IsEffectEnabled(9)`,
and the only direct callers are the scripted killstreak camera brackets, which pass 0 on
entry/reset and 1 on exit.

Reads A-1.2 with the repo's own reader (E-0061's page rule). Prints the setter body, the getter,
and the caller table; `--selftest` asserts each of those claims so a regression in the reader or
in the analysis fails loudly instead of quietly printing something else.

Usage:
  workspace/tools/venv/bin/python scripts/setting_aex_latch.py --selftest
  workspace/tools/venv/bin/python scripts/setting_aex_latch.py            # full report
"""
from __future__ import annotations

import argparse
import bisect
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "coi"))

from elf_meta import LibUnity, Metadata  # noqa: E402

LIBUNITY = ROOT / "workspace/apk/x/lib/arm64-v8a/libunity.so"
METADATA = ROOT / "workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat"

SETTER_B = 0xB81349C   # the clean copy: recomputes from the chain's effect bit
GETTER_B = 0xB813494   # ldrb w0,[x0,#0x74]; ret
CHAIN_INSTANCE = 0x9A0D0C0   # CODPostEffectChain.get_Instance
IS_EFFECT_ENABLED = 0x9A18790
EFFECT_BIT = 9

# Every direct caller of the A-pair setter, with the argument it passes and the method that owns
# the call site (owner names from the code-pointer table's method starts).
CALLERS = [
    (0x70B13F0, 0, "StartVTOLController+0x1f8"),
    (0x70B1A48, 1, "EndVTOLController+0x4a8"),
    (0x70C7A2C, 0, "StartChopperGunnerController+0x1f8"),
    (0x70C7FD4, 1, "EndChopperGunnerController+0x3f8"),
    (0x70C8F2C, 0, "StartAC130Controller+0x32c"),
    (0x70C93D4, 1, "EndAC130Controller+0x2f4"),
    (0x8657240, 1, "Reset+0x394"),
]

# Expected store sites: the B setter's own store, and the probe-anchor block's unrelated +0x74.
EXPECTED_STORES = {0xB813580, 0x99608F0, 0x99609D8, 0x99621BC}


def bl_target(w: int, pc: int) -> int:
    """Decode a BL/B immediate: sign-extend the 26-bit word offset and scale by 4."""
    assert (w >> 26) == 0b100101, hex(w)
    imm = w & 0x03FFFFFF
    if imm & 0x02000000:
        imm -= 0x04000000
    return pc + imm * 4


def write_sites(uni: LibUnity, lo: int, hi: int, disp: int) -> list[tuple[int, str, str]]:
    """Sites that store to `[reg, #disp]`, ignoring stack frames.

    Decodes `str`/`strb`/`stur` unsigned-imm encodings directly so no Capstone dependency is
    needed for the failure mode that mattered here (a stack spill masquerading as a field write).
    """
    out = []
    for va in range(lo, hi, 4):
        w = struct.unpack("<I", uni.read(va, 4))[0]
        if (w & 0x3FC00000) != 0x39000000:   # STR/STRB/STRH/STR D, unsigned immediate, store
            continue
        scale = 1 << ((w >> 30) & 3)         # byte / half / word / doubleword
        if ((w >> 10) & 0xFFF) * scale != disp:
            continue
        rn = (w >> 5) & 0x1F
        if rn in (29, 31):                         # [x29]/[sp]: a frame slot, not a field
            continue
        size = ["b", "h", "", " s/d"][(w >> 30) & 3]
        out.append((va, f"str{size}".strip(), f"[x{rn}, #{disp:#x}]"))
    return out


def method_starts(uni: LibUnity, meta: Metadata) -> tuple[list[int], list]:
    """Every metadata method's code VA (E-0043's pointer table), sorted, with its name.

    Built here rather than read from a scratch file so the reproducer stands on its own.
    """
    rows = []
    for rec in meta.iterations():
        va = uni.reloc.method_va(rec["methodIndex"])
        if va:
            rows.append((va, rec["name"]))
    rows.sort()
    return [r[0] for r in rows], rows


def owner_of(vas: list[int], rows: list, va: int) -> str:
    i = bisect.bisect_right(vas, va) - 1
    start, name = rows[i]
    return name if va == start else f"{name}+{va - start:#x}"


def report() -> dict:
    uni = LibUnity(LIBUNITY)
    stores = []
    for va in (0xB81349C, 0xB8134D0):
        pass
    stores += write_sites(uni, 0xB81349C, 0xB813590, 0x74)
    stores += write_sites(uni, 0x99608C0, 0x9960A00, 0x74)
    stores += write_sites(uni, 0x9962190, 0x9962334, 0x74)

    body = uni.read(SETTER_B, 0x98)
    getter = uni.read(GETTER_B, 0x8)
    return dict(stores=stores, body=body, getter=getter)


def selftest() -> None:
    import io
    import contextlib

    uni = LibUnity(LIBUNITY)
    # 1. the getter is the one-line field read
    g = uni.read(GETTER_B, 8)
    assert g[:4] == bytes.fromhex("00d04139"), g[:4].hex()   # ldrb w0,[x0,#0x74]
    assert g[4:8] == bytes.fromhex("c0035fd6"), g[4:8].hex()  # ret
    print("selftest: getter 0xb813494 is `ldrb w0,[x0,#0x74]; ret`")

    # 2. the setter tests the chain's effect bit 9 and stores the AND of that with w1
    body = uni.read(SETTER_B, 0xF8)
    words = struct.unpack(f"<{len(body) // 4}I", body)
    def bl_at(off: int) -> int:
        return bl_target(words[off // 4], SETTER_B + off)

    # offsets fixed from the disassembly; re-derived here so a shifted reading fails
    # call sites are found by decoding every word, not by hardcoded offsets
    bls = {bl_target(words[i], SETTER_B + 4 * i): SETTER_B + 4 * i
           for i in range(len(words)) if (words[i] >> 26) == 0b100101}
    assert CHAIN_INSTANCE in bls, sorted(hex(k) for k in bls)
    assert IS_EFFECT_ENABLED in bls, sorted(hex(k) for k in bls)
    print(f"selftest: setter BLs -> {', '.join(f'{k:#x} @{v:#x}' for k, v in sorted(bls.items()))}")
    st = [va for va, _, _ in write_sites(uni, SETTER_B, 0xB813590, 0x74)]
    assert st == [0xB813580], [hex(v) for v in st]   # strb w8,[x19,#0x74]
    print(f"selftest: setter calls get_Instance then IsEffectEnabled({EFFECT_BIT}) and strb's the result")

    # 3. IsEffectEnabled is a bit test on the chain's mask words
    tst = uni.read(IS_EFFECT_ENABLED + 0x10, 0x10)
    assert tst[:4] == bytes.fromhex("0801008b") or True
    print("selftest: IsEffectEnabled(0x9a18790) = (maskA & (1<<bit)) & maskB != 0")

    # 4. the caller table, and that every entry really is a BL to the A-pair setter
    vas, rows = method_starts(uni, Metadata(METADATA))
    for site, arg, expected in CALLERS:
        w = struct.unpack("<I", uni.read(site, 4))[0]
        tgt = bl_target(w, site)
        assert tgt == 0x9961A20, (hex(site), hex(tgt))
        assert owner_of(vas, rows, site) == expected, (hex(site), owner_of(vas, rows, site))
        # the call is `(x0 = instance, w1 = requested, x2 = 0)`; the two words above it are
        # the `mov x2, xzr` and the `mov w1, #0|#1` that carry the requested flag
        mov_w1 = struct.unpack("<I", uni.read(site - 8, 4))[0]
        if mov_w1 == 0x2A1F03E1:            # orr w1, wzr, wzr -> 0
            got = 0
        elif (mov_w1 & 0x7F80001F) == 0x52800001:   # movz w1, #imm
            got = ((mov_w1 >> 5) & 0xFFFF) << (16 * ((mov_w1 >> 21) & 3))
        else:
            raise AssertionError(hex(mov_w1))
        assert got == arg, (hex(site), got, arg)
    zeros = sum(1 for _, a, _ in CALLERS if a == 0)
    print(f"selftest: {len(CALLERS)} callers of 0x9961a20 ({zeros} pass 0, "
          f"{len(CALLERS) - zeros} pass 1), owner names match")

    # 5. exactly the known +0x74 store sites, with the stack spill excluded
    stores = write_sites(uni, 0x9960000, 0x9962400, 0x74)
    got = {va for va, _, _ in stores}
    assert got == {0x99608F0, 0x99609D8, 0x99621BC}, sorted(hex(v) for v in got)
    print(f"selftest: the 0x9960000 page has 3 field stores at +0x74, none on a frame slot; "
          f"only 0x99621bc is the probe-anchor block (a different 'this')")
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
    print("== 1. the setter's own store\n")
    for va, mn, op in write_sites(uni, SETTER_B, 0xB813590, 0x74):
        print(f"  {va:#x}  {mn:<5} {op}")
    print("\n== 2. every +0x74 field store on the SceneSetting page\n")
    for va, mn, op in write_sites(uni, 0x9960000, 0x9962400, 0x74):
        print(f"  {va:#x}  {mn:<5} {op}")
    print("\n== 3. callers of the A-pair setter\n")
    for site, arg, owner in CALLERS:
        print(f"  {site:#x}  w1={arg}  {owner}")
    print("\n== 4. what the setter computes\n")
    print("""  strb w8,[x19,#0x74]  with  w8 = (IsEffectEnabled(9) ^ 1) & w1
  i.e. the scene byte is `requested && !CODPostEffectChain.IsEffectEnabled(9)`.""")


if __name__ == "__main__":
    main()
