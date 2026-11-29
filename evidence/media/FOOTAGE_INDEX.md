# Footage index: where every evidence video lives, and how to fetch one

Every folder under `evidence/media/` holds only a `README.md` and a `SHA256SUMS` on `arena-slim` and the branches cut from it. The video bytes live elsewhere, so a clone for analysis stays small (`git clone --single-branch --depth 1`). This index, checked on 2026-11-29 (E-0493), says where each clip's bytes are and how to get exactly one of them.

- **Media branch:** `claude/compassionate-lamport-voqpq1` at `6fb8a2b` holds every chunk of all 17 in-branch clips (4.10 GB joined). Do not clone it whole: it also carries `apk/` packs. `scripts/fetch_footage.sh <clip>` keeps a blob-less partial clone in `workspace/footage/cache.git` and downloads only that clip's blobs, then joins and runs `sha256sum -c` against the folder's `SHA256SUMS`.
- **Partial mirrors:** `grok/t19-video-check` (the three night clips) and `arena/64e333cf-codm-research` (the extended clip's 8 parts and a raw, unsplit `owner-video-VyoKQwZLPV0-2160p.mkv`). Every other remote branch holds no video bytes.
- **Google Drive** (owner's `CODM` folder `1_9fcS1d8FWLXqtvBbThJw5w4TUSld5o7`, split uploads under `YouTube-videos-split-90MiB` `1wCkVbXDpvoubSddiMhT-hyKpSm4YIFnh`): 44 Drive files are byte-identical to branch chunks or joined files (Drive's own SHA-256 equals the committed `SHA256SUMS` line), four `Screen_Recording_20261129_*` originals are byte-identical to the GT50 highlights, midtones and settling clips, and **9 clips (12 files, 526 MB) are in Drive only**.
- A sandbox cannot reach `drive.google.com`. Drive-only clips come in through the Google Drive connector (`download_file`, at most 100 MB per file), then `scripts/fetch_footage.sh --verify <clip>`.

## In a branch (17 clips)

| Clip folder | Parts | Joined bytes | Joined SHA-256 | On the media branch | Also in Drive as |
| --- | ---: | ---: | --- | --- | --- |
| `hachwa-high-vs-low-FNfjwdkspfU-1080x1920p60` | 1 | 4,210,249 | `30c734876a5cca03…` | ✓ | joined file in Drive `CODM/` (`1sxpkO7MV3VZrjGKH34HMOoso2X0hZhN9`) |
| `kith-best-settings-to-see-enemies-FpxFdjQg5bg-1920x1080p60` | 3 | 224,675,777 | `46e84031a7b7bd8c…` | ✓ | parts in Drive folder `kith` (`12-Kt9lLN1owtbLwst8_65srq6TyjfTLg`) |
| `owner-video-VyoKQwZLPV0-2160p` | 1 | 73,697,813 | `192b244b9f308aa2…` | ✓ · also `arena/64e333cf-codm-research` (raw unsplit `.mkv`) | joined file in Drive `CODM/` (`1nSWfVJOoDHQduuV56RXvCRSbeqBsw92c`) |
| `owner-video-code-testing-part-1-G4Xz7VuuHNI-3152x1440p59.94` | 3 | 249,652,199 | `06da1b24ee4e2e12…` | ✓ | parts in Drive folder `code-testing part-1` (`1AaLAAUeg2JU19a-Q-LKvTLw8Szp1wHvZ`) |
| `owner-video-code-testing-part-2-ga0q-ObB-NQ-3152x1440p58` | 5 | 423,362,360 | `6cd2617ddf912a97…` | ✓ | parts in Drive folder `code-testing part-2` (`1f0ZDdXbQNfXUpxfXW8YfD4Hb7m3afRsZ`) |
| `owner-video-extended-S0LBDqFiWmM-3152x1440p54.583` | 8 | 744,854,371 | `9b26b0ac91aac9a3…` | ✓ · also `arena/64e333cf-codm-research` | parts in Drive folder `extended` (`1ZgoasEqDKrb98lotujc6HbK_OnYPlg5Z`) |
| `owner-video-filesystem-evidence-A7eWmhNwniw-1440x3152p50` | 1 | 25,955,041 | `80df76b59182d8ee…` | ✓ | joined file in Drive `CODM/` (`1uhxMnPs0RIrQzFdBCzDNi3nK6TqQO9b9`) |
| `owner-video-gt50-highlights-sat-tint-3152x1440p60` | 4 | 361,844,001 | `441a077596c4a2aa…` | ✓ | raw original `Screen_Recording_20261129_133308.mp4` (`1bzPugZDXGnRtQJ11yYCqafG34udBVLKU`) |
| `owner-video-gt50-low-quality-gBGuRpyoDm0-3152x1440p59.94` | 7 | 579,178,798 | `361075d87ed04475…` | ✓ | parts in Drive folder `gt50-low` (`1CGMBq1hziRuGladACTAasa7Mg2kGVddr`) |
| `owner-video-gt50-max-quality-7t6NfqNcLSw-3152x1440p59.94` | 6 | 534,047,345 | `38bd700011db7303…` | ✓ | parts in Drive folder `gt50-max` (`1Krczd0XR2eG6uFnpk-7Sk-qSCVbhFESe`) |
| `owner-video-gt50-midtones-share-export-3152x1440p60` | 2 | 169,156,904 | `7d7e72a064a8778e…` | ✓ | raw original `Screen_Recording_20261129_133948.mp4` (`1zYElPhJlLb2vKN9UbkzM3pc0gZf6AbYt`) |
| `owner-video-gt50-settling-low-tunnel-exit-3152x1440p60` | 1 | 65,093,936 | `0a62a758ca1083f0…` | ✓ | raw original `Screen_Recording_20261129_092310.mp4` (`1RTYlKUeUz9oCVaZIMO0lp4SYNyNhm7nO`) |
| `owner-video-gt50-settling-max-tunnel-exit-3152x1440p60` | 1 | 64,207,905 | `09111e50b6265182…` | ✓ | raw original `Screen_Recording_20261129_092124.mp4` (`1vzcZ-CPa90CI9PjKukOq2zcNHQeGDgaZ`) |
| `owner-video-new-code-testing-N-lKP61yytc-3152x1440p59.94` | 5 | 380,178,541 | `51cdbd7481a24086…` | ✓ | parts in Drive folder `new-code-testing` (`1zSYA5j4rz-YRzIm2cptIzU7Ke3JMY4na`) |
| `owner-video-night-low-CiGdLgUvabM-1920x886p27.91` | 1 | 10,895,345 | `74ce9e8d82fffd78…` | ✓ · also `grok/t19-video-check` | joined file in Drive `CODM/` (`1_FoVJQBrwN1qw3m5cHFyThua1v9j2a0F`) |
| `owner-video-night-max-bRWjjQdxUos-3152x1440p58` | 2 | 160,617,258 | `b79248f55c52f828…` | ✓ · also `grok/t19-video-check` | parts in Drive folder `night-max bRWjjQdxUos` (`15FTcArViOvSvNOqRu0gaY2zqs0zCPx2r`) |
| `owner-video-night-max-iJp3t5TIA0Q-3152x1440p58.80` | 1 | 24,973,951 | `606fdc43008b3157…` | ✓ · also `grok/t19-video-check` | joined file in Drive `CODM/` (`1r1uP1pLFuabcXV8hFSj3nqscOxKTY_6N`) |

## In Google Drive only (9 clips)

Stub folders with README and `SHA256SUMS` (Drive file IDs inside) were added for these, so the scripts and the index can name them. Third-party, uncontrolled footage: L1 support at most.

| Clip folder | Parts | Bytes | SHA-256 | Task |
| --- | ---: | ---: | --- | --- |
| `codm-br-low-vs-max-graphics-verdansk-_GhY3gXh_Jg-1920x1080p60` | 3 | 277,442,123 | `9d16fc870f116387…` | T-19 |
| `realistic-vs-dynamic-vs-standard-graphics-cod-mobile-ZPKEij4V1us-1920x1080p30` | 2 | 131,323,913 | `2c11a201ab881c23…` | T-23 |
| `br-graphic-style-comparison-realistic-vs-standard-vs-nostalgia-TJrXHLnSAZc-360x640p30` | unsplit | 486,087 | `d2776c3033f0084b…` | T-23 |
| `codm-bo6-nuketown-low-vs-high-graphics-UQkYtmbObUI-1080x1920p60` | unsplit | 17,370,554 | `ba7e22cd18f93605…` | T-19 |
| `codm-crash-graphics-before-vs-after-wzm-style-MQT5LbkLsYk-1080x1920p60` | unsplit | 9,035,363 | `a329bb43d45746a1…` | look ref. |
| `codm-low-vs-very-high-graphics-comparison-XvsAT83gQr4-1920x1080p60` | unsplit | 49,589,873 | `4a4e1cc21552d741…` | T-19 |
| `codm-molotov-fire-effects-low-vs-medium-vs-high-vs-very-high-rZ94w93-F5U-360x640p30` | unsplit | 812,958 | `ea711fb5f2da7d80…` | T-19 |
| `codm-night-mode-low-vs-max-graphics-oOE9MZw5sHY-2160x3840p60` | unsplit | 32,061,998 | `8d1e6618805ec856…` | T-19 |
| `codm-rust-graphics-before-vs-after-mw3-pc-style-DG9oc6rvroI-1080x1920p60` | unsplit | 8,302,356 | `b6d2955ee389a249…` | look ref. |

## Keeping branches light

1. Commit only `README.md` + `SHA256SUMS` under `evidence/media/<clip>/` on working branches. Put chunks (`<file>.partNNN`, at most 94,371,840 bytes) on the media branch only, then add the clip to this index.
2. Never print blob sizes in a blob-less clone (`git ls-tree -l`, `git cat-file --batch-check` over every path): that downloads every blob. `fetch_footage.sh` avoids it.
3. Stills: `owner-screenshot-1.jpg` … `owner-screenshot-5.jpg` are about 1.88 MB each, above the ~1 MB guideline in `evidence/media/README.md`. They are cited evidence, so they were not re-encoded here; an owner decision is needed (crop to the cited region, or move them to the media branch).
4. The private Drive also holds the A-1 `.apkm` and A-2 `.xapk`. They are game files: never copy them into a branch other than as the hash-checked `apk/A-n/` chunks (AGENTS.md rule 2).
