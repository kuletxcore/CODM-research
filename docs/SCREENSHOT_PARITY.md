# How close is Filter Lab to the recorded game frames?

**Not pixel-exact.** On seven registered owner frame pairs, the CPU painter in generator PR #47 matches **2,852,623 / 9,049,133 RGB triplets (31.52%)**. The earlier **96.7%** result is reproducible, but it is a different quantity: the *equal-pair average* of `100 × (1 − mean absolute channel error / 255)`. A near miss counts as a near miss in that score and as zero in the exact count.

There are two distinct discrepancies. The `−500` Simple saturation result improves if the screenshot's white balance is removed **before** computing luma. That change does **not** fix bright Midtones. The evidence supports a small, testable companion patch, not a new fitted Range curve. See E-0456–58, [#236](https://github.com/kuletxcore/CODM-research/issues/236) and [#238](https://github.com/kuletxcore/CODM-research/issues/238).

## Which app did we test?

| Target | What ran |
|---|---|
| Public `main` at [`48d28a9`](https://github.com/kuletxcore/CODM-share-code-generator/tree/48d28a9ffc3bbc83ab4104596f11e5bdcbb31ab5) | Its own `decode` → `applyGrade`. It **rejects** the `−500` code; that is not a grey render or a zero score. This is a source pin, not a query of a deployed Worker. |
| Draft [generator #47](https://github.com/kuletxcore/CODM-share-code-generator/pull/47) at [`87fc7d8`](https://github.com/kuletxcore/CODM-share-code-generator/tree/87fc7d833ed28dad9e2c9920234dd2c1248470df) | Its actual CPU painter on every crop; its WebGL painter (`createGradeGpu` → `readPixels`) on **synthetic** pixels. Not PR #44 or the research JS port. |
| [Source-first candidate](../tools/webapp/patches/pr47-neutral-source.patch) | Local patch against that exact #47 pin. Divide the inverse-transferred input RGB by the neutral source gain; then compute luma, interpolate **absolute** target keys, apply saturation, colour, exposure and the existing output transfer. Keep the neutral bypass and the legacy branch. Changes CPU, GPU, oracle, byte regressions and companion model notes together. Not merged or deployed. |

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

## Does the cyan clip's Shadows tint explain the bright miss?

No, under the inferred E-0444–47 settings and unit exposure. This is a reference-model ablation, not another webapp implementation. Keep the target, alignment and OFF bytes fixed. For a known source with unit saturation and positive nondecreasing channel gains `g_i(L)`, post-BCGS light is `y_i = x_i g_i(L)`. Solve `L = Σ w_i y_i / g_i(L)`; its right side is nonincreasing, the left strictly increasing. Dividing by the solved gains recovers a unique **model-space** input before tone mapping/quantization losses. The [solver](../scripts/cyan_source_baseline.py) refuses unsupported keys; its 32-step bisection round-trips two-ramp synthetic linear inputs within `1e−6`.

| Assumed source (Simple tint / Shadows tint) | Exact / 1,593,113 | MAE | Bright signed R,G,B (`Y′ ≥ 170`) |
|---|---:|---:|---|
| 0 / 0 (neutral) | 4,203 | 13.775 | −35.74, +1.05, +16.72 |
| 23 / 0 (E-0447 approximation) | 28,597 | 13.642 | −35.27, +2.83, +18.20 |
| 23 / 9 (inferred; Midtones reset, Highlights neutral) | 60,294 | 13.606 | −35.27, +2.83, +18.20 |

The Shadows correction changes 683,907 predicted triplets, by **at most one** per channel, and changes **zero of 169,645** bright triplets. Their minimum recovered linear luma is `0.28408`, above the dark ramp's end at `0.15`. For red Midtones on the *other* clip, source-first still misses bright G/B by `−30.09/−28.32` (p95 `93/90`). These results rule out these particular source-tint corrections as the bright-pixel fix. They do not identify the actual exposure, prove the ramp wrong, or recover the unfilmed source code.

## Exact float32 port of the Uber block (E-0497 to E-0499)

[`tools/webapp/patches/research-exact-uber/`](../tools/webapp/patches/research-exact-uber/) is a two-commit series for the same `research@87fc7d8` pin. Patch 0001 is the source-first candidate above, unchanged. Patch 0002 makes the CPU painter compute the reference pipeline to the last bit:
- the game's stored ACES quadruple × `0.14f`;
- the white point `(50 + 0.001f) + 0.001f`;
- encode `0.4545f` (the shader literal `0.45449999`, not `1/2.2`) and its exact inverse;
- `uberPixel()` in float32;
- keys built with fused multiply-adds in the disassembled order (E-0494, E-0495).

Its WebGL block keeps the shipped `mediump` qualifiers.

| Check | Result |
|---|---|
| Reference fixture, 48 codes × 1,024 pixels (`uberParity.test.ts`, in `npm run check`) | **147,456 / 147,456 channels equal; keys equal to the last bit** (E-0497) |
| Seven recorded pairs, exact RGB triplets | #47 2,852,623 → source-first 2,854,170 → **exact 2,854,195 / 9,049,133 (31.54%)** (E-0499) |
| Same, normalized-MAE similarity (pixel-weighted / pair-weighted) | 97.724% / 96.749% → 97.729% / 96.782% → **97.729% / 96.782%** |

Per pair, the exact painter differs from source-first by −1 (sat −500, 804), −2 (Midtones red, 3,952) and +28 (Midtones cyan, 4,231) exact triplets, and by at most 0.004 in MAE. The other four pairs keep their exact counts. Both earlier rows reproduce the table above exactly. **The arithmetic is no longer what limits these videos.** The rest is codec, registration, scene and exposure, and the per-RGB ceiling of 39.94% already rules out 100%.

What separates a bit-exact float32 painter from a phone, in the research model (not device measurements):
- **Half precision.** A phone runs the block in half precision. That moves 0.2–4.9% of channels by a level on recorded frames, and two half-precision implementations disagree with each other by up to 2.4% (E-0496).
- **Lost information.** From a lossless 8-bit neutral still, a centre-of-byte preview is 80–93% exact for codes that change saturation, ramps or brightness. Snapping the inverse to the R11G11B10F scene format reaches 99.5–100%, but only with the right exposure and arithmetic (E-0498).
- **Exposure.** The exposure itself can be read off a lossless neutral still up to a factor of 2. That turns [#239](https://github.com/kuletxcore/CODM-research/issues/239)'s capture into a calibration as well as a test.

## Garena stills from #239 with the exact model (E-0501)

The owner's eight #239 screenshots are quality-100 JPEGs (luma nearly lossless, chroma 4:2:0). The source frame's code is a constant gain, so it can be inverted exactly. Each candidate red code is then rendered with the float32 Uber block, fitting the exposure E:

| Set (source → red) | Best code | Best E | MAE (Y′ <85 / 85–169 / ≥170) | Luma ±1 | Alternative code |
|---|---|---|---|---|---|
| 1, warehouse (20:49:22 → 20:49:05) | legacy Range (owner-confirmed) | 1.45 | 3.09 (1.69 / 7.19 / 7.22) | 81.3% | posted 5.13 |
| 2, warehouse (23:32:12 → 23:32:02) | posted (owner-stated) | 1.52 | 4.26 (3.10 / 6.68 / 10.76) | 69.2% | legacy 6.29 |
| 3, courtyard (23:50:30 → 23:50:21) | legacy Range | 1.05 | 2.86 (2.23 / 4.84 / 1.98) | 78.0% | posted ≥ 8.97 at any E in [0.5, 2] |

- **The Range decides.** The two Range values (150/1100 vs 300/1500) separate the codes. Tint 996 vs 1000 and Shadows tint 9 barely matter.
- **Exposure must be fitted.** At E = 1 the stated codes fit at MAE 7.9–8.4. The fitted values behave like auto-exposure: about 1.5 indoors, 1.05 in the bright courtyard.
- **Set 3 had the legacy Range live.** That pair is E-0489's "corrected pair", so its legacy fit reflects the code that was live, not a missing term in #47.
- **Some set-1 attachments are not report 1's files.** Hashes differ, and 20:48:57 shows the panel at Midtones Tint 100 over a red scene.
- **Limits.** JPEG input, no repeat controls in sets 2 and 3, and set 3's base code is assumed.

Reproduce with `scripts/t102_exact_fit.py` (it prints numbers only). The images stay in `workspace/t102/orig/`: the owner's files, or tree `676e203e422572c42a937c24a9734db50e04e342` (unreferenced blobs, see E-0501).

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
cp -R workspace/pr47 workspace/pr47-exact   # E-0497: both patches, no git repo needed
(cd workspace/pr47-exact && git apply ../../tools/webapp/patches/research-exact-uber/0001-*.patch \
  ../../tools/webapp/patches/research-exact-uber/0002-*.patch && npm ci && npm run check && npm run build)
printf '%s  %s\n' d77048098c18a2b42159d1589a3ed6c17cae50d43a696a9456d464964e75e131 workspace/pr47-exact/src/lib/codm.ts | sha256sum -c -
python3 scripts/uber_precision_model.py --selftest
python3 scripts/key_fold_order.py --selftest
python3 scripts/owner_frame_parity.py --selftest
python3 scripts/cyan_source_baseline.py --selftest
python3 scripts/calibrate_footage.py --selftest
```

In a private checkout that has the chunks (PR #109 at `d6c5467`), concatenate each folder's `*.mp4.part*` in lexical order **without transcoding**. In `workspace/parity/media/`, name the results `test.mp4` (N-lKP61yytc), `mid.mp4` (GT50 Midtones share/export) and `high.mp4` (GT50 Highlights sat/tint). The runner checks **all joined SHA-256s** before decoding. `FFMPEG` below may be `ffmpeg` or the path returned by Python's `imageio_ffmpeg.get_ffmpeg_exe()`.

```sh
FFMPEG=ffmpeg
python3 scripts/owner_frame_parity.py --media-dir workspace/parity/media --ffmpeg "$FFMPEG" \
  --companion main=workspace/app-main/codm.ts --companion pr47=workspace/pr47/src/lib/codm.ts \
  --companion source_first=workspace/pr47-source-first/src/lib/codm.ts \
  --companion exact=workspace/pr47-exact/src/lib/codm.ts > workspace/parity-scores.json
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
