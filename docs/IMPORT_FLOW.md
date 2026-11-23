# In-game share-code import flow

Owner-provided context from 2026-11-23, not a game-file finding. The screen recording is **not** stored in this repository. The evidence entry is [E-0037](../Evidence.md) (L1). It lines up with the Custom 1–5 import UI already named in [E-0018](../Evidence.md), [E-0028](../Evidence.md) and [E-0036](../Evidence.md).

## How to apply a code (owner's steps)

The owner described the import as:

1. **Import → GO**
2. **Select the slot** (the owner used Custom 1)
3. **Paste** the share code
4. **APPLY** after confirmation

Importing **overwrites** that slot's existing plan. In the recording, Custom 1 is highlighted around 0:25; the owner said that is the slot being overridden.

The owner also stated that the [Filter Lab](https://codm.kuletxcore.workers.dev) site's import instructions are accurate (owner statement, not game evidence). Those instructions, in the Filter Lab README section "Using a code in game", are:

> Settings → Audio and Graphics → pick a mode tab (MP Mode, BR Mode, DMZ: Recon, …) → that mode's Graphic Style → Import → Go → choose a Custom slot (1–5), paste into "Enter the Share code", then Apply.

## Detailed path in the recording

The recording starts in the MULTIPLAYER menu and only shows pasting a code (the owner confirmed no slider values were in frame):

- SETTINGS (gear, QUICK MENU) → AUDIO AND GRAPHICS tab → **MP MODE** sub-tab → scroll to **MP MODE GRAPHIC STYLE**. The per-mode tab matches E-0018's per-mode stored values (MP, BR, DMZ, PvE).
- Tap UNFOLD (down arrow) to reveal SHARE and IMPORT rows, each with a GO button.
- A dropdown next to MP MODE GRAPHIC STYLE lists DEFAULT and CUSTOM 1–5.
- IMPORT → GO opens a GRAPHIC STYLE popup: five slots CUSTOM 1–5, a field labelled "Enter the Share code", and an APPLY button.
- Paste the code, confirm (OK), then APPLY. A brief progress bar appears, CUSTOM 1 is highlighted yellow, and green text reads "Successfully applied."
- Back in the menu, the scene looks warmer, more saturated and reddish-orange.
- CUSTOMIZE COLOR has its own GO but was not opened.

## Share-code fragments (partially visible, unverified)

These may be misread from the video. They are consistent with the underscore-separated integer format already documented in E-0002 and [FILTERLAB_MODEL.md](FILTERLAB_MODEL.md) §1 (integers, including negatives, joined by `_`). Because they are truncated, the token count cannot be checked, so they neither confirm nor refute H-1's 22-number layout.

```
start: 500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0...
end:   ...0_1_30_300_1000_1000_190_170_130_240_1000_130_-40_980_131_300_220_1000_0_0_0_1000
```

This is L1 observation only. The Graphic Style parser is still unidentified (E-0019, E-0036).
