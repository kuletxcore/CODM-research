#!/usr/bin/env python3
"""Reproduce E-0236: find the scoped runtime writer of CODPostEffectChain.UseOnePassWithHigh.

Read-only, static A-1 analysis. Needs `scripts/assemble_apk.sh` to have run and
`lief`/`capstone` in the active Python environment. No game bytes or decoded
files are written; output is a handful of instruction lines only.

Usage:
    python3 scripts/find_onepass_writers.py
    python3 scripts/find_onepass_writers.py --selftest
"""
import importlib.util
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BCGS = os.path.join(ROOT, "scripts", "bcgs_uniforms.py")
FIELD_OFF = 0x204                 # E-0096: UseOnePassWithHigh
GET_INSTANCE = 0x9A0D0C0          # CODPostEffectChain.get_Instance (E-0096)
SETTER = 0x931584C                # TournamentSeasonStartNavController.SetPostProcessCameraEnable
SCOPED_NAME = "SetPostProcessCameraEnable"


def load_bin():
    spec = importlib.util.spec_from_file_location("bcgs_uniforms", BCGS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Bin()


def is_store(word):
    # 32-bit STR (unsigned offset): 0xB9000000 | (imm12 << 10) | (Rn << 5) | Rt,
    # with imm12 = byte offset / 4. 0x204 / 4 == 0x81.
    return (word & 0xFFC00000) == 0xB9000000 and ((word >> 10) & 0xFFF) == FIELD_OFF // 4


def scoped_stores(bin_):
    out = []
    for off in range(0, len(bin_.code) - 4, 4):
        word = int.from_bytes(bin_.code[off:off + 4], "little")
        if not is_store(word):
            continue
        va = bin_.base + off
        window = bin_.dis(va - 0x50, 0xA0)
        if not any(ins.mnemonic == "bl" and ins.op_str == f"#0x{GET_INSTANCE:x}"
                   for ins in window):
            continue
        name = bin_.name_at(bin_.owner_of(va) or 0)
        if name == SCOPED_NAME:
            out.append((va, word))
    return out


def caller_value(bin_, call_site):
    """Read the bool argument set immediately before the direct bl, if visible."""
    for ins in bin_.dis(call_site - 0x20, 0x20):
        if ins.address == call_site - 4 and ins.mnemonic == "mov":
            if ins.op_str == "w1, #1":
                return "1"
            if ins.op_str in ("w1, wzr", "w1, #0"):
                return "0"
    return "?"


def main():
    if "--selftest" in sys.argv:
        assert is_store(0xB9020668)       # str w8, [x19, #0x204]
        assert is_store(0xB9020409)       # str w9, [x8,  #0x204]
        assert not is_store(0xB9400409)   # ldr w9, [x0,  #0x004]
        assert not is_store(0xB9020809)   # str w9, [x4,  #0x208]
        print("selftest passed")
        return 0
    bin_ = load_bin()
    hits = scoped_stores(bin_)
    print(f"scoped stores to CODPostEffectChain+0x{FIELD_OFF:x}: {len(hits)}")
    for va, word in hits:
        print(f"  {va:#x}  {struct.pack('<I', word).hex()}  "
              f"{bin_.name_at(bin_.owner_of(va) or 0)}")
    callers = bin_.callers(SETTER)
    print(f"direct callers of {bin_.name_at(SETTER)}: {len(callers)}")
    for site in callers:
        print(f"  {site:#x}  {bin_.name_at(bin_.owner_of(site) or 0)} "
              f"bool={caller_value(bin_, site)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
