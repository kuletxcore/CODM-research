# Decoding the five Graphic Style presets into share codes

**Answer first, caveat second.** A-1 ships real per-style grades for its preset family, and every one of them can be expressed in the 22-integer share-code format — but **none of the presets is stored as a share code, and since 2026-11-24 we know presets cannot be exported at all**: only the five Custom slots carry Share/Apply, and the live game's preset names do not exist in the A-1 files (E-0111). The numbers, the conversion and the two things a code provably cannot carry are evidence-backed; the **preset↔profile assignment is not**, and §6 explains why it now has to be settled behaviourally rather than by name (E-0112).

Sources: E-0104 (the profile family and the style toggles), E-0105 (`ColorKey` is six fields, 132 B per grade, ACES at +308), E-0106 (the shipped values), E-0107 (the encoder, verified against the owner-confirmed Apex code). Reproduction scripts are in `workspace/` and are not committed (rule 2).

---

## 1. What the game actually ships

| Asset (A-1.4, `scenes$map$br$br_desert4k#other.pak`) | White point (dark key float 0) | Look | Name-prefix guess (**not** a reading — see E-0111) |
| --- | --- | --- | --- |
| `01BO_Post-EffectProfile` | 6200 K | cool cyan-blue shadows, +sat shadows | **Black Ops** |
| `01WZ_Post-EffectProfile` | 6800 K | warm, flattened, −sat shadows | **WarZone** |
| `02MW_Post-EffectProfile` | 6200 K | green-teal, lifted mids | **Modern Warfare** |
| `03RH_Post-EffectProfile` | 5800 K | soft cyan shadows, overall −sat | **Realistic** (prefix match only) |
| `4kBR_Post-EffectProfile_GreyColor` | 6200 K | `01BO_` keys with master sat 0.10 | BR greyscale helper |
| `01AW_Post-EffectProfile` | 7000 K | all keys neutral | **not** Advanced Warfare — see §8 |

The 1.0.60 metadata names five style toggles, `brGraphicStyle{BlackOps,ModernWarfare,Realistic,Soft,WarZone}Toggle`, and `GraphicStyleContainer` carries `MaxGraphicStyleCount` (E-0104) — but its **enum has only four styles**, `Realistic, BlackOps, ModernWarfare, WarZone`, with no `Soft` (E-0111). So the "Best-fit preset" column above is a **name convenience, not a finding**, and it is now known to be the wrong vocabulary for the live game: the current build's screens use `Dynamic`, `Realistic`, `STANDARD\VERDANSK CLASSIC`, `Nostalgia` and `Custom 1..5` (BR) or `DEFAULT` and `Custom 1..5` (MP), and **none of those names except Realistic exists in the files at all**. Dynamic, Standard, VERDANSK, Nostalgia and Soft therefore cannot be matched from A-1 by name, and §6 is the only remaining route.

## 2. Every shipped field, for the record

Per key: `tintColor (r,g,b)`, `brightnessOffset`, `saturation`, `luma range (min–max)`. `masterTemperature` is a separate **Kelvin-valued** float between the master key and the dark key; the `1.6` just before it is the master key's own `maxEffectiveLumaRange`.

```
01BO_   master (1.000,1.000,1.000) +0.10 sat1.00 rng 0.00-1.60   masterTemperature 6200 K
        dark   (0.767,0.883,1.000) +0.15 sat1.15 rng 0.000-0.100
        middle (0.900,1.000,0.921) +0.20 sat1.00 rng 0.300-0.400
        bright (1.000,1.000,1.000) +0.20 sat0.90 rng 0.900-1.000
01WZ_   master (1.000,0.998,0.850) +0.20 sat1.00 rng 0.00-1.60   masterTemperature 6800 K
        dark   (0.991,0.967,1.000) -0.30 sat0.80 rng 0.000--0.010
        middle (0.899,0.990,1.000) +0.30 sat0.80 rng 0.500-0.816
        bright (0.955,1.000,0.787) +0.30 sat1.00 rng 0.980-1.000
02MW_   master (0.953,1.000,0.915) -0.10 sat1.00 rng 0.00-1.60   masterTemperature 6200 K
        dark   (0.784,1.000,0.928) +0.30 sat0.90 rng 0.000-0.123
        middle (0.824,1.000,0.793) +0.30 sat0.82 rng 0.322-0.662
        bright (0.811,1.000,0.767) +0.20 sat0.90 rng 0.819-1.000
03RH_   master (1.000,1.000,1.000) +0.00 sat0.95 rng 0.00-1.60   masterTemperature 5800 K
        dark   (0.866,0.923,1.000) +0.35 sat1.00 rng 0.000-0.100
        middle (0.894,1.000,0.916) +0.00 sat0.90 rng 0.300-0.400
        bright (1.000,1.000,1.000) +0.019 sat1.00 rng 0.900-1.000
4kBR_   master (1.000,1.000,1.000) +0.10 sat0.10 rng 0.00-1.60   masterTemperature 6200 K
        dark/middle/bright identical to 01BO_
01AW_   all four keys (1,1,1) sat 1.00; mids rng 0.500-0.816, brights 0.980-1.000   masterTemperature 7000 K
```

All six store the same ACES block: `a,b,c,d = 17.9285, 0.214285, 17.3571, 4.21428` (= Narkowicz ÷ 0.14, E-0089) and `whitePoint = 50.0`.

## 3. The conversion (verified, then applied)

`workspace/encode.py` turns 22 ints into the four uniforms exactly as E-0044–E-0047 describe, and on the owner-confirmed Apex code it reproduces all four documented vectors to the printed decimal:

```
key0      (1.137, 1.166, 0.883, 0.980)   key1Delta (0.254, 0.141, -0.042, 0.040)
key2Delta (-0.159, -0.068, 0.238, -0.020) keyLerp   (3.704, -0.111, 2.000, -2.000)
```

Going the other way: a key's *hue and tint* are read from `zone.tintColor ÷ master.tintColor` (HSV), `bri` and `sat` straight from the floats. The results land on the 8-swatch grid to within 0.003 in RGB, which is a good sign that these integers are what the game's authors authored against.

## 4. Candidate codes

Field order (E-0064): `ProfileIdx _ profileValue _ Range0..3 _ Master0..3 _ Dark0..3 _ Middle0..3 _ Bright0..3`.
Range is mapped here as `(dark.max, mid.min, mid.max, bright.min) × 1000`, which is the closest legible reading of the profile's own luma ranges; the shipped values are *not* on the panel's "falloff = handle + 100" pattern, so treat the Range numbers as estimates and the group numbers as decodes.

```
01BO_  →  0_1_100_300_400_900_0_0_100_1000_584_233_150_1150_369_100_200_1000_0_0_200_900
01WZ_  →  0_1_-10_500_816_980_165_150_200_1000_685_176_-300_800_611_235_300_800_270_76_300_1000
02MW_  →  0_1_123_322_662_819_259_85_-100_1000_512_190_300_900_336_135_300_820_320_162_200_900
03RH_  →  0_1_100_300_400_900_0_0_0_950_595_134_350_1000_369_106_0_900_0_0_19_1000
4kBR_  →  0_1_100_300_400_900_0_0_100_100_584_233_150_1150_369_100_200_1000_0_0_200_900
01AW_  →  0_1_0_500_816_980_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
```

Reading `01WZ_` as an example: master hue 59° (warm, tint 0.15) +20 % brightness; shadows hue 247° (blue-violet) tint 0.18, −30 % brightness, sat 0.80; midtones hue 220° (blue) tint 0.24, +30 %, sat 0.80; highlights hue 97° (yellow-green) tint 0.08, +30 %.

**The Range numbers in these codes are the weakest part of them, and nobody has successfully read the bar yet.** Two attempts to measure pasted `01WZ_` and `02MW_` off screenshots gave contradictory answers and have been retracted (E-0113). What is clear: the shadow handle does **not** sit where `Range0` says it should (500 and 322 respectively), and on the game's own **BR `DEFAULT`** panel — the one clean, unobstructed bar — the handles sit at about **11 % and 86 %** of the travel, not at the ends, where the neutral code's `30 / 1500` would put them (E-0114). Two possibilities and no evidence to choose between them: the code's Range is not the panel's Range, or the panel's bar is not a 0–1500 scale. Treat Range as **carried, not decoded**; the four group quadruples are correct and verified on every slider. E-0110 explains what the profile's band bounds do: the quartet is a set of four ramp boundaries where a key whose bounds are equal-or-inverted is a **disabled band**, and the shipped profiles mix the two conventions (e.g. `02MW_`'s `0.123` dark max against `0.662` mid max is a genuine gap, while `01AW_`'s `0.000` dark max is a switched-off band). Treat Range as "approximately where the bands sit" and the four group quadruples as decodes. The two live reference codes in §6.3 are the calibration point: `30/300/1000/1500` is the neutral ladder, `50/300/...` is MP's.

If the intended use is Filter Lab previews, the neutral `01AW_` code is exactly the game's neutral default and is a safe baseline; the other five change the look.

## 5. What a share code cannot carry

Two fields in these assets have no counterpart in the 22 integers (E-0064's key list has no temperature or luma-range entry):

1. **`masterTemperature`** is the white point — 6200 K (`01BO_`, `02MW_`, `4kBR_`), 6800 K (`01WZ_`), 5800 K (`03RH_`), 7000 K (`01AW_`), 6500 K (`01AlchemyStars_`). It is a white-balance tint applied to the master on top of `1 + brightnessOffset`; a code carries only the brightness half, so the 5800–7000 K shift is lost on import.
2. **Each key's own luma range** (`minEffectiveLumaRange` / `maxEffectiveLumaRange`). These are what `keyLerp` is built from (E-0047). With `01WZ_`'s real ranges the dark→mid ramp spans 0.50–0.816, *not* the code's `-10…500/816…980`; a code therefore changes where the three bands sit, even when its group colours are right.

So the codes above are the closest a share code can come; a preview or an import will reproduce the hue/tint/brightness/saturation character of each preset but not its exact band placement or its 5800–7000 K white point.

## 6. Settling the one open thing (L0 → L1)

**Status: re-scoped on 2026-11-24 by in-game evidence (E-0110 to E-0112).** Two things changed the plan:

1. **Presets cannot be exported.** The screen's type tree gives five preset toggles with **no** edit or disable control, and `Custom1..5` as the only slots that carry `Share`/`Apply` (E-0111). A preset is baked; there is no Copy/Share entry point on it, which matches the in-game behaviour (the `COPY` at the bottom of the screen belongs to a Custom slot). So the previous "tap Share on a preset" step is dead — only a Custom slot produces a code.
2. **The preset names in the live game are not in the files.** The live BR list reads `Dynamic`, `Realistic`, `STANDARD\VERDANSK CLASSIC`, `Nostalgia`, Custom 1–5 — and `Nostalgia` has **zero** hits in the 1.0.60 metadata and in the 2.4 GB decoded Main stream, `Dynamic` has 117 literal hits none of them style-related, and `VERDANSK CLASSIC` has no style string either. Meanwhile the build's own enum has four styles — `Realistic, BlackOps, ModernWarfare, WarZone`, no `Soft` (E-0111). The live build is ahead of A-1, so no name→profile mapping can be settled from A-1 by name.

What is left is behavioural: **stack the shipped grades on top of a Custom slot and look at them**. That is a five-minute test and it is decisive.

### 6.1 The test (it inverts §4's direction)

A Custom slot accepts a pasted code (`ApplyCodeInput` + `ApplyBtn`), and a code made from a shipped profile **does** land on the panel — that is confirmed against three in-game codes now (E-0107, E-0110). So:

1. Open **Customize Color** from **MP mode** (this is `DEFAULT` for MP; the BR default differs by one brightness integer and 20 in a Range handle, E-0110).
2. Paste each §4 candidate one at a time through **Import**, apply, and screenshot the same view of the same map.
3. Keep the five preset screenshots from step 0 (the same map, same spot): those are the targets.
4. A candidate whose screenshot is indistinguishable from a preset names that preset — **not** because the names matched, but because the pixels did. This is the only route left, and it also validates §3's mapping at the same time.

Caveat that will waste your time: **a code drops the white point and the band edges** (§5), so a match will be close but never bit-exact — expect the candidate to be slightly cooler or warmer. Compare shadows/midtones colour and the brightness ladder, not the overall cast.

### 6.2 What the panel itself is worth (and is not)

The on-screen lists are **per mode and different from each other**: MP shows `DEFAULT` + `CUSTOM 1..5` with no style names at all, BR shows `Dynamic / Realistic / STANDARD\VERDANSK CLASSIC / Nostalgia / Custom 1..5`, and DMZ: Recon shows `Dynamic / Nostalgia / Custom 1..5` with `SHARE` and `IMPORT` rows under it. Nothing in the 1.0.60 enum can express a per-mode preset list (four styles, no mode, no such names, E-0111) — so A-1 **predates** the current style set, and the mode-specific lists are the strongest single argument for that.

The two mode panels are also **structurally** different, which matters for any instructions written from one of them (E-0115):

| | MP | BR |
| --- | --- | --- |
| Settings row | `MP MODEGRAPHIC STYLE` | `BR MODE GRAPHIC STYLE`, with `COPY` / `DEFAULT` buttons |
| Panel header | — | `Config #1` dropdown |
| Custom slots inside | none visible | `Preset #1` … `Preset #5` + `ADVANCED »` |

That `Preset #1..#5` row is the first direct UI-to-struct match found for the Custom slots: `SettingsSystemGraphicBrGraphicStyleArea` has exactly five `PlanIndex` fields (E-0104). It also means "the five shareable Custom slots" is a **BR** statement — do not carry it to MP without checking.

Customize Color is still readable and still useful as a *description* of a Custom slot; the predicted panel values for the shipped profiles are the table below. What it cannot do is rank presets, because a preset has no editable readout to open — the `GO` on `CUSTOMIZE COLOR` opens the editor for the **current slot**, not for a preset.

| Profile | Simple (= master) | Shadows | Midtones | Highlights |
| --- | --- | --- | --- | --- |
| `01BO_` 6200 K | Red+0 · 0 · 55 · 50 | Cyan+67 · 23 · 58 · 58 | Lime+95 · 10 · 60 · 50 | Red+0 · 0 · 60 · 45 |
| `01WZ_` 6800 K | Orange+32 · 15 · 60 · 50 | Blue+48 · 18 · 35 · 40 | Cyan+89 · 24 · 65 · 40 | Lime+16 · 8 · 65 · 50 |
| `02MW_` 6200 K | Lime+7 · 8 · 45 · 50 | Cyan+10 · 19 · 65 · 45 | Lime+69 · 14 · 65 · 41 | Lime+56 · 16 · 60 · 45 |
| `03RH_` 5800 K | Red+0 · 0 · 50 · 48 | Cyan+76 · 13 · 68 · 50 | Lime+95 · 11 · 50 · 45 | Red+0 · 0 · 51 · 50 |
| `4kBR_` (grey) | Red+0 · 0 · 55 · 5 | Cyan+67 · 23 · 58 · 58 | Lime+95 · 10 · 60 · 50 | Red+0 · 0 · 60 · 45 |
| `01AW_` 7000 K | neutral 50/50 everywhere | neutral | neutral | neutral |
| `01AlchemyStars_` | neutral 50/50 everywhere | neutral | neutral | neutral |

Column order is the **panel's**: HUE · TINT · SATURATION · BRIGHTNESS, which is *not* the code's quadruple order (hue, tint, **brightness**, saturation). The first version of this table had brightness and saturation swapped; it is regenerated from the codes and is now the order the game displays (E-0113). Swatch labels come from `deg = int/1000×360`, `swatch = ⌊deg/45⌋`, `slider % = (deg − 45·swatch)/0.45`, called at the swatch's **centre**, which is why `02MW_`'s shadows read "Cyan+10" for a raw hue of 512 that the code calls `Cyan+12`.

**`01BO_` and `03RH_` are the confusable pair**: same shadows hue, different brightness *shape* — `01BO_` climbs and stays up (55 / 58 / 60 / 60), `03RH_` spikes once and drops back (50 / **67** / 50 / 51). Second tiebreak, master saturation 50 vs 47.

### 6.3 Reference codes (in-game, verified)

These two are real, pasted from the live build, and they decode cleanly through `workspace/encode.py` (E-0110):

```
MP default   0_1_50_300_1000_1500_0_24_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
BR default   0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
```

The MP one differs from the neutral code by a **single integer**: master brightness `+24` → panel Brightness **51.2**, not 50. That is one panel point. So the widely-reported "BR is warmer/darker than MP" impression is **not** in these defaults — if the two modes differ on screen for the same preset, it is the preset or the scene, not the default code.

Note what the neutral code's Range quartet matches in the files: `30/300/1000/1500` reproduces `ScenesRoot_YGX_EventMinigame_Post-EffectProfile` exactly, and that profile is 6500 K, fully neutral, with exposure 2.8 and a **`0.816 → 0.980` gap** between its mid and bright bands. That gap is a real visible discontinuity which no share code can express (§5) — so the shipped neutral ladder is the closest a code can come to the game's own neutral, not an exact copy of it.

### 6.4 What each outcome proves

| Outcome | Conclusion | What to record |
| --- | --- | --- |
| One candidate code visually matches one preset | **L1** — style↔profile settled behaviourally | the code + the preset name + the two screenshots |
| Two candidates both match | the presets are not per-profile (or the code drops too much, §5) | which two, and what differs |
| No candidate matches | the live presets use grades that are not in A-1 at all | the five screenshots — a real negative result, and evidence the build moved |
| All five presets look identical | the presets are cosmetic labels over one grade | the five screenshots |

### 6.5 Caveats that will otherwise fake a failure

- **Hue snaps to 45° swatches.** The panel can only say "swatch + slider %", so a raw hue of 214° *must* appear as Cyan + 76 %. Swatch names are our labels, not strings from the game.
- **`01AW_` and `01AlchemyStars_` are all-neutral** and separable only by exposure and band edges, neither of which the panel shows. Two neutral panels are not a failed test.
- **A code cannot carry `masterTemperature` or a band edge** (§5), so a match is never bit-exact.
- **The old three-vocabulary table is obsolete.** UI names (Dynamic/Realistic/Standard/WarZone/Soft), the 1.0.60 toggle names (Black Ops/Modern Warfare/Realistic/Soft/WarZone) and the asset prefixes (BO/WZ/MW/RH/AW/grey) only coincided on WarZone and Realistic, and E-0111 shows the first two vocabularies are from different builds. Do not rank-match names.

Issue #70 has the checklist.

## 7. What was NOT done, and why

- **No decoding of the format-18 object table** that would carry the literal style→profile PPtr list: the bodies are reached with a non-zero phase and the object table did not parse cleanly. Recorded as "present but not read" rather than forced.
- **No reopening of the per-instruction code transform** (E-0075) beyond the colour-filter methods already covered by the owner's clause: I mapped the methods (`BCGSColorGradingSetting.ApplyMasterOnRuntimeData` `0x998337c`, `CalculateShaderUniformData` `0x9983504`, `ConstrainKeys` `0x9982f88`; `GraphicStyleContainer.cctor` `0xa8ec410`) and confirmed the bodies sit on mixed pages, then stopped rather than build a de-transform. The template-XOR rule in E-0061 decodes a page wholesale; these bodies are mixed at instruction granularity (E-0075), so a page XOR corrupts the readable words — which is why the one attempt produced no output.
- **No patching, no modified client, nothing run from the game.** Every step was static, in `workspace/`.

## See also

- [Evidence.md](../Evidence.md) — E-0104 to E-0107 (this work), E-0044 to E-0047 (the encoder), E-0087/E-0093 (field identity)
- [HOW_IT_WORKS.md](HOW_IT_WORKS.md) — the code→uniforms→pixels chain these numbers feed
- [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) §3 — the model the codes should be tested against

---

## 8. The collab variants: what actually exists (and the Advanced Warfare trap)

**Short answer.** In A-1 there is exactly **one** collab *grade* profile — `01AlchemyStars_Post-EffectProfile` — and it is a **near-neutral** grade (6500 K, all four keys `(1,1,1)`, saturation 1.00), i.e. it is not a colour filter at all. Everything else that looks like a collab is **content, not a grade**: HUD skins, kill-feed icons, weapon camos, a BR terrain variant. And **`01AW_` is not Advanced Warfare.** Nothing in the files supports that, and one number argues against it.

### 8.1 The six prefix families, with evidence

| Asset prefix | What it is | Evidence in A-1.4 |
| --- | --- | --- |
| `01AW_` | a **neutral** grade; `AW` unprefixed by `01`/`02`/`03` like the others | profile at `0x121263b5`, all keys `(1,1,1)`, 7000 K |
| `01AlchemyStars_` | **the one collab grade**, near-neutral | `BR_4K_AlchemyStars_Flyragon` material at `0xa2917a0`, `P_BR_4K_AlchemyStars_Flyragon` at `0x1d023532`, plus this profile |
| `01BO_` / `01WZ_` / `02MW_` / `03RH_` | the numbered style family (Black Ops, WarZone, Modern Warfare, "RH") | E-0104, E-0106 |
| `4kBR_…_GreyColor` | BR greyscale helper (not a collab) | E-0106 |

Check `01AW_` against the Advanced Warfare hypothesis: an AW-themed style would very plausibly be the blue one, and the blue profile in this family is **`01BO_` (6200 K, cyan-blue shadows)**; `01AW_` is neutral-neutral with no tint. So the neutral reading fits, AW does not. The five UI styles you listed (Dynamic, Realistic, Standard, WarZone, Soft) plus the metadata's five toggles (Black Ops, Modern Warfare, Realistic, Soft, WarZone) still have **no** readable profile link (E-0104), so `01AW_` cannot be assigned to Dynamic or Standard either.

### 8.2 IP collabs in the app: content, not grade

The collab identity is **data**, carried by a generic IP-collab subsystem — the metadata names `IPCollabSpName`, `IPCollabTitleLOC`, `IPCollabCdnPath`, `IsIPCollabed`, `CDropSeasonResourceConfig`, `IPCollabBannerItemView` / `IPCollabController`. That is a framework (`*_CollabBanner_*`, `*_IPCollab_*`) that takes an IP name and assets at runtime; it has no per-collab group values to read.

What the 2.4 GB Main stream actually contains per brand, at **name level only** (these are asset names, so they prove presence, not behaviour):

| Brand found | Hits | What the hits are |
| --- | --- | --- |
| **Alchemy Stars** | 6 | the near-neutral grade above + `BR_4K_AlchemyStars_Flyragon` material/mesh |
| Persona | 6 | **false positives** — `PersonalShow`, `PersonalInfoHighlightsView…`; not Persona 5 |
| Street Fighter | 2 | HUD skins: `BRStartGameHUD_StreetFighter`, `BREventNoticeHUD_StreetFighter` |
| Gundam | 6 | `Sprite_SkillBg`, `VFW_Hall_Base_Icon_Gundam` |
| Fallout | 6 | `Hall_Luckydraw_Icon_Fallout_Spear`, `GoliathGlassItem_BRFallout` |
| Terminator | 6 | `DZD_LotterySystem_Icon_Terminator2` |
| Overwatch | 6 | `KillStreaks_OverwatchHelo_*` (a killstreak vehicle, not the game licence) |
| Cyberpunk | 2 | **weapon camo names** — `HBRa3_Cyberpunk`, CR56 variant |
| "Vanguard" | 2 | `MP_HUD_RougeBrawl_Icon_EternalVanguard` — an ability, **not** COD: Vanguard |
| Sledgehammer | 1 | `ICON_SDSskill_005_ZM_Sledgehammer` — a melee ability icon, not the studio |
| Chainsaw / Rambo | few | `KACChainsaw` weapon, `KNIFE_Rambo` / `Shovel_1` kill icons — weapon-series items |
| **Honkai Impact 3rd** | **0** | absent from every A-1.4 name scan |
| Advanced Warfare | 0 | no string, in any split |

### 8.3 Can we get their colour profiles? (your "o algo[rithm]" ask)

- **Per-collab grades: only one exists**, and it is neutral, so there is nothing to extract. If a future patch ships a *graded* collab style, the decoder in E-0105/E-0106 finds it automatically: search the decoded Main stream for `…Post-EffectProfile`, read 132 B + ACES at +308 B, then run §3's encoder.
- **Per-collab colour that *is* real** is not in the grade at all. The `BR_4K_AlchemyStars_*` names are **materials** (`_DYNAMIC_EMISSION`, `_BentNormalMap`, `custom_SHC` keyword blocks) — i.e. the collab look is a material/shader variant in the scene, not a 22-int filter. Reading those would be a different task (material property values, not BCGS) and should be its own issue.
- **The algorithm you already have** is general: for any `CODPostEffectProfile` name, `hue = HSV(zone.tintColor ÷ master.tintColor)`, `tint = chroma`, `bri`/`sat` straight from floats, ranges re-mapped, and `docs/PRESET_CODES.md` §3–4 turns that into a share code. That is exactly how `01AlchemyStars_` resolved to the neutral code `0_1_50_300_1000_1500_0_0_0_1000` ×4 groups.

### 8.4 One more real find: per-event scene variants *do* exist

The BR desert map ships event-specific `SceneInfo` variants — `BuildPlayer-BR_Desert4K_Light_{AlchemyStars, Carnival_CN, CodeTA, CodmKG, SevenDay, Foggy, GW, dusk, SkiResort, Sandstorm, Fortress, Urban, Night}`. Each carries its own `graphicStyles` array (`BuildPlayer-BR_Desert4K_Light_AlchemyStars` has the `graphicStyles` type tree at node offset `0x175d8`-region and a `SceneInfo` object). **So a BR match in an event playlist may run a different profile than the same map in a normal playlist** — that is a live question for Q-6 that nobody has tested, and it is cheap to test with the same per-preset readout as §6.
