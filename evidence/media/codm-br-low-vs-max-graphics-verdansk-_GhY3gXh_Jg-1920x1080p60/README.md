# codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60

Third-party YouTube video `_GhY3gXh_Jg` (`https://youtu.be/_GhY3gXh_Jg`), saved by the owner to Google Drive. Its title was not recorded; the file name describes it as “codm battle royale low vs max graphics, verdansk”. **Drive only: no branch holds these bytes** (tree scan of all 24 remote branches, 2026-11-29). This folder keeps only this README and `SHA256SUMS`, so a working branch stays small.

- Joined file: `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4`, 277,442,123 bytes, SHA-256 `9d16fc870f1163872338237f6002c5bf7440799b280e93e1c356215d1c251d28`.
- Where: Drive folder `YouTube-videos-split-90MiB/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60` (`1gM-b2CZSYANXcQ6DxYdHkMJAhg9lSote`).
- Why it is here: T-19 (#59): what the Low and Max tiers change in the tone map and grade. Uncontrolled footage (unknown device, codes, exposure and re-encode), so it can support L1 observations only, never an exact-pixel test.

| File | Bytes | Drive file ID |
| --- | ---: | --- |
| `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4.part000` | 94,371,840 | `1YyiuCTQ5M3bvXESokp_vOJpjXNFKdAlT` |
| `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4.part001` | 94,371,840 | `1xCkzvbBwlJ0t-Uu-5CfD1c7zHlvBjoQf` |
| `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4.part002` | 88,698,443 | `1JFpTm432g1omOmI3021jlgghZWN99k4y` |

## Fetch and verify

A sandbox cannot reach `drive.google.com`. With the Google Drive connector, `download_file` each ID above (100 MB limit per file) into `workspace/footage/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60/`, then from the repo root:

```bash
cat workspace/footage/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4.part* > workspace/footage/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60/codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4 && scripts/fetch_footage.sh --verify codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60
```

If this clip is ever committed, store it as `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60.mp4.part000`… chunks of at most 90 MiB (94,371,840 bytes) on the media branch (see `evidence/media/FOOTAGE_INDEX.md`), never as a joined file: a raw `.mp4` is captured by the Git LFS rule in `.gitattributes`.
