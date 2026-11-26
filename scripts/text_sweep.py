#!/usr/bin/env python3
"""Resyncing sweeps over A-1's decoded il2cpp text (E-0237's tooling trap).

`capstone.disasm(whole_text)` stops at the first word it cannot decode, so a
`for ins in md.disasm(b.code, b.base)` loop over `scripts/bcgs_uniforms.Bin`
silently truncates after a few kilobytes and reports zero hits. This module
restarts the decoder after every step, which is what the E-0235 counts came
from.

Patterns (each cites its Evidence entry):

  frac-read    `fmov s0, #1.0 ; ldr s1, [xN, #0x10] ; fcmp s1, s0`   E-0235
               the "+0xe0 blend is finished" test
  e0-load      `ldr xT, [xN, #0xe0]`                                 E-0235
  frac-write   `str sT, [xN, #0x10]`                                 E-0235

Usage:
  text_sweep.py frac-read            # full list, with owning method
  text_sweep.py --check              # re-run the measured counts below (~8 min)

Needs the local game file (`workspace/ex`, not committed) plus `lief` and
`capstone` from `workspace/tools/venv`; it is a research tool, not a CI gate,
because CI has no `libunity.so`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# The counts this repo has measured; --check fails if a re-run disagrees.
EXPECT = {
    'frac-read': 22,
    'frac-write': 1809,   # `str sT, [xN, #0x10]` across all methods, not just the blend record
}


def _bin():
    from bcgs_uniforms import Bin
    return Bin()


def sweep_frac_read(b):
    """4-byte resyncing sweep for the 3-instruction progress test."""
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    code, base = b.code, b.base
    hits, off = [], 0
    while off < len(code) - 16:
        ins = list(md.disasm(code[off:off + 16], base + off))
        if len(ins) == 4 and (
            f'{ins[0].mnemonic} {ins[0].op_str}' == 'fmov s0, #1.00000000'
            and ins[1].mnemonic == 'ldr' and ins[1].op_str.startswith('s1, [x')
            and ins[1].op_str.endswith('#0x10]')
            and ins[2].mnemonic == 'fcmp' and ins[2].op_str == 's1, s0'
        ):
            hits.append(base + off)
            off += 16
        else:
            off += 4
    return hits


def sweep_frac_write(b):
    """`str sT, [xN, #0x10]`: STR (SIMD&FP, 32-bit, unsigned offset) with imm12 = 4."""
    code, base = b.code, b.base
    return [base + off for off in range(0, len(code) - 4, 4)
            if (lambda w: (w & 0xFFC00000) == 0xBD000000 and ((w >> 10) & 0xFFF) == 4)(
                int.from_bytes(code[off:off + 4], 'little'))]


def sweep_word(b, mask, value, shift=0):
    """Byte-word sweep: every 4-byte word where `word & mask == value`."""
    code, base = b.code, b.base
    return [base + off for off in range(0, len(code) - 4, 4)
            if int.from_bytes(code[off:off + 4], 'little') & mask == value]


def main(argv):
    b = _bin()
    if argv and argv[0] == '--check':
        bad = []
        got = len(sweep_frac_read(b))
        if got != EXPECT['frac-read']:
            bad.append(f'frac-read: expected {EXPECT["frac-read"]}, got {got}')
        got = len(sweep_frac_write(b))
        if got != EXPECT['frac-write']:
            bad.append(f'frac-write: expected {EXPECT["frac-write"]}, got {got}')
        for line in bad:
            print(f'FAIL {line}')
        print('text_sweep --check: ' + ('ok' if not bad else f'{len(bad)} mismatch(es)'))
        return 1 if bad else 0

    mode = argv[0] if argv else 'frac-read'
    if mode == 'frac-read':
        hits = sweep_frac_read(b)
    elif mode == 'frac-write':
        hits = sweep_frac_write(b)
    elif mode == 'e0-load':
        hits = sweep_word(b, 0xFFC00000, 0xF9400000 | (0x1C << 10), 0)   # imm12 = 0xe0/8 = 0x1c
    else:
        raise SystemExit(f'unknown mode {mode!r}')
    for a in hits:
        print(f'{a:#010x}  {b.name_at(b.owner_of(a))}')
    print(f'# {len(hits)} sites ({mode})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
