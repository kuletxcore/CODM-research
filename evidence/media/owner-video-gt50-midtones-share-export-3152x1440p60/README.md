# owner-video-gt50-midtones-share-export-3152x1440p60

Owner screen recording of a Midtones slider pass followed by a Graphic Style share-code export (T-20b: a code exported from the sliders). Original filename `Screen_Recording_20261129_133948.mp4`. Source: owner upload via Google Drive (ingested 2026-11-29). The paired Highlights saturation/tint recording (#51) is [`owner-video-gt50-highlights-sat-tint-3152x1440p60`](../owner-video-gt50-highlights-sat-tint-3152x1440p60/). Stored as 90 MiB (94,371,840-byte) chunks so it can be cloned without Git LFS (same approach as `apk/A-1/`).

## Join and verify

From this directory:

```bash
cat owner-video-gt50-midtones-share-export-3152x1440p60.mp4.part* > owner-video-gt50-midtones-share-export-3152x1440p60.mp4 && sha256sum -c SHA256SUMS
```

The joined `.mp4` is only for local use. Do not commit it; this folder holds the chunks, `SHA256SUMS`, and this README.

## Source

H.264+AAC MP4, 3152×1440, 60 fps (container `r_frame_rate` 60/1; 3,356 frames over 56.828867 s averages 59.05), 0:57 (container 56.828867 s), 169,156,904 bytes, SHA-256 `7d7e72a064a8778ee31b3a1e8d72e832375d02db7841da45abb7f310d919d2ff`. Not transcoded. File tags record `com.android.version=16` and a creation time of 2026-11-29 13:40:45 Asia/Manila; they do not name the device. Device is given as Infinix GT50 Pro (unverified in this file’s metadata; 3152×1440 matches prior GT50 recordings and nothing in the tags contradicts that).

## Observation

- The clip opens on Audio and Graphics with Graphic Quality MAX, Frame Rate MAX, and Anti-Aliasing, Real-Time Shadows, Bloom and Ragdoll ON. MP Mode Graphic Style is CUSTOM 1.
- Customize Color is opened, then Advanced. Sampled frames show VIEW DETAILS Shadows checked first (red swatch, HUE 0, TINT 1, SATURATION 50, BRIGHTNESS 50), then Midtones with the red swatch at those same slider values, then Midtones with other swatches. A later Midtones pass uses a cyan swatch with larger slider changes (sampled points include HUE 62 / TINT 64 / SATURATION 50 / BRIGHTNESS 50; HUE 62 / TINT 100 / SATURATION 36 / BRIGHTNESS 50; HUE 62 / TINT 100 / SATURATION 32 / BRIGHTNESS 82; and HUE 62 / TINT 100 / SATURATION 67 / BRIGHTNESS 83 with a SAVED toast). The camera is held on a warehouse interior looking toward the far exit / sky.
- After SAVE, the pause menu is opened, then Audio and Graphics again. SHARE GO opens the Graphic Style picker (CUSTOM 1 selected). Generate Share Code is pressed; the game shows “Copied to Clipboard”. The 22-int digit string itself is not clearly readable on the sampled frames (only the clipboard toast).
- An import of a code containing a space, and a re-check of an exported code against its own Customize Color panel, were not seen in the sampled frames of either this clip or the Highlights companion.
- The recording ends with the device recorder overlay (XBOOST AI) at 1:40 PM.

This README records what is on screen. It does not interpret which pixels the game treats as Midtones, or whether the exported clipboard contents match the owner-stated code below.

## Owner context

Observation (owner, 2026-11-29): these two recordings respond to Claude’s open footage asks (#51 Highlights saturation and tint; T-20b, a code exported from the sliders checked against its own panel, and whether a code containing a space actually draws; Midtones red, where the model and the game disagree in opposite directions in E-0423 vs E-0406, and the open question is which pixels the game treats as Midtones). The owner also notes that one of the videos should have this code:

`0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000`

That string is recorded here as the owner stated it. This is the clip that shows Generate Share Code / Copied to Clipboard after the Midtones pass; the 22-int string was not clearly readable on the sampled frames.

| File | Size (bytes) |
| --- | ---: |
| `.mp4.part000` | 94,371,840 |
| `.mp4.part001` | 74,785,064 |
| joined `.mp4` (local only) | 169,156,904 |
