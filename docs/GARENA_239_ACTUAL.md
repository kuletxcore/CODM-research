# Garena #239 · actual corrected pair, 00:08:16 / 00:08:35

**Use the owner’s [Actual Corrected Values and two attachments](https://github.com/kuletxcore/CODM-research/issues/239#issuecomment-7258699663).** On this pair, draft #47 with the **corrected** red is closer than #47 with the **previous** red: **7.326 vs 12.620 MAE**. The earlier 23:50 pair gave the opposite ranking and is **not** the intended comparison. The posted-base research model has the lowest overall MAE (7.249); neither it nor either stock painter is pixel-exact.

## Images, roles and countdown

The scorer records Normal `a62866ea…` (1,729,228 bytes) and Red `3d3c5be3…` (1,758,250 bytes), both 2644×1208 JPEGs. The owner confirmed the previews. The [preserved numeric report](../evidence/measurements/garena-239-actual-pair-v2.json) matches the issue comment’s inline JSON plus one LF (7,353 bytes, SHA-256 `26e1b5e96b446495a8f99063143d93ea2189c5034b3e3cafb45086a3f94e7af4`). We verified the two attachment labels and audited the aggregates; we did not independently decode those private attachments here.

| Submission | Reported files (SHA-256 prefixes) | Use |
|---|---|---|
| [20:48–20:49](GARENA_239_RESULTS.md) | `e1f9697b`, `b6c66dde`, `7416ac6c`, `3731260b` | First four-file run, old exports, independent base shots, different crop |
| [23:32](GARENA_239_CORRECTED.md) | `a3ac6d46` (all three A slots), `b5508b51` | Different pair; v1 painted the old target. Self-comparisons are not repeats |
| 23:50 (shared E-0489) | `50e44a17`, `da04c203` | Superseded **inputs**; 13.391 vs 3.154 was a real #47 comparison on those inputs only |
| **00:08 · actual** (E-0504) | **`a62866ea`, `3d3c5be3`** | Owner-designated pair; corrected rows **and** a previous-target control |

Both actual hashes are distinct from **every role** in the three earlier reports; `prior_replay: different files or role assignment` is expected, not a failed score. A matching rectangle does not mean matching pixels.

**The match timer counts down.** In the documented panel pair, **14:11 Normal → 13:52 Red**, 19 seconds later. In the earlier panel sequence, **17:00 Normal → 16:53 Midtones/Red → 16:51 Shadows tab/still Red → 16:48 Highlights tab/still Red**. The 17:00 frame is **not** a return to Normal. The new filenames’ `00:08:16 → 00:08:35` are *wall-clock* times. Neither a filename nor a tab switch is an independent repeat. See E-0490 **with its correction E-0503**; we use the confirmed picker roles, not an inferred timer order, for the comparison.

## How close are the predictions?

Every row compares the same 494,852 decoded pixels, rectangle `(398,332,1282,386)` in Normal and Red, fixed `dx=dy=0` with **no new shift fit**. MAE is absolute byte error divided by `3 × pixels` (lower is better); an exact match requires equality in **all three** channels. The bands use Normal’s display luma, not scene-linear luma.

| Prediction vs Red | Exact RGB / 494,852 | Exact | MAE all | Dark `<85` | Middle `85–<170` | Bright `≥170` |
|---|---:|---:|---:|---:|---:|---:|
| Normal unchanged | 124,677 | 25.19% | 14.806 | 2.051 | 20.881 | 127.160 |
| Public main · corrected red | 19,635 | 3.97% | 10.710 | 2.591 | 39.772 | 38.818 |
| Draft #47 · corrected red | 21,794 | 4.40% | **7.326** | 2.738 | **18.267** | 32.651 |
| Posted-base research model · corrected red | 96,632 | 19.53% | **7.249** | 2.472 | 18.612 | 33.669 |
| Draft #47 · previous red (control) | 8,154 | 1.65% | **12.620** | 3.756 | **49.088** | 35.140 |
| Pixels | | | 494,852 | 385,761 | 69,029 | 40,062 |

- **Why the previous export could look too strong:** in the middle band, previous-target #47 predicts green/blue **55.019/55.523 levels below** the observed Red on average; corrected #47 is only **9.924/9.652 below**. This accounts for **6,382,622 of 7,860,119 (81.20%)** of its whole-crop absolute-error improvement. The actual **observed Red minus Normal** in that band is `(−13.098, −23.488, −23.766)`; don't confuse the observed effect with prediction error. The fit supports the owner’s explanation *for this pair*, not a diagnosis of a bad export or the active state of an earlier capture.
- **What still fails:** among the **38,821 bright non-endpoint** pixels, corrected #47 has MAE **33.669**, mean **prediction minus Red** `(−4.823, −26.828, −29.532)` and absolute p95 `(61, 175, 175)`. The corresponding **Red minus Normal** is `(−69.383, −159.559, −164.114)`. These pixels are only 7.85% of the crop but supply 36.06% of corrected #47’s absolute error. A decoded 0/255 endpoint in either image is already excluded here; removing endpoints does not solve this residual. No independent repeats were measured, so there is no temporal noise floor.
- **What the posted-base reference buys:** 74,838 more exact triplets than corrected #47, **74,824** of the gain in the dark band. Its total absolute error drops by 114,170 even though its middle and bright MAEs are slightly *worse*. It is an exposure-one float32 research model that undoes the posted base’s constant gain, not main or #47. As scored, Normal→Red changes **both** Simple tint `23→24` and Midtones tint `0→1000`; Range and Shadows stay fixed. The separate panel account reports `24→24` for Simple. Do not silently substitute that base for the scorer’s `23`; the two stock target-only rows do not use a base export.
- **Why this isn't 97% pixel accuracy:** `100 × (1 − 7.326/255) ≈ 97.13%` is a normalized error score. #47 matches **4.40%** exactly. Normal unchanged has even more exact triplets than the model rows and worse MAE. The best possible in-sample lookup mapping each of the **25,815 distinct Normal RGBs** to one Red RGB can match at most **163,676 / 494,852 (33.08%)**: at least **331,176** misses. This ceiling is for this decoded pair and a deterministic single-RGB input, **not** for the native HDR renderer.

## Can tints alone explain the middle-band improvement?

**No, for the pinned #47 CPU painter.** [T-108 / #253](https://github.com/kuletxcore/CODM-research/issues/253) crosses the two Range values and the two tints that differ **between red targets**. Simple tint stays **24** in all four targets, distinct from the base-to-red comparison above.

| Target | Range fields `3,5` | Shadows/Midtones tints `11,15` | 00:08 model vs Red, middle MAE |
|---|---|---|---|
| C · corrected | 300, 1500 | 0, 1000 | **18.267 measured** |
| T · C’s Range, previous tints | 300, 1500 | 9, 996 | Not scored on the owner’s pixels; within 5 of C |
| R · previous Range, C’s tints | 150, 1100 | 0, 1000 | Not scored on the owner’s pixels; within 5 of L |
| L · previous | 150, 1100 | 9, 996 | **49.088 measured** |

The [exhaustive probe](../tools/webapp/pr47-range-tint-bound.mjs) runs stock `decode` + `applyGrade` for each target over **all 16,777,216 opaque RGB8 inputs**. Of those, 7,786,640 have Normal display luma in `[85,170)` by the scorer’s own function. The maximum RGB triplet distance (`|ΔR| + |ΔG| + |ΔB|`) in that band is **15** for C↔T and for R↔L; it is **301** for C↔L. These are distances between *predictions*, not new game measurements. Application to the report assumes the same stock CPU byte mapping as in the Node probe.

1. Changing a prediction by RGB distance `d` can change its absolute error against any observed Red by at most `d` (triangle inequality). Therefore changing **only the two tints**, at either fixed Range, can change middle-band MAE by **at most 5**.
2. The measured advantage of C over L is `(10,165,479 − 3,782,857) / (3 × 69,029) = 30.82097`. Switching **only the two Range fields together** from previous to corrected must improve the fit by between `(6,382,622 − 15 × 69,029)/(3 × 69,029)` and `(6,382,622 + 15 × 69,029)/(3 × 69,029)`: **25.821–35.821** levels (rounded), at **either** fixed tint pair. This does not separate the two Range fields. Dark/bright differences alone do not establish such a Range-only win there.
3. At least `ceil(6,382,622 / 301) = 21,205` of those 69,029 middle pixels (**30.72%**) have strictly smaller triplet error with C than L. The rest need not improve; these are not exact-match counts. On the superseded 23:50 inputs, the **same bound and same four targets** give the *opposite* direction: previous Range improved its middle MAE by at least `11,980,371 / (3 × 133,356)` (about 29.95). The earlier ranking is not a reason to prefer the previous target for the actual images.

**Decision:** no ramp or exposure retune from these JPEGs. The remaining test for native parity is a settled, single-raw-field red bracketed by independent Normal frames with the live slot verified, plus a second, held-out view. The highest-value region to inspect is bright non-endpoint green/blue. The [existing #239 protocol](RUNTIME_CHECKLIST.md) covers this; no re-upload or rerun of these two files is needed.

## Reproduce without the images

```sh
# Verify the original report as posted, not the attachment HTML or a retyped payload.
gh api repos/kuletxcore/CODM-research/issues/comments/7258699663 --jq '.body | split("`")[1]' | cmp - evidence/measurements/garena-239-actual-pair-v2.json
node tools/webapp/audit-garena-report.mjs evidence/measurements/garena-239-actual-pair-v2.json
# Use the public #47 codm.ts from the build guide; the probe itself needs no npm packages.
node --experimental-strip-types tools/webapp/pr47-range-tint-bound.mjs workspace/t102/lib/codm.ts
GARENA_PR47_CPU=workspace/t102/lib/codm.ts node --experimental-strip-types --test tools/webapp/{audit-garena-report,pr47-range-tint-bound}.test.mjs
```

Node 22.22.3; [source retrieval](GARENA_239.md#rebuild-or-audit-maintainer-only). Public main `48d28a9`, draft #47 `87fc7d8`, #47 `codm.ts` SHA-256 `775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6`. E-0504 is the shared owner measurement; E-0492 is the model-only bound. No version-matched Garena binary or phone GPU execution is implied.
