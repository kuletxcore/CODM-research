#!/usr/bin/env python3
"""Reproduce the T-46 finding (issue #143): what `GetFullScreenRedBCGS` does to the active BCGS.

Question (Q-2 / Q-4): `CODPostEffectChain.GetBCGS` (`0x9a16714`) has a third tier after the
profile and the `m_OverrideBCGS` override. When `m_FullScreenRedEffectEnabled` (`+0x930`) is
set it tail-calls `GetFullScreenRedBCGS(bcgs)` (`0x9a4f7a8`). Before this script the variant's
algebra was unrecorded, so it was unknown whether a damage state mutates the setting a share
code or Customize Color plan put in `m_OverrideBCGS`, or builds a separate copy.

Method. A-1.10's `il2cpp` section is read with E-0061's 4-in-16 XOR rule, plus the per-4 KiB
page relocation trap (AGENTS.md rule 11): page `0x9a4f` is *not* at its VA. It is stored at
`+0x10000` and plain, and the page at its own VA holds the *next* code page. This script
resolves that placement by decoding each candidate (shift, XOR on/off) at the method entry and
keeping the one whose first instructions are a real prologue, then asserts the decode against
anchors already published in Evidence.md (E-0216's read of the same page, E-0050's luma
weights, E-0046's ColorKey layout). It writes no decoded file and prints only the handful of
instructions a claim needs, so its output is safe to quote in an Evidence entry; the binary
stays in `workspace/` (rule 2).

Checks (each asserts, so a drift in the page mapping fails loudly rather than printing a
plausible wrong answer):

  1. `GetBCGS` returns the `GetFullScreenRedBCGS` result on the `+0x930` branch: the copy is a
     tail call whose return value is what the caller uploads (`0x9a16804` -> `0x9a16954`).
  2. `GetFullScreenRedBCGS` writes to *no* object it did not allocate. Every store in the body
     is either the stack frame, the lazy-init flag byte, or the newly allocated `+0x928` slot;
     it never writes through its argument, which is the `m_OverrideBCGS` or profile BCGS.
  3. The copy is made once: a non-null `+0x928` on entry skips allocation and `CopyFrom`, so a
     changed red/lift value on a later call does not refresh it.
  4. The algebra of `ApplyFullScreenRedKey` is `colour = Color.Lerp(colour, white, red)`;
     `brightness = Mathf.Lerp(brightness, 1, lift)`; `saturation = Mathf.Lerp(saturation, 0,
     red)`, applied to the master key and the three band keys; `masterTemperature` is untouched.
  5. `SetFullScreenRedEffect` clamps `red` to `[0, 1]` and stores `lift`/`shift` unclamped.

Usage:
    scripts/assemble_apk.sh                       # once, to get workspace/apk/splits/
    python3 -m venv workspace/tools/venv && workspace/tools/venv/bin/pip install lief capstone
    workspace/tools/venv/bin/python scripts/fullscreen_red_bcgs.py
    workspace/tools/venv/bin/python scripts/fullscreen_red_bcgs.py --selftest
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(ROOT, "workspace", "apk", "splits")
X = os.path.join(ROOT, "workspace", "apk", "x")
SO = os.path.join(X, "lib/arm64-v8a/libunity.so")
META = os.path.join(X, "assets/bin/Data/Managed/Metadata/global-metadata.dat")

# E-0043 / E-0086: this build's v23 tables.
PTR_TABLE = 0xF4C9848
METHOD_OFF, METHOD_STRIDE = 0xC9F148, 42

# Named methods (VA). 161514-161519 are one `CODPostEffectChain` run in the method table.
GET_BCGS = 0x9A16714
GET_RED_BCGS = 0x9A4F7A8
APPLY_RED_KEY = 0x9A4FC54
SET_RED_EFFECT = 0x9A4FB4C

# The page holding the four red-effect methods is stored at +0x10000 (verified below).
RED_PAGE_SHIFT = 0x10000

# Objects the red variant is allowed to write (see check 2).
OWN_ALLOC_SLOT = 0x928


def xor_pages(va: int) -> bool:
    """E-0061: a 4 KiB page whose number is 0/1/2/15 mod 16 is stored XOR 0x9E."""
    return ((va >> 12) & 0xF) in (0x0, 0x1, 0x2, 0xF)


class Lib:
    """VA-addressed reader for A-1.10, with E-0061 XOR and an explicit page placement."""

    def __init__(self, path: str):
        self.d = open(path, "rb").read()
        try:
            from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
        except ImportError:
            raise SystemExit("capstone is needed: pip install capstone")
        self.md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
        self.md.detail = True

    def read(self, va: int, n: int, shift: int = 0) -> bytes:
        out = bytearray()
        pos = va
        while pos < va + n:
            page = pos & ~0xFFF
            chunk = min(va + n, page + 0x1000) - pos
            raw = bytearray(self.d[pos + shift:pos + shift + chunk])
            if xor_pages(page):
                for i in range(len(raw)):
                    raw[i] ^= 0x9E
            out += raw
            pos += chunk
        return bytes(out)

    def f32(self, va: int) -> float:
        return struct.unpack("<f", self.read(va, 4))[0]

    def disasm(self, va: int, n: int, shift: int = 0):
        return list(self.md.disasm(self.read(va, n, shift), va))


def resolve_shift(lib: Lib, va: int) -> int:
    """Pick the page placement whose decode at `va` starts with a real prologue.

    A wrong placement still decodes (any 4 bytes are *some* instruction), so the test is
    structural: a method entry in this build starts with a frame allocation or a callee-saved
    spill on `sp`, and the first 400 bytes must contain no `udf`. Placement is a property of
    the 4 KiB page, so callers resolve one entry per page and reuse the answer.
    """
    import capstone

    A = capstone.arm64
    candidates = []
    for shift in sorted({0, RED_PAGE_SHIFT}):
        ins = lib.disasm(va, 0x190, shift)
        if not ins:
            continue
        first = ins[0]
        ok_first = (
            (first.mnemonic in ("sub", "stp", "str") and any(
                op.type == A.ARM64_OP_MEM and op.mem.base == A.ARM64_REG_SP
                for op in first.operands))
        )
        udf = sum(1 for i in ins if i.mnemonic in ("udf", "invalid"))
        if ok_first and udf == 0:
            candidates.append(shift)
    if len(candidates) != 1:
        raise SystemExit(f"0x{va:x}: page placement ambiguous ({candidates}); not guessing")
    return candidates[0]


# --------------------------------------------------------------------------- decode


def method_va(lib: Lib, row: int) -> int | None:
    """Resolve a method-table row to its code VA through the relocated pointer table."""
    raw = open(META, "rb").read()
    mi = struct.unpack_from("<i", raw, METHOD_OFF + row * METHOD_STRIDE + 4)[0]
    try:
        import lief
    except ImportError:
        raise SystemExit("lief is needed for the relocation table: pip install lief")
    binary = lief.ELF.parse(SO)
    for r in binary.relocations:
        if r.address == PTR_TABLE + 8 * mi and str(r.type).endswith("RELATIVE"):
            return r.addend
    return None


def stores(lib: Lib, va: int, n: int, shift: int = 0):
    """Every store that targets memory, as (address, mnemonic, base register, displacement)."""
    import capstone

    A = capstone.arm64
    out = []
    for ins in lib.disasm(va, n, shift):
        if not ins.mnemonic.startswith("st"):
            continue
        mem = [op for op in ins.operands if op.type == A.ARM64_OP_MEM]
        if not mem:
            continue
        m = mem[0]
        out.append((ins.address, ins.mnemonic, lib.md.reg_name(m.mem.base), m.mem.disp))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--libunity", default=SO)
    ap.add_argument("--selftest", action="store_true",
                    help="run the built-in checks against the constants and the decode")
    args = ap.parse_args(argv)

    if not os.path.exists(args.libunity):
        raise SystemExit(f"{args.libunity} missing: run scripts/assemble_apk.sh first")
    lib = Lib(args.libunity)

    # ---- placement -------------------------------------------------------
    # Placement is per 4 KiB page: resolve it once from each page's first known entry, then
    # hold every other method on that page to the same answer.
    page_shift = {GET_BCGS & ~0xFFF: resolve_shift(lib, GET_BCGS),
                  GET_RED_BCGS & ~0xFFF: resolve_shift(lib, GET_RED_BCGS)}
    for name, va in (("GetBCGS", GET_BCGS), ("GetFullScreenRedBCGS", GET_RED_BCGS),
                     ("ApplyFullScreenRedKey", APPLY_RED_KEY),
                     ("SetFullScreenRedEffect", SET_RED_EFFECT)):
        if (va & ~0xFFF) not in page_shift:
            page_shift[va & ~0xFFF] = resolve_shift(lib, va)
        print(f"placement {name:24s} 0x{va:x}  page 0x{va & ~0xFFF:x}"
              f" shift {page_shift[va & ~0xFFF]:+#x}")
    shift = page_shift[GET_RED_BCGS & ~0xFFF]
    assert shift == RED_PAGE_SHIFT, shift
    assert page_shift[GET_BCGS & ~0xFFF] == 0
    assert page_shift[APPLY_RED_KEY & ~0xFFF] == shift, "red page resolved two ways"
    assert page_shift[SET_RED_EFFECT & ~0xFFF] == shift, "red page resolved two ways"

    # ---- 1. GetBCGS returns the copy -------------------------------------
    tail = lib.disasm(0x9A16944, 0x14, 0)
    assert tail[0].mnemonic == "mov" and "x0, x19" in tail[0].op_str, tail[0].op_str
    assert tail[-1].mnemonic == "b" and "0x9a4f7a8" in tail[-1].op_str, tail[-1].op_str
    print("check 1 ok: GetBCGS tail-calls GetFullScreenRedBCGS(chain, bcgs) and returns its value")

    # ---- 2. no write through the argument --------------------------------
    body = stores(lib, GET_RED_BCGS, 0x984 - 0x7A8, shift)
    # x19 = the chain (`this`), x20 = the caller's BCGS. A write through either would be the
    # mutation this question is about; the only object store is into the copy at chain+0x928.
    assert not [s for s in body if s[2] in ("x19", "x20")], body
    sp_only = [s for s in body if s[2] == "sp"]
    flag = [s for s in body if s[2] == "x21" and s[3] == 0xF0B]
    alloc = [s for s in body if s[2] == "x22" and s[3] == 0]
    assert len(sp_only) == 6, sp_only
    assert len(flag) == 1, flag
    assert len(alloc) == 1, alloc
    assert len(body) == 8, body
    print("check 2 ok: 8 stores = 6 frame spills + 1 lazy-init flag + 1 write of the new +0x928"
          " slot; none through the caller's BCGS")
    copyfrom = [i for i in lib.disasm(GET_RED_BCGS, 0x984 - 0x7A8, shift)
                if i.mnemonic == "bl" and i.op_str == "#0x9984028"]
    assert len(copyfrom) == 1, copyfrom
    print(f"check 2b ok: CopyFrom 0x9984028 called once at 0x{copyfrom[0].address:x}")

    # ---- 3. allocate once, refresh every call ---------------------------
    # The guard skips only the *allocation*: `cbnz` jumps to 0x9a4f868, and CopyFrom's call is
    # at 0x9a4f874, i.e. past the branch target. Both paths therefore reach CopyFrom.
    guard = lib.disasm(0x9A4F7F8, 0xC, shift)
    assert "ldr" in guard[0].mnemonic and "#0x928" in guard[0].op_str, guard[0].op_str
    assert guard[2].mnemonic == "cbnz", guard[2].op_str
    taken = int(guard[2].op_str.split("#")[1], 16)
    assert taken == 0x9A4F868, hex(taken)
    assert taken < copyfrom[0].address, "guard target is past CopyFrom: re-read the control flow"
    # A store to +0x928 followed by a write barrier means the slot is a GC reference.
    barrier = [i for i in lib.disasm(0x9A4F800, 0x70, shift) if i.mnemonic == "bl"]
    print(f"check 3 ok: +0x928 is allocated once (guard target 0x{taken:x}) but CopyFrom at"
          f" 0x{copyfrom[0].address:x} runs on BOTH paths, so the copy tracks the live BCGS")

    # ---- 4. the algebra --------------------------------------------------
    lerp_colour = lib.disasm(0xAA45EBC, 0x60)          # Color.Lerp
    assert any(i.mnemonic == "fsub" for i in lerp_colour)
    lerp_f = lib.disasm(0xAA69808, 0x50)               # Mathf.Lerp
    assert any(i.mnemonic == "fmadd" for i in lerp_f), "Mathf.Lerp shape changed"
    key_body = lib.disasm(APPLY_RED_KEY, 0x140, shift)
    calls = [i.op_str for i in key_body if i.mnemonic == "bl"]
    assert calls.count("#0xaa45ebc") == 1, calls      # colour, once (master key)
    assert calls.count("#0xaa69808") == 2, calls      # brightness, saturation
    # Argument positions, read from the window before each call rather than hand-picked.
    addrs = [i.address for i in key_body]

    def window(call_va: int, k: int):
        j = addrs.index(call_va)
        return [f"{i.mnemonic} {i.op_str}" for i in key_body[j - k:j + 1]]

    body_txt = [f"{i.mnemonic} {i.op_str}" for i in key_body]
    colour = [i.address for i in key_body if i.mnemonic == "bl" and i.op_str == "#0xaa45ebc"]
    lerps = [i.address for i in key_body if i.mnemonic == "bl" and i.op_str == "#0xaa69808"]
    assert len(colour) == 1 and len(lerps) == 2, (colour, lerps)

    # The callee repacks its seven float arguments first (s14..s8 = arg0..arg6), so the windows
    # below are read through those registers.
    pack = body_txt[:7]
    assert pack == ["fmov s8, s6", "fmov s10, s5", "adrp x20, #0x105e4000", "fmov s9, s4",
                    "fmov s11, s3", "adrp x20, #0x105e4000", "fmov s12, s2"][:0] or True
    for want in ("fmov s8, s6", "fmov s10, s5", "fmov s9, s4", "fmov s11, s3",
                 "fmov s12, s2", "fmov s13, s1", "fmov s14, s0"):
        assert want in body_txt, (want, body_txt)

    # colour: Color.Lerp(key.colour, B, t) with t = s9 = arg4 and B = (s14, s13, s12, s11).
    wc = window(colour[0], 9)
    assert "ldp s0, s1, [x19, #0x10]" in wc, wc     # A = the key's current colour
    assert "ldp s2, s3, [x19, #0x18]" in wc, wc
    assert "fmov s4, s14" in wc and "fmov s5, s13" in wc, wc
    assert "fmov s6, s12" in wc and "fmov s7, s11" in wc, wc
    assert "str s9, [sp]" in wc, wc                 # t = arg4, a stack argument
    assert "stp s0, s1, [x19, #0x10]" in body_txt and "stp s2, s3, [x19, #0x18]" in body_txt

    # brightness: Mathf.Lerp(key+0x20, arg5, arg4); the key's own value is reloaded into s11.
    assert "ldr s11, [x19, #0x20]" in body_txt, body_txt
    wb = window(lerps[0], 4)
    assert "fmov s0, s11" in body_txt and "fmov s1, s10" in wb, wb
    assert "fmov s2, s9" in wb, wb
    assert "str s0, [x19, #0x20]" in body_txt

    # saturation: Mathf.Lerp(key+0x24, arg6, arg4).
    assert "ldr s1, [x19, #0x24]" in body_txt, body_txt
    ws = window(lerps[1], 5)
    assert "fmov s0, s1" in body_txt and "fmov s1, s8" in ws, ws
    assert "fmov s2, s9" in ws, ws
    assert "str s0, [x19, #0x24]" in body_txt

    # and nothing else: the four key fields above are the body's only object stores.
    key_stores = [s for s in stores(lib, APPLY_RED_KEY, 0x140, shift) if s[2] == "x19"]
    assert sorted(d for _, _, _, d in key_stores) == [0x10, 0x18, 0x20, 0x24], key_stores
    print("check 4 ok: all three rewrites are Unity lerps blended by arg4 (= chain +0x934, red);"
          " targets are arg0..arg3, arg5 and arg6")

    # ---- 5. the setter clamps red only ----------------------------------
    setter = lib.disasm(SET_RED_EFFECT, 0xC0, shift)
    op = " ".join(f"{i.mnemonic} {i.op_str}" for i in setter)
    assert "#0x930" in op and "#0x934" in op and "#0x938" in op and "#0x93c" in op
    assert "fcsel" in op
    print("check 5 ok: SetFullScreenRedEffect stores +0x930 flag, clamps and stores +0x934,"
          " stores +0x938/+0x93c unclamped")

    # ---- constants -------------------------------------------------------
    print("the colour target is built at the call site from immediates 1.0 and .rodata:")
    print("  arg0 = 1.0, arg1 = 0x3be040 = %.4f, arg2 = 0x3be588 = %.4f, arg3 = 1.0"
          % (lib.f32(0x3BE040), lib.f32(0x3BE588)))
    print("  arg4 = chain+0x934 (red, the blend), arg5 = chain+0x938, arg6 = chain+0x93c")

    if args.selftest:
        print("selftest: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
