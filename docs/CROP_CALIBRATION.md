# Scoring a matched colour-filter crop (T-34)

Use `scripts/score_filter_crop.py` to ask how far **each prediction is from the observed grade**, not just how far the two models are from each other. It calls the A and B implementations in `scripts/compare_models.py`; it is not a new fit.

1. Start with a neutral reference and the known custom grade on **the same base preset**. Require the same scene pixels, camera, lighting, exposure, tier and post-effects. Use the exact same crop rectangle on both frames, excluding HUD, names, motion and overlays. A similar view is not a registered pair. If a pair cannot be identified, do not score it as calibration.
2. Supply small, opaque 8-bit RGB PNG crops in the same display encoding, in ignored `workspace/` only. No resize, alignment, ICC conversion or video decoding is performed. Note the private source reference, frame times, rectangle, preset/profile, share code, quality and bloom state with the result. Score bright bloomed and non-bloom regions separately rather than averaging them together.
3. From the repo root (Pillow is needed only for the crop tool and its tests):

   ```sh
   python3 -m venv workspace/tools/cal
   workspace/tools/cal/bin/pip install Pillow
   workspace/tools/cal/bin/python scripts/test_score_filter_crop.py
   workspace/tools/cal/bin/python scripts/score_filter_crop.py \
     workspace/neutral.png workspace/graded.png \
     --code 0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
   ```

   Replace the example neutral code with the **observed** code. The harness accepts only enabled grades, in-domain group values and ordered range values at least 10 raw units apart. These are harness limits, not import rules.

4. Read the JSON in RGB byte units. Predictions are clipped to `[0,1]` and rounded to the nearest byte (half up). `mae_rgb` gives the mean absolute error per channel, `mae` the mean across all pixels and channels, `max_abs` the largest single-channel error. `unchanged` scores the unaltered reference against the observation as a baseline. No image is written.

**Limits.** A uses the comparison script's default Narkowicz coefficients, white point and unit exposure; the preset number does not select a scene profile. B is the pinned fit, not the current website. Neither model recovers clipped HDR pixels or removes video compression. Measure the unchanged baseline on *two neutral frames* to estimate capture noise before interpreting a small advantage. Synthetic controls establish scoring arithmetic only (E-0230); no L4 result follows from them.
