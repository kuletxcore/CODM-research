# Web-app parity: what the Filter Lab preview paints versus the game model

Status: L2. Measured 2026-11-29 against the web app's own `applyGrade` (generator `research`
branch @ `87fc7d8`), not against match footage. Evidence: E-0456 (shipped painter), E-0457
(neutral-undo variant). Issue: #236. Reproducers: `scripts/webapp_parity.py`,
`scripts/webapp_grade.mjs`, artifact `workspace/logs/parity.json`.

## Ground truth

Parity needs an ON/OFF pair whose answer is known without the web app. The harness builds one
from the reference model alone:

```
OFF = encode(aces(white_balance(6500) * scene))          # byte picture, 8-bit
ON  = encode(aces(grade_linear(scene, uniforms(code))))  # byte picture, 8-bit
```

`scene` is a fixed 93-colour scene-linear grid — 17 greys from 0 to 2.0, 30 saturated patches
(four hues × saturations), four real-world skin/sky colours, and 64 seeded random points — so
every band (`w1`, `w2`), every saturation sign and both of ACES's nonlinear regions are covered.
The web app is then asked to paint `OFF` with `code` and the result is compared with `ON` per
channel. Everything is deterministic; re-running the scripts reproduces the tables bit for bit.

`grade_reference.grade_linear` takes **linear** input and applies exposure last; the web app's
`toLight`/`toDisplay` take 0..1. Mixing the two scales yields an all-white frame — the harness
divides by 255 at the boundary for that reason.

## Result: the shipped painter is the model under a relative-key convention

`exact % / max |e| / mean |e|` over 93 pixels × 3 channels:

| code | shipped | 100 − mean/255 |
| --- | --- | --- |
| neutral `0_1_30_300_1000_1500…` | 100.0 / 0 / 0.00 | 100.0 |
| `owner-midtones` | 64.1 / 22 / 0.72 | 99.7 |
| `kith` | 56.8 / 25 / 1.35 | 99.5 |
| `midtones-red` | 75.1 / 15 / 0.51 | 99.8 |
| `simple-sat-max` | 38.8 / 47 / 2.44 | 99.0 |

The third column is the per-frame metric the footage comparisons use (E-0422, E-0451–E-0453).
It reads `≥ 99.0` for every code while up to 61 % of the channels are wrong and the worst one
is 47 codes out. A pooled accuracy figure therefore cannot see this defect; only the per-channel
distribution can.

The residual is **not** float noise and **not** a coding mistake in the app: re-implementing the
shipped convention in Python from the reference (`paint_relative`) reproduces all five shipped
rows to within one code on any single pixel, and the same holds for the second painter below.
The app is a faithful implementation of a convention that differs from the shader.

## The convention, and the variant that matches the game

The shader (E-0050/E-0051) works in the scene: `L = luma709(scene)`, both zone ramps from `L`,
`key = key0 + key1Δ·w1 + key2Δ·w2`, `rgb *= lerp(L, scene, key.w) * key.rgb`, then exposure,
ACES, `pow(1/2.2)`. `key0` for the neutral code is the 6500 K white balance
`(1.03649, 0.97779, 1.01866)`, i.e. the neutral grade is *not* an identity in linear light.

The shipped painter instead divides the neutral gain out of the **keys** (`previewKeys`) and
leaves it in the pixel, then folds `key.rgb` into the luma factor. Two consequences: the luma
`L` and the saturation fold see a white-balanced colour rather than the scene, and the neutral
code is forced to be an identity, which is the one thing the shipped rows get exactly right and
the game does not.

`--variant neutral-undo` starts from `decode()`'s scene-linear pixel, divides it by
`packedKeys(defaultSettings()).key0`, and then runs the shader expression with the **absolute**
`packedKeys(settings)`:

| code | shipped | neutral-undo |
| --- | --- | --- |
| neutral | 100.0 / 0 / 0.00 | 100.0 / 0 / 0.00 |
| `owner-midtones` | 64.1 / 22 / 0.72 | 75.4 / 5 / 0.28 |
| `kith` | 56.8 / 25 / 1.35 | 67.5 / 6 / 0.43 |
| `midtones-red` | 75.1 / 15 / 0.51 | 84.9 / 4 / 0.18 |
| `simple-sat-max` | 38.8 / 47 / 2.44 | 67.5 / 12 / 0.46 |

The variant matches `paint_absolute` (the reference under the same convention) exactly, and its
remaining 4–12 codes are the harness's own 8-bit source quantisation (E-0421: mean |e| 0.95,
p95 5) plus the closed-form ACES inverse against the reference's bisection.

## What the generator should change

In `src/lib/codm.ts`, `paintGameGrade` currently calls `previewKeys(settings)` and treats the
neutral code as `key = {1,1,1}`. The parity-matching form is:

1. take the decoded pixel as scene-linear (already done by `toLight`);
2. divide it by the neutral code's `key0` (the 6500 K white balance) before luma and grade;
3. use `packedKeys(settings)` — not `previewKeys` — for `key0…key2`, `sat` and the band edges.

That is a three-line change with no tuning constants. It is deliberately **not** applied here:
the generator is a separate repository and its PR #44 is still waiting on the owner. A preview
that keeps the relative keys must document that it can be up to ~47 codes off on saturated
codes; `docs/FILTERLAB_MODEL.md` §3's parity claim should not be read as per-channel parity.

## Open

* The owner's own frame pairs (`evidence/media/owner-video-new-code-testing-*/`) are **not** in
  this snapshot — those directories hold only `README.md` and `SHA256SUMS`. The same test on
  N-lKP61yytc's stills is prepared: `CODM_WEBAPP_HARNESS=scripts/webapp_grade.mjs
  CODM_WEBAPP_CODM=workspace/generator/src/lib/codm.ts workspace/.venv/bin/python
  scripts/calibrate_footage.py --model both --json …` once the media is present.
* Only one scene grid and one code set were used. A wider grid would tighten the tails but
  cannot change the direction of the result, which is structural.
