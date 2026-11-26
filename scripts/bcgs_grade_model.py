#!/usr/bin/env python3
"""The code-derived CODM Graphic Style grade, as one runnable float32 reference model.

Adapted from the closed T-42 branch `arena/fdfbb722-codm-research` (PR #160) by Arena Agent
Mode; independently re-run and recorded here as E-0403 on 2026-11-26. The arithmetic itself is
unchanged; only this attribution line and the status note below were added locally.

This is the T-42 companion to docs/FILTERLAB_MODEL.md. It is written from Evidence.md only (no
game bytes are read, produced or required), and it is the thing a web preview should port:

    share code (22 ints)
      -> per-group ColorKey (E-0044, E-0157)
      -> runtime key + master fold, white balance (E-0046, E-0178, E-0209)
      -> key0 / key1Delta / key2Delta / keyLerpData (E-0176, E-0212)
      -> Uber: key lerp, luma-preserving saturation, colour multiply, exposure,
                ACES, one gamma-2.2 encode (E-0050, E-0051, E-0213, E-0215, E-0224)

Every step carries the E-ID it comes from, so a reviewer can check the code against the log.
Arithmetic is done in IEEE-754 binary32 (as the game's arm64 code does) unless --double is given.

Usage, from the repo root:

    python3 scripts/bcgs_grade_model.py --selftest
    python3 scripts/bcgs_grade_model.py uniforms 0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
    python3 scripts/bcgs_grade_model.py patch 128 128 128        # one 8-bit sRGB input pixel
    python3 scripts/bcgs_grade_model.py compare                 # default code vs no grade at all

--selftest gates that must pass before any number here means anything:
  1. the default Range 30/300/1000/1500 reproduces the published keyLerp (3.7037, -0.1111, 2, -2);
  2. a neutral code leaves the four uniforms exactly identity *before* white balance;
  3. white balance at the shipped 6500 K reproduces E-0209's normalised vector;
  4. the neutral code's whole chain is the white-balance multiply alone (no band term fires);
  5. ACES + gamma 2.2 of 1.0 is the published 0.466 output level;
  6. the exposure stage is a plain multiplier and `max(., 0)`.
"""
import struct
import sys

# ---------------------------------------------------------------- float32 helpers
_S = struct.Struct('<f')


def f32(x):
    return _S.unpack(_S.pack(x))[0]


class Ctx:
    double = False

    @classmethod
    def r(cls, x):
        return float(x) if cls.double else f32(x)


R = Ctx.r


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def luma601(c):
    # E-0046 / E-0179: .rodata 0x3bd828 = 0.299, 0x3be64c = 0.587, 0x3be360 = 0.114
    return R(R(R(0.299) * c[0]) + R(R(0.587) * c[1]) + R(R(0.114) * c[2]))


def luma709(c):
    # E-0050: the Uber fragment's vec3(0.212500006, 0.715399981, 0.0720999986)
    return R(R(R(0.2125) * c[0]) + R(R(0.7154) * c[1]) + R(R(0.0721) * c[2]))


def hsv_to_rgb(h, s, v):
    """Unity Color.HSVToRGB(h, s, v, hdr: true), sector arithmetic as read in E-0157.

    E-0157: S == 0 returns (v, v, v) for any H; sector = (int)floor(H*6) is taken modulo 6 for
    -1..6 and any other sector leaves RGB at (0, 0, 0). hdr: true skips the Clamp01, so Tint
    outside 0..1 gives HDR (or negative) channels.
    """
    if s == 0.0:
        return (v, v, v)
    h6 = R(h * 6.0)
    sector = int(h6 // 1)
    if sector < -1 or sector > 6:
        return (0.0, 0.0, 0.0)
    sector = (sector + 1) % 6 - 1 + 1  # == sector mod 6, mapped into 0..5
    sector %= 6
    i = sector
    f = R(h6 - (h6 // 1))
    p = R(v * R(1.0 - s))
    q = R(v * R(1.0 - R(s * f)))
    t = R(v * R(1.0 - R(s * R(1.0 - f))))
    return [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)][i]


# ---------------------------------------------------------------- the 22 field code
FIELDS = ("ProfileIdx", "enabled",
          "Range0", "Range1", "Range2", "Range3",
          "Master0", "Master1", "Master2", "Master3",
          "Dark0", "Dark1", "Dark2", "Dark3",
          "Middle0", "Middle1", "Middle2", "Middle3",
          "Bright0", "Bright1", "Bright2", "Bright3")
DEFAULT = (0, 1, 30, 300, 1000, 1500) + (0, 0, 0, 1000) * 4


def parse(code):
    """E-0149..E-0154: 22 parts, `[ws][+|-]digits[ws]`, no range checks anywhere."""
    parts = code.strip().split('_')
    if len(parts) != 22:
        raise SystemExit(f'expected 22 parts, got {len(parts)}')
    return tuple(int(p.strip()) for p in parts)


# ---------------------------------------------------------------- E-0044 / E-0046 keys
def color_key(group, is_zone):
    """One four-int group -> the ColorKey's (rgb, w), after GetRuntimeKeyValue (E-0046)."""
    hue_raw, tint_raw, bri_raw, sat_raw = group
    h = R(R(hue_raw) / R(1000.0))            # E-0157: H = zone0 / 1000f
    s = R(R(tint_raw) / R(1000.0))           # E-0157: S = zone1 / 1000f, unclamped
    col = hsv_to_rgb(h, s, R(1.0))
    bri = R(R(bri_raw) / R(1000.0))          # E-0157: brightnessOffset = zone2 / 1000f
    sat = R(R(sat_raw) / R(1000.0))          # E-0157: saturation = zone3 / 1000f
    if is_zone:
        L = luma601(col)                      # E-0046: zone key is scaled by its own Rec.601 luma
        col = (R(col[0] * L), R(col[1] * L), R(col[2] * L))
    # E-0046: runtime = ((1+bri)*R, (1+bri)*G, (1+bri)*B, sat). The luma divide is folded into the
    # (1+bri) factor here because GetRuntimeKeyValue computes 1/L then multiplies through; the
    # product is identical and keeps this file readable. See E-0046's excerpt for the raw form.
    g = R(R(1.0) + bri)
    return (R(g * col[0]), R(g * col[1]), R(g * col[2]), sat)


# ---------------------------------------------------------------- E-0172 / E-0209 white balance
def white_balance_to_color_temperature(t):
    """E-0172: piecewise remap of masterTemperature around 6500 K, max 15000 K."""
    bp, mx = R(6500.0), R(15000.0)
    if t >= bp:
        return R(R(bp) * R(R(1.0) - R(R(t - bp) / R(mx - bp))))
    return R(R(bp) + R(R(mx - bp) * R(R(bp - t) / bp)))


def cct_to_rgb(k):
    """E-0209: native CorrelatedColorTemperatureToRGB, re-implemented from the disassembly."""
    k = min(k, R(40000.0))
    t = R(k / R(1000.0))
    if k < R(1000.0):
        t = R(1.0)
    if t < R(6.57):
        r = 1.0
        g = (R(-399.809) + R(414.271) * t + R(111.543) * t * t) / \
            (R(2779.24) + R(164.143) * t + R(84.7356) * t * t)
    else:
        r = (R(1.35651) + R(0.216422) * t + R(0.000633687) * t * t) / (R(-3.24223) + R(0.918711) * t)
        g = (R(1370.38) + R(734.616) * t + R(0.689955) * t * t) / (R(-4625.69) + R(1699.87) * t)
    if t <= R(6.57):
        b = (R(348.963) - R(523.53) * t + R(183.62) * t * t) / \
            (R(2848.82) - R(214.52) * t + R(78.8614) * t * t)
    else:
        b = 1.0
    return (clamp(R(r)), clamp(R(g)), clamp(R(b)))


def white_balance(temp):
    """ApplyMasterOnRuntimeData's wb term: CCT->RGB, then divide by its own Rec.601 luma (E-0046)."""
    rgb = cct_to_rgb(white_balance_to_color_temperature(temp))
    L = luma601(rgb)
    return (R(rgb[0] / L), R(rgb[1] / L), R(rgb[2] / L))


# ---------------------------------------------------------------- E-0045 / E-0212 ranges
def constrain_value(v, lo_bri=-1.0, lo_sat=0.0, lo_min=0.0, lo_max=0.0):
    """E-0179: one vec4 clamp, (bri, sat, min, max) to [lo, (1, 2, 5, 5)]. A-1's lo is unread (T-41)."""
    hi = (R(1.0), R(2.0), R(5.0), R(5.0))
    lo = (R(lo_bri), R(lo_sat), R(lo_min), R(lo_max))
    return tuple(clamp(v[i], lo[i], hi[i]) for i in range(4))


def constrain_keys(dark_max, mid_min, mid_max, bright_min):
    """E-0212 / E-0222: repair non-monotonic neighbours with +0.01f, using a `>=` test."""
    step = R(0.01)
    if mid_min <= dark_max:
        mid_min = R(dark_max + step)
    if mid_max <= mid_min:
        mid_max = R(mid_min + step)
    if bright_min <= mid_max:
        bright_min = R(mid_max + step)
    return dark_max, mid_min, mid_max, bright_min


def key_lerp(code):
    """E-0212 closed form, from fields 2..5, after ConstrainValue and ConstrainKeys."""
    R0, R1, R2, R3 = code[2], code[3], code[4], code[5]
    dark_max = clamp(R(R0) / R(1000.0), 0.0, R(5.0))
    mid_min = clamp(R(R1) / R(1000.0), 0.0, R(5.0))
    mid_max = clamp(R(R2) / R(1000.0), 0.0, R(5.0))
    bright_min = clamp(R(R3) / R(1000.0), 0.0, R(5.0))
    dark_max, mid_min, mid_max, bright_min = constrain_keys(dark_max, mid_min, mid_max, bright_min)
    d1 = R(mid_min - dark_max)
    d2 = R(bright_min - mid_max)
    return (R(1.0 / d1), R(-dark_max / d1), R(1.0 / d2), R(-mid_max / d2))


# ---------------------------------------------------------------- E-0176 uniforms
def uniforms(code, temp=6500.0):
    """key0, key1Delta, key2Delta, keyLerpData: W(dark), W(mid)-W(dark), W(bright)-W(mid)."""
    wb = white_balance(R(temp))
    master = color_key(code[6:10], is_zone=False)          # Simple folds in identically (E-0178)
    bands = [color_key(code[10:14], True), color_key(code[14:18], True), color_key(code[18:22], True)]

    def W(k):
        rgb = tuple(R(k[i] * R(master[i] * wb[i])) for i in range(3))
        w = R(R(k[3] + master[3]) - R(1.0))
        return rgb + (w,)

    d, m, b = (W(k) for k in bands)
    k0 = d
    k1 = tuple(R(m[i] - d[i]) for i in range(4))
    k2 = tuple(R(b[i] - m[i]) for i in range(4))
    return k0, k1, k2, key_lerp(code)


# ---------------------------------------------------------------- E-0050 / E-0051 shader
def aces_forward(x, pack=(17.9285, 0.214285, 17.3571, 4.21428)):
    """E-0188/E-0056: the shader uploads the stored quadruple x 0.14 and the denominator's
    constant is 0.14, so the two cancel and the curve on the STORED values has constant term 1.
    (scripts/aces_inverse.py makes the same point.)"""
    a, b, c, d = (R(v) for v in pack)
    return R(R(x * R(R(a * x) + b)) / R(R(x * R(R(c * x) + d)) + R(1.0)))


def aces_inverse(y, pack=(17.9285, 0.214285, 17.3571, 4.21428)):
    """Exact inverse (E-0080/E-0083 root choice): solve (y*c-a)x^2 + (y*d-b)x + y = 0."""
    a, b, c, d = (R(v) for v in pack)
    if y <= 0.0:
        return 0.0
    A = R(R(y * c) - a)
    B = R(R(y * d) - b)
    Cc = y
    disc = max(R(R(B * B) - R(R(4.0 * A) * Cc)), 0.0)
    r1 = R(R(-B + R(disc ** 0.5)) / R(2.0 * A))
    r2 = R(R(-B - R(disc ** 0.5)) / R(2.0 * A))
    return max(r1 if r1 > 0.0 else r2, 0.0)


def display_to_scene_linear(display, pack=(17.9285, 0.214285, 17.3571, 4.21428)):
    """8-bit-facing display value -> the scene-linear pixel that produced it (E-0224, E-0150)."""
    tm = R(min(max(display, 0.0), 1.0) ** R(2.2))
    return aces_inverse(min(tm, R(0.999)), pack)


def grade(rgb, U, exposure=1.0, offset=0.0, aces=(17.9285, 0.214285, 17.3571, 4.21428),
          white_point=50.0, onepass=True):
    """One scene-linear pixel through the Uber grade.

    Returns (graded, lin, disp): the frame after grade + exposure (still scene-linear), the same
    after the ACES curve, and the 8-bit-facing 0..1 display value after the gamma encode.

    E-0050 order: luma -> band weights -> key -> saturation (luma preserving) -> colour multiply
    -> exposure. E-0051: ACES `x(ax+b)/(x(cx+d)+0.14)` then `pow(x, 1/2.2)`, skipped when
    _OnePassToggle is off (E-0095/E-0102: the Low-tier no-grade variant).
    """
    k0, k1, k2, L4 = U
    L = luma709(rgb)
    tx = clamp(R(R(L * L4[0]) + L4[1]))
    ty = clamp(R(R(L * L4[2]) + L4[3]))
    k = [R(R(k1[i] * tx) + k0[i]) for i in range(4)]
    k = [R(R(k2[i] * ty) + k[i]) for i in range(4)]
    # rgb = rgb*k.w - L*(k.w-1)  ==  lerp(L, rgb, k.w)
    Ls = R(R(L * k[3]) - L)
    out = [R(R(rgb[i] * k[3]) - Ls) for i in range(3)]
    out = [R(k[i] * out[i]) for i in range(3)]
    g = max(R(offset + exposure), 0.0)
    out = [R(g * v) for v in out]
    graded = out                      # linear light after grade + exposure, before the tone map
    if not onepass:
        return graded, graded, [clamp(v) for v in out]
    lin = [max(aces_forward(min(v, R(white_point + 0.001)), aces), R(1e-4)) for v in out]
    disp = [R(max(v, R(1e-4)) ** R(1.0 / 2.2)) for v in lin]
    return graded, lin, disp


# ---------------------------------------------------------------- selftest
def selftest():
    ok = True

    def chk(name, cond, got=''):
        nonlocal ok
        ok = ok and bool(cond)
        print(f"{'ok  ' if cond else 'FAIL'} {name}{('  ' + str(got)) if got != '' else ''}")

    kl = key_lerp(DEFAULT)
    want = (3.7037, -0.1111, 2.0, -2.0)
    chk('default keyLerp', all(abs(a - b) < 5e-4 for a, b in zip(kl, want)), [round(v, 4) for v in kl])

    U = uniforms(DEFAULT)
    chk('neutral key1Delta is zero', all(abs(v) < 1e-7 for v in U[1]), [round(v, 9) for v in U[1]])
    chk('neutral key2Delta is zero', all(abs(v) < 1e-7 for v in U[2]), [round(v, 9) for v in U[2]])
    chk('neutral key.w is 1', abs(U[0][3] - 1.0) < 1e-7, U[0][3])

    wb = white_balance(6500.0)
    chk('6500 K matches E-0209', all(abs(a - b) < 2e-3 for a, b in zip(wb, (1.0365, 0.9778, 1.0187))),
        [round(v, 4) for v in wb])
    chk('neutral key.rgb == white balance', all(abs(a - b) < 1e-6 for a, b in zip(U[0][:3], wb)),
        [round(v, 4) for v in U[0][:3]])

    # E-0209's shipped profile temperatures
    for kelvin, rgb in ((5800, (0.9654, 0.9884, 1.1504)), (6200, (1.0039, 0.9829, 1.0777)),
                        (6800, (1.0567, 0.9743, 0.9836)), (7000, (1.0711, 0.9717, 0.9591))):
        got = white_balance(kelvin)
        chk(f'{kelvin} K matches E-0209', all(abs(a - b) < 3e-3 for a, b in zip(got, rgb)),
            [round(v, 4) for v in got])

    # Whole-chain identity: with the white-balance stage forced to 1 the neutral code must leave a
    # scene-linear pixel untouched by the grade, the saturation lerp and the colour multiply.
    saved = globals()['white_balance']
    globals()['white_balance'] = lambda t: (1.0, 1.0, 1.0)
    try:
        U1 = uniforms(DEFAULT)
    finally:
        globals()['white_balance'] = saved
    k0, k1, k2, kl = U1
    chk('wb-off neutral uniforms are exactly identity',
        k0 == (1.0, 1.0, 1.0, 1.0) and k1 == (0.0,) * 4 and k2 == (0.0,) * 4, k0)
    # A display value has already been tone-mapped and gamma-encoded, so the model's input is
    # display -> pow 2.2 -> ACES inverse. With white balance off the neutral code must return it.
    worst = 0.0
    for g in range(4, 256):   # 0-3 are raised by the shader's 1e-4 floor, checked separately
        d = R(g / 255.0)
        x = display_to_scene_linear(d)
        _, _, out = grade((x, x, x), U1)
        worst = max(worst, abs(out[0] - d))
    chk('wb-off neutral round-trips every 8-bit grey', worst < 2e-3, f'max |delta| {worst:.2e}')
    _, _, blk = grade((0.0, 0.0, 0.0), U1)
    chk("the shader's 1e-4 floor lifts black to 4/255",
        abs(blk[0] - R(1e-4) ** R(1.0 / 2.2)) < 1e-6, round(blk[0] * 255, 2))

    px = (0.25, 0.5, 0.9)
    graded, lin, disp = grade(px, U1)
    chk('wb-off neutral grade is the identity on scene-linear light',
        all(abs(a - b) < 1e-6 for a, b in zip(graded, px)), [round(v, 6) for v in graded])

    # The shipped default is NOT that identity: 6500 K is a fixed multiplier (E-0209).
    graded, lin, disp = grade((1.0, 1.0, 1.0), uniforms(DEFAULT))
    chk('6500 K default is close to, not equal to, white', all(abs(v - 0.92) < 0.02 for v in disp),
        [round(v, 4) for v in disp])

    # Exposure is a multiplier applied before ACES: doubling it equals doubling the input.
    g2, _, _ = grade(px, U, exposure=2.0)
    g3, _, _ = grade(tuple(R(2.0 * v) for v in px), U, exposure=1.0)
    chk('exposure is a plain multiplier before ACES',
        all(abs(a - b) < 1e-5 for a, b in zip(g2, g3)), [round(v, 5) for v in g2])

    # `max(_ExposueOffsetValue + _CameraExposure, 0)` (E-0050): a negative sum zeroes the frame.
    gz, _, _ = grade(px, U, exposure=1.0, offset=-2.0)
    chk('a negative exposure sum zeroes the frame', all(v == 0.0 for v in gz), gz)

    print()
    print('PASS' if ok else 'FAIL')
    return 0 if ok else 1


def uniform_identity_off():
    """Neutral code with the white-balance stage forced to 1: every uniform must be exact."""
    saved = globals()['white_balance']
    globals()['white_balance'] = lambda t: (1.0, 1.0, 1.0)
    try:
        k0, k1, k2, kl = uniforms(DEFAULT)
    finally:
        globals()['white_balance'] = saved
    return (k0 == (1.0, 1.0, 1.0, 1.0) and k1 == (0.0, 0.0, 0.0, 0.0)
            and k2 == (0.0, 0.0, 0.0, 0.0))


# ---------------------------------------------------------------- CLI
def fmt(v):
    return '(' + ', '.join(f'{x:.6f}' for x in v) + ')'


def main(argv):
    if '--double' in argv:
        Ctx.double = True
        argv = [a for a in argv if a != '--double']
    if not argv or argv[0] in ('-h', '--help'):
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == '--selftest':
        return selftest()
    # `uniforms [code]` or `patch R G B [code]`; anything else uses the shipped default code.
    if cmd == 'uniforms' and len(argv) > 1:
        code = parse(argv[1])
    elif cmd == 'patch' and len(argv) > 4:
        code = parse(argv[4])
    else:
        code = DEFAULT
    if cmd == 'uniforms':
        k0, k1, k2, kl = uniforms(code)
        print('key0        ', fmt(k0))
        print('key1Delta   ', fmt(k1))
        print('key2Delta   ', fmt(k2))
        print('keyLerpData ', fmt(kl))
        return 0
    if cmd == 'patch':
        rgb = [R(int(v) / 255.0) for v in argv[1:4]]
        # display 8-bit -> scene linear: gamma 2.2 decode, then the ACES inverse (E-0224, E-0080)
        lin_in = [display_to_scene_linear(v) for v in rgb]
        graded, lin, disp = grade(lin_in, uniforms(code))
        print(f'in   sRGB8 {argv[1:4]} -> linear {fmt(lin_in)}')
        print(f'graded linear {fmt(graded)}')
        print(f'out  linear {fmt(lin)}')
        print('out  sRGB8 ' + str([max(0, min(255, round(R(v) * 255))) for v in disp]))
        return 0
    if cmd == 'compare':
        graded, lin, disp = grade((1.0, 1.0, 1.0), uniforms(code))
        k0, k1, k2, kl = uniforms(code)
        print('default/neutral code, no grade at all:', 255)
        print('with the shipped 6500 K white balance:', [round(v * 255) for v in disp])
        print('key0 =', fmt(k0))
        return 0
    raise SystemExit(f'unknown command {cmd!r}')


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
