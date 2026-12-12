---
name: owner-clip-analysis
description: Analyse an owner screen recording in evidence/media (code tests, slider panels, graphics tiers, exposure) and record the results. Use when the owner or Grok posts a new clip on PR #109.
---

# Owner clip analysis

## Scope

Colour filter only (AGENTS.md rule 1). If a lead turns towards gameplay advantage, anti-cheat, integrity checks, packers, network, account or store code, patching or a modified client, drop it and don't record it. Rewording it doesn't change that.

## Get the clip

1. Read the clip folder's README.md for the join command, device, quality tier and stated code.
   Clips are stored as 90 MiB `.part*` chunks under a descriptive folder name (to stay under GitHub's 100 MB file limit), not under their original filenames and not in LFS. To find a clip by its original name (e.g. `Screen_Recording_...`), grep the READMEs: `grep -l "<name>" evidence/media/*/README.md`.
2. Join the parts into your own subfolder of the scratchpad, never inside the repo, and verify with `sha256sum -c SHA256SUMS`. Other agents may be using the same clip, so never delete their folders.
3. Never commit the joined file, frames or crops (AGENTS.md rule 2). Crop out gamer tags.
4. Delete the joined file and crops when done. Disk is a fixed allowance, so do one clip at a time.

## Measure

- Brightness and colour curves: every frame at the native rate, downscaled (for example `ffmpeg -i in.mp4 -vf scale=160:-1,format=gray -f rawvideo -` into numpy). Never 1 fps for curves.
- Look at crops at 10 fps or more for 3 s on each side of every event.
- Mask the HUD, and use a fixed region of the scene as a reference.
- Separate the camera moving from the picture changing: check stillness with frame differences before you call a change exposure or grading.
- Auto-exposure runs on both Low and MAX, with a time constant of about 0.6–0.7 s (E-0440). Before you attribute a brightness change to a slider, use a held-still window or compare band ratios.
- Known lookalikes: menu cuts and pause dims (one frame), night-vision goggles (a linear fade over about 1 s), killcam, MVP screen, weapon swaps, camera pans.

## Read the panel

- Labels: brightness raw/20 + 50, saturation raw/20, tint raw/10, rounded to the nearest whole number (E-0431). Tint has a 1 % floor.
- Hue = swatch index × 125 + slider × 1.25 (E-0445).
- An imported code reaches the match only after a slot re-select or a Customize Color panel open and close (E-0416 to E-0420). Edits made in the panel show live.
- Check each field you can read against the stated code, and list the fields you can't read.

## Compare with the model

`scripts/calibrate_footage.py` gives error per channel and per brightness band against `scripts/grade_reference.py`. Report the signed error by band. Make no L4 claim.

## Record

Record the owner's stated settings, map and device as an L0 entry. Results from the footage are L1 or L2. Say what the clip cannot answer, and add the shot it would need to the T-50 row. Then follow the `evidence-entry` skill.
