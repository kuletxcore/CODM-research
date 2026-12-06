#!/usr/bin/env python3
"""T-9: compare the code-derived CODM colour model (A) with Filter Lab's calibrated fit (B).

Legacy baseline, superseded by grade_reference.

Models A and B are re-implemented here from the two documents alone - no game bytes are read,
produced or needed. A comes from docs/HOW_IT_WORKS.md sections 2-4 (E-0044..E-0047, E-0050,
E-0051, E-0056); B from docs/FILTERLAB_MODEL.md section 2 (Filter Lab @ 076aa1b / e8291aa).

Framing: model A grades pre-tone-map scene-linear light, so a display pixel is mapped in through
A's own inverse (pow 1/0.4545, then a numeric ACES inverse) and out through A's forward chain.
Model B grades display values directly. Output pixels are compared in 8-bit display units, i.e.
one unit is one step of the 0-255 code value the game would show.

Sanity checks (both must pass before the numbers mean anything):
  * A reproduces the published default-Range keyLerp (3.7037, -0.1111, 2.0000, -2.0000)
  * a neutral code is an exact identity in both models -> 0.0 delta on every patch

Usage:  python3 scripts/compare_models.py [--mode all|probe|ablate|check]
Result feeds E-0073 (the delta) and E-0074 (where the zone bands are read), and the
implementable spec in docs/FILTERLAB_MODEL.md section 6.
"""

import math
import sys

def clamp(x, lo=0.0, hi=1.0): return lo if x < lo else hi if x > hi else x
def lerp(a, b, t): return a + (b - a) * t
def sat(x): return clamp(x, 0.0, 1.0)

def hsv_to_rgb(h, s, v):
    """Unity Color.HSVToRGB: h in 0..1, s,v in 0..1."""
    h = (h % 1.0) * 6.0
    i = int(math.floor(h)); f = h - i
    i %= 6
    p = v * (1 - s); q = v * (1 - s * f); t = v * (1 - s * (1 - f))
    r, g, b = [(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)][i]
    return (r, g, b)

def luma601(c): return 0.299*c[0] + 0.587*c[1] + 0.114*c[2]
def luma709(c): return 0.2126*c[0] + 0.7152*c[1] + 0.0722*c[2]

# ---------- tone curves ----------
def aces_nark(c, a=2.51, b=0.03, cc=2.43, d=0.59, e=0.14, white=11.2):
    out = []
    for x in c:
        x = min(max(x, 0.0), white)
        out.append(max((x*(a*x+b))/(x*(cc*x+d)+e), 1e-4))
    return tuple(out)

def reinhard_fwd(v):   # display-linear -> "HDR" as Filter Lab assumes
    return tuple((clamp(x, 0, 0.999))/(1-clamp(x, 0, 0.999)) if x < 0.999 else 499.0 for x in v)

# ---------- A: code-derived model ----------
def key_from_panel(hue_deg, tint, bri, sat, is_zone):
    """E-0044/46: colour = HSVToRGB(hue, tint, 1); zone key *= Rec.601 luma; *= (1+bri)."""
    h = hue_deg/360.0
    col = hsv_to_rgb(h, clamp(tint/100.0), 1.0)
    bri_key = lerp(-1.0, 1.0, bri/100.0)          # panel 0..100 -> -1..1
    if is_zone:
        col = tuple(c*luma601(col) for c in col)
    col = tuple(c*(1.0+bri_key) for c in col)
    return col + (2.0*(sat/100.0),)               # .w = saturation, 1 neutral at 50

def code_uniforms(master, dark, mid, bright, rng):
    # E-0047: darkMax = shadows HANDLE, midMin = shadows EDGE, midMax = highlights HANDLE,
    # brightMin = highlights EDGE. Check: default 30/300/1000/1500 -> (3.704, -0.111, 2.0, -2.0)
    s0, s1 = rng['shadow'][0]/1000.0, rng['shadow'][1]/1000.0
    h0, h1 = rng['highlight'][0]/1000.0, rng['highlight'][1]/1000.0
    lerp4 = (1.0/(s1-s0), -s0/(s1-s0), 1.0/(h1-h0), -h0/(h1-h0))
    def fold(k):
        # master (Simple) multiplies in without a luma factor; saturation folds as w + w_m - 1
        return tuple(k[i]*master[i] for i in range(3)) + (k[3]+master[3]-1.0,)
    d, m, b = fold(dark), fold(mid), fold(bright)
    k0 = d
    k1 = tuple(m[i]-d[i] for i in range(4))
    k2 = tuple(b[i]-m[i] for i in range(4))
    return k0, k1, k2, lerp4

def code_grade(rgb, U, exposure=1.0, aces=(2.51,0.03,2.43,0.59)):
    k0, k1, k2, L4 = U
    L = luma709(rgb)
    w1 = sat(L*L4[0] + L4[1]); w2 = sat(L*L4[2] + L4[3])
    key = [k0[i] + k1[i]*w1 + k2[i]*w2 for i in range(4)]
    Lg = luma709(rgb)
    rgb = tuple(lerp(Lg, rgb[i], key[3]) for i in range(3))
    rgb = tuple(key[i]*rgb[i] for i in range(3))
    rgb = tuple(max(exposure,0.0)*c for c in rgb)
    rgb = aces_nark(rgb, *aces)
    return tuple(c**0.4545 for c in rgb)

# ---------- B: Filter Lab fitted model ----------
SWATCH = [(1,0,0),(1,.84,0),(.59,1,0),(0,1,.42),(0,.91,1),(0,.35,1),(.54,0,1),(1,0,.92)]
def fl_swatch(hue_deg):
    t = (hue_deg % 360)/45.0
    i = int(math.floor(t)) % 8; f = t - math.floor(t)
    a, b = SWATCH[i], SWATCH[(i+1)%8]
    disp = tuple(lerp(a[j], b[j], f) for j in range(3))
    return tuple(c**2.2 for c in disp)          # into linear

def fl_smoothstep(e0, e1, x):
    if e1 <= e0: return 0.0 if x < e0 else 1.0
    t = clamp((x-e0)/(e1-e0)); return t*t*(3-2*t)

def fl_norm(v): return clamp(v/1000.0, 0, 1.5)**(1/2.2)
def fl_sat_gain(sat):
    x = sat/50.0
    return x if x <= 1 else 1 + (x-1)*(1.75-1)
def fl_bri_gain(bri, top=2.4):
    x = bri/50.0
    if x <= 1: return x**1.56
    return 1 + (top-1)*(x-1)
def fl_tint_weight(tint): return 1 - (1 - tint/100.0)**1.5
def fl_zone_dim(col_lin, tint):
    full = clamp(0.17 + 1.386*(luma709(col_lin) - 0.2126), 0.05, 1.0)
    return 1 - (1-full)*(tint/100.0)**0.85

def fl_grade(rgb, groups, rng, white=0.999):
    """groups: dict zone -> (hue_deg, tint, bri, sat). rgb is display-space 0..1."""
    x = tuple(clamp(c, 0, white)**2.2 for c in rgb)
    v = list(reinhard_fwd(x))
    luma = luma709(rgb)                      # original DISPLAY luma
    s0 = fl_norm(rng['shadow'][0]); s1 = max(fl_norm(rng['shadow'][1]), s0+0.02)
    h0 = fl_norm(rng['highlight'][0]); h1 = max(fl_norm(rng['highlight'][1]), h0+0.02)
    ws = 1 - fl_smoothstep(s0, s1, luma)
    wh = fl_smoothstep(h0, h1, luma) * (1-ws)
    wm = max(0.0, 1-ws-wh)
    for zone, k in (('shadows',ws), ('midtones',wm), ('highlights',wh), ('simple',1.0)):
        hue, tint, bri, s_ = groups[zone]
        if k <= 0.001: continue
        if tint == 0 and s_ == 50 and bri == 50: continue
        col = fl_swatch(hue)
        L = luma709(v)
        sg = 1.0 + (fl_sat_gain(s_) - 1.0) * k
        v = [max(L + (v[i]-L)*sg, 0.0) for i in range(3)]   # luma-preserving sat scale
        tw = fl_tint_weight(tint) * k
        gb = 1.0 + (fl_bri_gain(bri, 3.3 if zone == 'shadows' else 2.4) - 1.0) * k
        zd = 1.0 if zone == 'simple' else 1.0 - k*(1.0 - fl_zone_dim(col, tint))
        g = gb * zd
        for i in range(3):
            v[i] = lerp(v[i], v[i]*col[i], tw) * g
    disp = tuple((max(c,0.0)/(1+max(c,0.0)))**(1/2.2) for c in v)
    return disp

# ---------- ACES inverse (numeric; the forward curve is monotone on [0, white)) ----------
def aces_inv_channel(y, a=2.51, b=0.03, cc=2.43, d=0.59, e=0.14, white=11.2):
    """Invert (x(ax+b))/(x(cc*x+d)+e) = y for x in [0, white] by bisection."""
    lo, hi = 0.0, white
    for _ in range(80):
        mid = 0.5*(lo+hi)
        f = (mid*(a*mid+b))/(mid*(cc*mid+d)+e)
        if f < y: lo = mid
        else: hi = mid
    return 0.5*(lo+hi)

def display_to_linear_aces(disp, white=11.2):
    """Undo A's encode (pow 0.4545) then its tone curve: display sRGB pixel -> scene-linear HDR."""
    return tuple(aces_inv_channel(max(c, 0.0)**(1/0.4545), white=white) for c in disp)

# ---------- diagnostic: model B with one fitted mechanism swapped for the shader's ----------
def fl_grade_with(px, g, fixes=()):
    """Model B, but with any of these fitted pieces replaced by the shader's version.

    sat  - saturation is A's plane 0..2 instead of the fitted gain with a 1.75 top
    sat1 - saturate once before any zone colour/brightness pass instead of inside each pass
    band - band weights are read on scene-linear luma with linear handles (A) instead
           of display luma with inverse-gamma thresholds + smoothstep (B)
    bri  - brightness is A's 1+bri (0..2, no zone top) instead of the fitted ^1.56 / 2.4 / 3.3
    dim  - zone darkening is A's fixed Rec.601 luma factor instead of the fitted curve

    This is a probe for "which mechanism carries the delta", not a proposed preview model.
    """
    x = tuple(clamp(c, 0, 0.999)**2.2 for c in px)
    v = list(reinhard_fwd(x))
    luma = luma709(px)
    s0 = fl_norm(rng_shadow[0]); s1 = max(fl_norm(rng_shadow[1]), s0+0.02)
    h0 = fl_norm(rng_high[0]);   h1 = max(fl_norm(rng_high[1]), h0+0.02)
    if 'band' in fixes:
        L = luma709(v)
        s0, s1 = rng_shadow[0]/1000.0, rng_shadow[1]/1000.0
        h0, h1 = rng_high[0]/1000.0, rng_high[1]/1000.0
        ws = 1 - sat((L-s0)/(s1-s0)); wh = sat((L-h0)/(h1-h0)) * (1-ws)
    else:
        ws = 1 - fl_smoothstep(s0, s1, luma); wh = fl_smoothstep(h0, h1, luma) * (1-ws)
    wm = max(0.0, 1-ws-wh)
    zones = (('shadows', ws), ('midtones', wm), ('highlights', wh), ('simple', 1.0))
    if 'sat1' in fixes:
        L = luma709(v)
        sg_tot = 1.0
        for zone, k in zones:
            _, _, _, s_ = g[zone]
            if k <= 0.001: continue
            base_sg = 2.0*(s_/100.0) if 'sat' in fixes else fl_sat_gain(s_)
            sg_tot *= 1.0 + (base_sg - 1.0) * k
        v = [max(L + (v[i]-L)*sg_tot, 0.0) for i in range(3)]
    for zone, k in zones:
        hue, tint, bri, s_ = g[zone]
        if k <= 0.001: continue
        if tint == 0 and s_ == 50 and bri == 50: continue
        col = fl_swatch(hue)
        if 'sat1' not in fixes:
            L = luma709(v)
            base_sg = 2.0*(s_/100.0) if 'sat' in fixes else fl_sat_gain(s_)
            sg = 1.0 + (base_sg - 1.0) * k
            v = [max(L + (v[i]-L)*sg, 0.0) for i in range(3)]
        tw = fl_tint_weight(tint) * k
        base_bri = 1.0 + (bri/50.0 - 1.0) if 'bri' in fixes else fl_bri_gain(bri, 3.3 if zone == 'shadows' else 2.4)
        gg = 1.0 + (base_bri - 1.0) * k
        if 'dim' in fixes:
            gg *= 1.0 if zone == 'simple' else 1.0 - k*(1.0 - luma601(col))
        else:
            gg *= 1.0 if zone == 'simple' else 1.0 - k*(1.0 - fl_zone_dim(col, tint))
        for i in range(3):
            v[i] = lerp(v[i], v[i]*col[i], tw) * gg
    return tuple((max(c, 0.0)/(1+max(c, 0.0)))**(1/2.2) for c in v)

rng_shadow = (30, 300)
rng_high = (1000, 1500)


def ablate(g, label):
    """Mean/worst delta for every subset of single-mechanism fixes. Names what carries the error."""
    import itertools
    print("== %s: delta vs model A with one mechanism at a time swapped for the shader's" % label)
    print("   %-28s %6s %7s %s" % ("fixes", "mean", "worst", "worst patch"))
    rows = []
    for n in range(0, 6):
        for combo in itertools.combinations(('sat', 'sat1', 'band', 'bri', 'dim'), n):
            tot = worst = 0.0; wn = None
            for name, px in patches():
                A, _ = grade_A(px, g)
                B = fl_grade_with(px, g, combo)
                d = max(abs(a-b) for a, b in zip(A, B)) * 255
                tot += d
                if d > worst: worst, wn = d, name
            print("   %-28s %6.1f %7.1f %s" % ("+".join(combo) or "(none: as fitted)", tot/len(patches()), worst, wn))
            rows.append((combo, tot/len(patches()), worst))
    print()


# ================= comparison =================
# The model implementations above are the module itself; `M` is a self-alias so the
# comparison code can read as "M.<model function>" and stay greppable.
M = sys.modules[__name__]
RNG = {'shadow': (30, 300), 'highlight': (1000, 1500)}      # default Range, handle/edge pairs
NEUTRAL = dict(simple=(0,0,50,50), shadows=(0,0,50,50), midtones=(0,0,50,50), highlights=(0,0,50,50))
APEX    = dict(simple=(0,3,62,50), shadows=(0,7,47,49), midtones=(45,23,52,50), highlights=(0,0,50,50))
STRONG  = dict(simple=(0,40,60,70), shadows=(0,60,30,60), midtones=(90,70,45,75), highlights=(180,30,55,40))

RNG = {'shadow': (30, 300), 'highlight': (1000, 1500)}      # default Range, handle/edge pairs
NEUTRAL = dict(simple=(0,0,50,50), shadows=(0,0,50,50), midtones=(0,0,50,50), highlights=(0,0,50,50))
APEX    = dict(simple=(0,3,62,50), shadows=(0,7,47,49), midtones=(45,23,52,50), highlights=(0,0,50,50))
STRONG  = dict(simple=(0,40,60,70), shadows=(0,60,30,60), midtones=(90,70,45,75), highlights=(180,30,55,40))

DOC_L4 = (3.7037, -0.1111, 2.0000, -2.0000)   # default Range, as published in HOW_IT_WORKS


def keys(g):
    return (M.key_from_panel(*g['simple'], is_zone=False),
            M.key_from_panel(*g['shadows'],  is_zone=True),
            M.key_from_panel(*g['midtones'], is_zone=True),
            M.key_from_panel(*g['highlights'], is_zone=True))


def grade_A(disp, g, aces=(2.51, 0.03, 2.43, 0.59)):
    U = M.code_uniforms(*keys(g), RNG)
    lin = M.display_to_linear_aces(disp)
    return M.code_grade(lin, U, aces=aces), U


def patches():
    P = [('grey %.2f' % v, (v, v, v)) for v in (0.05, 0.1, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95)]
    return P + [('red .8', (0.8, 0.05, 0.05)), ('skin', (0.75, 0.55, 0.42)), ('sky', (0.35, 0.55, 0.8))]


def check():
    """Both sanity checks. Exits non-zero if the framing is wrong."""
    U = M.code_uniforms(*keys(NEUTRAL), RNG)
    got = U[3]
    worst = max(abs(a - b) for a, b in zip(got, DOC_L4))
    print("check 1: keyLerp = (%.4f, %.4f, %.4f, %.4f)  documented (%.4f, %.4f, %.4f, %.4f)  max err %.1e"
          % (*got, *DOC_L4, worst))
    worstd = 0.0
    for name, px in patches():
        A, _ = grade_A(px, NEUTRAL)
        B = M.fl_grade(px, NEUTRAL, RNG)
        worstd = max(worstd, max(abs(a - b) for a, b in zip(A, B)) * 255)
    print("check 2: neutral-code delta across %d patches = %.2f 8-bit units (want 0.00)" % (len(patches()), worstd))
    ok = worst < 1e-3 and worstd < 0.05
    print("=> %s" % ("PASS" if ok else "FAIL: do not trust the numbers below"))
    return ok


def probe():
    """Why the strong grade blows up: where each model reads its zone weights."""
    px = (0.95, 0.95, 0.95)
    g = STRONG['highlights']
    lin = M.display_to_linear_aces(px)
    L = M.luma709(lin)
    w2 = M.sat(L * M.code_uniforms(*keys(STRONG), RNG)[3][2] + M.code_uniforms(*keys(STRONG), RNG)[3][3])
    print("display pixel %s with Highlights group %s" % (px, g))
    print("  A: scene-linear %s, Rec.709 luma %.3f -> Highlights weight %.2f   (fires)"
          % (tuple(round(c, 3) for c in lin), L, w2))
    h0 = M.fl_norm(RNG['highlight'][0])
    print("  B: display luma %.3f against threshold at(1000) = %.3f -> Highlights weight 0.00   (cannot fire)"
          % (M.luma709(px), h0))
    print()
    print("  display grey -> scene-linear luma -> A Highlights weight (default Range):")
    for v in (0.75, 0.80, 0.85, 0.90, 0.91, 0.95, 1.00):
        lv = M.luma709(M.display_to_linear_aces((v, v, v)))
        print("    %.2f -> %6.3f -> %.2f" % (v, lv, M.sat(2.0 * lv - 2.0)))
    print("  first display grey reaching luma 1.0: 0.91 (so Highlights is reachable on an LDR screenshot)")


def run(g, label):
    U = M.code_uniforms(*keys(g), RNG)
    _, _, _, L4 = U
    print("== %s    keyLerp=(%.4f, %.4f, %.4f, %.4f)" % (label, *L4))
    print("   %-10s %-21s %-21s %s" % ("display px", "code (A)", "filterlab (B)", "8-bit delta"))
    worst = (0, None); tot = 0; n = 0
    for name, px in patches():
        A, _ = grade_A(px, g)
        B = M.fl_grade(px, g, RNG)
        d = max(abs(a - b) for a, b in zip(A, B)) * 255
        tot += d; n += 1
        if d > worst[0]: worst = (d, name)
        print("   %-10s (%5.3f,%5.3f,%5.3f)  (%5.3f,%5.3f,%5.3f)  %5.1f" % (name, *A, *B, d))
    print("   mean %.1f  worst %.1f (%s)  [8-bit units]" % (tot/n, worst[0], worst[1]))
    return U


def main(argv):
    import argparse
    p = argparse.ArgumentParser(description="Compare code-derived model A with Filter Lab model B.")
    p.add_argument('pos_mode', nargs='?', choices=('all', 'probe', 'ablate', 'check'),
                   help="positional alias for --mode")
    p.add_argument('--mode', default=None, choices=('all', 'probe', 'ablate', 'check'),
                   help="mode to run (default: all)")
    args = p.parse_args(argv[1:])
    mode = args.mode or args.pos_mode or 'all'
    if mode in ('all', 'probe', 'ablate') and not check():
        return 1
    if mode == 'check':
        return 0 if check() else 1
    if mode == 'probe':
        probe(); return 0
    if mode == 'ablate':
        ablate(APEX, "Apex-like grade")
        ablate(STRONG, "strong grade (tint 60/70, sat 75, hue 90/180)")
        return 0
    run(NEUTRAL, "neutral code: both models should be an identity")
    run(APEX, "Apex-like grade")
    run(STRONG, "strong grade (tint 60/70, sat 75, hue 90/180)")
    print()
    return 0


if __name__ == '__main__':
    import sys
    sys.exit(main(sys.argv))
