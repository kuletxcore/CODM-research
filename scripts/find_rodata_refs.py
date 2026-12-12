#!/usr/bin/env python3
"""Find AArch64 code references to one `.rodata` address in A-1.2's ``libunity.so``.

E-0166 recorded the float32 ``1/2.2`` (``0x3ee8ba2f``) at `.rodata`
VA ``0x3bdd38`` with no call site. This tool scans the executable sections of
``libunity.so`` for:

* ``ADRP`` instructions whose computed page equals the page of the target
  (the canonical way position-dependent AArch64 code references `.rodata`);
* ``ADR`` instructions whose computed byte offset equals the target;
* ``MOVZ``/``MOVK``/``MOVN`` candidates that carry the low or high half of the
  target address (a possible literal materialisation, refined by disassembly);
* 8-byte little-endian slots holding the target VA (literal pools / pointer
  tables), reported as a census only.

E-0061's published page rule (a 4 KiB page whose page number has a low nibble
of 0, 1, 2 or 15 is stored XOR ``0x9E``) is applied to the ``il2cpp`` section.
``.text`` decodes in the clear, as measured in this pass. It is an *analysis*
helper only: it never writes, executes or patches the binary.

Usage:
    python3 scripts/find_rodata_refs.py <libunity.so> <target-hex-va> [--window BYTES]
    python3 scripts/find_rodata_refs.py --selftest
"""

import bisect
import struct
import sys

XOR_PAGES = (0, 1, 2, 15)
XOR_BYTE = 0x9E

# A-1.2 section bounds (lief 1.0.0; VA == file offset for all three). E-0166.
TEXT_VA, TEXT_SIZE = 0x3127A00, 0x13E56DC
IL2CPP_VA, IL2CPP_SIZE = 0x450D0DC, 0xAB32554


def page_is_transformed(page_va):
    return ((page_va >> 12) & 0xF) in XOR_PAGES


def read_page_transformed(blob, va, length):
    out = bytearray()
    pos = va
    end = va + length
    while pos < end:
        page = pos & ~0xFFF
        chunk = min(end, page + 0x1000) - pos
        raw = blob[pos:pos + chunk]
        if page_is_transformed(page):
            raw = bytes(b ^ XOR_BYTE for b in raw)
        out += raw
        pos += chunk
    return bytes(out)


def _sext21(v):
    if v & (1 << 20):
        v -= 1 << 21
    return v


def adrp_target(insn, pc):
    immlo = (insn >> 29) & 0x3
    immhi = (insn >> 5) & 0x7FFFF
    imm = _sext21((immhi << 2) | immlo)
    return ((pc & ~0xFFF) + (imm << 12)) & 0xFFFFFFFFFFFFFFFF


def adr_target(insn, pc):
    immlo = (insn >> 29) & 0x3
    immhi = (insn >> 5) & 0x7FFFF
    imm = _sext21((immhi << 2) | immlo)
    return (pc + imm) & 0xFFFFFFFFFFFFFFFF


def scan_region(blob, base_va, size, target):
    """Word-scan a plain (untransformed) region like ``.text``."""
    return scan_decoded(blob[:size], base_va, target)


def decode_il2cpp(blob):
    """Return a bytes copy of the il2cpp section with E-0061's XOR undone."""
    raw = blob[IL2CPP_VA:IL2CPP_VA + IL2CPP_SIZE]
    out = bytearray(len(raw))
    for off in range(0, len(raw), 0x1000):
        page = raw[off:off + 0x1000]
        if page_is_transformed((IL2CPP_VA + off) & ~0xFFF):
            page = bytes(b ^ XOR_BYTE for b in page)
        out[off:off + len(page)] = page
    return bytes(out)


def scan_decoded(img, base_va, target):
    target_page = target & ~0xFFF
    adrp_hits, adr_hits, movz_hits = [], [], []
    low16, high16 = target & 0xFFFF, (target >> 16) & 0xFFFF
    for off in range(0, len(img) - 4 + 1, 4):
        va = base_va + off
        insn = struct.unpack_from("<I", img, off)[0]
        hi = insn & 0x9F000000
        if hi == 0x90000000:
            if adrp_target(insn, va) == target_page:
                adrp_hits.append((va, insn & 0x1F))
        elif hi == 0x10000000:
            if adr_target(insn, va) == target:
                adr_hits.append((va, insn & 0x1F))
        elif (insn & 0x7F000000) in (0x52000000, 0x72000000, 0x12000000, 0x32000000):
            imm16 = (insn >> 5) & 0xFFFF
            if imm16 in (low16, high16):
                movz_hits.append((va, insn))
    return adrp_hits, adr_hits, movz_hits


def disasm_window(blob, va, start, length, transformed):
    """Annotate an il2cpp/.text window; prints Capstone output with notes."""
    try:
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
        from capstone.arm64 import ARM64_OP_MEM
    except ImportError:
        raise SystemExit("capstone is needed (pip install capstone)")
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    md.detail = True
    code = read_page_transformed(blob, start, length) if transformed else blob[start:start + length]
    regs = {}
    for ins in md.disasm(code, start):
        note = ""
        if ins.mnemonic == "adrp":
            page = int(ins.op_str.split("#")[1], 0)
            regs[ins.operands[0].reg] = page
        for op in ins.operands:
            if op.type == ARM64_OP_MEM and op.mem.base in regs:
                eff = regs[op.mem.base] + op.mem.disp
                note = f"  # [{eff:#x}]"
                if len(ins.mnemonic) >= 3 and ins.mnemonic.startswith("ldr"):
                    if 0 <= eff <= len(blob) - 4:
                        b = blob[eff:eff + 4]
                        note += f" = {b.hex()} (f32 {struct.unpack('<f', b)[0]:.6g})"
                break
        marker = ">>" if ins.address == va else "  "
        print(f"  {marker} {ins.address:08x}  {ins.mnemonic:9s} {ins.op_str}{note}")


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--selftest":
        # ADRP encoding of a known page from a known PC.
        pc, target_page = 0x450D0DC, 0x3bdd000
        imm = (target_page - (pc & ~0xFFF)) >> 12
        imm21 = imm & 0x1FFFFF
        immlo, immhi = imm21 & 0x3, (imm21 >> 2) & 0x7FFFF
        insn = 0x90000000 | (immlo << 29) | (immhi << 5) | 8
        assert adrp_target(insn, pc) == target_page
        assert adr_target(0x10000000 | ((imm21 & 3) << 29) | (((imm21 >> 2) & 0x7FFFF) << 5) | 8, 0x1000) == 0x1000 + (imm21 if not imm21 & (1 << 20) else imm21 - (1 << 21))
        p = page_is_transformed(0xAAC0000)
        assert p and not page_is_transformed(0x450D0DC)
        print("selftest passed")
        return 0
    path, target_s = argv[0], argv[1]
    target = int(target_s, 16)
    blob = open(path, "rb").read()

    print(f"# target 0x{target:x} (page 0x{target & ~0xfff:x})")
    print(f"# il2cpp VA==offset: {IL2CPP_VA:#x} size {IL2CPP_SIZE:#x}; "
          f"page rule {XOR_PAGES} XOR 0x{XOR_BYTE:02x}")

    print("# scanning .text (plain)...", flush=True)
    text = blob[TEXT_VA:TEXT_VA + TEXT_SIZE]
    t_adrp, t_adr, t_movz = scan_region(text, TEXT_VA, len(text), target)
    print(f"#   adrp {len(t_adrp)}  adr {len(t_adr)}  movz/movk-half {len(t_movz)}", flush=True)

    print("# decoding il2cpp (E-0061 page rule)...", flush=True)
    img = decode_il2cpp(blob)
    print("# scanning il2cpp...", flush=True)
    i_adrp, i_adr, i_movz = scan_decoded(img, IL2CPP_VA, target)
    print(f"#   adrp {len(i_adrp)}  adr {len(i_adr)}  movz/movk-half {len(i_movz)}", flush=True)

    for label, hits in ((".text ADRP", t_adrp), ("il2cpp ADRP", i_adrp),
                        (".text ADR", t_adr), ("il2cpp ADR", i_adr)):
        for va, rd in hits:
            print(f"{label}  pc=0x{va:x}  rd=x{rd}")

    for label, hits in ((".text MOVZ/MOVK", t_movz), ("il2cpp MOVZ/MOVK", i_movz)):
        for va, insn in hits:
            print(f"{label}  pc=0x{va:x}  insn=0x{insn:08x}")

    slot = struct.pack("<Q", target)
    n_slot = 0
    pos = 0
    while True:
        i = blob.find(slot, pos)
        if i < 0:
            break
        n_slot += 1
        print(f"8-byte slot at file offset 0x{i:x}")
        pos = i + 1
    print(f"# 8-byte target-VA slots: {n_slot}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
