# How close is Filter Lab to the recorded game frames?

**Not pixel-exact.** On seven registered owner frame pairs, the CPU painter in generator PR #47 matches **2,852,623 / 9,049,133 RGB triplets (31.52%)**. The earlier **96.7%** result is reproducible, but it is a different quantity: the *equal-pair average* of `100 × (1 − mean absolute channel error / 255)`. A near miss counts as a near miss in that score and as zero in the exact count.

There are two distinct discrepancies. The `−500` Simple saturation result improves if the screenshot's white balance is removed **before** computing luma. That change does **not** fix bright Midtones. The evidence supports a small, testable companion patch, not a new fitted Range curve. See E-0456–58, [#236](https://github.com/kuletxcore/CODM-research/issues/236) and [#238](https://github.com/kuletxcore/CODM-research/issues/238).

## Which app did we test?

| Target | What ran |
|---|---|
| Public `main` at [`48d28a9`](https://github.com/kuletxcore/CODM-share-code-generator/tree/48d28a9ffc3bbc83ab4104596f11e5bdcbb31ab5) | Its own `decode` → `applyGrade`. It **rejects** the `−500` code; that is not a grey render or a zero score. This is a source pin, not a query of a deployed Worker. |
| Draft [generator #47](https://github.com/kuletxcore/CODM-share-code-generator/pull/47) at [`87fc7d8`](https://github.com/kuletxcore/CODM-share-code-generator/tree/87fc7d833ed28dad9e2c9920234dd2c1248470df) | Its actual CPU painter on every crop; its WebGL painter (`createGradeGpu` → `readPixels`) on **synthetic** pixels. Not PR #44 or the research JS port. |
| [Source-first candidate](../tools/webapp/patches/pr47-neutral-source.patch) | Local patch against that exact #47 pin. Divide the inverse-transferred input RGB by the neutral source gain; then compute luma, interpolate **absolute** target keys, apply saturation, colour, exposure and the existing output transfer. Keep the neutral bypass and the legacy branch. Changes CPU, GPU, oracle, byte regressions and companion model notes together. Not merged or deployed. |

E-0460 sizes this patch on its own: the gain-order term is ≤1.2 codes everywhere below the neutral code's own white and differs only above it (12 of 1,152 synthetic pixels, ≤0.041 of ramp weight), which is why it improves `−500` without moving the bright Midtones error. Keep it, but do not expect it to close E-0423.

PR #47 `codm.ts` has Git blob `41fea8e1c8b761dc5f614b3482d9c014b989a3d3` and SHA-256 `775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6`; `gpuGrade.ts` SHA-256 `f9af36b310f716771e1f49185e62aab219e74cc01e592eb21a3af060f8051b75`. Candidate `codm.ts`: `25cdfcc4f169057fb6638feae97d359ebdc362a045241d95a9d1d90eedf9ac1f`.

### Why not change `satGain`?

On input `(160,145,130)`, with only the Simple saturation field changed:

| Raw field 9 | Packed W | Stock #47 CPU **and** WebGL | Source-first CPU **and** WebGL |
|---:|---:|---|---|
| −500 | −0.5 | (140,149,155) | (145,147,157) |
| 0 | 0 | (148,148,148) | (151,146,149) |
| 1000 | 1 | (160,145,130) | (160,145,130) |

At `−500`, `satGain(−25)` does return zero. But `makeKey(Simple,false)` and `foldSimple` retain the signed W. `paintGrade` dispatches to `paintGameGrade`; `gradeUniforms` uploads W to `gradeGame`. Setting **only** the legacy plan's `sat[]` to `99` does not change the negative result. Setting **only** `key0.w` to zero reproduces the zero row. The candidate's zero-saturation output has a small cast because saturation produces grey *before* the target white-balance multiply.

Browser check: Chromium 147.0.7727.0, ANGLE/Vulkan SwiftShader, 256 opaque colours for each of four settings. Stock CPU/GPU triplets match 256/256 at raw `−500`, `0`, `1000`; 255/256 at `2000` (one channel off by one). Candidate: 256/256 at all four. This is a real browser readback on **one software backend**, not a phone GPU test or proof over all colours.

## Seven graded pairs and five controls

`N` is the overlap after the same integer phase-correlation registration for every model. MAE is in 8-bit channel values. **Ceiling** is the highest possible *exact* count for any deterministic `OFF RGB → ON RGB` lookup, even if it may memorize this particular pair. It is not an accuracy target for unseen frames.

| Pair (OFF → ON seconds) | Shift dy,dx | N | Main MAE | #47 MAE | Candidate MAE | Exact #47 → candidate | Ceiling (count) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Simple sat −500 (558 → 425) | 0,−3 | 250,920 | rejected | 6.067 | **5.383** | 37 → 805 | 54,131 |
| Simple red (13 → 260) | 3,0 | 249,900 | 17.677 | 16.696 | 16.696 | 101 → 101 | 46,167 |
| Midtones red (558 → 590) | 0,0 | 252,000 | 23.892 | 11.678 | 11.761 | 3,956 → 3,954 | 58,173 |
| Midtones cyan (12.5 → 41) | −9,−7 | 1,593,113 | 15.562 | 13.746 | 13.775 | 4,024 → 4,203 | 216,974 |
| Highlights red (24 → 31.5) | 0,0 | 2,234,400 | 3.865 | 3.516 | 3.512 | 983,766 → 983,766 | 1,110,414 |
| Highlights blue (24 → 45.5) | 0,0 | 2,234,400 | 3.896 | 3.580 | 3.577 | 739,052 → 739,205 | 884,633 |
| Highlights sat 100 (24 → 28) | 0,0 | 2,234,400 | 2.739 | 2.747 | 2.747 | 1,121,687 → 1,122,136 | 1,244,153 |

*Source-first result:* 2,854,170 exact (31.54%). Normalized-MAE similarity, weighting all pixels equally: 97.724% stock / 97.729% candidate; weighting all seven **pairs** equally: 96.749% / 96.782%. Highlights contribute most pixels and much of that crop is unaffected. Do not compare `main`'s six accepted pairs to the seven-pair pool. For `−500`, signed mean `(pred − ON)` improves from `(−4.32,+1.81,−2.31)` to `(−0.86,+0.40,−0.80)`, p95 absolute `(20,19,19)` to `(19,19,19)`. Frame-level MAE is still above the two unchanged door controls; the sign improvement isn't a pixel match.

| Unchanged-look control (copy earlier RGB; no grade applied) | Exact / N | MAE |
|---|---:|---:|
| Door 558 → 556 | 15,396 / 252,000 | 1.925 |
| Door 558 → 560 | 16,622 / 252,000 | 1.694 |
| Cyan clip 12.5 → 12.75, before the edit | 1,467,728 / 1,615,000 | 1.191 |
| Cyan clip 41 → 41.25, after the edit | 1,461,974 / 1,615,000 | 1.024 |
| Highlights 24 → 24.25 | 1,980,618 / 2,234,400 | 1.620 |

All five control shifts are zero. They measure repeatability at those times, **not** an error floor that can be subtracted from every graded frame. The red Simple view moved; the cyan clip has aim drift and a non-neutral source. Reset/Range in the Highlights clip is inferred from the panel, not copied raw text (blue is swatch index 5, hue slider 0). Codes, timestamps, hashes and full-resolution HUD-free crop boxes are in [the runner](../scripts/owner_frame_parity.py). No exposure fitting, upscaling or temporal averaging.

### Why 100% is not a valid pass criterion on these videos

For each distinct OFF triplet, count each ON triplet at corresponding positions. A per-RGB function can return only **one** of them. Summing the largest count per input gives an in-sample upper bound. Example, `−500`: OFF `(218,213,215)` occurs **233** times; its two most frequent ON triplets are `(215,212,216)` **17** times and `(218,215,219)` **16** times. Even allowing a separate optimal lookup for *every pair*, the seven ceilings sum to **3,614,645 / 9,049,133 = 39.94%**. Drift, codec, scene variation and quantization are not separable with that calculation. The bound is on these aligned bytes and this kind of predictor, not on the game's shader.

Even ideal capture cannot undo all display clipping. In the scalar game-derived **model**, two scene greys `RGB=(8,8,8)` and `(16,16,16)` both display as `(255,255,255)` with reset settings. With **only Simple brightness raw −900** they display as `(225,223,225)` and `(242,241,242)`. One white screenshot pixel cannot specify which to produce. This forward counterexample is in `owner_frame_parity.py --selftest`; it is not an observed game pixel. Separate *scene-linear shader agreement* from *reconstruction from an 8-bit photo*.

## Which painter do visitors actually see?

`main`'s MAE column above is the same legacy painter this page deploys, so it is worth stating what that costs when all three quantities are reported together (E-0459). Deployment `8137596610` serves `refs/heads/main` at `48d28a9`; the runner takes any `codm.ts` path, so the two pins were scored in one invocation:

```bash
python scripts/owner_frame_parity.py --media-dir workspace/parity/media --ffmpeg /path/to/ffmpeg \
    --companion deployed=/path/to/48d28a9/src/lib/codm.ts \
    --companion research=/path/to/87fc7d8/src/lib/codm.ts
```

| Pair | deployed exact | research exact | deployed sim. | research sim. | deployed MAE | research MAE |
|---|---:|---:|---:|---:|---:|---:|
| Simple sat −500 | rejected | 0.01% | rejected | 97.62% | rejected | 6.067 |
| Simple red | **0.03%** | 0.04% | 93.07% | **93.45%** | 17.677 | **16.696** |
| Midtones red | **2.05%** | 1.57% | 90.63% | **95.42%** | 23.892 | **11.678** |
| Midtones cyan | 0.13% | **0.25%** | 93.90% | **94.61%** | 15.562 | **13.746** |
| Highlights red | **44.14%** | 44.03% | 98.48% | **98.62%** | 3.865 | **3.516** |
| Highlights blue | **33.17%** | 33.08% | 98.47% | **98.60%** | 3.896 | **3.580** |
| Highlights sat 100 | **50.38%** | 50.20% | **98.93%** | 98.92% | **2.739** | 2.747 |
| **Pooled** | 2,860,182 / 8,798,213 (32.51%) | 2,852,623 / 9,049,133 (31.52%) | 97.38% | **97.72%** | 6.671 | **5.805** |

Two things follow. First, **the exact-RGB count ranks the painters the wrong way round**: the deployed fit wins or ties four of the six pairs the branch can also paint, because a legacy painter that collapses saturated tints toward grey and clamps at zero lands on more identical bytes in a low-saturation crop while being visibly further from the frame. Second, its pooled similarity is 0.34 points worse and its pooled MAE 0.87 codes worse, and it cannot render the `−500` code at all, so its pool covers six pairs against the branch's seven. Report exact pixels only beside the ceiling *and* a similarity measure, which is what the earlier 96.7%/31.5% pair of numbers already implied. Neither number is a deployment target for unseen frames.

## Does the cyan clip's Shadows tint explain the bright miss?

No, under the inferred E-0444–47 settings and unit exposure. This is a reference-model ablation, not another webapp implementation. Keep the target, alignment and OFF bytes fixed. For a known source with unit saturation and positive nondecreasing channel gains `g_i(L)`, post-BCGS light is `y_i = x_i g_i(L)`. Solve `L = Σ w_i y_i / g_i(L)`; its right side is nonincreasing, the left strictly increasing. Dividing by the solved gains recovers a unique **model-space** input before tone mapping/quantization losses. The [solver](../scripts/cyan_source_baseline.py) refuses unsupported keys; its 32-step bisection round-trips two-ramp synthetic linear inputs within `1e−6`.

| Assumed source (Simple tint / Shadows tint) | Exact / 1,593,113 | MAE | Bright signed R,G,B (`Y′ ≥ 170`) |
|---|---:|---:|---|
| 0 / 0 (neutral) | 4,203 | 13.775 | −35.74, +1.05, +16.72 |
| 23 / 0 (E-0447 approximation) | 28,597 | 13.642 | −35.27, +2.83, +18.20 |
| 23 / 9 (inferred; Midtones reset, Highlights neutral) | 60,294 | 13.606 | −35.27, +2.83, +18.20 |

The Shadows correction changes 683,907 predicted triplets, by **at most one** per channel, and changes **zero of 169,645** bright triplets. Their minimum recovered linear luma is `0.28408`, above the dark ramp's end at `0.15`. For red Midtones on the *other* clip, source-first still misses bright G/B by `−30.09/−28.32` (p95 `93/90`). These results rule out these particular source-tint corrections as the bright-pixel fix. They do not identify the actual exposure, prove the ramp wrong, or recover the unfilmed source code.

## Reproduce and review

Node 22.22.3, Python 3.11.2, NumPy 2.4.6 and ffmpeg `n9.0.2-17-g2a571b6068-20260930` for the tables. Different ffmpeg colour conversion/seek behaviour can change byte counts. Keep media, extracted frames, downloaded source and build outputs in ignored `workspace/` only.

```sh
# From the research repo root. Public companion, no game files needed for the patch/tests.
set -eu
mkdir -p workspace/pr47 workspace/app-main
curl -fsSL https://codeload.github.com/kuletxcore/CODM-share-code-generator/tar.gz/87fc7d833ed28dad9e2c9920234dd2c1248470df -o workspace/pr47.tar.gz
printf '%s  %s\n' f30871603243536ed796d901a02a28d95c71892c25acbfb2748c7ca8296f232a workspace/pr47.tar.gz | sha256sum -c -
tar xzf workspace/pr47.tar.gz -C workspace/pr47 --strip-components=1
gh api repos/kuletxcore/CODM-share-code-generator/git/blobs/95114bdb50a7b2cb149a06cb4f0ee137491672f3 --jq .content | base64 -d > workspace/app-main/codm.ts
printf '%s  %s\n' 62d31470da847c6e642841797dc855c84d0cf11b5a6e000c3dbad844757f56fa workspace/app-main/codm.ts | sha256sum -c -
cp -R workspace/pr47 workspace/pr47-source-first
(cd workspace/pr47-source-first && patch --fuzz=0 -p1 <../../tools/webapp/patches/pr47-neutral-source.patch)
(cd workspace/pr47-source-first && npm ci && npm run check && npm run build) # do not deploy
python3 scripts/owner_frame_parity.py --selftest
python3 scripts/cyan_source_baseline.py --selftest
python3 scripts/calibrate_footage.py --selftest
```

In a private checkout that has the chunks (PR #109 at `d6c5467`), concatenate each folder's `*.mp4.part*` in lexical order **without transcoding**. In `workspace/parity/media/`, name the results `test.mp4` (N-lKP61yytc), `mid.mp4` (GT50 Midtones share/export) and `high.mp4` (GT50 Highlights sat/tint). The runner checks **all joined SHA-256s** before decoding. `FFMPEG` below may be `ffmpeg` or the path returned by Python's `imageio_ffmpeg.get_ffmpeg_exe()`.

```sh
FFMPEG=ffmpeg
python3 scripts/owner_frame_parity.py --media-dir workspace/parity/media --ffmpeg "$FFMPEG" \
  --companion main=workspace/app-main/codm.ts --companion pr47=workspace/pr47/src/lib/codm.ts \
  --companion source_first=workspace/pr47-source-first/src/lib/codm.ts > workspace/parity-scores.json
python3 scripts/cyan_source_baseline.py --media-dir workspace/parity/media --ffmpeg "$FFMPEG"
```

For one existing still pair, `CODM_WEBAPP_CODM=/path/to/codm.ts python3 scripts/calibrate_footage.py --model webapp --align --off OFF.png --on ON.png --code CODE --json` now uses the checked-in [RGB adapter](../tools/webapp/paint-rgb.mjs). No external shim, app checkout in Git, or Python imitation of its painter is required. A rejected code is not replaced by reset.

For WebGL, bundle the synthetic probe with a trusted local companion lib directory, then open the page in a WebGL-capable browser (repeat for the candidate). It uses an opaque source canvas and no split overlay; flips readback rows before the CPU comparison; fails visibly if WebGL falls back. The measured run used esbuild 0.25.12 and headless Chromium with SwiftShader; the output states its renderer.

```sh
npx --yes esbuild@0.25.12 tools/webapp/browser-painter-probe.mjs --bundle \
  --alias:@/lib="$PWD/workspace/pr47/src/lib" --outfile=workspace/probe.js
printf '<!doctype html><meta charset="utf-8"><body><script src="probe.js"></script>' > workspace/probe.html
```

## Next decision / issue handoff

- **Companion maintainer:** review the source-first patch **on #47's parentage**, run its oracle/codec tests and repeat the WebGL probe on a phone. Do not change `satGain`, cherry-pick the #44 fitted model, or publicize private captures. No public branch or deployment was changed here.
- **Owner:** [#239](https://github.com/kuletxcore/CODM-research/issues/239) requests four native lossless screenshots in one fixed view (neutral twice, live red Midtones, back to neutral), both exported codes and settings. Use an unclipped bright patch, a coloured surface and a dark control. This requires neither a modified client nor a general-purpose GPU capture. A second held-out view tests generalization. [#237](https://github.com/kuletxcore/CODM-research/issues/237) already owns the independent native exposure/ramp investigation.
- **Research integration:** preserve upstream E-0451–53 and the E-0453 correction link; #234's still-image fix is E-0454 and #231's Range check is **E-0455** in this handoff. Those changes being on this branch is not a merge into the shared notebook.
- **Other open issues checked:** #53 (slider/UI) and #72 (does the accepted whitespace code actually *draw*?) have active owner-session work. #54 has static pass-order evidence, not observations of every screen. #59 needs a controlled tier/one-pass comparison; #70's preset-to-slot assignment is still ambiguous (including WZ/MW vectors). #130 has a static pref reader and separate profile-application path, not a verified user-visible consumer; #170 needs stock-device observations. None is closed by the tables above.
