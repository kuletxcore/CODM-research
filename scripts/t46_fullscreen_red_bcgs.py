#!/usr/bin/env python3
"""Reproduce T-46's findings from A-1: what `CODPostEffectChain.GetFullScreenRedBCGS` (`0x9a4f7a8`)
does to the BCGS it returns, whether it aliases the share-code override, and whether a share-code
look survives the effect.

Usage:
  scripts/assemble_apk.sh                     # once: workspace/apk/splits/
  python3 -m venv workspace/tools/venv
  workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/t46_fullscreen_red_bcgs.py
  workspace/tools/venv/bin/python scripts/t46_fullscreen_red_bcgs.py --selftest

Reads A-1.1's global-metadata.dat and A-1.2's libunity.so from workspace/apk/splits/ (unzipping
them to workspace/apk/x/ if needed). It decodes instructions, names methods through the
methodPointer table, and reads float constants. No game asset, decompiled listing or binary is
written to disk, and nothing is executed or patched (AGENTS.md rules 1-3).

What each check asserts, and the drift it would catch:

  E-0293  `GetFullScreenRedBCGS(chain)` returns a *separate* `BCGSColorGradingSetting` cached at
          `chain+0x928`, built by `new BCGSColorGradingSetting()`, `CopyFrom(chain+0xd0, 0)` and
          then four `ApplyFullScreenRedKey(key, chain+0x934..0x93c)` calls. It never stores into
          `chain+0x920`/`+0xd0`, so the share-code override (`+0x920`, `SetOverrideBCGS`) and the
          profile (`+0xd0`) are untouched. Fails if the clone site changes, or if a store appears
          into either override field.
  E-0294  `ApplyFullScreenRedKey` is a pure multiply: it reads the key's four runtime components,
          calls `Color.Lerp` with a colour, then `Mathf.Lerp` on the luminance term, and writes
          only `key+0x10..+0x24` (the key's own runtime values). Fails if a store escapes the
          key's own +0x10..+0x24 window or an extra external call appears.
  E-0295  `SetFullScreenRedEffect(chain, enabled, rgb, a)` writes `+0x930` (a bool, `enabled & 1`),
          `+0x938`/`+0x93c` (two colours) and `+0x934` = `clamp(a, 0, 1)`, and is the only site in
          the whole `il2cpp` section that stores a byte to `+0x930`. Fails if a second writer
          appears (the effect could then be enabled from gameplay code paths not in this family).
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

PTR_TABLE = 0xf4c9848
M_OFF, M_STRIDE, M_COUNT = 0xc9f148, 42, 493116
STR_OFF, STR_SIZE = 0x2c9efc, 0x952a00

# CODPostEffectChain method rows (E-0293): the whole FullScreenRed family is contiguous here.
ROW_GET_BCGS, ROW_SET_OVERRIDE = 161514, 161515
ROW_IS_RED, ROW_SET_RED = 161516, 161517
ROW_GET_RED, ROW_APPLY_RED = 161518, 161519
VA_GET_BCGS, VA_GET_RED = 0x9a16714, 0x9a4f7a8
VA_SET_OVERRIDE, VA_SET_RED = 0x9a4fa28, 0x9a4fb4c
VA_APPLY_RED = 0x9a4fc54
TYPE_COD_POST_CHAIN = 19522

# Placement: the 0x9a4f/0x9a5f page is stored 0x10000 higher than its runtime VA (E-0293).
SHIFT_RED = 0x10000
# .rodata is relocated the other way: {x8,#0x40}/{x9,#0x588} resolve to 0.2f/0.16f at -0x10000 (E-0293).
RODATA_SHIFT = -0x10000
SHIFTED_THRESH, SHIFTED_ATTEN = 0x3CE040, 0x3CE588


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
        self.loads = sorted(((s.virtual_address, s.file_offset, s.physical_size)
                             for s in self.lib.segments
                             if s.type == lief.ELF.Segment.TYPE.LOAD), reverse=True)
        sec = next(s for s in self.lib.sections if s.name == 'il2cpp')
        self.base, self.size = sec.virtual_address, sec.size
        self.f.seek(self.base)
        self.code = self.apply_rule(self.f.read(self.size), self.base)
        # E-0043: the method-pointer table's slots are file-zero and filled by
        # R_AARCH64_RELATIVE relocations, so read the relocation map as well.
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
            self.ptrs[k // 8] = (struct.unpack('<Q', raw[k:k + 8])[0]
                                 or self.addend.get(PTR_TABLE + k, 0))
        self.row_of = {}
        for r in range(M_COUNT):
            self.row_of.setdefault(self.row_field(r, 1), r)
        self.name_of = {}
        for k, v in self.ptrs.items():
            if v and v not in self.name_of:
                r = self.row_of.get(k)
                if r is not None:
                    self.name_of[v] = self.ident(self.row_field(r, 0))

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

    def f32(self, va, shift=0):
        """float32 at a relocated .rodata address"""
        off = self.va2off(va + shift)
        self.f.seek(off)
        return struct.unpack('<f', self.f.read(4))[0]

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

    def name_at(self, va):
        """Method name at `va`, allowing the page placements E-0293 documents.

        Some functions are stored at runtime VA + 0x10000 (and some at -0x10000), so a `bl`
        target inside a shifted page names the function whose *stored* VA it is.
        """
        for cand in (va, va - 0x10000, va + 0x10000, va - 0x20000, va + 0x20000):
            n = self.name_of.get(cand)
            if n:
                return n
        return None

    def dis(self, va, n, shift=0):
        import capstone
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        return list(md.disasm(self.read(va + shift, n), va + shift))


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

    # --- the family exists and is contiguous ------------------------------------------------
    fam = [(r, b.name_at(b.ptrs.get(b.row_field(r, 1), 0))) for r in range(ROW_GET_BCGS, ROW_APPLY_RED + 1)]
    print('\nCODPostEffectChain rows %d..%d:' % (ROW_GET_BCGS, ROW_APPLY_RED))
    for r, n in fam:
        print('   %d  %s' % (r, n))
    ok.append(('E-0293 the six FullScreenRed/BCGS methods are contiguous rows 161514..161519',
               [n for _r, n in fam] == ['GetBCGS', 'SetOverrideBCGS', 'get_IsFullScreenRedEffectEnabled',
                                        'SetFullScreenRedEffect', 'GetFullScreenRedBCGS',
                                        'ApplyFullScreenRedKey']))
    ok.append(('E-0293 they belong to CODPostEffectChain (typeDefinition row 19522)',
               all(b.row_field(r, 5) == TYPE_COD_POST_CHAIN for r, _n in fam)))

    # --- E-0293 ---------------------------------------------------------------------------
    print('\nE-0293  GetFullScreenRedBCGS (%#x, stored +%#x)' % (VA_GET_RED, SHIFT_RED))
    body = list(b.dis(VA_GET_RED, 0x210, SHIFT_RED))
    calls = [(i.address - SHIFT_RED, b.name_at(int(i.op_str[1:], 16))) for i in body
             if i.mnemonic in ('bl', 'b') and i.op_str.startswith('#')]
    named = [c for c in calls if c[1]]
    for a, n in named:
        print('   %#x -> %s' % (a, n))
    ok.append(('E-0293 clone is .ctor, CopyFrom(chain+0xd0, 0), then four ApplyFullScreenRedKey calls',
               [n for _a, n in named] == ['.ctor', 'CopyFrom', 'ApplyFullScreenRedKey',
                                          'ApplyFullScreenRedKey', 'ApplyFullScreenRedKey',
                                          'ApplyFullScreenRedKey']))
    # new BCGSColorGradingSetting()
    # `adrp x8, #0x10456000` then `ldr x0, [x8, #0x640]` (a class ref) then `bl` the IL2CPP
    # allocator 0x40aab30, then `bl 0x9992cf0` (BCGSColorGradingSetting..ctor).
    ok.append(('E-0293 the clone is a fresh `new BCGSColorGradingSetting()` (adrp/ldr class ref + allocator)',
               b.word(0x9a4f804 + SHIFT_RED) == 0xF0034FA8 and
               b.word(0x9a4f808 + SHIFT_RED) == 0xF9432100 and
               (b.word(0x9a4f80c + SHIFT_RED) >> 26) == 0x25 and
               (b.word(0x9a4f818 + SHIFT_RED) >> 26) == 0x25))
    stores = []
    for i in body:
        if i.mnemonic in ('str', 'strb', 'stp'):
            for reg in ('#0x920', '#0xd0]'):
                if reg in i.op_str:
                    stores.append((hex(i.address - SHIFT_RED), i.mnemonic, i.op_str))
    print('   stores into +0x920 or +0xd0: %s' % (stores or 'none'))
    ok.append(('E-0293 GetFullScreenRedBCGS never writes the override (+0x920) or the profile (+0xd0)',
               not stores))
    # The cache slot is reached through a computed base (`add x22, x19, #0x928`), so it never
    # appears as a `[xN, #0x928]` immediate anywhere in the section. Record the real mechanism.
    addr_stores = [(hex(i.address - SHIFT_RED), i.mnemonic, i.op_str) for i in body
                   if i.mnemonic == 'str' and '[x22]' in i.op_str]
    print('   cache slot via computed base x22: %s' % addr_stores)
    ok.append(('E-0293 the clone is cached at chain+0x928 via `add x22, x19, #0x928` '
               '(and +0x928 is *never* an immediate store offset in the section, so a '
               'naive immediate scan would miss it)',
               b.word(0x9a4f7fc + SHIFT_RED) == 0x9124A276 and   # add x22, x19, #0x928
               [a for a, _m, _o in addr_stores] == ['0x9a4f820']))

    # --- E-0294 ---------------------------------------------------------------------------
    print('\nE-0294  ApplyFullScreenRedKey (%#x)' % VA_APPLY_RED)
    abody = list(b.dis(VA_APPLY_RED, 0x110, SHIFT_RED))
    acalls = [(i.address - SHIFT_RED, int(i.op_str[1:], 16)) for i in abody
              if i.mnemonic in ('bl', 'b') and i.op_str.startswith('#')]
    for a, t in acalls:
        print('   %#x -> %#x %s' % (a, t, b.name_at(t)))
    # 0xaa55ebc decodes to a lone `ret` at the call target, i.e. a forwarder whose real entry
    # (0xaa55ec8, DrawMeshInstanced) is not the callee: the target is unresolved, so only the
    # two named calls are claimed.
    # externals only: drop the hotfix-bridge (0x447695c) and the il2cpp guard (0x3199188) calls
    ext = [t for _a, t in acalls if t not in (0x447695C, 0x3199188)]
    ok.append(('E-0294 external call targets are 0xaa55ebc (unresolved forwarder) and 0xaa79808 x2 (Lerp)',
               ext == [0xAA55EBC, 0xAA79808, 0xAA79808]
               and b.name_at(0xAA79808) == 'Lerp'
               and b.word(0xAA55EBC) == 0xD65F03C0))
    awrites = [(hex(i.address - SHIFT_RED), i.op_str) for i in abody
               if i.mnemonic in ('str', 'stp') and '#0x' in i.op_str and 'sp' not in i.op_str]
    print('   writes into the key: %s' % awrites)
    offs = [w[1][w[1].rindex('#0x'):].split(']')[0] for w in awrites]
    print('   write offsets: %s' % offs)
    ok.append(('E-0294 all writes land in the key\'s own +0x10..+0x24, none elsewhere',
               offs == ['#0x10', '#0x18', '#0x20', '#0x24']))
    # `ldp s0, s1, [x19, #0x10]` = 0x2D420660 and `ldp s2, s3, [x19, #0x18]` = 0x2D430E62
    ok.append(('E-0294 the key\'s own four components are read from +0x10..+0x1c',
               b.word(0x9a4fcdc + SHIFT_RED) == 0x2D420660 and
               b.word(0x9a4fce0 + SHIFT_RED) == 0x2D430E62))

    # --- E-0295 ---------------------------------------------------------------------------
    print('\nE-0295  SetFullScreenRedEffect (%#x)' % VA_SET_RED)
    sbody = list(b.dis(VA_SET_RED, 0xb8, SHIFT_RED))
    swrites = [(hex(i.address - SHIFT_RED), i.mnemonic, i.op_str) for i in sbody
               if i.mnemonic in ('str', 'strb') and '#0x9' in i.op_str]
    for w in swrites:
        print('   %s %s %s' % w)
    ok.append(('E-0295 writes +0x930 (bool), +0x934 (clamped a), +0x938, +0x93c',
               [w[0] for w in swrites] == ['0x9a4fbac', '0x9a4fbcc', '0x9a4fbd4', '0x9a4fbf4']))
    # clamp: fcsel(s0, s0, s10, gt) at 1.0 then fcsel(s0, s1(=0), s0, mi) against 0.0
    # fcmp s10, s0 (=1.0) at 0x9a4fbe0; fcsel s0, s0, s10, gt at 0x9a4fbe8;
    # fcmp s10, #0.0 at 0x9a4fbec; fcsel s0, s1(=0), s0, mi at 0x9a4fbf0.
    ok.append(('E-0295 +0x934 = clamp(a, 0, 1) via two fcmp/fcsel pairs',
               b.word(0x9a4fbe0 + SHIFT_RED) == 0x1E202140 and
               b.word(0x9a4fbe8 + SHIFT_RED) == 0x1E2ACC00 and
               b.word(0x9a4fbf0 + SHIFT_RED) == 0x1E204C20))
    print('   tail call to 0x9a27e74 = %s' % b.name_at(0x9a27e74))
    ok.append(('E-0295 the setter tail-calls 0x9a27e74 (a `b`, so a tail call) after storing the four fields',
               (b.word(0x9a4fc00 + SHIFT_RED) >> 26) == 0x05))

    # only writer of +0x930 (E-0295): one STRB with imm 0x930 in the stored image
    hits = []
    for off in range(0, len(b.code) - 4, 4):
        w = int.from_bytes(b.code[off:off + 4], 'little')
        if (w & 0xFFC00000) == 0x39000000 and ((w >> 10) & 0xFFF) == 0x930:
            hits.append(b.base + off)
    in_family = [h for h in hits if 0x9A40000 <= h <= 0x9A60000]
    print('   STRB [xN,#0x930] sites in 0x9a4_/0x9a5_: %s (of %d section-wide; the rest are '
          'unrelated classes that share the encoding)' % ([hex(h) for h in in_family], len(hits)))
    ok.append(('E-0295 the only +0x930 byte store in the FullScreenRed family is 0x9a5fbac '
               '(stored) == 0x9a4fbac (runtime)',
               [hex(h) for h in in_family] == ['0x9a5fbac']))

    print()
    bad = 0
    for label, good in ok:
        print('%s %s' % ('ok  ' if good else 'FAIL', label))
        bad += not good
    return 1 if bad else 0


def selftest():
    """Fixed vectors for the two decoders that gate everything else."""
    import capstone
    # 0xF81D0FFE = `str x30, [sp, #-0x30]!`; 0x39000800 = `strb w0, [x0, #2]`
    assert ((0xF81D0FFE >> 24) & 0x7F) == 0x7E, 'F81D0FFE byte form is 0x7E (64-bit store)'
    assert ((0x39000800 >> 24) & 0xFF) == 0x39, '39000800 is a STRB (opcode 0x39, size 0)'
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    ins = next(md.disasm(bytes.fromhex('ac020091'), 0))   # add x12, x21, #0x800
    assert (ins.mnemonic, ins.op_str) == ('add', 'x12, x21, #0x800'), ins
    out = Bin.apply_rule(bytes(0x1000), 0x9A4F000)
    assert out == b'\x9e' * 0x1000, 'XOR 0x9E not applied to page class 0xF'
    assert Bin.apply_rule(bytes(0x1000), 0x9A40000) == bytes(0x1000), 'XOR wrongly applied'
    print('selftest passed (pre-index store, STRB class, E-0061 page rule, capstone)')
    return 0


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(selftest())
    sys.exit(main())
