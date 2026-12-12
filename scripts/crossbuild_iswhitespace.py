#!/usr/bin/env python3
"""T-83 / issue #212: compare the A-1 and A-2 share-code parser's whitespace helper.

PR #195 (T-75, branch-local E-0324/E-0325, ported as E-0347/E-0348) showed that A-1's ``Number.Parse``
calls ``System.Char.IsWhiteSpace`` at ``0xa8ed5a0`` and that the body implements
the documented .NET table structurally: a category gate, a TAB..CR range, the
three Unicode separator categories, and exactly two literal exceptions
(U+0085 NEL, U+205F MMSP). The runtime category-table bytes themselves remain
an L2 residual. This reproducer asks the same narrow question of the Garena
build: does A-2's parse body call its own ``System.Char.IsWhiteSpace``, and does
that body make the same decisions?

It reads only the git-ignored assembled code splits (``scripts/assemble_apk.sh``
and ``scripts/assemble_apk_a2.sh``, both WITHOUT --packs), reuses the v23
metadata/ELF reader in ``scripts/crossbuild_sharecode.py``, and prints method
rows, addresses and the control-flow constants. Nothing is executed, patched or
repackaged; no asset packs, shaders, LUTs, footage or decoded game binaries are
committed.

Usage:
    workspace/tools/venv/bin/python scripts/crossbuild_iswhitespace.py --selftest
    workspace/tools/venv/bin/python scripts/crossbuild_iswhitespace.py

``--selftest`` uses no game files: it checks the PR #195 decision model, the
ARM NZCV/condition-code arithmetic behind A-2's ``ccmn``/``ccmp`` shape, and
the 42/80-byte metadata strides.
"""

import struct
import sys

import crossbuild_sharecode as C

METHOD_STRIDE = 42          # E-0043
TYPEDEF_STRIDE = 80         # E-0086
TYPEDEF_PAIR = 19           # E-0086 header pair for typeDefinitions

A1_PARSE = 0xA93CF68
A2_PARSE = 0x51BB668
A1_ISWS = 0xA8ED5A0
A2_ISWS = 0x51731EC

# PR #195's decoded A-1 model, retained here as the cross-build oracle.
def isws_model(char, category):
    """Return the body's decision given a UTF-16 unit and its category byte."""
    if category < 0xB:                    # cmp w9,#0xb; b.hs / b.lo
        return False
    if 9 <= char <= 13:                   # TAB..CR, independent of category
        return True
    if category < 0xE:                    # Zs / Zl / Zp (11..13)
        return True
    return char in (0x85, 0x205F)         # the two literal exceptions


def nzcv(imm):
    """ARM NZCV bits for a 4-bit condition-flag immediate (N,Z,C,V)."""
    return ((imm >> 3) & 1, (imm >> 2) & 1, (imm >> 1) & 1, imm & 1)


def cmn_flags(w10, imm=6):
    """NZCV's C and Z after ``cmn w10, #imm`` on a 32-bit unsigned word."""
    total = w10 + imm
    return {"C": 1 if total > 0xFFFFFFFF else 0,
            "Z": 1 if (total & 0xFFFFFFFF) == 0 else 0}


def b_ls(flags):
    """``b.ls`` = unsigned lower or same = C == 0 or Z == 1."""
    return flags["C"] == 0 or flags["Z"] == 1


def b_hi(flags):
    """``b.hi`` = unsigned higher = C == 1 and Z == 0 (the inverse of b.ls)."""
    return flags["C"] == 1 and flags["Z"] == 0


def method_identity(b, va):
    """Resolve a method VA to its 42-byte row and 80-byte declaring type."""
    td_off, td_size = b.pairs[TYPEDEF_PAIR]
    assert td_size % TYPEDEF_STRIDE == 0, "unexpected typeDefinitions size"
    for row in range(b.m_size // METHOD_STRIDE):
        o = b.m_off + METHOD_STRIDE * row
        name_idx, method_idx = struct.unpack_from("<Ii", b.meta, o)
        if b.ptrs.get(method_idx, 0) == va:
            declaring = struct.unpack_from("<i", b.meta, o + 20)[0]
            type_name_idx, namespace_idx = struct.unpack_from(
                "<ii", b.meta, td_off + TYPEDEF_STRIDE * declaring)
            name = b.ident(name_idx)
            type_name = b.ident(type_name_idx)
            namespace = b.ident(namespace_idx)
            display = "%s.%s" % (namespace or "", type_name or "")
            return dict(row=row, name=name, declaring=declaring,
                        namespace=namespace, type_name=type_name, display=display)
    raise AssertionError("no method row for VA %#x" % va)


def bl_targets(b, va, name):
    """Raw AArch64 imm26 view: which BLs in `va` reach a method named `name`?"""
    end = b.method_end(va)
    code = b.read(va, min(end - va, 0x8000))
    out = []
    for off in range(0, len(code) - 3, 4):
        w = struct.unpack_from("<I", code, off)[0]
        if (w & 0xFC000000) == 0x94000000:
            imm = w & 0x03FFFFFF
            if imm & 0x02000000:
                imm -= 0x04000000
            target = va + off + (imm << 2)
            if any(name in n for n in b.v2n.get(target, [])):
                out.append(target)
    return out


def instructions(b, va):
    """Capstone view of one method, limited to its own method-end window."""
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    end = b.method_end(va)
    return list(md.disasm(b.read(va, min(end - va, 0x200)), va))


def has(ins, mnemonic, operand):
    return any(i.mnemonic == mnemonic and operand in i.op_str for i in ins)


def check_shape(tag, ins):
    """The decision constants/conditions visible in each build's body."""
    common = [
        ("ldrb", "[x8, x9]"),         # category byte indexed by UTF-16 unit
        ("cmp", "w9, #0xb"),          # category < 11 never whitespace
        ("sub", "w10, w8, #0xe"),     # TAB..CR range via char-14+6
        ("cmp", "w9, #0xe"),          # category >= 14 vs separators
        ("cmp", "w8, #0x85"),         # U+0085 NEL
        ("mov", "w9, #0x205f"),       # U+205F MMSP
        ("ccmp", "w8, w9, #4, ne"),
        ("cset", "w0, eq"),
        ("ret", ""),
    ]
    for mnemonic, operand in common:
        assert has(ins, mnemonic, operand), (tag, mnemonic, operand)
    if tag == "A-1":
        for mnemonic, operand in (("b.hs", ""), ("cmn", "w10, #6"),
                                  ("b.hi", ""), ("b.lo", "")):
            assert has(ins, mnemonic, operand), (tag, mnemonic, operand)
        assert has(ins, "and", "w8, w1, #0xffff")
        assert not has(ins, "ccmn", "")
    else:
        for mnemonic, operand in (("b.lo", ""), ("ccmn", "w10, #6, #2, hs"),
                                  ("b.ls", "")):
            assert has(ins, mnemonic, operand), (tag, mnemonic, operand)
        assert has(ins, "and", "w8, w19, #0xffff")
        assert not has(ins, "b.hi", "")
    return common


def run():
    builds = {}
    for tag in ("A-1", "A-2"):
        builds[tag] = C.Build(tag, *C.extract(tag))
    a, b = builds["A-1"], builds["A-2"]
    parse = {"A-1": A1_PARSE, "A-2": A2_PARSE}
    isws = {"A-1": A1_ISWS, "A-2": A2_ISWS}
    for tag, build in (("A-1", a), ("A-2", b)):
        va = isws[tag]
        targets = bl_targets(build, parse[tag], "IsWhiteSpace")
        assert targets == [va], (tag, "parse BL targets", [hex(x) for x in targets])
        ident = method_identity(build, va)
        assert ident["name"] == "IsWhiteSpace" and ident["display"] == "System.Char", ident
        others = [(method_identity(build, v)["row"],
                   method_identity(build, v)["display"])
                  for v in build.name2va["IsWhiteSpace"]]
        assert others == [(370, "System.Char"), (371, "System.Char"),
                          (13685, "System.HalfString")], (tag, others)
        ins = instructions(build, va)
        check_shape(tag, ins)
        print("%s: %s Number.Parse %#x -> System.Char.IsWhiteSpace %#x (row %d)" % (
            tag, tag, parse[tag], va, ident["row"]))
        print("   other IsWhiteSpace rows: %s" % ", ".join(
            "%d:%s" % (r, d) for r, d in others))
        print("   body: %d instructions; category gate #0xb/#0xe, TAB..CR #6,"
              " exceptions #0x85/#0x205f" % len(ins))
    print("A-1 uses cmn+b.hi/b.lo; A-2 fuses the same decisions into")
    print("ccmn #2,hs + b.ls, with the same ccmp #4,ne/cset eq tail.")
    print("Both bodies implement PR #195's isws_model; category-table bytes stay L2.")
    print("All cross-build IsWhiteSpace checks passed.")


def selftest():
    assert METHOD_STRIDE == 42 and TYPEDEF_STRIDE == 80 and TYPEDEF_PAIR == 19
    # PR #195's 12 decision-model cases.
    cases = [
        (0x30, 8, False), (0x41, 0, False),
        (0x09, 14, True), (0x0D, 14, True),
        (0x08, 14, False), (0x0E, 14, False),
        (0x1234, 11, True), (0x1234, 12, True), (0x1234, 13, True),
        (0x85, 14, True), (0x205F, 14, True),
        (0xFEFF, 15, False), (0x200B, 15, False),
    ]
    for char, category, want in cases:
        assert isws_model(char, category) is want, (char, category, want)
    # A-1's cmn+b.hi and A-2's ccmn+b.ls select exactly TAB..CR.
    for char in range(0, 20):
        w10 = (char - 0xE) & 0xFFFFFFFF
        flags = cmn_flags(w10, 6)
        want = 9 <= char <= 13
        assert b_hi(flags) is want, ("A-1 cmn", char, flags, want)
        assert (not b_ls(flags)) is want, ("A-2 ccmn", char, flags, want)
    # #2 is C=1,Z=0 (so category 11..13 skips A-2's b.ls and returns true);
    # #4 is Z=1 (so char == U+0085 makes A-2's cset eq true).
    assert nzcv(2) == (0, 0, 1, 0)
    assert nzcv(4) == (0, 1, 0, 0)
    assert not b_ls({"C": nzcv(2)[2], "Z": nzcv(2)[1]})
    assert nzcv(4)[1] == 1
    print("selftest passed (no game files read): 13 model cases, 20 range cases, NZCV checks")


def main(argv):
    if "--selftest" in argv:
        return selftest()
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
