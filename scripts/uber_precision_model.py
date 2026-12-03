#!/usr/bin/env python3
"""How much do arithmetic precision and the encode constant move the game's 8-bit output?

The Uber grade block (CODM/PostEffect/Uber, A-1.4 path ID 26, all 448 GLES3 grade programs) declares
every grade uniform `mediump`, samples `_MainTex` as `lowp`, keeps every grade temporary in a
`mediump` (`u_xlat16_*`) variable and encodes with `exp2(log2(y) * 0.45449999)` (E-0494). On GPUs
that run mediump as IEEE binary16 (Mali, Adreno and PowerVR do), the grade, the tone map and the
encode therefore run in half precision. This script re-states that block, operation for operation,
at three precisions and counts how many 8-bit output channels change:

  ref      scripts/grade_reference.py as it stood before E-0494 (float32, x ** (1/2.2))
  f32      the shader text in float32 (a highp GPU, desktop WebGL, a careful CPU port)
  f16      the shader text with every mediump value rounded to binary16 (fused or unfused
           multiply-add; correctly rounded log2/exp2/division -- the best case a GPU can do)
  webapp   Filter Lab research @ 87fc7d8's CPU painter maths: float64, textbook Narkowicz
           constants (2.51, 0.03, 2.43, 0.59, 0.14), x ** (1/2.2), Uint8ClampedArray rounding

It needs no game files: the operation order and constants are the ones quoted in Evidence.md
(E-0050, E-0051, E-0494) and already ported in grade_reference.py. Inputs are scene-linear
pixels drawn from the R11G11B10F lattice (E-0213: MainRT is RGB111110Float), so they are what
the shader can actually receive.

    python3 scripts/uber_precision_model.py --selftest
    python3 scripts/uber_precision_model.py [--samples 200000] [--seed 1] [--json]   (E-0496)
    python3 scripts/uber_precision_model.py --frame CROP.png --json                  (E-0496)
    python3 scripts/uber_precision_model.py --closed-loop CROP.png                   (E-0498)
    python3 scripts/uber_precision_model.py --exposure-scan CROP.png                 (E-0498)
    python3 scripts/uber_precision_model.py --exposure-mismatch CROP.png             (E-0498)
    python3 scripts/uber_precision_model.py --emit-golden uberParity.json            (E-0497)

CROP.png is a neutral-code still (e.g. a crop written by scripts/owner_frame_parity.py); keep it
in workspace/ (rule 2). The frame modes need Pillow.

Interpretation limits: real GPUs are not obliged to round log2/exp2/division correctly in
binary16, may or may not fuse a*b+c, and may flush half denormals. The f16 rows are therefore
one plausible device, not every device; the spread between the fused and unfused rows is a
lower bound on how much two phones can disagree with each other. Nothing here is a device
measurement.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade_reference as G  # noqa: E402

# Literals exactly as the Uber GLES3 text prints them (HLSLcc writes float32 immediates with
# %.9g, e.g. 0.140000001 = 0.14f). 0.45449999 is therefore float32(0.4545) = 0x3ee8b439,
# not float32(1/2.2) = 0x3ee8ba2f (which %.9g would print as 0.454545468). E-0494.
SHADER_LUMA709 = (0.212500006, 0.715399981, 0.0720999986)
SHADER_WP_EPS = 0.00100000005
SHADER_ACES_E = 0.140000001
SHADER_FLOOR = 9.99999975e-05
SHADER_INV_GAMMA = 0.45449999
REF_INV_GAMMA = 0.4545454680919647          # .rodata 0x3bdd38, the pre-E-0494 model constant
TEXTBOOK_ACES = (2.51, 0.03, 2.43, 0.59, 0.14)

CODES = {
    'reset': G.NEUTRAL_CODE,
    'simple-sat-neg500': '0_1_30_300_1000_1500_0_0_0_-500_0_0_0_1000_0_0_0_1000_0_0_0_1000',
    'simple-red': '0_1_30_300_1000_1500_0_1000_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000',
    'mid-red': '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000',
    'mid-cyan': '0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000',
    'high-blue': '0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_625_1000_0_0',
    'apex': '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000',
    'simple-bri-neg900': '0_1_30_300_1000_1500_0_0_-900_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000',
}


def r32(x):
    return np.asarray(x, dtype=np.float64).astype(np.float32).astype(np.float64)


def r16(x):
    # numpy converts float64 -> binary16 directly, round-to-nearest-even (no float32 detour).
    return np.asarray(x, dtype=np.float64).astype(np.float16).astype(np.float64)


def r64(x):
    return np.asarray(x, dtype=np.float64)


def rgb111110_lattice(n, rng, lo_exp=-12, hi_exp=5):
    """Random scene-linear pixels representable in R11G11B10F (6/6/5 mantissa bits, bias 15)."""
    out = np.empty((n, 3))
    for ch, mbits in enumerate((6, 6, 5)):
        e = rng.integers(lo_exp, hi_exp, size=n)
        m = rng.integers(0, 1 << mbits, size=n)
        out[:, ch] = np.ldexp(1.0 + m / float(1 << mbits), e)
    # a slice of exact greys so the neutral axis is always covered
    g = n // 8
    out[:g, 1] = out[:g, 0]
    out[:g, 2] = np.ldexp(np.floor(out[:g, 0] / np.ldexp(1.0, np.floor(np.log2(out[:g, 0])).astype(int))
                                   * 32) / 32, np.floor(np.log2(out[:g, 0])).astype(int))
    return out


def shader_uniforms(code):
    """The uploaded float32 uniform values (CPU side is float32 end to end, E-0176..E-0178)."""
    key0, key1, key2, lerp = G.uniforms_from_code(G.parse_code(code))
    P = G.PARAMS
    pack = tuple(G.f32(G.f32(v) * G.f32(P['aces_scale']['value'])) for v in P['aces_pack']['value'])
    return {
        'key0': np.array(key0), 'key1': np.array(key1), 'key2': np.array(key2),
        'lerp': np.array(lerp), 'pack': np.array(pack),
        # SetACESParam uploads whitePoint + 0.001f (E-0166); the shader adds 0.00100000005 again.
        'wp': G.f32(G.f32(P['white_point']['value']) + G.f32(P['white_point_epsilon']['value'])),
        'exposure': 1.0, 'offset': 0.0,
    }


def uber_block(x, u, prec='f32', fused=True, highp_input=False, inv_gamma=SHADER_INV_GAMMA):
    """The Uber grade block for N pixels x (N,3) of scene-linear light -> display values (N,3).

    Follows program 0's text line by line (Evidence E-0494 quotes it). `prec` picks the
    rounding of every mediump value; `highp_input` mimics the 192 variants whose input pixel is
    a highp composite (bloom/DoF/godray), where the luma dot and the saturation step see the
    float32 pixel before their result is stored to mediump.
    """
    R = {'f32': r32, 'f16': r16, 'f64': r64}[prec]
    Rin = r32 if highp_input else R

    def fma(a, b, c, rr=R):
        return rr(a * b + c) if fused else rr(rr(a * b) + c)

    U = {k: (R(v) if k not in ('exposure', 'offset', 'wp') else R(v)) for k, v in u.items()}
    # The luma Dot is full precision in the highp-input variants, so its constants stay float32 there (E-0524).
    c709 = (r32 if highp_input else R)(np.array(SHADER_LUMA709))
    x = Rin(x)
    # u_xlat16_2.x = dot(rgb, vec3(0.2125, 0.7154, 0.0721))
    rr = r32 if highp_input else R
    L = rr(x[:, 0] * c709[0])
    L = fma(x[:, 1], c709[1], L, rr)
    L = R(fma(x[:, 2], c709[2], L, rr))
    # u_xlat16_8.xy = clamp(L * keyLerpData.xz + keyLerpData.yw, 0, 1)
    w1 = np.clip(fma(L, U['lerp'][0], U['lerp'][1]), 0.0, 1.0)
    w2 = np.clip(fma(L, U['lerp'][2], U['lerp'][3]), 0.0, 1.0)
    # k = key1Delta * w1 + key0; k = key2Delta * w2 + k   (vec4)
    k = fma(U['key1'][None, :], w1[:, None], U['key0'][None, :])
    k = fma(U['key2'][None, :], w2[:, None], k)
    kw = k[:, 3]
    # Ls = L * k.w - L ; s = rgb * k.w - Ls ; g = k.xyz * s
    Ls = fma(L, kw, -L)
    s = R(fma(x, kw[:, None], -Ls[:, None], rr))
    g = R(k[:, :3] * s)
    ev = np.maximum(R(U['offset'] + U['exposure']), 0.0)
    g = R(ev * g)
    top = R(U['wp'] + R(SHADER_WP_EPS))
    x3 = np.minimum(g, top)
    n = fma(U['pack'][0], x3, U['pack'][1])
    n = R(x3 * n)
    d = fma(U['pack'][2], x3, U['pack'][3])
    d = fma(x3, d, R(SHADER_ACES_E))
    y = R(n / d)
    y = np.maximum(y, R(SHADER_FLOOR))
    lg = R(np.log2(y))
    lg = R(lg * R(inv_gamma))
    return R(np.exp2(lg))


def reference_model(x, u):
    """grade_reference.py's per-pixel pass, vectorised (unfused float32, shader-form encode)."""
    R = r32
    key0, key1, key2, lerp = u['key0'], u['key1'], u['key2'], u['lerp']
    c = r32(np.array(G.PARAMS['luma709']['value']))
    x = R(x)
    L = R(R(R(x[:, 0] * c[0]) + R(x[:, 1] * c[1])) + R(x[:, 2] * c[2]))
    w1 = np.clip(R(R(L * lerp[0]) + lerp[1]), 0, 1)
    w2 = np.clip(R(R(L * lerp[2]) + lerp[3]), 0, 1)
    k = R(R(key0[None, :] + R(key1[None, :] * w1[:, None])) + R(key2[None, :] * w2[:, None]))
    s = R(R(k[:, 3:4] * x) - R(R(L * k[:, 3]) - L)[:, None])
    g = R(R(k[:, :3] * s) * 1.0)
    P = G.PARAMS
    pack = u['pack']
    top = R(R(R(P['white_point']['value']) + R(P['white_point_epsilon']['value'])) + R(0.001))
    xx = np.minimum(g, top)
    num = R(xx * R(R(pack[0] * xx) + pack[1]))
    den = R(R(xx * R(R(pack[2] * xx) + pack[3])) + R(P['aces_scale']['value']))
    y = np.maximum(R(num / den), R(1e-4))
    return R(np.exp2(R(R(np.log2(y)) * R(P['inv_gamma']['value']))))


def legacy_reference_model(x, u):
    """grade_reference.py before E-0494/E-0495: encode x ** float32(1/2.2), clamp at 50.001."""
    R = r32
    key0, key1, key2, lerp = u['key0'], u['key1'], u['key2'], u['lerp']
    c = np.array((0.212500006, 0.715399981, 0.0720999986))
    x = R(x)
    L = R(x[:, 0] * c[0] + x[:, 1] * c[1] + x[:, 2] * c[2])
    w1 = np.clip(R(R(L * lerp[0]) + lerp[1]), 0, 1)
    w2 = np.clip(R(R(L * lerp[2]) + lerp[3]), 0, 1)
    k = R(R(key0[None, :] + R(key1[None, :] * w1[:, None])) + R(key2[None, :] * w2[:, None]))
    s = R(R(k[:, 3:4] * x) - R(R(L * k[:, 3]) - L)[:, None])
    g = R(R(k[:, :3] * s) * 1.0)
    pack = u['pack']
    xx = np.minimum(g, R(50.001))
    num = R(xx * R(R(pack[0] * xx) + pack[1]))
    den = R(R(xx * R(R(pack[2] * xx) + pack[3])) + 0.14)
    y = np.maximum(R(num / den), R(1e-4))
    return R(R(y) ** REF_INV_GAMMA)


def webapp_model(x, u):
    """Filter Lab research @ 87fc7d8 paintGameGrade after toLight, in float64 (codm.ts)."""
    key0, key1, key2, lerp = u['key0'], u['key1'], u['key2'], u['lerp']
    L = 0.2125 * x[:, 0] + 0.7154 * x[:, 1] + 0.0721 * x[:, 2]
    w1 = np.clip(L * lerp[0] + lerp[1], 0, 1)
    w2 = np.clip(L * lerp[2] + lerp[3], 0, 1)
    k = key0[None, :] + key1[None, :] * w1[:, None] + key2[None, :] * w2[:, None]
    v = (L[:, None] + (x - L[:, None]) * k[:, 3:4]) * k[:, :3]
    a, b, c, d, e = TEXTBOOK_ACES
    v = np.minimum(v, 50.001)
    y = np.maximum(v * (a * v + b) / (v * (c * v + d) + e), 1e-4)
    return np.maximum(y, 0) ** (1 / 2.2)


def aces64(x, pack, wp=50.001):
    x = np.minimum(x, wp)
    return np.maximum(x * (pack[0] * x + pack[1]) / (x * (pack[2] * x + pack[3]) + 0.14), 1e-4)


def frame_to_linear(rgb8, code=None, iters=60):
    """A neutral-code display frame (H,W,3 uint8) -> R11G11B10F scene-linear pixels (N,3).

    Undo the shader's own encode (x ** (1 / 0.4545f)) and tone curve (float64 bisection on the
    game pack), divide out the neutral key (white balance only: saturation 1, zero deltas),
    then round to the RGB111110Float lattice MainRT can hold. Exposure is taken as 1; a frame
    is only a realistic *distribution* of inputs here, not a recovered scene.
    """
    u = shader_uniforms(code or G.NEUTRAL_CODE)
    pack = u['pack']
    y = (rgb8.reshape(-1, 3).astype(np.float64) / 255.0) ** (1.0 / float(np.float32(SHADER_INV_GAMMA)))
    lo = np.zeros_like(y)
    hi = np.full_like(y, 64.0)
    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        below = aces64(mid, pack) < y
        lo = np.where(below, mid, lo)
        hi = np.where(below, hi, mid)
    x = 0.5 * (lo + hi) / u['key0'][None, :3]
    out = np.empty_like(x)
    for ch, mbits in enumerate((6, 6, 5)):
        v = np.maximum(x[:, ch], 2.0 ** -20)
        e = np.floor(np.log2(v))
        e = np.maximum(e, -14)                       # 11/10-bit float denormals share 2^-14
        q = np.round(v * 2.0 ** (mbits - e)) * 2.0 ** (e - mbits)
        out[:, ch] = q
    return out


def to8_gpu(v):
    return np.floor(np.clip(v, 0, 1) * 255 + 0.5).astype(np.int64)


def to8_canvas(v):
    return np.rint(np.clip(v, 0, 1) * 255).astype(np.int64)   # Uint8ClampedArray: ties to even


def compare(a, b):
    d = np.abs(a - b)
    return {'channels_differ_pct': round(100.0 * float(np.mean(d > 0)), 3),
            'pixels_differ_pct': round(100.0 * float(np.mean(np.any(d > 0, axis=1))), 3),
            'max_abs': int(d.max())}


def run(samples=200000, seed=1, frame=None):
    rng = np.random.default_rng(seed)
    if frame is not None:
        from PIL import Image
        x = frame_to_linear(np.asarray(Image.open(frame).convert('RGB')))
    else:
        x = rgb111110_lattice(samples, rng)
    rows = {}
    for name, code in CODES.items():
        u = shader_uniforms(code)
        ref = to8_gpu(legacy_reference_model(x, u))
        f32 = to8_gpu(uber_block(x, u, 'f32', fused=False))
        f32g = to8_gpu(uber_block(x, u, 'f32', fused=False, inv_gamma=REF_INV_GAMMA))
        f16f = to8_gpu(uber_block(x, u, 'f16', fused=True))
        f16u = to8_gpu(uber_block(x, u, 'f16', fused=False))
        f16h = to8_gpu(uber_block(x, u, 'f16', fused=True, highp_input=True))
        web = to8_canvas(webapp_model(x, u))
        rows[name] = {
            'ref_vs_f32': compare(ref, f32),
            'f32_gamma_only': compare(f32g, f32),
            'f32_vs_f16_fused': compare(f32, f16f),
            'f32_vs_f16_unfused': compare(f32, f16u),
            'f16_fused_vs_unfused': compare(f16f, f16u),
            'f16_lowp_vs_highp_input': compare(f16f, f16h),
            'webapp_vs_f32': compare(web, f32),
        }
    return rows


def webapp_inverse_lut():
    """Filter Lab's screenshot inverse, exactly as its codm.ts computes it (float64 ops in the
    same order): x ** (1 / 0.4545f), then the ACES quadratic's non-negative root."""
    import math
    f = G.f32
    s = f(0.14)
    a, b, c, d = (f(v * s) for v in G.PARAMS['aces_pack']['value'])
    e, floor, gamma = f(0.14), f(1e-4), 1 / f(SHADER_INV_GAMMA)

    def inv(y):
        if y <= floor:
            return 0.0
        cap = a / c
        if y >= cap:
            y = cap * (1 - 1e-6)
        A, B, C = y * c - a, y * d - b, y * e
        rt = math.sqrt(max(0.0, B * B - 4 * A * C))
        r1, r2 = (-B + rt) / (2 * A), (-B - rt) / (2 * A)
        x = r1 if r1 > 0 else r2
        return x if x > 0 else 0.0
    return np.array([inv(min(1.0, max(0.0, v / 255)) ** gamma) for v in range(256)])


def golden(n_random_codes=40, n_pixels=1024, seed=11):
    """Share codes, 8-bit inputs and the bytes the exact screenshot preview must produce.

    The preview: 8-bit -> exact inverse transfer -> divide by the neutral white balance ->
    float32 -> uber_block(f32, unfused) -> Uint8ClampedArray rounding. A code whose three
    band keys equal the neutral source returns the input unchanged (the preview's bypass).
    """
    import base64
    rng = np.random.default_rng(seed)
    px = np.concatenate([np.repeat(np.arange(256)[:, None], 3, axis=1),
                         rng.integers(0, 256, size=(n_pixels - 256, 3))]).astype(np.uint8)
    lut = webapp_inverse_lut()
    neutral = shader_uniforms(G.NEUTRAL_CODE)
    wb = neutral['key0'][:3]
    x = r32(lut[px.astype(int)] / wb[None, :])
    codes = dict(CODES)
    for i in range(n_random_codes):
        r = lambda lo, hi: int(rng.integers(lo, hi + 1))
        d0 = r(0, 1000); m1 = r(0, 1000)
        f = [r(0, 4), 1, d0, d0 + r(0, 600), m1, m1 + r(0, 600)]
        for z in range(4):
            sat = r(-1000, 2000) if z == 0 else r(0, 2000)
            f += [r(0, 1000), r(0, 1000), r(-1000, 1000), sat]
        codes[f'random-{i:02d}'] = '_'.join(map(str, f))
    cases = []
    for name, code in codes.items():
        key0, key1, key2, lerp = G.uniforms_from_code(G.parse_code(code))
        u = shader_uniforms(code)
        bands = (np.array(key0), np.array(key0) + np.array(key1),
                 np.array(key0) + np.array(key1) + np.array(key2))
        if all(np.array_equal(r32(k), r32(np.append(wb, 1.0))) for k in bands):
            out = px.copy()
        else:
            out = to8_canvas(uber_block(x, u, 'f32', fused=False)).astype(np.uint8)
        cases.append({'name': name, 'code': code,
                      'keys': [list(map(float, key0)), list(map(float, key1)),
                               list(map(float, key2)), list(map(float, lerp))],
                      'out': base64.b64encode(out.tobytes()).decode()})
    return {
        'about': 'Generated by CODM-research scripts/uber_precision_model.py --emit-golden '
                 '(E-0497). Exact float32 Uber grade block (E-0050, E-0051, E-0494) behind the '
                 'exact inverse transfer and the neutral white-balance divide. No game data.',
        'inputs': base64.b64encode(px.tobytes()).decode(),
        'cases': cases,
    }


def _lattice(x):
    """Round scene-linear pixels to the nearest R11G11B10F value (6/6/5 mantissa bits)."""
    out = np.empty_like(x)
    for ch, mbits in enumerate((6, 6, 5)):
        v = np.maximum(x[:, ch], 2.0 ** -20)
        e = np.maximum(np.floor(np.log2(v)), -14)
        out[:, ch] = np.round(v * 2.0 ** (mbits - e)) * 2.0 ** (e - mbits)
    return out


def _inverse_display(v8, pack):
    """Exact real inverse of the shader transfer for 8-bit values (centre of each byte)."""
    y = (v8 / 255.0) ** (1.0 / float(np.float32(SHADER_INV_GAMMA)))
    a, b, c, d = pack
    A, B, C = y * c - a, y * d - b, y * 0.14
    rt = np.sqrt(np.maximum(B * B - 4 * A * C, 0))
    r1, r2 = (-B + rt) / (2 * A), (-B - rt) / (2 * A)
    x = np.where(r1 > 0, r1, r2)
    return np.where((x > 0) & (y > 1e-4), x, 0.0)


def closed_loop(frame, seed=5):
    """How exact can a screenshot preview be, inside the model? (E-0498)

    The frame is inverted to R11G11B10F scene values (exposure 1), then each value is moved,
    where possible, to another lattice point that renders to the same neutral byte, so the
    'true' scene is not always the centre of its byte. The device renders the neutral source
    S0 and the target S1 in float32 or binary16 (fused/unfused). Predictors: the centre of
    each byte (what a preview does today), and the centre snapped to the lattice with a
    check that it re-renders to S0, each evaluated with each arithmetic.
    """
    from PIL import Image
    rng = np.random.default_rng(seed)
    xc = frame_to_linear(np.asarray(Image.open(frame).convert('RGB')))
    n = shader_uniforms(G.NEUTRAL_CODE)
    devs = {'f32': lambda x, u: uber_block(x, u, 'f32', fused=False),
            'f16-fused': lambda x, u: uber_block(x, u, 'f16', fused=True),
            'f16-unfused': lambda x, u: uber_block(x, u, 'f16', fused=False)}
    S0c = to8_gpu(devs['f32'](xc, n))
    x, done = xc.copy(), np.zeros(len(xc), bool)
    for _ in range(40):
        idx = np.where(~done)[0]
        xj = _lattice(xc[idx] * np.exp(rng.uniform(-0.25, 0.25, size=(len(idx), 3))))
        ok = np.all(to8_gpu(devs['f32'](xj, n)) == S0c[idx], axis=1)
        x[idx[ok]] = xj[ok]
        done[idx[ok]] = True
    moved = float(np.mean(np.any(x != xc, axis=1)))

    def snap(S0, dev):
        best = _lattice(_inverse_display(S0.astype(float), n['pack']) / n['key0'][None, :3])
        for ch, mbits in enumerate((6, 6, 5)):
            for _ in range(2):
                v = np.maximum(best[:, ch], 2.0 ** -20)
                step = 2.0 ** (np.maximum(np.floor(np.log2(v)), -14) - mbits)
                cur = to8_gpu(dev(best, n))
                for k in (-1, 1):
                    cand = best.copy()
                    cand[:, ch] = np.maximum(best[:, ch] + k * step, 0)
                    fix = (to8_gpu(dev(cand, n))[:, ch] == S0[:, ch]) & (cur[:, ch] != S0[:, ch])
                    best[fix, ch] = cand[fix, ch]
        return best
    rows = {'pixels_moved_off_centre_pct': round(100 * moved, 2)}
    for dname, dev in devs.items():
        S0 = to8_gpu(dev(x, n))
        centre = _inverse_display(S0.astype(float), n['pack']) / n['key0'][None, :3]
        snaps = {p: snap(S0, devs[p]) for p in devs}
        for name, code in CODES.items():
            if name == 'reset':
                continue
            u = shader_uniforms(code)
            S1 = to8_gpu(dev(x, u))
            cell = {'centre-f32': float(np.mean(to8_canvas(devs['f32'](centre, u)) == S1))}
            for p in devs:
                cell['snap-' + p] = float(np.mean(to8_canvas(devs[p](snaps[p], u)) == S1))
            rows.setdefault(dname, {})[name] = {k: round(100 * v, 2) for k, v in cell.items()}
    return rows


def exposure_scan(frame, exposures=(1.0, 1.3, 0.77), samples=20000, seed=0):
    """Is a neutral still's exposure identifiable from R11G11B10F lattice alignment? (E-0498)

    Render the frame's scene values at exposure E (float32 device), then for candidate E' on a
    log grid over [0.5, 2] count the channels whose byte interval, divided by E' and the white
    balance, still contains a lattice point. The lattice is invariant under x2, so E is only
    identifiable modulo powers of two.
    """
    from PIL import Image
    rng = np.random.default_rng(seed)
    xc = frame_to_linear(np.asarray(Image.open(frame).convert('RGB')))
    sel = rng.choice(len(xc), min(samples, len(xc)), replace=False)
    n = shader_uniforms(G.NEUTRAL_CODE)
    wb = n['key0'][:3]
    grid = np.exp(np.linspace(np.log(0.5), np.log(2.0), 3001))
    out = {}
    for E in exposures:
        u = dict(n, exposure=E)
        S0 = to8_gpu(uber_block(xc[sel], u, 'f32', fused=False)).astype(float)
        lo = _inverse_display(np.clip(S0 - 0.5, 0, 255), n['pack']) / wb
        hi = _inverse_display(np.clip(S0 + 0.5, 0, 255), n['pack']) / wb
        use = (S0 > 12) & (S0 < 235)
        mb = np.broadcast_to(np.array([6, 6, 5]), S0.shape)[use]
        score = []
        for e in grid:
            a, b = lo[use] / e, hi[use] / e
            step = 2.0 ** (np.floor(np.log2(np.maximum(a, 1e-12))) - mb)
            score.append(float(np.mean(np.ceil(a / step) * step <= b)))
        score = np.array(score)
        top = [round(float(grid[i]), 4) for i in np.argsort(score)[-4:][::-1]]
        out[str(E)] = {'best': top, 'best_score': round(float(score.max()), 4),
                       'median_score': round(float(np.median(score)), 4)}
    return out


def exposure_mismatch(frame, exposures=(1.0, 1.1, 1.3, 0.8)):
    """What does an unknown exposure cost a preview that assumes 1? (E-0498)

    Scene = the frame's centre-of-byte inverse (exposure 1). The float32 device renders the
    neutral source and the target at exposure E; the predictor inverts the neutral byte with
    E = 1 (centre, and centre snapped to the lattice) and renders the target at E = 1.
    """
    from PIL import Image
    xc = frame_to_linear(np.asarray(Image.open(frame).convert('RGB')))
    n = shader_uniforms(G.NEUTRAL_CODE)

    def dev(x, u, E):
        return uber_block(x, dict(u, exposure=E), 'f32', fused=False)
    out = {}
    for E in exposures:
        S0 = to8_gpu(dev(xc, n, E))
        est = _inverse_display(S0.astype(float), n['pack']) / n['key0'][None, :3]
        snapped = _lattice(est)
        for name in ('simple-sat-neg500', 'mid-red', 'mid-cyan', 'apex'):
            u = shader_uniforms(CODES[name])
            S1 = to8_gpu(dev(xc, u, E))
            out.setdefault(str(E), {})[name] = {
                'centre': round(100 * float(np.mean(to8_canvas(dev(est, u, 1.0)) == S1)), 2),
                'snap': round(100 * float(np.mean(to8_canvas(dev(snapped, u, 1.0)) == S1)), 2)}
    return out


def selftest():
    rng = np.random.default_rng(7)
    x = rgb111110_lattice(4000, rng)
    for code in (G.NEUTRAL_CODE, CODES['apex'], CODES['simple-sat-neg500'], CODES['mid-cyan']):
        u = shader_uniforms(code)
        uni = G.uniforms_from_code(G.parse_code(code))
        # 1. the vectorised reference is grade_reference.py, bit for bit
        vec = reference_model(x[:300], u)
        one = np.array([G.grade_display_from_linear(tuple(p), uni) for p in x[:300]])
        assert np.array_equal(vec, one), 'reference_model drifted from grade_reference.py'
        # 2. the shader block in float32 (unfused) IS that reference, bit for bit
        assert np.array_equal(uber_block(x, u, 'f32', fused=False), reference_model(x, u)), \
            'uber_block(f32) and grade_reference.py disagree'
    # 3. literal decoding: the %.9g spellings round-trip to the float32 values claimed
    assert np.float32(0.45449999).view(np.uint32) == 0x3ee8b439
    assert np.float32(1 / 2.2).view(np.uint32) == 0x3ee8ba2f
    assert '%.9g' % np.float32(0.4545) == '0.45449999'
    assert '%.9g' % np.float32(1 / 2.2) == '0.454545468'
    assert '%.9g' % np.float32(0.14) == '0.140000001'
    # 4. binary16 helper: 1.0364930629730225 (neutral key0.r) is not representable in half
    assert r16(1.0364930629730225) == 1.0361328125
    # 5. the golden fixture's inverse table is what Filter Lab computes (spot values)
    lut = webapp_inverse_lut()
    assert lut[0] == 0.0 and lut[255] > 7.0 and np.all(np.diff(lut[4:]) > 0)
    print('selftest ok')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--samples', type=int, default=200000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--emit-golden', metavar='PATH', help='write the Filter Lab parity fixture')
    ap.add_argument('--closed-loop', metavar='PNG', help='screenshot-preview ceiling inside the model')
    ap.add_argument('--exposure-scan', metavar='PNG', help='exposure from lattice alignment')
    ap.add_argument('--exposure-mismatch', metavar='PNG', help='cost of assuming exposure 1')
    ap.add_argument('--frame', help='neutral-code RGB still (PNG) to use as the input distribution; '
                    'keep it in workspace/ (rule 2)')
    a = ap.parse_args(argv)
    if a.selftest:
        selftest()
        return 0
    if a.closed_loop:
        print(json.dumps(closed_loop(a.closed_loop), indent=1))
        return 0
    if a.exposure_scan:
        print(json.dumps(exposure_scan(a.exposure_scan), indent=1))
        return 0
    if a.exposure_mismatch:
        print(json.dumps(exposure_mismatch(a.exposure_mismatch), indent=1))
        return 0
    if a.emit_golden:
        with open(a.emit_golden, 'w') as fh:
            json.dump(golden(), fh, separators=(',', ':'))
            fh.write('\n')
        return 0
    rows = run(a.samples, a.seed, a.frame)
    if a.json:
        print(json.dumps(rows, indent=1))
        return 0
    cols = list(next(iter(rows.values())).keys())
    print('% of 8-bit channels that differ (max |diff|), %d R11G11B10F pixels, seed %d'
          % (a.samples, a.seed))
    print('code'.ljust(20) + ''.join(c.ljust(26) for c in cols))
    for name, r in rows.items():
        print(name.ljust(20) + ''.join(
            ('%.3f%% (%d)' % (r[c]['channels_differ_pct'], r[c]['max_abs'])).ljust(26) for c in cols))
    return 0


if __name__ == '__main__':
    sys.exit(main())
