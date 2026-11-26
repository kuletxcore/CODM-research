#!/usr/bin/env python3
"""Reproduce the narrow A-1 Vulkan HDR-surface call-site check for T-58.

Usage:
  scripts/assemble_apk.sh
  python3 -m venv workspace/tools/venv
  workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/audit_hdr_output_path.py --selftest
  workspace/tools/venv/bin/python scripts/audit_hdr_output_path.py

The game library is extracted only under git-ignored workspace/. This script checks the
AArch64 direct-branch caller of the native Vulkan initialization wrapper and validates the
argument-building sequence at that caller. It does not execute or modify the client, decode
protected pages, or inspect unrelated native code.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import struct
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLIT = os.path.join(ROOT, "workspace", "apk", "splits", "split_config.arm64_v8a.apk")
SO = os.path.join(ROOT, "workspace", "libunity.so")
EXPECTED_SHA256 = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"
WRAPPER = 0x37AEE10
CALLER = 0x37FDE48


def branch_target(word: int, pc: int) -> int | None:
    """Return the destination of AArch64 B/BL, otherwise None."""
    op = word & 0xFC000000
    if op not in (0x14000000, 0x94000000):
        return None
    imm26 = word & 0x03FFFFFF
    if imm26 & (1 << 25):
        imm26 -= 1 << 26
    return pc + (imm26 << 2)


def selftest() -> None:
    # Encode BL from PC 0x1000 to 0x1100 (imm26 = 64 instructions).
    assert branch_target(0x94000040, 0x1000) == 0x1100
    # Encode B backwards from 0x2000 to 0x1f00 (imm26 = -64 instructions).
    assert branch_target(0x17FFFFC0, 0x2000) == 0x1F00
    assert branch_target(0xD65F03C0, 0x1000) is None
    print("branch decoder self-test: 3/3 passed")


def extract() -> None:
    if os.path.exists(SO):
        return
    if not os.path.isfile(SPLIT):
        raise SystemExit(f"missing {SPLIT}; run scripts/assemble_apk.sh first")
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    with zipfile.ZipFile(SPLIT) as apk:
        with apk.open("lib/arm64-v8a/libunity.so") as source, open(SO, "wb") as target:
            while block := source.read(1024 * 1024):
                target.write(block)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return

    extract()
    digest = hashlib.sha256(open(SO, "rb").read()).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"A-1.10 hash mismatch: {digest}")

    try:
        import lief
    except ImportError as exc:
        raise SystemExit("install lief in workspace/tools/venv first") from exc

    elf = lief.parse(SO)
    if elf is None:
        raise SystemExit("LIEF could not parse A-1.10")
    text = next((section for section in elf.sections if section.name == ".text"), None)
    if text is None:
        raise SystemExit("A-1.10 has no .text section")
    code = bytes(text.content)
    base = text.virtual_address

    callers = []
    for offset in range(0, len(code) - 3, 4):
        word = struct.unpack_from("<I", code, offset)[0]
        if branch_target(word, base + offset) == WRAPPER and (word & 0xFC000000) == 0x94000000:
            callers.append(base + offset)

    if callers != [CALLER]:
        raise SystemExit(f"expected the reviewed sole BL caller {[hex(CALLER)]}, got {[hex(x) for x in callers]}")

    # The caller derives a byte boolean from a loaded native table field, then passes it
    # in the wrapper's seventh stack slot. Check the exact AArch64 words and destinations.
    checks = {
        0x37FDE2C: 0xB9406508,  # ldr w8, [x8, #0x64]
        0x37FDE38: 0x7100011F,  # cmp w8, #0
        0x37FDE40: 0x1A9F07E8,  # cset w8, ne
        0x37FDE44: 0x390023E8,  # strb w8, [sp, #8]
    }
    for va, expected in checks.items():
        actual = struct.unpack_from("<I", code, va - base)[0]
        if actual != expected:
            raise SystemExit(f"instruction mismatch at {va:#x}: {actual:#010x} != {expected:#010x}")
    call_word = struct.unpack_from("<I", code, CALLER - base)[0]
    if branch_target(call_word, CALLER) != WRAPPER:
        raise SystemExit("caller BL target changed")

    print(f"A-1.10 SHA-256: {digest}")
    print(f".text VA/size: {base:#x}/{len(code):#x}")
    print(f"direct BL caller(s) of {WRAPPER:#x}: {[hex(x) for x in callers]}")
    print("caller passes ([native table entry + 0x64] != 0) as a byte argument")
    print("result: statically present conditional HDR-init path; runtime field value is not established")


if __name__ == "__main__":
    main()
