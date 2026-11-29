#!/usr/bin/env python3
"""Reproducer for Evidence E-0424 / E-0425 / E-0426 (issue #226).

Read-only. Reproduces, from the extracted A-1 code artifacts:

  1. The RuntimeData method rows (.ctor / Set / Default) via the metadata
     method-row -> pointer-table route (E-0086 / E-0204).
  2. E-0424's placement find: the .ctor/Set bodies are stored in the
     transformed merged-stub pool at file VA + 0x10000 under XOR 0x9E;
     decode and print them together with the shared five-float writer
     target 0x998ad7c (readable at VA == file).
  3. E-0426's Lerp blend-target excerpt (readable at VA == file).

The caller census (E-0425) is byte-exact and lives in the maintained
scanner; run:

  workspace/tools/venv/bin/python scripts/il2cpp_sweep_audit.py --bl \
      --va 0x43eb270 0x43eb258 0x998ae40 0x998af08 0x998b108 0x998b2b4

Usage:
  workspace/tools/venv/bin/python scripts/aces_writer_repro.py [--apk-dir DIR]
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "coi"))
import elf_meta as em  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# E-0424: file placement of the merged-stub pool (VA + delta, XOR key).
POOL_DELTA = 0x10000
POOL_XOR = 0x9E

# E-0426: SimpleACESSetting.Lerp blend-target excerpt (VA == file).
LERP_EXCERPT = (0x998B154, 0x998B18C)

# E-0424: shared five-float writer tail-call target (VA == file).
SHARED_WRITER = 0x998AD7C


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--apk-dir", default=os.path.join(ROOT, "workspace", "apk", "x"))
    args = ap.parse_args()

    meta = em.Metadata(os.path.join(args.apk_dir, "assets/bin/Data/Managed/Metadata/global-metadata.dat"))
    uni = em.LibUnity(os.path.join(args.apk_dir, "lib/arm64-v8a/libunity.so"))
    so = open(os.path.join(args.apk_dir, "lib/arm64-v8a/libunity.so"), "rb").read()

    # 1. RuntimeData rows.
    rows = {}
    for rec in meta.iterations():
        if rec["declaringType"] == 19540:  # RuntimeData (A-1); A-2's is 19442
            rows[rec["name"]] = (rec["row"], rec["methodIndex"], uni.reloc.method_va(rec["methodIndex"]))
    print("== RuntimeData (typedef 19540) method rows")
    for name, (row, mi, va) in rows.items():
        print(f"  row {row} methodIndex {mi} VA {va:#x} {name}")

    # 2. Pool placement decode: bodies at file VA + 0x10000, XOR 0x9E.
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    except ImportError:
        print("capstone not installed; showing raw words only")
        Cs = None

    print(f"\n== .ctor/Set bodies: file VA + {POOL_DELTA:#x}, XOR {POOL_XOR:#x}")
    for name in (".ctor", "Set"):
        va = rows[name][2]
        off = va + POOL_DELTA
        raw = bytes(b ^ POOL_XOR for b in so[off:off + 32])
        print(f"-- {name} VA {va:#x} (file {off:#x})")
        if Cs:
            md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
            for ins in md.disasm(raw, va):
                print(f"  {ins.address:x}: {ins.mnemonic} {ins.op_str}")

    print(f"\n== shared writer {SHARED_WRITER:#x} (VA == file)")
    if Cs:
        md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
        for ins in md.disasm(uni.read(SHARED_WRITER, 24), SHARED_WRITER):
            print(f"  {ins.address:x}: {ins.mnemonic} {ins.op_str}")

    lo, hi = LERP_EXCERPT
    print(f"\n== Lerp excerpt {lo:#x}..{hi:#x} (VA == file)")
    if Cs:
        md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
        for ins in md.disasm(uni.read(lo, hi - lo), lo):
            print(f"  {ins.address:x}: {ins.mnemonic} {ins.op_str}")

    print("\n== caller census (E-0425):")
    print("  workspace/tools/venv/bin/python scripts/il2cpp_sweep_audit.py --bl \\")
    print("      --va 0x43eb270 0x43eb258 0x998ae40 0x998af08 0x998b108 0x998b2b4")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
