#!/usr/bin/env python3
"""Disassemble a short AArch64 window of A-1.2's ``libunity.so``.

Applies E-0061's published page rule (a 4 KiB page whose page number has a low
nibble of 0, 1, 2 or 15 is stored XOR 0x9E; every other page is plain) and reads
float32 constants from ``.rodata``. It is an *analysis* helper only: CI does not
run it, it needs the optional ``capstone`` package, and it prints at most the
lines a finding quotes. It never writes, executes or patches the binary.

Usage:
    python3 scripts/arm64_page_disasm.py <libunity.so> <hex-va> <hex-length>
    python3 scripts/arm64_page_disasm.py <libunity.so> --float <hex-va>
    python3 scripts/arm64_page_disasm.py --selftest

For A-1.2, ``VA == file offset`` for both ``.rodata`` (0x30e0e0) and ``il2cpp``
(0x450d0dc), so no ELF relocation is needed. Example (E-0166):

    python3 scripts/arm64_page_disasm.py libunity.so 0x99631ec 0x40
    python3 scripts/arm64_page_disasm.py libunity.so --float 0x3bdd84
"""

import struct
import sys

XOR_PAGES = (0, 1, 2, 15)
XOR_BYTE = 0x9E


def stored_page(va):
    """True when E-0061 says this page is stored XOR 0x9E."""
    return ((va >> 12) & 0xF) in XOR_PAGES


def read_window(blob, va, length):
    raw = bytearray(blob[va:va + length])
    if stored_page(va):
        for i in range(len(raw)):
            raw[i] ^= XOR_BYTE
    return bytes(raw)


def float_at(blob, va):
    return struct.unpack_from("<f", blob, va)[0]


def disassemble(blob, va, length):
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    except ImportError:
        raise SystemExit("capstone is needed for --disasm (pip install capstone==5.0.9)")
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    code = read_window(blob, va, length)
    for ins in md.disasm(code, va):
        print(f"{ins.address:08x}  {ins.bytes.hex():<12s} "
              f"{ins.mnemonic:9s} {ins.op_str}")


def selftest():
    # A plain page and an XOR page: the same bytes must decode differently.
    assert not stored_page(0x99631ec)
    assert stored_page(0xaac08d4)
    body = bytes.fromhex("0400541e")  # fmul s2, s2, s4 ...
    xored = bytes(b ^ XOR_BYTE for b in body)
    xor_page_blob = bytearray(0xaac08d4 + 4)
    xor_page_blob[0xaac08d4:0xaac08d4 + 4] = xored
    assert read_window(bytes(xor_page_blob), 0xaac08d4, 4) == body
    plain_page_blob = bytearray(0x99631ec + 4)
    plain_page_blob[0x99631ec:0x99631ec + 4] = body
    assert read_window(bytes(plain_page_blob), 0x99631ec, 4) == body
    blob = bytearray(16)
    struct.pack_into("<f", blob, 4, 0.14)
    assert abs(float_at(bytes(blob), 4) - 0.14) < 1e-8
    print("selftest passed")
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        return selftest()
    if len(argv) < 3:
        raise SystemExit("need <libunity.so> and an address (see --help)")
    path = argv[0]
    with open(path, "rb") as fh:
        blob = fh.read()
    if argv[1] == "--float":
        va = int(argv[2], 16)
        print(f"0x{va:x}  {float_at(blob, va):.9g}  "
              f"0x{struct.unpack_from('<I', blob, va)[0]:08x}")
        return 0
    va = int(argv[1], 16)
    length = int(argv[2], 16)
    print(f"# VA 0x{va:x}, 0x{length:x} bytes, XOR page = {stored_page(va)}")
    disassemble(blob, va, length)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
