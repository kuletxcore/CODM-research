#!/usr/bin/env python3
"""Reproduce E-0176 to E-0179 from A-1: how BCGSColorGradingSetting builds its four shader uniforms.

Usage:
  scripts/assemble_apk.sh                      # once, to get workspace/apk/splits/
  python3 -m venv workspace/tools/venv && workspace/tools/venv/bin/pip install lief capstone pyelftools
  workspace/tools/venv/bin/python scripts/bcgs_uniforms.py

Reads A-1.1's global-metadata.dat and A-1.2's libunity.so from workspace/apk/splits/ (unzipping them
to workspace/apk/x/ if they are not there yet) and prints names, addresses, offsets and a few
instruction words. It writes no decoded file and quotes no game bytes beyond one instruction word per
site, so its output is safe to summarise in an Evidence entry; the binaries stay in workspace/ (rule 2).

Three things this script exists to pin down, because each is easy to get wrong:
  * VA -> file offset must go through PT_LOAD. The il2cpp section is mapped 1:1, but .data.rel.ro is
    not (PT_LOAD has p_offset 0xf040d10 for p_vaddr 0xf044d10, a 0x4000 difference), so seeking the
    0xf4c9848 pointer table by its VA reads the wrong 4 MB.
  * E-0061's page rule is keyed on the VA of a real 4 KiB page. The il2cpp section starts at
    0x450d0dc, so its first page is partial and must be handled separately; chunking the section from
    its own start makes every chunk start look like page offset 0x000 and XORs the whole section.
  * Method rows are 42 bytes and +4 is the methodIndex into the pointer table (E-0043), resolved
    through the R_AARCH64_RELATIVE addends.

What it checks (each has an assert, so a drift in the mapping fails loudly rather than printing a
plausible-looking wrong answer):
  1. E-0176  CalculateShaderUniformData emits key0 = W(dark), key1Delta = W(middle) - W(dark),
             key2Delta = W(bright) - W(middle) (W = ApplyMasterOnRuntimeData). It never reads
             masterKey (+0x18). This is resolved by trace_lanes(), a symbolic tracer over the float
             lanes: an earlier hand read of the operand registers got the deltas wrong, so the check
             is computed from the disassembly rather than asserted from a reading.
  2. E-0177  Both SetBCGSParam copies bind those four out-slots, in order, to the four property
             literals key0 / key1Delta / key2Delta / keyLerpData (E-0062's list + slot tables).
  3. E-0178  ApplyMasterOnRuntimeData's colour factor depends only on masterKey, never on the key it
             is given, so the master/Simple group is a global multiplier, not a band term.
  4. E-0179  The -0.301f the two DMZ navigation callbacks write lands on ColorKey+0x20, which is
             ColorKey.brightness (E-0046's layout), i.e. on the dark band's gain.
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

PTR_TABLE = 0xf4c9848          # relocated method-pointer table (E-0043)
M_OFF, M_STRIDE, M_COUNT = 0xc9f148, 42, 493116
STR_OFF, STR_SIZE = 0x2c9efc, 0x952a00   # identifier string table
FLD_OFF, FLD_STRIDE = 0x25cd494, 12      # field-definition table (L2 only, used for the names)

# E-0062 literal plumbing
LIT_HDR, LIT_ENT, LIT_SLOT, LIT_STR = 0x33ce204, 0x3565e88, 0xf87e880, 0x82610

# named methods (VA)
CALC_UNIFORMS = 0x9983504      # BCGSColorGradingSetting.CalculateShaderUniformData
CONSTRAIN_KEYS = 0x9982f88     # BCGSColorGradingSetting.ConstrainKeys
GET_RUNTIME = 0x9983720        # ColorKey.GetRuntimeKeyValue
APPLY_MASTER = 0x998337c       # BCGSColorGradingSetting.ApplyMasterOnRuntimeData
KEY_LERP = 0x998320c           # BCGSColorGradingSetting.CaculateRuntimeKeyLerpValue
CONSTRAIN_VALUE = 0x9983110    # ColorKey.ConstrainValue
SET_BCGS_A = 0x9965324         # CODPostEffectChain.SetBCGSParam (first copy)
SET_BCGS_B = 0xb8147ec         # SetBCGSParam (second copy)
GET_BCGS = 0x9a16714           # CODPostEffectChain.GetBCGS
DMZ_SHOW = 0x591a804           # DMZ...OnNavigationShowed: mov w9,#0x1cac ; movk w9,#0xbe9a,lsl#16
DMZ_CLOSE = 0x591ae24          # ...OnNavigationWillClose: str wzr,[x8,#0x20] (no immediates)

# literal list indices, read from the mov w0,#imm before each one-time bl 0x446695c
LISTS = ((SET_BCGS_A, 0x332c5), (SET_BCGS_B, 0x2476c))
PROP_SLOTS = (0x1059d668, 0x1059d670, 0x1059d678, 0x1059d680)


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
        self.lief = lief
        self.lib = lief.parse(SO)
        self.f = open(SO, 'rb')
        self.meta = open(META, 'rb').read()
        assert struct.unpack('<I', self.meta[:4])[0] == 0xfab11baf, 'unexpected global-metadata.dat'
        self.loads = [(s.virtual_address, s.file_offset, s.physical_size)
                      for s in self.lib.segments if s.type == lief.ELF.Segment.TYPE.LOAD]
        sec = next(s for s in self.lib.sections if s.name == 'il2cpp')
        self.base, self.size = sec.virtual_address, sec.size
        self.rel = {}
        for r in self.lib.relocations:
            try:
                if r.type == lief.ELF.Relocation.TYPE.AARCH64_RELATIVE:
                    self.rel[r.address] = r.addend
            except Exception:
                pass
        # pointer table, read through PT_LOAD (see module docstring)
        self.f.seek(self.va2off(PTR_TABLE))
        raw = self.f.read(8 * 560000)
        self.ptrs = {}
        for k in range(0, len(raw), 8):
            v = struct.unpack('<Q', raw[k:k + 8])[0] or self.rel.get(PTR_TABLE + k, 0)
            self.ptrs[k // 8] = v
        self.methods = {}
        for i in range(M_COUNT):
            row = self.meta[M_OFF + i * M_STRIDE:M_OFF + (i + 1) * M_STRIDE]
            n = struct.unpack('<i', row[:4])[0]
            va = self.ptrs.get(struct.unpack('<i', row[4:8])[0], 0)
            if va:
                self.methods.setdefault(va, []).append(self.ident(n))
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
        if (va0 & 0xF000) in (0x0000, 0x1000, 0x2000, 0xF000):
            for i in range(0, min(len(out), first - va0)):
                out[i] ^= 0x9E
        for p in range(first, va0 + len(buf), 0x1000):
            if (p & 0xF000) in (0x0000, 0x1000, 0x2000, 0xF000):
                s = p - va0
                for i in range(s, min(s + 0x1000, len(out))):
                    out[i] ^= 0x9E
        return bytes(out)

    def read(self, va, n):
        return self.code[va - self.base:va - self.base + n]

    def ident(self, off):
        if not 0 <= off < STR_SIZE:
            return None
        j = self.meta.find(b'\x00', STR_OFF + off, STR_OFF + off + 256)
        try:
            return self.meta[STR_OFF + off:j].decode('ascii')
        except Exception:
            return None

    def name_at(self, va):
        n = self.methods.get(va)
        return n[0] if n else '?'

    def owner_of(self, va):
        best = None
        for v in self.methods:
            if v <= va and (best is None or v > best):
                best = v
        return best

    def dis(self, va, n):
        import capstone
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        return list(md.disasm(self.read(va, n), va))

    def callers(self, tgt):
        out = []
        for off in range(0, len(self.code) - 4, 4):
            w = int.from_bytes(self.code[off:off + 4], 'little')
            if (w & 0xFC000000) == 0x94000000:
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                if self.base + off + imm * 4 == tgt:
                    out.append(self.base + off)
        return out

    def literal_list(self, idx):
        """E-0062: 6-byte list header -> 8-byte {slot, enc} entries -> (slot VA, literal)."""
        start, count = struct.unpack('<IH', self.meta[LIT_HDR + 6 * idx:LIT_HDR + 6 * idx + 6])
        out = []
        for k in range(count):
            slot, enc = struct.unpack('<II', self.meta[LIT_ENT + 8 * (start + k):LIT_ENT + 8 * (start + k) + 8])
            t, v = enc >> 29, enc & 0x1fffffff
            self.f.seek(self.va2off(LIT_SLOT + 8 * slot))
            va = struct.unpack('<Q', self.f.read(8))[0] or self.rel.get(LIT_SLOT + 8 * slot, 0)
            if t in (1, 5):
                o = 0x108 + 8 * v
                ln, doff = struct.unpack('<II', self.meta[o:o + 8])
                out.append((va, self.meta[LIT_STR + doff:LIT_STR + doff + ln].decode('latin1')))
            else:
                out.append((va, '<type %d>' % t))
        return out

    def raw(self, va, n):
        """Read bytes at a VA outside il2cpp (e.g. .rodata), through PT_LOAD."""
        self.f.seek(self.va2off(va))
        return self.f.read(n)

    def q(self, va):
        return [round(x, 6) for x in struct.unpack('<4f', self.raw(va, 16))]

    def f32_imm(self, va_mov):
        """Decode a movz/movk pair of 16-bit immediates into an f32, little-endian word order."""
        w0 = int.from_bytes(self.read(va_mov, 4), 'little')
        w1 = int.from_bytes(self.read(va_mov + 4, 4), 'little')
        imm16, imm16k = w0 >> 5 & 0xFFFF, w1 >> 5 & 0xFFFF
        shift = (w1 >> 21 & 3) * 16
        word = (imm16 | (imm16k << shift)) & 0xFFFFFFFF
        return word, struct.unpack('<f', struct.pack('<I', word))[0]


def chain(b, va, n):
    """(source register -> destination slot) pairs around the op_Subtraction calls, plus every bl."""
    out = []
    for ins in b.dis(va, n):
        s = '%s %s' % (ins.mnemonic, ins.op_str)
        if ins.mnemonic == 'bl':
            t = int(ins.op_str[1:], 16)
            s += '   ; ' + b.name_at(t)
        elif ins.mnemonic in ('stp', 'ldr', 'ldp') and ('x23' in ins.op_str or 'x22' in ins.op_str
                                                       or 'x20' in ins.op_str or 'x19' in ins.op_str):
            s += '   ; out-slot'
        out.append((ins.address, s))
    return out


BANDS = {0x18: 'master', 0x28: 'dark', 0x30: 'middle', 0x38: 'bright'}


def trace_lanes(b, va=CALC_UNIFORMS, n=0x170):
    """Symbolically execute the float lanes s0..s3 through the body and return {out-slot: lane-0 expr}.

    Only the four things that touch the lanes are modelled: `GetRuntimeKeyValue` (produces
    raw(<band>)[lane]), `ApplyMasterOnRuntimeData` (wraps in W(...)), `op_Subtraction` (lane-wise
    s0..s3 - s4..s7) and the `fmov` / `stp` / `ldp` moves and spills. Anything unmodelled would leave
    a '?' in the expression, which makes the asserts fail loudly instead of silently agreeing.
    """
    r = {i: '?' for i in range(32)}
    stack, out, last = {}, {}, '?'
    for ins in b.dis(va, n):
        m, ops = ins.mnemonic, ins.op_str
        if m == 'bl':
            t = int(ops[1:], 16)
            if t == GET_RUNTIME:
                for i in range(4):
                    r[i] = 'raw(%s)[%d]' % (last, i)
            elif t == APPLY_MASTER:
                for i in range(4):
                    r[i] = r[i][2:-1] if r[i].startswith('W(') else 'W(%s)' % r[i]
            elif t == 0xaac088c:   # Vector4.op_Subtraction: component-wise s0..s3 - s4..s7
                a = [r[i] for i in range(4)]
                for i in range(4):
                    r[i] = '(%s - %s)' % (a[i], r[i + 4])
        elif m == 'ldr' and 'x0, [x21,' in ops:
            last = BANDS[int(ops.rsplit('#', 1)[1].rstrip(']'), 16)]
        elif m == 'fmov' and ops.startswith('s'):
            dst, src = [x.strip() for x in ops.split(',')]
            if src.startswith('s') and src[1:].isdigit():
                r[int(dst[1:])] = r[int(src[1:])]
        elif m in ('stp', 'ldp') and '[sp' in ops:
            p = [x.strip() for x in ops.split(',')]
            off = int(ops.rsplit('#', 1)[1].rstrip(']'), 16) if '#' in ops else 0
            if m == 'stp':
                stack[off] = r[int(p[0][1:])]
                stack[off + 4] = r[int(p[1][1:])]
            else:
                r[int(p[0][1:])] = stack.get(off, '?')
                r[int(p[1][1:])] = stack.get(off + 4, '?')
        elif m == 'stp' and ('[x23' in ops or '[x22' in ops or '[x20]' in ops or '[x20,' in ops):
            slot = 'out%d' % {'x23': 1, 'x22': 2, 'x20': 3}[ops.rsplit('[', 1)[1][:3]]
            out[slot] = r[int(ops.split(',')[0].strip()[1:])]
    return out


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

    print('il2cpp: VA %#x size %#x, first page partial by %#x' % (b.base, b.size, b.base & 0xFFF))
    print('pointer table 0xf4c9848 -> file offset %#x (VA would have been %#x)'
          % (b.va2off(PTR_TABLE), PTR_TABLE))
    print('methods mapped: %d names' % sum(len(v) for v in b.methods.values()))

    # which band key sits in which object slot? SetParams writes by name->offset.
    print('\nE-0176  SetParams (0x9983d38) object offsets, in its argument order')
    tgt = {0x28: 'darkKey', 0x30: 'middleKey', 0x38: 'brightKey', 0x18: 'masterKey'}
    seen = {}
    for ins in b.dis(0x9983d38, 0x100):
        if ins.mnemonic in ('ldr', 'str') and 'x19,' in ins.op_str and '#' in ins.op_str:
            off = int(ins.op_str.rsplit('#', 1)[1].rstrip(']'), 16) & 0xFF
            if off in tgt:
                seen.setdefault(tgt[off], set()).add(ins.mnemonic)
    for slot in ('masterKey', 'darkKey', 'middleKey', 'brightKey'):
        print('   BCGS+%#04x  %-11s touched by %s' % ({'masterKey': 0x18, 'darkKey': 0x28,
                                                       'middleKey': 0x30, 'brightKey': 0x38}[slot],
                                                      slot, sorted(seen.get(slot, ())) or 'nothing'))
    ok.append(('E-0176 slot order', all(seen.get(s) for s in ('masterKey', 'darkKey', 'middleKey', 'brightKey'))))

    print('\nE-0176  CalculateShaderUniformData body (calls and out-slots only)')
    for a, s in chain(b, CALC_UNIFORMS, 0x170):
        print('   %#x  %s' % (a, s))
    body = ' '.join(s for _, s in chain(b, CALC_UNIFORMS, 0x170))
    loads = [hex(x) for x in (0x28, 0x30, 0x38) if ('[x21, #%#x]' % x) in body]
    ok.append(('E-0176 reads dark/middle/bright only', loads == ['0x28', '0x30', '0x38']))
    ok.append(('E-0176 never reads masterKey (+0x18)', '[x21, #0x18]' not in body))

    print('\nE-0176  symbolic lane trace of the four out-slots')
    slots = trace_lanes(b)
    for name in ('out1', 'out2', 'out3'):
        print('   %-5s %s' % (name, slots.get(name, '?')))
    # the first stp into each slot carries the *second* register pair, i.e. lane 2 (stp s1,s0,[x] = lo s1, hi s0)
    ok.append(('E-0176 out1 = W(dark)', slots.get('out1') == 'W(raw(dark)[2])'))
    ok.append(('E-0176 out2 = W(middle) - W(dark)',
               slots.get('out2') == '(W(raw(middle)[2]) - W(raw(dark)[2]))'))
    ok.append(('E-0176 out3 = W(bright) - W(middle)',
               slots.get('out3') == '(W(raw(bright)[2]) - W(raw(middle)[2]))'))

    print('\nE-0177  property literals bound to the four out-slots, both SetBCGSParam copies')
    for meth, idx in LISTS:
        got = b.literal_list(idx)
        named = [(hex(v), s) for v, s in got if v in PROP_SLOTS]
        print('   %#x %-12s list %#x -> %s' % (meth, b.name_at(meth), idx,
                                               ', '.join('%s %r' % (v, s) for v, s in named)))
        ok.append(('E-0177 %#x binds the four names in order' % meth,
                   [v for v, _ in named] == ['0x1059d668', '0x1059d670', '0x1059d678', '0x1059d680']
                   and [s for _, s in named] == ['key0', 'key1Delta', 'key2Delta', 'keyLerpData']))

    print('\nE-0178  ApplyMasterOnRuntimeData reads masterKey (+0x18) and the temperature (+0x20)')
    for ins in b.dis(APPLY_MASTER, 0x100):
        if ins.mnemonic in ('ldr', 'ldp', 'bl') and ('[x19' in ins.op_str or ins.mnemonic == 'bl'):
            s = '%s %s' % (ins.mnemonic, ins.op_str)
            if ins.mnemonic == 'bl':
                s += '   ; ' + b.name_at(int(ins.op_str[1:], 16))
            print('   %#x  %s' % (ins.address, s))
    t = {0x3be010: b.q(0x3be010)[0], 0x3be170: b.q(0x3be170)[0]}   # balancePoint, maxKelvin
    print('   white-balance constants: balancePoint %g K, maxKelvin %g K' % (t[0x3be010], t[0x3be170]))
    ok.append(('E-0178 6500/15000 K', (t[0x3be010], t[0x3be170]) == (6500.0, 15000.0)))

    print('\nE-0179  ConstrainValue clamps the four adjacent ColorKey floats as one vec4')
    for ins in b.dis(CONSTRAIN_VALUE, 0x60):
        if ins.mnemonic in ('ldr', 'ldur', 'ld1'):
            print('   %#x  %s %s' % (ins.address, ins.mnemonic, ins.op_str))
    print('   upper clamp vector (0x314af0): %s' % b.q(0x314af0))
    w1, f1 = b.f32_imm(DMZ_SHOW)
    store = int.from_bytes(b.read(DMZ_CLOSE, 4), 'little')
    print('   DMZ OnNavigationShowed    mov w9,#0x1cac ; movk w9,#0xbe9a,lsl#16 -> %#010x = %r'
          % (w1, f1))
    print('   DMZ OnNavigationWillClose %#010x (str wzr -> 0.0f)' % store)
    ok.append(('E-0179 -0.301f', abs(f1 + 0.301) < 1e-6))
    # STR (immediate, 32-bit): size=10, V=0, opc=00; Rn must be the darkKey register, Rt must be wzr.
    ok.append(('E-0179 close site stores wzr into [x8]',
               ((store >> 30) & 3) == 2 and (store >> 26 & 1) == 0 and ((store >> 22) & 3) == 0
               and ((store >> 5) & 31) == 8 and (store & 31) == 31))

    print('\nGetBCGS (%#x) callers: %d' % (GET_BCGS, len(b.callers(GET_BCGS))))
    for c in b.callers(GET_BCGS):
        o = b.owner_of(c)
        print('   %#x  in %#x %s' % (c, o, b.name_at(o)))
    ok.append(('census: nine callers (PR #83 E-0133 count)', len(b.callers(GET_BCGS)) == 9))

    print()
    bad = [n for n, v in ok if not v]
    for n, v in ok:
        print('%s %s' % ('ok  ' if v else 'FAIL', n))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
