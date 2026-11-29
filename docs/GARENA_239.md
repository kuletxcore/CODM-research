# #239 · Score the four Garena screenshots without uploading them

**For the intended corrected pair see [the owner’s 00:08 results](GARENA_239_ACTUAL.md).** The [two-file scorer](GARENA_239_CORRECTED.md) uses the corrected codes. This four-file v1 guide is for reproducing the first run only; its settings and time labels are fixed. The owner [posted both codes and four attachments](https://github.com/kuletxcore/CODM-research/issues/239#issuecomment-7256123645) and confirmed this order in Arena:

| Capture | Local time in filename | Look actually live (owner report) |
|---|---|---|
| A0 | 20:48:50 | Base · second code |
| A1 | 20:48:57 | Base · repeat, reference frame |
| B | 20:49:05 | Red Midtones · first code |
| A2 | 20:49:22 | Base · return |

**[Owner’s measured results →](GARENA_239_RESULTS.md)** The local run identified all four selected files as JPEG, 2644×1208. On the 503,025-pixel crop, draft #47 has MAE 7.461 but only 7,776 exact triplets; the bright error persists after excluding endpoints. This is **Garena**, not a new Global measurement. The sandbox audited the owner’s numeric report, not the four private image bodies. The installed patch, exposure and original capture pipeline are not inferred. No need to run the same crop again.

## On the phone or computer holding the files

1. Download **`Garena-239-offline.html`** from the Arena handoff (or extract it from the private PR's `Garena-239-offline` Actions artifact). **Open the downloaded file in a browser**, not a source-code preview. It works offline. It contains both pinned public painters, no photos, and no remote dependencies.
2. Choose the four originals together. The check assigns the times above by filename; if renamed, use the four labelled pickers. On A1, drag over a fixed piece of the scene with some texture, darks and an unclipped bright patch. Avoid HUD, crosshair, labels and moving objects. Numeric rectangle entry is also available. Don't resize any image.
3. Select **Compare frames**, then **Copy numeric report** (or **Save JSON**). Post just the report on [#239](https://github.com/kuletxcore/CODM-research/issues/239). It contains codes, dimensions, crop, checksums if available, alignment and aggregate counts/errors. **No image, pixel sample, filename or upload.** JPEG originals are usable for a comparison; converting them to PNG wouldn't make the capture lossless.

## What is being tested

The two exports differ in **four** zero-based fields, taking the second as the source: `3: 300→150`, `5: 1500→1100` (Range), `11: 0→9` (Shadows tint), `15: 0→996` (red Midtones tint). Simple tint is `24` in both, not reset. In the #47 packed keys, the base's two deltas are exactly zero, its saturation is one and every band has RGB gain `(1.03649294, 0.95432162, 0.99420744)`. The base Range therefore does not affect its pixels in this model. The target's bands differ, so use the **target's** ramps as posted. This is not a controlled observation of a single slider.

The tool calls the actual public `main` (`48d28a9`) and draft #47 (`87fc7d8`) `decode` / `applyGrade` on the same A1 crop. A third **model**, not a deployed painter, divides the inverse-transferred A1 channels by the **posted base** gain, evaluates luma/ramp weights, multiplies by the absolute target gain, then applies the target exposure (one) and output transfer. This is valid for the model's positive constant-gain base and unit saturation here; it cannot recover clipped light or unknown exposure.

Synthetic byte control: for `(96,115,134)` the three predictions are `(45,1,2)`, `(59,46,56)`, `(57,42,52)` respectively. The last agrees with `calibrate_footage.predict(pixel, red, base)`. To test whether the extra fields matter **in the model**, set `one = base.copy(); one[15] = red[15]`. `predict(pixel, one, base)` instead gives `(82,91,109)`. Over the 256 input greys the one-field and posted targets disagree on 137 triplets. This counterfactual was not a third live code, and none of these colours were sampled from the uploads.

### Read the numeric report

- `A1_minus_A0`, `A2_minus_A1`: unchanged-look repeat and return controls. `A1_minus_B_unchanged` is the no-change prediction. The three painter/model rows are **prediction minus B**. Use signed channel bias, MAE, p95 absolute error and exact RGB/total, not a percentage based on MAE.
- Optional registration uses only image gradients, not a predicted B or its errors. For each frame search integer offsets ±12 on a fixed sample grid. Compare edge orientation independent of polarity (red tint can reverse contrast). `dx,dy` means read that frame at `A1(x+dx,y+dy)`. All comparisons use the same intersection in A1 coordinates, without wraparound, padding or resampling. A flat crop falls back to zero; a weak/ambiguous or boundary peak is flagged. Inspect the controls and compare with alignment off; a shift cannot undo parallax or animation.
- All bands are classified on **A1** display luma (`0.2125R+0.7154G+0.0721B`); `brightInterior` is `Y′ ≥ 170` with no 0/255 channel in **either A1 or B**. The `endpoints` mask is the complementary endpoint subset of the whole crop, not proof of sensor clipping. Empty bands report `n: 0`, not a zero error. Histograms give linearly interpolated p95; `abs_sum` is unrounded.
- `ceiling_A1_to_B.exact_upper_count` sums the most common B triplet per distinct A1 triplet on this overlap. No deterministic per-input-RGB painter can match more pixels **in this pair**. It is not a limit on a shader with access to the HDR scene. Browser decoding is canvas sRGB RGBA8; a different JPEG decoder or colour management can change byte counts. A noisy control, different view or clipped patch is not L4 evidence.

## Rebuild or audit (maintainer only)

Node 22.18+, esbuild 0.25.12. Keep downloaded public source, compiled HTML and all images in ignored `workspace/`. The builder verifies both SHA-256s **before** bundling and only accepts the pinned compiler version. It uses no network; the first two commands below retrieve the two public blobs. The generated page permits only its hashed script, with `connect-src 'none'` and no forms or external assets.

```sh
set -eu
mkdir -p workspace/t102/lib
repo=kuletxcore/CODM-share-code-generator
gh api "repos/$repo/git/blobs/41fea8e1c8b761dc5f614b3482d9c014b989a3d3" --jq .content | base64 -d > workspace/t102/lib/codm.ts
gh api "repos/$repo/git/blobs/95114bdb50a7b2cb149a06cb4f0ee137491672f3" --jq .content | base64 -d > workspace/t102/lib/main.ts
npm install --prefix workspace/t102/tools --ignore-scripts --no-audit --no-fund esbuild@0.25.12
node tools/webapp/garena239/build.mjs workspace/t102/lib/codm.ts workspace/t102/lib/main.ts workspace/t102/tools/node_modules/.bin/esbuild
sha256sum --strict -c tools/webapp/garena239/offline.sha256
node --no-warnings --experimental-strip-types tools/webapp/garena239/check.mjs workspace/t102/lib/codm.ts workspace/t102/lib/main.ts
```

`workspace/Garena-239-offline.html` is the portable file. The controls test all four changed fields, frozen reference vectors, stock packed vs main output, known integer shifts, polarity reversal, shared bounds, endpoint/interior areas, ambiguous texture, ceiling, signed repeats, p95 and invalid input rejection.

To exercise the generated **file**, with a local Chrome executable installed:

```sh
npm install --prefix workspace/t102/tools --no-audit --no-fund puppeteer-core@24.37.5
node tools/webapp/garena239/check-browser.mjs workspace/t102/tools /path/to/chrome
```

Alternatively the test accepts `@sparticuz/chromium@147.0.2` in that same prefix when no executable is specified (requires its Linux shared libraries). It creates only synthetic files in a temporary `workspace/` directory and removes them. Headless Chromium 147, 390-pixel mobile viewport, networking offline: shuffled picker order, drag on a scaled preview, numeric crop from the 1217×279 original, four known shifts and **39,648** pixels in the joint overlap. Both controls and the known-source model matched all 39,648 by construction. A JPEG with a `.png` extension was correctly identified by its bytes. Zero HTTP requests. This tests the scoring procedure, **not Android or game parity** ([E-0486](../Evidence.md#e-0486-the-posted-garena-base-is-not-reset-and-its-red-target-is-not-a-midtones-only-change)).
