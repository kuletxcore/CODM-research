# Applying the colour model to a still image

`scripts/filter_still.py` is an **experimental approximation**, not a way to recover the
original scene or reproduce a running game from a JPG. It applies a target 22-integer code to
an ordinary static image using explicit assumptions. No asset packs, game files or screenshots
are needed. E-0338–E-0340 describe ambiguities that remain even with synthetic inputs.

## Setup and use

Python 3.10+ and Pillow (tested with 13.0.0, pinned below) are needed; `pillow-jxl-plugin` supplies JPEG XL support where a wheel
is available. Install in an isolated environment (the workspace is git-ignored):

```sh
python3 -m venv workspace/tools/still-venv
workspace/tools/still-venv/bin/python -m pip install --upgrade pip pillow==13.0.0
# Optional, for reading and writing JPEG XL:
workspace/tools/still-venv/bin/python -m pip install pillow-jxl-plugin
workspace/tools/still-venv/bin/python scripts/filter_still.py input.jpg output.png \
  --code '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000'
```

PNG, JPEG, WebP and JPEG XL input/output are supported if the installed Pillow codecs support
them. The output extension selects the format; the destination must not already exist. JPEG
uses quality 95, WebP is lossless, and JPEG XL uses the plugin's default settings. PNG is a
useful lossless intermediate. JPEG cannot retain transparency: choose another format rather
than silently flattening. Orientation is applied, straight alpha is retained, and other metadata
is not copied. Animated/multiframe images and images larger than 20 megapixels are rejected.
The algorithm uses **8-bit RGB**, including for high-bit-depth sources; it is not an HDR or
colour-managed image pipeline. For images bearing an ICC profile, convert them externally to
sRGB first. `--assume-srgb` instead explicitly ignores and discards that profile; it is not a
colour conversion. Untagged images are assumed to have the selected transfer/primaries.

## Model and source assumptions

1. Decode each channel with sRGB's piecewise transfer by default (`--transfer game-gamma`
   instead assumes the game's power 2.2 display transfer). Ordinary JPEG/PNG/WebP photographs
   are generally display-referred: neither transfer establishes their original scene light.
2. Invert the assumed common-profile ACES curve using E-0080's **stored-coefficient** form
   with denominator 1 (equivalent to scaling all four shader coefficients by 0.14, #184).
   An arbitrary photograph has **not** necessarily been through this curve: this step is a
   creative approximation, not a reliable photo de-tonemapper. Values at or below the floor
   select zero as a representative. White clipping and quantization destroy information.
3. `--baseline neutral` (default) treats the source as if it already had the game's 6500 K
   neutral white balance, and divides by it. `--baseline none` assumes it did not. Neither
   detects the actual source grade. `--source-exposure` and `--target-exposure` default to 1;
   both must be positive. A neutral target and identical source/target exposures with neutral
   baseline is an exact byte identity, including clipped pixels: this is a deliberate
   replacement-grade shortcut, not proof that the underlying game neutral grade is identity.
4. The forward curve is the game's Narkowicz **common-profile** form with the floor at `1e-4`
   and, as of E-0455, **no clamp at zero**: the Uber curve bounces a negative pre-ACES lane
   back up to as much as `1.0` (255/255) before it clips at `x ≤ −0.241658`, so a legal
   `Simple sat = 60–100` on a saturated pixel is visibly brighter than a clamped prototype
   drew it. `scripts/still_negative_channels.py` pins the two forms together (`curve(−0.2) =
   0.791944`) and re-checks that `inverse_tone` still inverts the result.
5. Build the code's BCGS uniforms, evaluate Rec.709 luma and both zone ramps **per pixel**,
   apply saturation, colour and target exposure, run the common ACES curve, encode with the
   selected output transfer and clamp/round to 8-bit. Only the separable inverse is cached in
   a 256-entry LUT; the luma-coupled grade is not a per-channel LUT. The CPU grade uses the
   repo's reference, with A-2-derived lower-clamp inference for A-1. The ACES stage here uses
   the corrected convention (E-0323), as `scripts/grade_reference.py` now does. Preset index
   0–4 and a conservative panel-like subset of the other code fields are accepted; this is not
   a complete implementation of the game's import parser. Field 1 does not change the grade.

Images already include unknown lighting, bloom, exposure, tone mapping, clipping, local edits,
compression and possibly another grade. This tool cannot undo these reliably. It does not
simulate spatial bloom, game lighting, a map-specific profile, or HDR highlights lost in an
8-bit still. Comparisons to real matches and the effect of screen output/colour management are
unvalidated (not L4). Pure Python is intended for experiments, not real-time or large-batch use.

## Tests

```sh
workspace/tools/still-venv/bin/python -m unittest discover -s scripts -p 'test_filter_still.py' -v
```

The fixtures are generated in temporary directories; tests check neutral identity, alpha,
validation, inverse/forward numerics, file overwrite protection, PNG/JPEG/WebP round trips,
and JPEG XL where the plugin is installed. JPEG XL availability varies by platform.
