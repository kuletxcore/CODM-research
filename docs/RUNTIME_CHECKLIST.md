# Runtime checklist for the colour-filter model (T-50, T-34)

Static A-1 reads now fix the arithmetic of the Graphic Style grade (E-0044 to E-0051,
E-0176 to E-0219, E-0231 to E-0382). The items below are the ones that **cannot** be
settled from the binary. They need a device, an owner capture, or a matched pair of
frames. They are written so that each has a falsifiable outcome and an Evidence ID to
extend; do not mark them `L4` from a code read alone.

Nothing here requires running a modified client, and no new game frames belong in the
repo unless the owner records them under `evidence/media/` (rule 2; crop out gamer tags).

## 1. Display output (Q-2 / H-3, E-0215, E-0224, E-0226)

1. On a frame with SGSR or QNSS enabled, check whether `TonemappingRT` is allocated:
   `(chain+0x1a8) & (chain+0x1b0) & 0x40800000` (E-0215, E-0281). A plain match frame
   with both off should have no 8-bit sRGB intermediate.

A GPU capture of the surface format and of the live `_CameraExposure` / `_ExposueOffsetValue`
uniforms is not listed: capture tools need a debuggable or modified app (T-50), which this
research does not use. E-0224 and E-0251 hold the static reads.

## 2. Share-code import (Q-1, T-20b / issue #72)

For each code below, record the toast text and the value reopened in Customize Color:

| Test | Code-derived prediction |
| --- | --- |
| One syntactically bad field in an otherwise valid code | whole code rejected, fields after (and including) the bad one stored as `0` (E-0149) |
| Saturation `2001` in one group | import accepts (Int32, no range check); key caps at `2.0` at render (E-0150, E-0158) |
| Falloff upper value `9000` | import accepts; the ramp is clamped to `5.0` on the shader side (E-0150, E-0158) |
| Negative value in a non-brightness field | accepted by the parser; HSV/ConstrainValue behaviour depends on the field (E-0151, E-0157) |
| Leading zeros, spaces, `+`, trailing `_` | `007`, ` 5 ` and `+5` parse; a 23rd part fails (E-0151) |
| A real exported code | 22 ints, fields `ProfileIdx`, marker, `Range0..3`, Master/Dark/Middle/Bright `hue_tint_bri_sat` (E-0063, E-0180) |

Field 0 outside `0..4` must fall back to unmodified scene defaults even though import
succeeds (E-0156), and the per-mode plan index is separate for MP/BR/DMZ (E-0231, E-0313).

## 3. UI and toggle state (Q-5 / Q-6, E-0227, E-0210)

- BR plan 2, MP plan 0, `ApplyColorLabToPVP` on and off: check what
  `MatchGameUIScene.HasCustomColorProfile` changes on screen. The reader has no direct
  `bl` callers, so this is the only way to identify the user-visible effect (E-0227).
- Lobby Customize Color: confirm that the match-only path is not used in the lobby and
  that the same five plan slots reopen with the saved values (E-0210, E-0231, E-0313).
- Slider labels at raw `0` brightness and hue `1000` (issue #53): the panel mapping is
  compiled into the UI, but the prefab label spans were not read.

## 4. Pixel-level calibration (T-9 / T-34, E-0078)

Two scorers are available: `scripts/score_filter_crop.py` compares the older fixed models ([crop protocol](CROP_CALIBRATION.md)); `scripts/calibrate_footage.py --model webapp --align --json` scores an explicitly supplied companion `codm.ts` on actual stills. Use the latter for a webapp parity claim. E-0457 includes the original owner clips from PR #109, a repeated-frame control and an exact-triplet upper bound. The 96.7% similarity in E-0452 is **not** exact pixel agreement.

**Stock-device comparison (#239):** [Garena JPEG measurements received](GARENA_239_RESULTS.md), including unchanged controls, exact counts/ceiling and signed errors by A1 brightness. The repeated base is not reset; red changes four fields. Do not request the same images or report again. That completes the first JPEG test. The owner's [second upload](GARENA_239_CORRECTED.md) contains only two distinct JPEGs and changes two fields; use the corrected pair page for those files. The v1 second-report model rows are not a score for the new codes. Neither run supplies the native-lossless isolated-field or independent-view test. Neither this crop nor the [previous recording measurements](SCREENSHOT_PARITY.md) can certify all modes or an arbitrary screenshot inverse.

**Audit of the footage already in the repo:** the PR #84 media set holds three night TDM
clips (Low, Max long, Max short; see their READMEs in that branch). They are labelled by
graphics tier and contain no exported share code or neutral/graded pair of the same
scene. They can inform T-19/T-33, but they cannot produce a T-34 calibration result. No
frames were copied or committed here.

## State

This file is the checklist, not evidence of game behaviour. The agent-side part of T-50
is complete; the device steps remain with the owner (issue #170).
