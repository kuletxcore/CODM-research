# The displayed grade, as one reference implementation (porting note)

How the shipped colour filter turns a share code into the pixel you see, written so a preview
(Filter Lab or any web app) can port **one** tested module instead of re-deriving the pipeline
from prose. The executable form is [`scripts/grade_reference.py`](../scripts/grade_reference.py);
its tests are [`scripts/test_grade_reference.py`](../scripts/test_grade_reference.py) (40
assertions, no game files needed) and its literals are re-checked against A-1.10 by
[`scripts/grade_reference_dump.py`](../scripts/grade_reference_dump.py).

**ACES correction (T-71, E-0323):** prior versions used stored coefficients as uploaded coefficients; the model outputs and temperature-dependent display estimates here are recomputed with the upload scale. Earlier derived results based on that implementation need re-evaluation.

**What this is not.** It is **L3**: code and shader read from A-1.10, cross-checked against A-2.7
where the two builds differ. It is not **L4** — nothing here has been matched to a screenshot of
the running game (`T-9`, `T-34`). Two inputs to the picture are deliberately *outside* the model
because a share code cannot reach them: the frame's bloom (added before the grade, E-0071) and
its exposure (E-0059, E-0187, E-0217, E-0226). A preview picks those itself.

## 1. The pipeline, in order

```
display pixel ──x^2.2──► scene-linear rgb                       (E-0213 in, E-0224 out)
L    = dot(rgb, (0.2125, 0.7154, 0.0721))                       Rec.709 on the linear pixel (E-0050)
w1   = saturate(L*keyLerp.x + keyLerp.y)                        dark → mid  (E-0050, E-0212)
w2   = saturate(L*keyLerp.z + keyLerp.w)                        mid → bright
key  = key0 + key1Delta*w1 + key2Delta*w2                       four vec4 uniforms (E-0176, E-0177)
rgb  = rgb*key.w - (L*key.w - L)                                = lerp(L, rgb, key.w): saturation
rgb  = key.rgb * rgb                                            tint + brightness
rgb  = max(exposure, 0) * rgb                                   not from the code (E-0216)
rgb  = min(rgb, (50.0 + 0.001) + 0.001)                         CPU adds one epsilon, the shader another (E-0494)
pack = 0.14 * (a, b, c, d)                                    stored profile → upload (E-0056)
rgb  = max(rgb*(pack.x*rgb + pack.y) / (rgb*(pack.z*rgb + pack.w) + 0.14), 1e-4)
out  = exp2(log2(rgb) * 0.4545f)                                shader literal 0.45449999 (E-0494, E-0224)
```

The uniforms come from the share code before that, on the CPU:

1. **Panel → key per group** (E-0044, E-0046). `colour = HSVToRGB(hue/1000, tint/1000, 1)`; for
   Shadows/Midtones/Highlights the colour is scaled by its own Rec.601 luma (the "tint also
   darkens" effect). At word precision (E-0333): multiply green, fused-add red, fused-add blue,
   then divide each channel by `f32(1/L)`, not `c*L`. Brightness stays a separate scalar and
   becomes a `(1 + b)` gain; saturation stays the alpha lane. **Simple** skips this luma factor.
2. **Clamp the three band keys** (E-0158, E-0212, E-0326): cap `(brightness, saturation)` at
   `(1, 2)`; use A-2's `(-1, 0)` as the assumed A-1 lower bounds. This call does not visit Simple.
3. **Range fields → `keyLerpData`** (E-0212): fields 2–5 are `R/1000`, clamped to `[lo, 5]`
   (`lo` is A-2's `0`; see §5), then repaired in order — `if !(d < m0) m0 = d+0.01`, then `m1`,
   then `b0` — and finally
   `keyLerp = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))`.
   Nothing is re-clamped after the repair, so a repaired bound can exceed 5.
4. **Simple + white balance fold** (`ApplyMasterOnRuntimeData`, E-0178): every band is multiplied
   by Simple's colour and by `(1 + b_band)(1 + b_simple)` and by the white-balance vector, and
   its alpha becomes `f32(sat_band + f32(sat_simple − 1))`. Do **not** clip that result to
   `0..2`: with both controls at their extremes the effective gain is `−1` or `3` (E-0327/0328).
5. **Pack** (E-0176): `key0 = W(dark)`, `key1Delta = W(mid) − W(dark)`,
   `key2Delta = W(bright) − W(mid)`.

## 2. Every constant, with its provenance

`PARAMS` in the module carries this table with the raw hex; this is the summary.
`python3 scripts/grade_reference_dump.py` re-reads each one from A-1.10 and fails on a mismatch.

| Constant | Value | Where it is | Level |
| --- | --- | --- | --- |
| `aces_pack` (stored) | `17.928499, 0.214285, 17.357099, 4.214280` | `.rodata 0x0031be30`, loaded by `RuntimeData.Default()` (E-0189) | L3 |
| ACES scale | `0.14` | `.rodata 0x003bdd84`, multiplied into each stored coefficient in `SetACESParam` (E-0056, E-0166) | L3 |
| white point | `50.0`, plus `0.001` | `mov w9,#0x42480000`; `.rodata 0x003beb78` (E-0189, E-0166) | L3 |
| display encode | `0.45449999` (`0x3ee8b439`, float32 `0.4545`) | literal in all 448 GLES3 Uber grade programs (E-0494) and `OpConstant` in all 448 Vulkan ones (E-0500). `.rodata 0x003bdd38` (`1/2.2`, E-0166) is CPU-side only (`LinearToGammaSpaceExact`, E-0471 on PR #244) | L3 |
| luma | `(0.2125, 0.7154, 0.0721)` linear; `(0.299, 0.587, 0.114)` for the swatch | E-0050; E-0046 | L3 |
| key clamp | `(1, 2, 5, 5)` upper, `(-1, 0, 0, 0)` lower | `.rodata 0x00314af0`; A-2 immediates (E-0212, E-0205) | L3 upper, assumption lower |
| Range repair step | `0.01` | `.rodata 0x003be190` (E-0212) | L3 |
| swatch pitch | `45°` | `BRColorLabView+0x24c` (E-0044, E-0163) | L3, value is prefab data |

Two details in the shader constants are worth copying exactly rather than "cleaning up":

- The ACES coefficients are **not** the reference Narkowicz `(2.51, 0.03, 2.43, 0.59)`; they are
  a 6-significant-digit decimal spelling of those divided by `0.14`, differing from exact
  quotients by tens of ULPs (E-0189). A preview that "simplifies" them will not reproduce a
  save-time round trip.
- The encode exponent is the shader's own literal `0.45449999`, i.e. float32 `0.4545`
  (`0x3ee8b439`), **not** float32 `1/2.2` (E-0494, correcting the earlier reading here). HLSLcc
  prints every float32 immediate with `%.9g` (`0.140000001` is `0.14f` in the same block), so a
  `1/2.2` would have printed as `0.454545468`. `0x3ee8b439` does not occur in `libunity.so`
  because it lives in the shader bytecode, not in `.rodata`. On recorded frames the difference
  moves 0.3–0.9% of channels one level (E-0496).
- On a phone GPU the whole block runs in `mediump` (binary16 on Mali/Adreno): every grade
  uniform and temporary is declared `mediump`, `_MainTex` is `lowp` (E-0494), and the Vulkan
  variant decorates the same operations `RelaxedPrecision` (E-0500). This document's
  float32 reading is what a desktop GPU or a CPU port computes; `scripts/uber_precision_model.py`
  measures the half-precision difference (E-0496).
- The CPU keys follow the disassembled order (E-0495): the white-balance fit and both Rec.601
  dots are fused multiply-adds on float32 coefficients, and `ApplyMasterOnRuntimeData` computes
  `bandRuntime * ((wb * simple.colour) * (1 + simple.bri))` with `bandRuntime = (1 + bri) *
  colour`. Other association orders change the last bit of most keys.

## 3. Porting it: three traps that decide whether the preview looks right

**Source-grade qualification (E-0337).** The discussion below describes applying the game
pipeline to its pre-grade scene input. Inverting ACES and gamma on a screenshot recovers the
*already graded and exposed* value, not necessarily that input. In the special synthetic case
where the source grade is known to be neutral at 6500 K, exposure and curve are known, and
there is no clipping or floor loss, remove the source white balance before applying the target
full grade. Applying neutral a second time otherwise doubles it. A neutral-to-neutral preview
should be identity under these assumptions; it does not refute the game's non-identity neutral
grade. Unknown source grades, exposure, bloom, and irreversible image processing remain open;
see `scripts/neutral_baseline_experiment.py`. Do not infer L4 fidelity from this model test.

**Source-grade qualification (E-0349).** Everything below describes applying the game pipeline to
its *pre-grade* scene input. Inverting ACES and gamma on a screenshot recovers the already graded,
already exposed value — and, because the neutral 6500 K grade is not identity (Trap 2), that value
still carries the source's white balance. When the source grade is known to be neutral at a known
temperature, with known exposure and no clipping or floor loss, divide that vector out before
applying the target grade; otherwise the neutral term is applied twice and `keyLerp` sees the wrong
luma. Under those conditions a neutral-to-neutral preview is exactly identity, which is a property
of the preview, not a refutation of the game's non-identity neutral grade. The correction is only as
good as the baseline: a 6500 K divisor on an 11 000 K source is off by up to 70 display levels.
Unknown source grades, exposure drift, bloom and irreversible image processing stay open; see
`scripts/neutral_baseline_experiment.py --selftest`. Do not read L4 fidelity into this model test.

**Trap 1 — the input is not linear.** The grade runs on scene-linear HDR light (E-0213). If the
preview's input is a screenshot or a video frame, it must undo the *whole* ACES + gamma chain
first, not just the gamma. Feeding display values in as if they were linear light lifts a
mid-grey of 64 to about **61** and a 158 grey to about **187** (red channel): it darkens shadows
and lifts upper mids (E-0323, E-0383). That is not a subtle error; it changes the whole tone
response even though the neutral filter itself barely moves a pixel.
Use `grade_code(..., undo_existing_curve=True)` (the default) for pictures, and
`grade_display_from_linear()` when a real renderer already holds linear light.

The inverse is many-to-one above the shoulder, so it raises rather than guessing; the module's
`inverse_aces()` bisects on the exact forward function, the same curve the game applies.

**Trap 2 — the shipped white balance is not an identity.** A "neutral" share code (`0_1_30_300_
1000_1500` then four `0_0_0_1000` groups) composes to `key0 = (1.0365, 0.9778, 1.0187, 1.0)` and
two zero deltas, because `masterTemperature = 6500 K` is not neutral after the luma
normalisation (E-0209). On an already-graded picture that is a lift of about **+1.6 / −1.0 /
+0.8** 8-bit levels at mid-grey and about **+2.5 / −1.5 / +1.1** on a skin tone — small, but
systematic, and visible on a side-by-side. A preview that treats 6500 K as identity is wrong by
that much on *every* code, including the neutral one, which is also the code its own test suite
uses as "no change".

`docs/HOW_IT_WORKS.md` §3's worked Apex table predates E-0209 and is the **no-white-balance**
composition: `(1.137, 1.166, 0.883, 0.980)`. The shipped build gives
`(1.178, 1.140, 0.899, 0.980)`. Both are reproducible from the module (`temperature=None`
selects the former), so the two documents can be compared rather than argued about.

**Trap 3 — black is not black.** The tone curve floors its output at `1e-4` (E-0051), so after
the `1/2.2` encode a pure black pixel becomes **4/255**. A preview that skips the floor and a
preview that applies it will disagree on every dark area, which is most of a night map.

Two smaller ones: clamp `rgb` to `[0,1]` only at the very end (the curve can land a hair above
1.0 and the game's render target clamps on write), and keep the saturation step in the shader's
own form `rgb*key.w - (L*key.w - L)` if you want bit-parity — it is the same as
`lerp(L, rgb, key.w)` but in a different float order.

## 4. The check a port must pass

With the neutral code, on an already-graded picture, the reference model moves each channel by
less than 3 8-bit levels — only the white balance shows. These are the module's own outputs and
make a usable first test for a new implementation:

| Input (display) | Neutral code → | Δ 8-bit |
| --- | --- | --- |
| `(64, 64, 64)` | `(65, 63, 65)` | `+1.6, −1.0, +0.8` |
| `(158, 158, 158)` | `(161, 157, 159)` | `+2.5, −1.6, +1.3` |
| `(242, 242, 242)` | `(243, 242, 243)` | `+0.6, −0.4, +0.3` |
| `(158, 112, 89)` skin | `(161, 111, 90)` | `+2.5, −1.5, +1.1` |
| `(89, 140, 217)` sky | `(91, 139, 217)` | `+2.2, −1.6, +0.7` |
| `(56, 89, 38)` foliage | `(58, 88, 39)` | `+1.5, −1.3, +0.5` |
| `(0, 0, 0)` | `(4, 4, 4)` | the `1e-4` floor |

The neutral-code grey ramp, useful because it shows the curve rather than one point:

```
  0→4   15→15  30→31  45→46  60→62  75→77  90→92  105→107  120→123
135→138 150→153 165→167 180→182 195→197 210→212 225→226 240→241 255→255
```

The Apex (Cranked) code — `0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_
220_1020_0_0_0_1000` (E-0040) — reproduces the documented uniforms and yields, on the same
pipeline, `(64,64,64) → (73,70,59)`, skin `(158,112,89) → (175,125,82)`, sky
`(89,140,217) → (107,155,211)`: a warm, lifted look.

## 5. What a port must still be told, and what stays open

- **The lower bound of the key clamp is an assumption for A-1.** `.rodata 0x003118f0` sits on a
  page that does not decode (E-0212, `T-41`). A-2's identical function clamps with `fmov
  s1,#-1.0` and `movi d1,#0`, i.e. `(-1, 0, 0, 0)` (E-0205), and the module uses that. The only
  visible consequence is how a negative Brightness or a negative Range field is treated.
- **Exposure is not in the code.** `_CameraExposure` comes from the CPU path (a light probe with
  a one-frame lag, E-0226), the fixed `2^EV`, or the GPU histogram when CSAE is on (E-0217) —
  none of which a share code writes (E-0216). A preview should expose it as its own control and
  leave it at 1.0 by default.
- **Bloom is not in the code either**, and it is added *before* the grade (E-0071), which is what
  lets the Highlights band fire on default Range at all.
- **`E-0172`'s remap has been re-read from both arms of its branch (E-0303), and it is right.**
  An earlier revision of this note warned that the table disagreed with the code; that came from
  `E-0296`, which read `0x998330c` as the *upper* arm when `b.mi` makes it the `t < 6500` one.
  The code is `6500 + (6500 − t)·8500/6500` below 6500 K and `6500 + (6500 − t)·6500/8500` above,
  exactly as E-0172's table says and as `white_balance_temperature` implements. Only one number did
  change: the CCT fit's `t²` coefficient is `0.000633715` (`.rodata 0x3be3c8`), not the
  `0.000633687` E-0209 transcribed. It is a `1.2e-9` difference that alters the white-balance
  vector in its last bits at 6434 of 15001 temperatures and at none of the published ones, so
  E-0209's table stands. The same pass found two real model bugs that mattered more: `luma601`
  was not rounded per `fmadd` (leaving Python in float64 where the hardware is float32) and the
  CCT polynomial was folded before rounding, so the Python and JavaScript ports differed in the
  last ULP. Both are fixed and the parity table is now exact.
- **No L4.** Every number above is code; the match to in-game output is `T-9` / `T-34`.

## 6. The webapp port, and what still has to be decided there

`tools/webapp/grade.mjs` is the same pipeline as `scripts/grade_reference.py` in one dependency-
free ES module: `parseCode` / `uniformsFromCode` for a share code, `gradeDisplay` for a picture,
`gradeLinear` + acesChannel + `encode` for a renderer, `applyRow` for an ImageData buffer, and
`swatchColor` for a UI. `node tools/webapp/grade.test.mjs` checks it against a golden table
generated from the Python reference (`python3 scripts/grade_reference.py --emit-parity`): the
uniforms and the white-balance vectors agree to 1e-6 and the pixels to below a millionth of a
unit, so the two
implementations are the same maths, not two readings of the same prose. Float32 is applied
through `Math.fround` at every step because the save path truncates `value * 1000` with `fcvtzs`
(E-0161): a float64 port disagrees with the game on 15 scalars in `[-1000..2000]`.

For the [pinned PR #44 controls](COLOR_KEY_CHECKS.md), run `python3 scripts/test_color_key_checks.py`.
For a **preference save of an unchanged RGB key** rather than Share, the port also exposes
`saveLoadedHueTint(hueRaw, tintRaw)` (E-0330). Keep the original raw pair unless the
editor intends to simulate that particular save. Reloading the output before **each** save is
different from saving the same in-memory RGB again (E-0331).

For speed, `buildGrade()` builds the four uniforms once per code and `applyRow()` is a straight
loop over the buffer, so the per-pixel cost is the ACES inverse (60 bisection steps). Two options
are legitimate there and both stay inside what the code says:

- **Input LUT, not a whole-grade LUT.** For 8-bit inputs a 256-entry byte→linear table can cache
  the scalar decode/inverse without changing the subsequent RGB grade. Replacing the **whole**
  chain with three independent tables is different. Even with identical effective band keys,
  `W != 1` mixes the other channels into each output through luma. Constant key RGB, `W = 1`,
  fixed exposure and per-channel transfers are a sufficient separable case. Monotonicity is
  not sufficient. See the [same-red counterexample](COLOR_FILTER_FOLLOWUPS.md) (E-0335).
  `applyRow()` does not currently implement a table option.
- **Closed-form inverse.** The common profile has an exact inverse minus the quadratic root
  (E-0083, `scripts/aces_inverse.py`), which removes the bisection. `inverseAces` bisects on the
  forward function instead so it cannot drift from `acesChannel`; pick whichever the preview
  can afford, and keep the golden table as the check either way.

What the port cannot get from the code, and should expose as controls: **exposure** (E-0059,
E-0187, E-0217, E-0226) and **bloom** (E-0071, added before the grade). Both change the picture
more than any share-code field, and neither is in the 22 integers (E-0216).

## 7. Master temperature: the span a preview should expose (E-0304)

`masterTemperature` ships at 6500 K and no shipped profile differs (E-0089, E-0214), so a preview
can hard-code it — but a preview that *exposes* it needs the shape right. `white_balance(t)` is
strictly decreasing over the whole advertised 0…15000 K span (15001 integer inputs, 13694 distinct
vectors, no reversals), and the map has three plateaus, each from one instruction:

| Plateau | Entered K | Cause | Effect on the vector |
| --- | --- | --- | --- |
| Dead band | **13693…15000** (1308 values, 8.7 %) | callee's `K < 1000 → t = 1` guard (`0x348e2d4`) | none: every input gives `(3.0883, 0.1285, 0.0103)` |
| Blue floor | 12662…13610 (949) | `fcsel` at `0x348e420` pins blue to `0` | blue fixed at `0`, red/green still move |
| Red ceiling | 6434…6446 (13) | `fcsel` at `0x348e3b0`, `t²` fit overshoots by ≤ `0.42 %` | red `==` blue to 6 decimals; green still moves |

So the binding limit is **not** the remap's `15000` constant — that is a slope arm, and the remap
runs to `t = 15000 → −13076.9`, which the callee then floors. The practical range is much narrower
than the mechanism allows:

| mid-grey 64 | white-balance tear |
| --- | --- |
| 6400 K / 6700 K | 0.85 / 1.05 levels |
| 7150 K | 3.59 levels |
| 15000 K | `(64,64,64) → (132,16,4)` |

Two rules for a port. **Key any temperature cache on the integer**: the 13 K red ripple means the
map is only piecewise smooth inside a 0.5 % band, so a rounded bucket can straddle it. And **do not
let a code's temperature field imply range**: because the vector is constant past 13692 K, two
share codes that differ only above that point are indistinguishable, which is a place a value can
be written without changing a pixel.
