# How CODM's custom colour filter works

Plain-language walkthrough of what the 1.0.60 global build does with a Customize Color / share-code look, from the 22 integers to the pixels on screen. Maths are in our own words; confidence and sources are the E-numbers. Game files stay out of this document.

Companion: [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) (the preview fit we test against), [IMPORT_FLOW.md](IMPORT_FLOW.md) (how to paste a code in game).

## In one paragraph

A share code is twenty-two integers. The Customize Color panel turns those into four colour keys (Simple, Shadows, Midtones, Highlights) and a Range. The game packs the three zone keys, after multiplying Simple into each of them, into four GPU vectors (`key0`, `key1Delta`, `key2Delta`, `keyLerpData`). The Uber post-effect shader then, per pixel, picks a blend of those keys from the pixel's Rec.709 luma, applies saturation then colour/brightness, multiplies by exposure, runs a Narkowicz-form ACES tone map and encodes with `pow(., 1/2.2)`. The four coefficients are settings data (E-0056): many gameplay profiles store Narkowicz's `(2.51, 0.03, 2.43, 0.59)` divided by 0.14, which the CPU then multiplies back (E-0072, L2); some named profiles store a different group. There is no LUT on this path. Bloom, when enabled, is added to the scene colour before the grade (E-0071). The filter does not affect the HUD (E-0067).

## 1. Share code → panel values

**Format (L3 codec, E-0063, E-0064).** Twenty-two decimal integers joined by a single `_` (21 separators, no prefix or suffix). `ApplyPlanProfileCode` splits on `_`, requires exactly 22 parts, and writes each with `int.Parse`; `GetPlanProfileCode` is the inverse. Field order and storage keys, read from both methods:

| Index | Key template | Group (Filter Lab name) |
| --- | --- | --- |
| 0 | `{0}_ProfileIdx` | profile slot (Custom 1–5) |
| 1 | `{0}{1}_Profile{2}` | per-profile value, keyed by field 0 — **not** a global enabled bit |
| 2–5 | `{0}_Range0` … `Range3` | Range (shadows handle/falloff, highlights handle/falloff) |
| 6–9 | `{0}_Master0` … `Master3` | Simple: hue, tint, brightness, saturation |
| 10–13 | `{0}_Dark0` … `Dark3` | Shadows |
| 14–17 | `{0}_Middle0` … `Middle3` | Midtones |
| 18–21 | `{0}_Bright0` … `Bright3` | Highlights |

Every key is `keyPrefix + planIndex + '_' + name`. Field 1 is stored under a key that includes field 0's *value*, so a codec that writes a global on/off flag in slot 1 stores that flag under a different key than the game uses. Typical exported codes still write `0` or `1` there (the default is `0_1_…`).

Per-field raw ↔ panel (E-0044, E-0045; slider domain confirmed 0–1 by the panel `.ctor`'s `0.125 = 1/8` swatch width, E-0052):

- **Hue:** 8 swatches 45° apart. `hue_key = (swatch + slider) × 45/360`. Raw ≈ `swatch×125 + slider×1.25`.
- **Tint:** slider 0–1 → raw ×10 (0–1000).
- **Brightness:** `bri_key = lerp(−1, 1, slider)` → raw `(panel−50)×20` (−1000…1000). Neutral 50 → 0.
- **Saturation:** `sat_key = 2 × slider` → raw ×20 (0–2000). Neutral 50 → 1000 → key 1.
- **Range:** panel returns `(shadowEnd, shadowEnd+0.1, highlightStart, highlightStart+0.1)`. That is the "falloff = handle + 100" rule.

**Defaults.** `0_1_30_300_1000_1500` then four neutral groups `0_0_0_1000`.

The page transform that had hidden these methods is a fixed XOR `0x9E` on four pages per 64 KiB (E-0061, superseding E-0049 and E-0052). For the four share-code methods themselves the transform is applied in place and is not strictly page-aligned (E-0075). The accepted colour-filter-scoped conclusion is that those named methods, and `op_Multiply` (E-0091), decode under that same fixed XOR; the broader `il2cpp` page census is not extended. `GetPlanProfileCode` / `ApplyPlanProfileCode` belong to the Customize Color panel; `PvpGraphicStyleValue` is a slot index, not the code string (E-0073). A different, readable codec (`ParseShareCodeSegments`, 3 segments on `-`) is the vehicle-settings path, not the 22-integer filter code (E-0074). In game (L1): a malformed code such as `NaN`, or the wrong number of parts, shows the toast **Invalid Share code** (E-0065); the import box is free text and the check runs on Apply (E-0068). The owner recalls that out-of-range values fall back to defaults rather than clamping (E-0066, tentative). `ConstrainKeys` and the numeric range rules were not read from code (T-20 / issue #52).

**Worked example — Apex (Cranked)** (owner-confirmed, E-0040):

```
0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
```

That is: Custom 1, per-profile value 1; default Range; Simple ≈ Lime 0 / tint 13 / bri 62 / sat 50; Shadows ≈ Red 15 / tint 13 / bri 48 / sat 49; Midtones ≈ Orange 10 / tint 31 / bri 61 / sat 51; Highlights neutral.

## 2. Panel → BCGS colour keys (CPU)

For each group the game builds a runtime key (E-0046):

1. `colour = HSVToRGB(hue_key, tint_key, 1)` — a plain HSV wheel, linear in tint.
2. Zone (Shadows/Midtones/Highlights) only: multiply RGB by that colour's own **Rec.601** luma (`0.299R+0.587G+0.114B`). This is the "tint also darkens" behaviour (H-5). Simple skips this.
3. Multiply RGB by `(1 + bri_key)` — so brightness is a 0×…2× gain, same rule for every zone (H-7's 2.4/3.3 split is not in the key maths).
4. Saturation stays as the key's `.w` channel (0…2, 1 neutral).

Then Simple is folded into each zone (E-0046):

- RGB × Simple's colour × `(1 + Simple.bri)` × (white-balance RGB / its Rec.601 luma). Default white balance is 6500 K → neutral.
- `.w = zone.sat + Simple.sat − 1` (saturations add around the neutral 1).

A per-key clamp caps `(bri, sat, minLuma, maxLuma)` at most `(1, 2, 5, 5)` (E-0052). The full `ConstrainKeys` pass over all keys was not read.

## 3. BCGS keys → shader uniforms

`CalculateShaderUniformData` (E-0047, re-read at register level in E-0149/E-0150) uploads four `vec4`s and **no texture**:

- `key0      = W(dark)`
- `key1Delta = W(mid) − W(dark)`
- `key2Delta = W(bright) − W(mid)`
- `keyLerp   = (1/(midMin−darkMax), −darkMax/(midMin−darkMax), 1/(brightMin−midMax), −midMax/(brightMin−midMax))`

where `W(x) = ApplyMasterOnRuntimeData(x)` is the Simple + white-balance fold (E-0151): one frame-wide factor built from Simple's colour, `1 + Simple.brightness` and the white point, applied identically to each band *before* the differences are taken. So the shader's constant term is the **Shadows** band and the two deltas are consecutive band steps (E-0149); `masterKey` is never read directly in this method. The four out-slots are uploaded, in this order, to the material properties `key0`, `key1Delta`, `key2Delta`, `keyLerpData` (E-0150). Because the fold is applied before subtracting, the Simple saturation offset appears twice in `key1Delta.w`/`key2Delta.w` with opposite signs and cancels only while the two band weights are equal; Simple's colour and brightness do not cancel.

Feed it the default Range (handles `30/300/1000/1500`) as the raw handle values and you get `keyLerp = (2.703, −0.081, 10.0, −10.0)`; the `(3.704, −0.111, 2.0, −2.0)` quoted elsewhere in this repo implies `30/300/1000/1500` → `0.03/0.40/1.00/1.10`, i.e. that the **second** handle of each pair is `handle + 100`, not the first (E-0045 builds the vector as `(left, left + 0.1, right, right + 0.1)`). That mismatch is unresolved here. What is certain from the code is the shape: each ramp is exactly 0 at its own edge value and exactly 1 at the other, and because `CaculateRuntimeKeyLerpValue` reads `mid+0x28`/`mid+0x2c` and `dark+0x2c`/`bright+0x28`, the two ramps share their boundary values, so the chain is continuous at both handles.

Apex (Cranked), default white balance — **E-0047's derivation, flagged**: 

| Uniform | E-0047's ≈ value |
| --- | --- |
| `key0` | `(1.137, 1.166, 0.883, 0.980)` |
| `key1Delta` | `(0.254, 0.141, −0.042, 0.040)` |
| `key2Delta` | `(−0.159, −0.068, 0.238, −0.020)` |
| `keyLerp` | `(3.704, −0.111, 2.000, −2.000)` |

> **Do not use this table as a test vector yet.** E-0149–E-0152 establish the *structure* above from code, and the composition now reproduces E-0047's chain (`W(dark)`, `W(mid) − W(dark)`, `W(bright) − W(mid)`). But the *numbers* do not re-derive from the panel→key rules as recorded. With the Apex code from §1 and `bri = lerp(−1, 1, x)`, the Shadows brightness is `−0.40`, so `(1 + bri)` is `0.6` and `GetRuntimeKeyValue` multiplies by the Rec.601 luma of the swatch again, and `key0` comes out ≈`(−0.017, −0.018, −0.012, 3.96)` rather than `(1.137, 1.166, 0.883, 0.980)`. So at least one of these is wrong: the panel→key brightness convention (is brightness a `−1…1` offset from a neutral 0, or a `0…1` gain?), the luma-factor rule of E-0046, or E-0047's arithmetic. `keyLerp` has the same problem (previous paragraph). Re-derive before fitting or judging a preview; follow-up tracked on #82.

## 4. Per-pixel colour (the Uber shader)

Inside `CODM/PostEffect/Uber` (and inlined into many other shaders), when the one-pass toggle is on (E-0050, E-0051):

```
L      = 0.2125·R + 0.7154·G + 0.0721·B          // Rec.709 of the linear pixel
w1     = saturate(L·keyLerp.x + keyLerp.y)       // dark→mid weight
w2     = saturate(L·keyLerp.z + keyLerp.w)       // mid→bright weight
key    = key0 + key1Delta·w1 + key2Delta·w2      // vec4
rgb    = lerp(L, rgb, key.w)                     // saturation first
rgb    = key.rgb * rgb                           // then colour + brightness
rgb    = max(exposure, 0) * rgb
rgb    = ACES_Narkowicz(rgb; _aces_pack, whitePoint)   // e = 0.14 hard-coded
rgb    = pow(rgb, 0.4545)                        // ≈ 1/2.2 encode
```

Confidence: **L3** for the algebra (shader text); the runtime `_aces_pack` / white-point numbers are uniforms whose values were not read (**L2** for the exact curve shape).

What this settles against Filter Lab's fit:

| Topic | Game | Filter Lab fit |
| --- | --- | --- |
| Tonemapper | ACES (Narkowicz form) | Reinhard undo |
| Zone luma | Rec.709 on the linear pixel | Rec.709 (match) on display luma |
| Band shape | linear `saturate` ramps | `smoothstep` |
| Saturation order | before colour multiply | before (match) |
| Saturation top | key 0–2 (×2 at panel 100) | fitted 1.75 |
| Tint weight | linear HSV | `^1.5` |
| Brightness | key gain 0–2×, one rule | 2.4 / Shadows 3.3 + `^1.56` toe |
| LUT | none on this path | none assumed |

The fitted 2.4/3.3/`^1.56`/`^1.5`/1.75 numbers are what the ACES+gamma stage looks like when you try to absorb it into a gamma-space Reinhard model — they are not constants of the grade.

## 5. Replicating this on a static sRGB image (canvas / WebGL)

Filter Lab (and any web preview) grades **already-tonemapped LDR screenshots**. That changes two things (E-0054):

1. **Highlights on the default Range is a no-op for a still LDR frame that has already been tonemapped**, because mid→bright is `saturate(2L−2)` and an LDR screenshot has `L ≤ 1`. In the live game, bloom is added *before* the grade (E-0071), and the scene+bloom sum is not clamped to 1, so Highlights can fire on default-Range pixels whose luma goes above 1.
2. **Pre-tonemap HDR values are not recoverable exactly.** ACES is many-to-one above its white point, so the brightest pixels have no unique inverse.

**Best practical approximation**, with error bounds:

1. Undo display gamma: `lin = srgb ^ 2.2` (or the piecewise sRGB transfer — difference is small here).
2. Approximate inverse tone map. The shader's curve is `x(ax+b)/(x(cx+d)+0.14)`, and the CPU side uploads `_aces_pack = (a,b,c,d) × 0.14` (E-0056). The literals 2.51 / 2.43 / 0.59 are not in the binary (E-0057), but many `CODPostEffectProfile` records store exactly those values divided by 0.14, so after the CPU multiply the uploaded pack *is* the Narkowicz reference (E-0072, L2). Some named profiles (WinnerCircle, GameFrontEnd) store a different group, so a preview should use the active profile's coefficients, not one global curve. The field mapping is now confirmed at L2 (E-0088, E-0093). The common profile has an exact closed-form inverse (minus quadratic root, E-0083); it saturates at scene-linear `x = 7.242` in reference form (E-0080, corrected by E-0083). Use `scripts/aces_inverse.py` (display values are gamma-decoded first). A single global inverse is not safe on WinnerCircle (up to 45% midtone error) or GameFrontEnd (up to 15%) (E-0081). The white-point clamp does not bind on the three known profile groups (E-0082); the field is `whitePoint` (E-0088, E-0093).
3. Run the §4 grade in that estimated linear light (Rec.709 luma, linear ramps, sat then colour).
4. Re-apply ACES and `pow(., 1/2.2)`.

**Error bounds.** Midtone / gameplay pixels: typically within a few percent of channel value for a well-chosen inverse — good enough for "does this code look like the screenshot?". Near-white: biased low or high because the forward ACES crushed detail; do not trust pixel-exact matches on speculars or the sky. Highlights-zone edits on a default-Range LDR still are invisible by construction; move the handle to preview them.

## 6. Confidence by step

| Step | Level | Evidence |
| --- | --- | --- |
| 22-int layout & defaults | L3 (codec) + L3 (panel units) | E-0063, E-0064, E-0040, E-0044, E-0045 |
| Panel → key (hue/tint/bri/sat) | L3 | E-0044, E-0052 |
| Zone key maths + master fold-in | L3 | E-0046 |
| Uniform packing + linear ramps | L3 | E-0047 |
| Per-pixel grade + sat order + Rec.709 | L3 | E-0050 |
| ACES tonemapper + gamma encode | L3 (form); common profile pack is Narkowicz after ×0.14 (L2) | E-0051, E-0056, E-0072 |
| No LUT on this path | L3 | E-0050 (updates H-10) |
| Share-code parse/build in code | L3 (supersedes E-0049, E-0052) | E-0061 to E-0064 |
| Exact `_aces_pack` / white point | L2 field identity confirmed (`aces_a..d`, `aces_pack`, `whitePoint`); type-name tree absent (format 18) | E-0051, E-0056, E-0057, E-0072, E-0088, E-0093 |
| Bloom vs grade order | L3: bloom added before grade | E-0071 |
| HUD coverage | L1: scene only, not HUD | E-0067 |
| Quality / API variants | L3: GLES=Vulkan variant set; grade always with ACES; `ONEPASS_TONEMAPPING` strips both | E-0069, E-0070 |
| Malformed-code toast | L1: "Invalid Share code" | E-0065, E-0068 |
| Match against game screenshots | not done (would be L4) | — |

## 7. What's still unknown

1. The parser's numeric rejection rules beyond the exact 22-part count (out-of-range values, a single bad field, falloff upper bound), and what field 1 actually does at runtime. `ConstrainKeys` was not read. No further protection work beyond E-0061–E-0064.
2. The profile 4-float group is `aces_a..d`, the second copy is `aces_pack`, and the trailing float is `whitePoint` (E-0088, E-0093, L2). Format 18 has no field-name type tree (E-0093). Fourteen *inline* profiles ship in Main; twelve are Narkowicz/0.14 with `whitePoint` 50.0 (E-0089, census is inline-only). Whether a downloaded hot-fix replaces those values is still open: Patch1's successfully decoded records re-ship no profile asset (E-0094), and Config's names show a dynamic-download route that is one possible path, not the only one (E-0092).
3. Whether a downloaded hot fix can replace any of the above (the per-method guard in E-0049 allows it); findings describe what 1.0.60 ships.
4. Pixel-exact L4 confirmation against in-game screenshots.
5. The rest of the post-chain: sharpening, killcam/spectate/menus/ADS (issue #54). Bloom-before-grade in Uber is settled (E-0071); the HUD is not graded (E-0067). The one-pass / low-tier driver is now read at L3: `CheckSupport` is the sole runtime caller of the open/close pair and gates on `mRTFormat == RGB111110Float` (`0x16`), and it disables bloom when one-pass is on (E-0102); night modes `PVP_NIGHT_TDM`, `PVP_NIGHT_INF` and `PVP_BR_CAT` cap `mDeviceLevel` from VeryHigh/Extreme down to High, forcing one-pass (E-0103). `_VistaApplyLowTierTonemap` is written from `SceneSetting.IsOnePass()` and is read only by `CODM/Vista/VistaStandard`, which applies the `91s` curve without BCGS (E-0100). Quality levels `1..6` map to `Shader.globalMaximumLOD` `{100, 120 (or 220), 300, 500, 500, 700}` (E-0097), and lower LODs replace ACES with that `91s` curve (E-0099). A Low vs Max in-game comparison is still open (issue #50).

## See also

- [Evidence.md](../Evidence.md) — E-0042 to E-0103
- [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) — confirm/refute worksheet
- [IMPORT_FLOW.md](IMPORT_FLOW.md) — pasting a code into Custom 1–5
