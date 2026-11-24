# Decoding the five Graphic Style presets into share codes

**Answer first, caveat second.** A-1 ships real per-style grades for its preset family, and every one of them can be expressed in the 22-integer share-code format — but **none of the presets is stored as a share code**, and the file that would say "preset *Realistic* = profile *03RH_*" was not readable, so the preset↔profile assignment below is a **name-prefix inference (L0)**, not a reading. The numbers, the conversion and the two things a code provably cannot carry are evidence-backed.

Sources: E-0104 (the profile family and the style toggles), E-0105 (`ColorKey` is six fields, 132 B per grade, ACES at +308), E-0106 (the shipped values), E-0107 (the encoder, verified against the owner-confirmed Apex code). Reproduction scripts are in `workspace/` and are not committed (rule 2).

---

## 1. What the game actually ships

| Asset (A-1.4, `scenes$map$br$br_desert4k#other.pak`) | White point (dark key float 0) | Look | Best-fit preset |
| --- | --- | --- | --- |
| `01BO_Post-EffectProfile` | 6200 K | cool cyan-blue shadows, +sat shadows | **Black Ops** |
| `01WZ_Post-EffectProfile` | 6800 K | warm, flattened, −sat shadows | **WarZone** |
| `02MW_Post-EffectProfile` | 6200 K | green-teal, lifted mids | **Modern Warfare** |
| `03RH_Post-EffectProfile` | 5800 K | soft cyan shadows, overall −sat | **Realistic** (prefix match only) |
| `4kBR_Post-EffectProfile_GreyColor` | 6200 K | `01BO_` keys with master sat 0.10 | BR greyscale helper |
| `01AW_Post-EffectProfile` | 7000 K | all keys neutral | **not** Advanced Warfare — see §8 |

The metadata names exactly five style toggles, `brGraphicStyle{BlackOps,ModernWarfare,Realistic,Soft,WarZone}Toggle`, and `GraphicStyleContainer` carries `MaxGraphicStyleCount` (E-0104). **Dynamic, Standard and Soft have no name-matched profile among these six**, so their rows cannot even be guessed from prefixes. Note also that the UI labels you listed (Dynamic, Realistic, Standard, WarZone, Soft) and the metadata's style vocabulary differ: the metadata's five are Black Ops, Modern Warfare, Realistic, Soft, WarZone (E-0018/E-0028 name the UI set).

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

Reading `01WZ_` as an example: WarZone = master hue 59° (warm, tint 0.15) +20 % brightness; shadows hue 247° (blue-violet) tint 0.18, −30 % brightness, sat 0.80; midtones hue 220° (blue) tint 0.24, +30 %, sat 0.80; highlights hue 97° (yellow-green) tint 0.08, +30 %.

If the intended use is Filter Lab previews, the neutral `01AW_` code is exactly the game's neutral default and is a safe baseline; the other five change the look.

## 5. What a share code cannot carry

Two fields in these assets have no counterpart in the 22 integers (E-0064's key list has no temperature or luma-range entry):

1. **`masterTemperature`** is the white point — 6200 K (`01BO_`, `02MW_`, `4kBR_`), 6800 K (`01WZ_`), 5800 K (`03RH_`), 7000 K (`01AW_`), 6500 K (`01AlchemyStars_`). It is a white-balance tint applied to the master on top of `1 + brightnessOffset`; a code carries only the brightness half, so the 5800–7000 K shift is lost on import.
2. **Each key's own luma range** (`minEffectiveLumaRange` / `maxEffectiveLumaRange`). These are what `keyLerp` is built from (E-0047). With `01WZ_`'s real ranges the dark→mid ramp spans 0.50–0.816, *not* the code's `-10…500/816…980`; a code therefore changes where the three bands sit, even when its group colours are right.

So the codes above are the closest a share code can come; a preview or an import will reproduce the hue/tint/brightness/saturation character of each preset but not its exact band placement or its 5800–7000 K white point.

## 6. Settling the one open thing (L0 → L1)

The preset↔profile link is not in a readable file. Settle it on the phone, in this order — **the first line is the money shot**. There is exactly one useful move on the Graphic Style screen, and it is *not* Customize Color.

### 6.1 Step 1: tap Share (one tap, closes it outright)

The screen's own type tree (E-0109) has `ShareBtn`, `ApplyCodeInput` and `ApplyBtn`, plus `GraphicStyleShareIndex` / `GraphicStyleApplyIndex` on `GraphicStyleContainer`. It has **no Copy button** — the `Copy*` view names in the metadata belong to loadout plans and sensitivity share codes, not to styles.

So: **Settings → Audio and Graphics → your mode tab → Graphic Style → select a preset → tap Share.** Two outcomes, both useful:

- **A code string appears** (22 ints, or anything `_`-joined). Screenshot it. That is the style's stored code, and §4 tells you which profile it matches — the link closes with no readout at all, including for **Dynamic** and **Standard**, which no prefix here covers.
- **Nothing readable appears** (a platform share sheet only, or a "plan" that needs a saved slot first). Then fall through to 6.2 — and note in the issue that Share is *plan*-scoped, not preset-scoped.

If Share needs a saved plan first, make one: `PlanIndex1–5` with an `EditBtnObj` per slot means you can copy a preset into a slot and share that.

### 6.2 Step 2: read Customize Color against this table

Select a preset, open **Customize Color**, and read four groups: Hue (swatch + slider), Tint, Brightness, Saturation. Compare with the predictions below — these are the shipped floats run back through the panel mapping (hue = swatch × 45° + slider, tint = chroma × 100, brightness = 50 + 50 × offset, saturation = 50 × sat). Group order assumed: master → Simple, dark → Shadows, middle → Midtones, bright → Highlights.

| Profile | Simple (H · T · B · S) | Shadows | Midtones | Highlights |
| --- | --- | --- | --- | --- |
| `01BO_` 6200 K | Red+0 · 0 · 55 · 50 | Cyan+67 · 23 · 58 · 57 | Lime+95 · 10 · 60 · 50 | Red+0 · 0 · 60 · 45 |
| `01WZ_` 6800 K | Orange+32 · 15 · 60 · 50 | Blue+48 · 18 · 35 · 40 | Cyan+89 · 24 · 65 · 40 | Lime+16 · 8 · 65 · 50 |
| `02MW_` 6200 K | Lime+7 · 8 · 45 · 50 | Cyan+10 · 19 · 65 · 45 | Lime+69 · 14 · 65 · 41 | Lime+56 · 16 · 60 · 45 |
| `03RH_` 5800 K | Red+0 · 0 · 50 · 47 | Cyan+76 · 13 · 67 · 50 | Lime+95 · 11 · 50 · 45 | Red+0 · 0 · 51 · 50 |
| `01AW_` 7000 K | neutral 50/50 everywhere | neutral | neutral | neutral |
| `4kBR_…_GreyColor` | Red+0 · 0 · 55 · **5** | = `01BO_` | = `01BO_` | = `01BO_` |
| `01AlchemyStars_` 6500 K | neutral 50/50 everywhere | neutral | neutral | neutral |

**`01BO_` and `03RH_` are the pair that will confuse you, so read the brightness column first.** Both have a neutral Simple group and cyan shadows at nearly the same hue; what separates them is the *shape* of the brightness column. `01BO_` climbs and stays up — 55 / 58 / 60 / 60 — while `03RH_` spikes once and drops back to neutral — 50 / **67** / 50 / 51. Second tiebreak, if the panel exposes it: master saturation, 50 for `01BO_` against 47 for `03RH_`. If both presets read the same on all four groups, that is the "no row matches" outcome, not a rounding error.

`01AW_` and `01AlchemyStars_` are all-neutral and differ only in luma ranges, which the panel does not show — so if you land on an all-neutral panel, the readout cannot tell them apart; that is not a failed test.

### 6.3 Step 3: paste a §4 code back in (this tests the codes, not the link)

`ApplyCodeInput` + `ApplyBtn` mean the game will take a 22-int code. Paste each §4 candidate in, apply, and read the resulting Customize Color panel. If the panel equals what §4 predicted, the decoder's mapping is confirmed against the game's own encoder; if it doesn't, §3's mapping is wrong and §4's codes need re-deriving. This is the only way to validate the codes, because **no preset ships as a code** (§4) — so there is nothing in the files to diff against.

### 6.4 What each outcome proves

| Outcome | Conclusion | What to record |
| --- | --- | --- |
| Share on a preset yields a code that matches a §4 row | **L1** — style→profile read off the running game | the code string + preset name |
| Customize Color matches exactly one §4 row | **L1** by readout | screenshot + preset name |
| Customize Color matches no row | the panel is not the profile (it is a copy-on-edit layer, or a different mapping) | the readouts anyway — that is a real negative result |
| All five presets read identical | presets are not per-profile at all | the five readouts |

### 6.5 Caveats that will otherwise fake a failure

- **Hue snaps to 45° swatches.** The panel can only say "swatch + slider %", so a raw hue of 214° *must* appear as Cyan + 76 %; a readout of "Cyan, a bit past halfway" is a match, not a miss. Swatch names are our labels for the eight 45° positions, not strings from the game.
- **Gamut, not angle.** `01WZ_` shadows sit at 0.991, 0.967, 1.000 — a hue of 246° with chroma 0.033 *of the master*. If the panel reports a much larger tint number, the panel is normalising differently and only the hue is comparable.
- **Only WarZone and Realistic name-match** across the three vocabularies (UI: Dynamic/Realistic/Standard/WarZone/Soft, E-0028; toggles: Black Ops/Modern Warfare/Realistic/Soft/WarZone, E-0018; profiles: BO/WZ/MW/RH/AW/grey). So **WarZone is the confidence probe** — if `01WZ_`'s warm-Simple / blue-Shadows / cyan-Mids pattern appears under WarZone, the mapping is right and the remaining presets can be labelled from the table. Dynamic and Standard can *only* be identified this way.
- **Soft has no candidate at all** unless it is `01AW_` or the grey helper; the grey helper is 90 % desaturated (`4kBR_` Simple sat 5), which would look obviously flat, so if Soft looks normal-saturated, Soft ≠ grey.

A screenshot of each readout closes it; issue #70 has the checklist.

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
