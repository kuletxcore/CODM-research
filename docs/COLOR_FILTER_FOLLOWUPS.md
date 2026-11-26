# What survives a save, a fit, or a lookup table?

Six follow-ups to the [colour-key checks](COLOR_KEY_CHECKS.md). The save and band arithmetic are tests of the **built-in CPU path**. The image experiments are tests of **one pinned Filter Lab revision against itself**. None uses a game frame.

## A matched image is not enough to recover its settings

| Task | Controlled input | What came back | What to do with the result |
| --- | --- | --- | --- |
| **T-77 · #203 · E-0336** | Make a target with PR #44's own painter, changing only Highlights brightness from 50 to 25. | Grey `241 → 223`; a chromatic patch `(246,242,238) → (233,225,218)`. On the latter, `analyse` fits **Midtones** brightness 25, leaves Highlights neutral, and replays the unchanged input. | The estimator bins encoded Rec.601 luma, at most 1. The forward paint bins linear Rec.709 after the input inverse. At default Range the former has **no** Highlights samples; grey 231 is the first with positive forward weight, 241 the first with full weight. Do not equate a neutral default with a measurement. |
| **T-81 · #207 · E-0340** | Use the **forward** definition of light for *both* images. Do weights still agree at corresponding pixels? | Grey `241 → 223` moves from Highlights weight **1 to 0**; `250 → 241` stays **1 to 1**; `193 → 193` stays **0 to 0**. | A domain fix alone is insufficient. For registered, known-source pairs, classify by the **source** and retain that membership for the target. The first pair's target bin implies gain ≈`0.4882…0.5024`, consistent with 0.5, not a unique exact gain. |
| **T-79 · #205 · E-0338** | Fit **identical** grey patches `(193,193,193)`. Repeat with one extra red byte in each patch. | Both fits replay their training patch perfectly. Grey alone returns Midtones saturation **15** (neutral is 50); the one-byte control returns **50**. On held-out `(170,200,160)` they paint `(187,195,186)` and `(170,200,160)` respectively. | Distinguish an occupied zone with **zero chroma** from a zone with a measurable saturation ratio. Leave an unidentifiable gain alone. Test on more than the fitted grey. |

These are synthetic opaque patches, four identical pixels wide to account for `zoneStats`' stride. The estimator and painter came from the same `codm.ts` at `ff756eade785ccc22b3fbdfda553edda72ad1afb`. No companion code was changed. This does not establish a grey-byte threshold for a game screenshot, a way to invert an arbitrary photo, or the presence of bloom.

## A preference save is not idempotent after reload

**T-76 · #202 · E-0335.** Count a cycle only when the integers **change**. Among 1,000,000 starts with H=0…999 and T=1…1000:

| Changing reload/save cycles | Starts |
| --- | ---: |
| 0 | 696,466 |
| Exactly 1 | 205,766 |
| 2 or more | 97,768 |

Only `(999,3)` takes **83** changes: H falls one unit at a time down to 916, T stays 3, then the pair is stable. In contrast, repeatedly writing the **original RGB**, without reloading the integers, writes `(998,3)` every time. The maximum non-alias hue loss is 83; the maximum tint loss is 3. The 2,000 starts with T=1 or 2 finish white, where the saved hue resets to zero. T=0 and full-turn H=1000 starts are reported separately by the census. These are legal synthetic inputs, not player frequencies or a count of UI taps. **Keep untouched raw fields** when sharing an existing code.

## Two algebraic shortcuts with different consequences

- **T-78 · #204 · E-0337 — precision.** For a band, accumulate `G·kg`, fused-add `R·kr`, then fused-add `B·kb`. Compute `inv = f32(1/L)` and divide the channels by `inv` before applying the band brightness. At unit brightness, relative to that order, splitting the dot alone changes 90,562 RGB triples per million; choosing `c*L` alone changes 522,809; using both shortcuts changes 569,513 (at most **4 ULPs** per component). H/T `0/3` isolates the channel division, `0/138` the dot. This is a word comparison **before Simple**, not a visible error or a full-pipeline bit-parity claim. WB normalization has a similar dot but divides **by L itself**.
- **T-80 · #206 · E-0339 — lost channel dependence.** Set Simple brightness `+250`, saturation `500`, identical neutral bands, identity WB and exposure one. Both packed deltas vanish. Nevertheless input red `.25` produces red **`.2509765625`** with G=B=`.125` and **`.55859375`** with G=B=`.75`. With W=1 the same nonidentity RGB gain gives `.3125` in both cases. Three independent whole-grade byte tables cannot implement the first grade. A **byte-to-linear input table**, followed by the full RGB grade, does not discard that dependence.

## Reproduce

From the repo root, Python 3.11+ and Node are sufficient for the synthetic controls:

```sh
python3 scripts/color_key_convergence.py         # all depth bins and witnesses, cached graph
node tools/webapp/grade.test.mjs --depths        # independent direct orbits; word and LUT controls
python3 scripts/test_color_key_checks.py        # includes frozen-RGB vs reloaded-integer control
python3 scripts/band_rgb_precision.py --libm    # optional host fmaf cross-check; omit flag for stdlib only
```

For the estimator experiment, use the [pinned public-source download](COLOR_KEY_CHECKS.md#check-the-actual-companion-not-a-copy-of-its-formulas), then `node tools/webapp/check-estimator.mjs` (tested with Node 26.13.1). The runner hash-checks the source before import. For a private reread of the native math, assemble A-1 and comparison A-2 **without packs** and run `python scripts/inspect_color_key_windows.py A-1 band-rgb` and `python scripts/inspect_color_key_windows.py A-2 band-rgb` in the Capstone venv. The global `wheel`, `save` and `fold` topics give the input, serialization and WB controls. Addresses, methods and confidence levels are in [Evidence.md, E-0335–E-0340](../Evidence.md#e-0335-reloading-the-saved-huetint-integers-can-change-a-key-83-times-before-it-stabilizes).
