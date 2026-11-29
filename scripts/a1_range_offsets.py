#!/usr/bin/env python3
"""T-95: verify the four binary32 divides and Range return stores in A-1 only.

Run after assemble_apk.sh with capstone and pyelftools. --listing prints the
fixed helper/caller windows for review of the inputs and control flow. No game
code is executed, no other branch is followed, and no extracted file is written.
"""
import argparse
import hashlib
from pathlib import Path

from bcgs_native_trace import ROOT, ScopedImage, Unsupported

SO_SHA256 = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"
HELPER = 0x998320c
SAVE_OUT = 0x998352c
WINDOWS = ((HELPER, 0x9983274), (SAVE_OUT, 0x9983674))  # exclusive ends


def verify(split, listing=False):
    image = ScopedImage(split)  # checks A-1.2; loads are ELF PT_LOAD mappings
    if hashlib.sha256(image.data).hexdigest() != SO_SHA256:
        raise Unsupported("A-1.10 library hash mismatch")

    image.md.detail = True
    sites = {}
    for start, end in WINDOWS:
        offsets = [off + start - va for va, off, size in image.loads
                   if va <= start and end <= va + size]
        if len(offsets) != 1:
            raise Unsupported(f"no unique file-backed mapping for {start:#x}")
        off = offsets[0]
        # Both windows are readable as stored. No whole-image disassembly.
        block = image.data[off:off + end - start]
        instructions = list(image.md.disasm(block, start))
        if [i.address for i in instructions] != list(range(start, end, 4)):
            raise Unsupported(f"incomplete disassembly at {start:#x}")
        for i in instructions:
            pos = i.address - start
            sites[i.address] = i, block[pos:pos + 4]
            if start == SAVE_OUT and i.address > SAVE_OUT:
                # x19 is callee-saved. Check that the caller doesn't reassign
                # it (including the w19 alias) before the last output store.
                written = {i.reg_name(r) for r in i.regs_access()[1]}
                if written & {"x19", "w19"}:
                    raise Unsupported(f"output pointer overwritten at {i.address:#x}")
            if listing:
                print(f"{i.address:#010x}  {i.mnemonic:5} {i.op_str}")

    # Independently encode FDIV Sd, Sn, Sm using the A64 single-precision
    # opcode and register fields. Compare with file bytes, not just a count
    # of divide mnemonics (a swapped lane must fail).
    for va, d, n, m in ((0x9983258, 1, 2, 0), (0x9983260, 0, 2, 0),
                        (0x9983264, 2, 2, 4), (0x9983268, 3, 3, 4)):
        word = 0x1e201800 | (m << 16) | (n << 5) | d
        i, raw = sites[va]
        if (raw != word.to_bytes(4, "little") or
                (i.mnemonic, i.op_str) != ("fdiv", f"s{d}, s{n}, s{m}")):
            raise Unsupported(f"Range divide differs at {va:#x}")

    # The integer restore between the FP stores does not touch the FP lanes.
    for va, mnemonic, operands in (
        (SAVE_OUT, "mov", "x19, x4"), (0x9983664, "bl", f"#{HELPER:#x}"),
        (0x9983668, "stp", "s0, s1, [x19]"), (0x998366c, "ldp", "x22, x21, [sp, #0x70]"),
        (0x9983670, "stp", "s2, s3, [x19, #8]"),
    ):
        i, _ = sites[va]
        if (i.mnemonic, i.op_str) != (mnemonic, operands):
            raise Unsupported(f"Range output handoff differs at {va:#x}")
    print("A-1.10 hash verified; all four FDIV encodings match; caller stores xy then zw.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", type=Path,
                        default=ROOT / "workspace/apk/splits/split_config.arm64_v8a.apk")
    parser.add_argument("--listing", action="store_true", help="show only the checked helper/caller windows")
    args = parser.parse_args()
    verify(args.split, args.listing)
