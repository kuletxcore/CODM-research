# Garena #239 · the 23:32 files and corrected-code scorer

**Owner correction:** the [actual 00:08 pair and results](GARENA_239_ACTUAL.md) supersede the 23:50 inputs. Both actual file hashes also differ from the 23:32 pair on this page. Use the 00:08 results for the intended comparison; the instructions below are only for an optional exact replay of the 23:32 originals.

**The exports were corrected; the v1 scorer did not change with them.** The [owner’s second comment](https://github.com/kuletxcore/CODM-research/issues/239#issuecomment-7258276967) contains two new attachments (`23:32:02`, `23:32:12`), the intended codes and a report from the older four-file page. Its model rows were computed for the old strings. The earlier [four-frame measurement](GARENA_239_RESULTS.md) is still a record of what was tested, **not** a benchmark for this correction.

## What changed in the codes?

| Zero-based field | Previous base → red | Corrected base → red |
|---|---:|---:|
| 3 · Range | 300 → 150 | 300 → 300 |
| 5 · Range | 1500 → 1100 | 1500 → 1500 |
| 7 · Simple tint | 24 → 24 | **23 → 24** |
| 11 · Shadows tint | 0 → 9 | 0 → 0 |
| 15 · Midtones tint | 0 → 996 | **0 → 1000** |

Both new exports have Range `50 / 300 / 1000 / 1500` and zero Shadows tint. This is close to the intended one-slider comparison, but the one raw unit of Simple tint is real. We used the exports as given, not a rounded panel readout.

**Could the old code have looked too strong?** Yes in part of the range, not uniformly. In the game-key model at scene-linear luma `0.15`, the previous target gives the Midtones band almost full weight; the corrected target gives it `0.40`. At `1.10` the weights go the *other way*: about `0` vs `0.80`. On the same synthetic RGB `(96,115,134)` the actual pinned #47 painter goes from `(59,46,56)` with the old red to `(82,91,108)` with the corrected red. On grey 235 it goes from `(235,234,234)` to `(215,192,192)`. These are model outputs, not sampled game colours. Holding Simple tint at 23 instead of its posted target of 24 changes 8 of 256 synthetic grey triplets by at most one byte in the source-aware reference; that is not an all-colours bound. Neither export differences nor these samples prove which setting caused the earlier appearance on the phone.

## What the 23:32 v1 report measures

The [exact numeric payload as run](../evidence/measurements/garena-239-fixed-images-v1-as-run.json) keeps its original codes and schema. SHA-256 of payload + LF: `06c5980e243a3f51e8095b724bc49d2fabdc8dec68b7fba461d43e1c8471bac2`.

- Two **2644×1208 JPEGs** in the report. A0, A1 and A2 all have the same file hash (`a3ac6d46…dd009a0`); B is distinct (`b5508b51…00ba31f3e`). Thus the two exact, zero-error control rows compare a file to itself. They **do not measure temporal stability**. The `20:48` times in v1 are fixed picker labels, not metadata read from the new pictures. This is not the independent 2000×914 whole-frame reading in shared E-0488.
- As assigned (A1 normal, B red), the common crop is `(x=398, y=332, w=1282, h=386)`, **494,852** pixels; v1 selected integer shift `(0,0)`. Unchanged A1→B matches **98,375 / 494,852 (19.88%)**, MAE **15.240**. These quantities need no code. The reported lookup ceiling is **139,408 / 494,852 (28.17%)** over 25,347 distinct A1 RGBs. At least 355,444 triplets cannot be exact for a deterministic function of one source RGB on these JPEGs. This is not a bound on the HDR renderer.
- The table below negates `A1_minus_B_unchanged.signed_rgb` to give the **observed red minus normal** change, NOT painter error. All bands use normal-frame display luma. Non-endpoint means no channel at 0/255 in either decoded image.

| Normal display luma | Pixels | Mean red minus normal: R / G / B | Unchanged MAE |
|---|---:|---|---:|
| Below 85 | 381,678 | +1.348 / +0.722 / +0.732 | 3.111 |
| 85 to below 170 | 74,538 | −8.997 / −16.728 / −16.490 | 15.678 |
| At least 170 | 38,636 | −71.623 / −163.859 / −167.141 | 134.222 |
| At least 170, non-endpoints only | 38,448 | −71.894 / −164.476 / −167.772 | 134.720 |

The new middle-band G/B shift is smaller than on the first crop (about −17/−16 vs −45/−46); the brights still lose substantial G/B. These are **different captures and rectangles**, not a controlled old-code vs new-code intervention. Exposure, subpixel motion and capture processing remain possible contributors.

**Do not promote the second report’s `main`, `pr47` or `known_source` rows to corrected scores.** For example, #47 MAE **13.864** is the *old red prediction on the new images*. The correct-code MAEs and exact counts cannot be reconstructed from these aggregate errors. This workspace did not obtain the two attachment bodies; the observations above are audited report values, not a fresh image decode.

## Optional: replay the specific 23:32 files without another capture

1. Open **`Garena-239-corrected-pair.html`** from Arena, or extract that file from the private PR’s **`Garena-239-corrected-pair`** ZIP. Open it in a browser, not a source preview. **Do not use the four-file v1 page.**
2. Choose the two existing 2644×1208 files together. The page recognizes the previous A1/B assignment by SHA-256, not filename order. Check the Normal and Red previews (swap if necessary), then **Confirm roles & compare**. The same original-pixel rectangle and zero offset are applied automatically.
3. **Copy numeric report** (or save JSON) to #239. The schema is `garena-239/pair-v2`; no image or filename is sent. No other files or retake required.

Rows are unchanged, actual public main and draft #47 using the corrected target, a float32 research reference using both posted exports at exposure one, and a **clearly labelled previous-target #47 control** on the same pixels. The reference uses `grade.mjs` inverse ACES and divides out the known positive constant base gain before `gradeLinear`; it is not a deployed painter or an inverse to clipping. Reports declare zero independent repeat controls. Before comparing totals to v1, check `prior_replay`: it tests both role hashes, crop, unchanged exact/abs sum, lookup ceiling/distinct RGB and the legacy #47 totals. A different decode or role assignment is flagged, never silently accepted as the original replay.

**Reproduce:** use the two public source pins and esbuild command in the [build guide](GARENA_239.md#rebuild-or-audit-maintainer-only). `build.mjs` makes both HTMLs; the v1 SHA stays unchanged. Then:

```sh
sha256sum --strict -c tools/webapp/garena239/pair.sha256
node --experimental-strip-types tools/webapp/garena239/check-pair.mjs workspace/t102/lib/{codm,main}.ts
node tools/webapp/audit-garena-report.mjs evidence/measurements/garena-239-fixed-images-v1-as-run.json
# After an owner replay: node tools/webapp/audit-garena-report.mjs /path/to/garena-239-corrected-pair.json
# Optional offline UI check with puppeteer-core in the npm prefix:
node tools/webapp/garena239/check-pair-browser.mjs workspace/t102/tools /path/to/chrome
```

Tested offline in Chromium 147 at phone width on synthetic inputs, with original crop support, reference bytes, role swap, a misnamed JPEG, duplicate-file refusal and no HTTP requests. This tests the page, not phone parity. The owner has since supplied the [actual corrected local scores](GARENA_239_ACTUAL.md). #239’s native-lossless, isolated-field and held-out questions remain open. No ramp change.
