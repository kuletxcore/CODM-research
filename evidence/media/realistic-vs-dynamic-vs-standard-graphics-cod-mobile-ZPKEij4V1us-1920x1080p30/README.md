# realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30

Third-party YouTube video `ZPKEij4V1us` (`https://youtu.be/ZPKEij4V1us`), saved by the owner to Google Drive. Its title was not recorded; the file name describes it as “realistic vs dynamic vs standard graphics (graphic style presets)”. **Drive only: no branch holds these bytes** (tree scan of all 24 remote branches, 2026-11-29). This folder keeps only this README and `SHA256SUMS`, so a working branch stays small.

- Joined file: `realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4`, 131,323,913 bytes, SHA-256 `2c11a201ab881c230b4816f483e1564b883f64d7135880348bab8de829170313`.
- Where: Drive folder `YouTube-videos-split-90MiB/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30` (`1tzZb9jEifDaJl_0BnpXtbzxizK9RJPQc`).
- Why it is here: T-23 (#70): the shipped Graphic Style presets, side by side. Uncontrolled footage (unknown device, codes, exposure and re-encode), so it can support L1 observations only, never an exact-pixel test.

Verified in the sandbox on 2026-11-29: both parts downloaded with the connector, joined, `sha256sum -c` OK; 4:45.09, H.264 High 1920×1080 30 fps (BT.709, yuv420p) + AAC 44.1 kHz.

| File | Bytes | Drive file ID |
| --- | ---: | --- |
| `realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4.part000` | 94,371,840 | `1NerU83TGr_XurFDB0euwN028mo5rG1TZ` |
| `realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4.part001` | 36,952,073 | `1TRHXy_nCs8Fgq-8C-_aSNOO-D36oB9Ij` |

## Fetch and verify

A sandbox cannot reach `drive.google.com`. With the Google Drive connector, `download_file` each ID above (100 MB limit per file) into `workspace/footage/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30/`, then from the repo root:

```bash
cat workspace/footage/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4.part* > workspace/footage/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30/realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4 && scripts/fetch_footage.sh --verify realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30
```

If this clip is ever committed, store it as `realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30.mp4.part000`… chunks of at most 90 MiB (94,371,840 bytes) on the media branch (see `evidence/media/FOOTAGE_INDEX.md`), never as a joined file: a raw `.mp4` is captured by the Git LFS rule in `.gitattributes`.
