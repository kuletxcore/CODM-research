# evidence/media/

**Where the video bytes are:** [FOOTAGE_INDEX.md](FOOTAGE_INDEX.md) lists every clip, its chunks on the media branch, its owner Google Drive copy and its verification state (E-0493). `scripts/fetch_footage.sh <clip>` restores one clip into `workspace/footage/` without adding anything to this branch.

Screenshots and recordings that contributors **made themselves** (in-game before/after shots, Customize Color screens), cited from Evidence.md entries by path.

- Name files after the entry: `E-0012-midtones-red-100.png`.
- Keep stills under ~1 MB (crop to the region that matters). They are committed as normal files.
- Video (`.mp4`, `.mov`, `.webm`, `.mkv`) and `.exr` go through Git LFS automatically (`.gitattributes`). Run `git lfs install` once.
- Large owner videos may also be stored as regular Git blobs split into `.mkv.partNNN` chunks of 90 MiB (94,371,840 bytes) or less, with a `README` and `SHA256SUMS` in the same folder (same approach as `apk/A-1/`). Do not commit the joined `.mkv`: `.gitattributes` still sends a raw `.mkv` through Git LFS.
- No other player's gamer tag in frame. No extracted game textures, shaders or LUTs.
