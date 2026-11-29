# owner-video-gt50-highlights-sat-tint-3152x1440p60

Owner screen recording that answers Claude’s open footage ask **#51**: whether Highlights saturation and tint change the picture. Original filename `Screen_Recording_20261129_133308.mp4`. Source: owner upload via Google Drive (ingested 2026-11-29). The paired midtones / share-export recording is [`owner-video-gt50-midtones-share-export-3152x1440p60`](../owner-video-gt50-midtones-share-export-3152x1440p60/). Stored as 90 MiB (94,371,840-byte) chunks so it can be cloned without Git LFS (same approach as `apk/A-1/`).

## Join and verify

From this directory:

```bash
cat owner-video-gt50-highlights-sat-tint-3152x1440p60.mp4.part* > owner-video-gt50-highlights-sat-tint-3152x1440p60.mp4 && sha256sum -c SHA256SUMS
```

The joined `.mp4` is only for local use. Do not commit it; this folder holds the chunks, `SHA256SUMS`, and this README.

## Source

H.264+AAC MP4, 3152×1440, 60 fps (container `r_frame_rate` 60/1; 5,974 frames over 101.112900 s averages 59.08), 1:41 (container 101.112900 s), 361,844,001 bytes, SHA-256 `441a077596c4a2aa582574dc7649d803383041912d550b70c17e3b985232c03f`. Not transcoded. File tags record `com.android.version=16` and a creation time of 2026-11-29 13:34:49 Asia/Manila; they do not name the device. Device is given as Infinix GT50 Pro (unverified in this file’s metadata; 3152×1440 matches prior GT50 recordings and nothing in the tags contradicts that).

## Observation

- The clip opens on Audio and Graphics with Graphic Quality MAX, Frame Rate MAX, and Anti-Aliasing, Real-Time Shadows, Bloom and Ragdoll ON. MP Mode Graphic Style is CUSTOM 1; Share and Import are visible.
- A brief browser overlay shows Filter Lab on a DEFAULT card with a COPY CODE control, then a Claude session listing the open asks (#51 Highlights saturation/tint; T-20b slider export and space-in-code; Midtones red E-0423 vs E-0406).
- Customize Color Config #1 is opened, then Advanced with VIEW DETAILS Highlights checked (Shadows and Midtones unchecked). Highlights sliders are swept while the camera looks at a bright warehouse interior / sky, including SATURATION and TINT (and later BRIGHTNESS). Sampled points include SATURATION 50 / TINT 1, SATURATION 94 / TINT 1, SATURATION 100 / TINT 57, SATURATION 0 / TINT 100 / BRIGHTNESS 50, later SATURATION 0 / TINT 100 / BRIGHTNESS 42, and SATURATION 100 / TINT 100 / BRIGHTNESS 10, with a cyan swatch selected in the later Highlights pass. The panel is closed and reopened during the clip.
- The recording ends with the device recorder overlay (XBOOST AI) at 1:34 PM.
- The 22-int share code below was not clearly readable on the sampled frames of this clip. The companion recording is the one that shows Generate Share Code / Copied to Clipboard.

This README records what is on screen. It does not interpret whether Highlights saturation or tint change the picture.

## Owner context

Observation (owner, 2026-11-29): these two recordings respond to Claude’s open footage asks (#51 Highlights saturation and tint; T-20b, a code exported from the sliders checked against its own panel, and whether a code containing a space actually draws; Midtones red, where the model and the game disagree in opposite directions in E-0423 vs E-0406, and the open question is which pixels the game treats as Midtones). The owner also notes that one of the videos should have this code:

`0_1_50_150_1000_1100_0_23_0_1000_0_9_0_1000_578_1000_667_1343_0_0_0_1000`

That string is recorded here as the owner stated it. It was not clearly readable on the sampled frames of this clip; see the companion README for the share-export toast.

| File | Size (bytes) |
| --- | ---: |
| `.mp4.part000` | 94,371,840 |
| `.mp4.part001` | 94,371,840 |
| `.mp4.part002` | 94,371,840 |
| `.mp4.part003` | 78,728,481 |
| joined `.mp4` (local only) | 361,844,001 |
