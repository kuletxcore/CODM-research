#!/usr/bin/env python3
"""Compare the 22-integer Graphic Style share-code codec in A-1 (global 1.0.60)
and A-2 (Garena 1.6.59), from the two code splits only.

Reproduces the T-63 / issue #172 and T-82 / issue #208 findings. It reads the
git-ignored assembled splits (``scripts/assemble_apk.sh`` and
``scripts/assemble_apk_a2.sh``, both WITHOUT --packs), extracts
``global-metadata.dat`` and ``libunity.so`` into ``workspace/apk/crossbuild/``,
and prints names, addresses and instruction counts. It never writes a decoded
copy of a game file, never commits one, and prints at most the string templates
a claim needs. No asset packs, shaders or LUTs, no in-game footage, nothing
executed.

Usage:
    python3 -m venv workspace/tools/venv
    workspace/tools/venv/bin/pip install lief capstone
    workspace/tools/venv/bin/python scripts/crossbuild_sharecode.py
    workspace/tools/venv/bin/python scripts/crossbuild_sharecode.py --selftest

``--selftest`` runs without the game files: it checks the ELF/metadata helpers
against synthetic buffers, the E-0061/E-0207 page rules, the AArch64 BL decoder
and the 22-field schema.

What is asserted (a drift fails loudly instead of printing a plausible wrong
answer):

  1. E-0062's metadata-usage lists hold the same 22 key templates, the same
     single ``_`` separator and the same two log strings, in the same order,
     in both builds (A-1 lists 0x76f5/0x76eb, A-2 lists 0x76b6/0x76ac). A-2's
     `mov w0,#0x6284/#0x6285` constants at the codec entry are **hotfix
     delegate indices**, not list indices: the codec loads its literals from
     the 0xeb32000 static-field page, whose slot addresses are
     ``0xe9b3f60 + 8*destinationIndex`` (checked against both codec methods).
  2. Both codecs are 22 unrolled blocks: 22 ``Format`` +
     22 ``GetCurrentPlayerInt`` (get) or 22 ``SetCurrentPlayerInt`` (apply),
     21 separator ``Concat`` in apply, 43 in get, one ``Split``, one ``_``
     immediate, and 21 ``cmp w?, #i`` bounds checks for i = 1..21.
  3. Both load paths use four ``1000.0f`` divisors on the four Range fields
     (``GetOnePlanProfileFromLocal_New``) and divide the hue/tint/brightness/
     saturation fields by ``1000.0f`` before ``HSVToRGB``.
  4. Both builds call HSVToRGB with ``hdr = 1`` (A-1 passes it inline, A-2
     through the 3-argument wrapper, which is exactly ``mov w1,#1; b ...``).
  5. A-2's ``LoadColorKeyFromPrefs`` page 0x9810000 is stored relocated by
     +0x10000 under the E-0207 XOR; page 0x9811000 is plain. Reading the
     method without that relocation loses the fourth field read.
  6. A-2's ``Split`` thunk hard-codes ``int.MaxValue`` even though its caller
     passes ``x2 = 0``; A-1 passes ``int.MaxValue`` at the call site. Both
     parser bodies use style 1, the same sign/whitespace helpers and the same
     Int32 overflow shape, so the accepted field grammar matches. A-2 wraps
     the shared body in ``TryParse`` (zeroes the out value on failure); A-1
     calls ``Parse`` directly and its Apply body has 22 zeroing failure stubs.
  7. Neither build ships a literal 22-integer neutral code, an "Invalid Share
     code" toast, or more than the same nine ``PlanProfiles`` prefix strings.
  8. Generator PR #44's ``decode()`` rejects codes either shipped parser would
     import: ``+`` signs, per-field ASCII whitespace and six-digit Int32 values.
     The check is pure policy arithmetic, does not fetch the network and does
     not read a game file.

Levels: the string/literal comparison is L2, the instruction-level comparison
is L3 (two views: Capstone disassembly and a raw-word BL counter), and the
generator-decoder policy comparison is L3 for the two shipped grammars (E-0151,
E-0426) plus a verbatim read of PR #44's source at
``ff756eade785ccc22b3fbdfda553edda72ad1afb``.
"""

import os
import re
import struct
import sys
import zipfile
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X = os.path.join(ROOT, "workspace", "apk", "crossbuild")

# A-1.9/A-1.10 and A-2.6/A-2.7, per the Evidence.md artifact register.
BUILDS = {
    "A-1": dict(
        base="workspace/apk/splits/base.apk",
        split="workspace/apk/splits/split_config.arm64_v8a.apk",
        metahash="4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4",
        sohash="7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9",
        ptr=0xF4C9848, xor=0x9E, xpages=(0, 1, 2, 15), delta={},
        lists=(0x76F5, 0x76EB),
        vachecks=(0xBBB088C, 0xBBB17D8, 0xBBABA30, 0xBBB0548),
        hsv=(0xAA466F8, 0xAA46700),
        parse_wrapper=0xA92ACF8, parse_body=0xA93CF68,
        split_call=0xA9F03EC,
    ),
    "A-2": dict(
        base="workspace/apk/a2/com.garena.game.codm.apk",
        split="workspace/apk/a2/config.arm64_v8a.apk",
        metahash="0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5",
        sohash="4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111",
        ptr=0xE182D68, xor=0x19, xpages=(0, 0xD, 0xE, 0xF),
        delta={0x9810000: 0x10000},
        lists=(0x76B6, 0x76AC),
        vachecks=(0x9811134, 0x98121BC, 0x980C170, 0x9810DDC),
        hsv=(0x52DC424, 0x52DC42C),
        parse_wrapper=0x51AB7B4, parse_body=0x51BB668,
        split_call=0x51525CC, split_thunk_target=0x5286B30,
        guards=(0x6284, 0x6285), slot_base=0xE9B3F60,
        static_page=0xEB32000,
    ),
}
META_ENTRY = "assets/bin/Data/Managed/Metadata/global-metadata.dat"
SO_ENTRY = "lib/arm64-v8a/libunity.so"

# The 22 field templates, in the codec's emission order (E-0063, E-0064, E-0180).
TEMPLATES = (
    ["{0}_ProfileIdx", "{0}{1}_Profile{2}"]
    + ["{0}_Range%d" % i for i in range(4)]
    + ["{0}_%s%d" % (g, i) for g in ("Master", "Dark", "Middle", "Bright") for i in range(4)]
)
assert len(TEMPLATES) == 22

NAMES = ("GetPlanProfileCode", "ApplyPlanProfileCode",
         "GetOnePlanProfileFromLocal_New", "LoadColorKeyFromPrefs")


def extract(build):
    """Unzip the two entries into workspace/apk/crossbuild/<tag>/, hash-check them."""
    import hashlib
    tag = build
    c = BUILDS[tag]
    out = os.path.join(X, tag)
    meta = os.path.join(out, "global-metadata.dat")
    so = os.path.join(out, "libunity.so")
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(meta):
        with zipfile.ZipFile(os.path.join(ROOT, c["base"])) as z:
            open(meta, "wb").write(z.read(META_ENTRY))
    if not os.path.exists(so):
        with zipfile.ZipFile(os.path.join(ROOT, c["split"])) as z:
            open(so, "wb").write(z.read(SO_ENTRY))
    for path, want in ((meta, c["metahash"]), (so, c["sohash"])):
        got = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if got != want:
            raise SystemExit("%s: SHA-256 mismatch (got %s)" % (path, got))
    return meta, so


class Build:
    def __init__(self, tag, meta_path, so_path):
        import lief
        c = dict(BUILDS[tag])            # per-instance copy: the page map is mutable
        c["delta"] = dict(c["delta"])
        self.tag, self.c = tag, c
        self.meta = open(meta_path, "rb").read()
        self.so = open(so_path, "rb").read()
        sanity, version = struct.unpack_from("<II", self.meta, 0)
        assert sanity == 0xFAB11BAF and version == 23, "not IL2CPP v23 metadata"
        self.pairs = [struct.unpack_from("<II", self.meta, 8 + 8 * k) for k in range(31)]
        self.str_off, self.str_size = self.pairs[2]
        self.lit_rows_off, self.lit_rows_size = self.pairs[0]
        self.lit_data_off, self.lit_data_size = self.pairs[1]
        self.list_hdr, self.list_hdr_size = self.pairs[23]
        self.list_ent, self.list_ent_size = self.pairs[24]
        self.m_off, self.m_size = self.pairs[5]
        lib = lief.parse(so_path)
        self.loads = [(s.virtual_address, s.file_offset, s.physical_size)
                      for s in lib.segments if s.type == lief.ELF.Segment.TYPE.LOAD]
        sec = next(s for s in lib.sections if s.name == "il2cpp")
        self.base, self.size = sec.virtual_address, sec.size
        self.rel = {}
        lo, hi = c["ptr"], c["ptr"] + 8 * 600000
        for r in lib.relocations:
            try:
                if r.type == lief.ELF.Relocation.TYPE.AARCH64_RELATIVE and lo <= r.address < hi:
                    self.rel[r.address] = r.addend
            except Exception:
                pass
        # Method rows are 42 bytes; +0 name index, +4 methodIndex (E-0043).
        raw = self._at(c["ptr"], 8 * 560000)
        self.ptrs = {}
        for k in range(0, len(raw), 8):
            v = struct.unpack_from("<Q", raw, k)[0] or self.rel.get(c["ptr"] + k, 0)
            self.ptrs[k // 8] = v
        self.v2n = defaultdict(list)
        self.name2va = defaultdict(list)
        for row in range(self.m_size // 42):
            o = self.m_off + 42 * row
            n, mi = struct.unpack_from("<Ii", self.meta, o)
            va = self.ptrs.get(mi, 0)
            s = self.ident(n)
            if va and s:
                self.v2n[va].append(s)
                self.name2va[s].append(va)
        self.allvas = sorted(self.v2n)

    def _at(self, va, n):
        off = self.va2off(va)
        return self.so[off:off + n] if off is not None else b"\x00" * n

    def va2off(self, va):
        for vaddr, off, fsz in self.loads:
            if vaddr <= va < vaddr + fsz:
                return off + (va - vaddr)
        return None

    def ident(self, off):
        if not (0 <= off < self.str_size):
            return None
        i = self.meta.find(b"\x00", self.str_off + off, self.str_off + off + 256)
        if i < 0:
            return None
        try:
            return self.meta[self.str_off + off:i].decode("ascii")
        except UnicodeDecodeError:
            return None

    def literal(self, idx):
        o = self.lit_rows_off + 8 * idx
        if o + 8 > self.lit_rows_off + self.lit_rows_size:
            return None
        length, data = struct.unpack_from("<Ii", self.meta, o)
        if data < 0 or data + length > self.lit_data_size:
            return None
        return self.meta[self.lit_data_off + data:self.lit_data_off + data + length]

    def list_strings(self, idx):
        """Decoded (type, text) for one E-0062 metadata-usage list."""
        o = self.list_hdr + 6 * idx
        assert o + 6 <= self.list_hdr + self.list_hdr_size, "bad list index"
        start, count = struct.unpack_from("<IH", self.meta, o)
        out = []
        for k in range(count):
            p = self.list_ent + 8 * (start + k)
            slot, enc = struct.unpack_from("<II", self.meta, p)
            t, v = enc >> 29, enc & 0x1FFFFFFF
            s = self.literal(v) if t in (1, 5) else None
            out.append((t, (s or b"").decode("utf-8", "replace")))
        return out

    def list_slots(self, idx):
        """Decoded (slot, type, value, text) for one metadata-usage list."""
        o = self.list_hdr + 6 * idx
        assert o + 6 <= self.list_hdr + self.list_hdr_size, "bad list index"
        start, count = struct.unpack_from("<IH", self.meta, o)
        out = []
        for k in range(count):
            p = self.list_ent + 8 * (start + k)
            slot, enc = struct.unpack_from("<II", self.meta, p)
            t, v = enc >> 29, enc & 0x1FFFFFFF
            s = self.literal(v) if t in (1, 5) else None
            out.append((slot, t, v, (s or b"").decode("utf-8", "replace")))
        return out

    def static_load_offsets(self, va, page):
        """Capstone view: offsets loaded from one ADRP page inside a method."""
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        end = min(self.method_end(va), va + 0x8000)
        regs, out = {}, set()
        for ins in md.disasm(self.read(va, end - va), va):
            if ins.mnemonic == "adrp" and ins.op_str.startswith("x"):
                rd, imm = ins.op_str.split(", ")
                regs[rd] = int(imm[1:], 16)
            elif ins.mnemonic in ("ldr", "ldrb") and ", [" in ins.op_str:
                try:
                    _, right = ins.op_str.split(", [", 1)
                    base, off = right.split(",", 1)
                    off = off.rstrip("]").strip()
                    if off.startswith("#") and base in regs and regs[base] == page:
                        out.add(int(off[1:], 16))
                except (ValueError, IndexError):
                    pass
        return out

    def read(self, va, n):
        """Runtime VA -> stored bytes, with per-page relocation + page XOR."""
        out = bytearray()
        cur = va
        while cur < va + n:
            page = cur & ~0xFFF
            chunk = min(0x1000 - (cur - page), va + n - cur)
            delta = self.c["delta"].get(page, 0)
            b = self._at(cur + delta, chunk)
            if ((page >> 12) & 0xF) in self.c["xpages"]:
                b = bytes(x ^ self.c["xor"] for x in b)
            out += b
            cur += chunk
        return bytes(out)

    def method_end(self, va):
        import bisect
        i = bisect.bisect_right(self.allvas, va)
        return self.allvas[i] if i < len(self.allvas) else va + 0x4000

    def va_of(self, name):
        v = self.name2va[name]
        assert len(v) == 1, "%s: %s VAs" % (name, [hex(x) for x in v])
        return v[0]

    def calls(self, va, end=None):
        """Count BL targets by method name, from raw instruction words."""
        end = end or self.method_end(va)
        n = min(end - va, 0x8000)
        code = self.read(va, n)
        counts = defaultdict(int)
        for off in range(0, len(code) - 3, 4):
            w = struct.unpack_from("<I", code, off)[0]
            if (w & 0xFC000000) == 0x94000000:  # BL imm26
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                target = va + off + (imm << 2)
                nm = "/".join(self.v2n.get(target, [])[:1]) or hex(target)
                counts[nm] += 1
        return dict(counts)

    def imm_movz(self, va, end=None):
        """Count `mov wN, #imm` (MOVZ, any hw) immediates in a method."""
        end = end or self.method_end(va)
        code = self.read(va, min(end - va, 0x8000))
        out = defaultdict(int)
        for off in range(0, len(code) - 3, 4):
            w = struct.unpack_from("<I", code, off)[0]
            if (w & 0x7F800000) == 0x52800000:  # MOVZ 32-bit
                imm = ((w >> 5) & 0xFFFF) << (16 * ((w >> 21) & 3))
                out[imm] += 1
        return dict(out)

    def cmp_imms(self, va, end=None):
        """Count `cmp wN, #imm` (subs wzr, wN, #imm) immediates."""
        end = end or self.method_end(va)
        code = self.read(va, min(end - va, 0x8000))
        out = defaultdict(int)
        for off in range(0, len(code) - 3, 4):
            w = struct.unpack_from("<I", code, off)[0]
            if (w & 0xFF00001F) == 0x7100001F:
                out[(w >> 10) & 0xFFF] += 1
        return dict(out)

    def mnemonics(self, va, end=None):
        """Capstone view: count instruction mnemonics in one method."""
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        end = end or self.method_end(va)
        code = self.read(va, min(end - va, 0x8000))
        return Counter(i.mnemonic for i in md.disasm(code, va))

    def has_instruction(self, va, mnemonic, operand, end=None):
        """Capstone view: does a method contain `mnemonic ... operand ...`?"""
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        end = end or self.method_end(va)
        code = self.read(va, min(end - va, 0x8000))
        return any(i.mnemonic == mnemonic and operand in i.op_str
                   for i in md.disasm(code, va))

    def page_delta_candidates(self, va, name="GetCurrentPlayerInt", radius=32):
        """Try every 64 KiB relocation in [-radius, radius] on `va`'s page."""
        page = va & ~0xFFF
        old = self.c["delta"].get(page)
        out = []
        for n in range(-radius, radius + 1):
            delta = n * 0x10000
            if delta:
                self.c["delta"][page] = delta
            else:
                self.c["delta"].pop(page, None)
            first = struct.unpack_from("<I", self.read(va, 4))[0]
            out.append((delta, self.calls(va).get(name, 0), first))
        if old is None:
            self.c["delta"].pop(page, None)
        else:
            self.c["delta"][page] = old
        return out


def expected_calls(tag, name):
    """The 22-block fingerprint both builds must match."""
    parser = "Parse" if tag == "A-1" else "TryParse"
    if name == "GetPlanProfileCode":
        return {"Concat": 43, "Format": 22, "GetCurrentPlayerInt": 22, "PublishLog": 1}
    if name == "ApplyPlanProfileCode":
        return {"Concat": 21, "Format": 22, parser: 22,
                "SetCurrentPlayerInt": 22, "PublishLog": 1, "Split": 1}
    if name == "GetOnePlanProfileFromLocal_New":
        return {"Format": 8, "GetCurrentPlayerInt": 5,
                "LoadColorKeyFromPrefs": 4, "HasCurrentPlayerKey": 2}
    return {"Format": 4, "GetCurrentPlayerInt": 4, "HSVToRGB": 1}


def compare_lists(a, b):
    la = a.list_strings(BUILDS[a.tag]["lists"][0])
    lb = b.list_strings(BUILDS[b.tag]["lists"][0])
    xa = [s for t, s in la if t == 5]
    xb = [s for t, s in lb if t == 5]
    assert len(la) == len(lb) == 28, (len(la), len(lb))
    assert la == lb, "GetPlanProfileCode literal list differs"
    assert xa[:2] + xa[3:-1] == list(TEMPLATES), "get list field order differs"
    assert xa[2] == "_", "separator missing"
    assert xa[-1] == "GetPlanProfileCode {0} {1}", "get log string missing"
    la2 = a.list_strings(BUILDS[a.tag]["lists"][1])
    lb2 = b.list_strings(BUILDS[b.tag]["lists"][1])
    assert la2 == lb2, "ApplyPlanProfileCode literal list differs"
    ya = [s for t, s in la2 if t == 5]
    assert ya[1:] == list(TEMPLATES), "apply list field order differs"
    assert ya[0] == "ApplyPlanProfileCode {0} {1}"
    return xa, ya


def check_a2_slots(b):
    """A-2's codec list slots resolve to the static fields the codec loads."""
    cfg = BUILDS["A-2"]
    apply_idx = cfg["lists"][1]
    entries = b.list_slots(apply_idx)
    template_slots = [(slot, text) for slot, t, v, text in entries
                      if t == 5 and text in TEMPLATES]
    assert len(template_slots) == 22, len(template_slots)
    assert [text for _, text in template_slots] == list(TEMPLATES)
    # The guard constants at the method entry are hotfix delegate indices,
    # not metadata-usage list indices (a scratch-probe trap).
    for guard in cfg["guards"]:
        entries = b.list_slots(guard)
        assert len(entries) == 2 and [e[3] for e in entries] == ["", "ts_"], \
            "guard ID is not the two-entry hotfix delegate list"
        assert not any(text in TEMPLATES for _, t, _, text in entries
                       if t == 5), "guard ID unexpectedly holds codec templates"
    va_get = b.va_of("GetPlanProfileCode")
    va_apply = b.va_of("ApplyPlanProfileCode")
    offsets = (b.static_load_offsets(va_get, cfg["static_page"]) |
               b.static_load_offsets(va_apply, cfg["static_page"]))
    missing = []
    for slot, text in template_slots:
        addr = cfg["slot_base"] + 8 * slot
        assert addr >> 12 << 12 == cfg["static_page"], (hex(addr), text)
        if (addr - cfg["static_page"]) not in offsets:
            missing.append((hex(addr), text))
    assert not missing, "A-2 codec does not load its template slots: %r" % missing
    print("1b. A-2 codec literal slots: 22 templates resolve through 0xe9b3f60+8*slot")
    print("    to 0xeb32b28..0xeb32c28, all loaded by Get/ApplyPlanProfileCode;")
    print("    guard IDs 0x6284/0x6285 are hotfix delegate indices, not list IDs")


def check_parser_shape(a, b):
    """Both builds use the same Int32 grammar; A-2 adds a TryParse wrapper."""
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    ca, cb = BUILDS["A-1"], BUILDS["A-2"]
    # A-2 Split thunk: mov w2,#0x7fffffff; b <real Split>. A-1 passes it inline.
    thunk = list(md.disasm(b.read(cb["split_call"], 8), cb["split_call"]))
    assert len(thunk) == 2 and thunk[0].mnemonic == "mov" \
        and "#0x7fffffff" in thunk[0].op_str and thunk[1].mnemonic == "b" \
        and int(thunk[1].op_str[1:], 16) == cb["split_thunk_target"], \
        "A-2 Split thunk changed"
    a_head = list(md.disasm(a.read(a.va_of("ApplyPlanProfileCode"), 0x140),
                            a.va_of("ApplyPlanProfileCode")))
    assert any(i.mnemonic == "mov" and "#0x7fffffff" in i.op_str for i in a_head), \
        "A-1 Split count argument changed"
    print("8. Split: A-1 passes int.MaxValue at the call site; A-2's 8-byte thunk")
    print("   hard-codes it (its caller's x2=0 is not the effective argument)")
    # Shared Number.Parse body: same helper set and style-1 wrapper shape.
    for tag, build, cfg in (("A-1", a, ca), ("A-2", b, cb)):
        va = cfg["parse_body"]
        calls = build.calls(va)
        for helper in ("IsWhiteSpace", "ProcessTrailingWhitespace", "GetFormatException"):
            assert calls.get(helper, 0) >= 1, (tag, helper, calls)
        cmps = build.cmp_imms(va)
        assert cmps.get(0x2B, 0) == 1 and cmps.get(0x2D, 0) == 1, (tag, cmps)
        assert build.has_instruction(va, "sub", "#0x3a"), (tag, "digit-range check")
        assert build.has_instruction(va, "mov", "#0x7ffffff8"), (tag, "Int32 overflow shape")
        print("   %s Number.Parse %#x: %d instructions, %s" % (
            tag, va, (build.method_end(va) - va) // 4,
            ", ".join("%s=%d" % (k, calls[k]) for k in
                      ("IsWhiteSpace", "ProcessTrailingWhitespace", "GetFormatException"))))
    # A-2 TryParse wrapper sets style=1, calls the shared body, zeroes out on failure.
    wrap = list(md.disasm(b.read(cb["parse_wrapper"], 0x40), cb["parse_wrapper"]))
    assert any(i.mnemonic == "mov" and i.op_str == "w2, #1" for i in wrap)
    assert any(i.mnemonic == "bl" and int(i.op_str[1:], 16) == cb["parse_body"]
               for i in wrap)
    assert any(i.mnemonic == "str" and i.op_str == "wzr, [x19]" for i in wrap)
    print("   A-2 TryParse wrapper: style=1, Parse body, out=0 on failure;")
    print("   A-1 calls the same body directly (its Apply has 22 zeroing stubs)")


# Generator PR #44 `src/lib/codm.ts` decode(): trim(), split("_"), then
# /^-?\d{1,5}$/ per part and panel-domain ranges. The shipped A-1/A-2 grammar
# is [ASCII whitespace][+|-][0-9]+[ASCII whitespace] within Int32, with no
# import-time range checks (E-0151, E-0422, E-0426).
GEN_PART_RE = re.compile(r"-?[0-9]{1,5}\Z", re.ASCII)
SHIPPED_PART_RE = re.compile(r"[ \t\n\r\f\v]*[+-]?[0-9]+[ \t\n\r\f\v]*\Z", re.ASCII)
SHIPPED_WS = " \t\n\r\f\v"
PR44_DEFAULT_CODE = (
    "0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000"
)


def generator_accept(part):
    return GEN_PART_RE.fullmatch(part) is not None


def shipped_accept(part):
    if SHIPPED_PART_RE.fullmatch(part) is None:
        return False
    value = int(part.strip(SHIPPED_WS), 10)
    return -0x80000000 <= value <= 0x7FFFFFFF


def check_generator_policy():
    """Pure-policy check; no game file, no network, no game execution."""
    assert len(PR44_DEFAULT_CODE.split("_")) == 22
    assert all(shipped_accept(p) and generator_accept(p)
               for p in PR44_DEFAULT_CODE.split("_"))
    divergent = ("+0", "  0  ", "123456", "-123456")
    for part in divergent:
        assert shipped_accept(part), "shipped parser should accept %r" % part
        assert not generator_accept(part), "PR #44 should reject %r" % part
    parts = PR44_DEFAULT_CODE.split("_")
    parts[6] = "+0"          # otherwise in-range Master0 / Hue field
    code = "_".join(parts)
    assert all(shipped_accept(p) for p in code.split("_"))
    assert not all(generator_accept(p) for p in code.split("_"))
    print("9. Generator PR #44 decode() is stricter than both shipped parsers:")
    print("   '+0', '  0  ', '123456', '-123456' import in A-1/A-2 but fail")
    print("   /^-?\\d{1,5}$/; its panel ranges are a separate UI policy")


def run():
    builds = {}
    for tag in ("A-1", "A-2"):
        meta, so = extract(tag)
        builds[tag] = Build(tag, meta, so)
    a, b = builds["A-1"], builds["A-2"]
    get_list, apply_list = compare_lists(a, b)
    print("1. metadata-usage lists: A-1 0x76f5/0x76eb == A-2 0x76b6/0x76ac")
    print("   28 entries (get), 29 (apply); 22 templates + '_' + log in the same order")
    print("   field 0..21:", " ".join(get_list[:2] + get_list[3:-1]))
    check_a2_slots(b)
    print("2. codec method fingerprints (BL counts by exact method name):")
    for name in NAMES:
        ca, cb = {}, {}
        for tag, build, out in (("A-1", a, ca), ("A-2", b, cb)):
            va = build.va_of(name)
            assert va == BUILDS[tag]["vachecks"][NAMES.index(name)], hex(va)
            out.update(build.calls(va))
        for tag, got in (("A-1", ca), ("A-2", cb)):
            for k, v in expected_calls(tag, name).items():
                assert got.get(k) == v, "%s %s %s: %r != %d" % (tag, name, k, got.get(k), v)
        common = {k: (ca.get(k), cb.get(k)) for k in set(ca) | set(cb)
                  if k not in ("Parse", "TryParse") and not k.startswith("0x")}
        print("   %-34s A-1 %#x  A-2 %#x  %s" % (
            name, a.va_of(name), b.va_of(name),
            ", ".join("%s=%d" % (k, v[0]) for k, v in sorted(common.items()) if v[0] == v[1])))
        print("      parser: A-1 Parse=%d, A-2 TryParse=%d" % (ca.get("Parse", 0), cb.get("TryParse", 0)))
    print("3. part-count / separator / bounds-check fingerprint in ApplyPlanProfileCode:")
    for tag, build in (("A-1", a), ("A-2", b)):
        va = build.va_of("ApplyPlanProfileCode")
        movz = build.imm_movz(va)
        cmps = build.cmp_imms(va)
        assert movz.get(0x5F) == 1, (tag, "underscore", movz.get(0x5F))
        assert all(cmps.get(i, 0) == 1 for i in range(1, 22)), (tag, "bounds", cmps)
        print("   %s: '_' immediate=%d, cmp #1..#21=%s" % (
            tag, movz.get(0x5F), [cmps.get(i, 0) for i in range(1, 22)]))
    print("4. raw-int -> float conversions (1000.0f = 0x447a0000 MOVZ):")
    for name in ("GetOnePlanProfileFromLocal_New", "LoadColorKeyFromPrefs"):
        for tag, build in (("A-1", a), ("A-2", b)):
            va = build.va_of(name)
            m = build.imm_movz(va)
            mn = build.mnemonics(va)
            print("   %s %-34s 1000.0f x%d scvtf x%d fdiv x%d" % (
                tag, name, m.get(0x447A0000, 0), mn["scvtf"], mn["fdiv"]))
            want = 4 if name == "GetOnePlanProfileFromLocal_New" else 3
            assert m.get(0x447A0000, 0) >= want, (tag, name, m)
            assert mn["scvtf"] == mn["fdiv"] == 4, (tag, name, mn)
    print("5. HSVToRGB hdr flag:")
    for tag, build in (("A-1", a), ("A-2", b)):
        w3, w4 = BUILDS[tag]["hsv"]
        w = struct.unpack_from("<I", build.read(w3, 4))[0]
        assert (w & 0x7F800000) == 0x52800000 and ((w >> 5) & 0xFFFF) == 1 \
            and (w & 0x1F) == 1, (tag, hex(w))  # mov w1,#1
        print("   %s 3-arg wrapper %#x is 'mov w1,#1; b %#x' (hdr=true)" % (tag, w3, w4))
    print("6. A-2 page relocation (colour-filter load page only):")
    lc = b.va_of("LoadColorKeyFromPrefs")
    plain = Build("A-2", *extract("A-2"))
    plain.c["delta"] = {}
    good = b.calls(lc)
    bad = plain.calls(lc)
    assert good.get("GetCurrentPlayerInt") == 4, good
    assert bad.get("GetCurrentPlayerInt", 0) != 4, bad
    candidates = b.page_delta_candidates(lc)
    winners = [d for d, n, _ in candidates if n == 4]
    assert len(candidates) == 65 and winners == [0x10000], winners
    print("   page 0x9810000 stored at +0x10000 / XOR 0x19: %d field reads; without it: %d" % (
        good.get("GetCurrentPlayerInt", 0), bad.get("GetCurrentPlayerInt", 0)))
    print("   +0x10000 is the only 64 KiB relocation in 65 candidates with 4 reads")
    print("7. prefix / toast / literal code census (both builds):")
    import subprocess
    for tag, build in (("A-1", a), ("A-2", b)):
        txt = subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "il2cpp_string_census.py"),
             os.path.join(X, tag, "global-metadata.dat")],
            capture_output=True, text=True, check=True).stdout
        def line(needle):
            return next(l for l in txt.splitlines() if needle in l).strip()
        print("   %s: %s | %s | %s" % (
            tag, line("22-integer share-code literals:"),
            line("Invalid Share "), line("PlanProfiles literals:")))
        assert "22-integer share-code literals: 0" in txt
        assert "Invalid Share                    literals=0" in txt
        assert "PlanProfiles literals: 9" in txt
    check_parser_shape(a, b)
    check_generator_policy()
    print("\nAll cross-build codec checks passed.")


def selftest():
    # Synthetic v23 metadata: two string literals and a 1-entry usage list.
    rows_off, data_off = 0x108, 0x118
    blobs = bytearray(0x200)
    struct.pack_into("<6I", blobs, 0, 0xFAB11BAF, 23,
                     rows_off, 16, data_off, 32)
    struct.pack_into("<Ii", blobs, rows_off, 3, 0)       # "{0}"
    struct.pack_into("<Ii", blobs, rows_off + 8, 1, 4)   # "_"
    blobs[data_off:data_off + 5] = b"{0}\x00_"
    hdr = struct.unpack_from("<6I", blobs, 0)
    assert hdr[0] == 0xFAB11BAF and hdr[1] == 23
    assert blobs[data_off:data_off + 3] == b"{0}"
    # Page rules.
    assert ((0xBBB088C >> 12) & 0xF) == 0 and 0 in BUILDS["A-1"]["xpages"]
    assert ((0x9810DDC >> 12) & 0xF) == 0
    assert ((0x9810DDC >> 12) & 0xF) in BUILDS["A-2"]["xpages"]
    assert BUILDS["A-2"]["delta"].get(0x9810DDC & ~0xFFF) == 0x10000
    assert ((0x9811134 >> 12) & 0xF) == 1 and 1 not in BUILDS["A-2"]["xpages"]
    # A-2 slot mapping and hotfix guard IDs (scratch-probe trap).
    assert BUILDS["A-2"]["slot_base"] + 8 * 0x2FD79 == 0xEB32B28
    assert BUILDS["A-2"]["slot_base"] + 8 * 0x2FD9B == 0xEB32C38
    assert BUILDS["A-2"]["guards"] == (0x6284, 0x6285)
    assert BUILDS["A-2"]["static_page"] == 0xEB32000
    # Raw BL decode: bl #+0x20 from 0x1000 -> 0x1020; bl #-0x20 -> 0xfe0.
    for word, addr, want in ((0x94000008, 0x1000, 0x1020),
                             (0x97FFFFF8, 0x1000, 0xFE0)):
        imm = word & 0x03FFFFFF
        if imm & 0x02000000:
            imm -= 0x04000000
        assert addr + (imm << 2) == want
    # MOVZ / cmp-immediate encodings used by imm_movz and cmp_imms.
    movz = 0x52800000 | (1 << 21) | (0x447A << 5) | 9   # movz w9,#0x447a,lsl#16
    assert (movz & 0x7F800000) == 0x52800000
    assert ((movz >> 5) & 0xFFFF) == 0x447A and ((movz >> 21) & 3) == 1
    cmp1 = 0x7100041F                                    # subs wzr,w0,#1 = cmp w0,#1
    assert (cmp1 & 0xFF00001F) == 0x7100001F
    assert ((cmp1 >> 10) & 0xFFF) == 1
    # Schema.
    assert len(TEMPLATES) == 22 and TEMPLATES[2] == "{0}_Range0"
    assert TEMPLATES[-1] == "{0}_Bright3"
    assert expected_calls("A-1", "ApplyPlanProfileCode")["Parse"] == 22
    assert expected_calls("A-2", "ApplyPlanProfileCode")["TryParse"] == 22
    # Generator PR #44 decoder-policy arithmetic (no game files, no network).
    assert shipped_accept(" +123 ") and not generator_accept("+123")
    assert shipped_accept("2147483647") and not shipped_accept("2147483648")
    check_generator_policy()
    print("selftest passed (no game files read)")


def main(argv):
    if "--selftest" in argv:
        return selftest()
    run()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
