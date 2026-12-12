# How the colour filter works

Plain-language summary. Full detail and evidence IDs are in [docs/HOW_IT_WORKS.md](https://github.com/kuletxcore/CODM-research/blob/main/docs/HOW_IT_WORKS.md) and [Evidence.md](https://github.com/kuletxcore/CODM-research/blob/main/Evidence.md).

## Share code → keys

A share code is 22 decimal integers separated by `_`. The Customize Color panel turns them into:

- Profile slot (Custom 1–5)
- Range handles (shadows / highlights falloffs)
- Four groups: Simple (master), Shadows, Midtones, Highlights
- Each group: hue, tint, brightness, saturation

The CPU builds runtime colour keys (HSV → RGB, zone luma multiply, brightness gain, saturation in .w). Simple is folded into the three zones.

## Keys → uniforms

Four GPU vectors are uploaded:

- `key0` = dark zone (after Simple + white balance)
- `key1Delta` = mid − dark
- `key2Delta` = bright − mid
- `keyLerpData` = linear ramp coefficients from the Range handles

## Per-pixel (Uber shader)

For each pixel:

1. Rec.709 luma of the linear colour
2. Linear saturate ramps → zone weights
3. Blend the three keys
4. Saturation first, then colour × brightness
5. Exposure
6. Narkowicz-form ACES tonemap
7. `pow(·, 1/2.2)`

No LUT. Bloom (when on) is added before the grade. HUD is skipped.

## Confidence

Most of the above is L3 (read from the shipped code and shader). In-game L4 pixel matching remains open for some edge cases.