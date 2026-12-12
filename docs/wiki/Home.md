# CODM Filter Research Wiki

Welcome to the public research notes on how **Call of Duty: Mobile** computes its Graphic Style / Customize Color colour filters.

This wiki summarises the findings from the companion repository. The full evidence log, scripts, and detailed write-ups live in the [main repo](https://github.com/kuletxcore/CODM-research).

## Quick links

- [How it works](How-It-Works) — plain-language end-to-end description
- [Share code format](Share-Code-Format) — the 22-integer codec
- [Evidence guide](Evidence-Guide) — how to read Evidence.md
- [Filter Lab model](https://github.com/kuletxcore/CODM-research/blob/main/docs/FILTERLAB_MODEL.md) — the fitted preview we tested against

## What was recovered

The colour grade path has been recovered at **L3** (code-level) from the 1.0.60 global build:

- Share codes are 22 integers joined by `_`.
- Four colour keys (Simple + Shadows / Midtones / Highlights) plus Range handles.
- Zone weights are linear Rec.709 luma ramps.
- The Uber shader applies saturation, then colour/brightness, exposure, Narkowicz-form ACES, and gamma 2.2.
- No LUT on the displayed path.
- Bloom is added before the grade.
- The HUD is not graded.

All game binaries have been purged from the public repository and its history.

## Scope

Read-only research into the colour filter only. Not a cheat, mod, or anti-cheat project.

See the [main README](https://github.com/kuletxcore/CODM-research) for full scope, rules, and disclaimer.