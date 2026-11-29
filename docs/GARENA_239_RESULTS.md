# Garena #239: first four-file JPEG crop

**Scope update:** these results describe only the first files and exports as run. For the [23:32 stale-code report](GARENA_239_CORRECTED.md) or the [owner-designated actual 00:08 pair](GARENA_239_ACTUAL.md), use their separate results. A ranking does not establish which earlier setting was live.

**Draft #47 has the lowest average error, but none of the tested painters reproduces this crop.** Leaving the base image unchanged wins on exact RGB count and loses badly on error magnitude. Even a lookup table trained on every pixel in the crop can match only **150,555 / 503,025 (29.93%)** if its sole input is the base pixel's RGB triplet.

Source: [owner’s numeric report](https://github.com/kuletxcore/CODM-research/issues/239#issuecomment-7257993646), [preserved JSON](../evidence/measurements/garena-239-v1.json), E-0487 (owner’s session) and E-0491 (aggregate bound, L1). The owner ran the [offline check](GARENA_239.md) on A0/A1/B/A2 = base/base/red/base. The scorer identified **four JPEGs**, 2644×1208, decoded on the owner’s browser to sRGB RGBA8. The same A1 rectangle `(x=284, y=283, w=1425, h=353)` was used for every row. The ±12 integer search selected `(0,0)` for every frame, with no warnings. Its gradient score was 0.999 for each base control and 0.609 for B. This is evidence against a large integer shift, not proof of pixelwise stationarity. The installed Garena patch, physical exposure and original capture pipeline remain unknown.

## Exactly equal vs close

An exact match requires **all three** decoded channels to equal the observed triplet. MAE is absolute error summed across channels and pixels divided by `3 × 503,025`, in levels out of 255. Controls compare base frames to one another, not to B.

| Comparison | Exact RGB / 503,025 | Exact | MAE |
|---|---:|---:|---:|
| Base repeat: A1 − A0 | 296,415 | 58.93% | 0.437 |
| Return to base: A2 − A1 | 348,320 | 69.25% | 0.322 |
| A1 unchanged vs B | 91,231 | 18.14% | 21.170 |
| Public `main` (`48d28a9`) vs B | 4,144 | 0.82% | 9.274 |
| Draft #47 (`87fc7d8`) vs B | 7,776 | 1.55% | **7.461** |
| Posted-base gain removed before target grade vs B | 59,357 | 11.80% | 7.678 |

The **97.1%** in E-0487 is #47’s *similarity* `100 × (1 − 7.46094/255)`, not percent exact. Its measured exact fraction is **1.55%**.

There are **24,850 distinct A1 RGB triplets**. Summing the most frequent B triplet for each gives the scorer’s reported ceiling. At least **352,470** targets must be missed by *any* deterministic per-input-triplet mapping on these decoded files, even with the best possible lookup for this pair. Neither this ceiling nor the control percentages constrain a renderer operating on the underlying HDR scene. They are not a claim that JPEG compression alone causes the misses.

## Where the errors are

All bands below are defined on **A1 display luma**, not on target luma or the shader’s scene-linear band weights. Entries are scalar RGB MAE.

| A1 brightness | Pixels | Unchanged | Public main | Draft #47 | Posted-base model |
|---|---:|---:|---:|---:|---:|
| Below 85 | 386,056 | 1.699 | 2.995 | 3.014 | 2.920 |
| 85 to below 170 | 71,394 | 38.457 | 44.854 | 26.805 | 28.212 |
| 170 and above | 45,575 | 159.025 | 6.719 | 14.827 | 15.813 |

Darks are 76.75% of the crop and account for **91,127 of the 91,231** unchanged exact matches. Removing the posted base gain buys **51,581** more exact matches than #47; the net changes by dark/middle/bright band are **+51,520 / −1 / +62**. It does not improve the average: total absolute error falls 108,589 levels in the dark band but rises 301,491 in the middle and 134,855 in the bright band. Relative to main, #47’s MAE gain comes from the middle band, not the bright band.

### Bright pixels, with byte endpoints excluded

There are 13 A1 endpoint pixels and 329 B endpoint pixels, 6 in both: **336** in their union. Of the 45,575 bright pixels, **45,362** have *no channel at 0 or 255 in either A1 or B*. Removing endpoints does not prove the underlying scene wasn't clipped. Signed error below is **first image or prediction minus observation**; p95 is per-channel *absolute* error. Neither is a signed percentile.

| Comparison on these 45,362 pixels | Exact RGB | MAE | Signed mean R / G / B | p95 absolute R / G / B |
|---|---:|---:|---|---|
| A1 − A0 | 27,533 | 0.399 | +0.079 / +0.100 / −0.009 | 2 / 1 / 2 |
| A2 − A1 | 29,454 | 0.323 | +0.001 / −0.032 / −0.027 | 2 / 1 / 2 |
| A1 unchanged − B | 90 | 159.304 | +80.106 / +193.919 / +203.850 | 103 / 224 / 227 |
| Main − B | 12 | 6.410 | +5.707 / −5.908 / −5.032 | 28 / 13 / 13 |
| #47 − B | 1,475 | 14.825 | +8.194 / +11.410 / +12.557 | 46 / **211** / **215** |
| Posted-base model − B | 1,537 | 15.816 | +8.549 / +12.798 / +13.936 | 48 / **217** / **221** |

**The bright discrepancy survives.** On average #47 undershoots B in the middle band (signed RGB `−17.878, −28.033, −28.675`) but overshoots it in the non-endpoint brights. The small base-control errors do not follow that pattern. This observation does not identify a faulty Range constant: two Range fields and two tints changed, and exposure, tone mapping, JPEG decoding and B-only scene changes are not isolated.

### Can all of #47’s largest errors be on pixels with large base-repeat drift?

**No, for the specific channel test in [T-107](https://github.com/kuletxcore/CODM-research/issues/250).** Call a base measurement large if the channel moves by **at least 20** byte levels. Without seeing a single pixel we can bound the overlap:

1. For `n=45,362`, the scorer’s interpolated p95 leaves `n − ceil(0.95 × (n−1)) = 2,269` samples at or above that value. Thus at least 2,269 green errors are ≥211, and separately at least 2,269 blue errors are ≥215.
2. If the reported per-channel MAE is `m` (rounded to 0.001), its integer absolute sum is at most `floor(n × (m + 0.0005))`. For green the two base-control sums are at most 16,080 and 12,315. The number with **either** base change ≥20 is at most `floor(16080/20) + floor(12315/20) = 1,419`.
3. That leaves **at least 850 green** errors ≥211 where both base-green changes were <20. The blue control sums are at most 20,843 and 16,897, yielding **at least 383 blue** errors ≥215 where both base-blue changes were <20. These are separate conservative bounds: the pixels may overlap, and the other channels at those coordinates are unrestricted.

This rules out confining the entire large-error tail to *large observed same-channel base drift*. It does **not** rule out motion or exposure change specifically at B, subpixel registration error, or capture/decoder effects. The report cannot locate the pixels or show whether a different exposure or ramp would fix them.

## Reproduce the arithmetic

```sh
node tools/webapp/audit-garena-report.mjs
node --test tools/webapp/audit-garena-report.test.mjs
# Optional: compare against the original private issue comment; no image request.
gh api repos/kuletxcore/CODM-research/issues/comments/7257993646 --jq '.body | ltrimstr("`") | rtrimstr("`")' | cmp - evidence/measurements/garena-239-v1.json
```

The JSON is the issue comment’s inline-code payload plus one line feed, SHA-256 `24c8d7b9888ced422e68355481f90e546fbe4f6e14d3540821841ba838310876`. The audit checks pins/codes, geometry, shared denominators, additive partitions and `abs_sum/(3n)`, then computes the tail bounds. It does **not** recreate the JPEG hashes, ceiling votes or histograms from private pixels. Keep this run separate from the [seven older video pairs](SCREENSHOT_PARITY.md). The JPEG measurement is complete; the original native-lossless, one-field question and an independent held-out view remain the gate before any change to the painter.
