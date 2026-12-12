#!/usr/bin/env python3
"""The displayed CODM colour grade as one executable reference: share code -> 8-bit pixel.

This module is the single-file port target for a web preview (Filter Lab). It reads no game
bytes and needs no dependencies; every constant below is either read from A-1.10's `.rodata`
(as float32), taken from a cited Evidence.md entry, or marked ASSUMPTION where the build is
still unread. Those three cases are labelled inline, and `PARAMS` records the provenance so a
caller can print it.

The pipeline, in the order the game applies it (see docs/GRADE_REFERENCE.md for the citations):

    display pixel  --^(1/0.4545f), inverse ACES-->  scene-linear rgb
    L      = Rec.709 luma(rgb)
    w1     = saturate(L*keyLerp.x + keyLerp.y)      # dark -> mid
    w2     = saturate(L*keyLerp.z + keyLerp.w)      # mid -> bright
    key    = key0 + key1Delta*w1 + key2Delta*w2
    rgb    = lerp(L, rgb, key.w)                    # saturation first
    rgb    = key.rgb * rgb                          # tint + brightness
    rgb    = max(exposure, 0) * rgb
    rgb    = min(rgb, (whitePoint + 0.001) + 0.001) # CPU upload adds one, the shader another
    pack   = stored_aces * 0.14  # CPU upload, E-0056
    rgb    = max(rgb*(pack.x*rgb + pack.y) / (rgb*(pack.z*rgb + pack.w) + 0.14), 1e-4)
    display = exp2(log2(rgb) * 0.4545f)             # the shader literal 0.45449999, E-0494

On a phone GPU the shader runs every one of these lines in mediump (E-0494), i.e. binary16
on Mali/Adreno; this module is the float32 reading. scripts/uber_precision_model.py measures
the difference (E-0496).

That is the whole grade. There is no LUT (E-0050) and no second encode (E-0224).

Usage:
    python3 scripts/grade_reference.py            # self-check + the shipped-literal table
    from grade_reference import COLORS, GradeParams, grade_code, encode_code
"""

from __future__ import annotations

import json
import math
import re
import struct
from fractions import Fraction
import sys

# --------------------------------------------------------------------------------------------
# Provenance ledger. Every number the model uses appears here with where it came from.
# "rodata" = read out of A-1.10 in this repo's venv (reproducer: scripts/grade_reference_dump.py);
# "E-nnnn" = a cited Evidence.md entry; "literature" = a value the game does not ship but that a
# preview needs to look like the game (display transfer); "ASSUMPTION" = still unread in A-1.
# --------------------------------------------------------------------------------------------
PARAMS: dict[str, dict] = {
    "aces_pack": {
        "value": (17.928499221801758, 0.2142850011587143,
                  17.357099533081055, 4.214280128479004),
        "hex": ("0x418f6d91", "0x3e5b6d87", "0x418adb57", "0x4086db62"),
        "source": "A-1.10 .rodata 0x0031be30, loaded by RuntimeData.Default()",
        "level": "L3",
        "cites": "E-0189 (E-0056, E-0072, E-0088, E-0093)",
    },
    "aces_scale": {
        "value": 0.14,
        "hex": "0x3e0f5c29",
        "source": "A-1.10 .rodata 0x003bdd84, added in SetACESParam",
        "level": "L3",
        "cites": "E-0166",
    },
    "white_point": {
        "value": 50.0,
        "hex": "0x42480000",
        "source": "A-1.10 mov w9,#0x42480000 in RuntimeData.Default()",
        "level": "L3",
        "cites": "E-0189",
    },
    "white_point_epsilon": {
        "value": 0.001,
        "hex": "0x3a83126f",
        "source": "A-1.10 .rodata 0x003beb78, fadd-ed onto whitePoint in SetACESParam; the Uber "
                  "text adds its own 0.00100000005 to _aces_whitePoint_scalar again (E-0494)",
        "level": "L3",
        "cites": "E-0166",
    },
    "inv_gamma": {
        "value": 0.45449998974800110,
        "hex": "0x3ee8b439",
        "source": "CODM/PostEffect/Uber (A-1.4 path ID 26), all 448 GLES3 grade programs: "
                  "exp2(log2(y) * 0.45449999). HLSLcc prints float32 immediates with %.9g "
                  "(0.140000001 = 0.14f in the same block), so the literal is float32(0.4545)",
        "level": "L3",
        "cites": "E-0494 (shader text; corrects the E-0051/E-0166/E-0168/E-0285 reading that the "
                 "encode uses .rodata 0x3bdd38 = float32 1/2.2 = 0x3ee8ba2f, which is a CPU-side "
                 "constant of Unity's LinearToGammaSpaceExact, E-0471 on PR #244)",
    },
    "luma709": {
        "value": (0.212500006, 0.715399981, 0.0720999986),
        "source": "Uber fragment constants, as compiled",
        "level": "L3",
        "cites": "E-0050",
    },
    "luma601": {
        # Stored binary32 coefficients for the multiply and two fmadds (E-0205, E-0333).
        "value": (0.29899999499320984, 0.5870000123977661, 0.11400000005960464),
        "source": "the zone-key dot product in Color.grayscale",
        "level": "L3",
        "cites": "E-0046, E-0205, E-0333",
    },
    "constrain_upper": {
        "value": (1.0, 2.0, 5.0, 5.0),
        "source": "A-1.10 .rodata 0x00314af0, bit and fcmgt against (bri, sat, min, max)",
        "level": "L3",
        "cites": "E-0158, E-0185, E-0212",
    },
    "constrain_lower": {
        "value": (-1.0, 0.0, 0.0, 0.0),
        "source": "A-1.10 .rodata 0x003118f0 is on a page that does not decode (E-0212, T-41). "
                  "A-2.7's ConstrainValue is plain and clamps to exactly these four values "
                  "(fmov s1,#-1.0 / movi d1,#0), and A-2 is otherwise identical on this path",
        "level": "ASSUMPTION for A-1 (L3 for A-2)",
        "cites": "E-0205 (A-2 immediates), E-0212, E-0222, T-41",
    },
    "range_repair": {
        "value": 0.01,
        "hex": "0x3c23d70a",
        "source": "A-1.10 .rodata 0x003be190, the +0.01f written by ConstrainKeys",
        "level": "L3",
        "cites": "E-0212 (E-0163, E-0222)",
    },
    "swatch_pitch_deg": {
        "value": 45.0,
        "source": "BRColorLabView serialized field +0x24c",
        "level": "L3",
        "cites": "E-0044, E-0163; the value itself is prefab data, L1 per issue #53",
    },
    "display_transfer": {
        "value": "pure power (x**(1/0.4545f) in, exp2(log2(x)*0.4545f) out), about gamma 2.2",
        "source": "no EGL_GL_COLORSPACE_KHR / no VK sRGB swapchain format on the SDR path",
        "level": "L2",
        "cites": "E-0213 (linear in), E-0224 (gamma 2.2 out), E-0215 (RT branch cancels)",
    },
    "exposure_default": {
        "value": 1.0,
        "source": "not in this model: exposure is a separate stage that a share code never "
                  "writes. E-0216: an override reaches Uber only through the four BCGS "
                  "uniforms. Callers pass their own gain",
        "level": "L3",
        "cites": "E-0059, E-0187, E-0226 (CPU), E-0217, E-0208 (CSAE)",
    },
}

# ---------------------------------------------------------------------------------------------
# float32 helpers. The game is float32 end to end; a preview that works in float64 will differ
# in the last bit and, at the fcvtzs save step, in the last unit. Truncation is toward zero.
# ---------------------------------------------------------------------------------------------


def f32(x: float) -> float:
    """Round to the nearest float32 (the precision the game's CPU maths and shader use)."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


def trunc_i32(x: float) -> int:
    """C-style float -> int, truncating toward zero (AArch64 fcvtzs), as the save paths do."""
    return int(x)  # Python's int() on a float truncates toward zero


def u32(x: float) -> int:
    return struct.unpack("<I", struct.pack("<f", f32(x)))[0]


def _f32_neighbours(y: float):
    bits = struct.unpack("<I", struct.pack("<f", y))[0]
    out = [y]
    for nb in (bits - 1, bits + 1):
        if 0 <= nb <= 0xFFFFFFFF:
            v = struct.unpack("<f", struct.pack("<I", nb))[0]
            if v == v and abs(v) != math.inf:
                out.append(v)
    return out


def round_f32_exact(q) -> float:
    """Round an exact rational to the nearest float32, ties to even (no double-rounding)."""
    y = f32(float(q))
    best = None
    for v in _f32_neighbours(y):
        d = abs(Fraction(v) - q)
        even = struct.unpack("<I", struct.pack("<f", v))[0] & 1 == 0
        key = (d, not even)
        if best is None or key < best[0]:
            best = (key, v)
    return best[1]


def fma32(a: float, b: float, c: float) -> float:
    """AArch64 `fmadd s, s, s, s`: a*b + c with a single float32 rounding (E-0495)."""
    return round_f32_exact(Fraction(a) * Fraction(b) + Fraction(c))


def _sat(x: float) -> float:
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def luma709(rgb) -> float:
    k = PARAMS["luma709"]["value"]
    return rgb[0] * k[0] + rgb[1] * k[1] + rgb[2] * k[2]


def luma601(rgb) -> float:
    """A-1/A-2: multiply green first, then a fused red add and a fused blue add.

    `fmul s1, g, 0.587; fmadd s1, r, 0.299, s1; fmadd s1, b, 0.114, s1` in both
    GetRuntimeKeyValue (0x9983720) and ApplyMasterOnRuntimeData (0x998337c), E-0495.
    """
    kr, kg, kb = PARAMS["luma601"]["value"]
    r, g, b = rgb
    return fma32(b, kb, fma32(r, kr, f32(g * kg)))


def band_tint_rgb(col):
    """Tint at unit brightness. E-0333: dividing by the rounded reciprocal matters."""
    lum = luma601(col)
    # Python raises on 1/0 where the native fdiv returns signed infinity
    # (e.g. an out-of-sector Hue produced a black key). Not an input clamp.
    inv = f32(1.0 / lum) if lum else math.copysign(math.inf, lum)
    return tuple(f32(c / inv) for c in col)


# ---------------------------------------------------------------------------------------------
# 1. Share code <-> 22 integers
# ---------------------------------------------------------------------------------------------

# Field order, read from ApplyPlanProfileCode / GetPlanProfileCode (E-0063, E-0064, E-0180).
FIELDS = (
    "ProfileIdx",
    "ProfileFlag",      # keyed {plan}_Profile{field0}; its integer value is only tested for
                        # existence, so it never changes the look (E-0156)
    "Range0", "Range1", "Range2", "Range3",
    "Master0", "Master1", "Master2", "Master3",
    "Dark0", "Dark1", "Dark2", "Dark3",
    "Middle0", "Middle1", "Middle2", "Middle3",
    "Bright0", "Bright1", "Bright2", "Bright3",
)

# The neutral code a fresh install exports: default Range, four neutral groups (E-0045, E-0164).
NEUTRAL_CODE = "0_1_30_300_1000_1500_" + "_".join(["0_0_0_1000"] * 4)

# E-0151 disassembled the digit and sign tests as raw byte-range compares (0x30-0x39, 0x2b,
# 0x2d), so those are ASCII-only at L3; using Python's int(str) directly over-accepts any
# Unicode decimal-digit character (category Nd: Arabic-Indic, fullwidth, Devanagari, ...),
# which the game's parser cannot reach (T-72 / E-0346). The leading/trailing skip instead calls
# a function the disassembly names IsWhiteSpace; that callee's own table was not independently
# re-read in this session, so the set below (the documented .NET Char.IsWhiteSpace characters)
# is an L2 assumption, not a re-disassembly, kept separate from the L3 ASCII digit/sign ranges.
# E-0383 later located the Mono category table the build ships: it predates Unicode 6.3, so
# U+180E (MONGOLIAN VOWEL SEPARATOR) is Zs there and counts as whitespace; it is added below.
_DOTNET_WHITESPACE = (
    "\t\n\x0b\x0c\r "
    "\x85\xa0\u1680\u180e"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000"
)
_FIELD_RE = re.compile(
    "^[" + _DOTNET_WHITESPACE + "]*([+-]?[0-9]+)[" + _DOTNET_WHITESPACE + "]*$"
)


def parse_code(code: str) -> list[int]:
    """The game's own grammar (E-0149 to E-0151, E-0346), not Filter Lab's stricter one.

    Split on '_', require exactly 22 parts, and parse each field as
    ``[dotnet-whitespace]*[+|-]?[0-9]+[dotnet-whitespace]*`` -- ASCII sign and digits only
    (L3), padded by the fuller .NET whitespace set rather than plain ASCII space or
    ``str.strip()`` (L2 assumption, E-0346). The game has **no range checks**: out-of-range
    values are stored as parsed and only clamped later, in ColorKey.ConstrainValue. A preview
    that wants to look like the game must therefore clamp at the same place, not at parse time.
    """
    parts = str(code).split("_")
    if len(parts) != 22:
        raise ValueError(f"expected 22 '_'-separated parts, got {len(parts)}")
    out = []
    for i, p in enumerate(parts):
        m = _FIELD_RE.match(p)
        if not m:
            raise ValueError(f"field {i} ({FIELDS[i]}) is not an integer: {p!r}")
        v = int(m.group(1), 10)
        if not -2**31 <= v < 2**31:
            raise ValueError(f"field {i} ({FIELDS[i]}) overflows Int32: {p!r}")
        out.append(v)
    return out


def encode_code(values) -> str:
    """The inverse: the 22 stored ints joined by '_' (Share copies them verbatim, E-0155)."""
    if len(values) != 22:
        raise ValueError("encode_code needs exactly 22 values")
    return "_".join(str(int(v)) for v in values)


# ---------------------------------------------------------------------------------------------
# 2. Panel integers -> the three zone keys and the Range vector (E-0044 to E-0046)
# ---------------------------------------------------------------------------------------------


def hsv_to_rgb(h: float, s: float, v: float = 1.0):
    """Unclamped swatch RGB (E-0324). Only the two adjacent extra sectors wrap."""
    h, s, v = f32(h), f32(s), f32(v)
    if s == 0.0:
        return (v, v, v)
    h6 = f32(h * 6.0)
    sector = int(h6 // 1)
    if v == 0.0 or not -1 <= sector <= 6:
        return (0.0, 0.0, 0.0)
    frac = f32(h6 - sector)
    # FMSUB rounds 1 - s*x once, not once at the product and again at subtraction.
    p = f32(v * f32(1.0 - s))
    q = f32(v * f32(1.0 - s * frac))
    t = f32(v * f32(1.0 - s * f32(1.0 - frac)))
    return ((v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q))[sector % 6]


def rgb_to_hsv(r: float, g: float, b: float) -> tuple[float, float, float]:
    """A-1.10 RGBToHSV on finite swatch RGB. Round the division *before* adding the sextant."""
    r, g, b = f32(r), f32(g), f32(b)
    if b > g and b > r:
        v, a, c, offset = b, r, g, 4
    elif g > r:
        v, a, c, offset = g, b, r, 2
    else:
        v, a, c, offset = r, g, b, 0
    d = f32(v - min(a, c))
    if v == 0.0 or d == 0.0:
        return (0.0, 0.0, v)
    h6 = f32(f32(f32(a - c) / d) + offset)
    h = f32(h6 / 6.0)
    return (f32(h + 1.0) if h < 0.0 else h, f32(d / v), v)


def color_key(group, tinted_zone: bool):
    """One Customize Color group -> (tint_colour, brightness, saturation), the ColorKey fields.

    Field order in the code is (hue, tint, brightness, saturation) per group (E-0180):
      * the swatch colour is HSVToRGB(hue/1000, tint/1000, 1) (E-0044);
      * a zone's own Rec.601 luma scales its colour, which is the "tint also darkens" effect
        (E-0046; for the binary32 operation order see E-0333);
      * brightness stays a separate scalar and becomes a (1 + b) gain when the key is packed.
    Keeping them apart matters: ApplyMasterOnRuntimeData applies each key's own (1 + b) once,
    so folding brightness into the stored colour here would apply the Simple gain twice.
    """
    hue, tint, bright, sat = (f32(f32(v) / 1000.0) for v in group)
    col = hsv_to_rgb(hue, tint, 1.0)
    if tinted_zone:
        col = band_tint_rgb(col)
    return col, bright, sat


def constrain(value: float, lo: float, hi: float) -> float:
    """ARM fcmgt/fcmgt+bit: NaN compares false both ways, so a NaN passes through untouched."""
    v = f32(value)
    if v != v:                      # NaN: both compares are false, so neither bit applies
        return v
    if v > hi:
        v = hi
    if lo > v:
        v = lo
    return v


def constrain_key(key):
    """ColorKey.ConstrainValue: one 4-lane clamp of (bri, sat, min, max) (E-0158, E-0212).

    Only the (brightness, saturation) lanes belong to a band key; the two luma lanes are the
    Range fields and are clamped by range_keys(). A key built from a share code never has its
    own min/max written (E-0212), so there is nothing to clamp on those two lanes here.
    """
    col, bri, sat = key
    lo = PARAMS["constrain_lower"]["value"]
    hi = PARAMS["constrain_upper"]["value"]
    bri = constrain(bri, lo[0], hi[0])
    sat = constrain(sat, lo[1], hi[1])
    return col, bri, sat


def range_keys(r0: int, r1: int, r2: int, r3: int):
    """Share-code fields 2..5 -> (darkMax, midMin, midMax, brightMin), with the clamp and repair.

    E-0212: each field is R/1000, stored Range0 -> dark.max, Range1 -> mid.min, Range2 ->
    mid.max, Range3 -> bright.min; dark.min and bright.max are never written from a code.
    ConstrainValue then clamps each to [lo, 5], and ConstrainKeys repairs an inverted or equal
    split by writing the neighbour's bound + 0.01f, in this order (nothing is re-clamped, so a
    repaired value may exceed 5).
    """
    lo = PARAMS["constrain_lower"]["value"][2]       # the Range lanes share the same lower bound
    hi = PARAMS["constrain_upper"]["value"][2]
    d = constrain(f32(f32(r0) / 1000.0), lo, hi)
    m0 = constrain(f32(f32(r1) / 1000.0), lo, hi)
    m1 = constrain(f32(f32(r2) / 1000.0), lo, hi)
    b0 = constrain(f32(f32(r3) / 1000.0), lo, hi)
    # E-0212: nothing is clamped after the repair, so a repaired bound may exceed 5.0
    step = f32(PARAMS["range_repair"]["value"])   # 0.01f, added in float32 (E-0548)
    if not (d < m0):
        m0 = f32(d + step)
    if not (m0 < m1):
        m1 = f32(m0 + step)
    if not (m1 < b0):
        b0 = f32(m1 + step)
    return d, m0, m1, b0


def key_lerp(r0: int, r1: int, r2: int, r3: int):
    """CaculateRuntimeKeyLerpValue (E-0212): the two saturate ramps as (x, y, z, w)."""
    d, m0, m1, b0 = range_keys(r0, r1, r2, r3)
    a = f32(m0 - d)
    b = f32(b0 - m1)
    return (
        f32(f32(1.0) / a), f32(f32(-d) / a),
        f32(f32(1.0) / b), f32(f32(-m1) / b),
    )


# ---------------------------------------------------------------------------------------------
# 3. White balance: masterTemperature -> a neutralised RGB multiplier (E-0172, E-0209)
# ---------------------------------------------------------------------------------------------

# The shipped master temperature. The constructor writes 6500 K (E-0282 / E-0284 on the open
# PR #154 branch); every shipped BCGS record carries 6500 too (E-0089, E-0214).
SHIPPED_TEMPERATURE = 6500.0


def white_balance_temperature(t, balance_point=6500.0, max_kelvin=15000.0):
    """`WhiteBalanceToColorTemperature`, re-read from both arms of the branch (E-0303).

    The entry test is `fcmp s0, s1; b.mi 0x998330c`, so `0x998330c` is the **t < balancePoint**
    arm. Both arms are `(s1 - s0)/d * m + s1` with `s1 = 6500`:

        t <  6500  0x998330c  s0 = s1 - t; s2 = s2 - s1 (8500, `0x9983310`);
                              s0 = s0/s1 (6500); s0 = s0*s2 + s1
                              => 6500 + (6500 - t) * 8500/6500
        t >= 6500  0x99832f4  s0 = t - s1; s2 = s2 - s1 (8500); s0 = -s0;
                              s0 = s0/s2; s0 = s0*s1 + s1
                              => 6500 + (6500 - t) * 6500/8500

    which is E-0172's table, continuous and strictly decreasing through 6500 K: a *lower* master
    temperature asks for a *cooler* CCT. `t = 0 -> 15000`, `t = 15000 -> -13076.9`, and the
    negative end is floored by the callee's `K < 1000` guard (E-0209).

    E-0296 read these arms the other way round and claimed the table contradicted the code; that
    entry is withdrawn (E-0303). Only the `t^2` coefficient of one CCT branch was ever wrong: the
    binary holds `0.000633715` (`0x3be3c8`), not the `0.000633687` E-0209 transcribed.
    """
    t = f32(t)
    k0 = f32(balance_point)
    kmax = f32(max_kelvin)
    if t < k0:                                            # b.mi -> 0x998330c
        return f32(f32(f32(f32(k0 - t) / k0) * f32(kmax - k0)) + k0)
    return f32(f32(f32(f32(k0 - t) / f32(kmax - k0)) * k0) + k0)


# The 23 float32 coefficients of CorrelatedColorTemperatureToRGB, with the .rodata address each
# `ldr s` reads in A-1.10 (E-0209, re-read by disassembly in E-0495). Stored as float32 values.
_CCT = {k: f32(v) for k, v in {
    "split": 6.57,                                                    # 0x3be0e0
    "g0": -399.809, "g1": 414.271, "g2": 111.543,                     # 0x3bdf70 0x3bd7ec 0x3bdd48
    "gd0": 2779.24, "gd1": 164.143, "gd2": 84.7356,                   # 0x3bd8dc 0x3be3d0 0x3bd740
    "r0": 1.35651, "r1": 0.216422, "r2": 0.000633715,                 # 0x3bea50 0x3bde08 0x3be3c8
    "rd0": -3.24223, "rd1": 0.918711,                                 # 0x3bdf6c 0x3be1a8
    "G0": 1370.38, "G1": 734.616, "G2": 0.689955,                     # 0x3be3cc 0x3be274 0x3bd6a0
    "Gd0": -4625.69, "Gd1": 1699.87,                                  # 0x3be334 0x3bdd44
    "b0": 348.963, "b1": -523.53, "b2": 183.62,                       # 0x3bdecc 0x3be1ac 0x3bd7f0
    "bd0": 2848.82, "bd1": -214.52, "bd2": 78.8614,                   # 0x3bd7f4 0x3be7bc 0x3bec44
}.items()}


def cct_to_rgb(kelvin: float):
    """A-1.10's native CorrelatedColorTemperatureToRGB fit, re-implemented in float32 (E-0209).

    Coefficients are the 23 immediates E-0209 read out of `.text 0x348e2b4`, each re-checked
    against its `.rodata` word in E-0303. `K` is clamped to 40000 and `t = K/1000` (or 1.0 when
    `K < 1000`, which is what makes every master temperature past ~13693 K render identically);
    the branch point is `t < 6.57`. The `t^2` coefficient of the upper branch is `0.000633715`
    (`0x3be3c8`), not the `0.000633687` E-0209 first transcribed: a 1.2e-9 difference that
    changes the white-balance vector bitwise at 6434 of 15001 temperatures, none published.
    """
    K = f32(kelvin)
    # 0x348e2b4..0x348e440 (E-0495): fcsel min(K, 40000); t = K/1000 unless K < 1000;
    # t2 = fmul(t, t); every polynomial is two `fmadd`s on float32 coefficients loaded from
    # .rodata (one rounding each), numerator and denominator are divided once.
    if K > 40000.0:
        K = f32(40000.0)
    t = f32(1.0) if f32(kelvin) < 1000.0 else f32(K / 1000.0)
    t2 = f32(t * t)
    c = _CCT
    if t < c["split"]:
        r = f32(1.0)
        g = f32(fma32(t2, c["g2"], fma32(t, c["g1"], c["g0"])) /
                fma32(t2, c["gd2"], fma32(t, c["gd1"], c["gd0"])))
    else:
        r = f32(fma32(t2, c["r2"], fma32(t, c["r1"], c["r0"])) / fma32(t, c["rd1"], c["rd0"]))
        g = f32(fma32(t2, c["G2"], fma32(t, c["G1"], c["G0"])) / fma32(t, c["Gd1"], c["Gd0"]))
    if t > c["split"]:
        b = f32(1.0)
    else:
        b = f32(fma32(t2, c["b2"], fma32(t, c["b1"], c["b0"])) /
                fma32(t2, c["bd2"], fma32(t, c["bd1"], c["bd0"])))
    out = []
    for c in (r, g, b):
        if c != c:
            c = 0.0
        out.append(0.0 if c < 0.0 else 1.0 if c > 1.0 else c)
    return tuple(out)


#: The master-temperature span the shipped UI advertises; the shipped value is 6500 (E-0089).
TEMPERATURE_SPAN = (0.0, 15000.0)
#: Last integer temperature whose white balance still moves: past this the callee's `K < 1000`
#: guard pins `t` to 1.0 and the vector is the constant `(3.0883, 0.1285, 0.0103)` (E-0304).
TEMPERATURE_LAST_USEFUL = 13692

IDENTITY_WB = (1.0, 1.0, 1.0)


def white_balance(temperature=SHIPPED_TEMPERATURE):
    """The white-balance multiplier `ApplyMasterOnRuntimeData` multiplies in: rgb / Rec.601.

    `temperature=None` returns the identity, which is what a document that leaves the white
    balance out of its worked example is implicitly assuming (and what E-0209 refutes).
    """
    if temperature is None:
        return IDENTITY_WB
    rgb = cct_to_rgb(white_balance_temperature(temperature))
    L = f32(luma601(rgb))
    return tuple(f32(c / L) for c in rgb)


# ---------------------------------------------------------------------------------------------
# 4. The four uniforms (E-0176 to E-0178, E-0212)
# ---------------------------------------------------------------------------------------------


def apply_master(key, master_key, wb):
    """BCGSColorGradingSetting.ApplyMasterOnRuntimeData: fold Simple + white balance into a zone.

    Operation order as disassembled (E-0495): GetRuntimeKeyValue (0x9983720) first makes the
    band's runtime colour `(1 + bri) * col`; ApplyMasterOnRuntimeData (0x998337c) then builds
    `((wb * master.col) * (1 + master.bri))` per channel and multiplies the band colour by it.
    The alpha lane is `zone.sat + (simple.sat - 1)` (E-0046), with no post-fold clamp (E-0327).
    Float32 multiplication is not associative, so the order decides the last bit of each key.
    """
    col, bri, sat = key
    m_col, m_bri, m_sat = master_key
    gain = f32(1.0 + bri)                              # fadd s4, bri, #1.0
    m_gain = f32(m_bri + 1.0)                          # fadd s3, m.bri, #1.0
    out_rgb = tuple(f32(f32(gain * col[i]) * f32(f32(wb[i] * m_col[i]) * m_gain))
                    for i in range(3))
    out_sat = f32(sat + f32(m_sat - 1.0))  # no post-fold clamp (E-0327)
    return out_rgb, out_sat


def uniforms_from_code(values, temperature: float = SHIPPED_TEMPERATURE):
    """Share-code integers -> (key0, key1Delta, key2Delta, keyLerp), the four uploaded vec4s."""
    master = color_key(values[6:10], tinted_zone=False)
    dark = color_key(values[10:14], tinted_zone=True)
    mid = color_key(values[14:18], tinted_zone=True)
    bright = color_key(values[18:22], tinted_zone=True)
    # ConstrainKeys visits the three bands, not the Simple key (E-0326).
    dark = constrain_key(dark)
    mid = constrain_key(mid)
    bright = constrain_key(bright)

    wb = white_balance(temperature)
    Wd = apply_master(dark, master, wb)
    Wm = apply_master(mid, master, wb)
    Wb = apply_master(bright, master, wb)

    key0 = Wd[0] + (Wd[1],)                       # (r, g, b, w)
    key1 = tuple(f32(Wm[0][i] - Wd[0][i]) for i in range(3)) + (f32(Wm[1] - Wd[1]),)
    key2 = tuple(f32(Wb[0][i] - Wm[0][i]) for i in range(3)) + (f32(Wb[1] - Wm[1]),)
    return key0, key1, key2, key_lerp(values[2], values[3], values[4], values[5])


# ---------------------------------------------------------------------------------------------
# 5. Per-pixel grade (E-0050, E-0051) -- the part to port to GLSL/JS line for line
# ---------------------------------------------------------------------------------------------


def aces_curve(rgb, aces=None, scale=None, white_point=None, epsilon=None):
    """The Uber tone map, exactly: clamp to whitePoint+0.001, rational fit, max(., 1e-4)."""
    P = PARAMS
    aces = aces if aces is not None else P["aces_pack"]["value"]
    scale = scale if scale is not None else P["aces_scale"]["value"]
    white_point = white_point if white_point is not None else P["white_point"]["value"]
    epsilon = epsilon if epsilon is not None else P["white_point_epsilon"]["value"]
    # aces contains stored profile fields, not the uploaded shader uniform (E-0056).
    pack = tuple(f32(f32(v) * f32(scale)) for v in aces)
    # SetACESParam uploads whitePoint + 0.001f; the shader adds 0.00100000005 again (E-0494).
    top = f32(f32(f32(white_point) + f32(epsilon)) + f32(0.001))
    out = []
    for x in rgb:
        x = f32(x)
        if x > top:
            x = top
        num = f32(x * f32(f32(pack[0] * x) + pack[1]))
        den = f32(f32(f32(x * f32(f32(pack[2] * x) + pack[3]))) + f32(scale))  # 0.140000001
        y = f32(num / den) if den != 0.0 else 0.0
        if y < f32(1e-4):
            y = f32(1e-4)
        out.append(y)
    return tuple(out)


def grade_linear(rgb, uniforms, exposure: float = 1.0):
    """Grade one *scene-linear* pixel. Returns linear light, before the display encode."""
    key0, key1, key2, lerp = uniforms
    r, g, b = (f32(c) for c in rgb)
    # dot(rgb, (0.212500006, 0.715399981, 0.0720999986)) with each product and sum rounded to
    # float32, the same reading as tools/webapp/grade.mjs and Filter Lab (E-0497)
    k = tuple(f32(v) for v in PARAMS["luma709"]["value"])
    L = f32(f32(f32(r * k[0]) + f32(g * k[1])) + f32(b * k[2]))
    w1 = _sat(f32(f32(L * lerp[0]) + lerp[1]))
    w2 = _sat(f32(f32(L * lerp[2]) + lerp[3]))
    k = [f32(f32(key0[i] + f32(key1[i] * w1)) + f32(key2[i] * w2)) for i in range(4)]
    # saturation: rgb * k.w - (L*k.w - L) == lerp(L, rgb, k.w), in the shader's own form
    out = []
    for c in (r, g, b):
        out.append(f32(f32(k[3] * c) - f32(f32(L * k[3]) - L)))
    out = [f32(k[i] * out[i]) for i in range(3)]
    e = f32(exposure)
    if e < 0.0:
        e = 0.0
    return tuple(f32(e * c) for c in out)


def encode(linear):
    """The display transfer as the shader writes it: exp2(log2(y) * 0.4545f) (E-0494).

    Not piecewise sRGB, and not float32(1/2.2): the exponent is the float32 literal 0.4545.
    """
    g = PARAMS["inv_gamma"]["value"]
    return tuple(f32(2.0 ** f32(f32(math.log2(f32(c))) * g)) if f32(c) > 0.0 else 0.0
                 for c in linear)


def decode(display):
    """Display value -> tone-mapped linear value: x ** (1 / 0.4545f), encode's inverse."""
    g = PARAMS["inv_gamma"]["value"]
    return tuple(f32(f32(c) ** f32(1.0 / g)) for c in display)


def inverse_aces(y, aces=None, scale=None, white_point=None, epsilon=None, iters=80):
    """Invert the tone curve for one channel by bisection on the exact forward function.

    Needed whenever the input is an *already tonemapped* picture (a screenshot, a video frame):
    the grade runs before the curve, so a preview must first take the display value back to
    scene-linear light. ACES is many-to-one above its shoulder, so the brightest pixels have no
    unique inverse; y at or above the curve's asymptote raises rather than returning junk
    (docs/HOW_IT_WORKS.md §5, E-0083).
    """
    lt = f32(y)
    lo, hi = f32(0.0), f32(64.0)
    top = aces_curve((hi,), aces, scale, white_point, epsilon)[0]
    if lt >= top:
        raise ValueError(f"{y!r} is at or above the tone curve's asymptote {top!r}")
    for _ in range(iters):
        mid = f32(f32(lo + hi) * 0.5)
        if aces_curve((mid,), aces, scale, white_point, epsilon)[0] < lt:
            lo = mid
        else:
            hi = mid
    return f32(f32(lo + hi) * 0.5)


def grade_code(display_rgb, values, exposure: float = 1.0,
               temperature: float = SHIPPED_TEMPERATURE, undo_existing_curve: bool = True):
    """Whole pipeline for one pixel of an already-tonemapped picture: display in, display out.

    `undo_existing_curve=True` (the default, and what a screenshot preview needs) first undoes
    the frame's own ACES + encode, grades in linear light, then re-applies ACES + encode. With
    that flag, a code whose grade is a no-op returns the input unchanged apart from the
    white-balance multiply -- which is the identity test a preview must pass. With the flag
    off, the pixel is treated as scene-linear light that has *not* been tonemapped, and ACES is
    applied once (the path a real 3-D renderer takes).
    """
    enc = decode(display_rgb)
    lin = tuple(inverse_aces(c) for c in enc) if undo_existing_curve else enc
    u = uniforms_from_code(values, temperature)
    # the tone curve is applied per channel *after* the grade, so the grade's output goes back
    # through aces_curve() -- leaving it out was the bug the JS parity test caught first
    return encode(aces_curve(grade_linear(lin, u, exposure)))


def grade_display_from_linear(linear_rgb, uniforms, exposure: float = 1.0):
    """For a caller that already holds linear light (a renderer, or a decoded screenshot)."""
    return encode(aces_curve(grade_linear(linear_rgb, uniforms, exposure)))


# ---------------------------------------------------------------------------------------------
# 6. The eight swatches, in the panel's own order (E-0044); 45 degrees apart.
# ---------------------------------------------------------------------------------------------

SWATCHES = ("Red", "Orange", "Yellow", "Lime", "Cyan", "Blue", "Purple", "Magenta")


def swatch_color(index: int):
    """A swatch at slider 0: HSVToRGB(index * 45 / 360, 1, 1), the key colour the panel builds."""
    return hsv_to_rgb(f32(f32(index * PARAMS["swatch_pitch_deg"]["value"]) / 360.0), 1.0)


# ---------------------------------------------------------------------------------------------
# 7. The one thing a preview cannot skip: the shipped grade is not an identity
# ---------------------------------------------------------------------------------------------

# An 18-step ramp of neutral greys, display values, with the mid-grey included.
COLORS = {
    "grey_ramp": [(i / 17.0,) * 3 for i in range(18)],
    "midtone_grey": (0.25, 0.25, 0.25),
    "bright_grey": (0.62, 0.62, 0.62),
    "near_white": (0.95, 0.95, 0.95),
    "skin": (0.62, 0.44, 0.35),
    "sky": (0.35, 0.55, 0.85),
    "foliage": (0.22, 0.35, 0.15),
    "specular": (0.98, 0.98, 0.98),
}


def compare_to_no_white_balance(values):
    """The same uniforms with the white-balance step forced to identity.

    `docs/HOW_IT_WORKS.md` §3's Apex table is computed this way: it lists
    ``key0 = (1.137, 1.166, 0.883, 0.980)``, which is exactly what this function returns and is
    not what the shipped build computes (E-0209: 6500 K is not neutral).
    """
    old = dict(PARAMS["constrain_lower"])
    try:
        # white_balance() is the only consumer of the temperature; bypass it directly
        global white_balance
        saved = white_balance
        white_balance = lambda temperature=SHIPPED_TEMPERATURE: (1.0, 1.0, 1.0)
        return uniforms_from_code(values)
    finally:
        white_balance = saved
        PARAMS["constrain_lower"] = old


def parity_table():
    """The golden rows the JavaScript port is checked against (`tools/webapp/grade.test.mjs`).

    Each row records uniforms for a code, one input/output pixel pair, or a temperature and
    white-balance vector. It tests port parity, not agreement with measured game pixels.
    """
    PIX = ((0.0, 0.0, 0.0), (0.25, 0.25, 0.25), (0.62, 0.44, 0.35), (0.35, 0.55, 0.85),
           (0.95, 0.95, 0.95), (0.0155, 0.0155, 0.0155))
    codes = {"neutral": NEUTRAL_CODE, "apex": (
        "0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_"
        "131_310_220_1020_0_0_0_1000")}
    out = []
    for name, code in codes.items():
        vals = parse_code(code)
        u = uniforms_from_code(vals)
        out.append({"kind": "uniforms", "code": name,
                    "uniforms": [list(map(float, v)) for v in u]})
        for px in PIX:
            got = grade_code(px, vals)
            out.append({"kind": "pixel", "code": name,
                        "in": [round(c, 6) for c in px],
                        "out": [round(c, 6) for c in got]})
    for kelvin in (0, 5800, 6434, 6440, 6500, 7000, 12662, 13692, 13693, 15000):
        out.append({"kind": "wb", "temperature": kelvin, "wb": list(white_balance(kelvin))})
    return out


def _main() -> int:  # pragma: no cover - exercised as a script
    if "--emit-parity" in sys.argv:
        print(json.dumps(parity_table(), indent=0).replace("\n", " "))
        return 0
    print("== the shipped literals (PARAMS) ==")
    for name, p in PARAMS.items():
        hexes = p.get("hex", "")
        if isinstance(hexes, tuple):
            hexes = " ".join(hexes)
        print(f"  {name:20s} {str(p['value']):46s} {hexes}  [{p['level']}]")

    print("\n== the neutral code is not an identity (H-13) ==")
    n = parse_code(NEUTRAL_CODE)
    k0, k1, k2, lerp = uniforms_from_code(n)
    print("  key0      ", tuple(round(x, 5) for x in k0))
    print("  key1Delta ", tuple(round(x, 5) for x in k1))
    print("  key2Delta ", tuple(round(x, 5) for x in k2))
    print("  keyLerp   ", tuple(round(x, 5) for x in lerp))
    for name in ("midtone_grey", "bright_grey", "near_white"):
        px = COLORS[name]
        out = grade_code(px, n)
        d = tuple(round((out[i] - px[i]) * 255, 1) for i in range(3))
        print(f"  {name:12s} {tuple(round(c*255) for c in px)} -> "
              f"{tuple(round(c*255) for c in out)}  (delta 8-bit {d})")

    print("\n== Apex (Cranked), white balance as shipped vs docs/HOW_IT_WORKS.md ===")
    apex = ("0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_"
            "131_310_220_1020_0_0_0_1000")
    a = parse_code(apex)
    shipped = uniforms_from_code(a)
    nob = compare_to_no_white_balance(a)
    for label, u in (("shipped (6500 K)", shipped), ("no white balance", nob)):
        print(f"  {label:20s} key0={tuple(round(x,3) for x in u[0])} "
              f"d1={tuple(round(x,3) for x in u[1])} d2={tuple(round(x,3) for x in u[2])}")
    print("  docs/HOW_IT_WORKS.md §3 prints (1.137, 1.166, 0.883, 0.980)"
          " = the no-white-balance row")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(_main())
