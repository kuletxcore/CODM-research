# Four colour-key checks for Filter Lab

What to change in the preview depends on **where** it diverges. These checks compare the global build's built-in colour-key path to Filter Lab [PR #44](https://github.com/kuletxcore/CODM-share-code-generator/pull/44) at `ff756eade785ccc22b3fbdfda553edda72ad1afb`. Garena is a second view of the wheel, fold and Range ordering only. The observed paths, addresses and confidence levels are in [Evidence.md, E-0324–E-0330](../Evidence.md#e-0328-the-filters-hdr-hsv-conversion-uses-ordinary-sector-permutations-and-rounds-each-interpolated-channel-with-a-fused-subtract).

| Question | What the control distinguishes | Porting decision |
| --- | --- | --- |
| **Which swatch is Hue 0?** (#176, E-0324/0325) | Both builds return red at full tint. PR #44 already agrees on all eight swatches. Changing only the index in the *old research script* changes Apex's final red delta from positive to negative, without touching temperature. | Keep the normal HSV wheel. For bit-sensitive saves, round `1 − S·x` once; e.g. H/T `1/140` gives green `0x3f5c6003`. The adjacent extra sectors wrap, not arbitrary imported hues. |
| **Where is saturation limited?** (#175, E-0326–0328) | A band's input limit is not a ceiling on the result of folding Simple into it. On legal inputs the folded W can be −1 or 3; the order is `f32(band + f32(simple − 1))`. | Keep input limits separate. Fold first, **do not clip the result**, then pack Dark, Mid−Dark and Bright−Mid. Simple is not one of the three receivers clamped by the built-in `ConstrainKeys`. |
| **Can Midtones have negative weight?** (#180, E-0329) | PR #44 accepts edges `600,700,200,300`. At linear luma `.4`, its ramps `(0,1)` give Midtones coefficient `0−1=−1`; the native four-edge repair gives `(0,0)`. | After the input clamps, walk the four edges from left to right; if a neighbour is **not strictly greater** than its predecessor, set it to `previous + .01f`. Use the repaired predecessor at the next comparison. Compute slopes last. Do not sort the edges or widen already-ordered narrow spans. |
| **Does saving an unchanged RGB key preserve the integers?** (#179, E-0330) | At V=1, `303,534 / 1,000,000` canonical H/T pairs change after **one** load → RGB → preference-save. Example: `(499,251) → (498,250)`. Hue 1000 and zero tint are separate aliases, not numeric drift. | Preserve raw fields the user didn't edit. `saveLoadedHueTint` in the research JS port predicts a preference save; it is **not** the implementation of Share. |

For repeated reload/save cycles, raw band RGB precision, default Highlights estimation and the whole-grade LUT counterexample, see the [six follow-up checks](COLOR_FILTER_FOLLOWUPS.md).

## Run the checks without game files

From the repo root:

```sh
python3 scripts/test_color_key_checks.py       # shared swatches, Apex, W, ramps, save witnesses
python3 scripts/color_key_roundtrip.py        # census including the two alias populations
node tools/webapp/grade.test.mjs              # research port; independent full canonical census
```

Apex input (E-0040), not a fitted hue: `0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000`. The original E-0047 `key0.rgb = (1.137,1.166,.883)` is the **identity-WB** control. At 6500 K it is `(1.178,1.140,.899)`. Both have negative `key2Delta.r`; Range positions don't determine that sign.

### Check the actual companion, not a copy of its formulas

This optional check needs Node with built-in TypeScript stripping and `import.meta.main` (tested on 26.13.1). Save only the companion's **public source** in the ignored workspace. No write to the companion repo, client, or browser is involved:

```sh
mkdir -p workspace/web44
rev=ff756eade785ccc22b3fbdfda553edda72ad1afb
gh api "repos/kuletxcore/CODM-share-code-generator/contents/src/lib/codm.ts?ref=$rev" \
  --jq .content | base64 -d > workspace/web44/codm.ts
node tools/webapp/compare-filterlab.mjs
```

The probe verifies the source SHA-256 before importing it. It runs `decode`, builds a live plan and paints the same synthetic byte pixel twice. Only the three packed W lanes **or** only the four Range coefficients differ. The input inverse, WB convention, exposure, tone curve, and output quantization are those of that one companion revision in both runs. The following are **companion CPU outputs, not measured game pixels**:

| Raw fields changed from default | Input RGB byte | Stock PR #44 | Same pipeline, corrected uniforms |
| --- | --- | --- | --- |
| Saturation (Simple, Dark, Mid, Bright) = `2000,2000,1000,0` | `160,145,130` | `170,142,107` | `174,141,97` |
| Saturation = `1000,0,1000,2000` (control) | `160,145,130` | `156,146,137` | `156,146,137` |
| Range = `600,700,200,300` | grey `193` | `4` | `148` |
| Range = `600,700,710,720` (ordered control) | grey `193` | `148` | `148` |
| Range = `30,300,1000,1500` (default control) | grey `193` | `213` | `213` |

All three Range rows use Dark/Mid/Bright brightness `−500,+500,−500`, all saturations neutral. The exact crossed code is in E-0329. Identical keys would hide a Range error at the pixel output. Full input fixtures: [`tools/webapp/color-key-cases.json`](../tools/webapp/color-key-cases.json).

## Re-read the code evidence privately (optional)

Run `scripts/assemble_apk.sh` and `scripts/assemble_apk_a2.sh` **without packs**. With Capstone 5.0.9 installed in a workspace venv, use `python scripts/inspect_color_key_windows.py A-1 wheel` (or `fold`, `range`, `save`); for comparison use `A-2 wheel`, `fold` or `range`. This reader checks the library member hash and reads just the named colour windows. Keep disassembly local to `workspace/`; do not copy dumps into issues. The census is for an unchanged loaded A-1 key, not callbacks, repeated edits, or a sample of player codes. None of these checks supplies L4 validation.
