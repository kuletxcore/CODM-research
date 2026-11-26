#!/usr/bin/env python3
"""Closed form of the BCGS colour key, and what the Simple group really controls (E-0238 to E-0244).

No game bytes are read: every constant and formula here is transcribed from an Evidence.md entry, so
this script is a model, not a measurement (AGENTS.md rule 8). It exists to make the consequences of
the published code reproducible and to give Filter Lab's worksheet numbers to test:

  * key = W(dark) + [W(mid) - W(dark)]*w1 + [W(bright) - W(mid)]*w2, with W(x) = WB * M * x and M the
    Simple-group product (E-0176, E-0178), so the four uniforms are  key = D + w1*d1 + w2*d2  with
    D, d1, d2 constant vectors that do not depend on the pixel.
  * the shader's `rgb*k.w - (L*k.w - L)` is exactly `lerp(L, rgb, k.w)`, then `k.rgb *` (E-0050), so the
    displayed grade per pixel is  out_i = k_i * ((1 - z)*L + z*px_i)  with  z = k.w, i.e. a blend of
    "the pixel tinted" (z = 1) and "a grey of the pixel's luma tinted" (z = 0).
  * z = k.w = (Simple.sat - 1) + w1*(Mid.sat - Dark.sat) + w2*(Bright.sat - Mid.sat) (E-0176, E-0178):
    the Simple group's saturation field is the only frame-wide chroma control, the three bands can only
    vary it with luma, and Simple.sat = 0 makes every pixel monochrome (E-0240).

Usage:
  python3 scripts/color_key_fold.py            # tables and worked codes
  python3 scripts/color_key_fold.py --selftest # assertions only

Share-code order is E-0152/E-0180: 0 ProfileIdx, 1 value flag, 2-5 Range0..3, then four
hue_tint_brightness_saturation groups (Simple, Shadows, Midtones, Highlights) in E-0044's raw units.
"""

import colorsys
import sys

# --- E-0044: panel raw values -> ColorKey fields ---------------------------------------------------
# hue H = raw/1000 turn, tint S = raw/1000, brightness = raw/1000 (0.5 neutral), saturation = raw/1000
# (1.0 neutral).  E-0046 SetParam: colour = Color.HSVToRGB(H, S, 1); runtime value =
# (1+bri)*colour*L601(colour) for a band, and for Simple the same colour multiply with 1+bri.
def hsv_to_rgb_hdr(h, s, v):
    """Unity Color.HSVToRGB(H, S, V) with hdr = true; H wraps in [0,1) (E-0157, E-0160)."""
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


def color_key(hue, tint, bri, sat):
    h, s = (hue % 1000) / 1000.0, tint / 1000.0
    c = hsv_to_rgb_hdr(h, s, 1.0)                                  # E-0243: V is 1 in every path
    l601 = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]              # E-0046
    return {'rgb': c, 'luma': l601, 'bri': bri / 1000.0, 'sat': sat / 1000.0}


# --- E-0172 / E-0209 / E-0178: white point and Simple fold ----------------------------------------
# 6500 K is not neutral after luma normalisation (E-0209): WB = WB_NATIVE / L601(WB_NATIVE), and it
# normalises to (1,1,1) exactly when the white balance is off.
WB_6500 = (1.0365, 0.9778, 1.0187)
WB_OFF = (1.0, 1.0, 1.0)


def wb_factor(wb):
    l = 0.299 * wb[0] + 0.587 * wb[1] + 0.114 * wb[2]
    return [wb[i] / l for i in range(3)]


def uniforms(code, wb=WB_6500):
    """key0, key1Delta, key2Delta, keyLerp exactly as E-0176/E-0212 build them, plus the Simple key."""
    v = [int(x) for x in code.split('_')]
    assert len(v) == 22, 'a share code is 22 integers'
    grp = {'Simple': v[6:10], 'Shadows': v[10:14], 'Midtones': v[14:18], 'Highlights': v[18:22]}
    keys = {g: color_key(*grp[g]) for g in grp}

    # E-0178: Simple is one frame-wide factor, folded into each band identically.
    m = keys['Simple']
    mcol = [m['rgb'][i] * (1.0 + m['bri']) * wb_factor(wb)[i] for i in range(3)]

    def W(k):                        # E-0178, band form: W(x).rgb = x.rgb*x.L601*mcol, .w = x.sat+m.sat-1
        return [k['rgb'][i] * k['luma'] * mcol[i] for i in range(3)] + [k['sat'] + m['sat'] - 1.0]

    d, mi, b = W(keys['Shadows']), W(keys['Midtones']), W(keys['Highlights'])
    key0 = d
    key1d = [mi[i] - d[i] for i in range(4)]
    key2d = [b[i] - mi[i] for i in range(4)]

    # E-0212: R0..R3 -> dark.max, mid.min, mid.max, bright.min, then keyLerp = (x, y, z, w).
    R = [min(max(x / 1000.0, 0.0), 5.0) for x in v[2:6]]
    dmax, m0, m1, b0 = R
    if not dmax < m0:
        m0 = dmax + 0.01
    if not m0 < m1:
        m1 = m0 + 0.01
    if not m1 < b0:
        b0 = m1 + 0.01
    lerp = (1.0 / (m0 - dmax), -dmax / (m0 - dmax), 1.0 / (b0 - m1), -m1 / (b0 - m1))
    return key0, key1d, key2d, lerp, keys


def sat(x):
    return 0.0 if x < 0 else (1.0 if x > 1 else x)


def key_at(uni, L):
    """The per-pixel key vector k for a pixel of scene-linear Rec.709 luma L (E-0050)."""
    key0, key1d, key2d, lerp, _ = uni
    t1, t2 = sat(L * lerp[0] + lerp[1]), sat(L * lerp[2] + lerp[3])
    return [key0[i] + key1d[i] * t1 + key2d[i] * t2 for i in range(4)]


def grade(rgb, uni, exposure=1.0):
    """E-0050/E-0168: the Uber grade block on a scene-linear pixel, before ACES and the gamma encode."""
    L = 0.2126 * rgb[0] + 0.7154 * rgb[1] + 0.0721 * rgb[2]
    k = key_at(uni, L)
    z = k[3]
    return [max(exposure * k[i] * ((1.0 - z) * L + z * rgb[i]), 1e-4) for i in range(3)]


NEUTRAL = '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000'
RUST = '3_1_45_145_308_408_128_87_579_1000_500_172_353_1159_0_0_0_1000_0_0_0_1000'
CRASH = '3_1_0_100_1000_1100_125_338_583_957_180_251_-188_1575_125_9_0_1000_0_0_0_1000'


def with_fields(code, **kv):
    """Return the code with group fields replaced; Keys are e.g. simple_sat=0, mid_tint=1000."""
    v = [int(x) for x in code.split('_')]
    idx = {'F': 0, 'simple': 6, 'dark': 10, 'mid': 14, 'bright': 18}
    sub = {'hue': 0, 'tint': 1, 'bri': 2, 'sat': 3}
    for k, val in kv.items():
        g, f = k.split('_')
        v[idx[g] + sub[f]] = val
    return '_'.join(map(str, v))


def show():
    print('E-0238  the four uniforms are D + w1*d1 + w2*d2 with constant D, d1, d2 (worked codes)')
    for name, code in (('neutral', NEUTRAL), ('Rust (E-0194)', RUST), ('Crash (E-0195)', CRASH)):
        k0, k1, k2, l, keys = uniforms(code)
        L = 0.5
        k = key_at((k0, k1, k2, l, keys), L)
        print('   %-14s key0   = %s' % (name, [round(x, 4) for x in k0]))
        print('   %-14s key1D  = %s   key.w at a midtone = %.3f'
              % ('', [round(x, 4) for x in k1], k[3]))
        print('   %-14s key2D  = %s' % ('', [round(x, 4) for x in k2]))
        print('   %-14s keyLerp= %s' % ('', [round(x, 4) for x in l]))

    print('\nE-0240  Simple.sat is the frame-wide chroma control: key.w = (Simple.sat - 1) + bands')
    for s in (0, 250, 500, 750, 1000, 1500, 2000):
        uni = uniforms(with_fields(NEUTRAL, simple_sat=s))
        print('   Simple.sat=%4d -> key.w = %5.3f everywhere (neutral bands); '
              'a pixel of chroma 0.4 keeps %+5.1f%%'
              % (s, key_at(uni, 0.5)[3], 100 * (key_at(uni, 0.5)[3] - 1)))

    print('\nE-0241  key.w = 0 discards the pixel: two colours of equal luma come out identical')
    code = with_fields(NEUTRAL, simple_sat=0)
    for px in ((0.60, 0.30, 0.10), (0.3494, 0.3494, 0.3494), (0.05, 0.30, 0.10)):
        out = grade(px, uniforms(code))
        L = 0.2126 * px[0] + 0.7154 * px[1] + 0.0721 * px[2]
        print('   %s (L=%.3f) -> %s' % (px, L, [round(x, 4) for x in out]))

    print('\nE-0242  a band tint is a per-channel multiply: it tints greys and crushes the complement')
    for hue, tint in ((0, 1000), (0, 500), (500, 1000)):
        code = with_fields(NEUTRAL, mid_hue=hue, mid_tint=tint)
        out = grade((0.5, 0.5, 0.5), uniforms(code))
        k = key_at(uniforms(code), 0.5)
        print('   Midtones hue %3d tint %4d -> k.rgb = %s -> grey 0.50 becomes %s'
              % (hue, tint, [round(x, 4) for x in k[:3]], [round(x, 4) for x in out]))

    print('\nE-0243  the workhorse identity: out = z*(k*px) + (1-z)*(k*L), and out = k*px at z = 1')
    uni = uniforms(RUST)
    for px in ((0.8, 0.3, 0.2), (0.2, 0.5, 0.9)):
        L = 0.2126 * px[0] + 0.7154 * px[1] + 0.0721 * px[2]
        k = key_at(uni, L)
        z = k[3]
        a = [k[i] * ((1 - z) * L + z * px[i]) for i in range(3)]
        b = [z * k[i] * px[i] + (1 - z) * k[i] * L for i in range(3)]
        print('   px %s -> formula %s, blend %s' % ([round(x, 3) for x in px],
                                                    [round(x, 4) for x in a],
                                                    [round(x, 4) for x in b]))

    print('\nE-0244  Simple hue/tint is a frame-wide colour multiply: it scales flat patches uniformly')
    for hue, tint in ((0, 0), (45, 1000), (180, 1000), (500, 500)):
        uni = uniforms(with_fields(NEUTRAL, simple_hue=hue, simple_tint=tint), WB_OFF)
        lo, hi = grade((0.1, 0.1, 0.1), uni), grade((0.6, 0.6, 0.6), uni)
        print('   Simple hue %3d tint %4d -> 0.10 -> %s, 0.60 -> %s (ratios %s / 6)'
              % (hue, tint, [round(x, 4) for x in lo], [round(x, 4) for x in hi],
                 [round(hi[i] / lo[i], 3) for i in range(3)]))


def selftest():
    ok = []

    def chk(name, cond):
        ok.append((name, bool(cond)))

    def close(a, b, tol=1e-6):
        return all(abs(x - y) <= tol for x, y in zip(a, b))

    # 1. the neutral code is an identity once the white point is off
    for px in ((0.1, 0.1, 0.1), (0.5, 0.5, 0.5), (0.7, 0.2, 0.4)):
        chk('neutral code, wb off: %s stays put' % (px,), close(grade(px, uniforms(NEUTRAL, WB_OFF)), px))

    # 2. neutral: key.w == 1 and key.rgb == 1 at every luma
    uni = uniforms(NEUTRAL, WB_OFF)
    chk('neutral: k == (1,1,1,1) at every luma',
        all(close(key_at(uni, L), (1, 1, 1, 1)) for L in (0.0, 0.25, 0.5, 0.75, 1.0)))

    # 3. Simple.sat sets key.w, and it is the only frame-wide term
    for s in (0, 250, 500, 1000, 1500, 2000):
        uni = uniforms(with_fields(NEUTRAL, simple_sat=s))
        chk('Simple.sat=%d -> key.w = %.3f at every luma' % (s, s / 1000.0),
            all(abs(key_at(uni, L)[3] - s / 1000.0) < 1e-9 for L in (0.0, 0.5, 1.0)))

    # 4. with every group at the neutral saturation, Simple.sat = 0 pins key.w to 0: the pixel's own
    #    chroma is discarded and two colours of equal luma come out identical
    code = with_fields(NEUTRAL, simple_sat=0)
    uni = uniforms(code, WB_OFF)
    chk('Simple.sat=0, neutral bands: key.w == 0 at every luma',
        all(key_at(uni, L)[3] == 0.0 for L in (0.0, 0.5, 1.0)))
    a = (0.60, 0.30, 0.10)
    w = (0.2126, 0.7154, 0.0721)                           # the shader's own luma weights
    L = sum(w[i] * a[i] for i in range(3))
    b = (L, L, L)                                          # same luma, no chroma
    chk('key.w = 0: iso-luma colours collapse to one colour (%s vs %s)'
        % ([round(x, 4) for x in grade(a, uni)], [round(x, 4) for x in grade(b, uni)]),
        close(grade(a, uni), grade(b, uni), 1e-4))

    # 4b. a band can still put chroma back: its saturation moves key.w with luma, and its colour multiply
    #     tints whatever it covers
    code = with_fields(NEUTRAL, simple_sat=0, mid_hue=333, mid_tint=1000, mid_sat=2000)
    out = grade((0.5, 0.5, 0.5), uniforms(code))
    chk('Simple.sat=0 with a saturated Midtones band still tints a midtone: %s' % [round(x, 4) for x in out],
        max(out) - min(out) > 1e-3)

    # 5. a band saturation of 1000 leaves z at the Simple value; bands only move it with luma
    code = with_fields(NEUTRAL, mid_sat=0, dark_sat=1000, bright_sat=2000)
    uni = uniforms(code)
    ws = [key_at(uni, L)[3] for L in (0.0, 0.5, 1.0)]
    chk('band saturations vary key.w with luma only: %s' % [round(w, 3) for w in ws],
        ws[0] >= ws[1] >= ws[2] and abs(ws[0] - ws[2]) > 0.5)

    # 6. Simple brightness is a straight multiplier before the tone curve
    for raw in (0, 500, 1000, 2000):
        uni = uniforms(with_fields(NEUTRAL, simple_bri=raw), WB_OFF)
        out = grade((0.3, 0.3, 0.3), uni)
        chk('Simple.bri raw=%4d -> x%.1f on a flat 0.30' % (raw, 1 + raw / 1000.0),
            abs(out[0] - 0.3 * (1 + raw / 1000.0)) < 1e-6)

    # 7. Simple hue/tint is a frame-wide per-channel multiply (a colour multiply), not a chroma control
    for hue, tint in ((0, 0), (45, 1000), (500, 500), (333, 1000)):
        uni = uniforms(with_fields(NEUTRAL, simple_hue=hue, simple_tint=tint), WB_OFF)
        k = key_at(uni, 0.3)
        out = grade((0.3, 0.3, 0.3), uni)
        chk('Simple hue %d tint %d multiplies a grey by k.rgb' % (hue, tint),
            close(out, [max(k[i] * 0.3, 1e-4) for i in range(3)]))

    # 8. out = z*(k*px) + (1-z)*(k*L) for arbitrary pixels
    uni = uniforms(RUST)
    for px in ((0.8, 0.3, 0.2), (0.2, 0.5, 0.9), (0.5, 0.5, 0.5)):
        L = 0.2126 * px[0] + 0.7154 * px[1] + 0.0721 * px[2]
        k = key_at(uni, L)
        z = k[3]
        chk('blend identity on %s' % (px,),
            close(grade(px, uni), [z * k[i] * px[i] + (1 - z) * k[i] * L for i in range(3)], 1e-9))

    # 9. a saturated band tint cannot lift luminance: L601 of the swatch caps the gain
    code = with_fields(NEUTRAL, mid_hue=0, mid_tint=1000)
    out = grade((0.5, 0.5, 0.5), uniforms(code))
    chk('pure-red Midtones tint on a grey keeps only the red channel: %s' % [round(x, 4) for x in out],
        out[0] > 0.1 and out[1] < 1e-3 and out[2] < 1e-3)

    # 10. the shipped white point is not an identity: it cools a grey by ~2% green / +4% red
    on = grade((0.5, 0.5, 0.5), uniforms(NEUTRAL))
    chk('6500 K moves a grey: %s' % [round(x, 4) for x in on],
        on[0] / on[1] > 1.04 and on[2] / on[1] > 1.03)

    # 11. the Range repair: equal neighbours get a 0.01 gap, so keyLerp is finite
    uni = uniforms(NEUTRAL.replace('30_300_1000_1500', '300_300_1000_1500'))
    chk('R0 == R1 repaired to a 0.01 gap: keyLerp = %s' % [round(x, 2) for x in uni[3]],
        abs(uni[3][0] - 100.0) < 1e-6)

    bad = [n for n, v in ok if not v]
    for n, v in ok:
        print('%s %s' % ('ok  ' if v else 'FAIL', n))
    print('\n%d checks, %d failed' % (len(ok), len(bad)))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(selftest() if '--selftest' in sys.argv else (show() or 0))
