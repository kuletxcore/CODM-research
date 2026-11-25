# owner-video-VyoKQwZLPV0-2160p

Owner-supplied in-game evidence video (YouTube `https://youtu.be/VyoKQwZLPV0`). Originally committed on `arena/64e333cf-codm-research` (PR #71) as a raw `evidence/media/owner-video-VyoKQwZLPV0-2160p.mkv`. Re-stored here as a single 90 MiB-or-smaller `.mkv.part000` so it can be cloned without Git LFS (same approach as `apk/A-1/`). The file is under the 90 MiB chunk size, but it is still named `.mkv.part000` because a raw `.mkv` would be captured by the `evidence/media/**/*.mkv` Git LFS rule in `.gitattributes`.

## Join and verify

From this directory:

```bash
cat owner-video-VyoKQwZLPV0-2160p.mkv.part* > owner-video-VyoKQwZLPV0-2160p.mkv && sha256sum -c SHA256SUMS
```

The joined `.mkv` is only for local use. Do not commit it; this folder holds the chunk, `SHA256SUMS`, and this README.

## Source

Stream is 3152×1440, 59.94 fps (19001/317), VP9+Opus, 69.028 s, 73,697,813 bytes, SHA-256 `192b244b9f308aa22a71e460087861690a2ae9b31421267b8d7fdaf414094c52`. Copied verbatim from PR #71; not re-downloaded or transcoded.

| File | Size (bytes) |
| --- | ---: |
| `.mkv.part000` | 73,697,813 |
| joined `.mkv` (local only) | 73,697,813 |
