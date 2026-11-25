# owner-video-night-max-iJp3t5TIA0Q-3152x1440p58.80

Owner-supplied Night TDM clip, Graphic Quality Max, shorter Forklift Area take (YouTube `https://youtu.be/iJp3t5TIA0Q`). Stored as a single 90 MiB-or-smaller `.mkv.part000` so it can be cloned without Git LFS (same approach as `apk/A-1/`). The file is under the 90 MiB chunk size, but it is still named `.mkv.part000` because a raw `.mkv` would be captured by the `evidence/media/**/*.mkv` Git LFS rule in `.gitattributes`.

## Join and verify

From this directory:

```bash
cat owner-video-night-max-iJp3t5TIA0Q-3152x1440p58.80.mkv.part* > owner-video-night-max-iJp3t5TIA0Q-3152x1440p58.80.mkv && sha256sum -c SHA256SUMS
```

The joined `.mkv` is only for local use. Do not commit it; this folder holds the chunk, `SHA256SUMS`, and this README.

## Source

Downloaded at YouTube's best available quality (format 628 + 140): 3152×1440, ~58.80 fps, VP9+AAC, 36.084 s, 24,973,951 bytes, SHA-256 `606fdc43008b315710a22e2acf0265400e1e5fadb42610d5b8fd9672dea236d6`. Stream-copied into Matroska; not transcoded.
