# Filter Lab's model, pinned (the T-9 baseline)

The companion project, [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator), previews a share code by fitting a model to in-game before/after screenshots (Evidence **E-0003**). That fit mixes three kinds of number: ones confirmed in game, ones measured from screenshots, and ones chosen because they fit best. This file separates them, so the first code-level finding has something exact to be tested against instead of "about 2.4×".

**Source, pinned:** `kuletxcore/CODM-share-code-generator` at commit `076aa1bf7a4341da7eb3f2b1a087cc3834351614` (2026-11-21), files `src/lib/codm.ts`, `src/lib/gpuGrade.ts`, `docs/AFTER-MERGE.md` §7 and `README.md` § Share code format. Transcribed by an agent on 2026-11-23; re-read that commit before quoting a constant in Evidence.md, since the file will keep moving.

**What this file is not.** It makes no claim about the game. Claims, their level and their evidence live in [Evidence.md](../Evidence.md); this is the ruler, not the measurement. Nothing here may be cited as L2 or L3 for what the game does.

## How to use it

When a code or shader finding lands (Tasks T-7, T-8), find its hypothesis below and fill the row's **Found** line with the artifact location and the Evidence ID. Three outcomes, all worth an entry:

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
- **"Whitespace" and "digits" are narrower/wider than either host language's defaults (E-0346, T-72).** E-0151's digit and sign tests are raw ASCII byte-range compares, so a web port using a host-language integer parser can over-accept: Python's `int(str)` parses Arabic-Indic, fullwidth and Devanagari decimal digits that the game's `0x30`–`0x39` check cannot read. The whitespace skip instead calls a function named `IsWhiteSpace`; assuming that is the standard, documented `System.Char.IsWhiteSpace` table (an L2 inference, not re-disassembled), it is wider than either language's own trim: JavaScript's `.trim()` does not strip NEL (U+0085, so a legal field is wrongly rejected) and wrongly does strip `U+FEFF`/ZWNBSP (so an illegal field is wrongly accepted) as ECMAScript's own whitespace grammar differs from .NET's. `scripts/grade_reference.py` and `tools/webapp/grade.mjs` are fixed to an explicit ASCII-digit/.NET-whitespace regex; `scripts/share_code_grammar_audit.py` is the reproducer and test matrix.

**Found (L3, E-0155 to E-0161) — downstream runtime gates, shader clamps, and Customize Color slider rounding:**

- **Share/Apply UI (`E-0155`):** `OnApplyBtnClick` checks `m_SelectedIndex ∈ [1, 5]`, prompts `COVER_TIPS` when `HasCurrentPlayerKey("{prefix}{slot}_ProfileIdx")` is true, and passes `UIInput.mValue` verbatim to `ApplyPlanProfileCode` (no trimming or `"1-"` stripping). `OnShareBtnClick` copies `GetPlanProfileCode` verbatim.
- **Preset & field 1 (`E-0156`, `E-0192`):** `CheckSinglePlanProfile` and `ApplyCustomColor` reject any `ProfileIdx` outside `0..4`, falling back to unmodified scene defaults even though import toasted `APPLY_TIP2`. Field 1 (`_Profile{field0}`) is read only with `HasCurrentPlayerKey`, so any integer works identically on load. Selecting `ProfileIdx` (`0..4`) updates only `m_OverrideBCGS = CurProfiles[ProfileIdx]`, leaving `Exposure`, `ACES`, and `Bloom` on `m_Profile` untouched (`E-0192`).
- **Hue wrap & shader clamp (`E-0157`, `E-0158`):** `LoadColorKeyFromPrefs` feeds `Color.HSVToRGB(..., hdr: true)`, wrapping `Hue` on `[-166..1166]` (collapsing outside to black) and leaving `Tint` unclamped. `CalculateShaderUniformData` caps `(bri, sat, Range0..3)` via `ConstrainValue` at `(1000, 2000, 5000, 5000)` raw (`(1, 2, 5, 5)` floats) and `ConstrainKeys` repairs inverted Range splits by `+10` raw (`+0.01f`).
- **Customize Color UI (`E-0159` to `E-0161`, `E-0163`):** Opening Customize Color clamps Range handles to `[0, 1000]` (`UIProgressBar.Set`). Red@100 and Orange@0 both store `125` and reopen as Orange@0; `Hue = 1000` (`S > 0`) and `Tint = 0` reopen as Red@0; `TintBar` clamps to `[10, 1000]` (`1%` floor). Bar tap and drag share `ScreenToValue`, `+`/`-` buttons step `1` unit/`0.1s`, `OnDigitChange` rounds only the label, and `SaveToLocal_New`/`SaveColorKeyToPrefs` truncate `float32 × 1000f` toward zero via `fcvtzs`. `×1000` and `÷360` are compiled immediates and the `45°` swatch pitch is a serialized field (`BRColorLabView+0x24c`, E-0163).

**What the code should tell us that Filter Lab cannot:** the real field names and types (int vs float, and whether a `…/1000f` appears); whether the game *clamps* out-of-range values instead of rejecting them; what a rejected import says on screen; whether the preset slot is an index into a shared preset array; and whether the four group records are one struct type instantiated four times (that would confirm the order is fixed by an array, not by a UI convention).

## 2. The grade maths (Q-2 to Q-4, tested by T-8)

### 2.1 What happens to one pixel, in order

1. **Display → linear light.** `l = clamp(x, 0, 0.999)^2.2`, then a Reinhard-style inverse tone map: `v = l / (1 − l)`.
2. **Zone weights, once, from the pixel's original display luma** (Rec.709, `0.2126 R + 0.7152 G + 0.0722 B`): `ws = 1 − smoothstep(s0, s1, luma)`, `wh = smoothstep(h0, h1, luma) × (1 − ws)`, `wm = max(0, 1 − ws − wh)`. Highlights can only take what shadows left; the remainder is midtones.
3. **Four zone passes, in this order: shadows, midtones, highlights, Simple (whole image).** Each pass is scaled by its weight `k` (Simple uses `k = 1`) and runs in two steps: a luma-preserving saturation scale, then a single multiply that applies the tint colour and the exposure together — brightness, and for the three bands only, the zone darkening. Luma is recomputed from the values as they are at that point, so a later zone sees the earlier zones' work.
4. **Linear light → display.** `y = (v / (1 + v))^(1/2.2)`.

A zone whose `k ≤ 0.001` is skipped; a zone with tint 0, saturation 50 and brightness 50 is marked dead and skipped entirely. If all four are dead the pass is a no-op.

### 2.2 Every constant, with how much to trust it

| Quantity | Filter Lab | Where it came from | Falsifier |
| --- | --- | --- | --- |
| Display gamma | 2.2, and `1/2.2` on the way back | fitted | sRGB piecewise transfer, or a 1.0 (no gamma) pipeline |
| Tone map | Reinhard inverse `v = l/(1−l)`, undone as `v/(1+v)` | fitted, and the reason effects fade near white | ACES/filmic, or no tone map at all. *Found (L3):* Narkowicz-form curve with `e = 0.14` hard-coded and `_aces_pack = (a,b,c,d)×0.14` (E-0051, E-0056, E-0166). `CODPostEffectProfile.ACES` (`+0x30`) is `SimpleACESSetting` wrapping `RuntimeData` (`+0x40..+0x60`), whose `RuntimeData.Default()` (`0x0998ae40`) loads `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` from `.rodata` `0x0031be30` with `whitePoint = 50.0f` (`0x42480000`) — Narkowicz `(2.51, 0.03, 2.43, 0.59)/0.14` rounded to 6 decimal digits (E-0188, E-0189); 12/14 inline profiles keep that constructor default and two named profiles differ (E-0072, E-0089). |
| White clamp | `0.999` (≈500× light) | chosen for numerical safety | a real clamp like 1.0 with an epsilon, or none |
| Luma | Rec.709 weights | assumed | Rec.601, or Unity's `Luminance` with different weights |
| Band edges | `at(v) = clamp(v/1000, 0, 1.5)^(1/2.2)`; `s0 = at(shadowPos)`, `s1 = max(at(shadowEdge), s0+0.02)`, likewise `h0`, `h1` | fitted: handles are positions in linear light, so display thresholds are the inverse gamma | handles interpreted in display space; the 1.5 clamp; the 0.02 minimum width |
| Band shape | `smoothstep` between handle and falloff | a guess ("the Highlights band shape is still a guess", AFTER-MERGE §7) | linear ramp, or a band that both starts and ends inside the range |
| Tint weight | `1 − (1 − t)^1.5`, `t = tint/100` (0.33 at 25, 0.65 at 50) | fitted to two points plus 100 | linear `t`, or exponent 1.0, or a curve texture |
| Saturation gain | `satGain`: `x = sat/50`; `x ≤ 1 → x`; else `1 + (x−1)(1.75−1)` | fitted; "about 1.75" | a plain ×2 at 100, or a matrix/HSV saturation |
| Brightness gain | `briGain`: `x = bri/50`; `x ≤ 1 → x^1.56`; else `1 + (top−1)(x−1)`, `top = 2.4`, or **3.3 for Shadows** | fitted; the exponent and both tops are fits | pure `2^(EV)` exposure, the same top for every zone, or a saturating curve |
| Zone darkening | `zoneDim = 1 − (1 − full)(tint/100)^0.85`, `full = clamp(0.17 + 1.386(luma(swatch) − 0.2126), 0.05, 1)` | fitted from **red and cyan only** | a per-swatch table in code; any formula whose endpoints differ |
| Swatch colours | eight RGB triples below, then `^2.2` | measured at Tint 100 on the display | a plain hue wheel, or a 3D LUT holding the real values |
| Composition | saturation → tint → exposure, per zone, luma recomputed per zone | assumed | saturation after tint; a single combined matrix; weights from updated luma |

### 2.3 The eight swatch colours (display values, Tint 100)

| Swatch | RGB (key) | Rec.601 | Swatch | RGB (key) | Rec.601 |
| --- | --- | --- | --- | --- | --- |
| Red | 1, 0, 0 | 0.299 | Cyan | 0, 1, 1 | 0.701 |
| Orange | 1, 0.75, 0 | 0.739 | Blue | 0, 0.25, 1 | 0.261 |
| Lime | 0.5, 1, 0 | 0.737 | Purple | 0.5, 0, 1 | 0.264 |
| Green | 0, 1, 0.25 | 0.616 | Magenta | 1, 0, 0.75 | 0.385 |

These are the keys the panel stores — `Color.HSVToRGB(k/8, tint, 1, hdr: true)` at `Tint = 100`
read out of the shipped instruction stream (E-0350, `scripts/hsv_sector_table.py`), a plain hue
wheel with no biased or rotated sector index, so a port needs no permutation table. **An earlier
revision of this table listed Orange `1, 0.84, 0`, Lime `0.59, 1, 0`, Green `0, 1, 0.42`, Cyan
`0, 0.91, 1`, Blue `0, 0.35, 1`, Purple `0.54, 0, 1` and Magenta `1, 0, 0.92`; those are not
reproducible from `HSVToRGB` under any saturation, gamma or luma reading (E-0350).** They are
superseded: render from `HSVToRGB`. The slot order and names stay as in E-0046 / H-5 (slot 2
Lime, slot 3 Green); only the colour values changed (E-0383).

The Hue slider blends from one swatch towards the next, linearly in display values. The key is
luma-scaled (`L601` above, H-5), and the *displayed* colour additionally goes through the replace
grade and the `1/2.2` encode, so at `Tint = 100` the eight keys appear on screen as
`(1, 0, 0)`, `(1, .88, 0)`, `(.73, 1, 0)`, `(0, 1, .53)`, `(0, 1, 1)`, `(0, .53, 1)`,
`(.73, 0, 1)`, `(1, 0, .88)` in a no-white-balance preview, before exposure and bloom.

## 3. Worksheet: H-1 to H-8

Each hypothesis gets what would confirm it, what would refute it, and where in A-1 to look. Per E-0008 the compiled code is inside `lib/arm64-v8a/libunity.so` (no `libil2cpp.so`), with `global-metadata.dat` in `base.apk`; per E-0009 the asset packs are custom `.pak`, so a shader or LUT may not be directly readable.

*Found (2026-11-26):* A-2 (Garena 1.6.59) carries the same codec — the same 22 field templates in the same order, the same 28-entry list, and both codec methods adjacent in the method-row table (E-0352), so a share code is portable between builds as far as parsing goes. **Update (2026-11-27, T-89 / T-90, E-0407, E-0408):** post-parse cross-build parity is now confirmed at L3 across all six `BCGSColorGradingSetting` methods (`..ctor`, `ConstrainKeys`, `CaculateRuntimeKeyLerpValue`, `WhiteBalanceToColorTemperature`, `ApplyMasterOnRuntimeData`, `CalculateShaderUniformData`), `SimpleACESSetting` (`..ctor`, `ConstrainParameter`), `BRColorLabView` (`..ctor` `.rodata` `(8, 45)` / `(0.125, 2, -1, 1)` updating E-0163, `GetRangeVector` `+0.1f`, `OnColorProfileChange` `0.01f` tint floor), and the mid-match share-code apply path (where both builds write `PlayerPrefs` and fire only UI-refresh events `0x10a877`/`0x10b7a2`, never `0x10ba84` → `MatchGameUIScene.OnChangeColorStyle`, explaining E-0388/E-0389 and overturning `AFTER-MERGE.md` §4's claim that CODM refused `highlightPos = 1084`). **A-2's `il2cpp` is mapped `0x4000` lower than its file offset** (`sh_addr 0x437b49c` vs `sh_offset 0x437749c`), unlike A-1's 1:1 mapping — read A-2 by section header, never by VA.

**H-1 · the 22-number layout.** *Confirm:* one parse of 22 slots in this order (preset, enabled, four Range values, then Simple, Shadows, Midtones, Highlights of four values each), with a struct or array whose field order matches. *Refute:* a different count, groups in another order, or floats stored 0–1 instead of integers. *Look:* runbook step 4 — type names from `global-metadata.dat` near `ShareCode`, `GraphicStyle`, `Customize`; the method behind Import. *Found:* L3 for both codec and downstream runtime clamps. Panel → key: hue `(swatch + slider)·45/360`, tint = slider, brightness `lerp(−1, 1, slider)`, saturation `2·slider` (E-0044); Range vector = (shadowEnd, shadowEnd + 0.1, highlightStart, highlightStart + 0.1), i.e. falloff = handle + 100 (E-0045). Filter Lab's raw numbers are these key values × 1000, quantized toward zero via `fcvtzs` when saved from Customize Color (E-0161) or copied verbatim on Share (E-0155). The 22-integer build/parse is read at L3 (E-0061 to E-0064, E-0180): **22 decimal integers joined by a single `_`**, 21 separators, no prefix or suffix, and the part count is checked exactly; A-1.1 ships no literal 22-int neutral code or `"Invalid Share code"` toast (E-0164, E-0165). Field order in code: 0 `ProfileIdx`, 1 a value keyed `{plan}_Profile{field0}`, 2–5 `Range0..3`, 6–9 `Master0..3`, 10–13 `Dark0..3`, 14–17 `Middle0..3`, 18–21 `Bright0..3`. Runtime gates (E-0156 to E-0159, E-0191, E-0192): **field 0 must satisfy `0 <= ProfileIdx < 5`** or `CheckSinglePlanProfile` / `ApplyCustomColor` abort to unmodified scene defaults even though import succeeds, and `ProfileIdx` updates `m_OverrideBCGS` only without mutating profile assets or switching `Exposure`/`ACES`/`Bloom`; **field 1 is only tested with `HasCurrentPlayerKey`** (`0`, `1`, or any integer works identically — it is neither a global nor a boolean "enabled" switch); `Hue` outside `[-166, 1166]` with `Tint != 0` collapses `HSVToRGB` to black while `Tint` is unclamped (`hdr: true`, E-0157); `ConstrainValue` caps `(bri, sat, Range0..3) <= (1000, 2000, 5000, 5000)` and `ConstrainKeys` repairs inverted Range splits by `+10` raw in the shader (E-0158), whereas opening Customize Color clamps both Range handles to `[0, 1000]` via `UIProgressBar.Set` (E-0159). **T-85 cross-build addendum (L3, E-0367, E-0368):** the Garena build's `RGBToHSV` and `RGBToHSVHelper` reopen a stored colour key through the same float32 inverse as A-1, so the Hue/Tint pairs recovered on Customize Color open and on preference save are not build-specific; this extends E-0358's `hdr=true` wrapper parity to the inverse helper path. **T-86 cross-build addendum (L3, E-0369, E-0370):** A-2's `SaveColorKeyToPrefs` and `SaveToLocal_New` bodies also keep A-1's four `float32 × 1000f -> fcvtzs` chains per colour key, four Range `fcvtzs` stores and four per-key calls, so the saved 22-integer wire format and its truncate-toward-zero quantization are build-independent; E-0161's prefab `numberOfSteps` / `DigitValueStep` readout remains L1.

*Update (2026-11-26):* `ConstrainValue` clamps `(bri, sat, Range0..3)` from above to `(1, 2, 5, 5)` (plain `.rodata 0x314af0`); A-1's lower-bound vector (`.rodata 0x3118f0`) is still unread after E-0212 and five data-only Arena attempts (T-41, PRs #117 to #131), so the A-2 value `(−1, 0, 0, 0)` (`fmov` immediates, E-0205) is an assumption for A-1. Range fields 2–5 become `R/1000`, are clamped to `[lo, 5]`, and an inverted or equal split is repaired by `+0.01` (`≥`-triggered, E-0212, E-0222).

*Cross-build update (2026-11-26, T-63 / T-82):* A-2/Garena carries the same 22 field templates in the same order (E-0352) and the same 22 unrolled get/apply blocks, 21 separators, `cmp #1..#21` bounds checks, style-1 Int32 parse grammar, four `scvtf`/`fdiv` `÷1000` chains and 3-argument `HSVToRGB` wrapper `mov w1,#1` (E-0356, E-0358, E-0360). A-2's codec literal slots resolve through `0xe9b3f60 + 8*slot` to the static page `0xeb32000`; the `0x6284`/`0x6285` entry guards are hotfix delegate indices, not list IDs (E-0357). Its `LoadColorKeyFromPrefs` page needs a `+0x10000` relocation in addition to E-0207's XOR (E-0359). Both builds ship no canned 22-integer code, no `Invalid Share code` toast and the same nine `PlanProfiles` prefixes (E-0361). Generator PR #44's `decode()` is stricter than either import path — it rejects `+`, per-field whitespace and six-digit Int32 values, and adds panel-domain ranges (E-0362) — so a web port must decide whether it mirrors the game or keeps the generator's UI validation. E-0356 to E-0362 are L3 for the shipped code, L2 for literal censuses and the A-2 page-delta inference; no L4 picture match is claimed. *Whitespace-helper addendum (T-83):* A-2's `Number.Parse` calls its own `System.Char.IsWhiteSpace` (row 370, `0x51731ec`), whose body reproduces A-1's .NET-table decision shape — category `<11` false, TAB..CR true, separator categories true, only `U+0085`/`U+205F` true above category 13 — using a fused `ccmn #2,hs`+`b.ls` instead of A-1's separate `cmn`+`b.hi`/`b.lo` (E-0363, E-0364). The exact runtime Unicode-category table bytes remain PR #195's L2 residual, so the explicit whitespace class in a web port is correct for both builds but its per-codepoint table is not independently re-read here.

**H-2 · hue encoding.** *Confirm:* `swatch × 125 + slider × 1.25` (or `0–1000 → 0–360°` with 8 swatches), and a swatch table with 8 entries 45° apart. *Refute:* hue stored as float degrees, 16 or 12 swatches, or wrapping at 1000. *Look:* runbook steps 3–4; the UI's 8 colour buttons. *Found (2026-11-26):* the eight swatch keys are `HSVToRGB(k/8, 1, 1)`, a plain 45° hue wheel, with no sector permutation or bias (E-0350), read out of the shipped instruction stream — so H-4's "their second channel is stronger than a plain hue wheel's" is refuted at the key stage. *Found (earlier):* supported at L3 with wrap and truncation nuances (E-0044, E-0160, E-0161, E-0163): the panel stores 8 swatches at 45° steps (field `+0x24c`) and builds `H = (swatch + slider)·45/360` (`swatch×125 + slider×1.25` raw before `fcvtzs(H × 1000f)` truncation toward zero). Red@100 and Orange@0 both store `125` and reopen as Orange@0 (`swatchIdx = (int)(H·360/45)`), `Hue = 1000` (`S > 0`) and `Tint = 0` both reopen as Red@0 via `Color.RGBToHSV`, and `OnColorProfileChange` clamps `TintBar` / `AdvancedTintBar` to `[0.01, 1.0]` (`1%` / `10` raw floor when reopened). **T-84 cross-build addendum (L3, E-0365, E-0366):** the A-2 Garena build's 4-argument `UnityEngine.Color.HSVToRGB` computes the same stock eight-sector wheel as A-1's E-0350 body (sectors -1..6), the same Tint 0 white and out-of-range black arms, and its 3-argument wrapper still passes `hdr=true`. A-2 uses different registers, prologue and dispatch, so this confirms colour maths parity, not byte-identical codegen. **T-85 cross-build addendum (L3, E-0367, E-0368):** A-2's `RGBToHSV` main body and private `RGBToHSVHelper` also reproduce A-1's inverse float32 readback on 4,139 deterministic cases, including the eight swatches, hue-1.0 wrap to `(0,0.5,1)` and Tint 0 to `(0,0,1)`. A-2 only reschedules branches and joins; the whole colour-key `HSVToRGB`/`RGBToHSV` round trip is build-independent at L3, not an L4 live-picture claim. **T-86 cross-build addendum (L3, E-0369, E-0370):** the save-side quantizer is also build-independent — both builds resolve `1000.0f` as `0x447a0000`, multiply H/S/Bri/Sat (or the four Range edges), convert with `fcvtzs w2,s?` and store through `SetCurrentPlayerInt`; A-2's longer prologue and `s8` register use are codegen only.

*Found (E-0330; A-1.10 `0xbbb0260`, `0xbbb0308/0384`):* Keep raw integers for direct Share. On the different path that saves an unchanged reconstructed RGB key, **303,534 of 1,000,000** canonical H/T pairs lose one raw unit in hue, tint, or both (L2 exhaustive calculation). This excludes the full-turn and achromatic aliases and does not depend on a slider callback.

*Found (E-0331; A-1 preference path):* Re-encoding the same in-memory RGB is not the same as reloading the saved integers. The latter can cause 83 consecutive one-unit hue losses at raw tint 3. The census separates resets of hue on white and at the full turn.

**H-3 · linear HDR light before a tone map.** *Confirm:* a grade that runs in linear light with a tone map after it (`l/(1−l)` or an equivalent exposure curve), or a LUT baked from that pipeline. *Refute:* grading in display/sRGB space; a filmic/ACES curve; an LDR pipeline with no HDR target. *Look:* runbook step 5 — the post-process material properties, then step 6 for the tonemap shader. *Found:* L3, partly confirmed / Reinhard half refuted (E-0050, E-0051). The Uber fragment grades and exposes in linear light, then applies a rational tone curve with a `+0.14` denominator and `pow(., 0.4545)`. In all four shipped `SetACESParam` copies the `0.14` scale and `0.001` white-point offset are `.rodata` loads (`0x3bdd84`, `0x3beb78`, E-0166), not compiled immediates. The Narkowicz literals `2.51/0.03/2.43/0.59` occur nowhere in the 275 MB binary (E-0057); however, `CODPostEffectProfile.ACES` (`+0x30`) is `SimpleACESSetting` (`TD[19543]`, embedding `RuntimeData` at `+0x40..+0x60`), and `RuntimeData.Default()` (`0x0998ae40`) loads the 6-digit Narkowicz/0.14 quadruple `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` directly from plain `.rodata` `0x0031be30` with `whitePoint = 50.0f` (L3, E-0188, E-0189). Twelve of fourteen inline `CODPostEffectProfile` records retain that constructor default, while WinnerCircle and GameFrontEnd store different groups (E-0072, E-0089). Field identity is confirmed at L3 (`SimpleACESSetting` + `RuntimeData`: `aces_a..d`, `aces_pack`, `whitePoint`; E-0088, E-0093, E-0188).

*Reference correction (E-0323, L2):* the stored ACES coefficients must each be multiplied by `0.14` before the shader denominator `+0.14`; equivalently, use the stored quadruple with denominator `+1`. Earlier versions of `grade_reference.py` and its JavaScript port mixed these conventions; their derived output numbers require re-evaluation.

*Addendum (2026-11-26, E-0344):* re-running the E-0349 neutral-baseline experiment with the corrected uploaded ACES coefficients leaves its structural conclusion intact, but its absolute naive-inversion deltas grow (headline neutral case `(+1.8013,−1.1519,+0.9348)` → `(+2.5638,−1.6081,+1.3232)` display levels; largest component change 26.3659). Do not quote the old numbers as current.

*Update (2026-11-26):* the shader input `_MainTex` is scene-linear HDR (R11G11B10F, Linear colour-space project, E-0213), and the display sees Uber's single `pow(1/2.2)` with no hardware sRGB encode on GLES3 or Vulkan (E-0224); the `TonemappingRT` branch's sRGB write and read cancel (E-0215). So a preview should decode display values with a pure gamma 2.2, not the piecewise sRGB curve. A-1 and A-2 ship a byte-identical Uber shader (E-0206, E-0223). HDR (BT2020 PQ) output is a separate native path with no PQ encode in any shader (E-0228).

*Tooling follow-up (L2, E-0454):* the still-image prototype previously lower-clamped its forward ACES input and suppressed the Uber negative-channel bounce. It now uses an upper-only forward clamp; its source inverse remains nonnegative and ambiguous. This is not a new game observation or an L4 validation.

*Update (2026-11-27, T-91, E-0409 to E-0411):* `CODM/PostEffect/Uber` (E-0050, E-0051, E-0208) feeds BCGS+exposure directly into Narkowicz ACES without a pre-ACES `max(rgb, 0)` lower clamp (unlike `LOD 120/100` in E-0099 and Filter Lab PR #44). Because the denominator stays strictly positive (`min 0.104187`) while the numerator turns positive below `x = −b/a = −0.0119522`, legal in-panel saturation (`k.w > 1`) bounces negative channels back positive (clipping to `255` at `x ≤ −0.241658`), diverging by up to `251/255` from `LOD 120/100` and PR #44 on realistic saturated colours and `22/33` shipped PR #44 `LOOKS` (`11/33` to `251`, including `Warzone` and `Kith`). Uber's double `+0.001` white-point add (`50.002` vs `50.001`) has zero 8-bit display effect (`aces(50.001) = 1.028151 > 1.0`). In addition, PR #44 (`ff756ea`) omits the `plan.neutral` early-return bypass in `gpuGrade.ts` (lifting neutral `0..3` to `4/255`, while matching CPU to `0` on non-neutral looks), inverts the Highlights ramp in `TonalScope.tsx` (`h0 = h1 − width` on post-grade `[0,1]` display luma), allows crossed `onRange` handles without `ConstrainKeys`, and loses a `+2..+5` R−G / `+1..+3` B−G 6500 K WB cast at `Simple sat = 0` (`0/33` `LOOKS` trigger its `[0, 2]` sat cap or `encode(decode())` drift). Static L3 shader prediction + L2 PR #44 audit; L4 capture at `Simple sat = 100` on `MAX` vs `Low` remains open.

*Screenshot replacement (E-0456/57, L2):* for the known neutral-source assumption, undo the nonuniform 6500 K gain **on the inverse-transferred input**, before Rec.709 luma, ramps and saturation. Use absolute target keys. Dividing target RGB by neutral RGB is not equivalent. PR #47's active painter already preserves a signed Simple key; `satGain` is not the cause of the −500 residual. [Pinned CPU/WebGL probes, scores and candidate patch](SCREENSHOT_PARITY.md). An exact RGB match rate is not `100 × (1 − MAE/255)`.

**H-4 · tint weight and swatch colours.** *Confirm:* a weight curve through 0.33 at Tint 25 and 0.65 at 50 (exponent 1.5 or an equivalent curve/table), and swatch colours that are not a plain hue wheel. *Refute:* linear weight, or wheel-exact colours. *Look:* runbook step 5; if the grade is LUT-baked, the swatch colours are in the bake parameters. *Found (2026-11-26):* the sector table is confirmed from the shipped instructions (E-0350): sectors `-1..6` are
`(1,0,p) (1,t,p) (q,1,p) (p,1,t) (p,q,1) (t,p,1) (1,p,q)` with `-1 ≡ 5`, `6 ≡ 0`, and `H` raw `1000` is exactly
`(1, 0, 0)`; `Tint 0` returns white for any hue and `|H|` beyond `1166`/`-166` returns black. *Found (earlier):* refuted as written (L3, E-0046): key colour = `Color.HSVToRGB(hue, tint, 1)`, a plain HSV wheel (orange (1, 0.75, 0), not 0.84), linear in tint per channel. The zone luma factor of H-5 makes the visible result non-linear, which may be what the `^1.5` fit absorbed.

*Found (E-0324/0325; A-1.10 `0xbbb0680 → 0xaa46700`, A-2.7 `0x52dc42c`):* The native returns follow the ordinary six-sector wheel, with fused `1−S·x` at partial tint. Generator PR #44 matches all eight full-tint key colours. The one-sector shift was in `bcgs_grade_model.py`; correcting that index restores the E-0047 Apex example at identity white balance. Compare key multipliers, not the historical **display** measurements in §2.3.

**Out-of-panel imports** are not clamped at parse or HSV construction (E-0150, E-0151, E-0257): a synthetic Middle `Hue=0, Tint=-500` gives HSV `(1,1.5,1.5)` and a Rec.601-scaled key above 1; `Hue=500, Tint=1500` gives HSV `(-0.5,1,1)` and a negative red key lane (E-0372, E-0373). With the corrected uploaded ACES scale (E-0056), the latter negative lane maps to positive display red, not automatically to black. These are code-model vectors, not L4 observations.

**H-5 · a band tint also darkens.** *Confirm:* a per-zone scalar derived from the swatch's own luminance, applied on top of the tint, and absent for the Simple group. *Refute:* identical darkening for every swatch, darkening on the Simple group too, or none. *Look:* runbook step 5, same method as the tint weight. *Found:* supported in form (L3, E-0046): zone key = `(1 + bri)·colour·L601(colour)` with `L601 = 0.299R + 0.587G + 0.114B`; the master (Simple) is multiplied in without a luma factor. Dimming at tint 100: red 0.299, orange 0.739, lime 0.736, green 0.615, cyan 0.701, blue 0.261, purple 0.264, magenta 0.385 (Filter Lab uses Rec.709-based measured values). **Simple is a frame-wide factor, not one of the passes**: `ApplyMasterOnRuntimeData` folds Simple into each band identically and depends only on Simple's own fields (E-0178), and the shader's constant term (`key0`) is the Shadows band, not Simple (E-0176, E-0177, E-0184).

*Found (E-0333; A-1.10 `0x998374c..378c`, A-2.7 `0x52dbdac..dc4`, `0x9bcba28..a50`):* The luma formula above is a real-number shorthand. For a word-accurate legal band swatch, round the green product, fuse red and blue into it in order, then divide RGB by `float32(1/L)` before multiplying by `1+b`. This is not WB’s direct `rgb/L`.

*Found (2026-11-26):* the composed lane is **uncapped**: `ApplyMasterOnRuntimeData` ends in one `fadd`
against `#-1.0` (`out.w = band.sat + master.sat − 1`) with no saturating instruction after it (E-0351,
`scripts/saturation_lane.py`), and `ConstrainValue` clamps only the stored keys. Both controls at 200 %
therefore give `w = 3`, and Simple 0 with a band at 0 gives `w = −1`; a port must not clamp the sum.

**H-6 · saturation before tint, 1.75× at 100.** *Confirm:* luma-preserving chroma scaling applied before the tint multiply, with a top gain near 1.75 (or a curve/table that passes through it). *Refute:* tint first (which would make "Saturation 0 + tint" not produce a tinted grey); a plain ×2; HSV-space saturation. *Look:* runbook step 5; the observable is E-0003's Saturation 0 + Red 25 screenshot. *Found:* order confirmed, 1.75× refuted (L3, E-0046, E-0050). Shader does `rgb = lerp(L, rgb, key.w)` then `rgb = key.rgb * rgb` — sat before colour, luma-preserving, top gain 2 at panel 100. No 1.75 constant.

*Found (E-0326–0328; A-1.10 `0x9982fa4..2fc8`, `0x9983454/3470`; A-2.7 `0x9bcb130..160`, `0x9bcb738/754`):* The `0..2` limit is for a band input, **not** the effective saturation when Simple is active. `ConstrainKeys` visits Dark/Mid/Bright, not Simple. Round `Simple.sat−1` first, add it to each band without clipping, then difference the folded values. Legal mixed inputs `2000,2000,1000,0` have packed W `(3,−1,−1)`; PR #44 gives `(2,0,−1)` instead.

*Found (E-0334, E-0335):* A constant W other than 1 mixes channels even if all three keys are identical; equal bands do not guarantee independent whole-grade channel tables. Conversely a grey input has no chroma difference for W to act on. PR #44 fits saturation 15 from an identical grey pair and changes a held-out colour despite zero training error.

*Addendum (2026-11-26, E-0345):* a zone at Saturation 0 with the neutral Simple group gives `key.w = 0`, so the shader replaces the pixel with its luma and then still multiplies by `key.rgb`. A tinted grey does **not** become neutral; web ports must keep the tint multiply when the saturation lane is zero.

**H-7 · brightness is exposure, with a Shadows exception.** *Confirm:* a multiplicative gain, black at 0, straight above 50 to about 2.4×, and a different top (about 3.3) for the Shadows zone only. *Refute:* additive brightness, a saturating curve, one top for all four zones, or a different split point than 50. *Look:* runbook step 5. *Found:* partly refuted (L3, E-0046, E-0051): key gain `1 + bri` is 0–2× for every zone; the shader then runs the tone curve + `pow(1/2.2)`, which is what the 2.4/3.3 and `^1.56` fits were absorbing. No Shadows exception in the grade. The camera exposure is a separate multiplier again, computed on the CPU as `1 / (100 × 1.2 × s0 × s2² / s1)` on auto or `2^EV` on fixed EV via `Exp2` (all passing `max(·, 0.1)` and `ClampMatchOBAndFreeViewExposure`, E-0059, E-0187), so a preview that models only `1 + bri` cannot split the two.

*Update (2026-11-26):* exposure has three sources, applied after the key blend and before ACES (E-0208): GPU auto-exposure (CSAE) only when quality index > 4, the profile enables it and the device has compute (E-0217), which holds for 10 A-1 profiles and no BR style, night, DMZ or front-end profile (E-0223); a CPU auto-exposure that meters a light probe ahead of the camera with a one-frame lag and no easing (E-0226); or a fixed `2^EV`. Built-in style switches and share-code applies snap in one frame; only zone and range blends ease (E-0219).

**H-8 · Range handles and the empty default Highlights.** *Confirm:* band weights whose edges sit in linear light (equivalently the inverse-gamma display thresholds), with highlights taking only what shadows leave, so the default 1000/1500 range leaves the Highlights zone at zero. *Refute:* handles read in display space; independent band weights that can overlap; a non-zero Highlights weight on the default range. *Look:* runbook step 5, then step 6 for a mask or curve texture. *Found:* L3 confirmed in form (E-0045, E-0047, E-0050, E-0054). Shader weights are `saturate(L·x+y)` on Rec.709 of the linear pixel (not smoothstep, not display-space). Default mid→bright is `saturate(2L−2)`, so Highlights is zero for every un-bloomed LDR pixel (`L≤1`). In the Uber composite, bloom is added before the grade without clamping the sum to 1, so default-Range Highlights can fire when scene+bloom luma exceeds 1 (E-0071). Independent overlapping ramps (`1/(midMin − darkMax)` and `1/(brightMin − midMax)`, E-0186), with `key0 = W(dark)`, `key1Delta = W(mid) − W(dark)`, `key2Delta = W(bright) − W(mid)` across all 16 components (E-0176, E-0177, E-0184).

*Capture control (E-0458, L2):* under the inferred cyan source settings, removing the omitted Shadows tint changes no prediction above OFF `Y′ ≥ 170` (minimum recovered linear luma `0.28408`, above `midMin=0.15`). This rules out that particular source error, not exposure or drift. Do not retune `keyLerpData` from this pair.

*Update (2026-11-26):* `keyLerpData = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))` with `d, m0, m1, b0` the four Range keys (E-0212, E-0216). A share code or Customize Color reaches Uber only through `key0`, `key1Delta`, `key2Delta` and `keyLerpData` (E-0216). With `t1 = saturate(L·x+y)` and `t2` likewise, the key is `key0 + t1·key1Delta + t2·key2Delta = lerp(lerp(W(dark), W(mid), t1), W(bright), t2)`, a sequential lerp, convex because the `+0.01` repair keeps `t2 ≤ t1` (re-derived 2026-11-26 while reviewing Arena PR #140, whose "single barycentric blend" reading is wrong). The paired clamp `s1=max(R1/1000,s0+1e-6), h1=max(R3/1000,h0+1e-6)` in generator PR #44 `ff756ea` `packedKeys` is not the shipped repair: for `500,1000,600,700` shipped gives `(2.0,-1.0,100.0001,-101.0001)` and `w1-w2=+0.30` at `L=0.65`, while the paired version gives `(2.0,-1.0,10,-6)` and `w1-w2=-0.20` (midtones sign-flip, E-0371); the default Range is the negative control where both agree.

*Found (E-0329; A-1.10 `0x9982fe4/2ff0/3008`, A-2.7 `0x9bcb17c..214`; pinned PR #44 `packedKeys`):* The four repaired edges separate the two native ramps: once `t2>0`, `t1=1`. The companion accepts `600,700,200,300` but only guards the two widths. At linear luma `.4`, `t1−t2` (the Midtones coefficient) is `−1` there versus `0` with native repair. In a synthetic companion-only test, replacing just its ramp changes grey 193 from 4 to 148; an already-ordered control is unchanged. [Inputs and reproduction](COLOR_KEY_CHECKS.md).

*Found (E-0332, E-0336; pinned PR #44 `zoneStats` vs `paintGameGrade`):* At default Range the estimator bins encoded luma ≤1 and never measures Highlights. The painter bins inverse-transferred linear luma (first nonzero/full forward grey weights: 231/241). Even in the right domain the *target* can leave its source band: grey `241 → 223` moves from full to zero Highlights. [Matched controls](COLOR_FILTER_FOLLOWUPS.md).

*Precision check (E-0455):* Compute each offset as `-low / width`, not `-low * roundedSlope`. Both A-1 offset instructions are scalar divides (`0x9983258`, `0x9983268`). Reusing the slope changes the last bit for the `625..1000` pair. Both reference ports already use division; this is a regression check, not a change to the band shape or a measured pixel difference.

**H-10 · Unity SMH + LUT bake.** *Confirm:* Unity's stock Shadows/Midtones/Highlights adjustment and/or a Texture3D LUT bake. *Refute:* a custom grade with no LUT on the displayed path. *Found:* L3 refuted for the displayed path (E-0050): custom BCGS uniforms into Uber, no LUT sampler. Stock Unity SMH helpers exist but are not called from BCGS (E-0048). The grade and the tone map are written by one post-effect class (E-0055), so there is no hidden LUT stage between them that a preview would have to replicate.

*Addendum (2026-11-26, E-0342/E-0343):* the identity default is installed once from `GameEngine.SystemSetting.Init` (`bl 0x9962a00` at `0x66b3558`), whose tail block calls `SetDefaultBCGSParam`, `SetDefaultExposureParam`, `CODPostEffectProfile.get_Default`, `SetACESParam`, `OnePassUniformToggle` and `InitShaderKeywordMismatchTable` in that order. The second `SetDefaultBCGSParam` body (`0xb815560`, LookDevEnvConfig) has no prologue-validated caller; a web preview only needs the SceneSetting copy.

**H-12 · Master-temperature white balance.** *Confirm:* a Kelvin remap before CCT-to-RGB conversion that turns `masterTemperature` into a Rec.601-normalised white-point multiplier, equal to `1` at `6500 K`. *Found (partial, L3, E-0172, E-0173):* `WhiteBalanceToColorTemperature` piecewise remaps `[0..6500..15000] K` around `6500 K` (`(0..6500] -> 6500 + 8500*(6500-t)/6500`, `>6500 -> 6500*(1-(t-6500)/8500)`) before `CorrelatedColorTemperatureToRGB`; the managed CCT body is an indirect `blr x8` internal-call wrapper, so the native RGB curve remains open (#79).

**Screenshot-source qualification (L2, E-0337):** inverse ACES alone leaves any source grade in the recovered pixel. For a known neutral-graded source under ideal matched conditions, divide out its neutral white balance before applying the full target grade; otherwise neutral is applied twice. This does not generalize to an unknown source or clipped screenshot. Further synthetic counterexamples (E-0338–E-0340) show exposure/scene ambiguity, quantization loss and a zero-saturation many-to-one grade; these do not establish L4 fidelity.

**Screenshot-source qualification (L2, E-0349).** Inverting only ACES and gamma on a graded picture
returns `source_white_balance · scene`, not the scene, so a replacement grade fed that value applies
the neutral 6500 K term twice and evaluates `keyLerp` on the wrong luma. For a source whose grade is
known to be neutral at a known temperature (known exposure, no clipping or floor loss), divide the
source white-balance vector out first: neutral→neutral then becomes identity exactly, versus
`(1.8013, −1.1519, 0.9348)` display levels of error without the division. Dividing out the *wrong*
temperature does not help (9.3–15.6 levels for a 4500 K source, up to 69.8 for 11 000 K), so this is
not a general screenshot inverse and does not generalize to an unknown or non-neutral source.

*H-12 update (2026-11-26):* the native `CorrelatedColorTemperatureToRGB` is a piecewise rational fit; the shipped master temperatures give non-neutral white-balance vectors, and **6500 K is not neutral either** (E-0209), so a "neutral" share code is not an identity grade. E-0294 and E-0296 settle the downstream consequence: the Apex table in E-0047 / `docs/HOW_IT_WORKS.md` §3 was computed without the `ApplyMasterOnRuntimeData` white-balance multiply, so every published `key0` is low by `3.6 %` in red / high by `2.2 %` in green at 6500 K (`(1.0365,0.9778,1.0187)`, E-0209); the shipped Apex is `(1.178,1.140,0.899,0.980)` not `(1.137,1.166,0.883,0.980)`, and the neutral code is `(1.0365,0.9778,1.0187,1.0)`.

## 4. Check these first — the model's own weak spots

Ordered by how likely the code will disagree, from AFTER-MERGE §7's "Known gaps" and the fits above.

1. **The Highlights band with a moved handle.** With the highlights handle at about 490 the game tinted a narrow band of bright, not-quite-white pixels and left white alone; Filter Lab tints everything above the handle. This cannot be seen on the default range, so it is the cheapest place for the model to be wrong. A band that also *fades out* near white (a second smoothstep, or a weight driven by the tone-mapped value) would explain it.
2. **Zone darkening.** Fitted from red and cyan only. Any per-swatch table, or a different luminance term, supersedes `0.17 + 1.386(luma − 0.2126)` and the `^0.85`.
3. **The brightness curve below 50** (`^1.56`). Above 50 the straight line was forced by a real code; below it, the exponent is a fit to one point (Brightness 25 ≈ 0.34). Check whether the Shadows zone uses the same curve shape with only a different top.
4. **Tint weight and saturation top.** Both are two-point fits. A curve or LUT in the app beats either.
5. **Whether there is a LUT at all (H-10, Q-4).** *Found (L3, E-0050):* the displayed Uber path has no LUT sampler — the grade is pure arithmetic on four uniforms. A LUT elsewhere in the post stack is still possible but is not how Graphic Style's custom grade reaches the screen.
6. **Colour space details** the fit glosses over: 2.2 vs sRGB transfer, the `0.999` clamp, clamping negative light, and whether band weights use the original luma (Filter Lab does) or the value after earlier zones.
7. **Order of the four passes.** Filter Lab runs Simple last, at full weight, on top of the three bands. The screenshots so far can't tell "Simple last" apart from "Simple first" (both orders fit them about equally); the code will.

## 5. Observations that would tighten the model without the bundle (L1 only)

These are owner-run, one-setting screenshots like E-0003's, and they can only raise confidence at L1 — a fit is still a fit (AGENTS.md rule 8):

- Highlights handle moved to about 490, with a white patch and a bright-grey patch in frame: this is the only way to pin the band shape from outside.
- Tint 25 and 50 on **lime and blue** as well as red and cyan: the darkening formula currently has two data points.
- Brightness 80 and 90: separates a straight line above 50 from a saturating curve.
- Shadows Brightness 25: tests whether the `^1.56` below-50 shape is shared with the Shadows zone's 3.3 top.
- The Customize Color screen itself, captured: raw values next to slider positions would confirm §1's mappings (Q-5) without any code.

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

All of §6.1–6.3 is **L2 arithmetic on two documented models**: it says the two models disagree and where, not which one the game matches. The tone curve is **not** part of the disagreement — once the same display pixel is mapped in through the ACES inverse and out again, the neutral case is exact to 0.0, so replacing the Reinhard stretch with another fitted curve buys nothing (T-16 already moved the preview to ACES, which is sufficient). The remaining work for T-9's own acceptance criteria is the L4 step: same share code, documented quality tier and bloom state, screenshot comparison, with residual error reported separately for bright bloomed pixels and for non-Narkowicz profiles (E-0072).

Cheapest falsifier for §6.2 point 2: a look with a non-neutral Highlights group and a lowered highlight handle. If the preview is right once the band domain is fixed, bright-but-not-white regions shift; if the shipped game leaves them alone on bloom-free content, the band domain is wrong and this section needs revising.

## 7. What the public site actually paints (T-97)

The pinned model of §2 is not what a visitor sees. GitHub Pages deployment `8137596610` serves `refs/heads/main` at `48d28a9`; that build is the **legacy fit**, not the game-key painter on `research` (`87fc7d8`, generator PR #47). `main` still uses smoothstep zone weights on *display* luma, a Reinhard `toLight` (`x^2.2/(1−x^2.2)`) / `toDisplay` pair, a `satGain` that floors at zero, and `decode()` refuses a negative Simple saturation and Range above 1000 outright. §6.4's first two steps ("compose one key"; "band weights in scene-linear luma") are implemented on the branch and have never been deployed.

Scored with `scripts/webapp_parity.py` (pinned copies under git-ignored `workspace/webapp-pinned/`) against `scripts/grade_reference.py` on a 1,152-pixel grid:

| Case | deployed `main` | `research` |
| --- | --- | --- |
| neutral code (identity) | 100 % exact* | 100 % exact* |
| Simple tint 100 | mean \|e\| 2.7 codes | 0 |
| Midtones tint 100 | **57.2** | 0.5 |
| Highlights tint 100 | 43.0 | 0.01 |
| Simple sat −500 | `decode()` refuses the code | 1.7 |
| Range 3000/3500 | `decode()` refuses the code | accepts |

\* on pixels with a non-zero channel; a zero channel re-encodes to the tone curve's 1e-4 floor, 4/255.

On the seven registered owner pairs (E-0459) the same split costs 0.34 points of normalized-MAE similarity and 0.87 codes of MAE, and the deployed build loses a whole pair to the `−500` refusal. The exact-RGB ordering, however, **reverses**: the deployed fit wins or ties four of the six pairs both can paint, because saturated tints collapsing toward grey land on more identical bytes in a low-saturation crop. Two consequences for §6:

- Report exact pixels only next to the in-sample ceiling **and** a similarity score; the 96.7 %/31.5 % pair of numbers was already saying this.
- Do not read a number off the deployed page as this file's model. Until the branch ships, the "preview" in issue reports is the legacy fit.

T-97's own two questions land here too. Undoing the neutral white-balance gain before luma (E-0460) is worth ≤1.2 codes below the neutral white and differs only above it — it is the right patch, but it is not the bright-Midtones fix. A signed Simple saturation (E-0461) is worth 3.5–4.8 codes on footage and only the branch can draw it; note E-0456 showed the legacy `satGain` floor was **not** the mechanism, since the branch's packed key stays signed through `makeKey`/`foldSimple`.
