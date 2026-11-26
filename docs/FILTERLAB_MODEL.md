# Filter Lab's model, pinned (the T-9 baseline)

> **Read this first (updated for T-42, 2026-11-26).** §1 records Filter Lab's pinned model and what the code says about each field; §2 and §3 are now **the game**, from code, with Filter Lab kept alongside as the thing to beat; §4 lists the model's old weak spots with the answer to each; §5 is what an in-game check can still settle; §6 is the preview's delta. The whole of §2 is executable as `scripts/bcgs_grade_model.py` (`--selftest` runs the gates and CI runs it). Filter Lab's own maths is still transcribed below where it differs, because the point of this file is the comparison.

The companion project, [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator), previews a share code by fitting a model to in-game before/after screenshots (Evidence **E-0003**). That fit mixes three kinds of number: ones confirmed in game, ones measured from screenshots, and ones chosen because they fit best. This file separates them, so the first code-level finding has something exact to be tested against instead of "about 2.4×".

**Source, pinned:** `kuletxcore/CODM-share-code-generator` at commit `076aa1bf7a4341da7eb3f2b1a087cc3834351614` (2026-11-21), files `src/lib/codm.ts`, `src/lib/gpuGrade.ts`, `docs/AFTER-MERGE.md` §7 and `README.md` § Share code format. Transcribed by an agent on 2026-11-23; re-read that commit before quoting a constant in Evidence.md, since the file will keep moving.

**What this file is not.** It does not replace [Evidence.md](../Evidence.md): every game claim in §2–§4 carries its Evidence ID, and nothing here may be cited as L2 or L3 on its own. Before T-42 this file was purely the ruler. Since T-42 it also carries the code-derived model, marked per row, so the preview has one place to port from.

## How to use it

The worksheet's method, kept for future rows: when a code or shader finding lands, find its hypothesis in §3 and fill the row's **Found** line with the artifact location and the Evidence ID. Three outcomes, all worth an entry:

- **matches** the pinned value: write it at L3 citing A-1.1/A-1.2, and raise H-n with both entries.
- **differs**: write the entry at L3, set H-n to `refuted by E-XXXX` or rewrite it, and open the companion-repo issue for T-9 (the calibration screenshots decide which side is wrong).
- **absent** (the game does it another way): that is still an L3 finding, and usually the most interesting one.

## 1. Share-code side (Q-1, tested by T-7)

Twenty-two integers joined by `_`. Filter Lab's decoder:

| Index | Filter Lab field | Mapping to what the UI shows | Falsifier for the parser |
| --- | --- | --- | --- |
| 0 | `preset` | 0–4 = Preset #1–#5 | 1-based slot, or 5 slots over a different range |
| 1 | `enabled` | 0 or 1 | a bool, or a bit field shared with the preset |
| 2 | `shadowPos` | 0–1000 handle on the Range bar | display units, or a float 0–1 |
| 3 | `shadowEdge` | falloff, `≥ 0`; the game writes handle + 100 after a drag, default 300 | a smaller fixed offset, or stored as a width instead of an end |
| 4 | `highlightPos` | 0–1000 handle | as index 2 |
| 5 | `highlightEdge` | falloff, `≥ 0`, default 1500 | as index 3 |
| 6–9 | group **Simple** | `hue tint brightness saturation` | groups in another order, or Simple last |
| 10–13 | group **Shadows** | as above | as above |
| 14–17 | group **Midtones** | as above | as above |
| 18–21 | group **Highlights** | as above | as above |

Per-field raw → panel mapping (`decode`, and the inverse in `encode`):

| Field | Raw range | Filter Lab mapping | Note |
| --- | --- | --- | --- |
| hue | 0–1000 | `deg = raw / 1000 × 360` | 8 swatches 45° apart, slider 0–100 between them (`hueFrom`: `swatch × 45 + pos × 0.45`, inverse `swatch × 125 + slider × 1.25`) |
| tint | 0–1000 | `raw / 10` → 0–100 | |
| brightness | −1000–1000 | `raw / 20 + 50` → 0–100 | raw 0 is 50, neutral |
| saturation | 0–2000 | `raw / 20` → 0–100 | raw 1000 is 50, neutral |

Defaults, which double as the neutral code: preset 0, enabled 1, handles 30/300/1000/1500, then `0_0_0_1000` for each of the four groups. Range handles run 0–1000 because "the game refuses a code with a handle past 1000 and imports the default instead" (README, marked confirmed in game).

Validation (`decode`) — all of it is a guess the parser should settle:

- exactly 22 parts, each matching `^-?\d{1,5}$`;
- indices 0–1 in `[0,4]` and `[0,1]`; 2 and 4 in `[0,1000]`; 3 and 5 `≥ 0` (no upper bound known);
- group fields in `[0,1000]`, `[0,1000]`, `[-1000,1000]`, `[0,2000]`, in that order;
- anything else → reject the whole code.

**Found (L3, E-0149 to E-0151) — the parser is both looser and harsher than this list.** It splits on `_`, requires exactly 22 parts, and then runs 22 unrolled `ok = ok && TryParse(split[i], out v)` blocks, each followed by `SetCurrentPlayerInt(key_i, v, true)`.

- **Harsher:** a single field that does not parse rejects the whole code (the toast), *and* the write still happens — the fields before the bad one with their values, the bad one and every field after it as `0`. Filter Lab's "anything else → reject the whole code" is right about the verdict and wrong about the side effect: a rejected import can zero the later fields of the saved plan.
- **Looser:** there are **no** range checks in the import path — not the `0–1000` caps, not the falloff upper bound, not the `0/1` on slot 1. The only compares in the parser are the 22 `split[i]` bounds checks, and the value is stored as parsed (E-0150). So `[0,4]`, `[0,1]`, `[0,1000]` and `[-1000,1000]` are *panel* domains (E-0053's `ConstrainValue`), not parser domains.
- **Different grammar:** each part is `[whitespace][+|-]digits[whitespace]` inside Int32 — so `007` imports as `7`, `" 5 "` imports, a leading `-`/`+` is accepted on any field, and a decimal point, exponent, thousands separator, `NaN`, an empty part or a trailing `_` (23 parts) fails. `^-?\d{1,5}$` is close but not the rule: there is no five-digit cap (Int32 is the cap) and whitespace is allowed.

**Found (L3, E-0155 to E-0161) — downstream runtime gates, shader clamps, and Customize Color slider rounding:**

- **Share/Apply UI (`E-0155`):** `OnApplyBtnClick` checks `m_SelectedIndex ∈ [1, 5]`, prompts `COVER_TIPS` when `HasCurrentPlayerKey("{prefix}{slot}_ProfileIdx")` is true, and passes `UIInput.mValue` verbatim to `ApplyPlanProfileCode` (no trimming or `"1-"` stripping). `OnShareBtnClick` copies `GetPlanProfileCode` verbatim.
- **Preset & field 1 (`E-0156`, `E-0192`):** `CheckSinglePlanProfile` and `ApplyCustomColor` reject any `ProfileIdx` outside `0..4`, falling back to unmodified scene defaults even though import toasted `APPLY_TIP2`. Field 1 (`_Profile{field0}`) is read only with `HasCurrentPlayerKey`, so any integer works identically on load. Selecting `ProfileIdx` (`0..4`) updates only `m_OverrideBCGS = CurProfiles[ProfileIdx]`, leaving `Exposure`, `ACES`, and `Bloom` on `m_Profile` untouched (`E-0192`).
- **Hue wrap & shader clamp (`E-0157`, `E-0158`):** `LoadColorKeyFromPrefs` feeds `Color.HSVToRGB(..., hdr: true)`, wrapping `Hue` on `[-166..1166]` (collapsing outside to black) and leaving `Tint` unclamped. `CalculateShaderUniformData` caps `(bri, sat, Range0..3)` via `ConstrainValue` at `(1000, 2000, 5000, 5000)` raw (`(1, 2, 5, 5)` floats) and `ConstrainKeys` repairs inverted Range splits by `+10` raw (`+0.01f`).
- **Customize Color UI (`E-0159` to `E-0161`, `E-0163`):** Opening Customize Color clamps Range handles to `[0, 1000]` (`UIProgressBar.Set`). Red@100 and Orange@0 both store `125` and reopen as Orange@0; `Hue = 1000` (`S > 0`) and `Tint = 0` reopen as Red@0; `TintBar` clamps to `[10, 1000]` (`1%` floor). Bar tap and drag share `ScreenToValue`, `+`/`-` buttons step `1` unit/`0.1s`, `OnDigitChange` rounds only the label, and `SaveToLocal_New`/`SaveColorKeyToPrefs` truncate `float32 × 1000f` toward zero via `fcvtzs`. `×1000` and `÷360` are compiled immediates and the `45°` swatch pitch is a serialized field (`BRColorLabView+0x24c`, E-0163).

**What the code should tell us that Filter Lab cannot:** the real field names and types (int vs float, and whether a `…/1000f` appears); whether the game *clamps* out-of-range values instead of rejecting them; what a rejected import says on screen; whether the preset slot is an index into a shared preset array; and whether the four group records are one struct type instantiated four times (that would confirm the order is fixed by an array, not by a UI convention).

## 2. The grade maths (Q-2 to Q-4, tested by T-8)

> **Rewritten for T-42 (2026-11-26).** §2.1 and §2.2 used to describe Filter Lab's fit. They now describe **the game**, step by step, as read from A-1, with each step's Evidence ID. Filter Lab's fitted numbers are kept only where they are still the thing to beat, in the "Filter Lab" column of §2.2. The executable form of §2 is `scripts/bcgs_grade_model.py` (run `python3 scripts/bcgs_grade_model.py --selftest`; CI runs it too). Nothing in §2 is L4: no in-game screenshot comparison has been done (T-9, T-34).

### 2.1 What happens to one pixel, in order

Two different things are easy to conflate here. The **CPU** builds four `vec4` uniforms once per change; the **GPU** grades every pixel with them. Both are below.

**The CPU, once per change (overridable by a share code, E-0216):**

1. **One key per group** (E-0044, E-0046, E-0157). For each of the four groups (`Simple`, `Shadows`, `Midtones`, `Highlights`) take its four stored ints `(hue, tint, bri, sat)`:
   - `c = HSVToRGB(hue/1000, tint/1000, 1)` — a plain HSV wheel, `hdr: true`, so `tint > 1000` gives negative channels. `tint = 0` returns white for any hue; `hue ≤ −167` or `≥ 1167` returns black.
   - Zone groups only: `c ← c · L601(c)` where `L601 = 0.299R + 0.587G + 0.114B`. Simple skips this (E-0046).
   - `k.rgb = (1 + bri/1000) · c`, `k.w = sat/1000` (0–2, 1 neutral).
2. **Master fold and white balance** (E-0046, E-0178, E-0172, E-0209). `W(k)` is applied identically to all three zone keys:
   - `m = Simple's k`, `wb = CCTtoRGB(remap6500(masterTemperature))`, then `wb ← wb / L601(wb)`;
   - `W(k).rgb = k.rgb · m.rgb · wb`, `W(k).w = k.w + m.w − 1`.
   Because `W` is applied before the differences, Simple cancels out of the two deltas entirely and survives only as the frame-wide multiplier in `key0`.
3. **Range → `keyLerpData`** (E-0045, E-0212, E-0222). Fields 2–5 are `R0..R3`; `d = clamp(R0/1000, 0, 5)`, `m0 = clamp(R1/1000, 0, 5)`, `m1 = clamp(R2/1000, 0, 5)`, `b0 = clamp(R3/1000, 0, 5)`; a `≥`-triggered `+0.01` repair forces `d < m0 < m1 < b0`; then
   `keyLerpData = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))`.
4. **The four uploaded `vec4`s** (E-0176, E-0177, E-0184): `key0 = W(dark)`, `key1Delta = W(mid) − W(dark)`, `key2Delta = W(bright) − W(mid)`, `keyLerpData` as above. No texture, no LUT (E-0050, E-0048).

**The GPU, every pixel** (E-0050, E-0051, E-0224) — scene-linear in, one gamma-2.2 encode out:

```
L  = 0.2125·R + 0.7154·G + 0.0721·B          // Rec.709 of the linear pixel
w1 = saturate(L·keyLerpData.x + keyLerpData.y)   // dark -> mid
w2 = saturate(L·keyLerpData.z + keyLerpData.w)   // mid -> bright
k  = key0 + key1Delta·w1 + key2Delta·w2          // one combined key, all four lanes
rgb = lerp(L, rgb, k.w)                          // saturation first, luma preserving
rgb = k.rgb · rgb                                // tint + brightness
rgb = max(_ExposueOffsetValue + _CameraExposure, 0) · rgb
rgb = min(rgb, 50.001)                           // = ACES whitePoint 50 + 0.001
rgb = max( x(ax+b) / (x(cx+d) + 0.14), 1e-4 )    // x = the clamped pixel
rgb = pow(rgb, 1/2.2)                            // single encode; backbuffer is not sRGB
```

### 2.1a Blends: what the CPU does while a profile is in flight (T-47, E-0235 to E-0237)

The four uniforms above are rebuilt from whichever profile the post-effect component currently points at. That pointer is not always a finished profile: a three-field record under `+0xe0` holds a blend.

| Field | Meaning | Read as |
| --- | --- | --- |
| `[+0xe0] + 0x10` | float progress `f` | every consumer tests `f < 1.0` **strictly**; `f ≥ 1` means "finished, use the target" |
| `[+0xe0] + 0x18` | target `CODPostEffectProfile` | what the grade uses once `f ≥ 1` |
| `[+0xe0] + 0x20` | source profile | kept for the reverse blend |

- **The grade re-reads this record every frame.** `SetBCGSParam` calls `GetBCGS`, then computes the uniforms from the result, so a mid-blend frame is graded with the **interpolated** profile, not with a stale one and not with a shader-side fade (E-0236).
- **So a preview must interpolate settings, then recompute.** Lerp the `CODPostEffectProfile` sub-settings (the ring/radial-blur/distortion/exposure groups and the four colour keys), then run §2.1 steps 2–4 again. Do **not** average `key0/key1Δ/key2Δ` or `keyLerpData`: `keyLerpData` is a reciprocal of the band edges (E-0212), so the average of two uniforms is not the uniform of the average.
- **Two drivers, no shared state.** The style blend ramps `[+0xe0]+0x10` by `dt / duration`, `duration = [cfg+0x14]` in seconds; the zone/range blend keeps its own progress (`+0x78`) and its weight is `1 − sqrt(sqrDist)/radius`, clamped. Both are linear in time or distance, not eased (E-0236).
- **Where a preview stops.** `duration` is per-trigger-zone asset data (`[cfg+0x14]`), not a compiled constant and not in the share code, so "how fast does a zone fade in" is unreadable from the code alone. And `Lerp 0x73b1488`, the only writer of the fraction, has no direct caller in the readable image, so *what* starts a style blend is unproven (E-0236).

`_aces_pack` is uploaded as the profile's stored quadruple **× 0.14**, which cancels the shader's `+0.14`; the shipped quadruple is `(17.9285, 0.214285, 17.3571, 4.21428)`, i.e. Narkowicz `(2.51, 0.03, 2.43, 0.59)` over `0.14` (E-0056, E-0188, E-0189). On tiers without the R11G11B10F target the grade and the ACES stage are stripped and a separate one-pass curve runs instead (E-0095, E-0102).

Three things Filter Lab's model does differently, and what each costs, are quantified in §6. Two are worth stating here because they change the *shape*, not a constant:

- **It is one interpolated key, not four sequential passes.** There is no per-zone order to get right, no zone that runs "after" another, and no per-zone luma recomputation.
- **A band weight is a linear `saturate`, and it reads scene-linear luma.** With the default Range (`30_300_1000_1500`) the shadows ramp spans linear `0.03–0.30` and the highlights ramp `1.0–1.5`, so Highlights is exactly zero on any un-bloomed LDR pixel (E-0071 explains when it does fire).

### 2.2 Every constant, with how much to trust it

| Quantity | The game (code) | Evidence | Filter Lab's fit | Where the fit came from |
| --- | --- | --- | --- | --- |
| Display encode | one `pow(x, 1/2.2)`; the backbuffer is not an sRGB surface on GLES3 or Vulkan, so nothing else encodes | E-0051, E-0224 | 2.2 both ways | fitted |
| Tone map | ACES: `x(ax+b)/(x(cx+d)+0.14)`, `x ≤ 50.001`, `max(·, 1e-4)` | E-0051, E-0188, E-0189 | Reinhard inverse `l/(1−l)` | fitted |
| ACES pack (shipped) | `(17.9285, 0.214285, 17.3571, 4.21428)`, white point `50.0` | E-0188, E-0189 | not modelled | — |
| White clamp | `50.001` scene-linear (reached only far above LDR) | E-0188 | `0.999` display | chosen for safety |
| Luma for band weights | Rec.709 `(0.2125, 0.7154, 0.0721)` on the **linear** pixel | E-0050, E-0047 | Rec.709 on display luma | assumed |
| Swatch dimming luma | Rec.601 `(0.299, 0.587, 0.114)` of the **swatch colour**, zones only | E-0046, E-0179 | Rec.709-based, measured | fitted to red + cyan |
| Band edges | linear in linear light: `saturate(L·x + y)` with `x, y` from `keyLerpData` (§2.1 step 3) | E-0047, E-0212 | `at(v) = (v/1000)^(1/2.2)`, handles in display space | fitted |
| Band shape | **linear ramp**, independent weights (they may overlap when handles are moved) | E-0050 | `smoothstep` | a guess |
| Tint weight | linear: the colour is `HSVToRGB(hue, tint, 1)`, so per channel `1 − tint·(1 − hueRGB)` | E-0046, E-0157 | `1 − (1 − t)^1.5` | fitted to 2 points |
| Saturation | `k.w = sat/1000`, clamped `≤ 2`; applied as `lerp(L, rgb, k.w)` **before** the tint multiply | E-0046, E-0050, E-0179 | `×1.75` at 100 on a piecewise `satGain` | fitted |
| Brightness | `(1 + bri/1000)` — one rule, all zones, `0…2×` | E-0046 | `2.4` top, `3.3` Shadows, `^1.56` toe | fitted |
| Composition | one interpolated key per pixel (§2.1) | E-0050, E-0176, E-0184 | four sequential passes, saturated first, Simple last | assumed |
| White balance | fixed multiplier from `masterTemperature` (default `6500 K` ⇒ `(1.0365, 0.9778, 1.0187)`), before the bands **and** before ACES | E-0172, E-0209, E-0231 | none | not modelled |
| Exposure | `max(_ExposueOffsetValue + _CameraExposure, 0)`, a plain multiplier | E-0050, E-0187, E-0234 | folded into brightness | fitted |
| LUT | none anywhere on the grade path | E-0050, E-0048, E-0188 | none assumed | — |
| Black floor | `max(·, 1e-4)` before the encode ⇒ display `0.0152` (`≈ 4/255`) | E-0051, E-0231 | none | — |

**What the code decided that a fit could not.** (a) The tone map is ACES, not Reinhard, which is why effects fade near white. (b) Saturation is a 0–2 luma-preserving lerp, not a 1.75× gain, and it runs before tint. (c) Brightness is one `1 + b` rule for every zone — Filter Lab's `2.4`/`3.3` split is the ACES + gamma stage being absorbed into a gamma-space model. (d) There is no LUT. (e) The 6500 K white balance is a real, code-fixed warm cast that no share code can remove, and a preview that omits it is off by up to 3 levels on mid-grey (E-0231).

### 2.3 The eight swatch colours

The swatches are **a plain HSV wheel at 45° pitch** (E-0044, E-0160, E-0163). A swatch `k` at full tint is `HSVToRGB(k·125/1000, 1, 1)`; the hue slider adds `slider·45/360` on top. At tint `1000` (E-0232):

| Swatch | Hue raw | RGB (linear/key colour) | Rec.601 luma |
| --- | --- | --- | --- |
| Red | 0 | (1, 1, 0) | 0.8860 |
| Orange | 125 | (0.25, 1, 0) | 0.6618 |
| Lime | 250 | (0, 1, 0.5) | 0.6440 |
| Green | 375 | (0, 0.75, 1) | 0.5543 |
| Cyan | 500 | (0, 0, 1) | 0.1140 |
| Blue | 625 | (0.75, 0, 1) | 0.3382 |
| Purple | 750 | (1, 0, 0.5) | 0.3560 |
| Magenta | 875 | (1, 0.25, 0) | 0.4457 |

Note what the wheel does to Filter Lab's table: the wheel order runs red → orange → **lime → green → cyan → blue → purple → magenta**, so "Cyan" is `(0, 0, 1)`, a pure **blue**, and Filter Lab's `Cyan (0, 0.91, 1)` and `Blue (0, 0.35, 1)` are one and two swatches further round. The dimming factor also depends on tint (it is the luma of a desaturated colour), so there is no single "dims to 0.299" number per swatch: red at tint `1000` gives `0.8860`, the same swatch at tint `100` gives `0.299` (E-0046, E-0232).

## 3. Worksheet: H-1 to H-8

Each hypothesis gets what would confirm it, what would refute it, and where in A-1 to look. Per E-0008 the compiled code is inside `lib/arm64-v8a/libunity.so` (no `libil2cpp.so`), with `global-metadata.dat` in `base.apk`; per E-0009 the asset packs are custom `.pak`, so a shader or LUT may not be directly readable.

**H-1 · the 22-number layout.** *Confirm:* one parse of 22 slots in this order (preset, enabled, four Range values, then Simple, Shadows, Midtones, Highlights of four values each), with a struct or array whose field order matches. *Refute:* a different count, groups in another order, or floats stored 0–1 instead of integers. *Look:* runbook step 4 — type names from `global-metadata.dat` near `ShareCode`, `GraphicStyle`, `Customize`; the method behind Import. *Found:* L3 for both codec and downstream runtime clamps. Panel → key: hue `(swatch + slider)·45/360`, tint = slider, brightness `lerp(−1, 1, slider)`, saturation `2·slider` (E-0044); Range vector = (shadowEnd, shadowEnd + 0.1, highlightStart, highlightStart + 0.1), i.e. falloff = handle + 100 (E-0045). Filter Lab's raw numbers are these key values × 1000, quantized toward zero via `fcvtzs` when saved from Customize Color (E-0161) or copied verbatim on Share (E-0155). The 22-integer build/parse is read at L3 (E-0061 to E-0064, E-0180): **22 decimal integers joined by a single `_`**, 21 separators, no prefix or suffix, and the part count is checked exactly; A-1.1 ships no literal 22-int neutral code or `"Invalid Share code"` toast (E-0164, E-0165). Field order in code: 0 `ProfileIdx`, 1 a value keyed `{plan}_Profile{field0}`, 2–5 `Range0..3`, 6–9 `Master0..3`, 10–13 `Dark0..3`, 14–17 `Middle0..3`, 18–21 `Bright0..3`. Runtime gates (E-0156 to E-0159, E-0191, E-0192): **field 0 must satisfy `0 <= ProfileIdx < 5`** or `CheckSinglePlanProfile` / `ApplyCustomColor` abort to unmodified scene defaults even though import succeeds, and `ProfileIdx` updates `m_OverrideBCGS` only without mutating profile assets or switching `Exposure`/`ACES`/`Bloom`; **field 1 is only tested with `HasCurrentPlayerKey`** (`0`, `1`, or any integer works identically — it is neither a global nor a boolean "enabled" switch); `Hue` outside `[-166, 1166]` with `Tint != 0` collapses `HSVToRGB` to black while `Tint` is unclamped (`hdr: true`, E-0157); `ConstrainValue` caps `(bri, sat, Range0..3) <= (1000, 2000, 5000, 5000)` and `ConstrainKeys` repairs inverted Range splits by `+10` raw in the shader (E-0158), whereas opening Customize Color clamps both Range handles to `[0, 1000]` via `UIProgressBar.Set` (E-0159).

**H-2 · hue encoding.** *Confirm:* `swatch × 125 + slider × 1.25` (or `0–1000 → 0–360°` with 8 swatches), and a swatch table with 8 entries 45° apart. *Refute:* hue stored as float degrees, 16 or 12 swatches, or wrapping at 1000. *Look:* runbook steps 3–4; the UI's 8 colour buttons. *Found:* supported at L3 with wrap and truncation nuances (E-0044, E-0160, E-0161, E-0163): the panel stores 8 swatches at 45° steps (field `+0x24c`) and builds `H = (swatch + slider)·45/360` (`swatch×125 + slider×1.25` raw before `fcvtzs(H × 1000f)` truncation toward zero). Red@100 and Orange@0 both store `125` and reopen as Orange@0 (`swatchIdx = (int)(H·360/45)`), `Hue = 1000` (`S > 0`) and `Tint = 0` both reopen as Red@0 via `Color.RGBToHSV`, and `OnColorProfileChange` clamps `TintBar` / `AdvancedTintBar` to `[0.01, 1.0]` (`1%` / `10` raw floor when reopened). The slider half of the mapping is `clamp01((sel − lo)/(hi − lo))` for a Basic slider and `lerp(lo, hi, m)` for the Advanced one, with `lo`/`hi` read from serialized view fields (`+0x254`, `+0x258`, `+0x25c`, `+0x260`, swatch pitch `+0x24c`), not from compiled constants — so the raw↔label correspondence is settable per prefab and its numbers are still open (E-0229).

**H-3 · linear HDR light before a tone map.** *Confirm:* a grade that runs in linear light with a tone map after it (`l/(1−l)` or an equivalent exposure curve), or a LUT baked from that pipeline. *Refute:* grading in display/sRGB space; a filmic/ACES curve; an LDR pipeline with no HDR target. *Look:* runbook step 5 — the post-process material properties, then step 6 for the tonemap shader. *Found:* L3, partly confirmed / Reinhard half refuted (E-0050, E-0051). The Uber fragment grades and exposes in linear light, then applies a rational tone curve with a `+0.14` denominator and `pow(., 0.4545)`. In all four shipped `SetACESParam` copies the `0.14` scale and `0.001` white-point offset are `.rodata` loads (`0x3bdd84`, `0x3beb78`, E-0166), not compiled immediates. The Narkowicz literals `2.51/0.03/2.43/0.59` occur nowhere in the 275 MB binary (E-0057); however, `CODPostEffectProfile.ACES` (`+0x30`) is `SimpleACESSetting` (`TD[19543]`, embedding `RuntimeData` at `+0x40..+0x60`), and `RuntimeData.Default()` (`0x0998ae40`) loads the 6-digit Narkowicz/0.14 quadruple `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` directly from plain `.rodata` `0x0031be30` with `whitePoint = 50.0f` (L3, E-0188, E-0189). Twelve of fourteen inline `CODPostEffectProfile` records retain that constructor default, while WinnerCircle and GameFrontEnd store different groups (E-0072, E-0089). Field identity is confirmed at L3 (`SimpleACESSetting` + `RuntimeData`: `aces_a..d`, `aces_pack`, `whitePoint`; E-0088, E-0093, E-0188). The whole displayed chain is now executable (`scripts/bcgs_grade_model.py`, E-0234), and on the shipped `6500 K` white balance the neutral code maps mid-grey `128` to `(131, 126, 129)` and lifts black to `4/255` (E-0231).

**H-4 · tint weight and swatch colours.** *Confirm:* a weight curve through 0.33 at Tint 25 and 0.65 at 50 (exponent 1.5 or an equivalent curve/table), and swatch colours that are not a plain hue wheel. *Refute:* linear weight, or wheel-exact colours. *Look:* runbook step 5; if the grade is LUT-baked, the swatch colours are in the bake parameters. *Found:* refuted as written (L3, E-0046): key colour = `Color.HSVToRGB(hue, tint, 1)`, a plain HSV wheel (orange (1, 0.75, 0), not 0.84), linear in tint per channel. The zone luma factor of H-5 makes the visible result non-linear, which may be what the `^1.5` fit absorbed.

**H-5 · a band tint also darkens.** *Confirm:* a per-zone scalar derived from the swatch's own luminance, applied on top of the tint, and absent for the Simple group. *Refute:* identical darkening for every swatch, darkening on the Simple group too, or none. *Look:* runbook step 5, same method as the tint weight. *Found:* supported in form (L3, E-0046): zone key = `(1 + bri)·colour·L601(colour)` with `L601 = 0.299R + 0.587G + 0.114B`; the master (Simple) is multiplied in without a luma factor. Dimming at tint 100: red 0.299, orange 0.739, lime 0.736, green 0.615, cyan 0.701, blue 0.261, purple 0.264, magenta 0.385 (Filter Lab uses Rec.709-based measured values). **Simple is a frame-wide factor, not one of the passes**: `ApplyMasterOnRuntimeData` folds Simple into each band identically and depends only on Simple's own fields (E-0178), and the shader's constant term (`key0`) is the Shadows band, not Simple (E-0176, E-0177, E-0184).

**H-6 · saturation before tint, 1.75× at 100.** *Confirm:* luma-preserving chroma scaling applied before the tint multiply, with a top gain near 1.75 (or a curve/table that passes through it). *Refute:* tint first (which would make "Saturation 0 + tint" not produce a tinted grey); a plain ×2; HSV-space saturation. *Look:* runbook step 5; the observable is E-0003's Saturation 0 + Red 25 screenshot. *Found:* order confirmed, 1.75× refuted (L3, E-0046, E-0050). Shader does `rgb = lerp(L, rgb, key.w)` then `rgb = key.rgb * rgb` — sat before colour, luma-preserving, top gain 2 at panel 100. No 1.75 constant.

**H-7 · brightness is exposure, with a Shadows exception.** *Confirm:* a multiplicative gain, black at 0, straight above 50 to about 2.4×, and a different top (about 3.3) for the Shadows zone only. *Refute:* additive brightness, a saturating curve, one top for all four zones, or a different split point than 50. *Look:* runbook step 5. *Found:* partly refuted (L3, E-0046, E-0051): key gain `1 + bri` is 0–2× for every zone; the shader then runs the tone curve + `pow(1/2.2)`, which is what the 2.4/3.3 and `^1.56` fits were absorbing. No Shadows exception in the grade. The camera exposure is a separate multiplier again, computed on the CPU as `1 / (100 × 1.2 × s0 × s2² / s1)` on auto or `2^EV` on fixed EV via `Exp2` (all passing `max(·, 0.1)` and `ClampMatchOBAndFreeViewExposure`, E-0059, E-0187), so a preview that models only `1 + bri` cannot split the two.

**H-8 · Range handles and the empty default Highlights.** *Confirm:* band weights whose edges sit in linear light (equivalently the inverse-gamma display thresholds), with highlights taking only what shadows leave, so the default 1000/1500 range leaves the Highlights zone at zero. *Refute:* handles read in display space; independent band weights that can overlap; a non-zero Highlights weight on the default range. *Look:* runbook step 5, then step 6 for a mask or curve texture. *Found:* L3 confirmed in form (E-0045, E-0047, E-0050, E-0054). Shader weights are `saturate(L·x+y)` on Rec.709 of the linear pixel (not smoothstep, not display-space). Default mid→bright is `saturate(2L−2)`, so Highlights is zero for every un-bloomed LDR pixel (`L≤1`). In the Uber composite, bloom is added before the grade without clamping the sum to 1, so default-Range Highlights can fire when scene+bloom luma exceeds 1 (E-0071). Independent overlapping ramps (`1/(midMin − darkMax)` and `1/(brightMin − midMax)`, E-0186), with `key0 = W(dark)`, `key1Delta = W(mid) − W(dark)`, `key2Delta = W(bright) − W(mid)` across all 16 components (E-0176, E-0177, E-0184). The difference form has an observable consequence that the older worked example breaks: for any monotone Range the two deltas must have the **same sign pattern as the band colours**, so E-0047's published Apex `key1Delta.r` positive / `key2Delta.r` negative pair cannot come from the Apex code, and its `key0` needs a dark hue near `890` raw rather than `190` (E-0233).

**H-10 · Unity SMH + LUT bake.** *Confirm:* Unity's stock Shadows/Midtones/Highlights adjustment and/or a Texture3D LUT bake. *Refute:* a custom grade with no LUT on the displayed path. *Found:* L3 refuted for the displayed path (E-0050): custom BCGS uniforms into Uber, no LUT sampler. Stock Unity SMH helpers exist but are not called from BCGS (E-0048). The grade and the tone map are written by one post-effect class (E-0055), so there is no hidden LUT stage between them that a preview would have to replicate.

**H-12 · Master-temperature white balance.** *Confirm:* a Kelvin remap before CCT-to-RGB conversion that turns `masterTemperature` into a Rec.601-normalised white-point multiplier, equal to `1` at `6500 K`. *Found (L3, E-0172, E-0173, E-0209, E-0231):* the remap is `WhiteBalanceToColorTemperature` — `[0..6500] K → 6500 + 8500·(6500−t)/6500`, `>6500 → 6500·(1 − (t−6500)/8500)` — followed by the native `CorrelatedColorTemperatureToRGB` piecewise rational fit (two branches at `t = 6.57` with `t = K/1000`, `K` clamped to `40000`, channel clamps to `[0,1]`) and a division by the result's Rec.601 luma. The hypothesis's last clause is **refuted**: the multiplier is **not** `1` at `6500 K`. It is `(1.0365, 0.9778, 1.0187)` — red `+3.7%`, green `−2.2%`, blue `+1.9%` — and the shipped profile temperatures give `5800 K → (0.9654, 0.9884, 1.1504)`, `6200 K → (1.0039, 0.9829, 1.0777)`, `6800 K → (1.0567, 0.9743, 0.9836)`, `7000 K → (1.0711, 0.9717, 0.9591)`. Because the factor multiplies **before** the bands and before ACES, it is a fixed warm cast on every share code, and it is the reason a neutral code is not an identity (E-0231).

## 4. Check these first — the model's own weak spots

**Status after T-42.** Every item below was Filter Lab's own list of places where the fit could be wrong. Items 1–7 are now **answered from the code**; what remains is whether the code model matches the *pixels*, which is T-9's L4 step and T-34's harness, not a question about the grade's shape. The list is kept in its original order so the answer to each can be read against the original guess.

1. **The Highlights band with a moved handle.** *Answered (L3, E-0047, E-0050):* there is no band-fade and no second smoothstep. The weight is one linear `saturate(L·keyLerpData.z + keyLerpData.w)` on scene-linear Rec.709 luma, so moving the handle moves a hard-edged linear ramp. The reported "tints a narrow band and leaves white alone" needs a second explanation, and the code offers two: bloom is added before the grade so bright content can exceed `L = 1` locally (E-0071), and the ACES stage above `1.0` compresses so hard that a tint on the top of the ramp is nearly invisible after the encode (`x = 4 → display 0.989`, §2.2). Still needs a screenshot to settle (T-9).
2. **Zone darkening.** *Answered (L3, E-0046, E-0232):* it is not a fitted curve. A zone's colour is multiplied by its **own** Rec.601 luma, so the factor is `L601(HSVToRGB(hue, tint, 1))` — a function of hue **and** tint, not a per-swatch constant. At tint `1000` the eight swatches span `0.114` (Cyan) to `0.886` (Red); red at tint `100` gives `0.299`.
3. **The brightness curve below 50.** *Answered (L3, E-0046):* there is no curve and no exponent. `key.rgb` is multiplied by `1 + bri/1000` for every zone, linear from `0×` to `2×`, and the Shadows zone has no exception. Filter Lab's `^1.56` toe is the ACES curve showing through a gamma-space model.
4. **Tint weight and saturation top.** *Answered (L3, E-0046, E-0050):* tint is linear (a plain HSV wheel, `c = HSVToRGB(hue, tint, 1)`), and saturation is the key's `.w` lane, `0…2`, applied as a luma-preserving `lerp(L, rgb, k.w)` **before** the tint multiply. No `^1.5`, no `1.75`.
5. **Whether there is a LUT at all (H-10, Q-4).** *Answered (L3, E-0050, E-0048, E-0188):* no. The grade is arithmetic on four `vec4` uniforms, and none of `CODPostEffectProfile`'s 15 sub-settings carries one.
6. **Colour space details.** *Answered (L3, E-0213, E-0224, E-0051):* the input is scene-linear HDR (R11G11B10F on the graded tiers, Linear colour space), the encode is a single gamma-2.2 `pow`, and there is no sRGB surface underneath. Negative light is not clamped before the grade; `max(·, 1e-4)` is applied only to the tone-mapped value. Band weights read the luma of the pixel **as it enters the grade**, once — the output is one interpolated key, so there is no "value after earlier zones" to speak of.
7. **Order of the four passes.** *Answered (L3, E-0050, E-0176, E-0184):* there are no four passes. `Simple` is folded into all three bands before the differences are taken (E-0178), so it cancels out of the deltas and survives only in `key0` as a frame-wide multiplier; the per-pixel result is one `lerp` then one multiply. "Simple last" vs "Simple first" was never a degree of freedom in the game.

What is genuinely still open, in the same spirit:

- **The `4/255` black floor and the fixed warm cast are not in the preview.** Both are code-fixed, not fitted (E-0231); a preview that omits them cannot match any screenshot at the black end or on neutral greys.
- **The panel label for a stored raw value.** The slider spans are serialized prefab fields (E-0229), so `raw 0` brightness reopening as "50" (Filter Lab's `raw/20 + 50`) is plausible but unconfirmed (issue #53, T-20b).
- **Per-profile ACES.** Two named profiles ship different `(a, b, c, d)` (E-0072, E-0089, E-0193); a preview pinned to the common pack will disagree on those two scenes only.

## 5. What an in-game check can still settle (L1/L4)

Filter Lab's original list here was written to pin the *fit*. Most of it is now moot, because §4 answered those questions from code. What is left needs the running game, and each item below changes the **preview**, so it is worth the capture:

| Check | What it settles | Why the code cannot |
| --- | --- | --- |
| Neutral code, matched before/after frames of a flat grey patch or a HUD-free wall | Whether the `(1.0365, 0.9778, 1.0187)` warm cast and the `4/255` black floor are really there (E-0231) | The cast is code-fixed but its **magnitude** on screen depends on the profile actually bound, and black level depends on the panel/backbuffer. A 3-level shift on mid-grey is measurable but small. |
| The Customize Color screen with a default plan open | Whether brightness raw `0` shows as `50` (Filter Lab) or something else (E-0229, E-0230) | The slider spans are serialized prefab fields whose values were not read. |
| Highlights handle at ~490 with a white patch and a bright-grey patch | Whether the ramp is the hard linear one §4 item 1 predicts, or fades | Bloom-before-grade (E-0071) and ACES compression make the predicted on-screen band very narrow. |
| Tint 25 / 50 on **lime, green and cyan** as well as red | The tint-dependent dimming of §4 item 2 at more than two points | The formula is exact in code, but the screenshot is what tells us the **swatch↔label** mapping is what E-0232 derived. |
| Same code on two graphics tiers (Low vs Max) | Whether the one-pass, no-grade variant is really what Low uses (E-0095, E-0102) | The shader variants are stripped at build time; which tier picks which is a runtime decision. |

An owner capture of the first row costs one match and one share code, and it is the single cheapest L4 step for T-9: the model already predicts the pixel values (`python3 scripts/bcgs_grade_model.py patch 128 128 128` → `(131, 126, 129)`).

## 6. When a finding lands

1. One entry per claim in [Evidence.md](../Evidence.md), L3, citing A-1.1/A-1.2 (or the `.pak` split if the asset is there) and at most 15 lines of quote.
2. Update the entry's hypothesis row: level, plus the new entry ID.
3. If code and Filter Lab disagree, open the issue in the companion repo with both IDs (T-9) rather than quietly changing the worksheet.
4. If the finding changes a constant, add the expected pixel value for one of the calibration screenshots to the issue, so the disagreement is testable in both directions.


## 6. T-9 delta: where the preview disagrees with the code, and what to change

Written by Arena Agent Mode, 2026-11-24, for the generator-side work that T-9 / issue #57 gates. **Nothing here changes the facts about the game** — those are §3's `Found` lines. This section says where Filter Lab's *preview* disagrees with them, how big each disagreement is, and which change is actually worth making.

Reproduce with `python3 scripts/compare_models.py` (`all` for the numbers, `probe` for the band-domain effect, `ablate` for the table below). Both models are re-implemented from §2 above and `docs/HOW_IT_WORKS.md` §2–4; no game bytes are read. Gates that must pass first: model A reproduces the published `keyLerp = (3.704, −0.111, 2.0, −2.0)`, and the neutral code is an exact identity in both models (E-0078).

### 6.1 Measured disagreement, 8-bit display levels

| Code | mean Δ | worst Δ | where the worst is |
| --- | --- | --- | --- |
| neutral (default) | **0.0** | 0.0 | — both are an exact identity |
| Apex-like | **5.8** | 13.1 | saturated reds, sky |
| strong (tint 60–70, sat 70–75, hue 90°/180°) | **50.5** | 235.8 | near-white greys |

Apex-like looks are already close. The exposure is in **high-tint** looks, and there it fails catastrophically rather than gracefully.

### 6.2 The two structural causes

**1. Four sequential full-strength passes vs one interpolated key.** This is the big one. §2.2 applies each group as `v = lerp(v, v·swatch, tw)·gain` with the next group building on the result; the shader instead builds **one key per pixel** (`k = k0 + k1Δ·w1 + k2Δ·w2`, E-0045) and applies `v = lerp(L, v, k.w)` once, then `v = k.rgb · v` once (E-0050). The difference is not cosmetic. On `grey 0.95` with the strong code, the preview's Simple group (sat 70, tint 40, red swatch) saturates first — lifting blue to about the luma — and only then multiplies by a swatch whose blue channel is 0, landing blue on **0.000**; the code model outputs **0.925**. A tinted-later pass can zero a channel that a proper single-key multiply would never touch. Measured: dropping Simple sat 70→50 moves that patch from 235.8 to 65.8, and Midtones tint 70→40 moves it to 35.3.

**2. Band weights read on display luma.** §2.2's `at(v) = (v/1000)^(1/2.2)` plus `smoothstep` on display luma is not the shader's form; the shader reads `saturate(L·x + y)` on **scene-linear** Rec.709 luma with the handles in linear light (E-0047). Two consequences. The thresholds are far too high: `at(30) = 0.203` and `at(300) = 0.578`, so the preview's Shadows band is fully closed above display 0.58 and *never opens on ordinary midtones*, where the shader gives display 0.50 a Shadows weight of 0.55. And the Highlights band is **structurally unreachable** — `at(1000) = 1.000` is the maximum possible display luma — so the preview leaves Highlights at weight 0 for every LDR pixel by construction, while the shader reaches weight 1.0 at display 0.95 (E-0079). Fixing this alone takes the strong case from 50.5/235.8 to **28.5/106.1**.

### 6.3 The fitted constants are not the weak spot — do not "fix" them

Ablated one at a time (mean/worst Δ, E-0078):

| swap in the preview | Apex | strong |
| --- | --- | --- |
| (none — as fitted) | 5.8 / 13.1 | 50.5 / 235.8 |
| band domain → scene-linear | 5.2 / 13.4 | **28.5 / 106.1** |
| saturation → shader's 0–2 plane | 5.8 / 13.1 | 49.6 / 235.8 |
| brightness → shader's `1+bri` | 6.1 / 14.6 | 49.7 / 235.8 |
| zone darkening → shader's Rec.601 factor | **55.8 / 103.9** | 65.9 / 235.8 |

So: the sat `1.75` top and the `^1.56` / 2.4 / 3.3 brightness fits are compensating for the composition error and swapping them in changes almost nothing; and replacing the fitted zone-darkening curve with the shader's `L601(col)` factor makes things **worse** (5.8 → 55.8 on Apex). Leave §2.2's constants alone until the composition is fixed — re-tuning them against the current structure is fitting to a wrong skeleton. *(Follow-up E-0193: after fixing `scripts/compare_models.py` to match §2.1's per-zone `k`-scaling, the exact baseline deltas are `2.8 / 13.1` on Apex and `46.7 / 235.8` on Strong, and `sat1` alone scores `2.8 / 13.1` on Apex and `20.2 / 67.2` on Strong; the structural conclusion above is unchanged.)*

### 6.4 Order to change things in

1. **Compose one key, not four passes.** Interpolate the four groups into `k` per pixel, then `lerp(L, v, k.w)` once and `k.rgb · v` once, per E-0045/E-0050. This is the change that matters and it is the expensive one; it also makes §2.2's per-pass darkening weighting moot.
2. **Move the band weights to scene-linear luma** with linear handles (E-0047). Cheap, independent, and it is what makes Highlights (and ordinary midtone Shadows) behave at all.
3. **Then re-fit** the sat/brightness/zone-dim curves against the new skeleton, if any residual remains. Not before.

### 6.5 What remains unvalidated

All of §6.1–6.3 is **L2 arithmetic on two documented models**: it says the two models disagree and where, not which one the game matches. Since T-42 the code side of the comparison is executable (`scripts/bcgs_grade_model.py`, E-0234) and its own gates pass, but the numbers in §6 still describe the *documented* model A, not the reference implementation, and no screenshot has been compared against either (T-34). One correction that does change what §6.1 is measuring: the neutral row's `0.0` is a site of the two models both omitting the 6500 K white balance, so it is not evidence that the preview matches the game (E-0231). The tone curve is **not** part of the disagreement — once the same display pixel is mapped in through the ACES inverse and out again, the neutral case is exact to 0.0, so replacing the Reinhard stretch with another fitted curve buys nothing (T-16 already moved the preview to ACES, which is sufficient). The remaining work for T-9's own acceptance criteria is the L4 step: same share code, documented quality tier and bloom state, screenshot comparison, with residual error reported separately for bright bloomed pixels and for non-Narkowicz profiles (E-0072).

Cheapest falsifier for §6.2 point 2: a look with a non-neutral Highlights group and a lowered highlight handle. If the preview is right once the band domain is fixed, bright-but-not-white regions shift; if the shipped game leaves them alone on bloom-free content, the band domain is wrong and this section needs revising.
