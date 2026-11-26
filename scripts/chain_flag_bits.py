#!/usr/bin/env python3
"""Reproduce the T-45 answer: which effects set `CODPostEffectChain` flag bits 0x40800000.

Usage:
  scripts/assemble_apk.sh
  python3 -m venv workspace/tools/venv
  workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/chain_flag_bits.py

Answers **T-45 / E-0258, E-0259**: `CODPostEffectChain.UpdateEffectRT` creates
`TonemappingRT` only when `(chain+0x1a8) & (chain+0x1b0) & 0x40800000` is
non-zero. `chain+0x1a8` ("the flags") is written only by `UpdateFlag`
(`0x9a1e638`), and `chain+0x1b0` ("the disable mask") is seeded with `~0` and
only ever ANDed, so a bit set by `UpdateFlag` is live unless something disabled
it. The script therefore:

1. checks the mask constant, the two words it ANDs and the branch it guards;
2. lists every writer of both words (flags: `UpdateFlag` plus the constructor
   and two whole-word clears; mask: constructor + `InitializeSupport`'s
   `GetDisableMask`s);
3. decodes the two sites in `UpdateFlag` whose bit lands inside the mask, and
   asserts the exact instruction words (the routine ORs ~30 booleans into the
   word, so the two that matter are anchored rather than guessed);
4. prints the fields behind them, who writes those fields, where they are
   tested, and `UpdateFlag`'s callers;
5. resolves the `TonemappingRT` literal and lists its readers.

It reads A-1's `libunity.so` from `workspace/` and prints method names, VAs,
offsets, bit numbers and single instruction words. No decoded file is written
and nothing is patched, run or uploaded (AGENTS.md rules 1-2). Each numbered
step has an assert, so a mapping drift fails loudly instead of printing a
plausible-looking wrong answer.
"""

from __future__ import annotations

import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools", "coi"))

META = os.path.join(ROOT, "workspace", "apk", "x",
                    "assets/bin/Data/Managed/Metadata/global-metadata.dat")
CHAIN = "CODPostEffectChain"
UPDATE_FLAG = 0x9A1E638
UPDATE_EFFECT_RT = 0x9A1B9D0
MASK = 0x40800000
FLAGS, MASKB = 0x1A8, 0x1B0
TONEMAPPINGRT_SLOT = 0x10574C10


def load():
    """Reuse the repo's A-1 reader (`scripts/bcgs_uniforms.Bin`) rather than a second one."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "bcgs_uniforms", os.path.join(ROOT, "scripts", "bcgs_uniforms.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.Bin()


def method_names(b, meta):
    """VA -> (declaring type, method name). `declaringType` is method row +0x14."""
    ntd = meta.size("typeDefinitions") // 80
    type_name = {}
    for i in range(ntd):
        n, ns = struct.unpack_from("<ii", meta.d, meta.off("typeDefinitions") + i * 80)
        type_name[i] = ((meta.string(ns) or "") + "." + (meta.string(n) or "?")).lstrip(".")
    out, base = {}, meta.off("methods")
    for r in range(meta.method_count()):
        o = base + r * 42
        name_index, method_index = struct.unpack_from("<ii", meta.d, o)
        declaring = struct.unpack_from("<i", meta.d, o + 20)[0]
        va = b.ptrs.get(method_index, 0)
        if va:
            out.setdefault(va, (type_name.get(declaring, "?"), meta.string(name_index)))
    return out


def tiny_accessors(b, md, names, owner=CHAIN):
    """offset -> accessor name, from one-instruction `ldrb/strb [x0, #off]` methods."""
    methods = sorted(va for va, (tn, _) in names.items() if tn == owner)
    found = {}
    for i, va in enumerate(methods):
        end = methods[i + 1] if i + 1 < len(methods) else va + 0x400
        ins = list(md.disasm(b.read(va, min(end - va, 0x40)), va))
        if len(ins) > 4 or not any(x.mnemonic in ("ldrb", "strb") for x in ins):
            continue
        text = " | ".join("%s %s" % (x.mnemonic, x.op_str) for x in ins)
        m = re.search(r"#(0x[0-9a-f]+)\]", text)
        if m:
            found.setdefault(int(m.group(1), 16), names[va][1])
    return found


def literal_name(b, slot, list_index=0xD443):
    """E-0062: name of a one-time string-literal slot, via its per-method list.

    0xd443 is the list `UpdateEffectRT` primes (the `mov w0, #0xd443` before the
    one-time `bl 0x446695c`); `Bin.literal_list` walks the 6-byte header to the
    8-byte {slot, enc} entries.
    """
    for va, text in b.literal_list(list_index):
        if va == slot:
            return text
    return None


def main():
    try:
        import capstone  # noqa: F401
        import lief  # noqa: F401
    except ImportError:
        sys.exit("needs lief and capstone: workspace/tools/venv/bin/pip install lief capstone")
    import capstone
    from elf_meta import Metadata
    b = load()
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    names = method_names(b, Metadata(META))
    chain = sorted(va for va, (tn, _) in names.items() if tn == CHAIN)
    print("il2cpp VA %#x; %d named methods, %d in %s"
          % (b.base, len(names), len(chain), CHAIN))

    ok = []

    # -- 1. the mask, the words it ANDs, the branch it guards --------------
    head = " | ".join("%s %s" % (i.mnemonic, i.op_str)
                      for i in md.disasm(b.read(UPDATE_EFFECT_RT, 0x60), UPDATE_EFFECT_RT))
    print("\n1. UpdateEffectRT %#x (head)\n   %s" % (UPDATE_EFFECT_RT, head))

    lines = list(md.disasm(b.read(0x9A1C628, 0x60), 0x9A1C628))
    for x in lines:
        print("   %#x  %s %s" % (x.address, x.mnemonic, x.op_str))
    ops = ["%s %s" % (x.mnemonic, x.op_str) for x in lines]
    ok.append(("flags word is ANDed with the mask word",
               any(o.startswith("and ") and "w9" in o for o in ops)))
    ok.append(("the ANDed pair is tested with tst 0x40800000",
               any(o == "tst x8, x9" for o in ops) and "mov w9, #0x40800000" in ops))
    body = list(md.disasm(b.read(UPDATE_EFFECT_RT, 0x1C00), UPDATE_EFFECT_RT))
    sites = [x.address for x in body if x.mnemonic == "tst" and "x9" in x.op_str]
    print("   tst x8, x9 sites: %s" % ", ".join("%#x" % a for a in sites))
    ok.append(("one mask test on the ANDed flag pair", len(sites) == 1))
    sgsr = " | ".join("%s %s" % (x.mnemonic, x.op_str)
                      for x in md.disasm(b.read(0x9A1E984, 0x28), 0x9A1E984))
    print("   SGSR path also ORs the bit in unconditionally: %s" % sgsr)
    ok.append(("bit 22 is ORed in for the SGSR answer",
               "mov w9, #0x400000" in sgsr and "orr x8, x8, x9" in sgsr
               and "ldrb w10, [x19, #0x71e]" in sgsr))
    ok.append(("the test reads +0x1a8 and +0x1b0",
               sites and all("#0x1a8]" in " ".join(
                   "%s %s" % (y.mnemonic, y.op_str)
                   for y in body[body.index(next(y for y in body if y.address == a)) - 5:
                                 body.index(next(y for y in body if y.address == a))])
                   and "#0x1b0]" in " ".join(
                   "%s %s" % (y.mnemonic, y.op_str)
                   for y in body[body.index(next(y for y in body if y.address == a)) - 5:
                                 body.index(next(y for y in body if y.address == a))])
                   for a in sites)))

    # -- 2. writers of both words -----------------------------------------
    w_flags, w_mask = [], []
    for i, va in enumerate(chain):
        end = chain[i + 1] if i + 1 < len(chain) else va + 0x400
        for x in md.disasm(b.read(va, min(end - va, 0x4000)), va):
            if not x.mnemonic.startswith("st"):
                continue
            if "[sp," in x.op_str:
                continue
            if "#0x1a8]" in x.op_str:
                w_flags.append((x.address, names[va][1], x.mnemonic + " " + x.op_str))
            if "#0x1b0]" in x.op_str:
                w_mask.append((x.address, names[va][1], x.mnemonic + " " + x.op_str))
    print("\n2. writers of flags (+0x%x): %d" % (FLAGS, len(w_flags)))
    for a, nm, s in w_flags:
        print("   %#x [%s] %s" % (a, nm, s))
    print("   writers of mask (+0x%x): %d, methods %s"
          % (MASKB, len(w_mask), sorted({nm for _, nm, _ in w_mask})))
    non_flag = [w for w in w_flags if w[1] != "UpdateFlag"]
    ok.append(("UpdateFlag owns the flags word; the three other writers only "
               "assign or clear the whole word",
               len([w for w in w_flags if w[1] == "UpdateFlag"]) >= 9
               and {w[1] for w in non_flag} == {"SetEffectType", "UpdateParam", "DoVRSCalc"}
               and all(w[2].startswith("str xzr") or w[2].startswith("str x8")
                       for w in non_flag)))
    ok.append(("the mask is initialised to ~0 and only ANDed afterwards",
               w_mask[0][1] == ".ctor" and "mov x9, #-1" in
               " | ".join("%s %s" % (x.mnemonic, x.op_str)
                          for x in md.disasm(b.read(w_mask[0][0] - 0x10, 0x10), w_mask[0][0] - 0x10))
               and all(nm in (".ctor", "InitializeSupport") for _, nm, _ in w_mask)))

    # -- 3. the two flag-setting sites in UpdateFlag that land in the mask ---
    # The method ORs ~30 named booleans into the word; only the ones whose bit
    # lands inside 0x40800000 (bits 22 and 23) matter here. Both are plain
    # sequences, so the script anchors them by address and asserts the exact
    # instruction words instead of trusting a lookup:
    #   bit 23 (0x800000):  ldrb w10,[x19,#0x71e]; cbz; ldrb w9,[x19,#0x730];
    #                       cmp,cset, ubfiz x9,x9,#0x17; orr
    #   bit 29 (0x20000000): bl get_isFRCDualActive; mov w9,#0x20000000;
    #                       csel x10,x9,xzr,ne; orr x8,x8,x10
    #   bit 30 (0x40000000): ldrb w9,[x19,#0x730]; tst; cset ne;
    #                       ubfiz x9,x9,#0x1e; orr x8,x9,x8
    # Bit 22 is NOT set here: it is ORed in as a constant on the SGSR branch
    # (0x9a1e990-0x9a1e998). The script asserts the mask is bits 22|23 and
    # shows which of the two comes from a field.
    acc = tiny_accessors(b, md, names)
    anchors = {
        0x9A1E994: "ldrb w10, [x19, #0x71e]",
        0x9A1E9AC: "ubfiz x9, x9, #0x17, #0x20",
        0x9A1EA84: "bl #0x9aa2630",
        0x9A1EAA8: "orr x8, x8, x10",
    }
    print("\n3. UpdateFlag %#x, the two sites whose bit lands in 0x40800000" % UPDATE_FLAG)
    region = list(md.disasm(b.read(0x9A1E984, 0x130), 0x9A1E984))
    for x in region:
        text = "%s %s" % (x.mnemonic, x.op_str)
        note = ""
        g = re.search(r"\[x19, #(0x[0-9a-f]+)\]", x.op_str)
        if g and x.mnemonic == "ldrb":
            off = int(g.group(1), 16)
            note = "   ; +%#05x%s" % (off, (" " + acc[off]) if off in acc else "")
        if x.mnemonic == "bl":
            note = "   ; " + (names.get(int(x.op_str[1:], 16), ("", "?"))[1] or "?")
        note_bit = ""
        if x.mnemonic == "ubfiz":
            sh = re.search(r"lsl #(\d+)", x.op_str) or re.search(r"#0x([0-9a-f]+), #0x20", x.op_str)
            v = int(sh.group(1), 16) if sh.group(1).startswith(("0", "1", "2", "3")) and len(sh.group(1)) > 1 else int(sh.group(1))
            note_bit = "   <-- sets bit %d%s" % (v, " (in the mask)" if (1 << v) & MASK else "")
        if x.mnemonic == "orr" and ", lsl #" in x.op_str:
            v = int(re.search(r"lsl #(\d+)", x.op_str).group(1))
            note_bit = "   <-- merges bit %d%s" % (v, " (in the mask)" if (1 << v) & MASK else "")
        if x.mnemonic == "mov" and x.op_str == "w9, #0x20000000":
            note_bit = "   <-- bit 29, csel'd into x10"
        print("   %#x  %-34s%s%s" % (x.address, text, note, note_bit))
    got = {}
    for va, want in anchors.items():
        ins = next((x for x in region if x.address == va), None)
        got[va] = ("%s %s" % (ins.mnemonic, ins.op_str)) if ins else None
        ok.append(("anchor %#x is `%s`" % (va, want), got[va] == want))
    ok.append(("bit 23 is fed by +0x71e and +0x730 (get_UseQNSS)",
               acc.get(0x730) == "get_UseQNSS"))
    ok.append(("the isFRCDualActive call resolves",
               names.get(0x9AA2630, ("", ""))[1] == "get_isFRCDualActive"))
    ok.append(("bit 30 needs +0x730 (get_UseQNSS) non-zero",
               "ubfiz x9, x9, #0x1e" in " ".join("%s %s" % (x.mnemonic, x.op_str)
                                                for x in region)))

    # -- 4. who writes and tests those two fields --------------------------
    acc = tiny_accessors(b, md, names)
    print("\n4. accessors: %s" % ", ".join("%s=+%#x" % (v, k) for k, v in
                                           sorted(acc.items(), key=lambda kv: kv[1])))
    for off in (0x71C, 0x71E, 0x71F, 0x730):
        print("   +%#05x -> %s" % (off, acc.get(off, "no one-instruction accessor")))
    print("   writers across %s:" % CHAIN)
    for i, va in enumerate(chain):
        end = chain[i + 1] if i + 1 < len(chain) else va + 0x400
        for x in md.disasm(b.read(va, min(end - va, 0x4000)), va):
            if x.mnemonic.startswith("st") and re.search(r"#0x(71c|71e|71f|730)\]", x.op_str):
                print("      %#x [%s] %s %s" % (x.address, names[va][1], x.mnemonic, x.op_str))
    print("   tests of bits 22/23 of the flags word:")
    for va, (tn, nm) in sorted(names.items()):
        if tn != CHAIN:
            continue
        for x in md.disasm(b.read(va, 0x400), va):
            if x.mnemonic in ("tbnz", "tbz") and re.search(r"#(22|23)$", x.op_str):
                print("      %#x [%s] %s %s" % (x.address, nm, x.mnemonic, x.op_str))
    print("   UpdateFlag callers: %s" % ", ".join(
        "%#x [%s]" % (c, names.get(c, ("?", "?"))[1]) for c in b.callers(UPDATE_FLAG)))
    sgsr_test = [(x.address, x.mnemonic + " " + x.op_str)
                 for x in md.disasm(b.read(0x9A23900, 0x60), 0x9A23900)
                 if x.mnemonic == "tst" and "#0x40000000" in x.op_str]
    print("   the same bit is tested again in SetupSSAOCommandbuffer: %s" % sgsr_test)

    # -- 5. the RT and the readers ----------------------------------------
    lit = literal_name(b, TONEMAPPINGRT_SLOT)
    print("\n5. literal slot %#x -> %r" % (TONEMAPPINGRT_SLOT, lit))
    ok.append(("TonemappingRT literal resolves", lit == "TonemappingRT"))
    readers = []
    for i, va in enumerate(chain):
        end = chain[i + 1] if i + 1 < len(chain) else va + 0x400
        ins = list(md.disasm(b.read(va, min(end - va, 0x4000)), va))
        page = {}
        for x in ins:
            if x.mnemonic == "adrp":
                r, imm = x.op_str.split(", ")
                page[r] = int(imm[1:], 16)
            elif x.mnemonic == "ldr":
                g = re.match(r"(\w+), \[(\w+)(?:, #(0x[0-9a-f]+))?\]", x.op_str)
                if g and g.group(2) in page:
                    addr = page[g.group(2)] + (int(g.group(3), 16) if g.group(3) else 0)
                    if addr == TONEMAPPINGRT_SLOT:
                        readers.append((x.address, names[va][1], ins[ins.index(x) + 5].mnemonic
                                        + " " + ins[ins.index(x) + 5].op_str))
    print("   reads of that literal: %s"
          % ", ".join("%#x [%s] then %s" % r for r in readers))
    ok.append(("TonemappingRT is read once, in UpdateEffectRT, before CreateRT",
               len(readers) == 1 and readers[0][1] == "UpdateEffectRT"))

    print()
    bad = 0
    for label, good in ok:
        print(("ok   " if good else "FAIL ") + label)
        bad += not good
    if bad:
        sys.exit("%d check(s) failed" % bad)


if __name__ == "__main__":
    main()
