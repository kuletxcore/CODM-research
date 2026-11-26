# owner-video-filesystem-evidence-A7eWmhNwniw-1440x3152p50

Owner-uploaded evidence video “FILESYSTEM EVIDENCE” (YouTube `https://youtu.be/A7eWmhNwniw`, KuletXCore / `@KuletXCore`, uploaded 2026-11-24). Stored as a single 90 MiB-or-smaller `.mp4.part000` so it can be cloned without Git LFS (same approach as `apk/A-1/`). The file is under the 90 MiB chunk size, but it is still named `.mp4.part000` because a raw `.mp4` would be captured by the `evidence/media/**/*.mp4` Git LFS rule in `.gitattributes`.

## Join and verify

From this directory:

```bash
cat owner-video-filesystem-evidence-A7eWmhNwniw-1440x3152p50.mp4.part* > owner-video-filesystem-evidence-A7eWmhNwniw-1440x3152p50.mp4 && sha256sum -c SHA256SUMS
```

The joined `.mp4` is only for local use. Do not commit it; this folder holds the chunk, `SHA256SUMS`, and this README.

## Source

Downloaded 2026-11-26 with `yt-dlp` 2026.11.23, best mp4 (`401+140` merged): 1440×3152, 50 fps, AV1+AAC, 2:14 (container 133.886 s), 25,955,041 bytes, SHA-256 `80df76b59182d8ee8f0a02474b060527368aa5ac46e9a899c33623f10f09cc7b`. Description is empty. Not transcoded after merge.

| File | Size (bytes) |
| --- | ---: |
| `.mp4.part000` | 25,955,041 |
| joined `.mp4` (local only) | 25,955,041 |
