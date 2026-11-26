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
- **Tint:** slider 0–1 → raw = slider × 1000 (0–100 panel × 10).
- **Brightness:** `bri_key = lerp(−1, 1, slider)` → raw `(panel−50)×20` (−1000…1000). Neutral 50 → 0.
- **Saturation:** `sat_key = 2 × slider` → raw ×20 (0–2000). Neutral 50 → 1000 → key 1.
- **Range:** panel returns `(shadowEnd, shadowEnd+0.1, highlightStart, highlightStart+0.1)`. That is the "falloff = handle + 100" rule.

**Defaults.** `0_1_30_300_1000_1500` then four neutral groups `0_0_0_1000`.

The page transform that had hidden these methods is a fixed XOR `0x9E` on four pages per 64 KiB (E-0061, superseding E-0049 and E-0052; verified across all 43,826 `il2cpp` pages in E-0185, refuting E-0075 via E-0154). `GetPlanProfileCode` / `ApplyPlanProfileCode` belong to the Customize Color panel; `PvpGraphicStyleValue` is a slot index, not the code string (E-0073). A different, readable codec (`ParseShareCodeSegments`, 3 segments on `-`) is the vehicle-settings path, not the 22-integer filter code (E-0074). A-1.1 ships no literal 22-int neutral code or `"Invalid Share code"` toast text — both are built/localized at runtime (E-0164, E-0165). In game (L1): a malformed code such as `NaN`, or the wrong number of parts, shows the toast **Invalid Share code** (E-0065); the import box is free text and the check runs on Apply (E-0068).

**Parser, runtime gates and UI rounding (L3, E-0149 to E-0163):**

- **Parse & side effects (`ApplyPlanProfileCode`, E-0149 to E-0153):** splits on `_`, rejects anything other than 22 parts before writing, then chains `ok = ok && TryParse(split[i], 1, out v)` (`[ws][+|-]digits[ws]` inside `Int32`) with a `SetCurrentPlayerInt` write on every field. A failed field rejects the whole import (`…_APPLY_TIP1`) **and still writes `0` from that field onward**; there are **no** range checks in the import path. Prefixes are mode-scoped (`MP_PlanProfiles`, `DMZ_PlanProfiles`, or bare `PlanProfiles`).
- **Slot & index gates (E-0155, E-0156, E-0191, E-0192):** Share copies the 22 stored ints verbatim (`E-0155`). `ProfileIdx` (`f[0]`) must be `0..4` or `CheckSinglePlanProfile` / `ApplyCustomColor` fall back to unmodified scene defaults; `ProfileIdx` switches `m_OverrideBCGS = CurProfiles[f[0]]` only (leaving `Exposure`, `ACES`, and `Bloom` on `m_Profile`, E-0192), and field 1 is only checked with `HasCurrentPlayerKey` (its integer value is ignored on read, E-0156).
- **Hue/Tint/Range clamps & quantization (E-0157 to E-0163):** `LoadColorKeyFromPrefs` wraps `Hue` on `[-166..1166]` (collapsing outside to black) and leaves `Tint` unclamped; `BRColorLabView` clamps Range sliders to `[0, 1]` and `TintBar` to `[0.01, 1.0]`, maps Red@100 and Orange@0 both to `125`, wraps `Hue = 1000` / `Tint = 0` to Red@0, and truncates saved values via `fcvtzs(float32 * 1000f)` toward zero. `×1000` and `÷360` are compiled immediates and `45°` is a serialized field (`+0x24c`, E-0163).

**Worked example — Apex (Cranked)** (owner-confirmed, E-0040):

```
0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
```

That is: Custom 1, per-profile value 1; default Range; Simple ≈ Orange 41 (`hue 176 ≈ 63.4°`) / tint 13 / bri 62 / sat 50; Shadows ≈ Orange 52 (`hue 190 ≈ 68.4°`) / tint 13 / bri 48 / sat 49; Midtones ≈ Orange 5 (`hue 131 ≈ 47.2°`) / tint 31 / bri 61 / sat 51; Highlights neutral.

## 2. Panel → BCGS colour keys (CPU)

For each group the game builds a runtime key (E-0046):

1. `colour = HSVToRGB(hue_key, tint_key, 1)` — a plain HSV wheel, linear in tint.
2. Zone (Shadows/Midtones/Highlights) only: multiply RGB by that colour's own **Rec.601** luma (`0.299R+0.587G+0.114B`). This is the "tint also darkens" behaviour (H-5). Simple skips this.
3. Multiply RGB by `(1 + bri_key)` — so brightness is a 0×…2× gain, same rule for every zone (H-7's 2.4/3.3 split is not in the key maths).
4. Saturation stays as the key's `.w` channel (0…2, 1 neutral).

Then Simple is folded into each zone (E-0046):

- RGB × Simple's colour × `(1 + Simple.bri)` × (white-balance RGB / its Rec.601 luma). Default white balance is 6500 K → neutral.
- `.w = zone.sat + Simple.sat − 1` (saturations add around the neutral 1).

A per-key clamp (`ConstrainValue`) caps `(bri, sat, minLuma, maxLuma)` as one `vec4` at `(1, 2, 5, 5)` (E-0052, E-0158, E-0179), and `ConstrainKeys` repairs non-monotonic Range splits by `+0.01f` (`+10` raw, E-0158; note `0x9982f88` is an in-function label, E-0185).

## 3. BCGS keys → shader uniforms

`CalculateShaderUniformData` (E-0047, verified across all 16 components in E-0176/E-0184) uploads four `vec4`s via `SetBCGSParam` (`key0`, `key1Delta`, `key2Delta`, `keyLerpData`, E-0177) and **no texture**:

- `key0      = W(dark)`
- `key1Delta = W(mid) − W(dark)`
- `key2Delta = W(bright) − W(mid)`
- `keyLerp   = (1/(midMin−darkMax), −darkMax/(midMin−darkMax), 1/(brightMin−midMax), −midMax/(brightMin−midMax))`

where `W(x) = ApplyMasterOnRuntimeData(x)` is the frame-wide Simple + white-balance fold (`WhiteBalanceToColorTemperature` piecewise Kelvin remap around 6500 K / 15000 K max, E-0172, E-0178). Because `W` is applied identically to each band before subtracting, `Simple.sat − 1` cancels in `key1Delta.w` / `key2Delta.w` and stays a constant offset in `key0.w`. With the default Range (`30/300/1000/1500`), `keyLerp ≈ (3.704, −0.111, 2.0, −2.0)`: `.xy` ramps over `0.03–0.30` (`midMin − darkMax`, Shadows falloff to Midtones handle) and `.zw` over `1.0–1.5` (`brightMin − midMax`, Midtones falloff to Highlights handle, E-0186). On DMZ collectibles screens, `OnNavigationShowed` temporarily writes `−0.301f` into `darkKey.brightness` (`+0x20`, restored to `0.0f` on close, E-0179).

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

1. **Highlights on the default Range is a no-op when grading an already-tonemapped, un-inverted LDR frame**, because mid→bright is `saturate(2L−2)` and display LDR pixels have `L ≤ 1` (whereas inverting the tone curve first can yield scene-linear `L > 1`, E-0079). In the live game, bloom is added *before* the grade (E-0071), and the scene+bloom sum is not clamped to 1, so Highlights can fire on default-Range pixels whose luma goes above 1.
2. **Pre-tonemap HDR values are not recoverable exactly.** ACES is many-to-one above its white point, so the brightest pixels have no unique inverse.

**Best practical approximation**, with error bounds:

1. Undo display gamma: `lin = srgb ^ 2.2` (or the piecewise sRGB transfer — difference is small here).
2. Approximate inverse tone map. The shader's curve is `x(ax+b)/(x(cx+d)+0.14)`, and the CPU side uploads `_aces_pack = (a,b,c,d) × 0.14` (E-0056). The literals 2.51 / 2.43 / 0.59 are not in the binary (E-0057), yet `CODPostEffectProfile.ACES` (`SimpleACESSetting` + `RuntimeData.Default()`) loads the 6-digit Narkowicz/0.14 quadruple `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` from `.rodata` `0x0031be30` with `whitePoint = 50.0f` (E-0188, E-0189) and `SetACESParam` loads `0.14` / `0.001` from `.rodata` (E-0166), which 12/14 inline profiles retain (E-0072, E-0089). Some named profiles (WinnerCircle, GameFrontEnd) store a different group, so a preview should use the active profile's coefficients, not one global curve. The field mapping is now confirmed at L2 (E-0088, E-0093). The common profile has an exact closed-form inverse (minus quadratic root, E-0083); it saturates at scene-linear `x = 7.242` in reference form (E-0080, corrected by E-0083). Use `scripts/aces_inverse.py` (display values are gamma-decoded first). A single global inverse is not safe on WinnerCircle (up to 45% midtone error) or GameFrontEnd (up to 15%) (E-0081). The white-point clamp does not bind on the three known profile groups (E-0082); the field is `whitePoint` (E-0088, E-0093).
3. Run the §4 grade in that estimated linear light (Rec.709 luma, linear ramps, sat then colour).
4. Re-apply ACES and `pow(., 1/2.2)`.

**Error bounds.** Midtone / gameplay pixels: typically within a few percent of channel value for a well-chosen inverse — good enough for "does this code look like the screenshot?". Near-white: biased low or high because the forward ACES crushed detail; do not trust pixel-exact matches on speculars or the sky. Highlights-zone edits on a default-Range LDR still are invisible by construction; move the handle to preview them.

## 6. Confidence by step

| Step | Level | Evidence |
| --- | --- | --- |
| 22-int layout & defaults | L3 (codec) + L3 (panel units) | E-0063, E-0064, E-0040, E-0044, E-0045 |
| Panel → key (hue/tint/bri/sat) | L3 | E-0044, E-0052 |
| Zone key maths + master fold-in | L3 | E-0046, E-0172, E-0178 |
| Uniform packing + linear ramps | L3 (all 16 lanes verified) | E-0047, E-0176, E-0177, E-0184, E-0186 |
| Per-pixel grade + sat order + Rec.709 | L3 | E-0050 |
| ACES tonemapper + gamma encode | L3 (form); common profile pack is Narkowicz after ×0.14 (L2) | E-0051, E-0056, E-0072 |
| No LUT on this path | L3 | E-0050 (updates H-10) |
| Share-code parse/build & gates | L3 (supersedes E-0049, E-0052, refutes E-0075) | E-0061 to E-0064, E-0149 to E-0165, E-0180, E-0191, E-0192 |
| Exact `_aces_pack` / white point | L3 defaults (`RuntimeData.Default()`); L2 field identity & 12/14 profiles | E-0051, E-0056, E-0057, E-0072, E-0088, E-0093, E-0166, E-0188, E-0189 |
| Bloom vs grade order | L3: bloom added before grade | E-0071 |
| HUD coverage | L1: scene only, not HUD | E-0067 |
| Quality / API variants | L3: GLES=Vulkan variant set; grade always with ACES; `ONEPASS_TONEMAPPING` strips both | E-0069, E-0070 |
| Malformed-code toast | L1: "Invalid Share code" | E-0065, E-0068 |
| HDR gate for the grade | `CheckShouldUseHDR`: `mDeviceLevel ≥ 5`, or `== 4` with `InLobby || UseOnePassWithHigh`. Allowed → `mRTFormat = 0x16` (R11G11B10F); denied → `2` (ARGBHalf) or `7` (RGHalf). `MainRT` uses that format; `TonemappingRT` is ARGB32, and bloom/AE scratch RTs are RFloat/ARGBHalf | E-0298 |
| Plan index per mode | `GetGraphicStylePlanIndex(manager, mode)` switches on the mode: `1` → MP field `+0x70`, `2` → BR `+0x78`, `10` → DMZ `+0x80`, anything else → `0` (no custom colour). Three separate saved keys behind one share-code slot | E-0296 |
| Mode value | `GetCurrentGameModeType` = `1` in a PVP game, `10` when the game-mode object's virtual (`vtbl+0x710`) is true, else `2`; match-side callers forward it, the colour-lab UI pins `2` | E-0296 |
| Colour-lab apply path | L3: dirty-flagged poll → `OnChangeColorStyle` (see E-0297 for the corrected branch polarity) → `ApplyCustomColor` (index ≥ 1) / `SetOverrideBCGS` (index < 1); `HasCustomColorProfile` is a save query, not a caller | E-0293, E-0294 |
| Lobby vs match profile binding | L3: one setter (`ApplyPostEffectProfile`) for both; only the resolved asset and the cache slot differ | E-0291 |
| Colour-lab slots `+0xd4` / `+0xd8` | L3: `+0xd8` is the **plan** (1–5, `0` = none) and `+0xd4` the **style inside it** (0–4), used only to index the cached per-style lists `+0xa0`..`+0xc0`. Every writer stores the plan as a same-register pair, so the second half is never distinct state (corrects E-0294); `CopyProfiles` allocates a fresh `BCGSColorGradingSetting` per element instead of mutating the cached base | E-0299 |
| Graphic Style reachability | L2: no scene gate — data-gated on a plan asset (`+0x278`) and a non-zero progression index | E-0292 |
| Auto-exposure mode (compute vs CPU probe) | L3: one predicate, `UseComputeShaderForAutoExposure() = quality > 4 && device fit`; the CPU probe path is its complement | E-0217, E-0226, E-0288, E-0289 |
| Exposure metering lag and position | L3: `isCSAE` comes from the previous frame's mask; the histogram pass is recorded after `UpdateParam` pushed this frame's BCGS keys, so metering sees a graded frame | E-0290 |
| Auto-exposure on/off per scene | L2: not a per-map asset. `SceneSetting+0x74` is recomputed as `requested && !chain.IsEffectEnabled(9)`; the only callers are the killstreak camera brackets (VTOL / Chopper Gunner / AC130) | E-0288 |
| Profile transitions (mid-blend frames) | L3: only the style/trigger-zone component ramps `t`; style switches and apply snap; blend is over keys, not uniforms | E-0219, E-0285 to E-0287 |
| Match against game screenshots | not done (would be L4) | — |

## 7. What's still unknown

1. Code-side parser rules and `ProfileIdx`/field-1 runtime gates are now read at L3 (E-0149 to E-0163); **in-game confirmation** stays open under issue #72 (`T-20b`), alongside prefab `numberOfSteps` / `DigitValueStep` values (#53) and the native `CorrelatedColorTemperatureToRGB` body (#79).
2. The profile 4-float group is `aces_a..d`, the second copy is `aces_pack`, and the trailing float is `whitePoint` (E-0088, E-0093, L2). Format 18 has no field-name type tree (E-0093). Fourteen *inline* profiles ship in Main; twelve are Narkowicz/0.14 with `whitePoint` 50.0 (E-0089, census is inline-only). Whether a downloaded hot-fix replaces those values is still open: Patch1's successfully decoded records re-ship no profile asset (E-0094), and Config's names show a dynamic-download route that is one possible path, not the only one (E-0092).
3. Whether a downloaded hot fix can replace any of the above (the per-method guard in E-0049 allows it); findings describe what 1.0.60 ships.
4. Pixel-exact L4 confirmation against in-game screenshots.
5. The rest of the post-chain: sharpening, killcam/spectate/menus/ADS (issue #54). Bloom-before-grade in Uber is settled (E-0071); the HUD is not graded (E-0067). The one-pass / low-tier driver is now read at L3: `CheckSupport` is the sole runtime caller of the open/close pair and gates on `mRTFormat == RGB111110Float` (`0x16`), and it disables bloom when one-pass is on (E-0102); night modes `PVP_NIGHT_TDM`, `PVP_NIGHT_INF` and `PVP_BR_CAT` cap `mDeviceLevel` from VeryHigh/Extreme down to High, forcing one-pass (E-0103). `_VistaApplyLowTierTonemap` is written from `SceneSetting.IsOnePass()` and is read only by `CODM/Vista/VistaStandard`, which applies the `91s` curve without BCGS (E-0100). Quality levels `1..6` map to `Shader.globalMaximumLOD` `{100, 120 (or 220), 300, 500, 500, 700}` (E-0097), and lower LODs replace ACES with that `91s` curve (E-0099). A Low vs Max in-game comparison is still open (issue #50).

## See also

- [Evidence.md](../Evidence.md) — E-0042 to E-0103, E-0145 to E-0193
- [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) — confirm/refute worksheet
- [IMPORT_FLOW.md](IMPORT_FLOW.md) — pasting a code into Custom 1–5
