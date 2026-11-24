#!/usr/bin/env python3
"""Reproduce E-0131 to E-0133 from A-1: how BCGSColorGradingSetting builds the four shader uniforms.

Usage:
  scripts/assemble_apk.sh                      # once, to get workspace/apk/splits/
  python3 -m venv workspace/tools/venv && workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/bcgs_uniforms.py

Reads A-1.1's global-metadata.dat and A-1.2's libunity.so from workspace/apk/splits/ (unzipping them
to workspace/apk/x/ if they are not there yet), and prints names, addresses and call counts only.
It never writes a decoded file and quotes no game bytes beyond one instruction word per site, so its
output is safe to paste into an Evidence entry; the binaries themselves stay in workspace/ (rule 2).

Two things this script exists to pin down, because both are easy to get wrong:
  * E-0061's page rule is keyed on the VA of a real 4 KiB page. The il2cpp section starts at
    0x450d0dc, so the section's first page is partial and must be handled separately; chunking the
    section from its own start makes every chunk start look like page offset 0x000 and XORs all of it.
  * Method rows are 42 bytes in this build and +4 is the methodIndex into the pointer table at
    0xf4c9848, resolved through the R_AARCH64_RELATIVE addends in the APS2 block (E-0043).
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


def extract():
    os.makedirs(os.path.dirname(SO), exist_ok=True)
    os.makedirs(os.path.dirname(META), exist_ok=True)
    if not os.path.exists(SO):
        with zipfile.ZipFile(os.path.join(SPLITS, 'split_config.arm64_v8a.apk')) as z:
            z.extract('lib/arm64-v8a/libunity.so', X)
    if not os.path.exists(META):
        with zipfile.ZipFile(os.path.join(SPLITS, 'base.apk')) as z:
            z.extract('assets/bin/Data/Managed/Metadata/global-metadata.dat', X)


def main():
    try:
        import lief
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    except ImportError:
        sys.exit('needs lief and capstone: workspace/tools/venv/bin/pip install lief capstone')
    if not os.path.exists(SO) or not os.path.exists(META):
        extract()

    lib = lief.parse(SO)
    sec = next(s for s in lib.sections if s.name == 'il2cpp')
    base, size = sec.virtual_address, sec.size
    rel = {r.address: r.addend for r in lib.relocations
           if r.type == lief.ELF.Relocation.TYPE.AARCH64_RELATIVE}
    with open(SO, 'rb') as f, open(META, 'rb') as g:
        meta = g.read()
        f.seek(PTR_TABLE)
        raw = f.read(8 * 560000)
    assert struct.unpack('<I', meta[:4])[0] == 0xfab11baf, 'unexpected global-metadata.dat'

    def page_xor(va, n):
        """Read n bytes at va with E-0061's rule applied per real 4 KiB page."""
        out = bytearray()
        while n:
            page = va & ~0xFFF
            take = min(n, page + 0x1000 - va)
            with open(SO, 'rb') as f:
                f.seek(va)                     # a1 == file offset for this section
                chunk = f.read(take)
            if (page & 0xF000) in (0x0000, 0x1000, 0x2000, 0xF000):
                chunk = bytes(c ^ 0x9E for c in chunk)
            out += chunk
            va += take
            n -= take
        return bytes(out)

    ptrs = {}
    for k in range(0, len(raw), 8):
        v = struct.unpack('<Q', raw[k:k + 8])[0] or rel.get(PTR_TABLE + k, 0)
        ptrs[k // 8] = v

    def name(off):
        if not 0 <= off < STR_SIZE:
            return None
        j = meta.find(b'\x00', STR_OFF + off, STR_OFF + off + 200)
        s = meta[STR_OFF + off:j]
        return s.decode('ascii') if s and all(32 <= c < 127 for c in s) else None

    md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)
    methods = {}
    for i in range(M_COUNT):
        row = meta[M_OFF + i * M_STRIDE:M_OFF + (i + 1) * M_STRIDE]
        n, _td, _pc, _inv, _ret, td = struct.unpack('<6i', row[:24])
        va = ptrs.get(struct.unpack('<i', row[4:8])[0], 0)
        if va:
            methods.setdefault(va, []).append(name(n) or '?')

    # 1. bl-caller census over the whole section (E-0131/E-0133 method)
    code = page_xor(base, size)
    def callers(tgt):
        out = []
        for off in range(0, len(code) - 4, 4):
            w = int.from_bytes(code[off:off + 4], 'little')
            if (w & 0xFC000000) == 0x94000000:
                imm = w & 0x03FFFFFF
                if imm & 0x02000000:
                    imm -= 0x04000000
                if base + off + imm * 4 == tgt:
                    out.append(base + off)
        return out

    print('E-0061 page rule sanity: the section starts at %#x, page offset %#x' % (base, base & 0xFFF))
    for label, tgt in (
            ('BCGSColorGradingSetting.ConstrainKeys', 0x9982f88),
            ('BCGSColorGradingSetting.CalculateShaderUniformData', 0x9983504),
            ('CODPostEffectChain.GetBCGS', 0x9a16714)):
        cs = callers(tgt)
        print('\n%s (%#x): %d bl caller(s)' % (label, tgt, len(cs)))
        for c in cs:
            owner = max(v for v in methods if v <= c)
            print('  %#x  in %#x %s' % (c, owner, methods[owner][0]))

    # 2. the uniform-composition body (E-0131)
    print('\nCalculateShaderUniformData body, calls only:')
    off = 0x9983504 - base
    for ins in md.disasm(code[off:off + 0x170], 0x9983504):
        if ins.mnemonic == 'bl':
            t = int(ins.op_str[1:], 16)
            print('  %#x  bl %#x %s' % (ins.address, t, (methods.get(t) or ['?'])[0]))

    # 3. the DMZ mutation constants (E-0133)
    print('\nDMZ nav constants:')
    for site, word in ((0x591a804, 0xbe9a1cac), (0x591ae24, 0x00000000)):
        print('  %#x writes %#010x = %r'
              % (site, word, struct.unpack('<f', struct.pack('<I', word))[0]))


if __name__ == '__main__':
    main()
