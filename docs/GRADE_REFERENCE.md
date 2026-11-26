# The displayed grade, as one reference implementation (porting note)

How the shipped colour filter turns a share code into the pixel you see, written so a preview
(Filter Lab or any web app) can port **one** tested module instead of re-deriving the pipeline
from prose. The executable form is [`scripts/grade_reference.py`](../scripts/grade_reference.py);
its tests are [`scripts/test_grade_reference.py`](../scripts/test_grade_reference.py) (40
assertions, no game files needed) and its literals are re-checked against A-1.10 by
[`scripts/grade_reference_dump.py`](../scripts/grade_reference_dump.py).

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
rgb  = min(rgb, 50.0 + 0.001)                                   white point + epsilon (E-0189, E-0166)
rgb  = max(rgb*(a*rgb + b) / (rgb*(c*rgb + d) + 0.14), 1e-4)    ACES filmic fit (E-0051)
out  = rgb^(1/2.2)                                              float32 0.45454547 (E-0166, E-0224)
```

The uniforms come from the share code before that, on the CPU:

1. **Panel → key per group** (E-0044, E-0046). `colour = HSVToRGB(hue/1000, tint/1000, 1)`; for
   Shadows/Midtones/Highlights multiply the colour by its own Rec.601 luma (the "tint also
   darkens" effect); brightness stays a separate scalar and becomes a `(1 + b)` gain; saturation
   stays the alpha lane. The **Simple** group skips the luma factor (E-0046, E-0181).
2. **Clamp each key** (E-0158, E-0212): `(brightness, saturation)` to `(1, 2)` from above and
   `(-1, 0)` from below.
3. **Range fields → `keyLerpData`** (E-0212): fields 2–5 are `R/1000`, clamped to `[lo, 5]`
   (`lo` is A-2's `0`; see §5), then repaired in order — `if !(d < m0) m0 = d+0.01`, then `m1`,
   then `b0` — and finally
   `keyLerp = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))`.
   Nothing is re-clamped after the repair, so a repaired bound can exceed 5.
4. **Simple + white balance fold** (`ApplyMasterOnRuntimeData`, E-0178): every band is multiplied
   by Simple's colour and by `(1 + b_band)(1 + b_simple)` and by the white-balance vector, and
   its alpha becomes `sat_band + sat_simple − 1`.
5. **Pack** (E-0176): `key0 = W(dark)`, `key1Delta = W(mid) − W(dark)`,
   `key2Delta = W(bright) − W(mid)`.

## 2. Every constant, with its provenance

`PARAMS` in the module carries this table with the raw hex; this is the summary.
`python3 scripts/grade_reference_dump.py` re-reads each one from A-1.10 and fails on a mismatch.

| Constant | Value | Where it is | Level |
| --- | --- | --- | --- |
| `aces_pack` | `17.928499, 0.214285, 17.357099, 4.214280` | `.rodata 0x0031be30`, loaded by `RuntimeData.Default()` (E-0189) | L3 |
| ACES scale | `0.14` | `.rodata 0x003bdd84`, `fadd`ed in `SetACESParam` (E-0166) | L3 |
| white point | `50.0`, plus `0.001` | `mov w9,#0x42480000`; `.rodata 0x003beb78` (E-0189, E-0166) | L3 |
| display encode | `0.45454547` (`0x3ee8ba2f`) | `.rodata 0x003bdd38` — the exact float32 `1/2.2` (E-0166) | L3 value, L2 consumer |
| luma | `(0.2125, 0.7154, 0.0721)` linear; `(0.299, 0.587, 0.114)` for the swatch | E-0050; E-0046 | L3 |
| key clamp | `(1, 2, 5, 5)` upper, `(-1, 0, 0, 0)` lower | `.rodata 0x00314af0`; A-2 immediates (E-0212, E-0205) | L3 upper, assumption lower |
| Range repair step | `0.01` | `.rodata 0x003be190` (E-0212) | L3 |
| swatch pitch | `45°` | `BRColorLabView+0x24c` (E-0044, E-0163) | L3, value is prefab data |

Two details in the shader constants are worth copying exactly rather than "cleaning up":

- The ACES coefficients are **not** the reference Narkowicz `(2.51, 0.03, 2.43, 0.59)`; they are
  a 6-significant-digit decimal spelling of those divided by `0.14`, differing from exact
  quotients by tens of ULPs (E-0189). A preview that "simplifies" them will not reproduce a
  save-time round trip.
- `0.4545f` (`0x3ee8b439`) occurs **zero** times in A-1. The shader text's `0.45449999` is the
  shortest float32 spelling of the literal `0.4545` that prints from `0.45454547`; the only
  float32 constant of that shape in `.rodata` is `1/2.2`. Use `1/2.2`, not a rounded `0.4545`
  (`0.4545` is 3.3e-5 low, which at display 0.05 is 2.3e-4 — under a 1/255 step, but it is free
  to get right).

## 3. Porting it: three traps that decide whether the preview looks right

**Trap 1 — the input is not linear.** The grade runs on scene-linear HDR light (E-0213). If the
preview's input is a screenshot or a video frame, it must undo the *whole* ACES + gamma chain
first, not just the gamma. Feeding display values in as if they were linear light lifts a
mid-grey of 64 to **104** and a 158 grey to **205**. That is not a subtle error; it is the
difference between "the filter does nothing noticeable" and "the filter blows out the frame".
Use `grade_code(..., undo_existing_curve=True)` (the default) for pictures, and
`grade_display_from_linear()` when a real renderer already holds linear light.

The inverse is many-to-one above the shoulder, so it raises rather than guessing; the module's
`inverse_aces()` bisects on the exact forward function, the same curve the game applies.

**Trap 2 — the shipped white balance is not an identity.** A "neutral" share code (`0_1_30_300_
1000_1500` then four `0_0_0_1000` groups) composes to `key0 = (1.0365, 0.9778, 1.0187, 1.0)` and
two zero deltas, because `masterTemperature = 6500 K` is not neutral after the luma
normalisation (E-0209). On an already-graded picture that is a lift of about **+1.3 / −0.8 /
+0.6** 8-bit levels at mid-grey and up to **+1.9 / −1.2 / +1.0** on a skin tone — small, but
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
less than 2 8-bit levels — only the white balance shows. These are the module's own outputs and
make a usable first test for a new implementation:

| Input (display) | Neutral code → | Δ 8-bit |
| --- | --- | --- |
| `(64, 64, 64)` | `(65, 63, 64)` | `+1.3, −0.8, +0.6` |
| `(158, 158, 158)` | `(160, 157, 159)` | `+1.9, −1.2, +1.0` |
| `(242, 242, 242)` | `(243, 242, 243)` | `+0.5, −0.3, +0.3` |
| `(158, 112, 89)` skin | `(160, 111, 90)` | `+1.9, −1.2, +0.8` |
| `(89, 140, 217)` sky | `(91, 139, 217)` | `+1.6, −1.2, +0.6` |
| `(56, 89, 38)` foliage | `(57, 88, 39)` | `+1.1, −1.0, +0.4` |
| `(0, 0, 0)` | `(4, 4, 4)` | the `1e-4` floor |

The neutral-code grey ramp, useful because it shows the curve rather than one point:

```
  0→4   15→15  30→31  45→46  60→61  75→76  90→92  105→107  120→122
135→137 150→152 165→167 180→182 195→197 210→211 225→226 240→241 255→255
```

The Apex (Cranked) code — `0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_
220_1020_0_0_0_1000` (E-0040) — reproduces the documented uniforms and yields, on the same
pipeline, `(64,64,64) → (70,68,60)`, skin `(158,112,89) → (168,120,85)`, sky
`(89,140,217) → (101,149,212)`: a warm, lifted look.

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
- **`E-0172`'s remap and `E-0209`'s table disagree for temperatures other than 6500 K.** The
  documented remap is decreasing (5800 K → 7415 K, E-0172), while the instruction quoted for it
  (`fmadd s0, s0, s1, s1`) reads as an increasing slope of `6500/8500`. E-0209's RGB column, and
  therefore this module, follow the table. `T-56` finds nothing stores a temperature other than
  6500 K, so the shipped look cannot depend on the difference; it is recorded as a lead in
  `E-0296`, not patched, because the corpus should not silently gain a third reading.
- **No L4.** Every number above is code; the match to in-game output is `T-9` / `T-34`.

## 6. The webapp port, and what still has to be decided there

`tools/webapp/grade.mjs` is the same pipeline as `scripts/grade_reference.py` in one dependency-
free ES module: `parseCode` / `uniformsFromCode` for a share code, `gradeDisplay` for a picture,
`gradeLinear` + acesChannel + `encode` for a renderer, `applyRow` for an ImageData buffer, and
`swatchColor` for a UI. `node tools/webapp/grade.test.mjs` checks it against a golden table
generated from the Python reference (`python3 scripts/grade_reference.py --emit-parity`): the
uniforms agree to 1e-6 and the pixels to below a millionth of a display unit, so the two
implementations are the same maths, not two readings of the same prose. Float32 is applied
through `Math.fround` at every step because the save path truncates `value * 1000` with `fcvtzs`
(E-0161): a float64 port disagrees with the game on 15 scalars in `[-1000..2000]`.

For speed, `buildGrade()` builds the four uniforms once per code and `applyRow()` is a straight
loop over the buffer, so the per-pixel cost is the ACES inverse (60 bisection steps). Two options
are legitimate there and both stay inside what the code says:

- **LUT.** Precompute a 256-entry table per channel through the whole chain and index it. Exact
  only where a channel's output depends on that channel alone, which is false for any code whose
  bands differ (the Rec.709 luma couples them). Usable for a live slider preview, not for the
  authoritative render.
- **Closed-form inverse.** The common profile has an exact inverse minus the quadratic root
  (E-0083, `scripts/aces_inverse.py`), which removes the bisection. `inverseAces` bisects on the
  forward function instead so it cannot drift from `acesChannel`; pick whichever the preview
  can afford, and keep the golden table as the check either way.

What the port cannot get from the code, and should expose as controls: **exposure** (E-0059,
E-0187, E-0217, E-0226) and **bloom** (E-0071, added before the grade). Both change the picture
more than any share-code field, and neither is in the 22 integers (E-0216).
