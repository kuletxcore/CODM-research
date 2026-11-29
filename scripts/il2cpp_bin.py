#!/usr/bin/env python3
"""Shared reader for A-1/A-2's `libunity.so` + `global-metadata.dat` (read-only).

Every script that needs to read code uses this module instead of repeating the three
mapping traps that cost earlier passes days:

  * VA -> file offset goes through PT_LOAD (the `il2cpp` section is mapped 1:1, `.data.rel.ro`
    and some relocated `.rodata` are not).
  * E-0061's page rule (XOR `0x9E` on 4 KiB pages whose page number has a low nibble of
    0/1/2/F) is keyed on the VA of a real page, and the section's first page is partial.
  * E-0043: method rows are 42 bytes with the `methodIndex` at +4 into the relocated pointer
    table at `0xf4c9848`; the table slots are file-zero and filled by `R_AARCH64_RELATIVE`.
  * Some function pages are stored at runtime VA +/- 0x10000 (E-0293, E-0424), so a `bl`
    target's *name* is looked up at the plain VA and its page-shifted copies.

It reads only the extracted files in `workspace/` (AGENTS.md rule 2) and never writes,
executes or patches a binary. Nothing here is game-derived except the numbers a caller asks
for; the binaries never leave `workspace/`.

Usage:
    from il2cpp_bin import Bin, a1, a2
    b = a1()                       # Bin for A-1.9 + A-1.10
    print(b.name_at(0x998320c))    # 'CaculateRuntimeKeyLerpValue'
"""
from __future__ import annotations

import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Shares E-0043's published offsets; identical in A-1.9 (63,951,972 B) and A-2.6 (63,814,100 B).
PTR_TABLE = 0xf4c9848
M_OFF, M_STRIDE, M_COUNT = 0xc9f148, 42, 493116
STR_OFF, STR_SIZE = 0x2c9efc, 0x952a00

# E-0062 literal plumbing (string literals are filled at startup from per-method lists).
LIT_HDR, LIT_ENT, LIT_SLOT, LIT_STR = 0x33ce204, 0x3565e88, 0xf87e880, 0x82610

A1_SO = os.path.join(ROOT, 'workspace/apk/x/lib/arm64-v8a/libunity.so')
A1_META = os.path.join(ROOT, 'workspace/apk/x/assets/bin/Data/Managed/Metadata/global-metadata.dat')
A2_SO = os.path.join(ROOT, 'workspace/apk/a2/x/lib/arm64-v8a/libunity.so')
A2_META = os.path.join(ROOT, 'workspace/apk/a2/x/assets/bin/Data/Managed/Metadata/global-metadata.dat')

SHIFTS = (0, -0x10000, 0x10000, -0x20000, 0x20000, -0x30000, 0x30000)


def f32(x: float) -> float:
    """Round to the nearest binary32 (what the game's CPU maths and the shader use)."""
    return struct.unpack('<f', struct.pack('<f', x))[0]


def f32b(x: float) -> int:
    return struct.unpack('<I', struct.pack('<f', f32(x)))[0]


def ulp_diff(a: float, b: float) -> int:
    """Distance in binary32 words between two floats (sign-agnostic, same-sign only)."""
    return abs(f32b(a) - f32b(b)) if (a >= 0) == (b >= 0) else 1 << 30


class Bin:
    def __init__(self, so=A1_SO, meta=A1_META, name_atlas=True, verbose=False):
        import lief
        if not os.path.exists(so) or not os.path.exists(meta):
            raise SystemExit('missing %s / %s: run scripts/assemble_apk.sh (and '
                             'scripts/assemble_apk_a2.sh) first' % (so, meta))
        self.so, self.meta_path = so, meta
        self.lib = lief.parse(so)
        self.f = open(so, 'rb')
        self.meta = open(meta, 'rb').read()
        if struct.unpack('<I', self.meta[:4])[0] != 0xfab11baf:
            raise SystemExit('not a global-metadata.dat: %s' % meta)
        self.loads = sorted(((s.virtual_address, s.file_offset, s.physical_size)
                             for s in self.lib.segments
                             if s.type == lief.ELF.Segment.TYPE.LOAD), reverse=True)
        sec = next(s for s in self.lib.sections if s.name == 'il2cpp')
        self.base, self.size = sec.virtual_address, sec.size
        self.f.seek(self.base)
        self.code = self.apply_rule(self.f.read(self.size), self.base)
        self.addend = {}
        for r in self.lib.relocations:
            try:
                if r.type == lief.ELF.Relocation.TYPE.AARCH64_RELATIVE:
                    self.addend[r.address] = r.addend
            except Exception:
                pass
        self.ptrs = {}
        if name_atlas:
            self.f.seek(self.va2off(PTR_TABLE))
            raw = self.f.read(8 * 560000)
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
                        n = self.ident(self.row_field(r, 0))
                        if n:
                            self.name_of[v] = n
            if verbose:
                print('atlas: %d named methods' % len(self.name_of))
        self._md = None

    # ---- addressing -------------------------------------------------------------------
    def va2off(self, va):
        for vaddr, off, fsz in self.loads:
            if vaddr <= va < vaddr + fsz:
                return off + (va - vaddr)
        raise KeyError(hex(va))

    @staticmethod
    def apply_rule(buf, va0):
        """E-0061: XOR 0x9E every 4 KiB page whose page number has a low nibble of 0/1/2/F."""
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

    def raw(self, va, n):
        self.f.seek(self.va2off(va))
        return self.f.read(n)

    def rodata_f32(self, va):
        return struct.unpack('<f', self.raw(va, 4))[0]

    # ---- metadata names ---------------------------------------------------------------
    def ident(self, off):
        if off is None or not 0 <= off < STR_SIZE:
            return None
        j = self.meta.find(b'\0', STR_OFF + off, STR_OFF + off + 256)
        try:
            return self.meta[STR_OFF + off:j].decode('ascii')
        except Exception:
            return None

    def row_field(self, row, k):
        return struct.unpack_from('<i', self.meta, M_OFF + row * M_STRIDE + 4 * k)[0]

    def name_at(self, va):
        """Method name at `va`, allowing the page placements E-0293/E-0424 document."""
        if not hasattr(self, 'name_of'):
            return None
        for sh in SHIFTS:
            n = self.name_of.get(va + sh)
            if n:
                return n
        return None

    def va_of(self, name):
        """First VA that maps to an exact method name (plain placement preferred)."""
        if not hasattr(self, 'name_of'):
            raise RuntimeError('name atlas disabled')
        for v in sorted(self.name_of):
            if self.name_of[v] == name:
                return v
        raise KeyError(name)

    def find_names(self, needle):
        return sorted((v, n) for v, n in getattr(self, 'name_of', {}).items() if needle in n)

    # ---- code -------------------------------------------------------------------------
    def md(self):
        if self._md is None:
            import capstone
            self._md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
            self._md.detail = True
        return self._md

    def dis(self, va, n, shift=0):
        return list(self.md().disasm(self.read(va + shift, n), va + shift))

    def call_target(self, ins):
        """Resolve a `bl`/`b` immediate to a VA (None for register branches)."""
        if ins.mnemonic not in ('bl', 'b'):
            return None
        try:
            return int(ins.op_str[1:], 16)
        except ValueError:
            return None

    def text(self, va, n, shift=0, names=True):
        rows = []
        for ins in self.dis(va, n, shift):
            s = '%#x  %-8s %s' % (ins.address, ins.mnemonic, ins.op_str)
            if names and ins.mnemonic in ('bl', 'b'):
                t = self.call_target(ins)
                if t is not None:
                    s += '   ; ' + (self.name_at(t) or '?')
            rows.append(s)
        return rows

    def callers(self, tgt, shifts=(0,), kinds=('bl', 'b')):
        """Direct `bl`/`b` sites whose immediate target equals `tgt` (shifted copies included).

        Vectorised over the whole section: a 45-million-word Python loop takes minutes, and every
        one of these scripts needs the same census.
        """
        import numpy as np
        words = np.frombuffer(self.code, dtype='<u4')
        want = set(tgt + s for s in shifts)
        out = []
        for opc, kind in ((0x94000000, 'bl'), (0x14000000, 'b')):
            if kind not in kinds:
                continue
            idx = np.nonzero((words & 0xFC000000) == opc)[0]
            if not len(idx):
                continue
            imm = (words[idx] & 0x03FFFFFF).astype(np.int32)
            imm = np.where(imm & 0x02000000, imm - 0x04000000, imm)
            tgt_va = self.base + idx.astype(np.int64) * 4 + imm.astype(np.int64) * 4
            for j in np.nonzero(np.isin(tgt_va, list(want)))[0]:
                out.append((self.base + int(idx[j]) * 4, kind))
        return sorted(out)

    def readers(self, page, offset, base=0x3127a00, size=None, blob=None):
        """Linear-sweep census of `[page + offset]` readers (the reference's own address form).

        A raw word scan finds ADRP encodings inside unrelated instructions (any word with the
        opcode bits set decodes as one), which is how an earlier pass both over- and
        under-counted `0x3bdd38`. This walks real instruction boundaries with `skipdata`, tracks
        `adrp xN, #page`, and reports the `ldr`/`ld1`/`add` that consumes exactly `offset` from
        that register. Anything that writes `xN` forgets it.
        """
        import capstone
        if blob is None:
            size = size or 0
            with open(self.so, 'rb') as f:
                f.seek(self.va2off(base))
                blob = f.read(size)
        md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        md.skipdata = True
        reg = {}
        hits = []
        for addr, _sz, mn, op in md.disasm_lite(blob, base):
            if mn == 'adrp':
                try:
                    r, imm = op.split(', ')
                    reg[r] = int(imm.lstrip('#'), 16)
                except Exception:
                    pass
                continue
            if mn in ('ldr', 'ldrb', 'ldrh', 'ldrsw', 'ld1', 'ldur') and '[' in op:
                try:
                    dst, mem = op.split(', ', 1)
                    r = mem.split(',')[0].lstrip('[')
                    if '#' in mem:
                        off = int(mem.split('#')[1].split(']')[0].lstrip('#'), 16)
                        if off == offset and reg.get(r) == page:
                            hits.append((addr, mn, op))
                except Exception:
                    pass
            elif mn in ('add', 'sub') and '#' in op:
                try:
                    dst, a, imm = op.split(', ')
                    if a in reg and reg[a] == page and int(imm.lstrip('#'), 16) == offset:
                        hits.append((addr, mn, op))
                except Exception:
                    pass
            d = op.split(',')[0].strip()
            if d in reg:
                del reg[d]
        return hits

    def owner_of(self, site, span=0x400):
        """Best-effort: the nearest preceding method VA that maps to a name."""
        best = None
        for sh in SHIFTS:
            for v in getattr(self, 'name_of', {}):
                if v + sh <= site and (best is None or v + sh > best):
                    best = v + sh
        return self.name_at(best) if best is not None else None


def a1(** kw):
    return Bin(A1_SO, A1_META, **kw)


def a2(**kw):
    return Bin(A2_SO, A2_META, **kw)


if __name__ == '__main__':
    import time
    t = time.time()
    b = a1(verbose=True)
    print('loaded in %.1fs; %d methods named; il2cpp %#x..%#x'
          % (time.time() - t, len(b.name_of), b.base, b.base + b.size))
    for name in ('CaculateRuntimeKeyLerpValue', 'CalculateShaderUniformData', 'ConstrainKeys'):
        print('%#x  %s' % (b.va_of(name), name))
