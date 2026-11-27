/**
 * The CODM Graphic Style grade, ported: share code -> RGBA byte, in one file, no dependencies.
 *
 * This is the JavaScript port of `scripts/grade_reference.py` (docs/GRADE_REFERENCE.md). It
 * exists so a web preview does not re-derive the pipeline: import this, call `buildGrade()`
 * once per share code, then `applyRow()` per output row.
 *
 * Every constant carries the Evidence.md ID it came from, and `PARITY_CASES` below is a golden
 * table generated from the Python reference, so the port can be checked byte for byte:
 * `node tools/webapp/grade.test.mjs` (no game files, no browser).
 *
 * All arithmetic that the game does in float32 is done through `f()` (Math.fround) here too.
 * That is not pedantry: the save path truncates `value * 1000` with `fcvtzs` (E-0161), so a
 * scalar round-trip alone can lose a raw unit. For a reconstructed RGB key, see E-0330.
 */

/** Round to float32, the precision of both the game's CPU maths and its shaders. */
export const f = Math.fround;

/** C-style float -> int, truncating toward zero (AArch64 fcvtzs). */
export const truncI32 = (x) => (x < 0 ? Math.ceil(x) : Math.floor(x));

// ---------------------------------------------------------------------------------------------
// Provenance. Keep in sync with PARAMS in scripts/grade_reference.py.
// ---------------------------------------------------------------------------------------------
export const PARAMS = {
  // A-1.10 .rodata 0x0031be30, loaded by CODPostEffectChain+RuntimeData.Default()  (E-0189)
  acesPack: [f(17.928499221801758), f(0.2142850011587143),
             f(17.357099533081055), f(4.214280128479004)],
  acesScale: f(0.14),            // .rodata 0x003bdd84, multiplied into the stored pack in SetACESParam (E-0056)
  whitePoint: f(50.0),           // mov w9,#0x42480000 in RuntimeData.Default()     (E-0189)
  whitePointEps: f(0.001),       // .rodata 0x003beb78, fadd-ed in SetACESParam     (E-0166)
  invGamma: f(0.4545454680919647), // .rodata 0x003bdd38 = exact float32 1/2.2      (E-0166, E-0294)
  luma709: [f(0.212500006), f(0.715399981), f(0.0720999986)],   // Uber fragment  (E-0050)
  luma601: [f(0.299), f(0.587), f(0.114)],                      // Color.grayscale (E-0046)
  constrainUpper: [1.0, 2.0, 5.0, 5.0],   // .rodata 0x00314af0                     (E-0158, E-0212)
  // .rodata 0x003118f0 does not decode (E-0212, T-41); A-2's identical body uses these
  // immediates (E-0205, E-0295), so this is an inference for A-1, not a read.
  constrainLower: [-1.0, 0.0, 0.0, 0.0],
  rangeRepair: f(0.01),          // .rodata 0x003be190                            (E-0212)
  swatchPitchDeg: 45.0,          // BRColorLabView+0x24c, prefab data             (E-0163)
  // The display sees a single pow(x, 1/2.2); there is no sRGB surface on GLES3/Vulkan (E-0224).
  displayTransfer: 'gamma2.2',
  temperature: 6500.0,           // shipped BCGS value                            (E-0089, E-0214)
  lowClampIsInference: true,
};

export const FIELDS = [
  'ProfileIdx', 'ProfileFlag',
  'Range0', 'Range1', 'Range2', 'Range3',
  'Master0', 'Master1', 'Master2', 'Master3',
  'Dark0', 'Dark1', 'Dark2', 'Dark3',
  'Middle0', 'Middle1', 'Middle2', 'Middle3',
  'Bright0', 'Bright1', 'Bright2', 'Bright3',
];

export const NEUTRAL_CODE =
  '0_1_30_300_1000_1500_' + ['0_0_0_1000', '0_0_0_1000', '0_0_0_1000', '0_0_0_1000'].join('_');

export const SWATCHES = ['Red', 'Orange', 'Yellow', 'Lime', 'Cyan', 'Blue', 'Purple', 'Magenta'];

// ---------------------------------------------------------------------------------------------
// 1. Share code
// ---------------------------------------------------------------------------------------------

// E-0151 disassembled the digit and sign tests as raw byte-range compares (0x30-0x39, 0x2b,
// 0x2d), ASCII-only at L3; `String.prototype.trim()` is the wrong whitespace set either way --
// it strips U+FEFF (ZWNBSP, an ECMAScript-only "whitespace") that the game's parser (a function
// the disassembly names IsWhiteSpace) is not shown to treat as whitespace, and it does *not*
// strip U+0085 (NEL), which the documented .NET Char.IsWhiteSpace table does include (T-72 /
// E-0346). That .NET table is an L2 assumption here, not a re-disassembly of the callee; the
// ASCII digit/sign ranges stay L3 per E-0151. E-0383 located the shipped Mono category table
// (pre-Unicode 6.3), where U+180E is Zs, so it is in the set below.
const DOTNET_WS = '\\t\\n\\x0b\\f\\r \\x85\\xa0\\u1680\\u180e' +
  '\\u2000\\u2001\\u2002\\u2003\\u2004\\u2005\\u2006\\u2007\\u2008\\u2009\\u200a' +
  '\\u2028\\u2029\\u202f\\u205f\\u3000';
const FIELD_RE = new RegExp(`^[${DOTNET_WS}]*([+-]?[0-9]+)[${DOTNET_WS}]*$`);

/**
 * Parse the game's own grammar (E-0149 to E-0151, E-0346): split on '_', require exactly 22
 * parts, `[dotnet-ws][+|-]digits[dotnet-ws]` inside Int32, and **no range checks** -- the
 * clamps happen later, in ConstrainValue. A preview that rejects out-of-range codes at parse
 * time will disagree with the game about what an imported code does, and so will one that uses
 * `.trim()` / `\d` Unicode semantics instead of the grammar above.
 */
export function parseCode(code) {
  const parts = String(code).split('_');
  if (parts.length !== 22) {
    throw new Error(`expected 22 '_'-separated parts, got ${parts.length}`);
  }
  return parts.map((p, i) => {
    const m = FIELD_RE.exec(p);
    if (!m) {
      throw new Error(`field ${i} (${FIELDS[i]}) is not an integer: ${JSON.stringify(p)}`);
    }
    const v = Number(m[1]);
    if (!Number.isInteger(v) || v < -2147483648 || v > 2147483647) {
      throw new Error(`field ${i} (${FIELDS[i]}) overflows Int32: ${JSON.stringify(p)}`);
    }
    return v;
  });
}

export function encodeCode(values) {
  if (values.length !== 22) throw new Error('encodeCode needs exactly 22 values');
  return values.map((v) => String(truncI32(v))).join('_');
}

// ---------------------------------------------------------------------------------------------
// 2. Panel -> keys (E-0044, E-0046)
// ---------------------------------------------------------------------------------------------

/**
 * Unity's Color.HSVToRGB with hdr = true (E-0157, E-0324): S == 0 returns (V,V,V); the sector
 * switch spans -1..6 and wraps, so raw hue -166..1166 is a full turn and a bit; outside that it
 * falls through and the colour is black.
 */
export function hsvToRgb(h, s, v = 1.0) {
  h = f(h); s = f(s); v = f(v);
  if (s === 0) return [v, v, v];
  const h6 = f(h * 6.0);
  let sector = Math.floor(h6);
  const frac = f(h6 - sector);
  if (v === 0 || sector < -1 || sector > 6) return [0, 0, 0];
  sector = ((sector % 6) + 6) % 6;
  const p = f(v * f(1 - s));
  const q = f(v * f(1 - s * frac));        // fused 1 - s*x on A-1/A-2 (E-0324)
  const t = f(v * f(1 - s * f(1 - frac)));
  return [[v, t, p], [q, v, p], [p, v, t], [p, q, v], [t, p, v], [v, p, q]][sector].map(f);
}

/** Preference-save prediction for a loaded, unchanged key (V=1), NOT Share or a slider edit.
 * The source pair must be in the panel domain. Do not replace a web editor's stored ints with
 * these values just because it displayed a swatch. See E-0330.
 */
export function saveLoadedHueTint(hueRaw, tintRaw) {
  if (![hueRaw, tintRaw].every(x => Number.isInteger(x) && x >= 0 && x <= 1000)) {
    throw new RangeError('saveLoadedHueTint expects panel integers in [0, 1000]');
  }
  const [r, g, b] = hsvToRgb(hueRaw / 1000, tintRaw / 1000);
  const d = f(1 - Math.min(r, g, b));   // at V=1 the recovered saturation is this span
  if (d === 0) return [0, 0];
  let sextant;
  if (r === 1) sextant = f(f(g - b) / d);
  else if (g === 1) sextant = f(f(f(b - r) / d) + 2);
  else sextant = f(f(f(r - g) / d) + 4);
  let h = f(sextant / 6);
  if (h < 0) h = f(h + 1);
  return [truncI32(f(h * 1000)), truncI32(f(d * 1000))];
}

export const luma709 = (c) => f(f(f(PARAMS.luma709[0] * c[0]) + f(PARAMS.luma709[1] * c[1]))
  + f(PARAMS.luma709[2] * c[2]));
// Round the green product, then the two multiply-adds, not each of the three products.
export const luma601 = ([r, g, b]) => f(PARAMS.luma601[2] * b +
  f(PARAMS.luma601[0] * r + f(PARAMS.luma601[1] * g)));

/** ARM fcmgt/fcmgt + bit: NaN is false both ways, so a NaN lane survives the clamp. */
export function clampArm(x, lo, hi) {
  x = f(x);
  if (Number.isNaN(x)) return x;
  if (x > hi) x = hi;
  if (lo > x) x = lo;
  return x;
}

/** One Customize Color group -> [tintColour, brightness, saturation] (E-0044, E-0046). */
export function colorKey(group, tintedZone) {
  const hue = f(f(group[0]) / 1000), tint = f(f(group[1]) / 1000);
  const bright = f(f(group[2]) / 1000), sat = f(f(group[3]) / 1000);
  let col = hsvToRgb(hue, tint, 1.0);
  if (tintedZone) {
    const reciprocal = f(1 / luma601(col));  // built-in CPU path, not just col * luma (E-0333)
    col = col.map(c => f(c / reciprocal));
  }
  return [col, bright, sat];             // brightness stays a scalar: applied once, below
}

/** ConstrainValue on (brightness, saturation) (E-0158, E-0212). */
export function constrainKey(key) {
  const [col, bri, sat] = key;
  return [col,
    clampArm(bri, PARAMS.constrainLower[0], PARAMS.constrainUpper[0]),
    clampArm(sat, PARAMS.constrainLower[1], PARAMS.constrainUpper[1])];
}

/**
 * Share-code fields 2..5 -> (darkMax, midMin, midMax, brightMin): R/1000, clamp to [lo, 5],
 * then the `>=`-triggered `+0.01` ordering repair, in order, with **no** re-clamp (E-0212).
 */
export function rangeKeys(r0, r1, r2, r3) {
  const lo = PARAMS.constrainLower[2], hi = PARAMS.constrainUpper[2];
  const d = clampArm(f(f(r0) / 1000), lo, hi);
  let m0 = clampArm(f(f(r1) / 1000), lo, hi);
  let m1 = clampArm(f(f(r2) / 1000), lo, hi);
  let b0 = clampArm(f(f(r3) / 1000), lo, hi);
  const step = PARAMS.rangeRepair;
  if (!(d < m0)) m0 = f(d + step);
  if (!(m0 < m1)) m1 = f(m0 + step);
  if (!(m1 < b0)) b0 = f(m1 + step);
  return [d, m0, m1, b0];
}

/** CaculateRuntimeKeyLerpValue: the two saturate ramps as [x, y, z, w] (E-0212). */
export function keyLerp(r0, r1, r2, r3) {
  const [d, m0, m1, b0] = rangeKeys(r0, r1, r2, r3);
  const a = f(m0 - d), b = f(b0 - m1);
  return [f(1 / a), f(-d / a), f(1 / b), f(-m1 / b)];
}

// ---------------------------------------------------------------------------------------------
// 3. White balance (E-0172, E-0209)
// ---------------------------------------------------------------------------------------------

/**
 * WhiteBalanceToColorTemperature, both arms re-read from the bytes (E-0303).
 *
 * `0x998330c` is the `t < 6500` arm (`b.mi` jumps there), so:
 *   t <  6500 -> 6500 + (6500 - t) * 8500 / 6500
 *   t >= 6500 -> 6500 + (6500 - t) * 6500 / 8500     (reaches 0 at 15000 K)
 * Continuous and strictly decreasing through 6500 K (E-0304).
 */
export function whiteBalanceTemperature(t, balancePoint = 6500, maxKelvin = 15000) {
  t = f(t);
  const k0 = f(balancePoint), kmax = f(maxKelvin);
  if (t < k0) return f(f(f(f(k0 - t) / k0) * f(kmax - k0)) + k0);
  return f(f(f(f(k0 - t) / f(kmax - k0)) * k0) + k0);
}

/** The native CorrelatedColorTemperatureToRGB fit, in float32 (E-0209, corrected by E-0303). */
export function cctToRgb(kelvin) {
  let K = f(kelvin);
  if (K > 40000) K = f(40000);
  const t = K < 1000 ? f(1) : f(K / 1000);
  let r, g, b;
  const t2 = f(t * t);            // one rounding per fmadd, never the folded polynomial
  if (t < f(6.57)) {
    r = f(1);
    g = f(f(f(-399.809 + f(414.271 * t)) + f(111.543 * t2))
      / f(f(2779.24 + f(164.143 * t)) + f(84.7356 * t2)));
    b = f(f(f(348.963 - f(523.53 * t)) + f(183.62 * t2))
      / f(f(2848.82 - f(214.52 * t)) + f(78.8614 * t2)));
  } else {
    r = f(f(f(1.35651 + f(0.216422 * t)) + f(0.000633715 * t2))
      / f(-3.24223 + f(0.918711 * t)));
    g = f(f(f(1370.38 + f(734.616 * t)) + f(0.689955 * t2))
      / f(-4625.69 + f(1699.87 * t)));
    b = f(1);
  }
  return [r, g, b].map((c) => (Number.isNaN(c) ? 0 : Math.min(1, Math.max(0, c))));
}

/** ApplyMasterOnRuntimeData's white-balance factor: the CCT colour divided by its Rec.601. */
export function whiteBalance(temperature = PARAMS.temperature) {
  if (temperature === null) return [1, 1, 1];        // "no white balance", as documented
  const rgb = cctToRgb(whiteBalanceTemperature(temperature));
  const l = luma601(rgb);
  return rgb.map((c) => f(c / l));
}

// ---------------------------------------------------------------------------------------------
// 4. The four uniforms (E-0176 to E-0178)
// ---------------------------------------------------------------------------------------------

function applyMaster(key, master, wb) {
  const [col, bri, sat] = key;
  const [mCol, mBri, mSat] = master;
  const gain = f(f(1 + bri) * f(1 + mBri));     // band and Simple brightness multiply
  const rgb = col.map((c, i) => f(f(f(c * gain) * mCol[i]) * wb[i]));
  return [rgb, f(sat + f(mSat - 1))];       // input clamp is not a clamp on this sum
}

/** Share-code integers -> the four uploaded vec4s (doubles, exact f32 values inside). */
export function uniformsFromCode(values, temperature = PARAMS.temperature) {
  const master = colorKey(values.slice(6, 10), false); // only the three bands are constrained
  const dark = constrainKey(colorKey(values.slice(10, 14), true));
  const mid = constrainKey(colorKey(values.slice(14, 18), true));
  const bright = constrainKey(colorKey(values.slice(18, 22), true));
  const wb = whiteBalance(temperature);
  const Wd = applyMaster(dark, master, wb);
  const Wm = applyMaster(mid, master, wb);
  const Wb = applyMaster(bright, master, wb);
  const key0 = [...Wd[0], Wd[1]];
  const key1 = [0, 1, 2].map((i) => f(Wm[0][i] - Wd[0][i])).concat([f(Wm[1] - Wd[1])]);
  const key2 = [0, 1, 2].map((i) => f(Wb[0][i] - Wm[0][i])).concat([f(Wb[1] - Wm[1])]);
  return { key0, key1, key2, lerp: keyLerp(values[2], values[3], values[4], values[5]) };
}

// ---------------------------------------------------------------------------------------------
// 5. Per-pixel grade (E-0050, E-0051) -- the part to put in a shader or a canvas loop
// ---------------------------------------------------------------------------------------------

const sat = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);

/** The Uber tone map on one channel: clamp to whitePoint + 0.001, rational fit, floor 1e-4. */
export function acesChannel(x) {
  const P = PARAMS;
  const top = f(P.whitePoint + P.whitePointEps);
  x = f(x);
  if (x > top) x = top;
  const pack = P.acesPack.map((v) => f(v * P.acesScale)); // stored -> uploaded (E-0056)
  const num = f(x * f(f(pack[0] * x) + pack[1]));
  const den = f(f(x * f(f(pack[2] * x) + pack[3])) + P.acesScale);
  let y = den === 0 ? 0 : f(num / den);
  if (y < f(1e-4)) y = f(1e-4);
  return y;
}

/** Grade one scene-linear pixel. Returns linear light, before the display encode. */
export function gradeLinear(rgb, u, exposure = 1.0) {
  const r = f(rgb[0]), g = f(rgb[1]), b = f(rgb[2]);
  const L = luma709([r, g, b]);
  const w1 = sat(f(f(L * u.lerp[0]) + u.lerp[1]));
  const w2 = sat(f(f(L * u.lerp[2]) + u.lerp[3]));
  const k = [0, 1, 2, 3].map((i) => f(f(u.key0[i] + f(u.key1[i] * w1)) + f(u.key2[i] * w2)));
  // rgb * k.w - (L*k.w - L) is the shader's spelling of lerp(L, rgb, k.w)
  const sc = [r, g, b].map((c) => f(f(k[3] * c) - f(f(L * k[3]) - L)));
  const gr = [0, 1, 2].map((i) => f(k[i] * sc[i]));
  const e = Math.max(f(exposure), 0);
  return gr.map((c) => f(e * c));
}

/** The display encode: x ** (1/2.2) with the float32 constant (E-0224). */
export const encode = (lin) => lin.map((c) => f(Math.pow(f(c), PARAMS.invGamma)));
/** Its inverse: x ** 2.2, for an input that is already a display picture (E-0213). */
export const decode = (disp) => disp.map((c) => f(Math.pow(f(c), f(1 / PARAMS.invGamma))));

/** Bisection on the exact forward curve; raises above the asymptote (docs/HOW_IT_WORKS.md §5). */
export function inverseAces(y, iters = 60) {
  y = f(y);
  let lo = f(0), hi = f(64);
  if (y >= acesChannel(hi)) {
    throw new Error(`${y} is at or above the tone curve's asymptote ${acesChannel(hi)}`);
  }
  for (let i = 0; i < iters; i++) {
    const mid = f(f(lo + hi) * 0.5);
    if (acesChannel(mid) < y) lo = mid; else hi = mid;
  }
  return f(f(lo + hi) * 0.5);
}

/**
 * One display pixel in, one display pixel out (0..1 per channel).
 * `undoExistingCurve` must stay true for screenshots and video frames: the grade runs before
 * the tone curve, so the input has to come back through ACES, not just through gamma.
 */
export function gradeDisplay(px, u, { exposure = 1.0, undoExistingCurve = true } = {}) {
  const enc = decode(px);
  const lin = undoExistingCurve ? enc.map((c) => inverseAces(c)) : enc;
  return encode(gradeLinear(lin, u, exposure).map(acesChannel));
}

/**
 * Build a per-code evaluator for an ImageData buffer. This is the function a webapp calls.
 *
 *   const g = buildGrade(codeString, { exposure: 1 });
 *   const img = ctx.getImageData(0, 0, w, h);   // sRGB-ish display values, 8-bit
 *   for (let y = 0; y < h; y++) g.applyRow(img.data, y * w * 4, w);
 *   ctx.putImageData(img, 0, 0);
 *
 * applyRow evaluates the full RGB grade; there is no `lut` option. A byte-to-linear input
 * table is separable. A whole-grade table per channel needs channel independence, not
 * monotonicity: even identical effective keys mix channels when W != 1 (E-0335).
 */
export function buildGrade(code, opts = {}) {
  const values = Array.isArray(code) ? code : parseCode(code);
  const u = uniformsFromCode(values, opts.temperature ?? PARAMS.temperature);
  const exposure = opts.exposure ?? 1.0;
  const undo = opts.undoExistingCurve ?? true;

  return {
    uniforms: u,
    applyPixel(px) {
      return gradeDisplay(px, u, { exposure, undoExistingCurve: undo });
    },
    /** Grade a scene-linear pixel and return the display value (renderer entry point). */
    applyLinear(px) {
      return encode(gradeLinear(px, u, exposure).map(acesChannel));
    },
    /** Apply to `count` RGBA pixels starting at `offset`, in place. */
    applyRow(data, offset, count) {
      for (let i = 0; i < count; i++) {
        const o = offset + i * 4;
        const out = gradeDisplay(
          [data[o] / 255, data[o + 1] / 255, data[o + 2] / 255], u,
          { exposure, undoExistingCurve: undo });
        data[o] = Math.round(Math.min(1, Math.max(0, out[0])) * 255);
        data[o + 1] = Math.round(Math.min(1, Math.max(0, out[1])) * 255);
        data[o + 2] = Math.round(Math.min(1, Math.max(0, out[2])) * 255);
        // alpha untouched: the grade never writes it
      }
    },
  };
}

/** A swatch at slider 0, for a UI: HSVToRGB(index * 45 / 360, 1, 1) (E-0044). */
export const swatchColor = (i) => hsvToRgb(f(f(i * PARAMS.swatchPitchDeg) / 360), 1.0);

// ---------------------------------------------------------------------------------------------
// 6. Golden table, generated from scripts/grade_reference.py (`--emit-parity`)
// ---------------------------------------------------------------------------------------------
export const PARITY_CASES = (
[
{
"kind": "uniforms",
"code": "neutral",
"uniforms": [
[
1.0364930629730225,
0.9777886867523193,
1.0186553001403809,
1.0
],
[
0.0,
0.0,
0.0,
0.0
],
[
0.0,
0.0,
0.0,
0.0
],
[
3.7037036418914795,
-0.1111111044883728,
2.0,
-2.0
]
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.0,
0.0,
0.0
],
"out": [
0.015199,
0.015199,
0.015199
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.25,
0.25,
0.25
],
"out": [
0.25645,
0.246033,
0.253308
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.62,
0.44,
0.35
],
"out": [
0.629783,
0.434037,
0.354331
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.35,
0.55,
0.85
],
"out": [
0.358433,
0.543692,
0.852878
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.95,
0.95,
0.95
],
"out": [
0.952306,
0.948512,
0.9512
]
},
{
"kind": "pixel",
"code": "neutral",
"in": [
0.0155,
0.0155,
0.0155
],
"out": [
0.015764,
0.015337,
0.015636
]
},
{
"kind": "uniforms",
"code": "apex",
"uniforms": [
[
1.178200364112854,
1.1403756141662598,
0.899225652217865,
0.9800000190734863
],
[
0.2627652883529663,
0.13810527324676514,
-0.042866289615631104,
0.039999961853027344
],
[
-0.16507089138031006,
-0.06602287292480469,
0.24256598949432373,
-0.019999980926513672
],
[
3.7037036418914795,
-0.1111111044883728,
2.0,
-2.0
]
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.0,
0.0,
0.0
],
"out": [
0.015199,
0.015199,
0.015199
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.25,
0.25,
0.25
],
"out": [
0.284315,
0.276278,
0.231092
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.62,
0.44,
0.35
],
"out": [
0.686724,
0.489235,
0.321907
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.35,
0.55,
0.85
],
"out": [
0.420801,
0.606501,
0.828052
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.95,
0.95,
0.95
],
"out": [
0.964163,
0.961478,
0.955897
]
},
{
"kind": "pixel",
"code": "apex",
"in": [
0.0155,
0.0155,
0.0155
],
"out": [
0.016748,
0.016491,
0.015199
]
},
{
"kind": "wb",
"temperature": 0,
"wb": [
0.7486957907676697,
0.9993108510971069,
1.6626710891723633
]
},
{
"kind": "wb",
"temperature": 5800,
"wb": [
0.9654138684272766,
0.9884055852890015,
1.1504137516021729
]
},
{
"kind": "wb",
"temperature": 6434,
"wb": [
1.0305174589157104,
0.978528618812561,
1.0305174589157104
]
},
{
"kind": "wb",
"temperature": 6440,
"wb": [
1.029868483543396,
0.9789851307868958,
1.029868483543396
]
},
{
"kind": "wb",
"temperature": 6500,
"wb": [
1.0364930629730225,
0.9777886867523193,
1.0186553001403809
]
},
{
"kind": "wb",
"temperature": 7000,
"wb": [
1.071142554283142,
0.9717133641242981,
0.9590573906898499
]
},
{
"kind": "wb",
"temperature": 12662,
"wb": [
2.3728299140930176,
0.4949299693107605,
0.0
]
},
{
"kind": "wb",
"temperature": 13692,
"wb": [
3.088008403778076,
0.12864674627780914,
0.010261940769851208
]
},
{
"kind": "wb",
"temperature": 13693,
"wb": [
3.0882647037506104,
0.12850777804851532,
0.010304564610123634
]
},
{
"kind": "wb",
"temperature": 15000,
"wb": [
3.0882647037506104,
0.12850777804851532,
0.010304564610123634
]
}
]
);
