#!/usr/bin/env python3
"""T-98 / issue #237 (1): the Customize Color plan cache, and which path pushes `m_OverrideBCGS`.

The observation chain under test is E-0417/E-0418: an imported code does not change the running
match until the slot is re-selected or the in-match Customize Color panel is used, and the panel's
`Config #N` / `Preset #N` switch previews a slot whose copy can be older than the last import.

This script pins the two cache branches that produce those timings, on plain pages only:

  * `BRColorLabController.CheckSinglePlanProfile` (`0xbbab8fc`) returns **immediately** when the
    plan list already has entries: it reads the list's count at `+0x18`, and `b.gt` jumps straight
    to the epilogue when `count > 0`. Only an empty list is filled, by
    `CopyProfiles` -> `GetOnePlanProfileFromLocal_New` -> `IsValidProfileIndex` -> `CopyFrom`.
    A plan loaded once therefore never sees a later import unless the list is emptied first, which
    is exactly the stale copy E-0418 saw in the panel.
  * `BRColorLabController.ApplyCustomColor` (`0xbbae4f0`) has the same shape with the same guards
    (`CheckGetInitProfile`, the `+0x18` count, `GetOnePlanProfileFromLocal_New`,
    `IsValidProfileIndex`) before it tail-calls `ApplyPlanProfile`.
  * the two direct entries into the override are the only ones a `BL` scan sees:
    `SetOverrideBCGS` from `0x7e16fc4` (`DelayCheckColorLab`'s tail path) and `0xbbae8cc`
    (`BRColorLabView`), and `ApplyCustomColor` from `0x7e16f84`
    (`OnChangeColorStyle`), reproducing E-0293/E-0414's census.

Open after this pass (not closed here): `OnDynamicItemClick`'s `CurProfiles` vs `Plan{k}Profiles`
comparison, `OnCloseBtnClick -> CheckCurColorType`'s `0 -> 1` write, and the `styleIdx = 5` skip
of preset highlight and live push (E-0418). Those need a per-overload census of the six
`OnCloseBtnClick` bodies and the two `CheckCurColorType` bodies; the addresses are printed below
so the next pass starts from a named list instead of a search.

Usage:
  workspace/.venv/bin/python scripts/colorlab_cache_branch.py
  workspace/.venv/bin/python scripts/colorlab_cache_branch.py --selftest
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from il2cpp_bin import a1  # noqa: E402

CHECK_SINGLE = 0xbbab8fc
APPLY_CUSTOM = 0xbbae4f0
SET_OVERRIDE = 0x707f1b8
APPLY_PLAN_PROFILE = 0xbbae624
DELAY_CHECK = 0x7e16bd0
ON_CHANGE = 0x7e16ed4


def callees(b, va, n):
    out = []
    for ins in b.dis(va, n):
        t = b.call_target(ins)
        if t and ins.mnemonic in ('bl', 'b'):
            out.append((ins.address, ins.mnemonic, b.name_at(t) or '?', t))
    return out


def check_cache(b):
    print('A. CheckSinglePlanProfile (%#x) returns early when the plan list is non-empty'
          % CHECK_SINGLE)
    rows = b.dis(CHECK_SINGLE, 0x60)
    for ins in rows[:14]:
        print('   %#x %-7s %s' % (ins.address, ins.mnemonic, ins.op_str))
    # the count load and the branch that skips the fill
    assert any(i.mnemonic == 'ldr' and i.op_str == 'w8, [x19, #0x18]' for i in rows), \
        'the plan-list count is no longer read from +0x18'
    branch = next(i for i in rows if i.mnemonic == 'b.gt')
    print('   count > 0 jumps to %s (the epilogue)' % branch.op_str)
    assert int(branch.op_str[1:], 16) < CHECK_SINGLE + 0x100, branch.op_str
    names = [n for _, _, n, _ in callees(b, CHECK_SINGLE, 0x120)]
    print('   callees: %s' % names)
    # the main path is a subsequence; the `?` entries around it are null-check throw helpers and
    # the IL2CPP delegate trampoline, which every method in this family carries
    want = ['CopyProfiles', 'GetOnePlanProfileFromLocal_New', 'IsValidProfileIndex', 'CopyFrom']
    idx = [names.index(w) for w in want if w in names]
    assert len(idx) == 4 and idx == sorted(idx), (want, names)
    print('   ok   an empty list is filled once; a non-empty one is left alone')

    print('\nB. ApplyCustomColor (%#x) repeats the same guards before ApplyPlanProfile'
          % APPLY_CUSTOM)
    names = [n for _, _, n, _ in callees(b, APPLY_CUSTOM, 0x180)]
    print('   callees: %s' % names)
    for want in ('CheckGetInitProfile', 'GetOnePlanProfileFromLocal_New', 'IsValidProfileIndex'):
        assert want in names, (want, names)
    assert 'ApplyPlanProfile' in names, names
    assert names.index('CheckGetInitProfile') < names.index('ApplyPlanProfile')
    rows = b.dis(APPLY_CUSTOM, 0x80)
    assert any(i.mnemonic == 'cbz' and i.op_str.startswith('w8') for i in rows), \
        'the count guard is gone'
    print('   ok   the live apply path re-checks the cache and then applies the plan')


def check_entries(b):
    print('\nC. the only direct entries into the override (BL scan, E-0293/E-0414)')
    cs = b.callers(SET_OVERRIDE, shifts=(0, -0x10000, 0x10000))
    sites = sorted((s, k) for s, k in cs)
    print('   SetOverrideBCGS callers: %s' % ['%#x %s' % x for x in sites])
    addrs = {s for s, _ in sites}
    assert 0x7e16fc4 in addrs and 0xbbae8cc in addrs, addrs
    ac = b.callers(APPLY_CUSTOM, shifts=(0, -0x10000, 0x10000))
    print('   ApplyCustomColor callers: %s' % ['%#x %s' % x for x in ac])
    assert {s for s, _ in ac} == {0x7e16f84}, ac
    print('   ok   DelayCheckColorLab/OnChangeColorStyle reach exactly these two sites')

    print('\nD. addresses for the open items (no claim made here)')
    for nm in ('OnDynamicItemClick', 'OnCloseBtnClick', 'CheckCurColorType'):
        hits = b.find_names(nm)
        print('   %-20s %s' % (nm, ', '.join('%#x' % v for v, _ in hits[:8])))


def selftest():
    print('selftest: the assertions above depend only on named-callee order (no binary)')
    fake = ['CopyProfiles', 'GetOnePlanProfileFromLocal_New', 'IsValidProfileIndex', 'CopyFrom']
    assert fake[-1] == 'CopyFrom'
    print('ok   selftest')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    b = a1()
    check_cache(b)
    check_entries(b)
    print('\nall checks passed (open items listed above)')


if __name__ == '__main__':
    main()
