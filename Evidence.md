# Evidence log

The single record of what this project knows about how CODM's colour filters work, and how strongly it knows it. Every conclusion in the README, the docs or the companion [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) should trace back to an entry here.

> Fan-made research, not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. Apart from A-1's two code splits, chunked under `apk/A-1/` while this repo is private, no game files, assets or decompiled source are stored here; excerpts are kept to the few lines a claim needs.

## How to use this log

- **Append, don't rewrite.** Entries are never deleted. If a later entry disproves an earlier one, add the new entry and set the old one's `Status` to `superseded by E-XXXX` or `refuted by E-XXXX`.
- **One claim per entry.** If you found three things, write three entries.
- **Say what you saw, not what you guess.** Inference goes in `Interpretation`, clearly separate from `Observation`.
- **Make it reproducible.** Another agent must be able to repeat the step from `Method` alone: artifact hash, path inside the artifact, tool and version, the exact query or command.
- **Next ID:** take the highest `E-` number on `main` and add one. If two open PRs pick the same number, the one merged second renumbers (CI fails on duplicates).
- `python3 scripts/check_evidence.py` checks the format; CI runs it on every push.

### Confidence levels

| Level | Meaning | Example |
| --- | --- | --- |
| **L0 Hypothesis** | Untested idea, or a claim from outside this project. | "It is probably Unity's colour grading." |
| **L1 Observed** | Measured from the running game's output (screenshots, exported codes) but not tied to code. | Filter Lab's calibration fits. |
| **L2 Artifact** | Found in a shipped file: a string, symbol, class name, metadata entry, asset name. Shows something *exists*, not what it does. | A shader named `…ColorGrading…` in an asset bundle. |
| **L3 Code** | Read from decompiled code or shader source: shows *what it does*. | The shader multiplies by a tint colour in linear space. |
| **L4 Confirmed** | L3 code behaviour reproduced against in-game output (a Filter Lab preview built from it matches game screenshots within noise). | |

### Entry format

Copy this block for each finding and replace every `<…>`. The first eight fields (Date to Observation) are required; Location, Excerpt, Interpretation and Relates to are optional. The check script enforces this.

```markdown
### E-0000: <one-line claim>
- **Date**: YYYY-MM-DD
- **Contributor**: <human or agent/model name>
- **Level**: L0 | L1 | L2 | L3 | L4
- **Status**: open | supported | superseded by E-XXXX | refuted by E-XXXX
- **Question**: Q-n (from docs/PROGRESS.md)
- **Artifact**: <A-n from the artifact register> or "n/a (external)" or, for L0–L2 tooling facts only, "n/a (tooling)"
- **Method**: <tool + version, exact command or REA tool call and arguments>
- **Observation**: <what was seen, no interpretation>
- **Location**: <path inside the artifact, class/method, offset, asset path id>
- **Excerpt**: <≤15 lines of code/strings, only if needed>
- **Interpretation**: <what it probably means>
- **Relates to**: <supports/contradicts H-n, E-n>
```

Artifact rules: L3 and L4 entries must cite an artifact-register ID (`A-1`) or a SHA-256, because a code-level claim without the exact file behind it can't be re-checked. L2 may also use `n/a (tooling)` for facts about the analysis tools themselves.

## Artifact register

Every file analysed gets a row before any entry cites it. Hashes come from `sha256sum` on the untouched download.

| ID | File | Version | Source | SHA-256 | Obtained | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| A-1 | `com.activision.callofduty.shooter_1.0.60-17120_2arch_5feat_1476a746535d7566dc220cdcd69c7e6b_apkmirror.com.apkm` (APKMirror bundle, 2,124,396,960 bytes) | 1.0.60, versionCode 17120, min API 24, arm64-v8a + armeabi-v7a | **Primary source:** [APKMirror release page](https://www.apkmirror.com/apk/activision-publishing-inc/call-of-duty-legends-of-war/call-of-duty-mobile-1-0-60-release/call-of-duty-mobile-1-0-60-android-apk-download/): download it yourself in a browser. Then `scripts/fetch_apk.sh <file or URL>` verifies it | `639d19284f86ff282e82cd6e06edbeed5418043393ff9d0ccbc28867ebce92f9` | 2026-11-23 | Hash matches the SHA-256 the owner's upload reported. Splits are A-1.1 to A-1.8. |
| A-1.1 | `base.apk` (in A-1) | 1.0.60 | A-1 | `938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300` | 2026-11-23 | 93,185,940 bytes |
| A-1.2 | `split_config.arm64_v8a.apk` (in A-1) | 1.0.60 | A-1 | `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef` | 2026-11-23 | 125,960,353 bytes; native libraries for arm64 |
| A-1.3 | `split_config.armeabi_v7a.apk` (in A-1) | 1.0.60 | A-1 | `3a4af22cf2b067134940be04f770fb7b95a35f217787a9d5a1b19d04744589b3` | 2026-11-23 | 107,835,381 bytes |
| A-1.4 | `split_AssetPackMain.apk` (in A-1) | 1.0.60 | A-1 | `cf4df60d5ee602ea7738fb08923b3989436437a8d2e0425e089a5edd6b016286` | 2026-11-23 | 883,810,996 bytes |
| A-1.5 | `split_AssetPackPatch1.apk` (in A-1) | 1.0.60 | A-1 | `b00ead8b529fa62aca8784a3ec04b8088d7682d3080421936ef7ae3b7cfbb92a` | 2026-11-23 | 675,979,991 bytes |
| A-1.6 | `split_AssetPackConfig.apk` (in A-1) | 1.0.60 | A-1 | `4ba53a6a74f58f3e0487aef3ab2e37e5f9ce692ebb70daac3b8e676b0eb716a1` | 2026-11-23 | 50,225,626 bytes |
| A-1.7 | `split_AssetPackAudioLQ.apk` (in A-1) | 1.0.60 | A-1 | `163df32030141a61d1302257a2d1a9da926a4cc8da4c0e0a9bb16c2a06cf3bf9` | 2026-11-23 | 225,678,709 bytes; audio, likely irrelevant |
| A-1.8 | `split_AssetPackVideo.apk` (in A-1) | 1.0.60 | A-1 | `b2694e2e0ad280ce3e7ec6936b22975d0f367bfe8c6bec1ad5e6e9b13c5b91dc` | 2026-11-23 | 39,406,042 bytes; video, likely irrelevant |
| A-2 | `Call+of+Duty®_+Mobile+-+Garena_1.6.59_APKPure.xapk` (APKPure XAPK, 2,392,662,682 bytes) | Garena SEA edition `com.garena.game.codm` 1.6.59, versionCode 28100, min SDK 23, target SDK 36, arm64-v8a only | [APKPure](https://apkpure.com/search?q=com.garena.game.codm); a copy came from the owner | `d734e3d5dc9bf1c640fe520e433653ba1bb916c82950222ba8d6eb25f6fa521f` | 2026-11-23 | Secondary, for comparison with A-1 only. Splits: `com.garena.game.codm.apk`, `config.arm64_v8a.apk`, and the same five asset packs as A-1 (Main, Patch1, Config, AudioLQ, Video). Split hashes not yet recorded. |
| A-2.1 | `com.garena.game.codm.apk` (in A-2) | 1.6.59 | A-2 | `6c819169a2ca9cd01c23285fe52945f93d92abaedb1f7926da68290b150e886c` | 2026-11-23 | 90,281,941 bytes; base APK (holds `global-metadata.dat`) |
| A-2.2 | `config.arm64_v8a.apk` (in A-2) | 1.6.59 | A-2 | `23766431e05e11d5bb8377b2a888804b6df58af01364988705fe7c40001af4f2` | 2026-11-23 | 117,985,207 bytes; native libraries (`libunity.so` 259,122,456 bytes) |

## Hypotheses under test

These are the claims the research sets out to confirm or refute. H-1 to H-8 come from Filter Lab's README and its calibration notes ([docs/AFTER-MERGE.md §7](https://github.com/kuletxcore/CODM-share-code-generator/blob/main/docs/AFTER-MERGE.md#7-calibrating-the-preview)), fitted to in-game screenshots. They are **L1** at best until code backs them.

| ID | Claim | Current level | Entries |
| --- | --- | --- | --- |
| H-1 | The share code is 22 integers: preset slot, enabled, 4 Range values (shadows handle, shadows falloff, highlights handle, highlights falloff), then 4 groups (Simple, Shadows, Midtones, Highlights) of `hue_tint_brightness_saturation`. | L1 | E-0002 |
| H-2 | Hue is stored as `swatch × 125 + slider × 1.25` over 8 swatches 45° apart. | L1 | E-0002 |
| H-3 | Grading runs in linear HDR light **before** a Reinhard-style tone map (`v = l / (1 − l)` undoes it). | L1 | E-0003, E-0022 |
| H-4 | Tint multiplies by a per-swatch colour with weight `1 − (1 − tint/100)^1.5`; the swatch colours are not a plain hue wheel. | L1 | E-0003 |
| H-5 | A Shadows/Midtones/Highlights tint also darkens, by an amount that depends on the swatch's luminance. | L1 | E-0003 |
| H-6 | Saturation is applied before tint; Saturation 100 ≈ 1.75× chroma. | L1 | E-0003 |
| H-7 | Brightness is an exposure gain: 0 is black, linear rise above 50 to ≈2.4× at 100 (≈3.3× for Shadows). | L1 | E-0003 |
| H-8 | Range handles are positions in linear light; with the default highlights range (1000, 1500) the Highlights group has no effect. | L1 | E-0003, E-0021 |
| H-9 | The game is built on Unity with IL2CPP, so filter logic splits between C# (compiled native code + `global-metadata.dat`) and shaders/LUTs in asset bundles. Refined by E-0008: there is no `libil2cpp.so`; the compiled code is most likely inside a 275 MB `libunity.so`. | L2 | E-0004, E-0008, E-0010, E-0011 |
| H-10 | The filter is built on Unity's own "Shadows, Midtones, Highlights" colour adjustment (which also has 4 range values: shadows start/end, highlights start/end), probably baked into a LUT. | L0 | E-0004, E-0021, E-0022, E-0023 |

## Entries

### E-0001: REA 6.10.1 exposes Android, IL2CPP and Unity asset tools suitable for this research
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L2
- **Status**: supported
- **Question**: Q-0
- **Artifact**: n/a (tooling): npm `rea-agents@6.10.1`
- **Location**: MCP `tools/list` response
- **Method**: `npx -y rea-agents@6.10.1 setup --yes --client claude_code`, then an MCP stdio handshake (`initialize`, `tools/list` with pagination) against `rea mcp` using protocol 2025-06-18.
- **Observation**: Server reports `{"name":"rea","version":"6.10.1"}` and 263 tools. Relevant ones include `inspect_android_package`, `decode_android_resources`, `inspect_apktool_client`, `search_android_classes`, `inspect_android_class`, `inspect_android_method`, `trace_android_references`, `inspect_android_jni_bindings`, `inspect_apk_signature`, `inspect_il2cpp_metadata`, `inspect_asset_catalog`, `inspect_native_load_image`. `rea doctor` reports Node 22.23.5 and Ubuntu 24.04 healthy, and no native engine configured (Ghidra, JADX, IDA, Hopper, Kuna).
- **Interpretation**: The pipeline needed for a Unity/IL2CPP Android title is present in REA; JADX and Ghidra still have to be supplied (docs/PREPWORK.md).
- **Relates to**: H-9

### E-0002: Share-code layout and hue encoding as established by Filter Lab
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): CODM-share-code-generator `README.md` § "Share code format", `src/lib/codm.ts` `encode`/`decode`
- **Method**: Read the companion repository at its default branch on 2026-11-23.
- **Observation**: The README documents 22 `_`-joined integers with ranges per field, marks most of them "confirmed in game", and states the format was "worked out from shared codes and in-game screenshots, not from an official spec". An all-100 export reads `125_1000_1000_2000` per group; both Range handles at the ends write `0_100_1000_1100`.
- **Interpretation**: Strong observational basis for H-1 and H-2, but the internal field names, storage type (int vs float/1000) and any clamping the game applies are unknown until the parser is found in code.
- **Relates to**: supports H-1, H-2

### E-0003: Filter Lab's calibrated colour model (fitted to before/after screenshots)
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L1
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: n/a (external): CODM-share-code-generator `docs/AFTER-MERGE.md` §7, `src/lib/codm.ts` (`gradePlan`, `applyGrade`, `gameHue`, `tintWeight`, `briGain`, `zoneDim`)
- **Method**: Read the companion repository on 2026-11-23.
- **Observation**: Single-setting screenshot tests on two phones (Oppo F11 Low, Infinix GT50 Pro Max) fit a model that grades in linear HDR light before a Reinhard-style tone map, with per-pixel mean error falling to about 2–15 (0–255) from 3–134 unmodelled. A real Reddit code tried on Terminal gives mean error 7.2 against 11.3 for "no change". Stated gaps: the Highlights band shape with a moved handle, and zone darkening measured for red and cyan only.
- **Interpretation**: A good empirical target for the code-level search. Each exponent and constant (1.5, 1.75, 2.4, 3.3, the swatch RGB table) is a fit, so finding the real constants in a shader or C# method would move H-3 to H-8 to L3.
- **Relates to**: supports H-3, H-4, H-5, H-6, H-7, H-8

### E-0004: CODM's engine is not yet established from the artifact
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L0
- **Status**: open
- **Question**: Q-0
- **Artifact**: n/a (external)
- **Method**: None yet: recorded so the first APK pass checks it before anything else.
- **Observation**: No artifact has been inspected. H-9 (Unity + IL2CPP) is general public knowledge about the game, not something this project has verified. H-10 is a structural guess: Unity's Shadows/Midtones/Highlights effect has four range parameters, and CODM's share code has four Range values.
- **Interpretation**: The first L2 check is the APK's `lib/arm64-v8a/` listing (`libunity.so`, `libil2cpp.so`) and `assets/bin/Data/Managed/Metadata/global-metadata.dat`. If those are missing, the plan in docs/DECOMPILATION_PLAN.md changes.
- **Relates to**: H-9, H-10

### E-0005: REA 6.10.1 refuses to start on the Arena image's Node 22.22.3; an npm-installed Node 22.23.4 fixes it
- **Date**: 2026-11-23
- **Contributor**: Arena agent (Claude), Arena sandbox
- **Level**: L2
- **Status**: supported
- **Question**: Q-0
- **Artifact**: n/a (tooling): npm `node-linux-x64@22.23.4` and `rea-agents@6.10.1`
- **Method**: `npx -y rea-agents@6.10.1 doctor` on the image's Node v22.22.3; then `npm install --no-audit node-linux-x64@22.23.4` into `workspace/tools/node`, that `bin/` prepended to `PATH`, `doctor` again; then an MCP stdio handshake (`initialize` with protocol 2025-06-18, `tools/list`) against `npx -y rea-agents@6.10.1 mcp`.
- **Observation**: On Node 22.22.3 REA prints `REA requires Node.js 22.x (>=22.23.4), 24.x (>=24.22.1), 26.12.1+, this process runs Node.js 22.22.3` and stops. After the npm package (183 MB installed) is on `PATH`, `doctor` reports `node: ok 22.23.4`, `host: debian 12`, and `missing_analysis_engine` for ghidra, jadx, hopper, ida-registration and kuna-installation. The handshake returns `{"name":"rea","version":"6.10.1"}` and 263 tools, including `inspect_android_package`, `inspect_il2cpp_metadata`, `inspect_asset_catalog`, `search_android_classes` and `inspect_apk_signature`.
- **Location**: `workspace/tools/node/node_modules/node-linux-x64/bin/node`; npm registry tarball
- **Interpretation**: an unprivileged sandbox can run REA when `nodejs.org` is unreachable, because the npm registry carries the compiled binary. The same trick (a `*-linux-x64` node package) is the cheapest fix anywhere `apt` is unavailable. The missing engines are covered by E-0007.
- **Relates to**: extends E-0001, T-2, T-5

### E-0006: An Arena agent sandbox cannot ingest A-1: egress is allowlisted and the Drive connector base64s downloads into the model context
- **Date**: 2026-11-23
- **Contributor**: Arena agent (Claude), Arena sandbox
- **Level**: L2
- **Status**: supported
- **Question**: Q-0
- **Artifact**: n/a (tooling): Arena sandbox egress and the `google_drive` connector's `download_file`
- **Method**: `curl -s -o /dev/null -w '%{http_code}'` against each host from the sandbox shell; `google_drive` `list_files` on the owner's folder and `get_file` on the bundle; the connector's own tool description for the size cap.
- **Observation**: HTTP 000 (no route) for `apkmirror.com`, `apkpure.com`, `filebin.net`, `drive.google.com`, `drive.usercontent.google.com` and `storage.googleapis.com`; 200 for `registry.npmjs.org`, `pypi.org` and `github.com`, while `objects.githubusercontent.com` and `raw.githubusercontent.com` return 000, so GitHub release assets do not arrive either. The connector sees the bundle as 2,124,396,960 bytes, name `com.activision.callofduty.shooter_1.0.60-17120_2arch_5feat_1476a746535d7566dc220cdcd69c7e6b_apkmirror.com.apkm`, `can_download: true`, and `download_file` returns raw bytes base64-encoded with a 100 MB cap.
- **Location**: `google_drive` connector `list_files`/`get_file`; sandbox shell
- **Interpretation**: a 2.0 GiB bundle cannot reach the workspace through either route: the shell has no route to a file host, and the connector inlines the bytes into the agent's context. Bytes have to arrive as a workspace attachment, or be analysed where the file already is. docs/PREPWORK.md §3 assumes a reachable host and needs this case added; `scripts/fetch_apk.sh` cannot verify a file it never receives.
- **Relates to**: T-3 (A-1), T-4, T-10

### E-0007: Neither JADX 0.7.1 nor Ghidra can be supplied in an Arena sandbox; the Python stack can be
- **Date**: 2026-11-23
- **Contributor**: Arena agent (Claude), Arena sandbox
- **Level**: L2
- **Status**: supported
- **Question**: Q-0
- **Artifact**: n/a (tooling): PyPI `lief` 1.0.0, `androguard` 4.1.4, `UnityPy` 1.25.4, `jdk4py` 25.0.5.1; npm `jadx-headless-mcp` 0.7.0 and `jadx-mcp` 1.4.1
- **Method**: `java -version`; `pip install lief androguard UnityPy`; `pip download --no-deps jdk4py`; `npm view` / `npm pack` on the two JADX wrappers; `curl` against `repo1.maven.org`, `plugins.gradle.org`, `services.gradle.org` and `dl.google.com`; `rea doctor`.
- **Observation**: no `java` on the image. Python 3.11.2 with `lief` 1.0.0-d05b3499b, `androguard` 4.1.4 and `UnityPy` 1.25.4 installs cleanly from PyPI, and `jdk4py` 25.0.5.1 (a 35.7 MB wheel containing a JDK) downloads. Maven Central, Gradle and `dl.google.com` return 000, so a `jadx` build for Maven coordinates or a Ghidra release cannot be fetched; `npm pack jadx-headless-mcp@0.7.0` yields only `cli.js` (no JAR), and `jadx-mcp@1.4.1` bundles a 43.7 MB `jadx-mcp.jar`, which is a different project from the `jadx-headless-mcp` 0.7.1 REA pins by SHA-256. `rea doctor` still fails `jadx` and `ghidra`.
- **Location**: sandbox image; PyPI and npm registry tarballs
- **Interpretation**: the Java/DEX decompiler layer and native decompilation are out of reach here, so runbook steps 2 and 5 cannot run in this sandbox. LIEF, androguard and UnityPy do cover runbook steps 1, 3 and 6 at name/metadata level (L2), so T-4 is answerable Python-only once the bytes exist. A JDK is obtainable (`jdk4py`), so the JADX gap is the JAR, not Java.
- **Relates to**: E-0001, E-0005, T-4, T-5

### E-0008: A-1's code is in base.apk + the arm64 split; there is no libil2cpp.so, and libunity.so is 275 MB
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-1 (splits A-1.1, A-1.2); cross-checked on A-2 (A-2.1, A-2.2)
- **Location**: zip central directories of every split; no file contents read
- **Method**: `unzip -Z1` / `unzip -l` on each split extracted from the `.apkm` (and from the A-2 `.xapk`), grepping for `libil2cpp.so`, `libunity.so`, `global-metadata.dat`, `globalgamemanagers`, and counting top-level folders.
- **Observation**: `base.apk` (A-1.1) holds `assets/bin/Data/Managed/Metadata/global-metadata.dat` (63,951,972 bytes) and `assets/bin/Data/globalgamemanagers`, 231 entries under `assets/bin/Data`. `split_config.arm64_v8a.apk` (A-1.2) holds 55 entries; the largest is `lib/arm64-v8a/libunity.so` at 274,610,392 bytes. No split contains a file named `libil2cpp.so`. A-2 has the same pattern: `global-metadata.dat` in its base APK, no `libil2cpp.so`, and a 259,122,456-byte `libunity.so`. The audio, video and armeabi-v7a splits hold sound banks, `.mp4` files and a 32-bit copy of the libraries.
- **Interpretation**: The usual `libil2cpp.so` + `global-metadata.dat` pairing is not present as two files. A stock `libunity.so` is a few tens of MB, so a 275 MB one most likely has the IL2CPP-compiled game code linked in. Tools that look for `libil2cpp.so` by name will report it missing; point them at `libunity.so` instead. Code-level work (T-6, T-7) needs only A-1.1 + A-1.2 (~210 MB compressed in the bundle).
- **Relates to**: refines H-9; E-0004; T-4, T-6, T-10

### E-0009: A-1's large asset packs are custom .pak archives, not Unity asset bundles
- **Date**: 2026-11-23
- **Contributor**: Claude Code (claude.ai/code session)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5, A-1.6)
- **Location**: zip central directories of the asset-pack splits; no file contents read
- **Method**: `unzip -l` on `split_AssetPackMain.apk`, `split_AssetPackPatch1.apk` and `split_AssetPackConfig.apk`.
- **Observation**: Main and Patch1 each hold one large `assets/AssetBundle/<pack>/AssetBundle_base_0.pak` (880,865,536 and 673,276,032 bytes), a small `AssetBundle_base.pak` (about 2.5–2.8 MB) and an `AssetBundle_base_packorder.bin`. Config holds a single `assets/0db.bytes` (50,212,552 bytes). No `.bundle`, `.assets` or `.unity3d` entries exist in any pack.
- **Interpretation**: The shaders and any LUT textures, if they ship in the APK at all, are inside a custom pak container that UnityPy will not open directly. Whether the format is readable is the open part of T-4. If it turns out to be encrypted, record "present" and work from code instead (AGENTS.md rule 1).
- **Relates to**: H-10; T-4, T-8

### E-0010: The Main and Patch1 data paks are runs of small compressed records whose two-byte tags match Oodle's Leviathan codec, and many Main records begin with a plaintext UnityFS signature
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5), assembled and hash-checked with `scripts/assemble_apk.sh --packs`
- **Method**: `unzip` of each split into `workspace/packs/`; Python 3 `mmap` + `re` over `assets/AssetBundle/*/AssetBundle_base_0.pak`: counted the record pattern `10 00 00 00 <u32 LE length> 04 00 03 00 00 40 00 00`, tallied the 2 bytes that follow it, measured the gap from `record + 16 + length` to the next record, and counted `UnityFS\0` hits (plus `zstd`, LZ4-frame, `CAB-`, PNG and KTX magics) and 4 KiB-sample Shannon entropy. Headers and magics only; no record was decompressed or decoded.
- **Observation**: Both files start `01 00 00 01 01 02 03 04`, then two LE u32 values just under and equal to the file size, then `0x3000` and `0x1000`. Main (A-1.4) holds 147,927 records (142,414 tagged `8c 0c`, 5,513 tagged `cc 0c`); Patch1 (A-1.5) holds 108,442 (108,426 `8c 0c`, 16 `cc 0c`). Every record has the same `04 00 03 00` and `0x4000` fields; lengths run 14–16,394 bytes (Main mean 5,495), and in Main about 91% of records are followed by the next one 28–31 bytes after their stated length. Main contains 5,103 `UnityFS\0` signatures, each sitting 8 bytes after a record's `8c 0c` tag; the bytes after the signature do not parse as a UnityFS header. Patch1 contains no `UnityFS` string. No LZ4-frame, PNG or KTX magic was found; sampled entropy has a median of 7.93 bits/byte in both files.
- **Location**: `assets/AssetBundle/base/AssetBundle_base_0.pak` (A-1.4), `assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak` (A-1.5); for example, the record at byte 673,912 of the Main file
- **Excerpt**:
  ```
  0673920  10 00 00 00 74 12 00 00 04 00 03 00 00 40 00 00   record header: tag 0x10, length 0x1274
  0673936  8c 0c 00 12 66 80 12 64 55 6e 69 74 79 46 53 00   "8c 0c" ... "UnityFS\0"
  ```
- **Interpretation**: In Oodle's stream format, `0x8C`/`0xCC` (0xCC sets the reset flag) followed by `0x0C` marks a Leviathan-compressed chunk, and `0x4000` matches 16 KiB uncompressed blocks. So the data paks are most likely Unity asset bundles cut into 16 KiB blocks and compressed with Oodle Leviathan. A bundle's first literal bytes (`UnityFS\0`) survive in the clear, and everything after them is LZ-coded, which is why the header doesn't parse. Nothing here points to encryption at the container level, but that is not proven until a record decodes. Patch1's lack of a visible signature may only mean its first literals are entropy-coded. Searching the bundles for colour-grading shaders or a LUT needs an Oodle decoder; that open question is follow-up T-12.
- **Relates to**: refines E-0009; supports H-9 (Unity bundles inside the packs); T-4, T-8, T-12

### E-0011: libunity.so in A-1 links the Oodle 2 compression library
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.2)
- **Method**: `unzip split_config.arm64_v8a.apk 'lib/arm64-v8a/*'` into `workspace/a12/`; `strings -n 5 <lib> | grep -ci oodle` on every `.so`; `strings -n 5 libunity.so | grep -iE 'oodle|leviathan|kraken' | sort | uniq -c`.
- **Observation**: Only `libunity.so` contains `oodle` strings (163 of them). They include Oodle 2 source paths such as `v:\devel\projects\oodle2\core\newlzhc.cpp` and `...\rrhuffman.cpp`, and the message `Use one of the modern Oodle codecs (Kraken, Mermaid, Leviathan, Selkie, Hydra).`
- **Location**: `lib/arm64-v8a/libunity.so` string table; no code was disassembled
- **Interpretation**: The game ships an Oodle decoder in the same binary as the engine and (E-0008) the game code. That supports reading E-0010's `8c 0c` records as Oodle Leviathan blocks, and it suggests the pak reader lives in `libunity.so`. That reader is a container/compression routine, not colour code, so it is not a target in itself.
- **Relates to**: supports E-0010; E-0008; T-12

### E-0012: The pak index files name their entries only by 32-hex-digit hashes, so shader or LUT names can't be found from the index
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5)
- **Method**: Python 3 `re.findall(rb'([0-9a-f]{32})\.cpak', data)` over `AssetBundle_base.pak` in each pack; `od -A x -t x1z` around the first hit (byte 0x1a0fc).
- **Observation**: Main's `AssetBundle_base.pak` holds 13,840 distinct names of the form `<32 lowercase hex digits>.cpak`, and Patch1's holds 17,822. They are stored in records that contain the tag `QTSF`, a length byte `0x25` (37, the name length) and other binary fields. The file starts with the same `01 00 00 01 01 02 03 04` header as the data paks. No readable path, folder or asset name appears next to the hashes.
- **Location**: `assets/AssetBundle/base/AssetBundle_base.pak` (A-1.4), `assets/AssetBundle/AssetPackPatch1/AssetBundle_base.pak` (A-1.5), from offset 0x1a0fc
- **Interpretation**: Each bundle is probably named by a 128-bit hash (MD5-sized) of its original path, so the index alone can't say which bundle holds a colour-grading shader or LUT. That has to come from the decoded bundles (their internal `CAB-` names and object types), or from code that builds these names. Main's 13,840 index names are more than E-0010's 5,103 visible signatures, so the signature count is a lower bound on the bundles in Main.
- **Relates to**: E-0009, E-0010; T-12

### E-0013: The Config pack's 0db.bytes is a table of 1,349 game-data files with obfuscated names, not a shader or bundle container
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.6)
- **Method**: `od -A x -t x1z -N 160 0db.bytes`; Python 3 `re.findall(rb'[\x20-\x7e]{6,}\.(?:bytes|txt|json|asset|xml|lua|csv)', data)` and a count of the first path component. Same signature and entropy scan as E-0010.
- **Observation**: The file opens with a name table: a short binary header and then entries made of a 16-bit length, a path and offsets. The paths are `<folder>/<name>_.bytes`. At least 1,349 match that pattern: `DataTableBytes` 1,180, `TextJson` 75, `js` 43, `DataAssetBytes` 28, `LanguageBytes` 10, `DataPropertyBytes` 8, `xlua` 4 and `AudioBytes` 1. Folder names are readable, but the file names are letter strings like `aCPQMTlUVRTUCCMTlUVSZH_`, not words. The file has no `UnityFS`, `CAB-` or image magic. It has 10 zstd and about 1,500 zlib-looking two-byte hits, and its median sampled entropy is 7.95 bits/byte.
- **Location**: `assets/0db.bytes` (A-1.6), name table from offset 0
- **Interpretation**: Config looks like a store of game-data tables and scripts (`xlua`, `js`), not shaders or textures, so the colour-grading shader or LUT is unlikely to be here. A colour-filter preset or swatch table could still be one of the `DataTableBytes` files. The names look deliberately obfuscated. They were not decoded (AGENTS.md rule 1), so 16 names that happen to contain `LUT` (for example `fLUTMlUVSZH_`) are **not** evidence of LUT data.
- **Relates to**: refines E-0009; T-4, T-12

### E-0014: The approved Oodle-compatible decoder (pyooz 0.0.8) decompresses none of the A-1 pack records, although their Oodle framing is self-consistent; recorded as present, decoding stopped
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5), plus tooling `pyooz==0.0.8` (PyPI wheel SHA-256 `2359d5183388ec89561a3b2358c5533570da352d1e1af4290a932c8d0cf1ec9e`, approved in AGENTS.md § Critical tool exceptions)
- **Method**: In a venv at `workspace/tools/venv`, Python 3, `mmap` + `re` over each `AssetBundle_base_0.pak`, found the records by the 16-byte header from E-0010 (`10 00 00 00 <u32 LE length> 04 00 03 00 00 40 00 00`). (1) Framing: for each record, read the 24-bit big-endian quantum header at payload bytes 2–4 and compared `(v & 0x3FFFF) + 1` with the record's length field. (2) Decoding: `ooz.decompress(payload, 0x4000)` on Main records 0–299, a single-record size sweep from 1 byte upwards, sizes 16384/16383/16000/8192/4096 on one record, and two alternative payload cuts (without the 5 trailing bytes, and offset by 5) on records 0–99. The five fixed sizes were each tried in a separate process, because some inputs crash the native decoder.
- **Observation**: Framing: the 24-bit size plus 13 bytes equals the record length in 142,370 of 145,145 parsed Main records and 108,370 of 108,437 Patch1 records. The top bit of the 24-bit header is set in 2,782 Main records and 5 Patch1 records. Decoding: none of the 300 records decoded at 0x4000 (`RuntimeError: Could not decompress requested amount`), none of the 100 alternative cuts decoded, and the size sweep crashed the native module (segfault, then `double free or corruption`). No bundle bytes were produced, so UnityPy was not reached and no object type, name, shader, texture or setting was read.
- **Location**: `assets/AssetBundle/base/AssetBundle_base_0.pak` (A-1.4) and `assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak` (A-1.5); for example, the record at byte 673,920 of the Main file
- **Interpretation**: The records carry Oodle-style framing (2-byte Leviathan tag, then a 24-bit quantum size that matches the record length almost every time), but the one approved decoder can't decompress their payloads. From here, two causes can't be told apart: `ooz` may be incompatible with this Oodle build, or the payloads may be transformed beyond plain compression. E-0010's "no sign of encryption at container level" is now less certain. Telling the two apart would mean studying a possible protection layer, which AGENTS.md rule 1 and the exception's own terms forbid. So the colour assets are recorded as **present but not readable**, and work on the packs stops. The colour-grading search moves to the code route (T-7/T-8, via `global-metadata.dat` and `libunity.so`) and to L1 in-game observation.
- **Relates to**: E-0009, E-0010, E-0011, E-0012; H-10 stays L0; T-8, T-12

### E-0015: The pak indexes carry more QTSF tags than hashed names (18,954 vs 13,840 in Main; 17,825 vs 17,822 in Patch1)
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent), from draft PR #16; integrated and re-counted by Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5)
- **Method**: Arena: chunked Python 3.11 scan of `AssetBundle_base.pak` in Main and Patch1 for `QTSF`. Re-check: `open(p,'rb').read().count(b'QTSF')` on the same files, assembled with `scripts/assemble_apk.sh --packs`.
- **Observation**: `QTSF` occurs 18,954 times in Main's index and 17,825 times in Patch1's. Both counts are the same in both runs. E-0012 counted 13,840 and 17,822 distinct `<32 hex>.cpak` names in the same files.
- **Location**: `assets/AssetBundle/base/AssetBundle_base.pak` (A-1.4), `assets/AssetBundle/AssetPackPatch1/AssetBundle_base.pak` (A-1.5)
- **Interpretation**: Main's index has about 5,100 more `QTSF` records than `.cpak` names. They may be records without a name, sub-entries, or chance byte matches. This entry doesn't say which, and the difference matters only once a record can be mapped to a bundle (blocked: E-0014).
- **Relates to**: E-0012; T-4, T-12

### E-0016: libunity.so also carries a Leviathan-specific Oodle decoder error string
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent), from draft PR #16; integrated and re-checked by Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.2)
- **Method**: `strings -n 5 lib/arm64-v8a/libunity.so | grep -i leviathan | sort -u`
- **Observation**: Two strings mention Leviathan: the codec list already quoted in E-0011, and `OODLE ERROR : Leviathan decoder scratch too small`.
- **Location**: `lib/arm64-v8a/libunity.so` string table (A-1.2)
- **Interpretation**: The shipped Oodle build has a Leviathan decoder, not only the codec list. This fits E-0010's reading of the `8c 0c` tags as Leviathan chunks. It does not explain why `pyooz` 0.0.8 fails on them (E-0014).
- **Relates to**: supports E-0010, E-0011; E-0014

### E-0017: The lower pak record counts in draft PR #16 (136,916 / 105,626) come from a regex whose `.` skipped length bytes equal to 0x0A, not from fewer records
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5)
- **Method**: Python 3 `re` over each `AssetBundle_base_0.pak`, with the header pattern `\x10\x00\x00\x00....\x04\x00\x03\x00\x00\x40\x00\x00` compiled with and without `re.DOTALL`. For each DOTALL match, checked overlap with the previous record (`header + 16 + length`) and whether the u32 20 bytes before the header equals that position. Also simulated PR #16's 8 MiB-window / 256 KiB-carry scan.
- **Observation**: With `re.DOTALL`: Main has 147,927 records and Patch1 108,442 (E-0010's counts). None overlaps another, and in every one the u32 20 bytes before the header equals that offset. The windowed scan also gives 147,927. Without `re.DOTALL`: Main gives 136,916 (PR #16's figure exactly) and Patch1 105,627 (PR #16 reports 105,626). Main's 5,513 records tagged `cc 0c` are among those the non-DOTALL pattern misses, and PR #16 reports 0 `cc 0c`.
- **Location**: `assets/AssetBundle/base/AssetBundle_base_0.pak` (A-1.4), `assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak` (A-1.5)
- **Interpretation**: In Python, `.` doesn't match `\n` (0x0A) without `re.DOTALL`. So any record whose 4-byte length field contains a 0x0A byte is skipped. PR #16's 136,916 is a subset, and E-0010's 147,927 / 108,442 stand. Every record carries a self-pointing offset, so the extra records are real, not chance matches. The off-by-one in Patch1 (105,627 here, 105,626 in PR #16) isn't explained; it may be a record at a scan-window edge. PR #16 also read `0x3000`/`0x1000` in the file header as 12 KiB/4 KiB block sizes. That doesn't affect E-0010's reading of the per-record `0x4000` as a 16 KiB block.
- **Relates to**: confirms E-0010's counts; E-0015, E-0016

### E-0018: A-1's metadata names the Graphic Style settings UI: five named styles, five custom plan slots, a code input, and one stored value per game mode
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-5, Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`, 63,951,972 bytes; `globalgamemanagers.assets`)
- **Method**: Python 3 over the identifier string table of `global-metadata.dat`. The header's third (offset, size) pair is offset 2,924,284 and size 9,775,616. Ran `re.finditer(b'\x00<name>\x00', table)` for `GraphicStyle`, `SettingMobileGraphicStyleController`, `GraphicStyleShareIndex`, `PvpGraphicStyleValue` and `SettingPopupGraphicStyleTemplate`, and printed ±700 bytes of the NUL-separated neighbours. Cross-checked with UnityPy 1.25.4 `MonoScript` objects in A-1.1's `globalgamemanagers.assets` (namespace + class name).
- **Observation**: `MonoScript` objects exist for `GameSettings.SettingMobileGraphicStyleController`, `GameSettings.SettingMobileGraphicStyleView`, `GameSettings.SettingPopupGraphicStyleTemplate` and `GameSettings.SettingsSystemGraphicBrGraphicStyleArea`. In the identifier table these neighbours appear:
  ```
  GraphicStyleView|SettingMobileGraphicStyleController|SetShareRoot|SetApplyRoot|OnGraphicStyleToggleChange|
  OnShareGraphicStyleToggleChange|OnApplyGraphicStyleToggleChange|...|SettingMobileGraphicStyleView|isInfo|
  brGraphicStyleRealisticToggle|brGraphicStyleBlackOpsToggle|brGraphicStyleModernWarfareToggle|
  brGraphicStyleSoftToggle|brGraphicStyleWarZoneToggle|PlanIndex1Toggle|...|PlanIndex5EditBtnObj|PlanBgList|ApplyCodeInput
  GraphicStyleContainer|GraphicStyleShareIndex|GraphicStyleApplyIndex|...|MaxGraphicStyleCount|WestSoftIndex
  EnableHDR|DMZGraphicStyleValue|BrGraphicStyleValue|PvpGraphicStyleValue|PveGraphicStyleValue|...
  GraphicStyle|Realistic|BlackOps|ModernWarfare|WarZone
  ```
  `GetDefaultGraphicStyle`, `GetGraphicStyle`, `GetUsedGraphicStyles` and the fields `graphicStyles`, `graphicStyles_EN`, `postEffectProfile_Night` appear next to scene-info names (`ApplyTODSettings`, `SetSceneActive`). The table has no `Customize`, `Swatch` or `ColorKey`-for-UI names near the Graphic Style types.
- **Location**: `global-metadata.dat` identifier table, at table-relative offsets 8,879,734 (`GraphicStyleView`) and 8,879,751 (`SettingMobileGraphicStyleController`)
- **Interpretation**: In the string table, names usually sit with the type that declares them, but closeness alone doesn't prove ownership. Read that way, the Graphic Style screen has:
  - toggles for five built-in styles (Realistic, Black Ops, Modern Warfare, Soft, Warzone);
  - five custom plan slots;
  - a share/apply flow with a code input;
  - one stored value per mode (MP, BR, DMZ, PvE), which is a lead for Q-6 and for H-1's "preset slot" field.

  Whether `…GraphicStyleValue` holds the 22-number code string or a plan index isn't visible at L2.
- **Relates to**: H-1 (lead), H-2; Q-5, Q-6; T-7

### E-0019: The obvious share-code parser names in A-1 (ParseShareCodeSegments, BuildShareCodeString) sit with a vehicle/cloud settings controller, not with Graphic Style
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`)
- **Method**: Same identifier-table scan as E-0018, for every name containing `ShareCode` (53 distinct), printing the neighbours of `ParseShareCodeSegments`.
- **Observation**: `ParseShareCodeSegments` occurs once in the table:
  ```
  CurWeaponType|SettingVehicleCloudController|BuildShareCodeString|ParseShareCodeSegments|SettingCloudButtonOnClick|_LBP_SetShareCode|
  ```
  Other `ShareCode` names belong to loadout, sensitivity-plan and chat contexts, for example `LoadoutShareCode`, `ReqSensitivityPlanShareCode`, `OnGetSensitivityPlanShareCodeRes` and `kMessageType_ShareCode`. No name combines `GraphicStyle` with `Parse`, `Split`, `Decode` or `ShareCode`. Graphic Style's own names are `GraphicStyleShareIndex`, `GraphicStyleApplyIndex`, `ApplyCodeInput` and the `*GraphicStyleShare` names (E-0018).
- **Location**: `global-metadata.dat` identifier table, table-relative offset 8,904,121
- **Interpretation**: The names that look like the parser most likely belong to `SettingVehicleCloudController`, another settings screen with share codes. That makes them a weak lead for Graphic Style's 22-number parser. The Graphic Style parse may be a shared helper, or the code may be handled outside C# (for example, server-side, or in Lua/JS scripts like those E-0013 found in the Config pack). Settling this needs code (L3), which is blocked for now (E-0020).
- **Relates to**: H-1; E-0018, E-0020; T-7

### E-0020: A-1's IL2CPP metadata is version 23 (Unity 5.6.4p4), which REA 6.10.1 does not decode, and its table sizes don't fit the stock v23 record sizes; method-to-code mapping not attempted
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-0, Q-1
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`, `globalgamemanagers`); tooling `rea-agents@6.10.1` on Node 24.22.1
- **Method**: `od -A d -t x1 -N 64` on `global-metadata.dat` and `globalgamemanagers`. REA MCP `inspect_il2cpp_metadata {"path": ".../global-metadata.dat", "detail": "summary"}`. Python `struct.unpack_from('<2I64i')` on the header, then a check of whether each (offset, size) pair's size is a multiple of the stock v23 record sizes (type definition 104 bytes, field and parameter 16, method 56).
- **Observation**: The header starts `af 1b b1 fa 17 00 00 00` (sanity value, version 23), followed by 32 (offset, size) pairs whose first offset is 264. `globalgamemanagers` gives Unity `5.6.4p4`. REA returns `unsupported-version: metadata version 23 is not supported; versions 24, 27, 29, 31, 39 are decoded`. The 20th pair (stock position of the type-definition table) is 4,257,520 bytes, not a multiple of 104. The 11th and 12th pairs (parameters, fields) are 3,956,212 and 3,646,152 bytes, not multiples of 16. The identifier table (pair 3) and the string-literal tables (pairs 1–2) read as plain text.
- **Location**: `global-metadata.dat` header, bytes 0–263
- **Interpretation**: Version 23 matches Unity 5.6. Strings are readable, so L2 name searches (E-0018, E-0019, T-8) work. The type, method and field tables don't line up with a stock v23 layout, and REA can't decode v23 at all, so methods can't be tied to their code in `libunity.so` this way. The mismatch could be my assumed record sizes, or a modified layout. It was not investigated, because a modified layout would be a protection measure (AGENTS.md rule 1). L3 on the share-code parser therefore needs another route, for example Ghidra on `libunity.so` with string cross-references (T-5), or L1 observation.
- **Relates to**: E-0008, E-0018, E-0019; T-5, T-7

### E-0021: A-1's metadata names a custom four-group colour grade, BCGSColorGradingSetting, with a master key, dark/middle/bright keys and min/max effect-luma ranges
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`, `globalgamemanagers.assets`)
- **Method**: Python 3 over the metadata identifier table (offset 2,924,284, size 9,775,616), with `re.finditer(b'\x00BCGSColorGradingSetting\x00')`, `b'\x00darkKey\x00'` and `b'\x00UseCustomColorGrading\x00'`, printing ±700 bytes of NUL-separated neighbours. String-literal table (pair 2: offset 534,032, size 2,390,252) searched for `BCGS`. UnityPy 1.25.4 `MonoScript` names in `globalgamemanagers.assets`.
- **Observation**: Neighbours of `BCGSColorGradingSetting`:
  ```
  BCGSColorGradingSetting|ConstrainKeys|CaculateRuntimeKeyLerpValue|balancePoint|maxKelvin|WhiteBalanceToColorTemperature|
  ApplyMasterOnRuntimeData|key0|key1Delta|key2Delta|keyLerp|CalculateShaderUniformData|dark|bright|SetParams|masterKey|
  masterTemperature|darkKey|middleKey|brightKey|ColorKey|minEffectLuma|maxEffectLuma|ConstrainValue|GetRuntimeKeyValue|
  SetParam|minEffectiveLumaRange|maxEffectiveLumaRange|runtimeColor|
  ```
  Elsewhere: `GetBCGS|bcgs|SetOverrideBCGS|...|baseBCGS|...|UseCustomColorGrading`, `lerpedBCGS|lerpedACES|lerpedExposure`, `overridBCGS|enableBCGS|...|m_IgnoreCustomColorGrading`, `ForceEnableColorGrading`, `TOGGLE_COLOR_GRADING_LERP`, and the literals `[Trigger] BCGS override` / `[Trigger] BCGS reset`. `MonoScript`s exist for `SimpleColorGrading`, `CODPostEffectChain`, `CODPostEffectChain_PostUber` and `CODPostEffectProfile`. No `ShadowsMidtonesHighlights`, `Midtone` or `_Lut` identifier exists.
- **Location**: `global-metadata.dat` identifier table, table-relative offset 3,568,121 (`BCGSColorGradingSetting`) and 3,553,769 (`UseCustomColorGrading`)
- **Interpretation**: Names only (L2), and closeness in the table doesn't prove ownership. Still, the names fit the share code's structure:
  - one master group plus three luma zones (`masterKey`, `darkKey`/`middleKey`/`brightKey`, compare Simple + Shadows/Midtones/Highlights);
  - zone limits in luma (`minEffectLuma`/`maxEffectLuma`, `min/maxEffectiveLumaRange`, compare the four Range values);
  - a temperature/white-balance step (`masterTemperature`, `maxKelvin`, `WhiteBalanceToColorTemperature`);
  - a `CalculateShaderUniformData` step, which points to shader uniforms rather than a CPU-baked LUT.

  "BCGS" plausibly means brightness/contrast/gamma/saturation, but nothing here confirms that. This is a project-specific grade, not Unity's own Shadows/Midtones/Highlights effect, which weighs against H-10's first half. `UseCustomColorGrading` is the best name for the Graphic Style override switch. Its link to the share code is not shown.
- **Relates to**: H-3, H-5, H-8 (leads); weighs against H-10 (custom grade, not Unity's SMH; LUT not indicated); T-8

### E-0022: A-1 names a Neutral/ACES tone-mapping mode and a "SimpleACES" post-process shader, and ships a UI shader called "DeACES"
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`; `assets/bin/Data` serialized files)
- **Method**: Identifier and string-literal scans as in E-0021, for `Tonemap`, `ACES` and `Reinhard`. UnityPy 1.25.4 `obj.get_raw_data()` on every `Shader` object in `assets/bin/Data`, with printable runs of 4+ bytes searched for shader names. UnityPy's own Shader reader fails on this Unity 5.6.4p4 data (`read_l out of bounds`).
- **Observation**: Identifier table: `TonemappingMode|Neutral|ACES` (next to E-0021's names), `TonemappingRT`, `_VistaApplyLowTierTonemap`, `SceneSetting.OpenOnepassTonemapping`, `kACESWhitePoint|kACESPackedParameter|kACESShaderName|m_ACESMaterial`, `BeforeTonemapping|AfterTonemapping`. String literals include the shader path `Hidden/PostProcess/SimpleACES`. `Reinhard` occurs nowhere. Among the 65 Shader objects in A-1.1's local data is one named `Unlit/Transparent Colored DeACES` (file `fbf26a2e8acf6af40b6636e9401fad6a`, path id 1, 5,728 bytes). No shader named `Hidden/PostProcess/SimpleACES` is in A-1.1's local data.
- **Location**: metadata identifier and literal tables; `assets/bin/Data/fbf26a2e8acf6af40b6636e9401fad6a` (A-1.1)
- **Interpretation**: The game has a tone-mapping step with Neutral and ACES modes and a "SimpleACES" post-process shader. The UI shader name "DeACES" suggests UI colours are pre-compensated for an ACES curve. Filter Lab's H-3 fit undoes a Reinhard-style curve (`l/(1−l)`); if the world is tone-mapped with ACES, that inverse is an approximation. H-3's "grade in linear HDR before a tone map" is still plausible (`BeforeTonemapping`), but the curve itself is likely ACES or Neutral, not Reinhard. This is still names only: which mode Graphic Style uses, and where the grade sits relative to it, needs the shader (in the unreadable packs, E-0014) or code. Worth an L1 check in Filter Lab: fit the screenshots with an ACES inverse.
- **Relates to**: H-3 (lead: tone map probably ACES/Neutral, not Reinhard); E-0021; T-8, T-9

### E-0023: A-1's base APK carries no colour-grading shader, LUT texture or Texture3D, so the grading assets must be in the asset packs
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data`, 228 entries)
- **Method**: UnityPy 1.25.4 `UnityPy.load('workspace/base/assets/bin/Data')`. Counted object types; for `Texture2D`, `Texture3D`, `Material` and `RenderTexture` read `m_Name`; for `Shader` took names from raw data (E-0022). Filtered names with `(?i)lut|grad|tone|colou?r|style|curve|ramp`.
- **Observation**: The data holds 37,103 `MonoScript`, 726 `MonoBehaviour`, 98 `Texture2D`, 65 `Shader`, 20 `Material` and no `Texture3D`. The shaders are UI, unlit, blit/copy, depth, shadow, character/standard and Unity built-ins (for example `UI/Default`, `Hidden/BlitCopy`, `CODStandard Static VTDecal/VT_DECAL_DITHER`, `Unlit/Transparent Colored DeACES`). None is a post-process colour grade. No texture or material name matches the filter, apart from a skin `_ssslut` property in a character shader.
- **Location**: `assets/bin/Data` (A-1.1)
- **Interpretation**: The grading shader (for example `Hidden/PostProcess/SimpleACES`, E-0022, and whatever `CODPostEffectChain_PostUber` uses) and any LUT are not in the base APK's local assets. They must be in the asset-pack bundles, which are present but unreadable (E-0014). So the maths can't be read from shader source in A-1 under current rules. The remaining L3 route is the C# side (`BCGSColorGradingSetting.CalculateShaderUniformData`, E-0021) via native code (T-5).
- **Relates to**: E-0014, E-0021, E-0022; H-10; T-5, T-8
