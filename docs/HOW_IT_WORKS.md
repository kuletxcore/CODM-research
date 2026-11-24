# How CODM's custom colour filter works

Plain-language walkthrough of what the 1.0.60 global build does with a Customize Color / share-code look, from the 22 integers to the pixels on screen. Maths are in our own words; confidence and sources are the E-numbers. Game files stay out of this document.

Companion: [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) (the preview fit we test against), [IMPORT_FLOW.md](IMPORT_FLOW.md) (how to paste a code in game).

## In one paragraph

A share code is twenty-two integers. The Customize Color panel turns those into four colour keys (Simple, Shadows, Midtones, Highlights) and a Range. The game packs the three zone keys, after multiplying Simple into each of them, into four GPU vectors (`key0`, `key1Delta`, `key2Delta`, `keyLerpData`). The Uber post-effect shader then, per pixel, picks a blend of those keys from the pixel's Rec.709 luma, applies saturation then colour/brightness, multiplies by exposure, runs a Narkowicz-form ACES tone map and encodes with `pow(., 1/2.2)`. The four coefficients are settings data (E-0056): many gameplay profiles store Narkowicz's `(2.51, 0.03, 2.43, 0.59)` divided by 0.14, which the CPU then multiplies back (E-0072, L2); some named profiles store a different group. There is no LUT on this path. Bloom, when enabled, is added to the scene colour before the grade (E-0071). The filter does not affect the HUD (E-0067).

## 1. Share code → panel values

**Format (L3 codec, E-0063, E-0064).** Twenty-two decimal integers joined by a single `_` (21 separators, no prefix or suffix). `ApplyPlanProfileCode` splits on `_`, requires exactly 22 parts, and writes each with `int.Parse`; `GetPlanProfileCode` is the inverse. Field order and storage keys, read from both methods:

| Index | Key template | Group (Filter Lab name) |
| --- | --- | --- |
| 0 | `{0}_ProfileIdx` | base preset index `0..4` (Dynamic / Realistic / Standard / WarZone / Soft; must be `0..4`, E-0125) |
| 1 | `{0}{1}_Profile{2}` | key-existence marker keyed by field 0 (`HasCurrentPlayerKey` only; int value ignored, E-0125) |
| 2–5 | `{0}_Range0` … `Range3` | Range (shadows handle/falloff, highlights handle/falloff) |
| 6–9 | `{0}_Master0` … `Master3` | Simple: hue, tint, brightness, saturation |
| 10–13 | `{0}_Dark0` … `Dark3` | Shadows |
| 14–17 | `{0}_Middle0` … `Middle3` | Midtones |
| 18–21 | `{0}_Bright0` … `Bright3` | Highlights |

Every key is `keyPrefix + planIndex + '_' + name`, where `planIndex` (`1..5`) is the selected `Custom 1–5` slot and `keyPrefix` is `MP_PlanProfiles`, `PlanProfiles` (BR), or `DMZ_PlanProfiles` (E-0063, E-0124). When saving from Customize Color, `SaveToLocal_New` writes `mCurProfileIdx` (`0..4`) to field 0 and `1` to field 1; when loading, `GetOnePlanProfileFromLocal_New` only tests `HasCurrentPlayerKey` on `{prefix}{slot}_Profile{field0}` without reading field 1's integer value (`0`, `1`, or `-99` all enable the profile identically), while `CheckSinglePlanProfile` and `ApplyCustomColor` require `0 <= field0 < 5` and fall back to unmodified scene defaults if field 0 is outside `0..4` (E-0125).

Per-field raw ↔ panel (E-0044, E-0045, E-0128 to E-0130):

- **Hue:** 8 swatches 45° apart. `hue_key = (swatch + slider) × 45/360`. Raw = `trunc((swatch×125 + slider×1.25))` via `fcvtzs(hue_key × 1000f)` when saved from Customize Color (E-0130). Swatch boundary `125×k` (`k = 1..7`, e.g. Red@100 = Orange@0 = `125`) always reopens as `(swatch k, slider 0)`; `Hue = 1000` (`S > 0`) and `Tint = 0` both reopen as Red@0 via `Color.RGBToHSV` (E-0129).
- **Tint:** slider `0..1` → raw `× 10` (`0..1000`), except `OnColorProfileChange` clamps `TintBar` / `AdvancedTintBar` to `[0.01, 1.0]` (`1%` / `10` raw floor when reopened in Customize Color, E-0129).
- **Brightness:** `bri_key = lerp(−1, 1, slider)` → raw `(panel−50)×20` (−1000…1000). Neutral 50 → 0.
- **Saturation:** `sat_key = 2 × slider` → raw ×20 (0–2000). Neutral 50 → 1000 → key 1.
- **Range:** panel returns `(shadowEnd, shadowEnd+0.1, highlightStart, highlightStart+0.1)` ("falloff = handle + 100", E-0045, E-0128). Opening Customize Color clamps both Range handles to `[0, 1]` (`[0, 1000]` raw) via `UIProgressBar.Set`, snapping any `Range2 > 1000` back to the default `1000` (E-0128).
- **UI sliders (`UIRichSlider`, E-0130):** Bar tap and drag use the identical `ScreenToValue` → `set_value` path; `+`/`-` buttons step by `1` display unit every `0.1 s`; `OnDigitChange` rounds only the text `UILabel` (`fcvtzs` when `DigitValueStep == 1`, else `RoundToInt`), while `SaveToLocal_New` / `SaveColorKeyToPrefs` truncate `float32 × 1000f` toward zero (`fcvtzs`). Tapping **Share** (`OnShareBtnClick`) copies `GetPlanProfileCode`'s 22 ints verbatim to the clipboard with no `"1-"` prefix (E-0124).

**Defaults.** `0_1_30_300_1000_1500` then four neutral groups `0_0_0_1000`.

The page transform that had hidden the codec methods is a fixed XOR `0x9E` on four pages per 64 KiB (E-0061, superseding E-0049 and E-0052). For the four share-code methods themselves the transform is applied in place and is not strictly page-aligned (E-0075). The accepted colour-filter-scoped conclusion is that those named methods, and `op_Multiply` (E-0091), decode under that same fixed XOR; the broader `il2cpp` page census is not extended. `GetPlanProfileCode` / `ApplyPlanProfileCode` belong to the Customize Color panel; `PvpGraphicStyleValue` is a slot index, not the code string (E-0073). A different, readable codec (`ParseShareCodeSegments`, 3 segments on `-`) is the vehicle-settings path, not the 22-integer filter code (E-0074, E-0124). In game (L1): a malformed code such as `NaN`, or the wrong number of parts, shows the toast **Invalid Share code** (E-0065); the import box is free text and the check runs on Apply, after a `COVER_TIPS` overwrite prompt if the slot already has `_ProfileIdx` (E-0068, E-0124). Out-of-range runtime behavior is now read at L3 (E-0125 to E-0128): out-of-range field 0 (`< 0` or `>= 5`) falls back to unmodified scene defaults, `ConstrainValue` caps `(bri, sat, minLuma, maxLuma) <= (1000, 2000, 5000, 5000)` and `ConstrainKeys` enforces `+10` raw monotonic separation across the four Range splits in the shader (E-0127), and Customize Color clamps slider positions to `[0, 1]` on open (E-0128).

**Worked example — Apex (Cranked)** (owner-confirmed, E-0040):

```
0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
```

That is: base preset 0 (Dynamic), key-existence marker 1; default Range; Simple ≈ Orange 41 / tint 13 / bri 62 / sat 50 (`176 = 1×125 + 40.8×1.25`); Shadows ≈ Orange 52 / tint 13 / bri 48 / sat 49 (`190 = 1×125 + 52×1.25`); Midtones ≈ Orange 5 / tint 31 / bri 61 / sat 51 (`131 = 1×125 + 4.8×1.25`); Highlights neutral.

## 2. Panel → BCGS colour keys (CPU)

For each group the game builds a runtime key (E-0046, E-0126, E-0127):

1. `colour = HSVToRGB(hue_key, tint_key, 1, hdr: true)` — a plain HSV wheel, linear in tint. When `tint_key == 0` it returns `(1, 1, 1)` regardless of `hue_key`; when `tint_key != 0`, `hue_key` wraps across `[-0.166, 1.166]` (`1000` raw → pure Red) and collapses to `(0, 0, 0)` black outside `[-166, 1166]`, while `hdr: true` leaves `tint_key < 0` or `> 1` unclamped (E-0126).
2. Zone (Shadows/Midtones/Highlights) only: multiply RGB by that colour's own **Rec.601** luma (`0.299R+0.587G+0.114B`). This is the "tint also darkens" behaviour (H-5). Simple skips this.
3. `ConstrainKeys` caps `bri_key <= 1`, `sat_key <= 2`, and all four Range thresholds `<= 5` (`5000` raw), then repairs any inverted Range split (`Range1 < Range0`, `Range2 < Range1`, `Range3 < Range2`) to `predecessor + 0.01` (`+10` raw; E-0127). Multiply RGB by `(1 + bri_key)` — so brightness is a `<= 2×` gain, same rule for every zone (H-7's 2.4/3.3 split is not in the key maths).
4. Saturation stays as the key's `.w` channel (`<= 2`, 1 neutral).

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
| Share-code parse/build, clamps & UI sliders | L3 (supersedes E-0049, E-0052; prefab step count still L1) | E-0061 to E-0064, E-0124 to E-0130 |
| Exact `_aces_pack` / white point | L2 field identity confirmed (`aces_a..d`, `aces_pack`, `whitePoint`); type-name tree absent (format 18) | E-0051, E-0056, E-0057, E-0072, E-0088, E-0093 |
| Bloom vs grade order | L3: bloom added before grade | E-0071 |
| HUD coverage | L1: scene only, not HUD | E-0067 |
| Quality / API variants | L3: GLES=Vulkan variant set; grade always with ACES; `ONEPASS_TONEMAPPING` strips both | E-0069, E-0070 |
| Malformed-code toast | L1: "Invalid Share code" | E-0065, E-0068 |
| Match against game screenshots | not done (would be L4) | — |

## 7. What's still unknown

1. **Remaining L1 checks for share codes and sliders (issues #52, #53):** Any lower-bound clamp inside the relocated 30-instruction head of `ConstrainKeys` (`0x09982f88`–`0x09982ffc`; its plain tail and `ConstrainValue` upper bounds `(1, 2, 5, 5)` / `+0.01f` are read in E-0127), and the serialized prefab inspector values of `UIProgressBar.numberOfSteps` and `UIRichSlider.DigitValueStep` on `BRColorLabView` (dragging Tint and re-exporting in game distinguishes continuous vs stepped sliders, E-0130). No further protection work beyond E-0061–E-0064.
2. The profile 4-float group is `aces_a..d`, the second copy is `aces_pack`, and the trailing float is `whitePoint` (E-0088, E-0093, L2). Format 18 has no field-name type tree (E-0093). Fourteen *inline* profiles ship in Main; twelve are Narkowicz/0.14 with `whitePoint` 50.0 (E-0089, census is inline-only). Whether a downloaded hot-fix replaces those values is still open: Patch1's successfully decoded records re-ship no profile asset (E-0094), and Config's names show a dynamic-download route that is one possible path, not the only one (E-0092).
3. Whether a downloaded hot fix can replace any of the above (the per-method guard in E-0049 allows it); findings describe what 1.0.60 ships.
4. Pixel-exact L4 confirmation against in-game screenshots.
5. The rest of the post-chain: sharpening, killcam/spectate/menus/ADS (issue #54). Bloom-before-grade in Uber is settled (E-0071); the HUD is not graded (E-0067). The one-pass / low-tier driver is now read at L3: `CheckSupport` is the sole runtime caller of the open/close pair and gates on `mRTFormat == RGB111110Float` (`0x16`), and it disables bloom when one-pass is on (E-0102); night modes `PVP_NIGHT_TDM`, `PVP_NIGHT_INF` and `PVP_BR_CAT` cap `mDeviceLevel` from VeryHigh/Extreme down to High, forcing one-pass (E-0103). `_VistaApplyLowTierTonemap` is written from `SceneSetting.IsOnePass()` and is read only by `CODM/Vista/VistaStandard`, which applies the `91s` curve without BCGS (E-0100). Quality levels `1..6` map to `Shader.globalMaximumLOD` `{100, 120 (or 220), 300, 500, 500, 700}` (E-0097), and lower LODs replace ACES with that `91s` curve (E-0099). A Low vs Max in-game comparison is still open (issue #50).

## See also

- [Evidence.md](../Evidence.md) — E-0042 to E-0130
- [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) — confirm/refute worksheet
- [IMPORT_FLOW.md](IMPORT_FLOW.md) — pasting a code into Custom 1–5
