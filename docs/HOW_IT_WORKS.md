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

The page transform that had hidden these methods is a fixed XOR `0x9E` on four pages per 64 KiB (E-0061, superseding E-0049 and E-0052). In game (L1): a malformed code such as `NaN`, or the wrong number of parts, shows the toast **Invalid Share code** (E-0065); the import box is free text and the check runs on Apply (E-0068). The owner recalls that out-of-range values fall back to defaults rather than clamping (E-0066, tentative). `ConstrainKeys` and the numeric range rules were not read from code (T-20 / issue #52).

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

`CalculateShaderUniformData` (E-0047) uploads four `vec4`s and **no texture**:

- `key0      = master(dark)`
- `key1Delta = master(mid) − master(dark)`
- `key2Delta = master(bright) − master(mid)`
- `keyLerp   = (1/(midMin−darkMax), −darkMax/(midMin−darkMax), 1/(brightMin−midMax), −midMax/(brightMin−midMax))`

With the default Range that is `keyLerp ≈ (3.704, −0.111, 2.0, −2.0)`: dark→mid over luma 0.03–0.30, mid→bright over 1.0–1.5.

Apex (Cranked), default white balance (E-0047):

| Uniform | ≈ value |
| --- | --- |
| `key0` | `(1.137, 1.166, 0.883, 0.980)` |
| `key1Delta` | `(0.254, 0.141, −0.042, 0.040)` |
| `key2Delta` | `(−0.159, −0.068, 0.238, −0.020)` |
| `keyLerp` | `(3.704, −0.111, 2.000, −2.000)` |

## 4. Per-pixel colour (Uber vs one-pass forward tiers)

Inside `CODM/PostEffect/Uber` when `_OnePassToggle == 0` (E-0050, E-0051, E-0070), and inlined into **190 forward, terrain, character, weapon, skybox, and particle shaders** across the 429-shader corpus when `_OnePassToggle == 1` / `ONEPASS_TONEMAPPING` is active (E-0076):

```
L      = 0.2125·R + 0.7154·G + 0.0721·B          // Rec.709 of the linear pixel
w1     = saturate(L·keyLerp.x + keyLerp.y)       // dark→mid weight
w2     = saturate(L·keyLerp.z + keyLerp.w)       // mid→bright weight
key    = key0 + key1Delta·w1 + key2Delta·w2      // vec4
rgb    = lerp(L, rgb, key.w)                     // saturation first
rgb    = key.rgb * rgb                           // then colour + brightness
rgb    = max(exposure, 0) * rgb
rgb    = ToneMapAndEncode(rgb)                   // tier-dependent (see below)
```

**How quality tiers and modes switch `ToneMapAndEncode` (L3, E-0073 to E-0081):**

| Graphics quality & mode (`CheckNightGameMode` → `CheckShouldUseHDR` → `CheckSupport`) | Path (`mRTFormat` + `Shader.globalMaximumLOD`) | Pre-grade bloom | Tone map + display encode |
| --- | --- | --- | --- |
| **Very High / Max (5, 6)** in standard MP / BR / DMZ & **High (4) in lobby** (with `RGB111110Float` GPU support) | Multi-pass HDR (`mRTFormat = 0x16`), `CloseOnePassToneMapping()` → `CODM/PostEffect/Uber`, `LOD 500/700` | Yes (`scene + bloom`, E-0071, E-0080) | Narkowicz ACES (`_aces_pack`, `+0.14`) + `pow(y, 0.4545)` |
| **High (4) in-match** (`InLobby == false`), **Very High / Max in Night modes** (`NIGHT_TDM`, `NIGHT_INF`, `BR_CAT` capped to `4`, E-0081), or `LOD >= 500` without `RGB111110Float` | One-pass LDR (`OpenOnePassToneMapping`), forward `LOD 500/700` (`_OnePassToggle = 1`) | No (`CheckSupportBloom` zeroes bloom, E-0080) | Narkowicz ACES (`_aces_pack`, `+0.14`) + exact sRGB power `max(1.055·y^(1/2.4) − 0.055, 0)` |
| **Medium (3)** | One-pass LDR (`OpenOnePassToneMapping`), forward `LOD 300` | No | Narkowicz ACES (`_aces_pack`, `+0.14`) + `pow(y, 0.4545)` |
| **Low (2) & Very Low (1)** (`LOD 120`/`220` & `100`) | One-pass LDR (`OpenOnePassToneMapping`), forward `LOD 120` / `100` | No | Gamma-baked rational `s(91s + 6.1) / (s(91s + 6.5) + 0.1)`, `s = saturate(0.1·rgb)` (no `_aces_pack`, no `pow`) |

Three side effects accompany one-pass mode (`VeryLow`–`Medium` and `High` in-match): Battle Royale's distant terrain ring (`CODM/Vista/VistaStandard`, driven by `_VistaApplyLowTierTonemap = IsOnePass() ? 1 : 0`) runs the `91s` rational curve **without** BCGS (E-0078); 20 transparent FX/particle shaders drop BCGS/ACES to `pow(0.4545)` only while `DeACES`/`UIBackground` skip their inverse-ACES pre-pass (E-0079); and there is **no colour-grading LUT** in any of the 429 shaders (E-0076).

Confidence: **L3** for the shader algebra and tier routing; the runtime `_aces_pack` / white-point numbers come from profile data (**L2**, E-0072).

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
2. Approximate inverse tone map. The shader's curve is `x(ax+b)/(x(cx+d)+0.14)`, and the CPU side uploads `_aces_pack = (a,b,c,d) × 0.14` (E-0056). The literals 2.51 / 2.43 / 0.59 are not in the binary (E-0057), but many `CODPostEffectProfile` records store exactly those values divided by 0.14, so after the CPU multiply the uploaded pack *is* the Narkowicz reference (E-0072, L2). Some named profiles (WinnerCircle, GameFrontEnd) store a different group, so a preview should use the active profile's coefficients, not one global curve. Until the field mapping has a type tree (T-18), treat the common Narkowicz inverse as the default gameplay stand-in and fit the others against screenshots.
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
| No LUT anywhere in shipped shaders | L3 | E-0050, E-0076 (all 429 shaders; updates H-10) |
| Share-code parse/build in code | L3 (supersedes E-0049, E-0052) | E-0061 to E-0064 |
| Exact `_aces_pack` / white point | L2 from profile floats; type tree and white point unconfirmed | E-0051, E-0056, E-0057, E-0072 |
| Bloom vs grade order | L3: bloom added before grade in Uber | E-0071 |
| HUD coverage | L1: scene only, not HUD | E-0067 |
| Quality / API / mode / one-pass tiers | L3: GLES=Vulkan Uber; `CheckSupport` (`mRTFormat == RGB111110Float`) switches `CloseOnePassToneMapping` (VeryHigh/Extreme standard MP/BR/DMZ + High lobby) vs `OpenOnePassToneMapping` (VeryLow–Medium, High in-match, and `NIGHT_TDM`/`NIGHT_INF`/`BR_CAT` via `CheckNightGameMode`); inline BCGS in 190 shaders (`LOD 500/700` ACES+sRGB, `300` ACES+`pow(0.4545)`, `120/100` `91s` rational); `VistaStandard` ungraded in one-pass | E-0069, E-0070, E-0073 to E-0081 |
| Malformed-code toast | L1: "Invalid Share code" | E-0065, E-0068 |
| Match against game screenshots | not done (would be L4) | — |

## 7. What's still unknown

1. The parser's numeric rejection rules beyond the exact 22-part count (out-of-range values, a single bad field, falloff upper bound), and what field 1 actually does at runtime. `ConstrainKeys` was not read.
2. A type-tree confirmation of E-0072's profile 4-float group (`aces_a..d`) and of the trailing value that may be `whitePoint` (T-18). Common gameplay profiles reconstruct Narkowicz after ×0.14; some named profiles do not.
3. Whether a downloaded hot fix can replace any of the above (the per-method XLua guards in E-0049 / E-0080 / E-0081 allow it); findings describe what 1.0.60 ships.
4. Pixel-exact L4 confirmation against in-game screenshots, including an L1 Low vs Max and MP vs BR visual comparison (issue #50).
5. The rest of the post-chain: sharpening, killcam/spectate/menus/ADS (issue #54). Bloom-before-grade in Uber (`E-0071`), bloom forced off in one-pass (`E-0080`), ungraded HUD (`E-0067`), and one-pass / night-mode / SubShader `LOD` routing (`E-0073`–`E-0081`) are settled at L3.

## See also

- [Evidence.md](../Evidence.md) — E-0042 to E-0081
- [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) — confirm/refute worksheet
- [IMPORT_FLOW.md](IMPORT_FLOW.md) — pasting a code into Custom 1–5
