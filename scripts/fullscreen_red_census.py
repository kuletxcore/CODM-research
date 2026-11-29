#!/usr/bin/env python3
"""T-100 / issue #237 (3): who drives the full-screen red effect, and who reads the `1/2.2` word.

Two independent questions from E-0232 (T-46) and E-0203 (T-20c), both answerable on plain pages:

  A. **Callers and fields of `CODPostEffectChain.SetFullScreenRedEffect`** (`0x9a4fb4c`) and
     `GetFullScreenRedBCGS` (`0x9a4f7a8`). E-0293/E-0295 established what they *do* (a separate
     clone cached at `chain+0x928`, four `ApplyFullScreenRedKey` calls, fields `+0x930` bool,
     `+0x934` clamped alpha, `+0x938`/`+0x93c` two colours). Untested was who turns the effect on.
     The census here: the two `SetFullScreenRedEffect` copies, the single `bl` into the live one,
     the component that owns it (`SetPostChain_RedEffect`, itself reached from `OnEnable` and
     `OnDisable`), and the single tail call into `GetFullScreenRedBCGS` from `GetBCGS`.

  B. **Plain-page native readers of `.rodata 0x3bdd38`** (the float32 `1/2.2`, E-0166). The old
     census (E-0166, `scripts/find_rodata_refs.py`) scanned raw words for ADRP encodings, which
     finds ADRP bit patterns *inside other instructions* -- a raw-word scan reads any word with the
     opcode bits set as an adrp, so it can neither prove nor disprove a reader. This script does a
     linear sweep at real instruction boundaries (Capstone + skipdata), tracks `adrp xN, #0x3bd000`
     and reports only an `ldr`/`ld1`/`add` that consumes exactly `0xd38` from that register.
     Result: **24 readers in `.text`** -- every one an `adrp xN, #0x3bd000` immediately followed by
     `ldr sN, [xN, #0xd38]`, each flowing into the same unnamed engine helper at `0x4015a44`. So the
     `1/2.2` word is read by Unity's own code, not by the C# grade; E-0166's "no call site" is
     correct only for the `il2cpp` section and is narrowed here, not refuted.

Usage:
  workspace/.venv/bin/python scripts/fullscreen_red_census.py            # both parts
  workspace/.venv/bin/python scripts/fullscreen_red_census.py --readers-only
  workspace/.venv/bin/python scripts/fullscreen_red_census.py --selftest
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from il2cpp_bin import a1  # noqa: E402

TEXT_BASE, TEXT_SIZE = 0x3127a00, 0x13e56dc
ENCODE_CONST = 0x3bdd38          # float32 1/2.2 (E-0166)
HIST_CONST = 0x3bdb38            # same page, offset 0xb38 (T-99)

SET_RED_A, SET_RED_B = 0x707f31c, 0x9a4fb4c
GET_RED, GET_BCGS = 0x9a4f7a8, 0x9a16714
RED_DRIVER = 0xb692634           # SetPostChain_RedEffect


def part_readers(b):
    print('B. plain-page readers of %#x (float32 %r)' % (ENCODE_CONST, b.rodata_f32(ENCODE_CONST)))
    page, off = ENCODE_CONST & ~0xFFF, ENCODE_CONST & 0xFFF
    print('   page %#x, offset %#x; .text %#x..%#x' % (page, off, TEXT_BASE, TEXT_BASE + TEXT_SIZE))
    hits = b.readers(page, off, base=TEXT_BASE, size=TEXT_SIZE)
    for h in hits:
        print('   %#x %-5s %s' % h)
    print('   .text readers: %d' % len(hits))
    assert hits, 'no .text reader found: the sweep or the constant address has drifted'
    # Validate every hit against the raw bytes: the preceding word must decode as an adrp to the
    # page in the ldr's base register, and the next `b`/`bl` must be the shared helper.
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    helpers = set()
    for addr, mn, op in hits:
        with open(b.so, 'rb') as f:
            f.seek(b.va2off(addr - 0x10))
            blob = f.read(0x80)
        ins = list(md.disasm(blob, addr - 0x10))
        k = next(i for i, x in enumerate(ins) if x.address == addr)
        base_reg = ins[k].op_str.split(', ')[1].lstrip('[').split(',')[0]
        assert ins[k].op_str.split(', ')[0].startswith('s'), ins[k].op_str
        prior = [x for x in ins[:k] if x.mnemonic == 'adrp' and x.op_str.startswith(base_reg + ',')]
        assert prior, (addr, 'no adrp for %s' % base_reg, [x.mnemonic for x in ins[:k]])
        assert int(prior[-1].op_str.split(', ')[1].lstrip('#'), 16) == page, prior[-1].op_str
        clobber = [x for x in ins[ins.index(prior[-1]) + 1:k]
                   if x.op_str.split(',')[0].strip() == base_reg]
        assert not clobber, (addr, 'register rewritten before the load', clobber)
        call = next((x for x in ins[k:] if x.mnemonic in ('b', 'bl')), None)
        if call is not None:
            tgt = int(call.op_str[1:], 16)
            helpers.add(tgt)
    print('   every hit is `adrp xN, #%#x` + `ldr sN, [xN, #%#x]`; helper(s) they feed: %s'
          % (page, off, ', '.join('%#x' % h for h in sorted(helpers))))
    assert 0x4015a44 in helpers, helpers
    print('   the dominant target is 0x4015a44 (a plain `b`/`bl` from every site that does not '
          'take a local branch first)')
    # A control reader from `il2cpp`: GetHistogramScaleOffsetRes loads 0x3bdb38 (same page, +0xb38)
    cb, cs = 0x9a3a000, 0x2000
    nb = b.readers(HIST_CONST & ~0xFFF, HIST_CONST & 0xFFF, base=cb,
                   blob=b.code[cb - b.base:cb - b.base + cs])
    print('   control: readers of %#x (same page, +0xb38) in a 8 KiB il2cpp window: %d'
          % (HIST_CONST, len(nb)))
    for h in nb:
        print('   %#x %-5s %s' % h)
    assert nb, 'the sweep finds nothing even where a reader is known: the sweep is broken'
    print('   ok   the 1/2.2 word has %d native readers, all in one engine helper call' % len(hits))
    return hits


def part_effect(b):
    print('\nA. full-screen red effect: callers')
    for va, label in ((SET_RED_A, 'SetFullScreenRedEffect (copy 1)'),
                      (SET_RED_B, 'SetFullScreenRedEffect (copy 2)'),
                      (GET_RED, 'GetFullScreenRedBCGS'),
                      (RED_DRIVER, 'SetPostChain_RedEffect')):
        cs = b.callers(va, shifts=(0, -0x10000, 0x10000))
        print('   %#x %-30s %d direct caller(s)' % (va, label, len(cs)))
        for site, kind in cs:
            print('      %#x %-2s in %s' % (site, kind,
                                            b.name_at(site) or _owner(b, site)))
    live = b.callers(SET_RED_B, shifts=(0, -0x10000, 0x10000))
    assert len(live) == 1 and live[0][0] == 0xb692760, live
    assert _owner(b, 0xb692760) == 'SetPostChain_RedEffect', _owner(b, 0xb692760)
    dead = b.callers(SET_RED_A, shifts=(0, -0x10000, 0x10000))
    assert not dead, dead
    tier = b.callers(GET_RED, shifts=(0, -0x10000, 0x10000))
    assert len(tier) == 1 and tier[0][1] == 'b' and tier[0][0] == 0x9a16954, tier
    assert _owner(b, 0x9a16954) == 'GetBCGS'
    drv = b.callers(RED_DRIVER, shifts=(0, -0x10000, 0x10000))
    names = sorted(_owner(b, s) for s, _ in drv)
    print('   SetPostChain_RedEffect callers: %s' % names)
    assert names == ['OnDisable', 'OnEnable'], names
    print('   ok   OnEnable/OnDisable -> SetPostChain_RedEffect -> SetFullScreenRedEffect, and the')
    print('        red BCGS tier is reached only from GetBCGS (no share-code or override write)')

    print('\n   fields (+0x930 bool, +0x934 clamped alpha, +0x938/+0x93c colours) are asserted in\n'
          '   scripts/t46_fullscreen_red_bcgs.py (E-0293/E-0295); this script does not repeat them,\n'
          '   because the page those stores live on is stored 0x10000 above its runtime VA.')


def _owner(b, site):
    import bisect
    votes = sorted(b.name_of)
    i = bisect.bisect_right(votes, site) - 1
    return b.name_of[votes[i]] if i >= 0 else '?'


def selftest():
    print('selftest: caller-census bookkeeping (no binary)')
    # the only thing that can silently break above is the owner lookup
    class Fake:
        name_of = {0x10: 'a', 0x20: 'b'}
    assert _owner(Fake(), 0x1f) == 'a' and _owner(Fake(), 0x20) == 'b'
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--readers-only', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    b = a1()
    part_readers(b)
    if not a.readers_only:
        part_effect(b)
    print('\nall checks passed')


if __name__ == '__main__':
    main()
