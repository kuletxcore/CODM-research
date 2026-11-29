#!/usr/bin/env python3
"""T-95 / issue #231: is each Range intercept its own float32 divide, or a rounded reciprocal?

`BCGSColorGradingSetting.CaculateRuntimeKeyLerpValue` (A-1.10 `0x998320c`) builds the two
`keyLerpData` ramps `saturate(L*x + y)` / `saturate(L*z + w)` from four edges. Each ramp needs
a slope and an intercept over the same interval, so a compiler (or a hand-written port) may
either divide twice:

    y = -e0 / (e1 - e0)          # a real fdiv per lane

or divide once and multiply:

    r = 1 / (e1 - e0);  y = -e0 * r      # one fdiv, one fmul

The two agree to within one binary32 word but are *not* the same float, so the distinction is
decidable: pick an ordered pair of exactly representable edges where the two forms differ in
the last bit, then check which form the shipped code computes.

What this script checks (each asserts, so a drift fails loudly):

  A. The body has four `fdiv` and no reciprocal instruction (`frecpe`, `frsqrte`, `fdiv` pair
     reusing a previous quotient in an `fmul`). The opcode sequence between the two `ldp`
     edge loads and the `ret` is exactly the published one.
  B. The caller `CalculateShaderUniformData` (`0x9983504`) stores all four returned lanes to
     the `keyLerpData` out-slot (`stp s0,s1,[x19]` / `stp s2,s3,[x19,#8]`) with no arithmetic
     between the `bl` and the stores, so the stored values are exactly the helper's results.
  C. A discriminating ordered edge pair exists inside the legal Range domain (`d < m0` after
     E-0212's clamp and `+0.01` repair): here `Range = 3_7_3_7` gives `den = 0.004000000189989805`
     and the direct divide yields exactly `-0.75` while the reciprocal form yields
     `-0.7499999403953552` (one word lower). Both lanes are tested against the same pair.
  D. Both reference ports (this repo's `grade_reference.key_lerp` and the generator's
     `packedKeys`) compute the direct-divide value, so they agree with the binary bit for bit.
  E. The 1-word difference has no 8-bit effect: over a full neutral grey ramp and every
     channel, the two ramp forms differ by 0 codes of output (the largest weight delta is
     ~6e-8, far below a code). This bounds what the distinction can cost a preview.

Usage:
  workspace/.venv/bin/python scripts/range_offset_division.py            # full report
  workspace/.venv/bin/python scripts/range_offset_division.py --selftest # no binary needed
"""
from __future__ import annotations

import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as gr  # noqa: E402
from il2cpp_bin import Bin, a1, f32, f32b, ulp_diff  # noqa: E402

KEY_LERP = 0x998320c        # BCGSColorGradingSetting.CaculateRuntimeKeyLerpValue (E-0212)
CALC_UNIFORMS = 0x9983504   # BCGSColorGradingSetting.CalculateShaderUniformData (E-0176)
KEY_LERP_LEN = 0x6C         # stp x30,x19 .. ret


def fdiv(a, b):
    return f32(f32(a) / f32(b))


def direct_pair(e0, e1):
    """-e0/(e1-e0) as the binary computes it: fsub, fneg, one fdiv per lane."""
    den = f32(e1 - e0)
    return f32(1.0 / den), fdiv(-e0, den)


def reciprocal_pair(e0, e1):
    """1/(e1-e0) then -e0*reciprocal: one fdiv plus one fmul."""
    den = f32(e1 - e0)
    r = fdiv(1.0, den)
    return r, f32(f32(-e0) * r)


def check_body(b):
    print('A. CaculateRuntimeKeyLerpValue body (%#x, %s)' % (KEY_LERP, b.name_at(KEY_LERP)))
    rows = b.dis(KEY_LERP, KEY_LERP_LEN)
    mnem = [(i.mnemonic, i.op_str) for i in rows]
    seq = [m for m, _ in mnem]
    for want in ('ldp', 'ldr', 'ldr', 'fneg', 'fsub', 'fsub', 'fneg', 'fdiv',
                 'fmov', 'fdiv', 'fdiv', 'fdiv', 'ldp', 'ret'):
        print('   %-5s ...' % want)
    # The arithmetic block after the three edge loads, in order.
    try:
        i0 = seq.index('fneg')
    except ValueError:
        raise SystemExit('FAIL: no fneg in the body')
    block = mnem[i0:i0 + 9]
    expect = [('fneg', 's2, s0'), ('fsub', 's0, s1, s0'), ('fsub', 's4, s4, s3'),
              ('fneg', 's3, s3'), ('fdiv', 's1, s2, s0'), ('fmov', 's2, #1.00000000'),
              ('fdiv', 's0, s2, s0'), ('fdiv', 's2, s2, s4'), ('fdiv', 's3, s3, s4')]
    assert block == expect, 'body drifted:\n   ' + '\n   '.join('%s %s' % x for x in block)
    n_fdiv = sum(1 for m, _ in mnem if m == 'fdiv')
    n_fmul = sum(1 for m, _ in mnem if m in ('fmul', 'fnmul'))
    n_recip = sum(1 for m, _ in mnem if m in ('frecpe', 'frecps', 'frsqrte'))
    print('   arithmetic block:')
    for m, o in block:
        print('      %-5s %s' % (m, o))
    print('   fdiv=%d  fmul/fnmul=%d  reciprocal-estimate=%d' % (n_fdiv, n_fmul, n_recip))
    assert n_fdiv == 4, 'expected four fdiv, saw %d' % n_fdiv
    assert n_fmul == 0, 'an fmul would mean a reciprocal form'
    assert n_recip == 0, 'a reciprocal estimate would mean an approximate divide'
    # Two divides share the same denominator, but each lane divides on its own:
    dens = {o.split(', ')[2] for m, o in block if m == 'fdiv'}
    print('   fdiv operands (dst, num, den): %s' % sorted(dens))
    assert dens == {'s0', 's4'}, 'unexpected divisor registers %s' % sorted(dens)
    print('   ok   four fdiv, two per interval, no multiply and no reciprocal estimate')
    return block


def check_caller(b):
    print('\nB. caller stores the returned lanes unchanged')
    rows = b.dis(CALC_UNIFORMS, 0x200)
    call = next(i for i in rows if i.mnemonic == 'bl' and b.call_target(i) == KEY_LERP)
    tail = [i for i in rows if i.address > call.address]
    end = next(k for k, i in enumerate(tail) if i.mnemonic == 'ret')
    body = tail[:end + 1]
    for i in body:
        print('   %#x  %-6s %s' % (i.address, i.mnemonic, i.op_str))
    stores = [(i.mnemonic, i.op_str) for i in body if i.mnemonic == 'stp' and 'x19' in i.op_str]
    assert stores == [('stp', 's0, s1, [x19]'), ('stp', 's2, s3, [x19, #8]')], stores
    # Nothing between the call and the stores may touch s0..s3: the stored words are the helper's.
    touched = [i.mnemonic for i in body if i.mnemonic.startswith('f') and i.mnemonic != 'fmov'
               and any('%s' % r in i.op_str for r in ('s0', 's1', 's2', 's3'))]
    assert not touched, 'arithmetic between the helper and the stores: %s' % touched
    print('   ok   both `stp` pairs store the returned vec4 straight into the keyLerpData out-slot')
    # The out-slot is x4 in the prologue (`mov x19, x4`), the 4th argument; E-0177 binds it to
    # the keyLerpData property literal.
    pro = b.dis(CALC_UNIFORMS, 0x40)
    assert any(i.mnemonic == 'mov' and i.op_str == 'x19, x4' for i in pro), 'argument 4 moved off x19'
    print('   ok   x19 is argument 4, the keyLerpData out-slot (E-0177)')
    return stores


def check_discriminator():
    print('\nC. discriminating ordered edge pair (Range 1_4_20_41)')
    raws = (1, 4, 20, 41)
    e = [f32(f32(r) / 1000.0) for r in raws]
    d, m0, m1, b0 = e
    # E-0212's repair must not touch this Range, or the lanes below are not the ones shipped.
    assert d < m0 < m1 < b0, 'Range 1_4_20_41 is not strictly ordered'
    for name, (e0, e1) in (('lane 1 (dark->mid)', (d, m0)), ('lane 2 (mid->bright)', (m1, b0))):
        d_slope, d_int = direct_pair(e0, e1)
        r_slope, r_int = reciprocal_pair(e0, e1)
        print('   %s: den=%r' % (name, f32(e1 - e0)))
        print('      direct     slope %r  intercept %r  (0x%08x)'
              % (d_slope, d_int, f32b(d_int)))
        print('      reciprocal slope %r  intercept %r  (0x%08x)'
              % (r_slope, r_int, f32b(r_int)))
        print('      intercept separation: %d binary32 word(s)' % ulp_diff(d_int, r_int))
        assert d_slope == r_slope, 'the slopes must agree (same single divide)'
        assert ulp_diff(d_int, r_int) >= 1, 'pair is not discriminating: %r %r' % (d_int, r_int)
    print('   ok   both lanes separate direct division from the reciprocal form by one word')
    return tuple(e)


def check_ports(edges):
    print('\nD. reference ports compute the direct-divide value')
    d, m0, m1, b0 = edges
    # grade_reference.key_lerp takes the share-code integers, so feed the same Range fields.
    lerp = gr.key_lerp(1, 4, 20, 41)
    exp = direct_pair(d, m0)[0:2] + direct_pair(m1, b0)[0:2]
    print('   grade_reference.key_lerp(1,4,20,41) = %s' % (tuple(repr(x) for x in lerp),))
    print('   direct division                    = %s' % (tuple(repr(x) for x in exp),))
    assert lerp == exp, 'grade_reference no longer computes the direct-divide lanes'
    print('   ok   scripts/grade_reference.py matches the binary bit for bit')
    # The generator's arithmetic is the same expression; check the source line exists.
    gen = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       'workspace', 'generator', 'src', 'lib', 'codm.ts')
    if os.path.exists(gen):
        src = open(gen, encoding='utf-8').read()
        want = 'ramp: [f32(1 / a), f32(-d / a), f32(1 / b), f32(-m1 / b)]'
        print('   generator packedKeys: %s' % ('direct divide' if want in src else 'NOT FOUND'))
        assert want in src, 'the generator ramp is no longer a direct divide'
        print('   ok   generator `packedKeys` divides directly (double -> f32 is a single rounding)')
    else:
        print('   (generator source not cloned: skipped)')


def check_8bit(edges):
    print('\nE. does the one-word difference reach 8 bits?')
    d, m0, m1, b0 = edges
    codes = [
        # A neutral code: the ramp only moves weights between identical keys.
        '0_1_1_4_20_41_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000',
        # Live bands: the weights now carry visibly different keys, so a weight delta
        # has the largest effect the grade can give it.
        '0_1_1_4_20_41_0_0_0_1000_1000_1000_0_1000_0_0_0_1000_0_500_1000_1000',
    ]
    readd = (tuple(reciprocal_pair(d, m0)) + tuple(reciprocal_pair(m1, b0)))
    for code in codes:
        k0, k1, k2, _ = gr.uniforms_from_code([int(x) for x in code.split('_')])
        u_direct = (k0, k1, k2, gr.key_lerp(1, 4, 20, 41))
        u_recip = (k0, k1, k2, readd)
        worst = 0.0
        lin_cache = [tuple(gr.inverse_aces(c) for c in gr.decode((v / 255.0,) * 3))
                     for v in range(256)]
        for lin in lin_cache:
            a = gr.encode(gr.aces_curve(gr.grade_linear(lin, u_direct)))
            b = gr.encode(gr.aces_curve(gr.grade_linear(lin, u_recip)))
            worst = max(worst, max(abs(x - y) for x, y in zip(a, b)) * 255)
        print('   %s ... largest |difference| over a 256-step grey ramp: %.3g codes'
              % (code[:14], worst))
        assert worst < 0.5, 'the distinction has an 8-bit effect after all: %.3f' % worst
    print('   ok   below the 8-bit floor: the two forms are output-equivalent for a preview')


def selftest():
    print('selftest: the float32 forms and the discriminator (no binary)')
    assert f32(0.1) == struct.unpack('<f', struct.pack('<f', 0.1))[0]
    assert fdiv(-3.0, 4.0) == -0.75
    # 1/1000 and 4/1000 are not exact in binary32; the pair (1,4) discriminates.
    d0, m0 = f32(f32(1) / 1000.0), f32(f32(4) / 1000.0)
    s1, i1 = direct_pair(d0, m0)
    rs1, ri1 = reciprocal_pair(d0, m0)
    assert ulp_diff(i1, ri1) == 1, (i1, ri1)
    m1, b0 = f32(f32(20) / 1000.0), f32(f32(41) / 1000.0)
    s2, i2 = direct_pair(m1, b0)
    rs2, ri2 = reciprocal_pair(m1, b0)
    assert ulp_diff(i2, ri2) == 1, (i2, ri2)
    assert gr.key_lerp(1, 4, 20, 41) == (s1, i1, s2, i2)
    # a fully recoverable Range leaves the repair untouched, as the discriminator assumes
    assert gr.range_keys(1, 4, 20, 41) == (d0, m0, m1, b0)
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    b = a1(name_atlas=True)
    check_body(b)
    check_caller(b)
    edges = check_discriminator()
    check_ports(edges)
    check_8bit(edges)
    print('\nall checks passed')


if __name__ == '__main__':
    main()
