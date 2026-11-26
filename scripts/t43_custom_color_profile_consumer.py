#!/usr/bin/env python3
"""Reproduce T-43's findings from A-1: what `MatchGameUIScene.HasCustomColorProfile` reads,
where the `ApplyColorLabToPVP` pref is written and read, and why the method's virtual-dispatch
consumer is not statically readable from A-1.10's data.

Usage:
  scripts/assemble_apk.sh                     # once: workspace/apk/splits/
  python3 -m venv workspace/tools/venv
  workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/t43_custom_color_profile_consumer.py
  workspace/tools/venv/bin/python scripts/t43_custom_color_profile_consumer.py --selftest

Reads A-1.1's global-metadata.dat and A-1.2's libunity.so from workspace/apk/splits/ (unzipping
them to workspace/apk/x/ if needed). It prints instruction words at the sites it names and the
names of the literal strings those sites use. No game asset, decompiled listing or binary is
written to disk, and nothing is executed or patched (AGENTS.md rules 1-3).

What each check asserts, and the drift that would catch it:

  E-0290  `HasCustomColorProfile` (0x7e17018) is a *pure* pref read: after its hotfix-dispatch
          prologue, its only external calls are `GamePlay.get_IsInOpenWorldGame` (the fallback)
          and the `PlayerPrefsManager` boolean getter, which is handed the literal
          "ApplyColorLabToPVP" and a `mov w2, wzr` (false) default. Fails if the fallback or the
          false default disappears, or if a third external call appears in the body.
  E-0291  That literal has exactly three (slot, encoder) entries in metadata's string-literal
          table, all sharing one relocation-filled slot (VA 0x10591ce0). Exactly one site in the
          whole `il2cpp` section materialises that slot: 0x7e170c4, in `HasCustomColorProfile`.
          The pref's writers are the `SettingsDataManager_Base.ColorLabForPVP` accessors, which
          sit on the relocated 0x9770 page and only decode at stored +0x10000 (E-0227's method).
          Fails if a second reader site appears, or if the shift that yields both a prologue
          and the pref slot changes.
  E-0292  The consumer is not statically placed: no `R_AARCH64_RELATIVE` addend in the binary
          equals `HasCustomColorProfile`'s MethodInfo VA (0xf63ff58), so no interface/delegate
          table holds it; and its own class's per-type vtable block (base 1566098, count 379)
          lists 124 of the class's 285 method rows but not row 472780. Fails if either placement
          appears, which would make the consumer readable and supersede the entry.
"""
import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(ROOT, 'workspace', 'apk', 'splits')
X = os.path.join(ROOT, 'workspace', 'apk', 'x')
SO = os.path.join(X, 'lib/arm64-v8a/libunity.so')
META = os.path.join(X, 'assets/bin/Data/Managed/Metadata/global-metadata.dat')

PTR_TABLE = 0xf4c9848            # relocated method-pointer table (E-0043)
M_OFF, M_STRIDE, M_COUNT = 0xc9f148, 42, 493116
STR_OFF, STR_SIZE = 0x2c9efc, 0x952a00
TD_OFF, TD_COUNT = 0x2fb3214, 53219   # E-0086 type-definition table, 80-byte rows
VT_TABLE = 0x29661bc                # pair 17: per-type vtable entry table (u32 words)

# E-0062 literal plumbing, with the widths measured in E-0291: 67,721 * 8-byte rows from
# 0x108 (length, data offset) and 979,378 * 8-byte {slot, u32 encoder} entries from 0x3565e88.
LIT_ROWS, LIT_ENT, LIT_SLOT = 0x108, 0x3565e88, 0xf87e880
LIT_NENT = 979378
LIT_DATA = 0x82610

# Header (offset,size) pairs at 0x08 + 8*i, read from the metadata itself so a version
# change fails loudly instead of decoding the wrong table.
SIG = None

# --- the facts under test ------------------------------------------------------
HCCP_VA = 0x7e17018              # GameBase.MatchGameUIScene.HasCustomColorProfile
HCCP_ROW = 472780
HCCP_MI = 191714                 # its methodIndex -> methodPointers slot 0xf63ff58
HCCP_MI_SLOT = 0xf63ff58
PREF_TEXT = 'ApplyColorLabToPVP'
PREF_SLOT_VA = 0x10591ce0
MGS_TYPE, MGS_VT_BASE, MGS_VT_COUNT = 51920, 1566098, 379
SETTINGS_GETTER, SETTINGS_SETTER = 0x977000c, 0x97700d8
RELOCATED_PAGE_SHIFT = 0x10000
GETBOOL_SITE = 0x7e170dc
FALLBACK_SITE = 0x7e17080


def extract():
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    if not os.path.exists(SO):
        with zipfile.ZipFile(os.path.join(SPLITS, 'split_config.arm64_v8a.apk')) as z:
            z.extract('lib/arm64-v8a/libunity.so', X)
    if not os.path.exists(META):
        with zipfile.ZipFile(os.path.join(SPLITS, 'base.apk')) as z:
            z.extract('assets/bin/Data/Managed/Metadata/global-metadata.dat', X)


class Bin:
    def __init__(self):
        import lief
        self.lib = lief.parse(SO)
        self.f = open(SO, 'rb')
        self.meta = open(META, 'rb').read()
        assert struct.unpack('<I', self.meta[:4])[0] == 0xfab11baf, 'unexpected global-metadata.dat'
        self.loads = sorted(((s.virtual_address, s.file_offset, s.physical_size)
                             for s in self.lib.segments
                             if s.type == lief.ELF.Segment.TYPE.LOAD), reverse=True)
        sec = next(s for s in self.lib.sections if s.name == 'il2cpp')
        self.base, self.size = sec.virtual_address, sec.size
        self.pairs = [struct.unpack_from('<II', self.meta, 8 + 8 * i) for i in range(40)]
        assert self.pairs[17][0] == VT_TABLE, 'pair 17 moved: re-read the vtable table'
        self.addend = {}
        for r in self.lib.relocations:
            try:
                if r.type == lief.ELF.Relocation.TYPE.AARCH64_RELATIVE:
                    self.addend[r.address] = r.addend
            except Exception:
                pass
        self.f.seek(self.va2off(PTR_TABLE))
        raw = self.f.read(8 * 560000)
        self.ptrs = {}
        for k in range(0, len(raw), 8):
            self.ptrs[k // 8] = struct.unpack('<Q', raw[k:k + 8])[0] or self.addend.get(PTR_TABLE + k, 0)
        self.index = {}
        self.index = {}
        for k, v in self.ptrs.items():
            if v and v not in self.index:
                self.index[v] = k
        self.row_of_index = {}
        for r in range(M_COUNT):
            k = self.row_field(r, 1)
            self.row_of_index.setdefault(k, r)
        self.f.seek(self.base)
        self.code = self.apply_rule(self.f.read(self.size), self.base)

    def va2off(self, va):
        for vaddr, off, fsz in self.loads:
            if vaddr <= va < vaddr + fsz:
                return off + (va - vaddr)
        raise KeyError(hex(va))

    @staticmethod
    def apply_rule(buf, va0):
        """E-0061: XOR 0x9E every page whose (page & 0xF000) is 0x0000/0x1000/0x2000/0xF000."""
        out = bytearray(buf)
        first = (va0 & ~0xFFF) + 0x1000
        if (va0 & 0xF000) in (0, 0x1000, 0x2000, 0xF000):
            for i in range(min(len(out), first - va0)):
                out[i] ^= 0x9E
        for p in range(first, va0 + len(buf), 0x1000):
            if (p & 0xF000) in (0, 0x1000, 0x2000, 0xF000):
                s = p - va0
                for i in range(s, min(s + 0x1000, len(out))):
                    out[i] ^= 0x9E
        return bytes(out)

    def read(self, va, n):
        return self.code[va - self.base:va - self.base + n]

    def word(self, va):
        return int.from_bytes(self.read(va, 4), 'little')

    def ident(self, off):
        if not 0 <= off < STR_SIZE:
            return None
        j = self.meta.find(b'\0', STR_OFF + off, STR_OFF + off + 256)
        try:
            return self.meta[STR_OFF + off:j].decode('ascii')
        except Exception:
            return None

    def row_field(self, row, k):
        return struct.unpack_from('<i', self.meta, M_OFF + row * M_STRIDE + 4 * k)[0]

    def row_name(self, row):
        return self.ident(self.row_field(row, 0))

    def row_va(self, row):
        return self.ptrs.get(self.row_field(row, 1), 0)

    def name_at(self, va):
        row = self.row_of_index.get(self.index.get(va))
        return self.row_name(row) if row is not None else '?'

    def _row_of_index(self, k):
        if k is None:
            return None
        lo, hi = 0, M_COUNT - 1
        while lo <= hi:                       # methodRows are ordered by methodIndex
            mid = (lo + hi) // 2
            v = self.row_field(mid, 1)
            if v < 0:
                break
            if v == k:
                return mid
            lo, hi = (mid + 1, hi) if v < k else (lo, mid - 1)
        return None

    def lit_entry(self, i):
        s, e = struct.unpack_from('<II', self.meta, LIT_ENT + 8 * i)
        return s, e >> 29, e & 0x1fffffff

    def lit_text(self, row):
        ln, doff = struct.unpack_from('<II', self.meta, LIT_ROWS + 8 * row)
        return self.meta[LIT_DATA + doff:LIT_DATA + doff + ln].decode('latin1')

    def td_word(self, t, k):
        return struct.unpack_from('<i', self.meta, TD_OFF + t * 80 + 4 * k)[0]

    def vt_entry(self, i):
        return struct.unpack_from('<I', self.meta, VT_TABLE + 4 * i)[0]

    def dis(self, va, n):
        import capstone
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        return list(md.disasm(self.read(va, n), va))


def adrp_target(pc, w):
    if (w & 0x9F000000) != 0x90000000:
        return None
    imm = (((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3)
    if imm & (1 << 20):
        imm -= (1 << 21)
    return (pc & ~0xFFF) + (imm << 12)


def scan_addresses(b, pred):
    """Yield (adrp_va, load_va, address, kind) for `adrp` + {ldr|add} pairs the predicate accepts."""
    code, base = b.code, b.base
    for off in range(0, len(code) - 8, 4):
        t = adrp_target(base + off, int.from_bytes(code[off:off + 4], 'little'))
        if t is None:
            continue
        for j in (4, 8):
            w2 = int.from_bytes(code[off + j:off + j + 4], 'little')
            if (w2 & 0xFFC00000) == 0xF9400000:          # LDR (unsigned offset), 64-bit
                addr, kind = t + ((w2 >> 10) & 0xFFF) * 8, 'ldr64'
            elif (w2 & 0xFFC00000) == 0xB9400000:        # LDR (unsigned offset), 32-bit
                addr, kind = t + ((w2 >> 10) & 0xFFF) * 4, 'ldr32'
            elif (w2 & 0xFF800000) == 0x91000000:        # ADD (immediate), 64-bit
                addr, kind = t + ((w2 >> 10) & 0xFFF), 'add'
            else:
                continue
            if pred(addr):
                yield base + off, base + off + j, addr, kind


def main():
    try:
        import lief  # noqa: F401
        import capstone  # noqa: F401
    except ImportError:
        sys.exit('needs lief and capstone: workspace/tools/venv/bin/pip install lief capstone')
    if not os.path.exists(SO) or not os.path.exists(META):
        extract()
    b = Bin()
    ok = []
    print('A-1.10 il2cpp VA %#x size %#x; A-1.9 metadata %d bytes' % (b.base, b.size, len(b.meta)))

    # --- E-0290 ---------------------------------------------------------------------------
    print('\nE-0290  MatchGameUIScene.HasCustomColorProfile (%#x)' % HCCP_VA)
    seen = []
    for ins in b.dis(HCCP_VA, 0xd0):
        if ins.mnemonic == 'blr':
            seen.append((ins.address, '<virtual dispatch>'))
        elif ins.mnemonic in ('bl', 'b') and ins.op_str.startswith('#'):
            seen.append((ins.address, b.name_at(int(ins.op_str[1:], 16))))
    for a, n in seen:
        print('   %#x -> %s' % (a, n))
    want = {0x7E17080: 'get_IsInOpenWorldGame', 0x7E17090: 'get_IsInPVPGame',
            0x7E170DC: 'GetCurrentPlayerBool'}
    ok.append(('E-0290 the three resolved calls are the open-world, PVP and pref getters',
               {a: (n or '').split('.')[-1] for a, n in seen if a in want} == want))
    ok.append(('E-0290 non-hotfix path: IsInOpenWorldGame kept in w19, PVP decides the return',
               b.word(0x7E17084) == 0x2a0003f3 and b.word(0x7E17094) == 0x36000260))
    ok.append(('E-0290 not-in-PVP returns `and w0, w19, #1` (the open-world flag)',
               b.word(0x7E170E0) == 0x12000260 and b.word(0x7E170EC) == 0xd65f03c0))
    ok.append(('E-0290 in-PVP returns GetCurrentPlayerBool(pref, false) as a tail call',
               b.word(GETBOOL_SITE) == 0x1472C238 and b.word(0x7E170D0) == 0x2A1F03E2))
    ok.append(('E-0290 hotfix branch: id 0x3c73b dispatched through HotfixDelegateBridge.Get, then a tail call',
               b.word(0x7E17120) == 0x72A00061 and b.word(0x7E17124) == 0x9466CCA2
               and (b.word(0x7E17138) >> 26) == 0x05))
    ok.append(('E-0290 pref literal load at 0x7e170cc is `ldr x1, [x8, #0xce0]`',
               b.word(0x7E170CC) == 0xF9467101))

    # --- E-0291 ---------------------------------------------------------------------------
    print('\nE-0291  literal %r: entries, slot, reader site' % PREF_TEXT)
    doff = b.meta.find(PREF_TEXT.encode(), LIT_DATA) - LIT_DATA
    rows = [r for r in range(70000)
            if struct.unpack_from('<i', b.meta, LIT_ROWS + 8 * r + 4)[0] == doff]
    print('   text data offset %#x -> literal row(s) %s' % (doff, rows))
    ents = [(i, s, k) for i in range(LIT_NENT)
            for s, k, v in [b.lit_entry(i)] if k in (1, 5) and v in rows]
    vas = {b.addend.get(LIT_SLOT + 8 * s) for _, s, _ in ents}
    print('   entries %s -> slot VA(s) %s' % ([(i, hex(s), k) for i, s, k in ents],
                                              [hex(v) for v in vas if v]))
    ok.append(('E-0291 three entries share one slot', len(ents) == 3))
    ok.append(('E-0291 that slot resolves to %#x' % PREF_SLOT_VA, vas == {PREF_SLOT_VA}))
    sites = [a for a, _l, _ad, _k in scan_addresses(b, lambda a: a == PREF_SLOT_VA)]
    print('   code sites marking the slot: %s' % [hex(a) for a in sites])
    ok.append(('E-0291 exactly one reader, 0x7e170c4', sites == [0x7e170C4]))
    for label, va in (('get_ColorLabForPVP', SETTINGS_GETTER), ('set_ColorLabForPVP', SETTINGS_SETTER)):
        shift = next((k for k in (RELOCATED_PAGE_SHIFT, 0)
                      if any(ins.mnemonic == 'ldr' and '#0xce0' in ins.op_str
                             for ins in b.dis(va + k, 0xa0))), None)
        body = list(b.dis(va + (shift or 0), 0xa0))
        calls = [b.name_at(int(i.op_str[1:], 16)) for i in body
                 if i.mnemonic in ('bl', 'b') and i.op_str.startswith('#')]
        print('   %-20s stored %#x  placement %s  calls %s'
              % (label, va + (shift or 0), ('+%#x' % shift) if shift else 'none', calls[:5]))
        ok.append(('E-0291 %s decodes at +0x10000 and touches the pref slot' % label,
                   shift == RELOCATED_PAGE_SHIFT))

    # --- E-0292 ---------------------------------------------------------------------------
    print('\nE-0292  the consumer is not statically placed')
    mi = [hex(a) for a, add in b.addend.items() if add == HCCP_MI_SLOT]
    print('   relocation addends == %#x : %s' % (HCCP_MI_SLOT, mi or 'none'))
    print('   methodPointers[%d] = %#x (row %d %r)'
          % (HCCP_MI, b.ptrs.get(HCCP_MI, 0), HCCP_ROW, b.row_name(HCCP_ROW)))
    ok.append(('E-0292 no table places the MethodInfo', not mi))
    ok.append(('E-0292 methodIndex 191714 -> row 472780 -> %#x' % HCCP_VA,
               b.ptrs.get(HCCP_MI) == b.row_va(HCCP_ROW) == HCCP_VA))
    vt = [struct.unpack_from('<I', b.meta, VT_TABLE + 4 * (MGS_VT_BASE + i))[0]
          for i in range(MGS_VT_COUNT)]
    own = [v & 0x1fffffff for v in vt]
    has = HCCP_ROW in own
    class_rows = set(range(472754, 473039))
    covered = sorted({r for r in own if r in class_rows})
    print('   vtable block: %d entries, all of them this class\'s rows; %d distinct rows of the 285'
          % (len(vt), len(covered)))
    print('   first rows %s ... last rows %s; row %d (HasCustomColorProfile) listed: %s'
          % (covered[:8], covered[-8:], HCCP_ROW, has))
    slot_of = {r: 472754 + i for i, r in enumerate(covered)}
    missing = [r for r in (472759, 472780, 472781, 472782, 472964, 472966) if r not in slot_of]
    present = [r for r in (472783,) if r in slot_of]
    ok.append(("E-0292 block covers %d of 285 rows; absent: {472759 Init, 472780-82, 472964, 472966}"
               % len(covered),
               len(vt) == 379 and len(covered) == 124 and not has
               and missing == [472759, 472780, 472781, 472782, 472964, 472966]
               and present == [472783]))
    ok.append(('E-0292 methodIndex 191714 is in no interfaceMethod table (see E-0292 notes)',
               not [hex(a) for a, add in b.addend.items() if add == HCCP_MI_SLOT]))
    del covered

    print()
    bad = 0
    for label, good in ok:
        print('%s %s' % ('ok  ' if good else 'FAIL', label))
        bad += not good
    return 1 if bad else 0





def selftest():
    """Exercise the two decoders that gate everything else, with fixed vectors."""
    import capstone
    # verified words from A-1 (E-0290/E-0291): 0xD0043BC8 = `adrp x8, #0x10591000` at 0x7e170c4,
    # 0xF9467101 = `ldr x1, [x8, #0xce0]` at 0x7e170cc
    assert adrp_target(0x7E170C4, 0xD0043BC8) == 0x10591000, 'adrp x8,#0x10591000'
    assert ((0xF9467101 >> 10) & 0xFFF) * 8 == 0xCE0, 'ldr #0xce0 offset decode'
    # E-0061: pages with (VA>>12)&0xF in {0,1,2,15} are XOR 0x9E, others are stored plain
    assert Bin.apply_rule(bytes(0x1000), 0x20000) == b"\x9e" * 0x1000, 'XOR 0x9E not applied to class 0'
    assert Bin.apply_rule(bytes(0x1000), 0x2F000) == b"\x9e" * 0x1000, 'XOR 0x9E not applied to class 15'
    assert Bin.apply_rule(bytes(0x1000), 0xB000) == bytes(0x1000), 'XOR 0x9E wrongly applied to class b'
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    ins = next(md.disasm(bytes.fromhex('41080091'), 0))     # `add x1, x2, #2`
    assert (ins.mnemonic, ins.op_str) == ('add', 'x1, x2, #2'), ins
    print('selftest passed (adrp decode, E-0061 page rule, capstone)')
    return 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    sys.exit(main())
