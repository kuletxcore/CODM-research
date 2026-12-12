# owner-video-night-low-CiGdLgUvabM-1920x886p27.91

Owner-supplied Night TDM clip, Graphic Quality Low (YouTube `https://youtu.be/CiGdLgUvabM`). Stored as a single 90 MiB-or-smaller `.mkv.part000` so it can be cloned without Git LFS (same approach as `apk/A-1/`). The file is under the 90 MiB chunk size, but it is still named `.mkv.part000` because a raw `.mkv` would be captured by the `evidence/media/**/*.mkv` Git LFS rule in `.gitattributes`.

## Join and verify

From this directory:

```bash
cat owner-video-night-low-CiGdLgUvabM-1920x886p27.91.mkv.part* > owner-video-night-low-CiGdLgUvabM-1920x886p27.91.mkv && sha256sum -c SHA256SUMS
```

The joined `.mkv` is only for local use. Do not commit it; this folder holds the chunk, `SHA256SUMS`, and this README.

## Source and remux

YouTube's best available rendition of this video was 1920×886 at ~27.91 fps (HLS format 270 + audio format 140). No 1440p or higher stream was offered. A stream-copy remux of those source tracks into Matroska failed (`Can't write packet with unknown timestamp` on the HLS video). The committed file is therefore a local transcode of those same source tracks with `ffmpeg` `libx264` CRF 14 and AAC 128 kb/s, 46.230 s, ~1.89 Mbps, SHA-256 `74ce9e8d82fffd78beb4356c35219358c1009e5924c39fa482db04b9f8305159`.
