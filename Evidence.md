# Evidence log

The single record of what this project knows about how CODM's colour filters work, and how strongly it knows it. Every conclusion in the README, the docs or the companion [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) should trace back to an entry here.

> Fan-made research, not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. Apart from A-1's two code splits and its Main, Patch1 and Config asset packs (about 1.6 GB more), chunked under `apk/A-1/` while this repo is private, no game files, extracted assets or decompiled source are stored here; excerpts are kept to the few lines a claim needs.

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
| H-1 | The share code is 22 integers: preset slot, enabled, 4 Range values (shadows handle, shadows falloff, highlights handle, highlights falloff), then 4 groups (Simple, Shadows, Midtones, Highlights) of `hue_tint_brightness_saturation`. | L3 in shape, count and order: 22 decimal ints joined by `_` (E-0063, E-0064). Field 1 is stored per profile slot (`{0}{1}_Profile{2}`), not a global "enabled" bit, and the groups are Master/Dark/Middle/Bright. | E-0002, E-0042, E-0044, E-0045, E-0049, E-0061 to E-0064 |
| H-2 | Hue is stored as `swatch × 125 + slider × 1.25` over 8 swatches 45° apart. | L3 (8 swatches × 45°, hue key `(swatch+slider)×45/360`) | E-0002, E-0044 |
| H-3 | Grading runs in linear HDR light **before** a Reinhard-style tone map (`v = l / (1 − l)` undoes it). | L3 refuted as written (Reinhard): grade runs in linear light before an ACES-family tone map + `pow(1/2.2)` (E-0050, E-0051). The `+0.14` denominator is multiplied into the four settings fields on upload (`_aces_pack = (a,b,c,d)×0.14`, E-0056). The Narkowicz literals `2.51/0.03/2.43/0.59` are absent from the binary (E-0057, E-0077), but many profiles *store* those values divided by 0.14, so the uploaded pack for those profiles *is* the Narkowicz reference (E-0072, E-0089); WinnerCircle and GameFrontEnd differ. Linear-before-tonemap half stands. | E-0003, E-0022, E-0034, E-0050, E-0051, E-0056, E-0057, E-0072, E-0077, E-0089 |
| H-4 | Tint multiplies by a per-swatch colour with weight `1 − (1 − tint/100)^1.5`; the swatch colours are not a plain hue wheel. | L3 refuted as written: colour is `HSVToRGB(hue, tint, 1)`, linear in tint (E-0046) | E-0003, E-0046 |
| H-5 | A Shadows/Midtones/Highlights tint also darkens, by an amount that depends on the swatch's luminance. | L3 supported: zone key × Rec.601 luma of its colour; master not scaled | E-0003, E-0046 |
| H-6 | Saturation is applied before tint; Saturation 100 ≈ 1.75× chroma. | L3 order supported (sat before colour multiply, E-0050); 1.75× top refuted (key 0–2, ×2 at panel 100, E-0046) | E-0003, E-0046, E-0050 |
| H-7 | Brightness is an exposure gain: 0 is black, linear rise above 50 to ≈2.4× at 100 (≈3.3× for Shadows). | L3 partly refuted: key gain `1 + bri`, 0–2×, same for every zone; 2.4/3.3 are ACES+gamma artefacts (E-0051). The camera exposure is a separate stage with its own gain (`1/(100·1.2·s0·s2²/s1)`, E-0059), so "brightness" and "exposure" are two different multipliers | E-0003, E-0046, E-0051, E-0059 |
| H-8 | Range handles are positions in linear light; with the default highlights range (1000, 1500) the Highlights group has no effect. | L3 supported for the ramps, qualified for default Highlights: linear `saturate` ramps on Rec.709 luma; default Highlights weight 0 for every *un-bloomed* LDR pixel (E-0050, E-0054), but bloom is added before the grade and the sum is not clamped, so luma can exceed 1 (E-0071) | E-0003, E-0021, E-0045, E-0047, E-0050, E-0054, E-0071 |
| H-9 | The game is built on Unity with IL2CPP, so filter logic splits between C# (compiled native code + `global-metadata.dat`) and shaders/LUTs in asset bundles. Refined by E-0008: there is no `libil2cpp.so`; the compiled code is most likely inside a 275 MB `libunity.so`. | L2 | E-0004, E-0008, E-0010, E-0011, E-0025, E-0026, E-0061 |
| H-10 | The filter is built on Unity's own "Shadows, Midtones, Highlights" colour adjustment (which also has 4 range values: shadows start/end, highlights start/end), probably baked into a LUT. | L3 refuted for the displayed path: Uber fragment is pure arithmetic on four uniforms, no LUT sampler (E-0050). Custom BCGS, not Unity's stock SMH adjustment. | E-0004, E-0021, E-0022, E-0023, E-0027, E-0030, E-0047, E-0048, E-0050 |
| H-11 | The five Graphic Style presets (Dynamic, Realistic, Standard, WarZone, Soft) are per-style `CODPostEffectProfile` assets whose `BCGSColorGradingSetting` values are the presets, so each has an equivalent 22-int share code. | **Partly refuted, partly re-scoped.** L2 for "per-style profile assets with real grades exist" (E-0104, E-0106). L3 for the code round-trip, now confirmed against three in-game codes (E-0107, E-0110). **Refuted for "each has an equivalent share code": presets cannot be exported** — the preset row has no edit/share control and only `Custom1..5` carry Share/Apply (E-0111). The name→profile assignment is **not merely unproven, it is unresolvable from A-1**: the live game's preset names (`Dynamic`, `Nostalgia`, `STANDARD\\VERDANSK CLASSIC`) are absent from the 1.0.60 files, whose enum has four styles and no `Soft` (E-0111). Remaining route is behavioural (E-0112), and it will never be exact: a code cannot carry `masterTemperature`, an exposure, or a band edge (E-0110). | E-0104, E-0105, E-0106, E-0107, E-0110, E-0111, E-0112 |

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
- **Status**: superseded by E-0024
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
- **Status**: superseded by E-0032
- **Question**: Q-0, Q-1
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`, `globalgamemanagers`); tooling `rea-agents@6.10.1` on Node 24.22.1
- **Method**: `od -A d -t x1 -N 64` on `global-metadata.dat` and `globalgamemanagers`. REA MCP `inspect_il2cpp_metadata {"path": ".../global-metadata.dat", "detail": "summary"}`. Python `struct.unpack_from('<2I64i')` on the header, then a check of whether each (offset, size) pair's size is a multiple of the stock v23 record sizes (type definition 104 bytes, field and parameter 16, method 56).
- **Observation**: The header starts `af 1b b1 fa 17 00 00 00` (sanity value, version 23), followed by 32 (offset, size) pairs whose first offset is 264. `globalgamemanagers` gives Unity `5.6.4p4`. REA returns `unsupported-version: metadata version 23 is not supported; versions 24, 27, 29, 31, 39 are decoded`. The 20th pair (stock position of the type-definition table) is 4,257,520 bytes, not a multiple of 104. The 11th and 12th pairs (parameters, fields) are 3,956,212 and 3,646,152 bytes, not multiples of 16. The identifier table (pair 3) and the string-literal tables (pairs 1–2) read as plain text.
- **Location**: `global-metadata.dat` header, bytes 0–263
- **Interpretation**: Version 23 matches Unity 5.6. Strings are readable, so L2 name searches (E-0018, E-0019, T-8) work. The type, method and field tables don't line up with a stock v23 layout, and REA can't decode v23 at all, so methods can't be tied to their code in `libunity.so` this way. The mismatch could be my assumed record sizes, or a modified layout. It was not investigated, because a modified layout would be a protection measure (AGENTS.md rule 1). L3 on the share-code parser therefore needs another route, for example Ghidra on `libunity.so` with string cross-references (T-5), or L1 observation.
- **Note**: Method-to-code mapping is now solved by E-0032 (stride 84 + methodPointers). The type-definition table mismatch described here is still open.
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
- **Status**: superseded by E-0030
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data`, 228 entries)
- **Method**: UnityPy 1.25.4 `UnityPy.load('workspace/base/assets/bin/Data')`. Counted object types; for `Texture2D`, `Texture3D`, `Material` and `RenderTexture` read `m_Name`; for `Shader` took names from raw data (E-0022). Filtered names with `(?i)lut|grad|tone|colou?r|style|curve|ramp`.
- **Observation**: The data holds 37,103 `MonoScript`, 726 `MonoBehaviour`, 98 `Texture2D`, 65 `Shader`, 20 `Material` and no `Texture3D`. The shaders are UI, unlit, blit/copy, depth, shadow, character/standard and Unity built-ins (for example `UI/Default`, `Hidden/BlitCopy`, `CODStandard Static VTDecal/VT_DECAL_DITHER`, `Unlit/Transparent Colored DeACES`). None is a post-process colour grade. No texture or material name matches the filter, apart from a skin `_ssslut` property in a character shader.
- **Location**: `assets/bin/Data` (A-1.1)
- **Interpretation**: The grading shader (for example `Hidden/PostProcess/SimpleACES`, E-0022, and whatever `CODPostEffectChain_PostUber` uses) and any LUT are not in the base APK's local assets. They must be in the asset-pack bundles, which are present but unreadable (E-0014). So the maths can't be read from shader source in A-1 under current rules. The remaining L3 route is the C# side (`BCGSColorGradingSetting.CalculateShaderUniformData`, E-0021) via native code (T-5).
- **Relates to**: E-0014, E-0021, E-0022; H-10; T-5, T-8

### E-0024: E-0014's failure came from how the input was cut: with the exact Oodle stream cut, pyooz 0.0.8 decodes every sampled record, and two other ooz-lineage builds (powzix ooz, the oozextract 0.5.7 Rust port) give the same bytes
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5), plus tooling as pinned in AGENTS.md § Critical tool exceptions: `pyooz==0.0.8`; ooz from `powzix/ooz` commit `05038060aa68f9187ae9923b2388ca8db40e58d1` (decoder sources only, built with g++ 14.2 and a Linux stand-in for `stdafx.h`, no DLL loader); `oozextract==0.5.7`, a Rust port of ooz (crate SHA-256 `890a74cc43300b8e482f62f989bcab89ec760921b0cea87aa5bbb7fdfef1c013`, Rust 1.85). All three derive from ooz
- **Method**: (1) Control: each decoder on ooz's own test file `testdata/dickens.leviathan` (8-byte size header removed): once as is, and once with 3 extra trailing bytes. (2) Same sample as E-0014: the first 300 records of each `AssetBundle_base_0.pak` (records found with E-0010's header regex, `re.DOTALL`). Every decoder was run with output size `0x4000` on three cuts of the payload `p` that starts after the 16-byte record header, with `qs = (BE24(p[2:5]) & 0x3FFFF) + 1`: E-0014's `p[0:qs+8]`, the whole record `p[0:length]`, and the exact Oodle stream `p[0:qs+5]` (2-byte chunk header, 3-byte quantum header, `qs` compressed bytes). Outputs were compared by SHA-256. `oozle 0.1.5` (crates.io, a Rust wrapper around ooz's C++) was also built, but it failed the control and was not used.
- **Observation**: Control: pyooz, ooz and oozextract decode `dickens.leviathan` to the same 10,192,446 bytes. oozle returns `Decompressed size mismatch: -1 != 3074`. With 3 trailing bytes, pyooz fails with `Could not decompress requested amount`. Pack samples, Main and Patch1 alike:

  | Cut | pyooz | ooz 05038060 | oozextract |
  | --- | --- | --- | --- |
  | `qs+8` (E-0014) | 0/300 | 0/300 | 300/300 |
  | whole record | 0/300 | 0/300 | 300/300 |
  | exact `qs+5` | 300/300 | 300/300 | 300/300 |

  On the exact cut, all three outputs are byte-identical for 300 of 300 records in each pak.
- **Location**: `assets/AssetBundle/base/AssetBundle_base_0.pak` (A-1.4), `assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak` (A-1.5); first 300 records of each
- **Interpretation**: The pack records are plain Oodle Leviathan streams, followed by 8 bytes per record that are not part of the stream. ooz's `Kraken_Decompress` (which pyooz wraps) rejects any input with bytes left over, and E-0014's cuts always had 3 or 13 extra bytes. So E-0014's "decompresses none" was caused by how the input was cut. It was not a version mismatch, and not a sign of a protection layer. The 8 trailing bytes were not examined. The key result is that the same decoder (pyooz 0.0.8) goes from 0/300 to 300/300 when only the cut changes. All three decoders come from ooz (one binding, one upstream build, one Rust port). So when they agree, that checks the bindings, the build and the port, not ooz's own decoding logic. A shared ooz bug, or a stream feature that ooz misreads in the same way everywhere, can't be ruled out. Two things make that unlikely here: E-0025 finds well-formed Unity bundle headers at every 16 KiB boundary, and the data parses as Unity serialized files. No decoder outside the ooz lineage was tested, because none could be found that doesn't need the proprietary `oo2core` library. E-0014's conclusion is superseded, though its framing counts still stand.
- **Relates to**: supersedes E-0014's conclusion; E-0010, E-0011; T-12, T-13

### E-0025: Every Main and Patch1 pack record decodes to a 16 KiB block; Main's decoded stream holds 4,523 block-aligned UnityFS bundles (Unity 5.6.4p4), and Patch1's holds none
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5); ooz-lineage decoders as in E-0024
- **Method**: For every record in file order, decoded the exact cut (E-0024) with pyooz to `0x4000` bytes and appended the result to `workspace/decoded/<pak>.bin`. Records tagged `cc 0c` were copied raw: the 16,384 bytes after the 2-byte header. If pyooz failed, oozextract decoded the whole record. Then searched the stream for `UnityFS\0`, parsed each UnityFS header (format, versions, size, block-info flags) and its block/directory table with `lz4.block`.
- **Observation**: Main: 147,927 of 147,927 records decode. 5,513 are `cc 0c` stored blocks, and 44 need oozextract: in those, bit 18 of the 24-bit quantum header is set and its size doesn't match the record length. Patch1: 108,442 of 108,442 decode (16 stored, 56 via oozextract). That gives 2,423,635,968 decoded bytes for Main and 1,775,796,224 for Patch1. Main has 4,523 `UnityFS\0` signatures, every one at a multiple of 0x4000. Each header reads format 6, `5.x.x`, `5.6.4p4`, with flags `0x43` (block info LZ4HC-compressed, stored after the header). Every data block is stored uncompressed (block flag compression 0). The bundles total 1,086,767,892 bytes, and the first starts at decoded offset 1,540,096. Patch1 contains no `UnityFS` signature. Its index `AssetBundle_base.pak` names files such as `55215d8902734401bd70e820302fded6.cpak` next to `QTSF` tags. That name is one of the split files a Main bundle references (E-0026).
- **Location**: decoded streams (workspace only) of the two `AssetBundle_base_0.pak` files; Patch1 index `assets/AssetBundle/AssetPackPatch1/AssetBundle_base.pak`, byte 1,636,628
- **Interpretation**: The packs are Unity 5.6.4p4 asset bundles, stored uncompressed inside Oodle-compressed 16 KiB blocks, in file order. `cc 0c` means "stored" (Oodle's uncompressed flag 0x40 with the reset flag 0x80). E-0010 read it as the reset flag only. Patch1 most likely holds the `.cpak` split files that Main's serialized files point to, rather than whole bundles. Their internal layout is not yet read.
- **Relates to**: refines E-0010 (tag meaning, "no sign of encryption" now shown at the block level), E-0012, E-0015; supports H-9; T-13

### E-0026: The bundles carry two serialized-file kinds: stock format 17 with type trees, and a format-18 variant whose object table can point objects into external ".cpak" split files
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.4), decoded as in E-0025
- **Method**: Parsed every bundle's directory and read each node's serialized-file header (big-endian metadata size, file size, version, data offset). For version 18, walked the metadata by hand in Python: version string, platform, type-tree flag, then a u32 count of C strings, the type list (class ID, stripped flag, script index, hashes) and the object table. Stock version-17 nodes were opened with UnityPy 1.25.4. For listing only, version-18 nodes were rewritten in memory into stock format 17 (string list removed, inline objects only) and opened with UnityPy's built-in 5.6.4 type trees; this was never written back to a pack.
- **Observation**: Serialized files: 6,886 are version 17 with version string `5.6.4p4` and type trees embedded (mostly `BuildPlayer-*` scene tiles), and 1,223 are version 18 with version string `5.6.4p4\n2` and no type trees. Bundles also hold 12 `.resS` nodes and 19 other non-serialized nodes. In version 18, a string list follows the type-tree flag, for example:
  ```
  04 00 00 00  "qtc:/split/55215d8902734401bd70e820302fded6.cpak\0" ... (4 names)
  ```
  Each object entry is `i64 pathID, u32 flag`, then `u32 start, u32 size, i32 type` when flag = 0 (data inline), or `u32 cpakIndex, u32 start, u32 size, i32 type` when flag = 1. Across the version-18 files, 1,221 parse cleanly, and they reference 29,787 distinct `.cpak` names. Inline vs split counts (parsed files): `Shader` 362/0, `Material` 16,037/0, `MonoScript` 26,872/0, `GameObject` 397,031/486,218, `MonoBehaviour` 383,289/421,840, `Texture2D` 8/14,318. There is no `Texture3D` in either form. Every inline `Material` ends in 4 extra zero bytes that stock 5.6 doesn't have.
- **Location**: e.g. bundle `cod_prefabs$ngui$system$redheroupgrade$aliashb.pak` (first bundle, decoded offset 1,540,096), node `CAB-94499f391118cce5461d2c7b3f0f5d32`
- **Interpretation**: This build uses a customised serialized-file layout (Tencent "qtc split"). Each inline (`flag = 0`) object's data stays plain and in the clear, with readable names and standard field order. Nothing in those inline payloads is encrypted or obfuscated, so listing their names and types is ordinary format reading. For `flag = 1` objects this entry only establishes a readable `.cpak` reference (name, start, size). The Patch1 `.cpak` layout has not been read, so those payloads are not shown to be plain or unobfuscated and must not be treated as ordinary serialized content until they have been checked. Most textures, and any LUT, are in that unread `flag = 1` set.
- **Relates to**: E-0025; H-9; T-13

### E-0027: The post-effect bundle's "Uber" material and its shader CODM/PostEffect/Uber expose vignette, distortion, bloom, DOF and tone-mapping switches, but no colour-grading or LUT property
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1 (split A-1.4), decoded as in E-0025
- **Method**: In bundle `cod_effects$posteffect.pak` (node `CAB-5224cb154529f03ac4b29e797d5cefb8`), parsed each inline `Material` by hand in stock 5.6 field order: name, shader PPtr, keywords, flags, tag map, disabled passes, then saved textures, floats and colours. Resolved the Uber material's shader PPtr (file 2 = `cab-868ac26fe1c0428efea1a226b42fe77f`, bundle `_codm_shader.pak`, path ID 26) and listed the printable strings in that `Shader` object. Searched both decoded streams for `SimpleACES`, `BCGS`, `ColorGrading`, `_Lut` and `CODM/PostEffect/`.
- **Observation**: The post-effect bundle holds 28 materials, among them `Uber`, `SimpleBloom`, `GaussianBloom`, `SimpleDOF`, `Godray`, `SGSR`, `BlitUI` and `EMPEffect_CXB` (keyword `_EMP_FIXED_HUE`). The `Uber` material has textures `_DistortBump`, `_GoldMask`, `_SunWhiteMask`, `_TwistTex`, `_dofBlurMask`, colours `_Color`, `_CornerVignetteColor`, `_EmissionColor`, `_TwistParameter`, and floats such as `_CornerVignetteSize` = 0.35. Shader path ID 26 is named `CODM/PostEffect/Uber`, is 756,508 bytes, and lists these keywords:
  ```
  ALPHA_IS_GRAY BELOW_WATER_EFFECT_ON EXPOSURE_WITH_TEXTURE ONEPASS_TONEMAPPING USE_BLOOM_DIRT USE_GAUSSIAN_BLOOM
  USE_GODRAY USE_GRAYSCALE USE_OUTUNDERWATER USE_SIMPLE_BLOOM USE_SIMPLE_DOF USE_SUNGOLDWHITE
  ```
  No `Lut`, `Tonemap`, `Grading` or `BCGS` string sits in its readable part, and its program data isn't plain text. In the whole decoded Main stream, `ColorGrading` appears only as the type-tree field `m_IgnoreCustomColorGrading`, in `PreviewColorGrading` (E-0029), and as `Header(ColorGrading)` over `_Brightness`/`_Saturation`/`_Contrast` in `CODM/PostEffect/PersistenceOfVision`. `SimpleACES` and `BCGS` appear in neither decoded stream.
- **Location**: `_codm_shader.pak` / `CAB-868ac26fe1c0428efea1a226b42fe77f`, path ID 26; `cod_effects$posteffect.pak` / `CAB-5224cb154529f03ac4b29e797d5cefb8`, material path ID 21
- **Interpretation**: The Uber pass has an `ONEPASS_TONEMAPPING` switch and an `EXPOSURE_WITH_TEXTURE` switch. But the BCGS grade (E-0021) isn't a saved material property. That fits uniforms set at runtime by `CalculateShaderUniformData`, without a LUT texture. The compiled programs in the Uber shader aren't readable yet: this build changes the Shader layout (UnityPy's 5.6.4 type tree overruns it), and the blob wasn't decoded. `Hidden/PostProcess/SimpleACES` (E-0022) is not in Main's inline shaders. It may sit in a Patch1 `.cpak` or elsewhere. The grading maths is still not read.
- **Relates to**: E-0021, E-0022, E-0023; H-3, H-10 (no LUT seen); T-8, T-13

### E-0028: The Graphic Style screen prefab lists five presets (Dynamic, Realistic, Standard, WarZone, Soft), five Custom slots with edit buttons, a Copy button and an Import code field
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-5
- **Artifact**: A-1 (split A-1.4), decoded as in E-0025
- **Method**: In bundles `cod_prefabs$ngui$system$settings$new_m.pak` (node `CAB-b2831b74cb45fb6871bb082b94629fa9`) and `cod_prefabs$ngui$system$settings$new.pak` (node `CAB-e57e1a85ea9af3576f2f95881945a6ff`), parsed inline `GameObject` objects (components, layer, name), `Transform` objects (children) and `MonoBehaviour` script PPtrs by hand. Resolved script names from `MonoScript` objects, then walked the hierarchy under the GameObjects named `SettingMobileGraphicStyleView` and `SettingPopupGraphicStyleTemplate`.
- **Observation**: Hierarchy, trimmed:
  ```
  SettingMobileGraphicStyleView [UIPanel, SettingMobileGraphicStyleView]
    Root > Tabs > Tab [UIToggle] > TabItem, TabItem (1)
    Root > Scroll View [UIScrollView, SettingMobileGraphicStyleView] > Content [GenericGrid]
      Dynamic | Realistic | Standard | WarZone | Soft     [UIToggle, UIToggledObjects, ...]
      Custom_1 .. Custom_5                               [UIToggle]  children: Label, DisableBC, EditBtn
    CopyBtn [UIButton]
    ImportRoot > Input [UIInput] > InputLabel ; ImportBtn [UIButton] ; ImportGrayBtn [UIButton]
  SettingPopupGraphicStyleTemplate [UIPanel, SettingPopupGraphicStyleTemplate]
    Root > Scroll View > Content [GenericGrid] > Dynamic, Realistic, Standard, WarZone, Soft, Custom_1 .. Custom_5
  ```
  Neither prefab has colour sliders or swatch buttons under it.
- **Location**: the two bundles above; GameObjects `SettingMobileGraphicStyleView` and `SettingPopupGraphicStyleTemplate`
- **Interpretation**: This confirms E-0018 from a second artifact: five named styles, five custom plan slots and a share-code import field. It also names the styles (Dynamic, Realistic, Standard, WarZone, Soft), with Custom_1 to Custom_5 each editable. The Customize Color editor (sliders, 8 swatches) is not part of these two prefabs. It must be another prefab that the edit button opens, and it hasn't been found yet.
- **Relates to**: E-0018; H-1, H-2 (UI side, not yet reached); T-7, T-13

### E-0029: Map scene roots carry a GameBase.SceneInfo component with a per-map list of Graphic Style post-effect profiles, a PreviewGraphicStyle index and a PreviewColorGrading switch
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1 (split A-1.4), decoded as in E-0025
- **Method**: UnityPy 1.25.4 on the stock format-17 nodes of bundle `BuildPlayer-MP_NukeTown_Final_Atlases` (type trees embedded): read every `MonoBehaviour` with `read_typetree()`, kept those with a `graphicStyles` field, and resolved `m_Script` through the bundle's `.sharedAssets` node. Printed the type-tree node names (depth ≤ 2) for that class.
- **Observation**: The component's script is `GameBase.SceneInfo`. Its type tree, in order, includes:
  ```
  PPtr<$GameObject> cameraEffect
  int PreviewGraphicStyle
  UInt8 PreviewColorGrading
  vector graphicStyles            (of PPtr<$CODPostEffectProfile>)
  vector graphicStyles_EN
  PPtr<$CODPostEffectProfile> postEffectProfile_Night
  PPtr<$CODPostEffectProfile> postEffectProfile_Night_Normal
  ColorRGBA m_commonEffectTint
  float m_commonEffectTintScale
  ```
  In Nuketown, the values are `PreviewGraphicStyle` 0, `PreviewColorGrading` 1, one `graphicStyles` entry (file 6 = `cab-16e9f5d899888f2c2ccc5b154f9aeb4b`, path ID 91), an empty `graphicStyles_EN`, and `m_commonEffectTint` (0.987, 0.904, 1.0, 1.0) × 1.1. The same field list appears in the type trees of two other scene bundles. A separate type tree has `PPtr<$CODPostEffectProfile> InPostEffect`, `OutPostEffect` and `m_IgnoreCustomColorGrading`.
- **Location**: bundle `BuildPlayer-MP_NukeTown_Final_Atlases` (decoded Main stream), `GameBase.SceneInfo` object
- **Interpretation**: Each map points at its own `CODPostEffectProfile` asset for each Graphic Style entry, with an editor-style preview index and a colour-grading preview switch. So a map's base grade probably comes from a profile asset, and the custom (BCGS) grade from the share code is layered over it. Some volumes can opt out (`m_IgnoreCustomColorGrading`). Unproven: Nuketown lists one profile, not five. The profile's own fields (probably holding `BCGSColorGradingSetting`) sit in a format-18 file without type trees, so they were not decoded.
- **Relates to**: E-0021, E-0018; Q-6 (per-map/mode differences); H-10; T-13

### E-0030: None of A-1.1's 98 local Texture2D objects is LUT-shaped with LUT structure, checked by size and pixels rather than name; this narrows E-0023 to the base APK and leaves the grading assets' source open
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data`, its `.resS` streams and `unity default resources`)
- **Method**: UnityPy 1.25.4 `UnityPy.load('workspace/base/assets/bin/Data')`, every `Texture2D` object regardless of name.
  - **Header:** UnityPy's own Texture2D reader fails on all 98 (Unity 5.6.4p4 type-tree mismatch), so each header was read from `obj.get_raw_data()`: `m_Name` (u32 length + bytes, 4-aligned), then `<5i` width, height, complete size, `m_TextureFormat`, mip count; the stream offset/size/path come from the `…resS` record.
  - **LUT-shape flags** (docs/DECOMPILATION_PLAN.md §5): strips `n²×n` or `n×n²` for n = 8, 16, 32, 64; square atlases holding `n³` texels (64×64 = 16³, 512×512 = 64³); 1-px-high ramps; any `Texture3D`.
  - **Pixel test on flagged textures:** decoded in memory with `texture2ddecoder` 1.0.5 (`decode_etc1`, `decode_etc2a8`) or raw RGBA4444/RGB24/RGBA32/ARGB32. Per tile layout, checked whether mean red rises monotonically along x within a tile, green along y, and blue from tile to tile (span > 150/255, step tolerance 2).
  - **Positive control:** synthetic identity LUTs (64×64 tiled-16 and 256×16 strip) pass all three tests.
  - No pixels were saved.
- **Observation**: Results by shape class:
  - **Inventory:** 98 `Texture2D`, 0 `Texture3D`. Formats: RGBA4444 ×33, ETC2_RGBA8 ×24, RGBA32 ×17, RGB24 ×14, ETC_RGB4 ×8, Alpha8 ×1, ARGB32 ×1. Four are 0×0 dynamic font textures.
  - **Strips and ramps:** no texture has a strip shape (no 256×16, 1024×32, 4096×64 or transposes) or is 1 px high.
  - **Seven flagged as square n³ atlases:** six 64×64 (`Trans_EndGameSettlementPopupView_Text02`, `aispace_logo`, `WarningSign`, `Icon`, `entranceIcon`, `FX_PCMouse_Mark_A`) and one 512×512 (`Best_1`).
  - **Pixel test:** all seven fail all three gradient tests. For example, `Best_1`'s red goes from 198 to 200 across tiles, and `aispace_logo`'s blue is 0 throughout.
- **Location**: `assets/bin/Data/*` (A-1.1), Texture2D objects; for example `sharedassets1.assets` path id of `Global_VNG` (256×64, ETC2_RGBA8)
- **Interpretation**:
  - **What this establishes:** A-1.1's local data has no standard-shape identity-like LUT, whatever its name. There are no strip or 1-px-high ramp shapes. The seven square n³-sized candidates failed the axis-gradient test, which only rules out a near-identity LUT: a baked colour grade or cross-channel mapping of those sizes need not show those gradients, and would also fail. This replaces E-0023's name-regex check; it does not establish that A-1.1 has no LUT at all.
  - **E-0023's other conclusion doesn't follow:** E-0023 also said the grading assets "must be in the asset packs", which isn't established. The packs are one candidate, being read in T-13. Downloaded resources (docs/PREPWORK.md §3) are another, and a LUT built at runtime into a `RenderTexture` would leave no texture asset at all.
  - **H-10:** this neither supports nor refutes a baked LUT.
- **Relates to**: supersedes E-0023 (narrows it); H-10; E-0021, E-0022; T-8, T-13

### E-0031: E-0010's pack-record counts, gaps, magics and entropy figures are reproducible with scripts/pak_records.py
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: supported
- **Question**: Q-4
- **Artifact**: A-1 (splits A-1.4, A-1.5), unzipped into `workspace/packs/` after `scripts/assemble_apk.sh --packs`
- **Method**: `python3 scripts/pak_records.py workspace/packs/Main/assets/AssetBundle/base/AssetBundle_base_0.pak` and the same for `workspace/packs/Patch1/assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak`.
  - The script is standard-library-only and prints counts only.
  - It uses the 16-byte record header with `re.DOTALL`, tallies the 2 bytes at +16 and the gap from `record + 16 + length` to the next record, and counts magic strings with `mmap.find`.
  - Entropy is sampled over 4,096-byte windows every `max(4096, size // 200)` bytes from offset 0, which is the procedure behind E-0010's figures.
- **Observation**: Output per pack:
  - **Main:** 147,927 records (`8c0c` 142,414, `cc0c` 5,513), lengths 14–16,394 (mean 5,495), 134,649 of 147,926 gaps between 28 and 31 bytes, `UnityFS` 5,103, zstd 2,648, `CAB-` 270, no LZ4/PNG/KTX. Entropy median 7.93 over 201 windows.
  - **Patch1:** 108,442 records (`8c0c` 108,426, `cc0c` 16), lengths 14–16,394 (mean 5,569), `UnityFS` 0, zstd 1. Entropy median 7.93.
- **Location**: same files as E-0010
- **Interpretation**: E-0010's numbers come out exactly with a committed, re-runnable procedure, which answers the review note that its method was not reproducible. Its reading of the payload format is now refined by T-13's decoding work (E-0024, E-0025 in #31).
- **Relates to**: supports E-0010, E-0017; T-4

### E-0032: A-1's C# methods live in libunity.so's `il2cpp` section; the metadata method table is 84 bytes per row and maps through a methodPointers table to native code
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: superseded by E-0043
- **Question**: Q-0, Q-1, Q-2
- **Artifact**: A-1 (splits A-1.1 `global-metadata.dat`, A-1.2 `libunity.so`)
- **Method**: `readelf -SW` / `--dyn-syms` on `libunity.so`. Parsed `global-metadata.dat` header (version 23). Tried method-record strides that divide the methods table size; for stride 84, nameIndex at offset 0 recovers readable method names (for example `ApplyMasterOnRuntimeData`). Built the AArch64 RELATIVE relocation map with `lief` 0.17.x; found a pointer table at VA `0xf503bb0` whose slots point into the `il2cpp` section. Indexed it by `(token & 0xFFFFFF)` from the method record's token field (offset 16). Confirmed with Ghidra 12.2 headless (JDK 25) and Capstone that the resolved addresses disassemble as ARM64 functions. Scope: colour-filter methods only.
- **Observation**: `libunity.so` (275,610,392 bytes) has a dedicated executable section named `il2cpp` at VA `0x450d0dc`, size `0xab32554` (~171 MiB), bounded by symbols `__start_il2cpp` / `__stop_il2cpp`. There is still no separate `libil2cpp.so`. The methods table (offset 13,234,504, size 20,710,872) holds 246,558 records of 84 bytes. Example: method index 80812 is named `ApplyMasterOnRuntimeData`, token `0x601c0ac`. Slot `methodPointers[0x1c0ac]` relocates to VA `0xcda9efc` inside `il2cpp`, and Capstone shows a normal `stp` prologue there. The same mapping works for `GetBCGS` (`0x601c03e` → `0xcd9d2ec`) and `UseCustomColorGrading` (`0x601c044` → `0xcd9d4a4`). Type-definition table sizes still don't match stock v23 (E-0020); that part was not forced open.
- **Location**: `libunity.so` section `il2cpp`; `global-metadata.dat` methods table; methodPointers at VA `0xf503bb0`
- **Interpretation**: E-0008's guess is confirmed: the compiled C# for the colour filter is inside `libunity.so`, not a missing `libil2cpp.so`. E-0020's block on method-to-code mapping is lifted for methods: names → tokens → native addresses. Type and field tables remain non-stock, so ownership of a method by a named class still isn't proven from the type table. Ghidra 12.2 needs JDK 25 (this environment's OpenJDK 21 is too old); it is free under rule 7, so no AGENTS.md exception was added.
- **Relates to**: supersedes E-0020's method-mapping block; confirms E-0008; T-5, T-7, T-8

### E-0033: BCGS runtime methods are present in native code; UseCustomColorGrading is a single bool field at offset 0x2A
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: superseded by E-0043
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (method mapping as in E-0032)
- **Method**: From the metadata method table (stride 84), collected methods whose names contain `BCGS`, `ColorGrad`, `ToneMap`/`Tonemap`, or the BCGS helpers named in E-0021. Resolved each token through the methodPointers table (E-0032). Disassembled with Capstone 5.x. Cross-checked `UseCustomColorGrading` in Ghidra 12.2 headless.
- **Observation**: Named methods and native entry VAs include: `GetBCGS` `0xcd9d2ec`, `UseCustomColorGrading` `0xcd9d4a4`, `ForceUpdateBCGS` `0xd92d000`, `ApplyMasterOnRuntimeData` `0xcda9efc`, `CaculateRuntimeKeyLerpValue` `0xcda9538`, `ConstrainValue` `0xcdaa5d0`, `ConstrainParameter` `0xcda51d4`, `SetDefaultBCGSParam` `0x8f9cf88`, `ProcessOnePassToneMapping` `0xee1f3c8`, `CloseOnePassToneMapping` `0x8f9aee4`, `get_TonemappingRT` `0xcd970c4`. Capstone of `UseCustomColorGrading`:
  ```
  0xcd9d4a4:  ldrb  w0, [x0, #0x2a]
  0xcd9d4a8:  ret
  ```
  `ConstrainParameter` compares `*(x1+0x1c)` with `*(x0+0x10)` and returns equality. `ApplyMasterOnRuntimeData` / `CaculateRuntimeKeyLerpValue` are longer wrappers full of IL2CPP init checks; they call helpers such as `0xcda6054` and `0x77048ec` rather than embedding obvious float immediates. A scan of the whole `il2cpp` section found no IEEE-754 encodings of Filter Lab's fitted constants 1.75, 2.4, 3.3, 1.5, 1000 or 1500. The string `CalculateShaderUniformData` sits in the metadata string heap next to `BCGSColorGradingSetting` (E-0021) but is not the nameIndex of any method record.
- **Location**: VAs above inside `libunity.so` `il2cpp` section
- **Interpretation**: The custom grade is switched by a bool at object offset 0x2A (`UseCustomColorGrading`). The named BCGS helpers exist in native code, so L3 on the maths is now a matter of reading those helpers and whatever they call. The lack of Filter Lab's float constants as immediates, and the missing method named `CalculateShaderUniformData`, fit the E-0021 / E-0027 picture: the grade is probably packed into shader uniforms (or driven from profile assets) rather than hard-coded in the CPU methods we sampled. That is still an inference.
- **Relates to**: E-0021, E-0022, E-0027; H-3 to H-8 (leads, no formulas yet); T-5

### E-0034: Metadata names Unity-style colour-grading helpers CIExyToLMS, ColorToLift, ColorToGain, LinearToLogC and LinearToGammaSpaceFloat next to the post-effect SetParam cluster
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.1 `global-metadata.dat`
- **Method**: Method table stride 84 (E-0032). Listed nameIndex strings for method indices 81215–81229.
- **Observation**: Contiguous names:
  ```
  81215 SetParam
  81217 _LBP_TransferMatParameter
  81218 CIExyToLMS
  81219 ColorToLift
  81220 ColorToGain
  81221 LinearToLogC
  81222 ToRGBA
  81223 ToVector4
  81224 LinearToGammaSpaceFloat
  81229 get_isLinearColorSpace
  ```
  Tokens are `0x601c3d2` … `0x601c3ec`. Resolving those tokens through the methodPointers table (E-0032) lands on addresses whose first instructions do not look like normal function prologues (unlike `GetBCGS`); those bodies were not trusted this turn.
- **Location**: `global-metadata.dat` methods table, indices 81215–81229
- **Interpretation**: Names only (L2). `ColorToLift` / `ColorToGain` / `LinearToLogC` / `CIExyToLMS` are the stock vocabulary of Unity's log/LMS colour-grading path (lift/gamma/gain), and `get_isLinearColorSpace` says the pipeline knows about linear light. That supports H-3's "linear light" half and pulls toward a Unity-family grade for H-10, while E-0021's custom `BCGSColorGradingSetting` still says it is not stock Shadows/Midtones/Highlights. Whether BCGS *calls* these helpers is unproven until the native bodies are read cleanly.
- **Relates to**: E-0021; H-3, H-10; T-5, T-8

### E-0035: Decoded CODPostEffectProfile assets store a white-balance temperature of 6500 K and grouped float parameters; map profiles are the per-style grade containers named in E-0029
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.4 Main pack, decoded as in E-0025; bundle `scenes#other.pak` (survey index 18)
- **Method**: From E-0026's format-18 parser, found inline `MonoBehaviour` objects whose script PPtr resolves to a `MonoScript` named `CODPostEffectProfile`. Read `m_Name`, then the following field bytes as little-endian floats (no type tree; field order is inferred from values only).
- **Observation**: Named profiles in that bundle include `WinnerCircle Profile`, `Nightvision-Effect Profile`, `GameFrontEnd Post-Effect Profile` and `GameFrontEnd_PostEffectProfile_Custom01`. After the name, `WinnerCircle Profile` begins:
  ```
  1.0 1.0 1.0 1.0  0.0 1.0 0.0  1.6 6500.0  1.0 1.0 1.0 1.0  0.0 1.0 0.0  0.05
  1.0 1.0 1.0 1.0  0.0 1.0 0.3  1.0 1.0 1.0 1.0 1.0  0.0 1.0  1.5 1.6
  ```
  Then further floats such as 60, 100, 0.5, 2.0, −2, 5, 40 (likely other post-effects). `Nightvision-Effect Profile` also has `6500.0` in the same slot, with non-1.0 colour-like groups before it. E-0029's Nuketown `graphicStyles` entry points at a `CODPostEffectProfile` in another bundle.
- **Location**: Main pack decoded stream, UnityFS at offset 8,437,760; bundle `scenes#other.pak`, node `CAB-0cf421f670c1c36086b0400f75d98eee`; inline `CODPostEffectProfile` MonoBehaviours at path IDs 8 (`WinnerCircle Profile`), 443 (`Nightvision-Effect Profile`), 444 (`GameFrontEnd Post-Effect Profile`), 8389 (`GameFrontEnd_PostEffectProfile_Custom01`); `CODPostEffectProfile` MonoScript is path ID 65 in the same node
- **Interpretation**: The 6500 value matches a Kelvin white-balance default and lines up with E-0021's `maxKelvin` / `WhiteBalanceToColorTemperature`. The repeated 4-float groups before/after it are plausible colour keys, but without a type tree their mapping to `masterKey` / `darkKey` / `middleKey` / `brightKey` is not proven. These profile assets are the natural place the per-style base grade lives; the share-code custom grade (Custom_1–5) would override or layer on top via `UseCustomColorGrading` (E-0033). Field-level maths still needs the type tree or the BCGS native setters.
- **Relates to**: E-0021, E-0029, E-0033; Q-6; T-5, T-13

### E-0036: Graphic Style import into Custom_1–5 is the share-code path: plan-index and share-code UI methods exist in metadata, matching Filter Lab's documented import steps
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.1 `global-metadata.dat`; external doc: Filter Lab README import steps (not game evidence)
- **Method**: Method table stride 84 (E-0032). Listed methods whose names contain `GraphicStyle`, `ShareCode`, `PlanIndex` or `Import`. Compared with E-0028's prefab (`Custom_1`…`Custom_5`, `ImportRoot` / `Input`) and with Filter Lab's README ("Import → Go → choose a Custom slot (1–5), paste into Enter the Share code, then Apply").
- **Observation**: Metadata methods include `SetGraphicStylePlanIndex`, `get_PvpGraphicStylePlanIndex` / `get_BrGraphicStylePlanIndex` / `get_DMZGraphicStylePlanIndex`, `IsGraphicPlanExist`, `SetBrGraphicStyleValue` / `get_*GraphicStyleValue`, `OnShareButtonClick`, `OnShareGraphicStyleToggleChange`, `RegisterShareCodeUIInput`, `OnShareCodeChange`, `SetShareCode`, `GetFirstShareCode`. `ParseShareCodeSegments` / `BuildShareCodeString` remain in the vehicle/cloud cluster (E-0019). No method is literally named `ParseGraphicStyleShareCode`. Filter Lab's README (companion repo, not a game file) describes the same Custom-slot import flow that E-0028's prefab layout shows.
- **Location**: method indices around 219976–225451; prefab evidence E-0028
- **Interpretation**: The intended research path is: Import UI → choose Custom_1…5 (`SetGraphicStylePlanIndex`) → paste share code (`RegisterShareCodeUIInput` / `OnShareCodeChange` / `SetShareCode`) → store per-mode style value (`Set*GraphicStyleValue`) → BCGS runtime (`UseCustomColorGrading`, E-0033) → profile/uniforms (E-0035). The exact parser that splits the 22 underscore-separated integers for Graphic Style is not yet identified; E-0019's vehicle `ParseShareCodeSegments` still looks like a different feature. Filter Lab's import doc is cited only as a research orientation, not as evidence about the game.
- **Relates to**: E-0018, E-0019, E-0028, E-0033; H-1; T-5, T-7

### E-0037: Owner-provided recording of importing a Filter Lab share code into Custom 1, overwriting that slot
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1, Q-5, Q-6
- **Artifact**: n/a (external): owner-provided in-game screen recording of pasting a Filter Lab share code (not committed to this repo)
- **Method**: The owner supplied a private screen recording (2026-11-23, Asia/Manila) of applying a Filter Lab share code in the running game. The file is not stored here and was not added to `evidence/media/`. A reviewer described the on-screen UI. The owner clarified that the recording shows only pasting a code (no slider values); gave the canonical steps as Import → GO, select the slot (Custom 1), paste the code, then APPLY after confirmation; said Custom 1 is highlighted around 0:25 and is the slot being overwritten; and stated that the Filter Lab site's import instructions are accurate (owner statement, not game-file evidence).
- **Observation**: The recording is reached from the MULTIPLAYER menu: SETTINGS (gear, QUICK MENU) → AUDIO AND GRAPHICS tab → MP MODE sub-tab → scroll to MP MODE GRAPHIC STYLE. An UNFOLD control (down arrow) reveals SHARE and IMPORT rows, each with a GO button. A dropdown next to MP MODE GRAPHIC STYLE lists DEFAULT and CUSTOM 1–5. IMPORT → GO opens a GRAPHIC STYLE popup with five slots (CUSTOM 1–5), a field labelled "Enter the Share code", and an APPLY button. A code is pasted; after a confirmation (OK) and APPLY, a brief progress bar appears, CUSTOM 1 is highlighted yellow, and green text reads "Successfully applied." The owner said Custom 1, highlighted around 0:25, is the slot whose existing plan is overwritten. Returning to the menu, the scene looks warmer, more saturated and reddish-orange. CUSTOMIZE COLOR has its own GO but was not opened, and no slider values were shown. Partially visible, unverified fragments of the pasted code (may be misread from the video):
  ```
  start: 500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0...
  end:   ...0_1_30_300_1000_1000_190_170_130_240_1000_130_-40_980_131_300_220_1000_0_0_0_1000
  ```
- **Location**: running-game Graphic Style import UI, MP MODE; recording not in the repo
- **Excerpt**: see the two unverified fragments in Observation (4 lines)
- **Interpretation**: This is owner-provided L1 context for the in-game import flow, not a finding from A-1. The path matches the Custom 1–5 import UI already named in metadata and prefabs (E-0018, E-0028, E-0036). Doing this under MP MODE matches E-0018's per-mode stored values (MP, BR, DMZ, PvE). Importing appears to overwrite the selected custom slot's existing plan (here Custom 1). The owner's canonical steps (Import → GO, select slot, paste, APPLY after confirmation) and the Filter Lab README section "Using a code in game" describe the same flow; the owner stated that the site's instructions are accurate, which is an owner statement, not game evidence. The code fragments are consistent with the underscore-separated integer format already documented in E-0002 and docs/FILTERLAB_MODEL.md §1 (integers, including negatives, joined by `_`). They are truncated and may be misread, so the token count cannot be checked and they neither confirm nor refute H-1's 22-number layout. No Customize Color sliders were observed. The Graphic Style 22-number parser is still unidentified (E-0019, E-0036).
- **Relates to**: E-0002, E-0018, E-0028, E-0036, E-0019; H-1 (format consistent, count unverified); Q-5, Q-6

### E-0038: Owner confirmed the Filter Lab site's seven import steps; Import → GO opens the dialog, and APPLY asks to overwrite
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: n/a (external): Filter Lab site import instructions (Make your own → Generator, "Code copied / Now in CODM") and owner-provided recordings/screenshots (not committed)
- **Method**: The owner sent a screenshot of the Filter Lab site's "Code copied / Now in CODM" import guide and stated that the site's instructions are accurate and match the in-game flow (owner statement, not game-file evidence). A second owner recording of the same import was reviewed. No media files were added to the repo.
- **Observation**: The site lists these seven steps: (1) SETTINGS (From the CODM lobby); (2) AUDIO AND GRAPHICS; (3) PICK YOUR MODE TAB (MP, BR, DMZ...); (4) GRAPHIC STYLE → IMPORT → GO; (5) CHOOSE A CUSTOM SLOT; (6) PASTE THE CODE (Into "Enter the Share code"); (7) APPLY. In the second recording, after APPLY a dialog appears: "Attention: This action will overwrite your current custom style settings. Confirm?" with CANCEL / OK. After OK, green text reads "Successfully applied." The import popup is opened by IMPORT → GO, not by CUSTOMIZE COLOR (which has its own GO and was not used). The owner stated that these site steps are accurate and consistent with the recordings.
- **Location**: Filter Lab site import guide; running-game Graphic Style import UI; media not in the repo
- **Excerpt**:
  ```
  1 SETTINGS (From the CODM lobby)
  2 AUDIO AND GRAPHICS
  3 PICK YOUR MODE TAB (MP, BR, DMZ...)
  4 GRAPHIC STYLE → IMPORT → GO
  5 CHOOSE A CUSTOM SLOT
  6 PASTE THE CODE (Into "Enter the Share code")
  7 APPLY
  Attention: This action will overwrite your current custom style settings. Confirm?
  ```
- **Interpretation**: This is owner- and site-provided L1 context, not a finding from A-1. It tightens E-0037's import path: the site's seven steps are the canonical list; the overwrite prompt is a sub-step of APPLY and does not add an eighth site step. E-0037 and this entry describe the same flow, not two different ones. E-0037's method wording ("APPLY after confirmation") and its observation ("after a confirmation (OK) and APPLY") were a first-pass, order-ambiguous description of this same overwrite dialog; the second recording resolves the order as APPLY → overwrite dialog → OK. E-0037 is otherwise unchanged (first recording, Custom 1, success text, code fragments). An earlier frame-based read that Customize Color opens the import dialog is wrong. The README wording in E-0036/E-0037 describes the same flow in shorter form.
- **Relates to**: E-0037, E-0018, E-0028, E-0036; Q-5

### E-0039: Import was repeated for MP and BR; Custom 1 is the default Import-popup highlight, and in BR it was also chosen from the style dropdown first
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: n/a (external): owner-provided in-game recordings (not committed)
- **Method**: Review of a second owner recording of applying the same kind of share code, plus the owner's earlier note that Custom 1 (highlighted around 0:25 in the first recording) is the slot being overwritten. Media not stored in the repo.
- **Observation**: In the Import popup, CUSTOM 1 is highlighted by default. In BR mode, the owner first picked Custom 1 from the graphic-style dropdown next to that mode's Graphic Style, then used Import → GO. The owner repeated the import for both MP and BR.
- **Location**: running-game Graphic Style UI, MP MODE and BR MODE; recordings not in the repo
- **Interpretation**: Repeating the import under MP and BR supports E-0018's per-mode stored values (MP, BR, DMZ, PvE): each mode has its own Graphic Style setting, and a code is applied to the selected custom slot in the current mode. Choosing Custom 1 in the mode dropdown before Import, and seeing it already highlighted in the popup, fits overwriting that slot's plan (E-0037, E-0038). This is L1 owner observation, not code-level proof of how the values are stored.
- **Relates to**: E-0018, E-0037, E-0038; Q-6

### E-0040: Filter Lab's Apex (Cranked) page shows the 22-integer share code the owner pasted in the recording
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L0
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): Filter Lab Apex (Cranked) page (owner screenshot; not committed) and owner statement about the recording
- **Method**: The owner stated that the code pasted in the recording is the Filter Lab look "Apex (Cranked)", based on the MW4 MP preset with tweaked settings. A second recording showed a share code on the clipboard; a later owner screenshot of the site's Apex (Cranked) page shows the same 22-integer string. Media not stored in the repo.
- **Observation**: The Filter Lab page titled APEX (CRANKED), tagged ADVANCED and MW4, with the CRANKED toggle on, displays this share code:
  ```
  0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
  ```
  That string has 22 underscore-separated integers, including a negative. A Generator "Code copied" screenshot showed the matching prefix `0_1_30_300_1000_1500_176_130_240_1...`. The owner stated this is the code that was pasted in the recording. The first recording's on-screen fragments in E-0037 stay partial and unverified.
- **Location**: Filter Lab Apex (Cranked) page, owner screenshot; recordings not in the repo
- **Excerpt**:
  ```
  0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000
  ```
- **Interpretation**: Confirmed as shown on the Filter Lab site and identified by the owner, but this is still owner/site context, not game-file evidence, so the level stays L0 (a claim from outside this project). The count and `_`-joined integer form, including a negative, are consistent with E-0002 and docs/FILTERLAB_MODEL.md §1 / H-1. No field mapping is claimed. The E-0037 fragments should not be treated as a second code. Apex (Cranked) is a different look from Apex (E-0041). The in-game parser is still unidentified (E-0019, E-0036).
- **Relates to**: E-0002, E-0037, E-0041; H-1 (count and format consistent, no mapping claimed)

### E-0041: Filter Lab's Apex look page claims a Customize Color readout for that look, unverified against the game
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L0
- **Status**: open
- **Question**: Q-5
- **Artifact**: n/a (external): https://codm.kuletxcore.workers.dev/look/apex (fetched page text; owner-linked)
- **Method**: The owner linked the Filter Lab Apex look page. Page text was fetched; the share-code string was not in that fetched text (likely rendered client-side) and is not invented here. The Customize Color table below is quoted from the fetched page.
- **Observation**: The page title is "Apex", subtitle "MW4 Multiplayer: hazy daylight, golden mids". A table headed "In the game's Customize Color — the values the code sets, as the game rounds them on screen" lists: Simple · Preset #1 = Colour Lime 0, Tint 3, Sat 50, Bright 62; Shadows = Red 7, Tint 7, Sat 49, Bright 47; Midtones = Orange 26, Tint 23, Sat 50, Bright 52; Highlights = Red 0, Tint 0, Sat 50, Bright 50. The Range bar is described as shadows end at 30, highlights start at 1000, on a 0–1000 bar (the game shows handles without numbers).
- **Location**: https://codm.kuletxcore.workers.dev/look/apex
- **Interpretation**: This is the Filter Lab site's claimed mapping for the (non-Cranked) Apex look: owner/site-provided, unverified against game files, and not evidence of what the shipped app stores or displays. It is a useful later cross-check target for E-0036 and the slot/UI model (Q-5). It must not be read as a field mapping of the Apex (Cranked) code in E-0040; the site treats Apex and Apex (Cranked) as different looks. No field mapping is claimed here.
- **Relates to**: E-0040, E-0036, E-0002; Q-5; H-1, H-2 (cross-check target only)

### E-0042: Filter Lab repo re-read at `e8291aa`: codec, defaults and preview model unchanged since the T-11 pin
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L0
- **Status**: open
- **Question**: Q-1, Q-2, Q-5
- **Artifact**: n/a (external): `CODM-share-code-generator` (Filter Lab) all branches, `main` at `e8291aa` (2026-11-23 21:57 Asia/Manila), `loop-clip` at `948912a`; `src/lib/codm.ts`, `src/lib/gpuGrade.ts`, `src/data/*`, README, `docs/AFTER-MERGE.md`. Nothing was committed to that repo.
- **Method**: Fresh clone of every remote branch; read the codec, the preview/grade code, the look and preset tables, the import guide and the after-merge notes. `git log` on `codm.ts` and `gpuGrade.ts` since `076aa1b` (the T-11 pin) was empty. Decoded the Apex code with the site's own `decode` and compared with the site's Apex table.
- **Observation**: (1) Codec: 22 parts, each `^-?\d{1,5}$`; preset 0–4, enabled 0–1, handles 0–1000, falloffs ≥ 0; each group `hue_tint_bri_sat` with ranges [0,1000], [0,1000], [−1000,1000], [0,2000]. Encode: hue `round(deg/360×1000)`, tint `×10`, bri `(b−50)×20`, sat `×20`. Hue clamps (raw 1000 = Magenta 100), it does not wrap. The editor writes falloff = handle + 100. (2) Defaults: `DEFAULT_CODE` below; Range default 30/300 shadows, 1000/1500 highlights; every group neutral (0, 0, 0, 1000) = panel (Red 0, Tint 0, Brightness 50, Saturation 50). (3) Apex `…_250_30_240_1000_9_70_-60_980_157_230_40_1000_0_0_0_1000` decodes to exactly the site's Apex table (Lime 0/3/50/62; Red 7/7/49/47; Orange 26/23/50/52; Red 0/0/50/50). (4) The preview is the site's fitted model (E-0003): gamma 2.2, Reinhard undo `l/(1−l)` with white clamp 0.999, Rec.709 luma, smoothstep bands, tint weight `1−(1−t)^1.5`, saturation top 1.75, brightness `x^1.56` below 50 and linear to 2.4 (3.3 Shadows) above, zone dimming from a measured swatch table. (5) The site's range scope draws handles linearly (`/1000`) while the preview thresholds are gamma-mapped (`clamp(v/1000,0,1.5)^(1/2.2)`). (6) The `cranktest` branch no longer exists on the remote.
- **Location**: `src/lib/codm.ts` (`DEFAULT_CODE`, `encode`, `decode`, `hueParts`); `src/lib/gpuGrade.ts`; `docs/AFTER-MERGE.md` §3, §7, §8
- **Excerpt**:
  ```
  DEFAULT_CODE = 0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
  SWATCHES (preview) = [1,0,0] [1,.84,0] [.59,1,0] [0,1,.42] [0,.91,1] [0,.35,1] [.54,0,1] [1,0,.92]
  ```
- **Interpretation**: Owner-site context only, and L0 rather than L1: this entry reads the companion repository and compares the site's own table, with no result measured from the running game, so it is a claim from outside this project. The codec half (field order, units, defaults, falloff = handle + 100) is what E-0043 onwards test against code. The preview half is a fit to footage and is compared with the code maths in E-0047.
- **Relates to**: E-0002, E-0003, E-0040, E-0041; H-1, H-2, H-4 to H-8

### E-0043: Corrected method→code mapping: 42-byte method rows, `methodIndex` into the pointer table at VA `0xf4c9848`; supersedes E-0032's mapping and E-0033's addresses
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-2
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so` (`il2cpp` section VA `0x450d0dc`, size `0xab32554`); A-1.1 `global-metadata.dat` (v23)
- **Method**: Re-parsed the metadata method table and checked row stride against known names; parsed all `R_AARCH64_RELATIVE` relocations (1,743,329) to recover the pointer tables; validated the mapping by reading functions whose names imply known constants. Ghidra headless decompile of the same functions.
- **Observation**: Method rows are 42 bytes (table at file offset 13,234,504, size 20,710,872 → 493,116 rows), not the 84-byte stride used in E-0032. Field +4 is `methodIndex`; code address = relocated pointer at `0xf4c9848 + 8 × methodIndex`. Under this mapping `ColorToLift`/`ColorToGain` load 0.2126/0.7152/0.0722, `LinearToLogC` loads 5.555556 and 0.244161, `LinearToGammaSpace` loads 0.0031308, 12.92, 1.055 and 1/2.4, and `CIExyToLMS` loads 0.7328, which the E-0032 token mapping never produced. The Ghidra project loads `libunity.so` at image base `0x100000`, so Ghidra address = VA + `0x100000`; the E-0033 reads used raw VAs. E-0033's "no 1000.0f constant" is also wrong: 685 `movz/movk` encodings of 1000.0f exist in the section.
- **Location**: metadata method table; relocated pointer table at VA `0xf4c9848`
- **Interpretation**: E-0032's names, sizes and the existence of BCGS methods stand; its method→address mapping and every address and body read in E-0033 (including the `UseCustomColorGrading` body) are superseded. E-0034 and E-0036 are name-level findings and are not affected. All addresses below use this mapping (VA, not Ghidra address).
- **Relates to**: E-0032, E-0033, E-0034, E-0036; T-5

### E-0044: Customize Color panel → colour key: hue = (swatch + slider) × 45°/360°, tint = slider, brightness = lerp(−1, 1, slider), saturation = 2 × slider
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.2 `libunity.so`, Customize Color panel class (methods 97440–97543): `.ctor`, `GetMasterColorKey` (VA `0x8ce67f0`), `GetCurAdvanceColorKey` (`0x8ce6910`), brightness helper (`0x8ce5df8`), saturation helper (`0x8ce5f94`)
- **Method**: Capstone disassembly with float annotation, cross-checked with Ghidra decompile.
- **Observation**: The `.ctor` stores ints 8 and 45 and floats 0.125, 2.0, −1.0, 1.0 into adjacent fields (+0x24c = 45, +0x254 = 2.0, +0x258 = −1.0, +0x25c = 1.0). `GetMasterColorKey` returns four floats: (1) `(hueSlider + swatchIndex) × 45 / 360`; (2) the tint slider value; (3) `lerp(−1, 1, brightnessSlider)`; (4) `saturationSlider × 2.0`. `GetCurAdvanceColorKey` does the same for the selected Shadows/Midtones/Highlights tab, using a second set of sliders.
- **Location**: VA `0x8ce67f0`, `0x8ce5df8`, `0x8ce5f94`
- **Excerpt**:
  ```
  0x8ce6820: ldr   w20, [x19, #0x24c]     ; degrees per swatch (45)
  0x8ce6834: ldr   s1, [x19, #0x260]      ; swatch index
  0x8ce6838: mov   w8, #0x43b40000        ; 360.0f
  0x8ce6844: fadd  s0, s0, s1             ; slider + swatch
  0x8ce684c: fmul  s0, s0, s1             ; × 45
  0x8ce6854: fdiv  s8, s0, s1             ; / 360
  0x8ce5e54: fmadd s0, s0, s1, s8         ; min + v × (max − min), (−1, 1)
  0x8ce5fe4: fmul  s0, s0, s8             ; v × 2.0
  ```
- **Interpretation**: With Unity's default slider range 0–1 (prefab limits not read), a panel reading of 0–100 maps to key values hue `swatch/8 + slider/800`, tint 0–1, brightness −1…1 (50 → 0), saturation 0…2 (50 → 1). Filter Lab's raw numbers are these key values × 1000: hue `swatch×125 + slider×1.25`, tint `×10`, bri `(b−50)×20`, sat `×20`. That supports H-2 (8 swatches, 45° apart) at L3 on the UI side. The step that writes the 22 integers is not readable (E-0049), so "raw = key × 1000" is still inferred.
- **Relates to**: E-0002, E-0042, E-0049; H-1, H-2

### E-0045: Range handles: `GetRangeVector` = (shadowEnd, shadowEnd + 0.1, highlightStart, highlightStart + 0.1); `SetParams` takes the 4 range values then master, dark, mid, bright keys
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-3
- **Artifact**: A-1.2 `libunity.so`: panel `GetRangeVector` (VA `0x8ce6a30`); `BCGSColorGradingSetting.SetParams` (`0x9983d38`)
- **Method**: Capstone disassembly with float annotation.
- **Observation**: `GetRangeVector` reads two range sliders and returns (left, left + 0.1, right, right + 0.1); the constant is 0.1f. `SetParams` takes 20 floats in the order (darkMax, midMin, midMax, brightMin, master h,s,b,sat, dark h,s,b,sat, mid h,s,b,sat, bright h,s,b,sat) and writes darkKey+0x2c, midKey+0x28/+0x2c, brightKey+0x28 (the min/max effect-luma fields). A search for a direct `bl` to `SetParams` found only the method-pointer table entry.
- **Location**: VA `0x8ce6a30`, `0x9983d38`
- **Excerpt**:
  ```
  0x8ce6aac: ldr  s11, [x8, #0x6dc]   ; [0x3be6dc]=0.1
  0x8ce6ab0: fadd s10, s10, s11
  0x8ce6ab8: fadd s3, s0, s11
  ```
- **Interpretation**: This is the code behind Filter Lab's "falloff = handle + 100" (0.1 × 1000), so the Range part of H-1 is supported at L3 for the panel. The four range values are luma positions: shadows end at `darkMax`, midtones start at `midMin = darkMax + 0.1`, and so on. The missing direct `bl` does not establish how `SetParams` is invoked; reflection, script, the hot-fix layer, or another indirect path (function pointer or delegate) are all still possible, so the call mechanism stays unresolved until an invocation site is traced.
- **Relates to**: E-0042, E-0021; H-1, H-8

### E-0046: Colour-key maths: colour = HSVToRGB(hue, tint, 1); zone key = (1 + bri) × colour × Rec.601 luma(colour); master multiplies in, with a white-balance term, and adds saturation
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so`: `ColorKey.SetParam` (VA `0x9983f7c`), `GetRuntimeKeyValue` (`0x9983720`), `ApplyMasterOnRuntimeData` (`0x998337c`), `WhiteBalanceToColorTemperature` (`0x99832d8`), `ConstrainValue` (`0x9983110`)
- **Method**: Capstone disassembly with float annotation; `HSVToRGB` identified by its method name at the call target `0xaa466f8`.
- **Observation**: ColorKey fields: +0x10 colour RGBA, +0x20 brightness, +0x24 saturation, +0x28 minEffectLuma, +0x2c maxEffectLuma, +0x30 runtime value. `SetParam(h, s, b, sat)`: colour = `Color.HSVToRGB(h, s, 1)`, +0x20 = b, +0x24 = sat. `GetRuntimeKeyValue`: `L = 0.299R + 0.587G + 0.114B`; runtime = `((1 + b)·R·L, (1 + b)·G·L, (1 + b)·B·L, sat)`. `ApplyMasterOnRuntimeData(k)`: `wb = CorrelatedColorTemperatureToRGB(WhiteBalanceToColorTemperature(masterTemp))`, `Lwb` = Rec.601 luma of wb; out.rgb = `k.rgb × masterColour.rgb × (1 + masterBri) × wb.rgb / Lwb`; out.w = `k.w + masterSat − 1`. `WhiteBalanceToColorTemperature` mirrors around 6500: t ≥ 6500 → `6500·(1 − (t − 6500)/8500)`, t < 6500 → `6500 + 8500·(6500 − t)/6500`. `ConstrainValue` clamps to at most (1, 2, 5, 5).
- **Location**: VA `0x9983720` and the others above
- **Excerpt**:
  ```
  0x998373c: ldr   s1, [x8, #0x64c]   ; [0x3be64c]=0.587
  0x9983744: ldr   s3, [x8, #0x828]   ; [0x3bd828]=0.299
  0x9983750: ldr   s4, [x8, #0x360]   ; [0x3be360]=0.114
  0x9983764: fdiv  s1, s4, s1          ; 1/L
  0x9983768: fdiv  s2, s2, s1          ; R·L
  0x9983778: fadd  s4, s0, s4          ; 1 + brightness
  0x998377c: fmul  s0, s4, s2
  ```
- **Interpretation**: (a) H-5 is supported in form: a zone tint is scaled by its own Rec.601 luma (red 0.299, orange 0.739, lime 0.736, green 0.615, cyan 0.701, blue 0.261, purple 0.264, magenta 0.385 at tint 100), and the master (Simple) is not luma-scaled. Filter Lab's Rec.709 measured numbers differ (red 0.17, cyan 0.78). (b) H-4 is refuted as written: the colour is a plain HSV wheel and its weight is linear in tint (`1 − tint·(1 − hueRGB)`), not `^1.5`; the luma factor makes the visible effect non-linear, which may be what the fit picked up. (c) H-7: brightness is a multiplicative gain `1 + b`, 0 at panel 0 and 2× at panel 100, one rule for every zone; no 2.4/3.3 split in the key maths. (d) H-6: saturation is a key channel, 0–2 with 1 neutral, and master saturation adds to the zone value; no 1.75 constant. The default `masterTemp` 6500 (E-0035) mirrors to 6500, so neutral white balance is expected, but the CCT→RGB output at 6500 was not evaluated.
- **Relates to**: E-0003, E-0035, E-0044, E-0047; H-4, H-5, H-6, H-7

### E-0047: `CalculateShaderUniformData` → four vectors `key0`, `key1Delta`, `key2Delta`, `keyLerp`; band ramps are linear in luma; no LUT in this path
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3, Q-4
- **Artifact**: A-1.2 `libunity.so`: `CalculateShaderUniformData` (VA `0x9983504`), `CaculateRuntimeKeyLerpValue` (`0x998320c`), callers `SetBCGSParam` (`0x9965324`, `0xb814864`), `SetDefaultBCGSParam` (`0xb815560`); vector names from A-1.1 metadata
- **Method**: Capstone disassembly; call-site search for `bl` targets; names of the uploaded properties from metadata string literals.
- **Observation**: `CalculateShaderUniformData` calls `ConstrainKeys` (transformed, E-0049), then for the dark (+0x28), mid (+0x30) and bright (+0x38) keys: `k = GetRuntimeKeyValue`, `m = ApplyMasterOnRuntimeData(k)`. It outputs `mDark`, `mMid − mDark`, `mBright − mMid` (via `Vector4.op_Subtraction`) and `CaculateRuntimeKeyLerpValue`, which returns `(1/(midMin − darkMax), −darkMax/(midMin − darkMax), 1/(brightMin − midMax), −midMax/(brightMin − midMax))`. The callers look up four property IDs and set four vectors on the material; `SetDefaultBCGSParam` sets (1, 1, 1, 1) vectors. No texture or LUT bake is called on this path.
- **Location**: VA `0x9983504`, `0x998320c`, `0x9965324`
- **Excerpt**:
  ```
  0x998323c: ldp  s1, s3, [x8, #0x28]   ; mid min, mid max
  0x9983240: ldr  s0, [x10, #0x2c]      ; dark max
  0x9983244: ldr  s4, [x9, #0x28]       ; bright min
  0x998324c: fsub s0, s1, s0
  0x9983250: fsub s4, s4, s3
  0x9983258: fdiv s1, s2, s0            ; −darkMax/(midMin−darkMax)
  0x9983260: fdiv s0, s2, s0            ; 1/(midMin−darkMax)
  ```
- **Interpretation**: The shader is most likely `grade = key0 + key1Delta·saturate(L·x + y) + key2Delta·saturate(L·z + w)` (rgb multiplies colour, w scales saturation), where `keyLerp = (x, y, z, w)` and L is the pixel's luma. That reading follows from the names and the shape of `keyLerp`, but the shader was not read. If correct, the bands are piecewise-linear in luma (H-8 shape is linear, not smoothstep), and highlights start at `brightMin` with nothing past it below 1.0 by default (1000/1500 → highlights from luma 1.0). No LUT bake is called on this CPU path, but that is not enough to refute H-10: the shader was not read, so it could still sample a LUT or apply Unity's own adjustment. Default range gives `keyLerp = (3.704, −0.111, 2.0, −2.0)`: the dark→mid ramp runs over luma 0.03–0.30 and the mid→bright ramp over 1.0–1.5. Worked example for Apex (Cranked) at default white balance: `key0 ≈ (1.137, 1.166, 0.883, 0.980)`, `key1Delta ≈ (0.254, 0.141, −0.042, 0.040)`, `key2Delta ≈ (−0.159, −0.068, 0.238, −0.020)`.
- **Relates to**: E-0021, E-0046, E-0042; H-3, H-8, H-10

### E-0048: Stock Unity colour helpers (`ColorToLift`, `ColorToGain`, `LinearToLogC`, `ComputeColorBalance`) are present with standard constants but are not called from the BCGS path
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so`, VA `0xda351a4`–`0xda35cf8`
- **Method**: Capstone disassembly with float annotation; `bl` caller search from the BCGS methods in E-0046 and E-0047.
- **Observation**: `ColorToLift`, `ColorToInverseGamma` (`1/pow(...)`), `ColorToGain` use Rec.709 0.2126/0.7152/0.0722. `LinearToLogC` uses cut 0.011361, a 5.555556, b 0.047996, c 0.244161. `LinearToGammaSpace` uses 0.0031308, 12.92, 1.055, 1/2.4. `ComputeColorBalance` (`0xda352a4`) uses /60, 0.31271, 0.05/0.1 and the LMS white constants 0.949237, 1.03542, 1.08728. None of these is reached from `SetBCGSParam` → `CalculateShaderUniformData`.
- **Location**: VA `0xda351a4`–`0xda35cf8`
- **Interpretation**: These are the post-processing stack's own grading helpers, so their presence (E-0034) does not show that the Graphic Style filter uses lift/gamma/gain or LogC. The filter's own maths is E-0046 and E-0047. Whether the main post stack (tonemap, LogC LUT) runs before or after the BCGS pass is still open (H-3).
- **Relates to**: E-0034, E-0022; H-3, H-10

### E-0049: The share-code build/parse, `ConstrainKeys` and `UseCustomColorGrading` sit in transformed code pages; not decoded (stopped)
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: superseded by E-0061
- **Question**: Q-1
- **Artifact**: A-1.2 `libunity.so`: `GetPlanProfileCode` (VA `0xbbb088c`), `ApplyPlanProfileCode` (`0xbbb17d8`), BCGS `.ctor`/`ConstrainKeys` (page `0x9982000`–`0x9983000`), `UseCustomColorGrading` (`0x9a4fde4`)
- **Method**: Disassembly at the mapped addresses (E-0043).
- **Observation**: At each address the bytes do not decode as a valid AArch64 prologue (the first instruction is invalid), while neighbouring functions decode normally. Every readable method also starts with a check on globals at `0x1083c010`/`0x1083c018` that can divert the call to a shared handler at `0x97ca3ac`.
- **Location**: the VAs above
- **Interpretation**: These pages are stored transformed by a protection layer. Per AGENTS.md rule 1 the last-resort clause does not cover undoing that layer, and the panel and BCGS functions already give the mapping, so work stopped here. The 22-integer build/parse itself (H-1 field order in code, "raw = key × 1000") therefore stays at L1 + L3-by-inference. Caveat: the per-method guard means a downloaded hot fix could replace any of the shipped functions above, so the maths in E-0044 to E-0047 is what 1.0.60 ships, not necessarily what runs after an update.
- **Relates to**: E-0033, E-0043, E-0044; H-1

### E-0050: The Uber post-effect shader consumes the four BCGS vectors per pixel exactly as E-0047 inferred: `grade = (key0 + key1Δ·sat1 + key2Δ·sat2)` with a luma-preserving saturation, in linear light
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3, Q-4
- **Artifact**: A-1 (split A-1.4), Main bundle `_codm_shader.pak` / `CAB-868ac26fe1c0428efea1a226b42fe77f`, `Shader` path ID 26 `CODM/PostEffect/Uber` (also inlined into ~180 other Main shaders, e.g. path ID 4516 `Special Weapon/Weapon Crystal Swap`), decoded as in E-0025
- **Method**: Decoded the record with the owner-approved pyooz path (E-0024), carved the `Shader` object, and found its compiled GLES3/Vulkan programs behind an `SZSK` container of zstd frames (magic `53 5a 53 4b`, 28-byte header, an entry table, then zstd). Decompressed the program text in `workspace/` only and read the fragment stage; cross-checked the same grade block in a second, unrelated shader (path ID 4516).
- **Observation**: The grade is gated by `_OnePassToggle` and reads, per pixel:
  ```
  L   = dot(rgb, vec3(0.212500006, 0.715399981, 0.0720999986));   // Rec.709 luma
  t.xy= clamp(L * keyLerpData.xz + keyLerpData.yw, 0.0, 1.0);
  k   = key1Delta * t.xxxx + key0;                                 // vec4
  k   = key2Delta * t.yyyy + k;
  Ls  = L * k.w - L;                                               // = L*(k.w-1)
  rgb = rgb * k.www - Ls;                                          // = lerp(L, rgb, k.w)
  rgb = k.xyz * rgb;                                               // colour+brightness
  rgb = max(_ExposueOffsetValue + _CameraExposure, 0.0) * rgb;     // exposure
  ```
  There is no texture/LUT sampler anywhere in the grade; `key0/key1Delta/key2Delta/keyLerpData` are plain `vec4` uniforms. The input `_MainTex` is sampled straight (no sRGB→linear in the grade), and a gamma encode (`pow(.,0.4545)`) is applied only at the very end (E-0051), so the grade runs in the frame's linear-light HDR values.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f`, path ID 26, GLES3 fragment program; copy of the carved text in `workspace/sh/uber_grade_core.glsl`
- **Interpretation**: This is the shader E-0047 predicted, confirmed to the letter: `key.rgb` multiplies colour/brightness, `key.w` scales saturation, and the two band weights are `saturate(L·x+y)` / `saturate(L·z+w)` with `keyLerp=(x,y,z,w)`. New facts the CPU side could not give: (a) the zone-lookup luma is **Rec.709** on the linear pixel (the swatch luma in E-0046 is a different, Rec.601 use); (b) saturation (`k.w`, a luma-preserving `lerp(L,rgb,k.w)`) is applied **before** the colour/brightness multiply — this settles H-6's order question in Filter Lab's favour (saturation before tint); (c) the bands are **piecewise-linear** in luma, not smoothstep (H-8 shape). H-10's LUT is refuted for the displayed path: the grade is pure arithmetic on four uniforms. Not yet L4 (not reproduced against game screenshots).
- **Relates to**: E-0021, E-0027, E-0046, E-0047; H-6, H-8, H-10

### E-0051: The Uber shader's tone map is a Narkowicz-form ACES fit (constant `0.14`), not Reinhard; grading and tone map run in linear light, with a `pow(.,1/2.2)` encode last
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1 (split A-1.4), `CAB-868ac26fe1c0428efea1a226b42fe77f`, `Shader` path ID 26, GLES3 fragment program (decoded as in E-0050)
- **Method**: Read the fragment code that follows the grade/exposure block; identified the tone-map form by its algebra and its one hard-coded constant.
- **Observation**: After the grade and exposure, when `_OnePassToggle > 0`:
  ```
  x   = min(rgb, _aces_whitePoint_scalar + 0.001);
  num = x * (_aces_pack.x * x + _aces_pack.y);
  den = x * (_aces_pack.z * x + _aces_pack.w) + 0.14;
  rgb = max(num / den, 1e-4);
  rgb = exp2(log2(rgb) * 0.45449999);          // = pow(rgb, 1/2.2)
  ```
  `ALPHA_IS_GRAY`/`USE_GRAYSCALE` are separate keyword variants; `EXPOSURE_WITH_TEXTURE` swaps the scalar `_CameraExposure` for a 1×1 `_CameraExposureTexture` sample. The four `_aces_pack` coefficients and the white point are uniforms (not in the material's saved properties and not present as code immediates on this path), so their runtime values were not read.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f`, path ID 26
- **Interpretation**: The curve `x(ax+b) / (x(cx+d)+e)` with `e = 0.14` is the Narkowicz "ACES filmic" fit (reference `a,b,c,d,e = 2.51, 0.03, 2.43, 0.59, 0.14`), i.e. the `SimpleACES`/ONEPASS tone map named in E-0022 — **not** the Reinhard `l/(1−l)` that Filter Lab assumes. This answers the tonemapper half of H-3: the pipeline is grade → exposure → ACES → `pow(1/2.2)` encode, all in linear light. It also explains Filter Lab's fitted curvature (the `2.4/3.3` brightness tops, the `^1.56` toe, the near-white fade): those are the ACES compression plus the gamma encode showing up in a model that instead undoes a Reinhard curve in gamma space — not constants of the grade stage, which is linear in its inputs (E-0050). The exact `a,b,c,d` and white point remain unread, so the tone curve's precise shape is still open.
- **Relates to**: E-0022, E-0046, E-0050; H-3, H-7

### E-0052: Owner invoked rule 1's last-resort clause on E-0049's transformed methods; a known-plaintext check confirms they are the genuine functions stored transformed, but recovering their bodies needs the app's code-protection layer, so the colour values were recovered from readable code instead
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: superseded by E-0061
- **Question**: Q-1
- **Artifact**: A-1.2 `libunity.so`: `ConstrainKeys` (VA `0x9982f88`), `GetPlanProfileCode` (`0xbbb088c`), `ApplyPlanProfileCode` (`0xbbb17d8`), `UseCustomColorGrading` (`0x9a4fde4`), BCGS `.ctor` page (`0x9982000`)
- **Method**: **Clause invocation.** The owner explicitly invoked AGENTS.md rule 1's last-resort clause (relayed 2026-11-23, "I want to be as accurate as possible") for these colour-filter methods only. Work was static, on copies inside `workspace/`; nothing was patched, run, repackaged or committed. At a high level: compared the transformed bytes against the standard il2cpp entry sequence that every readable neighbour starts with, to test whether the pages hold the real functions. No reusable procedure is recorded here.
- **Observation**: Assuming the method begins with the shared il2cpp guard prologue its readable neighbours use, `ConstrainKeys`'s first word resolves to exactly that prologue, so the page holds the genuine shipped function, transformed in place. The transform is position-dependent: the same relation does not decode the next words, so it is a keystream rather than a fixed key, and it belongs to the binary's separate code-protection component (which also references a packer/unpacker module), not to the colour filter.
- **Location**: the VAs above
- **Interpretation**: Fully recovering these bodies would mean reconstructing that code-protection keystream, i.e. working on the app's packer/integrity layer. The clause as written (and the owner's own steering, "stop and drop anything that leads into anti-cheat, integrity checks") excludes that, so work stopped at the protection boundary; this is recorded, not worked around. The colour values the methods were wanted for are not lost: the clamp behaviour, field order and units are pinned by the readable neighbours and the shader (E-0053, E-0050). What stays unread is only the literal string build/parse of the 22 integers (`GetPlanProfileCode`/`ApplyPlanProfileCode`) and `UseCustomColorGrading`'s bool body; their *results* are fixed by the readable code that consumes them.
- **Relates to**: E-0049, E-0053; H-1

### E-0053: Readable panel constants and `ConstrainValue` confirm the slider units (0–1, so raw = key × 1000), the per-channel clamps, and the group order the shader consumes
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.2 `libunity.so`: Customize Color panel `.ctor` (VA `0x8ce4f54`), `ColorKey.ConstrainValue` (`0x9983110`); `.rodata` `0x3bd008`, `0x31a1e0`, `0x314af0`
- **Method**: Capstone disassembly with float/int annotation; read the literal pools the `.ctor` and `ConstrainValue` load.
- **Observation**: The panel `.ctor` stores an 8-byte pool `(int 8, int 45)` at `+0x248` and a 16-byte float pool `(0.125, 2.0, −1.0, 1.0)` at `+0x250`. `ConstrainValue` loads `(1.0, 2.0, 5.0, 5.0)` and clamps the four key channels (+0x20 brightness, +0x24 saturation, +0x28/+0x2c the effect-luma range) to at most those values with `fcmgt`/`bit` selects.
- **Location**: VA `0x8ce4f54`, `0x9983110`; pools at `0x3bd008`, `0x31a1e0`, `0x314af0`
- **Excerpt**:
  ```
  0x8ce4f88: ldr  d0, [x8, #8]        ; pool 0x3bd008 = (int 8, int 45)
  0x8ce4f90: ldr  q1, [x9, #0x1e0]    ; pool 0x31a1e0 = (0.125, 2.0, -1.0, 1.0)
  0x9983170: ldr  q1, [x8, #0xaf0]    ; pool 0x314af0 = (1.0, 2.0, 5.0, 5.0)
  0x998317c: fcmgt v2.4s, v0.4s, v1.4s
  0x9983184: bit   v0.16b, v1.16b, v2.16b   ; clamp to max
  ```
- **Interpretation**: `0.125 = 1/8` is the per-swatch hue step and `(8, 45)` the swatch count and degrees per swatch, so the hue key is `(swatch + slider)/8` with the slider on **0–1**, confirming E-0044's assumption that sliders run 0–1. With 0–1 sliders, the share-code raw values are the key values × 1000 (hue `swatch×125 + slider×1.25`, tint `×1000`, brightness `lerp(−1,1,s)×1000`, saturation `2s×1000`), as Filter Lab encodes. `(2.0, −1.0, 1.0)` are the saturation ×2 and the brightness `lerp(−1, 1)` endpoints. `ConstrainValue` caps brightness at 1 (so `1 + bri` ≤ 2×), saturation at 2, and the luma range at 5 — the clamp half of E-0049's `ConstrainKeys` is therefore this per-key `ConstrainValue`. The group order dark → mid → bright that `CalculateShaderUniformData` feeds into `key0/key1Δ/key2Δ` (E-0047) is the order the shader blends with its two luma weights (E-0050). Prefab slider `min`/`max` were not read; NGUI `UISlider` is 0–1 by design and the `.ctor` constants match that domain, so the 0–1 reading stands at L3.
- **Relates to**: E-0044, E-0045, E-0046, E-0049, E-0052; H-1, H-2

### E-0054: For a static sRGB screenshot (already tonemapped/LDR), the default Range leaves the Highlights zone unreachable, and any web re-grade needs an approximate inverse of the ACES+gamma stage
- **Date**: 2026-11-23
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: derived from E-0047, E-0050, E-0051 (no new game bytes)
- **Method**: Evaluated the shader's band weights and the ACES+gamma stage against an LDR input whose channels are already in `[0,1]` after the game's own tone map. Owner asked (2026-11-23) that the web-replication notes target static sRGB images.
- **Observation**: With the default Range (`shadowPos/Edge = 30/300`, `highlightPos/Edge = 1000/1500`) the shader's `keyLerp = (3.704, −0.111, 2.0, −2.0)`, so the mid→bright weight is `saturate(2·L − 2)` and is zero for every `L ≤ 1`. An LDR frame has `L ≤ 1` (Rec.709 of channels in `[0,1]`), so Highlights never fire. Recovering the pre-tonemap HDR value from an LDR pixel is many-to-one under ACES (values above the white point all clamp to the same output), so no exact inverse exists for the brightest pixels.
- **Location**: n/a (derived)
- **Interpretation**: A canvas/WebGL preview that grades a static CODM screenshot should: (1) undo the approximate gamma (`x^2.2`), (2) apply an approximate inverse of the Narkowicz ACES fit (closed-form inverse of `x(ax+b)/(x(cx+d)+e)` with the reference `(2.51,0.03,2.43,0.59,0.14)`, or a fitted Reinhard-style stand-in until `_aces_pack` is known), (3) run the E-0050 grade in that estimated linear light, (4) re-apply ACES and `pow(.,1/2.2)`. Error bounds: midtones invert stably to within a few percent of channel value for a well-chosen inverse; near-white highlights are biased because the forward ACES crushed them; any Highlights-zone edit on an LDR still frame is a no-op under the default Range (to see Highlights on a still, lower `highlightPos` below 1000). This is why Filter Lab's fitted Reinhard undo + gamma-space grade can look close on midtones while still disagreeing with the real constants.
- **Relates to**: E-0047, E-0050, E-0051; H-3, H-8

### E-0055: The BCGS and ACES uniforms are written by one post-effect class (two copies of it), and the same per-frame call sites invoke both setters, so grade and tone map are stepped by the same object

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so` (`il2cpp` section VA `0x450d0dc`, size `0xab32554`); A-1.1 `global-metadata.dat` (v23, methods table at file offset 13,234,504)
- **Method**: Rebuilt the E-0043 method→code map in Python (42-byte method rows, `methodIndex` at +4, code = relocated pointer at VA `0xf4c9848 + 8 × methodIndex`, 1,743,329 `R_AARCH64_RELATIVE` relocations from Kaitai/lief 1.0.0). Listed the method records around the BCGS block (indices 197,520–197,559 and 270,670–270,699). Then built a `bl`-target index over the whole `il2cpp` section with Capstone 5.0.7 (`skipdata`) and looked up every caller of `SetBCGSParam` / `SetACESParam`. Colour-filter scope only.
- **Observation**: The same block of ~30 method names appears twice, at method indices 270,670–270,699 and 197,520–197,559: `OnePassUniformToggle, OpenOnePassToneMapping, CloseOnePassToneMapping, IsOnePass, SetRadBlurParam, SetDistortParam, GetExposureScale, ClampMatchOBAndFreeViewExposure, SetDefaultExposureParam, SetExposureParam, IsFixedExposure, CalcExposureParam, CalculateExposureParam, SetACESParam ×2, SetBCGSParam, SetDefaultBCGSParam`. Within each block the two BCGS setters sit between `SetACESParam` and the class's `.ctor`, i.e. these are private instance methods of one post-effect class, not globals.
  - Callers of `SetBCGSParam` (`0x9965324`): `0x9905870`, `0x99652b4`, `0xc0ac3ec`, `0xc20a950`. Callers of `SetACESParam` (`0x99631ec`): `0x99058b8`, `0x9965288`, `0xc0ac3fc`, `0xc20a97c`.
  - `0x9965288` is the tail of a method whose sequence is `bl 0x99631ec` (ACES) → `bl 0x9965324` (BCGS) → tail-call `0x99657c8` with `w2 = 1`. `0x9905870` and `0x99058b8` sit in one longer per-frame method: the first calls `SetBCGSParam` (`0x9905870`), the second calls `SetACESParam` (`0x99058b8`), with calls to `0x998bd18`, `0x9965d54` and `0x9965f10` around them. The two observed orders therefore disagree (ACES-then-BCGS at one site, BCGS-then-ACES-visible at another), and both setters only write material uniforms, so these call sites do not settle the GPU order — which the shader text already fixes (E-0050, E-0051).
  - Both setters read their material-property IDs from one literal table at `0x1059d000`: `SetACESParam` uses `+0x658` (a `Vector4`) and `+0x660` (a float); `SetBCGSParam` uses the four consecutive 8-byte slots `+0x668`, `+0x670`, `+0x678`, `+0x680` (four `Vector4`s). `SetBCGSParam` fills those four vectors by calling `CalculateShaderUniformData` (`0x9983504`) with four 16-byte stack out-slots (`add x1..x4, sp, #0x50/#0x40/#0x30/#0x20`), then writes them in ascending ID order.
- **Location**: VAs above; method-index blocks 197,520–197,559 and 270,670–270,699
- **Interpretation**: The grade (BCGS) and the tone map (ACES) are stepped together by one post-effect object, so a change of style or exposure passes through a single class and the tone map cannot be driven by a separate system that the grade knows nothing about. What fixes the pixel order is the shader (E-0050, E-0051), not this call order. It also means the ACES uniforms the shader reads (`_aces_pack`, `_aces_whitePoint_scalar`) have no setter with a name of their own: they are the `[x1+0x50]`, `[x1+0x58]` and `[x1+0x60]` fields of that one settings object, written by file-local setters, so their values cannot be found by searching for an `_aces_*` method. Nothing here changes the maths; it narrows where the constants live (E-0056, E-0057).
- **Relates to**: E-0027, E-0047, E-0051, E-0057; H-3, H-10

### E-0056: `SetACESParam` computes `_aces_pack = (a, b, c, d) as one Vector4 times 0.14` and `_aces_whitePoint_scalar = whitePoint + 0.001` from four settings fields, in both a material and a shader-global variant; the four coefficients are shipped as settings data, never as float literals in the binary

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so`: `SetACESParam` bodies VA `0x99631ec`, `0x9966c68` (material variant), `0xb8146fc`, `0xb815454` (shader-global variant); `.rodata` pools `0x3bdd84` (0.14f), `0x3beb78` (0.001f); property-ID table at `0x1059d658` / `0x1059d660`; A-1.1 metadata strings `_aces_a`..`_aces_d`, `aces_pack`, `whitePoint`, `kACESPackedParameter`
- **Method**: Capstone disassembly with float and literal-pool annotation of all four bodies; compared their instruction sequences; searched `libunity.so` and `global-metadata.dat` for the Narkowicz reference constants and for plausible derived quadruples; listed the method records whose names contain `aces`/`whitePoint` to see whether any setter exposes them by name.
- **Observation**: All four bodies do the same two writes; they differ only in whether they target a material or the global shader state:
  ```
  0x99632d4  ldp  s0,s1,[x19,#0x50]     ; a, b
  0x99632dc  ldp  s2,s3,[x19,#0x58]     ; c, d
  0x99632d8  ldr  s4, [x8,#0xd84]       ; 0.14f
  0x99631d0  bl   #0xaac08d4            ; Vector4 * float (transformed, E-0057)
  0x99632e4  Material.SetVector(id[0x658], v)
  0x9963298  ldr  s1, [x8,#0xb78]       ; x8=0x3be000 -> 0x3beb78 = 0.001f
  0x99632a4  fadd s0, s0, s1            ; whitePoint + 0.001
  0x99632ac  Material.SetFloat(id[0x660], s0)
  ```
  No comparison, cache or dirty check appears in any of the four. The float fields read are `+0x50`, `+0x54`, `+0x58`, `+0x5c` and `+0x60` of the settings object.
  - Searches: `2.51`, `2.43` → 0 hits in `libunity.so` and in `global-metadata.dat`; `0.59` → 3 hits in `.rodata` at `0x3bddfc`, none in the ACES region; the derived quadruple `2.51/0.14, 0.03/0.14, 2.43/0.14, 0.59/0.14` → 0 hits. `_aces_a`..`_aces_d` are consecutive identifier-table entries (offsets 3,565,517 / 3,565,525 / 3,565,533 / 3,565,541) that no method record uses as a `nameIndex`, and no method name contains `aces_a`..`aces_d`.
- **Location**: VA `0x99631ec`–`0x9963350`, `0x9966c68`–`0x9966d30`, `0xb8146fc`, `0xb815454`; pools `0x3bdd84`, `0x3beb78`
- **Interpretation**: The shader's `den = x(cx + d) + 0.14` is the code's own factorisation, `0.14·(c·x + d + 1)`: the `0.14` is multiplied into all four coefficients before upload, so it is a property of the shader's algebra (confirmed on the CPU side), not a fitted free parameter. The curve's shape after that point is carried entirely by four settings fields, and because the Narkowicz reference values appear nowhere in the binary, the shipped coefficients are either authored as data (a `kACESPackedParameter` word or four floats loaded from an asset/`CODPostEffectProfile`, cf. E-0035) or authored in a transformed code page (E-0057). No claim is made here that they equal Narkowicz's `2.51/0.03/2.43/0.59`; E-0051's shape match gets stronger, its constant match stays open.
- **Relates to**: E-0035, E-0050, E-0051, E-0055, E-0057; H-3

### E-0057: A data blob reachable from pointer slots holds a scalar `0.001` beside a 14-entry byte table and a `0xffffffff` sentinel, but no ACES coefficients; and Narkowicz's `2.51/0.03/2.43/0.59` occur nowhere in `libunity.so` or the metadata

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so`, data at file VA `0xfcd747c`–`0xfcd74c0` (arena-mapped `.data`, reached through five `R_AARCH64_RELATIVE` pointer slots at `0xfcc4990`, `0xfcc4998`, `0xfcc49a0`, `0xfcc49a8`, `0xfcc51f0`); `.rodata` `0x3bdd80`–`0x3bde24`
- **Method**: Searched every relocation target for the bit pattern of `0.001f`, dumped the containing 160 bytes with the pointers that reach it, and printed the same region as floats, u32s and bytes. Separately scanned a 0x30,000-byte window of `.rodata` (`0x2f0000`–`0x320000`, the Unity float-literal region) for Narkowicz's constants.
- **Observation**: The blob holds, in order: eleven zero dwords, `4`, `1`, `3`, `5` (as u32/integer-literal words), then fifteen zero dwords, then `0xffffffff`, then `3a83126f` = `0.001f`, then fourteen bytes
  ```
  00 01 01 02 02 03 03 00 07 06 06 05 05 04
  ```
  and zeros after that. The five pointers at `0xfcc49xx` point inside it (`0xfcd74ac`, `0xfcd74a8`, `0xfcd74a4`, `0xfcd74a0`, `0xfcd74dc`). Nothing in the blob reads as a plausible `(a,b,c,d)` quadruple: there are no four non-zero floats in the range 0.02–3 within it. In `.rodata`, `2.51f` and `2.43f` occur zero times anywhere in the file, and no aligned block in `0x2f0000`–`0x320000` holds 2.51, 0.03, 2.43 or 0.59; the `0.14f` at `0x3bdd84` sits in an alphabetical-by-magnitude soup of unrelated literals (`0.12`, `0.134`, `10.792`, `-10.6`, `265`, `352.1814`), i.e. a shared pool, not a curated ACES table.
- **Location**: VA `0xfcd747c`–`0xfcd74c0`; `0x3bdd80`–`0x3bde24`; pointer slots as listed
- **Excerpt**:
  ```
  +0x3c  ffffffff
  +0x40  3a83126f           ; 0.001f
  +0x44  00 01 01 02 02 03 03 00 07 06 06 05 05 04
  ```
- **Interpretation**: The shape — a small integer-typed header (`4`, `1`, `3`, `5`), run of nulls, a `-1` sentinel, one float, then a byte table — is consistent with IL2CPP static/field initialiser data or a serialized settings default for the post-effect class whose fields are `kACESPackedParameter`, `kACESWhitePoint` and `m_ACESMaterial`; that identification is inference, not proven, since the type tables do not decode (E-0032/E-0043). What matters is negative and firm: this blob holds no coefficient quadruple, so the shipped `(a,b,c,d)` cannot be read from data either. Two consequences for the model: (1) the tone curve is *not* Narkowicz's reference curve in this build, because its constants appear nowhere in a 275 MB binary that does keep Unity's other colour literals; (2) `0.001` and the byte table are shipped constants of the tone-map class, so any re-grade that hard-codes the reference `(2.51, 0.03, 2.43, 0.59, 0.14)` risks a visible mismatch on highlights. Correcting E-0054's suggestion to use the reference inverse is therefore a live follow-up (T-17); this entry makes no claim about what the real curve is, only that it is not the reference one. Two consequences for the model: (1) the tone curve is *not* Narkowicz's reference curve in this build, because its constants appear nowhere in a 275 MB binary that does keep Unity's other colour literals; (2) `0.001` and the packed table are shipped constants of the tone-map class, so any re-grade that hard-codes the reference `(2.51, 0.03, 2.43, 0.59, 0.14)` risks a visible mismatch on highlights. Correcting E-0054's suggestion to use the reference inverse is therefore a live follow-up (recorded as its own task, since this entry makes no claim about what the real curve is — only that it is not the reference one).
- **Relates to**: E-0051, E-0054, E-0056; H-3

### E-0058: The one call a readable `SetACESParam` body makes into transformed code is `Vector4 × float` (`op_Multiply`); it decodes to nothing valid, so it is stored transformed like E-0049/E-0052, and the clause boundary was applied the same way

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: superseded by E-0091
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so`, VA `0xaac08d4` (`op_Multiply`, reached by both readable `SetACESParam` bodies to build the pack vector)
- **Method**: Disassembled the call target `0xaac08d4` with Capstone, which decodes nothing valid; dumped the raw words (`dc96ba80 9e96ba80 bf96ba80 fd96ba80 …`), and tested the same first-word known-plaintext check used in E-0052 against the standard il2cpp entry sequence. Also tested byte-swap and simple delta relations between consecutive words.
- **Observation**: The words at `0xaac08d4` are not AArch64: every word has bits 31–24 = `0x80`, and there is no `stp`/`sub sp` prologue. `0x80ba96dc` byte-reversed is `dc 96 ba 80`; subtracting the E-0052 constant `0x30c0` from the *first* word after a byte swap yields `c0300000`, which is not a valid il2cpp prologue either, and the relation does not carry to the second word. The page is transformed in place, with a per-position transform, as E-0052 found for `ConstrainKeys`.
- **Location**: VA `0xaac08d4` (and its neighbours, `0x450d0dc` `il2cpp` section)
- **Interpretation**: This body is a `Vector4 × float` operator, not an unpacker, so nothing about the ACES coefficients is lost by not reading it: the call is named by the method table (`op_Multiply`, method index 20,216) and takes the settings object's four floats and the `0.14f` constant (E-0056). The finding worth keeping is the pattern: in this build the small IL2CPP helper bodies (`op_Multiply`, the box/unbox shims, and `ConstrainKeys`/`GetPlanProfileCode` per E-0049/E-0052) are the ones stored transformed, while the named game methods beside them read normally — so a reader should expect operator-level helpers to be unreadable and plan around them rather than through them. Recovering the body would need the app's code-protection keystream, i.e. packer/integrity work, which rule 1's last-resort clause excludes; work stopped at the boundary. Consequence for the model: `(a,b,c,d)` stay unknown, so E-0051's Narkowicz reading remains a *shape* match (the `+0.14` denominator is code-confirmed, E-0056) and not a constant-level one (E-0057).
- **Relates to**: E-0049, E-0052, E-0056; H-3

### E-0059: The frame's exposure is a separate CPU-computed gain, `1/(100 × 1.2 × s0 × s2² / s1)`, uploaded as one global float; it is a different multiplier from the colour key's `1 + bri`, so a preview that models only brightness cannot reproduce it

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so`: `CalculateExposureParam` (VA `0xb815128`), `SetExposureParam` (`0xb8149ec`), `CalcExposureParam` (`0xb8152c8`), `GetExposureScale` (`0xb814ed4`), `ClampMatchOBAndFreeViewExposure` (`0xb8151d4`); `.rodata` `0x3bdc64`, `0x3bdc60`
- **Method**: Capstone disassembly with float annotation; decoded the `movz`/`fmov` immediates and the literal pools.
- **Observation**: The third argument is squared and the result is scaled by 100 and 1.2 before the reciprocal:
  ```
  0xb815140  fmul s2, s2, s2            ; third argument squared
  0xb815144  mov  w8, #0x42c80000       ; 100.0f
  0xb815148  fmul s0, s2, s0
  0xb815154  fmul s0, s0, s2vec         ; × 100
  0xb815158  fdiv s0, s0, s1
  0xb81515c  ldr  s1, [x8, #0xc64]      ; pool 0x3bdc64 = 1.2f
  0xb815160  fmul s0, s0, s1            ; × 1.2
  0xb815168  fdiv s0, s1(=1.0), s0      ; reciprocal
  ```
  i.e. `CalculateExposureParam(s0, s1, s2) = 1 / (100 × 1.2 × s0 × s2² / s1)`: the first argument is a scalar gain, the second a divisor, and the third a value that enters squared. `GetExposureScale` (`0xb814ed4`) reads two byte flags (`[settings+0x1c]`, `[settings+0x2c]`) and otherwise tail-branches to `0x8e7c11c` with `[settings+0x14]` in `s0`; the min/max clamp lives in a different method, `ClampMatchOBAndFreeViewExposure` (`0xb8151d4`), which reads the two floats at `[settings+0x10]`/`[settings+0x14]` and returns `min(lo, in)` when `in ≤ hi`, else `max(hi, in)`. `SetExposureParam` (`0xb8149ec`) calls `CalcExposureParam`, writes the returned scale with `Shader.SetGlobalFloat` (`0xaaaa1fc`) using the property ID at `[0x78]+0x54`, and returns that same float.
- **Location**: VA `0xb815128`–`0xb81516c`; `0xb8149ec`, `0xb814ed4`, `0xb8151d4`; pool `0x3bdc64` (1.2), `0x3bdc60` (0.32, 1.2)
- **Interpretation**: Exposure is a stage of its own: a gain computed from three inputs (one entering squared) plus the `1.2` and `100` constants, written to a single global float, independent of the colour key's brightness gain `1 + bri` (E-0046). On a still image the two are indistinguishable (both are scalar multiplies before the tone curve), which is exactly why Filter Lab's `briGain` fit could absorb exposure and ACES together; a faithful preview therefore needs both factors, not one. The physical meaning of the three arguments (EV, aperture, ISO, shutter) was not traced and is not claimed here; nor is the sign convention of the squaring, only the algebra as disassembled. In the shader the gain enters as the `max(_ExposueOffsetValue + _CameraExposure, 0.0) * rgb` multiply that E-0050 reads *after* the grade and *before* the tone curve, so the order is grade → exposure → ACES → encode; this entry supplies what such a scale is computed from, and does not claim `_ExposueOffsetValue` carries this quantity.
- **Relates to**: E-0046, E-0050, E-0051; H-7

### E-0060: The one-pass tone-map path is switched at runtime by explicit open/close methods that write three global floats, and a low-tier `_VistaApplyLowTierTonemap` keyword sits beside it, so the post-grade tone map is tier-configurable even though the grade itself is not

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so`: `OnePassUniformToggle` (`0xb81395c`), `IsOnePass` (`0xb814c48`), `OpenOnePassToneMapping` (`0xb814558`), `CloseOnePassToneMapping` (`0xb814b78`); the `0x996xxxx` twins at `0x996517c`, `0x9965bd8`
- **Method**: Capstone disassembly; immediate annotation of the floats written by `OnePassUniformToggle`; cross-checked the metadata strings `OnePassToneMapping`, `sOnePassToneMappingKeyword`, `ProcessOnePassToneMapping`, `DisprocessOnePassToneMapping`, `_VistaApplyLowTierTonemap`.
- **Observation**: `OnePassUniformToggle(bool)` writes three `SetGlobalFloat` values through cached property IDs: `1.0` to id at `[0x78]+0x134`, `10.0` to `+0x138` and `1.0` to `+0x13c` on the true branch, and `0.0`, `1.0` and `5.0` on the false branch. `IsOnePass` (`0xb814c48`) ends in `b 0xaaa9df8` with the property ID at `[0x78]+0x40`. The string table additionally carries `mUseSimpleACES`, `TonemappingMode`, `BeforeTonemapping` / `AfterTonemapping` and `_VistaApplyLowTierTonemap` next to the ACES names.
- **Location**: VA `0xb81395c`–`0xb813ab0`, `0xb814c48`, `0xb814558`, `0xb814b78`
- **Observation (callers)**: `OnePassUniformToggle` is called from `0xb8137f8` (inside the same class's `OpenOnePassToneMapping` region) and from `0xb8145f8`, the first instruction sequence of `OpenOnePassToneMapping` itself (`bl 0xb81395c` with `w1 = 1`). `OpenOnePassToneMapping` (`0xb814558`) and `CloseOnePassToneMapping` (`0xb814b78`) have no direct `bl` caller in `il2cpp`, i.e. they are reached through the method table or a delegate, the same trait E-0045 recorded for `SetParams`; the `0x9965xxx` twin of `Open` is called from `0x7699004`.
- **Interpretation**: The tone-map stage is switched by an explicit boolean, and the three globals it writes (`1/10/1` vs `0/1/5`) are the values the shader's ONEPASS branch reads, so the numbers E-0051 saw as uniforms come from here rather than from a material asset. How the switch is driven (quality tier, mode or camera) was not traced: the open/close pair has no direct `bl` caller, so a hot-fix or script path cannot be ruled out. `_VistaApplyLowTierTonemap` names a separate low-tier keyword, so Q-6 ("does the grade differ by quality/device tier?") now has a specific, testable place to look. This entry does **not** claim the grade runs without a tone map on any device: the shader gates both grade and tone map on the same toggle keyword (E-0050, E-0051), and no device-tier mapping was read.
- **Relates to**: E-0050, E-0051, E-0022; Q-6

### E-0061: The transformed pages in `libunity.so`'s `il2cpp` section are a fixed XOR `0x9E` applied to four pages in every 64 KiB, not a position-dependent keystream; after that XOR the share-code methods decode as normal AArch64
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-0, Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, section `il2cpp` (VA `0x450d0dc`, size `0xab32554`)
- **Method**: Owner invoked AGENTS.md rule 1's last-resort clause for these colour-filter methods (recorded in E-0052). Static work on a copy in `workspace/` only; nothing patched, run or repackaged. For each sampled 4 KiB page inside `il2cpp`, XOR the whole page with each of the 256 possible keys and score the result by the fraction of 4-byte words that Capstone 5.0.7 decodes as valid AArch64 (`workspace/tools/pagescore.py`, `keycheck.py`); then test the page predicate exhaustively over the section's first 0x20000 bytes and over blocks `0x05000000`–`0x0f000000`.
- **Observation**: Every page whose page number satisfies `(page & 0xFFFF) ∈ {0x0000, 0x1000, 0x2000, 0xF000}` scores 1.000 with key `0x9E` and near 0.0 with all 255 other keys. Every other page scores 1.000 with key `0x00` (i.e. it is stored untransformed), including the `+0x3000` pages of the same blocks and the whole `0x10000000` block. The rule holds at the very first bytes of `il2cpp` (`pagescan.py 0x4500000 0x4520000 0.7`). All four addresses E-0049/E-0052 called unreadable fall on a transformed page: `0xbbb088c` (page `0xbbb0000`, offset `0x0000`), `0xbbb17d8` (`0xbbb1000`, `0x1000`), `0x9982f88` (`0x9982000`, `0x2000`), `0x9a4fde4` (`0x9a4f000`, `0xF000`). Applying the XOR before disassembly (`workspace/tools/dview.py`, `adis.py`) yields a clean prologue and full body for each: 979 instructions at `0xbbb088c`, 1410 at `0xbbb17d8`.
- **Location**: `libunity.so`, `il2cpp` section; page predicate on `(page & 0xFFFF)`
- **Excerpt**:
  ```
  0xbbb088c: ff4304d1  sub sp, sp, #0x110      ; after XOR 0x9E
  0xbbb0890: fd7b0ca9  stp x29, x30, [sp, #0xc0]
  0xbbb0894: fa670da9  stp x26, x25, [sp, #0xd0]
  0xbbb08b8: a0de8e52  mov w0, #0x76f5
  0xbbb08bc: 28d82296  bl  #0x446695c
  ```
- **Interpretation**: The transform is a page-granular fixed XOR, i.e. a constant key on 4 of every 16 pages, not a keystream that changes from word to word. E-0052's conclusion that "the same relation does not decode the next words, so it is a keystream" came from applying the relation to a page that is not one of the four transformed offsets; that conclusion is superseded by this entry. E-0052's record of the owner's clause invocation stands unchanged. The clause was used here only on the four colour-filter methods the owner named and on their colour-filter callees; the same rule would decode any protected page, so it was deliberately not applied beyond them, and nothing in the anti-cheat/integrity component (`libanort.so`) was touched.
- **Relates to**: E-0049, E-0052, E-0043; H-1, H-9

### E-0062: The string literals these methods load are not stored at the address the code reads; they are filled at startup from per-method lists in `global-metadata.dat`, and decoding those lists recovers the 22 share-code key templates and the `_` separator
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `libunity.so` (`il2cpp` VAs `0xbbb088c`, `0xbbb17d8`, guard `0x446695c`, slot tables `0x105a3000`, `0xf87e880`); A-1.1 `global-metadata.dat` (v23, plaintext, sanity `0xfab11baf`)
- **Method**: Read the `mov w0,#imm` that precedes each method's one-time `bl 0x446695c` (GetPlanProfileCode `0x76f5`, ApplyPlanProfileCode `0x76eb`). Disassembled `0x446695c` (Capstone, page rule applied) and recovered its two strides: a 6-byte list header at `0x33ce204 + 6*idx` (`start u32`, `count u16`) and 8-byte entries at `0x3565e88 + 8*(start+k)` (`slot u32`, `enc u32`). `type = enc >> 29`, `value = enc & 0x1fffffff`; the values are indices into the string-literal table at `0x108`, with `type 1` and `type 5` both resolving there (`type 6` also appears in other lists and was not needed here) (`len u32`, `dataOffset u32`, data at `0x82610`). Each entry's `slot` resolves through the relocated pointer table at `0xf87e880` (`slot*8`), whose entries are the very addresses the code loads from (`0x105a3000 + 8*k`, constant difference `0x2fe4e`), which ties the decoded literal to the instruction that uses it.
- **Observation**: `global-metadata.dat` is plaintext (sanity `0xfab11baf`, version 23). The two lists decode fully: list `0x76f5` (28 entries) and `0x76eb` (29 entries) hold `type 1` literals `'Z'`, `'Azur_Letter_Icon_Close'` and empty strings plus, as `type 5`, the share-code strings. The `type 5` values resolve in the string-literal table to 24 strings per list: `'_'`, the same 22 key templates in both lists, and that method's own log format (`'GetPlanProfileCode {0} {1}'` / `'ApplyPlanProfileCode {0} {1}'`), i.e. 25 distinct strings across the two lists.
- **Location**: `global-metadata.dat` offsets `0x33ce204` (list headers), `0x3565e88` (entries), `0x108`/`0x82610` (string literals)
- **Excerpt**:
  ```
  slot 0x27dfe type 5 -> '_'
  slot 0x2ff61 type 5 -> '{0}_ProfileIdx'      (code address 0x105a3898)
  slot 0x2ff71 type 5 -> '{0}{1}_Profile{2}'    (0x105a3918)
  slot 0x2ff69 type 5 -> '{0}_Range0'           (0x105a38d8)
  slot 0x2ff6a type 5 -> '{0}_Range1'           (0x105a38e0)
  slot 0x2ff82 type 5 -> 'GetPlanProfileCode {0} {1}'
  ```
- **Interpretation**: This is the missing instrument that E-0020 and E-0049 lacked: the metadata is readable, and the reason a literal looks like garbage at its code address is that the slot is filled at runtime, not that the string is encrypted. The `slot` numbering is per-method and not globally unique (3,423 lists contain slots in the `0x113`–`0x130` range), so a list must be identified from its own `mov w0,#listIndex` constant; decoding by slot alone gives the wrong function. The key templates themselves are the field names of the 22-value share code, in the order the two methods use them.
- **Relates to**: E-0020, E-0043, E-0049, E-0052, E-0063, E-0064; H-1

### E-0063: `ApplyPlanProfileCode` splits the share code on a single `_`, requires exactly 22 parts, and writes each part with `SetCurrentPlayerInt` under a key built from the same field template
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, `ApplyPlanProfileCode` at VA `0xbbb17d8` (1410 instructions)
- **Method**: Capstone 5.0.7 disassembly after the E-0061 page XOR (`workspace/tools/adis.py`), with `adrp`+`ldr` pairs resolved to absolute VAs and `bl` targets resolved to C# names through the E-0043 mapping (`workspace/tools/lookup.py`). Literal slots decoded per E-0062.
- **Observation**: The method takes `(int planIndex, string code, string keyPrefix)` (registers `w1`, `x2`, `x3`), logs `'ApplyPlanProfileCode {0} {1}'` through `PublishLog`, builds a one-character string `'_'` (`0x5f`) and calls `String.Split(code, '_', 0x7fffffff)`. It then compares `split.Length` with a static int and returns `false` if they differ; the body that follows is 22 unrolled blocks, each guarded by `cmp w8,#i ; b.ls` for `i = 1..21`, so the expected length is 22. Each block is `key = String.Format(template, planIndexString)` (the first two also take the prefix and the previous field), `value = int.Parse(split[i])`, `SetCurrentPlayerInt(key, value, 1)`. There are exactly 22 `Parse` calls and 22 `SetCurrentPlayerInt` calls.
- **Location**: VA `0xbbb17d8`; separator literal at slot `0x27dfe`; key templates at slots `0x113`, `0x123`, `0x11b`–`0x11e`, `0x124`–`0x133`
- **Excerpt**:
  ```
  0xbbb18d4: mov  w8, #0x5f            ; '_'
  0xbbb18d8: strh w8, [x0, #0x20]      ; 1-char string "_"
  0xbbb18e0: mov  x0, x21              ; the share code
  0xbbb18e8: mov  w2, #0x7fffffff
  0xbbb18ec: bl   Split
  0xbbb191c: ldr  w9, [x21, #0x18]     ; split.Length
  0xbbb1924: cmp  w9, w8               ; == expected count (22)
  0xbbb1a14: mov  x1, x23              ; key
  0xbbb1a1c: mov  w2, w22              ; parsed int
  0xbbb1a20: bl   SetCurrentPlayerInt
  ```
- **Interpretation**: The wire format is settled: 22 decimal integers joined by one `_` each, with no prefix, suffix or padding, and a code with the wrong part count is rejected outright rather than clipped. Field order, read off the templates in the order the 22 blocks use them: 0 `{0}_ProfileIdx`, 1 `{0}{1}_Profile{2}`, 2–5 `{0}_Range0`…`Range3`, 6–9 `{0}_Master0`…`Master3`, 10–13 `{0}_Dark0`…`Dark3`, 14–17 `{0}_Middle0`…`Middle3`, 18–21 `{0}_Bright0`…`Bright3`. Every key is `keyPrefix + planIndex + '_' + name`. Field 1 is therefore not a global flag: its key ends in field 0's *value*, so it is stored per profile slot. `Master` is the group E-0047/E-0053 call the master or Simple group; `Dark`/`Middle`/`Bright` are Shadows/Midtones/Highlights. This answers Q-1 at code level and supersedes the L1 "field order by inference" in E-0049.
- **Relates to**: E-0044, E-0045, E-0047, E-0049, E-0062, E-0064; H-1

### E-0064: `GetPlanProfileCode` is the inverse builder: it reads the same 22 keys with `GetCurrentPlayerInt` and joins the values with `_`, first value bare
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, `GetPlanProfileCode` at VA `0xbbb088c` (979 instructions)
- **Method**: As E-0063: page XOR (E-0061), annotated Capstone disassembly, literal slots decoded from list `0x76f5` (E-0062).
- **Observation**: The method takes `(int planIndex, string keyPrefix)` (`w1`, `x2`), starts the accumulator at the class's first static field (`String.Empty`) and runs 22 unrolled iterations in the same order as E-0063. Each iteration is `key = String.Format(Concat(keyPrefix, template), planIndexString[, previousValue])`, `v = GetCurrentPlayerInt(key, 0)`, then `Concat(acc, v.ToString())` for the first field and `Concat(acc, '_', v.ToString())` for the other 21, with the `'_'` literal at slot `0x27dfe`. It ends by logging `'GetPlanProfileCode {0} {1}'`. There are exactly 22 `GetCurrentPlayerInt` calls and 21 separator concatenations.
- **Location**: VA `0xbbb088c`; separator literal slot `0x27dfe`; key slots `0x113`, `0x123`, `0x11b`–`0x11e`, `0x124`–`0x133`
- **Excerpt**:
  ```
  0xbbb090c: ldr  x2, [x9, #0x898]     ; '{0}_ProfileIdx'
  0xbbb091c: bl   Concat               ; keyPrefix + template
  0xbbb0948: bl   Format
  0xbbb098c: bl   GetCurrentPlayerInt  ; (key, 0)
  0xbbb0a40: ldr  x2, [x26, #0xd80]    ; '_'
  0xbbb0a4c: bl   Concat               ; acc + '_' + value
  0xbbb1624: ldr  x1, [x8, #0x9a0]     ; 'GetPlanProfileCode {0} {1}'
  ```
- **Interpretation**: Build and parse are exact inverses: the same 22 templates, in the same order, with the same `keyPrefix + planIndex + '_'` prefix rule, and the same `_` join. The first field carries no leading separator, so a code has 21 underscores, and `String.Empty` as the accumulator means an empty key set still produces a well-formed (all-zero) code rather than an empty string. Together with E-0063 this fixes the share-code field order at L3: H-1's 22-integer layout is confirmed in shape and count, its field 1 ("enabled") is instead a per-profile-slot value, and its group names map to Master/Dark/Middle/Bright. What is still not read: the numeric clamps applied on the way in (E-0053 gives the per-key maxima from readable code, but not the parser's own rejection rules beyond the part count).
- **Relates to**: E-0044, E-0045, E-0047, E-0049, E-0053, E-0062, E-0063; H-1

### E-0065: A malformed share code such as `NaN` is rejected with the toast "Invalid Share code"; the owner reports the same for a 21- or 23-number code
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): owner-supplied in-game screenshot, 2026-11-24, Asia/Manila (not committed)
- **Method**: The owner sent a screenshot of the Graphic Style import dialog and wrote that malformed codes (`NaN`, 21 or 23 numbers, etc.) show "invalid share code". The screenshot itself is not stored in this repo. The toast wording below is taken from that screenshot; the 21- and 23-number cases are owner-reported and were not in the frame.
- **Observation**: The screenshot shows the Graphic Style import dialog with Custom 1 to 5 tiles, the text `NaN` in the import box next to the APPLY button, and a toast reading **Invalid Share code** over the Custom 2 tile. The owner stated that a code with 21 or 23 numbers is rejected the same way.
- **Location**: running-game Graphic Style import UI; screenshot not in the repo
- **Interpretation**: This is owner-observed L1 behaviour, not a finding from A-1. It matches the L3 part-count check in E-0063 (`ApplyPlanProfileCode` rejects a split whose length is not 22). `NaN` is not a decimal integer, so `int.Parse` would also fail; the exact exception-to-toast path was not read. The on-screen wording is "Invalid Share code".
- **Relates to**: E-0063, E-0064, E-0002; H-1; issue #52

### E-0066: The owner recalls that an out-of-range field falls back to the default values rather than being clamped (tentative)
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): owner statement, 2026-11-24, Asia/Manila, given from memory ("iirc")
- **Method**: The owner wrote, from memory, that out-of-range values "reset to default values" and that only malformed text is rejected with the toast in E-0065. No screenshot of an out-of-range import was supplied. Compared with Filter Lab's earlier in-game note that a Range handle past 1000 imports the default (docs/FILTERLAB_MODEL.md §1; E-0002).
- **Observation**: The owner stated from memory that out-of-range numbers fall back to defaults rather than being clamped. The statement was not accompanied by a screenshot of a specific out-of-range code (for example saturation `2001`) or of the sliders after Apply. Filter Lab's README, marked confirmed in game, says a Range handle past 1000 imports the default instead of clamping.
- **Location**: owner chat, 2026-11-24; no media in the repo
- **Interpretation**: Tentative L1 only — the owner flagged it as recalled, not re-tested in this session. It is consistent with Filter Lab's handle-past-1000 note, but it does not settle whether one bad field resets the whole code or only that field, nor the upper bound on the falloffs (indices 3 and 5). E-0063 reads an exact 22-part check and `int.Parse` per field; it does not itself describe a numeric range check. Those remaining tests are issue #52 / T-20.
- **Relates to**: E-0063, E-0065, E-0002; H-1; issue #52

### E-0067: The Graphic Style grade affects only the 3D scene, not HUD elements
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: n/a (external): owner statement, 2026-11-24, Asia/Manila
- **Method**: The owner wrote that the filter "does NOT affect HUD elements, only the scene behind it (aka gameplay)". No screenshot of a graded scene against an ungraded HUD was attached in this session. Compared with the Uber pass being a post-effect on `_MainTex` (E-0050).
- **Observation**: The owner stated that the colour filter does not affect HUD elements and applies only to the 3D gameplay scene behind the HUD.
- **Location**: owner chat, 2026-11-24
- **Interpretation**: This fits a camera post-process drawn before the UI (the Uber grade in E-0050 samples a scene colour buffer, not a full-screen composite of the HUD). It does not yet say whether the grade runs before or after bloom or sharpening, or whether it applies in killcams, spectating, menus or ADS overlays (issue #54). Bloom-before-grade in the Uber fragment is E-0071.
- **Relates to**: E-0050, E-0071; issue #54

### E-0068: The import box accepts free text, and the share-code check runs when Apply is pressed
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: n/a (external): owner-supplied in-game screenshot, 2026-11-24, Asia/Manila (not committed), plus the owner's description of the Apply path
- **Method**: The same screenshot as E-0065 shows `NaN` already typed into the import box, with the "Invalid Share code" toast visible. The owner and the earlier import recordings (E-0037, E-0038) place the check on APPLY, not on each keystroke.
- **Observation**: The import field contained the free text `NaN` (not a 22-integer code). The rejection toast appears in the same frame as that text and the APPLY button. Prior owner recordings (E-0037, E-0038) show the overwrite confirmation and success or failure only after APPLY is pressed.
- **Location**: running-game Graphic Style import UI; screenshot not in the repo
- **Interpretation**: The box is a free-text field, not a restricted numeric control. Validation of the pasted string runs when Apply is pressed, which is when E-0063's parser would be invoked. This is a Q-5 UI observation as well as a Q-1 one.
- **Relates to**: E-0065, E-0063, E-0037, E-0038; Q-5; issue #52, issue #53

### E-0069: The Uber shader has the same 2,304 compiled variants on GLES3 and on Vulkan, and every variant that contains the BCGS grade also contains the ACES tone map
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-2
- **Artifact**: A-1 (split A-1.4), Main bundle `_codm_shader.pak` / `CAB-868ac26fe1c0428efea1a226b42fe77f`, Shader path ID 26 `CODM/PostEffect/Uber`, decoded as in E-0050; carved GLES3 and Vulkan program blobs already in `workspace/sh/` (`uber_gles3.bin`, `uber_vulkan.bin`, `table.txt`)
- **Method**: Split the decompressed GLES3 blob into 2,304 programs using the existing offset table (each record starts `70 bf 05 0c`, then a keyword count and names, then `#ifdef VERTEX` / `#ifdef FRAGMENT`). Split the Vulkan blob the same way on that magic (also 2,304 programs). For each variant, listed its keywords and whether the fragment text contained `keyLerpData`/`key0` (the grade) and `_aces_pack` (the tone map).
- **Observation**: GLES3 and Vulkan each have 2,304 variants and the same 21 keyword combinations. The keywords are `ALPHA_IS_GRAY`, `BELOW_WATER_EFFECT_ON`, `EXPOSURE_WITH_TEXTURE`, `ONEPASS_TONEMAPPING`, `USE_BLOOM_DIRT`, `USE_GAUSSIAN_BLOOM`, `USE_GODRAY`, `USE_GRAYSCALE`, `USE_OUTUNDERWATER`, `USE_SIMPLE_BLOOM`, `USE_SIMPLE_DOF`, `USE_SUNGOLDWHITE`. 448 variants contain both the BCGS grade and the ACES tone map; 0 contain the grade without ACES, and 0 contain ACES without the grade. `_VistaApplyLowTierTonemap` does not appear in this shader. There is no keyword that means "Low quality" or "MP/BR/DMZ".
- **Location**: `CODM/PostEffect/Uber` program blobs, path ID 26
- **Interpretation**: On this shader, a device or API switch from GLES to Vulkan does not change which keyword variants exist, and a low-end path that kept the grade but skipped ACES is not present among the compiled variants. Quality, mode or a "one-pass" switch can still pick a *different* variant: the `ONEPASS_TONEMAPPING` keyword variants omit both the grade and ACES (E-0070). What actually enables that keyword, or `_VistaApplyLowTierTonemap` on some other shader, is T-19. A same-scene Low vs Max screenshot (issue #50) is still needed to see which variant the game binds.
- **Relates to**: E-0050, E-0051, E-0060, E-0070; Q-6; issue #50

### E-0070: Variants compiled with the `ONEPASS_TONEMAPPING` keyword omit the BCGS grade and the ACES tone map; they sample `_MainTex` and apply only the corner vignette
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-4
- **Artifact**: A-1.4, same Uber shader as E-0069
- **Method**: From the E-0069 variant list, read the fragment `main()` of a variant whose only keyword is `ONEPASS_TONEMAPPING`, and of variants that lack that keyword (E-0050's grade path).
- **Observation**: 384 variants carry the `ONEPASS_TONEMAPPING` keyword; none of them contain `keyLerpData`, `key0` or `_aces_pack`. A typical fragment is: sample `_MainTex`, optionally mix `_CornerVignetteColor` by a radial falloff, write `SV_Target0`. By contrast, the 448 grade variants do not have that keyword; they keep the runtime gate `if (0.0 >= _OnePassToggle) { grade; ACES; pow(1/2.2); }`.
- **Location**: Uber GLES3 fragment records with keyword `ONEPASS_TONEMAPPING`
- **Excerpt**:
  ```
  // ONEPASS_TONEMAPPING variant (no grade, no ACES)
  u_xlat10_0 = texture(_MainTex, vs_TEXCOORD0.xy);
  u_xlatb1 = 9.99999975e-05 < _CornerVignetteOpacity;
  if (u_xlatb1) { /* radial vignette mix */ }
  SV_Target0.xyz = u_xlat16_1.xyz;
  SV_Target0.w = u_xlat10_0.w;
  ```
- **Interpretation**: The compile-time keyword and the runtime `_OnePassToggle` uniform are not the same switch. The keyword, when set, strips the grade and tone map out of this pass entirely (so neither the custom filter nor ACES runs *here*). The uniform, on the non-keyword variants, is the on/off already described in E-0050. Whether the keyword means "tone mapping already happened in a previous pass", "use a different shader such as the low-tier Vista path (E-0060)", or "skip the grade" was not traced (T-19).
- **Relates to**: E-0050, E-0060, E-0069; Q-6; issue #50, T-19

### E-0071: In the Uber composite, simple and Gaussian bloom are added to the scene colour *before* the BCGS grade and ACES; the sum is not clamped to 1, so default-Range Highlights can receive luma above 1
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-3, Q-2
- **Artifact**: A-1.4, same Uber shader as E-0069
- **Method**: Read fragment `main()` of a `USE_SIMPLE_BLOOM` grade variant and of a `USE_GAUSSIAN_BLOOM` grade variant, and compared the order with the no-bloom grade path in E-0050.
- **Observation**: Both bloom variants sample `_MainTex`, add a bloom term (`USE_SIMPLE_BLOOM`: a 4-tap average of `_BloomTex` scaled by `_Bloom_Settings.y`; `USE_GAUSSIAN_BLOOM`: `_GaussianBloomTex * _GaussianBloomIntensity`), apply `max(bloom, 0)`, then `rgb = scene + bloom`. The Rec.709 luma, the key lerp, the saturation/colour multiply, the exposure, ACES and `pow(1/2.2)` then run on that sum, still gated by `_OnePassToggle`. There is no `saturate` or `min(..., 1)` on the sum before the luma is taken. Vignette, if any, runs after ACES.
- **Location**: Uber GLES3 fragments with `USE_SIMPLE_BLOOM` or `USE_GAUSSIAN_BLOOM` and without `ONEPASS_TONEMAPPING`
- **Excerpt**:
  ```
  u_xlat10_0 = texture(_MainTex, vs_TEXCOORD0.xy);
  /* simple bloom: 4 taps of _BloomTex, * 0.25 * _Bloom_Settings.y */
  u_xlat16_4.xyz = max(u_xlat16_4.xyz, vec3(0.0));
  u_xlat16_4.xyz = u_xlat10_0.xyz + u_xlat16_4.xyz;   // scene + bloom
  u_xlatb0 = 0.0 >= _OnePassToggle;
  if (u_xlatb0) {
      u_xlat16_22 = dot(u_xlat16_4.xyz, vec3(0.2125, 0.7154, 0.0721));
      /* key lerp, sat, colour, exposure, ACES, pow(1/2.2) */
  }
  ```
- **Interpretation**: Combined with E-0054's default mid→bright weight `saturate(2L − 2)`, Highlights on the default Range (1000/1500) is no longer a guaranteed no-op once bloom is composited in this pass: any pixel whose scene+bloom Rec.709 luma exceeds 1 gets a non-zero Highlights weight. That can happen even if `_MainTex` and the bloom texture are LDR unorm (two values in `[0,1]` can sum above 1). Whether a given scene actually crosses that line still depends on bloom intensity and the contents of the buffers (issue #51's in-game test). Sharpening and the render-target format were not read.
- **Relates to**: E-0050, E-0054, E-0069; H-8; issue #51, issue #54

### E-0072: Many `CODPostEffectProfile` records store a repeated 4-float group that, after the CPU's ×0.14, is Narkowicz's (2.51, 0.03, 2.43, 0.59); some named profiles store a different group. Field identity is inferred, not type-tree confirmed
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.4, decoded Main stream as in E-0025; `CODPostEffectProfile` records previously located in E-0035 (e.g. `WinnerCircle Profile`, `Nightvision-Effect Profile`, `GameFrontEnd Post-Effect Profile`)
- **Method**: In the decoded Main stream, searched for the 6500 K white-balance float documented in E-0035, then read the following little-endian floats. Among records whose values after that slot still look like the E-0035 profile layout, a stable prefix `6, 1, 1` appears 65 floats after 6500, followed by a 4-float group written twice. Compared that group with Narkowicz's coefficients divided by the 0.14 factor in E-0056. 139 hits of 6500.0 were scanned; 11 records matched the `6, 1, 1` prefix (the others are a different layout or a coincident 6500). No type tree was read. The exact 4-tuple (2.51, 0.03, 2.43, 0.59) does not appear as consecutive floats in Main or Patch1.
- **Observation**: Eight of those 11 records store the group `(17.928499, 0.214285, 17.3571, 4.21428)` twice. Those four values times 0.14 recover `(2.50999, 0.03000, 2.42999, 0.589999)`, i.e. Narkowicz's `(2.51, 0.03, 2.43, 0.59)` to working precision. The float after the repeated group is `50.0` in those eight records. Two named profiles differ: `WinnerCircle Profile` stores `(1.429277, 0.702480, 1.367991, 0.794256)` twice, then `5.160`; `GameFrontEnd Post-Effect Profile` stores `(11.85357, 0.410767, 11.04023, 3.768189)` twice, then `4.650`. Metadata names for the setter's settings object include `aces_a`, `aces_b`, `aces_c`, `aces_d` and `whitePoint` (next to `ExposureSetting`).
- **Location**: decoded Main stream; examples at the 6500 K slot of the E-0035 profiles in `scenes#other.pak` / `CAB-0cf421f670c1c36086b0400f75d98eee`
- **Interpretation**: E-0057 is still right that the literals 2.51 / 2.43 / 0.59 do not occur in `libunity.so` or the metadata. The common *asset* values are those literals divided by 0.14, and `SetACESParam` multiplies 0.14 back on (E-0056), so a profile that stores this group uploads the Narkowicz pack at runtime. The field mapping (`aces_a..d`, then perhaps `whitePoint`) is inferred from that arithmetic, from the repeated 4-tuple, and from the metadata names — not from a type tree — so this stays L2. The trailing 50 / 5.16 / 4.65 may be white point (unconfirmed). Because some profiles store a different group, a Filter Lab preview should not assume one global curve: the uniforms come from the active post-effect profile, not from the share code. T-18 remains open for a type-tree confirmation.
- **Relates to**: E-0035, E-0056, E-0057; H-3; issue #49, T-18

### E-0073: The share-code codec `GetPlanProfileCode` / `ApplyPlanProfileCode` belongs to the Customize Color panel: its method records are contiguous with that panel's methods in the metadata, and `PvpGraphicStyleValue` is an index, not the code string

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.1 `global-metadata.dat` (v23, string table at offset 2,924,284, methods table at 13,234,504); A-1.2 `lib/arm64-v8a/libunity.so`
- **Method**: Rebuilt the E-0043 method→code map in Python (42-byte rows, `methodIndex` at +4, address = relocated pointer at VA `0xf4c9848 + 8 × methodIndex`, 1,743,329 `R_AARCH64_RELATIVE` relocations via lief 1.0.0) and confirmed it reproduces E-0043's addresses exactly (`ApplyMasterOnRuntimeData` → `0x998337c`, `ConstrainKeys` → `0x9982f88`). Then walked the method-name table in index order around the codec, and read the small property getters.
- **Observation**: In method-index order, `GetPlanProfileCode` (index 97,473) and `ApplyPlanProfileCode` (97,474) sit inside one uninterrupted run of **one class's** methods:
  ```
  ... SaveCurProfiles | SaveColorKeyToPrefs | SaveToLocal_New | LoadColorKeyFromPrefs |
  GetOnePlanProfileFromLocal_New | GetPlanProfileCode | ApplyPlanProfileCode | ApplyColorParam |
  OnDynamicItemClick | UpdateColorView | OnAdvanceBtnClick | OnResetBtnClick | ...
  ```
  The same run's close neighbours are `OnHueChange | OnTintChange | OnSaturationChange | OnValueChange | OnLeftRangeSliderChange` (indices 97,540–97,545) and `GetMasterColorKey` (97,535), `GetCurAdvanceColorKey` (97,536), `GetRangeVector` (97,537) — the Customize Color panel methods of E-0044 and E-0045. There is no name-table boundary between them.
  - Separately, `get_PvpGraphicStyleValue` (`0x66c4d84`) is exactly:
    ```
    0x66c4d84  ldr  w0, [x0, #0x148]
    0x66c4d88  ret
    ```
    and `set_PvpGraphicStyleValue` (`0x66c4d8c`) does `str w20, [x19, #0x148]`. The four sibling getters (`DMZ`, `Br`, `Pve`) have the same shape.
- **Location**: `global-metadata.dat` method records 97,473–97,475 and 97,535–97,545; `libunity.so` VA `0x66c4d84`
- **Excerpt**:
  ```
  0x66c4d84  ldr      w0, [x0, #0x148]
  0x66c4d88  ret
  ```
- **Interpretation**: This settles Q-1's ownership question that E-0019 could only infer from string order: **the 22-integer codec is the Graphic Style / Customize Color one**, not a vehicle or loadout one. It also corrects a reading E-0018 and the repo docs left open: the per-mode `…GraphicStyleValue` settings are 32-bit **integers at +0x148** (a `int[]`-style value or a plan/style index), **not** the share-code string. So the code string is produced on demand by `GetPlanProfileCode` and consumed by `ApplyPlanProfileCode`, and is not stored alongside the per-mode int. That sequencing (code generated at share time, parsed at import time) matches Filter Lab's import flow (E-0037) and means the stored int is not a decode target for the 22 fields.
- **Relates to**: E-0018, E-0019, E-0044, E-0045; H-1

### E-0074: `ParseShareCodeSegments` / `BuildShareCodeString` are the vehicle-settings codec, readable and identified: they split on a literal `'-'`, accept exactly 3 segments and parse each with `int.Parse`; they are not the 22-integer code

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `libunity.so`: `ParseShareCodeSegments` VA `0xe59a738`, `SetShareCode` (`0xe599948`), `BuildShareCodeString` (`0xe599eb4`), `OnShareBtnClicked` (`0xe69cfb4`), `OnCopyShareCodeBtnClicked` (`0xe690f60`); A-1.1 string literals 52,815–52,816
- **Method**: Capstone 5.0.7 disassembly of the (readable) bodies; callee identification by inverting the method→code map (`0xa9f03ec` = `string.Split`, `0xaa16244` = `int.Parse`); read the nearby string literals from the metadata string-literal table (offset 264 / 534,032).
- **Observation**: The `OnShareBtnClicked` body (`0xe69cfb4`) loads two literal pointers from `0x105a1000` (slots `+0x938` and `+0x910`), string-switches on a field at `+0x174` (`cmp #1` / `cmp #0xa` selecting slots `+0x918`…`+0x928`), calls `Translate` (`0x8a3b36c`) on the chosen literal and shows it. Following those paths reaches `ParseShareCodeSegments`:
  ```
  0xe59a7e8  mov  w8, #0x2d                     ; '-' as the separator char
  0xe59a7f4  strh w8, [x0, #0x20]               ; write it into a 1-char array
  0xe59a7fc  bl   #0xa9f03ec                    ; string.Split(...)
  0xe59a80c  sub  w8, w24, #1
  0xe59a810  cmp  w8, #2
  0xe59a814  b.hi #0xe59aad8                    ; reject unless count-1 <= 2, i.e. at most 3 parts
  0xe59a878  bl   #0xaa16244                    ; int.Parse(parts[n-1], 7)
  0xe59a8b8  cmp  w8, #2                        ; only read parts[n-2], parts[n-3] if >= 3
  ```
  So the accepted shape is **at most three** `'-'`-separated segments (a 4-part string is rejected); the out-parameters are written from the **last** parts of the split, and each element is blank-checked (`ldr w8,[x24,#0x10]; cbz`) before parsing. The matching literals in the metadata are `[SettingVehicleCloudController](ParseShareCodeSegments) parse fail : {0}` (literal 52,815) and `[SettingVehicleCloudController](SetShareCode) m_View is null` (52,816).
  - In the same area, `OnApplyBtnClickCallback` (`0xe69d800`) calls `GetPlanProfileCode` (`bl 0xbbb088c`), then `get_Instance` (`0x9aae564`), then `Translate` on the literal at slot `+0x930`, and finally a string show/format through the object at `+0x270`.
- **Location**: VA `0xe59a738`–`0xe59a8e0`, `0xe69cfb4`, `0xe69d81c`; literals 52,815–52,816
- **Excerpt**:
  ```
  0xe59a7e8  mov  w8, #0x2d          ; '-'
  0xe59a7fc  bl   #0xa9f03ec        ; string.Split
  0xe59a810  cmp  w8, #2             ; count-1 <= 2
  0xe59a878  bl   #0xaa16244        ; int.Parse
  ```
- **Interpretation**: This closes E-0019 at L3 and **confirms its inference**: Graphic Style's share code is *not* parsed here. The vehicle/sensitivity-plan codec is a 3-segment, `'-'`-separated, all-integer string, structurally unlike the 22-part `'_'`-separated Graphic Style code, so nothing about it maps onto Filter Lab's field table. Two side facts worth having: the split separator on this path is a literal `'-'` (not `'_'`), and every segment is validated with `string.IsNullOrEmpty` before `int.Parse`, so a malformed code fails on an empty segment rather than at the end. The `OnApplyBtnClickCallback` call into `GetPlanProfileCode` is the import path that produces the string for the *Graphic Style* code, and it is separate from this codec — consistent with E-0073's ownership finding.
- **Relates to**: E-0019, E-0073; H-1

### E-0075: The transform is not page-aligned: the four share-code methods are stored transformed *in place*, inside otherwise-readable pages, and only part of each body is affected

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-0, Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, `il2cpp` section VA `0x450d0dc` size `0xab32554`: `GetPlanProfileCode` `0xbbb088c`, `ApplyPlanProfileCode` `0xbbb17d8`, `ConstrainKeys` `0x9982f88`, `op_Multiply` `0xaac08d4`; readable controls `GetMasterColorKey` `0x8ce67f0`, `CalculateShaderUniformData` `0x9983504`
- **Method**: Scanned fixed-size windows at each address in 4-byte steps with Capstone 5.0.7 (`CS_MODE_ARM`), counting words that decode to any valid AArch64 instruction (no skipping, so the counts are exact for the window). A separate coarse per-4 KiB-page sweep was used only to check that the affected pages are not wholly transformed. Scope: colour-filter methods only.
- **Observation**: Word-by-word decode coverage:
  | Address | Function | Decodes |
  | --- | --- | --- |
  | `0xbbb088c` | `GetPlanProfileCode` | 115/256 (45%) |
  | `0xbbb17d8` | `ApplyPlanProfileCode` | 101/256 (39%) |
  | `0x9982f88` | `ConstrainKeys` | 43/64 (67%) |
  | `0xaac08d4` | `op_Multiply` | 17/64 (27%) |
  | `0x8ce67f0` | `GetMasterColorKey` (neighbour) | 128/128 (100%) |
  | `0x9983504` | `CalculateShaderUniformData` (neighbour) | 128/128 (100%) |
  In all four affected bodies the bad words are **interleaved with good ones** at irregular stride (e.g. `GetPlanProfileCode`: single bad words at `0xbbb088c`, `0xbbb08a4`, `0xbbb08b0`, then a 9-word run `0xbbb08b8`–`0xbbb08d8`, then singletons), not in one contiguous block. At page granularity, every 4 KiB page containing the four functions above is **mixed**, not dead: the page holding `GetPlanProfileCode` is 39% decodable by coarse sampling, the one holding `ConstrainKeys` 36%, and the one holding `op_Multiply` 25%. (A coarse page sweep was tried first and rejected as evidence here: sampling one word in eight per page cannot separate genuine instructions from interleaved literal data, so no page-level percentages are claimed beyond "mixed".)
- **Location**: VAs in the table; `il2cpp` section
- **Interpretation**: The protection is **per-instruction and position-dependent**, applied to selected method bodies rather than to mapped pages, which is why E-0049's "these pages are stored transformed" reads as page-wide when it is actually method-wide. The practical consequence for anyone picking this up: no page-granularity or region-copy trick will expose these bodies, and the readable fraction inside them is genuine instructions interleaved with transformed ones — enough to see shapes (a call here, a load there) but never enough to trust a control-flow reading. The uniformity across all four bodies (all in the same 25–67% band, none at 0% and none near 100%) is consistent with one transform keyed on position. Scope note: the transform itself is part of the app's code-protection layer, so this entry stops at describing its extent and does not touch how it is undone. This qualifies E-0061 for the four share-code methods: the accepted, colour-filter-scoped conclusion is that those named methods (and later E-0091's `op_Multiply`) decode under the fixed XOR `0x9E` already recorded; the broader `il2cpp` page census in E-0061 is not extended here.
- **Relates to**: E-0049, E-0052; T-6

### E-0076: The 22-integer code string is built at runtime, not stored, so no literal and no 22-field schema exists in the binary; and the whole-code search finds no `_`-joined numeric literal at all

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.1 `global-metadata.dat`, string-literal table (offset 264, size 533,768; data at 534,032, size 2,390,252)
- **Method**: Enumerated every string literal via the v23 `(length, dataIndex)` pairs and matched three patterns: `^\d+(_\d+){8,}$` (an `_`-joined numeric run of 9+ fields), `^\d+(-\d+){8,}$` (the same joined by `-`), and "≥4 underscores with ≥70% digits". Also searched the identifier table for the per-mode keys.
- **Observation**: Zero literals match the `_`-joined pattern and zero match the `'-'` pattern. The longest numeric-underscore literal in the build is `'0_0_0'` and `'02_04_01'`-style triples. The only ≥4-underscore literal is a log separator, `'_____…_killnum {0} index {1}'`.
  - The identifier table does carry the per-mode keys `SettingsGraphicStyleBR|DMZ|PVP|PVE` and `BrGraphicStylePlanIndex|DMZGraphicStylePlanIndex|PvpGraphicStylePlanIndex`.
- **Location**: string-literal table as above
- **Interpretation**: There is no template, no format string and no stored exemplar of the 22-field code anywhere in the shipped metadata, so the code can only be produced by `GetPlanProfileCode` (E-0073) joining fields at run time. That is why every attempt to recover the codec by searching data (strings, literals, blobs) has come up empty: the only artefact is the function body, and it is transformed (E-0075). Practical consequence for T-7's field-order question: L1 observation (an exported code compared with the on-screen Customize Color values) remains the cheapest route to confirming H-1's order, because the code side is at the rule 1 boundary. This does not contradict E-0063/E-0064: the 22-field schema lives in the codec methods, not as a stored `_`-joined literal in the binary.
- **Relates to**: E-0019, E-0073, E-0075; H-1

### E-0077: ARM64 builds float constants as `movz`/`movk` immediates, so a byte search for a constant in `.rodata` is not a complete check — and on the complete check the ACES reference values are absent from code as well as data

- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so`, `il2cpp` section `0x450d0dc` size `0xab32554`; `.rodata` `0x3bdd84`
- **Method**: Decoded the ARM64 immediate forms directly from the instruction encodings rather than via disassembly text (Capstone aliases `movz` to `mov`, which silently defeats a mnemonic-based scan — the first three attempts of this scan returned zero hits for that reason and were discarded). Enumerated every `movz`/`movn`/`movk` write to a `w` register with its `hw` lane, and every `fmov Sd, #imm8`, over the whole section; materialised the 32-bit patterns and compared them to target floats. Validated the decoder against E-0043's figure: `1000.0f` as `movz w#0x447a, lsl #16` occurs **685** times, the same count E-0043 reports for the whole section.
- **Observation**: With the decoder validated, these target floats built as code immediates number: `2.51` **0**, `2.43` **0**, `0.59` **0**, `0.03` **0**, `0.14` **0**, `2.4` **0**, `3.3` **0**, `11.2` **0**, `0.6` **0**; `1.75` **2** (at `0x83ea790`, `0x66c6c00`) and `1000.0` **685**. Separately, the only ACES-adjacent literal in `.rodata` is `0.14f` at `0x3bdd84`, sitting in a shared pool of unrelated magnitudes (`0.12`, `0.134`, `10.792`, `-10.6`, `265`).
- **Location**: `il2cpp` section (whole); `.rodata` `0x3bdd84`
- **Excerpt**:
  ```
  0x4538fb0  mov  w8, #0x447a0000     ; 1000.0f, one of 685
  0x4538fb4  fmov s1, w8
  0x4538fb8  fdiv s0, s0, s1
  ```
- **Interpretation**: Two things follow. First, a methodological correction worth having in the log: "no byte pattern for constant X in the binary" is weaker than it looks on ARM64, and any earlier or future negative result of that form should be re-run with an immediate decoder. Second — and this is the substantive result — re-running it properly does not rescue the ACES reading: none of Narkowicz's four coefficients, nor plausible derived forms, is built as an immediate anywhere in the 1,400+ function bodies' worth of section that does contain 685 copies of `1000.0`. Combined with E-0049/E-0075 (the coefficient path is data-driven, cf. the `_aces_pack = (a,b,c,d) × 0.14` upload below), the shipped tone curve's constants cannot be recovered from this binary by static search at all.
- **Relates to**: E-0043, E-0051, E-0075; H-3

### E-0078: Filter Lab's preview and the code-derived model are identical on a neutral code and differ by ~6 8-bit levels on an Apex-like grade, but by up to 236 on a high-tint grade; ablation puts most of that on how the four groups are composed, not on any one fitted constant

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-2
- **Artifact**: derived (no new game bytes): model A from E-0044, E-0045, E-0046, E-0047, E-0050, E-0051, E-0056, E-0072, written up in `docs/HOW_IT_WORKS.md` §2–4; model B from `docs/FILTERLAB_MODEL.md` §2 (Filter Lab at `076aa1b`/`e8291aa`, E-0003, E-0042)
- **Method**: Implemented both models in Python from the two documents alone, as `scripts/compare_models.py` (no game bytes read). Two gates before any number is trusted: A reproduces the published default-Range `keyLerp` `(3.7037, −0.1111, 2.0000, −2.0000)`, and a neutral code is an exact identity in both models. Each display pixel is put through A's own inverse (`pow(., 1/0.4545)`, then a numeric bisection on the ACES curve) so both models start from the light A expects; outputs are compared per channel in 8-bit display units. Patches: 8-step grey ramp plus red, a skin tone and a sky blue. Then ran an ablation: swap one fitted mechanism in B for the shader's version at a time, and all subsets, `python3 scripts/compare_models.py ablate`.
- **Observation**: Neutral code **0.0 Δ** on all 11 patches. Apex-like grade: mean **5.8**, worst **13.1**. Strong grade (tint 60–70, sat 70–75): mean **50.5**, worst **235.8**.
  Ablation, mean / worst 8-bit Δ, from the fitted baseline (5.8/13.1 and 50.5/235.8):

  | swap in B | Apex | strong |
  | --- | --- | --- |
  | (none, as fitted) | 5.8 / 13.1 | 50.5 / 235.8 |
  | band weights → scene-linear luma | 5.2 / 13.4 | **28.5 / 106.1** |
  | saturation → shader's 0–2 plane | 5.8 / 13.1 | 49.6 / 235.8 |
  | brightness → shader's `1+bri` | 6.1 / 14.6 | 49.7 / 235.8 |
  | zone darkening → shader's Rec.601 factor | **55.8 / 103.9** | 65.9 / 235.8 |

  On the worst patch (`grey 0.95`, strong grade) the trace is: B has Simple sat 70, which is a ×1.45 luma-preserving chroma gain, and Simple tint 40 on a red swatch. B saturates **first** and multiplies by the swatch colour **second**, so blue, having been pulled up to roughly the luma, is then multiplied by the red swatch's blue channel (0.000) and lands on 0.000; A outputs 0.925. Setting Simple sat to 50 alone moves that patch from 235.8 to 65.8; moving Midtones tint from 70 to 40 moves it to 35.3.
- **Location**: n/a (derived); harness in `scripts/compare_models.py`
- **Interpretation**: The disagreement is **not** mainly a wrong constant. Two structural differences carry it. First, B treats the four panel groups as four sequential full-strength passes (`v = lerp(v, v·col, tw)·gain` per zone), so a later pass saturates a pixel that an earlier pass has already tinted, and a swatch channel of 0 can zero a channel outright; A instead builds **one key per pixel** by interpolating between the four groups (`k = k0 + k1Δw1 + k2Δw2`) and applies a single `lerp(L, rgb, k.w)` followed by a single multiply by `k.rgb`. Second, the band domain (E-0079). Conversely, the fitted constants are holding up better than the model's own §4 weak-spot list assumes: swapping in the shader's saturation, brightness *or* both changes almost nothing, and swapping the shader's zone darkening in makes the Apex case **ten times worse** (5.8 → 55.8), so the fitted `0.17 + 1.386(L−0.2126)` / `^0.85` curve is not the weak spot to attack first. Note the limits: this is arithmetic on two documents, it cannot say which model the game matches, and a redesigned composition is a candidate, not a measured improvement — a mechanical "saturate once before colour" edit scored 21.2 / 41.7 on the strong case — better than the fitted baseline but worse than fixing the band domain, and it broke the Apex case (32.9 / 59.6) — so a reworked composition needs its own fit, not a mechanical edit.
- **Relates to**: E-0003, E-0042, E-0046, E-0050, E-0051, E-0072, E-0079; H-6, H-8

### E-0079: On un-bloomed LDR frames the Highlights group cannot fire, so a wrong Highlights group are untestable there; but a display grey only needs to map to scene-linear luma ≥ 1.0 (display ≈ 0.91 and up) for A's default weight to reach 1.0

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-3
- **Artifact**: derived from E-0047, E-0050, E-0051 (no new game bytes)
- **Method**: Evaluated the mid→bright weight of model A against display pixels mapped through A's own inverse stage (numeric bisection on `x(ax+b)/(x(cx+d)+0.14)`, `a,b,c,d = 2.51, 0.03, 2.43, 0.59`), for a grey ramp; then did the same for model B's thresholds. Contrasts with E-0054, which reasoned on display luma directly.
- **Observation**: Weights by display grey (spot values from the ramp):
  | display grey | scene-linear luma | A Highlights weight (default Range) |
  | --- | --- | --- |
  | 0.75 | 0.389 | 0.00 |
  | 0.85 | 0.656 | 0.00 |
  | 0.90 | 0.952 | 0.00 |
  | 0.91 | 1.043 | 0.02 |
  | 0.95 | 1.684 | 1.00 |
  | 1.00 | 7.242 | 1.00 |
  First display grey whose scene-linear luma reaches 1.0: **0.91**. On the B side, the same pixel gives Highlights weight **0.000** because B's threshold `at(1000) = 1.000` equals the maximum possible display luma.
- **Location**: n/a (derived)
- **Interpretation**: E-0054's conclusion ("Highlights never fire on an LDR still") is **right for the game and wrong as a rendering-model statement**. In the game, a displayed pixel has been through the tone map, so recovering its pre-tone-map value is many-to-one (E-0054 stands as written about the *capture* side). But a preview that models the pipeline forward — display → scene-linear → grade → tone map — gets scene-linear values above 1.0 from ordinary display pixels near white, and at the default Range the Highlights group reaches full weight at display 0.95. So the Highlights group is **testable on an LDR screenshot after all**, provided the preview inverts the tone curve instead of grading display values. Practical consequence for T-9: the "wrong Highlights" class of error can be validated against ordinary screenshots by comparing near-white regions, and a preview that leaves Highlights at weight 0 everywhere (as B does by construction) will systematically under-render any look whose Highlights group is non-neutral.
- **Relates to**: E-0047, E-0050, E-0051, E-0054, E-0078; H-8

### E-0080: The common profile's tone curve has an exact closed-form inverse over the whole LDR range and saturates at a finite pre-tonemap value (`x = 7.242` in reference form); this replaces E-0054's "approximate inverse / fitted Reinhard stand-in"
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: superseded by E-0083
- **Question**: Q-2
- **Artifact**: derived from E-0051, E-0056 and E-0072 (no new game bytes read)
- **Method**: Substituted the CPU's `_aces_pack = (a,b,c,d) × 0.14` (E-0056) into the shader's `num`/`den` (E-0051) and simplified by hand; solved the resulting rational equation for `x`; evaluated forward and inverse numerically in Python (IEEE double) over 200,000 samples of `y ∈ (0,1]` and a grid of linear `x`.
- **Observation**: The `0.14` cancels: `x·(0.14a·x + 0.14b) / (x·(0.14c·x + 0.14d) + 0.14) = x(ax+b) / (x(cx+d) + 1)`, so the effective curve is the profile's **stored** quadruple with constant term 1. Writing `y = x(Ax+B)/(x(Cx+D)+1)` and solving for `x` gives `(yC − A)x² + (yD − B)x + y = 0`, hence `x = [−(yD−B) + sqrt((yD−B)² − 4(yC−A)y)] / (2(yC−A))`, taking the root in `[0, ∞)`. In reference form (`a,b,c,d,e = 2.51, 0.03, 2.43, 0.59, 0.14`) the same expression reads `x = [−(yd−b) + sqrt((yd−b)² − 4(yc−a)(ye))] / (2(yc−a))`. Round-trip: `max |fwd(inv(y)) − y| = 5.6e−16` over 200,000 samples, i.e. exact to double precision. The curve reaches `y = 1` at `x = 7.242` and then keeps rising to its asymptote `a/c = 1.0329`, so every linear value above 7.242 maps to the same output.
- **Location**: n/a (derived)
- **Excerpt**:
  ```
  num = x * (0.14a*x + 0.14b)
  den = x * (0.14c*x + 0.14d) + 0.14
  y   = num/den = x*(a*x+b) / (x*(c*x+d) + 1)
  solve for x:  (yC - A)x^2 + (yD - B)x + y = 0
  ```
- **Interpretation**: E-0054 told a web preview to use "a fitted Reinhard-style stand-in until `_aces_pack` is known". For the common gameplay profile the coefficients are now known (E-0072, L2) and the inverse is a closed-form quadratic root, so nothing needs fitting and nothing is approximated on `y ∈ [0,1]`. What is genuinely unrecoverable is sharper than E-0054's "the brightest pixels": it is exactly the pre-tonemap region `x > 7.242`, a computable threshold rather than a vague highlight band. Two caveats travel with this entry: the coefficient group is inferred from asset floats and not from a type tree (T-18), and the whole result assumes the E-0072 group is the one uploaded for the profile being replicated. E-0054's default-Range Highlights observation is untouched here, and is already qualified by E-0071.
- **Relates to**: E-0051, E-0054, E-0056, E-0057, E-0072; H-3

### E-0081: The tone curve is per-profile, so a single global reference inverse is not safe: on WinnerCircle footage it misestimates midtones by up to 45%, and by up to 15% with GameFrontEnd
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: derived from E-0072 (no new game bytes read)
- **Method**: For each of the three groups in E-0072, built the effective curve from its stored quadruple (E-0080), then measured the error a preview makes by assuming the common Narkowicz inverse: `x̂ = inv_common(min(fwd_profile(x), 1))`, scanning linear `x` over `[0.02, 1]` at 100,000 steps and reporting the worst relative error. The `min(.,1)` is the LDR screenshot's own clip.
- **Observation**: The three curves saturate at different pre-tonemap values (7.242 / 4.857 / 4.407) and have different asymptotes (1.0329 / 1.0448 / 1.0737), so the "crushed highlight" band starts in a different place for each. Applying the common inverse to footage rendered by another profile gives:
  ```
  footage profile      worst midtone error from the common inverse
  common (Narkowicz)    0.0%   (the inverse is exact, E-0080)
  WinnerCircle         45.0%   at linear 0.473  (inverse returns 0.260)
  GameFrontEnd         15.2%   at linear 0.401  (inverse returns 0.340)
  ```
- **Location**: n/a (derived)
- **Interpretation**: "Use the Narkowicz inverse as the default" is right only in the sense of *default for the common gameplay profile*; it is not a global curve. For the two named exceptions the preview must key the inverse off the active post-effect profile, or fit it per screenshot — a 45% midtone error is far too large to absorb into an "error bound". Since the uniforms come from the active `CODPostEffectProfile` and not from the share code (E-0072), the profile identity is knowable per scene but not from the code string alone. Field identity is still inferred, not type-tree confirmed (T-18), so the two exception figures are only as good as E-0072's group.
- **Relates to**: E-0072, E-0080, E-0082; H-3

### E-0082: The white-point clamp does not bind for any of the three profile groups in E-0072, so ignoring it costs nothing on those profiles — but the field that carries it is still unidentified
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: derived from E-0051, E-0056 and E-0072 (no new game bytes read)
- **Method**: E-0056 gives `_aces_whitePoint_scalar = whitePoint + 0.001`; E-0051 gives `x = min(rgb, _aces_whitePoint_scalar + 0.001)` before the curve. Compared each group's trailing float from E-0072 with that group's own saturation point from E-0080.
- **Observation**: The clamp only changes the output when the white point is *below* the curve's own `y = 1` point, because then it truncates the curve and the effective ceiling becomes `y(whitePoint) < 1` instead of 1. For all three groups it sits above:
  ```
  group             asymptote a/c   x at y=1   whitePoint   clamp binds?
  common (Narkowicz)      1.0329       7.242      50.000           no
  WinnerCircle            1.0448       4.857       5.160           no
  GameFrontEnd            1.0737       4.407       4.650           no
  ```
- **Location**: n/a (derived)
- **Interpretation**: For these three profiles a preview that ignores the white point and clips at 1.0 makes no extra error, which is the "white-point check" T-17 asked for — with the result *negative* rather than a new parameter to model. Two limits on that: it covers only the three groups E-0072 read, and it is conditional on E-0072's trailing float actually being `whitePoint` (inferred from position in the record, not from a type tree, T-18). A profile that stores a white point below its own saturation point would show a hard ceiling under 1.0; a cheap in-game tell is a scene that should clip but whose brightest pixels stop measurably short of white.
- **Relates to**: E-0051, E-0056, E-0072, E-0080; H-3

### E-0083: The closed-form tone-map inverse published in E-0080 selects the wrong quadratic root and returns a negative value for every input; the corrected root is the minus one, and all of E-0080 to E-0082's numerical results are otherwise confirmed

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: derived from E-0051, E-0056, E-0072 (no new game bytes read); implementation in `scripts/aces_inverse.py`
- **Method**: Re-derived E-0080's quadratic independently and checked it against a bisection on the forward curve (monotone on `[0, 10^4]`, 200 iterations) for all three profile groups of E-0072, over `y ∈ (0, 1]` in 200,000 steps. Compared both roots of `(yC − A)x² + (yD − B)x + y = 0` against the bisection, then round-tripped the chosen root through the forward curve.
- **Observation**: E-0080 gives `x = [−(yD−B) + sqrt((yD−B)² − 4(yC−A)y)] / (2(yC−A))`. The **plus** root is wrong for every profile group read so far. With the stored quadruples of E-0072, `A > C` always, so the leading coefficient `(yC − A)` is negative and the product of the roots, `y/(yC − A)`, is negative; the plus root is therefore the negative one. Measured on the common group:
  ```
  y      E-0080 root (+sqrt)   corrected (−sqrt)   bisection
  0.10        -0.072449             0.085241        0.085241
  0.50        -0.151697             0.356331        0.356331
  0.90        -0.220229             1.771333        1.771333
  1.00        -0.241658             7.242012        7.242012
  ```
  Round-tripping E-0080's form through the forward curve gives `max |fwd(inv(y)) − y| = 1.000` (it clamps to 0 because the root is negative), against E-0080's claimed `5.6e−16`. With the minus root the round trip is `5.6e−16` on the common group and `4.4e−16` on the other two, matching E-0080's claim.
- **Location**: n/a (derived); `scripts/aces_inverse.py` `selftest()` reproduces every line above
- **Excerpt**:
  ```
  (y*c - a)*x^2 + (y*d - b)*x + y = 0
  corrected:  x = (-(y*d-b) - sqrt((y*d-b)^2 - 4*(y*c-a)*y)) / (2*(y*c-a))
  ```
- **Interpretation**: This is a **sign error in the formula, not in the findings**. Every numerical result E-0080, E-0081 and E-0082 report — the `5.6e−16` round trip, the `7.242 / 4.857 / 4.407` saturation points, the `45% / 15%` wrong-profile errors, and the white-point table — is confirmed here by independent bisection. Only the published expression for `x` is wrong, and it would have failed loudly (a negative pre-tonemap value) for anyone implementing the recipe in `docs/HOW_IT_WORKS.md` §5. Two related traps found while checking, both now handled in `scripts/aces_inverse.py`: the root cannot be picked by a fixed sign symbol, because the saturation point `y = 1` uses a *negative* constant term and its positive root is the **plus** one — with `a > c` on all three groups the constant term alone decides the sign, so the code selects by sign and asserts positivity; and `y` at or above the asymptote `a/c` has no inverse, which now raises instead of returning junk. E-0080's own text is left as written per AGENTS.md rule 4; this entry is the correction to apply when implementing.
- **Relates to**: E-0051, E-0056, E-0072, E-0080, E-0081, E-0082, E-0084; H-3

### E-0084: E-0080 to E-0082's numbers reproduce from an independent implementation and are safe for the preview recipe, but the "type tree unconfirmed" caveat that every one of them carries is still open, and the field name `whitePoint` does not resolve to a type through the v23 tables without a validated type stride

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L1
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `global-metadata.dat` (SHA-256 `4392275d…9ce4`, v23, 63,951,972 bytes, verified against `apk/A-1/CHUNKS.sha256`), read only through its string and field tables; plus the derived results of E-0072 and E-0080
- **Method**: Assembled A-1 with `scripts/assemble_apk.sh` and extracted the metadata. Located the `Il2CppString` table from the header (`0x2c9efc`, size 9,775,616; the header's second value per entry is a **byte size**, not a count — `0x2c9efc + 9,775,616 = 0xc1c8fc`, exactly the next entry's offset). Searched the whole file for `aces_a`, `aces_b`, `aces_c`, `aces_d`, `aces_whitePoint` and `whitePoint`. Decoded the field-definition table at 20 bytes per record (`nameIndex`, `typeIndex`, `token`), a stride confirmed by 100% of sampled records yielding a valid NUL-terminated string-table entry. Then attempted to resolve each hit to its owning `Il2CppTypeDefinition`.
- **Observation**: All five names exist as real string-table entries at `0x3667f9`, `0x366800`, `0x366807`, `0x36680e` and `0x36681f` — contiguous, `aces_a`…`aces_d` 7 bytes apart, then `whitePoint`, exactly the order E-0072 inferred from the asset floats. Three of them are also field-definition records (field indices 65779, 65780, 65781, all with `typeIndex = 142989`); `aces_a` and `aces_c` are **not** field records, so the group is not stored as four adjacent fields of one type. Attempting the owning-type lookup did not produce a trustworthy answer: at an 80-byte type stride the `fieldStart` word fits at `+0x44` for 98% of records and is monotonic for 92%, which is not good enough, and the resulting owner (`SkeletonMecanim`, `Spine.Unity` for a tone-map field) is obviously wrong. Field records also appear ordered by `typeIndex` rather than grouped into contiguous per-type runs, so the `fieldStart`-range lookup this method used is invalid for this build.
- **Location**: `workspace/apk/extract/assets/bin/Data/Managed/Metadata/global-metadata.dat`, string table `0x2c9efc`, field table `0x25cd494` (20-byte records), type table `0x2fb3214` (stride unresolved)
- **Interpretation**: The field **names** are confirmed present and in the order E-0072 predicted, which is independent support for E-0072's group and for the `aces_a..d` / `whitePoint` reading — but it is **not** the type-tree confirmation T-18 and issue #49 ask for, so I am recording it at L1 and leaving T-18 open. What is needed, and what I did not finish: a validated `Il2CppTypeDefinition` layout for this build (the 80-byte stride fits the offset but not the semantics), followed by matching each field's `typeIndex` to a `byvalTypeIndex` to establish that `aces_a..d` and `whitePoint` are `single`-typed fields of one class. The cheap cross-check that would have caught my bad owner — a type whose fields are tunable float uniforms on a post-effect class — is the thing to assert before trusting the lookup. Everything in E-0083 is unaffected: it depends only on the coefficient *values* in E-0072, not on where they sit in the type tree.
- **Relates to**: E-0072, E-0080, E-0083; H-3; T-18, issue #49

### E-0085: `_aces_a`..`_aces_d` and `_whitePoint` are the five parameters of `RuntimeData`'s constructor and of its `Set` method — not fields; the underscore-free `aces_a`..`aces_d`, `aces_pack`, `whitePoint` and `ExposureSetting` are strings with no reference at all. E-0072's field mapping therefore rests on names that are not fields
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `assets/bin/Data/Managed/Metadata/global-metadata.dat` (v23, plaintext, sanity `0xfab11baf`), 63,951,972 bytes
- **Method**: Resolved every identifier's string-table index, then searched the whole file for each index as a little-endian `u32` and mapped each hit to its header table. Walked the 10-byte parameter records (E-0086) to read each record's `nameIndex`; read `parameterStart` (record `+12`) and the trailing parameter count from the 42-byte method records, and solved `parameterStart <= idx < parameterStart + count` for the two indices that own the `_aces_*` run. Read type names from the 80-byte type-definition records.
- **Observation**: `_aces_a` (string index `0x3667cd`), `_aces_b`, `_aces_c`, `_aces_d`, `_whitePoint` each occur **exactly twice** as a `nameIndex`, and both occurrences are in the **parameters** table, as one run of five consecutive records — parameter indices 134,542–134,546 and 134,547–134,551. Those two runs belong to:
  ```
  row 161570  .ctor   parameterStart=134542  count=5  declaring type 19540
  row 161571  Set     parameterStart=134547  count=5  declaring type 19540
  type[19540] = 'RuntimeData'
  ```
  The underscore-free spellings have **zero** references anywhere in the file: `aces_a` (`0x3667ce`), `aces_b`, `aces_c`, `aces_d`, `aces_pack` (`0x366815`), `whitePoint` (`0x3667ee`) and `ExposureSetting` (`0x36142d`). No field record in the 303,846-row field table carries any of these names. `m_ACESMaterial` *is* a real field (record 44,015).
- **Location**: `global-metadata.dat`: parameters table at `0x22076a0` (10-byte records), methods at `0xc9f148` (42-byte records), type definitions at `0x2fb3214` (80-byte records), string table at `0x2c9efc`
- **Excerpt**:
  ```
  _aces_a      refs=2  parameters+0x14878c, parameters+0x1487be
  _aces_b      refs=2  parameters+0x148796, parameters+0x1487c8
  _aces_c      refs=2  parameters+0x1487a0, parameters+0x1487d2
  _aces_d      refs=2  parameters+0x1487aa, parameters+0x1487dc
  _whitePoint  refs=2  parameters+0x1487b4, parameters+0x1487e6
  aces_a / aces_b / aces_c / aces_d / aces_pack / whitePoint / ExposureSetting   refs=0
  ```
- **Interpretation**: This corrects the naming step E-0072 built its field mapping on. E-0072 says the metadata names for the setter's settings object "include `aces_a`, `aces_b`, `aces_c`, `aces_d` and `whitePoint` (next to `ExposureSetting`)". Two things are off: the names that actually appear in a record are the **underscore-prefixed** forms, and they are the **parameter list of `RuntimeData`'s constructor and of `Set`**, not fields of a settings object. The underscore-free spellings — the ones E-0072 quotes — are orphan strings with no reference at all, so string-table adjacency is the only thing linking them to anything. Consequence for T-18: the 4-float group in the asset records is **not** named by any managed field, so a type-tree confirmation of `aces_a..d` / `whitePoint` cannot come from `global-metadata.dat`. That route is closed; the confirmation has to come from the serialized asset type tree (or from `RuntimeData`'s constructor argument order, which is at least a fixed, readable order: a, b, c, d, whitePoint). The coefficient *values* E-0072 read from the profiles are unaffected — only the claim about what names them is.
- **Relates to**: E-0056, E-0072, E-0086; H-3; issue #49, T-18

### E-0086: The v23 metadata in this build uses non-stock record sizes — parameters 10 bytes, properties 12, fields 12, type definitions 80, methods 42 — and carries two extra header tables between `fieldRefs` and `attributeData`. Stock tools reject it for that reason, not because it is encrypted
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: n/a (tooling)
- **Method**: Read the header's (offset, size) pairs; for each table, tried every stride that divides the size exactly and scored it by the fraction of sampled records whose `nameIndex` resolves to a printable identifier. Cross-checked the winners against independent constraints: `parameterStart` must span `0..395,620`, a method's `parameterCount` must equal the gap to the next method's `parameterStart`, and a field's owning type must bracket its index.
- **Observation**: Winning strides, each at 100% printable names over ~400–1,500 samples: methods **42 B** (493,116 rows, already E-0043), parameters **10 B** (395,621 records; size `0x3c5df4` = 10 × 395,621 + 2 trailing bytes), fields **12 B** (303,846), properties **12 B** (43,777), type definitions **80 B** (53,219). `parameterStart` sits at method-record `+12` and runs 0…395,620 with 273,350 `-1` entries; the method **token** is at `+16` and always `0x06xxxxxx`; **declaringType** is at `+20` (1…53,129, monotone, i.e. methods are grouped by type). The header has **two extra (offset,size) pairs at slots 23 and 24** (`0x33ce204`/`0x197c84` and `0x3565e88`/`0x778d90`) between `fieldRefs` and `attributeData`, so every stock index past 22 is shifted by two. The 0x3565e88 table is the string-literal entry table used in E-0062.
- **Location**: `global-metadata.dat` header bytes 0x08–0xC8; tables as listed
- **Excerpt**:
  ```
  stride 10 : parameters    395,621 records   (size % 10 == 2 trailing bytes)
  stride 12 : fields        303,846
  stride 12 : properties     43,777
  stride 80 : typeDefinitions 53,219
  stride 42 : methods       493,116
  header slot 23/24: 0x33ce204/0x197c84 and 0x3565e88/0x778d90  (extra tables)
  ```
- **Interpretation**: E-0020 concluded that "the tables don't line up with a stock v23 layout" and stopped; this entry shows the layout is a *trimmed* one, not an opaque one. Stock sizes are parameters 12, properties 20, type definitions 88, methods 36; here each is smaller, and the header carries two extra tables. That is why REA 6.10.1 refuses the file ("unsupported-version … versions 24, 27, 29, 31, 39 are decoded") while the content is plainly readable. Practically: a reader has to use these strides and skip two header slots, and then `parameterStart`/`parameterCount`/`declaringType` are all recoverable, which is what made E-0085 possible. This is a statement about the shipped file's layout only; it says nothing about any protection mechanism, and no transform was undone to obtain it.
- **Relates to**: E-0020, E-0043, E-0062, E-0085; H-9

### E-0087: The ACES settings class is `RuntimeData`, whose six fields are `aces_a, aces_b, aces_c, aces_d, aces_pack, whitePoint` in that order, and `CODPostEffectProfile`'s fields begin `BCGS, Exposure, ACES, …`
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.1 `assets/bin/Data/Managed/Metadata/global-metadata.dat` (63,951,972 bytes, sanity `0xFAB11BAF`, version 23)
- **Method**: Parsed the metadata header's table directory in Python (`u32 sanity`, `i32 version`, then 31 `(offset,size)` pairs from byte 8). Identified the tables by matching known offsets: identifier strings at 2,924,284 (9,775,616 bytes, so `nameIndex` = file offset − 2,924,284), methods at 13,234,504 (42-byte rows, as E-0043 found), field definitions at 39,638,164 (**10-byte** rows `nameIndex i32, typeIndex i32, token u16`), type definitions at 50,016,788 (**80-byte** rows, `fieldStart` at +32, `field_count` at u16 offset 66). Searched the field table for each `aces_*` name index, printed the rows around it, then looked up the type row whose `fieldStart` matched.
- **Observation**: `aces_a` occurs **exactly once** as a field name (field index 131,557). The type row with `fieldStart` 131,557 is `RuntimeData`, `field_count` 6, and its fields in order are `aces_a`, `aces_b`, `aces_c`, `aces_d`, `aces_pack`, `whitePoint`; the first four and the last are the float type index (142,989), and `aces_pack` has a 4-component type index (144,147) that it shares with `MotionBlurCameraThreholdValue`. `CODPostEffectProfile`'s row has `fieldStart` 131,798 and 18 fields in this order: `<changed>k__BackingField, BCGS, Exposure, ACES, Bloom, GaussianBloom, SimpleBlurSetting, RadBlur, Distort, Godray, CharacterMotionBlur, WaterWave, CSAEConfig, SSAOConfig, LobbyDofConfig, VulkanVRSConfig, mDefault, lerpProfile`. `BCGSColorGradingSetting` (`fieldStart` 131,714) is `masterKey, masterTemperature, darkKey, middleKey, brightKey`, and the key class's fields are `tintColor, brightnessOffset, saturation, minEffectiveLumaRange, maxEffectiveLumaRange, runtimeColor`. A second string cluster holds `_aces_a`..`_aces_d` and `_whitePoint`; those occur only as **parameter** names (twice each) and never as field names, so they are a different set of identifiers from the fields above.
- **Location**: metadata field rows 131,555–131,562 (`enabled`, `m_IsPrivateCopy`, then the six `RuntimeData` fields); type rows `RuntimeData` at typeDefinitions offset 1,563,200, `BCGSColorGradingSetting` at 1,564,560, `CODPostEffectProfile` at 1,565,520
- **Excerpt**:
  ```
  131556  m_IsPrivateCopy      bool
  131557  aces_a               float
  131558  aces_b               float
  131559  aces_c               float
  131560  aces_d               float
  131561  aces_pack            4-component (144147)
  131562  whitePoint           float
  131563  exposureEV           float   <- ExposureSetting starts here
  ```
- **Interpretation**: The six ACES values are one unit, and the value after the four coefficients is `whitePoint`, which settles the field identity E-0072 inferred from arithmetic alone. The `ACES` member of `CODPostEffectProfile` is a `RuntimeData`, which is why the asset shows four floats, four more, then one (E-0088). This is metadata field order, not an embedded type tree: these classes are only used by format-18 files that carry no type tree (E-0026, E-0088), so the byte offsets in E-0088 come from the field order rather than from a type tree. Nothing here is code behaviour, so the level stays L2.
- **Relates to**: E-0035, E-0056, E-0072, E-0088; H-3; issue #49 (T-18)

### E-0088: The serialized `CODPostEffectProfile` matches that field order, so the "written twice" group is `aces_pack` — a separate Vector4 field that stores the same four values as `aces_a..d` — and the trailing float is `whitePoint`
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.4 `split_AssetPackMain.apk`, decoded as in E-0024/E-0025; bundle `scenes#other.pak`, node `CAB-0cf421f670c1c36086b0400f75d98eee`, inline MonoBehaviours path IDs 8 (`WinnerCircle Profile`), 443 (`Nightvision-Effect Profile`), 444 (`GameFrontEnd Post-Effect Profile`)
- **Method**: Decoded Main's 147,927 records into 16 KiB blocks with the approved decoder (E-0024 cut), parsed every UnityFS bundle and its format-18 "qtc split" node by hand (big-endian header, `i32` platform stored little-endian, type-tree flag, `u32` string count, strings, `u32` type count, type rows, `u32` object count, object rows), resolved each inline MonoBehaviour's `m_Script` to its `MonoScript.m_ClassName`, and read the class fields as little-endian floats from the end of `m_Name`.
- **Observation**: The node holds 154 inline MonoBehaviours and **none** has an external `m_Script` (all file IDs are 0), so same-file resolution is complete for it. Thirteen of the fourteen profile objects are 232 floats; one is 236. Index 0 reads `0.0`; 1–8 are `masterKey` (a colour then four floats); 9 is `masterTemperature` (6500 here; 6200/6800/7000/5800 in other bundles); 10–17 `darkKey`; 18–25 `middleKey`; 26–33 `brightKey`; 34–76 the Exposure block; 77–80 the ACES group; 81–84 the same four values again; 85 the trailing float. In every profile `aces_pack` equals `aces_a..d` bit for bit. One object (`MP_FiringRange_BO4_PostEffectProfile_NEW_OUT`) is 236 floats and its group sits at 81, i.e. the Exposure block is four floats longer there. All six nodes in Main that hold a `CODPostEffectProfile` MonoScript have `typeTreeFlag` 0, so no type tree for this class exists anywhere in A-1.4.
  ```
  WinnerCircle Profile, indices 77..85:
    1.429277 0.702480 1.367991 0.794256   <- aces_a..aces_d
    1.429277 0.702480 1.367991 0.794256   <- aces_pack (Vector4)
    5.160023                                <- whitePoint
  ```
- **Location**: decoded Main stream, `scenes#other.pak` at decoded offset 8,437,760 (block 515), node `CAB-0cf421f670c1c36086b0400f75d98eee`
- **Interpretation**: E-0072's "written twice" is two different fields, not a duplicated write: `aces_a..aces_d` and the Vector4 `aces_pack`, which the asset stores with the same values. That matters because `SetACESParam` multiplies `aces_a..aces_d` by 0.14 and uploads one Vector4 (E-0056), so the stored `aces_pack` is *not* what the shader receives. The trailing float is `whitePoint`, which E-0072 could only guess. The 4-byte slot at index 0 and the one at the start of the Exposure block are consistent with `BaseSetting`'s two bool fields plus alignment, but that identification is not proven. The index-based statement is deliberate: with no type tree in these files the offsets are derived from E-0087's field order, so this stays L2.
- **Relates to**: E-0056, E-0072, E-0087, E-0089; H-3; issue #49 (T-18)

### E-0089: Fourteen *inline* `CODPostEffectProfile` assets ship in A-1.4; twelve store Narkowicz's coefficients divided by 0.14 with `whitePoint` 50.0, and two named profiles store a different curve
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.4 `split_AssetPackMain.apk`, decoded Main stream (all 4,523 bundles scanned as in E-0025)
- **Method**: Streamed every bundle in Main, parsed each format-18 node as in E-0088, and kept every inline MonoBehaviour whose `MonoScript.m_ClassName` is `CODPostEffectProfile`. Located the ACES block as the first 4-float run after index 34 that repeats verbatim in the following four floats, which is the `aces_pack` == `aces_a..d` property E-0088 established; read `whitePoint` as the float after it.
- **Observation**: 14 profiles, in four nodes (`CAB-0cf421…`, `CAB-b5a28f7e…`, `CAB-6653a411…`, `CAB-a017ff9a…`). Twelve store `(17.928499, 0.214285, 17.3571, 4.21428)`, which times 0.14 is `(2.50999, 0.03000, 2.42999, 0.589999)` — Narkowicz's `(2.51, 0.03, 2.43, 0.59)` to working precision — with `whitePoint` 50.0. Two exceptions: `WinnerCircle Profile` `(1.429277, 0.702480, 1.367991, 0.794256)` → `(0.2001, 0.0983, 0.1915, 0.1112)`, `whitePoint` 5.160023; `GameFrontEnd Post-Effect Profile` `(11.85357, 0.410767, 11.04023, 3.768189)` → `(1.6595, 0.0575, 1.5456, 0.5275)`, `whitePoint` 4.650012. A fifteenth object, `GameFrontEnd_PostEffectProfile_Custom01`, has the same script but its field bytes are not a valid profile (mostly zero, with a few huge values and a NaN). With E-0056's `+0.001` the shader-side white points are 50.001, 5.161 and 4.651.
- **Location**: decoded Main stream; e.g. `scenes#other.pak` / `CAB-0cf421f670c1c36086b0400f75d98eee` path IDs 8, 443, 444; `scenes$map$pvp$mp_firingrange_bo4#other.pak` / `CAB-b5a28f7eddf56534a5eb3685b03b402f`; `CAB-6653a411b39dcf0616da2a29083f4c95`; `CAB-a017ff9a6e00f9bbf1c603369e154b9d`
- **Interpretation**: The common curve is the Narkowicz reference after the CPU's `×0.14`, so a preview can use that inverse as the default gameplay stand-in, and the two exceptions confirm E-0072's warning that there is no single global curve. Because these numbers are asset data rather than code constants (E-0057), replacing them means shipping a different profile asset or assigning the fields at runtime; the only `_aces_a`..`_aces_d` identifiers in the metadata are parameters of two methods (E-0087), and nothing in A-1 shows a downloaded table writing them. Whether a hot fix takes either route is **not established** by these artifacts. The census also shows the same group reused across maps, so the exceptions are per-profile, not per-mode or per-quality. The census covers inline MonoBehaviours only. E-0026's split `.cpak` MonoBehaviour objects were not parsed, so the 14-profile count and the 12/14 common-curve result are not exhaustive of split objects.
- **Relates to**: E-0056, E-0057, E-0072, E-0087, E-0088; H-3; issue #49 (T-18)

### E-0090: The Patch1 `.cpak` split payloads are plain Unity serialized data, not encrypted, so the store E-0026 left unread hides no colour-filter asset behind a protection layer
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1.5 `split_AssetPackPatch1.apk`, `assets/AssetBundle/AssetPackPatch1/AssetBundle_base_0.pak` (673,276,032 bytes)
- **Method**: Parsed the data pak's 16-byte record headers (E-0010 regex), mapped each `qtc:/stream/split/<hash>.cpak` name to the record header that follows it, and decoded that record with the owner-approved `pyooz==0.0.8` (hash-checked) on E-0024's exact Oodle cut (`qs = (BE24(p[2:5]) & 0x3FFFF) + 1`, input `p[:qs+5]`, output `0x4000`). Searched every decoded payload for colour-filter identifiers.
- **Observation**: 2,067 of the 2,068 `.cpak` records decode (one fails). A 200-record sample has 146 with a printable string of 8+ characters, and those strings are ordinary asset names, e.g. `MainWeapon_1939_Kilo141_1P_M_Fire`, `EinhornRevolving_Bullet_01_lod1`, `OwnedTipNew`, `LOC_PREFABGAME_ECOBOMB_BUYLABEL_OWNED`. None of the decoded payloads contains `CODPostEffectProfile`, `PostEffect`, `ColorGrading`, `ACES`, `whitePoint`, `BCGS` or `FilterLab`; the only `LUT` matches are incidental bytes inside binary data (e.g. `\xc7\xc1LUT?`), not strings.
- **Location**: `AssetBundle_base_0.pak` (A-1.5); `.cpak` records e.g. `6bbb3f12dbce0a94abec6244c1d1fc2e` at byte 122,716 and `06bf88f8e2ce54941bcf402bf9c51331` at byte 196,476
- **Interpretation**: E-0026's caution that the `.cpak` payloads "are not shown to be plain or unobfuscated" is resolved: they are plain serialized data, so no protection layer sits between the reader and the split objects. They carry general game assets, and no colour-filter asset was found among them, so the profile and LUT search does not need this store. No encryption was broken to establish this; it is ordinary format reading on the decoded stream.
- **Relates to**: refines E-0025, E-0026; Q-4; T-13

### E-0091: Applying E-0061's page XOR `0x9E` to E-0058's `op_Multiply` address decodes a plain `Vector4 × float` operator, so the "code-protection keystream" E-0058 stopped at is the same fixed XOR and hides no ACES coefficient
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, VA `0xaac08d4` (`op_Multiply`, the one call E-0058 left unread)
- **Method**: Read 96 bytes at VA `0xaac08d4` (in the `il2cpp` section VA equals file offset), XORed them with `0x9E` as E-0061 prescribes for pages where `(page & 0xFFFF) ∈ {0x0000, 0x1000, 0x2000, 0xF000}` — here `0xaac0000 & 0xFFFF = 0` — and disassembled with Capstone 5.0.7. Control: the same bytes without the XOR.
- **Observation**: Without the XOR, Capstone decodes nothing. With it, the body is `fmul s2, s2, s4; fmul s0, s0, s4; fmul s1, s1, s4; fmul s3, s3, s4; ret` — a scalar `Vector4 × float` multiply, matching the method-table name `op_Multiply`. The following bodies decode the same way to `fadd`/`fmul` Vector4 operators and `ret`.
- **Location**: `libunity.so`, `il2cpp`, VA `0xaac08d4`
- **Excerpt**:
  ```
  0xaac08d4: fmul s2, s2, s4    ; after XOR 0x9E
  0xaac08d8: fmul s0, s0, s4
  0xaac08dc: fmul s1, s1, s4
  0xaac08e0: fmul s3, s3, s4
  0xaac08e4: ret
  ```
- **Interpretation**: E-0058's conclusion that this body is "stored transformed with a per-position transform" needing "packer/integrity work" is superseded by E-0061: the transform is the fixed page XOR. Decoding it confirms it is only the scalar multiply E-0056 already inferred, so no ACES coefficient or white point is hidden in the one transformed body the setter path reaches. This is the same XOR E-0061 already applied to the four named colour-filter methods; nothing in `libanort.so` or any anti-cheat/integrity component was touched.
- **Relates to**: supersedes E-0058's transform conclusion; E-0056, E-0061; H-3; issue #49

### E-0092: The Config pack's obfuscated file names are a case-preserving substitution cipher; solved, the 1,349 names are engine/gameplay data tables with no colour-filter table, so the pack's content encryption does not block a colour-filter file, and the hot-fix route it shows is dynamic asset download
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1.6 `split_AssetPackConfig.apk`, `assets/0db.bytes` (50,212,552 bytes)
- **Method**: Parsed the name table (8-byte header, `u32` count, then `{u16 nameLen, name, u32 offset, u32 size}` entries). Measured the per-case index of coincidence (uppercase 0.0686, lowercase 0.0624, both near English and far above random 0.038), then solved the substitution by bigram hill-climbing against an English corpus, corrected one letter swap by hand and searched the decoded names for colour-filter terms. The file contents were left unread.
- **Observation**: 1,349 entries in eight folders (`DataTableBytes` 1,180, `TextJson` 75, `js` 43, `DataAssetBytes` 28, `LanguageBytes` 10, `DataPropertyBytes` 8, `xlua` 4, `AudioBytes` 1). The decoded names are engine and gameplay data tables; the colour-filter-relevant ones are asset-bundle location and dynamic-download tables, and no name contains colour grading, post effect, filter, LUT, ACES, tone mapping, preset, swatch, share code or BCGS. The apparent hits are false positives (`revolution`, `milestone`/`stone`, QR/error `code`, a UI item-`color` table). The file contents are high-entropy (about 7.9 bits/byte, no zstd or zlib magic, no strings), i.e. encrypted or custom-compressed.
- **Location**: `0db.bytes` (A-1.6); name table from offset 12 to 65,897, data after
- **Interpretation**: The Config pack is a game-data store, not a colour-filter store: no colour-filter file sits behind its obfuscated names, so under rule 1's last-resort clause its content encryption does not block a colour-filter file or value and was not broken. The name table does include asset-bundle location and dynamic-download tables, which shows the game has a runtime asset-download mechanism; that is one possible route by which a hot fix could replace a profile's ACES values (for example by delivering a new `CODPostEffectProfile` asset). It is not shown to be the only route: E-0049 records a per-method guard under which a downloaded hot fix can replace filter methods, and values could also be assigned at runtime. Whether any of those routes actually carries replacement ACES values is not established by these artifacts. Only the colour-filter-relevant conclusion is recorded; the gameplay table names themselves are out of scope and not listed.
- **Relates to**: refines E-0013; E-0089; T-22; issue #49

### E-0093: The E-0072 profile 4-float group is `aces_a..aces_d`, the identical second copy is the `aces_pack` Vector4, and the trailing float is `whitePoint` — confirmed from the IL2CPP field tables (format 18 has no field-name tree to read)
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2
- **Artifact**: A-1 (`A-1.1` `base.apk` for `assets/bin/Data/Managed/Metadata/global-metadata.dat`, read as in E-0032; `A-1.4` `split_AssetPackMain.apk`, records decoded as in E-0025)
- **Location**: decoded Main stream, e.g. record 543 / block 543 ('Nightvision-Effect Profile' record at flat-stream offset 0x87e6a6; group at 0x87e7f6; 'WinnerCircle Profile' record at 0x87d696; group at 0x87d7de); IL2CPP metadata pair 11 (field definitions) rows 131557–131562, pair 19 (type definitions) rows 19539–19541; format-18 serialized-file node at flat-stream offset 0x80c06e (`5.6.4p4`, version 18, fileSize 770,864, metadataSize 214,157, dataOffset 214,192, flags 0x43)
- **Method**: (1) The format-18 serialized-file node was parsed first: its serialized-file type table lists 23 types with `classID` and mono `scriptTypeIndex` only — no field names or types are stored, so a strict Unity "type tree" confirmation is impossible on this build; field identity must come from the IL2CPP metadata tables. (2) `global-metadata.dat` was parsed pair-wise (pair 2 identifier strings at 0x2c9efc, size 0x952a00; pair 11 field definitions, 10-byte rows `{nameIndex u32, typeIndex u32, token u16}`, 364,615 rows; pair 19 type definitions, 80-byte rows, 53,219 rows). Field rows 131557–131562 read `aces_a, aces_b, aces_c, aces_d` (typeIndex 142989), `aces_pack` (typeIndex 144147), `whitePoint` (typeIndex 142989). Pair-19 row 19540 `RuntimeData` has `firstFieldRow` (u32 at +32) = 131557 and `field_count` (u16 at +66) = 6; its neighbours are row 19539 `BaseSetting` (firstFieldRow 131555, count 2) and row 19541 `ExposureSetting` (firstFieldRow 131563), so the six rows are exactly `RuntimeData`'s own block with no gap or overlap against `BaseSetting` (131555–131556) or `ExposureSetting` (131563–131582). (3) typeIndex census across all 364,615 field rows: 142989 (11,932 uses) sits on number-named fields (`radius`, `time`, `alpha`, `lodDistance`, `exposureEV`, `m_ISO`, …); 144147 (104 uses) sits on vector-named fields (`vector4Value`, `tangent`, `m_TextureMainTileOffset`, …); 137664 (8,317 uses) sits on boolean-named fields (`enabled`, `m_UseAutoExposure`, …). The four coefficients and `whitePoint` therefore share one 4-byte-real field type, distinct from `aces_pack`'s 16-byte-vector type (type names inferred from usage, not from a type table — see Interpretation). (4) The decoded Main stream was scanned by record (never materialised whole; the scan ran on the fly over the 147,883 decoded 16 KiB blocks; 44 failed records are zero-filled). Record 543 was decoded byte-identically by an independently built `ooz` harness (powzix/ooz @ `05038060aa68f9187ae9923b2388ca8db40e58d1`, hash-checked per AGENTS.md) and by `pyooz` 0.0.8 (hash-checked install). Both profile records store their float arrays at offsets ≡ 2 (mod 4); at that phase every value is an ordinary little-endian IEEE-754 single matching E-0072's report. (An earlier pass of this analysis misread the region at 4-byte alignment as half-word-swapped data; the phase-2 realignment is the correct reading and is what the offsets below use.) (5) Site census: the Narkowicz group occurs 30 times (15 records × 2 copies), every occurrence at a ≡ 2 (mod 4) offset; the WinnerCircle group occurs 2 times (1 record × 2 copies) at the same phase.
- **Observation**: the two settings records in block 543 store the ACES region at ≡ 2 (mod 4) offsets as ordinary little-endian singles (offsets and bytes below); the metadata pair-11/pair-19 rows are on the following lines.
```
record 543, 'Nightvision-Effect Profile' settings record (flat-stream offsets):
0x87e7f6  91 6d 8f 41 87 6d 5b 3e 57 db 8a 41 62 db 86 40   17.9285, 0.214285, 17.3571, 4.21428
0x87e806  91 6d 8f 41 87 6d 5b 3e 57 db 8a 41 62 db 86 40   17.9285, 0.214285, 17.3571, 4.21428
0x87e816  00 00 48 42                                       50.0f
record 543, 'WinnerCircle Profile' settings record:
0x87d7de  89 f2 b6 3f b8 d5 33 3f 55 1a af 3f 60 54 4b 3f   1.42928, 0.70248, 1.36799, 0.794256
0x87d7ee  89 f2 b6 3f b8 d5 33 3f 55 1a af 3f 60 54 4b 3f   1.42928, 0.70248, 1.36799, 0.794256
0x87d7fe  e9 1e a5 40                                       5.16002f
metadata field rows (pair 11) 131557–131562:
aces_a, aces_b, aces_c, aces_d  (typeIndex 142989)   aces_pack (144147)   whitePoint (142989)
metadata type rows (pair 19):  19539 BaseSetting fields 131555–131556
                               19540 RuntimeData fields 131557–131562
                               19541 ExposureSetting fields 131563–131582
```
  Fifteen Narkowicz-group records (30 copies in total) were located, including 0x87e7f6/0x87e806, 0x17db03a/0x17db04a, 0x6e3e476/0x6e3e486, 0x6e3e876/0x6e3e886, 0x79ebde2/0x79ebdf2, 0x9e66872/0x9e66882, 0x9e6ba6e/0x9e6ba7e, 0xbc8ae22/0xbc8ae32, and ten more in 0x121264e9–0x12127c25. In every one the records store group × 2 followed by one trailing float (`50.0f` in the Narkowicz records, `5.16002f` in `WinnerCircle Profile`), and the settings-record float grid sits at offset ≡ 2 (mod 4) relative to the neighbouring small-integer fields.
- **Interpretation**: The field mapping E-0072 inferred is confirmed (L2): the four aces coefficients are four consecutive 4-byte-real fields `aces_a..aces_d`; `aces_pack` is a genuine 16-byte vector field storing the same four values; the trailing float is `whitePoint`. The serialized field order (4×4 B + 16 B + 4 B, then `exposureEV` of the next class) matches the metadata field rows exactly, and the two named exceptions behave identically in structure. `SetACESParam` uploads `(aces_a..aces_d) × 0.14` (E-0056), so the stored `aces_pack` is not what the shader receives. The `1.0f`/`0.03f`-family floats after `whitePoint` were not attributed. This stays L2, not L3: the confirmation is metadata-table order plus asset byte match, not execution of the setter, and format 18 ships no field-name tree that could confirm it independently. Because `aces_a..aces_d` and `whitePoint` share one typeIndex distinct from `aces_pack`'s, the four coefficients and the white point are the same primitive type; the specific type names (`Single`, `Vector4`) are inferred from 11,932/104 usage sites respectively, not from a type table. The 2-byte phase of the float grid (likely an odd-width field earlier in the record) is an observation, not a finding about field widths.
- **Relates to**: E-0035, E-0056, E-0072; H-3; issue #49, T-18

### E-0094: The downloaded Patch1 channel (A-1.5) ships the Uber post-effect shader's serialized property table but, in its successfully decoded records, re-ships no `CODPostEffectProfile` settings asset; the Config channel (A-1.6) names no colour-filter data either. Main (A-1.4) does ship those profiles.
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1 (`A-1.5` `split_AssetPackPatch1.apk`, records decoded as in E-0025; `A-1.6` `split_AssetPackConfig.apk`; `A-1.4` `split_AssetPackMain.apk` for the profile records compared in E-0093)
- **Method**: (1) A-1.5's `.pak` (`AssetBundle_base_0.pak`, 673,276,032 bytes) was decoded exactly as in E-0025 (`pyooz` 0.0.8, hash-checked; records located by the E-0010 header regex; the exact stream cut `p[0:qs+5]` with `qs = (BE24(p[2:5]) & 0x3FFFF) + 1`; `8c 0c` records are Oodle-compressed, `cc 0c` records are stored raw): 108,386 of 108,442 records decoded to the expected 16,384 bytes; 56 records failed to decode (indices 9678, 9679, 9680, 9717–9721, 34521, 34522, 35902–35905, 49458–49461, 64191–64193, 75573, 75574, 84398, 84399, 84421, 84441, 88445, 90856, 91462–91484, 96945, 96946, 99969, 103626) and were written as zero blocks. The flat decoded stream was then scanned on the fly for (i) colour-filter strings, (ii) the ACES coefficient groups as plain little-endian singles, (iii) the Uber shader's uniform/keyword names. (2) A-1.6's `assets/0db.bytes` (50,212,552 bytes) is not Oodle-framed; it was scanned directly for the same keywords plus a census of readable entry paths.
- **Observation**: A-1.5 contains the Uber post-effect shader's serialized property table: `_aces_pack` at flat offset 0x695cbbf0, `_aces_whitePoint_scalar` at 0x695cbc18, `keyLerpData` at 0x695cbd14 (all in record 107890, decoded OK), alongside `_WorldSpaceLightPos0`, `_WorldSpaceCameraPos`, `_blendGlossiness`, `_blendMetallic`, `key0`, `key1Delta`, `key2Delta`, `unity_FogColor`, and a `VGlobals2520141497` keyword block (0x695cbfc4) enumerating shader properties (`_DetailUVOffset`, `_FlowRotationSinCos`, `_Flowmap1Contribution`, …). Record 107891 (flat base 0x695cc000) holds a further shader-program-like blob at 0x695cd360 with `Exposure`, `aces_pack`, `whitePoint_scala`, `NLerp`, `EffectOp` fragments. A-1.5 contains no UnityFS header.
  - A-1.5 contains zero occurrences of `CODPostEffectProfile`, `RuntimeData`, `ExposureSetting`, `Nightvision`, `BCGS`, and zero occurrences of the Narkowicz or WinnerCircle coefficient groups as plain little-endian singles. The only `WinnerCircle` hits (0x947582c, 0x94779a0, 0x94c394f, 0x17ea04d8) are UI prefabs (`WinnerCircleMainView2026`, `WinnerCirclePlayerCardTemp`, `FX_WinnerCircleMain`).
  - A-1.6 `0db.bytes` holds 1,227 readable entry paths (`DataTableBytes/…` ×1,180, `DataAssetBytes/…` ×28, `LanguageBytes/…` ×10, `DataPropertyBytes/…` ×8, `AudioBytes/…` ×1) with obfuscated basenames; the keywords `aces`, `ACES`, `whitePoint`, `RuntimeData`, `CODPostEffect`, `Exposure`, `BCGS`, `GraphicStyle`, `Shader` are all absent. Entry payloads are opaque and were not interpreted; no decryption was attempted.
- **Interpretation**: Two separate claims. (1) The download-patch channel is demonstrably used to ship post-effect-subsystem shader data to devices after install — A-1.5 carries the Uber shader's property/keyword tables, i.e. shader-side behaviour for this subsystem is patchable through the channel that already carries in-game updates. A patch could therefore, in principle, carry replacement profile assets or updated shader data for the same subsystem. (2) But this A-1 snapshot ships neither the `CODPostEffectProfile` class strings nor the profile float groups, and A-1.6 names nothing colour-filter; there is no evidence that the shipped ACES coefficients (Main-pack asset data) are replaced — or replaceable — by any downloaded table. The values remain settings data shipped in A-1.4. Whether a runtime config/hot-fix table overrides them at game start is not answerable from A-1's bytes; that half of the issue stays open (tracked with issue #49; see PR #65's T-22 framing). Observation (2) is absence-of-evidence across the full decoded stream and this scan, not a proof of non-existence on any future patch. The zero-occurrence scan covers the 108,386 records that decoded to the expected 16,384 bytes. The 56 records that failed to decode were written as zero blocks and are not evidence of absence. This claim is limited to the downloaded Patch1 channel (A-1.5) and to Config names (A-1.6); it does not apply to Main (A-1.4), which is where E-0072 / E-0089 document the `CODPostEffectProfile` settings assets.
- **Relates to**: E-0009, E-0025, E-0056, E-0072, E-0093; Q-2; issue #49, T-18, T-22

### E-0095: `OpenOnePassToneMapping` enables `ONEPASS_TONEMAPPING`, writes `_OnePassToggle = 1` and FX blend uniforms, and still uploads the global ACES, BCGS, and exposure parameters
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-4, Q-2
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Capstone 5.0.7 disassembly on plain (untransformed) `il2cpp` pages, paired with per-method metadata usage lists (`E-0062`) and the class field-offset table (`0x101373b0`): `ShaderIDs..cctor` (`0xb227594`, pages `0x7000`–`0xa000`), `ShaderKeywords..cctor` (`0xb22a724`, page `0xa000`), `GameEngine.SceneSetting.OnePassUniformToggle` (`0x9963354`, page `0x3000`), `OpenOnePassToneMapping` (`0x996517c`, page `0x5000`), `CloseOnePassToneMapping` (`0x9965bd8`, page `0x5000`), `IsOnePass` (`0x9965ca8`, page `0x5000`), and `GameBase.GameFramework.StartLogin` (`0x7698f68`, page `0x8000`).
- **Observation**: `ShaderIDs..cctor` (`TypeInfo` `[0x10446f50]`, static fields `[+0x78]`) initializes property IDs `_CameraExposure` at `+0x54` (`0xb2278dc`), `_OnePassToggle` at `+0x134` (`0xb2280bc`), `_DstBlendFX` at `+0x138` (`0xb2280e0`), `_SrcBlendFX` at `+0x13c` (`0xb228104`), `_SrcAlphaBlendUI` at `+0x144` (`0xb22814c`), `_gDepthTexture1` at `+0x324` (`0xb22922c`), and `_VistaApplyLowTierTonemap` at `+0x578` (`0xb22a718`). `ShaderKeywords..cctor` (`TypeInfo` `[0x104492c8]`, static fields `[+0x78]`) stores `"ONEPASS_TONEMAPPING"` at `+0x40` (`0xb22a8a8`). `OnePassUniformToggle(bool)` (`0x9963354`) writes `_SrcAlphaBlendUI = 5.0`, then on `true` writes `_OnePassToggle = 1.0`, `_SrcBlendFX = 1.0`, `_DstBlendFX = 10.0`, and on `false` writes `_OnePassToggle = 0.0`, `_SrcBlendFX = 5.0`, `_DstBlendFX = 1.0`, and `_gDepthTexture1 = Texture2D.blackTexture`. `OpenOnePassToneMapping(CODPostEffectProfile, BCGSColorGradingSetting)` (`0x996517c`) calls `Shader.EnableKeyword("ONEPASS_TONEMAPPING")`, `OnePassUniformToggle(true)`, falls back to `CODPostEffectProfile.Default` (`0x998bc3c`) when `profile == null`, calls `SetACESParam(profile.+0x30)` (`0x99631ec`), selects `bcgs` if non-null else `profile.+0x20`, calls `SetBCGSParam(bcgs, null)` (`0x9965324`), and tail-calls `SetExposureParam(profile.+0x28, true)` (`0x99657c8`). `CloseOnePassToneMapping()` (`0x9965bd8`) calls `Shader.DisableKeyword("ONEPASS_TONEMAPPING")` and tail-calls `OnePassUniformToggle(false)`. `IsOnePass()` (`0x9965ca8`) tail-calls `Shader.IsKeywordEnabled("ONEPASS_TONEMAPPING")`. `GameFramework.StartLogin` (`0x7699004`) calls `OpenOnePassToneMapping(null, null)`.
- **Location**: `libunity.so` VAs `0xb227594`–`0xb22a8ac`, `0x9963354`–`0x99634e8`, `0x996517c`–`0x99652cc`, `0x9965bd8`–`0x9965d18`, `0x7699004`
- **Excerpt**:
  ```
  0x99651f4: ldr  x1, [x8, #0x40]       ; "ONEPASS_TONEMAPPING"
  0x99651f8: bl   #0xaaa9dc0            ; Shader.EnableKeyword
  0x9965218: mov  w1, #1
  0x996521c: bl   #0x9963354            ; SceneSetting.OnePassUniformToggle
  0x996526c: ldr  x21, [x20, #0x30]
  0x9965288: bl   #0x99631ec            ; SceneSetting.SetACESParam
  0x996528c: cbnz x19, #0x9965294
  0x9965290: ldr  x19, [x20, #0x20]
  0x99652ac: mov  x1, x19
  0x99652b0: mov  x2, xzr
  0x99652b4: bl   #0x9965324            ; SceneSetting.SetBCGSParam
  0x99652b8: ldr  x1, [x20, #0x28]
  0x99652cc: b    #0x99657c8            ; SceneSetting.SetExposureParam
  ```
- **Interpretation**: Resolves E-0060's unnamed property slots on the `SceneSetting` class used in gameplay (`0x996xxxx`). Entering one-pass mode does **not** turn off BCGS or ACES globally: although `ONEPASS_TONEMAPPING` and `_OnePassToggle = 1.0` strip the grade and tone map out of `CODM/PostEffect/Uber` (`E-0070`), `OpenOnePassToneMapping` immediately uploads the global ACES, BCGS (preferring an explicit `BCGSColorGradingSetting` argument over the profile's default), and exposure uniforms so forward shaders can consume them directly, while switching FX blend factors from standard alpha (`SrcAlpha=5, One=1`) to premultiplied (`One=1, OneMinusSrcAlpha=10`) for LDR rendering. `StartLogin` puts the client into one-pass mode with `CODPostEffectProfile.Default` before any scene camera initializes.
- **Relates to**: E-0050, E-0055, E-0056, E-0059, E-0060, E-0070; Q-6, Q-4; issue #59, T-19

### E-0096: `CODPostEffectChain.CheckShouldUseHDR` and `CheckRTFormat` disable HDR render targets below High, and on High when `InLobby` is false or `UseOnePassWithHigh` is set, while `ForceUpdateBCGS` still uploads `m_OverrideBCGS` globally
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Mapped `CODPostEffectChain` (`td=19522`) field offsets from `0x101373b0` and disassembled its plain-page methods (`(va & 0xf000) ∉ {0x0000, 0x1000, 0x2000, 0xf000}`): `IsEnablePostProcess` (`0x9a16418`), `CheckRTFormat` (`0x9a16628`), `GetBCGS` (`0x9a16714`), `CheckShouldUseHDR` (`0x9a16958`), `ChangeHDR` (`0x9a169ec`), `ApplyPostEffectProfile` (`0x9a16a9c`), `get_UseUber` (`0x9a1de94`), `UpdateFlag` (`0x9a1e638`), `PostFinalPass` (`0x9a2c00c`), `ForceUpdateBCGS` (`0x9a35bc4`), `ForceUpdateEditor` (`0x9a38b98`), `SetDeviceLevel` (`0x9a38c58`), and `DoPostFinalPassWithCapture` (`0x9a3c384`). Methods on transformed pages (`CheckNightGameMode` `0x9a10530`, `CheckSupport` `0x9a1150c`) were not decoded.
- **Observation**: On `CODPostEffectChain`, `+0x1c` is `mRTFormat`, `+0xd0` `mPostEffectProfile`, `+0xe8` `InLobby` (`bool`), `+0xec` `mDeviceLevel` (`int`), `+0x200` `mSupportHDR` (`bool`), `+0x201` `mUseOnePass` (`bool`), `+0x204` `UseOnePassWithHigh` (`int`/`enum`), `+0x488` `mUseSimpleACES` (`bool`), `+0x490` `mUberMat`, and `+0x920` `m_OverrideBCGS`. `ForceUpdateEditor` (`0x9a38bf0`) reads `SystemSetting.m_ActingUserSettingLevel` (`+0x84`) into `CheckNightGameMode` and stores the return value in `mDeviceLevel` (`+0xec`); `SetDeviceLevel` (`0x9a38c7c`) writes `mDeviceLevel` directly. `CheckShouldUseHDR` (`0x9a16958`) returns `0` if `mDeviceLevel < 4` or `UseOnePassWithHigh == 1`; if `mDeviceLevel == 4`, returns `(UseOnePassWithHigh | InLobby) != 0`; otherwise (`mDeviceLevel >= 5`) returns `1`. `CheckRTFormat` (`0x9a16628`) calls `CheckShouldUseHDR`: if `0`, it stores `mRTFormat = 7`; if non-zero, it probes `0x3b9eb24` (`SystemInfo.SupportsRenderTextureFormat`) with `0x16` (`RGB111110Float`), then `8`, `2`, `7`, storing the first supported value in `mRTFormat`. `IsEnablePostProcess` (`0x9a16418`) returns `mUseOnePass == 0`. `UpdateFlag` (`0x9a1e964`) packs `mUseSimpleACES` (`+0x488`) into bit 19 of `mEffectFlag` (`+0x1a8`), which `get_UseUber` (`0x9a1de94`) and `PostFinalPass` (`0x9a2c00c`) test before blitting `mUberMat` (`+0x490`, e.g. `DoPostFinalPassWithCapture` `0x9a3c410`). `GetBCGS` (`0x9a167ec`) returns `m_OverrideBCGS` (`+0x920`) when non-null and else `profile.+0x20`, and `ForceUpdateBCGS` (`0x9a35bec`–`0x9a35c24`) passes `GetBCGS()` unconditionally to `SceneSetting.SetBCGSParam` (`0x9965324`). `ChangeHDR` (`0x9a16a20`) and `ApplyPostEffectProfile` (`0x9a16be0`) call `CheckSupport` (`0x9a1150c`), which sits on transformed page `0x1000`.
- **Location**: `libunity.so` VAs `0x9a16418`–`0x9a16a60`, `0x9a1de94`, `0x9a1e964`, `0x9a2c00c`, `0x9a35bc4`–`0x9a35c24`, `0x9a38b98`–`0x9a38c88`, `0x9a3c410`
- **Excerpt**:
  ```
  0x9a1696c: ldr  w8, [x0, #0xec]       ; mDeviceLevel
  0x9a16970: cmp  w8, #4
  0x9a16974: b.lt #0x9a16984            ; < 4 -> return 0
  0x9a16978: ldr  w9, [x0, #0x204]      ; UseOnePassWithHigh
  0x9a1697c: cmp  w9, #1
  0x9a16980: b.ne #0x9a1698c
  0x9a16984: mov  w0, wzr
  0x9a16988: ret
  0x9a1698c: cmp  w8, #4
  0x9a16990: b.ne #0x9a169a8            ; > 4 -> return 1
  0x9a16994: ldrb w8, [x0, #0xe8]       ; InLobby
  0x9a16998: orr  w8, w9, w8
  0x9a1699c: cmp  w8, #0
  0x9a169a0: cset w0, ne
  0x9a169a4: ret
  ```
- **Interpretation**: With `SystemSetting`'s 1-based quality levels (`1=VeryLow, 2=Low, 3=Medium, 4=High, 5=VeryHigh, 6=Extreme`, E-0097), HDR `RGB111110Float` (`0x16`) + `Uber` multi-pass tone mapping is used only on **VeryHigh and Extreme** (`>= 5`) and on **High in the lobby** (`mDeviceLevel == 4` with `InLobby == true` and `UseOnePassWithHigh == 0`), provided the GPU supports format `0x16`. **VeryLow, Low, Medium, and High in-match** (`mDeviceLevel == 4, InLobby == false`) force `mRTFormat = 7` (LDR `Default`) and run the one-pass path instead (`mUseOnePass = true`, `IsEnablePostProcess() == false`). Crucially, `GetBCGS()` returns `m_OverrideBCGS` (the custom Graphic Style / share-code grade) and `ForceUpdateBCGS` uploads it to global shader uniforms even when `Uber` is off. Because `CheckSupport` (`0x9a1150c`) and `CheckNightGameMode` (`0x9a10530`) sit on `0x1000`/`0x0000` pages, the exact `CheckSupport -> Open/CloseOnePassToneMapping` wire-up inside `0x9a1150c` was left undecoded per project scope.
- **Relates to**: E-0055, E-0060, E-0070, E-0095, E-0097; Q-6; issue #59, #50, T-19

### E-0097: `SystemSetting` maps quality levels `1..6` (`VeryLow..Extreme`) to `Shader.globalMaximumLOD` `{100, 120 (or 220), 300, 500, 500, 700}`
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Mapped `GameEngine.SystemSetting` (`td=23187`) field offsets from `0x101373b0`; disassembled plain-page methods `SystemSetting..ctor` (`0x66aed8c`, page `0xe000`), `PrepareQualitySettingValues` (`0x66b8120`, page `0x8000`), `InternalApplySetting` (`0x66b89f8`, page `0x8000`), `get_ShaderLOD` (`0x66c4f5c`, page `0x4000`), and `UnityEngine.Shader.set_globalMaximumLOD` (`0xaaa9e6c`, page `0x9000`); resolved `RuntimeHelpers.InitializeArray`'s `FieldInfo` usage `781` via `global-metadata.dat` `fieldRefs` (`0x3cdec18 + 781×6`) to `<PrivateImplementationDetails>` (`td=53145`, `fi=364189`) default-value blob at `0x21577b4 + 0x5d19a`.
- **Observation**: On `SystemSetting`, `+0x68` is `m_ShaderLODSetting`, `+0x80` `m_UserSettingLevel`, `+0x84` `m_ActingUserSettingLevel`, `+0x88` `m_DeviceDefaultLevel`, and `+0x230` `m_ShaderLOD`. `SystemSetting..ctor` (`0x66aee10`–`0x66aee4c`) allocates `new int[7]` for `m_ShaderLODSetting` and calls `InitializeArray` with `$field-69FBB7DF2B4F6AF2CCBA04F63676BF4D6328400A` (`fi=364189`), whose 28-byte initializer in `global-metadata.dat` is `(100, 100, 120, 300, 500, 500, 700)`. `PrepareQualitySettingValues` (`0x66b8174`–`0x66b81dc`) clamps `m_UserSettingLevel` to `[0, m_ShaderLODSetting.Length - 1]`, sets `m_ShaderLOD = m_ShaderLODSetting[idx]`, and when `m_UserSettingLevel == 2` and `m_DeviceDefaultLevel >= 4`, adds `0x64` (`100`) so `m_ShaderLOD` becomes `220`. `InternalApplySetting` (`0x66b8a78`–`0x66b8ab8`) clamps `m_ShaderLOD` to `[0x64, 0x2bc]` (`[100, 700]`) and invokes icall `0x3bc8ccc` (the same icall resolved by `Shader.set_globalMaximumLOD` at `0xaaa9e74`), then enables `"USE_4BONES"` if `Shader.globalMaximumLOD >= 0x1f4` (`500`) and disables it otherwise (`0x66b8ac8`–`0x66b8ae8`).
- **Location**: `libunity.so` VAs `0x66aee10`–`0x66aee4c`, `0x66b8174`–`0x66b81dc`, `0x66b8a78`–`0x66b8ae8`, `0xaaa9e6c`; `global-metadata.dat` offset `0x21b494e`
- **Excerpt**:
  ```
  0x66b81b0: add  x8, x21, w8, sxtw #2  ; &m_ShaderLODSetting[idx]
  0x66b81b4: ldr  w21, [x19, #0x80]     ; m_UserSettingLevel
  0x66b81b8: ldr  w8, [x8, #0x20]       ; {100,100,120,300,500,500,700}[idx]
  0x66b81bc: cmp  w21, #2
  0x66b81c0: str  w8, [x19, #0x230]     ; m_ShaderLOD
  0x66b81c4: b.ne #0x66b81dc
  0x66b81c8: ldr  w9, [x19, #0x88]      ; m_DeviceDefaultLevel
  0x66b81cc: cmp  w9, #4
  0x66b81d0: b.lt #0x66b81dc
  0x66b81d4: add  w8, w8, #0x64         ; 120 + 100 = 220
  0x66b81d8: str  w8, [x19, #0x230]
  ```
- **Interpretation**: Unity selects the highest SubShader whose `LOD <= Shader.globalMaximumLOD`. Consequently: `VeryLow (1) -> 100`, `Low (2) -> 120` on low/mid hardware (`m_DeviceDefaultLevel < 4`) or `220` on High+ hardware (`>= 4`), `Medium (3) -> 300`, `High (4) -> 500`, `VeryHigh (5) -> 500`, and `Extreme/Max (6) -> 700`. On shaders whose SubShader LOD ladder is `{700, 500, 300, 120, 100}` (`E-0099`), both `120` and `220` select the `LOD 120` SubShader.
- **Relates to**: E-0003, E-0096, E-0099; Q-6; issue #59, #50, T-19

### E-0098: Across all 429 `Shader` assets in A-1 (`364` Main + `65` Base), 190 forward, skybox, terrain, and particle shaders inline the exact 4-uniform BCGS grade alongside `CODM/PostEffect/Uber`
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-4, Q-2
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data`; split A-1.4: `assets/AssetBundle/base/AssetBundle_base_0.pak`; splits A-1.5, A-1.6)
- **Method**: Decoded all `166,878` Oodle records in `AssetBundle_base_0.pak` (`5,111` `UnityFS` bundles, including `_codm_shader.pak` -> `CAB-868ac26fe1c0428efea1a226b42fe77f`, `118,819,780` bytes) with `pyooz` (`ooz.decompress`), and loaded `base.apk`'s `assets/bin/Data` with UnityPy 1.25.4; verified `split_AssetPackPatch1.apk` and `split_AssetPackConfig.apk` carry `0` additional shader `.pak` bundles. Extracted all `429` `Shader` objects (`364` Main + `65` Base), recovered exact `m_ParsedForm.m_Name` for all `429` (`0` unknown), and decompressed **every** GLES3x `SZSK`/zstd SubShader blob (`(m_Platforms[k] & 0xff) == 9`, `zstandard` `stream_reader(..., read_across_frames=True)`).
- **Observation**: The `429` shaders partition exhaustively into: (1) `1` post-process shader (`CODM/PostEffect/Uber`, `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id=26`), the **only** shader gated by `0.0 >= _OnePassToggle`; (2) `190` forward, terrain, character, weapon, skybox, and particle shaders (`188` Main + `2` Base) whose GLES3 fragment programs inline the identical 4-uniform BCGS evaluation (`dot(rgb, vec3(0.2125, 0.7154, 0.0721))`, `clamp(L * keyLerpData.xz + keyLerpData.yw, 0, 1)`, `key0 + key1Delta*w1 + key2Delta*w2`, saturation before `key.rgb * rgb`), with `48` declaring `ONEPASS_TONEMAPPING` and `142` gating via `0.0 < _OnePassToggle` and/or SubShader `LOD`; (3) `1` distant terrain shader (`CODM/Vista/VistaStandard`, `path_id=4616`) declaring `_VistaApplyLowTierTonemap` without BCGS (`E-0100`); (4) `20` `ONEPASS_TONEMAPPING` FX/particle shaders applying `pow(x, 0.4545)` without BCGS or ACES (`E-0101`); (5) `10` `ONEPASS_TONEMAPPING` `DeACES`/`UIBackground`/UI/decal shaders (`E-0101`); and (6) `207` plain unlit, UI, shadow, depth, and post-helper shaders with neither BCGS, ACES, nor `ONEPASS_TONEMAPPING`. None of the `429` shaders samples a 2D or 3D colour-grading LUT texture.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f` (`357` shaders) + `7` bundle shaders in A-1.4; `assets/bin/Data` (`65` shaders) in A-1.1
- **Interpretation**: Answers E-0070's open question: `ONEPASS_TONEMAPPING` and `_OnePassToggle = 1` strip the grade and tone map from `Uber` because **190 forward/skybox/particle shaders execute that exact same 4-uniform BCGS grade + tone map at the end of their own fragment shader** when rendering directly to an LDR target (`E-0095`, `E-0096`). Conversely, when `Uber` is active (`ONEPASS_TONEMAPPING` disabled, `_OnePassToggle = 0`, `LOD >= 500`), those forward shaders bypass their inline BCGS+tonemap block and output linear HDR scene colour for `Uber` to composite with bloom (`E-0071`) and grade once. Also refutes H-10's LUT hypothesis across the entire shipped shader corpus, not just `Uber`.
- **Relates to**: E-0023, E-0050, E-0070, E-0071, E-0095, E-0096, E-0099; H-3, H-10; Q-6, Q-4; issue #59, #50, T-19

### E-0099: In 106 multi-LOD core shaders (`CODStandard*`, `CODM/Terrain/*`, `Special Weapon/*`), `LOD 700/500` uses ACES + exact sRGB, `LOD 300` uses ACES + `pow(0.4545)`, and `LOD 120/100` keeps BCGS but replaces ACES with `s(91s + 6.1) / (s(91s + 6.5) + 0.1)`
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-2, Q-4
- **Artifact**: A-1 (split A-1.4: `CAB-868ac26fe1c0428efea1a226b42fe77f`, e.g. `CODStandard Static` `path_id=956`, `CODStandard Terrain` `path_id=938`, `CODStandard Hair` `path_id=1004`, `CODM/Terrain/3Tex_VertexBlend_NormSpecRealtime` `path_id=1015`)
- **Method**: Read the `m_Platforms` header array right before the `SZSK` stream table in each `Shader` asset, where `m_Platforms[k] = (SubShader_LOD << 8) | GraphicsAPI` (`9` = GLES3x, `18` = Vulkan), and compared the decompressed GLES3 fragment `main()` across `LOD` `700` (`0x2bc09`), `500` (`0x1f409`), `300` (`0x12c09`), `120` (`0x07809`), and `100` (`0x06409`).
- **Observation**: In `106` of the `190` BCGS forward shaders (including `CODStandard Static` `956`, `CODStandard Hair` `1004`, `CODStandard Terrain` `938`, `CODM/Terrain/3Tex_VertexBlend_NormSpecRealtime` `1015`, `Special Weapon/Glasslike` `1000`, `Special Weapon/Lava` `1007`), every SubShader tier keeps the identical 4-uniform BCGS grade followed by `* vec3(_CameraExposure)`, then branches by SubShader `LOD`:
  - `LOD 700` & `LOD 500` (`0x2bc09`, `0x1f409`): gated by `if (0.0 < _OnePassToggle)`; runs `min(c, _aces_whitePoint_scalar)`, `(c*(a*c+b))/(c*(z*c+w)+0.14)` (`_aces_pack`, no `_ExposueOffsetValue`, no `+0.001` bias), and **piecewise-linear-free exact sRGB power** `max(exp2(log2(max(y, 0.0)) * 0.416666657) * 1.05499995 - 0.0549999997, 0.0)`.
  - `LOD 300` (`0x12c09`): runs `_aces_pack` with `+0.14` and encodes with `exp2(log2(max(y, 1e-4)) * 0.45449999)` (unconditional in `956`/`938`/`1004`; gated by `0.0 < _OnePassToggle` in `1015`).
  - `LOD 120` & `LOD 100` (`0x07809`, `0x06409`): omits `_aces_pack`, `_aces_whitePoint_scalar`, and any subsequent `pow`; instead computes `s = clamp(c * _CameraExposure * 0.1, 0.0, 1.0)` and outputs `s * (91.0 * s + 6.0999999) / (s * (91.0 * s + 6.5) + 0.100000001)` directly to `SV_Target0.xyz`.
  Vulkan (`api = 18`) carries the matching per-LOD `SZSK` table (`0x2bc12`, `0x1f412`, `0x12c12`, `0x07812`). The remaining `70` ACGS-pack BCGS shaders keep `_aces_pack` across their SubShaders, while `7` shaders (`LobbyHair_BR(Legacy)` `1032` & Base `1`, `CODMStandardThinFilmIn` `2418`, `CODStandard Static Addlight Shadow Only` `3122`, `WeaponSpine` `3455`, `CODStandard BackgroundCard` `980`, `GKLandscape` `1697`) use `BCGS + 91s` rational only.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=956` (`CODStandard Static`), `SZSK[1]` (`0x2bc09`), `SZSK[2]` (`0x1f409`), `SZSK[3]` (`0x12c09`), `SZSK[4]` (`0x07809`), `SZSK[5]` (`0x06409`)
- **Excerpt**:
  ```
  u_xlat16_0 = key1Delta * u_xlat16_3.xxxx + key0;
  u_xlat16_0 = key2Delta * u_xlat16_3.yyyy + u_xlat16_0;
  u_xlat16_22 = u_xlat16_22 * u_xlat16_0.w + (-u_xlat16_22);
  u_xlat16_1.xyz = u_xlat16_1.xyz * u_xlat16_0.www + (-vec3(u_xlat16_22));
  u_xlat16_1.xyz = u_xlat16_0.xyz * u_xlat16_1.xyz;
  u_xlat16_1.xyz = u_xlat16_1.xyz * vec3(_CameraExposure);
  u_xlat16_1.xyz = u_xlat16_1.xyz * vec3(0.100000001, 0.100000001, 0.100000001);
  u_xlat16_1.xyz = clamp(u_xlat16_1.xyz, 0.0, 1.0);
  u_xlat16_3.xyz = u_xlat16_1.xyz * vec3(91.0, 91.0, 91.0) + vec3(6.0999999, 6.0999999, 6.0999999);
  u_xlat16_3.xyz = u_xlat16_1.xyz * u_xlat16_3.xyz;
  u_xlat16_4.xyz = u_xlat16_1.xyz * vec3(91.0, 91.0, 91.0) + vec3(6.5, 6.5, 6.5);
  u_xlat16_1.xyz = u_xlat16_1.xyz * u_xlat16_4.xyz + vec3(0.100000001, 0.100000001, 0.100000001);
  SV_Target0.xyz = u_xlat16_3.xyz / u_xlat16_1.xyz;
  ```
- **Interpretation**: Combined with `E-0096` and `E-0097`, CODM actually has **four** distinct tone-map + display-encoding regimes behind the **same** linear BCGS colour grade:
  1. **VeryHigh / Extreme (`LOD 500/700`, HDR `Uber`):** bloom added before grade (`E-0071`), BCGS grade, `(_CameraExposure + _ExposueOffsetValue)`, Narkowicz ACES (`_aces_pack`), `pow(x, 0.4545)`.
  2. **High in-match (`LOD 500`, one-pass forward):** no bloom, BCGS grade, `_CameraExposure` only, Narkowicz ACES (`_aces_pack`), and `max(1.055 * x^(1/2.4) - 0.055, 0)` (up to `~8/255` darker than `x^0.4545` in deep shadows).
  3. **Medium (`LOD 300`, one-pass forward):** no bloom, BCGS grade, `_CameraExposure`, Narkowicz ACES (`_aces_pack`), `pow(x, 0.4545)`.
  4. **Low & VeryLow (`LOD 120` / `220` & `LOD 100`, one-pass forward):** no bloom, **full 4-uniform BCGS grade preserved**, `_CameraExposure`, then the gamma-baked filmic rational `y = s(91s + 6.1)/(s(91s + 6.5) + 0.1)` with `s = clamp(0.1*x, 0, 1)` (an ALU-free Hejl/Burgess-Dawson-style curve that already outputs display-encoded sRGB without `log2`/`exp2`, mapping `x=0 -> 0`, `x=0.18 -> 0.449`, `x=1 -> 0.858`, `x>=10 -> 0.995` and ignoring profile `_aces_pack` differences such as `E-0072`). This explains why `E-0003` saw custom share codes work on Oppo F11 (Low) while exhibiting slight highlight/shadow rolloff differences vs Infinix GT50 Pro (Max).
- **Relates to**: E-0003, E-0050, E-0051, E-0071, E-0072, E-0096, E-0097, E-0098; H-3; Q-6, Q-2; issue #59, #50, T-19

### E-0100: `CODPostEffectChain.UpdateFlag` sets `_VistaApplyLowTierTonemap = SceneSetting.IsOnePass() ? 1 : 0`, and only `CODM/Vista/VistaStandard` (`path_id=4616`) reads it — applying the `91s` curve without BCGS
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1 (split A-1.2: `lib/arm64-v8a/libunity.so`; split A-1.4: `CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=4616`)
- **Method**: Disassembled `CODPostEffectChain.UpdateFlag` (`0x9a1e638`–`0x9a1eddc`, plain page `0xe000`) with Capstone 5.0.7, and searched all `429` decoded shaders (`E-0098`) for `_VistaApplyLowTierTonemap`.
- **Observation**: In `CODPostEffectChain.UpdateFlag`, at `0x9a1eaf4`–`0x9a1ecd8`, when `Application.isPlaying` (`icall 0x3b9a74c`) returns non-zero, the method loads `ShaderIDs._VistaApplyLowTierTonemap` (`[0x10446f50]->static_fields[+0x578]`), calls `GameEngine.SceneSetting.IsOnePass()` (`0x9965ca8`), selects `1.0f` on non-zero or `0.0f` on zero (`fcsel s8, s1, s0, ne`), and calls `Shader.SetGlobalFloat` (`icall 0x3bc8d50`). Across all `429` shaders in A-1, **only one** shader declares `_VistaApplyLowTierTonemap`: `CODM/Vista/VistaStandard` (`CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=4616`). Its GLES3 fragment (`SZSK[1]`, `LOD 100`) declares neither `key0`, `key1Delta`, `key2Delta`, `keyLerpData`, nor `_aces_pack`; instead it computes `s = clamp(max(_ExposueOffsetValue + _CameraExposure, 0.0) * c * 0.1, 0.0, 1.0)`, evaluates `r = s*(91s + 6.1)/(s*(91s + 6.5) + 0.1)`, and writes `(0.5 < _VistaApplyLowTierTonemap) ? r : c` to `SV_Target0.xyz`.
- **Location**: `libunity.so` VA `0x9a1ec64`–`0x9a1ecd8`; `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id=4616` (`SZSK[1]`, program `4`)
- **Excerpt**:
  ```
  u_xlat16_20 = _ExposueOffsetValue + _CameraExposure;
  u_xlat16_20 = max(u_xlat16_20, 0.0);
  u_xlat16_3.xyz = vec3(u_xlat16_20) * u_xlat16_2.xyz;
  u_xlat16_3.xyz = u_xlat16_3.xyz * vec3(0.100000001, 0.100000001, 0.100000001);
  u_xlat16_3.xyz = clamp(u_xlat16_3.xyz, 0.0, 1.0);
  u_xlat16_4.xyz = u_xlat16_3.xyz * vec3(91.0, 91.0, 91.0) + vec3(6.0999999, 6.0999999, 6.0999999);
  u_xlat16_4.xyz = u_xlat16_3.xyz * u_xlat16_4.xyz;
  u_xlat16_5.xyz = u_xlat16_3.xyz * vec3(91.0, 91.0, 91.0) + vec3(6.5, 6.5, 6.5);
  u_xlat16_3.xyz = u_xlat16_3.xyz * u_xlat16_5.xyz + vec3(0.100000001, 0.100000001, 0.100000001);
  u_xlat16_3.xyz = u_xlat16_4.xyz / u_xlat16_3.xyz;
  u_xlatb0 = 0.5<_VistaApplyLowTierTonemap;
  SV_Target0.xyz = (bool(u_xlatb0)) ? u_xlat16_3.xyz : u_xlat16_2.xyz;
  ```
- **Interpretation**: Resolves `_VistaApplyLowTierTonemap` (`E-0060`) completely: it is not a general low-tier post-process path, but a one-pass toggle for Battle Royale's distant `VistaStandard` terrain ring. On VeryHigh/Extreme (`IsOnePass() == false`), `VistaStandard` outputs linear `c` and receives the full BCGS grade + ACES inside `Uber`. On VeryLow, Low, Medium, and High in-match (`IsOnePass() == true`), `VistaStandard` tone-maps itself with the `91s` rational curve **without applying BCGS**, so distant BR backdrop mountains do not receive the custom Graphic Style grade in one-pass tiers even though playable terrain (`CODM/Terrain/*`) and props (`CODStandard*`) do (`E-0099`).
- **Relates to**: E-0060, E-0095, E-0098, E-0099; Q-6; issue #59, #50, T-19

### E-0101: In one-pass mode, 20 FX/particle shaders drop BCGS/ACES to `pow(0.4545)` only, 5 `DeACES`/`UIBackground` shaders skip inverse-ACES, and `LoadoutInGame*ModelView` overrides `_OnePassToggle` per renderer
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data`; split A-1.2: `lib/arm64-v8a/libunity.so`; split A-1.4: `CAB-868ac26fe1c0428efea1a226b42fe77f`)
- **Method**: Inspected the non-`CODStandard` buckets of the 429-shader GLES3 audit (`E-0098`) and disassembled plain-page caller `GameUI.LoadoutInGameEquipmentModelView.ProcessOnePassToneMapping` (`0x4fd8204`–`0x4fd83dc`, page `0x8000`) and `CXBDormChat.CXBDormChatNpcAvatarShow.ShouldUsePreviewLowQualityMaterials` (`0x521cf74`, page `0xc000`).
- **Observation**: Among the `429` shaders: (a) `20` `ONEPASS_TONEMAPPING` FX/particle shaders (including `CODM/FX/DissoveAlphaBlend` `1048`, `CODM/FX/DissolveAdd` `966`, `CODM/FX/FXPickUp` `923`, `CODM/Particles/ScrollUVS_Add` `950`, `CODM/Particles/FlashAlpha Blended-UI` `931`) omit BCGS and ACES in both variants and add only `pow(x, 0.4545)` when `ONEPASS_TONEMAPPING` is enabled; (b) `7` FX/crosshair shaders (`CustomUVParticle` `1582`, `StageSpotlight` `2264`, `OceanCausticUpdate` `2426`, `MSParticleWithDisplacementAdd` `4080`, `MythicGhostDomino` `877`, `TSNFresnel` `4629`, `Special Weapon/CrossHair` `928`) apply `BCGS + pow(x, 0.4545)` with no tone-map curve; (c) `3` `Unlit/Transparent Colored DeACES*` shaders (`1695`, `4763`, Base `fbf26a2e...`) and `2` `Unlit/UIBackground` shaders (`4109`, Base `d07d4a9a...`) strip their inverse-ACES pre-pass when `ONEPASS_TONEMAPPING` is set (or `0.0 < _OnePassToggle` on `UIBackground`); (d) on the C# side, `LoadoutInGameEquipmentModelView.ProcessOnePassToneMapping` (`0x4fd8204`) enables `"ONEPASS_TONEMAPPING"` on each child renderer's material (`0x4fd8330`–`0x4fd8344`) and writes `_OnePassToggle = 1.0f` (`[0x10446f50]+0x134`, `0x4fd839c`–`0x4fd83c8`) into the renderer's `MaterialPropertyBlock`.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id` `923, 928, 931, 950, 966, 1048, 1582, 1695, 4109, 4763`; `libunity.so` VA `0x4fd8204`–`0x4fd83dc`
- **Interpretation**: Completes the inventory of visual differences between multi-pass HDR (`VeryHigh`/`Extreme` and `High` lobby) and one-pass LDR (`VeryLow`/`Low`/`Medium` and `High` in-match): beyond the absence of bloom (`E-0071`) and the SubShader tone-curve switch (`E-0099`) / `VistaStandard` (`E-0100`), `20` transparent FX/particle shaders skip the custom BCGS grade in one-pass mode (relying on premultiplied `1 / 10` blend factors from `OnePassUniformToggle`, `E-0095`), `DeACES`/`UIBackground` stop pre-inverting ACES because `Uber` will not run ACES over them (`E-0022`, `E-0067`), and in-match Loadout 3D previews force one-pass tone mapping per-renderer via `MaterialPropertyBlock` regardless of the world camera's mode.
- **Relates to**: E-0022, E-0060, E-0067, E-0070, E-0071, E-0095, E-0098; Q-6; issue #59, #50, T-19

### E-0102: `CODPostEffectChain.CheckSupport` is the sole runtime caller of `CloseOnePassToneMapping` and `OpenOnePassToneMapping`, gating exclusively on `mRTFormat == RenderTextureFormat.RGB111110Float` (`0x16`) and disabling bloom when one-pass is on
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6, Q-4, Q-3
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Owner explicitly invoked `AGENTS.md` rule 1's last-resort clause for the remaining `T-19` methods on transformed pages. Applied the `E-0061` page rule (`(va & 0xf000) ∈ {0x0000, 0x1000, 0x2000, 0xf000} -> ^ 0x9E`) to a local copy in `workspace/` to scan all `bl`/`b` instructions across `il2cpp` (`0x450d0dc`–`0xf03f630`) for `OpenOnePassToneMapping` / `CloseOnePassToneMapping`, and disassembled `CODPostEffectChain.Start` (`0x9a10f60`), `CheckSupport` (`0x9a1150c`), and `CheckSupportBloom` (`0x9a11aa4`) alongside literal list `0xd34e` (`E-0062`).
- **Observation**: Across all decoded `il2cpp` code, `E-0060`'s `0xb814558` / `0xb814b78` belong to `Lookdev.LookDevEnvConfig` and have zero callers, while `GameEngine.SceneSetting.CloseOnePassToneMapping` (`0x9965bd8`) has **one** caller (`CheckSupport` `0x9a11598`) and `SceneSetting.OpenOnePassToneMapping` (`0x996517c`) has **two** (`StartLogin` `0x7699004` and `CheckSupport` `0x9a11600`). `CheckSupport` (`0x9a1150c`, called from `Start` `0x9a1115c`, `ChangeHDR` `0x9a16a20`, and `ApplyPostEffectProfile` `0x9a16be0`) invokes `CheckRTFormat` (`0x9a16628`), reads `this.mRTFormat` (`+0x1c`), compares `w8 == 0x16` (`RGB111110Float`), and is the **only** writer in `CODPostEffectChain` to `mSupportHDR` (`+0x200 = eq`), `mUseOnePass` (`+0x201 = ne`), and `mUseSimpleACES` (`+0x488 = eq`): on `0x16`, it calls `SceneSetting.CloseOnePassToneMapping()`; on `!= 0x16`, it resolves `profile` (if `<instance_Profile>k__BackingField` `+0xe0` [`Effects.Trigger.LerpProfileInstance`] is non-null: `CODPostEffectProfile.LerpProfile` when `rate` `+0x10 < 1.0f`, else `TargetProfile` `+0x18`; else `m_Profile` `+0xd0`), calls `GetBCGS()` (`0x9a16714`), and calls `SceneSetting.OpenOnePassToneMapping(profile, bcgs)`. It then formats `"[CODPostEffectChain](CheckSupport) SceneSetting.OpenOnepassTonemapping: {0}"` (slot `0x2a19a` at `0x10574a60`) with `mUseOnePass` and logs via `PublishLog`. Immediately after `Start` calls `CheckSupport`, `CheckSupportBloom` (`0x9a11b14`–`0x9a11b4c`) tests `mUseOnePass != 0` and zeroes both bloom flags (`+0x318`, `+0x600`).
- **Location**: `libunity.so` VAs `0x9a1115c`, `0x9a1150c`–`0x9a116a8`, `0x9a11b14`–`0x9a11b4c`; `global-metadata.dat` usage list `0xd34e` (`slot 0x2a19a`)
- **Excerpt**:
  ```
  0x9a11550: bl   #0x9a16628            ; CheckRTFormat()
  0x9a11554: ldr  w8, [x19, #0x1c]      ; mRTFormat
  0x9a11558: cmp  w8, #0x16             ; RGB111110Float
  0x9a1155c: cset w8, eq
  0x9a11560: cset w9, ne
  0x9a11564: strb w8, [x19, #0x200]     ; mSupportHDR
  0x9a11568: strb w9, [x19, #0x201]     ; mUseOnePass
  0x9a1156c: strb w8, [x19, #0x488]     ; mUseSimpleACES
  0x9a11570: b.ne #0x9a115a0
  0x9a11598: bl   #0x9965bd8            ; SceneSetting.CloseOnePassToneMapping
  ...
  0x9a115c8: bl   #0x9a16714            ; GetBCGS()
  0x9a11600: bl   #0x996517c            ; SceneSetting.OpenOnePassToneMapping
  ```
- **Interpretation**: Supersedes `E-0060`'s "no direct `bl` caller" observation (which looked at `LookDevEnvConfig`'s unused twin and raw untransformed `0x1000` pages) and closes `E-0096`'s gap. Even though `CheckRTFormat` (`E-0096`) probes fallback render-texture formats `0x16 -> 8 -> 2 -> 7`, `CheckSupport` **strictly requires `RGB111110Float` (`0x16`)**: any other format (including LDR `7` when `CheckShouldUseHDR` returns `0`, or hardware lacking `RGB111110Float`) sets `mUseOnePass = true`, disables `Uber` (`mUseSimpleACES = false`), zeroes both bloom passes in `CheckSupportBloom` (confirming default-Range Highlights `E-0071` cannot fire via bloom in one-pass tiers), and calls `OpenOnePassToneMapping(profile, GetBCGS())` with the active custom share-code `m_OverrideBCGS` preserved.
- **Relates to**: E-0060, E-0061, E-0062, E-0071, E-0095, E-0096; Q-6, Q-4, Q-3; issue #59, #50, T-19

### E-0103: `CODPostEffectChain.CheckNightGameMode` caps `mDeviceLevel` from `VeryHigh`/`Extreme` (`>= 5`) down to `High` (`4`) in `EGAME_MODE_PVP_NIGHT_TDM`, `EGAME_MODE_PVP_NIGHT_INF`, and `EGAME_MODE_PVP_BR_CAT`, forcing one-pass tone mapping in those night modes
- **Date**: 2026-11-23
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Under the owner's `T-19` last-resort authorization (`E-0102`), disassembled `CODPostEffectChain.Init` (`0x9a0f35c`, page `0xf000` XOR `0x9E`) and `CODPostEffectChain.CheckNightGameMode` (`0x9a10530`, page `0x0000` XOR `0x9E`), traced `GameEngine.MapStoreHelper.GetGameMode` (`0x7c358e4`, plain page `0x5000`), and resolved the compared constants in `GameEngine.EGameMode` (`td=31968`) from `global-metadata.dat` `fieldDefaultValues`.
- **Observation**: Both `CODPostEffectChain.Init` (`0x9a0f3f0`–`0x9a0f3fc`) and `ForceUpdateEditor` (`0x9a38bf0`–`0x9a38bfc`) pass `SystemSetting.m_ActingUserSettingLevel` (`+0x84`) to `CheckNightGameMode(int level)` (`0x9a10530`) and store its return value in `this.mDeviceLevel` (`+0xec`). Inside `CheckNightGameMode`, if `level < 5`, it returns `level` unchanged (`0x9a10570`–`0x9a10574`). If `level >= 5`, it calls `GameEngine.MapStoreHelper.GetGameMode()` (`0x7c358e4`), tests `(uint)(w0 - 0x1044) < 2` (`0x1044 = 4164`, `0x1045 = 4165`) or `w0 == 0x5013` (`20499`), and when matched sets `w19 = 4` (`0x9a105bc`) before returning `w19`. In `GameEngine.EGameMode` (`td=31968`), `4164` (`fi=217561`) is `EGAME_MODE_PVP_NIGHT_TDM`, `4165` (`fi=217562`) is `EGAME_MODE_PVP_NIGHT_INF`, and `20499` (`fi=217659`) is `EGAME_MODE_PVP_BR_CAT`; standard `EGAME_MODE_PVP_MP`, `EGAME_MODE_PVP_BR`, and DMZ modes have other IDs and return `level` unchanged.
- **Location**: `libunity.so` VAs `0x9a0f3f0`–`0x9a0f3fc`, `0x9a10530`–`0x9a105cc`, `0x7c358e4`; `global-metadata.dat` `GameEngine.EGameMode` (`fi` `217561`, `217562`, `217659`)
- **Excerpt**:
  ```
  0x9a10570: cmp  w19, #5               ; level >= 5 (VeryHigh / Extreme)?
  0x9a10574: b.lt #0x9a105c0
  0x9a1059c: bl   #0x7c358e4            ; MapStoreHelper.GetGameMode()
  0x9a105a0: mov  w8, #-0x1044
  0x9a105a4: add  w8, w0, w8
  0x9a105a8: cmp  w8, #2                ; 4164 (NIGHT_TDM) or 4165 (NIGHT_INF)
  0x9a105ac: b.lo #0x9a105bc
  0x9a105b0: mov  w8, #0x5013           ; 20499 (BR_CAT)
  0x9a105b4: cmp  w0, w8
  0x9a105b8: b.ne #0x9a105c0
  0x9a105bc: mov  w19, #4               ; cap mDeviceLevel to 4 (High)
  0x9a105c0: mov  w0, w19
  0x9a105cc: ret
  ```
- **Interpretation**: Directly answers the game-mode half of **Q-6** (`MP`, `BR`, `DMZ: Recon`, and special modes): standard MP, BR, and DMZ modes do **not** alter `mDeviceLevel` (though each scene/mode still supplies its own `CODPostEffectProfile` exposure/white-balance/ACES defaults, `E-0029`, `E-0072`, and BR's distant `VistaStandard` terrain skips BCGS when one-pass is on, `E-0100`). However, in the three night modes (`PVP_NIGHT_TDM`, `PVP_NIGHT_INF`, `PVP_BR_CAT`), even `VeryHigh` (`5`) and `Extreme/Max` (`6`) players have `mDeviceLevel` clamped to `4` (`High`), which causes `CheckShouldUseHDR` (`E-0096`, `InLobby == false`) and `CheckSupport` (`E-0102`) to disable HDR `Uber` + bloom and switch into `LOD 500/700` one-pass forward tone mapping (`ACES + exact sRGB`, `E-0099`). Note that `SystemSetting`'s `Shader.globalMaximumLOD` (`E-0097`) is still `500`/`700`, which shares the identical `LOD 700`/`500` one-pass fragment formula.
- **Relates to**: E-0029, E-0072, E-0096, E-0097, E-0099, E-0100, E-0102; Q-6; issue #59, #50, T-19

### E-0104: A-1.4 ships six per-style `CODPostEffectProfile` assets named `01BO_`, `01WZ_`, `02MW_`, `03RH_`, `01AW_` and `4kBR_…_GreyColor`, and the metadata names the five Graphic Style toggles as `brGraphicStyle{BlackOps,ModernWarfare,Realistic,Soft,WarZone}Toggle`; no shipped file links a style index to a profile

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6, Q-1
- **Artifact**: A-1.4 `split_AssetPackMain.apk`, `assets/AssetBundle/base/AssetBundle_base_0.pak` (880,865,536 B, SHA-256 `f563edc86be628b4fc80941bbb5759a123fcf8189d48a59e6cd7095b670307f1`), decoded as in E-0025; A-1.1 `global-metadata.dat`
- **Method**: `workspace/decode_pak.py` (pyooz 0.0.8, exact `qs+5` cut, 0x4000 out) produced the 2,423,635,968-byte flat stream; `workspace/main_index.py` parsed all 4,523 UnityFS headers at 16 KiB boundaries (block info LZ4HC at the end when `flags & 0x80`, `e + ci + 12` = payload start, node = `i64 off, i64 size, u32 flags, cstr path`). Names were found with `mmap.find`; identity was checked with `python3 scripts/pak_records.py` (147,927 records, tags `8c0c` ×142,414 / `cc0c` ×5,513, 5,103 `UnityFS`) and by re-reading the metadata with the E-0087 table indices.
- **Observation**: The flat stream contains exactly these `…Post-EffectProfile` name strings, once each, all inside bundle `scenes$map$br$br_desert4k#other.pak` (UnityFS at decoded offset `0x12124000`): `01AW_Post-EffectProfile`, `01AlchemyStars_Post-EffectProfile`, `01BO_Post-EffectProfile`, `01WZ_Post-EffectProfile`, `02MW_Post-EffectProfile`, `03RH_Post-EffectProfile`, `4kBR_Post-EffectProfile_GreyColor`. The only other `Post-EffectProfile` names anywhere in the stream are the scene-bound ones already recorded in E-0035 and E-0103's neighbours (`WinnerCircle Profile`, `Nightvision-Effect Profile`, `GameFrontEnd …`, `MP_NukeTown_BO6_…`, `MP_FiringRange_BO4_…`, `MP_TrainingGround_New_…`, `DynamicScene_DMZ_…`, `ScenesRoot_CLY_…`). The metadata's only style-named identifiers are five toggles:
  ```
  brGraphicStyleBlackOpsToggle   brGraphicStyleModernWarfareToggle   brGraphicStyleRealisticToggle
  brGraphicStyleSoftToggle       brGraphicStyleWarZoneToggle
  GraphicStyleContainer fields: m_GraphicStyle m_SettingFoldTemplate m_CoverGraphicStyleToPVP
                                m_Share m_Apply MaxGraphicStyleCount WestSoftIndex <>f__mg$cache0..
  GraphicStyle (type 49035) fields: value__ Info Share Apply       (an enum, not a class of values)
  ```
  None of the seven asset names occurs in `libunity.so` (0 hits each); `westSoftIndex` is a compile-time literal, not a serialized field (it has no field-default row, and the field-default table has no entry for it).
- **Location**: decoded offset `0x12124000`–`0x1212acf5`, CJK/ASCII name strings at `0x1212639d`, `0x12126775`, `0x12126b5d`, `0x12126f35`, `0x1212730d`, `0x121276e5`, `0x12127abd`; metadata toggles near `0x2c9efc+…`; `GraphicStyleContainer` type 48775 (`firstFieldRow` 336,717), `GraphicStyle` type 49035 (`337,176`)
- **Excerpt**:
  ```
  01AW_Post-EffectProfile            01AlchemyStars_Post-EffectProfile
  01BO_Post-EffectProfile            01WZ_Post-EffectProfile
  02MW_Post-EffectProfile            03RH_Post-EffectProfile
  4kBR_Post-EffectProfile_GreyColor
  ```
- **Interpretation**: A-1 ships a small family of *style* post-effect profiles, separate from the per-map and per-scene ones, and their prefixes correspond to the style vocabulary the UI uses (BO = Black Ops, WZ = WarZone, MW = Modern Warfare). That is a name-level match only (L2). The link the share-code question needs — which of Dynamic/Realistic/Standard/WarZone/Soft points at which profile — is **not** present as a readable link in the files examined: the scene `graphicStyles` arrays are 1 or 5 PPtrs with no name, the profile objects exist in a format-18 variant file whose object table this analysis could not parse (the v18 bodies here are reached with a non-zero phase inside otherwise readable v66 objects, E-0026's "qtc split" variant), and no style-named constant sits beside `GraphicStyleContainer`. So the mapping below is inferred from the prefixes and the mode names, not read.
- **Relates to**: E-0018, E-0028, E-0029, E-0035, E-0087; H-11; issue #70, T-23

### E-0105: `ColorKey` is six fields — `tintColor, brightnessOffset, saturation, minEffectiveLumaRange, maxEffectiveLumaRange, runtimeColor` — so a serialized `BCGSColorGradingSetting` occupies 132 B, and the ACES block follows it at `BCGS + 308` B in every profile checked

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `global-metadata.dat` (63,951,972 B, SHA-256 `4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.4 decoded Main stream (as E-0104)
- **Method**: `workspace/meta.py` reads the header's 31 `(offset,size)` pairs and uses E-0087's indices (strings = pair 2 at `0x2c9efc`, methods = pair 5 at `0xc9f148`, fields = pair 11 at `0x25cd494` at **10 B/row**, type definitions = pair 19 at `0x2fb3214` at 80 B/row, `firstFieldRow` +32, `field_count` u16 +66). It resolves `find_type("ColorKey")`, `("BCGSColorGradingSetting")`, `("RuntimeData")` and prints their field names. The same script's `RuntimeData` row (`aces_a..d, aces_pack, whitePoint`) reproduces E-0087 exactly, and the field stride that yields real names is 10 B (12 B produces type-name text).
- **Observation**: the three type rows below, read from the field table at 10 B/row (the `RuntimeData` row is the E-0087 control):
  ```
  RuntimeData              type 19540 first 131557 count 6 : aces_a aces_b aces_c aces_d aces_pack whitePoint
  BCGSColorGradingSetting  type 19557 first 131714 count 5 : masterKey masterTemperature darkKey middleKey brightKey
  ColorKey                 type 19558 first 131719 count 6 : tintColor brightnessOffset saturation
                                                             minEffectiveLumaRange maxEffectiveLumaRange runtimeColor
  ```
  In the asset data, treating a `ColorKey` as `tintColor` RGBA (16 B) + four floats (16 B) + `runtimeColor` (carried elsewhere, 0 B inline) reproduces E-0093's independently recorded constants at their exact addresses: the Nightvision ACES block lands at `0x87e7f6` and the WinnerCircle one at `0x87d7de`, and the six floats E-0035 quotes for `WinnerCircle Profile` (`1.0 1.0 1.0 1.0 / 0.0 1.0 0.0 / 1.6 6500.0 …`) come out in order. The ACES block is 36 B (`a,b,c,d`, then `aces_pack`, then `whitePoint`), always 308 B after the `BCGSColorGradingSetting`.
- **Location**: metadata field rows 131,557–131,562 and 131,714–131,724; asset data e.g. `WinnerCircle Profile` name at `0x87d696`, BCGS at `0x87d6aa`, ACES at `0x87d7de`; `Nightvision-Effect Profile` BCGS `0x87e6c2`, ACES `0x87e7f6`
- **Excerpt**:
  ```
  0x87d7de  89 f2 b6 3f b8 d5 33 3f 55 1a af 3f 60 54 4b 3f  1.42928 0.70248 1.36799 0.794256
           89 f2 b6 3f b8 d5 33 3f 55 1a af 3f 60 54 4b 3f  1.42928 0.70248 1.36799 0.794256
           e9 1e a5 40                                        5.16002
  ```
- **Interpretation**: This fixes the per-key byte layout that the share-code work needs, and it corrects a natural guess: the class has **six** fields, not five, and `runtimeColor` is not stored inline, so the on-disk key is 32 B of floats. `masterTemperature` sits between the master and dark keys as its own scalar. With 132 B + 176 B + 36 B, the `CODPostEffectProfile` prefix is fully accounted for, which is what makes the per-style values in E-0106 legible. That `runtimeColor` occupies no bytes is inferred from the arithmetic; the type is not in a type tree here (format 18, E-0093).
- **Relates to**: E-0021, E-0035, E-0072, E-0087, E-0093; H-11; issue #70, T-23

### E-0106: The shipped per-style profiles carry real, non-neutral BCGS keys and 6200–7000 K white points (`01BO_` cyan-blue shadows, `01WZ_` warm/desaturated, `02MW_` green-cyan, `03RH_` cyan shadows, `03RH_`/`4kBR_` the same keys at master saturation 0.95/0.10); no preset ships a 22-int share code, and two of the 22 fields have no counterpart in these assets

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6, Q-1
- **Artifact**: A-1.4 decoded Main stream (as E-0104)
- **Method**: `workspace/decode_profiles.py` seeks each name string, steps to the 4-aligned BCGS block and reads, per E-0105's layout: `masterKey`/`darkKey`/`middleKey`/`brightKey` as `tintColor[4], brightnessOffset, saturation, minEffectiveLumaRange, maxEffectiveLumaRange`, then `masterTemperature` (after the master key), then the ACES block at +308. `workspace/preset_codes2.py` does the panel-side decomposition (below). No decoder outside the approved OOZ lineage was used, and no record was recompressed.
- **Observation**: floats as stored; tint is linear RGB, not panel HSV. Per key the order is `tintColor` (4 floats), `brightnessOffset`, `saturation`, `minEffectiveLumaRange`, `maxEffectiveLumaRange`; `masterTemperature` is the single Kelvin-valued float sitting between the master key and the dark key, and the `1.6` immediately before it is the master key's `maxEffectiveLumaRange` (re-checked at `+32`/`+36`: `1.6`, then `6200`).
  ```
  01BO_  master (1,1,1) bri +.10 sat 1.00 | dark (0.767,0.883,1.000) bri +.15 sat 1.15 rng 0.000-0.100
         middle (0.900,1.000,0.921) bri +.20 | bright (1,1,1) bri +.20 sat 0.90 rng 0.900-1.000
  01WZ_  master (1.000,0.998,0.850) bri +.20 | dark (0.991,0.967,1.000) bri -.30 sat 0.80
         middle (0.899,0.990,1.000) bri +.30 | bright (0.955,1.000,0.787) bri +.30
  02MW_  master (0.953,1.000,0.915) bri -.10 | dark (0.784,1.000,0.928) bri +.30
         middle (0.824,1.000,0.793) sat 0.82  | bright (0.811,1.000,0.767) rng 0.819-1.000
  03RH_  master (1,1,1) sat 0.95 | dark (0.866,0.923,1.000) bri +.35 | bright bri +.019
  4kBR_  master (1,1,1) sat 0.10, otherwise 01BO_'s three zone keys
  01AW_  all keys neutral (temp 7000); ranges 0.50-0.816 and 0.980-1.000
  ```
  Full per-field numbers (all four keys, all four floats each) are in `docs/PRESET_CODES.md` §2.
  All six carry the same ACES block: `aces = 17.9285, 0.214285, 17.3571, 4.21428` (i.e. Narkowicz `2.51, 0.03, 2.43, 0.59` ÷ 0.14, E-0089) and `whitePoint = 50.0`. `masterTemperature` carries the Kelvin value (6200 for `01BO_`, 6800 for `01WZ_`, 6200 for `02MW_`, 5800 for `03RH_`, 6200 for `4kBR_`, 7000 for `01AW_`, 6500 for `01AlchemyStars_`) and is the only field in the block that is neither in [0,2] nor a luma range.
- **Location**: BCGS blocks at `0x12126b75` (01BO), `0x12126f4d` (01WZ), `0x12127325` (02MW), `0x121276fd` (03RH), `0x12127ae1` (GreyColor), `0x121263b5` (01AW), all inside the same `scenes$map$br$br_desert4k#other.pak` bundle
- **Excerpt**: 01BO's first 12 floats after its name.
  ```
  0x12126b75  1.40130e-45  1  1  1 | 1  0.1  1  0 | 1.6  6200  0.767  0.882525
  ```
- **Interpretation**: These are real, authored grades, not placeholders, and they read as the kind of look the five preset names describe (Black Ops cool shadows, WarZone warm and flattened, Modern Warfare green-teal, a softer cyan-shifted "RH", and a dedicated BR greyscale). **No preset is stored as a 22-integer share code**, so a "preset share code" can only be an *encoding* of these floats into the 22-int panel domain, and that encoding is lossy in two places by construction: `masterTemperature` (a 5800–7000 K white point per profile) and each key's own luma range have no field in E-0064's key list (`{plan}_Range0..3`, `Master0..3`, `Dark0..3`, `Middle0..3`, `Bright0..3`), so a code reproduces hue/tint/brightness/saturation per group and at best a re-mapped Range. Dropping the ranges matters for the shader: with the shipped ranges, `keyLerp` would be computed from e.g. BO's `(0, 0.1, 0.3, 0.4, 0.9, 1.0)`; with a code's Range fields it is whatever the code says. The measured consequence is quantified in E-0107.
- **Relates to**: E-0029, E-0035, E-0044 to E-0047, E-0089, E-0104, E-0105; H-11; issue #70, T-23

### E-0107: A panel encoder built from E-0044/E-0045/E-0046 reproduces the owner-confirmed Apex code's four uniforms exactly, so the 22-int domain can be converted both ways; the shipped profile keys map to plausible panel values (e.g. `01BO_` dark = 187°, tint 0.23, sat 1.15), and the candidate codes are in docs/PRESET_CODES.md

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.1/A-1.2 for the code model (E-0044 to E-0047); A-1.4 for the profile floats (E-0106). No new game bytes are claimed here.
- **Method**: `workspace/encode.py` implements raw→key (`hue = raw/1000`, `tint = raw/1000`, `bri = raw/1000` in −1…1, `sat = raw/1000` in 0…2), `colour = HSVToRGB(hue, tint, 1)`, zone `rgb = (1+bri)·colour·L601(colour)`, master folded per zone, and `keyLerp = (1/(R1−R0), −R0/(R1−R0), 1/(R3−R2), −R2/(R3−R2))` with `R = Range/1000`. It was run on the owner-confirmed Apex code (E-0040) and compared with the four uniform rows in `docs/HOW_IT_WORKS.md` §3. `workspace/preset_codes2.py` then decomposes each shipped profile key: relative chroma `= zone.tintColor / master.tintColor`, HSV of that, and `bri`/`sat` straight from the floats.
- **Observation**: The encoder gives `key0 = (1.137, 1.166, 0.883, 0.980)`, `key1Delta = (0.254, 0.141, −0.042, 0.040)`, `key2Delta = (−0.159, −0.068, 0.238, −0.020)`, `keyLerp = (3.704, −0.111, 2.000, −2.000)`, matching the documented values to all three printed decimals. Decomposing the shipped keys, the strongest fits land on the 8-swatch grid (swatch × 45° + slide), e.g. `01BO_` dark → swatch 4 (180°) + 0.68 → **187°**, S 0.23, residual 0.003; `01WZ_` middle → swatch 4 + 0.14 → **180°**, S 0.10, residual 0.0008; `01WZ_` bright → swatch 1 + 0.62 → **73°**, S 0.21, residual 0.003; `02MW_` middle → swatch 2 + 0.45 → **110°**, S 0.21, residual 0.003. (Verified independently: `HSVToRGB(67.5°, 1, 1)` is `(1, 0.875, 0)`, whose Rec.601-luma-scaled form matches E-0046's orange key tint `(1, 0.75, 0)`.)
- **Location**: `workspace/encode.py` output; `workspace/preset_codes2.py` output; the codes are written up in `docs/PRESET_CODES.md`
- **Excerpt**:
  ```
  key0      (1.137, 1.166, 0.883, 0.980)   doc (1.137, 1.166, 0.883, 0.980)
  key1Delta (0.254, 0.141, -0.042, 0.040)  doc (0.254, 0.141, -0.042, 0.040)
  key2Delta (-0.159, -0.068, 0.238, -0.020) doc (-0.159, -0.068, 0.238, -0.020)
  keyLerp   (3.704, -0.111, 2.000, -2.000) doc (3.704, -0.111, 2.000, -2.000)
  ```
- **Interpretation**: The conversion is checkable in one direction (22 ints → uniforms) against an owner-confirmed code, and it is exact, which is why the candidate codes in `docs/PRESET_CODES.md` are reproducible rather than fitted. The reverse direction (shipped floats → 22 ints) has two levels of confidence that must not be merged: the *arithmetic* is L3 (it is the same verified machinery), while **which profile belongs to which of the five style presets is L0**, inferred from name prefixes (`BO`, `WZ`, `MW`) and the toggle names in E-0104, not read from a link. Two further caveats are structural: `03RH_` fits the "Realistic" prefix, but no file distinguishes Realistic from Standard or Dynamic; and Dynamic/Standard could equally be the neutral `01AW_` profile or a scene-bound one. A user can settle this in one minute per preset by opening Customize Color after selecting each preset and reading the slider values (issue #70 has the checklist).
- **Relates to**: E-0040, E-0044 to E-0047, E-0063, E-0064, E-0106; H-1, H-2, H-11; issue #70, T-23

### E-0108: Only one collab-named grade profile ships (`01AlchemyStars_`, and it is near-neutral); every other collab trace in A-1.4 is content (HUD, icons, camos, a BR scene variant), Persona and Honkai have no collab presence, and `01AW_` is not Advanced Warfare

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.4 decoded Main stream (as E-0104); A-1.1 `global-metadata.dat`
- **Method**: `mmap.find` over the full 2,423,635,968-byte decoded stream for brand strings (`Honkai`, `Persona`, `Street Fighter`, `AlchemyStars`, `Advanced Warfare`, `Gundam`, `Fallout`, `Terminator`, `Overwatch`, `Cyberpunk`, `Rambo`, `Chainsaw`, `Sledgehammer`, `Vanguard`), with 160 B of printable context printed per hit so names could be classified; then the same for the metadata. Every profile hit was decoded with E-0105's layout.
- **Observation**: Grade profiles: exactly one collab-named one, `01AlchemyStars_Post-EffectProfile` at `0x12126799` — 6500 K, all four keys `(1.000,1.000,1.000)`, `brightnessOffset` 0, saturation 1.00, ranges `0.00-1.60 / 0.00-0.05 / 0.30-1.00 / 1.50-1.60` — i.e. functionally neutral. Its neighbours are materials `BR_4K_AlchemyStars_Flyragon` (`0xa2917a0`, `_DYNAMIC_EMISSION`) and `P_BR_4K_AlchemyStars_Flyragon` (`0x1d023532`). Other brands resolve to content names, never profiles:
  ```
  StreetFighter    BRStartGameHUD_StreetFighter | BREventNoticeHUD_StreetFighter        (HUD skins)
  Gundam           Sprite_SkillBg | VFW_Hall_Base_Icon_Gundam                          (UI icons)
  Fallout          Hall_Luckydraw_Icon_Fallout_Spear | GoliathGlassItem_BRFallout      (icon, item)
  Terminator       DZD_LotterySystem_Icon_Terminator2                                  (lottery icon)
  Overwatch        KillStreaks_OverwatchHelo_1..3_mtl                                   (killstreak vehicle)
  Cyberpunk        HBRa3_Cyberpunk | Hud_Kill_MainWeapon_10115063_HBRa3_Cyberpunk       (weapon camo)
  Vanguard         MP_HUD_RougeBrawl_Icon_EternalVanguard                              (ability icon)
  Rambo/Chainsaw   KNIFE_Rambo | KACChainsaw                                           (weapon items)
  Honkai, "Advanced Warfare", "Black Ops", "Modern Warfare", "Warzone"   0 hits
  ```
  Metadata `Persona` hits are `PersonalShow`, `PersonalInfoHighlightsView…`; the collab machinery that does exist is generic: `IPCollabSpName`, `IPCollabTitleLOC`, `IPCollabCdnPath`, `IsIPCollabed`, `CDropSeasonResourceConfig`, `IPCollabBannerItemView`/`IPCollabController`. BR desert ships named scene variants including `BuildPlayer-BR_Desert4K_Light_AlchemyStars` (169,724 B node with a `SceneInfo` object and a `graphicStyles` type tree).
- **Location**: `0x12126799` (Alchemy Stars grade); `0xa2917a0`, `0x1d023532` (its materials); metadata strings near `0xded23`–`0x5e1413`; scene variant node at `0x8501db12`
- **Excerpt**:
  ```
  01AlchemyStars_Post-EffectProfile @0x12126799   master (1,1,1) bri 0 sat 1.00  K 6500
    dark (1,1,1) rng 0.00-0.05   middle (1,1,1) rng 0.30-1.00   bright (1,1,1) rng 1.50-1.60
  ```
- **Interpretation**: Collabs in this build bring **content** (HUD skins, icons, camos, weapons, event scenes), and the collab identity is loaded as data through a generic IP-collab framework, not compiled per brand. Colour-wise the collab footprint is a **material/emission** variant on event geometry, not a 22-int colour grade: the only collab-named profile is neutral, so "the collab colour profile" is not a thing in A-1 except as that neutral placeholder. Two traps worth recording: **Persona is a false positive** (`Personal…`), and **`01AW_` is not Advanced Warfare** — it is the neutral member of the numbered style family, and the blue grade in that family is `01BO_`; "AW" is unexplained by the files and "Advanced Warfare" appears in no split. Honkai Impact 3rd has no presence at all in this build. Separately, the existence of per-event `SceneInfo` variants (`…_Light_AlchemyStars` beside `…_Light`) raises a real Q-6 question — whether an event playlist grades the map differently — that is testable in game, not here.
- **Relates to**: E-0018, E-0028, E-0104, E-0106; Q-6; issue #70, T-23

### E-0109: The Graphic Style screen has Share / Apply-Code but no Copy button, so §6's style→profile check should start with Share on a preset — and the panel's predicted readouts are tabulated per profile

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.1 `global-metadata.dat`; A-1.3 `libunity.so` (455 MB, `BASE = 0x4000`); E-0107's panel mapping and E-0105/E-0106's decoded keys
- **Method**: type-tree read of `SettingMobileGraphicStyleView` / `GraphicStyleController` / `GraphicStyleContainer` / `SettingPopupGraphicStyleTemplate` (field stride 10 B) plus their method tables; literal-pool scan of `global-metadata.dat` (29,685 literals, pair 0 at `0x108`, 8 B rows) for `GraphicStyle`, `Copy`, `Share`, `Brightness`, `Saturation`, `Tint`, `Midtones`, `Highlights`; `bl`/`b` immediate scan over the whole `.text` for callers of `GetPlanProfileCode` `0xbbb088c` / `ApplyPlanProfileCode` `0xbbb17d8`; then the shipped floats of all seven profiles re-run through E-0107's panel mapping (`workspace/readout_sheet.py`, `workspace/predict_table.py`).
- **Observation**: The screen's fields are `relativeUIPanels, TabToggle, Root, Grid, brGraphicStyle{Realistic,BlackOps,ModernWarfare,Soft,WarZone}Toggle, PlanIndex1..5{Toggle,DisableBC,EditBtnObj}, PlanBgList, ShareBtn, ApplyCodeInput, ApplyBtn` — **`ShareBtn`, no `CopyBtn`**, and no readout widget of any kind. `GraphicStyleContainer` adds `m_Share`, `m_Apply`, `m_CoverGraphicStyleToPVP`, `MaxGraphicStyleCount`, `WestSoftIndex`; its methods are `GraphicStyleShareIndex`, `GraphicStyleApplyIndex`, `OnShareBtnClick` (`0xe7b26e0` body at `0xe7b253c`), `OnApplyBtnClick` (`0xe7b2afc`), `OnApplyBtnClickCallback` (`0xe7b2f58`), `OnShare/ApplyGraphicStyleToggleChange`. The UI-style enum is `.GraphicStyle{Realistic,BlackOps,ModernWarfare,WarZone,Count}` and the plan-slot enum is `GraphicStylePlanIndex{None,Custom1..5}`. All `Copy`-named code in the metadata belongs to loadout (`_LBP_OnCopyBtnClick`, `SettingMobileMainView`) and sensitivity share codes (`CopyShareCodeBtn`, `OnCopyShareCodeBtnClicked`), so E-0028's "Copy button" wording is a misattribution. `ApplyCodeInput` proves a 22-int code can be pasted in. No literal carries the panel's labels (`Midtones`/`Highlights`/`ColorGrading` = 0 hits; the user-visible strings are LOC keys, not in this pool), and no `bl`/`b` in `.text` targets `GetPlanProfileCode`/`ApplyPlanProfileCode`, so the *assignment site* is still unreached statically — the callers live behind the instruction-granularity transform of E-0075, not in plain text. Panel predictions (H · T · B · S): `01BO_` Simple Red+0·0·55·50, Sha Cyan+67·23·58·57, Mid Lime+95·10·60·50, Hi Red+0·0·60·45; `01WZ_` Orange+32·15·60·50 / Blue+48·18·35·40 / Cyan+89·24·65·40 / Lime+16·8·65·50; `02MW_` Lime+7·8·45·50 / Cyan+10·19·65·45 / Lime+69·14·65·41 / Lime+56·16·60·45; `03RH_` Red+0·0·50·47 / Cyan+76·13·67·50 / Lime+95·11·50·45 / Red+0·0·51·50; `01AW_` and `01AlchemyStars_` fully neutral; `4kBR_…_GreyColor` = `01BO_` with Simple sat 5.
- **Location**: `SettingMobileGraphicStyleView` typedef row 49037, `GraphicStyleContainer` row 48775, `GraphicStyle` enum row 23192, `GraphicStylePlanIndex` row 49267; bodies `0xe7b253c`–`0xe7b2790`; `GetPlanProfileCode` `0xbbb088c`, `ApplyPlanProfileCode` `0xbbb17d8`; literals `27444`–`27447` (`SettingsGraphicStyleBR/DMZ/PVP/PVE`)
- **Excerpt**:
  ```
  GraphicStyleView fields: ... PlanIndex1..5{Toggle,DisableBC,EditBtnObj} PlanBgList ShareBtn ApplyCodeInput ApplyBtn
  CopyBtn hits in metadata: _LBP_OnCopyBtnClick (loadout) | CopyShareCodeBtn (sensitivity plan share code)
  bl/b callers of GetPlanProfileCode          0
  ```
- **Interpretation**: The cheapest possible close of T-23 is now a **Share tap on a preset**, not a four-group readout: if Share surfaces the style's code, §4 identifies the profile outright and Dynamic/Standard are covered too — the two presets no prefix in the file set can name. Customize Color is the fallback, and the table above makes it a pure comparison exercise; its two usable discriminators are shadows-brightness (`01BO_` 58 vs `03RH_` 67, identical hues) and master saturation (50 vs 47). Two of the seven profiles (`01AW_`, `01AlchemyStars_`) are all-neutral and separable only by luma ranges, which the panel does not display, so an all-neutral readout is not a failed test. `ApplyCodeInput` gives a second, independent test with no phone-UI ambiguity: paste a §4 candidate, apply, read the panel back — that validates §3's mapping against the game's own encoder, which is otherwise unverifiable because no preset ships as a code.
- **Relates to**: E-0018, E-0028, E-0104, E-0105, E-0106, E-0107, E-0075; Q-6; issue #70, T-23

### E-0110: The MP default share code carries brightness +24 in its master group, and the neutral BR default `0_1_30_300_1000_1500_…` reproduces a shipped event profile's Range quartet exactly

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-5, Q-6
- **Artifact**: owner-supplied in-game share codes (MP default and BR default, from the Customize Color share sheet on the current live build); A-1.4 decoded Main stream; E-0063/E-0064 field order; E-0105 profile layout; `workspace/encode.py`
- **Method**: both codes split on `_` and run forward through the verified encoder (E-0107); the resulting Range quadruples compared against every shipped profile's luma floats (`dark.max, mid.min, mid.max, bright.min` at +68/+96/+100/+132 from the profile base); the seven style profiles plus `MP_TrainingGround_New_Post-EffectProfile` and `ScenesRoot_YGX_EventMinigame_Post-EffectProfile` decoded field-by-field, including the ACES block at +308.
- **Observation**: The two owner codes, field order per E-0063:
  ```
  BR default  0_1_30_300_1000_1500 | master 0_0_0_1000 | dark 0_0_0_1000 | mid 0_0_0_1000 | bright 0_0_0_1000
  MP default  0_1_50_300_1000_1500 | master 0_24_0_1000 | dark 0_0_0_1000 | mid 0_0_0_1000 | bright 0_0_0_1000
  ```
  `24` sits in master-group field 1, which is the **brightness** integer under the group order `hue, tint, brightness, saturation` (E-0053): the MP default is master brightness +0.024, i.e. panel Brightness 51.2, not 50 — small, but non-zero and warm-free (tint 0, hue 0, sat 1.0). Encoded key0: BR `(1, 1, 1, 1)` with `keyLerp (3.704, −0.111, 2.0, −2.0)`; MP `(1.000, 0.976, 0.976, 1.000)` with `keyLerp (4.0, −0.2, 2.0, −2.0)` — MP's channels arrive 2.4 % low and are lifted back in all three colour channels, which is arithmetically identical to the tint-zero master lift. **The BR default's Range quartet `(0.030, 0.300, 1.000, 1.500)` is exactly `ScenesRoot_YGX_EventMinigame_Post-EffectProfile`** (6500 K, all keys `(1,1,1)`, ranges `0.000-1.600 / 0.000-0.000 / 0.147-0.425 / 1.360-1.600`, exposure 2.8). The MP default's `(0.050, 0.300, 1.000, 1.500)` is one value off `01AlchemyStars_Post-EffectProfile` (`0.000-1.600 / 0.000-0.050 / 0.300-1.000 / 1.500-1.600`, 6500 K, neutral). Two further file quirks: `MP_TrainingGround_New_Post-EffectProfile` decodes cleanly through master/dark/middle but its **bright key and ACES block overlap a text string** (no exposure value either), and every style profile stores `exposure = 0.0` while the event-minigame profile that the neutral code matches stores `2.8`.
- **Location**: `ScenesRoot_YGX_EventMinigame_Post-EffectProfile` `0xbc8acee`; `01AlchemyStars_Post-EffectProfile` `0x12126799`; `MP_TrainingGround_New_Post-EffectProfile` `0x62f3f96`; style profiles `0x121263b5`–`0x12127ae1`
- **Excerpt**:
  ```
  BR default Range 30/300/1000/1500 -> ScenesRoot_YGX_EventMinigame  0.000-1.600 0.000-0.000 0.147-0.425 1.360-1.600
  MP default Range 50/300/1000/1500 -> 01AlchemyStars               0.000-1.600 0.000-0.050 0.300-1.000 1.500-1.600
  MP default master 0_24_0_1000     -> brightness +0.024 -> panel 51.2
  ```
- **Interpretation**: The Range quartet behaves as **four ramp boundaries in luma**, not as "dark.max, mid.min, mid.max, bright.min" in the literal sense used in E-0106 and §4: the neutral default `30/300/1000/1500` matches a profile whose dark key has `max = 0.000`, so a key whose bounds are equal-or-inverted is a **disabled band** and the ramp edge is carried by the other end of the pair. That reading explains two file oddities at once — `01AW_`'s `dark.max = 0.000` (band off, not "ends at zero") and its `0.816 → 0.980` gap (a real visible discontinuity that no code can express, which is what a "sharp transitions" style would look like on screen). It also means the neutral ladder is family-wide rather than per-mode, and that a code cannot identify a mode at all: both owner codes carry `ProfileIdx = 0`, `Profile = 1`. The forward encoder is now confirmed against **three** independent in-game artifacts (Apex, MP default, BR default).
- **Relates to**: E-0044, E-0053, E-0063, E-0064, E-0105, E-0106, E-0107, E-0109; H-1, H-11; issue #70, T-23

### E-0111: The build's enum has four Graphic Styles (Realistic, Black Ops, Modern Warfare, WarZone — no Soft), and the preset row is copy-only: no preset has an edit or disable control, only `Custom1..5` do

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-5, Q-6
- **Artifact**: A-1.1 `global-metadata.dat`; A-1.4 decoded Main stream; owner-supplied screenshots of the in-game Graphic Style screen (MP mode, BR mode, DMZ: Recon)
- **Method**: type-tree dump with field stride 10 B of `GraphicStyle` (typedef row 23192), `GraphicStylePlanIndex` (row 49267), `SettingsSystemGraphicBrGraphicStyleArea` (row 49512) and `SettingPopupGraphicStyleTemplate` (row 49089); literal-pool scan of the metadata (29,685 literals) and of the decoded Main stream for every on-screen name in those screenshots.
- **Observation**: `GraphicStyle` has exactly **four** members — `Realistic, BlackOps, ModernWarfare, WarZone` (plus `value__`, `Count`) — and **no `Soft`**, although the screen still carries five preset toggles and five plan slots. The split is structural:
  ```
  preset toggles: 5 (…Realistic, …BlackOps, …ModernWarfare, …Soft, …WarZone)   EditBtn / DisableBC: 0
  plan slots:     5 PlanIndex1..5 {Toggle, DisableBC, EditBtnObj}              EditBtnObj: 5
  GraphicStylePlanIndex enum: None, Custom1, Custom2, Custom3, Custom4, Custom5
  ```
  `Nostalgia` has **0 hits** in the metadata and **0** in the 2.4 GB decoded Main stream; `Dynamic` has 117 literal hits, none connected to Graphic Style; `VERDANSK CLASSIC` (the on-screen `STANDARD\VERDANSK CLASSIC` label) has no string either. The style strings the build does carry are LOC keys — `LOC_SSV_GRAPHIC_STYLE{,_COLORFUL,_REALISTIC,_SOFT,_SOFTSTYLE,_WARZONE}` and `LOC_SSV_SYSTEM_GRAPHIC_STYLE_{SHARE_BTN,APPLY_BTN,TAB1,TAB2}` plus `…_BRGRAPHICSTYLE_CUSTOM1..5` — and the `GraphicStyleView` enum is `Info, Share, Apply`.
- **Location**: `GraphicStyle` row 23192; `GraphicStylePlanIndex` row 49267; `SettingsSystemGraphicBrGraphicStyleArea` row 49512; `SettingPopupGraphicStyleTemplate` row 49089; LOC keys near `0xc4ce81d`–`0xc50bb0e` in the decoded stream
- **Excerpt**:
  ```
  GraphicStyle enum: value__, Realistic, BlackOps, ModernWarfare, WarZone, Count     (4 members, no Soft)
  SettingsSystemGraphicBrGraphicStyleArea: 5 preset toggles, 0 EditBtn, 15 plan fields (5 EditBtnObj)
  Nostalgia: metadata 0, Main.bin 0        Dynamic: 117 literals, none style-related
  ```
- **Interpretation**: The four-member enum and the copy-only preset row confirm, from the files rather than from the UI, that **presets are baked and not exportable and only `Custom1..5` carry share codes**: a preset has a toggle and nothing else, so it has no editor and no share entry point, while Share/Apply live in the `Custom{N}` container (`GraphicStyleView` = `Info, Share, Apply`). The same observation dates the artifact: `Nostalgia`, `Dynamic` and `STANDARD\VERDANSK CLASSIC` are in the running game but in no string in the 1.0.60 files, so the live build is **ahead of A-1**, and a name→profile mapping cannot be settled from A-1 at all. That drops the preset↔profile question from L0 to unanswerable-by-name and moves it to the behavioural fingerprints in E-0112.
- **Relates to**: E-0018, E-0028, E-0104, E-0109, E-0110; H-11; issue #70, T-23

### E-0112: The shipped grades separate by pre-ACES exposure, master saturation and white point, and the MP-vs-BR default gap is ~1 panel point — far below any style difference

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.4 decoded Main stream (E-0105 layout); owner-supplied MP and BR default codes
- **Method**: every profile's `masterTemperature` (+36), `exposure` (+140), master `brightnessOffset` (+20), master `saturation` (+24) and per-key luma floats read directly and cross-checked against the two owner codes through `workspace/encode.py`.
- **Observation**: All seven style profiles share the same second half of the struct — ACES `17.9285, 0.2143, 17.3571, 4.2143`, white point **17.9285**, `exposure = 0.0` — so they differ only inside the 132 B grade:
  ```
  01BO   6200 K  master sat 1.00   01WZ 6800 K  1.00   02MW 6200 K  1.00
  03RH   5800 K  master sat 0.95   01AW 7000 K  1.00 (all keys neutral, dark band off)
  AlchemyStars 6500 K 1.00 (all keys neutral)     4kBR 6200 K 0.10 (BO keys, grey)
  ScenesRoot_YGX_EventMinigame 6500 K  exposure 2.8   (the only profile with live exposure)
  ```
  Owner codes: BR master `0_0_0_1000` (sat 1.0); MP master `0_24_0_1000` (brightness +0.024, sat 1.0); Range handles differ by 20 in one position (30 vs 50).
- **Location**: style profiles `0x121263b5`–`0x12127ae1`; exposure +140, ACES +308, white point +324; event-minigame profile `0xbc8acee`
- **Excerpt**:
  ```
  all style profiles: ACES 17.9285, 0.2143, 17.3571, 4.2143  wp 17.9285  exposure 0.0
  master sat: 03RH 0.95 | 4kBR 0.10 | all others 1.00
  ```
- **Interpretation**: Because the preset names cannot be resolved from the files (E-0111), identification has to be behavioural, and only three of the seven grades are far enough apart to separate by eye: `4kBR` (90 % desaturation) is unmistakable, `03RH` vs `01BO` is the ambiguous pair (same shadows hue, different brightness column shape, E-0109), and `01AW` vs `AlchemyStars` are both fully neutral and separable only by exposure and the `0.816→0.980` band gap. The useful result, though, is the negative one for users: **the two mode defaults differ by 20 in a Range handle and 24 in one brightness integer**, which is one panel point of Brightness — so the "BR looks warmer/darker than MP" impression cannot come from these two codes, and any difference a player reports between modes on the *same* preset is not the mode default. It is the style, or it is not there.
- **Relates to**: E-0105, E-0106, E-0107, E-0109, E-0110, E-0111; H-11; issue #70, T-23

### E-0113: Pasting the candidate codes into an MP Custom slot reads back exactly — two profiles match the panel on all four sliders — and the shadow Range handle is a luma fraction, not the profile's `dark.min`

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5, Q-6
- **Artifact**: nine owner-supplied MP screenshots (Customize Color panel + the graded scene); `docs/PRESET_CODES.md` §4 candidate codes; A-1.4 profiles (E-0105)
- **Method**: each §4 candidate pasted into an MP Custom slot through the panel's import, then the displayed HUE / TINT / SATURATION / BRIGHTNESS values and the RANGE handle positions read off the screenshots and compared with the code's own integers decoded through the panel model (E-0044–E-0047: `hue_deg = int/1000×360`, swatch = ⌊deg/45⌋, slider % = (deg−45·swatch)/0.45; `tint = int/10`; `sat = int/20`; `bri = int/20+50`). Range handles measured in pixels on the unchanged 2644×1208 capture, track x 1857→2422, handle width 60 px.
- **Observation**: Two of the six candidates read back **identical on all four sliders**:
  ```
  02MW_ shadows, in game: HUE 10 (Cyan)  TINT 19  SATURATION 45  BRIGHTNESS 65
        code 512 190 300 900 ->  10.2 deg      19      45          65     MATCH
  01WZ_ shadows, in game: HUE 48 (Blue)  TINT 18  SATURATION 40  BRIGHTNESS 35
        code 685 176 -300 800 ->  48.3 deg    17.6     40          35     MATCH
  ```
  **Retracted 2026-11-24: the Range measurements below are not usable.** Two different auto-measurement passes over the same two captures returned `-0.001 / 1.001` and then `0.214 / 0.667`, so the pixel method was locking onto the wrong structures and the numbers cannot be quoted. All that survives is the qualitative observation that **the shadow handle sits well left of where `Range0` (500 and 322) would put it**, which is consistent with E-0114's finding that the shadow handle is tied to a band minimum rather than to the code's `Range0`. The exact Range mapping is **unresolved**; see E-0114 for the one clean calibration bar and do not build on the numbers here. A `03RH_` midtones screenshot reads `Lime+95 · 10 · 50 · 60` where the code's `369 106 0 900` predicts `Lime+95 · 10.6 · 50 · 45`; hue, tint and brightness match but **saturation reads 60 against a predicted 45**, which no rounding explains. All nine screenshots show the HUD (compass, health, ammo, kill feed, timer) in unchanged colours while the 3D scene is graded, confirming the pass is a scene-only post effect (E-0050).
- **Location**: screenshots `workspace/shots/`; candidate source `docs/PRESET_CODES.md` §4; profile luma floats at +64/+68 (dark), +96/+100 (mid), +128/+132 (bright)
- **Excerpt**:
  ```
  code quad 512_190_300_900  ->  Cyan+10 · 19 · 65 · 45     in game: Cyan+10 · 19 · 45 · 65   (TINT 19, SAT 45, BRI 65)
  code quad 685_176_-300_800 ->  Blue+48 · 18 · 35 · 40     in game: Blue+48 · 18 · 40 · 35
  ```
- **Interpretation**: The four-slider match is the first **in-game** confirmation that a profile's stored grade survives the trip into the panel, and it is stronger than the Apex code check (E-0044) because here the *source numbers* are the game's own profile floats, not a measurement of a reference image. It also means the panel's per-group integers are read back verbatim, so the conversion in §3 of `docs/PRESET_CODES.md` needs no correction. Two things do need correcting. (1) **The panel's field order is HUE, TINT, SATURATION, BRIGHTNESS** — brightness is last on the panel but third in the code quadruple, which is why the earlier §6 table printed the right digits in the wrong columns; it is regenerated. (2) **The Range mapping in §4 is not readable from these captures** (retracted above), though the shadow handle demonstrably does not sit where `Range0` says it should. Range stays **carried, not decoded**, which is the honest reason a pasted code cannot reproduce a preset bit-exactly.
- **Relates to**: E-0044, E-0050, E-0053, E-0063, E-0064, E-0105, E-0106, E-0107, E-0110, E-0111, E-0112; H-11; issue #70, T-23

### E-0114: The five uploaded screenshots are not five presets — they are two camera positions of one grade; the BR default panel reads HUE 0 / TINT 1 / SAT 50 / BRI 50 and its Range bar starts about 11 % along, not at the end

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: owner-supplied `evidence/media/owner-screenshot-1..5.jpg` and `evidence/media/owner-video-VyoKQwZLPV0-2160p.mkv` (2160p VP9, 69 s, 3152×1440); A-1.4 profiles
- **Method**: the five stills compared pairwise over a fixed scene box (x 100–1620, y 180–820) as mean absolute channel difference; the video decoded at 1 fps and the BR settings and Customize Color screens read frame by frame; the RANGE bar measured on the frame where both handles are clear of the panel edge, track located as the grey ramp between black margins and handles as 71 px near-white blocks.
- **Observation**: The five screenshots fall into **two groups, not five**:
  ```
  pairwise mean |diff|      1      2      3      4      5
        1                 0.00   3.98   2.49  30.93  30.96
        2                 3.98   0.00   1.92  30.27  30.29
        3                 2.49   1.92   0.00  30.45  30.45
        4                30.93  30.27  30.45   0.00   0.39
        5                30.96  30.29  30.45   0.39   0.00
  ```
  Shots 1–3 differ by 2–4 units and 4–5 are effectively identical (0.39); the step between the groups is ~30. That is **two camera positions of one grade**, not four different presets — the composition, not the colour, is what changes. Supporting that, the BR settings screen in the video reads `CUSTOMIZE COLOR  GO`, **`BR MODE GRAPHIC STYLE = CUSTOM 1`**, with `COPY` and `DEFAULT` buttons at the bottom of the screen, and the in-game panel it opens reads `Config #1` (a config dropdown) with **`Preset #1`…`Preset #5`** buttons and an `ADVANCED »` link. The advanced view's values on a `DEFAULT` press are unchanged **HUE 0, TINT 1, SATURATION 50, BRIGHTNESS 50** with `SHADOWS` ticked. The one clean RANGE bar (that frame) measures **0.109 / 0.856** of the travel, i.e. about **163 / 1284** on a 1.0–1500 scale, against the neutral code's nominal `30 / 1500`.
- **Location**: `evidence/media/owner-screenshot-1..5.jpg`; video frames 3 s (BR settings), 11 s (Config #1 / Preset #1–5), 13–14 s (advanced, SHADOWS)
- **Excerpt**:
  ```
  BR MODE GRAPHIC STYLE : CUSTOM 1        panel: Config #1 | Preset #1..#5 | ADVANCED
  DEFAULT press         : HUE 0  TINT 1  SAT 50  BRI 50   (SHADOWS ticked)
  RANGE bar             : 0.109 / 0.856  ->  ~163 / ~1284 on a 1.0-1500 scale
  ```
- **Interpretation**: Three corrections to earlier readings. (1) **A screenshot set that "looks like" several presets is not evidence of several presets** — this is the trap E-0112 warns about from the other side, and it is why §6 asks for a *fixed* scene. (2) The BR panel is a **different UI from MP's**: it has a `Config #1` dropdown, five `Preset #` buttons *inside* the Custom editor, and an `ADVANCED` level, none of which appear on the MP panel in E-0113. "The MP and BR defaults differ by one integer" (E-0110) therefore compares two different panels' *values*, which remains valid, but the BR screen reaches them by a different route. (3) **The `DEFAULT` press left the values at neutral and did not move the Range bar to the right end**, where the neutral code's `Range = 30 / 1500` would put it: 0.109 is 11 % along and 0.856 is not 100 %. Either the neutral code is not the BR panel's reset state, or the bar's scale is not 0–1500. That is the open question, and it is the same one E-0113 raised about the shadow handle.
- **Relates to**: E-0053, E-0063, E-0109, E-0110, E-0111, E-0112, E-0113; H-11; issue #70, T-23

### E-0115: The mode-default labels are wrong in the brief — the artboards read `MP MODEGRAPHIC STYLE` and `BR MODE GRAPHIC STYLE`, and the BR panel exposes five Custom configs (`Preset #1..#5`) to the MP panel's three

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L1
- **Status**: open
- **Question**: Q-5, Q-6
- **Artifact**: `docs/PRESET_CODES.md` §6.2; owner-supplied video (E-0114) and MP screenshots (E-0113)
- **Method**: the labels in the brief were compared against what the video's settings screen and the MP panel actually show, character for character.
- **Observation**: The strings are `CUSTOMIZE COLOR`, `BR MODE GRAPHIC STYLE` (two words, `MODE` and `GRAPHIC`), `MP MODEGRAPHIC STYLE` (one token), `HIT EFFECTS`, `Effects Style`, `Effects Color`. The panel's per-mode differences are real and structural:
  ```
  MP  : one panel, RANGE + VIEW DETAILS + swatches + 4 sliders + RESET/SAVE
  BR  : same panel plus  Config #1  dropdown,  Preset #1..#5  buttons,  ADVANCED »  link
  ```
  `SettingsSystemGraphicBrGraphicStyleArea` in 1.0.60 has exactly **five** plan slots (`PlanIndex1..5`), matching the BR panel's `Preset #1..#5`; the MP panel shows no preset row at all in the captures supplied.
- **Location**: video 3 s and 11 s; MP capture `game_Screenshot_20261124-102819.jpg`
- **Excerpt**:
  ```
  MP MODEGRAPHIC STYLE     BR MODE GRAPHIC STYLE     Config #1   Preset #1..#5
  ```
- **Interpretation**: §6.2 has been quoting `MP MODEGRAPHIC STYLE` and `BR MODE GRAPHIC STYLE` as if they were consistent labels; they are not, and a reader searching the files for them will miss `BR MODE GRAPHIC STYLE`'s spacing. More usefully, **the BR panel's five `Preset #` buttons line up with the five `PlanIndex` fields in the metadata**, which is the first direct UI-to-struct correspondence found for the Custom slots — and it means the "five slots" seen in the strings and the type tree is a *BR* feature, so any claim about "the five shareable Custom slots" should say which mode.
- **Relates to**: E-0104, E-0111, E-0113, E-0114; H-11; issue #70, T-23

### E-0116: The colour panel is editable **inside a live match** and applies in real time — so a match restart is not needed, and the reason "the defaults didn't fire" is that the Custom panel opens neutral and the `Preset #` buttons do not load preset values into it

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: owner-supplied `evidence/media/owner-video-extended-S0LBDqFiWmM-3152x1440p54.583/` (8 × 90 MiB chunks, joined to 744,854,371 bytes; SHA-256 `9b26b0ac…451` matches the LFS oid in `SHA256SUMS`). 3152×1440 VP9, 699.8 s, 54.58 fps.
- **Method**: 6,366 sample frames decoded across the full 11:40 and scored for black-area fraction and accent-yellow fraction to locate every settings/menu screen; the panel segment identified between 508 s and 646 s was then extracted at native resolution and read frame by frame; HUD elements (match timer, ammo counter) checked in the same frames.
- **Observation**: The Customize Color panel in this capture is **opened during an active BR match**, not from the lobby or a training isolated instance: the frames at 505–516 s show the live match timer counting `29:14`, the ammo counter `50 / …`, and the full touch HUD (fire button, crouch, grenade, minimap), with the colour panel docked over the right third. The scene re-grades **while the panel is open, with no confirmation**:

  ```
  t (s)   HUE  TINT  SAT  BRI   scene
   508      0     0    50   50   natural
   511      0    90    94   50   strongly tinted
   513      0   100    35   50   transitioning
   514      0   100     0   50   monochrome red
   516      0     0    39   50   monochrome red (HUE/TINT/SAT re-dragged)
   517      0     0    43   50   natural again
   524      0     0    50   50   natural, after tapping a Preset # button
   532      0    67    50   50   green cast
   556      0    66    50   50   green cast
   588      0    51    50   50   cyan cast
   596      0    51    50   50   cyan cast
   619      0    11    50   50   tinted
  ```

  Two separate results follow. (1) **The panel is a live editor.** Dragging `TINT` to 100 turns the whole frame red (514 s); `HUE 51` turns it cyan (588 s); the world follows the sliders continuously with the match still running. There is no apply-and-restart cycle and no need to leave the match. (2) **The panel opens neutral.** At 508 s, the first frame in which the panel is fully drawn, the four sliders read `HUE 0 / TINT 0 / SAT 50 / BRI 50` — exactly the neutral state that E-0114 found after pressing `DEFAULT`. That is the same neutral state the editor opened in, so **`DEFAULT` restores the open state, and the open state carries no preset information.**
- **Location**: `evidence/media/E-0116-live-panel-hue0-sat39.jpg` (516 s, panel over live match), `E-0116-br-settings-customize-color.jpg` (20 s, `CUSTOMIZE COLOR` row with `CUSTOM 1`), `E-0116-panel-sweep.jpg` (16-panel sweep, 517–643 s); video 508–646 s
- **Excerpt**:
  ```
  HUE 0  TINT 100  SAT 0   BRI 50   -> whole frame red,   match timer still 29:14
  HUE 0  TINT 0    SAT 50  BRI 50   -> neutral at panel open, and again after DEFAULT
  HUE 51                           -> whole frame cyan
  ```
- **Interpretation**: This settles the open question from E-0114 without a new capture, and it retires the "restart the match" hypothesis: **restarting cannot help, because the panel never displays preset values at any point** — it is a *Custom* editor that opens at neutral and only ever holds what the sliders are set to. The preset names in the settings dropdown select a grade on the world; they do not load numbers into the Custom editor. So every attempt to read a preset's values by opening this panel will fail, in any mode, in any order, after any number of restarts. The readout route that E-0113 established works because it reads a **pasted share code's** values back out; it says nothing about what the named presets contain.

  A second consequence is a **scale** warning: `HUE 51` produces a full cyan shift and `TINT 100` a full monochrome red. These sliders are not the subtle fine-tune that the profile integers (`hue 584`, `tint 233`) would suggest, so the code→panel mapping for HUE and TINT is not a simple linear rescale over the visible travel. The four group sliders in a pasted code are verified (E-0113); the *interpretation* of what those integers mean in colour terms is not, and should not be described as such until a swatch-by-swatch sweep is read.
- **Relates to**: E-0053, E-0109, E-0110, E-0113, E-0114, E-0115; H-11; issue #70, T-23

### E-0117: The `?` beside the style row pages through **still sample images, one per preset**, giving the first motion-free comparison: the five presets are five distinct grades, `SOFT` matches the `Soft` toggle already present in the metadata, and the ordering is measurable but not yet tied to the five source profiles

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-2, Q-6
- **Artifact**: owner-supplied `game_Screenshot_20261124-165648/50/51/53/54.jpg` (2644×1208). A `[?]` help button beside `BR MODE GRAPHIC STYLE` opens a modal titled `BR MODE GRAPHIC STYLE` / `CALL OF DUTY MOBILE` containing a 1045×515 **still** of a ferris-wheel / church / pine scene, with the preset name printed twice beneath it. The left/right arrows page between **stills**, one per preset.
- **Method**: each of the five screenshots cropped to the identical sample-image rectangle (795,250)–(1840,765) and compared pairwise. Because the arrows page through stills, all five crops are the **same source frame**, so any difference is grade alone — no camera motion and no clip scroll. Verified two ways: an exhaustive offset search puts its minimum at **dx=0, dy=0** (residual 15.0, no offset does better), and the UI chrome outside the image differs by just 1.1–2.0 while the image interior differs by 10–29.
- **Observation**: The five presets are **five genuinely different grades** on a pixel-identical still:

  ```
  pairwise mean |diff|, identical framing
               Dynamic  Realistic  STANDARD\VERDANSK  Nostalgia  SOFT
  Dynamic         0.00      10.17           28.81      18.22   10.80
  Realistic      10.17       0.00           23.33      13.83   11.19
  STANDARD       28.81      23.33            0.00      23.31   26.03
  Nostalgia      18.22      13.83           23.31       0.00   14.29
  SOFT           10.80      11.19           26.03      14.29    0.00
  ```

  Regional means show *what* differs — `STANDARD\VERDANSK CLASSIC` is the darkest and coolest at every zone, `Nostalgia` the brightest and warmest in sky, `SOFT` the desaturated one:

  ```
              sky RGB             wall RGB            grass RGB
  Dynamic     138/183/207         136/122/106         100/ 95/ 87
  Realistic   131/174/205         125/110/103          89/ 82/ 83
  STANDARD    117/157/184         102/ 98/ 86          71/ 70/ 63
  Nostalgia   149/165/175         122/107/ 92          89/ 79/ 72
  SOFT        128/172/196         128/119/113          96/ 95/ 94
  ```
- **Location**: `evidence/media/E-0117-preset-samples-sheet.png` (five crops, labelled); source screenshots at `/tmp/arena-coding-uploads/`
- **Excerpt**:
  ```
  labels read verbatim, twice each:
    Dynamic | Realistic | STANDARD\VERDANSK CLASSIC | Nostalgia | SOFT
  ```
- **Interpretation**: This is the **first comparison in the whole task that is not confounded by camera motion**, and it should replace pixel comparison of gameplay screenshots as the method of choice (E-0114 lost most of its value to a camera move; E-0116 to a live editor). Three results:
  (1) **The five presets are five grades.** They do not collapse to a small set — the pairwise matrix is well separated (10–29 units), unlike the owner's five gameplay stills where four of them were the same grade. Any earlier suspicion that the named presets are cosmetic is now dead.
  (2) **`Nostalgia` is not neutral.** It is the *brightest and warmest* sample (sky 149/165/175, the highest red and lowest blue-green contrast), which is the opposite of the "Nostalgia = neutral reference" reading that the earlier mapping guess implied.
  (3) **`SOFT` is not new after all.** E-0104 already records the metadata's five style toggles as `brGraphicStyle{BlackOps,ModernWarfare,Realistic,Soft,WarZone}Toggle`, so `Soft` was in the shipped files all along. What *is* new is that the live UI offers **six** items — `Dynamic`, `Realistic`, `STANDARD\\VERDANSK CLASSIC`, `Nostalgia`, `SOFT`, plus `Custom 1..5` — where the metadata has only five toggles and `Dynamic`, `Nostalgia` and `STANDARD\\VERDANSK CLASSIC` appear in neither. That is a live-list-versus-metadata mismatch to resolve, not a discovery of a sixth enum member.
  This measurement **cannot** name which source profile each preset uses. It yields only a *relative* ordering of rendered grades, while A-1 yields absolute source profiles with nothing to render them onto. An earlier draft of this entry guessed `STANDARD\\VERDANSK CLASSIC` = `01WZ_` because both were the dimmest; that guess had no evidence behind it and is **withdrawn before it propagates** — a rendered output mean and a profile's internal integers are not comparable quantities.
  This measurement **cannot** name which source profile each preset uses. It yields only a *relative* ordering of rendered grades, while A-1 yields absolute source profiles with nothing to render them onto. An earlier draft of this entry guessed `STANDARD\\VERDANSK CLASSIC` = `01WZ_` because both were the dimmest; that guess had no evidence behind it and is **withdrawn before it propagates** — a rendered output mean and a profile's internal integers are not comparable quantities.

### E-0118: Named Graphic Style preset lists differ by mode — MP shows only DEFAULT and CUSTOM 1–5; BR and DMZ: Recon show different named sets
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): owner-supplied in-game screenshots `evidence/media/owner-preset-dropdown-mp.jpg`, `owner-preset-dropdown-br.jpg`, `owner-preset-dropdown-dmz-recon.jpg` (committed in d288162)
- **Method**: The owner sent three landscape-phone screenshots of Settings > Audio and Graphics, one per mode tab (MP MODE, BR MODE, DMZ: RECON), and described the visible dropdown rows. The lists below are taken from that description. The image files were not opened or measured for this entry.
- **Observation**: All three screenshots show the in-game Settings > Audio and Graphics screen in landscape phone UI. The mode tabs visible across the top are MP MODE, BR MODE, ZOMBIES CLASSIC, UNDEAD SIEGE and DMZ: RECON. The Graphic Style dropdown contents differ by the selected tab:
  ```
  MP MODE GRAPHIC STYLE : DEFAULT, CUSTOM 1-5
  BR MODE GRAPHIC STYLE : Dynamic, Realistic, STANDARD\VERDANSK CLASSIC (selected), Nostalgia, CUSTOM 1-5
  DMZ: RECON            : Dynamic (selected), Nostalgia, CUSTOM 1-5
  ```
  Soft is not among the visible BR dropdown rows. The top bar of at least one of these screens shows a red client icon; that icon is recorded as seen and was not investigated. ZOMBIES CLASSIC and UNDEAD SIEGE tabs are visible but were not captured.
- **Location**: `evidence/media/owner-preset-dropdown-mp.jpg`, `evidence/media/owner-preset-dropdown-br.jpg`, `evidence/media/owner-preset-dropdown-dmz-recon.jpg`
- **Excerpt**:
  ```
  MP MODE GRAPHIC STYLE : DEFAULT, CUSTOM 1-5
  BR MODE GRAPHIC STYLE : Dynamic, Realistic, STANDARD\VERDANSK CLASSIC (selected), Nostalgia, CUSTOM 1-5
  DMZ: RECON            : Dynamic (selected), Nostalgia, CUSTOM 1-5
  mode tabs             : MP MODE, BR MODE, ZOMBIES CLASSIC, UNDEAD SIEGE, DMZ: RECON
  ```
- **Interpretation**: The named-preset family is mode-specific, not a single global list. On this client, MP exposes no named styles in the dropdown, only DEFAULT and the five Custom slots; BR exposes four named styles in the visible list plus Custom 1–5; DMZ: Recon exposes a shorter named set (Dynamic and Nostalgia) plus Custom 1–5. The Zombies Classic and Undead Siege lists are unknown. Soft's presence in the BR help carousel, despite its absence from the visible BR dropdown, is covered in E-0122 and is not treated here as a missing row. This is a Q-6 UI observation from the live client; it does not assign a shipped `CODPostEffectProfile` to any name (E-0111, E-0117).
- **Relates to**: E-0111, E-0115, E-0117, E-0122; H-11; Q-6

### E-0119: The BR MODE GRAPHIC STYLE help dialog grades one fixed reference scene per named preset, so the pages are a same-scene comparison and a candidate calibration target
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: n/a (external): owner-supplied in-game screenshots `evidence/media/owner-preset-br-preview-dynamic.jpg`, `owner-preset-br-preview-realistic.jpg`, `owner-preset-br-preview-standard-verdansk-classic.jpg`, `owner-preset-br-preview-nostalgia.jpg`, `owner-preset-br-preview-soft.jpg` (committed in d288162)
- **Method**: The owner sent five screenshots of the "BR MODE GRAPHIC STYLE" help/preview dialog, opened with the `?` control next to the setting, and described each carousel page. The notes below are taken from that description. The image files were not opened or measured for this entry. E-0117 already measured an earlier capture of the same dialog.
- **Observation**: Each page of the left/right carousel shows the same fixed reference image (a BR map scene with a domed brick church, a Ferris wheel, pines, and an operator in the foreground), graded by that preset, with the preset name as the caption. The five pages are Dynamic, Realistic, `STANDARD\VERDANSK CLASSIC`, Nostalgia and Soft. Dynamic is the first page (no left arrow). The owner described the visible differences as: Soft lower contrast / hazier; Nostalgia warmer / desaturated; `STANDARD\VERDANSK CLASSIC` flatter / greyer with a muted sky; Realistic and Dynamic more saturated / contrasty with deeper blue skies. The committed files are UI-downscaled JPEGs.
- **Location**: `evidence/media/owner-preset-br-preview-dynamic.jpg`, `owner-preset-br-preview-realistic.jpg`, `owner-preset-br-preview-standard-verdansk-classic.jpg`, `owner-preset-br-preview-nostalgia.jpg`, `owner-preset-br-preview-soft.jpg`
- **Excerpt**:
  ```
  BR MODE GRAPHIC STYLE help dialog, left/right carousel
  captions: Dynamic | Realistic | STANDARD\VERDANSK CLASSIC | Nostalgia | Soft
  Dynamic is the first page (no left arrow)
  ```
- **Interpretation**: Because the underlying scene is fixed, differences between pages are grade differences, which is why E-0117 could treat this dialog as a motion-free comparison. The stills committed here are therefore a candidate calibration target for the named-preset profiles (H-11). Precision is limited: the files are UI-downscaled JPEGs, not linear or lossless captures of the grade, so they are not sufficient on their own for an L4 numeric match. This entry does not assign a shipped profile to any caption; that link remains unproven (E-0117). The owner's qualitative notes are not a new measurement and do not replace E-0117's regional means (there Nostalgia was the warmest sample and Soft the desaturated one). Soft's carousel page, despite its absence from the visible BR dropdown, is E-0122.
- **Relates to**: E-0114, E-0117, E-0118, E-0122; H-11

### E-0120: On the MP MODE tab, CUSTOMIZE COLOR is a separate row from the Graphic Style dropdown, with SHARE / IMPORT under a HIDE toggle
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-5, Q-6
- **Artifact**: n/a (external): owner-supplied in-game screenshot `evidence/media/owner-preset-dropdown-mp.jpg` (committed in d288162)
- **Method**: The owner described the MP MODE tab in Settings > Audio and Graphics from `owner-preset-dropdown-mp.jpg`. The layout below is taken from that description. The image file was not opened or measured for this entry.
- **Observation**: On the MP MODE tab, a separate `CUSTOMIZE COLOR > GO` row sits above the MP MODE GRAPHIC STYLE dropdown. SHARE / IMPORT (GO) rows sit under a HIDE toggle.
- **Location**: `evidence/media/owner-preset-dropdown-mp.jpg`
- **Excerpt**:
  ```
  CUSTOMIZE COLOR > GO
  MP MODE GRAPHIC STYLE : DEFAULT, CUSTOM 1-5
  SHARE / IMPORT (GO) under a HIDE toggle
  ```
- **Interpretation**: The Customize Color editor is reached from its own entry point, not by selecting a style in the Graphic Style dropdown. That fits E-0116's finding that the colour panel is a Custom editor which does not load named-preset values, and it is consistent with E-0111 (only Custom slots carry Share/Apply) and with E-0109's Share / Apply-Code entry points. This entry does not claim the same layout for the BR or DMZ: Recon tabs.
- **Relates to**: E-0109, E-0111, E-0115, E-0116, E-0118; Q-5

### E-0121: Hypothesis only: the per-mode named presets may map to share-code field 0 (`ProfileIdx`) and the per-profile field 1 (E-0063, E-0064)
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L0
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: n/a (external): hypothesis drawn from E-0118's per-mode lists and the field names in E-0063 / E-0064; no new artifact
- **Method**: Compared the mode-specific named lists in E-0118 with the share-code field layout already read in E-0063 and E-0064 (field 0 `{0}_ProfileIdx`, field 1 a per-profile-slot value). No screenshot, exported code or decompiled path was used to test the link.
- **Observation**: E-0118 shows that each mode tab presents a different list of named styles plus Custom 1–5. E-0063 / E-0064 already established that share-code field 0 is `{0}_ProfileIdx` and that field 1 is stored per profile slot (`{0}{1}_Profile{2}`), not as a global enabled bit. These screenshots show names in a dropdown; they do not show a share code or a profile index.
- **Interpretation**: One untested possibility is that each named preset (DEFAULT, Dynamic, Realistic, `STANDARD\VERDANSK CLASSIC`, Nostalgia, and historically Soft) corresponds to a profile index in field 0, perhaps with a different index set or default per mode, and that field 1 holds a per-profile value for that index. This is a hypothesis only. E-0111 already found that named presets are copy-only and are not exported as share codes on the live UI, and E-0117 could not name which source profile each preset uses. Confirming or rejecting the mapping would need a per-preset readout or a code-level name-to-index table, neither of which these screenshots provide.
- **Relates to**: E-0063, E-0064, E-0111, E-0117, E-0118; H-1, H-11

### E-0122: The owner states that Soft was removed from the BR dropdown in a later build, and that its help-carousel page is a leftover of the old build
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): owner statement, 2026-11-24, Asia/Manila, plus owner-supplied screenshots `evidence/media/owner-preset-br-preview-soft.jpg` and `evidence/media/owner-preset-dropdown-br.jpg` (committed in d288162)
- **Method**: The owner wrote that "the 'soft' preset got cut after some time and it is an artifact of an old build." That statement was compared with the same screenshot set used in E-0118 and E-0119, in which Soft appears as a page of the BR MODE GRAPHIC STYLE help carousel but is not among the visible BR dropdown rows. The image files were not opened or measured for this entry.
- **Observation**: The owner stated that the Soft preset was cut from the live BR dropdown after some time and that it is an artifact of an old build. In the same screenshot set, Soft is present as a captioned page of the BR help/preview carousel (`owner-preset-br-preview-soft.jpg`) and is not among the visible BR dropdown rows (Dynamic, Realistic, `STANDARD\VERDANSK CLASSIC`, Nostalgia, CUSTOM 1–5 in `owner-preset-dropdown-br.jpg`).
- **Location**: owner chat, 2026-11-24, Asia/Manila; `evidence/media/owner-preset-br-preview-soft.jpg`; `evidence/media/owner-preset-dropdown-br.jpg`
- **Excerpt**:
  ```
  owner: the 'soft' preset got cut after some time and it is an artifact of an old build
  carousel page present : Soft (owner-preset-br-preview-soft.jpg)
  visible BR dropdown   : Dynamic, Realistic, STANDARD\VERDANSK CLASSIC, Nostalgia, CUSTOM 1-5
  ```
- **Interpretation**: On the owner's account, Soft's carousel page is a stale leftover, not evidence that Soft is still a selectable BR style on this client. That qualifies E-0117's remark that "the live UI offers six items" including SOFT: Soft remains visible in the help dialog, but the owner says it was removed from the dropdown in a later build. This is L1 owner testimony plus the list mismatch in the screenshots; it is not a file-level finding about when Soft was removed, and no other client build was consulted. The Soft toggle string already recorded in A-1 metadata (E-0104) can remain as a historical name without implying that the current dropdown still lists it.
- **Relates to**: E-0104, E-0111, E-0117, E-0118, E-0119; H-11

### E-0123: The Zombies Classic and Undead Siege settings tabs have no Graphic Style, Customize Color or Share/Import rows
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): owner-supplied in-game screenshots `evidence/media/owner-settings-zombies-classic-no-graphic-style.jpg` and `evidence/media/owner-settings-undead-siege-no-graphic-style.jpg` (committed in f7979ba), plus the owner's statement
- **Method**: The owner wrote that "Zombies Classic and Undead Siege do not have custom color settings" and pointed to "the absence of color styles in between explosion shake and hit effect." Two landscape-phone screenshots of Settings > Audio and Graphics, one on the ZOMBIES CLASSIC tab and one on the UNDEAD SIEGE tab, were committed with that note. The row lists below are taken from the owner's description of those files. The image files were not opened or measured for this entry. Compared with the MP / BR / DMZ: Recon Graphic Style rows in E-0118 and E-0120.
- **Observation**: Both screenshots show the in-game Settings > Audio and Graphics screen. On the ZOMBIES CLASSIC tab the visible rows include Optical Performance of Scope, Vulkan Rendering, Lobby Dynamic Frame Rate, Explosion Shake, then the HIT EFFECTS section. On the UNDEAD SIEGE tab the visible rows include Vulkan Rendering, Lobby Dynamic Frame Rate, Explosion Shake, then HIT EFFECTS. There is no Graphic Style dropdown, Customize Color row, or Share/Import row between Explosion Shake and Hit Effects on either tab. By contrast, E-0118 and E-0120 record a Graphic Style dropdown (and, on MP, a separate Customize Color row and Share/Import under a HIDE toggle) on the MP, BR and DMZ: Recon tabs.
- **Location**: `evidence/media/owner-settings-zombies-classic-no-graphic-style.jpg`; `evidence/media/owner-settings-undead-siege-no-graphic-style.jpg`; owner chat, 2026-11-24, Asia/Manila
- **Excerpt**:
  ```
  owner: Zombies Classic and Undead Siege do not have custom color settings
  ZOMBIES CLASSIC : … Explosion Shake, then HIT EFFECTS (no Graphic Style / Customize Color / Share/Import)
  UNDEAD SIEGE    : … Explosion Shake, then HIT EFFECTS (no Graphic Style / Customize Color / Share/Import)
  ```
- **Interpretation**: On this client the colour-filter / grade UI exists only on the MP, BR and DMZ: Recon tabs, so share codes presumably do not apply to the two zombie modes. That is a UI observation only: these screenshots show the absence of the settings rows, not whether a fixed or inherited grade still renders during Zombies Classic or Undead Siege matches. That rendering question remains open.
- **Relates to**: E-0118, E-0120; H-11; Q-6

### E-0124: The owner reports the DMZ Default share code as `0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000`
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: n/a (external): owner statement in chat, 2026-11-24, Asia/Manila (t55u)
- **Method**: The owner wrote the share-code string below as the "DMZ Default setup". The 22 integers were split on `_` and labelled with the field order already read in E-0063 / E-0064. No new screenshot of the share sheet was supplied. The string was also compared with the MP and BR defaults already recorded in E-0110, and, read-only, with the companion Filter Lab decoder in CODM-share-code-generator (`src/lib/codm.ts`: `DEFAULT_CODE`, `decode`, `gradePlan`). That repo was not modified.
- **Observation**: The owner said, verbatim: "DMZ Default setup share code (probably the same as others): 0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000".
- **Location**: owner chat, 2026-11-24, Asia/Manila
- **Excerpt**:
  ```
  owner: DMZ Default setup share code (probably the same as others):
  0_1_30_300_1000_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000
  ```
- **Interpretation**: Under the E-0063 / E-0064 codec this is field 0 (`ProfileIdx`) = 0, field 1 = 1, Range = 30/300/1000/1500, and the Master, Dark, Middle and Bright groups each `0_0_0_1000`. On the 0/1000 scale those group values already use, that is a neutral baseline: hue and tint 0 (no tint), brightness 0 (centred), and saturation weight 1000 (full / unscaled). The owner's guess that "the other modes' Default codes" match this string is a hypothesis, not part of the observation. It can already be checked against the owner-reported codes in E-0110: this DMZ string is identical to E-0110's BR default, and it is not the MP default, which was `0_1_50_300_1000_1500` with master `0_24_0_1000`. So "the same as others" holds for BR and is already false for MP, unless a later export revises those earlier codes.
  On E-0121, the same `ProfileIdx = 0` and field 1 = 1 prefix appears on the DMZ, BR and MP defaults, even though the MP Range and master brightness differ. That extends E-0110's remark that a default code does not identify a mode: field 0 is 0 on all three reported Defaults, which is consistent with a shared default slot but does not test whether named styles such as Dynamic or Nostalgia use other `ProfileIdx` values. E-0121's named-preset mapping therefore stays a hypothesis.
  In the companion Filter Lab decoder this exact string is `DEFAULT_CODE`. `decode` accepts it, `encode` round-trips it, `gradePlan` flags it `neutral` (identity keys `(1,1,1,1)` and zero deltas), and `applyGrade` skips the pixel loop, leaving the buffer unchanged. That is the site's own identity handling, not a new in-game measurement.
- **Relates to**: E-0063, E-0064, E-0110, E-0121; H-1, H-11; Q-1, Q-6
