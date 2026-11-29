# owner-video-gt50-settling-low-tunnel-exit-3152x1440p60

Owner screen recording of a settling test: the same tunnel exit recorded on Low graphic quality, with the camera held still after stepping out (the test Claude suggested: one map, same tunnel exit on Low and on MAX, hold still for 2 seconds after stepping out). Original filename `Screen_Recording_20261129_092310.mp4`. Source: owner upload via Google Drive (ingested 2026-11-29). The paired MAX recording is [`owner-video-gt50-settling-max-tunnel-exit-3152x1440p60`](../owner-video-gt50-settling-max-tunnel-exit-3152x1440p60/). Earlier GT50 gameplay clips: [`owner-video-gt50-low-quality-gBGuRpyoDm0-3152x1440p59.94`](../owner-video-gt50-low-quality-gBGuRpyoDm0-3152x1440p59.94/) and [`owner-video-gt50-max-quality-7t6NfqNcLSw-3152x1440p59.94`](../owner-video-gt50-max-quality-7t6NfqNcLSw-3152x1440p59.94/). Stored as 90 MiB (94,371,840-byte) chunks so it can be cloned without Git LFS (same approach as `apk/A-1/`).

## Join and verify

From this directory:

```bash
cat owner-video-gt50-settling-low-tunnel-exit-3152x1440p60.mp4.part* > owner-video-gt50-settling-low-tunnel-exit-3152x1440p60.mp4 && sha256sum -c SHA256SUMS
```

The joined `.mp4` is only for local use. Do not commit it; this folder holds the chunks, `SHA256SUMS`, and this README.

## Source

H.264+AAC MP4, 3152×1440, 60 fps (container `r_frame_rate` 60/1; 1,068 frames over 18.373 s averages 58.13), 0:18 (container 18.373 s), 65,093,936 bytes, SHA-256 `0a62a758ca1083f0ba822cb21ca372d802f79ed18f4b2057c06d20640e8c6742`. Not transcoded. File tags record `com.android.version=16` and a creation time of 2026-11-29 09:23:29 Asia/Manila; they do not name the device. Device is given as Infinix GT50 Pro (unverified in this file’s metadata; 3152×1440 matches prior GT50 recordings and nothing in the tags contradicts that).

Observation: mid-clip, the Audio and Graphics screen shows Graphic Quality LOW and Frame Rate MAX (Real-Time Shadows, Bloom and Ragdoll are greyed out). Gameplay frames also show an on-screen “GRAPHIC QUALITY: LOW” label. The HUD at the start shows “WAREHOUSE No. 4”.

## Owner context

Observation (owner, 2026-11-29): these two recordings are the Low vs MAX tunnel-exit settling test (same exit, camera held still after stepping out). This README records that statement and the on-screen LOW labels; it does not interpret exposure, adaptation or colour after the exit.

| File | Size (bytes) |
| --- | ---: |
| `.mp4.part000` | 65,093,936 |
| joined `.mp4` (local only) | 65,093,936 |
