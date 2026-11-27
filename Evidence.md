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
| A-1.9 | `assets/bin/Data/Managed/Metadata/global-metadata.dat` (in A-1.1) | 1.0.60 | A-1.1 | `4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4` | 2026-11-26 | 63,951,972 bytes, IL2CPP v23; extracted in `workspace/` only (row added for entries E-0203 onward) |
| A-1.10 | `lib/arm64-v8a/libunity.so` (in A-1.2) | 1.0.60 | A-1.2 | `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9` | 2026-11-26 | 274,610,392 bytes; extracted in `workspace/` only |
| A-2 | `Call+of+Duty®_+Mobile+-+Garena_1.6.59_APKPure.xapk` (APKPure XAPK, 2,392,662,682 bytes) | Garena SEA edition `com.garena.game.codm` 1.6.59, versionCode 28100, min SDK 23, target SDK 36, arm64-v8a only | [APKPure](https://apkpure.com/search?q=com.garena.game.codm); a copy came from the owner | `d734e3d5dc9bf1c640fe520e433653ba1bb916c82950222ba8d6eb25f6fa521f` | 2026-11-23 | Secondary, for comparison with A-1 only. Splits: `com.garena.game.codm.apk`, `config.arm64_v8a.apk`, and the same five asset packs as A-1 (Main, Patch1, Config, AudioLQ, Video). Split hashes not yet recorded. |
| A-2.1 | `com.garena.game.codm.apk` (in A-2) | 1.6.59 | A-2 | `6c819169a2ca9cd01c23285fe52945f93d92abaedb1f7926da68290b150e886c` | 2026-11-23 | 90,281,941 bytes; base APK (holds `global-metadata.dat`) |
| A-2.2 | `config.arm64_v8a.apk` (in A-2) | 1.6.59 | A-2 | `23766431e05e11d5bb8377b2a888804b6df58af01364988705fe7c40001af4f2` | 2026-11-23 | 117,985,207 bytes; native libraries (`libunity.so` 259,122,456 bytes) |
| A-2.3 | `AssetPackMain.apk` (in A-2) | 1.6.59 | A-2 | `a2a8637c73dd9a4362f450801b2c6331e62a23dc2f924c4f9a0b2633eba46f73` | 2026-11-26 | 1,029,513,908 bytes; Main asset pack; chunked in `apk/A-2/` |
| A-2.4 | `AssetPackPatch1.apk` (in A-2) | 1.6.59 | A-2 | `6fcb391d74a3178271fd5393b719c467c1df46b424a7a24db90d4a6bb26e8798` | 2026-11-26 | 854,164,183 bytes; Patch1 asset pack; chunked in `apk/A-2/` |
| A-2.5 | `AssetPackConfig.apk` (in A-2) | 1.6.59 | A-2 | `01851d6fa6ad0196793f61a4494e682ea8f16d60cb92d53b63b87fc0b7524cb7` | 2026-11-26 | 36,389,338 bytes; Config asset pack; chunked in `apk/A-2/` |
| A-2.6 | `assets/bin/Data/Managed/Metadata/global-metadata.dat` (in A-2.1) | 1.6.59 | A-2.1 | `0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5` | 2026-11-26 | 63,814,100 bytes, IL2CPP v23; extracted with `unzip` in `workspace/` only |
| A-2.7 | `lib/arm64-v8a/libunity.so` (in A-2.2) | 1.6.59 | A-2.2 | `4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111` | 2026-11-26 | 259,122,456 bytes; extracted with `unzip` in `workspace/` only. A-2's AudioLQ and Video packs are not chunked (out of scope) |

## Hypotheses under test

These are the claims the research sets out to confirm or refute. H-1 to H-8 come from Filter Lab's README and its calibration notes ([docs/AFTER-MERGE.md §7](https://github.com/kuletxcore/CODM-share-code-generator/blob/main/docs/AFTER-MERGE.md#7-calibrating-the-preview)), fitted to in-game screenshots. They are **L1** at best until code backs them.

| ID | Claim | Current level | Entries |
| --- | --- | --- | --- |
| H-1 | The share code is 22 integers: preset slot, enabled, 4 Range values (shadows handle, shadows falloff, highlights handle, highlights falloff), then 4 groups (Simple, Shadows, Midtones, Highlights) of `hue_tint_brightness_saturation`. | L3 in shape, count, order and runtime clamps: 22 decimal ints joined by `_` (E-0063, E-0064, E-0180), copied verbatim on Share (E-0155); no literal neutral 22-int code ships in A-1.1 (E-0164, E-0165). Field 0 (`ProfileIdx`) must be in `0..4` or `CheckSinglePlanProfile` / `ApplyCustomColor` fall back to unmodified scene defaults and selects `CurProfiles[ProfileIdx]` into `m_OverrideBCGS` without mutating profile assets (E-0156, E-0191, E-0192); field 1's integer value is ignored on read (`HasCurrentPlayerKey` only; E-0156). Import rejects the whole code on first bad field and stores `0` from that field onward (E-0149), has no range checks (E-0150), and accepts `[ws][+|-]digits[ws]` per field (E-0151). Groups are Master/Dark/Middle/Bright; Range/falloff clamp to `<= 5000` with `+10` monotonic separation in the shader (E-0158) and `[0, 1000]` in the UI (E-0159), while `Hue` outside `[-166, 1166]` with `Tint != 0` collapses to black (E-0157). | E-0002, E-0042, E-0044, E-0045, E-0049, E-0061 to E-0064, E-0149 to E-0165, E-0180, E-0191, E-0192 |
| H-2 | Hue is stored as `swatch × 125 + slider × 1.25` over 8 swatches 45° apart. | L3 supported with wrap/truncation caveats: 8 swatches × 45°, `H = (swatch + slider) × 45 / 360` (E-0044, E-0163) quantized via `fcvtzs(H × 1000)` toward zero rather than `RoundToInt` (E-0161). Red@100 and Orange@0 both store `125` and reopen as Orange@0; `Hue = 1000` and `Tint = 0` reopen as Red@0, and `TintBar` floors at `1%` (`10` raw) when reopened (E-0160). | E-0002, E-0044, E-0160, E-0161, E-0163 |
| H-3 | Grading runs in linear HDR light **before** a Reinhard-style tone map (`v = l / (1 − l)` undoes it). | L3 refuted as written (Reinhard): grade runs in linear light before an ACES-family tone map + `pow(1/2.2)` (E-0050, E-0051). The `+0.14` denominator is a `.rodata` load multiplied into the four settings fields on upload (`_aces_pack = (a,b,c,d)×0.14`, E-0056, E-0166). The Narkowicz literals `2.51/0.03/2.43/0.59` are absent from the binary (E-0057, E-0077), yet `CODPostEffectProfile.ACES` (`SimpleACESSetting` + `RuntimeData.Default()`) loads the 6-digit Narkowicz/0.14 defaults `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` from `.rodata` `0x0031be30` with `whitePoint = 50.0f` (E-0188, E-0189), which 12/14 inline profiles retain (E-0072, E-0089); WinnerCircle and GameFrontEnd differ. Post-`Uber` `SGSR`/`SMAA`/`QNSS` run in display space, while `mUICamera` HUD skips `Uber` and `mFPCamera` optics remain BCGS-graded (E-0168 to E-0170). Linear-before-tonemap half stands. | E-0003, E-0022, E-0034, E-0050, E-0051, E-0056, E-0057, E-0072, E-0077, E-0089, E-0148, E-0166, E-0168 to E-0170, E-0188, E-0189 |
| H-4 | Tint multiplies by a per-swatch colour with weight `1 − (1 − tint/100)^1.5`; the swatch colours are not a plain hue wheel. | L3 refuted as written: colour is `HSVToRGB(hue, tint, 1)`, linear in tint (E-0046) | E-0003, E-0046 |
| H-5 | A Shadows/Midtones/Highlights tint also darkens, by an amount that depends on the swatch's luminance. | L3 supported: zone key × Rec.601 luma of its colour; Simple/master folds identically into all three bands as a frame-wide factor, and `key0` is the Shadows band (E-0046, E-0176 to E-0178, E-0184). | E-0003, E-0046, E-0176 to E-0178, E-0184 |
| H-6 | Saturation is applied before tint; Saturation 100 ≈ 1.75× chroma. | L3 order supported (sat before colour multiply, E-0050); 1.75× top refuted (key 0–2, ×2 at panel 100, E-0046). All four CPU key components, including saturation, follow the adjacent-band difference chain on the built-in path (E-0176, E-0184). | E-0003, E-0046, E-0050, E-0176, E-0184, E-0193 |
| H-7 | Brightness is an exposure gain: 0 is black, linear rise above 50 to ≈2.4× at 100 (≈3.3× for Shadows). | L3 partly refuted: key gain `1 + bri`, 0–2×, same for every zone; 2.4/3.3 are ACES+gamma artefacts (E-0051). Camera exposure is a separate stage (`2^EV` on fixed EV via `Exp2`, `1/(100·1.2·s0·s2²/s1)` on auto, or per-frame, all clamped by `max(·, 0.1)` and `ClampMatchOBAndFreeViewExposure`, E-0059, E-0187). | E-0003, E-0046, E-0051, E-0059, E-0187 |
| H-8 | Range handles are positions in linear light; with the default highlights range (1000, 1500) the Highlights group has no effect. | L3 supported for the ramps, qualified for default Highlights: linear `saturate` ramps on Rec.709 luma (`1/(midMin−darkMax)` and `1/(brightMin−midMax)` in E-0186); default Highlights weight 0 for every *un-bloomed* LDR pixel (E-0050, E-0054), but bloom is added before the grade and the sum is not clamped, so luma can exceed 1 (E-0071) | E-0003, E-0021, E-0045, E-0047, E-0050, E-0054, E-0071, E-0185, E-0186 |
| H-9 | The game is built on Unity with IL2CPP, so filter logic splits between C# (compiled native code + `global-metadata.dat`) and shaders/LUTs in asset bundles. Refined by E-0008: there is no `libil2cpp.so`; the compiled code is most likely inside a 275 MB `libunity.so`. | L2 | E-0004, E-0008, E-0010, E-0011, E-0025, E-0026, E-0061 |
| H-10 | The filter is built on Unity's own "Shadows, Midtones, Highlights" colour adjustment (which also has 4 range values: shadows start/end, highlights start/end), probably baked into a LUT. | L3 refuted for the displayed path: no LUT sampler in `Uber` or in any of `CODPostEffectProfile`'s 15 sub-settings (E-0050, E-0188), custom BCGS uniforms (`key0`, `key1Delta`, `key2Delta`, `keyLerpData`, E-0177) into `Uber`; tone map after grade (E-0050, E-0051, E-0055). Stock Unity SMH exists unused (E-0048). | E-0004, E-0021, E-0022, E-0023, E-0027, E-0030, E-0047, E-0048, E-0050, E-0051, E-0055, E-0060, E-0177, E-0188 |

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
- **Status**: refuted by E-0154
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

### E-0145: The Garena on-device files dir lists an access-denied `PufferQts/Shader` folder beside large PufferQts `.pak` bundles, and no visible LUT, tonemap, or Graphic Style names
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-0
- **Artifact**: n/a (external): owner screen recording of the Garena build files dir (2026-11-24, kept privately)
- **Method**: Watched the owner's ZArchiver screen recording of `Android/data/com.garena.game.codm/files` and recorded visible folder and file names, sizes, dates, and access-denied messages. No files were copied, opened for content, or committed.
- **Observation**: Under `PufferQts/`, a `Shader` `<DIR>` dated 11/7/26 shows "Access is denied" in ZArchiver at 01:26 and 01:59. Next to it are `AssetBundle.pak` through `AssetBundle_88.pak` (about 400–500 MB each), `AssetBundle_Merge.pak` (56.88 MB), `puffer_res.eifs` (164.79 MB), `QtcLocalFile.pak` (67.40 MB), `[QTCVFSDB]`, `Videos`, `Audio`, and some obfuscated-name folders. Under `Config/`, `ConfigCache/<account-id>/1.6.59.0/` holds 31 extensionless numbered files; the same tree also has `hud/` (`HUDLayoutConfig_*.json`), `joystick/` (`JoySticksConfig_*.json`), and a 16-byte file with an obfuscated name. `il2cpp/` contains `Metadata`, `Resources`, `etc/mono/2.0/machine.config`, and `unity.ver`. These folders are also access-denied: `Apollo`, `Dolphin`, `GMRecordFiles`, `gv_dump`, `PVideoPlayerCache`, `VoiceCache`, and `TGPA/Log`. `Pandora/` has `.astc` textures and a `settings` folder that was not opened. Loose files at the bottom of the listing include `FreeViewCamera_MP.txt` and `disable_smart.dat`. Nothing visible is named LUT, tonemap, colour, or graphic style, and no plaintext share codes appear.
- **Location**: `Android/data/com.garena.game.codm/files` as shown in ZArchiver; `PufferQts/Shader` access-denied messages at 01:26 and 01:59
- **Interpretation**: These are hypotheses, not confirmed from file contents. `PufferQts/Shader` is likely a downloaded (hot-update) shader pack or a GPU program cache, and the access denial is probably Android scoped-storage or ownership rather than encryption of the folder itself. The Garena build appears to keep most of its content in downloaded PufferQts `.pak` files on the device, rather than only in the APK. `ConfigCache/<account-id>/1.6.59.0/` may hold synced settings, but that is unverified; this entry does not open those files. Further Garena file analysis is reserved for the owner's Claude session (issue #55, A-2); this entry is layout only. Open question: does the global build (`com.activision.callofduty.shooter`) have the same on-device `PufferQts/Shader` layout?
- **Relates to**: Q-0; A-2; issue #55; E-0009

### E-0146: The Garena `files/Config` tree is a server-synced config cache plus opaque HUD and joystick files, and it holds no Graphic Style share codes or codec fields
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: owner-provided private copy of Garena files/Config (2026-11-24, kept privately)
- **Method**: Extracted the owner-provided 7z with `py7zr` 1.1.4 into a private, git-ignored workspace. Classified every file by size, magic bytes and Shannon entropy with Python 3. For `ConfigCache/<account-id>/1.6.59.0/` numbered files, stripped a leading `0xFF` byte and decompressed the remainder as gzip, then `json.loads` of the UTF-8 object, then standard Base64 decoding of `configCacheResult` and each `configData` payload. Read the JSON `type` field (C# assembly-qualified protobuf message names) and extracted printable strings from the decoded payloads. Searched the provided tree (and the decoded payloads) for the 22-integer `_`-joined share-code pattern and for the known defaults `0_1_30_300_1000_1500_…`, `0_1_50_300_1000_1500` and `0_24_0_1000`. HUD and joystick `*.json` files and the two loose opaque files were typed by magic and entropy only; they were not decrypted.
- **Observation**: The copy contains 42 files under `Config/`. `ConfigCache/<account-id>/1.6.59.0/` has 19 extensionless numbered files (present: 1–3, 5–12, 16–18, 20, 22, 29–31; absent from this copy: 4, 13–15, 19, 21, 23–28). Each cache file starts with `ff 1f 8b 08` (a one-byte `0xFF` prefix, then gzip) and decompresses to a JSON object with keys `configCacheResult`, `configPropertyMD5` and `configData`. Each `configData` item has `configData` (Base64 protobuf), `configMD5` and `type`. The `type` values are `msg.CS*Res,Assembly-CSharp-firstpass,…` names: slot 1 `CSGsp_GetSeasonInfoRes`; 2 `CSGetArsenalWeaponConfRes`; 3 `CSGetConfCommonRes`; 5 `CSBRMatchConfigRes`; 6 `CSPVEMatchConfigRes`; 7 `CSGetPlaywithFriendRes`; 8–12 `CSGetGameFriendListRes`; 16 `CSDMZMatchConfigRes`; 17 `CSDMZCollectiblesBackSeasonConfigRes`; 18 `CSGsp_GetDMZSeasonInfoRes`; 20 and 22 `CSDMZGetStaticShopConfRes`; 29 `CSDMZGetStaticBoxConfRes`; 30 `CSActvGetDescRes`; 31 `CSActvGetDmzDescRes`. Decoded strings in those payloads are season, arsenal, crate/draw, playlist, shop, activity and social-config names, not Graphic Style fields. The 10 `hud/HUDLayoutConfig_*.json` and 11 `joystick/JoySticksConfig_*.json` files are not plaintext JSON: entropy is about 7.95–7.97, and all but one share the same 16-byte prefix. A loose ~981 KiB dotfile has entropy about 8.0 and no gzip/zip/sqlite/Unity magic. A second loose 16-byte file is a non-text blob. No 22-integer share code and none of the known default codes appear, and no ProfileIdx, Range, Master, Dark, Middle or Bright filter fields were found.
- **Location**: `Android/data/com.garena.game.codm/files/Config`; cache slots under `Config/ConfigCache/<account-id>/1.6.59.0/`
- **Excerpt**:
```
{
  "configCacheResult": "<base64>",
  "configPropertyMD5": "<32-hex>",
  "configData": [{
    "configData": "<base64 protobuf>",
    "configMD5": "<32-hex>",
    "type": "msg.CSGetConfCommonRes,Assembly-CSharp-firstpass,..."
  }]
}
```
- **Interpretation**: These ConfigCache files look like client-side caches of server config RPC responses (season, shop, match playlists, social lists), not local Graphic Style settings. The HUD and joystick files are labelled `.json` but appear encrypted or obfuscated; they were not unwrapped. This folder, as provided, does not hold the colour-filter codec or issue #70 preset values.
- **Relates to**: Q-0; A-2; issue #55; E-0145

### E-0147: The Garena `files/cache` tree is mostly image and log data plus a Vulkan PSO cache that names auto-exposure uniforms, and it holds no Graphic Style share codes
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: owner-provided private copy of Garena files/cache (2026-11-24, kept privately)
- **Method**: Extracted the owner-provided 7z with `py7zr` 1.1.4 into a private, git-ignored workspace. Classified the tree by subfolder, size, extension and magic bytes with Python 3. Searched all files for the 22-integer share-code pattern, the known default codes, and names such as ColorGrading, Tonemap, ACES, LUT, PostProcess, GraphicStyle and Filter. For `cache/vulkan_pso_cache.bin`, counted SPIR-V magic (`03 02 23 07` / `07 23 02 03`), recorded leading integers and FourCC tags, and extracted ASCII identifier strings. Game `.log` files were inspected only as obfuscated binaries (shared header `28 3f 1c 14 2e 28`) and were not decrypted. Two small framed `.config` files were typed by magic and entropy only.
- **Observation**: The copy has 1108 files, about 149 MiB uncompressed. `cache/vulkan_pso_cache.bin` is 20,782,917 bytes, entropy about 5.08. It is not a standard `VkPipelineCache` header and contains no SPIR-V magic (count 0). Recurring FourCCs include `MBS2`, `VLKN`, `VEHW`, `CMMN`, `VELA` and `UBUF` (951 times each) plus `SYMB`/`STRI`/`TYPE`. Readable strings include Unity hlslcc names (`hlslcc_mtx4x4unity_MatrixVP`) and `gl_mali_ViewportTransform`. No identifiers named ColorGrading, Tonemap, ACES, LUT, PostProcess, GraphicStyle or Filter were found. These identifier names are present: `brightnessParams`, `_ExposureParams2`, `_autoexposureHistogramBufferParams`, `_HistogramBuffer_origX0X_buf`, `ExposureCurveTexture`, `_86_sceneColor`, `_608_lumaDiffImage_origX0X` and `_ImageParams`. `cache/Cache/NetworkResources/` holds 1045 hashed blobs (927 ASTC, 61 JPEG, 56 PNG, and one Wwise `BKHD` audio bank). `cache/Cache/Log/` holds 13 obfuscated game `.log` files and small binary `.ldl`/`.lss` files with no readable strings. GCloud SDK logs are also present and were not used as graphics-settings evidence. No 22-integer share code and none of the known default codes appear.
- **Location**: `Android/data/com.garena.game.codm/files/cache`; `cache/vulkan_pso_cache.bin` for the identifier names
- **Excerpt**:
```
brightnessParams
_ExposureParams2
_autoexposureHistogramBufferParams
_HistogramBuffer_origX0X_buf
ExposureCurveTexture
_86_sceneColor
_608_lumaDiffImage_origX0X
_ImageParams
```
- **Interpretation**: Most of this folder is cached images, obfuscated game logs and SDK noise, and it does not hold Graphic Style share codes or #70 presets. The PSO file is consistent with a Unity/Mali Vulkan pipeline-state cache of compiled programs, not with a sealed blob. **Hypothesis (not confirmed):** the listed uniforms belong to a Unity auto-exposure / histogram pass. That is a lead only. It is not the Graphic Style key-blend, saturation, ACES and gamma model, and this entry does not show which scenes use that pass.
- **Relates to**: Q-0; A-2; issue #55; E-0145; H-7 (separate camera-exposure stage, as a lead only)

### E-0148: The Garena `files/ExtractQts/59` pack is a 1.6.59.3 frontend/first-download tree that names `StartVideo`, `GameFrontEnd_Root_Team_City4K` and `CODPostEffectProfile`, and it holds no codec or #70 values
- **Date**: 2026-11-24
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: owner-provided private copy of Garena files/ExtractQts/59 (2026-11-24, kept privately)
- **Method**: Extracted the owner-provided 7z with `py7zr` 1.1.4 into a private, git-ignored workspace. Recorded the tree, sizes and magic bytes. Read `filelist.json` and printable path strings from `apollo_reslist.flist`. Listed pak names and headers only (no unpacking of records). Extracted printable path and type strings from `AssetBundle_0.pak` and `DynamicBaseDB.pak`. Ran `ffprobe` on `Videos/StartVideo.mp4` and read the PNG IHDR plus XMP dates on the `Image/` still; compared sampled video frames to that still visually. Decompressed `LanguageBytes/*.bytes` with `zstandard` 0.25.0 (they start with the zstd magic `28 b5 2f fd`) and searched locale keys and the rest of the tree for share codes, codec field names and Graphic Style terms. `TextJson/` and `js/` files were typed as opaque binary and were not decrypted.
- **Observation**: The copy has 294 files, about 202.5 MiB uncompressed, under `ExtractQts/59/`. `filelist.json` identifies a 1.6.59.3 cures pack (CDN URLs not recorded here). `Videos/StartVideo.mp4` is a 9-second 1920×1080 30 fps H.264 clip (created 2026-10-30 15:00:04 Asia/Manila). `Image/` holds a 1530×852 RGB PNG of the same promotional key art (XMP create date 2026-10-30 16:16:31 Asia/Manila). Sampled frames of `StartVideo.mp4` are a slight camera move on that still, not a live 3D scene. `AssetBundle.pak` (196,560 bytes, header `ed ff 34 01`) is byte-identical to `[QTCVFSDB]`. `AssetBundle_0.pak` (49.3 MiB) and `AssetBundle_1.pak` (640 KiB) share a custom header starting `1c 00 00 00 e9 03 00 00 98 3e 34 01`; `AssetBundle_0.pak` also contains embedded `UnityFS` markers and plaintext names including `CODPostEffectProfile`, `GameFrontEnd_Root_Team_City4K` scene/animation paths, an HDRI sky name `nomipmaphdri_skies_06_custom.hdr`, and `PREFABGAME_LOGIN_LOADING_QUIT`. `DynamicBaseDB.pak` (61.1 MiB) contains plaintext paths under `videos/dynamic/`, including `rankedlobbybg_s23.mp4`, `rankedlobbybg_s28.mp4`, `dynamic_rolelobby_ygx_jkr_lv0.mp4` and `dynamic_kuijikz_lobbyentry_lv0.mp4`. No ColorGrading, Tonemap, ACES, LUT or GraphicStyle asset names, no 22-integer share codes, and none of the known default codes were found. Locale files include keys `LOC_LOADINGTIPSCONF_DESC_BR_NEW_GRAPHIC_STYLE` and `LOC_SSV_GRAPHIC_QUALITY_STANDARD` (the latter with the value `MEDIA` in one locale), which are UI strings, not filter values. Owner-reported observation (2026-11-24): colour filters apply only in MP, BR and DMZ matches, not in the lobby or menus.
- **Location**: `Android/data/com.garena.game.codm/files/ExtractQts/59`; frontend names from strings in `AssetBundle_0.pak` and `DynamicBaseDB.pak`
- **Excerpt**:
```
CODPostEffectProfile
Assets/Scenes/Map/GameFrontEnd_Root_Team_City4K/Anim/Camera/BR_Avatar_Idle_Resume_Mid2_Mid1_Fov27.anim
assets/scenes/map/gamefrontend_root_team_city4k/anim/br_controller_ac130_b.
nomipmaphdri_skies_06_custom.hdr
PREFABGAME_LOGIN_LOADING_QUIT
Videos\StartVideo.mp4
videos/dynamic/rankedlobbybg_s28.mp4
videos/dynamic/dynamic_rolelobby_ygx_jkr_lv0.mp4
```
- **Interpretation**: This pack is the extracted first-download / frontend tree for Garena 1.6.59.3, not a match-map bundle and not a share-code store. It does include startup splash video and stills, plus lobby/frontend scene and video names, and a post-effect profile name (`CODPostEffectProfile`). The baked `StartVideo` would not run the engine auto-exposure pass seen as a hypothesis in E-0147. Whether that pass runs on a live `GameFrontEnd_Root_Team_City4K` render is not shown here, because the paks were not unpacked. The owner's 2026-11-24 statement that colour filters apply only in MP, BR and DMZ matches, not in the lobby or menus, is consistent with the absence of codec fields and share codes in this pack, and it argues against treating the frontend scene as the Graphic Style filter path. `CODPostEffectProfile` remains a named lead only. H-3 already notes that GameFrontEnd colour-pack values can differ from other profiles.
- **Relates to**: Q-0; A-2; issue #55; E-0145; E-0147; H-3

### E-0149: `ApplyPlanProfileCode` returns `false` as soon as one of the 22 fields fails to parse, and still writes every key, storing the parsed value up to that field and `0` from it onward
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, `il2cpp` section; `ApplyPlanProfileCode` at VA `0xbbb17d8` (5,640 bytes, 1,410 instructions)
- **Method**: Capstone 5.0.7 disassembly of the page-XOR-decoded section (E-0061), with a from-scratch re-implementation of the E-0043 method→address mapping (42-byte metadata rows, `+4` `methodIndex`, pointer table at VA `0xf4c9848`, read from the APS2-packed `R_AARCH64_RELATIVE` addends that LIEF 1.0.0 decodes) and of E-0062's per-method literal lists (list `0x76eb`). Registers tracked by hand through all 22 unrolled blocks; every `cmp`/`cmn`/`subs`/`tst` with an immediate enumerated over the body.
- **Observation**: Each block is `key = String.Format(template, prefix, planIndex, previousValue)`, `ok = Number.Parse(split[i], 1, out v, out exc)`, `SetCurrentPlayerInt(key, v, 1)`. One block's `ok` gates the next block's parse: 20 transitions are `if (ok_i != 0) parse(split[i+1]); else ok_{i+1} = 0` (`0xbbb1a24 tbz w24,#0,#0xbbb1a58`, `0xbbb2894 cbnz w24,#0,#0xbbb28a0`), and the last is the same test with an inverted flag (`0xbbb2998 eor w24,w0,#1`, then `0xbbb2a38 tbz w24,#0,#0xbbb2a44`). A failed parse has its own 8-byte stub that stores `wzr` into the value slot and jumps back to that block's `SetCurrentPlayerInt` (`0xbbb2b10`–`0xbbb2bb8`, exactly 22 stubs, one per field). The method returns `ok_21 & 1` at `0xbbb1930`; a wrong part count returns `0` at `0xbbb192c` before any store. The block order, read off the literal slots, is `ProfileIdx`, `Profile{2}`, `Range0..3`, `Master0..3`, `Dark0..3`, `Middle0..3`, `Bright0..3` (22 `Parse`, 22 `SetCurrentPlayerInt`).
- **Location**: `0xbbb17d8`; failure stubs `0xbbb2b10`–`0xbbb2bb8`; return `0xbbb1930`
- **Excerpt**:
  ```
  0xbbb19d4: bl   Parse                  ; field 0
  0xbbb19d8: mov  w24, w0                ; ok0
  0xbbb19dc: tbz  w0, #0, #0xbbb2b10     ; fail -> stub
  0xbbb1a20: bl   SetCurrentPlayerInt    ; stores v
  0xbbb1a24: tbz  w24, #0, #0xbbb1a58    ; if (!ok0) skip field 1
  0xbbb2b10: str  wzr, [sp, #0xc]        ; v = 0
  0xbbb2b14: b    #0xbbb19e0             ; back to field 0's store
  ```
- **Interpretation**: The parser is `ok = ok && int.TryParse(...)` over 22 unrolled iterations, with the failing field's value forced to `0`. Two consequences. (1) A code with the right part count but one bad field is rejected exactly like a wrong part count — `false`, so the toast. (2) Unlike a wrong part count it is **not** a no-op: fields before the bad one are already stored with their parsed values, and the bad one and every field after it are stored as `0`. An invalid import can therefore zero the later fields of a saved plan while reporting failure. This refines E-0065 (L1 toast) and E-0063 (L3 part-count check and the 22 call pairs, which did not record the chaining).
- **Relates to**: E-0053, E-0063, E-0064, E-0065, E-0066, E-0150, E-0151; H-1

### E-0150: There is no range validation in the import path: the only immediate compares in `ApplyPlanProfileCode` are the 22 array-bounds checks, and `SetCurrentPlayerInt` stores the parsed value unchanged
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`; `ApplyPlanProfileCode` `0xbbb17d8`, `SetCurrentPlayerInt` `0x9ac74d8` (176 bytes), `GetCurrentPlayerKey` `0x9ac7268`, `SetInt` `0x9ac545c`
- **Method**: Enumerated every `cmp`/`cmn`/`subs`/`tst` with an immediate over the 1,410-instruction body (`grep` over the annotated listing), and disassembled the setter and its two callees.
- **Observation**: The only immediate compares in the body are `cmp w8,#1` … `cmp w8,#0x15` (21 values, the `split[i]` bounds checks that branch to the IL2CPP array-range throw at `0xbbb2d2c`) plus the length check `cmp w9,w8` against the static 22. No compare against 1000, 2000, 5, 4 or any other field bound appears. `SetCurrentPlayerInt(key, value, save)` builds the storage key with `GetCurrentPlayerKey(key)` and calls `SetInt(key, value)`; the third argument only selects a save/flush path (`0x9ac6320`), it does not clamp.
- **Location**: `0xbbb17d8` (compares), `0x9ac74d8`–`0x9ac7584`
- **Excerpt**:
  ```
  0x9ac74d8: str  x30, [sp, #-0x30]!
  0x9ac74e8: mov  w19, w3          ; save flag
  0x9ac74ec: mov  w20, w2          ; value
  0x9ac7500: bl   GetCurrentPlayerKey
  0x9ac7524: mov  w2, w20
  0x9ac7528: bl   SetInt
  ```
- **Interpretation**: The import path neither clamps nor validates ranges; whatever `Number.Parse` produced is written to the player settings. So E-0066's tentative L1 recollection ("an out-of-range field falls back to the default values rather than being clamped") cannot be produced by the parser. If the effect is real it must come from a later stage — the panel reading these keys through `ConstrainValue` (E-0053) — which is a different stage from the import and would have to be re-tested as such.
- **Relates to**: E-0053, E-0063, E-0066, E-0149; H-1

### E-0151: A share-code field parses only as `[whitespace][+|-]digits[whitespace]` inside Int32: the helper takes the constant `1` as its style and uses that bit only to permit trailing whitespace
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`; `Number.Parse` helper at `0xa93cf68` (1,272 bytes, 318 instructions), `ProcessTrailingWhitespace` `0xa93c344` (512 bytes), `TryParse` wrapper `0xa93ee10`
- **Method**: Disassembled both callees; histogrammed the `w2` immediate over all 716 call sites of `0xa93cf68` found by a vectorised `bl` scan of the decoded section (all 696 that load `w2` with a single `movz` pass `#1`); read the metadata row of `0xa93cf68` (name `Parse`, `parameterCount` 4) to fix the signature.
- **Observation**: The helper (`Parse(string s, int style, out int result, out Exception exc)`) starts with `str wzr,[x21]` (`result = 0`) and `str xzr,[x19]` (`exc = null`), skips leading whitespace in an `IsWhiteSpace` loop, accepts `-` (`0x2d`) and `+` (`0x2b`) unconditionally, requires at least one digit (`sub w10,w9,#0x3a; cmn w10,#0xa`, with the no-digit path at `0xa93d2ec` returning `0`), checks Int32 overflow against `0x7ffffff8` / `0x0ccccccc`, and on a non-digit tail calls `ProcessTrailingWhitespace(s, i, style & 1, out exc)`, which returns false for any trailing character that is not whitespace. With `style = 1` bit 0 is set, so trailing whitespace is allowed.
- **Location**: `0xa93cf68`–`0xa93d45c`; `0xa93c344`–`0xa93c540`; caller `0xbbb19d4` (and 21 more)
- **Excerpt**:
  ```
  0xa93cfa0: str  wzr, [x21]        ; result = 0
  0xa93cfac: str  xzr, [x19]        ; exc = null
  0xa93d040: bl   IsWhiteSpace      ; skip leading whitespace
  0xa93d07c: cmp  w8, #0x2d         ; '-'
  0xa93d084: cmp  w8, #0x2b         ; '+'
  0xa93d158: and  w1, w8, #1        ; allowTrailingWhitespace = style & 1
  ```
- **Interpretation**: For the share code each of the 22 parts is a signed 32-bit decimal integer: whitespace at either end is tolerated, a sign is accepted (so a negative field is representable), and a decimal point, exponent, thousands separator, hex prefix, `NaN` or an empty part all fail — which by E-0149 rejects the whole code and zeros that field and the rest. The metadata names the function `Parse` with four parameters, but its body is the success/failure form (bool return, exception through `out Exception`), i.e. the helper that `Int32.Parse` and `Int32.TryParse` share; the four-parameter `TryParse` wrapper at `0xa93ee10` calls the six-parameter `Parse` at `0xa93e10c` and returns `w0 & 1`. This is what "numeric rejection beyond the part count" is at code level, and it is stricter than Filter Lab's `^-?\d{1,5}$` in one way (no length cap, but an Int32 cap) and looser in another (sign and surrounding whitespace).
- **Relates to**: E-0063, E-0149, E-0065; H-1

### E-0152: The Apply button shows `LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP1` when `ApplyPlanProfileCode` returns false and `..._TIP2` when it returns true; the success path then calls `NotifyRefreshSettingData`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`; `OnApplyBtnClickCallback` at `0xe69d800` (488 bytes) and `0xe7b2f58` (480 bytes)
- **Method**: Vectorised `bl` scan of the decoded `il2cpp` section for callers of `0xbbb17d8` (2 hits), annotated disassembly of both, and E-0062's literal-list decode on lists `0x33f3f` and `0x33e2b`, with the slot→address map built from the relocated pointer table at VA `0xf87e880`.
- **Observation**: Both copies call `ApplyPlanProfileCode(planIndex, code, prefix)` and `tbnz w0,#0` into the success branch. The false branch loads the literal at `0x105a1950` (slot 195448, `LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP1`), passes it through `Translate` (`0x8a3b36c`) and calls a virtual toast method; the true branch loads `0x105a1948` (slot 195447, `LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP2`) and then tail-calls `NotifyRefreshSettingData` (`0xed1c24c`). The code text is read from the panel field at `+0xb8`.
- **Location**: `0xe69d8e0`–`0xe69d990` and `0xe7b3040`–`0xe7b30e0`; literal slots 195447/195448
- **Excerpt**:
  ```
  0xe69d8e0: bl   ApplyPlanProfileCode
  0xe69d8e4: tbnz w0, #0, #0xe69d938     ; true -> TIP2 + refresh
  0xe69d8f4: ldr  x1, [x8, #0x950]       ; ..._APPLY_TIP1
  0xe69d8f8: bl   Translate
  0xe69d944: ldr  x1, [x8, #0x948]       ; ..._APPLY_TIP2
  0xe69d978: blr  x9                     ; toast
  0xe69d990: b    NotifyRefreshSettingData
  ```
- **Interpretation**: E-0065's L1 toast ("Invalid Share code") is the localized text of `APPLY_TIP1`, so the L1 observation and the L3 control flow line up: the toast means the parser returned `false`, which by E-0149 means a wrong part count or a field that did not parse. The two copies are the same duplicated UI class E-0055 saw for the post-effect code.
- **Relates to**: E-0055, E-0065, E-0068, E-0149; H-1

### E-0153: The share-code key prefix is chosen by game mode inside the Apply handler: `MP_PlanProfiles` for mode 1, `DMZ_PlanProfiles` for mode 10, otherwise `PlanProfiles`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`; `OnApplyBtnClickCallback` `0xe69d800` / `0xe7b2f58`
- **Method**: As E-0152; the three prefix literals at `0x105a1918`, `0x105a1920`, `0x105a1928` were resolved to slots 195441–195443 through the same slot table.
- **Observation**: `w8 = this->[+0x174]`; `cmp w8,#1` then `csel x9, 'MP_PlanProfiles', 'PlanProfiles', eq`; `cmp w8,#0xa` then `csel x8, 'DMZ_PlanProfiles', x9, eq`; the selected string is passed as the third argument to `ApplyPlanProfileCode`, whose key templates are `keyPrefix + planIndex + '_' + name` (E-0063).
- **Location**: `0xe69d860`–`0xe69d898` (and `0xe7b2fb8`–`0xe7b2ff8`); slots 195441–195443
- **Excerpt**:
  ```
  0xe69d860: ldr  w8, [x19, #0x174]
  0xe69d878: cmp  w8, #1
  0xe69d87c: csel x9, x9, x10, eq    ; MP_PlanProfiles / PlanProfiles
  0xe69d880: cmp  w8, #0xa
  0xe69d88c: csel x8, x8, x9, eq     ; DMZ_PlanProfiles / previous
  0xe69d898: ldr  x20, [x8]          ; prefix
  ```
- **Interpretation**: The stored keys are mode-scoped as well as slot-scoped, so the same 22 integers imported in MP and in BR/DMZ land under different key sets. This is the code-side counterpart of E-0076's identifier-table find (`SettingsGraphicStyleBR|DMZ|PVP|PVE`, `*GraphicStylePlanIndex`), and it means the 22-field order itself is mode-independent while the storage namespace is not.
- **Relates to**: E-0063, E-0064, E-0076; H-1

### E-0154: Under E-0061's page XOR all four share-code methods decode in full; E-0075's "partly readable" words are chance decodes of uniformly transformed bytes, not interleaved genuine instructions
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so`, `il2cpp` section VA `0x450d0dc` size `0xab32554`: `GetPlanProfileCode` `0xbbb088c`, `ApplyPlanProfileCode` `0xbbb17d8`, `ConstrainKeys` `0x9982f88`, `op_Multiply` `0xaac08d4`; readable controls `GetMasterColorKey` `0x8ce67f0`, `CalculateShaderUniformData` `0x9983504`
- **Method**: Two decode counts per window, both Capstone 5.0.7 `CS_MODE_ARM`, run on the raw bytes and again on the bytes after applying E-0061's rule (XOR `0x9E` where `(VA & 0xF000)` is `0x0000`, `0x1000`, `0x2000` or `0xF000`; applied to the whole section with NumPy in `workspace/tools/so.py`). (a) *Word-wise*: every 4-byte word disassembled on its own — E-0075's method, in E-0075's windows (256 words for the two large bodies, 64 for the two small ones). (b) *Linear*: one `disasm` call over the whole body, which stops at the first undecodable word. Chance level for (a) from 4,096 words of `os.urandom`. VA → file offset through the ELF `PT_LOAD` map. Scope: these four colour-filter methods only.
- **Observation**: Decode counts per window (words decodable / words in window):
  | Function | Window | Raw, word-wise | XOR, word-wise | Raw, linear | XOR, linear |
  | --- | --- | --- | --- | --- | --- |
  | `0xbbb088c` `GetPlanProfileCode` | 256 w | 115 (44%) | 256 (100%) | 0 | 256 |
  | `0xbbb17d8` `ApplyPlanProfileCode` | 256 w | 101 (39%) | 256 (100%) | 0 | 256 |
  | `0x9982f88` `ConstrainKeys` | 64 w | 43 (67%) | 64 (100%) | 2 | 64 |
  | `0xaac08d4` `op_Multiply` | 64 w | 17 (26%) | 64 (100%) | 0 | 64 |
  | `0x8ce67f0` `GetMasterColorKey` (control) | 128 w | 128 (100%) | 128 (100%) | 128 | 128 |
  | `0x9983504` `CalculateShaderUniformData` (control) | 128 w | 128 (100%) | 128 (100%) | 128 | 128 |
  | random bytes | 4,096 w | 1,488 (36%) | — | — | — |
  Over the full bodies, linear after the XOR: `GetPlanProfileCode` 979/979, `ApplyPlanProfileCode` 1410/1410, `ConstrainKeys` 98/98, `op_Multiply` 5/5 (raw: 0/979, 0/1410, 2/98, 0/5). The raw word-wise column reproduces E-0075's table exactly (115/256, 101/256, 43/64, 17/64). After the XOR no word in any of the four bodies fails to decode under either count.
- **Location**: VAs in the table. Raw bytes at `0xbbb17d8`: `61 5d 9f 4f 60 95 9e 67`; XOR `0x9E`: `ff c3 01 d1 fe 0b 00 f9`.
- **Excerpt**:
  ```
  VA 0xbbb17d8 raw:   61 5d 9f 4f 60 95 9e 67   word 0 <invalid>, word 1 <invalid>; linear sweep stops at word 0
  VA 0xbbb17d8 XOR:   ff c3 01 d1 fe 0b 00 f9   sub sp, sp, #0x70 ; str x30, [sp, #0x10]
  VA 0xbbb088c XOR:   ff 43 04 d1 fd 7b 0c a9   sub sp, sp, #0x110 ; stp x29, x30, [sp, #0xc0]
  ```
- **Interpretation**: E-0075's counts are correct and reproducible, but its reading of them is not. Its raw figures sit in the same band as random bytes (36%), so the "good" words are chance decodes of words that are uniformly XORed — not genuine instructions interleaved with transformed ones — and once E-0061's rule is applied, every word of all four bodies decodes in one uninterrupted linear sweep. The transform on these bodies is therefore page-wide and total, as E-0061 described; E-0075's "per-instruction and position-dependent" protection and its "no page-granularity trick will expose these bodies" are refuted. What remains true from E-0075 is that the raw bytes are not readable as code. The generality of the rule over the rest of `il2cpp` is E-0061's census and is not re-measured here.
- **Relates to**: E-0061, E-0075, E-0091, E-0049, E-0052; H-9

### E-0155: `SettingPopupGraphicStyleTemplate` gates custom-slot existence on `HasCurrentPlayerKey("{prefix}{slot}_ProfileIdx")`, prompts `COVER_TIPS` before Apply overwrite, and copies `GetPlanProfileCode`'s 22-int `'_'` string verbatim on Share
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `GameBase.PlayerLocalSettingData.IsGraphicPlanExist` (`0x09763c70`), `GameLogic.UI.Settings.SettingPopupGraphicStyleTemplate.OnApplyBtnClick` (`0x0e69d3d4`), `SettingPopupGraphicStyleTemplate.OnShareBtnClick` (`0x0e69cfb4`), and `System.Int32.ToString` (`0x0a906ce4`), resolving per-method string literals via `E-0062`.
- **Observation**: `IsGraphicPlanExist(int mode, int slot)` (`0x09763c70`) selects `"PlanProfiles"` when `mode == 2` (BR), `"DMZ_PlanProfiles"` when `mode == 10` (DMZ), or `"MP_PlanProfiles"` otherwise (`0x09763ccc`–`0x09763cf4`), formats `"{prefix}{slot}_ProfileIdx"`, and returns `PlayerPrefsUtil.HasCurrentPlayerKey` (`0x0bbbe97c`). In `OnApplyBtnClick` (`0x0e69d3d4`), `m_SelectedIndex` (`+0x60`) must satisfy `(uint)(slot - 1) <= 4` (`1..5`) or `SHARE_TIP1` is shown (`0x0e69d464`–`0x0e69d494`); if `IsGraphicPlanExist` returns true, it opens a `COVER_TIPS` confirmation popup (`0x0e69d508`–`0x0e69d5a0`), and otherwise reads `UIInput.mValue` (`+0xb8`) directly without stripping or trimming before invoking `ApplyPlanProfileCode` (`0x0bbac6ac`). In `OnShareBtnClick` (`0x0e69cfb4`), if `slot` is outside `1..5` or `IsGraphicPlanExist` is false, it shows `SHARE_TIP3` (`0x0e69d03c`–`0x0e69d0a0`); otherwise it calls `GetPlanProfileCode(slot, mode)` (`0x0bbac0c0`, which formats all 22 `PlayerPrefs` ints via plain `Int32.ToString` `0x0a906ce4` -> `Number.FormatInt32(..., format: null, provider: null)` -> `"{0}_{1}_..."`, `E-0064`), passes the returned string directly to the clipboard helper (`0x0ce0fa3c`), and toasts `SHARE_TIP2` (`0x0e69d124`–`0x0e69d150`) with no `"1-"` prefix added.
- **Location**: `libunity.so` VAs `0x09763c70`–`0x09763d48`, `0x0a906ce4`–`0x0a906d44`, `0x0e69cfb4`–`0x0e69d1bc`, `0x0e69d3d4`–`0x0e69d64c`
- **Excerpt**:
  ```
  0x0e69d050: sub  w8, w8, #1            ; slot - 1
  0x0e69d054: cmp  w8, #4                ; Custom_1..Custom_5 (1..5)?
  0x0e69d058: b.hi #0x0e69d070           ; else -> SHARE_TIP3
  0x0e69d064: bl   #0x09763c70           ; IsGraphicPlanExist(mode, slot)
  0x0e69d068: tbz  w0, #0, #0x0e69d070   ; missing -> SHARE_TIP3
  0x0e69d0c4: bl   #0x0bbac0c0           ; GetPlanProfileCode(slot, mode)
  0x0e69d0e8: bl   #0x0ce0fa3c           ; copy 22-int '_' string verbatim
  ```
- **Interpretation**: Confirms at L3 why `E-0074`'s `"1-"` 3-segment parser never appears on Graphic Style Share/Apply: `OnShareBtnClick` copies `GetPlanProfileCode`'s bare 22-integer `'_'`-joined string directly to the clipboard (`Int32.ToString` canonical base-10, no leading zeros or `+`), and `OnApplyBtnClick` passes `UIInput.mValue` straight through after checking slot `1..5` and optional `COVER_TIPS` overwrite confirmation (consistent with `E-0068`).
- **Relates to**: E-0063, E-0064, E-0068, E-0073, E-0074; H-1; Q-1; issue #52, T-20

### E-0156: `GetOnePlanProfileFromLocal_New` checks only `HasCurrentPlayerKey` for field 1, while `CheckSinglePlanProfile` and `ApplyCustomColor` gate field 0 on `0 <= profileIdx < 5` and fall back to unmodified scene defaults when out of range
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `BRColorFilterManager.IsValidProfileIndex` (`0x0bbac0b0`), `CheckSinglePlanProfile` (`0x0bbab8fc`), `GetOnePlanProfileFromLocal_New` (`0x0bbaba30`), and `ApplyCustomColor` (`0x0bbae4f0`), alongside `SaveToLocal_New` (`0x0bbafcd0`, page `0xf000` XOR `0x9E` under `E-0061`'s colour-filter scope).
- **Observation**: When saving from the Customize Color panel, `SaveToLocal_New` (`0x0bbafcd0`) writes `mCurProfileIdx` (`+0x28`, `0..4`) to `"{base}_ProfileIdx"` (`0x0bbafd94`) and literal `w1 = 1` (`mov w1, #1`) to `"{base}_Profile{mCurProfileIdx}"` (`0x0bbafdf8`–`0x0bbafe04`). When loading, `GetOnePlanProfileFromLocal_New` (`0x0bbaba30` plain) reads `profileIdx = GetCurrentPlayerInt("{base}_ProfileIdx", 0)` (`0x0bbabb14`), stores it in `PlanProfileInfo.profileIndex` (`+0x10`), and calls `HasCurrentPlayerKey("{base}_Profile{profileIdx}")` (`0x0bbabbac`): it never calls `GetCurrentPlayerInt` on that key, so any imported integer (`0`, `1`, `-99`, `999999`) creates the key and loads the 20 Range/Master/Dark/Middle/Bright values (`0x0bbabbc8`–`0x0bbabe74`). However, both `CheckSinglePlanProfile` (`0x0bbab8fc` plain, at `0x0bbab9bc`) and `ApplyCustomColor` (`0x0bbae4f0` plain, at `0x0bbae574` and `0x0bbae648`) test `IsValidProfileIndex(profileIdx, 5)` (`0x0bbac0b0`: `idx >= 0 && idx < 5`). If `field 0` is `< 0` or `>= 5`, `ApplyPlanProfileCode` still succeeds and toasts `APPLY_TIP2`, `GetPlanProfileCode` re-exports the stored out-of-range `field 0`, `CheckSinglePlanProfile` leaves no `PlanProfileInfo` in `mPlanProfiles`, and `ApplyCustomColor` aborts at `0x0bbae578` before `OpenCustomColorGrading`, leaving the scene's unmodified preset profile active.
- **Location**: `libunity.so` VAs `0x0bbab8fc`–`0x0bbaba2c`, `0x0bbaba30`–`0x0bbabec0`, `0x0bbac0b0`–`0x0bbac0bc`, `0x0bbae4f0`–`0x0bbae824`, `0x0bbafcd0`–`0x0bbafe10`
- **Excerpt**:
  ```
  0x0bbabb14: bl   #0x0bbbe9f0           ; profileIdx = GetCurrentPlayerInt("{base}_ProfileIdx", 0)
  0x0bbabb18: str  w0, [x20, #0x10]      ; info.profileIndex = profileIdx
  0x0bbabbac: bl   #0x0bbbe97c           ; HasCurrentPlayerKey("{base}_Profile{profileIdx}")
  0x0bbabbb0: tbz  w0, #0, #0x0bbabe94   ; key existence only; int value never read
  ...
  0x0bbac0b0: cmp  w1, #0                ; IsValidProfileIndex(idx=w1, count=w2=5)
  0x0bbac0b4: ccmp w1, w2, #0, ge        ; 0 <= idx < 5?
  0x0bbac0b8: cset w0, lt
  0x0bbae574: bl   #0x0bbac0b0           ; ApplyCustomColor gate
  0x0bbae578: tbz  w0, #0, #0x0bbae7fc   ; out of 0..4 -> abort, keep preset defaults
  ```
- **Interpretation**: Resolves both the runtime role of **field 1** (`H-1`) and the tentative "out-of-range -> defaults" note in `E-0066` when applied to **field 0**: field 1 is strictly a `PlayerPrefs` key-existence marker written on import (`SetCurrentPlayerInt` creates the key regardless of integer value, so `0` does **not** disable the grade), whereas an out-of-range field 0 (`< 0` or `>= 5`) imports silently without error yet fails `IsValidProfileIndex(..., 5)` and falls back to unmodified scene defaults.
- **Relates to**: E-0061, E-0063, E-0064, E-0066; H-1; Q-1; issue #52, T-20

### E-0157: `LoadColorKeyFromPrefs` feeds `Color.HSVToRGB(..., hdr: true)`, wrapping `Hue` on `[-166..1166]`, collapsing `Hue <= -167` or `>= 1167` (`Tint != 0`) to black, and leaving `Tint` unclamped
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-2
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled `BRColorFilterManager.LoadColorKeyFromPrefs` (`0x0bbb0548`, page `0x0000` XOR `0x9E` under `E-0061`) and plain `UnityEngine.Color.HSVToRGB(float H, float S, float V, bool hdr)` (`0x0aa46700`).
- **Observation**: `LoadColorKeyFromPrefs` (`0x0bbb0548`) reads the four group ints from `PlayerPrefs` (`GetCurrentPlayerInt(..., defaultInt)`, using defaults `(0, 0, 0, 1000)` per group from `GetOnePlanProfileFromLocal_New`), divides all four by `1000.0f` (`[0x3bd008]`), passes `(H = zone0/1000f, S = zone1/1000f, V = 1.0f, hdr = true)` (`fmov s2, #1.0; mov w3, #1`) to `Color.HSVToRGB` (`0x0aa46700` at `0x0bbb0710`), and sets `brightnessOffset = zone2/1000f` and `saturation = zone3/1000f` with no clamp on read. Inside plain `Color.HSVToRGB` (`0x0aa46700`), if `S == 0.0f` (`fcmp s9, #0.0; b.eq #0x0aa467fc`), it returns `(1, 1, 1, 1)` for **any** `H`. When `S != 0.0f`, it initializes `RGB = (0, 0, 0)` (`0x0aa46750`), computes `h6 = H * 6.0f`, `sector = (int)floorf(h6)` (`bl floorf; fcvtzs w8, s0`), and switches on `sector + 1` in `0..7` (`sector` in `-1..6`, `0x0aa467a8`–`0x0aa467b8`): sectors `-1` (`-166..-1`) and `6` (`1000..1166`, including `1000` -> pure Red `(1, 1-S, 1-S)`) wrap cleanly, whereas `zone0 <= -167` (`sector <= -2`) or `zone0 >= 1167` (`sector >= 7`) take the default branch and leave `RGB = (0, 0, 0)` (zeroing the zone/master multiplier in `E-0046`). Finally, `tbz w19, #0` (`hdr == true`, `0x0aa46800`) skips `[0, 1]` output clamping (`0x0aa46804`–`0x0aa46838`), so `zone1 > 1000` (`S > 1`) produces negative RGB channels and `zone1 < 0` (`S < 0`) produces RGB channels `> 1.0`.
- **Location**: `libunity.so` VAs `0x0aa46700`–`0x0aa468a4`, `0x0bbb0548`–`0x0bbb0800`; `.rodata` `0x3bd008` (`1000.0f`)
- **Excerpt**:
  ```
  0x0aa46748: fcmp s9, #0.0              ; S == 0?
  0x0aa4674c: b.eq #0x0aa467fc           ; -> (V, V, V, 1) regardless of H
  0x0aa46778: fmul s8, s8, s0            ; h6 = H * 6.0f
  0x0aa46780: bl   #0x044eb020           ; floorf(h6)
  0x0aa46794: fcvtzs w8, s0              ; sector = (int)floorf(H * 6)
  0x0aa467a8: add  w8, w8, #1            ; map sector [-1..6] -> [0..7]
  0x0aa467ac: cmp  w8, #7
  0x0aa467b0: b.hi #0x0aa46800           ; outside [-1..6] -> RGB stays (0,0,0)
  0x0aa46800: tbz  w19, #0, #0x0aa46804  ; hdr == true (w19=1) skips Clamp01!
  0x0aa46808: b    #0x0aa4683c
  ```
- **Interpretation**: Gives exact L3 out-of-range behavior for crafted `Hue` (`zone0`) and `Tint` (`zone1`) values in a share code without opening the UI: `Hue = 1000` wraps to Red (`H = 0`), `Hue` in `-166..-1` or `1001..1166` wraps into Magenta/Red, `Hue <= -167` or `>= 1167` with `Tint != 0` zeroes `color.rgb` to black, and `Tint > 1000` or `< 0` produces unclamped HDR/negative tint channels because `hdr: true` bypasses `Clamp01`.
- **Relates to**: E-0044, E-0046, E-0061, E-0063; H-1, H-2, H-4; Q-1, Q-2; issue #52, T-20

### E-0158: `BCGSColorGradingSetting.CalculateShaderUniformData` caps `(bri, sat, minLuma, maxLuma)` at `(1, 2, 5, 5)` (`5000` raw) via `ColorKey.ConstrainValue` and repairs non-monotonic Range splits by `+0.01f` (`+10` raw) in `ConstrainKeys`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-3
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `BCGSColorGradingSetting.CalculateShaderUniformData` (`0x09983504`), `ColorKey.ConstrainValue` (`0x09983110`), and the plain page-`0x3000` tail of `BCGSColorGradingSetting.ConstrainKeys` (`0x09983000`–`0x0998310c`), inspecting `.rodata` constants at `0x314af0` and `0x3be190`.
- **Observation**: At the start of `CalculateShaderUniformData` (`0x09983504` plain), `0x09983530` unconditionally calls `ConstrainKeys` (`0x09982f88`) before computing `key0`/`key1Delta`/`key2Delta`/`keyLerp` (`E-0046`, `E-0047`). Note that the first 30 instructions of `ConstrainKeys` (`0x09982f88`–`0x09982ffc`) sit on page `0x09982000`, which carries a page relocation beyond `E-0061`'s `XOR 0x9E` (`0x09982f88 ^ 0x9E` decodes unrelated `[x19, #0x60]` accesses rather than a function prologue; not investigated per rule 1 / `T-22`), whereas `0x09983000`–`0x0998310c` and `ConstrainValue` (`0x09983110`–`0x09983154`) sit on plain page `0x09983000`. In `ColorKey.ConstrainValue` (`0x09983110`), `ldr q1, [x0, #0x10]` loads `(brightnessOffset, saturation, minEffectiveLumaRange, maxEffectiveLumaRange)` and executes `fmin v0.4s, v1.4s, v2.4s` against `.rodata` `0x314af0 = (1.0f, 2.0f, 5.0f, 5.0f)` (`+1000`, `2000`, `5000`, `5000` raw) with no lower bound in `ConstrainValue` itself. In `ConstrainKeys`'s plain tail (`0x09983000`–`0x0998310c`), after calling `ConstrainValue` on `master` (`+0x2c`), `dark` (`+0x4c`), `middle` (`+0x6c`), and `bright` (`+0x8c`), it loads `0.01f` (`0x3c23d70a` at `.rodata` `0x3be190`, `10` raw) into `s1` and enforces three monotonic repairs: if `middle.min < dark.max`, set `middle.min = dark.max + 0.01f` (`0x09983058`–`0x09983068`); if `middle.max < middle.min`, set `middle.max = middle.min + 0.01f` (`0x09983074`–`0x09983088`); if `bright.min < middle.max`, set `bright.min = middle.max + 0.01f` (`0x09983090`–`0x0998309c`).
- **Location**: `libunity.so` VAs `0x09983000`–`0x09983154`, `0x09983504`–`0x09983534`; `.rodata` `0x314af0` (`1.0f, 2.0f, 5.0f, 5.0f`), `0x3be190` (`0.01f`)
- **Excerpt**:
  ```
  0x09983058: fcmp s2, s0                ; middle.min (Range1) < dark.max (Range0)?
  0x0998305c: b.pl #0x0998306c
  0x09983060: fadd s2, s0, s1            ; middle.min = dark.max + 0.01f (+10 raw)
  0x09983074: fcmp s0, s2                ; middle.max (Range2) < middle.min?
  0x09983078: b.pl #0x09983088
  0x0998307c: fadd s0, s2, s1            ; middle.max = middle.min + 0.01f
  0x09983090: fcmp s2, s0                ; bright.min (Range3) < middle.max?
  0x09983094: b.pl #0x099830a0
  0x09983098: fadd s0, s0, s1            ; bright.min = middle.max + 0.01f
  ...
  0x09983148: fmin v0.4s, v1.4s, v2.4s   ; min((bri,sat,minL,maxL), (1,2,5,5))
  ```
- **Interpretation**: Pinpoints the exact runtime shader clamps on Range (`Range0..3`) and `(bri, sat)`: even without opening Customize Color, `ConstrainValue` caps `brightnessOffset <= 1.0` (`1000`), `saturation <= 2.0` (`2000`), and all four luma thresholds `<= 5.0` (`5000` raw — allowing HDR bloom Range codes up to `5000` when imported directly), while `ConstrainKeys` prevents zero/inverted ramp denominators `(middle.min - dark.max)` and `(bright.min - middle.max)` in `E-0047` by pushing each inverted boundary at least `+0.01` (`+10` raw) above its predecessor. (Any lower-bound clamp in the relocated `0x09982f88`–`0x09982ffc` head remains unread.)
- **Relates to**: E-0045, E-0047, E-0049, E-0052, E-0071; H-1, H-8; Q-1, Q-3; issue #52, T-20

### E-0159: `BRColorLabView.OnColorProfileChange` clamps both Range sliders to `[0, 1]` (`[0, 1000]` raw) via `UIProgressBar.Set`, snapping imported `Range2 > 1000` back to default `1000` in Customize Color
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `BRColorLabView.OnColorProfileChange` (`0x08ce6050`), `BRColorLabView.GetRangeVector` (`0x08ce6a30`), and `UIProgressBar.Set(float val, bool notify)` (`0x089a634c`).
- **Observation**: When a player opens Customize Color on a slot, `BRColorLabView.OnColorProfileChange` (`0x08ce6050`) reads `Range.x` (`Range0 / 1000f`) and `Range.z` (`Range2 / 1000f`) from `BCGSColorGradingSetting` (`0x08ce6778`–`0x08ce678c`) and passes them directly to `UIProgressBar.set_value` (`0x089a6340` -> `UIProgressBar.Set` `0x089a634c`) on `ShadowThresholdBar` (`+0x60`) and `HighlightThresholdBar` (`+0x68`) without setting `Range.y` or `Range.w`. Inside `UIProgressBar.Set` (`0x089a634c`), `0x089a6370`–`0x089a6380` unconditionally clamps the input `val` to `[0.0f, 1.0f]` (`fcmp s8, #0.0; fcsel; fmov s0, #1.0; fcmp s8, s0; fcsel`). Consequently, any imported `Range2 > 1000` (including the default highlights falloff neighbor `1500` or an experimental HDR highlights handle like `2000`) is clamped to `1.0f` (`1000` raw — identical to the default `Range2 = 1000`!) the instant Customize Color opens. Furthermore, if either Range handle is moved (`OnThresholdRangeChange` -> `GetRangeVector` `0x08ce6a30`), `GetRangeVector` sets `Range = (shadow.value, shadow.value + 0.1f, highlight.value, highlight.value + 0.1f)` (`0.1f` at `.rodata` `0x3be6dc`), overwriting any custom `Range1`/`Range3` falloff width (including the default `1000 -> 1500` `+500` width) to `+100` raw (`E-0045`).
- **Location**: `libunity.so` VAs `0x089a634c`–`0x089a6390`, `0x08ce6770`–`0x08ce67d0`, `0x08ce6a30`–`0x08ce6acc`; `.rodata` `0x3be6dc` (`0.1f`)
- **Excerpt**:
  ```
  0x08ce6784: ldr  s8, [x20, #0x44]      ; s8 = dark.maxEffectiveLumaRange (Range0/1000f)
  0x08ce678c: ldr  s9, [x20, #0x68]      ; s9 = middle.maxEffectiveLumaRange (Range2/1000f)
  0x08ce6798: bl   #0x089a6340           ; ShadowThresholdBar.set_value(s8)
  0x08ce67ac: bl   #0x089a6340           ; HighlightThresholdBar.set_value(s9)
  ...
  0x089a6370: fcmp s8, #0.0              ; UIProgressBar.Set: Clamp01(val)
  0x089a6378: fcsel s8, s0, s8, mi
  0x089a637c: fcmp s8, s1                ; s1 = 1.0f
  0x089a6380: fcsel s9, s8, s1, le       ; > 1.0f snaps to 1.0f (1000 raw)!
  ```
- **Interpretation**: Explains the UI side of `E-0002` and `E-0066` ("out-of-range values reset to defaults"): any share code that tests `Range0` or `Range2` outside `0..1000` (or `Bri` outside `-1000..1000`, `Sat` outside `0..2000`) and verifies the result by opening Customize Color immediately sees `UIProgressBar.Set` clamp the slider to `[0, 1]` — which for `Range2 > 1000` is literally `1.0f = 1000`, the default Highlights handle! By contrast, if Customize Color is **not** opened, the imported `Range` floats stay active up to `ConstrainValue`'s `5.0f` (`5000`) ceiling (`E-0158`).
- **Relates to**: E-0002, E-0045, E-0066, E-0158; H-1, H-8; Q-1, Q-5; issue #52, #53, T-20

### E-0160: `BRColorLabView` maps Red@100 and Orange@0 to identical `H = 0.125f` (`125` raw) and reopens `125` as Orange@0, wraps `Hue = 1000` and `Tint = 0` to Red@0 via `Color.RGBToHSV`, and clamps `TintBar` to `[0.01f, 1.0f]` (`1%` floor)
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-5
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `BRColorLabView.GetMasterColorKey` (`0x08ce67f0`), `BRColorLabView.GetCurAdvanceColorKey` (`0x08ce6910`), `BRColorLabView.OnColorProfileChange` (`0x08ce6050`), and `UnityEngine.Color.RGBToHSV` (`0x0aa46548`), and verified exact IEEE-754 `float32` round-trips across all `swatch` and `Hue`/`Tint` inputs.
- **Observation**: Both `GetMasterColorKey` (`0x08ce67f0`) and `GetCurAdvanceColorKey` (`0x08ce6910`) compute `H = (swatchIdx + hueBar.value) * 45.0f / 360.0f` (`[0x31a1e0]` = `(45f, 360f, -1f, 2f)`): swatch `0` (`Red`) at `hueBar.value = 1.0f` (`100`) and swatch `1` (`Orange`) at `hueBar.value = 0.0f` (`0`) produce the bit-identical `float32` `H = 0.125f` (`125` raw), and swatch `7` (`Magenta`) at `1.0f` (`100`) produces `H = 1.0f` (`1000` raw). When Customize Color opens (`OnColorProfileChange` `0x08ce6050`), `Color.RGBToHSV` (`0x0aa46548`) recovers `(H, S, V)` from the `ColorKey.color` built by `HSVToRGB` (`E-0157`), then `OnColorProfileChange` computes `swatchIdx = (int)(H * 360.0f / 45.0f)` (`fcvtzs` at `0x08ce62bc` and `0x08ce6594`) and `hueSlider = (H - swatchIdx * 45.0f / 360.0f) / 0.125f` (`0x08ce62c8`–`0x08ce62dc`):
  1. `H = 0.125f` (`125` raw) gives `0.125f * 360f / 45f = 1.0f` -> `swatchIdx = 1` (`Orange`), `hueSlider = 0.0f` (`0`), so Red@100 always reopens as Orange@0 (and generally `(swatch k, 100)` reopens as `(swatch (k+1) mod 8, 0)`).
  2. `Hue = 1000` (`H = 1.0f`, `S > 0`) wraps in `HSVToRGB` (`sector = 6`) to pure Red `(1, 1-S, 1-S)`, for which `RGBToHSV` returns `H = 0.0f` (`swatchIdx = 0`, `hueSlider = 0.0f`); touching the zone in Customize Color and saving re-exports `0` instead of `1000`.
  3. `Tint = 0` (`S = 0`) produces `(1, 1, 1)`, for which `RGBToHSV` returns `(H = 0, S = 0, V = 1)`, resetting any non-zero `Hue` stored alongside `Tint = 0` to Red@0 in the UI.
  4. For both `TintBar` (`0x08ce62ec`–`0x08ce62fc`) and `AdvancedTintBar` (`0x08ce65cc`–`0x08ce65dc`), `OnColorProfileChange` explicitly clamps `S` to `[0.01f, 1.0f]` (`0.01f` at `.rodata` `0x3be190`) before `set_value`, placing the Tint slider at `1%` (`0.01f`, `10` raw) even when a neutral zone (`Tint = 0`) is loaded! (`SaveToLocal_New` only overwrites groups when the user interacts with that panel and confirms save.)
- **Location**: `libunity.so` VAs `0x08ce6288`–`0x08ce6368`, `0x08ce6568`–`0x08ce6648`, `0x08ce67f0`–`0x08ce6a2c`, `0x0aa46548`–`0x0aa466fc`; `.rodata` `0x31a1e0` (`45f, 360f, -1f, 2f`), `0x3be190` (`0.01f`)
- **Excerpt**:
  ```
  0x08ce6290: bl   #0x0aa46548           ; Color.RGBToHSV(master.color, out H, out S, out V)
  0x08ce62b4: fmul s1, s0, s1            ; H * 360.0f
  0x08ce62b8: fdiv s1, s1, s8            ; / 45.0f
  0x08ce62bc: fcvtzs w23, s1             ; swatchIdx = (int)(H * 360f / 45f)  (0.125f -> 1)
  0x08ce62d8: fsub s0, s0, s1            ; H - swatchIdx * 0.125f
  0x08ce62dc: fdiv s1, s0, s2            ; hueSlider = rem / 0.125f
  0x08ce62ec: fcmp s1, s0                ; TintBar clamp against s0 = 0.01f ([0x3be190])
  0x08ce62f0: fcsel s0, s1, s0, pl       ; S = max(S, 0.01f) -> 1% floor!
  ```
- **Interpretation**: Directly answers the hue-wrap and swatch-boundary questions in **Q-5** (`H-2`, `#53`) at L3: every swatch boundary `125 * k` (`k = 1..7`) belongs canonically to swatch `k` at slider `0` when reopened, `k = 8` (`1000`) wraps to `(0, 0)`, `Tint = 0` erases `Hue` on `RGBToHSV` readback because achromatic `(1, 1, 1)` carries zero hue, and `OnColorProfileChange` imposes a `0.01f` (`1%` / `10` raw) lower clamp on `TintBar` / `AdvancedTintBar`.
- **Relates to**: E-0044, E-0046, E-0157; H-2; Q-5; issue #53

### E-0161: `GameCommon.UIRichSlider` routes bar tap and drag identically through `ScreenToValue`, formats only its display `UILabel` in `OnDigitChange`, and `SaveToLocal_New` / `SaveColorKeyToPrefs` quantize `float32 * 1000f` via `fcvtzs` truncation toward zero
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-5
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain `il2cpp` methods `UIProgressBar..ctor` (`0x089a56d8`), `UIProgressBar.get_value` (`0x089a5b84`), and `GameCommon.UIRichSlider` methods `OnStart` (`0x0c5f3338`), `Update` (`0x0c5f7860`), `OnDigitChange` (`0x0c5f82cc`), `OnPressLeftBtn`/`OnPressRightBtn` (`0x0c5f87a4`/`0x0c5f884c`), `OnDragStart`/`OnDragForeground`/`OnPressBackground`/`OnDragBackground` (`0x0c5f8ca8`–`0x0c5f930c`), plus `SaveToLocal_New` (`0x0bbafcd0`) and `SaveColorKeyToPrefs` (`0x0bbb01e8`, XOR `0x9E` under `E-0061`).
- **Observation**: Every slider in `BRColorLabView` (`td=3265`) has field type `GameCommon.UIRichSlider` (`td=7554`, subclass of `UISlider` -> `UIProgressBar`). Its input, label, and persistence paths separate cleanly:
  1. **Tap vs drag vs `+/-`:** `OnPressBackground` (`0x0c5f8fac`), `OnDragBackground` (`0x0c5f91f8`), and `OnDragForeground` (`0x0c5f8d9c`) all convert touch coordinates via `UIProgressBar.ScreenToValue` -> `set_value` (`0x089a6340`). `UIProgressBar.get_value` (`0x089a5b84`) returns raw continuous `mValue` when `numberOfSteps <= 1` (`0x089a5b90`), or `round(mValue * (numberOfSteps - 1)) / (numberOfSteps - 1)` when `numberOfSteps >= 2`. Holding `-` (`mLeftBtn`, `+0x80`) or `+` (`mRightBtn`, `+0x88`) fires immediately on press (`mNextRespondPressTime = realtimeSinceStartup`, `0x0c5f8804`/`0x0c5f88ac`) and repeats every `0.1f` s (`0x3dcccccd` at `0x0c5f7aec`), adding `±mPressDeltaValue = ±1.0f / (mDigitRange - mMinDigitRange)` (`0x0c5f3800`–`0x0c5f3810`, i.e., `±0.01f` for a `0..100` range or `±0.005f` for `-100..100`).
  2. **Display rounding is label-only:** `OnDigitChange` (`0x0c5f82cc`) computes `raw = get_value() * (mDigitRange - mMinDigitRange) + mMinDigitRange`: if `mRoundDown` (`+0x92`, set in `OnStart` `0x0c5f381c` iff `DigitValueStep == 1`) is true, it truncates `raw` via `fcvtzs` (`0x0c5f83cc`), else it snaps to `DigitValueStep` via `floorf(x + 0.5f)` (`Mathf.RoundToInt`, `0x0c5f8370`–`0x0c5f83c4`), and writes only to `mValueLabel.set_text` (`0x0c5f8614`). `BRColorLabView.GetMasterColorKey` / `GetCurAdvanceColorKey` read `UIProgressBar.get_value()` (`0x089a5b84`), **never** the rounded label int.
  3. **Save truncation vs verbatim Share:** When saving from Customize Color, `SaveToLocal_New` (`0x0bbafcd0`, `0x0bbafeac`–`0x0bbaff00`) and `SaveColorKeyToPrefs` (`0x0bbb01e8`, `0x0bbb0368`–`0x0bbb051c`) multiply each `float32` by `1000.0f` (`[0x3bd008]`) and convert with `fcvtzs` (truncate toward zero), **not** `RoundToInt`. If a slot is imported via `ApplyPlanProfileCode` and re-exported via `OnShareBtnClick` without saving in Customize Color, all 22 ints stay bit-for-bit identical (`E-0155`); if Customize Color saves untouched non-slider-aligned ints (`numberOfSteps == 0`), `HSV -> RGB -> HSV` + `fcvtzs(x * 1000f)` preserves most values (`21`, `77`, `125`, `1013`), shifts 15 scalars in `[-1000..2000]` by `-1` toward zero (`±251, ±253, ±502, ±506, ±511, 1004, 1009, 1012, 1017, 1022`), and shifts rare `(Hue, Tint)` pairs by `1` ulp (e.g., `(333, 77) -> (332, 77)`).
- **Location**: `libunity.so` VAs `0x089a5b84`–`0x089a5be0`, `0x0bbafeac`–`0x0bbaff04`, `0x0bbb0368`–`0x0bbb0520`, `0x0c5f37e8`–`0x0c5f3834`, `0x0c5f7860`–`0x0c5f7b04`, `0x0c5f82cc`–`0x0c5f8624`, `0x0c5f87a4`–`0x0c5f930c`
- **Excerpt**:
  ```
  0x0c5f3808: sub  w8, w8, w9            ; mDigitRange - mMinDigitRange
  0x0c5f380c: scvtf s0, w8
  0x0c5f3810: fdiv s0, s1, s0            ; mPressDeltaValue = 1.0f / span
  0x0c5f381c: cmp  w8, #1                ; DigitValueStep == 1?
  0x0c5f3820: cset w8, eq                ; -> mRoundDown = true
  ...
  0x0c5f83cc: fcvtzs w21, s8             ; mRoundDown: truncate label int toward 0
  ...
  0x0bbb0368: fmul s0, s8, s9            ; SaveColorKeyToPrefs: hue * 1000.0f
  0x0bbb036c: fcvtzs w23, s0             ; truncate toward 0 (not RoundToInt!)
  ```
- **Interpretation**: Resolves the code half of **Q-5** (`#53`): bar tap and bar drag share the exact same `ScreenToValue` -> `set_value` pipeline (so tap vs drag never differ in quantization), `+`/`-` steps by `1` display unit per `0.1s`, `OnDigitChange` only formats the text label, and `SaveToLocal_New` / `SaveColorKeyToPrefs` truncate `float32 * 1000f` via `fcvtzs`. Because `BRColorLabView`'s prefab lives inside hashed Unity bundles (`E-0012`, `E-0092`), the serialized inspector values of `UIProgressBar.numberOfSteps` (`0` continuous vs `101`/`201` stepped) and `UIRichSlider.DigitValueStep` remain the sole L1 in-game check in `#53`: dragging a Tint slider and re-exporting immediately distinguishes continuous (`numberOfSteps <= 1`, yielding non-multiples of `10` like `176`/`131` seen in `E-0040`) from stepped (`numberOfSteps = 101`, yielding multiples of `10` only).
- **Relates to**: E-0040, E-0044, E-0061, E-0064, E-0155, E-0160; H-2; Q-5; issue #53


### E-0162: A second, independent pass over A-1.2 reproduces E-0154's decode table, E-0149/E-0150's instruction claims and E-0152's two call sites exactly, confirms the `(1, 2, 5, 5)` bounds vector, and finds two cited `.rodata` addresses that do not hold the constants they are quoted for
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-0, Q-1
- **Artifact**: A-1.1 `base.apk` → `assets/bin/Data/Managed/Metadata/global-metadata.dat` (63,951,972 bytes, SHA-256 `4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.2 `split_config.arm64_v8a.apk` → `lib/arm64-v8a/libunity.so` (274,610,392 bytes, SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Rebuilt the two splits with `scripts/assemble_apk.sh` (both verified against the A-1.1/A-1.2 hashes) and extracted the two member files with Python's `zipfile`, hashing while streaming; nothing was patched, run or repackaged. VA → file offset from the ELF's own `PT_LOAD` headers (`pyelftools`-free): the first `PT_LOAD` maps VA `0x0` at file offset `0x0` with `filesz 0xf040d10`, so VA equals file offset for every address cited below. E-0061's XOR `0x9E` applied only where `(VA & 0xF000) ∈ {0x0000, 0x1000, 0x2000, 0xF000}`. Decoding with Capstone 5.0.7 (`CS_MODE_ARM`) in a throwaway venv (`workspace/tools/venv`), body sizes taken from the entries under test rather than re-derived. BL call-site census by masking every word with the `BL` opcode and sign-extending `imm26` in NumPy 2.4.6, chunked at 4 MiB over the executable `PT_LOAD`. Metadata literals by `grep -a` and Python `re` over the plaintext file. Reproduction scripts are in `workspace/` (git-ignored): `verify_e0123.py`, `verify_e0118.py`, `bl_callers.py`, `const_loads.py`, `rodata_check.py`.
- **Observation**: Word-wise / linear decode counts, counted the way E-0154 counts them:
  | Function | VA | Insns | Raw word-wise | XOR word-wise | Raw linear | XOR linear |
  | --- | --- | --- | --- | --- | --- | --- |
  | `GetPlanProfileCode` | `0xbbb088c` | 979 | 115/256 | 256/256 | 0 | 979/979 |
  | `ApplyPlanProfileCode` | `0xbbb17d8` | 1,410 | 101/256 | 256/256 | 0 | 1,410/1,410 |
  | `ConstrainKeys` | `0x9982f88` | 98 | 43/64 | 64/64 | 2 | 98/98 |
  | `op_Multiply` | `0xaac08d4` | 5 | 17/64 | 64/64 | 0 | 5/5 |
  | `GetMasterColorKey` (control) | `0x8ce67f0` | 128 | 128/128 | 128/128 | 128 | 128 |
  | `CalculateShaderUniformData` (control) | `0x9983504` | 128 | 128/128 | 128/128 | 128 | 128 |
  Seed-1 random bytes: 1,466/4,096 words decode word-wise (36%). The 979 instructions of `GetPlanProfileCode` end exactly at `0xbbb17d8`, the first instruction of `ApplyPlanProfileCode`, and the 1,410 instructions of `ApplyPlanProfileCode` end at `0xbbb2de0`. In `0xbbb17d8`: 195 `bl`, of which exactly 22 target `0xa93cf68` (the parse helper) and 22 target `0x9ac74d8` (`SetCurrentPlayerInt`); 21 immediate compares, with immediate values `1`–`21` and nothing else; the quoted instructions at `0xbbb19d4`, `0xbbb19d8`, `0xbbb19dc`, `0xbbb1a20`, `0xbbb1a24`, `0xbbb2894`, `0xbbb2998`, `0xbbb2a38`, `0xbbb2b10` and `0xbbb2b14` reproduce verbatim; `0xbbb192c` is `mov w21, wzr` and `0xbbb1930` is `and w0, w21, #1`; `0xbbb2b10`–`0xbbb2bb8` holds 22 two-instruction `str wzr, [sp, #0xc]` / `b` stubs (45 instructions through `0xbbb2bc0`). Whole-segment BL census: `ApplyPlanProfileCode` has exactly 2 call sites, `0xe69d8e0` and `0xe7b3040`; `GetPlanProfileCode` 2 (`0xe69d1cc`, `0xe7b28b0`); `ConstrainKeys` 1, at `0x9983550` inside `CalculateShaderUniformData`. `ConstrainKeys` ends at `0x9983110`, where `ConstrainValue`'s prologue begins, and that body's clamp is 4-lane: `adrp x8,#0x314000; ldr q1,[x8,#0xaf0]` reads `(1.0, 2.0, 5.0, 5.0)`, `fcmgt`/`bit` twice (min then max). Metadata literals present: `LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP1`, `…_TIP2`, `MP_PlanProfiles`, `DMZ_PlanProfiles`, `PlanProfiles`, `{0}_ProfileIdx`, `{0}{1}_Profile{2}`, `{0}_Range0`, `{0}_Bright3`, plus two template shapes no entry has cited — `{0}PlanProfiles{1}_ProfileIdx` (file offset `0xbfd90`, next to `{0}PlanProfiles{1}` at `0xbfcf4`) and the identifier-table strings `MP_PlanProfiles{0}_ProfileIdx` / `DMZ_PlanProfiles{0}_ProfileIdx` (`0x248845`–`0x248880`). Two cited constants do not match: `.rodata` `0x3bd008` holds `(1.12e-44, 6.31e-44, −460.0, 450.0)` as floats, not `1000.0f` (which sits at `0x3bd430`, `0x3becf8` and elsewhere); `.rodata` `0x31a1e0` holds `(0.125, 2.0, −1.0, 1.0)`, not `(45.0, 360.0, −1.0, 2.0)` (`45.0f` is at `0x3bd2dc`, `360.0f` at `0x3b9628`).
- **Location**: `libunity.so` VAs listed above and `0x9983110`–`0x9983270`; `.rodata` `0x314af0`, `0x31a1e0`, `0x3bd008`, `0x3bd2dc`, `0x3bd430`, `0x3b9628`; `global-metadata.dat` offsets `0xbfba0`–`0xbfdc0`, `0x2466ea`, `0x248836`
- **Excerpt**:
  ```
  0xbbb17d8 XOR:  ff c3 01 d1 fe 0b 00 f9      sub sp, sp, #0x70 ; str x30, [sp, #0x10]
  0x9983170:      ldr  q1, [x8, #0xaf0]         ; 0x314af0 = 1.0, 2.0, 5.0, 5.0
  0x998317c:      fcmgt v2.4s, v0.4s, v1.4s
  0x9983184:      bit  v0.16b, v1.16b, v2.16b  ; v0 = min(v0, bound)
  0x248836:       ...FunctionEnablePlanProfiles{0}_ProfileIdxMP_PlanProfiles{0}_ProfileIdx
  0x248880:       ...rofiles{0}_ProfileIdxDMZ_PlanProfiles{0}_ProfileIdxiPhone12,E...
  0xbfd90:        ...ORLAB_PreCloseAskLOC_COLORLAB_CONFIRM{0}PlanProfiles{1}_ProfileIdx...
  ```
- **Interpretation**: This is a second view (AGENTS.md rule 8) of work that was already on two branches but off `main`, and it agrees with the parts of it that were checked here: E-0154's decode table reproduces to the word, including its claim that the raw figures sit in the same band as random bytes and that the transform is total once E-0061's rule is applied; E-0149's chaining and failure stubs, E-0150's "no other immediate bound", E-0151's helper and E-0152's two call sites all hold as written. The `ConstrainValue` body adds a detail: the `(bri, sat, minLuma, maxLuma)` cap E-0052 recorded is one 4-lane `min` against `(1, 2, 5, 5)`, which is why the four Range thresholds share the `5.0` ceiling (Q-3, H-8). Two limitations should be recorded rather than glossed over. (1) The `[0x3bd008]` citation in E-0157 and E-0161 and the `[0x31a1e0]` citation in E-0160 do not reproduce: the constants are elsewhere in `.rodata`, so those addresses are approximate or mis-summed from an `adrp`/`ldr` pair. The maths in those entries is not re-derived here, so this entry neither confirms nor refutes it — it says only that a reader must not trust those two addresses. (2) The uncited `{0}PlanProfiles{1}_ProfileIdx` and `DMZ_{0}PlanProfiles{1}` templates, beside the identifier strings `MP_PlanProfiles{0}_ProfileIdx` and `DMZ_PlanProfiles{0}_ProfileIdx`, suggest a second key-composition shape where the mode prefix (`MP_`/`DMZ_`) is passed and `PlanProfiles` is added by the template, rather than passing the whole `MP_PlanProfiles` string (E-0153/E-0155). Both shapes exist as literals; which call sites use which is not read here and is a lead, not a finding.
- **Relates to**: E-0052, E-0061, E-0075, E-0149 to E-0161; H-1, H-8; Q-0, Q-1, Q-3; issue #52; the two `.rodata` citations flagged here are resolved in E-0163
### E-0163: The `×1000` and `÷360` factors are compiled immediates and the `45` is a serialized field, not `.rodata` constants — which corrects the citations but also confirms E-0160's hue formula and E-0044's 8 × 45° geometry
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-5
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Follow-up to E-0162, which could not reproduce two `.rodata` citations. Read the relevant bodies end to end with Capstone 5.0.7 (`CS_MODE_ARM`) and tracked how every float constant is materialised — `adrp` + `ldr` with the page computed from the `adrp` immediate, register-form `fmov` (`mov wN, #bits` then `fmov sM, wN`), immediate-form `fmov`, or a load from an instance field — then dumped the bytes at each cited `.rodata` address as four `float32`s. All four functions sit on plain pages (no XOR), so no transform was applied to them. Reproduction: `workspace/const_scan2.py`, `const_scan3.py`, `find_imm_consts.py`, `dump.py` (git-ignored).
- **Observation**: `1000.0f` (`0x447a0000`) is never read from `.rodata` in these paths; it is built in a register at every use, `mov w8, #0x447a0000` … `fmov s1, w8`. Sites: `SaveToLocal_New` `0xbbaff0c`→`0xbbaff14`, `0xbbaff64`→`0xbbaff6c`, `0xbbaffbc`→`0xbbaffc4`, `0xbbb0014`→`0xbbb001c`; `SaveColorKeyToPrefs` `0xbbb02ec`→`0xbbb02f8`; `LoadColorKeyFromPrefs` `0xbbb064c`→`0xbbb0654`, `0xbbb06e0`→`0xbbb06e8`, `0xbbb073c`→`0xbbb0740`. `360.0f` (`0x43b40000`) is built the same way in four places: `GetMasterColorKey` `0x8ce6838`→`0x8ce6850`, `GetCurAdvanceColorKey` `0x8ce6958`→`0x8ce6970`, and twice in `OnColorProfileChange` (`0x8ce611c`→`0x8ce6128`, `0x8ce6378`→`0x8ce6384`). `45.0f` does not occur as an immediate or a load anywhere in those bodies; the swatch pitch is the instance field `this+0x24c` (`ldr s0, [x19, #0x24c]`, `scvtf`), and the swatch offset is `this+0x260` / `this+0x264` (`GetCurAdvanceColorKey`). Forward (`GetMasterColorKey`, `0x8ce6820`–`0x8ce6854`): `((hueBar.get_value() + (int)this+0x260) × (int)this+0x24c) / 360.0f`. Inverse (`OnColorProfileChange`, `0x8ce6110`–`0x8ce6150`): `bl Color.RGBToHSV`, then `((H × 360.0f) / (int)this+0x24c)`, truncated by `fcvtzs w21` with the negated integer kept alongside. The Tint clamp is as E-0160 describes it: `0x8ce62f4 adrp x8,#0x3be000`, `0x8ce62f8 ldr s2,[x8,#0x190]` reads `0.01f`, and `0x8ce6300`–`0x8ce630c` apply `min(S, 1)` then `max(S, 0.01)`. `.rodata` `0x31a1e0` does hold `(0.125, 2.0, −1.0, 1.0)` — the 1/8 swatch pitch, the `×2` saturation scale and the `−1…1` brightness range. The instructions at the addresses E-0160 prints for that excerpt are different: `0x8ce62b4` is `fcsel s1, s1, s0, gt` and `0x8ce62bc` is `fcsel s8, s2, s1, mi`, while the `fcvtzs` pairs of that method sit at `0x8ce6144`/`0x8ce6148` and `0x8ce63a0`/`0x8ce63a4`.
- **Location**: `libunity.so` VAs `0x8ce60f0`–`0x8ce6160`, `0x8ce6280`–`0x8ce6310`, `0x8ce6360`–`0x8ce63b0`, `0x8ce67f0`–`0x8ce68b0`, `0x8ce6910`–`0x8ce6a30`, `0xbbaff08`–`0xbbb0020`, `0xbbb01e8`–`0xbbb0310`, `0xbbb0548`–`0xbbb0744`; `.rodata` `0x31a1e0`, `0x3be190`
- **Excerpt**:
  ```
  0xbbb02ec: mov  w8, #0x447a0000        ; 1000.0f as a bit pattern, not a .rodata load
  0xbbb02f8: fmov s1, w8
  0xbbb0308: fmul s0, s0, s1             ; hue * 1000.0f
  0xbbb030c: fcvtzs w2, s0               ; truncate toward zero for SetCurrentPlayerInt
  0x8ce611c: mov  w9, #0x43b40000        ; 360.0f as a bit pattern
  0x8ce6124: ldr  s0, [x19, #0x24c]      ; the swatch pitch, a serialized field
  0x8ce6134: scvtf s0, s0
  0x8ce613c: fmul s1, s10, s1            ; H * 360.0f
  0x8ce6140: fdiv s0, s1, s0             ; / pitch
  0x8ce6148: fcvtzs w21, s0              ; swatchIdx = (int)(H * 360 / pitch)
  0x8ce62f8: ldr  s2, [x8, #0x190]       ; 0x3be190 = 0.01f (Tint floor)
  0x8ce6300: fcmp s1, s0                 ; min(S, 1)
  0x8ce6308: fcmp s1, s2                 ; max(S, 0.01)
  ```
- **Interpretation**: Both citations E-0162 flagged resolve, and differently from what was written. The `×1000` and `÷360` factors are compiled immediates, so E-0157/E-0161's `[0x3bd008]` has no referent and should read "a `mov`/`fmov` immediate"; and E-0160's `(45, 360, −1, 2)` group is not at `0x31a1e0` (which holds `(0.125, 2, −1, 1)`), because 45 is the serialized swatch pitch at `this+0x24c` and 360 is an immediate. That correction *supports* the maths rather than undermining it: with a pitch of 45 the inverse path is `swatchIdx = (int)(H × 360 / 45)`, and the forward path is `(slider + swatch) × 45 / 360 = (slider + swatch) × 0.125`, which is E-0044's 8 × 45° swatch geometry and E-0160's Red@100 = Orange@0 = 125 boundary seen from the code side. What is *not* confirmed is the excerpt column: the `fcvtzs`/`fmul` lines E-0160 prints under `0x8ce62b4`–`0x8ce62dc` are `fcsel` instructions in A-1, so that block was mis-addressed and should be re-derived before it is quoted. Note the pitch is a *field*, so the 45°-per-swatch spacing is prefab data, not a constant in the binary — a preview should read it from `BRColorLabView`'s serialized value if it is ever needed, and an in-game slider readout (issue #53) is the way to confirm 45 rather than 8-adic spacing.
- **Relates to**: E-0044, E-0052, E-0157, E-0159, E-0160, E-0161, E-0162; H-2; Q-2, Q-5; issue #53

### E-0164: A-1.1 ships no literal neutral/default 22-integer share code and no literal "Invalid Share code" toast text; both are produced at runtime
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.1 (`base.apk`, SHA-256 `938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300`), inner file `assets/bin/Data/Managed/Metadata/global-metadata.dat` (63,951,972 bytes, SHA-256 `4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `scripts/assemble_apk.sh` (code splits only, hash-checked), `unzip -p` for the metadata file, then `python3 scripts/il2cpp_string_census.py <metadata>`, a standard-library IL2CPP v23 header parser (sanity `0xFAB11BAF`, version 23, literal rows `0x108`/`0x82508`, literal data `0x82610`/`0x2478EC`, 66,721 8-byte rows of `uint32 length, int32 dataIndex`). Regexes `^-?\d{1,6}(?:_-?\d{1,6}){21}$` and `^-?\d+(?:_-?\d+)+$` over every decoded literal, plus whole-file byte counts for `Invalid Share`, `share code` and `0_1_30_300_1000_1500`. Cross-check: `strings -n 4 <metadata> | grep -E '^[0-9]+(_[0-9]+){15,}$'` returns 0 hits. REA 6.10.1 `inspect-il2cpp-metadata` refuses this file (`unsupported-version: metadata version 23 is not supported; versions 24, 27, 29, 31, 39 are decoded`), so the census is stdlib Python 3.11.2 rather than REA (E-0020). `python3 scripts/il2cpp_string_census.py --selftest` passes.
- **Observation**: All 66,721 decoded literals were examined; 0 match a 22-part numeric `_` string and 0 contain `Invalid Share`. Whole-file byte counts: `Invalid Share` 0, `0_1_30_300_1000_1500` 0, `share code` 2 (both diagnostic log strings, not a toast), and 0 runs of 22 `_`-joined integers anywhere in the 63,951,972 bytes. Only 10 literals are any numeric `_` string, the longest 3 parts (`0_0_0`, `02_04_01`, `5_110`). What is present instead is the 22 per-field `PlayerPrefs` key templates and the two Apply-toast localization keys:
```
{0}_ProfileIdx
{0}{1}_Profile{2}
{0}_Range0
{0}_Range3
{0}_Master0
{0}_Master3
{0}_Dark0
{0}_Dark3
{0}_Middle0
{0}_Bright3
LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP1
LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP2
```
- **Location**: literal rows 7391–7412 (text offsets `0x0bfb9d`–`0x0bfc81`) and rows 52010–52011 (`0x246712`, `0x246739`); IL2CPP header at file offset `0x0`.
- **Interpretation**: The neutral/default code is not shipped as data; it is assembled at runtime from the 22 per-field defaults (E-0156) through the key templates above (E-0063), so a generator cannot read a "default code" out of A-1.1 — it must use the documented per-field defaults. The L1 toast (E-0065) is a localized string resolved from `LOC_SSV_SYSTEM_GRAPHIC_STYLE_APPLY_TIP1` (E-0152), not a metadata literal. This is a negative finding about A-1.1 only; it says nothing about downloaded locale or config assets. Falsifier: any literal matching the 22-part regex, or containing the toast text.
- **Relates to**: H-1; E-0063, E-0065, E-0152, E-0156; issue #52

### E-0165: A-1.1's nine `PlanProfiles` literals form three key-template families with only `MP_` and `DMZ_` prefixes; no PvE or BR prefix ships
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.1 (`base.apk`, SHA-256 `938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300`), inner file `assets/bin/Data/Managed/Metadata/global-metadata.dat` (SHA-256 `4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `python3 scripts/il2cpp_string_census.py <metadata>` (the E-0164 v23 literal census), plus whole-file byte counts for `PVE_PlanProfiles`, `BR_PlanProfiles` and `PlanProfiles`. Row indices and text offsets come from the literal row table (`uint32 length, int32 dataIndex`).
- **Observation**: Exactly 9 literals contain `PlanProfiles`, in three disjoint row groups: rows 7413/7417/7430 (text `0x0bfc8c`, `0x0bfcf1`, `0x0bfd8d`), rows 52007–52009 (`0x2466e7`–`0x246702`), and rows 52309–52311 (`0x248836`–`0x24886d`). The raw metadata contains `PlanProfiles` 11 times, `PVE_PlanProfiles` 0 times and `BR_PlanProfiles` 0 times. The only mode-qualified forms are `MP_` and `DMZ_`.
- **Location**: IL2CPP v23 string-literal data, offsets listed above.
- **Excerpt**:
```
{0}PlanProfiles
{0}PlanProfiles{1}
{0}PlanProfiles{1}_ProfileIdx
MP_PlanProfiles
PlanProfiles
DMZ_PlanProfiles
PlanProfiles{0}_ProfileIdx
MP_PlanProfiles{0}_ProfileIdx
DMZ_PlanProfiles{0}_ProfileIdx
```
- **Interpretation**: Extends E-0153 (which read three prefixes from one Apply call site) to a whole-metadata census: the same two mode prefixes plus the bare key are the only ones shipped, so PvE and BR share the bare `PlanProfiles` namespace and there is no fourth prefix for a generator to look for. Which controller owns each of the three template families was not traced (L2 only); that remains a cheap follow-up. Falsifier: any `PVE_`/`BR_`/other-prefixed `PlanProfiles` literal in A-1.1.
- **Relates to**: H-1; E-0063, E-0153, E-0155; issue #52

### E-0166: All four shipped `SetACESParam` copies load the `0.14` ACES scale and the `0.001` white-point offset from `.rodata`, not from compiled immediates, and the pool holds no default coefficient quadruple
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`, SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`), inner file `lib/arm64-v8a/libunity.so` (274,610,392 bytes, SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/assemble_apk.sh`, `unzip -p` for `libunity.so`; `lief` 1.0.0 ELF section table (`.rodata` VA=offset `0x30e0e0`, size `0x8ce5e0`; `il2cpp` VA=offset `0x450d0dc`, size `0xab32554`, so VA equals file offset). `python3 scripts/arm64_page_disasm.py <so> 0x99631ec 0x100` (Capstone 5.0.9, `CS_ARCH_ARM64`), repeated at `0x9966c68`, `0xb8146fc`, `0xb815454`; `--float 0x3bdd84` etc. reads the float32s. E-0061's published page rule (`(VA>>12)&0xF` in `{0,1,2,15}` means stored XOR `0x9E`) was calibrated on `op_Multiply` `0xaac08d4`, which decodes to `fmul s2, s2, s4` … `ret` only under the XOR (E-0091); the four setter bodies sit on plain pages and need no XOR. `python3 scripts/arm64_page_disasm.py --selftest` passes. Cross-check: four independent setter bodies, the `Vector4 × float` callee, the `.rodata` bytes, and E-0051's shader read.
- **Observation**: Each body loads the settings' four floats from `[xN+0x50]`/`[xN+0x58]`, then in copy A:
```
09963230  c852fbd0     adrp      x8, #0x3bd000
0996323c  04854dbd     ldr       s4, [x8, #0xd84]
09963244  a4754594     bl        #0xaac08d4
09963290  c852fbf0     adrp      x8, #0x3be000
09963298  01794bbd     ldr       s1, [x8, #0xb78]
099632a4  0828211e     fadd      s8, s0, s1
```
`0x3bdd84` holds `0x3e0f5c29` = `0.14f`; `0x3beb78` holds `0x3a83126f` = `0.001f`; callee `0xaac08d4` is `Vector4 × float` (E-0091). The identical `ldr s4, [x8,#0xd84]` / `ldr s1, [x8,#0xb78]` / `fadd` sequence is at `0x9966cc8`/`0x9966cf4`/`0x9966d08` (copy B), `0xb814754`/`0xb814780`/`0xb814794` (variant C) and `0xb8154b0`/`0xb8154e0`/`0xb8154f4` (variant D). A `.rodata` census finds `0.14f` at 9 addresses and `0.001f` at 10; the window `0x3bdd60`–`0x3bdd9c` holds unrelated scalars (`0.134`, `0.12`, `0.4196`, `-10.6`, `0.7722`, `352.18`, `-0.236`, `1.2055`) and no `(a,b,c,d)` quadruple. Context only, not traced to a call site here: `1/2.2` as float32 `0x3ee8ba2f` occurs at `0x3bdd38`, while the rounded `0.4545f` (`0x3ee8b439`) occurs 0 times.
- **Location**: VAs `0x99631ec`, `0x9966c68`, `0xb8146fc`, `0xb815454`; `.rodata` `0x3bdd84`, `0x3beb78`, `0x3bdd38`.
- **Interpretation**: Confirms E-0056's algebra at instruction level and settles E-0163's immediate-vs-`.rodata` question for this path: the tone-map scale and white-point offset are authored `.rodata` float32s, not compiled immediates. A code-derived preview should therefore not treat `0.14` as a fitted parameter, and should use `pow(1/2.2)` rather than a rounded `0.4545` (E-0051). No default `(a,b,c,d)` is co-located with them, consistent with the coefficients being settings data (E-0056, E-0089). The `1/2.2` constant's consumer was not traced, so that clause is L2 context, not an L3 claim. No new encryption work: the only XOR applied was E-0061's already-published page rule on an already-documented body.
- **Relates to**: H-3; E-0051, E-0056, E-0091, E-0163; Q-2

### E-0167: Post-process command-buffer setup has a final `SetupCopyDeviceCommand` tail call
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: supported
- **Question**: Q-2, Q-4
- **Artifact**: A-1.1 `assets/bin/Data/Managed/Metadata/global-metadata.dat`; A-1.2 `lib/arm64-v8a/libunity.so`
- **Method**: Reassembled and hash-verified the splits; inspected the plain AArch64 page at VA `0x9a2d37c` with Capstone 5.0.7. Independently resolved each direct target through A-1.2's dynamic relocation addends, the E-0043 method-pointer table and A-1.1's 42-byte method rows and string table. This cross-check identifies the callees by metadata rather than guessing from the disassembly.
- **Observation**: On the direct path past two early-return guards (`ldrb` at object offsets `0x330` and `0x358`, each followed by `cbnz` to return), `SetupCommandBuffer` calls `HasWorldEffect` (`0x9a2d3b0`), `SetupCameraRT` (`0x9a2d40c`), `ClearCommandBuffers` (`0x9a2d414`), `UpdatePPCameraDepth` (`0x9a2d41c`), `SetupWorldCommandBuffer` (`0x9a2d42c`), `SetupUICommandBuffer` (`0x9a2d434`) and `SetupPostAllCommandBuffer` (`0x9a2d43c`), then restores its frame and branches to `SetupCopyDeviceCommand` (`0x9a2d44c`). `HasWorldEffect`'s result is masked to one bit and passed to both `SetupCameraRT` and `SetupWorldCommandBuffer`; the latter also receives zero in `w2`. An additional branch at the method entry can select an alternate path, which was not analysed. Intermediate runtime helper calls can occur between the named calls.
- **Location**: `libunity.so` VAs `0x9a2d37c`–`0x9a2d490`; pointer table `0xf4c9848`; metadata method table `0xc9f148`.
- **Excerpt**:
  ```
  0x9a2d42c: bl  #0x9a22110    ; SetupWorldCommandBuffer
  0x9a2d434: bl  #0x9a2c3fc    ; SetupUICommandBuffer
  0x9a2d43c: bl  #0x9a2d494    ; SetupPostAllCommandBuffer
  0x9a2d44c: b   #0x9a2db64    ; SetupCopyDeviceCommand
  ```
- **Interpretation**: This is the order in which setup functions are invoked on that direct path, including the easily missed final tail call. It is not evidence that the GPU executes those buffers in that order, nor does it establish bloom/DoF/sharpen/AA order, screen coverage, or whether a UI or ADS overlay is graded. Those questions remain in #54; E-0067's owner observation and E-0071's shader-level bloom result remain separate evidence.
- **Relates to**: E-0043, E-0067, E-0071; issue #54, #77; T-26

### E-0168: Complete `CODM/PostEffect/Uber` (`path_id=26`) GLES3 fragment pass & keyword order: pre-BCGS linear compositing, BCGS + exposure + ACES + `pow(1/2.2)`, post-ACES gamma-space `CornerVignette` and `ALPHA_IS_GRAY`, and zero sharpening/FXAA inside `Uber`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3, Q-6
- **Artifact**: A-1 (split A-1.4: `assets/AssetBundle/base/AssetBundle_base_0.pak` → `CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=26`)
- **Method**: Reconstructed `CAB-868ac26fe1c0428efea1a226b42fe77f` (`118,819,780` bytes, `357` Shader objects) from `AssetBundle_base_0.pak` (`pyooz 0.0.8` + LZ4 UnityFS) and decoded all `1,728` GLES3 fragment programs across all `3` passes and `595` unique keyword sets inside `CODM/PostEffect/Uber` (`path_id=26`, `SZSK`/zstd).
- **Observation**: The `1,728` GLES3 fragment programs of `CODM/PostEffect/Uber` partition into three structural passes: Pass 0 (`prog#0`–`575`: `448` variants with BCGS + ACES + vignette and `128` `ONEPASS_TONEMAPPING` variants without BCGS/ACES, still retaining vignette), Pass 1 (`prog#1152`–`1727`: `576` plain passthrough copies `SV_Target0 = texture(_MainTex, uv)`), and Pass 2 (`prog#1728`–`2303`: `576` passthrough copies writing linear luma `dot(rgb, vec3(0.03968, 0.45802, 0.00610))` to `.w`). Inspecting Pass 0 across all keyword combinations (`prog#2`, `#4`, `#8`, `#24`, `#40`, `#56`, `#80`, `#264`, `#335`) fixes the exact in-shader operation order:
  1. Pre-BCGS UV warp / underwater blend (`USE_OUTUNDERWATER` via `_TwistTex`/`_DistortBump`, or `BELOW_WATER_EFFECT_ON` via `_belowWaterNoiseTex` + `_belowWaterColor`/`_belowWaterFogColor`).
  2. Pre-BCGS linear compositing: `USE_SIMPLE_DOF` (mix `_MainTex` with `clamp(_dofSecTex, 0, 10)` by `_dofBlurMask * _oneMinusDofIntensity`) → `USE_SIMPLE_BLOOM` (+ `USE_BLOOM_DIRT`) / `USE_GAUSSIAN_BLOOM` (unclamped additive) → `USE_GODRAY` (12-tap Bayer-dithered `_GodrayLuminanceTexture` march mixed toward `_MainLightColor * _GodrayColorTint`) → `USE_GRAYSCALE` (lerp by `_LerpRate` toward `dot(rgb, (0.0396819152, 0.45802179, 0.00609653955))`) → `USE_SUNGOLDWHITE` (additive `_SunWhiteMask`/`_GoldMask`/`_WhiteIntensity`, clamped `[0,1]`).
  3. Grade & tonemap block (`if (0.0 >= _OnePassToggle)`): BCGS (`keyLerpData` + `key0`/`key1Delta`/`key2Delta`) → Exposure (`_CameraExposure` or `_CameraExposureTexture` + `_ExposueOffsetValue`) → ACES (`_aces_pack`, `_aces_whitePoint_scalar`) → `exp2(log2(x) * 0.454545468)`.
  4. Post-ACES display-space block: `if (9.99999975e-05 < _CornerVignetteOpacity)` radial `smoothstep` mix toward `_CornerVignetteColor`, followed by `ALPHA_IS_GRAY` writing display-space Rec.601 luma `dot(rgb, vec3(0.298999995, 0.587000012, 0.114))` to `SV_Target0.w`.
  No variant in `Uber` contains sharpening or FXAA.
- **Location**: `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id=26` (`SZSK`, GLES3 `prog#2`, `#4`, `#8`, `#24`, `#40`, `#56`, `#80`, `#264`, `#335`, `#1152`, `#1728`)
- **Excerpt**:
  ```glsl
  // prog#335 checkpoints (EXPOSURE_WITH_TEXTURE, USE_SIMPLE_BLOOM, USE_BLOOM_DIRT,
  //                       USE_SIMPLE_DOF, USE_GODRAY, USE_OUTUNDERWATER, ALPHA_IS_GRAY):
  line  12: u_xlat10_0.xy = texture(_TwistTex, u_xlat0.xy).xy;              // OutUnderWater
  line  23: u_xlat10_3.xyz = texture(_dofSecTex, vs_TEXCOORD0.xy).xyz;      // SimpleDOF
  line  30: u_xlat0 = _BloomTex_TexelSize.xyxy * vec4(-1.0, -1.0, 1.0, 1.0);// Bloom + Dirt
  line  51: u_xlat3.xy = vec2(..._GodrayLuminanceTexture_TexelSize...);     // Godray
  line  99: u_xlatb3 = 0.0>=_OnePassToggle;                                 // Grade/ACES gate
  line 102: u_xlat16_8.xy = u_xlat16_1.xx * keyLerpData.xz + keyLerpData.yw;// BCGS
  line 109: u_xlat10_3.x = textureLod(_CameraExposureTexture, vec2(0.5), 0.0).x;
  line 115: u_xlat16_4.xyz = _aces_pack.xxx * u_xlat16_3.xyz + _aces_pack.yyy;
  line 123: u_xlat16_0.xyz = exp2(u_xlat16_1.xyz);                          // pow(1/2.2)
  line 126: u_xlatb3 = 9.99999975e-05<_CornerVignetteOpacity;               // Post-ACES vignette
  line 146: u_xlat16_0.w = dot(u_xlat16_0.xyz, vec3(0.299, 0.587, 0.114));  // ALPHA_IS_GRAY
  ```
- **Interpretation**: Extends `E-0050`, `E-0051`, `E-0070`, and `E-0071` to the complete set of in-`Uber` post effects. Underwater distortion/tint, `SimpleDOF`, bloom/bloom-dirt, godrays, grayscale, and flash/sun-gold-white all compose in linear HDR **before** BCGS + ACES, so the player's Graphic Style / Customize Color filter grades them together with the world. By contrast, `CornerVignette` (`_CornerVignetteOpacity`/`_CornerVignetteColor`) executes **after** BCGS + ACES + `pow(1/2.2)` in display space (and still runs in `ONEPASS_TONEMAPPING` variants), so its tint is not shifted by the custom colour grade.
- **Relates to**: E-0050, E-0051, E-0069, E-0070, E-0071, E-0098; Q-2, Q-3, Q-6; issue #80, #54, T-27

### E-0169: `CODPostEffectChain.PostFinalPass` and `DoPostFinalPass*` run `SGSR` sharpening (`path_id=2080`), `SMAA` (`path_id=1736`), and `QNSS` *after* `Uber` in display space; `SGSR` is the sole spatial sharpening shader in A-1.4 (`±23/255` achromatic luma delta)
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-3, Q-6
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`; split A-1.4: `CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=2080, 1736, 4815, 2078`)
- **Method**: Disassembled plain-page `CODPostEffectChain` methods (`PostFinalPass` `0x9a2c00c`, `SetSMAACommad` `0x9a39ecc`, `SelecteAAMethod` `0x9a187ac`, `CanSelectTAA` `0x9a39e74`, `SimpleDof` `0x9a27970`, `LobbyDoF` `0x9a26b60`) and `E-0061`-decoded (`^ 0x9E`) `DoPostFinalPass` (`0x9a427f0`), `DoPostFinalPassWithSGSR` (`0x9a4211c`), `DoPostFinalPassWithQNSS` (`0x9a4143c`), and `DoPostFinalPassWithFRC` (`0x9a423f4`); decoded GLES3 fragments of `SGSR` (`2080`), `SMAA` (`1736`), `TemporalAA` (`4815`), and `LobbyDof` (`2078`), and scanned all `357` Main shaders for sharpening/FXAA.
- **Observation**: Four findings fix the post-effect ordering around `Uber`:
  1. `PostFinalPass` (`0x9a2c00c`) checks `get_UseUber()`, binds `mCurrentRT` (`[+0x140]`) to `ShaderIDs.MainTex` (`+0xc`), and dispatches in priority order: Capture (`DoPostFinalPassWithCapture` `0x9a3c384`) → `m_UseQNSS` (`+0x730` → `DoPostFinalPassWithQNSS` `0x9a4143c`) → `m_UseSGSR` (`+0x71e`, `+0x71f` → `DoPostFinalPassWithBlit` `0x9a41f34` or `DoPostFinalPassWithSGSR` `0x9a4211c`) → `MVDRenderPlugin.isFRCDualOn` (`DoPostFinalPassWithFRC` `0x9a423f4`) → `DoPostFinalPass` (`0x9a427f0`).
  2. `DoPostFinalPassWithSGSR` (`0x9a4211c`) enables `"ALPHA_IS_GRAY"` on `mUberMat` (`0x9a42170`), blits `Uber` into an intermediate LDR RT (`0x9a421b4`–`0x9a4220c`), runs optional `SetupGrabCameraCommand`/`DoPostAllOnSceneRT`, and then blits `m_SGSRMaterial` (`CODM/PostEffect/SGSR`, `path_id=2080`) onto `mDeviceTarget` (`0x9a4232c`–`0x9a4236c`). Across all `357` Main shaders, `SGSR` is the sole spatial sharpening/upscaling shader (no FXAA or CAS shader exists). `SGSR` `prog#0` triggers on green-channel `textureGather` contrast `> 0.0313725509` (`8/255`), computes an edge-directed filter, clamps the delta to `±0.0901960805` (`±23/255`), adds `vec3(delta)` equally to RGB, and clamps to `[0, 1]`.
  3. `DoPostFinalPass` (`0x9a427f0`) checks `HasPostAllEffect`, `HasPostUberEffect`, and `IsUsingSubpixelMorphologicalAntialiasing` (`0x9a39e0c`): if SMAA is enabled, it blits `Uber` **first** into `GetNextRT()`, runs optional `SetupGrabCameraCommand`/`DoPostAllOnSceneRT`, and tail-calls `SetSMAACommad` (`0x9a39ecc` at `0x9a42b2c`, enabling `_RECALCULATE_LUMA` on `SubpixelMorphologicalAntialiasing` `path_id=1736`) onto `mDeviceTarget`. `DoPostFinalPassWithQNSS` likewise blits `Uber` first (`0x9a41610`–`0x9a416a4`) before QNSS output.
  4. `AntiAliasingMode` (`td=19529`) defines `MSAA = 0`, `SubpixelMorphologicalAntialiasing = 1`, `TemporalAntialiasing = 3`. In this binary, both `SelecteAAMethod` (`0x9a187ac`) and `CanSelectTAA` (`0x9a39e74`) return `0` unless patched by the runtime hotfix table (`0x1083c000`); `TemporalAA` (`path_id=4815`) performs YCoCg variance clipping with a `_TaaGammaSpace` (`c^2`/`sqrt`) switch. For DOF, `SimpleDof` (`0x9a27970`) enables `"USE_SIMPLE_DOF"` on `mUberMat` (`0x9a27ff0`, pre-BCGS inside `Uber`), whereas `LobbyDoF` (`0x9a26b60`, `path_id=2078`) runs a standalone bokeh pass on `mMainRT` before `Uber`.
- **Location**: `libunity.so` VAs `0x9a2c00c`–`0x9a2c220`, `0x9a4211c`–`0x9a42380`, `0x9a427f0`–`0x9a42b40`, `0x9a39ecc`–`0x9a3a734`, `0x9a187ac`, `0x9a39e74`, `0x9a27ff0`; `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id=2080` (`prog#0` lines 139–147)
- **Excerpt**:
  ```glsl
  // CODM/PostEffect/SGSR (path_id=2080, prog#0, lines 139-147):
  u_xlat16_33 = (-u_xlat16_33) + u_xlat16_3.x;
  u_xlat16_33 = max(u_xlat16_33, -0.0901960805);  // -23/255
  u_xlat16_33 = min(u_xlat16_33, 0.0901960805);   // +23/255
  u_xlat16_0.xyz = vec3(u_xlat16_33) + u_xlat16_0.xyz;
  u_xlat16_0.xyz = clamp(u_xlat16_0.xyz, 0.0, 1.0);
  // libunity.so DoPostFinalPassWithSGSR (0x9a42170..0x9a4236c):
  0x09a42170: ldr x22, [x8, #0xd8]  ; "ALPHA_IS_GRAY" -> mUberMat.EnableKeyword
  0x09a421e8: bl  #0x3bc4c5c        ; Blit Uber -> intermediate RT
  0x09a42348: bl  #0x3bc4c5c        ; Blit m_SGSRMaterial -> mDeviceTarget
  // libunity.so DoPostFinalPass (0x9a42878..0x9a42b2c):
  0x09a42878: bl  #0x9a39e0c        ; IsUsingSubpixelMorphologicalAntialiasing
  0x09a42968: bl  #0x3bc4c5c        ; Blit Uber -> GetNextRT()
  0x09a42b2c: b   #0x9a39ecc        ; tail-call SetSMAACommad -> mDeviceTarget
  ```
- **Interpretation**: Directly settles where sharpening, upscaling, AA, and DOF sit relative to the colour filter: `SimpleDOF`, `LobbyDOF`, and hardware `MSAA` act on `mMainRT` **before** BCGS + ACES, whereas `SMAA`, `SGSR` (Super Resolution sharpening), and `QNSS` all execute **after** `Uber` on the already graded, ACES-tonemapped, gamma-encoded (`pow(1/2.2)`) LDR image. Because `SGSR` adds an achromatic `vec3(delta)` clamped to `±23/255` around edges, enabling Super Resolution alters edge contrast and local luminance slightly after the filter but introduces no hue shift and does not feed back into BCGS luma-range weights.
- **Relates to**: E-0050, E-0051, E-0168; Q-3, Q-6; issue #80, #54, T-27

### E-0170: Camera-pass architecture proves why the NGUI HUD is ungraded (`E-0067`) while 1P weapon optics/displays (`mFPCamera`) remain BCGS-graded (`DeACES*` invert ACES/exposure only, not BCGS)
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-3, Q-6
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`; split A-1.4: `CAB-868ac26fe1c0428efea1a226b42fe77f`, `path_id=4763, 1695, 24, 4248`)
- **Method**: Extracted `CODPostEffectChain.EEffectType` (`td=19523`), `UnityEngine.Rendering.CameraEvent` (`td=2159`), and `ShaderIDs` (`td=19656`) from `global-metadata.dat`; disassembled plain-page `SetupCommandBuffer` (`0x9a2d37c`), `HasWorldEffect`/`HasPostUberEffect`/`HasUIEffect`/`HasPostAllEffect`, `GetFinalRenderingWorldCamera` (`0x9a3c5ec`), `SetupUICommandBuffer` (`0x9a2c3fc`), `SetupPostAllCommandBuffer` (`0x9a2d494`), `IsPostAllSceneModeOnly` (`0x9a2dd24`), and `SetupCopyDeviceCommand` (`0x9a2db64`); decoded GLES3 fragments of `Unlit/Transparent Colored DeACES` (`4763`), `DeACES 1PWeapon` (`1695`), `EMPEffect` (`24`), and `BlitUI` (`4248`).
- **Observation**: Camera routing and shader inputs separate world/1P rendering from HUD rendering:
  1. `CODPostEffectChain` partitions its `uint64 mEffectFlag` (`+0x1a8`) into four disjoint stage masks: World (`bits 0..43`, including `19=SimpleACES`), PostUber (`44..47`, `44=GrabCamera`), UI (`48..55`, `48=EMP`), and PostAll (`56..63`, `57=PostAllEffect`). `SetupCommandBuffer` (`0x9a2d37c`) runs `SetupWorldCommandBuffer` → `SetupUICommandBuffer` → `SetupPostAllCommandBuffer` → `SetupCopyDeviceCommand`.
  2. `GetFinalRenderingWorldCamera` (`0x9a3c5ec`) returns `mFPCamera` (`+0x1c0`) when active and `mFPCamera.depth > mWorldCamera.depth`, otherwise `mWorldCamera` (`+0x1c8`). Thus `mWorldCamera` and `mFPCamera` share the world render target (`mMainRT`), and `Uber` runs after both have drawn the 3D world and 1P weapon/optics.
  3. To counter ACES on diegetic 1P weapon/world UI drawn before `Uber`, `Unlit/Transparent Colored DeACES` (`path_id=4763`, `prog#0`) applies `pow(c, 2.2)` and a cubic inverse-ACES polynomial `(3.4475c^3 - 2.7866c^2 + 1.2281c - 0.0056) / _CameraExposure`, while `DeACES 1PWeapon` (`path_id=1695`, `prog#0`) applies `pow(c, 2.2) / (_CameraExposure * 1.2)` (both become passthrough under `ONEPASS_TONEMAPPING`, `E-0101`). Neither shader declares `key0`, `key1Delta`, `key2Delta`, or `keyLerpData`.
  4. `mUICamera` (`+0x1d8`) renders the NGUI HUD onto `mDeviceTarget` **after** `Uber` has already written the graded world. With `HasUIEffect == false` and `HasPostAllEffect == false`, no grading or image-effect command buffer runs on `mUICamera`. When `EMP` (`bit 48`) is active, `SetupUICommandBuffer` (`0x9a2c3fc`) captures UI into `mUIRT`/`mUIRT2`, applies `mEMPMaterial` (`EMPEffect` `path_id=24`, no BCGS/ACES) at `CameraEvent.BeforeImageEffects` (`0x16`), and composites onto `mDeviceTarget` using `ShaderIDs.SrcAlphaBlendUI`/`PreMultiplyAlpha` (or `BlitUI` `path_id=4248`, pure copy). Only when `PostAllEffect` (`bit 57`) is enabled and `IsPostAllSceneModeOnly()` (`0x9a2dd24`, true under SGSR/QNSS/FRC/UIEffect) is false does `SetupPostAllCommandBuffer` (`0x9a2d494`) redirect `mUICamera` onto `mCurrentRT` (`CameraEvent.BeforeForwardAlpha` `0x12`) and blit `mPostAllEffectMaterial` (`BeforeImageEffects` `0x16`) over world + UI together.
- **Location**: `libunity.so` VAs `0x9a2d37c`, `0x9a3c5ec`–`0x9a3c708`, `0x9a2c3fc`–`0x9a2cf68`, `0x9a2d494`–`0x9a2d97c`, `0x9a2dd24`; `CAB-868ac26fe1c0428efea1a226b42fe77f` `path_id=4763` (`prog#0`) and `1695` (`prog#0`)
- **Excerpt**:
  ```glsl
  // Unlit/Transparent Colored DeACES (path_id=4763, prog#0):
  u_xlat16_1.xyz = exp2(log2(u_xlat16_0.xyz) * vec3(2.20000005));
  u_xlat16_0.xyz = u_xlat16_1.xyz * u_xlat16_1.xyz * vec3(3.44749999);
  u_xlat16_2.xyz = u_xlat16_1.xyz * u_xlat16_1.xyz * vec3(2.78660011);
  u_xlat16_0.xyz = u_xlat16_0.xyz * u_xlat16_1.xyz + (-u_xlat16_2.xyz);
  u_xlat16_0.xyz = u_xlat16_1.xyz * vec3(1.22809994) + u_xlat16_0.xyz + vec3(-0.0056);
  SV_Target0.xyz = u_xlat16_0.xyz / vec3(_CameraExposure);
  // Unlit/Transparent Colored DeACES 1PWeapon (path_id=1695, prog#0):
  u_xlat16_1.xyz = exp2(log2(u_xlat16_0.xyz) * vec3(2.20000005));
  SV_Target0.xyz = u_xlat16_1.xyz / vec3(_CameraExposure * 1.20000005);
  // libunity.so GetFinalRenderingWorldCamera (0x9a3c6b4..0x9a3c6f8):
  // if (mFPCamera && mFPCamera.isActiveAndEnabled && mWorldCamera
  //     && mFPCamera.depth > mWorldCamera.depth) return mFPCamera;
  // else return mWorldCamera;
  ```
- **Interpretation**: Gives the L3 code explanation for `E-0067`'s in-game HUD observation and clarifies scope/optic behaviour: NGUI HUD widgets drawn on `mUICamera` completely bypass `Uber` and are never BCGS-graded (even during UI-level `EMP` distortion). By contrast, 1P weapons, holographic sights, and diegetic weapon displays drawn on `mFPCamera` enter `mMainRT` before `Uber`; because `DeACES` / `DeACES 1PWeapon` invert ACES/exposure only without inverting BCGS, 1P weapon optics and reticles are still colour-shifted by the player's Graphic Style / Customize Color filter.
- **Relates to**: E-0022, E-0067, E-0101, E-0168; Q-3, Q-6; issue #80, #54, T-27

### E-0171: Three-tier BCGS priority in `CODPostEffectChain.GetBCGS`, dual uniform upload in `SceneSetting.SetBCGSParam`, and match-only `SetOverrideBCGS` vs lobby `FrontEndPostEffectManager`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-3, Q-6
- **Artifact**: A-1 (split A-1.1: `global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain-page methods `CODPostEffectChain.GetBCGS` (`0x9a16714`), `ForceUpdateBCGS` (`0x9a35bc4`), `ApplyPostEffectProfile` (`0x9a16a9c`), `GameEngine.SceneSetting.SetBCGSParam` (`0x9965324`), `GameBase.MatchGameUIScene.OnChangeColorStyle` (`0x7e16ed4`), `GameUI.BRColorLabController.ApplyColorParam` (`0xbbae834`), `FrontEndPostEffectManager.ApplyLobbyProfile` (`0xc53b4c8`), and `ApplyEffectiveProfile` (`0xc538d2c`), and scanned plain pages of `il2cpp` for `bl`/`b` callers of `PlayerCamera.SetOverrideBCGS` (`0x707f1b8`) and `SceneSetting.SetBCGSParam` (`0x9965324`).
- **Observation**: Three methods establish how BCGS parameters are selected, uploaded, and scoped between match and lobby:
  1. `CODPostEffectChain.GetBCGS` (`0x9a16714`) resolves the active `BCGSColorGradingSetting` in three ordered tiers: (a) profile base — `CODPostEffectProfile.LerpProfile` if `m_ProfileLerp` (`+0xe0`) has `t < 1.0f`, else `m_ProfileLerp.target` (`+0x18`) or `m_Profile` (`+0xd0`), falling back to `CODPostEffectProfile.Default`; (b) override — if `m_OverrideBCGS` (`+0x920`) is non-null (`0x9a167ec`–`0x9a167f8`), it **replaces** `profile.bcgs` (`+0x20`); (c) full-screen red damage modulation — if `m_FullScreenRedEffectEnabled` (`+0x930`) is non-zero (`0x9a167fc`–`0x9a16800`, `0x9a16944`–`0x9a16954`), it tail-calls `GetFullScreenRedBCGS(bcgs)` (`0x9a4f7a8`), layering the damage-red brightness/saturation offset on top of whichever BCGS won tiers (a)–(b).
  2. `SceneSetting.SetBCGSParam` (`0x9965324`) calls `CODPostEffectChain.GetBCGS()` → `BCGSColorGradingSetting.CalculateShaderUniformData` (`0x9983504`) and uploads `key0`, `key1Delta`, `key2Delta`, `keyLerpData` **twice**: onto `mUberMat` (`Material.SetVector`, `0x99654c8`–`0x99655cc`) for HDR `Uber`, and globally (`Shader.SetGlobalVector`, `0x99656bc`–`0x99657ac`) for `ONEPASS_TONEMAPPING` forward shaders.
  3. Plain-page callers of `PlayerCamera.SetOverrideBCGS` (`0x707f1b8`) are `GameBase.MatchGameUIScene.OnChangeColorStyle` (`0x7e16ed4`, checking `GetGraphicStylePlanIndex == 1` → `BRColorLabController.ApplyCustomColor` → `ApplyColorParam` `0xbbae834` → `SetOverrideBCGS`) and `BRColorLabController.ApplyColorParam`. By contrast, Front-End Lobby (`FrontEndPostEffectManager.ApplyLobbyProfile` `0xc53b4c8` and `ApplyEffectiveProfile` `0xc538d2c`) calls `CODPostEffectChain.ApplyPostEffectProfile` (`0x9a16a9c`) to load lobby/override profiles and does not invoke `MatchGameUIScene.OnChangeColorStyle` or `SetOverrideBCGS`. Plain-page callers of `SceneSetting.SetBCGSParam` also include `BRCampaignAreaEffect.UpdatePostProcess`, `Effects.Trigger.TriggerTicker.Lerp`, `CODPostEffectChain.ForceUpdateBCGS` (called by `UseBREnvironmentSwitchPostEffect`), and `SceneSetting.OpenOnePassToneMapping`.
- **Location**: `libunity.so` VAs `0x9a16714`–`0x9a16954`, `0x9965324`–`0x99657c4`, `0x7e16ed4`–`0x7e16fc4`, `0xbbae834`–`0xbbae8cc`, `0xc53b4c8`–`0xc53b888`
- **Excerpt**:
  ```
  // CODPostEffectChain.GetBCGS (0x9a167ec..0x9a16810, 0x9a16944..0x9a16954):
  0x09a167ec: ldr  x8, [x19, #0x920]    ; m_OverrideBCGS
  0x09a167f0: cbnz x8, #0x9a167fc       ; if non-null, skip profile.bcgs
  0x09a167f4: cbz  x0, #0x9a16934
  0x09a167f8: ldr  x8, [x0, #0x20]      ; profile.bcgs
  0x09a167fc: ldrb w9, [x19, #0x930]    ; m_FullScreenRedEffectEnabled
  0x09a16800: cbnz w9, #0x9a16944       ; -> GetFullScreenRedBCGS(bcgs)
  0x09a16808: mov  x0, x8
  0x09a16810: ret
  // GameBase.MatchGameUIScene.OnChangeColorStyle (0x7e16f48..0x7e16fc4):
  0x07e16f5c: bl   #0x9763ddc           ; GetGraphicStylePlanIndex()
  0x07e16f6c: cmp  w0, #1               ; Customize Color plan?
  0x07e16f84: b    #0xbbae4f0           ; BRColorLabController.ApplyCustomColor
  0x07e16fc4: b    #0x707f1b8           ; else PlayerCamera.SetOverrideBCGS
  ```
- **Interpretation**: Explains how custom colour filters interact with scene environments, damage effects, and front-end menus: in matches, the custom `m_OverrideBCGS` set by `MatchGameUIScene` / `BRColorLabController` overrides the map's `CODPostEffectProfile.bcgs` (and survives `ForceUpdateBCGS` / `EnvironmentSwitch` updates, while still letting `m_FullScreenRedEffectEnabled` modulate damage tint on top) and is pushed identically to both `Uber` and one-pass forward shaders by `SceneSetting.SetBCGSParam`. Front-end lobby screens are driven by `FrontEndPostEffectManager.ApplyLobbyProfile` rather than `MatchGameUIScene`, matching why lobby lighting is independent of in-match `SetOverrideBCGS`. Note: killcam/spectate camera-switch hooks residing in transformed pages or runtime scripts were not traced statically and still require in-game confirmation under `#54`.
- **Relates to**: E-0029, E-0055, E-0067, E-0095, E-0102, E-0170; Q-3, Q-6; issue #80, #54, T-27

### E-0172: BCGS master temperatures are remapped piecewise before the color-temperature conversion call
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6; issue #79 (T-24)
- **Artifact**: A-1.1 `global-metadata.dat`; A-1.2 `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Rebuilt A-1 code splits with `scripts/assemble_apk.sh`; checked `global-metadata.dat` against its registered SHA-256. Mapped method rows using E-0043's 42-byte row / `methodIndex` pointer-table rule and inspected the relevant AArch64 bodies with Capstone 5.0.7. Cross-checked the callee name and pointer address against the metadata method row and the relocation at `0xf4c9848 + 8 × methodIndex`. Work stayed on the BCGS colour-temperature path; no client was run or modified.
- **Observation**: `WhiteBalanceToColorTemperature` (VA `0x99832d8`, method row 161623) receives constants 6500 and 15000 and remaps input `t`: if `t < 6500`, output is `6500 + (6500−t)×8500/6500`; otherwise output is `6500×(1−(t−6500)/8500)`. It then calls `CorrelatedColorTemperatureToRGB` (VA `0xaa7a5a0`, metadata row 14085). Using the binary32 operation order, shipped profile inputs map to: 5800→7415.384766 K; 6200→6892.307617 K; 6500→6500 K; 6800→6270.588379 K; 7000→6117.646973 K.
- **Location**: `libunity.so` VAs `0x99832d8`–`0x9983378` and `0xaa7a5a0`–`0xaa7a600`; metadata method rows 14085–14086 and 161623.
- **Excerpt**:
  ```
  0x99832ec: fcmp s0, s1
  0x99832f4: fsub s0, s0, s1
  0x9983300: fdiv s0, s0, s2
  0x9983304: fmadd s0, s0, s1, s1
  0x998330c: fsub s0, s1, s0
  0x9983314: fdiv s0, s0, s1
  0x9983318: fmadd s0, s0, s2, s1
  0x99833f8: bl #0xaa7a5a0
  ```
- **Interpretation**: This confirms the temperature-remap stage of E-0046 and gives its effective CCT inputs for the shipped profile values. It does **not** establish the resulting RGB vector or prove that 6500 K becomes a neutral multiplier; that requires the callee's conversion implementation (E-0173).
- **Relates to**: E-0035, E-0046, E-0089, E-0106 (unmerged PR #71); Q-2, Q-6; issue #79, T-24

### E-0173: The managed `CorrelatedColorTemperatureToRGB` method is an indirect internal-call wrapper, not the RGB conversion body
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6; issue #79 (T-24)
- **Artifact**: A-1.1 `global-metadata.dat`; A-1.2 `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Resolved the `CorrelatedColorTemperatureToRGB` and `INTERNAL_CALL_CorrelatedColorTemperatureToRGB` metadata method rows through E-0043's method-pointer relocation table, then disassembled only those colour-conversion wrappers. No protection, packer, integrity, network or account methods were followed.
- **Observation**: The two method rows resolve to VAs `0xaa7a5a0` and `0xaa7a628`. The first preserves the input float, obtains a runtime method pointer, invokes it indirectly with `blr x8`, and returns four floats; the adjacent `INTERNAL_CALL_…` wrapper dispatches through the same runtime method-info resolver. The managed wrapper contains no CCT-to-RGB arithmetic. The native target address was not recovered in this environment.
- **Location**: `global-metadata.dat` method rows 14085–14086; `libunity.so` VAs `0xaa7a5a0`–`0xaa7a650`; relocation slots `0xf4e5ff0` and `0xf4e5ff8`.
- **Excerpt**:
  ```
  0xaa7a5d8: bl   #0x3bbf2a0
  0xaa7a5e0: mov  x8, x0
  0xaa7a5e4: mov  x0, sp
  0xaa7a5e8: blr  x8
  0xaa7a5ec: ldp  s0, s1, [sp]
  0xaa7a5f4: ldp  s2, s3, [sp, #8]
  0xaa7a600: ret
  ```
- **Interpretation**: The CCT-to-RGB values are not recoverable from this managed body, so no numeric white-balance vector is recorded and H-12 remains unconfirmed. This is a tooling blocker, not evidence that the native implementation is absent from `libunity.so` or outside the colour-filter scope; resume only with a suitable static native-analysis engine, and do not execute the client.
- **Relates to**: E-0046, E-0172; Q-2, Q-6; issue #79, T-24

### E-0174: `UseOnePassWithHigh` is a `CODPostEffectChain` field with no metadata default; its value source remains unknown
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1 (split A-1.1 `base.apk`, `assets/bin/Data/Managed/Metadata/global-metadata.dat`; SHA-256 `938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300`)
- **Method**: Ran `scripts/assemble_apk.sh` (code-split hashes verified), extracted the metadata with `unzip -p workspace/apk/splits/base.apk assets/bin/Data/Managed/Metadata/global-metadata.dat`, then used Python 3.11 standard library (`struct`) to parse the v23 string table (offset `0x2c9efc`), 10-byte field definitions (`0x25cd494`), 12-byte field-default rows (`0x2096b00`), 80-byte type definitions (`0x2fb3214`), and 42-byte method definitions (`0xc9f148`). Resolved the field name, matched its row to the owning type's field range, checked the entire field-default table for that index, and searched methods declared by `CODPostEffectChain` for a named getter/setter. No game code was executed; no asset packs were decoded.
- **Observation**: `UseOnePassWithHigh` is field row 131070 (type index 166170, token 0) and falls within type row 19522, `CODPostEffectChain` (field range starts at 130999). The field-default table has no row for field index 131070. The type's method-name records contain no `get_UseOnePassWithHigh` or `set_UseOnePassWithHigh`. E-0096 separately records that `CheckShouldUseHDR` reads this field at object offset `+0x204`.
- **Location**: `global-metadata.dat`: identifier-string table at `0x2c9efc`; field definitions at `0x25cd494`; field-default rows at `0x2096b00`; type definitions at `0x2fb3214`; methods at `0xc9f148`
- **Excerpt**:
  ```
  field[131070]  UseOnePassWithHigh  typeIndex=166170
  type[19522]    CODPostEffectChain  fieldStart=130999
  fieldDefaultValues(fieldIndex=131070): no row
  methods declared by type[19522]: no get_/set_UseOnePassWithHigh
  ```
- **Interpretation**: This confirms that the High-tier branch reads an instance field, but the metadata does not identify a literal default or named accessor. It does **not** show that the value is always zero or that no runtime assignment exists: code can write the field directly, and Unity can populate serialized component fields from scene or prefab data. The new narrow follow-up question is which source supplies `UseOnePassWithHigh` on the active `CODPostEffectChain`; that remains unresolved from this metadata-only pass.
- **Relates to**: E-0096; Q-6; issue #59; T-19

### E-0175: The base APK's local MonoBehaviour census finds no reference to its CODPostEffectChain MonoScript
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.1 `base.apk`, `assets/bin/Data` (split SHA-256 `938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300`)
- **Method**: `scripts/assemble_apk.sh`; extract `assets/bin/Data/*` from the verified split into `workspace/apk/base/`; with Python 3.11.2 and UnityPy 1.25.4, run `workspace/tools/venv/bin/python scripts/find_posteffect_components.py --selftest` and then `workspace/tools/venv/bin/python scripts/find_posteffect_components.py workspace/apk/base/assets/bin/Data`. The script identifies the target by MonoScript class and namespace, reads each MonoBehaviour's script PPtr from its 28-byte header, resolves its file ID through the serialized file's external-reference table, and checks that PPtr against UnityPy's complete MonoBehaviour reader wherever that reader succeeds. It fails on unreadable scripts, malformed headers, or disagreement with that reader. Only the target class and references are reported.
- **Observation**: UnityPy enumerates one MonoScript with empty namespace and class `CODPostEffectChain`, in `globalgamemanagers.assets` at path ID 24168. Among 726 local MonoBehaviours, 721 script references name `globalgamemanagers.assets`; none references that file and path ID together. All 726 headers and external file IDs were readable; 21 headers also matched the complete UnityPy MonoBehaviour reader. This census does not inspect asset packs or native assignments.
- **Location**: A-1.1 `assets/bin/Data/globalgamemanagers.assets` (script path ID 24168) and the local serialized files in `assets/bin/Data`.
- **Interpretation**: The local base-APK components cannot supply an observed serialized value for `UseOnePassWithHigh` through a reference to this target script. This does not establish a default or an absence of instances elsewhere: scene bundles, split assets and runtime assignment were not examined. Thus E-0096's High-tier input remains unresolved, and #59's in-game acceptance criteria remain open.
- **Relates to**: E-0096, E-0102; Q-6; T-19, issue #59

### E-0176: `CalculateShaderUniformData` emits `key0 = W(dark)`, `key1Delta = W(middle) − W(dark)`, `key2Delta = W(bright) − W(middle)` (where `W` is the Simple/white-balance fold) and never reads `masterKey` — so the shader's constant term is the **Shadows** band, not the Simple group
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `lib/arm64-v8a/libunity.so` (`il2cpp` VA `0x450d0dc`): `BCGSColorGradingSetting.CalculateShaderUniformData` (`0x9983504`), `GetRuntimeKeyValue` (`0x9983720`), `ApplyMasterOnRuntimeData` (`0x998337c`), `CaculateRuntimeKeyLerpValue` (`0x998320c`), `SetParams` (`0x9983d38`); `Vector4.op_Subtraction` (`0xaac088c`); A-1.1 `global-metadata.dat` for the names
- **Method**: `scripts/bcgs_uniforms.py`. Rebuild the E-0043 method map (42-byte rows, `+4` methodIndex, pointer table at `0xf4c9848` read through `PT_LOAD` — its file offset is 0x4000 below its VA) and apply E-0061's page rule per real 4 KiB page with the leading partial page handled separately. `op_Subtraction` is component-wise `s0..s3 = (s0..s3) − (s4..s7)` (`0xaac088c`: four `fsub`/`ret`), so the caller's argument-register setup fully determines each delta. The first version of this entry read those registers by hand and got the deltas wrong; the numbers here come from a symbolic lane tracer (`trace_lanes()` in the script) that propagates `raw(dark|middle|bright)[lane]` through every `fmov`, `stp`/`ldp` spill and the three `ApplyMasterOnRuntimeData` calls to each store, and the script asserts the result. Recorded because AGENTS.md rule 8 exists for exactly this failure: the shader-side formula (E-0047), the existing doc text and the tracer now agree, the hand read did not.
- **Observation**: `SetParams` writes master into `BCGS+0x18`, then dark into `+0x28`, middle into `+0x30`, bright into `+0x38` (each via `SetParam`, in the codec's own group order, E-0180), plus the four luma-range floats. In `CalculateShaderUniformData`, `ConstrainKeys` runs first (`0x9983550`), then exactly three `GetRuntimeKeyValue` calls load `[this+0x28]` (`0x9983554`, kept in `s8–s11`), `[this+0x30]` (`0x9983560`, spilled to `sp+0x18`/`sp+0x10`) and `[this+0x38]` (`0x998357c`, spilled to `sp+8`/`sp+0`); `+0x18` (master) is never loaded. Each is folded once through `ApplyMasterOnRuntimeData`, landing in `s12–s15` (dark), `s8–s11` (middle) and `sp+0x18`/`sp+0x10` (bright). The tracer resolves the two subtraction results as `(W(middle) − W(dark))` and `(W(bright) − W(middle))`, and the stores place `W(dark)` at `[x23]` (`0x9983620`), the first result at `[x22]` (`0x9983634`) and the second at `[x20]` (`0x998365c`). `CaculateRuntimeKeyLerpValue` returns `(1/(mid+0x28 − dark+0x2c), −dark+0x2c/(same), 1/(bright+0x28 − mid+0x2c), −mid+0x2c/(same))`.
- **Location**: `0x998354c`–`0x9983668`; `0x9983d94`–`0x9983e54`; `0xaac088c`–`0xaac089c`
- **Excerpt**:
  ```
  0x9983550: bl   #0x9982f88            ; ConstrainKeys
  0x9983554: ldr  x0, [x21, #0x28]      ; darkKey
  0x9983560: ldr  x0, [x21, #0x30]      ; middleKey
  0x998357c: ldr  x0, [x21, #0x38]      ; brightKey
  0x9983620: stp  s12, s13, [x23]       ; out1 = W(dark)
  0x9983628: bl   #0xaac088c            ; op_Subtraction
  0x9983634: stp  s0, s1, [x22]         ; out2 = W(middle) - W(dark)
  0x9983654: bl   #0xaac088c            ; op_Subtraction
  0x998365c: stp  s0, s1, [x20]         ; out3 = W(bright) - W(middle)
  0xaac088c: fsub s2, s2, s6 / fsub s0, s0, s4 / fsub s1, s1, s5 / fsub s3, s3, s7
  ```
- **Interpretation**: This confirms E-0047's uniform formulas at register level and makes one thing explicit that the shorthand hid: the shader's constant term `key0` is the **Shadows (dark)** band with Simple folded in, and the two deltas are consecutive band steps, so the per-pixel key runs Shadows → Midtones as `w1` goes 0→1 and Midtones → Highlights as `w2` goes 0→1. Each ramp is therefore exactly 0 at its own handle and exactly 1 at its edge, and the chain is continuous at both edges. `masterKey` is never read in this method, so the Simple group can only reach the shader through the per-band fold (`ApplyMasterOnRuntimeData`, E-0178) and through whatever `ConstrainKeys` does to the keys it is handed. This refutes the delta labels recorded on the closed, unmerged PR #83 (`arena/17599008-codm-research`, `E-0131` there: "`key1Δ = dark − master`", "`key2Δ = middle − master`"), which no register or spill read supports; that branch's filename-level facts (E-0132 (unmerged PR #83)/E-0133 (unmerged PR #83)) are unaffected.
- **Relates to**: E-0043, E-0045, E-0046, E-0047, E-0050, E-0061, E-0062, E-0131 (unmerged PR #83) (unmerged branch), E-0177, E-0178; H-6, H-8, H-10; Q-2, Q-3

### E-0177: The four uniforms the shader reads are bound, in order, to the string literals `key0`, `key1Delta`, `key2Delta`, `keyLerpData` by both `SetBCGSParam` copies and by nothing else
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so` (`il2cpp`): `CODPostEffectChain.SetBCGSParam` (`0x9965324`) and a second `SetBCGSParam` copy (`0xb8147ec`); A-1.1 `global-metadata.dat` literal tables (`0x33ce204` list headers, `0x3565e88` entries, string table `0x82610`) and the slot pointer table at `0xf87e880`
- **Method**: `scripts/bcgs_uniforms.py`. Each `SetBCGSParam` has exactly one guarded one-time `bl 0x446695c` whose `mov w0,#imm` names its literal list (E-0062); decode that list (`type 5` values resolve in the string-literal table) and the slot pointers it fills, then match the slot addresses against the `ldr x1, [x8, #imm]` that precedes each `SetVector` call on the material. Both copies were decoded independently.
- **Observation**: Both copies pass the same four stack slots to `CalculateShaderUniformData` (in the first: `sp+0x50`, `sp+0x40`, `sp+0x30`, `sp+0x20`) and then upload them in that same order with `SetVector` (`0xaa79288`), loading the property ID from `0x1059d668`, `0x1059d670`, `0x1059d678`, `0x1059d680` (`0x99654c8`–`0x99655cc`, and `0xb8148b0`–`0xb814900`). Decoding the two literal lists — `0x332c5`, six entries, for `0x9965324` and `0x2476c`, five entries, for `0xb8147ec` — gives exactly those four slots and nothing else, in order: `key0` (`0x1059d668`), `key1Delta` (`0x1059d670`), `key2Delta` (`0x1059d678`), `keyLerpData` (`0x1059d680`); the other entries are `''` and the `[Singleton]AnalyzerMonoCallback` guard string. There is no fifth material property on this path.
- **Location**: `0x99654c4`–`0x99655d0` (first copy), `0xb8148a4`–`0xb814908` (second copy); literal lists `0x332c5` and `0x2476c`
- **Excerpt**:
  ```
  0x996549c  ldr  x8, [x24, #0xbb8]     ; material property table
  0x99654c8  ldr  x20, [x8, #0x668]     ; -> 0x1059d668 'key0'
  0x996550c  ldr  x20, [x8, #0x670]     ; -> 0x1059d670 'key1Delta'
  0x996554c  ldr  x20, [x8, #0x678]     ; -> 0x1059d678 'key2Delta'
  0x9965590  ldr  x20, [x8, #0x680]     ; -> 0x1059d680 'keyLerpData'
  list 0x332c5: 0x1059d668 'key0', 0x1059d670 'key1Delta',
                0x1059d678 'key2Delta', 0x1059d680 'keyLerpData'
  list 0x2476c: same four, same order
  ```
- **Interpretation**: The names E-0047 read from metadata are the actual material properties, and their upload order is the out-slot order of E-0176. So `key0` receives the Shadows-into-Simple key, `key1Delta` the Shadows→Midtones step and `key2Delta` the Midtones→Highlights step. It also fixes the names-to-deltas mapping: `key0` is the Shadows-into-Simple key, `key1Delta` the Shadows→Midtones step and `key2Delta` the Midtones→Highlights step (E-0176). Both copies agree, so name assignment cannot differ between the material and shader-global paths, and no LUT or texture property is uploaded alongside them (consistent with E-0050's arithmetic-only grade).
- **Relates to**: E-0047, E-0050, E-0062, E-0176; Q-2, Q-4; H-10

### E-0178: `ApplyMasterOnRuntimeData` multiplies the Simple group in as a per-pixel scalar that depends only on `masterKey` and the white point, identical for all three bands — so Simple is a global multiplier, not a band term
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so`: `BCGSColorGradingSetting.ApplyMasterOnRuntimeData` (`0x998337c`), `WhiteBalanceToColorTemperature` (`0x99832d8`), `CorrelatedColorTemperatureToRGB` (`0xaa7a5a0`), `ColorKey.GetRuntimeKeyValue` (`0x9983720`), constants at `.rodata` `0x3be010` and `0x3be170`
- **Method**: `scripts/bcgs_uniforms.py` (annotated linear disassembly with the E-0061 rule; `movz`/`movk`/`adrp`+`ldr` constants decoded from `.rodata` through `PT_LOAD`).
- **Observation**: The body is a function of `this` (the `BCGSColorGradingSetting`) and the incoming key vector only: it loads `s0 = [this+0x20]` (master temperature), `balancePoint = 6500.0` at `0x3be010` and `maxKelvin = 15000.0` at `0x3be170`, calls `WhiteBalanceToColorTemperature` (which returns `6500 + 8500·(6500−t)/6500` below 6500 K and `6500·(1−(t−6500)/8500)` above it) and then `CorrelatedColorTemperatureToRGB`, normalises that RGB by its Rec.601 luma, and multiplies the incoming RGB by `masterKey`'s colour (`[master+0x10]`), by `1 + masterKey.brightness` (`[master+0x20]`) and by the normalised white point. The incoming `.w` is transformed as `in.w + masterKey.saturation − 1` (`fadd s3, s4, 1.0` at `0x9983444` then `fadd s3, s8, s3` with `s4 = master[+0x24]`, `−1.0` at `0x9983450`). Nothing in the body reads the band key's identity: the same scalar is applied to whichever key is passed in.
- **Location**: `0x998337c`–`0x9983488`; constants `.rodata` `0x3be010` (6500.0) and `0x3be170` (`[15000.0, 50.9, 958.0, 18.246]`)
- **Excerpt**:
  ```
  0x99833c8  ldr  s0, [x19, #0x20]      ; masterTemperature
  0x99833d4  bl   #0x99832d8            ; WhiteBalanceToColorTemperature
  0x99833f8  bl   #0xaa7a5a0            ; CorrelatedColorTemperatureToRGB
  0x99833fc  ldr  x8, [x19, #0x18]      ; masterKey
  0x9983408  ldp  s5, s6, [x8, #0x10]   ; master colour r,g
  0x9983444  fmov s3, #1.00000000
  0x9983448  fadd s3, s4, s3            ; 1 + master brightness
  0x9983450  fmov s4, #-1.00000000
  0x9983454  fadd s4, s5, s4            ; master saturation - 1
  0x9983470  fadd s3, s8, s4            ; out.w = in.w + master.sat - 1
  ```
- **Interpretation**: Combined with E-0176 this pins the algebra the shader sees: `key0 = WB · master · d`, `key1Δ = WB · master · (m − d)`, `key2Δ = WB · master · (b − m)`, where `d`/`m`/`b` are the raw band keys from `GetRuntimeKeyValue` and the master factor is shared by all three. So the Simple group behaves as a **global** multiplier and saturation offset on the whole frame, and cannot vary with luma except through the bands themselves. Consequence for the model: a preview that applies Simple at a band-dependent weight (Filter Lab's per-zone `tw`), or treats Simple as one of the four per-pixel passes, is structurally wrong wherever the three bands differ — Simple must be a single frame-wide factor. Because `ApplyMasterOnRuntimeData` adds `Simple.sat − 1` to every band before `CalculateShaderUniformData` takes differences (E-0176), `Simple.sat − 1` cancels immediately inside `key1Delta.w = W(middle).w − W(dark).w = middle.sat − dark.sat` and `key2Delta.w = bright.sat − middle.sat`, remaining only once in `key0.w = dark.sat + Simple.sat − 1` so `Simple.sat − 1` stays a constant frame-wide offset regardless of `w1`/`w2` (independently verified across all 4 lanes in E-0184). The one point this entry does not settle is `ConstrainKeys`: it does read `masterKey` (`0x9982fc4`) and it precedes every read in `CalculateShaderUniformData`, but its body could not be entered from its method row (E-0179's caveat), so any master clamping it performs is unread here.
- **Relates to**: E-0044, E-0045, E-0046, E-0047, E-0050, E-0176; H-5, H-6, H-7, H-8; Q-2, Q-3

### E-0179: The DMZ collectibles `−0.301f` override lands on `ColorKey.brightness` of the **dark** band, and `ConstrainValue` clamps a `ColorKey`'s four adjacent floats as one `vec4` against `(1, 2, 5, 5)`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so`: `FrontEnd.DMZ.DMZCollectiblesMainNavController.OnNavigationShowed` (`0x591a5a8`), `...WillClose` (`0x591acc4`), `CODPostEffectChain.GetBCGS` (`0x9a16714`), `ColorKey.ConstrainValue` (`0x9983110`), `.rodata` `0x314af0`
- **Method**: `scripts/bcgs_uniforms.py`: decode the `mov w9,#0x1cac` / `movk w9,#0xbe9a,lsl #16` pair at the store site, match the immediately following `str w9, [x8, #0x20]`, and resolve `x8` back through `ldr x8, [x0, #0x28]` after `GetBCGS` (E-0176's slot map gives `+0x28` = `darkKey`). Decode the `str` at the close site as a 32-bit `STR (immediate)` (`0xb900211f`: size 2, V 0, opc 0, Rn x8, Rt w31 = `wzr`). For `ConstrainValue`, read the `ldur d1, [x0, #0x24]` / `ld1 {v0.s}[3], [x8]` pair that builds the vector and the two 16-byte constants it compares against.
- **Observation**: `OnNavigationShowed` does `GetBCGS()`, `ldr x8, [x0, #0x28]`, `w9 = 0xbe9a1cac`, `str w9, [x8, #0x20]` (`0x591a7fc`–`0x591a80c`); the same site in `OnNavigationWillClose` stores `wzr` (`0x591ae1c`–`0x591ae24`). `0xbe9a1cac` is `−0.301f`. `ConstrainValue` loads `s0 = [x0+0x20]`, merges `[x0+0x24]` (a 64-bit load) and `[x0+0x2c]` into one `q0` so that the four floats `+0x20, +0x24, +0x28, +0x2c` are one `vec4`, compares it against `.rodata` `0x314af0` = `(1.0, 2.0, 5.0, 5.0)` (`fcmgt`) and a second vector, and writes the clamped `q0` back to `[x0+0x20]`. `GetBCGS` has nine `bl` callers: two DMZ navigation callbacks, `SetBCGSParam` (`0x9965324`), `CheckSupport` (`0x9a1150c`), `ForceUpdateBCGS` (`0x9a35bc4`), `UpdateParam` (`0x9a31c60`), `UpdatePostProcessParams` (`0xc0ac480`) and two `Lerp` bodies (`0x73b1488`, `0x99053f4`).
- **Location**: `0x591a7fc`–`0x591a80c`, `0x591ae1c`–`0x591ae24`, `0x998313c`–`0x998318c`, `.rodata` `0x314af0`
- **Excerpt**:
  ```
  0x591a804  mov  w9, #0x1cac
  0x591a808  movk w9, #0xbe9a, lsl #16 ; w9 = 0xbe9a1cac = -0.301f
  0x591a80c  str  w9, [x8, #0x20]      ; x8 = [GetBCGS()+0x28] = darkKey
  0x591ae24  str  wzr, [x8, #0x20]     ; 0.0f on close
  0x998313c  ldr  s0, [x0, #0x20]
  0x9983158  ldur d1, [x0, #0x24]
  0x9983168  ld1  {v0.s}[3], [x8]
  0x998317c  fcmgt v2.4s, v0.4s, v1.4s ; vs (1, 2, 5, 5) at 0x314af0
  0x998318c  str  q0, [x0, #0x20]      ; clamp written back
  ```
- **Interpretation**: `ColorKey`'s `+0x20` is the brightness/gain field (E-0046's layout), so a `−0.301f` there is a dark write on the Shadows band's gain — `1 + b = 0.699` before master folding — and the close handler restores `0.0f` (`1×`). That is why those screens are not valid L4 calibration references: the grade is being changed by the screen, not by the profile or the share code. It also makes the pack ambiguous in a way worth flagging: the override is on the same object that `ConstrainValue` clamps as a `vec4`, and `−0.301f` is inside the `fcmgt`-tested range (`≤ 5.0`), so it survives a clamp pass; whether a clamp actually runs between the write and the next upload is not shown here. One caveat on scope: the `ConstrainValue` range pattern is also the body of a state-machine `MoveNext` (the `0x9982e80`–`0x9982f88` code ahead of the `ConstrainKeys` row is `switch`/`Dispose`-shaped, and `0x9982f88` opens on `b.pl`, not a prologue), so the clamp's *caller* and the exact extent of `ConstrainKeys` could not be established. The clamp's *content* above is read from the named `ConstrainValue` row itself and stands.
- **Relates to**: E-0046, E-0052, E-0176, E-0178; Q-2, Q-6; issue #54 (L4 references)

### E-0180: The 22-field order is confirmed from the codec's own literal lists (`{0}_ProfileIdx`, `{0}_Range0..3`, `{0}_Master0..3`, `{0}_Dark0..3`, `{0}_Middle0..3`, `{0}_Bright0..3`), which also settles the per-group field order as hue, tint, brightness, saturation
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.1 `global-metadata.dat` (v23) literal list `0x76f5` (list headers `0x33ce204`, entries `0x3565e88`, string table `0x82610`)
- **Method**: `scripts/bcgs_uniforms.py`'s `literal_list()` applied to list `0x76f5`, which E-0062 identifies as `GetPlanProfileCode`'s list (its `mov w0,#0x76f5` guard precedes the method's one-time `bl 0x446695c` at `0xbbb08b8`). Entries are printed with their `type` and decoded literal.
- **Observation**: List `0x76f5` has 28 entries: four `type 1` strings (`'Azur_Letter_Icon_Close'`, `'Z'`, `''`, `''`), then 23 `type 5` strings in this exact order — `{0}_ProfileIdx`, `{0}{1}_Profile{2}`, `_`, `{0}_Range0`, `{0}_Range1`, `{0}_Range2`, `{0}_Range3`, `{0}_Master0`, `{0}_Master1`, `{0}_Master2`, `{0}_Master3`, `{0}_Dark0`…`{0}_Dark3`, `{0}_Middle0`…`{0}_Middle3`, `{0}_Bright0`…`{0}_Bright3` — then the method's own format string `'GetPlanProfileCode {0} {1}'`.
- **Location**: `global-metadata.dat` list index `0x76f5`; entries 4–26 of the decoded list
- **Excerpt**:
  ```
  {0}_ProfileIdx
  {0}{1}_Profile{2}
  _
  {0}_Range0  {0}_Range1  {0}_Range2  {0}_Range3
  {0}_Master0 {0}_Master1 {0}_Master2 {0}_Master3
  {0}_Dark0   {0}_Dark1   {0}_Dark2   {0}_Dark3
  {0}_Middle0 {0}_Middle1 {0}_Middle2 {0}_Middle3
  {0}_Bright0 {0}_Bright1 {0}_Bright2 {0}_Bright3
  ```
- **Interpretation**: The list order is the encoder's emission order, and it matches E-0063/E-0064's decoded field order exactly (index 0 `ProfileIdx`, index 1 the `{plan}_Profile{field0}` marker, 2–5 Range, 6–9 Master, 10–13 Dark, 14–17 Middle, 18–21 Bright), so the two independent reads agree. It also supports E-0044's within-group order — hue, tint, brightness, saturation — from a second, independent source: `GetMasterColorKey` returns its four floats in that order and `SetParam(h, s, b, sat)` writes them into the same slot sequence, and the codec's own `Master0..3` templates are emitted in that order. Consequence for reading codes: in the MP default `0_1_50_300_1000_1500_0_24_0_1000_…` the second master value (`24`) is the **tint** field, not brightness, so a note that described it as "master brightness 24" was reading the wrong column. What raw 0 means for a brightness or saturation field (offset from neutral vs. a direct 0–1 slider value) is E-0044/E-0046's question and is not decided here.
- **Relates to**: E-0044, E-0062, E-0063, E-0064, E-0178; H-1, H-2; Q-1, Q-5

### E-0181: The closed PR #91 lane tracer preserves values across an unknown call in a synthetic probe
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2 (T-24 reproducibility tooling)
- **Artifact**: n/a (tooling): `scripts/bcgs_uniforms.py` at contributor commit `978e9fdbbeb9efdc50bbd3cb80254db97c85ce81` on closed, unmerged PR #91; not A-1 game evidence
- **Method**: Python 3.11.2; save that commit's script under `workspace/bcgs_prior.py`, then run `python3 scripts/audit_bcgs_lane_tracer.py workspace/bcgs_prior.py`. The audit compiles only its trusted contributor `trace_lanes` function and supplies synthetic instruction objects; no game bytes or module-level analysis run.
- **Observation**: Inserting synthetic `bl #0xdead` between the runtime-key stub and output stores leaves the result identical to the baseline, `out1 = raw(dark)[2]`. The audit reports `unknown_call_rejected_or_tainted: false` and exits 1 for failed contracts.
- **Interpretation**: The tracer is not fail-closed for unknown calls. This limits its claimed safety on changed input, but does not establish that the real A-1 method contains such a call or refute any uniform formula. Native re-derivation remains open.
- **Relates to**: T-24 / issue #82; closed PR #91

### E-0182: The closed PR #91 lane tracer ignores an unconditional branch in a synthetic probe
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2 (T-24 reproducibility tooling)
- **Artifact**: n/a (tooling): contributor `trace_lanes` at commit `978e9fdbbeb9efdc50bbd3cb80254db97c85ce81`, closed PR #91
- **Method**: Python 3.11.2; `python3 scripts/audit_bcgs_lane_tracer.py workspace/bcgs_prior.py`, using the source and isolation procedure in E-0181.
- **Observation**: Inserting synthetic unconditional `b #0xdead` before the stores leaves the result identical to baseline. The audit reports `unsupported_branch_rejected_or_tainted: false`.
- **Interpretation**: This is a straight-line tracer without a fail-closed control-flow contract, not a general symbolic executor. Any future use must reject unsupported branches or model their reachability. This probe says nothing about actual A-1 control flow.
- **Relates to**: E-0181; T-24 / issue #82

### E-0183: The closed PR #91 lane tracer's output-slot summary loses the low lane pair
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2 (T-24 reproducibility tooling)
- **Artifact**: n/a (tooling): contributor `trace_lanes` at commit `978e9fdbbeb9efdc50bbd3cb80254db97c85ce81`, closed PR #91
- **Method**: Python 3.11.2; `python3 scripts/audit_bcgs_lane_tracer.py workspace/bcgs_prior.py`, using E-0181's source. Change only the first synthetic pair stored at output offset 0, leaving the pair at offset 8 unchanged.
- **Observation**: Both inputs return the same single `out1` expression, `raw(dark)[2]`; the later pair store replaces the earlier slot value. The audit reports `low_output_pair_retained: false`. The harness's five unit tests pass with `python3 -m unittest discover -s scripts -p 'test_audit_bcgs_lane_tracer.py' -v`.
- **Interpretation**: The old script checks a representative lane, not all four output lanes. A replacement should retain `(output slot, byte offset)` and compare all components. This does not refute its documented representative-lane result or any game maths; no model worksheet change is justified by a synthetic tooling test.
- **Relates to**: E-0181, E-0182; T-24 / issue #82

### E-0184: All four components follow the adjacent-band difference chain on the built-in BCGS uniform path
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: supported
- **Question**: Q-2, Q-3 (T-24); does the fourth component follow the same chain as RGB, rather than merely sharing one representative lane?
- **Artifact**: A-1.2, `lib/arm64-v8a/libunity.so`; archive SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`
- **Location**: `CalculateShaderUniformData` entry VA `0x9983504`, built-in composition window `0x9983554`–`0x9983670` inclusive; vector subtraction callee `0xaac088c`–`0xaac089c` inclusive. Names and dark/middle/bright object-offset labels are inherited from E-0047, not newly inferred from this trace.
- **Method**: Reassemble A-1.2 with `scripts/assemble_apk.sh`; run `workspace/tools/venv/bin/python scripts/bcgs_native_trace.py` (Python 3.11.2, Capstone 5.0.9, pyelftools 0.33). The script verifies the archive hash, maps VAs through ELF PT_LOAD segments, applies only the established E-0061 page rule to the bounded colour-maths windows, checks entry argument-register assignments and the constrain-call boundary, and symbolically propagates all four scalar lanes through spills, moves and ABI call clobbers. The subtraction summary is cross-checked against the separately decoded callee's four componentwise subtractions and return. Synthetic regression suite: `python3 -m unittest discover -s scripts -p 'test_*trace*.py' -v`.
- **Observation**: The native run verifies all 16 output components. After the call at `0x9983550`, three runtime-key calls use setting offsets `+0x28`, `+0x30`, `+0x38`, then three calls to `ApplyMasterOnRuntimeData` transform those complete vectors. For every component `i=0..3`, output argument 1 receives `W(rawDark)[i]`, argument 2 receives `W(rawMiddle)[i] − W(rawDark)[i]`, argument 3 receives `W(rawBright)[i] − W(rawMiddle)[i]`, and argument 4 receives component `i` returned by the range helper. The separate subtraction callee implements left-minus-right independently for all four components. The ordinary path stores every output component once, at byte offsets 0/4/8/12. The fourth component is not copied from the Simple/master key as a separate special case.
- **Interpretation**: Using E-0047's existing uploaded-property association, this independently rechecks `key0 = W(dark)`, `key1Delta = W(middle) − W(dark)`, `key2Delta = W(bright) − W(middle)` for the entire vectors, including the saturation component, rather than just a representative RGB lane. It supports the single combined-key interpretation of E-0050; it does not justify four sequential zone passes. Here `W` is the whole-vector helper call, not an assumption of componentwise behaviour or a newly recovered white-balance formula.
- **Relates to**: supports H-6 and H-8's combined-key interpretation; corroborates E-0047 and E-0050; addresses the tooling limitations E-0181 to E-0183 without changing their historical observations. Preconditions are explicit: the entry guard falls through, the constrain call returns, all three band references are non-null, and output references designate distinct valid vectors. The alternate implementation branch, guard internals, null-key paths, `ConstrainKeys` internals, range-helper maths (T-28), and in-game rendering are not analysed. No L4 claim.

### E-0185: E-0061's page predicate holds over the whole `il2cpp` section — 43,823 of 43,826 pages decode better under their predicted key, the three exceptions are the section's non-code prefix, and the decode pipeline reproduces E-0062's two published literal indices exactly
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1 (split A-1.2: `lib/arm64-v8a/libunity.so`, section `il2cpp` VA `0x450d0dc` size `0xab32554`)
- **Method**: Full-section census instead of a sample. For every 4 KiB page in `il2cpp` (43,826 pages) the stored page was decoded twice with Capstone 5.0.7 (`CS_ARCH_ARM64`) — as stored, and after XOR `0x9E` — and the two linear-sweep lengths compared. A page agrees with E-0061 when the XOR form sweeps further iff `(VA & 0xF000) ∈ {0x0000, 0x1000, 0x2000, 0xF000}`. Reproduce with `python3 scripts/verify_il2cpp_pages.py` (~100 s; the committed script also runs the anchor check below, so the next agent can confirm their own decoder before trusting an address). VA→file offset is identity in this section: `il2cpp`'s `sh_offset` `0x450d0dc` equals its `sh_addr`, and the covering `PT_LOAD` starts at VA 0 with `p_offset` 0. As an end-to-end check of the same pipeline, the `mov w0,#imm` word before each method's first `bl #0x446695c` was decoded at `GetPlanProfileCode` (`0xbbb088c`) and `ApplyPlanProfileCode` (`0xbbb17d8`) and compared with the list indices E-0062 publishes for them.
- **Observation**: `10,956` pages fall in the XOR class and `10,953` of them sweep further after XOR; `32,870` pages fall in the plain class and `32,866` of them sweep further as stored. The three pages that contradict the predicate are `0x450f0dc`, `0x45100dc` and `0x45120dc` — all inside the section's first `0x2000` bytes, where neither key yields code (sweeps of 0–1 words). No page outside that prefix contradicts the rule. The anchor check matched exactly: `0xbbb08b8` decodes as `mov w0,#0x76f5` and `0xbbb180c` as `mov w0,#0x76eb`, the two indices E-0062 reports for those methods. Separately, the words at `0x9982f80`/`0x9982f84`/`0x9982f88` are stored `ffc4de23`/`9ebebf80`/`3b8b9eca`; after XOR `0x9E` they decode as `ldr s1,[x19,#0x58]`, `fcmp s0,s1`, `b.pl #0x998323c` — a compare-and-branch landing on the address that `CalculateShaderUniformData` calls at `0x9983550`.
- **Excerpt**:
  ```
  census over 43,826 pages of il2cpp
    XOR-class pages          10,956   predicted-key sweep longer: 10,953
    plain-class pages        32,870   predicted-key sweep longer: 32,866
    contradicting pages           3   (0x450f0dc, 0x45100dc, 0x45120dc — section prefix)
  ---
  0x0bbb08b8  528edea0  mov w0, #0x76f5      (E-0062's index for GetPlanProfileCode)
  0x0bbb180c  528edd60  mov w0, #0x76eb      (E-0062's index for ApplyPlanProfileCode)
  0x09982f80  615a40bd  ldr s1, [x19, #0x58]
  0x09982f84  0020211e  fcmp s0, s1
  0x09982f88  a5150054  b.pl #0x998323c
  0x09983550  bl   #0x9982f88        (inside CalculateShaderUniformData)
  ```
- **Location**: `libunity.so` `il2cpp` section `0x450d0dc`–`0xf03f630`; prefix pages `0x450f0dc`, `0x45100dc`, `0x45120dc`; `0x9982f80`–`0x9982f88`; caller `0x9983550`
- **Interpretation**: E-0061's rule generalises from its two sample regions to the whole section, so later entries that lean on it are not exposed to the objection that the sample happened to be easy. The three outliers are a boundary artefact rather than a counter-example: they sit in the first `0x2000` bytes (the partial leading page E-0162 also flagged), and no entry cites code there. The second observation is bookkeeping, not maths: `0x9982f88` is a genuine `bl` target, but the two instructions before it are a `ldr`/`fcmp` on the same registers, so it reads as an **in-function label** rather than a body entry. E-0158's note that the head of this code "carries a page relocation beyond E-0061's XOR" is **not supported**: that page is XOR-class, decodes 1,024/1,024 words, and its words are legible under the same rule as everything else — so nothing here needs a second transform. Nothing in this entry changes a colour constant. It exists so the page rule, the VA mapping and the method map can be re-checked together instead of assumed; the anchor check above is the cheapest way for the next agent to confirm their own pipeline before trusting an address.
- **Relates to**: E-0043, E-0061, E-0062, E-0154, E-0158, E-0162, E-0186; Q-2, Q-3; issue #93, T-28

### E-0186: `CaculateRuntimeKeyLerpValue` builds `keyLerp` from two *disjoint* pairs — `(1/(midMin−darkMax), −darkMax/(midMin−darkMax))` and `(1/(brightMin−midMax), −midMax/(brightMin−midMax))` — so `keyLerp.xy` ramps over the dark→mid gap and `keyLerp.zw` over the mid→bright gap
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-3, Q-2
- **Artifact**: A-1 (split A-1.2: `lib/arm64-v8a/libunity.so`: `BCGSColorGradingSetting.CaculateRuntimeKeyLerpValue` `0x998320c`, `CalculateShaderUniformData` `0x9983504`, `GameEngine.SceneSetting.SetBCGSParam` `0x9965324`)
- **Method**: Disassembled the three methods with Capstone 5.0.7 after applying E-0061's page rule (verified in E-0185), read the eleven float instructions of `CaculateRuntimeKeyLerpValue` and the slot plumbing in its caller, and evaluated the resulting expressions at the shipped default Range (`Range0..3 = 30/300/1000/1500`, i.e. `darkMax = 0.03`, `midMin = 0.30`, `midMax = 1.00`, `brightMin = 1.50`). Reproduce with `workspace/tools/lerp.py`.
- **Observation**: `CaculateRuntimeKeyLerpValue` loads `middleKey+0x28` (`midMin`) and `middleKey+0x2c` (`midMax`) as `s1`,`s3`, `darkKey+0x2c` (`darkMax`) as `s0`, and `brightKey+0x28` (`brightMin`) as `s4`. It then emits, in register order `s1`,`s0`,`s2`,`s3` at `0x99836c`: `s1 = −darkMax/(midMin−darkMax)`, `s0 = 1/(midMin−darkMax)`, `s2 = 1/(brightMin−midMax)`, `s3 = −midMax/(brightMin−midMax)`, and `stp s0,s1,[x19]` / `stp s2,s3,[x19,#8]` writes the vec4 out-slot. `CalculateShaderUniformData` passes out-slots as `x1=key0`, `x2=Δ1`, `x3=Δ2`, `x4=keyLerp`; its caller `SetBCGSParam` at `0x996543c`–`0x996544c` sets those to `sp+0x50`, `sp+0x40`, `sp+0x30`, `sp+0x20` and uploads them in that order. At the default Range the four components are `(3.7037, −0.1111, 2.0000, −2.0000)`, i.e. one ramp is 0 at luma `0.030` and 1 at `0.300`, the other 0 at `1.000` and 1 at `1.500`.
- **Excerpt**:
  ```
  0x0998323c  ldp   s1, s3, [x8, #0x28]   ; midMin, midMax
  0x09983240  ldr   s0, [x10, #0x2c]      ; darkMax
  0x09983244  ldr   s4, [x9, #0x28]       ; brightMin
  0x0998324c  fsub  s0, s1, s0            ; midMin - darkMax
  0x09983250  fsub  s4, s4, s3            ; brightMin - midMax
  0x09983258  fdiv  s1, s2, s0            ; -darkMax/(midMin-darkMax)
  0x09983260  fdiv  s0, s2, s0            ;  1/(midMin-darkMax)
  0x09983264  fdiv  s2, s2, s4            ;  1/(brightMin-midMax)
  0x09983268  fdiv  s3, s3, s4            ; -midMax/(brightMin-midMax)
  0x09983668  stp   s0, s1, [x19]         ; keyLerp.xy
  0x09983670  stp   s2, s3, [x19, #8]     ; keyLerp.zw
  ```
- **Location**: `libunity.so` VAs `0x998323c`–`0x9983268`, `0x9983664`–`0x9983670`, `0x996543c`–`0x9965454`
- **Interpretation**: This fixes the denominator of each ramp, which nothing on `main` stated at instruction level. `keyLerp.xy` is normalised over `midMin − darkMax`, i.e. the **gap between the Shadows falloff and the Midtones handle**; `keyLerp.zw` over `brightMin − midMax`, i.e. the **gap between the Midtones falloff and the Highlights handle**. The value coincidence that made the earlier table look right — `midMin` and `brightMin/5` are both `0.30` at the default Range — is not evidence for the other grouping: the two pairs use different pairs of fields, so a code that moved only the Midtones handles would move `keyLerp.xy` and leave `keyLerp.zw` alone. This is the CPU half only: which of the two weights multiplies `key1Delta` and which multiplies `key2Delta` is decided by the shader's `t.xy = clamp(L*keyLerpData.xz + keyLerpData.yw, 0, 1)` and is not re-derived here. Docs/FILTERLAB_MODEL.md §3 H-8's statement that the ramps are `saturate(L·x+y)` on linear luma is unchanged; what changes is that the *first* ramp's upper end is the Midtones **handle** (`midMin`), not its falloff.
- **Relates to**: E-0045, E-0047, E-0050, E-0158, E-0162, E-0185; H-8; Q-2, Q-3; issue #93, T-28

### E-0187: The fixed-exposure branch returns `2^EV`, not `e^EV`: `GetExposureScale`'s tail branch lands on Unity's `Exp2` wrapper, which multiplies by `ln2` and tail-calls `exp`, and the same method picks the fixed / auto / per-frame path from three settings flags

- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `GetExposureScale` VA `0xb814ed4`, `CalculateExposureParam` `0xb815128`, `CalcExposureParam` `0xb8152c8`, `ClampMatchOBAndFreeViewExposure` `0xb8151d4`, `Exp2` `0x8e7c11c`, unnamed `e^x` helper `0x4017c18`, `CopyFromSetting` `0x99879d4`, `PerFrameUpdateAutoEv` `0x9987038`; `.rodata` `0x3bda70` (`ln2`), `0x3bdc64` (`1.2`), `0x3be6dc` (`0.1`), `0x45bdb8` (table + `32/ln2`)
- **Method**: `tools/coi/elf_meta.py --apk-dir workspace/x disasm <VA>` for the Capstone view, then a second, independent view with the from-scratch AArch64 interpreter `tools/coi/a64mini.py` (no Capstone; lifts a documented subset and raises `Unsupported` otherwise). Method boundaries and names from `tools/coi/elf_meta.py names` / `workspace/work/where.py <VA>` against the 42-byte method table. The interpreter was validated by re-running each block from its first arithmetic instruction with arguments supplied from outside, and comparing against hand arithmetic: `CalculateExposureParam(1,1,1)`, `(0.5,2,2)`, `(2,1,0.5)`; `ClampMatchOBAndFreeViewExposure` at `(10, 0.25, 1.75, 4, 0.5, 0.1)` against `lo=0.5, hi=4`; `max(scale, 0.1)` at `0.0083, 0.5, 0.05`; and `Exp2`'s constants re-evaluated in Python. Three decoder bugs in the interpreter were found and fixed this way (bit test for `fcsel`, its condition field, and `fmov #imm8`); the vendor `exp` polynomial at `0x45bdb8` was re-derived by hand (`T[0]=1.0`, `c(0x128)=32/ln2=46.16624130844683`, `c(0x148)=1/ln2`) and reproduces `e^x` for `x = 1, 2` to six places, which is what identifies `0x4017c18` as `exp`.
- **Observation**: `GetExposureScale(this, settings=x1)` guards on `[settings+0x2c]` first (per-frame), then `[settings+0x1c]` (auto), and otherwise loads `s0 = [settings+0x14]` and tail-branches `b 0x8e7c11c` with the same (untouched) `s0`. The method at `0x8e7c11c` is named `Exp2` in the metadata (row 162461) and covers `0x8e7c11c`–`0x8e7c1c4`; its body multiplies `s8` by `[0x3bda70] = 0x3f317218 = 0.6931472f` (the float nearest `ln2`), loads `d8` back and tail-calls `b 0x4017c18`. That target has no il2cpp method name (`where.py` reports "before first method"), so it is identified only by its constants: a 32-entry table starting `T[0]=1.0`, `c(0x128)=32/ln2 = 46.16624130844683`, and `c(0x148)=1/ln2`. Driving that arithmetic in Python reproduces `e^x` to six places at `x = 1` and `x = 2` (2.718282, 7.389056). So the composed value is `exp(ln2 · EV) = 2^EV`. Metadata names are `GetExposureScale` (`0xb814ed4`), `CalculateExposureParam` (`0xb815128`) and `CalcExposureParam` (`0xb8152c8`) — three distinct methods, not one. The per-frame branch goes `CopyFromSetting(0x99879d4)` → `0xaabac1c()` (`smoothDeltaTime`) → `PerFrameUpdateAutoEv(this, settings, 0x9987038)`; the auto branch reads `s8=[+0x20]`, `s9=[+0x24]`, `s10=[+0x28]` and tail-branches to `CalculateExposureParam`; the `CalcExposureParam` epilogue clamps with `fcsel s0, s0(0.1), s8, mi` (max), and, when `[[0x10477898]+0x78]` is non-null and `[manager+0x75] != 0`, routes through `ClampMatchOBAndFreeViewExposure`, which loads `s9=[[blk+0x78]+0x10]`, `s10=[[blk+0x78]+0x14]` and returns `min(max(scale, lo), hi)` via two `fcsel`s. Every branch converges on that clamp. Interpreter results: `CalculateExposureParam(1,1,1)=0.008333333`, `(0.5,2,2)=0.008333333`, `(2,1,0.5)=0.016666666`; `ClampMatchOBAndFreeViewExposure` returned `4.0, 0.5, 1.75, 4.0, 0.5, 0.5` for inputs `10, 0.25, 1.75, 4, 0.5, 0.1` with `lo=0.5, hi=4`.
- **Location**: VA `0xb814ed4`–`0xb814f50` (dispatch), `0xb815044`–`0xb815084` (auto), `0xb814fd8`–`0xb815040` (per-frame), `0xb815128`–`0xb81516c` (gain), `0xb8153a4`–`0xb8153b0` (max-0.1), `0xb8151d4`–`0xb815280` (clamp), `0x8e7c11c`–`0x8e7c18c` (`Exp2` wrapper), `0x4017c18`–`0x4017cb8` (the unnamed `e^x` helper); pools `0x3bda70`, `0x3bdc64`, `0x3be6dc`, `0x45bdb8`
- **Excerpt**:
```
; SceneSetting.GetExposureScale, fixed branch
0xb814f34  ldr  s0, [x19, #0x14]     ; EV
0xb814f50  b    #0x8e7c11c           ; -> Exp2
; .::Exp2  (metadata row 162461, 0x8e7c11c..0x8e7c1c4)
0x8e7c180  ldr  s0, [x8, #0xa70]     ; 0x3bda70 = 0.6931472f = ln2
0x8e7c184  fmul s0, s8, s0           ; EV * ln2
0x8e7c18c  b    #0x4017c18           ; -> unnamed e^x helper
; .::GetExposureScale, auto branch
0xb815048  ldp  s8, s9, [x19, #0x20] ; s0 = +0x20, s1 = +0x24
0xb815050  ldr  s10, [x19, #0x28]    ; s2 = +0x28
0xb815084  b    #0xb815128           ; -> CalculateExposureParam
; .::ClampMatchOBAndFreeViewExposure
0xb815248  ldp  s9, s10, [x9, #0x10] ; lo = [[..+0x78]+0x10], hi = [[..+0x78]+0x14]
0xb81526c  fcsel s0, s10, s8, mi     ; min(hi, in)
0xb815274  fcsel s0, s9, s0, gt      ; max(lo, ..)
```
- **Interpretation**: This corrects the fixed-exposure reading carried forward from E-0059, which recorded only that the branch "tail-branches to `0x8e7c11c` with `[settings+0x14]` in `s0`" and did not name the callee. The callee is Unity's `Exp2`, and because its own body applies `· ln2` before the `e^x` tail call, the visible result is `2^EV`: an exposure value of `+1.0` doubles the linear image, `−1.0` halves it. That is the usual photographic convention and it matters for a preview, because using `e^EV` instead makes `+1.0` a `2.718×` lift rather than `2.0×` — a 36 % error that grows with the magnitude of EV, and one that a screenshot fit can partly hide at small EV. The stage is CPU-side and per frame, and its output is one global float (`SetExposureParam` → `Shader.SetGlobalFloat`, E-0059), so it multiplies the whole rendered image in linear light before the tone curve, unlike the colour key's `1 + bri` which is per-group and inside the grade. The three paths (a fixed EV, an auto gain from three settings floats, a per-frame smoothed auto gain) all pass through the same `max(·, 0.1)` and, when `[manager+0x75]` is set, the runtime `clamp(lo, hi)`. Whether the per-frame path re-enters `CalculateExposureParam` each frame (so that `EV` itself is integrated from scene luminance) was not traced past `PerFrameUpdateAutoEv`'s entry and is **not** claimed here. The shader-side landing point is still `max(_ExposueOffsetValue + _CameraExposure, 0.0) * rgb` (E-0050); this entry does not claim which of the two uniforms carries the `2^EV` value, and `_CameraExposure` vs `_ExposueOffsetValue` remains the open naming question.
- **Relates to**: E-0050, E-0059, E-0147; H-7 (corrects the "separate exposure stage" line: the multiplier is `2^EV`); Q-2; issue #90

### E-0188: `CODPostEffectProfile` (`ScriptableObject`, size `0x98`) holds one non-serialized `changed` bool and 15 sub-setting references (`BCGS` `+0x20` through `VulkanVRSConfig` `+0x90`), with `ACES` (`+0x30`) typed as `SimpleACESSetting` wrapping `RuntimeData`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Resolved `s_Il2CppMetadataRegistration` (`0x0fcc19e0`) -> `fieldOffsets` (`0x101373b0`) and `s_Il2CppCodeRegistration.methodPointers` (`0x0f4c9848`), enumerated `CODPostEffectProfile` (`TD[19569]`, 48 fields, 38 methods) and all 15 nested `CODPostEffectChain+*` setting classes (`TD[19532..19558]`) from `global-metadata.dat` (`A-1.1`), and cross-checked every instance field offset and constructor against plain-page AArch64 disassembly of `CODPostEffectProfile..ctor` (`0x0998b634`), `CopyFrom` (`0x0998bea0`), and `GameEngine.SceneSetting.OpenOnePassToneMapping` (`0x0996517c`) with Capstone 5.0.9.
- **Observation**: `CODPostEffectProfile` (`UnityEngine.ScriptableObject`, instance size `0x98`) has 16 instance fields, 2 static scratch-profile fields (`+0x00 mDefault`, `+0x08 lerpProfile`), and 30 compiler-generated `<>f__am$cache0..1D` delegate slots (`+0x10..+0xf8`). Every sub-setting inherits `CODPostEffectChain+BaseSetting` (`TD[19539]`: `+0x10 bool enabled`, `+0x11 bool m_IsPrivateCopy` non-serialized). Instance fields in exact offset and declaration order:
  - `+0x18 <changed>k__BackingField` (`bool`, non-serialized; `get_changed` `0x0998bc2c` and `set_changed` `0x0998bc34` have `0` callers across `il2cpp`).
  - `+0x20 BCGS` (`BCGSColorGradingSetting`, `TD[19557]`): `masterKey` (`+0x18`), `masterTemperature` (`+0x20`), `darkKey` (`+0x28`), `middleKey` (`+0x30`), `brightKey` (`+0x38`); each `ColorKey` (`TD[19558]`) has `tintColor`, `brightnessOffset`, `saturation`, `minEffectiveLumaRange`, `maxEffectiveLumaRange`, plus non-serialized `runtimeColor` (`+0x30`).
  - `+0x28 Exposure` (`ExposureSetting`, `TD[19541]`): `exposureEV`, `noTargetCamEV`, `useRealCameraParameter`, `m_ShutterSpeed`, `m_ISO`, `m_Aperture`, `m_UseAutoExposure`, `neutralGrey`, `maxDynamicEv`, `minDynamicEv`, `lit2darkSpeed`, `dark2litSpeed`, `probeForwardDistance`, `probeHitBackwardOffset`, `forwardDist`, `checkInterval`, `previewWithLightprobeInEditor`, `isUseCurve`, `AnimationCurve curve` (`+0x58`), static `autoEvProcessor`.
  - `+0x30 ACES` (`SimpleACESSetting`, `TD[19543]`): `+0x14 Vector2 toe`, `+0x1c..+0x30 float shoulderAngle, shoulderShoot, toeStrength, toeLift, shoulderStrength, shoulderLift`, `+0x34 Vector2 whitePoint`, `+0x3c float gamma` (`1.0f` in `.ctor`), and `+0x40 RuntimeData runtimeData` (`TD[19540]`: `+0x40..+0x4c float aces_a..d`, `+0x50 Vector4 aces_pack`, `+0x60 float whitePoint`).
  - `+0x38 Bloom` (`BloomSetting`, `TD[19533]`): `intensity`, `threshold`, `iterations`, `iterations_foe`, `antiFlicker`, `sampleScale`, `intensity_nuclearBomb`, `threshold_nuclearBomb`, `useDirtMask`, `dirtTexture`, `dirtIntensity`, `DirtTilling`.
  - `+0x40 GaussianBloom` (`GaussianBloomSetting`, `TD[19546]`): `downScale`, `intensity`, `threshold`, `iterations`, `maxGaussianSamples`, `bloomSizeScale`, `bloom1Size..bloom4Size`, `bloom1Tint..bloom4Tint`, `useDirtMask`, `dirtTexture`, `dirtIntensity`, `dirtTilling`, `enableDebugLog`.
  - `+0x48 SimpleBlurSetting` (`TD[19552]`): `blurOffset`. `+0x50 RadBlur` (`radBlurSetting`, `TD[19545]`): `m_radBlurStrength`, `m_radBlurFactor`, `m_radBlurOffset`, `m_radBlurCenterOffset`. `+0x58 Distort` (`distortSetting`, `TD[19537]`): `m_distortStrength`, `m_distortTiling`, `m_distortOffset`.
  - `+0x60 Godray` (`GodRaySetting`, `TD[19547]`): `mGodrayColorTint`, `mGodrayThreshold`, `mGodrayThresholdSmoothness`, `mGodrayIntensity`, `mGodrayDistance`. `+0x68 CharacterMotionBlur` (`CharacterMotionBlurSetting`, `TD[19535]`): `m_MotionBlurRange`, `m_MotionBlurIntensity`, `mDownsample`. `+0x70 WaterWave` (`WaterWaveSetting`, `TD[19555]`): `WaveTime`, `UVOffset`, `DistortIntensity`.
  - `+0x78 CSAEConfig` (`ComputeShaderAutoExposureConfig`, `TD[19532]`): `targetMidGrey`, `lowPercent`, `highPercent`, `minEV`, `maxEV`, `compensation`, `speedDown`, `speedUp`, `fixedEyeAdaptation`, `isDebugEV`, `DebugValue`, `CalcInGamma`, `isUseCurMapping`, `lumCurveMap`, `isLumCurveLimitMin`, `limitMinLumCurve`, `isLumCurveLimitMax`, `limitMaxLumCurve`, `isDebugForHistogram`, `exposureDebugMode`, `displayFinalImageHistogramAsRGB`, `showTonemapCurveAlongHistogramView`, `centerHistogramAroundMiddleGrey`.
  - `+0x80 SSAOConfig` (`TD[19550]`): `kernealSampleCount`, `_Intensity`, `_Radius`, `_FirstPersonIntensity`, `_FirstPersonRadius`, `_DirectLightingStrength`, `SSAODownSample`, `SSAOBlurResult`, `NormalQuality`. `+0x88 LobbyDofConfig` (`TD[19556]`): `bokehRadius`, `focusDistance`, `focusRange`, `frontBlur`, `backBlur`, `useG1pDof`, `g1PfocusDistance`, `g1PfocusRange`, `dofEffectClarifyIntensity`. `+0x90 VulkanVRSConfig` (`TD[19554]`): `BrightnessSensitivity`, `BrightnessThreshold`, `motionSensitivity`, `errorSensitivity`.
- **Location**: `global-metadata.dat` `TD[19569]` (offset `0x31317a4`) and `TD[19532..19558]`; `libunity.so` VAs `0x0998b634`–`0x0998bc18` (`CODPostEffectProfile..ctor`), `0x0998bea0` (`CopyFrom`), `0x0996524c`–`0x099652cc` (`SceneSetting.OpenOnePassToneMapping`)
- **Excerpt**:
  ```
  0x0996525c: bl   #0x998bc3c            ; profile = CODPostEffectProfile.get_Default()
  0x0996526c: ldr  x21, [x20, #0x30]     ; x21 = profile.ACES (SimpleACESSetting)
  0x09965288: bl   #0x99631ec            ; SceneSetting.SetACESParam(profile.ACES)
  0x0996528c: cbnz x19, #0x9965294       ; if (overrideBCGS == null)
  0x09965290: ldr  x19, [x20, #0x20]     ;   overrideBCGS = profile.BCGS
  0x099652b4: bl   #0x9965324            ; SceneSetting.SetBCGSParam(overrideBCGS)
  0x099652b8: ldr  x1, [x20, #0x28]      ; x1 = profile.Exposure (ExposureSetting)
  0x099652cc: b    #0x99657c8            ; SceneSetting.SetExposureParam(profile.Exposure, true)
  ```
- **Interpretation**: Completes T-29's field census and refines E-0087 and E-0088 at L3: `CODPostEffectProfile.ACES` (`+0x30`) is `SimpleACESSetting` rather than a bare `RuntimeData`. In E-0088's 232-word serialized `CODPostEffectProfile` layout, `BCGS` occupies words `0..33` (`34` words), `Exposure` occupies `34..64` (`31` words with a 2-keyframe `AnimationCurve`; a 3rd keyframe adds `4` floats to yield E-0088's 236-word profile at `81`), `SimpleACESSetting`'s authoring fields (`enabled` through `gamma = 1.0f`) occupy `65..76` (`12` words), `SimpleACESSetting.runtimeData` occupies `77..85` (`9` words: `aces_a..d`, `aces_pack`, `whitePoint`), and `Bloom..VulkanVRSConfig` occupy `86..231` (`146` words). At runtime, `SimpleACESSetting`'s embedded `RuntimeData` sits at `+0x40..+0x60`, matching `SetACESParam`'s `[x19, #0x10/#0x40..#0x4c/#0x60]` loads in E-0056. None of the 12 post-ACES sub-settings contains a colour-grading LUT (`dirtTexture` on `Bloom`/`GaussianBloom` is a lens-dirt mask).
- **Relates to**: E-0035, E-0056, E-0087, E-0088, E-0093, E-0189; H-3, H-10; Q-2, Q-4; issue #102, T-29

### E-0189: `CODPostEffectChain+RuntimeData.Default()` loads `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` from plain `.rodata` `0x0031be30` and `50.0f` into `whitePoint`, matching the 12 common `CODPostEffectProfile` assets bit for bit
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain-page methods `CODPostEffectChain+RuntimeData.Default` (`0x0998ae40`), `SimpleACESSetting..ctor` (`0x0998aaf8`), `CODPostEffectProfile..ctor` (`0x0998b714`–`0x0998b778`), and `CODPostEffectProfile.get_Default` (`0x0998bc3c`) in `libunity.so` (`A-1.2`) with Capstone 5.0.9, and unpacked the 16-byte `.rodata` vector at `0x0031be30`.
- **Observation**: `RuntimeData.Default()` (`0x0998ae40`, called by `SimpleACESSetting..ctor` at `0x0998ab54` and inlined into `CODPostEffectProfile..ctor` via `0x0998b758`) loads `q0` from plain `.rodata` `0x0031be30`, stores `q0` twice (`stp q0, q0, [x8]`) into both `aces_a..d` (`+0x00..+0x0c`) and `aces_pack` (`+0x10..+0x1c`), and writes `0x42480000` (`50.0f`) into `whitePoint` (`+0x20`). At `.rodata` `0x0031be30`, the 16 bytes are `91 6d 8f 41 87 6d 5b 3e 57 db 8a 41 62 db 86 40` (`0x418f6d91, 0x3e5b6d87, 0x418adb57, 0x4086db62` = `17.92849922f, 0.21428500f, 17.35709953f, 4.21428013f`), identical byte-for-byte to the 12 common `CODPostEffectProfile` records in E-0089 and E-0093.
- **Location**: `libunity.so` VAs `0x0998ae40`–`0x0998ae68` (`RuntimeData.Default`), `0x0998ab54` (`SimpleACESSetting..ctor`), `0x0998b758` (`CODPostEffectProfile..ctor`), and `.rodata` VA `0x0031be30`
- **Excerpt**:
  ```
  0x0998ae54: adrp x9, #0x31b000
  0x0998ae58: ldr  q0, [x9, #0xe30]      ; [0x0031be30] = (17.9285, 0.214285, 17.3571, 4.21428)
  0x0998ae5c: mov  w9, #0x42480000       ; 50.0f
  0x0998ae60: str  w9, [x8, #0x20]       ; whitePoint = 50.0f
  0x0998ae64: stp  q0, q0, [x8]          ; aces_a..d = q0; aces_pack = q0
  0x0998ae68: ret
  ; .rodata 0x0031be30: 91 6d 8f 41 87 6d 5b 3e 57 db 8a 41 62 db 86 40
  ```
- **Interpretation**: Qualifies E-0056 and E-0057: the default Narkowicz-divided-by-`0.14` ACES coefficients **do** ship as compiled constants in `libunity.so` `.rodata`, and the 12 common `CODPostEffectProfile` assets simply retain `SimpleACESSetting`'s C# constructor default (`RuntimeData.Default()`). E-0056 and E-0057 missed `0x0031be30` because they searched for raw `(2.51f, 0.03f, 2.43f, 0.59f)` and IEEE-exact quotients `2.51f/0.14f`..`0.59f/0.14f` (`0x418f6db7, 0x3e5b6db7, 0x418adb6e, 0x4086db6e`), whereas the C# source wrote 6-significant-digit decimal literals `(17.9285f, 0.214285f, 17.3571f, 4.21428f)` (differing by `38, 48, 23, 12` ULPs; after `× 0.14f`, `(2.509990f, 0.030000f, 2.429994f, 0.589999f)`). Whenever `profile == null` (`OpenOnePassToneMapping` `0x0996525c`), `CODPostEffectProfile.Default` (`get_Default` `0x0998bc3c`) instantiates a fresh profile with these exact `.rodata` defaults.
- **Relates to**: E-0056, E-0057, E-0072, E-0088, E-0089, E-0093, E-0188; H-3; Q-2, Q-4; issue #102, T-29

### E-0190: Built-in Graphic Styles swap `CODPostEffectChain.m_Profile` (`+0xd0`) from `SceneInfo.GetUsedGraphicStyles()` via `SystemSetting.ApplyGraphicsStyle`, switching all 15 sub-settings by pointer without mutating any profile asset
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-4, Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Disassembled plain-page methods `GameBase.SceneInfo.{GetUsedGraphicStyles,ApplySettingInternal}` (`0x0b68af60`, `0x0b68a740`), `GameEngine.SystemSetting.{ChangeGraphicsStyles,ApplyGraphicsStyle,set_BrGraphicStyleValue}` (`0x066c6594`, `0x066c494c`, `0x066c4cf0`), and `CODPostEffectChain.ApplyPostEffectProfile` (`0x09a16a9c`), plus `GameEngine.PlayerCamera.ApplyPostEffectProfile` (`0x0707f014`, `0x9E` page `0x707f000` under the E-0061 rule), with Capstone 5.0.9.
- **Observation**: `SceneInfo.ApplySettingInternal` (`0x0b68a98c`–`0x0b68a9b8`) calls `this.GetUsedGraphicStyles()` (`0x0b68af60`, returning `CODPostEffectProfile[]` from `+0x88 graphicStyles_EN` when localized and non-empty, else `+0x80 graphicStyles`) and passes the array to `SystemSetting.ChangeGraphicsStyles` (`0x066c6594`), which stores it at `SystemSetting.mCurrentProfilers` (`+0x278`) and tail-calls `SystemSetting.ApplyGraphicsStyle()` (`0x066c494c`). Mode setters (`set_DMZ/Br/Pvp/PveGraphicStyleValue`, updating `+0x140..+0x14c` and `PlayerPrefsManager`) likewise call `ApplyGraphicsStyle()`, which selects the active mode's style index `idx`, sets `TriggerManager.instance.PostEffectStyle = idx`, indexes `mCurrentProfilers[idx]` (falling back to `mCurrentProfilers[0]` if out of bounds or null, `0x066c4ae4`–`0x066c4b38`), and tail-calls `PlayerCamera.ApplyPostEffectProfile(profile)` (`0x0707f014`) -> `CODPostEffectChain.ApplyPostEffectProfile(profile)` (`0x09a16a9c`). The latter stores the asset reference into `this.m_Profile` (`str x20, [x23]` at `0x09a16b60`, where `x23 = this + 0xd0`) and runs `CheckSupport()`, `CheckSupportBloom()`, and `ResetAllSettings()` without writing any field of `profile`.
- **Location**: `libunity.so` VAs `0x0b68af60`, `0x0b68a98c`–`0x0b68a9b8`, `0x066c6594`–`0x066c6670`, `0x066c494c`–`0x066c4b74`, `0x0707f014`, `0x09a16a9c`–`0x09a16bf0`
- **Excerpt**:
  ```
  0x066c4ad8: bl   #0x98fe890            ; TriggerManager.instance.set_PostEffectStyle(idx)
  0x066c4adc: ldr  x8, [x19, #0x278]     ; SystemSetting.mCurrentProfilers
  0x066c4af4: add  x8, x8, w20, sxtw #3
  0x066c4afc: ldr  x20, [x8, #0x20]      ; profile = mCurrentProfilers[idx]
  0x066c4b38: ldr  x20, [x8, #0x20]      ; fallback mCurrentProfilers[0] if null
  0x066c4b74: b    #0x707f014            ; PlayerCamera.ApplyPostEffectProfile(profile)
  ; inside CODPostEffectChain.ApplyPostEffectProfile (x23 = &this.m_Profile at +0xd0):
  0x09a16b60: str  x20, [x23]            ; this.m_Profile = profile
  0x09a16be0: bl   #0x9a1150c            ; CheckSupport()
  0x09a16be8: bl   #0x9a11aa4            ; CheckSupportBloom()
  ```
- **Interpretation**: Selecting one of the five named built-in Graphic Styles is a pure pointer swap of `CODPostEffectChain.m_Profile` (`+0xd0`) across the scene's `CODPostEffectProfile[]` table (and a style-index update on `TriggerManager` for volume triggers). All 15 sub-settings (`BCGS`, `Exposure`, `ACES`, `Bloom`, …) switch together to that style's asset, and the underlying `CODPostEffectProfile` assets remain untouched.
- **Relates to**: E-0018, E-0028, E-0029, E-0102, E-0188, E-0191, E-0192; Q-4, Q-6; issue #102, T-29

### E-0191: Share-code import and Customize Color never mutate `CODPostEffectProfile` assets: `ApplyPlanProfileCode` writes only 22 `PlayerPrefs` ints, `BRColorLabController` deep-copies `BCGSColorGradingSetting`, and `CODPostEffectProfile.CopyFrom` targets only `LerpProfile`
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-4
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Scanned all `b`/`bl` branches across `il2cpp` (`0x0450d0dc`–`0x0f03f630`) and all 493,116 method signatures in `global-metadata.dat` (`A-1.1`) for `CODPostEffectProfile` consumers, and disassembled plain-page methods `GameUI.BRColorLabController.{CheckGetInitProfile,CopyProfiles,InitializeDefaultProfiles,OnResetBtnClick,ApplyCustomColor,ApplyPlanProfile,ApplyColorParam,GetOnePlanProfileFromLocal_New}` (`0x0bbab268`, `0x0bbab5a8`, `0x0bbae0b4`, `0x0bbb3020`, `0x0bbae4f0`, `0x0bbae624`, `0x0bbae834`, `0x0bbaba30`) and `CODPostEffectProfile.{get_LerpProfile,CopyFrom}` (`0x0998bd18`, `0x0998bea0`), plus `SettingMobileGraphicStyleController.OnApplyBtnClickCallback` (`0x0e7b2f58`), `BRColorLabController.ApplyPlanProfileCode` (`0x0bbb17d8`), and `MatchGameUIScene.OnChangeColorStyle` (`0x07e16ed4`) (page-XOR decoded per E-0061), with Capstone 5.0.9.
- **Observation**: (1) Share-code import (`OnApplyBtnClickCallback` `0x0e7b3040` -> `ApplyPlanProfileCode` `0x0bbb17d8`–`0x0bbb2b08`) calls `String.Split` and 22 `Int32.Parse` -> `PlayerPrefsManager.SetCurrentPlayerInt` pairs, touching zero `CODPostEffectProfile` or `BCGSColorGradingSetting` objects before firing `CommonSettingFunction.NotifyRefreshSettingData()` (`0xed1c24c`). (2) `BRColorLabController.CheckGetInitProfile` (`0x0bbab37c`–`0x0bbab494`) populates `InitColorProfiles` (`+0x98`, `List<BCGSColorGradingSetting>`) with `SceneInfo.GetUsedGraphicStyles()[i].BCGS` (`+0x20`, padded to 5 with `styles[0].BCGS`), and `InitColorProfiles` is only ever passed as the read-only `source` (`x1`) of `CopyProfiles` (`0x0bbab5a8` in `InitializeDefaultProfiles`, `ApplyPlanProfile`, and `OnResetBtnClick`). Inside `CopyProfiles` (`0x0bbab670`–`0x0bbab69c`), every element is cloned into a freshly allocated `new BCGSColorGradingSetting()` via `BCGSColorGradingSetting.CopyFrom` (`0x09984028`). (3) When a custom plan (`planIndex >= 1`) is applied (`OnChangeColorStyle` `0x07e16ed4` -> `ApplyCustomColor` `0x0bbae4f0`), `GetOnePlanProfileFromLocal_New` allocates a fresh `new BCGSColorGradingSetting()` (`0x0bbabb90`–`0x0bbabb9c`) from `PlayerPrefs`, `ApplyPlanProfile` deep-copies into `CurProfiles` (`+0xc8`), and `ApplyColorParam` (`0x0bbae834`–`0x0bbae8cc`) tail-calls `PlayerCamera.SetOverrideBCGS(CurProfiles[CurProfileIndex])` (`0x0707f1b8`), setting `CODPostEffectChain.m_OverrideBCGS` (`+0x920`) (`OnChangeColorStyle` passes `null` when `planIndex < 1`). (4) Whole-binary caller scan confirms `CODPostEffectProfile.CopyFrom` (`0x0998bea0`) has only `2` callers (`EnvSwitch_PostEffect.Lerp` `0x073b1dcc` and `CODPostEffectChain.ApplyPostEffectProfile` `0x09a16c64`), both copying into the runtime scratch `CODPostEffectProfile.LerpProfile` (`ScriptableObject.CreateInstance<CODPostEffectProfile>()` at `0x0998bdc4`).
- **Location**: `libunity.so` VAs `0x0bbab37c`–`0x0bbab494`, `0x0bbab670`–`0x0bbab69c`, `0x0bbabb90`–`0x0bbabb9c`, `0x0bbae4f0`–`0x0bbae8cc`, `0x0bbb17d8`–`0x0bbb2b08`, `0x0e7b2f58`–`0x0e7b3090`, `0x07e16ed4`–`0x07e16fd8`, `0x0998bd18`–`0x0998c000`
- **Excerpt**:
  ```
  ; BRColorLabController.CopyProfiles(source, destination) loop:
  0x0bbab670: bl   #0xc4b93ac            ; x20 = il2cpp_object_new(BCGSColorGradingSetting)
  0x0bbab67c: bl   #0x9982cf0            ; BCGSColorGradingSetting..ctor(x20)
  0x0bbab68c: bl   #0x9984028            ; x20.CopyFrom(sourceItem)
  0x0bbab69c: bl   #0x8381f8c            ; destination.Add(x20)
  ; BRColorLabController.ApplyColorParam() tail:
  0x0bbae890: bl   #0x83878f4            ; x19 = this.CurProfiles.get_Item(this.CurProfileIndex)
  0x0bbae8cc: b    #0x707f1b8            ; PlayerCamera.SetOverrideBCGS(x19)
  ```
- **Interpretation**: Settles T-29's mutation question at L3: shipped `CODPostEffectProfile` assets and their `BCGS` sub-objects are strictly read-only at runtime. Share-code import writes only `PlayerPrefs` integers, Customize Color edits freshly allocated `BCGSColorGradingSetting` clones and binds the active one to `CODPostEffectChain.m_OverrideBCGS`, and trigger transitions interpolate only inside the runtime-instantiated `CODPostEffectProfile.LerpProfile`.
- **Relates to**: E-0036, E-0063, E-0064, E-0095, E-0188, E-0190, E-0192; H-1; Q-1, Q-4; issue #102, T-29

### E-0192: Selecting base preset `0..4` (`ProfileIdx` / `f[0]`) inside a Custom Color plan updates only `m_OverrideBCGS = CurProfiles[f[0]]` and leaves `CODPostEffectChain.m_Profile`'s `Exposure`, `ACES`, and `Bloom` unchanged
- **Date**: 2026-11-24
- **Contributor**: Arena Agent Mode (Arena coding agent)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-4, Q-6
- **Artifact**: A-1 (split A-1.1: `assets/bin/Data/Managed/Metadata/global-metadata.dat`; split A-1.2: `lib/arm64-v8a/libunity.so`)
- **Method**: Traced how share-code field 0 (`ProfileIdx` / `CurProfileIndex` `+0xd4`) is consumed in `BRColorLabController.OnDynamicItemClick` (`0x0bbb2de0`, `0x9E` page `0xbbb2000`), `ApplyCustomColor` (`0x0bbae4f0`, plain), and `ApplyColorParam` (`0x0bbae834`, plain), and compared the downstream consumers `CODPostEffectChain.GetBCGS` (`0x09a16714`, E-0095) and `SceneSetting.OpenOnePassToneMapping` (`0x0996517c`, plain) against `SystemSetting.ApplyGraphicsStyle` (`0x066c494c`, plain).
- **Observation**: Each Custom Color plan (`Plan1..Plan5`, `+0xa0..+0xc0`) stores a 5-element `List<BCGSColorGradingSetting>` seeded from `SceneInfo.GetUsedGraphicStyles()[0..4].BCGS` (`CheckGetInitProfile` `0x0bbab394`–`0x0bbab494`), and `CurProfileIndex` (`+0xd4`, `0..4`, serialized as share-code field 0 `ProfileIdx`, E-0063) selects which slot of `CurProfiles` (`+0xc8`) is active. Selecting a base preset tile in Customize Color (`OnDynamicItemClick` `0x0bbb2e34`–`0x0bbb2eac`) or activating a saved/imported custom plan (`ApplyCustomColor` `0x0bbae57c`–`0x0bbae5bc`) updates `this.CurProfileIndex` and calls `ApplyColorParam()` -> `PlayerCamera.SetOverrideBCGS(CurProfiles[CurProfileIndex])`, without calling `SystemSetting.set_*GraphicStyleValue` or `PlayerCamera.ApplyPostEffectProfile`. Downstream, both the multi-pass `Uber` path (`CODPostEffectChain.GetBCGS` returning `m_OverrideBCGS ?? realProfile.BCGS`, E-0095) and the one-pass path (`SceneSetting.OpenOnePassToneMapping` `0x0996526c`–`0x099652cc`, E-0188) substitute `overrideBCGS` exclusively for `SetBCGSParam` while reading `ACES` (`+0x30`), `Exposure` (`+0x28`), and `Bloom` (`+0x38`) from `CODPostEffectChain.m_Profile` (`realProfile`).
- **Location**: `libunity.so` VAs `0x0bbab3e8`–`0x0bbab404` (`CheckGetInitProfile`), `0x0bbae57c`–`0x0bbae5bc` (`ApplyCustomColor`), `0x0bbb2e34`–`0x0bbb2eac` (`OnDynamicItemClick`), `0x0996526c`–`0x099652cc` (`OpenOnePassToneMapping`)
- **Excerpt**:
  ```
  ; CheckGetInitProfile: extracts only .BCGS (+0x20) from each Graphic Style profile
  0x0bbab3e8: ldr  x8, [x25, x24, lsl #3] ; styles[i] (CODPostEffectProfile)
  0x0bbab3f0: ldr  x0, [x19, #0x98]       ; this.InitColorProfiles
  0x0bbab3f8: ldr  x1, [x8, #0x20]        ; styles[i].BCGS
  0x0bbab400: bl   #0x8381f8c             ; InitColorProfiles.Add(styles[i].BCGS)
  ; OnDynamicItemClick(int idx): updates CurProfileIndex (+0xd4) -> ApplyColorParam()
  0x0bbb2e34: str  w20, [x19, #0xd4]      ; this.CurProfileIndex = idx
  0x0bbb2eac: b    #0xbbae834             ; BRColorLabController.ApplyColorParam()
  ```
- **Interpretation**: Distinguishes built-in Graphic Styles from Custom Color plans (`Custom 1..5`): choosing built-in Graphic Style `m` swaps `CODPostEffectChain.m_Profile = styles[m]` and clears `m_OverrideBCGS = null` (`OnChangeColorStyle`), switching all 15 sub-settings; by contrast, choosing `Custom 1..5` with base preset `f[0] = m` applies `CurProfiles[m]` (`BCGS` only) via `m_OverrideBCGS` while keeping `Exposure`, `ACES`, and `Bloom` from whichever built-in `SystemSetting.*GraphicStyleValue` profile was already bound to `m_Profile`.
- **Relates to**: E-0063, E-0095, E-0188, E-0190, E-0191; H-1, H-3; Q-1, Q-4, Q-6; issue #102, T-29

### E-0193: `scripts/compare_models.py` updated to match `FILTERLAB_MODEL.md` §2.1 per-zone `k`-scaling, accept `--mode <val>`, and expose `sat1` ablation; Apex delta drops from `5.8` to `2.8`
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2, Q-3
- **Artifact**: derived from `docs/FILTERLAB_MODEL.md` §2.1 and `docs/HOW_IT_WORKS.md` §2–4 (no game bytes read)
- **Method**: Fixed three review findings from PR #69 on `scripts/compare_models.py`: (1) scaled `sg`, `tw`, and `gb` by zone weight `k` in `fl_grade()` and `fl_grade_with()` to match `FILTERLAB_MODEL.md` §2.1; (2) added `sat1` ("saturate once before colour") to `fl_grade_with()` and `ablate()`; and (3) replaced `argv[1]` split with `argparse` supporting both `--mode <val>` and positional `<val>`. Ran `python3 scripts/compare_models.py --mode check`, `--mode all`, and `--mode ablate`.
- **Observation**: Neutral code stays `0.00` Δ across all 11 patches (`check` passes). With per-zone `k`-scaling, the fitted baseline deltas vs model A are: Apex **mean 2.8, worst 13.1** (`red .8`, down from `5.8 / 13.1` in E-0078); Strong **mean 46.7, worst 235.8** (`grey 0.95`, down from `50.5 / 235.8`). On the `k`-weighted baseline, `sat1` alone yields **2.8 / 13.1** on Apex and **20.2 / 67.2** on Strong.
- **Location**: `scripts/compare_models.py`
- **Interpretation**: Confirms E-0078's structural conclusion — multi-pass per-zone saturation before tint causes the `grey 0.95` blow-up — while putting the harness in exact agreement with `FILTERLAB_MODEL.md` §2.1 and making `--mode check` and `sat1` ablation reproducible from the CLI. E-0078 is preserved unchanged as the historical baseline prior to the `k`-weighting fix.
- **Relates to**: E-0078, E-0079; H-6, H-8

### E-0194: FlowyOps' pinned MWIII Rust theme share code under youtu.be/DG9oc6rvroI is `3_1_45_145_308_408_128_87_579_1000_500_172_353_1159_0_0_0_1000_0_0_0_1000`
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): https://youtu.be/DG9oc6rvroI (FlowyOps, "CALL OF DUTY:MOBILE RUST GRAPHICS (BEFORE VS AFTER) MW3 PC-STYLE", uploaded 2026-07-17); comment `Ugw-tatvnAzZIhBFyN54AaABAg`. Video file not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --skip-download --write-info-json` for `https://youtu.be/DG9oc6rvroI`. Comment timestamps in that dump appear quantised (this comment's `timestamp` is `1784937600`, 2026-07-25 08:00 Asia/Manila). The 11.33 s vertical short was also downloaded to a workspace path (not committed) and inspected with `ffmpeg` 7.1.5 (`fps=2` stills) to confirm it is a before/after split.
- **Observation**: A root comment by `@FlowyOpsYt`, flagged `is_pinned: true`, with 12 likes, reads:

  ```
  Rust map color code
  3_1_45_145_308_408_128_87_579_1000_500_172_353_1159_0_0_0_1000_0_0_0_1000

   Let me know if it's working for you ,
  Subscribe for more!!
  ```

  The video is a stacked before/after short (upper panel labelled BEFORE, lower panel labelled AFTER) of the Rust map. The 22-integer string has no negative fields.
- **Location**: YouTube comment `Ugw-tatvnAzZIhBFyN54AaABAg` under `DG9oc6rvroI`
- **Excerpt**:
  ```
  Rust map color code
  3_1_45_145_308_408_128_87_579_1000_500_172_353_1159_0_0_0_1000_0_0_0_1000
  ```
- **Interpretation**: This is a public creator share code for an MWIII Rust theme, not a game-shipped preset. Field 0 is `3` (a Custom Color slot in `0..4`, E-0156 / E-0192). The remaining fields are otherwise ordinary (Range `45_145_308_408`, then Master/Dark/Middle/Bright hue-tint-brightness-saturation groups per E-0180). It is recorded here so later in-game checks can use the posted string verbatim.
- **Relates to**: H-1, E-0180, E-0156, E-0192

### E-0195: FlowyOps' Warzone Mobile Crash share code under youtu.be/MQT5LbkLsYk is `3_1_0_100_1000_1100_125_338_583_957_180_251_-188_1575_125_9_0_1000_0_0_0_1000`, with a negative Dark brightness field
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: n/a (external): https://youtu.be/MQT5LbkLsYk (FlowyOps, "CALL OF DUTY: MOBILE CRASH GRAPHICS (BEFORE VS AFTER) WARZONE MOBILE STYLE", uploaded 2026-07-23); comment `Ugyavm1jkFLeSxQLDFp4AaABAg` and reply `Ugyavm1jkFLeSxQLDFp4AaABAg.AZc-YWlm1xpAdIs0FE-RG0`. Video file not committed. The owner also pointed at a screenshot of this comment thread (not committed).
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --skip-download --write-info-json` for `https://youtu.be/MQT5LbkLsYk`. Comment timestamps in that dump appear quantised (`1784937600` = 2026-07-25 08:00 Asia/Manila for the code comment; `1794960000` = 2026-11-18 08:00 Asia/Manila for the reply). The 12.33 s vertical short was downloaded to a workspace path (not committed) and inspected with `ffmpeg` 7.1.5 (`fps=2` stills).
- **Observation**: A root comment by `@FlowyOpsYt` with 10 likes (the dump's `is_pinned` flag was false on this comment) reads:

  ```
  Color code !!! ( You can readjust it )

  3_1_0_100_1000_1100_125_338_583_957_180_251_-188_1575_125_9_0_1000_0_0_0_1000

  let me know how is it !!
  ```

  A reply to that comment by `@vesterioncodm`, 0 likes, reads `Your graphics doesn't work !!!`. The video is a stacked before/after short of the Crash map (upper panel labelled BEFORE, lower panel labelled AFTER). Counting 1-based fields in the posted string, field 13 is `-188`.
- **Location**: YouTube comment `Ugyavm1jkFLeSxQLDFp4AaABAg` under `MQT5LbkLsYk`; reply `Ugyavm1jkFLeSxQLDFp4AaABAg.AZc-YWlm1xpAdIs0FE-RG0`
- **Excerpt**:
  ```
  Color code !!! ( You can readjust it )

  3_1_0_100_1000_1100_125_338_583_957_180_251_-188_1575_125_9_0_1000_0_0_0_1000

  let me know how is it !!
  ```
- **Interpretation**: Per E-0180 the 22 fields are `ProfileIdx`, per-profile, `Range0..3`, then Master/Dark/Middle/Bright groups of hue, tint, brightness, saturation. Field 13 (1-based) is therefore Dark brightness. Import would accept the minus sign and store `-188` unchanged: E-0151 parses each part as a signed Int32 (`[ws][+|-]digits[ws]`), and E-0150 finds no range check in `ApplyPlanProfileCode` before `SetCurrentPlayerInt`. At render time, E-0158's `ColorKey.ConstrainValue` applies only an upper `fmin` of `(1, 2, 5, 5)` on `(brightnessOffset, saturation, minEffectiveLumaRange, maxEffectiveLumaRange)` — `+1000`, `2000`, `5000`, `5000` raw — with no lower bound in that helper, so a brightness of `-188` raw (`-0.188` in the shader's float units) sits below the `1.0` cap and would pass through that clamp unchanged. The `@vesterioncodm` reply is recorded only as an observation; it is not evidence that import or rendering failed. The companion Filter Lab decoder already treats brightness as a signed offset in `[-1000, 1000]` and round-trips this exact string; that is a generator check, not a game trace.
- **Relates to**: H-1, E-0150, E-0151, E-0158, E-0180

### E-0196: FlowyOps' BO6 Nuketown short compares a labelled Low graphics path with a Max/Very High path; no share code is posted, and the Max/Very High half is sharper, more specular, and shows lamp bloom
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/UQkYtmbObUI (FlowyOps / `@FlowyOpsYt`, title "CODM BO6 Nuketown 🔥 LOW vs HIGH Graphics #callofduty #shorts", uploaded 2026-08-05, duration 29 s / container 28.79 s, 1080×1920 60 fps). Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `-f 299+140 --write-comments --write-info-json` for `https://youtu.be/UQkYtmbObUI` (72 comments). Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected the short with `ffmpeg` 7.1.5 (`fps=1` stills, plus lossless stills at 2 s, 11 s, 16 s and 26 s). Split each still on the strongest mid-frame row-luma jump (around row 937–968 of 1920). Rec.709 luma and a simple chromatic saturation `(max−min)/max` were measured on a 700×320 centre crop of each half at those four times. A 1280×1116 Low | Max/Very High comparison (16 s car, 26 s interior) was built with `ffmpeg` `crop`/`hstack`/`vstack` and kept only in `workspace/`.
- **Observation**: The title and description call the comparison "LOW vs HIGH" and ask which setting looks better; they contain no 22-integer share code. None of the 72 comments is flagged `is_pinned`, and none contains a 22-integer share code. On every inspected gameplay still the upper half is labelled `LOW` and the lower half `MAX/VERY HIGH` (not "HIGH"). In a reply (`UgyOkczPnjMKHVdwVON4AaABAg.A_LqeECqnTEA_LyP7LCc6t`) to a viewer who asked whether the footage was a "custom graphics mod", `@FlowyOpsYt` wrote that it was "the very high / max graphics option with also other things enabled ,like bloom ,vulkan rendering ,super resolution etx". Across the matched shots, the Max/Very High half has visibly sharper edges (truck grille slats, foliage, weapon, floor tiles), stronger specular highlights on chrome and painted metal, and higher local contrast (deeper shade, crisper sun patches). The yellow car at 16 s reads as a clear yellow on Max/Very High and a more brownish/olive yellow on Low. In the 26 s interior, the ceiling lamp shows a bright glow on Max/Very High that is weak or absent on Low. Whole-panel mean luma is not uniformly higher on Max/Very High (often a few 0–255 units lower); a centre crop of the 16 s car shot is the exception (mean luma 128.6 vs 109.3 on Low). The two halves follow the same route and similar poses but are not pixel-locked (small camera/pose differences; an objective plate such as `GREEN HOUSE` is visible on one half in some frames).
- **Location**: YouTube video `UQkYtmbObUI`; creator reply `UgyOkczPnjMKHVdwVON4AaABAg.A_LqeECqnTEA_LyP7LCc6t`
- **Excerpt**:
  ```
  CODM BO6 Nuketown LOW vs HIGH Graphics comparison 🔥
  Which graphics setting looks better to you?

  @FlowyOpsYt (reply): Not a mod bro it's the very high / max graphics
  option with also other things enabled ,like bloom ,vulkan rendering ,
  super resolution etx
  ```
- **Interpretation**: This is daytime Nuketown, not one of the three night modes in which E-0103 caps `mDeviceLevel` from VeryHigh/Extreme (`>= 5`) down to High (`4`). That cap therefore would not apply here, which is consistent with the video being able to show a Max/Very High path that remains distinct from Low. The interior lamp glow is consistent with bloom being on for the Max/Very High recording and weak or off on Low; E-0102 disables bloom when one-pass tone mapping is on, so a Low path that is also a one-pass path would be expected to lose that glow, but this footage cannot show which RT format or `mUseOnePass` flag was used. Sharper edges are consistent with the creator-stated Super Resolution and with E-0169's post-`Uber` `SGSR` sharpening (achromatic ±23/255 edge delta), and possibly also with texture LOD or SMAA; a YouTube encode cannot isolate those causes. The car's hue/saturation shift and the contrast change could come from bloom plus a different ACES/one-pass path (E-0102, E-0071), from lighting/shadow quality, or from an unknown Graphic Style; nothing in the video or comments identifies a share code or a BCGS preset, so those colour differences are not attributed to the filter.
- **Relates to**: Q-6, E-0102, E-0103, E-0169, E-0071

### E-0197: Hachwa's Molotov short compares labelled Low, Medium, High and Very High paths; fire bloom/highlight area increases at High and Very High, and no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/rZ94w93-F5U (Hachwa / `@Hachwa`, title "🔥 Molotov Fire Effects on LOW vs MEDIUM vs HIGH vs VERY HIGH Graphics | COD Mobile", uploaded 2026-11-06, duration 11 s / container 10.94 s, 360×640 30 fps, 812,958 bytes, `yt-dlp` format 18). Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/rZ94w93-F5U` (6 comments, none flagged `is_pinned`). SABR-limited clients offered only format 18 (360p) for this short. Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=2` stills. Each still is a 4-high stack with on-screen labels `LOW`, `MEDIUM`, `HIGH`, `VERY HIGH` and horizontal seams near rows 150, 312 and 476 of 640. Rec.709 luma, a simple saturation `(max−min)/max`, and the share of pixels with luma ≥ 220 were measured on inner panel crops and on sky / mid-fire / grass sub-crops at 5.0 s (`f_10`) and 8.0 s (`f_16`), avoiding the label bars.
- **Observation**: The title and description name a Low vs Medium vs High vs Very High fire-effects comparison and contain no 22-integer share code. None of the 6 comments contains a share code. In a reply (`UgxEG9onxvzAIlkoveR4AaABAg.Acs60Jrbu4EAcs6854Jw7X`) `@Hachwa` wrote "My device doesn't support 😢 max"; a later reply (`UgwCE_juTIQGRS6h8ft4AaABAg.Acs5wTsNwp-Acx4ihLtNuK`) says "It really looks amazing on the highest settings! 🔥". Every inspected still is a four-panel stack of the same daytime multiplayer grassy-sheds scene (first-person, no BR HUD). The four recordings follow the same Molotov throw but are not pixel-locked (small pose/framing differences, largest on Low). At 5.0 s the mid-fire crop's share of pixels with luma ≥ 220 is 3.59% (Low), 1.24% (Medium), 8.80% (High) and 15.31% (Very High); at 8.0 s it is 2.39%, 1.32%, 4.71% and 10.62%. Whole-panel mean luma is not uniformly higher on the upper tiers (at 8.0 s: Low 134.9, Medium 133.1, High 124.8, Very High 133.3). Grass and sky hue stay similar across the four panels. The 360p encode and ~120-row panel height make a sharpness comparison unreliable, so none is claimed.
- **Location**: YouTube video `rZ94w93-F5U`; creator replies `UgxEG9onxvzAIlkoveR4AaABAg.Acs60Jrbu4EAcs6854Jw7X`, `UgwCE_juTIQGRS6h8ft4AaABAg.Acs5wTsNwp-Acx4ihLtNuK`
- **Excerpt**:
  ```
  🔥 Molotov Fire Effects on LOW vs MEDIUM vs HIGH vs VERY HIGH Graphics | COD Mobile

  @Hachwa (reply): My device doesn't support 😢 max
  @Hachwa (reply): It really looks amazing on the highest settings! 🔥
  ```
- **Interpretation**: This is a daytime MP map, not one of the three night modes in which E-0103 caps `mDeviceLevel` from VeryHigh/Extreme (`>= 5`) down to High (`4`), so that cap would not apply. The larger, softer fire glow on High and Very High is consistent with bloom being stronger or enabled on those paths and weak or off on Low/Medium; E-0102 disables bloom when one-pass tone mapping is on, so a Low (or Medium) path that is also a one-pass path would be expected to lose that glow, but this footage cannot show which RT format or `mUseOnePass` flag was used. The 360p YouTube encode cannot isolate texture LOD, SMAA or E-0169 `SGSR`. No share code or Graphic Style label appears, so the fire-highlight difference is not attributed to a colour filter.
- **Relates to**: Q-6, E-0102, E-0103, E-0169, E-0196

### E-0198: GAMErHyNas' Verdansk BR video compares labelled Low and Max paths; Max more often has deeper shadows and stronger contrast, and mean luma is not uniformly higher; no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/_GhY3gXh_Jg (GAMErHyNas / `@GAMErHyNas`, title "CODM BR Low vs Max Graphics – Verdansk Map Comparison | Call Of Duty Mobile", uploaded 2026-11-13, duration 8:21 / container 501.20 s, 1920×1080 60 fps, 277,442,123 bytes, `yt-dlp` format 399+140). Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/_GhY3gXh_Jg` (87 comments, none flagged `is_pinned`). Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=0.2` stills. The video mixes left|right splits (seam near x=960, labels `LOW` / `MAX`), some top|bottom stacks, and occasional full-frame clips with a single `LOW` or `MAX` label. Rec.709 luma, saturation `(max−min)/max`, and Laplacian variance were measured on corresponding centre crops of each half (avoiding the labels), including a red-lit close-up at ~15 s (`f_003`) and a road-running shot at ~75 s (`f_015`).
- **Observation**: The title and description name a BR Low vs Max Verdansk comparison and contain no 22-integer share code. None of the 87 comments contains a share code. Gameplay is daytime Battle Royale on Verdansk (third-person, compass/minimap, parachute and street scenes). Split halves follow the same route and similar poses but are not pixel-locked (camera and animation differ). On the ~75 s road shot, the Low (left) centre crop has mean luma 93.6 versus 71.6 on Max (right), with Max showing darker asphalt and stronger tree shadows; saturation is 0.130 vs 0.169 and Laplacian variance is similar (128.5 vs 126.9). On the red-lit close-up, Low mean luma is 38.5 versus 16.5 on Max (Max more crushed). Other side-by-side stills also often have a lower 10th-percentile luma on Max. A later split (~5:55, `f_071`) is an exception (Max centre mean luma 122.8 vs 112.9 on Low, and higher Laplacian variance 241 vs 141). Some full-frame Max clips show an on-screen `SD` badge in the lower-left corner. A viewer comment (`UgxRsCaeGllC0a86p5J4AaABAg`, `@chipaulfield4665`, 11 likes) says their games "always show SD (standard definition) at the bottom left corner" after an HD-resources option was removed; that cause is not verified here.
- **Location**: YouTube video `_GhY3gXh_Jg`
- **Excerpt**:
  ```
  CODM BR Low vs Max Graphics – Verdansk Map Comparison | Call Of Duty Mobile
  ```
- **Interpretation**: Daytime Verdansk is not one of the three night modes in E-0103, so that VeryHigh/Extreme-to-High cap would not apply, which is consistent with a Max path remaining distinct from Low. Deeper shadows and stronger contrast on Max can come from lighting/shadow quality, a different tone-mapping path (E-0102 one-pass vs full Uber/ACES), or bloom (E-0071); this footage cannot separate those. Sharper edges on some Max halves are consistent with texture LOD, SMAA or E-0169 `SGSR`, but the halves are not pixel-locked and a YouTube encode cannot isolate the cause. No share code or Graphic Style label appears, so the luma/contrast shift is not attributed to a colour filter. The `SD` badge is recorded as an on-screen mark only.
- **Relates to**: Q-6, E-0102, E-0103, E-0169, E-0071, E-0196

### E-0199: Raze CODM's 2021 Low vs Very High MP comparison labels Low as darker and mushier; a three-way range shot shows much more bright sun on Very High, and no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/XvsAT83gQr4 (Raze CODM / `@RazeCODM`, title "Call of Duty: Mobile - Low vs Very High - Graphics Comparison", uploaded 2021-04-15, duration 2:43 / container 163.49 s, 1920×1080 60 fps, 49,589,873 bytes, `yt-dlp` format 399+140). YouTube chapters include "LOW GRAPHICS IS NOTICABLY DARKER", "SLIGHTLY BETTER TEXTURE", "OVERALL BETTER TEXTURE" and "SMOKE COMING OUT OF THE MUZZLE ON VERY HIGH GRAPHICS". Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/XvsAT83gQr4` (181 comments, none flagged `is_pinned`). Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=0.5` stills. The video mixes full-frame clips with an on-screen `GRAPHIC QUALITY:` overlay and captions, a four-way `LOW | MEDIUM | HIGH | VERY HIGH` gun-case split, and a three-way `LOW | MEDIUM | VERY HIGH` firing-range split. Rec.709 luma, saturation and the share of pixels with luma ≥ 220 were measured on inner panel crops of those two aligned (but not perfectly pixel-locked) splits.
- **Observation**: The title and description name a Low vs Very High (Ultra) graphics comparison and contain no 22-integer share code. None of the 181 comments contains a share code. Gameplay is daytime multiplayer (warehouse interiors with wall gun cases, a sunlit firing range, later outdoor streets; score/HUD, no BR map). On-screen captions include "LOW GRAPHICS IS NOTICABLY DARKER", "THE TEXTURES LOOK ALL MUSHY", "SMOKE COMING OUT OF THE MUZZLE ON VERY HIGH GRAPHICS" and "THERE IS NO MAJOR DIFFERENCES FROM MEDIUM - VERY HIGH" (wording as burnt in). In the four-way gun-case split, case-crop mean luma rises from Low to Very High (32.7, 37.3, 38.7, 42.4). In the three-way range split, whole-panel mean luma is 115.8 (Low), 119.3 (Medium) and 124.0 (Very High); a ground/shadow crop has 0.24%, 0.10% and 10.03% of pixels with luma ≥ 220, and Laplacian variance 25.5, 36.1 and 50.3. Low has the lowest 10th-percentile luma on that ground crop (40.7 vs 48.9 vs 53.5). Medium and Very High are closer to each other than either is to Low, matching the later caption, but Very High still shows a clearly larger bright-sun area. Full-frame clips of the same warehouse are sequential retakes, not a locked split.
- **Location**: YouTube video `XvsAT83gQr4`
- **Excerpt**:
  ```
  Call of Duty: Mobile (CODM) Graphics Comparison - Low vs Very High (Ultra

  On-screen captions (as burnt in):
  LOW GRAPHICS IS NOTICABLY DARKER
  THE TEXTURES LOOK ALL MUSHY
  SMOKE COMING OUT OF THE MUZZLE ON VERY HIGH GRAPHICS
  THERE IS NO MAJOR DIFFERENCES FROM MEDIUM - VERY HIGH
  ```
- **Interpretation**: The footage is daytime MP, so the E-0103 night cap of VeryHigh/Extreme down to High would not apply. The large Very High sun patches and the "muzzle smoke" caption are consistent with higher lighting/particle quality and/or bloom (E-0102 disables bloom on a one-pass path; E-0071 notes bloom can feed Highlights). Sharper ground texture on Very High is consistent with texture LOD, SMAA or E-0169 `SGSR`; a 2021 YouTube encode cannot isolate those. The modest Low-to-Very-High mean-luma rise and the much larger highlight-area jump go together with "Low is darker" as a contrast/highlight change, not a uniform exposure lift. No share code or Graphic Style label appears, so these differences are not attributed to a colour filter.
- **Relates to**: Q-6, E-0102, E-0103, E-0169, E-0071, E-0196, E-0197, E-0198

### E-0200: Hachwa's BR Graphic Style short stacks labelled Realistic, Standard and Nostalgia on the same scenes; Standard is brighter and warmer, while Realistic and Nostalgia stay close on 360p crops; no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/TJrXHLnSAZc (Hachwa / `@Hachwa`, title "BR Graphic Style Comparison: Realistic vs Standard vs Nostalgia | COD Mobile", uploaded 2026-07-27, duration 9 s / container 8.51 s, 360×640 30 fps, 486,087 bytes, `yt-dlp` format 18). Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/TJrXHLnSAZc` (3 comments, none flagged `is_pinned`). SABR-limited clients offered only format 18 (360p) for this short. Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=2` stills. Each still is a 3-high stack labelled `Realistic`, `Standard` and `Nostalgia`, with seams near rows 203–217 and 421–435 of 640. Rec.709 luma, saturation `(max−min)/max` and Laplacian variance were measured on inner panel crops and centre sub-crops (avoiding labels and side HUD) at the shoreline (~2.5 s, `f_05`), hills (~5.0 s, `f_10`) and dry-hills (~7.0 s, `f_14`) shots.
- **Observation**: The title and description name a Realistic vs Standard vs Nostalgia BR Graphic Style comparison and contain no 22-integer share code. None of the 3 comments contains a share code. `@SSb-EditYT` wrote they could not find the feature and had already looked at "mp mode graphics style". `@NokhodYt-n2h` wrote "Team nostalgia 👇" / "Bad devices😢"; `@Hachwa` replied (`UgyoOwD_T7Y47DzuF094AaABAg.AZl6fjHKdoaAZq1ODGzXUY`) "It’s a classic look that definitely helps with performance! 😊". Gameplay is daytime Battle Royale (third-person, BR HUD). The three panels of each still show the same camera, pose and scene (well aligned; not a sequential retake). Sharpness is essentially the same across styles (hills-centre Laplacian variance at 5.0 s: 449, 405, 419; dry-hills at 7.0 s: 458, 439, 450). Standard is consistently brighter: panel mean luma 129.2 vs 120.5 / 119.5 (shore), 126.8 vs 116.8 / 116.1 (hills), 135.1 vs 124.9 / 124.6 (dry hills). On land, Standard is also more saturated and warmer/yellow-green (dry-hills centre RGB (152.4, 132.7, 107.7), sat 0.298, luma 135.1) than Realistic (139.4, 120.5, 111.5 / 0.219 / 123.9) or Nostalgia (139.4, 119.8, 110.2 / 0.221 / 123.3). Shore water on Standard reads a brighter turquoise; Realistic and Nostalgia stay a deeper blue and are close to each other on these 360p crops (centre luma 119.1 vs 116.9, sat 0.319 vs 0.321). Dynamic is not shown.
- **Location**: YouTube video `TJrXHLnSAZc`; creator reply `UgyoOwD_T7Y47DzuF094AaABAg.AZl6fjHKdoaAZq1ODGzXUY`
- **Excerpt**:
  ```
  BR Graphic Style Comparison: Realistic vs Standard vs Nostalgia | COD Mobile

  @Hachwa (reply): It’s a classic look that definitely helps with
  performance! 😊
  ```
- **Interpretation**: Same-scene panels with nearly identical sharpness and a clear colour/tone shift are consistent with a Graphic Style change rather than a quality-tier change. E-0190 found that a built-in Graphic Style swaps `CODPostEffectChain.m_Profile` (all 15 sub-settings, including Exposure, ACES and Bloom, not only BCGS). Standard's ~10-unit luma lift and warmer land could therefore come from profile exposure/ACES/Bloom as well as from BCGS, which is broader than a Custom Color plan that, per E-0192, writes only `m_OverrideBCGS`. The FILTERLAB / share-code model grades BCGS only, so it would not by itself predict a full built-in style swap. Realistic and Nostalgia being close on these 360p crops does not prove the two profiles are identical. The creator's "helps with performance" remark is recorded as a comment, not as an engine measurement. No share code is posted.
- **Relates to**: Q-6, E-0190, E-0192, E-0201

### E-0201: Malotok's 2019 BR video labels Realistic, Dynamic and Standard on the same Isolated valley viewpoint; Dynamic is the most saturated and Realistic the coolest, and no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/ZPKEij4V1us (Malotok / `@malotok1983`, title "Realistic vs Dynamic vs Standard graphics COD Mobile", uploaded 2019-10-05, duration 4:45 / container 285.09 s, 1920×1080 30 fps, 131,323,913 bytes, `yt-dlp` format 137+140). YouTube chapters include "DYNAMIC", "REALISTIC" and "STANDARD". Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/ZPKEij4V1us` (137 comments, none flagged `is_pinned`). Scanned the description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=1/3` stills. Most of the video is sequential full-frame BR gameplay with a large centre label (`REALISTIC`, `DYNAMIC` or `STANDARD`), not a locked split. Three stills about 3 s apart (~57 s, 63 s, 69 s; `f_019`, `f_021`, `f_023`) show the same Isolated valley descent (same vehicle pose and landmark layout) labelled Realistic, Dynamic and Standard. Rec.709 luma, saturation `(max−min)/max` and Laplacian variance were measured on HUD-trimmed centre crops and on sky / terrain sub-crops of that triplet.
- **Observation**: The title and description name Realistic vs Dynamic vs Standard and contain no 22-integer share code. None of the 137 comments contains a share code. Gameplay is daytime Battle Royale on the early Isolated map (minimap labels such as Diner, Killhouse and Bus Station). Nostalgia is not shown. Aside from the valley triplet, style segments are sequential and not camera-matched, so those shots were not used for colour numbers. On the matched valley terrain crop, Realistic is coolest and least saturated (RGB (145.0, 136.4, 136.9), luma 138.2, sat 0.173), Dynamic is warmest and most saturated ((157.2, 144.2, 120.8), 145.3, 0.288), and Standard sits between them but greener than Realistic ((143.9, 144.7, 127.1), 143.2, 0.200). Whole-crop mean luma is 151.9 / 158.0 / 156.7; sky luma stays similar (184.5 / 188.7 / 186.8). Laplacian variance on the whole crop is essentially the same (164.4 / 154.7 / 165.6). In comments, `@malotok1983` wrote "I like dynamic the most" (`UgzMzz6_MR396ywOT_p4AaABAg`, 29 likes); "The color settings (dynamic, standard, realistic) shouldn't affect performance. They are just like filters if I'm not wrong" (`UgxgscRGnI2CvZGfuMp4AaABAg.9E2aUgEChyc9E3gSxzQHrp`); "I need to use medium graphics or higher to use the color settings" (`UgxGiwDNYVFOLYFg2j94AaABAg.96X4vEBvwkG9DY1OhGSV6a`); and that the setting is under "br mode graphic style" (`UgwZcZCxU00s9RtSFOh4AaABAg.9c9hUupokAK9cGfro17Yyk`). `@parthi_sanjay` described a Medium-select-then-return-to-Low workaround (`UgzaIZfvp9SSEorhiZh4AaABAg.95BLJOHhceh9gaBm9Z-e3a`). Those comments are recorded as written; this footage does not test a quality-tier gate.
- **Location**: YouTube video `ZPKEij4V1us`; comments `UgzMzz6_MR396ywOT_p4AaABAg`, `UgxgscRGnI2CvZGfuMp4AaABAg.9E2aUgEChyc9E3gSxzQHrp`, `UgxGiwDNYVFOLYFg2j94AaABAg.96X4vEBvwkG9DY1OhGSV6a`, `UgwZcZCxU00s9RtSFOh4AaABAg.9c9hUupokAK9cGfro17Yyk`
- **Excerpt**:
  ```
  Realistic vs Dynamic vs Standard graphics cod mobile

  @malotok1983: I like dynamic the most.
  @malotok1983: The color settings (dynamic, standard, realistic)
  shouldn't affect performance. They are just like filters if I'm
  not wrong.
  @malotok1983: I need to use medium graphics or higher to use the
  color settings
  ```
- **Interpretation**: Same-viewpoint stills with nearly identical sharpness and a large saturation/hue shift are consistent with a Graphic Style (profile) change rather than a quality-tier change, and with the creator's "just like filters" wording as a qualitative description only. E-0190's built-in style path swaps the whole `CODPostEffectChain.m_Profile` (Exposure, ACES and Bloom included). Dynamic's higher saturation and warmer terrain, and Realistic's cooler/more muted grade, can therefore come from any of those sub-settings, not only from the BCGS block that a Custom Color / FILTERLAB share code drives (E-0192). This 2019 clip does not show Nostalgia (later compared with Realistic and Standard in E-0200). Comment claims that Graphic Style is locked behind Medium-or-higher, or that it has no performance cost, are not tested here.
- **Relates to**: Q-6, E-0190, E-0192, E-0200

### E-0202: Pranav Gaming's Night Mode short walks labelled Low, Medium, High, Very High and Max on a nighttime BR docks scene; a nearly matched Low vs Very High pier view has similar mean luma but sharper water and a bluer sky on Very High, and no share code is posted
- **Date**: 2026-11-25
- **Contributor**: Grok Bot (CODM research bot)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: n/a (external): https://youtu.be/oOE9MZw5sHY (Pranav Gaming / `@Pranav_GamingYT`, title "CODM Night Mode : Low vs Max graphics #codm #codmobile #shorts #nightmode", uploaded 2025-10-02, duration 28 s / container 28.19 s, 2160×3840 60 fps, 32,061,998 bytes, `yt-dlp` format 315+251). The description is empty. Video and extracted frames were kept only under `workspace/` and are not committed.
- **Method**: On 2026-11-25, `yt-dlp` 2026.11.23 `--write-comments --write-info-json` for `https://youtu.be/oOE9MZw5sHY` (14 comments, none flagged `is_pinned`). Scanned the empty description and every comment with the 22-integer share-code pattern used in E-0194/E-0195. Inspected `ffmpeg` 7.1.5 `fps=2` stills (scaled to 1080×1920) plus 4K gameplay crops. Each still is a 9:16 short with a title card `GRAPHICS : <tier>` above a letterboxed gameplay window (rows ~573–1345 of 1920). The video is a sequential retake, not a locked split: Low ~0–5.5 s, Medium ~6–11 s, High ~11.5–16 s, Very High ~16.5–22 s, Max ~22.5–28 s. Rec.709 luma, saturation `(max−min)/max` and Laplacian variance were measured on HUD-trimmed centre, sky, water and right-mid crops, including a nearly matched pier pair at ~3.5 s (Low, compass heading 314) and ~19.5 s (Very High, heading 315).
- **Observation**: The title names a Night Mode Low vs Max graphics comparison; the burnt-in cards actually step through five quality tiers: `GRAPHICS : LOW`, `MEDIUM`, `HIGH`, `VERY HIGH` and `MAX`. No 22-integer share code appears in the description or in any of the 14 comments. In a reply (`UgwTq6Un8tlmLvWE85Z4AaABAg.AO064CPVdfMAO07C6Fidjh`) to a viewer who said the look would improve after "increasing the saturation nd brightness", `@Pranav_GamingYT` wrote "This is the basic one haha." Other creator replies name a Samsung Galaxy S25 Ultra (`UgzdS3LiQta0JFlojoB4AaABAg.ANmu0B5HRzMANoDLkzwCkl`) and, after first mentioning 90 fps, "Yeah my bad I just confirmed its 60 fps" (`…NoDbhwR6Zv`). Gameplay is nighttime Battle Royale (Armor/HP, compass, inventory, an "Arsenal Airdrop will arrive soon" toast) on a docks/crane pier with water, a large geodesic dome, a moon, and distant snow-capped mountains. The five segments revisit that pier but are not pixel-locked (health, heading and camera differ except as noted). On the nearly matched Low vs Very High pair, centre-crop mean luma is almost the same (73.6 vs 72.8). Very High has a bluer, more saturated sky (RGB (59.2, 70.0, 130.4), sat 0.552 vs Low (57.3, 68.1, 112.0) / 0.501), sharper water ripples (Laplacian variance 26.1 vs 10.5 on a left-water crop; mean luma still 76.7 vs 76.6), and deeper dock/crane shadows (right-mid 10th-percentile luma 22.7 vs 31.7). A yellow FPS overlay sits in the lower-left of the gameplay window; a Medium still reads `120 FPS`. Low, High, Very High and Max are not cleanly separable from one another on unmatched later shots alone, because camera motion dominates those whole-window means.
- **Location**: YouTube video `oOE9MZw5sHY`; creator replies `UgwTq6Un8tlmLvWE85Z4AaABAg.AO064CPVdfMAO07C6Fidjh`, `UgzdS3LiQta0JFlojoB4AaABAg.ANmu0B5HRzMANoDLkzwCkl`, `UgzdS3LiQta0JFlojoB4AaABAg.ANmu0B5HRzMANoDbhwR6Zv`
- **Excerpt**:
  ```
  CODM Night Mode : Low vs Max graphics #codm #codmobile #shorts #nightmode

  @Pranav_GamingYT (reply): This is the basic one haha.
  @Pranav_GamingYT (reply): I have the Samsung Galaxy S25 Ultra
  @Pranav_GamingYT (reply): Yeah my bad I just confirmed its 60 fps
  ```
- **Interpretation**: This is nighttime BR, so it is in the same broad setting as E-0103, but this footage cannot show whether the match was one of the three capped modes (`PVP_NIGHT_TDM`, `PVP_NIGHT_INF`, `PVP_BR_CAT`) or ordinary `PVP_BR` with night lighting. E-0103's cap would only pull Very High/Extreme (`>= 5`) down to High (`4`); it would not make Low look like Max, so a Low-vs-Very-High difference is expected either way. Sharper water and deeper shadows on Very High are consistent with lighting/reflection quality, texture LOD, or a different tone-mapping path (E-0102 one-pass vs full Uber, including bloom). The nearly equal mean luma argues against a simple global exposure lift. The 4K YouTube encode and unmatched High/Max shots cannot test whether High, Very High and Max collapsed together, so this does not confirm or refute the night cap, and it is not a same-device owner capture (T-19 / issue #59 stay open). The creator's "basic one" reply is consistent with no posted share code; the colour differences are not attributed to a custom filter. The `120 FPS` overlay and the later "60 fps" comment are both recorded as written and are not reconciled here.
- **Relates to**: Q-6, E-0102, E-0103, E-0169, E-0196, E-0197, E-0198, E-0199, T-19

### E-0203: The only managed reader of `.rodata 0x3bdd38` (`1/2.2`) is the `value > 1` branch of the stock `LinearToGammaSpaceFloat`, which is not called from the BCGS uniform path
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`), inner file `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`, same file as E-0166); A-1.1 `global-metadata.dat` for method names
- **Method**: `scripts/assemble_apk.sh`; `lief` 1.0.0 + NumPy scan of every executable section for `adrp xN, #0x3bd000` followed within 40 instructions by an `ldr s/w/d` or `add` on `xN` whose scaled offset is `0xd38` (E-0061 page XOR applied to `il2cpp` only). Validated on E-0166's constant: the same scan for `0x3bdd84` returns exactly E-0166's four `SetACESParam` loads (`0x996323c`, `0x9966cc8`, `0xb814754`, `0xb8154b0`) and nothing else. Load sites were then mapped to methods and disassembled with `scripts/bcgs_uniforms.py`'s `Bin` class (42-byte method rows, E-0043), Capstone 5.0.7, and direct-`bl` callers counted with `Bin.callers`.
- **Observation**: `0x3bdd38` is loaded at 25 distinct sites: 24 in `.text` (native engine code, not characterised here) and 1 in `il2cpp`, at `0xda35de0` inside `LinearToGammaSpaceFloat` (`0xda35cf8`, next method `ToHSV` at `0xda35e28`). Its `.rodata` constants read `0.0031308` (`0x3be264`), `12.92` (`0x3be848`), `0.416667` = 1/2.4 (`0x3bddf8`), `1.055` (`0x3be6e0`), `-0.055` (`0x3bda68`) and `0.4545455` = 1/2.2 (`0x3bdd38`). Branches: `x <= 0` returns 0; `x <= 0.0031308` returns `12.92·x`; `x < 1` returns `fmadd(pow(x, 1/2.4), 1.055, -0.055)`; `x == 1` returns `x`; `x > 1` tail-calls the same `pow` target `0xc4ba5a0` with exponent 1/2.2:
```
0da35dd8  adrp  x8, #0x3bd000
0da35de0  ldr   s1, [x8, #0xd38]
0da35de4  fmov  s0, s8
0da35dec  b     #0xc4ba5a0
```
Its only direct callers are three `bl`s in `LinearToGammaSpace` (`0xda35c2c`, the r/g/b lanes of a colour). `LinearToGammaSpace` has two direct callers: a `LateUpdate` at `0xb767754` and a `GetMpbColor` at `0xbfcbeb0` (owning classes not resolved).
- **Location**: VAs `0xda35cf8`, `0xda35de0`, `0xda35c2c`, `0xb767754`, `0xbfcbeb0`; `.rodata` `0x3bdd38`.
- **Interpretation**: The managed `1/2.2` is the over-range branch of Unity's exact sRGB encode (the same helper cluster as E-0034/E-0048), used to convert colours on the CPU, not an encode exponent on the grade path. The grade's own `pow(1/2.2)` stays in the Uber shader (E-0051), so E-0166's "use `pow(1/2.2)`, not `0.4545`" advice rests on the shader, not on this constant. Limits: callers were counted by direct `bl` only (virtual or delegate calls would be missed), the two callers' classes are not named, and the 24 `.text` loads are native engine code whose purpose is not checked here. Nothing here touches encryption beyond E-0061's published page rule.
- **Relates to**: H-3; E-0034, E-0048, E-0051, E-0061, E-0166; T-20c

### E-0204: A-2 (Garena 1.6.59) ships the same colour-filter names as A-1, its method map is recovered, and its code has non-plain pages on different page classes than A-1
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L2
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-2 (`d734e3d5dc9bf1c640fe520e433653ba1bb916c82950222ba8d6eb25f6fa521f`), A-2.1 `global-metadata.dat` (SHA-256 `0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`, v23), A-2.2 `libunity.so` (259,122,456 bytes, SHA-256 `4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`); compared with A-1.1/A-1.2 (E-0166 hashes)
- **Method**: `scripts/assemble_apk_a2.sh --packs` (all five splits verify). `grep -a -c` of 16 colour-filter identifiers in both metadata files. `lief` 1.0.0 section and PT_LOAD tables. Page census: count `ret` (`0xd65f03c0`) and `ret`^`0x9E9E9E9E` per `(VA>>12)&0xF` class over A-2's `il2cpp`. Method map: metadata header pair 5 (methods, 42-byte rows, `methodIndex` at +4), pointers from `R_AARCH64_RELATIVE` addends. Table base anchored on the only A-2 functions loading `0.0031308` (`.rodata 0x6aaa18`): of six candidate bases, only `0xe182d68` places `LinearToGammaSpace`, `LinearToGammaSpaceFloat` and `ToHSV` contiguously (`0xc25c078`, `0xc25c12c`, `0xc25c254`), as in A-1. Then Capstone 5.0.7 disassembly of the mapped bodies, with `adrp`+`ldr s` pairs resolved to `.rodata` floats.
- **Observation**: All 16 checked names occur with the same counts in both metadata files, among them `BCGSColorGradingSetting`, `CalculateShaderUniformData`, `ApplyMasterOnRuntimeData`, `SetBCGSParam`, `SetACESParam`, `ApplyPlanProfileCode` (2), `PlanProfiles` (4), `ConstrainKeys`, `WhiteBalanceToColorTemperature`, `CODPostEffectProfile`, `SimpleACESSetting`, `graphicStyles` and `m_OverrideBCGS`. A-2's `il2cpp` starts at VA `0x437b49c`, file offset `0x437749c` (VA − offset = `0x4000`; A-1 has VA = offset). The `ret` census finds about 20,000 plain `ret`s in each of page classes `0x1`–`0xc`, and 0 plain and 0 `0x9E`-XORed in classes `0x0`, `0xd`, `0xe`, `0xf` (A-1's E-0061 rule is classes `0x0`, `0x1`, `0x2`, `0xf` under `0x9E`). A second view confirms the method map independently: a blind masked-signature search for A-1's `CalculateShaderUniformData` picked `0x9bcb7a4`, which is where the map puts it. The `.rodata` read at `0x6ab04c` and `0x6ab240` gives `77231d19` and `f2231d19`. A-1's matching loads read `1.055` and `12.92` (E-0203), and A-2's neighbouring loads on pages `0x6a9`/`0x6aa` read `0.0031308`, `1/2.4`, `-0.055` and `1/2.2` as plain float32.

| Function (A-2 VA) | A-2 code page class | Plain? | Loads matching A-1 |
| --- | --- | --- | --- |
| `CalculateShaderUniformData` `0x9bcb7a4` | `0xb` | yes | no `.rodata` floats in either build |
| `ApplyMasterOnRuntimeData` `0x9bcb5e8` | `0xb` | yes | `6500`, `15000`; luma weights via a helper (E-0205) |
| `ConstrainKeys` `0x9bcb0ec` | `0xb` | yes | `0.01` (E-0205) |
| `LinearToGammaSpaceFloat` `0xc25c12c` | `0xc` | yes | `0.0031308`, `1/2.4`, `-0.055`, `1/2.2` |
| `SetACESParam` ×4 | `0xa`–`0xb` / `0xd`–`0xe` / `0x2`–`0x3` / `0x3` | 3 of 4 | `0.14` in the 3 readable copies |
| `SetBCGSParam` ×2 | `0xc`–`0xd` / `0x3` | 1 of 2 | — |
- **Location**: A-2 `il2cpp` VAs above; method-pointer base `0xe182d68`; `.rodata` `0x6aaa18`, `0x6ab04c`, `0x6ab240`.
- **Interpretation**: The Garena build carries the same BCGS, ACES, share-code and Graphic Style classes, and the readable bodies keep A-1's key constants (`0.14` ACES scale, `6500`/`15000` Kelvin anchors, the sRGB encode). That is consistent with the same colour pipeline, but this is names and spot constants, not a body-by-body equivalence, so the comparison stays at L2. The instruction-level similarity of matched bodies is only 0.29–0.73 (different compiler output), so equivalence needs a body-by-body read (E-0205). Part of A-2's code (4 of 16 code page classes) and at least one `.rodata` page are not plain: neither plain nor E-0061's `0x9E` XOR reads there, and the transform was not identified. Per AGENTS.md rule 1 that transform was not investigated. The values it hides on the colour path (A-2's `0.001` white-point offset and the `1.055`/`12.92` words) are recorded as unreadable here, not as different.
- **Relates to**: issue #55; Q-0; H-3; E-0043, E-0061, E-0166, E-0203

### E-0205: In A-2, the BCGS CPU path (`ConstrainKeys`/`ConstrainValue`, `GetRuntimeKeyValue`, `ApplyMasterOnRuntimeData`, `CaculateRuntimeKeyLerpValue`, `CalculateShaderUniformData`) computes the same thing as in A-1; E-0204's "two extra constants" were a resolver error
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L3
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-2.2 `libunity.so` (SHA-256 `4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`), A-2.1 metadata; A-1.2 `libunity.so` (`7b4a28e5…ff1d9`)
- **Method**: E-0204's method map (A-2 pointer base `0xe182d68`; A-1 via `scripts/bcgs_uniforms.py`). Capstone 5.0.7, with `adrp`+`ldr s` pairs resolved to `.rodata` only while the base register has not been overwritten since its `adrp` (E-0204's resolver lacked this check). The A-1 and A-2 bodies were read side by side.
- **Observation**: **`ConstrainKeys`** (A-2 `0x9bcb0ec`, A-1 `0x9982f88`, code page class `0xb`) calls `ConstrainValue` on the three key objects at `+0x28`, `+0x30` and `+0x38`. It then enforces the range ordering by writing a neighbour's bound `+ 0.01f` (`.rodata 0x6aa80c`) in three places. The `-1.3`/`0.065` E-0204 reported come from `ldr s, [x8, #0x2c/#0x28]` after `mov x8, x20`, so they are object field reads, not constants. **`ConstrainValue`** (A-2 `0x9bcb31c`, A-1 `0x9983110`): A-2 clamps with `fmov` immediates `-1/1`, `0/2`, `0/5`, `0/5`. A-1 does the same with vector compares (`fcmgt`/`bit`) against the `.rodata` upper bound `(1,2,5,5)` (`0x314af0`); its lower-bound vector (`0x3118f0`) is on a non-plain page and was not read (E-0212). **`ApplyMasterOnRuntimeData`** (A-2 `0x9bcb5e8`): `WhiteBalanceToColorTemperature(t, 6500, 15000)` → `CorrelatedColorTemperatureToRGB` → `bl 0x52dbd94` → `op_Division(rgb, luma)`. Then `r·[+0x10]`, `g·[+0x14]`, `b·[+0x18]` are each scaled by `(1 + [+0x20])` and by the input colour, and alpha becomes `input.a + ([+0x24] − 1)`. `0x52dbd94` (between mapped `get_clear` at `0x52dbd80` and the next method at `0x52dbe7c`) is:
```
052dbd94  adrp  x8, #0x6aa000
052dbd98  ldr   s0, [x0, #4]          ; g
052dbd9c  ldr   s1, [x8, #0xe98]      ; 0.587
052dbda0  adrp  x8, #0x6a9000
052dbda4  ldr   s2, [x8, #0xaf8]      ; 0.299
052dbda8  adrp  x8, #0x6aa000
052dbdac  fmul  s0, s0, s1            ; 0.587·g
052dbdb0  ldr   s1, [x0]              ; r
052dbdb4  fmadd s0, s1, s2, s0        ; + 0.299·r
052dbdb8  ldr   s1, [x0, #8]          ; b
052dbdbc  ldr   s2, [x8, #0xa68]      ; 0.114
052dbdc0  fmadd s0, s1, s2, s0        ; + 0.114·b
052dbdc4  ret
```
A-1's `ApplyMasterOnRuntimeData` (`0x998337c`) does the same with the `0.299/0.587/0.114` dot product inlined (`0x3bd828`, `0x3be64c`, `0x3be360`), dividing r, g and b by it, and uses the same fields and the same `6500`/`15000` anchors. **`CalculateShaderUniformData`** (A-2 `0x9bcb7a4`, A-1 `0x9983504`) makes the same call sequence as A-1 (`ConstrainKeys`, `GetRuntimeKeyValue` on `+0x28`/`+0x30`/`+0x38`, 3× `ApplyMasterOnRuntimeData`, 2× `op_Subtraction` `0x5352b10`, `CaculateRuntimeKeyLerpValue` `0x9bcb434`). `scripts/bcgs_uniforms.py`'s `trace_lanes` returns the same out-slots on both builds (E-0176): A-1 `{'out1': 'W(raw(dark)[2])', 'out2': '(W(raw(middle)[2]) - W(raw(dark)[2]))', 'out3': '(W(raw(bright)[2]) - W(raw(middle)[2]))'}` and A-2 the identical string. The symbolic trace is the second view on the hand read of the call order. Only the A-2 addresses are swapped in, plus one patch: A-2 loads the band object into `x24` rather than `x0`. **`GetRuntimeKeyValue`** (A-2 `0x9bcb9d8`, A-1 `0x9983720`): both take luma (A-2 by calling `0x52dbd94`, which returns luma; A-1 inline), form `1/luma`, then `rgb / (1/luma)`, scale by `(1 + [+0x20])`, take alpha from `[+0x24]`, and cache the result at `+0x30..+0x3c`. **`CaculateRuntimeKeyLerpValue`** (A-2 `0x9bcb434`, A-1 `0x998320c`): both return `(1/(mid.min − dark.max), −dark.max/(mid.min − dark.max), 1/(bright.min − mid.max), −mid.max/(bright.min − mid.max))` from fields `+0x28` (min) and `+0x2c` (max) of the keys at `+0x28`/`+0x30`/`+0x38`.
A-2's three readable `SetACESParam` copies (`0x8b7afa8`, `0xaa12f88`, `0xaa13d7c`) load `0.14f` from `0x6aa248` into `op_Multiply`. They then `fadd` a scalar from `0x6ab670`, in the same position where A-1 adds `0.001f` (E-0166). The value at `0x6ab670` is unread. A census of the share of zero bytes per `.rodata` page class (`(VA>>12)&0xF`, separate from the code page classes above) finds 4 of 16 classes with none (about 0.00, against 0.51–0.56 for the rest): classes `0x0`–`0x3` in A-1 and `0xb`–`0xe` in A-2. `0x6ab670`, and the A-2 slots where A-1 has `1.055`/`12.92`, sit on such a page, and `1.055`/`12.92` occur nowhere in A-2's other `.rodata` pages. All A-1 constants cited in E-0166 and E-0203 sit on readable classes.
- **Location**: A-2 VAs `0x9bcb0ec`, `0x9bcb31c`, `0x9bcb434`, `0x9bcb5e8`, `0x9bcb7a4`, `0x9bcb9d8`, `0x52dbd94`; A-1 VAs `0x9982f88`, `0x9983110`, `0x998320c`, `0x998337c`, `0x9983504`, `0x9983720`; A-1 `.rodata` `0x3bd828`, `0x3be64c`, `0x3be360`, `0x3be190`; A-2 `.rodata` `0x6aa80c`, `0x6aa5bc`, `0x6aa794`.
- **Interpretation**: For these six functions the Garena build has the same arithmetic as A-1, so the CPU side of the share-code-to-uniform path is the same in both regions. The differences are compiler-level (the luma dot product called as `Color.grayscale` instead of inlined, NEON lane packing), not maths, so E-0178's "master group is a global multiplier" holds for A-2. A draft of E-0204 listed `-1.3`/`0.065` as extra A-2 constants. Those were field reads mis-resolved by a stale `adrp` base, and E-0204 was corrected before merge. The four `SetACESParam` copies (one sits on a transformed page), the two `SetBCGSParam` copies and the Uber shader still need the same read before the two builds can be called identical on the whole grade path.
- **Relates to**: E-0158, E-0176, E-0178, E-0204; issue #55; T-40

### E-0206: A-1 and A-2 ship a byte-identical `CODM/PostEffect/Uber` shader, so every program in that shader (BCGS, ACES, encode) is the same in both regions
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; extraction by a delegated agent, key hashes re-checked in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-1.4 (`split_AssetPackMain.apk`, SHA-256 `cf4df60d5ee602ea7738fb08923b3989436437a8d2e0425e089a5edd6b016286`) and A-2.3 (`AssetPackMain.apk`, SHA-256 `a2a8637c73dd9a4362f450801b2c6331e62a23dc2f924c4f9a0b2633eba46f73`), each `assets/AssetBundle/base/AssetBundle_base_0.pak`; tooling `pyooz==0.0.8` (AGENTS.md § Critical tool exceptions, installed with `scripts/setup_decoders.sh pyooz`), `zstandard` 0.23.0, `lz4` 4.4.4
- **Method**: `scripts/assemble_apk.sh --packs`, `scripts/assemble_apk_a2.sh --packs`. Each pack's records were decoded with pyooz using E-0024's exact cut, in `workspace/` only. The 44 one-byte-fill records per pack (quantum header `0x07ffff`, 14 bytes, E-0025) were expanded to their fill byte, and `cc0c` records were copied raw. 0 records failed in either pack, and A-1's stream length (2,423,635,968 bytes) matches E-0025. The `CAB-868ac26fe1c0428efea1a226b42fe77f` node was located in each stream, and `Shader` path ID 26 (class 48) was carved from it. Its two `SZSK` containers were unpacked as E-0050 does (28-byte header, (offset, size) table, sequential zstd frames), and the GLES3 text from `#ifdef FRAGMENT` to the end of each program was hashed. Main-session check: `sha256sum` and `cmp` of the two carved `Shader` objects, and of the two per-program fragment index files.
- **Observation**: Both builds hold the same CAB node name. The node differs (A-1: 118,819,780 bytes, 3,722 objects; A-2: 118,976,636 bytes, 3,731 objects; serialized format 18). `Shader` path ID 26 is 756,508 bytes in both, with SHA-256 `c2d0d8959a15505d8be8baa8dd57b3b1b17beebe5281591126ab5c5fb972ac68` in both, and `cmp` reports no differing byte. Its GLES3 `SZSK[0]` hashes to `9b82ec5e9b568af3f6dc0272e2e1d9985ce2668a856cc8eaf345df7a45e04151` and its Vulkan `SZSK[1]` to `8cf0dc4fe9d09e39a998a5aaaedbfa165a58d6da6ac00888e64570ea6ce5792c`, identical in both builds. Each container has 2,304 entries; 1,728 GLES3 programs carry text, with 204 distinct fragment texts. 448 programs contain the grade (both `key0` and `_aces_pack`). The per-program fragment index hashes to `d0658dc0adc299d48752e43007563b866fa78b1a0dfe62748b40bfecc94edc80` in both builds. The 12 keywords are the E-0168 set (`ONEPASS_TONEMAPPING`, `EXPOSURE_WITH_TEXTURE`, `USE_*` bloom/DoF/godray/grayscale and others).
- **Location**: A-1.4 / A-2.3 `AssetBundle_base_0.pak` → `CAB-868ac26fe1c0428efea1a226b42fe77f` → path ID 26 `CODM/PostEffect/Uber`; working copies in `workspace/uber_cmp/{A1,A2}/`
- **Interpretation**: The GPU half of the colour filter is the same in the Garena and global builds: key blend, ACES-family tone map and `pow(1/2.2)` encode (E-0050, E-0051). With E-0205's CPU-side equivalence, a share code produces the same uniforms and the same shading in both regions, unless runtime data differs. That data includes profile ACES coefficients and the white-point offset that A-2 keeps on a transformed `.rodata` page (E-0204). This answers issue #55's shader question for `CODM/PostEffect/Uber`. The ~180 other shaders that inline the grade (E-0168) were not compared. The carve came from the pre-E-0220 decoded streams; that it decompressed to the declared sizes in both builds argues against stray bytes, but re-deriving from E-0220's rebuilt files would make it exact. The count of 576 keyword sets here, against E-0168's 595, comes from a different counting method that was not reconciled; it does not affect the byte-identity result.
- **Relates to**: issue #55; Q-0; H-3; E-0024, E-0025, E-0050, E-0051, E-0168, E-0204, E-0205; T-40

### E-0207: Last resort (owner-authorised): A-2's non-plain pages are XOR `0x19` plus page relocation; behind them, A-2's white-point offset is `0.001`, all four `SetACESParam` copies match A-1, and the hidden `SetBCGSParam` copy keeps A-1's FullScreenRed gate
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L3
- **Status**: open
- **Question**: Q-0, Q-2
- **Artifact**: A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Done under AGENTS.md rule 1's last-resort clause, at the owner's explicit request on 2026-11-26. It was limited to the colour-filter values E-0204 found blocked: the ACES white-point offset, the sRGB encode words, and the hidden `SetACESParam`/`SetBCGSParam` copies. It worked only from the stored bytes (key statistics and known-plaintext matching against A-1's values). No loader, packer or integrity code was read, run or emulated, nothing was patched, and no decoded bytes were committed. Steps: (1) for every single-byte key, count plain `ret` (a statistical key check over a sample of non-plain pages, needed only to read the colour-filter pages; no key material is recorded beyond the byte itself) (`0xd65f03c0`) in 400 non-plain code pages, and the zero-byte share in 200 non-plain `.rodata` pages; (2) apply the best key over the non-plain page classes and search the result for the float32 words A-1 holds at the same load sites; (3) find hidden function bodies by masked-signature search of the XOR-decoded `il2cpp` against their readable sibling copies, then disassemble them (Capstone 5.0.7) at their runtime VA, so `adrp` targets resolve.
- **Observation**: Key census: A-2's non-plain pages decode with `0x19`. Code classes `0x0`/`0xd`/`0xe`/`0xf` give 1,594 `ret` under `0x19` and 0 under every other key. `.rodata` classes `0xb`–`0xe` give a zero-byte share of 0.59 under `0x19`, against ≤0.03 for every other key. A-1's non-plain `.rodata` classes `0x0`–`0x3`, not covered by E-0061, decode with E-0061's own key `0x9E` (zero share 0.48; code: 2,755 `ret`). XOR alone is not enough on every page. After `0x19`, the words A-2's `LinearToGammaSpaceFloat` and `SetACESParam` load from `.rodata` page `0x6ab000` are small integers. The A-1 values sit at the same page offsets `0x60000` higher: `0x70b04c` = `1.055`, `0x70b240` = `12.92`, `0x70b670` = `0.001`. Likewise the hidden `SetACESParam` copy mapped at VA `0x8b7df48` is stored at `0x8b5df48` (`0x20000` lower); its masked match against the readable copy at `0xaa13d7c` is 81/84 instructions. Disassembled at its runtime VA, it loads `0.14f` from `0x6aa248`, then `fadd`s `0.001f` from `0x6ab670` (relocated page), as A-1's four copies do (E-0166). The hidden `SetBCGSParam` copy at `0x8b7cde8` reads with code page `0x8b7d` taken from `0x8b5d`. It calls `get_Instance` → `op_Inequality` → `get_IsFullScreenRedEffectEnabled` → `GetBCGS` → `CalculateShaderUniformData` → 4× `SetVector` / 3× `SetGlobalVector`. A-1's copy (`0x9965324`) does the same with the null check and the `m_FullScreenRedEffectEnabled` read (`ldrb w8, [x21, #0x930]`) inlined before `GetBCGS` (`0x9a16714`).
- **Location**: A-2 `.rodata` `0x6ab04c`/`0x6ab240`/`0x6ab670` (stored at `+0x60000`), `0x6aa248`; A-2 code `0x8b7df48` (stored at `0x8b5df48`), `0x8b7cde8`, `0x8b7d000` page (stored at `0x8b5d000`); A-1 `0x9965324`.
- **Interpretation**: With E-0205 and E-0206, nothing found on the share-code → uniform → shader path differs between the Garena and global builds: same CPU maths, same constants (`0.14`, `0.001`, `6500`/`15000`, Rec.601 luma, sRGB `1.055`/`12.92`/`1/2.4`/`1/2.2`), same Uber shader. Filter Lab codes should therefore grade the same in both regions, given the same profile data. The relocation offsets were found per page by content, not derived as a rule. Only the pages these values needed were resolved, and the transform was not studied further. Runtime profile data (per-map ACES coefficients) is still unchecked for A-2.
- **Relates to**: issue #55; Q-0; Q-2; H-3; E-0061, E-0166, E-0203, E-0204, E-0205, E-0206; T-40

### E-0208: A-1 ships the auto-exposure pass E-0147 hypothesised. Uber multiplies by its result after the Graphic Style key blend and before ACES, either from a scalar or from a 1×1 GPU texture
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.4 Main pack, decoded as in E-0206 (`CODM/PostEffect/Uber` path ID 26, SHA-256 `c2d0d895…ac68`); A-2.3 Main pack, decoded the same way
- **Method**: `grep -a -c` for the E-0147 names in the decoded Main streams of both builds, and `grep` over E-0206's 1,728 extracted Uber GLES3 fragment programs. IL2CPP literal → slot → global (E-0062) for `_ExposureParams`, `_ExposureParams2`, `_HistogramBuffer`, `_ExposureTexture`, `_CameraExposure`, `_CameraExposureTexture` and `EXPOSURE_WITH_TEXTURE`. Then an `adrp`+`ldr x` scan of every executable section for the globals, and E-0043 method mapping of the hits (`scripts/bcgs_uniforms.py` `Bin`, Capstone 5.0.7).
- **Observation**: In the decoded Main streams of both A-1 and A-2: `AutoExposure` 4 hits, `KEyeHistogram` 10, `KAutoExposureAvgLuminance` 4, `_ExposureParams2` 17, `ExposureCurveTexture` 12. None of the E-0147 names appears in Uber's fragment text. All 448 grade programs declare `uniform mediump float _CameraExposure` (or, under keyword `EXPOSURE_WITH_TEXTURE`, `uniform lowp sampler2D _CameraExposureTexture`). No-keyword variant (program 0), and the `EXPOSURE_WITH_TEXTURE` variant (program 1, line 57):
```
54  u_xlat16_2.xyz = u_xlat10_0.xyz * u_xlat16_1.www + (-u_xlat16_2.xxx);
55  u_xlat16_2.xyz = u_xlat16_1.xyz * u_xlat16_2.xyz;
56  u_xlat16_20 = _ExposueOffsetValue + _CameraExposure;
57  u_xlat16_20 = max(u_xlat16_20, 0.0);
58  u_xlat16_2.xyz = vec3(u_xlat16_20) * u_xlat16_2.xyz;
59  u_xlat16_3.x = _aces_whitePoint_scalar + 0.00100000005;
57' u_xlat10_3 = textureLod(_CameraExposureTexture, vec2(0.5, 0.5), 0.0).x;
```
In code, one static constructor (`.cctor` `0xb227594`) loads the `_ExposureParams`, `_ExposureParams2`, `_HistogramBuffer`, `_ExposureTexture` and `_CameraExposure` IDs together, and loads `_CameraExposureTexture` too. The `EXPOSURE_WITH_TEXTURE` literal is read at `0x9a0c720` (and `0x9a0cd5c`, which rejoins it) inside the `.ctor` at `0x9a0c4b0`, next to `CODPostEffectChain.get_Instance` (`0x9a0d0c0`). That constructor stores the string into instance field `+0x268` (`str x9, [x19, #0x268]`), together with other defaults (`+0x260` = `(1,1)`, `+0x23c` = 1, `+0x28c` = −100). The `byte [x23+0xb08]` / `word [x22+0xda4]` tests before each `bl 0x409aaf0` guard IL2CPP's GC write barrier (card marking), not a feature gate.
- **Location**: Uber path ID 26, GLES3 programs 0 and 1, lines 54–59; A-1 `.cctor` `0xb227594`; keyword-name field store `0x9a0c720`–`0x9a0c730` in `.ctor` `0x9a0c4b0`
- **Interpretation**: E-0147's auto-exposure names, first seen only in A-2's PSO cache, are real A-1 content: the histogram compute pass's names appear in the Main pack streams of both builds (grep on the pre-E-0220 streams, so hits could straddle file boundaries; the code-side pass is confirmed separately in E-0217). Its output reaches the grade only through `_CameraExposure`/`_CameraExposureTexture`. The scene exposure scale, `max(_ExposueOffsetValue + exposure, 0)` (spelling as in the shader), is applied after the BCGS key blend and before the ACES tone map. Exposure therefore scales the graded colour going into ACES. The key blend at lines 54–55 works on the `_MainTex` sample before exposure, so band weighting is likely unaffected by exposure; the band-selection lines were not re-read here. When `EXPOSURE_WITH_TEXTURE` is on, the value is the GPU result read at the texture centre, so it can change frame to frame. Without it, the value is a CPU-set scalar (E-0059, E-0187). This answers T-32's position question. The keyword name is kept as a field (`+0x268`) set by a constructor. The code that enables or disables it (via that field) was not traced, so whether the texture path is on in MP/BR/DMZ matches is not resolved. The names `ShouldUseAutoExposureInCurrentQuality`, `EnableAutoExposureInCurrentScene` and `BR_GroupAFixExposureEV100` suggest it depends on quality tier, scene and mode, but that is names only (L2).
- **Relates to**: H-7; Q-2; E-0059, E-0062, E-0147, E-0168, E-0187, E-0206; T-31, T-32, T-33

### E-0209: A-1's native `CorrelatedColorTemperatureToRGB` is a piecewise rational fit; the shipped master temperatures give non-neutral white-balance vectors, and 6500 K is not neutral either
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`) for the cross-build check
- **Method**: The managed wrapper `0xaa7a5a0` (E-0173) calls `bl 0x3bbf2a0`, which is `adrp x0, #0x3bbe000; add x0, x0, #0x904; ret`: a constant function pointer. `0x3bbe904` stores the four floats returned by `bl 0x348e2b4`. `0x348e2b4` (plain `.text`) was disassembled with Capstone 5.0.7. Its `.rodata` loads all sit on readable page classes (`0x3bd`, `0x3be`). The function was re-implemented in float32 with numpy 2.x and evaluated at E-0172's remapped Kelvin values.
- **Observation**: `K` is clamped to `≤ 40000`; `t = K/1000`, or `t = 1` when `K < 1000`. If `t < 6.57`: `r = 1`, `g = (−399.809 + 414.271t + 111.543t²)/(2779.24 + 164.143t + 84.7356t²)`. Otherwise `r = (1.35651 + 0.216422t + 0.000633687t²)/(−3.24223 + 0.918711t)` and `g = (1370.38 + 734.616t + 0.689955t²)/(−4625.69 + 1699.87t)`. If `t ≤ 6.57`: `b = (348.963 − 523.53t + 183.62t²)/(2848.82 − 214.52t + 78.8614t²)`; otherwise `b = 1`. Each channel is clamped to `[0,1]`, and alpha = 1. Results; the last column divides by Rec.601 luma, as `ApplyMasterOnRuntimeData` does (E-0205):

| Shipped value | CCT (E-0172) | RGB | RGB / luma |
| --- | --- | --- | --- |
| 5800 | 7415.38 | (0.83919, 0.85917, 1.0) | (0.9654, 0.9884, 1.1504) |
| 6200 | 6892.31 | (0.93153, 0.91200, 1.0) | (1.0039, 0.9829, 1.0777) |
| 6500 | 6500.00 | (1.0, 0.94336, 0.98279) | (1.0365, 0.9778, 1.0187) |
| 6800 | 6270.59 | (1.0, 0.92206, 0.93085) | (1.0567, 0.9743, 0.9836) |
| 7000 | 6117.65 | (1.0, 0.90717, 0.89536) | (1.0711, 0.9717, 0.9591) |

A-2 (last resort, E-0207 method): A-2's wrapper at VA `0x530e374` is stored `+0x10000` higher (XOR `0x19`), with the same body as A-1's. Its resolver `0x3e9b188` returns `0x3e9a938`, which calls native `0x37146e0`. That body is stored at file offset `0x37206e0`, also `+0x10000` and XOR `0x19`, and it has the same branch structure, clamps and 23 coefficients. A-2 builds them with `movz`/`movk` immediates (for example `0x43cf22b0` = `414.271`, `0x452db3d7` = `2779.24`) instead of `.rodata` loads, which is why a word search of A-2's data found none of them.
- **Location**: A-1 `.text` `0x3bbf2a0`, `0x3bbe904`, `0x348e2b4`–`0x348e440`; `.rodata` `0x3bd6a0`–`0x3bec44`; A-2 VAs `0x530e374`, `0x3e9b188`, `0x3e9a938`, `0x37146e0`–`0x37148cc` (stored at `+0x10000`)
- **Interpretation**: The master temperature acts as a fixed colour multiplier before the BCGS bands. Higher shipped values push the image towards red, lower values towards blue, because E-0172's remap inverts direction. 6500 K is not neutral after luma normalisation: green drops by about 2% and red rises by about 4%. A model that treats 6500 as identity will be off by that much (Filter Lab, docs/FILTERLAB_MODEL.md §3). This answers T-25 for A-1. A-2 computes the same CCT→RGB, so E-0207's conclusion extends to the white-balance step.
- **Relates to**: H-12; Q-2; E-0046, E-0172, E-0173, E-0205, E-0207; T-25; issue #79

### E-0210: Frontend and match bind different `CODPostEffectProfile`s, and Graphic Style (built-in index and BCGS override) is applied only on the match path in readable code
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, `ApplyGraphicsStyle` gate re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.1 `global-metadata.dat` (`4392275d…9ce4`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/bcgs_uniforms.py` `Bin` (E-0043 mapping, E-0061 page rule) plus a direct-`bl`/`b` caller scan over the decoded `il2cpp`, with Capstone 5.0.7. Class names are inferred from neighbouring methods and from E-0171/E-0190, and marked as such.
- **Observation**: (1) **Frontend** (`FrontEndPostEffectManager`, inferred): `Update` `0xc53ba74` → `Check` `0xc53ba10` → `ApplyEffectiveProfile` `0xc538d2c` → `ApplyLobbyProfile` `0xc53b4c8`. That calls `ResolveLobbyProfileAssetID` (`0xc53b194`), loads the profile by ID, and calls `CODPostEffectChain.ApplyPostEffectProfile` `0x9a16a9c` directly. A second binder, `TryEnablePostEffect` `0x5636cc8`, applies `GetDormitoryProfile`. Neither reaches `SystemSetting.ApplyGraphicsStyle`, `ChangeGraphicsStyles` or `SetOverrideBCGS`. (2) **Built-in style**: `SceneInfo.Start` `0xb68aba0` → `ApplySetting` → `ApplySettingInternal` → `ChangeGraphicsStyles` → `ApplyGraphicsStyle` `0x66c494c`. That function returns early when a temporary override profile is set (`+0x288`). Otherwise it picks the style index from the match data store:
```
066c4a0c  bl    #0x7117878           ; get_GameInfoDataStore
066c4a10  cbnz  x0, #0x66c4b78       ; store present: per-mode index
066c4a14  mov   w20, wzr             ; no store: style 0
066c4bfc  ldr   w20, [x19, #0x140]   ; DMZ
066c4c30  ldr   w20, [x19, #0x148]   ; MP (BR +0x144, PVE +0x14c)
```
(3) **BCGS override**: `SetOverrideBCGS` (`0x707f1b8`) has two direct callers: `MatchGameUIScene.OnChangeColorStyle` `0x7e16fc4` and `BRColorLabController.ApplyColorParam` `0xbbae8cc`. `OnChangeColorStyle` tests `cmp w0, #1; b.lt` on `GetGraphicStylePlanIndex`: plan ≥ 1 goes to `ApplyCustomColor(plan)`, plan < 1 to `SetOverrideBCGS(null)`. `CODPostEffectChain.ApplyPostEffectProfile` never touches `m_OverrideBCGS` (`+0x920`), and it returns early when the profile is unchanged.
- **Location**: VAs above; `ApplyGraphicsStyle` gate `0x66c4a0c`–`0x66c4c30`
- **Interpretation**: In readable code, the lobby gets its own profile through `FrontEndPostEffectManager`, and the user's Graphic Style index is used only when a match data store exists. Outside one, style 0. In the readable code, the share-code / Customize Color override reaches the chain from match UI (`MatchGameUIScene`) or the colour-lab controller; callers of `PlayerCamera.SetOverrideBCGS` were not enumerated, and E-0211 shows that setter has no guard of its own. This matches the owner's statement that filters apply only in MP/BR/DMZ matches (E-0148) and answers T-30. It also corrects E-0171's reading of the plan test (`< 1`, not `== 1`). Limits: `ApplyColorParam` itself has no match gate, so if the Customize Color panel exists in the lobby it could set the override there. `PlayerCamera.SetOverrideBCGS`/`ApplyPostEffectProfile` (`0x707f1b8`, `0x707f014`) sit on a class-`0xf` page that does not start with a prologue after E-0061's XOR (likely a relocated page, as in E-0207), so their bodies are unread. Every method starts with the hotfix dispatch check, so a server-side patch could change any of these paths at runtime.
- **Relates to**: Q-6; E-0148, E-0171, E-0190, E-0192, E-0207; T-27, T-30; issue #113

### E-0211: Last resort on A-1: `PlayerCamera.ApplyPostEffectProfile` clears the BCGS override after binding a profile, and `PlayerCamera.SetOverrideBCGS` forwards to the chain with no lobby guard
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Done under the owner-authorised last-resort clause (2026-11-26), limited to these two colour-filter setters, which E-0210 could not read. The method was E-0207's, data only: no loader or packer code was read. Search every `il2cpp` page of the same page class (`0xf`) for one that, after E-0061's XOR `0x9E`, decodes at the target's page offset to a function prologue whose `adrp` targets (computed at the runtime VA) land in A-1's data range (`0x10400000`–`0x10900000`) and whose `bl` targets land in code. Exactly one page qualified for each target (one view only; a second view such as E-0207's masked match against a readable sibling was not done, so L2), the same page for both: `0x701f000`, `0x60000` below the runtime page `0x707f000`. Their method-init flags are adjacent bytes (`[0x105ec000+0x5a9]` and `+0x5aa`), which fits two neighbouring methods of one class. Disassembled with Capstone 5.0.7 and named through E-0043.
- **Observation**: `PlayerCamera.ApplyPostEffectProfile` (`0x707f014`), after the hotfix check:
```
0707f0e4  bl   #0xaa228c4          ; op_Inequality(profile, null)
0707f108  ldr  x8, [x0, #0x78]     ; PlayerCamera statics
0707f10c  ldr  x0, [x8, #0x48]     ; static chain
0707f11c  bl   #0x9a16a9c          ; chain.ApplyPostEffectProfile(profile)
0707f134  mov  x1, xzr             ; null
0707f144  b    #0x9a4fa28          ; chain.SetOverrideBCGS(null)
```
`PlayerCamera.SetOverrideBCGS` (`0x707f1b8`): if the static chain at statics `+0x48` is non-null, `bl 0x9a4fa28` (`SetOverrideBCGS`, with the caller's BCGS in `x1`) then `b 0x9a17e74` (`ForceUpdate`, `w1 = 0`). There is no scene, lobby or mode test in either body. Each also null-checks with `op_Inequality`, `SetOverrideBCGS` on its chain and `ApplyPostEffectProfile` on both the chain and the profile.
- **Location**: A-1 VAs `0x707f014`, `0x707f1b8` (stored at `0x701f014`, `0x701f1b8`); callees `0x9a16a9c`, `0x9a4fa28`, `0x9a17e74`
- **Interpretation**: Every built-in Graphic Style application (`SystemSetting.ApplyGraphicsStyle` → `PlayerCamera.ApplyPostEffectProfile`, E-0210) resets the custom-colour override to null. The custom plan survives only because the match UI re-applies it afterwards (`MatchGameUIScene.OnChangeColorStyle` → `ApplyCustomColor`, E-0210). This finishes E-0190's step from `PlayerCamera.ApplyPostEffectProfile` to `CODPostEffectChain.ApplyPostEffectProfile` at instruction level. The setter has no guard of its own, so "match only" (E-0210) rests on who calls it, not on the setter. A-1's `il2cpp` therefore also stores some pages relocated, as A-2 does (E-0207). Only this one page was resolved.
- **Relates to**: Q-6; E-0061, E-0171, E-0190, E-0192, E-0207, E-0210; T-30

### E-0212: Share-code fields 2–5 become the Range keys as `R/1000` and reach `keyLerpData` through a clamp to `[lo, 5]` and a `≥`-triggered `+0.01` ordering repair
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the field-2 load re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-3
- **Artifact**: A-1.1 `global-metadata.dat` (`4392275d…9ce4`), A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`) for the repair logic
- **Method**: `scripts/bcgs_uniforms.py` `Bin` (E-0043, E-0061, E-0062 literals) with Capstone 5.0.7. Import side `ApplyPlanProfileCode` (`0xbbb17d8`) and load side `GetOnePlanProfileFromLocal_New` (`0xbbaba30`) read side by side, then `ColorKey.ConstrainValue`/`ConstrainKeys` and `CaculateRuntimeKeyLerpValue`. A-2's plain `ConstrainKeys` was used where A-1's head sits on a relocated page.
- **Observation**: Import stores fields 2–5 unchanged under the key literals `{0}_Range0`…`{0}_Range3` (slots `0x105a38d8`–`0x105a38f0`; e.g. `split[2]` at `0xbbb1b18` → `SetCurrentPlayerInt` `0xbbb1bd0`). Load reads each with `GetCurrentPlayerInt(key, 0)`, converts it and divides by `1000.0f`, then stores Range0 → dark `+0x2c` (max), Range1 → middle `+0x28` (min), Range2 → middle `+0x2c` (max), Range3 → bright `+0x28` (min):
```
0bbabc1c  scvtf s0, w0
0bbabc20  mov   w8, #0x447a0000      ; 1000.0f
0bbabc28  fmov  s1, w8
0bbabc44  fdiv  s0, s0, s1
0bbabc48  str   s0, [x24, #0x2c]     ; dark.max
```
The other three stores are at `0xbbabca0`, `0xbbabcfc` and `0xbbabd54`. dark.min and bright.max are never set from the code, and `CaculateRuntimeKeyLerpValue` does not read them. `SetParams` (`0x9983d38`–`0x9983dc0`) writes a Range vector to the same four fields in the same order (E-0045). `ConstrainValue` clamps (bri, sat, min, max) = `+0x20..+0x2c` to `[lower, (1,2,5,5)]`; A-2's lower bound is `(-1,0,0,0)`. A-2's `ConstrainKeys` (`0x9bcb17c`–`0x9bcb210`) then repairs three times in sequence: `if !(d < m0) m0 = d+0.01`; `if !(m0 < m1) m1 = m0+0.01`; `if !(m1 < b0) b0 = m1+0.01`. Nothing is clamped again afterwards. A-1's readable tail has the same three `+0.01f` stores (`0x99830a0`, `0x99830c8`, `0x9983100`, constant `0x3be190`) and an `fcmp`/`b.ge` against bright.min.
- **Location**: VAs above; `.rodata` `0x314af0` (upper bound), `0x3118f0` (A-1 lower bound, page class `0x1`, not read)
- **Interpretation**: Closed form, with R0..R3 the int32 values of fields 2..5 and `lo` = 0 (A-2; A-1's vector is unread but presumably the same):
  `d = clamp(R0/1000, lo, 5)`, `m0 = clamp(R1/1000, lo, 5)`, `m1 = clamp(R2/1000, lo, 5)`, `b0 = clamp(R3/1000, lo, 5)`; repair as above; `keyLerpData = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))`.
  Without clamp or repair this is `(1000/(R1−R0), −R0/(R1−R0), 1000/(R3−R2), −R2/(R3−R2))`. The defaults 30/300/1000/1500 give `(3.7037, −0.1111, 2, −2)`, which matches E-0186. Equal neighbours are repaired (`≥`, not `>` as E-0158 reads it), so `R1 = R0` jumps to a 0.01 denominator (×100). Repaired values can exceed 5 (5.01–5.03). This corrects two details of E-0158: the repair condition, and its cited addresses (the clamp is the `fcmgt`/`bit` sequence at `0x998317c`–`0x998318c`; `0x9983058`–`0x9983098` hold other code). The map from fields to fields and the ÷1000 are L3. A-1's lower bound and its full repair head are L2, read from A-2 plus A-1's tail. Runtime blending between profiles (`Lerp`) was not checked.
- **Relates to**: Q-3; E-0045, E-0149, E-0150, E-0158, E-0163, E-0186, E-0205, E-0207; T-28

### E-0213: On the tiers that run the Uber grade, `_MainTex` is scene-linear HDR (R11G11B10F, Linear read/write, Linear colour-space project), so the BCGS grade operates on linear light
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the `CreateScreenRT` call re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `base.apk` (`938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300`) → `assets/bin/Data/globalgamemanagers` (`PlayerSettings`); A-1.1 `global-metadata.dat` (`4392275d…9ce4`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); E-0206's extracted Uber GLES3 programs
- **Method**: `PlayerSettings` was parsed by hand (UnityPy 1.25.4's 5.6.4p4 node list; the file has no embedded type tree). Alignment was checked against neighbouring fields: company string, 1920×1080 and 960×600 defaults, `m_MTRendering` = 1. Code was read with `scripts/bcgs_uniforms.py` `Bin` and Capstone 5.0.7, literals were decoded via E-0062, and constructor overloads were taken from the metadata parameter table. All 1,728 Uber GLES3 programs were grepped for `2.2`, `12.92`, `0.04045`, `1/2.4`, `0.4545` and framebuffer fetch.
- **Observation**: `PlayerSettings.m_ActiveColorSpace` = `1` (Linear). `CheckRTFormat` (`0x9a16628`) probes formats `0x16` → 8 → 2 → 7 into `mRTFormat` (`+0x1c`). Uber's grade runs only when it is `0x16` (RGB111110Float) (E-0096, E-0102); other formats take the one-pass, no-grade variants. `UpdateRT` (`0x9a193e0`) creates `"MainRT"` (literal slot `0x10574ac8`) through `CreateScreenRT` (`0x9a1a5f4`), with `format = [this+0x1c]`:
```
09a1a72c  mov  w1, w27        ; width
09a1a730  mov  w2, w26        ; height
09a1a734  mov  w3, wzr        ; depth 0
09a1a738  mov  w4, w25        ; format = mRTFormat
09a1a73c  mov  w5, #1         ; RenderTextureReadWrite = 1
09a1a748  bl   #0xaaa22fc     ; RenderTexture(w,h,depth,format,readWrite)
```
`MainCopyRT`, `AfterOpaque_ColorSnapshotRT`, `GrabCameraRT` and the DoF RTs use the same call with `mRTFormat`. In the Uber programs, `_MainTex` is sampled directly (`lowp sampler2D`). None of the programs contains an sRGB decode or a 2.2 power, and `0.4545…` appears only in the 448 grade variants, after ACES.
- **Location**: `globalgamemanagers` `PlayerSettings` object offset `0x100`; VAs `0x9a16628`, `0x9a193e0`, `0x9a1a5f4`, `0x9a1a73c`
- **Interpretation**: `RenderTextureReadWrite` value 1 is `Linear` in Unity's API (the enum numbering comes from Unity's API, not from this binary), and R11G11B10F has no sRGB variant in any case. With the project in Linear colour space, and the LOD-500/700 forward shaders skipping their own encode when `_OnePassToggle` = 0 (E-0060, E-0095, E-0099), Uber's `_MainTex` holds scene-linear HDR. The BCGS grade therefore runs on linear light, which supports Q-2's input half and supports H-3's "linear before tonemap" clause at L3. Limits: `SetupCameraRT` (`0x9a1fdac`) and the `RenderTexture` constructor bodies (page `0xaaa2000`) sit on non-plain pages and were not read, so this rests on the call sites and the metadata. `lowp` samplers could clamp values above 2 on strict implementations (common GPUs run them as fp16). Output side: `TonemappingRT` (slot `0x10574c10`) is created as ARGB32 with Default read/write, which is sRGB in a Linear project. Whether Uber's `pow(1/2.2)` output lands there, and so whether it is encoded twice, was not traced.
- **Relates to**: H-3; Q-2; E-0050, E-0051, E-0060, E-0062, E-0095, E-0096, E-0099, E-0102, E-0168, E-0170, E-0206, E-0208

### E-0214: BR's five Graphic Styles share one ACES curve and differ mainly in BCGS; A-2's 14 shared profiles are bit-identical to A-1's; MP scenes list only one style profile
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; census by a delegated agent)
- **Level**: L2
- **Status**: superseded by E-0221
- **Question**: Q-6, Q-2
- **Artifact**: A-1.4 / A-2.3 Main packs, decoded as in E-0206 (`workspace/decoded/{A1,A2}_main.bin`); UnityPy 1.25.4
- **Method**: UnityPy read `SceneInfo.graphicStyles` on format-17 nodes that carry type trees. A structural scan of `CODPostEffectProfile` bodies, keyed on the MonoBehaviour header and `aces_a..d == aces_pack`, used E-0088/E-0188's word numbering. The scan reproduces E-0089's values, including WinnerCircle and GameFrontEnd, and E-0093's ≡2 mod 4 phase. The five BR profiles were compared word by word, and A-1 and A-2 profiles of the same name were compared in full.
- **Observation**: BR scenes (`BR_Desert4K_Light_Urban`, `_Carnival_CN`, `_CodeTA`) list five profiles, styles 0..4 = `01AW`, `01BO`, `02MW`, `03RH`, `01WZ` `_Post-EffectProfile`. The MP scenes read (`MP_Crash…`, `MP_NukeTown_Final…`, `MP_NukeTown_BO6…`) list one. Across BR styles 0..4: ACES words 65–85 are identical in all five (`17.928499, 0.214285, 17.3571, 4.21428`, whitePoint 50); BCGS differs in 24 of 34 words; the Exposure block differs in one word (w47: 0.75/4/4/4/0.75); Bloom differs in one word (w90: 5/4/4/4/4.6); some later words differ (w138, w144–152, w168–174), not yet mapped to sub-settings. The 14 profiles present in both builds (01AW, 01AlchemyStars, 01BO, 01WZ, 02MW, 03RH, 4kBR_GreyColor, DMZ, GameFrontEnd, Nightvision, CLY, City4K, YGX, WinnerCircle) are bit-identical across A-1 and A-2 over their 232-word bodies. A-1 has three more readable profiles than E-0089 found (FiringRange BO4 `_NEW_IN`/`_NEW_OUT`, NukeTown BO6 `_in`), all Narkowicz/0.14 with whitePoint 50.
- **Location**: `CAB-a017ff9a…` path IDs 13, 31–34 (BR styles); profile bodies in the decoded Main streams
- **Interpretation**: For BR, choosing a built-in Graphic Style changes mostly the BCGS grade, plus a few exposure/bloom/effect words. It never changes the tone curve. With E-0205 to E-0207 and E-0209, A-2's profile data closes T-40's last open item: the global and Garena builds match on code, shader and the shared profiles. The premise that every MP/DMZ map has five style profiles is not supported by the scenes read here (one entry each, as in E-0029). The labels for w47/w90 are unverified guesses, and the post-bloom words are unmapped. Caveat for older carves: a bundle's later 16 KiB blocks are not contiguous in the decoded Main stream (for example `CAB-a017ff9a` at block 18505 is followed by another file's header). E-0089's census therefore undercounts, and any carve past 16 KiB that assumed contiguous blocks needs re-checking against the pack index (`AssetBundle_base.pak` QTSF / `_packorder.bin`), which was not parsed. E-0206 is not affected: its two `Shader` carves are byte-identical, and both `SZSK` containers decompress to their stated sizes.
- **Relates to**: Q-2; Q-6; E-0029, E-0088, E-0089, E-0093, E-0188, E-0190, E-0192, E-0206, E-0207; T-23, T-40; issue #114

### E-0215: Uber's `pow(1/2.2)` is not encoded twice on the `TonemappingRT` branch; when Uber renders into `TonemappingRT` (ARGB32, sRGB in a Linear project), the RT's encode and decode cancel; every path ends on `CameraTarget`
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the TonemappingRT branch and `mDeviceTarget` constant re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.1 `global-metadata.dat` (`4392275d…9ce4`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/bcgs_uniforms.py` `Bin` and Capstone 5.0.7 over the chain's final-pass methods. Field names come from metadata field order, and constructor overloads from the parameter table. `.rodata` was read through PT_LOAD.
- **Observation**: The chain `.ctor` copies `(2, 7)` from `.rodata 0x3bb3c0` into `+0x18`/`+0x1c`: `mDeviceTarget = 2` (`BuiltinRenderTextureType.CameraTarget`) and a default `mRTFormat = 7`. Final passes pass `mDeviceTarget` to `SetRenderTarget` (`orr x2, x8, #0xffffffff00000000`). Uber's destination depends on the branch. Plain `DoPostFinalPass` (`0x9a427f0`) renders Uber straight to `CameraTarget`. With PostAll/PostUber or SMAA, Uber renders to `GetNextRT()` (an R11G11B10F, Linear RT) and a copy or SMAA pass renders to `CameraTarget`. With Blit, SGSR or QNSS (`0x9a41f34`, `0x9a4211c`, `0x9a4143c`), Uber renders to `TonemappingRT` and a copy, SGSR or QNSS pass renders to `CameraTarget`:
```
09a41f90  ldr  x1, [x20, #0x168]                 ; dest = TonemappingRT
09a41fb4  ldr  x22, [x20, #0x490]                ; mUberMat
09a41ff4  str  x9, [x20, #0x140]                 ; currentRT = TonemappingRT
09a42064  orr  x2, x8, #0xffffffff00000000       ; mDeviceTarget
09a42098  mov  w4, #-1                           ; plain copy to device
```
`TonemappingRT` (literal slot `0x10574c10`) is created in `UpdateEffectRT` (`0x9a1c644`–`0x9a1c664`) only when flag bits `0x40800000` are set. It uses the 4-argument `RenderTexture` `.ctor` (`0xaaa2474`) with format 0 (ARGB32) and no read/write argument (Default).
- **Location**: VAs above; `.rodata 0x3bb3c0`
- **Interpretation**: The display encode is a single `pow(x, 1/2.2)` in Uber, a pure gamma-2.2 curve rather than the piecewise sRGB curve. On the `TonemappingRT` branch, Unity sRGB-encodes on write and decodes on read, so the copy/SGSR/QNSS pass sees the `pow(1/2.2)` values again: net identity apart from 8-bit quantisation, consistent with E-0169's "display space". That is not a second encode. A real double encode would need the `CameraTarget` EGL surface itself to apply sRGB on write. `libunity.so` logs `EGL_GL_COLORSPACE_KHR` at runtime, so this cannot be settled statically. The one-pass tiers, which encode in their own forward shaders into a Linear `MainRT` and reach the same backbuffer (E-0099), suggest the surface is not sRGB. Settling it needs a GPU capture of the surface colour space. Which effects set bits `0x40800000` is not identified.
- **Relates to**: H-3; Q-2; E-0051, E-0099, E-0168, E-0169, E-0213

### E-0216: On the override path, a share code or Customize Color reaches Uber only through `key0`, `key1Delta`, `key2Delta` and `keyLerpData`
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-2
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.1 `global-metadata.dat`
- **Method**: Call trace with `Bin` and Capstone 5.0.7. The relocated chain `SetOverrideBCGS` (`0x9a4fa28`) was read where it is stored (`0x9a5fa28`, XOR `0x9E`) by E-0211's method. Three candidate pages qualified; the chosen one decodes into coherent code with correct `ForceUpdate`/`Lerp` call targets, and the other two were not disassembled.
- **Observation**: `ApplyCustomColor` (`0xbbae4f0`) → `ApplyPlanProfile` (`0xbbae624`) → `ApplyColorParam` (`0xbbae834`) → `PlayerCamera.SetOverrideBCGS` (`0x707f1b8`, E-0211) → chain `SetOverrideBCGS` (stores to `+0x920` and logs; no uniform writes) → `ForceUpdate` → `ForceUpdateBCGS` (`0x9a35bc4`) → `GetBCGS` (`0x9a16714`: the override if non-null, else profile `+0x20`; the red variant when `+0x930` is set) → `SetBCGSParam` (`0x9965324`). That function makes exactly four `SetVector` calls (`key0`, `key1Delta`, `key2Delta`, `keyLerpData`, E-0177), and nothing else is uploaded before its epilogue (`0x99657b0`). The second copy (`0xb8147ec`) uploads the same four as globals, for the one-pass forward shaders (E-0095, E-0098).
- **Location**: VAs above
- **Interpretation**: On the override path, a share code changes only the four BCGS uniforms. `_OnePassToggle` depends on the tier and RT format (E-0060, E-0102). Vignette, exposure (`_ExposueOffsetValue`, `_CameraExposure`) and ACES (`_aces_pack`, `_aces_whitePoint_scalar`) are not written on this path; they come from the active profile, which a plan could only change if it also selects a base style (not traced). A Filter Lab preview therefore needs only the BCGS uniforms from the code, plus the base style's ACES and exposure. Caveat (L2): whether a plan also selects a base Graphic Style (which would change those uniforms indirectly) depends on `ApplyPlanProfile`'s helpers `0x8387998`, `0x83878f4` and `0xc4b93f4`, which were not traced. The FullScreenRed variant builds on the same base BCGS.
- **Relates to**: Q-1; Q-2; E-0095, E-0098, E-0171, E-0177, E-0207, E-0210, E-0211, E-0212; issue #115

### E-0217: `EXPOSURE_WITH_TEXTURE` is a global keyword set each frame from `isCSAE`, which needs quality index > 4, the profile's auto-exposure enable byte, and a compute-capable device
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.1 `global-metadata.dat`
- **Method**: `Bin`, Capstone 5.0.7. `SetupWorldCommandBuffer` (`0x9a22110`) sits on a relocated page, stored at `+0x30000` (`0x9a52110`). That delta was chosen because it scores best on `bl` targets landing on method starts (30 hits against 26 for the next delta, a margin, not uniqueness); done under the owner-authorised last-resort clause (E-0207). It was then read at its runtime VA.
- **Observation**: `SetupWorldCommandBuffer` runs the compute auto-exposure pass and sets the keyword from field `+0xd8`:
```
09a223fc  ldrb w8, [x19, #0xd8]     ; isCSAE
09a2241c  bl   #0x9a25b3c           ; DoAutoExposureComputeShaderPass(profile+0x78, cmd)
09a22440  ldr  x22, [x19, #0x268]   ; "EXPOSURE_WITH_TEXTURE" (field set by .ctor, E-0208)
09a22448  bl   #0x3bc8c84           ; isCSAE: Shader.EnableKeyword resolver
09a22470  bl   #0x3bc8c90           ; else: Shader.DisableKeyword resolver
```
`UpdateFlag` (`0x9a1e638`) writes `UseComputeShaderForAutoExposure()` into `+0xd8` (and into flag `0x200` of `+0x1a8`); it is skipped while byte `+0x4c8` is set, a flag not identified. `UseComputeShaderForAutoExposure` (`0x9a1ee00`) is `ShouldUseAutoExposureInCurrentQuality` (`0x9a3add0`: `[chain+0xec] > 4`) && `BeAbleToUseComputeShaderForAutoExposure` (`0x9a3ae30`: `m_Profile->[+0x78]->byte[+0x10] != 0` and `DeviceFitForComputeShader` `0x9a1dabc`). `Update` (`0x9a306bc`) calls `UpdateCSAEParam` (`0x9a3257c`). No method named `BR_GroupAFixExposure*` exists in A-1.
- **Location**: VAs above
- **Interpretation**: GPU histogram auto-exposure, which drives `_CameraExposureTexture` into Uber after the grade (E-0208), runs only when the chain's quality index is 5 or more, the bound profile's `+0x78` sub-setting (CSAEConfig in E-0221's layout) has its enable byte set, and the device supports compute. Otherwise Uber uses the CPU scalar (E-0059, E-0187). This answers T-32's "who enables it". E-0221 reads CSAEConfig.enabled = 0 in all five BR `graphicStyles` profiles (assuming its word 166 is that byte); MP/DMZ profiles and which named tiers map to index ≥ 5 are still open. Each method has a hotfix-delegate escape. `SetGlobalTexture(_CameraExposureTexture)` is presumed in `DoAutoExposureComputeShaderPass`'s tail (L2).
- **Relates to**: H-7; Q-2; E-0059, E-0147, E-0187, E-0207, E-0208, E-0211, E-0214; T-32; issue #112

### E-0218: Night vision swaps in `postEffectProfile_Night` as a temporary override, which clears the share-code BCGS and suspends the user's Graphic Style
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, `ApplyTemporaryOverridePostProfile` re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.1 `global-metadata.dat`
- **Method**: `Bin`, Capstone 5.0.7. SceneInfo field order from metadata.
- **Observation**: `ToggleGameNightVision(on)` (`0xe218a20`, class not resolved) takes SceneInfo `+0x90` (`postEffectProfile_Night`) when on and `+0x98` (`postEffectProfile_Night_Normal`) when off, and calls `SystemSetting.ApplyTemporaryOverridePostProfile` (`0x66c689c`). That stores the profile at `SystemSetting+0x288` (`str x20, [x19, #0x288]` at `0x66c68ec`). If the profile is non-null (`op_Inequality` at `0x66c695c`), it calls `PlayerCamera.ApplyPostEffectProfile`; if null, it calls `ApplyGraphicsStyle`. `ApplyGraphicsStyle` returns early while `+0x288` is set (E-0210). `SceneInfo.Start` calls `ResetTemporaryOverridePostProfile` (`0x66c69f0`). `OnCutsceneStarted` (`0x8a9a804`), `StopEffect` (`0x8f5c0ac`) and `OnStage2` (`0xc127934`) use the same override.
- **Location**: VAs above
- **Interpretation**: With night vision on, the night profile replaces the bound profile, and E-0211's `SetOverrideBCGS(null)` drops the custom-colour BCGS. The Graphic Style index is ignored while the override slot is set. Turning night vision off applies `_Night_Normal` if that profile exists, still not the user's style, and keeps the slot set. Only a null `_Night_Normal` (or the next `SceneInfo.Start`) restores the user's style. No path from night vision back to `MatchGameUIScene.OnChangeColorStyle` was found (not exhaustive), so the custom colour likely stays off until the UI re-applies it. Cutscenes and some events use the same mechanism. Which scenes ship a non-null night pair, and which modes call `ToggleGameNightVision`, was not checked.
- **Relates to**: Q-6; E-0103, E-0171, E-0210, E-0211, E-0214; issue #115

### E-0219: Built-in style switches and share-code applies snap in one frame; only zone and range blends ease, and they lerp raw keys, not uniforms
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, `Lerp` callers re-counted in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `Bin`, Capstone 5.0.7; a direct-`bl` caller scan over the decoded `il2cpp`.
- **Observation**: `BCGSColorGradingSetting.Lerp(dst, a, b, t)` (`0x99837d4`) sets `dst+0x20 = a + (b−a)·clamp01(t)` and calls `ColorKey.Lerp` (`0x99839fc`: `Color.Lerp` on `+0x10..+0x1c`, then clamped scalar lerps from `+0x20` on) for master/dark/middle/bright. It has exactly four direct callers: `DoLerp` `0x73b24c0`, `DoLerp` `0x9906858`, and `UpdatePostProcessParams` `0xc0ac5c8`/`0xc20a91c`. The `0x9906858` path is a trigger-zone blender whose `t` at `[this+0x78]` moves by `deltaTime/duration` (`[cfg+0x14]`) while entering or leaving (`0x9904e68`–`0x9904eb0`, `0x9905348`–`0x9905388`), with profiles from `GetPostProfileByStyle`. `UpdatePostProcessParams` uses `t = clamp01(CountShowRange(...))` from pawn position each frame and then calls `SetBCGSParam`. Neither `ApplyPostEffectProfile`, `SetOverrideBCGS`, `ForceUpdate` nor the style setters calls `Lerp`.
- **Location**: VAs above
- **Interpretation**: Changing Graphic Style or applying a share code takes effect in one frame. That rests on the absence of a direct call, hence L2: callers on relocated pages, or hotfix replacements, would be missed. In the readable callers found, gradual transitions happen in style-aware trigger zones (linear in time over a configured duration) and in position-based range effects. Both interpolate the raw ColorKey fields, and the uniforms are rebuilt afterwards, so in-between frames are linear in keys but nonlinear in `keyLerpData` (E-0212). This bears on T-33 (in-match brightness ramps).
- **Relates to**: Q-2; Q-6; E-0186, E-0211, E-0212; T-33; issue #115

### E-0220: The Main pack has a plain file→block index; E-0214's "non-contiguous blocks" were a decoder bug (last short block dropped), and every file rebuilds in order
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; parsing by a delegated agent, rebuild counts re-checked in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-0
- **Artifact**: A-1.4 `split_AssetPackMain.apk` (`cf4df60d…6286`) and A-2.3 `AssetPackMain.apk` (`a2a8637c…6f73`), each `assets/AssetBundle/base/AssetBundle_base.pak` (index) + `AssetBundle_base_0.pak` (data) + `_packorder.bin`; pyooz 0.0.8 per its tool exception
- **Method**: Walked the node chains of both `.pak` files, joined index entries to data records by the 8-byte file key, and rebuilt each file from its blocks in `blockidx` order, decoding records with pyooz (E-0024 cut). Outputs stay in `workspace/rebuilt/`. The index is plain binary; nothing was decrypted.
- **Observation**: Both files start `01000001 01020304`, use 4 KiB pages, and hold a node chain from `0x1a000`; each node begins `u32 self_offset, u32 link, u32 node_size, key8`. Data nodes (tag 16) hold `len`, `04000300`, `u32 blocksize`, the Oodle payload, `filekey8`, `u64 blockidx`. Index nodes (tag 8) hold `QTSF`, `filekey8`, `dirkey8`, the name, `u64 size` and a 16-byte hash (not the rebuilt file's MD5). `_packorder.bin` is `QPKO`, a count, then file keys. Names are `<32 hex>.cpak` or letter-substituted (e.g. `FLMVMF$EPA$KT$KT_JMFMTR3B#URGMT.pak`). E-0214's tool matched only full 16 KiB records (`blocksize 0x4000`), silently dropping each file's last, shorter block, so the next file's header appeared to follow. Rebuilt: A-1 18,951 files (= the `QPKO` count; 5,111 UnityFS `.pak`, 13,839 `.cpak`), A-2 18,909. Every file's rebuilt size equals its index size, with 0 blocks missing or out of order. The BR style bundle `CAB-a017ff9a…` is file key `7ab3ec90e8c55324`, 27,893 bytes, 39 objects. SceneInfo bundles unreadable before: 15 of 23; after: 0 of 23. Readable named `CODPostEffectProfile`s in A-1 rose from 17 to 44.
- **Location**: `AssetBundle_base.pak` index nodes; `workspace/rebuilt/{A1,A2}_files.tsv`
- **Interpretation**: The pack is a straightforward indexed container. E-0214's block-order caveat is withdrawn: the earlier undercounts (E-0089, E-0214) came from the dropped last blocks. Any carve from the old `workspace/decoded/*.bin` streams that crossed a file boundary may contain stray bytes. E-0206's Uber comparison stands: both `Shader` objects decompressed to their `SZSK`-declared sizes and match byte for byte. Re-deriving it from the rebuilt files would make it exact.
- **Relates to**: Q-0; E-0009, E-0010, E-0024, E-0025, E-0089, E-0206, E-0214; issue #115

### E-0221: Re-census on rebuilt bundles: default ACES everywhere except front end, Winner Circle and one `graphicStyles_EN` profile; MP and DMZ scenes bind one profile; BR style differences named by field
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; census by a delegated agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: E-0220's rebuilt A-1/A-2 Main files; A-1.1 `global-metadata.dat` and A-1.2 `libunity.so` for field tables (`s_Il2CppMetadataRegistration.types` at VA `0x0fcc19e0`, E-0188)
- **Method**: Field labels rest on a layout that sums to 232 words with consistent bool/curve slots, which is a structural check, not a name-by-name proof (hence L2). UnityPy 1.25.4 on SceneInfo objects; a structural `CODPostEffectProfile` scan (`aces_a..d == aces_pack`). Word→field layout built from this build's IL2CPP field definitions (10-byte rows) and type table. It sums to exactly 232 words; every bool slot holds 0/1 across all 46 A-1 and 45 A-2 profiles, and curve headers read correctly. Primitive types were assigned by field name and confirmed against the data.
- **Observation**: Scenes: BR maps list `graphicStyles` = path IDs 13 `01AW`, 31 `01BO`, 33 `02MW`, 34 `03RH`, 32 `01WZ`, and `graphicStyles_EN` = 45 `01AW`, 46 `01BO_Back`, 47 `02MW` (+32 in some); BR_GW swaps style 0 for `BR_4K_GW`; BR_AlchemyStars uses `01AlchemyStars` as style 1; BR_Night and SevenDay list one profile. MP Crash, NukeTown, NukeTown BO6, FiringRange BO4 and TrainingGround each list one profile. No SceneInfo references `DynamicScene_DMZ_PostEffectProfile`. `postEffectProfile_Night` = `Nightvision-Effect Profile` on BR Light, Fortress, Carnival_CN, GW and CodeTA, and on MP Crash. ACES: `17.928499, 0.214285, 17.3571, 4.21428`, whitePoint 50, on every profile except GameFrontEnd (`11.85357, 0.410767, 11.04023, 3.768189`, 4.65), WinnerCircle (`1.429277, 0.70248, 1.367991, 0.794256`, 5.16), and `02MW` path 47 in `graphicStyles_EN` (`8.516916, 0.4874, 8.098456, 2.253132`, 5.09). Profiles present in both builds are identical (A-2 shifts path IDs ≥31 by +1). Word blocks: BCGS 0–33, Exposure 34–64, ACES 65–85, Bloom 86–100, GaussianBloom 101–134, SimpleBlur 135–136, RadBlur 137–142, Distort 143–148, Godray 149–157, CharacterMotionBlur 158–161, WaterWave 162–165, CSAEConfig 166–206, SSAO 207–216, LobbyDof 217–226, VulkanVRS 227–231. BR style differences outside BCGS: w47 `Exposure.probeForwardDistance`, w90 `Bloom.iterations_foe`, w138 `RadBlur.m_radBlurStrength` (RadBlur off), w144–148 `Distort` strength/tiling/offset, w150–152 `Godray.mGodrayColorTint` (02MW only), w168–174 `CSAEConfig` percents/EV/speeds (01BO only; CSAE off, w166 = 0).
- **Location**: `workspace/rebuilt/census/` (`{A1,A2}.sceneinfo.json`, `aces_table.txt`, `fieldlist_A1.txt`, `br_styles_wordmap.txt`)
- **Interpretation**: In the `graphicStyles` list, BR styles differ in BCGS, distortion and godray tint, plus non-colour tuning; never in ACES or exposure EV. The CSAE (auto-exposure) block is disabled in all five, so E-0217's GPU auto-exposure is off for these BR styles. That corrects E-0214's guess that w47/w90 were colour-relevant. The `graphicStyles_EN` list is a different set: its `02MW` uses a different ACES curve and its `01AW` a different `exposureEV`. When the game picks `_EN` (`GetUsedGraphicStyles`, E-0190) decides which curve a Filter Lab preview should use. MP and DMZ have no per-style profiles in their scenes, so their Graphic Style choice likely reaches the grade another way (likely the BCGS override, E-0210/E-0216), not by profile swap.
- **Relates to**: Q-2; Q-6; E-0029, E-0088, E-0089, E-0188, E-0210, E-0214, E-0216, E-0217, E-0218, E-0220; T-23; issue #115

### E-0222: Corrections to E-0089 (profile census count) and E-0158 (ConstrainKeys repair condition and addresses), recorded without editing those entries
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.9 `global-metadata.dat`, A-1.10 `libunity.so`, A-1.4 Main pack (via E-0220's rebuilt files)
- **Method**: Cross-reference of E-0212, E-0220 and E-0221 against the earlier entries; no new reads.
- **Observation**: E-0089 counts 14 inline Main `CODPostEffectProfile`s. On E-0220's rebuilt files, E-0221 reads 44 named profiles in A-1 (46 structural matches). E-0158 states the `ConstrainKeys` repair as a `<` test and cites `0x9983058`–`0x9983098` and an `fmin` at `0x9983148`. E-0212 reads a `≥`-triggered repair (equal neighbours are repaired; A-2 body plus A-1's readable tail), with the clamp as `fcmgt`/`bit` at `0x998317c`–`0x998318c`, and the cited range holding other code.
- **Location**: E-0089, E-0158; E-0212, E-0220, E-0221
- **Interpretation**: E-0089's count is an undercount caused by the pre-E-0220 decoder dropping each file's last block; its ACES values are unaffected and agree with E-0221. E-0158's clamp limits stand, but its repair condition and addresses should be read from E-0212. Both earlier entries stay as written (rule 4).
- **Relates to**: E-0089, E-0158, E-0212, E-0220, E-0221

### E-0223: On rebuilt files: E-0206's Uber identity holds, the auto-exposure compute shaders are identical in both builds, and GPU auto-exposure (CSAE) is enabled in 10 A-1 profiles, none of them a BR style, night, DMZ or front-end profile
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; census by a delegated agent, file locations and hit counts re-checked in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: E-0220's rebuilt A-1.4 / A-2.3 Main files (`workspace/rebuilt/{A1,A2}_files.{bin,tsv}`)
- **Method**: E-0221's word labeller applied per profile. CSAEConfig's position follows from the profile's sub-setting order: index 11 → `+0x20 + 11·8 = +0x78`, `enabled` at `+0x10` (E-0217's gate), checked by arithmetic, not name by name. Shader objects carved from the rebuilt bundles and hashed. `grep -obaF` for the E-0208 names over the rebuilt files, with offsets mapped back to file, node and object.
- **Observation**: **Uber**: `CAB-868ac26f…` is file `ba75980608414c34` (`_LUJE_FGPJMT.pak`; A-1 118,819,891 bytes). Path ID 26 is `CODM/PostEffect/Uber`, 756,508 bytes, SHA-256 `c2d0d895…ac68` in both builds. Of 261 uniquely named shaders in the bundle, 216 match and 45 differ (water, particles, terrain, HUD, legacy diffuse). All 26 `CODM/PostEffect/*` shaders match. The only colour-related difference is `Unlit/Transparent Colored DeACES 1PWeapon`. **Auto-exposure**: all 66 hits per build sit in file `17b3b4a7a590ee7c` (`_LUJE_ZFUCPRMJ.pak`, node `CAB-17805d70…`), in two ComputeShader objects: `ExposureHistogram` (53,712 bytes, `KEyeHistogram`) and `AutoExposure` (569,364 bytes, `_ExposureParams2`, `ExposureCurveTexture`, `KAutoExposureAvgLuminance`). Each is identical across builds. **CSAEConfig.enabled = 1** in: BR_City4K `_OUT_Event` and `_OUT_Verdansk`; MP_NukeTown_BO6 `_in`/`_out` (A-1 only); MP_FiringRange_BO4 `NEW_OUT`; MP_TrainingGround_New; MP_Zoo_CW_OUT; lobby ScenesRoot_LazarusYZK, Team_City4K and YGX_EventMinigame. It is 0 in all BR `graphicStyles`/`_EN` profiles, BR night and anniversary profiles, Crash, NukeTown, DynamicScene_DMZ, Nightvision, GameFrontEnd, WinnerCircle and Zombie. Values agree for every profile present in both builds. In 3 profiles the field sits at word 170, not 166, because their exposure curve has more keys.
- **Location**: `workspace/rebuilt/census/`; rebuilt files `ba75980608414c34`, `17b3b4a7a590ee7c`
- **Interpretation**: E-0206 now rests on exact files, and E-0208's "ships in both builds" is confirmed with object names. GPU histogram auto-exposure (E-0217) can run only in those 10 profiles, on high tiers with compute support. That includes some MP maps (NukeTown BO6, FiringRange, TrainingGround, Zoo) but no BR Graphic Style, so for most BR play the exposure in front of ACES is the CPU-set value (E-0059, E-0187). Crash, NukeTown and FiringRange `NEW_IN` set the Exposure block's `m_UseAutoExposure` = 1 with CSAE off; whether that is a CPU auto path is not traced. E-0221's fixed "w166" index holds only for 2-key exposure curves.
- **Relates to**: H-7; Q-2; E-0059, E-0168, E-0187, E-0206, E-0208, E-0217, E-0220, E-0221; T-32

### E-0224: A-1's backbuffer is not an sRGB surface on GLES3 or Vulkan, so the display sees Uber's single `pow(1/2.2)` (gamma 2.2)
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, EGL attribute lists re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), native `.text`/`.rodata`
- **Method**: Capstone 5.0.7 and `llvm-objdump` on the EGL window-context and Vulkan swapchain code. Immediate and constant searches for `EGL_GL_COLORSPACE_KHR` (`0x309D`), `_SRGB_KHR` (`0x3089`), `GL_FRAMEBUFFER_SRGB_EXT` (`0x8DB9`) and the `VK_FORMAT_*_SRGB` values.
- **Observation**: `eglCreateWindowSurface` is called from `WindowContextEGL` (around `0x3774ef0`; call sites `0x3775058`–`0x3777974`). Its normal attribute lists hold no colour-space attribute; the second form adds the protected-content pair `0x32C0, 1`:
```
0041d3d0  3086 3084 3038             ; RENDER_BUFFER=BACK_BUFFER, NONE
0041d3e0  32c0 0001 3086 3084 3038   ; + PROTECTED_CONTENT_EXT
```
`0x309D` is used only on an HDR branch gated by `[ctx+0xa8]` (`0x3774ff0` → `0x3775320`), with value `0x3340` (BT2020_PQ). `0x3089` (sRGB colour space) is never used. Vulkan swapchain format choice (`0x37eed44`–`0x37ef040`) searches the same UNORM list (37, 44, 51, 23, 30) with `colorSpace` 0 on both colour-space branches, and never selects 43 or 50 (`*_SRGB`). An HDR probe tries 58, 64 and 97. `GL_FRAMEBUFFER_SRGB` (cap 6) is toggled at `0x3163ce0`/`0x3163ce8` and enabled at `0x376d03c`, which affects only sRGB-format attachments. The bytes `0x376c000`–`0x376cffc` don't disassemble (likely transformed on disk); per rule 1 they are recorded as present only.
- **Location**: VAs and `.rodata` addresses above
- **Interpretation**: An EGL surface without `EGL_GL_COLORSPACE_KHR` is linear (no hardware encode), and Vulkan picks UNORM swapchain formats, so on SDR devices the final image is Uber's `pow(x, 1/2.2)` applied once: a pure gamma-2.2 encode, not piecewise sRGB. Stock Unity 5.6 requests an sRGB surface in Linear projects, so this custom build appears to have removed that. With E-0215, the TonemappingRT path cancels and nothing encodes twice. HDR (BT2020 PQ) devices take a different path, not analysed. L3 needs a runtime capture of the surface format, or a known-pixel comparison. Two `LinearToSRGB` GLSL snippets (`.rodata 0x374ebc`, `0x3ae094`) have unresolved users.
- **Relates to**: H-3; Q-2; E-0051, E-0099, E-0213, E-0215

### E-0225: `graphicStyles_EN` is used whenever it is non-empty (no region test), so most BR maps use the `_EN` set; an out-of-range style index resets to 0, which makes MP styles 1–4 apply profile 0
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, both branches re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); E-0220/E-0221 rebuilt SceneInfo census
- **Method**: `Bin`, Capstone 5.0.7 on plain pages; scene list lengths from `workspace/rebuilt/census/A1.sceneinfo.json`.
- **Observation**: `SceneInfo.GetUsedGraphicStyles` (`0xb68af60`) and the index check in `SystemSetting.ApplyGraphicsStyle` (`0x66c494c`):
```
0b68afa4  ldp  x0, x8, [x19, #0x80]   ; graphicStyles, graphicStyles_EN
0b68afa8  cbz  x8, #0xb68afb8
0b68afac  ldr  w9, [x8, #0x18]        ; _EN.Length
0b68afb4  csel x0, x8, x0, gt         ; _EN if Length > 0
066c4a24  cmp  w20, w8                ; idx vs list length
066c4a9c  bl   #0xad0bb98             ; GeneralError(fmt, idx, len)
066c4aa0  mov  w20, wzr               ; idx = 0
```
There is no language, region or server test, only the standard hotfix stub. A null `list[idx]` also falls back to `list[0]` (`op_Equality`, `0x66c4b20`). In A-1, `_EN` is non-empty in 11 of 23 scenes: 4 entries (BR Light, Fortress, Carnival_CN, GW, CodeTA), 3 (Sandstorm, dusk, CodmKG, Foggy), 1 (Night, SevenDay). It is empty for Urban, SkiResort, AlchemyStars and all MP scenes. A-2 has the same count. `CheckGetInitProfile` (`0xbbab37c`–`0xbbab49c`) seeds the five Custom Color plan defaults from `GetUsedGraphicStyles()[i].BCGS`, padding with `[0]`.
- **Location**: VAs above
- **Interpretation**: On unpatched code, those BR maps grade from the `_EN` profiles, including `_EN`'s `02MW` with its own ACES curve (E-0221) and `01AW` with a different `exposureEV`. With 3–4 entries, a higher style index resets to `_EN[0]`. E-0221's "styles never change ACES" holds only for the plain `graphicStyles` list, so a Filter Lab preview of BR should use `_EN` where the map has one. MP scenes list one profile, so the style index has no colour effect there beyond profile 0 (plus a logged error). In MP all five plan defaults are profile 0's BCGS, and per-style colour in MP can come only from the Custom Color override (E-0210, E-0216). This corrects E-0190's "when localized" reading of `_EN`. Lead (L1): a `GraphicStyleCoverToMp` / `ColorLabForPVP` setting; its getter (`0x977000c`) is on a relocated page and its match-side consumer was not found. A server hotfix could replace either function at runtime.
- **Relates to**: Q-6; E-0029, E-0190, E-0210, E-0216, E-0218, E-0221; T-23

### E-0226: `m_UseAutoExposure` selects a CPU auto-exposure path that meters a light probe ahead of the camera, with a one-frame lag and no speed-based easing; this corrects E-0187's branch labels
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the luma step re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `ExposureSetting` field offsets from the IL2CPP `fieldOffsets` table (`0x101373b0`), matching declaration order. `Bin` and Capstone 5.0.7 on `GetExposureScale` and the `AutoExposureProcessor` methods (`0x998607c`–`0x9987b40`). Icall identities (raycast, probe lookup, SH evaluate, curve) are inferred from argument shapes (L2).
- **Observation**: Fields: `+0x14 exposureEV`, `+0x18 noTargetCamEV`, `+0x1c useRealCameraParameter`, `+0x20/24/28` shutter/ISO/aperture, `+0x2c m_UseAutoExposure`, `+0x30 neutralGrey`, `+0x34/38` max/minDynamicEv, `+0x3c/40` lit2dark/dark2lit speed, `+0x44 probeForwardDistance`, `+0x48 probeHitBackwardOffset`, `+0x55 isUseCurve`, `+0x58 curve`. `GetExposureScale` (`0xb814ed4`): if `m_UseAutoExposure` is set and the manager is null or its `EnableAutoExposureInCurrentScene` (`+0x74`) is set, it runs `CopyFromSetting` (`0x99879d4`) then `PerFrameUpdateAutoEv` (`0x9987038`). Else, if `useRealCameraParameter` is set, it uses `CalculateExposureParam` (E-0059). Else `Exp2(exposureEV)`. `PerFrameUpdateAutoEv` sets the observe point to the camera position + horizontal forward × `probeForwardDistance` (optionally pulled back by a raycast), evaluates the light-probe SH there, and takes Rec.601 luma:
```
09987630  ldr   s0, [x8, #0x24]      ; G
09987634  ldr   s1, [x9, #0x64c]     ; 0.587
0998763c  ldr   s2, [x9, #0x828]     ; 0.299
0998764c  fmadd s0, s1, s2, s0       ; + 0.299·R
09987654  ldr   s2, [x9, #0x360]     ; 0.114
0998765c  fmadd s8, s1, s2, s0       ; + 0.114·B -> lum
```
Target without a curve: `clamp(1/lum, 2^minDynamicEv, 2^maxDynamicEv)`. With `isUseCurve` (and `lum > 0.01`): `1/(1.2·2^curve(log2(lum·100/18)))`, with no clamp. Output is the previous frame's target × `neutralGrey` (`current = target` at entry, `0x99870a8`; return `0x9987938`). The speed fields are written only by `CopyFromSetting` and never read.
- **Location**: VAs above
- **Interpretation**: Profiles with `m_UseAutoExposure` = 1 and CSAE off (Crash, NukeTown, FiringRange `NEW_IN`, E-0223) meter scene brightness from baked light probes ahead of the player, not from rendered pixels. The value steps from frame to frame (one-frame lag) with no adaptation speed, then passes through E-0187's `CalcExposureParam` clamp into `_CameraExposure`. This corrects E-0187's labels: `[+0x1c]` is the physical-camera mode, not "auto", and `[+0x2c]` is the auto mode. It bears on T-33: brightness changes come from probe lighting at the observe point, as discrete steps. Whether the scene enable flag is on at runtime in those maps is open (its setter has no direct `bl` caller).
- **Relates to**: H-7; Q-2; E-0059, E-0187, E-0208, E-0217, E-0223; T-31, T-33

### E-0227: `GraphicStyleCoverToMp` stores a player pref (`ApplyColorLabToPVP`) that only `MatchGameUIScene.HasCustomColorProfile` reads in PVP; MP keeps its own plan index over a shared `MP_PlanProfiles{n}` store
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, `HasCustomColorProfile` re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `Bin`, Capstone 5.0.7. The getter and setter page `0x9770` is relocated: it is stored at `0x9780000` (+0x10000, XOR `0x9E`), the only class-0 candidate that decodes to valid prologues at 10 of 18 method entries. This was done under the owner-authorised last-resort clause (E-0211's method), and is one view only.
- **Observation**: Getter `0x977000c` caches `GetCurrentPlayerBool("ApplyColorLabToPVP", false)` (literal slot `0x10591ce0`). The setter `0x97700d8` writes the pref and sends a UI event; it copies no plan index. Its direct callers are settings UI only; `RestoreSettingsByType_Base_System` resets it to false, and `SetCoverToMpState` (`0xe5583fc`) enables the toggle only when the BR plan index ≠ 0. On the match side, `HasCustomColorProfile` (`0x7e17018`) returns the pref in PVP, else `get_IsInOpenWorldGame`:
```
07e170c4  adrp x8, #0x10591000
07e170cc  ldr  x1, [x8, #0xce0]      ; "ApplyColorLabToPVP"
07e170d0  mov  w2, wzr               ; default false
07e170dc  b    #0x9ac79bc            ; GetCurrentPlayerBool
```
`OnChangeColorStyle` selects the plan via `GetGraphicStylePlanIndex` (`0x9763ddc`: PVP → `PvpGraphicStylePlanIndex`, BR → `BrGraphicStylePlanIndex`, DMZ separate) and does not read the pref. Plan BCGS is loaded from `"{0}PlanProfiles{1}"` with `{0}` = `"MP_"` (set in `BRColorLabController..ctor`, `0xbbaac1c`/`0xbbaacd0`; no other store found).
- **Location**: VAs above
- **Interpretation**: The toggle does not copy the BR plan index into MP. The five plan profiles appear shared across modes, but each mode keeps its own selected index. The pref only changes what `HasCustomColorProfile` reports in PVP; that method has no direct `bl` callers (likely a virtual or delegate call), so what it gates is unread. An in-game check (toggle on, BR plan 2, MP plan 0) would settle the user-visible effect.
- **Relates to**: Q-1; Q-6; E-0149, E-0153, E-0210, E-0211, E-0225

### E-0228: The HDR output path (EGL BT2020_PQ / Vulkan HDR swapchain) is gated by a native `m_EnableTrueHDR` flag with no managed setting, and no shader applies a PQ encode
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; search by a delegated agent)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so`; E-0206/E-0223 Uber programs; E-0220 rebuilt files (A-1 and A-2)
- **Method**: String and xref search in native `.text`/`.rodata`; float32-word search for the ST2084 constants (`0.1593017578125`, `78.84375`, `0.8359375`, `18.8515625`, `18.6875`) across the extracted shaders, rebuilt files and `libunity.so`; metadata name search.
- **Observation**: E-0224's `[ctx+0xa8]` is `m_EnableTrueHDR`: the log "[EGL] WindowContextEGL::m_EnableTrueHDR true" (`.rodata 0x3a978d`) prints under it at `0x37752a0`. In the EGL code it is only ever written as zero (constructor `0x3774b20`, reset `0x3775ef8`). Vulkan's equivalent is `[swapchain+0x106]` (`0x37eed24`), the `hdr` argument of `InitializeOrResetSwapChain` (reached through a thunk at `0x37aee10` with no direct callers); HDR metadata is set at `0x3804710`. The metadata has no TrueHDR or output-HDR setting (`EnableHDR`/`allowHDR` are camera render targets). None of the five PQ constants appears in any Uber or other GLES3 program, and at most one appears as a float32 word in any searched file (likely by chance).
- **Location**: VAs above
- **Interpretation**: HDR display output is a platform-level switch outside the game's colour settings. No pass replaces Uber's `pow(1/2.2)` with a PQ encode, so if the PQ surface were enabled, the gamma-2.2 image would be sent to it unconverted (an inference). On SDR devices, E-0224's single gamma-2.2 result stands. What sets the flag, and code-built immediates of the PQ constants, were not checked.
- **Relates to**: H-3; Q-2; E-0213, E-0215, E-0224

### E-0229: Owner statement: the Graphic Style grade also applies in killcams, spectate and match replay, and the lobby is never graded
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; recording the owner's chat answers)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: owner statement in the Claude Code session chat, 2026-11-26 (no capture)
- **Method**: The owner answered the in-game checklist items for killcam, spectate, replay and the lobby in chat. Recorded verbatim in substance; no footage was supplied.
- **Observation**: The owner states: (1) colour grading also affects killcams and spectate; (2) replay is affected too: grades carry over when watching match replays, and content creators and photographers commonly use match replay to take graded screenshots; (3) the lobby is absolutely unaffected, and the colour filters kick in only during gameplay.
- **Location**: n/a (owner statement)
- **Interpretation**: This answers issue #54 (killcam, spectate, replay) at owner-statement level and agrees with E-0148's earlier owner statement and E-0210's code reading that Graphic Style is applied only on the match path. It also agrees with unmerged Arena PR #141's code reading that killcam, DeathCam, spectate and MVP replay keep the BCGS override and profile. It is not a capture: L4 would need matched frames with a known code.
- **Relates to**: Q-6; T-27; T-50; issue #54; E-0148, E-0210

### E-0230: Owner statement: MP, BR and DMZ each keep their own five colour presets, which qualifies E-0227's "shared store" reading
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; recording the owner's chat answers)
- **Level**: L1
- **Status**: open
- **Question**: Q-1
- **Artifact**: owner statement in the Claude Code session chat, 2026-11-26 (no capture)
- **Method**: The owner was asked to run E-0227's in-game toggle check (BR plan 2, `ApplyColorLabToPVP` on, MP plan 0). They answered in chat instead.
- **Observation**: The owner states that the check can't be set up accurately from the in-game menus; that MP and BR colour settings are not shared except through custom (share) codes; that presets do not carry over between modes; and that a player can have up to 15 unique setups, five each for MP, BR and DMZ.
- **Location**: n/a (owner statement)
- **Interpretation**: E-0227 read the five plan profiles as "appearing shared across modes" over one `MP_PlanProfiles{n}` store. The owner's account of the UI says each mode has its own five slots. The two can both hold only if the stored lists are per mode (for example the `MP_PlanProfiles`/`DMZ_PlanProfiles`/bare prefixes of E-0153 and E-0165), so E-0227's "shared" wording should be treated as contested until the panel-to-list mapping is read (T-48; a review of Arena PR #136 found that `ApplyPlanProfile`'s first argument is a 1-based panel id and the plan index is a separate field). The toggle test is dropped from T-50.
- **Relates to**: Q-1; T-48; T-50; E-0153, E-0165, E-0227

### E-0231: `BRColorLabController.ApplyPlanProfile` writes the custom plan profile into slot `ProfileIdx` of a list of the five base-style BCGS and pushes that slot; it does not select a base style by plan number (corrects Arena PR #136's E-0236)
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, `GetTargetProfiles` switch re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.10 `libunity.so`; A-1.9 metadata
- **Method**: `Bin` (`scripts/bcgs_uniforms.py`), Capstone 5.0.7; all functions read are on plain pages. Generic helpers named through `s_Il2CppMetadataRegistration` (`0x0fcc19e0`: methodSpecs, genericMethodTable) and `s_Il2CppCodeRegistration` (`0xfcc1940`: genericMethodPointers).
- **Observation**: `0x8387998` is `List<T>.set_Item` (methodDef 2126, ptr index 235) and `0x83878f4` is `List<T>.get_Item` (ptr index 234); `0xc4b93f4` is a PLT stub reached only after the class-init test (shape match). `GetTargetProfiles` (`0xbbae720`) maps its argument 1→`[+0xa0]`, 2→`[+0xa8]`, 3→`[+0xb0]`, 4→`[+0xb8]`, 5→`[+0xc0]` (Plan1..Plan5Profiles, E-0192), anything else to null. `ApplyCustomColor` (`0xbbae4f0`) stores the plan number at `[+0xd8]`/`[+0xdc]`, loads that plan from PlayerPrefs (`GetOnePlanProfileFromLocal_New`, a fresh `.ctor` plus four `LoadColorKeyFromPrefs`), stores its `ProfileIdx` (share-code field 0) at `[+0xd4]`, then calls `ApplyPlanProfile(plan, profile)` (`0xbbae624`). That: (1) gets `Plan{plan}`; (2) deep-copies the five base-style BCGS (`[+0x98]`) into it; (3) `set_Item([+0xd4], profile)` stores the custom profile by reference; (4) copies the list into `CurProfiles` (`[+0xc8]`); (5) tail-calls `ApplyColorParam` (`0xbbae834`), which pushes `SetOverrideBCGS(CurProfiles.get_Item([+0xd4]))`.
- **Location**: VAs above
- **Interpretation**: The BCGS pushed by a plan is the decoded custom profile; `ProfileIdx` only picks which of the five slots it replaces, and the base styles fill the other four slots (used by other paths such as `OnDynamicItemClick`, E-0192). Arena PR #136's E-0236 ("pushes the same-index Graphic Style BCGS") is refuted on this path. The 1..5 argument is the Custom Color plan slot, not a game mode; modes are kept apart by the PlayerPrefs prefix (`PlanProfiles`/`MP_`/`DMZ_`, E-0153, E-0165), which fits the owner's statement in E-0230, and E-0227's "shared store" wording should be re-checked. Not verified: that the custom ints are absolute rather than deltas on a base style (no base read seen in `0xbbaba30`–`0xbbabf18`, L2 for that part), and the XLua hotfix path at the method's start.
- **Relates to**: Q-1; T-48; E-0153, E-0165, E-0192, E-0216, E-0227, E-0230

### E-0232: The full-screen red effect lerps a copy of the active BCGS towards colour `(1, 0.2, 0.16)` and target brightness and saturation by an intensity `t`, on all four keys, through the normal BCGS uniforms
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, constants re-read in the main session)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so`; A-2 `libunity.so` (E-0204)
- **Method**: Under the owner-authorised last-resort clause for colour-filter functions, E-0211's data-only method: runtime page `0x9a4f000` is stored at file `0x9a5f000` (+0x10000, XOR `0x9E`), the only `il2cpp` page that decodes at `+0xb44` to `ldrb w0,[x0,#0x930]; ret` (`get_IsFullScreenRedEffectEnabled`); its `bl` targets resolve to named methods. Constants read from plain `.rodata`. A-2 read on its plain page `0x59e9000`.
- **Observation**: `CODPostEffectChain.SetFullScreenRedEffect(on, t, bri, sat)` (`0x9a4fb4c`) stores `+0x930 = on`, `+0x934 = clamp01(t)`, `+0x938 = bri`, `+0x93c = sat`, then `ForceUpdate(false)`. `GetFullScreenRedBCGS` (`0x9a4f7a8`) keeps a cached BCGS at `+0x928`, `CopyFrom`s the BCGS that `GetBCGS` chose (profile or `m_OverrideBCGS`), and calls `ApplyFullScreenRedKey` (`0x9a4fc54`) on master `+0x18`, dark `+0x28`, middle `+0x30` and bright `+0x38`. Each key gets `colour = Color.Lerp(colour, (1, 0.2, 0.16, 1), t)`, `brightness = Lerp(brightness, bri, t)`, `saturation = Lerp(saturation, sat, t)`; min/max (`+0x28`/`+0x2c`) are untouched. `0.2f` is `.rodata 0x3be040` (`0x3e4ccccd`) and `0.16f` is `0x3be588` (`0x3e23d70a`), re-read in the main session; R and A are `fmov #1.0`. A-2 builds the same colour (`0.2f` at `0x6aa61c`, `0.16f` at `0x6aad84`) and reads the same `+0x934..+0x93c` fields after `CopyFrom`. The only caller found is `SetPostChain_RedEffect` (`0xb692634`), on state change, with `t`/`bri`/`sat` from its own fields `+0x110..+0x118` (values not read).
- **Location**: VAs above
- **Interpretation**: The red effect is not a separate uniform or a replacement grade: it blends the player's current grade (share code or style) towards a fixed red key by `t`, keeping Range/`keyLerpData`, and reaches Uber through the same `key0`/`key1Delta`/`key2Delta` (E-0216). The source BCGS is never mutated. Because the master key multiplies every band (E-0178), the red pull is applied twice in effect (inference). What triggers it (likely low health) is from naming only, and its `t`/`bri`/`sat` values are unread (L2 for those).
- **Relates to**: Q-2; T-46; E-0171, E-0178, E-0211, E-0216

### E-0233: The scene auto-exposure flag is runtime-only (`SceneSetting +0xac`, no scene serialises it); code turns it on at round reset and after the VTOL, Chopper Gunner and AC130 scorestreaks, and never while CSAE is on; this corrects E-0226's `+0x74` offset
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the `+0xac` read re-checked in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so`; A-1.9 metadata; E-0220 rebuilt Main/Patch1 bundles
- **Method**: Metadata field tables; `Bin` disassembly; the setter's page (`0x9961000`) is relocated (stored at `0x9971000`, +0x10000, XOR `0x9E`) and was read under the owner-authorised last-resort clause with E-0211's method; its getter/setter match the readable LookDev twins instruction for instruction. UnityPy `read_typetree` on the `SceneSetting` MonoBehaviours of all 21 scene bundles that hold one, plus a string search of 5,111 rebuilt bundles.
- **Observation**: `GameEngine.SceneSetting` (TD 23197) holds the private `m_EnableAutoExposureInCurrentScene` at `+0xac` and `m_ClampExposure` at `+0xad`; `+0x74` belongs to `Lookdev.LookDevEnvConfig` (TD 29641), whose methods have no callers (E-0060, E-0084). The game's `SceneSetting.GetExposureScale` (`0x99660c0`) does `ldrb w8,[x8,#0xac]` at `0x99661e4` (re-read in the main session). The field name appears in no rebuilt bundle, and the type trees of the 21 scene `SceneSetting`s (Crash_Final_HQ_New, NukeTown_Final, NukeTown_BO6, FiringRange_BO4_NEW, TrainingGround_NEW, YGX_EventMinigame, BR_NewTrainingLevel and 14 BR_Desert4K_Light variants) end before any exposure field. The setter (`0x9961a20`) stores `value && !chain.IsEffectEnabled(9)` (9 = `AutoExposureComputeShader` by enum order, not read from metadata defaults). Its direct callers pass constants: `StartVTOLController` `0x70b13f0` false, `EndVTOLController` `0x70b1a48` true, `StartChopperGunnerController` `0x70c7a2c` false, `EndChopperGunnerController` `0x70c7fd4` true, `StartAC130Controller` `0x70c8f2c` false, `EndAC130Controller` `0x70c93d4` true, and a level-object `Reset` `0x8657240` true (under a branch at `0x86571a0`, condition unread).
- **Location**: VAs above
- **Interpretation**: There is no per-map table: every scene starts from the constructor default (not found), and the flag is effectively on after a round reset on every map unless GPU auto-exposure (CSAE) is on, which forces it off. So whether CPU auto-exposure runs is decided by the profile's `ExposureSetting.m_UseAutoExposure` (E-0223, E-0226), not by the scene. E-0226's mechanism stands, with the field at `+0xac` in the game class; its `0xb814ed4` accessors are LookDev copies. Open: the constructor default, the `Reset` branch condition, and calls through hotfix/Lua.
- **Relates to**: Q-2; T-44; E-0217, E-0223, E-0226

### E-0234: Hachwa's daytime MP "High vs Low" short (FNfjwdkspfU): Low is 2–9 luma levels brighter outdoors but darker and crushed indoors, and only High shows lamp glow; with the owner's statement, the public tier comparisons are probably same-device
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; frame measurements by a delegated agent)
- **Level**: L1
- **Status**: open
- **Question**: Q-6
- **Artifact**: public YouTube short FNfjwdkspfU (Hachwa), committed by the owner under `evidence/media/hachwa-high-vs-low-FNfjwdkspfU-1080x1920p60/` (commit `6835ce6`); owner statement in chat, 2026-11-26
- **Method**: Joined the chunk in the scratchpad (SHA-256 matched), decoded with ffmpeg (AV1, 1080×1920, 60 fps, 18.85 s). The video stacks `HIGH GRAPHICS` over `LOW GRAPHICS`; the bottom half was registered to the top by correlation on a 500×420 region. Measured Rec.709 luma `Y`, mean linear luma ×255, 10th percentile and Laplacian variance on a 570×540 crop per matched pair. No frames committed.
- **Observation**: Daytime MP, five clips (one looks like Nuketown); the halves come from separate matches (timers 08:44 vs 07:48) with the same HUD layout and weapon skin. High vs Low: 5 s yellow car `Y` 109.6 vs 118.5, linear 46.5 vs 55.5, Laplacian 191 vs 271; 8.2 s grass 91.9 vs 93.5, Laplacian 410 vs 328; 12 s interior 40.4 vs 29.8, p10 10.4 vs 0.2, and a lamp crop 45.0 vs 25.4 with visible light cones only on High; 16.5 s courtyard 104.2 vs 106.9. No device, FPS counter or settings screen is shown, and no share code. The owner states that public Low vs Max comparison videos are usually recorded on the same device. From the existing entries: E-0202 names a Samsung Galaxy S25 Ultra; E-0197 (same creator as this video) says "My device doesn't support max"; E-0196, E-0198 and E-0199 name no device.
- **Location**: frame times above
- **Interpretation**: Like E-0196 to E-0199, the higher tier is not uniformly brighter: outdoors Low is slightly brighter, while indoors High keeps lamp bloom and lifted shadows that Low lacks, consistent with bloom being off on the one-pass path (E-0102) and with bloom feeding the grade (E-0071). Sharpness is mixed and can't be separated from misregistration and the encode. The owner's statement and the matching HUD/skin make one device likely for this and the earlier public comparisons, so their "not same-device" caveat weakens to "probably same device, unconfirmed per video" (E-0202's device is stated). A locked same-spot owner capture is still the stronger test, now optional.
- **Relates to**: Q-6; T-19; E-0071, E-0102, E-0196, E-0197, E-0198, E-0199, E-0202

### E-0235: The 8-bit `TonemappingRT` path is used only when an upscaler is on (SGSR at render scale below 1, or QNSS); otherwise Uber writes to `CameraTarget` directly
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; trace by a delegated agent, the gate re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.10 `libunity.so`
- **Method**: `Bin` (`scripts/bcgs_uniforms.py`), Capstone 5.0.7; every page read was plain. Field names from E-0169 and the metadata method map (E-0043).
- **Observation**: `UpdateEffectRT` (`0x9a1b9d0`) creates `TonemappingRT` (ARGB32, render size `[+0x188]`×`[+0x18c]`) only if `([+0x1a8] & [+0x1b0]) & 0x40800000` is non-zero (`0x9a1c628`–`0x9a1c640`, re-read in the main session). `+0x1a8` is `mEffectFlag`, `+0x1b0` a support mask from `InitializeSupport` (`0x9a106e0`). `UpdateFlag` (`0x9a1e638`) sets bit 23 from `m_UseSGSR && !m_UseQNSS` (`+0x71e`, `+0x730`; `0x9a1e994`–`0x9a1e9b8`) and bit 30 from `m_UseQNSS` (`0x9a1e9e8`–`0x9a1e9f8`). `m_UseSGSR` is set by `CheckSupportSGSR` (`0x9a116e8`) only when `IsEnableSuperResolution()` is true and `GetSuperResolutionScale()` < 1.0; `m_UseQNSS` by `set_UseQNSS` (`0x9a4a89c`) from plugin and device callers.
- **Location**: VAs above
- **Interpretation**: E-0215's `TonemappingRT` branch is the upscaler path. Without SGSR or QNSS, Uber renders straight to the 8-bit UNORM backbuffer (E-0224). With one, the gamma-encoded output takes one extra 8-bit sRGB store and decode (net identity plus a second quantisation, possible slight banding) and is filtered at render resolution before upscaling; SGSR also sharpens (E-0169). The grade maths is unchanged (inference for the precision effects, L1). Not read: whether the quality tier feeds `IsEnableSuperResolution`, the support-mask helper `0x9a163b4`, and the global gate at `0x1083c010`.
- **Relates to**: Q-6; T-45; E-0169, E-0215, E-0224

### E-0236: No colour-path maths differs between A-1 and A-2 in the shaders whose bytes differ; the "DeACES 1PWeapon" shader is an NGUI UI shader that pre-divides by gamma and exposure, identical in both builds
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; comparison by a delegated agent, the DeACES colour step re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: E-0220 rebuilt Main bundles (A-1 and A-2), shader bundle `CAB-868ac26f…`
- **Method**: Carved the shader bundle from both rebuilt file sets, listed Shader objects (class 48), zstd-decompressed every SZSK container, keyed programs by container and sorted keyword set, and compared GLSL text. Work stayed in the scratchpad; no shader text is committed.
- **Observation**: Keyword sets are identical in every shader. Most byte differences are keyword order inside program blobs, header and length bytes, or slots stripped in one build. GLSL text changes in only three shaders: a hair shadow-caster family (22 programs, compiler-level register and constant reordering, no uniform added or removed), `ALPHATESTSHADOWCASTERSEPARATE` (10 slots swap content between builds; 8 of the 10 texts appear in another slot of the other build, 2 unmatched and unchecked), and `Transparent/Diffuse` (a sign moved between two lines, algebraically identical). `Unlit/Transparent Colored DeACES 1PWeapon` (12,316 bytes in each build) has byte-identical programs once keyword order is normalised; its fragment shader is an NGUI atlas/font/soft-mask shader that ends with
- **Excerpt**:
```
u_xlat16_1.xyz = u_xlat16_1.xyz * vec3(2.20000005, 2.20000005, 2.20000005);
u_xlat16_16 = _CameraExposure * 1.20000005;
```
- **Location**: shader `Unlit/Transparent Colored DeACES 1PWeapon` (A-1 path id 1695, A-2 1697)
- **Interpretation**: The two region builds do not differ on the displayed colour path, consistent with E-0206 and E-0223. The DeACES shader is not an inverse ACES curve: in its log2/exp2 form it raises the colour to the power 2.2 and divides by `_CameraExposure × 1.2`, so UI drawn in the scene near the first-person weapon enters the HDR buffer pre-linearised and pre-divided and comes out of Uber close to its authored colour, while still taking the ACES curve and the Graphic Style grade (L1 for that role; material and caller not traced). Open: the two unmatched shadow-caster texts.
- **Relates to**: Q-2; T-49; E-0206, E-0220, E-0223

### E-0237: In-match profile zones are BR-only distance blends: `PostProcessTransitionVolume`s in 28 BR Desert4K scenes blend into the Zombie or CodmKG profile over the outer 30% of their radius; they have no duration field
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; census by a delegated agent, `CountShowRange` re-read in the main session)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: E-0220 rebuilt A-1 Main bundles; A-1.10 `libunity.so`
- **Method**: UnityPy type-tree read of every `PostProcessTransitionVolume` in the rebuilt A-1 files (class name found in 28 scene bundles out of 18,951 files); profile path IDs from a manual parse of the style bundle's container, checked against E-0221's IDs; `Bin` disassembly.
- **Observation**: Each volume serialises `use2DTransition = 1`, `transitionRadiusPercent = 0.3`, a `transitionCurve` and a `profile`, and no duration. The curve is the same everywhere: keys (0, 0, in 0, out 1) and (1, 1, in 1, out 0), clamped, which as a Hermite curve is `t + t² − t³` (computed from the keys). BR_Desert4K_LD and its 26 mode variants hold four volumes each, pointing at `Zombie_Post-EffectProfile`; BR_Desert4K_Light_CodmKG holds one, pointing at `BR_isolated_CodmKG_Post-EffectProfile`. No MP or DMZ scene has a transition volume, and `PostProcessSwitchVolume`, `BrGraphicStyleArea` and `StarLerpPostEffectSwitch` appear in no bundle data. In code, `CheckInPostProcessTransitionVolume` (`0x95bbd5c`) compares the squared distance to the volume centre with its radius, and `CountShowRange` (`0xc0ac224`) returns `1 − d/r` inside its range (`fsqrt`/`fdiv`/`fsub` at `0xc0ac2ec`–`0xc0ac2f8`, re-read in the main session), which `UpdatePostProcessParams` (`0xc0ac480`) feeds into `BCGSColorGradingSetting.Lerp` (`0x99837d4`). A separate time-based blender (`0x9904c00`) advances `t += deltaTime / [cfg+0x14]`, clamped and linear, but no serialised config for it was found.
- **Location**: VAs above; scene bundles named above
- **Interpretation**: The easing E-0219 found is spatial, not timed: walking into a BR zone blends the grade into the zone's profile across the outer 30% of the radius with an ease-out curve. Built-in style switches and share-code applies stay instant (E-0219). Not yet tied together: `CountShowRange`'s owner class and where `transitionCurve`/`transitionRadiusPercent` are read (L1 for that link), the volume radii, and the owner and config of the time-based blender.
- **Relates to**: Q-6; T-47; E-0219, E-0221

### E-0238: `2f ba e8 3e` occurs exactly once in A-1.2 (`.rodata` `0x3bdd38`); 25 instruction sites read it (24 in `.text`, 1 in `il2cpp`), no wider or misaligned access overlaps the four bytes, and the 25 sites sit in 14 FDE-homed functions
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #124, where it was E-0230, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`, SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`), inner file `lib/arm64-v8a/libunity.so` (274,610,392 bytes, SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`, as E-0166)
- **Method**: byte census (`2f ba e8 3e`) over the raw 274,610,392-byte file; `scripts/find_rodata_refs.py --selftest`, then `python3 scripts/find_rodata_refs.py workspace/a1_2/lib/arm64-v8a/libunity.so 0x3bdd38` (ADRP/ADR/MOVZ/MOVK/literal-slot scan, Capstone 5.0.7, E-0061's XOR rule applied to `il2cpp` only); a register-accurate ADRP tracker (write-popping consumer scan, `ARM64_OP_MEM` effective addresses, IL2CPP pages XOR-decoded) over every ADRP in both executable sections targeting `0x3ba000–0x3bd000`; function homes from `readelf --debug-dump=frames` (656,950 FDEs, regex on `pc=a..b`); `il2cpp` pages XOR `0x9E` per E-0061/E-0091.
- **Observation**: `2f ba e8 3e` occurs exactly once (VA equals file offset). Exactly 25 executed memory instructions read the range `[0x3bdd38, 0x3bdd3c)`: 24 `.text` `ldr sN/s9/s0, [x8/x9, #0xd38]` (page `0x3bd000`) and 1 `il2cpp` `ldr s1, [x8, #0xd38]` at `0xda35de0`. A page-granular ADRP pass overcounts (it assigns stale pages after redefinitions); with register write-popping, nothing wider or byte-wide overlaps the constant: `0x8266cd4` (`ldr x8, [x8, #0xc68]`) dereferences a pointer stored at `0x10437c68` — the following `ldurh`/`ldr` at `[x8]` read that object, not `0x3bdd38` — and `0xa673b00` (`ldr x0, [x8, #0xd38]`) follows a second `adrp x8, #0x10435000`, so its effective address is `0x10435d38`; the `ldrb [xN, #0xd3a/0xd3b]` hits in the `0x5099xxx` windows dereference pointers loaded from `0x1083c000+0x18` (globals), not the constant. No MOVZ/MOVK encodes `0xdd38` as an address half; all 17 `imm16 == 0xdd38` hits are compared against or materialise il2cpp metadata tokens (`bl #0x446695c` / `token cmp`), not the float. The 25 consumers map to 14 FDE-homed functions: `[0x3244870,0x3244d2c)` ×4, `[0x3244d2c,0x3245220)` ×3, `[0x326578c,0x32660fc)` ×1, `[0x3277634,0x327818c)` ×1, `[0x32b21ec,0x32b24cc)` ×2, `[0x33569e8,0x3356ba4)` ×1, `[0x3356ba4,0x3356d60)` ×1, `[0x34e0c78,0x34e11f0)` ×2, `[0x34e43d0,0x34e4654)` ×3, `[0x34e4654,0x34e4838)` ×3, `[0x34e4a50,0x34e4b68)` ×1, `[0x34e4b68,0x34e4c04)` ×1, `[0x3bbe88c,0x3bbe904)` ×1 and `[0xda35cf8,0xda35e28)` (the il2cpp one) ×1. Bytes at the neighbours: `0x3bdd30` = `0.116`, `0x3bdd34` = `257.0`, `0x3bdd3c` = `0.475`, `0x3bdd40` = `-0.6`; `0x3ee8b439` (`0.4545f`) and float64 `1/2.2` occur nowhere.
- **Location**: `.rodata` `0x3bdd38`; consumers `0x3244aa4`, `0x3244b14`, `0x3244b8c`, `0x3244bfc`, `0x32450a4`, `0x3245114`, `0x3245188`, `0x3266068`, `0x3277ec8`, `0x32b2340`, `0x32b23b8`, `0x3356b30`, `0x3356cec`, `0x34e0ce8`, `0x34e0e58`, `0x34e4520`, `0x34e45ac`, `0x34e4638`, `0x34e4708`, `0x34e4788`, `0x34e480c`, `0x34e4b5c`, `0x34e4bfc`, `0x3bbe8fc`; il2cpp `0xda35de0`.
- **Interpretation**: a census, not a behaviour claim — what the 25 sites do is E-0239/E-0240/E-0241. `refs.txt` page-granular ADRP counts (938 `.text` / 3017 il2cpp) and the MOVZ/MOVK hits recorded there were superseded by the register-accurate scan above. Nothing here touches encryption beyond E-0061's already-published page rule.
- **Relates to**: H-3; E-0008, E-0061, E-0166, E-0203 (PR #109, unmerged), Arena PR #120's E-0229 (not ported) (PR #120, unmerged); Q-2; T-20c

### E-0239: The `il2cpp` reader `0xda35de0` is the `value > 1` arm of `ColorUtilities.LinearToGammaSpaceFloat` (method row 162448), which tail-branches to the `0xc4ba5a0` thunk (`br x16`) resolving to `powf` (`0x4015a44`) with exponent `1/2.2`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #124, where it was E-0231, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`, SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`), inner file `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.1 `global-metadata.dat` (v23, method/typedef tables) for names and rows
- **Method**: `scripts/assemble_apk.sh` (hash-checked); `tools/coi/elf_meta.py` (42-byte method rows, E-0043) `methods --va 0xda35c2c --window 0x30`, `methods --va 0xda35cf8 --window 0x10`, and `names GetMpbColor` / `names LateUpdate`; Capstone 5.0.7 disassembly (`il2cpp` pages XOR `0x9E` per E-0061); typedef rows read at 80 B stride directly from `global-metadata.dat`; FDE homes from `readelf --debug-dump=frames`; direct-`bl` callers from a full-section Capstone branch scan; tail-`b` and address-take scans (ADRP+ADD, write-popping) for indirect reachability. Second view: independent disassembly of all 14 home functions plus the `.dynsym` read via `readelf -W --dyn-syms` (`0x4015a44` = `powf` / `__powf_finite`, 752 B; `0x4018294` = `logf` / `__logf_finite`).
- **Observation**: Row 162447 `LinearToGammaSpace` (`0xda35c2c`, methodIndex 109557, token `0x210fc`) and row 162448 `LinearToGammaSpaceFloat` (`0xda35cf8`, methodIndex 109558, token `0x210fd`) sit inside the method block of typedef row 19652, `ColorUtilities` (global namespace): typedef field 9 of row 19652 reads `0x27a83` = 162435 and `methodIndex` runs consecutively from row 162435 (109545) through 162448 (109558), so the whole 109545…109558 block belongs to that type. `LinearToGammaSpaceFloat` decodes as: one-time token-`0xd8ae` init guard (`0da35d0c` `tbnz` … `bl #0xc4ba624`, flag at `0x1061ae8e`); a quality gate (`[0x1083c000+0x10] >= 0xdd7c`, `0xda35d2c`, diverting to `0xda35df0`); `x <= 0` returns `0` (`movi d0, #0` at `0xda35d34`, `b.ls` at `0xda35d3c`); `x <= 0.0031308` (`0x3be264`) returns `12.92·x` (`0x3be848`, `0xda35da0`); `0.0031308 < x < 1.0` returns `fmadd(pow(x, 1/2.4), 1.055, -0.055)` via `bl #0xc4ba5a0` with exponent at `0x3bddf8` (`0.4166667f`) and coefficients `0x3be6e0` (`1.055f`), `0x3bda68` (`-0.055f`); `x == 1.0` returns exactly `1.0` (`fmov s0,#1.0` at `0xda35d50`, `b.eq` at `0xda35db8`); `x > 1.0` loads the constant at `0xda35de0` and tail-branches; the final `x >= 1.0`-arm math is identical in shape in every engine clone in E-0240. `LinearToGammaSpace` calls `LinearToGammaSpaceFloat` three times (`0xda35c5c`/`0xda35c68`/`0xda35c74`, the r/g/b lanes).
- **Location**: `il2cpp` `0xda35cf8`–`0xda35e28`, `0xda35de0`–`0xda35dec`; `.rodata` `0x3bdd38`; `elf_meta.py methods`; typedef row 19652 (`ColorUtilities`, `''`)
- **Excerpt**:
  ```
  0da35dd8  adrp  x8, #0x3bd000
  0da35de0  ldr   s1, [x8, #0xd38]    // 0x3bdd38 = 1/2.2f
  0da35de4  fmov  s0, s8
  0da35de8  ldr   d8, [sp], #0x20
  0da35dec  b     #0xc4ba5a0          // thunk
  0c4ba5a0  adrp  x16, #0x4015000
  0c4ba5a4  add   x16, x16, #0xa44
  0c4ba5a8  br    x16                 // 0x4015a44 = powf (dynsym __powf_finite)
  ```
- **Interpretation**: the managed `1/2.2` is the over-range (`value > 1`) arm of Unity's stock sRGB encode, used to convert colours on the CPU, not an encode exponent on the BCGS/Uber grade path — the grade's `pow(1/2.2)` lives in the Uber fragment shader (E-0051), and nothing in `SetACESParam`, `SetBCGSParam` or `CalculateShaderUniformData` loads `0x3bdd38` (disjoint address ranges; none of the four `SetACESParam` copies E-0166 cites (`0x99631ec`, `0x9966c68`, `0xb8146fc`, `0xb815454`) nor `0x9983504` / `0x998320c` is a consumer). Callers of `LinearToGammaSpace` (direct `bl #0xda35c2c`): `0xb767854` inside `LateUpdate` (row 172376, VA `0xb767754`, methodIndex 453966 `.ctor`/`Start`/`LateUpdate`/`OnDestroy` run at rows 172374–172377, typedef field 9 `0x2a156`=172374 of typedef row 20535, `TestGetAnimationColor`) and `0xbfcbf24` inside `GetMpbColor` (row 172357, VA `0xbfcbeb0`, typedef field 9 `0x2a145`=172357 of typedef row 20533, `MpbUtility`). Both callers stash `s0..s3` to an object and continue — a CPU-side colour conversion for a material-property/animation-colour value, not a uniform write. The two callers store into `[x19+0x38..0x58]` / pass through `mov x1, xzr`; owning classes read from metadata as named. Limits: direct-`bl` and tail-`b` scans only — virtual/delegate dispatch would be missed (no delegate tables were followed); type attribution rests on the typedef field-9 = first-method-row rule, which holds on all three typedefs checked (19652, 20533, 20535). This confirms and extends E-0203 (PR #109, unmerged) with instruction-level branch arms, class attribution and the `x == 1.0` early return; Arena PR #120's E-0229 (not ported) (PR #120, unmerged) is an unrelated constant.
- **Relates to**: H-3; E-0008, E-0033, E-0034, E-0043, E-0048, E-0051, E-0061, E-0166, E-0203 (PR #109, unmerged); Q-2; T-20c

### E-0240: All 25 readers of `0x3bdd38` funnel into `powf` (`0x4015a44`); the 13 native consumers are copies of the stock sRGB piecewise encode (same five-constant cluster) with different epilogues
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #124, where it was E-0232, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`, SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`), inner file `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Capstone 5.0.7 disassembly of every consumer home (FDE ranges from `readelf --debug-dump=frames`); full-window branch scan from each consumer (`bl`/`b` to `0x4015a44` or `0xc4ba5a0`); a per-home register-accurate scan for ADRP+ADD/load effective addresses equal to the five encode constants (`0x3be264`, `0x3be848`, `0x3bddf8`, `0x3be6e0`, `0x3bda68`); `readelf -W --dyn-syms` for the `powf`/`logf`/`pow` identities.
- **Observation**: Each of the 25 consumer sites reaches `powf` within its function: 20 `.text` sites do `bl #0x4015a44` (e.g. `0x3244aa4`→`0x3244aa8`; `0x34e0ce8`→`0x34e0d34`; `0x3356b30`→`0x3356b34`); 3 `.text` sites tail-branch (`0x34e4b5c`→`0x34e4b64` `b`, `0x34e4bfc`→`0x34e4c00` `b`, `0x3bbe8fc`→`0x3bbe900` `b`); `il2cpp` `0xda35de0` tail-branches to `0xc4ba5a0` (E-0239). The one `.text` site that does not branch to `powf` inline is `0x34e0e58` (`ldr s0, [sp, #0xc]` spill for the reused exponent), whose home `[0x34e0c78, 0x34e11f0)` contains 8 `bl #0x4015a44` sites and a stack-slot reload of `[sp, #0xc]` before three of them (`0x34e0ef0`, `0x34e0f4c`, `0x34e0fac`); `0x34e0c78` is a four-lane encode that allocates a `0x30`-byte node per output (`mov w0,#0x30; bl #0x3141730`) and links it into a list. Every native home references the full encode-constant cluster (ADRP+load effective addresses, counts per SIMD group): `0.0031308`(`0x3be264`)×1–4, `12.92`(`0x3be848`)×1–10, `1/2.4`(`0x3bddf8`)×2–8, `1.055`(`0x3be6e0`)×4–16, `-0.055`(`0x3bda68`)×3–12, `1/2.2`(`0x3bdd38`)×1–12 — in all 13 native functions. Sibling quantizers `[0x33569e8,0x3356ba4)` and `[0x3356ba4,0x3356d60)` add `logf` (`bl #0x4018294` at `0x3356a68`) and end in `fmul` by `0x3bec40` (`65535.0f`, u16, `strh`) / `0x437f0000` (`255.0f`, u8, `strb`) with `+0.5` bias, `fcsel` (s<0 → s−1.0000001f) and `fcvtzs`; `[0x34e0c78,…)` stores four encoded lanes (`s11`..`s14`) into a heap node. `0x4015a44` = `powf`, `0x4018294` = `logf` (`readelf --dyn-syms`).
- **Location**: homes `[0x3244870,0x3244d2c)`, `[0x3244d2c,0x3245220)`, `[0x326578c,0x32660fc)`, `[0x3277634,0x327818c)`, `[0x32b21ec,0x32b24cc)`, `[0x33569e8,0x3356ba4)`, `[0x3356ba4,0x3356d60)`, `[0x34e0c78,0x34e11f0)`, `[0x34e43d0,0x34e4654)`, `[0x34e4654,0x34e4838)`, `[0x34e4a50,0x34e4b68)`, `[0x34e4b68,0x34e4c04)`, `[0x3bbe88c,0x3bbe904)`; il2cpp `0xda35cf8`.
- **Excerpt**:
  ```
  033bbe8f8  adrp  x8, #0x3bd000
  033bbe8fc  ldr   s1, [x8, #0xd38]   // 1/2.2f
  033bbe900  b     #0x4015a44         // tail -> powf
  03356b30  adrp  x8, #0x3bd000
  03356b34  bl    #0x4015a44          // == powf
  034e0e58  ldr   s0, [x9, #0xd38]    // spilled: str s0,[sp,#0xc]
  034e0eec  ldr   s1, [sp, #0xc]
  034e0ef0  bl    #0x4015a44
  ```
- **Interpretation**: there is no non-`powf` use of `1/2.2` anywhere in A-1.2's executable sections; wherever the constant is read, it is the exponent of the encode's over-range arm. The 13 native functions are copies of the managed piecewise encode with different unroll widths and epilogues (the u16/u8 pair additionally scales/biases/quantises its output; the `0x34e0c78` family encodes four lanes into a linked node). They are engine-internal native code with no metadata rows (not managed methods); their callers and indirect reachability are E-0241. The two quantizers and the 4-lane encoder are the ones that could plausibly feed a colour-format conversion off the managed path, but their role in the render pipeline is **not** verified here; none of the 25 sites lies inside the BCGS/ACES setter or key-lerp bodies (disjoint ranges from E-0166's setters and `0x9983504`/`0x998320c`). Second view: independent dynsym resolution, instruction-level disassembly of all 14 homes, and the R-AARCH64_RELATIVE-free constant-cluster census. Nothing here touches encryption beyond E-0061's published page rule.
- **Relates to**: H-3; E-0008, E-0033, E-0034, E-0048, E-0051, E-0166, E-0238, E-0239; Q-2; T-20c

### E-0241: The five consumer homes with no direct-branch callers are reached indirectly — address-taken into a registration pair (`0x33569e8`, `0x3356ba4`), an `adrp`/`add`/`ret` stub table (`0x3bbe88c`), and tail-branched (`0x34e0c78`, `0x34e4b68`); the rest have direct callers
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #124, where it was E-0233, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 (`split_config.arm64_v8a.apk`, SHA-256 `121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef`), inner file `lib/arm64-v8a/libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: full-section scans for direct branches to the 13 native homes (`b`/`bl` with Capstone 5.0.7 over `.text` and XOR-decoded `il2cpp`); ADRP+ADD address-take scan (write-popping) over both sections for the home VAs; `.eh_frame` FDE homes (`readelf --debug-dump=frames`, 656,950 ranges); raw 8-byte slot census in `.rodata`, `.gcc_except_table`, `.eh_frame_hdr`, `.data.rel.ro` and `.data` for every home VA; LIEF 1.0.0 walk of all 1,743,723 `R_AARCH64_RELATIVE` addends for the home VAs.
- **Observation**: Direct-branch scan results per home (callers): `0x3244870` ← `bl` from `0x323f328`, `[0x32447ec,0x3244864)` (i.e. `0x3244850`), `0x3283cc4`, `0x3283ce0` (list-dispatch loop at `0x3283c84`), tail-`b` from `0x3257608`; `0x3244d2c` ← tail-`b` from `0x323f338`, `0x3244860`, `0x32454c8`, `bl` from `0x3283ccc`; `0x326578c` ← `bl` `0x3245f5c`; `0x3277634` ← `bl` `0x32544b8`; `0x32b21ec` ← `bl` `0x32b1ea4`; `0x34e43d0` ← `bl` `0x3bc6ddc`, `0x3bc6e24`, `0x33d2a7c`; `0x34e4654` ← `bl` `0x33d2868`, `0x33d2bc8`; `0x34e4a50` ← `bl` `0x3bc6d98`, tail-`b` from `0x33d2a70`, `0x3bc6d68`. No direct `bl` or `b` targets: `0x33569e8`, `0x3356ba4`, `0x3bbe88c` are **address-taken** instead: `0x33569e8` ← `0x335645c` (`adrp x8,#0x3356000; add x8,x8,#0x9e8`) and `0x3356ba4` ← `0x3356428` (`add x8,x8,#0xba4`) — the same function region selects one of the two by a flag byte (`ldrb w8,[x0,#0x3b5]`, `cbnz` at `0x3356420`) and passes it as data (`str x8,[sp,#0x28]`, then `bl #0x3356764` or `bl #0x33564cc`); `0x3bbe88c` ← `0x3bbf298`, a stub in a contiguous table of `adrp x0,#0x3bbe000; add x0,x0,#imm; ret` triples returning code addresses (`0x3bbe7c4`, `0x3bbe7d4`, `0x3bbe7e8`, `0x3bbe828`, `0x3bbe88c`, `0x3bbe904`, …). `0x34e0c78` ← tail-`b` from `0x34e1954`; `0x34e4b68` ← tail-`b` from `0x33d2858`. The unmanaged `.text` shims `0x3bc6d74` / `0x3bc6db4` / `0x3bc6dfc` (`bl #0x315779c` lookup; fail → `bl #0x36bb98c`) call `0x34e4a50` / `0x34e43d0` and return int / a 16-byte `s0–s3` respectively.
- **Location**: registration site `0x3356420`–`0x3356484`; stub table `0x3bbf288`–`0x3bbf29c`; homes as in E-0240; tail-`b` sources `0x34e1954`, `0x33d2858`; zero matching 8-byte slots and zero matching `R_AARCH64_RELATIVE` addends for the 13 native homes (the two `il2cpp` methods each have exactly their `methodPointers` slot, e.g. `methodIndex` 109557/109558 at VA `0xf4c9848 + 8·methodIndex`, E-0043).
- **Excerpt**:
  ```
  03356420  cbnz  w8, #0x3356458        // flag: ldrb w8,[x0,#0x3b5]
  03356428  adrp  x8, #0x3356000
  0335642c  add   x8, x8, #0xba4        // &0x3356ba4
  0335644c  str   x8, [sp, #0x28]
  03356450  bl    #0x33564cc
  03356458  adrp  x8, #0x3356000
  0335645c  add   x8, x8, #0x9e8        // &0x33569e8
  03356480  str   x8, [sp, #0x28]
  03356484  bl    #0x3356764
  ```
- **Interpretation**: five consumers are indirect-only (the first three as function-pointer data, the last two as tail branches), so any caller count that stops at `bl` undercounts by construction; the sibling quantizers are chosen by a flag byte at registration time — consistent with a quality/format switch registered once, not called per frame. The stub table's own role (interface vtable getter? registration thunk array?) is unverified, and neither registrant (`0x33564cc`, `0x3356764`) nor the stub table's owner was identified — that is the open end of the caller graph. It does not change the powf/`1/2.2` conclusion (E-0240), and it does not attribute any of these clones to the BCGS grade path. The slot and relocation census bounds the negative claim: the 13 native homes are not installed in any raw pointer slot this scan can see (`.rodata`/`.gcc_except_table`/`.eh_frame_hdr`/`.data.rel.ro`/`.data`) and not in any `R_AARCH64_RELATIVE` relocation, so an undiscovered dispatch path would have to hide behind encoded (sLEB128/PC-relative) or synthetic pointers, which this scan does not decode. All scans cover only direct code references and raw data slots; they do not follow encoded unwind data.
- **Relates to**: H-3; E-0166, E-0238, E-0239, E-0240; Q-2; T-20c

### E-0242: `ClampMatchOBAndFreeViewExposure` clamps CPU camera exposure to hardcoded `[0.5, 3.0]` only when `SceneSetting.m_ClampExposure` (`+0xad`) is true
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #141, where it was E-0229, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked against A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`) and A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: Rebuilt A-1 and A-2 code splits with `scripts/assemble_apk.sh` and `scripts/assemble_apk_a2.sh` (no `--packs`). Parsed v23 metadata via `tools/coi/elf_meta.py` and `scripts/bcgs_uniforms.py` (`lief` 1.0.0, `capstone` 5.0.9 on Python 3.11.2), resolved field offsets from `s_Il2CppMetadataRegistration` (`0x0fcc19e0` -> `fieldOffsets` `0x101373b0`), and disassembled `GameEngine.SceneSetting` and `Lookdev.LookDevEnvConfig` methods on plain/E-0061 pages. Under the owner-authorised last-resort clause (same method as E-0211), located A-1 relocated page `0x09961000` stored at `0x09971000` (`+0x10000`, XOR `0x9E`) to read `SceneSetting..ctor`, `Awake`, `get_ClampExposure` and `set_ClampExposure`. Cross-checked on A-2 plain pages (`0x1`–`0xc`, pointer base `0xe182d68` per E-0204).
- **Observation**: In A-1, `GameEngine.SceneSetting` (`TD[23197]`) holds static fields `ClampOBExposure_Min` (`+0x20`) and `ClampOBExposure_Max` (`+0x24`) and instance `bool m_ClampExposure` (`+0xad`). `SceneSetting..cctor` (`0x09966d74`) stores IEEE-754 `0x3f000000` (`0.5f`) to `[static+0x20]` (`0x09966ea8`) and `0x40400000` (`3.0f`) to `[static+0x24]` (`0x09966eb4`); scanning all 226 functions in `il2cpp` referencing `SceneSetting` TypeInfo (`0x10445d00`) finds no other writer of `[static+0x20/+0x24]`. `SceneSetting.ClampMatchOBAndFreeViewExposure` (`0x09966580`) loads `[static+0x20]` and `[static+0x24]` and tail-calls `UnityEngine.Mathf.Clamp(val, 0.5f, 3.0f)` (`0x0aa9a894`). `SceneSetting.CalcExposureParam` (`0x09966674`) computes `GetExposureScale(...)`, then checks `m_Instance != null` and `ldrb w8, [x0, #0xad]` (`0x09966998`): if non-zero it calls `ClampMatchOBAndFreeViewExposure`, and always applies the `0.1f` floor (`max(val, 0.1f)`). On relocated page `0x09961000` (stored at `+0x10000`), `get_ClampExposure` (`0x09961b20`) is `ldrb w0, [x0, #0xad]; ret` and `set_ClampExposure` (`0x09961b28`) is `strb w1, [x0, #0xad]; ret`; neither `SceneSetting..ctor` (`0x09961834`) nor `Awake` (`0x09961b30`) writes `+0xad`. `Lookdev.LookDevEnvConfig` (`TD[29641]`) carries an identical copy (`+0x10 = 0.5f`, `+0x14 = 3.0f`, `+0x75 = m_ClampExposure`; `set_ClampExposure` `0x0b8135a4` has 0 callers). On A-2 plain pages, `SceneSetting.get/set_ClampExposure` (`0x08b79c18`/`0x08b79c20`) access the same `+0xad`, and `LookDevEnvConfig..cctor` (`0x0aa142b4`) stores the same `0x3f000000` (`0.5f`) and `0x40400000` (`3.0f`) into `ClampMatchOBAndFreeViewExposure` (`0x0aa13b14`).
- **Location**: A-1.10 `SceneSetting.ClampMatchOBAndFreeViewExposure` `0x09966580`, `CalcExposureParam` `0x09966674`, `.cctor` `0x09966d74`, `get/set_ClampExposure` `0x09961b20`/`0x09961b28`; A-2.7 `0x08b79c18`, `0x08b79c20`, `0x0aa13b14`, `0x0aa142b4`
- **Excerpt**:
```
09966998  ldrb w8, [x0, #0xad]      ; SceneSetting.m_ClampExposure
0996699c  cbz  w8, #0x9966920       ; skip clamp if false -> max(val, 0.1f)
099669a0  mov  x0, xzr
099669a4  fmov s0, s8
099669a8  mov  x1, xzr
099669ac  bl   #0x9966580           ; ClampMatchOBAndFreeViewExposure -> Mathf.Clamp(v, 0.5f, 3.0f)
```
- **Interpretation**: Outside the gated clamp state (`m_ClampExposure == false`), `ClampMatchOBAndFreeViewExposure` is a no-op and CPU exposure only obeys the `0.1f` lower floor from E-0187. When `m_ClampExposure == true`, computed CPU exposure is bounded to `[0.5, 3.0]`, which can shift final scene brightness relative to live play on maps/moments whose unclamped CPU exposure falls outside `[0.5, 3.0]`.
- **Relates to**: H-7; Q-2, Q-6; E-0059, E-0187, E-0243; issue #133, issue #54

### E-0243: `SceneSetting.set_ClampExposure` is toggled exclusively on `ESpectatingMode.FreeView` (`0`) entry and exit, never during 1P/3P spectating, killcam, or MVP replay
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #141, where it was E-0230, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked against A-2.6 (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`) and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: Scanned every `bl`/`b` word across A-1.10's entire `il2cpp` section (with E-0061 XOR decoded and checking `±16×0x10000` shifted targets to include relocated pages) for callers of `SceneSetting.set_ClampExposure` (`0x09961b28`), `PlayerCamera.EnterFreeViewSpectating` (`0x0708b0f8`), `LevelFreeViewSpectating` (`0x0708b8a8`), `PlayerController.OnFreeViewSpectatingStart` (`0x070cdc48`), `OnFreeViewSpectatingEnd` (`0x070cdee4`), and `SafeSpectInfo.IsMatchOBAndFreeView` (`0x0713c134`). Read `GameEngine.ESpectatingMode` (`TD[21168]`) enum values from `fieldDefaultValues` and disassembled the caller chain in Capstone 5.0.9. Repeated plain-page caller scan and disassembly on A-2.7.
- **Observation**: In A-1.10, `SceneSetting.set_ClampExposure` (`0x09961b28`) has exactly two callers in the entire `il2cpp` section: `GameEngine.PlayerCamera.EnterFreeViewSpectating` (`0x0708b68c`, passing `w1 = 1`) and `GameEngine.PlayerCamera.LevelFreeViewSpectating` (`0x0708bbcc`, passing `w1 = 0`). Each of those has exactly one caller: `GameEngine.PlayerController.OnFreeViewSpectatingStart` (`0x070cdcb0`) and `OnFreeViewSpectatingEnd` (`0x070ce038`), which in turn have one caller each: `GameEngine.PlayerController.SetCurrentSpectatingMode` (`0x070cbe24`). `GameEngine.ESpectatingMode` (`TD[21168]`) defines `FreeView = 0`, `ThirdPerson = 1`, `FirstPerson = 2`. `SetCurrentSpectatingMode` loads `prevMode = [this+0x684]`, stores `newMode` to `[this+0x684]`, calls `OnFreeViewSpectatingStart` iff `newMode == 0` (`cbnz w20`), and calls `OnFreeViewSpectatingEnd` iff `prevMode == 0` (`cbnz w21`). `SetCurrentSpectatingMode`'s `ChangeCameraCCTEnable` (`0x070ce0dc`) toggles `PlayerCamera.SetCharacterControllerEnable`, not colour temperature. `SafeSpectInfo.IsMatchOBAndFreeView` (`0x0713c134`) is not called by `SceneSetting` or `CODPostEffectChain`. On A-2.7 plain pages, `SceneSetting.set_ClampExposure` (`0x08b79c20`) has the exact same two callers (`PlayerCamera.EnterFreeViewSpectating` `0x066a7a34`, `w1 = 1`; `LevelFreeViewSpectating` `0x066a7eac`, `w1 = 0`), and `PlayerController.SetCurrentSpectatingMode` (`0x066d76b8`) tests `[this+0x684]` against `0` (`0x066d7790`–`0x066d779c`) identically.
- **Location**: A-1.10 `PlayerController.SetCurrentSpectatingMode` `0x070cbe24`, `Enter/LevelFreeViewSpectating` `0x0708b0f8`/`0x0708b8a8`; A-2.7 `0x066d76b8`, `0x066a7a34`, `0x066a7eac`
- **Excerpt**:
```
070cbee0  ldr  w21, [x19, #0x684]   ; prevMode = m_CurrentSpectatingMode
070cbee4  str  w20, [x19, #0x684]   ; m_CurrentSpectatingMode = newMode
070cbee8  cbnz w20, #0x70cbef4      ; if (newMode == ESpectatingMode.FreeView (0))
070cbeec  mov  x0, x19
070cbef0  bl   #0x70cdc48           ;   OnFreeViewSpectatingStart -> set_ClampExposure(true)
070cbef4  cbnz w21, #0x70cbf00      ; if (prevMode == ESpectatingMode.FreeView (0))
070cbef8  mov  x0, x19
070cbefc  bl   #0x70cdee4           ;   OnFreeViewSpectatingEnd -> set_ClampExposure(false)
```
- **Interpretation**: Despite the method name `ClampMatchOBAndFreeViewExposure`, the `[0.5, 3.0]` exposure clamp is gated strictly by entering/leaving `ESpectatingMode.FreeView` (`0`), not by Match OB follow-cam (`FirstPerson`/`ThirdPerson`), ordinary teammate spectating, killcam, or MVP replay.
- **Relates to**: H-7; Q-6; E-0187, E-0242; issue #133, issue #54

### E-0244: Killcam (`DeadReplayManager` / `OpenWorldDeadReplayManager`), DeathCam, and non-FreeView spectating keep `PlayerCamera.WorldCamera` and do not alter BCGS, profile, or exposure
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #141, where it was E-0231, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Enumerated every class in A-1.9 whose name matches `Replay`, `KillCam`, `MVP`, `Spectat`, `FreeView`, `DeathCam`, `HighlightCam`, or `MatchOB`, and scanned every `bl`/`b` instruction inside their methods (decoded via E-0061) against all methods of `CODPostEffectChain`, `GameEngine.SceneSetting`, `PlayerCamera` (BCGS/profile/matinee/clamp), `SystemSetting` (GraphicStyle/override profile), and `BCGS*` classes. Disassembled every hit and the replay/spectate/death camera routines (`DeadReplayManager.BeginReplay`/`EndReplay`, `OpenWorldDeadReplayManager.BeginReplay`/`EndReplay`/`RestoreCameraSnapshot`, `HighlightCam.BeginPlay`/`EndPlay`, `DeathControl.CalcDeathCamera`, `PlayerController.CalcSpectatingDeathCamera`, `MatchCameraMove.OnFinalDeadReplayBegin`, `Pawn.SpectatingEndClearPostEffect`, `CODPostEffectChain.SetUseFixExposure`) with Capstone 5.0.9.
- **Observation**: The exhaustive cross-scan returned 23 branch sites, 4 of which (`0x0c4bfa04`–`0x0c4bfa10`, past the end of `DeadReplayManager`) are consecutive 4-byte unconditional `b` stubs forming a linker branch-veneer island rather than replay code. Across the remaining 19 real call sites: (1) `PVP.DeadReplayManager.BeginReplay` (`0x0c4a8fd4`) and `OpenWorld.OpenWorldDeadReplayManager.BeginReplay`/`EndReplay`/`RestoreCameraSnapshot` (`0x083464b4`/`0x08348a28`/`0x0834c0b0`) make zero calls to `CODPostEffectChain`, `SceneSetting`, `SetOverrideBCGS`, or `ApplyPostEffectProfile`; `DeadReplayManager.EndReplay` (`0x0c4ab1f8`, at `0x0c4ac400`–`0x0c4ac410`) only clears `CODPostEffectChain.mUseDOF` (`+0x4ec = 0`), sets `m_DofNeedMask` (`+0x508 = 1`), and calls `SetDirty()`. (2) `GameBase.MatchCameraMove.OnFinalDeadReplayBegin` (`0x07f5c58c`) tail-calls `SetCameraAndUIVisible(true, false)` (`0x07f54040`), which re-activates `PlayerCamera.FirstPersonCamera`/`WorldCamera` and tail-calls `PlayerCamera.CloseMatineeCamera()` (`0x0707ba28`), ensuring `CODPostEffectChain.mWorldCamera` points to `PlayerCamera.WorldCamera` for Final Killcam. (3) `HighlightCam.BeginPlay`/`EndPlay` (`0x0701df7c`/`0x0701e458`), `DeathControl.CalcDeathCamera` (`0x07017fcc`), and `PlayerController.CalcSpectatingDeathCamera` (`0x070d41e0`) contain zero post-effect, BCGS, exposure, or camera-swap calls. (4) `GameBase.Pawn.SpectatingEndClearPostEffect` (`0x05ec6c50`, called by `Pawn.OnSpectatingEnd`) only calls `CODPostEffectChain.EndRadBlur()` (`0x09a4b7cc`). (5) `CODPostEffectChain.SetUseFixExposure` (`0x09a3b698`, 21 callers: Timeline/Matinee/cutscenes, BR/DMZ radiation zones, DMZ evac, Verdansk video, StartAircraft) has zero callers in killcam, spectate, or FreeView.
- **Location**: A-1.10 `DeadReplayManager.EndReplay` `0x0c4ab1f8` (`0x0c4ac400`–`0x0c4ac410`), `MatchCameraMove.OnFinalDeadReplayBegin` `0x07f5c58c`, `Pawn.SpectatingEndClearPostEffect` `0x05ec6c50`, `CODPostEffectChain.SetUseFixExposure` `0x09a3b698`
- **Excerpt**:
```
0c4ac400  strb wzr, [x20, #0x4ec]   ; DeadReplayManager.EndReplay: CODPostEffectChain.mUseDOF = false
0c4ac404  mov  w8, #1
0c4ac408  mov  x0, x20
0c4ac40c  strb w8, [x20, #0x508]    ; m_DofNeedMask = 1
0c4ac410  bl   #0x9a10044           ; CODPostEffectChain.SetDirty()
05ec6ca8  b    #0x9a4b7cc           ; Pawn.SpectatingEndClearPostEffect -> CODPostEffectChain.EndRadBlur
```
- **Interpretation**: In code, Killcam (MP and BR/OpenWorld), DeathCam, and 1P/3P spectating render through the live match's `PlayerCamera.WorldCamera` and `CODPostEffectChain` instance without resetting `m_OverrideBCGS`, swapping `m_Profile`, or forcing fixed exposure. Any visual difference in those modes would come from transient screen overlays (e.g. death grayscale via `LowBloodEffect` or radial blur) or different camera viewpoints/lighting, not a bypass of the Graphic Style / Customize Color BCGS grade.
- **Relates to**: Q-6; E-0171, E-0190, E-0192, E-0210, E-0211, E-0245, E-0246; issue #133, issue #54

### E-0245: MVP Replay switches `CODPostEffectChain.mWorldCamera`, CPU exposure sampling, and DOF to the MVP camera while preserving `m_OverrideBCGS` and `m_Profile`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #141, where it was E-0232, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked against A-2.6 (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`) and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: Disassembled `GameBase.MatchCameraMove.SetCameraAndUIVisible` (`0x07f54040`), `GameEngine.PlayerCamera.StartMatineeCamera` (`0x0707b678`), `CloseMatineeCamera` (`0x0707ba28`), `CODPostEffectChain.ChangeWorldCamera` (`0x09a389a4`), `SwithExposureSampleCamera` (`0x09a3b550`), `GetBCGS` (`0x09a16714`), `ForceUpdateBCGS` (`0x09a35bc4`), and `PVP.MVPReplayUtillity.OpenDOF`/`CloseDOF`/`ToggleMVPExposureSampleCamera` (`0x09eb6348`/`0x09eb7c70`/`0x09eb6500`) in Capstone 5.0.9, and scanned callers across A-1.10 (`±16×0x10000`) and A-2.7 plain pages.
- **Observation**: `PVP.MVPIndividualPlayer.ActiveCameraAndUI` (`0x09eb6f88`) and `MatchCameraMove.OnLoadFinalCamAssetsCompleted` (`0x07f5ba7c`) call `MatchCameraMove.SetCameraAndUIVisible(false, ...)` (`0x07f54040`), which deactivates `FirstPersonCamera`/`WorldCamera`, activates the Matinee/MVP camera (`[this+0x18]`), and tail-calls `PlayerCamera.StartMatineeCamera` (`0x0707b678`); `Reset`/`ResetFinalData` call `SetCameraAndUIVisible(true, ...)` -> `PlayerCamera.CloseMatineeCamera` (`0x0707ba28`). `StartMatineeCamera` and `CloseMatineeCamera` are the sole callers of `CODPostEffectChain.ChangeWorldCamera` (`0x09a389a4`), which updates only `mWorldCamera` (`[this+0x1c8]`), resets temporal upscale, and calls `SetDirty()`, followed by `CODPostEffectChain.ForceUpdate()`; neither clears `m_OverrideBCGS` (`+0x920`) nor alters `m_Profile` (`+0xd0`). `CODPostEffectChain.GetBCGS` (`0x09a16714`) continues returning `[this+0x920]` (`m_OverrideBCGS`) whenever non-null, else `activeProfile.m_BCGSSetting` (`[profile+0x20]`). In addition, `MVPIndividualPlayer` and `MVPModelWithGunPlayer` call `MVPReplayUtillity.OpenDOF`/`CloseDOF` (toggling only `CODPostEffectChain.mUseDOF` `+0x4ec` and `m_DofNeedMask` `+0x508` + `SetDirty()`) and `ToggleMVPExposureSampleCamera(true/false, mvpCam)` (`0x09eb6500`), which calls `CODPostEffectChain.SwithExposureSampleCamera` (`0x09a3b550`) -> `AutoExposureProcessor.SwitchTargetCamera(cam)` and `SceneSetting.SetExposureParam(FinalExposureSetting)`, restoring `PlayerCamera.WorldCamera` on exit. On A-2.7 plain pages, `CODPostEffectChain.ChangeWorldCamera` (`0x059d592c`, `+0x1c8`, sole callers `StartMatineeCamera`/`CloseMatineeCamera`) and `ToggleMVPExposureSampleCamera` (`0x09f283cc` -> `SwithExposureSampleCamera` `0x059d8480`) are identical.
- **Location**: A-1.10 `0x07f54040`, `0x0707b678`, `0x0707ba28`, `0x09a389a4`, `0x09a3b550`, `0x09a16714`, `0x09eb6348`, `0x09eb6500`, `0x09eb7c70`; A-2.7 `0x059d592c`, `0x059d8480`, `0x09f283cc`
- **Excerpt**:
```
09a167ec  ldr  x8, [x19, #0x920]    ; CODPostEffectChain.GetBCGS: m_OverrideBCGS
09a167f0  cbnz x8, #0x9a167fc       ; if (m_OverrideBCGS != null) keep override
09a167f8  ldr  x8, [x0, #0x20]      ; else activeProfile.m_BCGSSetting
09a38b1c  str  x20, [x19, #0x1c8]   ; ChangeWorldCamera: mWorldCamera = newCam
09a38b34  b    #0x9a10044           ; SetDirty() (m_OverrideBCGS / m_Profile untouched)
```
- **Interpretation**: MVP Replay renders through a dedicated showcase camera (`StartMatineeCamera`), enables DOF, and re-targets CPU auto-exposure sampling to the MVP camera, but keeps the match's `CODPostEffectChain` profile and `m_OverrideBCGS` intact—so Graphic Style and Customize Color grades continue to run on the MVP camera.
- **Relates to**: Q-6; E-0171, E-0190, E-0192, E-0244, E-0246; issue #133, issue #54

### E-0246: Full `il2cpp` caller census including `±16×0x10000` relocated pages finds zero killcam, spectate, MVP replay, or FreeView callers of `SetOverrideBCGS`, `ApplyGraphicsStyle`, or `ApplyTemporaryOverridePostProfile`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #141, where it was E-0233, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Scanned every `bl`/`b` instruction across A-1.10's entire `il2cpp` section (E-0061 decoded), matching both direct target `T` and shifted targets `T + d×0x10000` (`d ∈ [-16, +16]`) to catch callers stored on relocated pages (`(rt_va & 0xF000) ∈ {0, 0x1000, 0x2000, 0xF000}`), for `CODPostEffectChain.SetOverrideBCGS` (`0x09a4fa28`), `PlayerCamera.SetOverrideBCGS` (`0x0707f1b8`), `PlayerCamera.ApplyPostEffectProfile` (`0x0707f014`), `CODPostEffectChain.ApplyPostEffectProfile` (`0x09a16a9c`), `SystemSetting.ApplyGraphicsStyle` (`0x066c494c`), and `SystemSetting.ApplyTemporaryOverridePostProfile` (`0x066c689c`).
- **Observation**: Including relocated pages, every direct/tail caller in `il2cpp` resolves as follows:
  - `CODPostEffectChain.SetOverrideBCGS` (`0x09a4fa28`): `PlayerCamera.ApplyPostEffectProfile` (`0x0707f144`, stored at `-6×0x10000`) and `PlayerCamera.SetOverrideBCGS` (`0x0707f28c`, stored at `-6×0x10000`) — 2 callers total.
  - `PlayerCamera.SetOverrideBCGS` (`0x0707f1b8`): `GameBase.MatchGameUIScene.OnChangeColorStyle` (`0x07e16fc4`) and `GameUI.BRColorLabController.ApplyColorParam` (`0x0bbae8cc`) — 2 callers total.
  - `PlayerCamera.ApplyPostEffectProfile` (`0x0707f014`): `SystemSetting.ApplyGraphicsStyle` (`0x066c4b74`), `DebugSwitchPost` (`0x066c6820`), and `ApplyTemporaryOverridePostProfile` (`0x066c6998`) — 3 callers total.
  - `CODPostEffectChain.ApplyPostEffectProfile` (`0x09a16a9c`): `PlayerCamera.ApplyPostEffectProfile` (`0x0707f11c`, stored at `-6×0x10000`), `FrontEndPostEffectManager.ApplyEffectiveProfile`/`ApplyLobbyProfile` (`0x0c539358`/`0x0c53b888`), `EnvSwitch_PostEffect.Lerp` (`0x073b202c`), and `CXBDormitoryGameWorld.TryEnablePostEffect` (`0x05636fc0`/`0x0563709c`).
  - `SystemSetting.ApplyGraphicsStyle` (`0x066c494c`): the four `set_*GraphicStyleValue` setters, `ChangeGraphicsStyles`, `ApplyTemporaryOverridePostProfile`, and `PlayerCamera.Awake` (`0x07070fd4`, stored at `+1×0x10000`).
  - `SystemSetting.ApplyTemporaryOverridePostProfile` (`0x066c689c`): `BRVerdanskGameUIScene.OnCutsceneStarted`, `BRVerdanskEventGame.OnStage2`, `BuffEffect_HunterInstinct.PlayEffect`/`StopEffect`, `NightGameFeature.SetDefaultPostProcessProfile`/`ToggleGameNightVision`, and `PostProcessSwitchVolume.OnLocalPlayerEnterExit` (`0x09ad1104`, stored at `+1×0x10000`).
- **Location**: A-1.10 VAs listed above
- **Interpretation**: This closes the `PlayerCamera` setter caller-enumeration gap left open in E-0210/E-0211 and confirms that no killcam, spectate, Match OB, FreeView, or MVP replay path directly overrides `m_OverrideBCGS` or swaps `m_Profile`. Note that `PostProcessSwitchVolume.OnLocalPlayerEnterExit` can swap a temporary override profile if a spectated or replayed camera enters a map post-process switch volume, and XLua hotfix hooks remain out of static scope.
- **Relates to**: Q-6; E-0171, E-0190, E-0192, E-0210, E-0211, E-0244, E-0245; issue #133, issue #54

### E-0247: A-1.9 ships exactly six BCGS/ACES shader-property literals in one adjacent run, and no LUT or 3D-texture property name
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #142, where it was E-0250, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`), extracted from the hash-verified A-1.1 rebuilt by `scripts/assemble_apk.sh`
- **Method**: `scripts/assemble_apk.sh` (no `--packs`) rebuilt and SHA-256-verified `base.apk` into `workspace/apk/splits/`; `unzip` extracted `assets/bin/Data/Managed/Metadata/global-metadata.dat` into `workspace/` only. `python3 scripts/bcgs_default_uniforms.py --metadata workspace/a1/base/assets/bin/Data/Managed/Metadata/global-metadata.dat` walks the IL2CPP v23 header (sanity `0xFAB11BAF`, version 23, (offset,size) pairs at `0x08`): pair 0 = literal rows (8 bytes: uint32 length, int32 dataIndex), pair 1 = literal data. All 66,721 rows decoded; property-name matches collected with `^(_aces|key[0-9]|keyLerp)`, LUT-like names with `\blut|_lut|lut3d|grading.?tex|color.?grading.?tex|texture3d|_3dtex` (case-insensitive). `--selftest` passes. Python 3.11.2, standard library only; no game file leaves `workspace/`.
- **Observation**: Of 66,721 literal rows, exactly six match the BCGS/ACES property-name pattern, and they are consecutive literal indices 34255–34260 at file offsets `0x1b5d7b`–`0x1b5db2`. Zero literals match the LUT / 3D-texture / grading-texture pattern. A bare `lut` substring does appear inside unrelated words such as "resolution", so the census uses word-boundary or prefixed forms to avoid those false positives.
- **Location**: literal-row table `0x108`/size `0x82508`; literal data `0x82610`/size `0x2478ec`
- **Excerpt**:
  ```
  literal 34255: _aces_pack
  literal 34256: _aces_whitePoint_scalar
  literal 34257: key0
  literal 34258: key1Delta
  literal 34259: key2Delta
  literal 34260: keyLerpData
  ```
- **Interpretation**: A whole-table second view of E-0177's binding order and E-0216's "only four uniforms a share code reaches": the colour-grade shader-property vocabulary shipped in A-1.9 is exactly those six strings, in that fixed order, with no named LUT or 3D-texture property. This is consistent with H-10's no-LUT reading of the Uber fragment (E-0050) but is a name census only: a texture property built at runtime without a literal would not appear here, so the census alone cannot prove the shader samples no LUT.
- **Relates to**: H-1, H-10; E-0050, E-0177, E-0216

### E-0248: `SetDefaultBCGSParam` uploads `key0=(1,1,1,1)` and three zero vectors, which E-0050's Uber formula reduces to an exact identity grade
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #142, where it was E-0251, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); interpretation also uses E-0050's Uber GLES3 fragment
- **Method**: `scripts/assemble_apk.sh` (no `--packs`) + `unzip`, both files in `workspace/` only. `python3 scripts/bcgs_default_uniforms.py --metadata … --libunity …`: method VAs from the v23 42-byte method rows through `methodIndex` into the `R_AARCH64_RELATIVE` pointer table at VA `0xf4c9848` (LIEF 1.0.0, 1,743,329 relocations) give `SetDefaultBCGSParam` at `0x9962de0` and `0xb815560`. Code read with E-0061's XOR `0x9E` on page classes `(VA>>12)&0xF ∈ {0,1,2,15}` plus the per-page ±`0x10000` relocation of E-0249; disassembled with the Capstone 5.0.9 wheel (its bundled engine reports `capstone.__version__ = 5.0.7`). Native `.text` `0x4015640` disassembled to identify the zero-fill helper. Call sites found with the same script's `--callers` mode: a vectorised `bl` scan of the whole `il2cpp` section (E-0061 page rule, file offsets `VA + k*0x10000` for k in {0, ±1, ±2}). `--selftest` passes. Second view: both setter copies decoded independently (E-0249), and the four cached property IDs cross-checked against E-0177's order.
- **Observation**: Each copy zeroes six 16-byte stack slots at entry and writes four `Vector4`s twice — a material path (`0xaa79288`, `x0 = material`) and a shader-global path (`0xaaaa294`, `x0 = xzr`), selected by a bool from `0xaa584a8`. The cached property IDs are loaded from `0x1059d668`, `0x670`, `0x678`, `0x680`, i.e. `key0`, `key1Delta`, `key2Delta`, `keyLerpData` (E-0177). In both paths the first vector is four `fmov s0..s3, #1.0` = `(1,1,1,1)`; the other three are `movi d0..d3, #0` plus a lazy `memset(dest, 0, size)` at native `0x4015640` (`bti c; dup v0.16b, w1`, `w1 = wzr`) = `(0,0,0,0)`. Copy B `0xb815560`: `(1,1,1,1)` sites `0xb8155fc`/`0xb81571c`, ID loads `0xb81560c/668/6b0/704` and `0xb81572c/788/7d0/81c`. Copy A `0x9962de0`: `0x9962e7c`/`0x9962f9c`, ID loads `0x9962e8c/ee8/f30/f84` and `0x9962fac/9963008/9963050/996309c`. The `--callers` scan found exactly one direct `bl` caller: `0x9962c1c` inside `InitShaderGlobalValue` (VA `0x9962a00`), stored on a page relocated by +`0x10000`; immediately after it the same routine calls `SetDefaultExposureParam` (`0x996310c`) and `SetACESParam` (`0x99631ec`). No direct `bl` caller of copy B (`0xb815560`) was found within ±2 page shifts.
- **Location**: `libunity.so` `il2cpp` section (VA `0x450d0dc`), VAs above; native `.text` `0x4015640`
- **Excerpt**:
  ```
  0xb8155fc: fmov s0, #1.00000000
  0xb815600: fmov s1, #1.00000000
  0xb815604: fmov s2, #1.00000000
  0xb815608: fmov s3, #1.00000000
  0xb81560c: ldr  x1, [x8, #0x668]   ; key0 property ID
  0xb815618: bl   #0xaa79288         ; Material.SetVector (material path)
  0xb815624: movi d3, #0             ; three zero vectors follow
  0xb815630: movi d1, #0
  0xb815634: movi d0, #0
  0xb815668: ldr  x1, [x8, #0x670]   ; key1Delta property ID
  0xb81566c: bl   #0xaa79288
  ```
- **Interpretation**: Substituting `key0=(1,1,1,1)` and `key1Delta=key2Delta=keyLerpData=(0,0,0,0)` into E-0050's fragment gives `t=(0,0)`, `k=(1,1,1,1)`, `Ls = L*1-L = 0`, `rgb = rgb*1-0`, `rgb = (1,1,1)*rgb`: the BCGS stage is exactly `rgb = rgb` for every pixel, independent of luma, so the game's neutral grade is shipped as data rather than merely fitted as Filter Lab's neutral code (E-0078). This refines E-0047's one-line note "`SetDefaultBCGSParam` sets (1, 1, 1, 1) vectors": only `key0` is `(1,1,1,1)`; the other three uniforms are zero. The name and values identify this as the default/neutral uniform set, and the `InitShaderGlobalValue` caller puts it on the shader-global initialisation path alongside the default exposure and ACES parameters. What triggers that initialisation, and why copy B has no direct caller, remain unread; the "no share code or Custom Color plan active" wiring stays open. This is a static reading, not L4.
- **Relates to**: H-1, H-10; E-0047, E-0050, E-0078, E-0177, E-0216, E-0249

### E-0249: The ±`0x10000` page relocation is per 4 KiB page — adjacent pages of one `SetDefaultBCGSParam` copy need different shifts
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #142, where it was E-0252, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-0, Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `python3 scripts/bcgs_default_uniforms.py --metadata … --libunity …` (Capstone 5.0.9 wheel / bundled engine 5.0.7, LIEF 1.0.0). `prologue_shift` tries file offsets `VA + k*0x10000` for k in {0, ±1..±4} and keeps the one whose first instruction is `sub sp, sp, #imm`; `continuation_shift` scores each later page's first `0x100` bytes by structural anchors (`ldr x1,[x8,#0x668/670/678/680]`, `bl` to `0xaa79288`/`0xaaaa294`/`0x4015640`) and penalises stray prologues. E-0061's XOR `0x9E` is applied on read in both cases. Cross-checked by disassembling copy A's two setter paths under both candidate shifts.
- **Observation**: The pointer table gives copy A's entry VA `0x9962de0`. Reading file offset `0x9962de0` with only the E-0061 XOR yields mid-function code with no prologue; reading file offset `0x9972de0` (= VA + `0x10000`) yields `sub sp,sp,#0x80; str d8,[sp,#0x60]; str x30,[sp,#0x68]; …; adrp x20,#0x105ff000; bl #0x446695c`, matching the neighbouring copy-A `SetBCGSParam` prologue at `0x9965324`. The very next page, `0x9963000`, must instead be read at shift 0: there `0x9963000` continues copy A's global path (`mov x0,xzr; mov x2,xzr; ldr x1,[x8,#0x670]; bl #0xaaaa294`), while its +`0x10000` variant decodes to unrelated code (`bl #0x3179188; fmul s1,s10,s11`). Copy B (`0xb815560`) lies entirely in page `0xb815000` and needs shift 0.
- **Location**: `libunity.so` `il2cpp` pages `0x9962000`, `0x9963000`, `0xb815000`
- **Excerpt**:
  ```
  file offset 0x9972de0, decoded as VA 0x9962de0 (XOR 0x9E):
  9962de0: sub  sp, sp, #0x80
  9962de4: str  d8, [sp, #0x60]
  9962de8: str  x30, [sp, #0x68]
  9962df0: adrp x20, #0x105ff000
  9962e08: bl   #0x446695c
  file offset 0x9962de0, decoded as VA 0x9962de0 (no shift):
  9962de0: bl   #0xa7152d4        ; no prologue
  ```
- **Interpretation**: Extends E-0061's XOR rule and corroborates the relocation notes in E-0207 (A-2) and E-0227 (A-1) by pinning the ±`0x10000` storage shift to the 4 KiB page: a single method can straddle a boundary at which the shift changes. A reader that assumes one shift per function, or per 64 KiB group, misdecodes the second half of such a method. This is a reading/tooling fact about the colour-filter code, not a claim about displayed colour; it is also the independent second view used before E-0248 is written at L3.
- **Relates to**: Q-0; E-0061, E-0185, E-0207, E-0227, E-0248

### E-0250: A-2.6 (Garena, comparison only) ships the same six colour-grade property literals in the same order
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #142, where it was E-0253, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`), extracted from the hash-verified A-2.1 rebuilt by `scripts/assemble_apk_a2.sh`
- **Method**: `scripts/assemble_apk_a2.sh` (no `--packs`) rebuilt and SHA-256-verified `com.garena.game.codm.apk` into `workspace/apk/a2/`; `unzip` extracted `global-metadata.dat` into `workspace/` only. Same census as E-0247, via `python3 scripts/bcgs_default_uniforms.py --metadata … --a2-metadata workspace/a2/base/assets/bin/Data/Managed/Metadata/global-metadata.dat`.
- **Observation**: Of 66,501 literal rows, exactly six match the BCGS/ACES property-name pattern, consecutive indices 34042–34047 at file offsets `0x1b4516`–`0x1b454d`, in the same order as A-1.9 (`_aces_pack`, `_aces_whitePoint_scalar`, `key0`, `key1Delta`, `key2Delta`, `keyLerpData`). Zero LUT/3D-texture-like names.
- **Location**: literal-row table `0x108`/size `0x81e28`; literal data `0x81f30`/size `0x24670c` (A-2.6 header)
- **Interpretation**: Names-only corroboration of E-0204 ("A-2 ships the same colour-filter names as A-1") for the six uniform identifiers, and of E-0206's byte-identical Uber shader. No A-2 native code was disassembled here and no claim about Garena behaviour beyond the shipped names is made; issue #55's full comparison stays with the owner's session.
- **Relates to**: H-10; E-0204, E-0206, E-0247

### E-0251: The only writers of `_ExposueOffsetValue` are the Annihilator component's `SetSpecial` (−0.3f) and `OnDeactive` (0.0f), so the term Uber adds to `_CameraExposure` is not the CPU exposure
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #136, where it was E-0234, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`), A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Resolved the `_ExposueOffsetValue` string literal through E-0062's plumbing (string-literal table at metadata `0x108`, entry table `0x3565e88`, slot pointer table `0xf87e880` + `R_AARCH64_RELATIVE` addends) to its literal slot VA `0x1059f6c0`, then scanned every instruction word of the `il2cpp` section (E-0061 page rule applied) for an `adrp` whose page plus a following `[base, #imm]` load resolves to that slot, so the reference set is exhaustive rather than sampled. Method names from the pointer table at `0xf4c9848` (E-0043); declaring types from the 80-byte typedef table with `methodStart` at `+36` (checked against `CalculateShaderUniformData`/`ConstrainKeys` → `BCGSColorGradingSetting`). The raw split was also searched for the ASCII name. `scripts/exposure_offset_trace.py` reproduces every step with asserts.
- **Observation**: The name occurs exactly **once** in the code split — as metadata string literal index **64,242** — and **zero** times as ASCII in `libunity.so`, so there is no native or engine-side user. Three `ldr x1, [x8/x9, #0x6c0]` loads from slot `0x1059f6c0` exist, and two of them feed `UnityEngine.Shader.SetGlobalFloat` (`0xaaaa1bc`, the `(string, float)` overload): `GameEngine.WeaponFireComponent_Annihilator.SetSpecial` (`0x69b3a94`) uploads the `.rodata` word at `0x3be890` (`0xbe99999a` = **−0.3f**), and `OnDeactive` (`0x69b40a8`) uploads 0.0 and clears the byte at `+0x7a4`. `SetSpecial` has one direct `bl` caller, `OnActive` (`0x69b396c`, inside a guarded branch); `OnDeactive` has no direct `bl` caller.
```asm
69b3b30  adrp x8, #0x1059f000        ; Annihilator.SetSpecial (0x69b3a94)
69b3b3c  ldr  x1, [x8, #0x6c0]       ; "_ExposueOffsetValue"
69b3b40  adrp x8, #0x3be000
69b3b44  ldr  s0, [x8, #0x890]       ; 0xbe99999a = -0.3f
69b3b48  bl   #0xaaaa1bc             ; UnityEngine.Shader.SetGlobalFloat(string,float)
69b40e8  movi d0, #0000000000000000  ; Annihilator.OnDeactive (0x69b40a8): 0.0f
69b40f4  ldr  x1, [x8, #0x6c0]       ; same name
```
- **Location**: VAs above; `.rodata 0x3be890`; literal index 64,242; literal slot `0x1059f6c0`
- **Interpretation**: E-0187's open naming question is settled on one side: `_ExposueOffsetValue` is not carrying the CPU exposure, because nothing on the post-effect, profile or exposure path can reach it. No `Shader.PropertyToID` is cached for this name (E-0252 shows where the cached IDs live and that this name is not among them), the only literal references are the two `SetGlobalFloat` calls above, and the name does not occur in the binary outside the metadata. In a match without the Annihilator's special mode, `max(_ExposueOffsetValue + _CameraExposure, 0)` (E-0050, E-0208) therefore reduces to `max(_CameraExposure, 0)`, and a Filter Lab preview needs one exposure term, not two. While that mode is on, the frame's exposure is lowered by a flat 0.3 in the shader's own additive units — a **linear-gain subtraction, not −0.3 EV**, because the shader multiplies by the sum with no `exp2` (E-0050, E-0208); with E-0187's fixed branch at `2^EV = 1.0` that is a 0.7× frame. This also narrows E-0216's "exposure … comes from the active profile": no profile field reaches this uniform. The third reference (`0xa44f9a0`, in a function with no exact method row) only reads the name to log it. The gameplay component that writes the uniform is named here only to identify the writer (rule 1): nothing about its behaviour, timing in play, or effect on the player is analysed. Not claimed: whether a hotfix or a later download could add a writer (it would need its own copy of the name), and whether `OnDeactive` is reached by a vtable/state-machine call in every case.
- **Relates to**: H-7; Q-2; E-0050, E-0059, E-0062, E-0187, E-0208, E-0216, E-0252; T-52

### E-0252: `ShaderIDs` caches `_CameraExposure`'s property ID at static-field `+0x54` (neighbours `_TempLobbyDofRT` at `+0x50`, `_CameraExposureTexture` at `+0x58`), and `SetExposureParam` uploads the CPU gain through that slot
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #136, where it was E-0235, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`), A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Disassembled the `ShaderIDs` `.cctor` (`0xb227594`) around the literal loads for `_TempLobbyDofRT` (slot `0x105d13c8`), `_CameraExposure` (`0x105d13d0`), `_CameraExposureTexture` (`0x105d13d8`) and `_BloomTex` (`0x105d13e0`), and read which static-field offset each computed `Shader.PropertyToID` is stored into (the compiler writes a name's ID in the *next* block, so each store was matched to the `blr` that produced its `w0`). Then both `SetExposureParam` copies (`0x99657c8`, `0xb8149ec`) for the `SetGlobalFloat(int, float)` call (`0xaaaa1fc`) and the slot it loads.
- **Observation**: Each name is turned into an int through a delegate (`bl 0x3bc8dbc`, then `blr x8` with the literal in `x0`) and stored into the `ShaderIDs` static block (`[x20+0xf50]` → `[x8+0x78]`), one word per name, in this order: `+0x48` ← (the name before `_Dof1`), `+0x4c` ← `_Dof1`, `+0x50` ← `_TempLobbyDofRT`, `+0x54` ← `_CameraExposure`, `+0x58` ← `_CameraExposureTexture`, `+0x5c` ← `_BloomTex`. The second `SetExposureParam` (`0xb8149ec`), after `CalcExposureParam` (`0xb8152c8`) and the clamps, loads `[x8, #0x54]` and calls `Shader.SetGlobalFloat(int, float)` with the gain in `s0`.
```asm
b2278b0  ldr  x19, [x9, #0x3d0]      ; "_CameraExposure" literal
b2278b8  str  w0, [x8, #0x50]        ; +0x50 <- PropertyToID("_TempLobbyDofRT")
b2278c8  blr  x8                     ; w0 <- PropertyToID("_CameraExposure")
b2278dc  str  w0, [x8, #0x54]        ; +0x54 <- PropertyToID("_CameraExposure")
b814ae4  fmov s0, s8                 ; SetExposureParam (0xb8149ec), computed gain
b814af0  ldr  w1, [x8, #0x54]        ; ShaderIDs._CameraExposure
b814af4  bl   #0xaaaa1fc             ; Shader.SetGlobalFloat(int,float)
```
- **Location**: `0xb227860`–`0xb227928` (`.cctor`), `0xb814ae0`–`0xb814af4` (`SetExposureParam`), static-field offsets `+0x50`, `+0x54`, `+0x58`
- **Interpretation**: The CPU exposure of E-0059/E-0187 lands in `_CameraExposure` — the float every Uber grade program declares (E-0208) — and not in `_ExposueOffsetValue` (E-0251). The `cmp`/`b.ge` pairs in these methods against `.data 0x1083c010`/`0x1083c018` with indices near `0xaab9`–`0xdad8` read as IL2CPP metadata-usage initialisation guards (a usage count and an initialised-byte array, the same shape as the literal-init guard in every method that takes a literal), so they are initialisation checks, not debug-build, quality or mode gates; that identification is an inference from the pattern, not a second view. Unread: the writer of `_CameraExposureTexture` (`+0x58`) on the `EXPOSURE_WITH_TEXTURE` path, which stays with T-32, and the first `SetExposureParam` copy's upload, which goes through a hotfix delegate. This entry supplies no new colour maths; it only fixes which uniform carries the exposure, which is what a preview has to multiply by.
- **Relates to**: H-7; Q-2; E-0059, E-0187, E-0208, E-0251; T-52

### E-0253: A Custom Color plan is persisted as exactly 22 integers — `_ProfileIdx`, a `_Profile{n}` marker, four `_Range` luma bounds and 16 zone values — and all 16 zone values are HSV with V fixed at 1, so no stored number is a white balance
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #136, where it was E-0237, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`), A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Disassembled the plan store `GameUI.BRColorLabController.SaveToLocal_New` (`0xbbafcd0`), `SaveColorKeyToPrefs` (`0xbbb01e8`), `GetOnePlanProfileFromLocal_New` (`0xbbaba30`) and `LoadColorKeyFromPrefs` (`0xbbb0548`), decoding every literal-format slot they load from the metadata's literal list (e.g. `0x105a3898`, `0x105a38a0`, `0x105a38a8`–`0x105a38c0`, `0x105a38d8`–`0x105a38f0`, `0x105a38f8`–`0x105a3910`) and the enum-like zone names (`0x105a38f8`…`0x105a3910`). Call sites and their arguments were read at each `bl`.
- **Observation**: `SaveToLocal_New(prefix)` writes, in order, `Format("{0}_ProfileIdx", prefix)` ← the current plan index, `("{0}_Profile{1}", prefix, idx)` ← `1`, `("{0}_Range0..3", prefix)` ← `(int)(f × 1000f)` taken from the plan's key objects (`ColorKey+0x28`/`+0x2c`, the min/max effect-luma pair), and then calls `SaveColorKeyToPrefs(prefix, zone, key)` four times with the literals `"Master"`, `"Dark"`, `"Middle"`, `"Bright"` and the key objects at `BCGS+0x18`, `+0x28`, `+0x30`, `+0x38`. `SaveColorKeyToPrefs` converts the stored colour to HSV and writes four ints `"{0}_{1}0..3"` = `(int)(h × 1000f)`, `(int)(s × 1000f)`, `(int)(key+0x20 × 1000f)`, `(int)(sat × 1000f)` via `SetCurrentPlayerInt`. The load side mirrors it: four `LoadColorKeyFromPrefs(prefix, zone, key)` calls in the same order, `HSVToRGB(h, s, 1)` into `+0x10`, `v/1000` into `+0x20` and `+0x24`, and the four `_Range` values back into the keys' `+0x28`/`+0x2c`; `GetOnePlanProfileFromLocal_New` gates the whole load on `HasCurrentPlayerKey("{0}_ProfileIdx")` and returns the defaults when the key is absent.
```
bbafe44  Format("{0}_ProfileIdx", prefix)   -> SetCurrentPlayerInt([this+0xd4])
bbafecc  Format("{0}_Profile{1}", prefix, idx) -> SetCurrentPlayerInt(1)
bbafef4  Format("{0}_Range0", prefix)      -> (int)(f * 1000) from ColorKey+0x2c
bbb0038  SaveColorKeyToPrefs(prefix, "Master", [x22+0x18])
bbb004c  SaveColorKeyToPrefs(prefix, "Dark",   [x22+0x28])
bbb007c  SaveColorKeyToPrefs(prefix, "Middle", [x22+0x30])
bbb0094  SaveColorKeyToPrefs(prefix, "Bright", [x22+0x38])
bbb0260  bl  #0xaa46548           ; RGBToHSV(key+0x10, key+0x18)
bbb0310  bl  #0x9ac74d8           ; SetCurrentPlayerInt("{0}_{1}0", h*1000)
bbb038c  bl  #0x9ac74d8           ; SetCurrentPlayerInt("{0}_{1}1", s*1000)
bbabef0  bl  #0x9ac7798           ; HasCurrentPlayerKey("{0}_ProfileIdx") gate
bbb0680  bl  #0xaa46700           ; HSVToRGB(h, s, 1)
bbb0700  str  s0, [x8, #0x20]     ; "{0}_{1}2" / 1000
bbb0748  str  s0, [x8, #0x24]     ; "{0}_{1}3" / 1000
```
- **Location**: `0xbbafdcc`–`0xbbb0100` (`SaveToLocal_New`), `0xbbb0254`–`0xbbb04a0` (`SaveColorKeyToPrefs`), `0xbbabd30`–`0xbbabf00` (`GetOnePlanProfileFromLocal_New`), `0xbbb0600`–`0xbbb0764` (`LoadColorKeyFromPrefs`); slots `0x105a3898`–`0x105a3910`
- **Interpretation**: The per-plan store has the same width as the share code: 1 + 1 + 4 + 16 = 22 integers (E-0063/E-0064's field order), written through the same five templates `ApplyPlanProfileCode` uses, so a share code is a plan slot's numbers, not a separate channel. It is also strictly narrower than a `BCGSColorGradingSetting`: the saved state carries no `masterTemperature` (`+0x20`), no ACES or exposure value, and no cluster of the `Master` key's own luma bounds, so those fields can only come from the profile the slot was seeded with (E-0225, E-0278). The 16 zone numbers are lossless only inside HSV-with-V=1: the code converts the colour back with `RGBToHSV` and keeps (hue, HSV saturation), so `Tint` and hue survive the round trip while any colour whose HSV value is not 1 does not (the reader rebuilds it with value 1). Scaling is `×1000` with `fcvtzs` truncation toward zero on save and an exact `/1000` on load, which matches E-0161's quantization rather than introducing a second one. The four `_Range` numbers are the four luma ramp edges of E-0186/E-0212 (each boundary stored once on each neighbouring key) and so are consistent with E-0045's `(end, end+0.1, start, start+0.1)` panel formula; which index carries which edge was not pinned, because the save and load sides read the pairs in a different order. Not claimed: whether a later `SaveCurProfiles` (its only caller) rewrites the same keys, and any behaviour of the store after a hotfix.
- **Relates to**: Q-6; H-1, H-12; E-0045, E-0063, E-0064, E-0155, E-0161, E-0186, E-0212, E-0225, E-0278; T-48

### E-0254: The crop scorer recovers a known one-channel perturbation in a two-pixel control
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (coding agent); ported to PR #109 from Arena PR #126, where it was E-0234, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2 (T-34 measurement tooling)
- **Artifact**: n/a (tooling)
- **Method**: Python 3.11.2 (standard library only): `python3 -m unittest discover -s scripts -p 'test_score_filter_crop.py'`. The fixture feeds two identical `(80,100,120)` RGB pixels to the CLI, then raises only the observed second pixel's green byte by 12. It also round-trips all five PNG row filters and checks CRC/RGBA rejection.
- **Observation**: The unchanged baseline and both quantized model predictions report `mae_rgb` `(0,6,0)`, overall `mae` 2, and `max_abs` 12 for the control. All five tests pass.
- **Interpretation**: This checks raw-byte decoding, CLI scoring and aggregate denominators for synthetic inputs only. It does not measure game footage or establish either model's accuracy on a profile.
- **Relates to**: E-0193 (model comparison); T-9 remains unvalidated against matched frames; T-34.

### E-0255: Crop scorer parses share-code field 1 as an Int32 but does not treat its value as an enable flag
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (coding agent); ported to PR #109 from Arena PR #126, where it was E-0235, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: supported
- **Question**: Q-2 (T-34 measurement tooling)
- **Artifact**: n/a (tooling)
- **Method**: Python 3.11.2 (standard library only): `python3 -m unittest discover -s scripts -p 'test_score_filter_crop.py'`. The synthetic test varies field 1 across `0`, `-2147483648` and `2147483647`, then checks the returned model settings; it also checks rejection above signed Int32.
- **Observation**: `settings()` returns identical model groups and ranges for all three in-range field-1 values. It rejects `2147483648` as outside Int32.
- **Interpretation**: This records a scorer correction, not a new A-1 read. Ignoring field 1's value follows E-0156/E-0180: the game checks key presence rather than treating this integer as an enable flag. The scorer does not treat Filter Lab's old `enabled` label as model input.
- **Relates to**: E-0156, E-0180; T-34.

### E-0256: The four uploaded uniforms are `D + w1·d1 + w2·d2` with constant vectors, so the whole 22-integer grade is a 3-vector luma blend plus two per-channel masks, not a stack of four independent passes
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0238, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), `il2cpp`; E-0050's Uber GLES3 fragment (A-1.4) for the consumption side
- **Method**: `scripts/color_key_fold.py` (new; asserts, `--selftest`) built on `scripts/bcgs_uniforms.py` `Bin` (E-0043 mapping, E-0061 page rule) with Capstone 5.0.7. Re-read `BCGSColorGradingSetting.CalculateShaderUniformData` (`0x9983504`) end to end: `mov x21, x0` saves `this`, then `ldr x0, [x21, #0x28]` / `#0x30` / `#0x38` feed `GetRuntimeKeyValue` and `this` feeds `ApplyMasterOnRuntimeData` three times, the three results go through `op_Subtraction` (`0xaac088c`) and the four out-pointers are `[x19]` (`key0` +0, `key1Delta` +8), `[x22]`, `[x20]`, plus `CaculateRuntimeKeyLerpValue` into `[x19]`'s fourth argument slot. `+0x18` (Simple) is never loaded. The algebra was then checked symbolically and numerically by the script.
- **Observation**: For a pixel of scene-linear Rec.709 luma `L`, with `t1 = saturate(L·x + y)` and `t2 = saturate(L·z + w)` from `keyLerpData = (x, y, z, w)`:
  ```
  k.rgb = D + t1·d1 + t2·d2        (channelwise, D, d1, d2 constant)
  k.w   = Wd + t1·(Wm - Wd) + t2·(Wb - Wm)
  out   = k.rgb * ((1 - k.w)·L + k.w·pixel)      // = lerp(L, pixel, k.w), then the multiply
  ```
  which is exact as a barycentric blend whenever `t1 + t2 ≤ 1`, as on the default Range (`t1 = saturate(3.7037L − 0.1111)`, `t2 = saturate(2L − 2)`, monotone ramps with `t1 + t2 ≤ 1` for every `L`): then `D + t1·d1 + t2·d2 = (1 − t1 − t2)·W(dark) + t1·W(mid) + t2·W(bright)`. Unusual Ranges can break the sum (Arena PR #140's E-0245 (withdrawn on review, not ported)). `scripts/color_key_fold.py --selftest` reproduces (a) the neutral code as an exact identity with the white point off, (b) `k = (1,1,1,1)` for the neutral code at every luma, (c) the blend identity on arbitrary pixels to 1e-9, and (d) E-0212's `keyLerp` including the `+0.01` repair. Worked codes: the neutral default gives `key0 = (1.0365, 0.9778, 1.0187, 1)` and zero deltas; E-0194's Rust code gives `key0 = (1.2854, 1.4350, 1.3930, 1.159)` with `key1D = (0.3512, 0.0778, 0.0755, −0.159)` and `keyLerp = (10, −0.45, 10, −3.08)`; E-0195's Crash code gives `key0 = (1.5522, 1.3680, 0.7719, 1.532)` with `key1D = (0.0848, 0.0425, 0.2835, −0.575)`.
- **Location**: `0x9983504`–`0x9983690`; callees `0x9982f88`, `0x9983720`, `0x998337c`, `0x998320c`, `0xaac088c`
- **Interpretation**: The grade has exactly three degrees of freedom per pixel that a share code can reach: one per-channel gain (`k.rgb`) and one scalar `z = k.w` that divides the output between "the pixel's own colour, tinted" (`z = 1`) and "a grey at the pixel's luma, tinted" (`z = 0`); the pixel's chroma direction survives unchanged whenever `k.rgb` is grey. That is a much smaller algebraic object than a four-pass model, and it is the form a Filter Lab preview should be reduced to: two `mad`s and one `lerp` per channel. Deltas that are zero (the neutral code, Rust's `key2D`) are not "a look that does nothing in the Highlights" but exactly-equal bright and middle keys. This entry states the form only; E-0258 to Arena PR #140's E-0244 (withdrawn on review, not ported) give the per-group consequences.
- **Relates to**: H-5, H-6, H-7, H-8; Q-2, Q-3; E-0044, E-0046, E-0050, E-0176, E-0177, E-0178, E-0186, E-0212, Arena PR #140's E-0245 (withdrawn on review, not ported); T-42, issue #138

### E-0257: Every route that builds a `ColorKey` asks `HSVToRGB` for unclamped HDR channels, because the three-argument overload is a stub that sets `hdr = true`; only a caller of the four-argument body can clamp
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0239, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-5
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), `il2cpp`
- **Method**: `Bin` + Capstone 5.0.7, and a `bl`/`b` caller scan of the whole decoded `il2cpp` section for `Color.HSVToRGB` at `0xaa466f8` (7 hits), `ColorKey.SetParam` at `0x9983f7c` (6 hits) and `BRColorFilterManager.LoadColorKeyFromPrefs` at `0xbbb0548`. Each `HSVToRGB` call site was then disassembled to see which argument register holds `hdr`.
- **Observation**: `0xaa466f8` is not the body of the three-argument overload, it is a one-instruction stub that supplies the fourth argument and jumps into the body:
  ```
  0aa466f8  mov   w1, #1            ; hdr = true
  0aa466fc  b     #0xaa46700        ; Color.HSVToRGB(float H, float S, float V, bool hdr)
  ```
  Because `w1` is set last, it overrides whatever the caller passed, so any call through `0xaa466f8` reaches the body with `hdr = true`. The body's clamp block is only skipped when `w1`'s stored bit (`ldr w1, [sp, #4]` at `0xaa467fc`) is set. Three routes build the same `+0x10..+0x24` `ColorKey` fields, and all three go through that stub:
  1. **Profile asset:** `BCGSColorGradingSetting.SetParams` (`0x9983d38`) calls `SetParam` three times (`0x9983df0`, `0x9983e0c`, `0x9983e28`) for the three bands.
  2. **Stored code / prefs:** `LoadColorKeyFromPrefs` (`0xbbb0548`) reads one int per group field with `GetCurrentPlayerInt` (`0x9ac7810`), `scvtf`s and `fdiv`s by `1000.0f` (`mov w8, #0x447a0000`), and calls the stub at `0xbbb0680`, immediately after `fmov s2, #1.0; mov w1, #1`, storing the four results with `stp s0, s1, [x8, #0x10]` / `stp s2, s3, [x8, #0x18]`, then brightness at `[x8, #0x20]`.
  3. **Customize Color re-derivation:** `BRColorLabView.RefreshMasterKey` (`0xbbaf710`) and `RefreshCurAdvanceKey` (`0xbbafad4`) call `GetMasterColorKey` (`0x8ce67f0`) / `GetCurAdvanceColorKey` (`0x8ce6910`) and tail-branch into `ColorKey.SetParam` (`b` at `0xbbaf7d8` and `0xbbafc18`); `SetParam` calls the stub at `0x9983fb4` (`fmov s2, #1.0; mov x1, xzr`) and writes the same six slots (`stp s0, s1, [x19, #0x10]`, `stp s2, s3, [x19, #0x18]`, `stp s9, s8, [x19, #0x20]`).
- **Location**: `0xaa466f8`–`0xaa466fc` (stub); body `0xaa46700`–`0xaa468a4`; call sites `0x9983fb4`, `0xbbb0680`; routes `0x9983d38`–`0x9983e60`, `0xbbb0578`–`0xbbb06e4`, `0xbbaf79c`–`0xbbaf7d8`
- **Interpretation**: The earlier reading that `SetParam` asks for `hdr = false` and therefore gets Unity's `Clamp01` (it passes `x1 = 0`) was wrong: `x1` is not the `hdr` argument, `w1` is, and the stub overwrites it with `1`. So **no** colour-filter path clamps the swatch: a code or asset `tint` above `1000` produces negative channels and a `tint` below `0` produces channels above `1` on every route, exactly as E-0157 found for the share-code path alone, and the eventual ceiling on what reaches the shader is `ConstrainValue`'s brightness clamp (E-0179), not a `Clamp01`. This also means the clamp block at `0xaa46830`–`0xaa46890` is not exercised by any of the seven in-section call sites, and the correction is worth recording rather than silently dropping (rule 8). A testable consequence is in E-0258/E-0260: `Simple.sat = 0` or a `tint` at `1000` should be reproducible from a code alone, with no UI round trip needed.
- **Relates to**: H-1, H-2, H-4; Q-1, Q-2, Q-5; E-0044, E-0046, E-0157, E-0160, E-0161, E-0179, E-0258; issue #138

### E-0258: The Simple group's saturation field is the only frame-wide chroma control: `key.w = (Simple.sat − 1) + w1·(Mid.sat − Dark.sat) + w2·(Bright.sat − Mid.sat)`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0240, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), `il2cpp` (`ColorKey.GetRuntimeKeyValue` `0x9983720`, `BCGSColorGradingSetting.ApplyMasterOnRuntimeData` `0x998337c`, `CalculateShaderUniformData` `0x9983504`); E-0050's Uber fragment for the consumption; `scripts/color_key_fold.py --selftest`
- **Method**: Same reads as E-0256/E-0257 with the `.w` lane traced separately on both sides of the boundary: `GetRuntimeKeyValue` writes `.w` from the `sat` argument untouched, `ApplyMasterOnRuntimeData` adds `master.sat − 1` to it, and `op_Subtraction` then differences the three folded keys. The shader side is E-0050's `Ls = L*k.w - L; rgb = rgb*k.www - Ls`, re-derived algebraically and checked numerically.
- **Observation**: `GetRuntimeKeyValue`'s tail shows `.w` passing through unchanged while the three colour lanes get the band's `1 + bri` and `L601` factors:
  ```
  09983764  fdiv  s1, s4, s1        ; 1/L601
  09983774  ldp   s0, s3, [x0, #0x20]   ; s0 = brightness, s3 = saturation
  09983778  fadd  s4, s0, s4        ; 1 + brightness
  09983784  stp   s0, s1, [x0, #0x30]   ; runtime rgb
  0998378c  stp   s2, s3, [x0, #0x38]   ; runtime b, runtime .w = saturation
  ```
  `ApplyMasterOnRuntimeData` ends `fadd s3, s8, s4` with `s4 = master.sat − 1` (`fmov s4, #-1.0` at `0x9983450`), i.e. `out.w = in.w + Simple.sat − 1`, the same scalar for every band. Therefore, with the three bands at the neutral `1000`, `key.w` is `Simple.sat/1000` at every luma and for every pixel: `scripts/color_key_fold.py` asserts `key.w = 0.000, 0.250, 0.500, 1.000, 1.500, 2.000` for `Simple.sat = 0, 250, 500, 1000, 1500, 2000` at `L = 0, 0.5, 1`. Band saturations enter only through the two luma masks: `mid_sat = 0, dark_sat = 1000, bright_sat = 2000` gives `key.w = 1.0 → 0.0 → 0.0` as `L` goes `0 → 0.5 → 1`.
- **Location**: `0x9983760`–`0x9983790`; `0x9983444`–`0x9983474`; `0x9983504`–`0x9983690`
- **Interpretation**: The panel's Simple `Saturation` slider is the game's global chroma control and nothing else is: `0` is a grey frame (E-0259), `1000` leaves chroma as the bands decide it, and above `1000` chroma is amplified — with `2000` (`ConstrainValue`'s ceiling, E-0179) doubling the pixel's distance from its own luma. The three bands' saturations can only move `key.w` where their masks are non-zero, so on the default Range the ceiling is effectively "Simple ranges over the frame, bands range over the bands". Filter Lab's §2.2 model has this inverted: it applies every group as its own `lerp` toward the swatch, so its Simple group adds a *tint*, while the code's Simple hue/tint is a frame-wide colour multiply that tints greys too (Arena PR #140's E-0244 (withdrawn on review, not ported)). Consequences and a lowest-risk calibration test are in E-0259 to Arena PR #140's E-0244 (withdrawn on review, not ported).
- **Relates to**: H-6, H-7, H-8; Q-2, Q-3; E-0044, E-0046, E-0050, E-0176, E-0178, E-0179, E-0256; T-42; issue #138; FILTERLAB_MODEL.md §3 H-6

### E-0259: `key.w = 0` pins the grade to a grey at the pixel's own luma, so two iso-luma colours leave the grade identical
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0241, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (E-0256's hash); E-0050's Uber GLES3 fragment (A-1.4); `scripts/color_key_fold.py --selftest`
- **Method**: Substituted `k.w = 0` into E-0256's identity `out = k.rgb·((1 − k.w)·L + k.w·pixel)` and checked it numerically on the model, with the white point off so that no other stage can tint.
- **Observation**: At `k.w = 0` the pixel term vanishes and `out = k.rgb·L`, which depends on the pixel only through its Rec.709 luma. In the model, `Simple.sat = 0` with the three bands neutral gives `key.w == 0` at every luma, and the two colours `(0.60, 0.30, 0.10)` and the grey of the same luma `(0.34939, 0.34939, 0.34939)` both leave the grade as `(0.3494, 0.3494, 0.3494)`. A non-neutral band does not restore the pixel term: with `Simple.sat = 0` and `Midtones` at `hue 333, tint 1000, sat 2000` the `(0.5, 0.5, 0.5)` grey leaves as `(0.0006, 0.2873, 0.0001)`, i.e. the band's own colour times the luma, not the pixel's.
- **Location**: E-0050's grade block; model in `scripts/color_key_fold.py`
- **Interpretation**: At the bottom of the Simple saturation slider the grade stops being "a tint on the image" and becomes "the image's luminance, painted with the band colours", which is why a band still colours a frame whose Simple saturation is zero. Any in-game or Filter-Lab test that expects `Simple Saturation 0` to disable the filter is wrong; the prediction is a monochrome frame whose shadows/midtones/highlights still carry the band hues. This is the cheapest L4 test in this batch: a code with `Simple.sat = 0` and one band at a strong hue should show that hue in its luma range and nowhere else, with no trace of the scene's own colours anywhere.
- **Relates to**: H-6, H-8; Q-2; E-0050, E-0176, E-0178, E-0258; issue #138

### E-0260: A band tint is a per-channel multiply, so `tint` at 1000 crushes every channel off the swatch and only a swatch's own direction survives
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0242, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so` (E-0256's hash), `ColorKey.GetRuntimeKeyValue` `0x9983720`; `UnityEngine.Color.HSVToRGB` `0xaa46700`; `scripts/color_key_fold.py --selftest` and `scripts/color_key_fold.py`
- **Method**: Read `GetRuntimeKeyValue`'s colour lanes (the `fdiv`/`fmul` chain at `0x9983734`–`0x9983770`) and the `hdr = true` path of `HSVToRGB` (`0xaa46850`–`0xaa46890`, E-0157), then evaluated the model on equal-luma greys.
- **Observation**: The stored key colour is `HSVToRGB(H, S, 1)` with exactly one channel at `1` and one at `1 − S` for any hue in a sector (`hue 0, tint 1000` → `(1, 0, 0)`; `hue 500, tint 1000` → `(0, 1, 1)`; `hue 250, tint 1000` → `(1, 1, 0)`), so `S = 1` leaves no channel of the complement. Multiplying a grey by that colour and then applying ACES + `pow(1/2.2)` (E-0051) gives, in 8-bit display levels: `Midtones hue 0 tint 1000` turns grey `0.30` into `(93, 2, 2)` and grey `0.80` into `(160, 2, 2)`; `hue 0 tint 800` gives `(118, 39, 39)` and `(185, 79, 79)`; `hue 500 tint 1000` gives `(2, 151, 151)` and `(2, 210, 210)`; `hue 250 tint 1000` gives `(106, 154, 2)` and `(174, 212, 2)`.
- **Location**: `0x9983734`–`0x9983770`; `0xaa46850`–`0xaa46890`
- **Interpretation**: A band's `tint` is a **colour multiply**, not a hue rotation: at `1000` the two off-swatch channels are driven to zero, and no amount of later ACES or gamma brings them back, so a strongly tinted band cannot be a subtle grade. It also explains the "swatch channel stronger than a plain hue wheel" observation in Filter Lab §2.3 (E-0003): a wheel swatch such as orange `(1, 0.75, 0)` keeps both non-dominant channels, whereas the game's triples have exactly one channel at `1 − S` and the third at `0`, so a *measuring* fit over a tinted frame recovers a de-saturated, hue-preserving version of the triple. For the preview the practical consequence is that `tint` above roughly `0.4` should be shown as clipping, because the model's numbers are already near the 8-bit floor at `tint 1000`.
- **Relates to**: H-4, H-5; Q-2, Q-3; E-0046, E-0050, E-0157, E-0180, E-0256; issue #138; FILTERLAB_MODEL.md §2.3

### E-0261: The Simple group's hue/tint is a frame-wide per-channel multiplier: it tints greys and scales every patch by the same ratio
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #140, where it was E-0243, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (E-0256's hash), `ApplyMasterOnRuntimeData` `0x998337c`, `GetRuntimeKeyValue` `0x9983720`; `scripts/color_key_fold.py --selftest`
- **Method**: Read the master product chain at `0x9983404`–`0x9983474`, then checked the model: the same master factor multiplies all three band keys (E-0178), so it factors out of `key0`, `key1Delta` and `key2Delta` altogether.
- **Observation**: `ApplyMasterOnRuntimeData` multiplies by `master.colour.rgb` directly (`fmul s0, s0, s5` with `s5 = master[+0x10]`), by `1 + master.bri` (`fadd s3, s4, s3`) and by the white point over its Rec.601 luma — with no `L601(master.colour)` factor, unlike a band key, which carries its own `L601` (E-0046). In the model the master multiplier is identical for all three bands, so it comes out of the interpolation: the neutral code with `Simple hue 45, tint 1000` turns a `0.10` grey into `(0.10, 0.027, 0.0)` and a `0.60` grey into `(0.60, 0.162, 0.0)`, ratios `(6.0, 6.0, 0.0)`; `hue 500, tint 500` turns them into `(0.05, 0.10, 0.10)` and `(0.30, 0.60, 0.60)`, ratios `(6.0, 6.0, 6.0)`.
- **Location**: `0x9983404`–`0x9983474`
- **Interpretation**: The Simple group is the one place in the grade that behaves like a colour filter in the photographic sense: a flat per-channel gain over the whole frame, applied before the tone curve, so it lifts or crushes each channel proportionally and tints neutral objects. Everything the three bands do is on top of it. This is worth stating because the panel gives Simple the same four controls as a band: three of them (hue, tint, brightness) are a global colour/exposure multiply, and the fourth is the global chroma scale (E-0258). A preview that treats Simple's `tint` as a chroma weight gets the greys wrong, which is the largest single-model error the Filter Lab fit cannot see on a frame with no large neutral patches.
- **Relates to**: H-4, H-5, H-7; Q-2; E-0046, E-0178, E-0209, E-0258; issue #138

### E-0262: `TonemappingRT` exists only while `flags & mask & 0x40800000` survives, and only bit 23 of that mask is fed by a field (`CheckSupportSGSR`'s `+0x71e`, ANDed with `!UseQNSS`); a plain match frame creates no 8-bit sRGB intermediate
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; Arena.ai Agent Mode); ported to PR #109 from Arena PR #145, where it was E-0258, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `scripts/chain_flag_bits.py` (16 asserts, all passing) over the repo's existing `Bin` reader (LIEF through PT_LOAD, E-0061 XOR `0x9E` page rule, method-pointer table at `0xf4c9848`), Capstone 5.0.7. Method and field names from `global-metadata.dat` method rows (`+0x14` is `declaringType`) and from the class's own one-instruction `get_`/`set_` accessors; the `TonemappingRT` name from the string-literal list `0xd443` that `UpdateEffectRT` primes (E-0062's list plumbing).
- **Observation**: `UpdateEffectRT` (`0x9a1b9d0`) ANDs two words, tests the mask, and only then creates the RT into `chain+0x168`:
```
09a1c628  ldr  w8, [x19, #0x1a8]     ; flags
09a1c62c  ldr  w9, [x19, #0x1b0]     ; disable mask
09a1c634  and  w8, w8, w9
09a1c638  mov  w9, #0x40800000
09a1c63c  tst  x8, x9
09a1c640  b.eq #0x9a1c66c            ; no TonemappingRT
09a1c650  ldr  x4, [x8, #0xc10]      ; literal 0x10574c10 = "TonemappingRT"
09a1c65c  mov  w5, wzr               ; format 0 (ARGB32)
09a1c660  mov  w6, #1                ; read/write 1
09a1c664  bl   #0x9a14a54            ; CreateRT
```
`UpdateFlag` (`0x9a1e638`) is the only method that builds `+0x1a8` field by field; it starts from zero (`str xzr` at `0x9a1e694`) and ORs one bit per boolean. Of the 30 bits it can set, bits 22 and 23 are the only ones inside `0x40800000` (the other writers of the word are whole-word assignments in `SetEffectType` `0x9a1edf8`, `UpdateParam` `0x9a322a8` and `DoVRSCalc` `0x9a4f1cc`):
```
09a1e990  mov  w9, #0x400000        ; bit 22, ORed whenever the capture branch above is taken
09a1e994  ldrb w10, [x19, #0x71e]   ; CheckSupportSGSR wrote it
09a1e998  orr  x8, x8, x9
09a1e9a0  ldrb w9, [x19, #0x730]    ; get_UseQNSS
09a1e9a4  cmp  w9, #0
09a1e9a8  cset w9, eq
09a1e9ac  ubfiz x9, x9, #0x17, #0x20   ; bit 23 = (+0x71e != 0) && (UseQNSS == 0)
```
The mask word `+0x1b0` is `~0` in `.ctor` (`0x9a0c560`-`0x9a0c568`) and is only ever ANDed, by `InitializeSupport` (`0x9a106e0`), with six `GetDisableMask(n)` results for `n = 1, 2, 0xc, 0xf, 0x11, 8`; `GetDisableMask` (`0x9a163b4`) returns `mvn(1 << n)` unless a hotfix delegate answers. Writers of the fields: `+0x71e` and `+0x71f` only `CheckSupportSGSR` (`0x9a117fc`, `0x9a11808`), `+0x71c` only `set_UseGrabCamera` (`0x9a4a4b4`), `+0x730` only `set_UseQNSS` (`0x9a4a8e4`, which also sets dirty byte `+0x1a1`).
- **Location**: VAs above; `+0x168` = `TonemappingRT`, `+0x1a8` = flags, `+0x1b0` = disable mask, `+0x140` = currentRT
- **Interpretation**: The 8-bit sRGB intermediate is gated by **the spatial upscaler and a frame-rate-control path, not by any colour effect**. SGSR off and FRC off leaves the mask test at zero, and Uber then renders straight to `CameraTarget` (E-0215). E-0215's quantisation therefore applies only to the SGSR and FRC configurations; the grade arithmetic is unchanged either way. `+0x71e` is `CheckSupportSGSR`'s answer — its callees are `IsEnableSuperResolution`, `GetSuperResolutionScale`, `IsExtremeQualityUpscale` and `get_EnableSGSR` — so it reads as "vendor super-resolution is on", and bit 23 additionally requires QNSS to be off because the two upscalers are exclusive. Still open: whether any device or quality preset enables SGSR by default (a runtime setting), what `+0x330` disables (its only writers are `StartUICapture`/`EndUICapture`), and the `+0x188`/`+0x18c` RT size fields passed into `CreateRT`.
- **Relates to**: Q-2, Q-4; H-3; E-0051, E-0168, E-0169, E-0213, E-0215, E-0224; T-45, issue #144

### E-0263: `PostFinalPass` picks one of six tails, and only the four upscaler/FRC tails render Uber into `TonemappingRT`; the BCGS uniform upload is not in the final pass at all but in `UpdateParam`, next to `SetACESParam`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #145, where it was E-0259, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/chain_flag_bits.py` steps 1 and 5, plus a direct-`bl` caller scan (`Bin.callers`) over the decoded `il2cpp` section; Capstone 5.0.7 on plain pages. Method names from the metadata rows.
- **Observation**: `CODPostEffectChain.PostFinalPass` (`0x9a2c00c`) draws Uber once and then hands the frame to one of six tails, chosen in this order:
```
09a2c05c  bl   #0x9a1de94       ; get_UseUber - false returns without drawing
09a2c0d0  ldrb w8, [x20, #0x730]  ; UseQNSS  -> DoPostFinalPassWithQNSS (0x9a4143c)
09a2c108  ldrb w8, [x20, #0x71e]  ; SGSR     -> +0x71f ? WithBlit (0x9a41f34) : WithSGSR (0x9a4211c)
09a2c158  bl   #0x9aa0f78       ; get_isFRCDualOn -> WithFRC (0x9a423f4)
09a2c164  bl   #0x9a1e124       ; HasPostUberEffect, one level down
09a2c1b0  b    #0x9a427f0       ; else plain DoPostFinalPass
```
Plain `DoPostFinalPass` (`0x9a427f0`) renders Uber to `mDeviceTarget` (`+0x18`, `orr x2, x8, #0xffffffff00000000` at `0x9a424e4`) unless `HasPostAllEffect()`/`HasPostUberEffect()`/SMAA is set, in which case it goes through `GetNextRT()`. `HasPostUberEffect` has six callers, all in this family. `TonemappingRT` (`+0x168`) is read only by these tails and created only under E-0262's mask. Separately, `GameEngine.SceneSetting.SetBCGSParam` (`0x9965324`) has six callers, and the chain's live one is `CODPostEffectChain.UpdateParam` (`0x9a31c60`), which uploads the ACES and BCGS uniforms in sequence:
```
09a31f7c  bl   #0x99631ec       ; SetACESParam
09a31f84  bl   #0x9a16714       ; GetBCGS
09a31fb8  bl   #0x9965324       ; SetBCGSParam
```
Nothing in the `DoPostFinalPass*` bodies calls either setter; they consume the materials Uber was already given (`UpdateParam` also reads `get_Bloom`'s fields at `0x9a321e8`-`0x9a32238`). `UpdateParam` opens by ANDing `+0x1a8` with `+0x1b0` and testing bit 14 (`tbz w10, #0xe` at `0x9a31cb4`), so the upload sits behind a flag gate.
- **Location**: VAs above
- **Interpretation**: Because the grade and the tone curve are uploaded before the final pass, the choice of tail cannot change the grade's inputs — it only changes where the finished pixels land (E-0215's encode/decode cancel). That is the answer to T-45 as asked: bits `0x40800000` are an upscaler/FRC routing switch, not a colour-filter switch. The correction worth carrying is that E-0215/E-0168's "final pass" framing is one level late: the uniforms are set in `UpdateParam`, so any future question about which bits gate the grade belongs in `UpdateParam`, not `PostFinalPass`. New narrow question for the board: which of the ~30 `UpdateFlag` bits gates the `SetACESParam`/`SetBCGSParam` sequence. The entry gate is bit 14, which `UpdateFlag` feeds from `+0x498` (a byte with no one-instruction accessor, so its field name is unread).
- **Relates to**: Q-4; H-3; E-0050, E-0168, E-0215, E-0216; T-45, issue #144

### E-0264: The four `CODPostEffectChain` FullScreenRed methods sit on one page that is stored at `+0x10000` without XOR, so reading them at their VA returns a different, plausible-looking routine
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #149, where it was E-0254, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-0, Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Decoded 4 KiB at each method entry for every `(shift, XOR)` placement — file offset `VA + k·0x10000` for `k = -3…7`, each with and without E-0061's XOR `0x9E` — and kept the placement whose entry bytes are a real prologue. `scripts/fullscreen_red_bcgs.py` (`resolve_shift`) automates this, asserts a single winner per page, and fails rather than guessing.
- **Observation**: Page `0x9a4f000` is stored at file offset `0x9a5f000`, **plain** (no XOR). Decoded at its own VA it yields `ldp x30,x27,[sp,#0x20]; add sp,sp,#0x70; b #0xd1ced5c` — the epilogue of a different routine, because the bytes at `0x9a4f000` are the page that belongs at VA `0x9a5f000`. Correctly placed, the same addresses give `str d12,[sp,#-0x50]!` at `0x9a4f7a8` (`GetFullScreenRedBCGS`) and `sub sp,sp,#0x50` at `0x9a4fb4c` (`SetFullScreenRedEffect`). The four red methods `0x9a4f7a8`, `0x9a4fa28`, `0x9a4fb4c`, `0x9a4fc54` share the page and the shift; `GetBCGS`'s page `0x9a16000` needs no shift.
- **Location**: file offset `0x9a5f000`–`0x9a5ffff` ↔ VA `0x9a4f000`–`0x9a4ffff`
- **Interpretation**: The relocation is per 4 KiB page, as E-0216 and E-0249 describe. What is new here is that the mis-placed read is *not* obviously garbage: it is real code from the next page, with every branch landing inside the same 4 KiB, so a "does this decode sanely" check passes and only the prologue shape and the branch topology separate the two. That is why E-0216 records three candidate pages for this region and disassembled one. Nothing in E-0216's conclusions changes: it read the correctly placed copy.
- **Relates to**: Q-0, Q-2; E-0061, E-0185, E-0211, E-0216, E-0249; T-46; issue #143

### E-0265: `GetFullScreenRedBCGS` copies the active BCGS into a chain-owned object at `CODPostEffectChain+0x928` and never writes through the BCGS it is given
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #149, where it was E-0255, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); `BCGSColorGradingSetting.CopyFrom` `0x9984028`, `ColorKey` copy `0x9984128`, `BCGSColorGradingSetting..ctor` `0x9982cf0`
- **Method**: Capstone 5.0.7 with E-0061's page rule and E-0264's placement. `scripts/fullscreen_red_bcgs.py` (checks 2, 2b) enumerates every memory store in the body and asserts the full set; the `bl` targets are resolved through the method-pointer table. A second view was taken of the same routine's second copy at `0x9a4dfa8` (reached by `bl 0x9a4dfa8` at `0x9a4f7b4`).
- **Observation**: On entry `x19` is the chain and `x20` is the BCGS the chain resolved (profile `+0x20` or `m_OverrideBCGS`). If `[x19+0x928]` is null the body allocates one, constructs an empty `BCGSColorGradingSetting`, calls `CopyFrom(source = x20)` and stores the result at `+0x928`. The body has exactly eight memory stores, and none of them targets `x19` or `x20`:
```
9a4f7a8  str  d12, [sp, #-0x50]!     ; 6 frame spills
9a4f7ac  stp  d11, d10, [sp, #8]
9a4f7b0  stp  d9, d8, [sp, #0x18]
9a4f7b4  str  x30, [sp, #0x28]
9a4f7b8  stp  x22, x21, [sp, #0x30]
9a4f7bc  stp  x20, x19, [sp, #0x40]
9a4f7e0  strb w8, [x21, #0xf0b]      ; one-byte lazy-init flag in .data
9a4f820  str  x21, [x22]             ; x22 = this+0x928, the new copy
```
`CopyFrom` then deep-copies: four `ColorKey` copies at `+0x18/+0x28/+0x30/+0x38` (`0x998405c`–`0x9984098`), then `masterTemperature` (`+0x20`) and a dirty byte (`+0x11`). The `ColorKey` copy (`0x9984128`) moves the 16 bytes at `+0x10` and the four floats at `+0x20/+0x24/+0x28/+0x2c`, so the keys are separate objects, not shared references.
- **Location**: VAs `0x9a4f7a8`–`0x9a4f980`, `0x9a4dfa8`; `0x9984028`–`0x9984178`; `CODPostEffectChain+0x928`
- **Interpretation**: This answers T-46's first half: the red variant is a *derived* setting, not an edit of the one a share code or plan selected. `m_OverrideBCGS`, the profile's `BCGS` and the stored `MP_/DMZ_PlanProfiles` values keep their own numbers, which is what lets the look come back untouched when the effect clears. The copy also carries the whole `BCGSColorGradingSetting`, not just the four uniforms, so the red grade passes through the same `CalculateShaderUniformData`, `ConstrainKeys` and `ApplyMasterOnRuntimeData` as any other BCGS (E-0176 to E-0178) rather than being a shader-side special case.
- **Relates to**: Q-2, Q-4; E-0046, E-0171, E-0212, E-0216, E-0264, E-0266, E-0268; T-46; issue #143

### E-0266: While the effect is enabled `GetBCGS` and both `SetBCGSParam` copies use the red-derived copy instead of the share-code or plan BCGS; the copy is allocated once but refreshed from the live BCGS on every call
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #149, where it was E-0256, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); `CODPostEffectChain.GetBCGS` `0x9a16714`; first `SetBCGSParam` copy `0x9965324`
- **Method**: Capstone 5.0.7 on the plain page `0x9a16000` and on E-0264's placed page `0x9a4f000`; `scripts/fullscreen_red_bcgs.py` checks 1 and 3 assert the tail call, the cache guard and its branch target. The first `SetBCGSParam` copy was read for a second route to the same question.
- **Observation**: After the profile and override tiers, `GetBCGS` branches on `+0x930` and tail-calls the variant, whose return value becomes its own:
```
9a167fc: ldrb w9, [x19, #0x930]   ; m_FullScreenRedEffectEnabled
9a16800: cbnz w9, #0x9a16944
9a16944: mov  x0, x19             ; this = the chain
9a1694c: mov  x1, x8              ; the BCGS that won the first two tiers
9a16954: b    #0x9a4f7a8
```
Inside the variant the guard skips only the allocation: `9a4f7f8 ldr x21,[x19,#0x928]; cbnz x21, #0x9a4f868`, and the `CopyFrom` call is at `0x9a4f874`, i.e. *after* the branch target, so both paths reach it. The slot is written once (`str x21,[x22]` at `0x9a4f820`), and the store is followed by the conditional static-flag-and-call sequence at `0x9a4f82c`–`0x9a4f85c` that matches IL2CPP's field write-barrier shape (an inference from the pattern, not a symbol). The first `SetBCGSParam` copy reaches the same result by an independent route — `ldrb w8,[x21,#0x930]; cbz w8, <use the cached x20>; bl 0x9a16714` at `0x9965420`–`0x9965434` — so the red copy is what both the CPU uniform upload and the chain consume while the flag is set.
- **Location**: VAs `0x9a167fc`–`0x9a16954`, `0x9a4f7f8`–`0x9a4f878`, `0x9965420`–`0x9965434`
- **Interpretation**: T-46's second half resolves as "replaces while active, restores when it clears", and the replacement is not a snapshot: because `CopyFrom` runs on every pass, a plan change, share-code import or quality change *is* picked up while the effect is on — it is re-derived from the new BCGS and then re-tinted each frame. Two consequences follow for a preview. The red look is a pure function of the live BCGS plus `(red, lift)` computed below, so it can be modelled as a transform of whatever code is selected rather than as a separate style. And because the derived object carries the whole setting (E-0265), the red frame still respects the plan's Range positions and white balance; only the four keys are rewritten.
- **Relates to**: Q-2, Q-4; E-0171, E-0190, E-0192, E-0212, E-0216, E-0264, E-0265, E-0267, E-0268; T-46; issue #143

### E-0267: The red grade lerps the master and all three band keys toward a fixed `(1, 0.20, 0.16)` colour by `red` and toward zero saturation by `red`, and their brightness toward `lift`; `masterTemperature` and the Range fields are untouched
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #149, where it was E-0257, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); `ApplyFullScreenRedKey` `0x9a4fc54`; `UnityEngine.Color.Lerp` `0xaa45ebc`; `UnityEngine.Mathf.Lerp` `0xaa69808`; `.rodata 0x3be040`, `0x3be588`
- **Method**: Capstone 5.0.7 with E-0264's placement. Both Unity helpers were confirmed by their bodies, not by name lookup: `0xaa69808` is `b + (a−b)·clamp01(t)` (`fsub`, `fcmp`/`fcsel` clamp, `fmadd`), and `0xaa45ebc` is a four-component lerp taking `s0..s3` and `s4..s7` with the factor on the stack. `scripts/fullscreen_red_bcgs.py` check 4 asserts the seven argument repacks, each argument position from the window before each call, and that `+0x10`, `+0x18`, `+0x20`, `+0x24` are the body's only object stores.
- **Observation**: Four calls, one per key (`copy+0x18` master, `+0x28` dark, `+0x30` middle, `+0x38` bright), each passing the same seven floats. At the first call site the caller builds the target colour from an immediate and two `.rodata` floats, then stores its own log entry:
```
9a4f8b8: ldr  s8, [x8, #0x40]      ; 0x3be040 = 0.20000
9a4f8bc: ldr  s9, [x9, #0x588]     ; 0x3be588 = 0.16000
9a4f8c8: fmov s0, #1.00000000      ; arg0 = 1.0
9a4f8cc: fmov s3, #1.00000000      ; arg3 = 1.0
9a4f8d0: fmov s1, s8               ; arg1 = 0.20
9a4f8d4: fmov s2, s9               ; arg2 = 0.16
```
and passes `arg4 = [chain+0x934]`, `arg5 = [+0x938]`, `arg6 = [+0x93c]`. Inside the callee (`s14..s8` = `arg0..arg6`), the only object stores are:
```
9a4fcf0: stp  s0, s1, [x19, #0x10]  ; colour = Color.Lerp(colour, (s14,s13,s12,s11), s9)
9a4fcfc: stp  s2, s3, [x19, #0x18]
9a4fd30: str  s0, [x19, #0x20]      ; brightness = Mathf.Lerp(bri, s10, s9)
9a4fd4c: str  s0, [x19, #0x24]      ; saturation = Mathf.Lerp(sat, s8, s9)
```
- **Location**: VAs `0x9a4f8b8`–`0x9a4f934`, `0x9a4fc70`–`0x9a4fd50`; `.rodata` `0x3be040`, `0x3be588`
- **Interpretation**: Writing `r = red` (`+0x934`, clamped to `[0,1]`), `l = lift` (`+0x938`) and `c0 = (1, 0.20, 0.16)`, each of the four keys is rewritten as `colour ← lerp(colour, c0, r)`, `brightness ← lerp(brightness, l, r)`, `saturation ← lerp(saturation, 0, r)`. Because every key is pulled toward the *same* colour by the same `r`, `key1Δ` and `key2Δ` shrink toward zero while `key0` moves toward `c0 · l` — the grade flattens and shifts orange-red regardless of what the share code asked for, which is the behaviour a "reduced to critical health" look needs. Three consequences for the model: (a) band-selective reddening is impossible on this path, so no plan or share code can survive it; (b) the target is a fixed constant, not the frame's own colour, so the result is independent of the scene; (c) `rolloff` (`+0x93c`, `arg6`) is loaded into `s8` and never used — the saturation endpoint is a hard `0` — so it is dead on this path. `masterTemperature`, the four Range fields and the luma fields are not read or written here, so white balance and band positions survive the copy unchanged.
- **Relates to**: Q-2, Q-3, Q-4; E-0046, E-0176, E-0178, E-0184, E-0265, E-0266; T-46; issue #143

### E-0268: The red variant is reachable only from a `Recreation.Bar` controller, not from the share-code or Customize Color code; A-2 ships the same method set but its pages did not decode, so the cross-build check is open
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #149, where it was E-0258, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-4, Q-6
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`); A-1.9 and A-2.6 `global-metadata.dat`
- **Method**: Whole-section `bl` scan for callers of `SetFullScreenRedEffect` (`0x9a4fb4c`), `SetPostChain_RedEffect` (`0xb692634`), `GetFullScreenRedBCGS` (`0x9a4f7a8`) and `ApplyFullScreenRedKey` (`0x9a4fc54`), with E-0264's per-page placement applied to every candidate hit. For A-2, method rows were resolved through its own relocated pointer table, found as the largest contiguous 8-byte-stride relocation run below `0xf600000` (base `0xe9b46e0`; row 160392 → `0xf3af5f8`), and each of its pages was then probed at every `(shift, XOR 0x19 / XOR 0x9E)` placement.
- **Observation**: In A-1, `SetFullScreenRedEffect` has exactly one caller, `SetPostChain_RedEffect`, which is called only from `OnEnable` (`0xb692534`) and `OnDisable` (`0xb692a18`); `GetFullScreenRedBCGS` has no direct caller and is reached only by the tail `b` of `GetBCGS`; `ApplyFullScreenRedKey`'s four call sites are all inside `GetFullScreenRedBCGS`. No share-code, plan or `BRColorLab` method appears anywhere in that call set. A-2's metadata carries the same five names in the same method-index neighbourhood (rows 160390–160393 plus a second `SetFullScreenRedEffect` at 194714), and its pointer table resolves the same row to `0xf3af5f8`; no placement of A-2's page `0xf3af` yielded more than ten decodable instructions under either key, so **A-2's bytes were not read**.
- **Location**: A-1 VAs above; A-2 `0xf3af5f8`, A-2 pointer-table base `0xe9b46e0`
- **Interpretation**: Within A-1 the red variant is outside the user's colour-filter path, so it cannot silently alter a share code or a saved plan — the copy protects the stored values (E-0265) and nothing in the filter UI can set the flag (E-0266). What it displays is *not* settled by these names: the only trigger is a `Recreation.Bar` UI controller toggling the camera chain at enable/disable time, and a class name is not evidence of what a scene shows, so this entry claims reachability only, not a visible outcome. A-2 shipping the same method set makes an identical body likely on the E-0206/E-0207 pattern, but that stays an inference until its pages are placed; the failure here is a placement problem, not an absence of the code.
- **Relates to**: Q-4, Q-6; E-0171, E-0192, E-0206, E-0207, E-0264, E-0265, E-0266, E-0267; T-46; issue #143

### E-0269: `BRColorLabController.Init` and `CheckPlanProfile` overwrite `+0xf0` via pre-indexed write-barrier stores from `GetCurrentModePrefix` (`"MP_"`, `"DMZ_"`, `""`), giving MP, BR and DMZ 15 separate `PlanProfiles` stores rather than E-0227's shared `MP_PlanProfiles{n}`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode; ported to PR #109 from Arena PR #150, where it was E-0265, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked on A-2.6 and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: Two independent views on A-1.9/A-1.10 plus cross-build check on A-2.6/A-2.7: (1) `Capstone 5.0.9` disassembly via `scripts/bcgs_uniforms.py` of `GameUI.BRColorLabController` (`TD[14111]`): `.ctor` (`0xbbaa92c`), `GetCurrentModePrefix` (`0xbbaad04`), `GetCurrentGameModeType` (`0xbbaaf80`), `Init` (`0xbbab124`), `CheckPlanProfile` (`0xbbab808`), `GetOnePlanProfileFromLocal_New` (`0xbbaba30`), `OpenPanelForce` (`0xbbae32c`), `SaveCurProfiles` (`0xbbaf16c`); (2) raw ARM64 `STR` bitfield decoding and `metadataUsageLists[0x76f3]` literal extraction in `scripts/brcolorlab_state_audit.py`, plus `LIEF 1.0.0` relocation mapping on A-2.7 (`Init` `0x980b864`, `CheckPlanProfile` `0x980bf48`).
- **Observation**: Beyond `.ctor` (`0xbbaac28`: `str x8, [x9, #0xf0]!` storing `"MP_"`), two runtime entry points overwrite `[this + 0xf0]` using ARM64 pre-indexed stores (`0xf80f0e60` / `0xf80f0d00`, advancing the base register so `x19`/`x8` passes `&this->m_CurrentModePrefix` directly to the IL2CPP GC write barrier `0x409aaf0`):
```
0bbab1dc  bl   #0xbbaad04             ; Init -> GetCurrentModePrefix()
0bbab1e4  str  x0, [x19, #0xf0]!      ; this->m_CurrentModePrefix = prefix
0bbab1ec  bl   #0x409aaf0             ; il2cpp_gc_wbarrier_set_field
0bbab828  bl   #0xbbaad04             ; CheckPlanProfile -> GetCurrentModePrefix()
0bbab838  str  x0, [x8, #0xf0]!       ; this->m_CurrentModePrefix = prefix
0bbab83c  bl   #0x409aaf0             ; il2cpp_gc_wbarrier_set_field
```
`GetCurrentModePrefix` (`0xbbaad04`, metadata usage list `0x76f3`) calls `GamePlay.get_IsInPVPGame()` (`0x71338b4`) and returns `"MP_"` (`[0x105a3860]`) when true; else queries `GameInfo` vtable `+0x710` (the same predicate where `GetCurrentGameModeType` `0xbbaaf80` returns `10`) and returns `"DMZ_"` (`[0x105a3868]`) when true; else returns `string.Empty` (`""` from `System.String` statics `[0x10435b78]->+0x0`, where `GetCurrentGameModeType` returns `2`). All readers of `+0xf0` (`0xbbaba88`, `0xbbae3b4`, `0xbbaedf4`, `0xbbaf1d4`) format `"{0}PlanProfiles{1}"`. A-2.7 emits identical pre-indexed stores at `0x980b91c` (`Init`) and `0x980bf88` (`CheckPlanProfile`).
- **Location**: A-1.10 `lib/arm64-v8a/libunity.so` `0xbbaad04`–`0xbbaf1d4`; A-2.7 `0x980b570`–`0x980bf88`
- **Interpretation**: E-0227 missed the runtime stores to `+0xf0` because pre-indexed `[xReg, #0xf0]!` has a different opcode class (`0xf8000c00`) from unsigned-offset `[xReg, #0xf0]` (`0xf9000000`). Customize Color does not share `MP_PlanProfiles{1..5}` across modes: in-match `Init` and `CheckPlanProfile` switch `+0xf0` between `"MP_"`, `"DMZ_"`, and `""`, addressing the exact same 15 independent `PlayerPrefs` plan slots (`MP_PlanProfiles1..5`, `DMZ_PlanProfiles1..5`, `PlanProfiles1..5`) used by Settings share-code import and export (E-0153, E-0155).
- **Relates to**: Q-1, Q-6; refines E-0227; supports E-0153, E-0155; issue #147

### E-0270: `OnColorProfileChange` suppresses slider callbacks (`Slider.Set(v, false)`) and `SaveToLocal_New` writes all four groups unconditionally, so untouched neutral (`0_0`) groups survive save while any Brightness/Saturation edit in a neutral group saves `Tint` as `0_9`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode; ported to PR #109 from Arena PR #150, where it was E-0266, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, Q-5
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked on A-2.6 and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: `Capstone 5.0.9` disassembly of `BRColorLabView.OnColorProfileChange` (`0x8ce6050`), `GetMasterColorKey` (`0x8ce67f0`), `GetCurAdvanceColorKey` (`0x8ce6910`), `BRColorLabController.RefreshMasterKey` (`0xbbaf710`), `RefreshRangeVector` (`0xbbaf85c`), `RefreshCurAdvanceKey` (`0xbbafad4`), `SaveToLocal_New` (`0xbbafcd0`), `SaveColorKeyToPrefs` (`0xbbb01e8`), and `UnityEngine.Color.RGBToHSV`/`HSVToRGB` (`0xaa46548`/`0xaa46700`); IEEE-754 float32 simulation in `scripts/brcolorlab_state_audit.py`; `rea-agents@6.10.1` (`inspect-with-objdump section_headers`) and `LIEF 1.0.0` cross-check on A-2.7 (`0xbb69d08`, `.rodata` `0x6aa80c`).
- **Observation**: `OnColorProfileChange` clamps `S` from `RGBToHSV` to `[0.01f, 1.0f]` using `.rodata` `0x3be190` (`0x3c23d70a` = `0.009999999776482582f`; A-2.7 `.rodata` `0x6aa80c`) and updates all four zone sliders via `vtable[+0x120]` (`UnityEngine.UI.Slider.Set(float, bool)`) with `w1 = wzr` (`sendCallback = false`):
```
08ce62f4  adrp  x8, #0x3be000
08ce62f8  ldr   s2, [x8, #0x190]      ; 0.01f (0x3c23d70a)
08ce6308  fcmp  s1, s2
08ce630c  fcsel s8, s2, s0, mi        ; clamp(S, 0.01f, 1.0f)
08ce661c  mov   w1, wzr               ; sendCallback = false
08ce6620  blr   x8                    ; Slider.Set(s8, false)
0bbb004c  bl    #0xbbb01e8            ; SaveToLocal_New -> Master
0bbb0064  bl    #0xbbb01e8            ; SaveToLocal_New -> Dark
0bbb007c  bl    #0xbbb01e8            ; SaveToLocal_New -> Middle
0bbb0094  bl    #0xbbb01e8            ; SaveToLocal_New -> Bright
```
`SaveToLocal_New` calls `SaveColorKeyToPrefs` (`0xbbb01e8`) unconditionally for all four groups (`0xbbb004c`..`0xbbb0094`). When a user moves Brightness or Saturation in a neutral (`S = 0`) group, `RefreshMasterKey`/`RefreshCurAdvanceKey` calls `GetMasterColorKey`/`GetCurAdvanceColorKey`, reading back `HueBar = 0` and `TintBar = 0.01f`. In `HSVToRGB(0, 0.01f, 1, true)` (`0xaa46754`), `1.0f - 0.01f` rounds to `0x3f7d70a4` (`0.99000001f`); on save, `RGBToHSV` (`0xaa465d0`) recovers `S = 1.0f - 0x3f7d70a4 = 0x3c23d700` (`0.0099999905f`), and `SaveColorKeyToPrefs` (`0xbbb0308`–`0xbbb030c`: `fmul` by `1000.0f` = `9.9999905f`, `fcvtzs`) stores integer `9`. `RefreshRangeVector` (`0xbbaf85c`) writes only `Range.x`/`Range.y` (`+0x28`/`+0x2c`).
- **Location**: A-1.10 `0x8ce6050`–`0x8ce6a20`, `0xaa46548`–`0xaa46830`, `0xbbaf710`–`0xbbb0310`, `.rodata` `0x3be190`; A-2.7 `0xbb69d08`–`0xbb6a7f0`, `.rodata` `0x6aa80c`
- **Interpretation**: Refining E-0160's parenthetical, `SaveToLocal_New` does not skip unvisited panels; untouched neutral (`0_0`) groups survive save only because `Slider.Set(..., false)` avoids firing change callbacks, leaving `keyColor = (1,1,1)` in `CurProfiles`. Conversely, adjusting Brightness or Saturation alone in any neutral group silently injects a `1%` red tint (`#FFFCFC`, multiplying zone-band Rec.601 luma by `0.99299`) and writes `0_9` (`Tint = 9`, not `10`, due to 7-bit float32 cancellation in `1.0f - 0.01f` plus `fcvtzs` truncation) into `PlayerPrefs` and exported share codes. Adjusting Range handles alone leaves `0_0` intact.
- **Relates to**: H-1, H-2; Q-1, Q-5; refines E-0160, E-0161; issue #147

### E-0271: `RegisterDelegates` wires one shared Reset (`OnResetBtnClick`) and Save (`OnBaseSaveBtnClick`) across Basic and Advanced while `OnAdvancedResetClick`/`OnAdvancedSaveClick` are unwired `ret` stubs, and Reset updates only memory (`m_CleanFlags = 1`) without touching `PlayerPrefs`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode; ported to PR #109 from Arena PR #150, where it was E-0267, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, Q-5
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked on A-2.6 and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: Decoded `metadataUsageLists[0x770a]` (`start = 103654, count = 34` at `0x33ce204`/`0x3565e88` in A-1.9) for `BRColorLabController.RegisterDelegates` (`0xbbac8f0`), disassembled `OnResetBtnClick` (`0xbbb3020`), `OnBaseSaveBtnClick` (`0xbbb3198`), `OnAdvancedResetClick` (`0xbbb335c`), `OnAdvancedSaveClick` (`0xbbb33b0`), and `OnCloseBtnClick` (`0xbbaeae0`) with `Capstone 5.0.9`, and verified on A-2.7 (`0x9813a78`–`0x9813e14`) via `scripts/brcolorlab_state_audit.py`.
- **Observation**: `RegisterDelegates` (`0xbbac8f0`, list `0x770a` pairs `5..33`) binds `view+0x1b0` to `OnResetBtnClick` (`0xbbb3020`) and `view+0x1b8` to `OnBaseSaveBtnClick` (`0xbbb3198`), and never references `OnAdvancedResetClick` (`0xbbb335c`) or `OnAdvancedSaveClick` (`0xbbb33b0`), both of which execute `ret` immediately after the XLua hotfix check (`0xbbb3370`, `0xbbb33c4`; A-2.7 `0x9813dd8`, `0x9813e14`). `OnResetBtnClick` copies `InitColorProfiles` (`+0x98`) into `PlanProfiles{plan}` and `CurProfiles` (`+0xc8`), updates the view, sets `this->m_CleanFlags[CurPlanIndex - 1] = 1` (`+0xe8`), clears the UI unsaved indicator, and tail-calls `RefreshCurrentColorProfile` (`0xbbaeeb8`) with zero `PlayerPrefs` calls:
```
0bbb30ac  ldr   x1, [x19, #0x98]      ; InitColorProfiles
0bbb30b8  bl    #0xbbab5a8            ; CopyProfiles -> PlanProfiles{plan}
0bbb30bc  ldr   x2, [x19, #0xc8]      ; CurProfiles
0bbb30c8  bl    #0xbbab5a8            ; CopyProfiles -> CurProfiles
0bbb30f8  mov   w9, #1
0bbb30fc  strb  w9, [x8, #0x20]       ; m_CleanFlags[plan - 1] = 1
0bbb3128  b     #0xbbaeeb8            ; RefreshCurrentColorProfile
```
- **Location**: A-1.9 `metadataUsageLists[0x770a]`; A-1.10 `0xbbac8f0`–`0xbbae0b4`, `0xbbb3020`–`0xbbb3400`; A-2.7 `0x9813a78`–`0x9813e14`
- **Interpretation**: Basic and Advanced share the same Reset and Save buttons (`OnAdvancedResetClick`/`OnAdvancedSaveClick` are dead stubs). Pressing Reset restores all five style slots of the active plan in memory and live preview (`m_OverrideBCGS`), but does not delete or overwrite `{prefix}PlanProfiles{plan}*` in `PlayerPrefs`. Because Reset also sets `m_CleanFlags[plan - 1] = 1`, closing Customize Color afterward (`OnCloseBtnClick` `0xbbaeae0`, which prompts `OnPreAskSave` only when `m_CleanFlags[plan - 1] == 0`) exits silently without saving, so any previously saved `PlayerPrefs` code for that plan reappears on next `CheckPlanProfile` reload unless the user explicitly clicks Save after Reset.
- **Relates to**: Q-1, Q-5; E-0155, E-0192; issue #147

### E-0272: `SwitchToPanel` overwrites `CurProfiles` from `PlanProfiles{plan}` without saving unsaved slider edits while leaving the prior plan's clean flag `0`, whereas `OnDynamicItemClick` restores the clean flag so base-style-only changes stay marked clean
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode; ported to PR #109 from Arena PR #150, where it was E-0268, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, Q-5
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); cross-checked on A-2.6 and A-2.7 (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: `Capstone 5.0.9` disassembly of `BRColorLabController.SwitchToPanel` (`0xbbac630`), `<RegisterDelegates>m__0..4` (`0xbbb4ab0`–`0xbbb4ad4`), `DirtyProfile` (`0xbbaf4c8`), `SaveCurProfiles` (`0xbbaf16c`), `OnCloseBtnClick` (`0xbbaeae0`), and `OnDynamicItemClick` (`0xbbb2de0`) on A-1.10, cross-checked against A-2.7 (`SwitchToPanel` `0x980cef4`, `OnDynamicItemClick` `0x9813834`) and state-modelled in `scripts/brcolorlab_state_audit.py`.
- **Observation**: Slider/swatch handlers mutate only `CurProfiles[CurProfileIndex]` (`+0xc8`) and call `DirtyProfile` (`0xbbaf4c8`), which sets `m_CleanFlags[CurPlanIndex - 1] = 0` (`+0xe8`) without updating `PlanProfiles1..5` (`+0xa0`..`+0xc0`; only `SaveCurProfiles` `0xbbaf16c` copies `CurProfiles` back into `PlanProfiles{plan}`). Clicking Plan tabs 1..5 (`<RegisterDelegates>m__0..4`) calls `SwitchToPanel(plan)` (`0xbbac630`), which sets `CurPlanIndex = plan` (`+0xd8`) and calls `CheckUpdatePlanProfile` (`0xbbac088`) -> `CopyProfiles(PlanProfiles{plan}, CurProfiles)` without prompting or saving `CurProfiles`. Conversely, `OnDynamicItemClick(idx)` (`0xbbb2de0`) saves `w21 = m_CleanFlags[CurPlanIndex - 1]` before `CheckUpdatePlanProfile` and restores it afterward:
```
0bbb2e2c  str   w20, [x19, #0xd4]     ; CurProfileIndex = idx
0bbb2e58  ldrb  w21, [x8, #0x20]      ; save m_CleanFlags[CurPlanIndex - 1]
0bbb2e5c  bl    #0xbbac088            ; CheckUpdatePlanProfile
0bbb2e64  bl    #0xbbb0670            ; UpdateColorView
0bbb2ea4  strb  w21, [x8, #0x20]      ; restore m_CleanFlags[CurPlanIndex - 1]
0bbb2eb0  b     #0xbbaeeb8            ; RefreshCurrentColorProfile
```
A-2.7 `OnDynamicItemClick` (`0x98138d0` / `0x9813924`) executes the identical `ldrb w21, [x8, #0x20]` / `strb w21, [x8, #0x20]` save-and-restore pair.
- **Location**: A-1.10 `0xbbac088`–`0xbbac740`, `0xbbaeae0`–`0xbbaf560`, `0xbbb2de0`–`0xbbb2eb4`, `0xbbb4ab0`–`0xbbb4ad4`; A-2.7 `0x980cef4`, `0x9813834`–`0x9813930`
- **Interpretation**: `CurProfiles` is a single shared working buffer across all five plans rather than per-tab working state. Switching from Plan A to Plan B without pressing Save overwrites `CurProfiles` with Plan B's last saved/seeded list, discarding Plan A's unsaved slider edits when switching back while leaving Plan A's `m_CleanFlags` byte `0` (so its `*` badge and close-time save prompt still trigger, and confirming that prompt would overwrite Plan A's `PlayerPrefs` with the reverted state). Conversely, switching only a clean plan's base Graphic Style template (`0..4`) leaves `m_CleanFlags` equal to `1`, so closing Customize Color without pressing Save skips `OnPreAskSave` and does not persist the new `ProfileIdx` (field 0).
- **Relates to**: H-1; Q-1, Q-5; E-0156, E-0190, E-0192; issue #147

### E-0273: The Custom Color plan store has exactly 22 integer keys and none of them is a temperature: `masterTemperature` is not read or written by `BRColorLabController`, so a plan or share code carries no white balance
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #152, where it was E-0229, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Rebuilt E-0043's method→code map (42-byte rows, `methodIndex` at `+4`, code = relocated pointer at VA `0xf4c9848 + 8 × methodIndex`, 1,743,329 `R_AARCH64_RELATIVE` addends via lief 1.0.0) and confirmed it reproduces the published VAs (`CalculateShaderUniformData` → `0x9983504`, `SetBCGSParam` → `0x9965324`, `ApplyPlanProfileCode` → `0xbbb17d8`). Listed every method of `GameUI.BRColorLabController` (`TD 14111`, 86 methods) and decoded, for each, the E-0062 literal list named by the `mov w0,#imm` that precedes its one-time `bl 0x446695c` (6-byte headers at `0x33ce204`, 8-byte `{slot, enc}` entries at `0x3565e88`, slot pointer table at `0xf87e880`, literals at `0x108`/`0x82610`). Then scanned the controller's whole code block for stores: `str/stur/stp` with `[Xn, #0x20]`, `#0x24`, `#0x28`, `#0x2c` over `0x0bbaa92c`–`0x0bbb4xxx`, and separately `str s` into any BCGS-shaped object. Capstone 5.0.7, page rule E-0061 on read. Colour-filter scope only.
- **Observation**: The controller's 86 methods carry 45 distinct literal lists holding **36 distinct format keys**. Every one of them is a share-code/plan key or an unrelated Unity log: `{0}_ProfileIdx`, `{0}_Profile{1}`, `{0}{1}_Profile{2}`, `{0}_Range0..3`, `{0}_Master0..3`, `{0}_Dark0..3`, `{0}_Middle0..3`, `{0}_Bright0..3`, `{0}_{1}0..3`, `{0}PlanProfiles`, `{0}PlanProfiles{1}`, `{0}PlanProfiles{1}_ProfileIdx`, and four unrelated strings. **No key contains `Temp`, `Kelvin`, `WhiteBalance` or `MasterTemp`.** The writes the controller does perform are exactly: `SaveToLocal_New` (`0x0bbafcd0`, list `0x770d`) writes `ProfileIdx`, the `{0}PlanProfiles{1}` name, `Range0..3`, then one call per band to `SaveColorKeyToPrefs(prefix, name, "Master"/"Dark"/"Middle"/"Bright", key)`; `SaveCurProfiles` (`0x0bbaf16c`, list `0x770c`) writes only the `{0}PlanProfiles{1}` name. The only float stores into a BCGS in the block are the four `+0x28/+0x2c` luma-range pairs at `0x0bbabc48`, `0x0bbabca0`, `0x0bbabcfc`, `0x0bbabd54` (`GetOnePlanProfileFromLocal_New`). The block holds exactly one `str s …, #0x20`, `0x0bbb0700`, and its base register is the `ColorKey` that `LoadColorKeyFromPrefs` is building (whose own `+0x20` is brightness, E-0188), not a `BCGSColorGradingSetting`. Offset `+0x20` therefore means *brightness* on a `ColorKey` and *masterTemperature* on a `BCGSColorGradingSetting`, and no store in the controller targets the latter.
- **Location**: `global-metadata.dat` TD 14111 literal lists; `libunity.so` `0x0bbaa92c`–`0x0bbb4xxx`; keys listed above
- **Excerpt**:
  ```
  ; BRColorLabController.SaveCurProfiles, list 0x770c (4 entries) - the whole save-tail
  0x0bbaf218: ldr  x1, [x8, #0x8a0]   ; '{0}PlanProfiles{1}'
  0x0bbaf230: bl   #0xbbafcd0         ; SaveToLocal_New
  ; BRColorLabController.SaveToLocal_New, list 0x770d (17 entries)
  0x0bbafe50: ldr  x1, [x8, #0x898]   ; '{0}_ProfileIdx'
  0x0bbaffec: ldr  x1, [x9, #0x8f0]   ; '{0}_Range3'
  0x0bbb0044: ldr  x2, [x8, #0x8f8]   ; 'Master'
  0x0bbb008c: ldr  x2, [x8, #0x910]   ; 'Bright'
  ```
- **Interpretation**: The 22-key store is complete and closed: four Ranges, four groups of four, `ProfileIdx` and the two per-slot names. `masterTemperature` (`BCGSColorGradingSetting+0x20`, E-0188) has no key and no writer anywhere in the controller, so it cannot be carried by a plan or a share code. Which value a loaded plan ends up with is not answered here; the two routes that could supply one are followed in E-0274 and E-0275.
- **Relates to**: H-12; Q-2; E-0046, E-0063, E-0064, E-0172, E-0180, E-0188, E-0191, E-0209; new issue #146 (T-56)

### E-0274: `BCGSColorGradingSetting.CopyFrom` copies all five keys and `masterTemperature`; `ColorKey.CopyFrom` copies the tint colour, brightness, saturation and both luma limits, so a clone carries white balance and luma limits but not the band's `runtimeColor`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #152, where it was E-0230, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: Decoded `0x9984028` (`BCGSColorGradingSetting.CopyFrom`) and `0x9984128` (`ColorKey.CopyFrom`) with Capstone 5.0.7 under E-0061's page rule, reading field meaning from E-0188's layout. Counted call sites with a one-pass `b`/`bl`/`blr` target index over the whole `il2cpp` section (6,578,338 branches, 485,896 named entries), attributing each hit to the nearest preceding method entry.
- **Observation**: The body loads `[this+0x18]` (`masterKey`), `[+0x28]`, `[+0x30]`, `[+0x38]` (the three band keys) and the same four from `source`, calling `ColorKey.CopyFrom` on each pair, then copies `[source+0x20]` → `[this+0x20]` and sets the non-serialized `+0x11` byte. `ColorKey.CopyFrom` moves `q0` from `[src+0x10]` (the 16-byte tint colour) and the four floats at `+0x20`, `+0x24`, `+0x28`, `+0x2c` (brightness, saturation, min luma, max luma). **`ColorKey.runtimeColor+0x30` is not copied.** The null-guarded branch to `0xd062610` is the IL2CPP write-barrier wrapper, not a field copy. The body is reached from **four** direct call sites: `<CopyFrom>m__1` (`0x998d680`), `CopyProfiles` (`0x0bbab68c`), `CheckSinglePlanProfile` (`0x0bbab9cc`) and `CheckUpdatePlanProfile` (`0x0bbac2cc`). `ColorKey.CopyFrom` therefore has exactly the four callers inside this function.
- **Location**: `libunity.so` `0x9984028`–`0x9984124`; `0x9984128`–`0x9984ff4`; call sites above
- **Excerpt**:
  ```
  998405c: ldr  x0, [x20, #0x18]      ; x20 = this,  so [x20+0x18] = this.masterKey
  9984064: ldr  x1, [x19, #0x18]      ; x19 = source, so [x19+0x18] = source.masterKey
  9984068: bl   #0x9984128            ; ColorKey.CopyFrom(this.masterKey, source.masterKey)
  998409c: ldr  s0, [x19, #0x20]      ; source.masterTemperature
  99840a8: str  s0, [x20, #0x20]      ; this.masterTemperature
  ```
- **Interpretation**: A clone is a faithful copy of every look field, white balance included, so `CopyFrom` is a carrier and not a source. That makes the controller's silence in E-0273 decisive rather than incidental: whatever temperature a reloaded plan shows, it arrived through one of the four keys' `CopyFrom` from a value the controller never wrote. Settling *from where* needs the constructor or the pref reader, which E-0275 bounds without closing.
- **Relates to**: H-5, H-12; Q-2; E-0046, E-0178, E-0188, E-0191, E-0273

### E-0275: The share-code import path itself computes no white balance, and the only consumer of the `6500.0f`/`15000.0f` remap constants in the BCGS block is `ApplyMasterOnRuntimeData`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #152, where it was E-0231, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: Same instrument as E-0273 plus a scan of the whole binary for readers of `.rodata 0x3be010` (`6500.0f`, the only occurrence of that float32 anywhere in A-1.10) with `adrp`+`ldr` pairing over `.text` and `il2cpp`; `ApplyPlanProfileCode` (`0x0bbb17d8`) decoded with its E-0062 list (`0x76eb`, 29 entries).
- **Observation**: `ApplyPlanProfileCode`'s list holds only the 22 key templates, `'_'`, the two log formats and the `'{0}_ProfileIdx'`/`'{0}{1}_Profile{2}'` names: **no temperature key and no colour-key math**. Its body does `Split`/`Int32.Parse`/`SetCurrentPlayerInt` pairs, as E-0063 records. Inside the BCGS method block the only load of the remap constants is `0x99833c8` `ldr s0, [x19, #0x20]` plus `0x99833cc`/`0x99833d0` (`ldr s1,[x8,#0x10]`, `ldr s2,[x9,#0x170]`) feeding `WhiteBalanceToColorTemperature` in `ApplyMasterOnRuntimeData` (E-0046, E-0178); `WhiteBalanceToColorTemperature` itself takes its `6500`/`15000` from registers. Every other `0x3be010` reader in the binary is outside the colour-filter path (Unity's colour-temperature UI helpers in `.text` at `0x3228d7c`/`0x39b83fc`, and unrelated IL2CPP bodies). The setting's own initialiser was **not** established. The method row names `.ctor` at `0x9982cf0`, but the bytes there do not decode as a function prologue: the first word is `mov x2, xzr` (`0xaa1f03e2`), the page decodes cleanly at 1,024/1,024 words under XOR `0x9E`, and E-0061's ±`0x10000` probe lands mid-function, so this pass could attribute no field stores to it. The tail target `0x0d0b4fb0` also begins mid-sequence and has no method row. Both are left open rather than guessed.
- **Location**: `libunity.so` `0x0bbb17d8`–`0x0bbb2b08`; `0x99832d8`, `0x998337c`; `.rodata 0x3be010`
- **Excerpt**:
  ```
  99833c8: ldr  s0, [x19, #0x20]      ; masterTemperature
  99833cc: ldr  s1, [x8, #0x10]       ; [0x3be010] = 6500.0f
  99833d0: ldr  s2, [x9, #0x170]      ; [0x3be170] = 15000.0f
  99833d4: bl   #0x99832d8            ; WhiteBalanceToColorTemperature(t, 6500, 15000)
  ```
- **Interpretation**: The import path cannot invent a temperature, so a custom look is graded through whatever `+0x20` its `BCGSColorGradingSetting` already held. The controller never writes it (E-0273) and `CopyFrom` only carries it (E-0274), so the value is set either by an object constructor or by a UI path outside this controller. `+0x20` is not a Kelvin value: E-0172 reads it as a signed offset from 6500 and re-checking the binary32 order here confirms the remap is its own inverse on all five shipped inputs (5800→7415.38→5800, 6200→6892.31→6200, 6500→6500, 6800→6270.59→6800, 7000→6117.65→7000). So a default of `6500.0f` grades neutral and any other shipped value shifts the image, which is why "inherited from the base style" and "constructor default" are not observationally equivalent. A derived magnitude, so the size of the remaining risk is known: across the five shipped values E-0209's per-channel multipliers spread by at most 1.11x in red and 1.20x in blue, which through the shader's `pow(1/2.2)` is about +20/255 on a display value of 0.9 and +11/255 at mid grey, with values near white clipping instead of rising. That is visible but second-order against the code's own `key.rgb` and `key.w` terms, which move a channel across the full 0–255 range (FILTERLAB §6.1). Whether the class constructor or the pref reader does exactly that was not read in this pass, because the `.ctor` candidate `0x9982cf0` is a stub whose real body is at `0x0d0b4fb0`, a VA with no method row, and that page is not shifted (E-0061's ±0x10000 probe lands mid-function at both `0x9982cf0` and `0x9992cf0`). This is a **bounded** negative: the instrument proves the controller and the import path are silent, not that no setter exists anywhere. It narrows E-0216's "a share code reaches only the four BCGS uniforms".
- **Relates to**: H-12; Q-2; E-0050, E-0063, E-0168, E-0172, E-0188, E-0209, E-0216, E-0273, E-0274

### E-0276: In `CheckUpdatePlanProfile` the freshly built prefs object is the `CopyFrom` *source*, not the destination, so a custom plan's white balance is the constructor default while a base style keeps the shipped style's value
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #152, where it was E-0232, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: Same one-pass branch index as E-0274; queried the target `BCGSColorGradingSetting..ctor` (`0x9982cf0`) and attributed each hit to its containing method. Separately scanned all of `0x0bbaa92c`–`0x0bbb4xxx` for `str`/`stur`/`stp` with a memory displacement of `0x20` on a non-stack base register (Capstone 5.0.7, E-0061 page rule).
- **Observation**: `BCGSColorGradingSetting..ctor` has **seven** direct callers: three `UpdatePostProcessParams`/`CODPostEffectProfile` constructors (`0xc0abbf0`, `0xc208b4c`, `0x998b634`), `ColorKey.<>c` (`0x73b0df8`), `<CopyFrom>m__0` (`0x998d620`), `CopyProfiles` (`0x998b634` context, call at `0x0bbab67c`) and `GetOnePlanProfileFromLocal_New` (`0x0bbabb9c`). In `GetOnePlanProfileFromLocal_New` the new object is then filled only through the four `LoadColorKeyFromPrefs` calls (`0x0bbb0548` at `0x0bbb0abd`…`0x0bbb0be4` region) plus four float stores at `+0x28`/`+0x2c`. Across the whole controller block the only non-stack `#0x20` store is `0x0bbb0700`, which writes a `ColorKey`'s brightness (E-0273). No site in the plan path stores to a `BCGSColorGradingSetting+0x20`.
- **Location**: `libunity.so` `0x0bbac128`–`0x0bbac324`; `0x0bbab5a8`–`0x0bbabd58`
- **Excerpt**:
  ```
  ; BRColorLabController.CopyProfiles, per element - a fresh object, never a shared asset
  0bbab670: bl   #0xc4b93ac            ; il2cpp_object_new(BCGSColorGradingSetting)
  0bbab67c: bl   #0x9982cf0            ; .ctor  <- no +0x20 argument on the ABI path
  0bbab68c: bl   #0x9984028            ; CopyFrom(source[i])
  ; BRColorLabController.CheckUpdatePlanProfile - the fresh prefs object is the SOURCE
  0bbac170: bl   #0xbbaba30            ; x19 = GetOnePlanProfileFromLocal_New(this, planIdx)
  0bbac1b8: bl   #0x83878f4            ; x0   = cachedProfiles.get_Item(curIdx)
  0bbac2bc: mov  x1, x19               ; arg1 = the fresh prefs object
  0bbac2cc: b    #0x9984028            ; CopyFrom(cached, fresh)
  ```
- **Interpretation**: The direction settles which hypothesis holds, and it differs by branch. `CheckUpdatePlanProfile` calls `GetOnePlanProfileFromLocal_New` first and holds the result in `x19`, then resolves a *cached* object from `[this+0xa8]` / `[this+0xb0]` / `[this+0xb8]` by style index and copies **from the fresh prefs object into it** (`CopyFrom(x0=cached, x1=x19=fresh)`). `CopyProfiles` does the mirror image: it clones `InitColorProfiles`, whose elements *are* the shipped `styles[i].BCGS` objects (E-0191, E-0088). Combined with the controller's silence on `+0x20` (E-0273) and `CopyFrom`'s faithfulness (E-0274), an object's temperature can only come from those two sources:
  - **custom plan / imported share code** — the fresh prefs object is the source and was never given a `+0x20`, so the value is its **constructor default**, identical for every plan and every imported code (hypothesis (c));
  - **base Graphic Style** — the clone's value is copied from the shipped style's `BCGS`, i.e. 5800/6200/6500/6800/7000 (hypothesis (b) holds on this branch only).
  
  Hypothesis (a), a Customize Color preference feeding this object, would need a store the controller does not contain. So E-0216's "a share code reaches only the four BCGS uniforms" is exactly right, and the temperature is not one of them. Two things stay open: the numeric default (E-0275), and whether it is 6500.0f. That second point is falsifiable by the owner's runtime checklist: if the default is 6500 while a base style sits at 5800–7000, switching a fixed scene between a base style and a custom plan should shift white balance by up to 1.20× in blue (E-0275's magnitude) — small, but measurable as a blue/red drift on a neutral wall.
- **Relates to**: H-12; Q-2; E-0188, E-0191, E-0273, E-0274, E-0275

### E-0277: A-1 has a conditional Vulkan HDR-surface initialization call site; its HDR argument comes from a runtime native field, not a constant
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai coding agent); ported to PR #109 from Arena PR #153, where it was E-0269, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: supported
- **Question**: Q-2
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/assemble_apk.sh` (without `--packs`); `workspace/tools/venv/bin/python scripts/audit_hdr_output_path.py --selftest` and `workspace/tools/venv/bin/python scripts/audit_hdr_output_path.py`. LIEF 1.0.0; the script scans aligned AArch64 `.text` words for direct `BL` destinations to `0x37aee10` and checks the caller's instructions; caller/wrapper disassembled with Capstone 5.0.7 API (capstone 5.0.9 wheel).
- **Observation**: The direct-call scan finds one `BL 0x37aee10` at `0x37fde48`. The caller loads a word from `[x8,#0x64]`, compares it with zero, converts nonzero to `1`, and stores that byte in the wrapper's stack argument. `0x37aee10` loads that byte and forwards it to `0x37aee44`.
- **Location**: `.text` VAs `0x37fdddc`–`0x37fde48` (caller), `0x37aee10`–`0x37aee44` (wrapper); Vulkan swapchain flag store at `0x37ef038` per E-0228.
- **Excerpt**:
```
037fddf8  ldrsw x8, [x0, #0x54]
037fddfc  ldr   x9, [x0, #0x38]
037fde10  smaddl x8, w8, w26, x9
037fde2c  ldr   w8, [x8, #0x64]
037fde38  cmp   w8, #0
037fde40  cset  w8, ne
037fde44  strb  w8, [sp, #8]
037fde48  bl    #0x37aee10
037aee18  ldrb  w9, [sp, #0x48]
037aee20  strb  w9, [sp, #0x10]
037aee30  bl    #0x37aee44
037aee60  ldrb  w8, [sp, #0xb0]
037aee78  and   w24, w8, #1
037aef6c  strb  w24, [sp, #0x2e]
037aef78  bl    #0x379b41c
```
- **Interpretation**: The Vulkan HDR-surface setup is not statically unreachable or hardwired false: A-1 contains a caller that forwards a runtime-derived boolean to the initialization wrapper. This does not establish that the native field is nonzero on any device or that a PQ surface is used at runtime. If that conditional HDR path is enabled, E-0228 found no matching PQ encode in the searched shaders, so output behavior still needs runtime confirmation. This corrects E-0228's statement that the wrapper had no direct caller; other indirect entry paths were not exhaustively enumerated.
- **Relates to**: H-3; Q-2; E-0224, E-0228; T-58, issue #151

### E-0278: `UseOnePassWithHigh` is assigned at runtime by a post-process camera toggle; the chain class itself only reads it
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #137, where it was E-0236, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.1 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/assemble_apk.sh` (code splits hash-verified); `scripts/find_onepass_writers.py` with `scripts/bcgs_uniforms.py`'s `Bin` (E-0043/E-0061/E-0062 mapping) and Capstone 5.0.7. The script scans the decoded `il2cpp` section for 32-bit `str` words whose `imm12 == 0x81` (byte offset `0x204`) and keeps scoped hits whose preceding 0xA0-byte window calls `CODPostEffectChain.get_Instance` (`0x9a0d0c0`). Method-to-type ownership came from the metadata method rows: the declaring type index is the word at method-row `+0x14` (type row 50842, `TournamentSeasonStartNavController`); direct callers came from `Bin.callers`. A second pass over the exact 102 method bodies of type row 19522 (`CODPostEffectChain`) checked for stores/loads at the same offset. Static reads only; no client was run or modified.
- **Observation**: The exact-body scan of `CODPostEffectChain` finds **zero** stores at `+0x204` and one load, `ldr w9, [x0, #0x204]` at `0x9a16978` in `CheckShouldUseHDR` (E-0096). The scoped store is in `TournamentSeasonStartNavController.SetPostProcessCameraEnable` (`0x931584c`): it calls `get_Instance`, masks the bool argument with `#1`, stores it at `+0x204`, then tail-branches to `ChangeHDR` (`0x9a169ec`). Its two direct `bl` callers pass the two values:
  ```
  09315938  bl   #0x9a0d0c0              ; CODPostEffectChain.get_Instance
  09315944  and  w9, w19, #1
  0931594c  str  w9, [x8, #0x204]         ; UseOnePassWithHigh
  09315984  b    #0x9a169ec               ; ChangeHDR
  093156dc  mov  w1, #1
  093156e0  bl   #0x931584c               ; OnNavigationShowed
  09315a40  mov  w1, wzr
  09315a44  bl   #0x931584c               ; OnNavigationWillClose
  ```
- **Location**: VAs above; metadata method rows 462992–462994; type rows 19522 and 50842; A-1.2 `il2cpp` section (`0x450d0dc`, size `0xab32554`)
- **Interpretation**: For this in-scope post-process path, `UseOnePassWithHigh` is a runtime bool assignment, not a value that must come from a serialized component or a metadata default (E-0174, E-0175): showing that navigation panel writes `1`, closing it writes `0`, and each write immediately invokes `ChangeHDR` → `CheckSupport`. With E-0096's branch, `CheckShouldUseHDR` returns 0 when this field is 1, so the High-tier path is forced onto LDR/one-pass while the toggle is active, independent of the named graphics quality. Limits: only direct `bl` callers of `SetPostProcessCameraEnable` were enumerated (no virtual/delegate callers), and this is a scoped search, not an exhaustive census of all stores at `+0x204` in unrelated classes. No in-game confirmation is claimed; T-19's footage criteria remain open.
- **Relates to**: Q-6; E-0096, E-0102, E-0174, E-0175; T-19, T-54; issue #134

### E-0279: `MatchGameUIScene.HasCustomColorProfile` has an A-1 vtable-method entry, but its consumer is unresolved
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #132, where it was E-0229, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/assemble_apk.sh`; `tools/coi/elf_meta.py names HasCustomColorProfile` (Python 3.11.2, LIEF 1.0.0) resolves method row 472780 to methodIndex 191714 and VA `0x7e17018`. Python `struct` read pair 17 (`vtableMethods`) at metadata offset `0x29661bc`; `struct.unpack_from('<I', metadata, 0x29661bc + 4*707038)` reads the matching encoded method-index entry. Cross-checked the index against adjacent entries in the same table. No client was run or modified.
- **Observation**: `vtableMethods[707038]` is `0x6002ece2`; its low 29 bits are `0x2ece2` (191714), matching `HasCustomColorProfile`'s methodIndex. E-0227's function body returns the PVP preference when the game mode is PVP and otherwise returns the open-world-mode test. No direct `bl` caller was identified in E-0227.
- **Location**: A-1.9 method row 472780 (`methodIndex` at `+4`); A-1.9 pair 17 entry 707038 (file offset `0x2c18934`); A-1.10 VA `0x7e17018`.
- **Excerpt**:
```
vtableMethods[707038] = 0x6002ece2
HasCustomColorProfile.methodIndex = 191714 = 0x2ece2
```
- **Interpretation**: The method-index match in the vtable-method table indicates that `HasCustomColorProfile` participates in virtual dispatch. This narrows E-0227's unresolved lead from a possible virtual/delegate path to a virtual-dispatch target. It does not identify which call site consumes the slot or establish the user-visible effect of `ApplyColorLabToPVP`; those remain open. Ghidra 12.2's release asset redirects to `objects.githubusercontent.com`, which is unreachable in this sandbox, and REA 6.10.1 reports no available native-analysis provider. This is a handoff, not a completed answer to T-43.
- **Relates to**: Q-1, Q-6; E-0227; T-43

### E-0280: A-1's `ColorKey.ConstrainValue` lower bound at `.rodata 0x3118f0` could not be read: the three cross-build crib values for page 0x311 are absent from `libunity.so` under every single-byte XOR and every other simple transform tested, so pages 0x310–0x313 use an unidentified storage transform
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session); ported to PR #109 from Arena PR #131, where it was E-0229, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0281, not in this text)
- **Level**: L1
- **Status**: open
- **Question**: Q-3
- **Artifact**: A-1.10 `libunity.so` (SHA-256 `7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (SHA-256 `4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`) for the crib derivation
- **Method**: Under rule 1's owner last-resort clause for this one colour-filter value, data-only methods only: no loader, packer or integrity code was read, run or emulated, and nothing was patched. Two stages. (1) Cribs: A-2 counterparts of the A-1 `.ctors` that load page 0x311 were identified by field-write signatures (identical store sequences and immediates despite different register allocation and tail merging), giving the expected 16-byte values at three A-1 page-0x311 offsets from A-2's plain pool; the cross-build pool identity was validated on three readable slots. (2) Storage search over the whole A-1 file (274,610,392 bytes): single-byte XOR for all 256 keys over all 67,043 4 KiB-aligned pages at the crib offsets (jointly and singly) and at every byte alignment; all 24 lane permutations per crib; byte rolls 1–15, nibble swap, bit rotates 1–7, byte reversal and 4×4 transpose; periodic XOR keys of period 2/4/8/16 plus every period dividing the crib spacings 80, 1904 and 1984 (tested as key-free differentials between crib slots); constant-add and affine position-linear XOR and ADD keystreams; uniform byte-stride interleaving (2/4/8/16) and 4-lane word-stride grouping (8–64, same and per-lane keys); big-endian lanes, fp16×4 and fp64 pairs; XOR against any other aligned page as keystream; and a value-independent scan scoring 33,429 high-entropy pages (raw entropy ≥ 6.5) × 256 keys for float plausibility at the 188 known page-0x311 consumer offsets.
- **Observation**: Every search is negative; the 16 bytes at `0x3118f0` were not recovered. The cribs (A-1 page-0x311 offset = expected float4, little-endian hex) are: `0x410` = (100, 150, 100, 150) `0000c842 00001643 0000c842 00001643`, via A-2 `0x6a2490` (A-2 chain `0x7b0c07c`→`0x9ab7e0c`→`0xc54369c` writes the same fields with the same immediates as A-1 `0x4f0bb70` and the thirteen identical seven-instruction `.ctors` that load `0x311410`); `0xb80` = (0.5, 75, 720, 1) `0000003f 00009642 00003444 0000803f`, via A-2 `0x6a26e0` (A-2 fragment `0x54635b0` is the counterpart of A-1 `0x68ad550`, same field order and immediates); `0x3c0` = (1, 0.01, 2, 0.02) `0000803f 0ad7233c 00000040 0ad7a33c`, via A-2 `0x6a2200` (A-2 `0x47fc710` matches A-1 `0xb0bc30c`) — this crib is weaker: the two bodies write `0x10000` vs `0x10100` at `+0x3c`, so they may be sibling classes. The cross-build pool identity held wherever both sides are readable: A-1 `0x314750` = A-2 `0x6a4430` = (0.4, 45, 0.3, 0.3), A-1 `0x31b2c0` = A-2 `0x6a8a00` = (3, 45, 2.5, 4.5), and A-1 `0x3b9700` = `00010100` matches the A-2 `.ctor` immediates (`0x100`, `1<<16`). Ruled out for the crib bytes: single-byte XOR at any key and any alignment; the geometric and lane-permutation transforms listed above; periodic keystreams to period 16 and every divisor period of the crib spacings; additive and affine keystreams; uniform-stride and lane-group interleaving; fp16/f64/big-endian forms; keystream-page XOR. Also ruled out: (−1, 0, 0, 0) — A-2's lower bound — occurs 16 times in the file (ten plain at `0x31b968`, `0x31bfdc`, `0x3bed68`–`0x3bef98`; six as an inline table in a `0x9E`-stored code page at `0x45205c`–`0x452424`) but never at a page's `+0x8f0`; no transformed page decodes as a float pool at the 188 consumer offsets under any key (the single structural candidate, plain page `0x3be` at score 0.957, is an unrelated dense float pool holding none of the crib values); and one permutation hit — (0.02, 0.01, 1, 2) at plain `0x318438` — sits in a different constant group (page `0x318` holds none of the `0x410`, `0x8f0` or `0xb80` lanes). The second known consumer, engine `ldr q2,[x8,#0x8f0]` at `0x32B6458`, copies the value into `+0xa0` of a default-initialised engine struct and materialises −1.0f inline only at that struct's `+0x18`; it does not reveal the pool value.
- **Location**: A-1 `ColorKey.ConstrainValue` `0x9983110` (`ldr q3,[x8,#0x8f0]` at `0x9983174`; upper bound `(1,2,5,5)` plain at `0x314af0`); engine consumer `0x32B6458`; A-2 `ConstrainValue` `0x9bcb31c`; crib sources A-2 `.rodata` `0x6a2490`, `0x6a26e0`, `0x6a2200`; cross-check slots A-1 `0x314750`, `0x31b2c0`, `0x3b9700`.
- **Interpretation**: A-1's lower-bound vector stays unread, so the (−1, 0, 0, 0) that A-2's `fmov` immediates give (E-0205) remains an assumption for A-1 and is deliberately not recorded as its value. The cribs are what A-1's own consumers expect (three independent counterpart matches plus the readable-pool identity), yet their bytes are nowhere in the file, so the 0x310–0x313 pages are stored under something outside the searched family — an aperiodic multi-byte keystream, a compressed or packed block, or a codebook — and recovering it needs methods the clause does not allow here. The cribs and negatives are recorded so a later session that may identify the transform within the rules can finish the job: the page whose bytes at `0x3c0`/`0x410`/`0xb80` match these values under one key is page 0x311, and `+0x8f0` there is the answer.
- **Relates to**: Q-3; E-0205, E-0207, E-0211, E-0212, E-0217; issue #115
### E-0281: Review corrections to the Arena entries ported as E-0238 to E-0280, recorded without editing them
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; reviews by delegated agents, each key claim spot-checked in the binary or shader text as noted on issue #115)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so`; the ported entries
- **Method**: At the owner's request (2026-11-26), the Arena PRs judged landable on issue #115 were ported onto PR #109 rather than merged, because their base branch `arena-slim` drops the asset-pack chunks. Each entry's text is kept as written apart from its number and cross-references; withdrawn entries were not ported (PR #140's E-0244 and E-0245, PR #136's E-0236). The corrections below come from the reviews posted on issue #115.
- **Observation**: (1) **E-0256** (barycentric key blend): wrong algebra. `key0 + t1·key1Delta + t2·key2Delta = lerp(lerp(W(dark), W(mid), t1), W(bright), t2)`, a sequential lerp that is convex because the `+0.01` repair keeps `t2 ≤ t1`. (2) **E-0260**: two example tint values are wrong (hue 250 gives `(0.5, 1, 0)`), and the middle channel depends on hue. (3) **E-0242** (PR #141): its excerpt at `0x9966998`–`0x99669a8` does not match the binary (`tbz`/`cbnz`/`bl 0x3189188`); the gate it describes exists at `0x9966788`. (4) **E-0262** (PR #145): bit 30 of the `TonemappingRT` mask is not frame-rate control but `m_UseQNSS` (`ldrb w9,[x19,#0x730]` at `0x9a1e9e8`; the only store to `+0x730` is `set_UseQNSS`, `0x9a4a8e4`), as E-0235 says. (5) **E-0264** (PR #149): the FullScreenRed page is stored at `+0x10000` *with* XOR `0x9E`; raw bytes at file `0x9a5fc54` do not disassemble. (6) **E-0267**: saturation lerps towards the caller's `+0x93c` argument, not towards 0 (`0x9a4f894`, `0x9a4fd2c`–`0x9a4fd4c`), as E-0232 says. (7) **E-0278** (PR #137): its writer sits in lobby tournament-navigation UI, so it says nothing about in-match tiers; L2 for "the runtime writer". (8) **E-0273 to E-0276** (PR #152): the `.ctor` default `masterTemperature` is not read, so its link to 6500 K (E-0209) is interpretation; and because E-0231 writes the custom profile into slot `ProfileIdx`, that slot's shipped temperature is replaced too, so "the base style keeps its shipped value" holds only for the other four slots. (9) **E-0269** (PR #150) supersedes in part E-0227's "shared `MP_PlanProfiles{n}` store": each mode has its own prefix and five plans, as the owner stated (E-0230). (10) **E-0277** (PR #153): `+0x64` being `m_EnableTrueHDR` is interpretation. (11) **E-0239** duplicates E-0203; **E-0238**'s 25-site count can't be reproduced from the committed script. (12) PR #136's withdrawn E-0236 is refuted by E-0231.
- **Location**: VAs above; issue #115 comments
- **Interpretation**: Read the ported entries with these corrections. Levels stand except where noted (E-0256 L3 only as the sequential form; E-0278 L2 for the runtime-writer claim).
- **Relates to**: Q-2; T-51; E-0203, E-0209, E-0227, E-0230, E-0231, E-0232, E-0235, E-0238 to E-0280

### E-0282: A-1's `BCGSColorGradingSetting` constructor stores `6500.0f` at `+0x20`, and it is readable only after undoing a `0x60000` page rotation that the whole colour-maths block shares
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #154, where it was E-0282, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, H-12; the open numeric half of T-56 (issue #146)
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275d…9ce4`, v23, 63,951,972 bytes) and A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), both re-verified by `scripts/assemble_apk.sh`
- **Method**: Rebuilt A-1's code splits. Mapped `BCGSColorGradingSetting` (typeDefinitions index 19557) to its `methodStart` row 161620, and that row to VA `0x9982cf0` through E-0043's `R_AARCH64_RELATIVE` pointer table. Read page `0x9982000` at two file placements with Capstone 5.0.7 and compared them by (a) whether all 16 method-table entry points on the page land on instruction boundaries and (b) how many of those begin with a function prologue. Counted every `movz`/`movk` pair that materialises `6500.0f` (`0x45CB2000`) across the whole file, in plain and `0x9E`-XORed form, for all 32 registers. `scripts/bcgs_ctor_temperature.py` reproduces all of it and asserts each precondition.
- **Observation**: The runtime page `0x9982000` also decodes completely (0x1000/0x1000 bytes) from its own file offset, but there only 1 of its 16 entry points is a prologue; at file offset `0x9982000 - 0x60000` behind E-0061's `0x9E` page key, **9 of 16** are, including all five that the colour path uses. `0x9982cf0` reads `mov x2, xzr ; bl …` at its own offset and `sub sp, sp, #0x70` at the rotated one. Across the whole 274 MB file there is exactly one `movz w8, #0x2000 ; movk w8, #0x45cb, lsl #16` pair, at file `0x9922dd4` — three instructions inside the constructor at runtime `0x9982cf0` — and the very next instruction is `str w8, [x19, #0x20]` at `0x9982ddc`. The same constructor's ColorKey defaults read `[0x3bb0d8] = (1.0f, 0.3f)` and `[0x3bc4d8] = (1.0f, 1.5f)`.
- **Location**: A-1.10 VAs `0x9982cf0`–`0x9982f2c` (constructor), `0x9982dd4`/`0x9982ddc` (the 6500 store), `.rodata` `0x3bb0d8`, `0x3bc4d8`; file offsets `0x9922000` (the stored page) and `0x9922dd4` (the stored immediate)
- **Excerpt**:
  ```
  9982dd4: mov      w8, #0x2000
  9982dd8: movk     w8, #0x45cb, lsl #16
  9982ddc: str      w8, [x19, #0x20]
  9982de0: cbz      x0, #0x9982f30
  ```
- **Interpretation**: `BCGSColorGradingSetting+0x20` (`masterTemperature`) is initialised to **6500.0f** by the type's own constructor. That closes the number E-0276 left as a "neutral candidate": a freshly built setting carries 6500, so a custom plan or an imported share code inherits 6500 and not the base style's shipped value. The page rotation is the answer to a blocker three earlier sessions hit (E-0179 footnote, E-0212, E-0220): this block of colour methods is not at its runtime offset in the file, and reading it at its runtime offset yields a *different, syntactically valid* function — here the tail of a UI method — which is why the constructor "had no prologue". `tools/coi/elf_meta.py`'s reader follows E-0061 but not this rotation, so any earlier read of a VA in `0x9982000`–`0x9982xxx` used the wrong bytes. The rotation was found by content, not derived as a rule; it is not known how many other pages use it, so every other VA in that range must be re-read before being quoted again.
- **Relates to**: T-56, issue #146; H-12; Q-2; E-0043, E-0061, E-0179, E-0212, E-0220, E-0274, E-0275, E-0276

### E-0283: The plan-profile loader rebuilds a `BCGSColorGradingSetting` from per-field `PlayerPrefs` values **on top of** the E-0282 constructor, so unstored fields keep 6500 K — but the share-code path itself is still untraced
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #154, where it was E-0283, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-1, Q-2; scopes E-0282 and the T-56 answer
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`) and A-1.9 `global-metadata.dat` (`4392275d…9ce4`) for the method rows
- **Method**: Disassembled `BRColorLabController.CheckUpdatePlanProfile` (`0xbbac128`, row 97444) and `GetOnePlanProfileFromLocal_New` (`0xbbaba30`, row 97472) to their returns, reading every page through E-0061's key and E-0282's rotation, and following only direct `bl`/`b` edges. Enumerated every `bl`/`b` in the loader to check for a `CopyFrom` (`0x9984028`) call.
- **Observation**: The loader builds two PlayerPrefs key strings (`0xc4b93b8` + `0xa8d9578`, the same pair the caller's five plan branches use), tests `0x9ac7798` (`PlayerPrefs.HasKey`) and returns null at `0xbbabefc` when it is false. On true it allocates with `0xc4b93ac`, runs **the E-0282 constructor `0x9982cf0`** on the new object, then replaces all four `ColorKey` slots — `str x0, [x21, #0x18]` at `0xbbabd70`, `[x22]` after `ldr x24, [x22, #0x28]!`, then `+0x30`, `+0x38` — with objects rebuilt by `0xbbb0548` from the prefs, each followed by the `0x409aaf0` write barrier. In between it fills key fields from prefs ints: `0xa891194` (get value) → `0x9ac7810` → `scvtf s0, w0` → `fdiv s0, s0, s1` with `s1 = 1000.0f` (`0x447a0000`, `0xbbabc20`) → `str s0, [x24, #0x2c]` / `[x26, #0x28]` (`0xbbabc48`, `0xbbabca0`, `0xbbabcfc`, `0xbbabd54`). **The loader never calls `CopyFrom`**: the only `bl`s are the ones listed above plus `0x446695c` (init check), `0xc4b93f4`, `0x44c7cdc`. In the caller, each of the five plan branches calls `0x83878f4` and, when it returns non-null, ends in `mov x1, x19 ; b 0x9984028` with `x19` = the object the loader returned.
- **Location**: A-1.10 VAs `0xbbaba30`–`0xbbac0ac` (loader), `0xbbac128`–`0xbbac2cc` (caller); callees `0x9ac7798`, `0x9ac7810`, `0xbbb0548`, `0x9982cf0`, `0x9984028`
- **Interpretation**: The 6500 K default is not dead code, but it is also not what a saved plan normally holds. A plan profile is assembled as: constructor defaults (6500 K, `1.0`/`0.3`/`1.5`, four fresh ColorKeys) → every field that has a PlayerPrefs entry overwritten, each also through `0xbbb0548` and the `1/1000` scaling → the result `CopyFrom`'d into whatever `0x83878f4` returns. So the temperature a plan shows is the stored one when it exists and 6500 when it does not. What this entry does **not** establish: which of these paths an **imported share code** runs. Share codes carry 22 ints with no temperature lane (E-0276), so a code cannot express a temperature at all — but whether importing one goes through `CheckUpdatePlanProfile`, and what it seeds for an absent entry, was not traced here. Treat "a code keeps the plan's stored temperature" as the working assumption, not as a finding.
- **Relates to**: T-56, issue #146; Q-1, Q-2; E-0276, E-0282; T-46 (E-0267 found `masterTemperature` passes through the FullScreenRed copy untouched)

### E-0284: A-2's `BCGSColorGradingSetting` constructor sets the same field to the same `6500.0f`, built as an immediate, which corroborates E-0282 without depending on A-1's page rotation
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #154, where it was E-0284, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, H-12; cross-build control for E-0282
- **Artifact**: A-2.1 `global-metadata.dat` (`0f454662…32ff5`, v23, 63,814,100 bytes) and A-2.2 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`, 259,122,456 bytes), both re-verified by `scripts/assemble_apk_a2.sh`; comparison only
- **Method**: Same path as E-0282 on A-2: typeDefinitions index 19459 → `methodStart` row 160494 → VA `0x9bcaf18` through E-0204's pointer base `0xe182d68`. Decoded with E-0207's A-2 rules (code page classes `0x0`/`0xD`/`0xE`/`0xF` XOR `0x19`; `il2cpp` VA − file offset = `0x4000`). Capstone 5.0.7.
- **Observation**: The constructor's prologue is at its own mapped VA and decodes 0x16C/0x16C bytes with no page anomaly. It stores `6500.0f` with `mov w8, #0x2000 ; movk w8, #0x45cb, lsl #16 ; str w8, [x21, #8]` at `0x9bcafa4`–`0x9bcafac`, where `x21` was set by a post-indexed `str x20, [x21, #0x18]!` earlier in the same body, i.e. the store targets `this+0x18+8 = this+0x20`. It also stores `1.0f` to `+0x24` and `1.5f` to `+0x2c` as immediates (`mov w8, #0xcccd ; movk w8, #0x3fcc, lsl #16`), matching A-1's `(1.0f, 1.5f)` d-word. The four `ColorKey` allocations and their `+0x18`/`+0x28`/`+0x30`/`+0x38` stores appear in the same order as A-1's.
- **Location**: A-2.2 VAs `0x9bcaf18`–`0x9bcb080`; the 6500 store at `0x9bcafa4`–`0x9bcafac`
- **Excerpt**:
  ```
  9bcaf98: mov      x0, x21
  9bcaf9c: bl       #0x33f0164
  9bcafa0: ldr      x20, [x22]
  9bcafa4: mov      w8, #0x2000
  9bcafa8: movk     w8, #0x45cb, lsl #16
  9bcafac: str      w8, [x21, #8]
  ```
- **Interpretation**: A-2 reaches the same default by a path that shares none of A-1's page-placement difficulty, so E-0282's number does not depend on the rotation argument being accepted. It also independently confirms that the field is 6500 in the Garena build, which E-0204's name-and-constant census could not show. The one thing that does not transfer is A-2's `.rodata` placement: its per-page rotations differ from A-1's, so the two `ColorKey` d-words E-0282 quotes from A-1 were not asserted for A-2.
- **Relates to**: T-56, issue #146; H-12; E-0204, E-0207, E-0282

### E-0285: The shipped ACES pack, scale and white point are byte-reproducible from A-1.10, and the encode constant `.rodata 0x3bdd38` is the exact float32 `1/2.2`, not a `0.4545f` spelling
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0294, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), `.rodata` and `.text`
- **Method**: `scripts/assemble_apk.sh`; `workspace/tools/venv` with LIEF 1.0.0 read PT_LOAD, then `scripts/grade_reference_dump.py` read each VA through it and compared the float32 words against `grade_reference.PARAMS`, failing on any mismatch. Python 3.11.2, LIEF 1.0.0 (commit d05b3499b), Capstone 5.0.7.
- **Observation**: Six vectors and one immediate reproduce exactly:
  ```
  .rodata 0x3bdd84  0x3e0f5c29                    0.14000000059604645   ACES scale
  .rodata 0x3beb78  0x3a83126f                    0.0010000000474974513 white-point epsilon
  .rodata 0x3bdd38  0x3ee8ba2f                    0.4545454680919647   1/2.2
  .rodata 0x3be190  0x3c23d70a                    0.009999999776482582 Range repair step
  .rodata 0x314af0  0x3f800000 0x40000000 0x40a00000 0x40a00000        (1, 2, 5, 5)
  .rodata 0x31be30  0x418f6d91 0x3e5b6d87 0x418adb57 0x4086db62        ACES pack
  .text   0x998ae5c 0x42480000                    50.0                 white point
  ```
  `0x3ee8ba2f` is `1.0/2.2` rounded to float32 to the last bit; the `0.4545f` spelling `0x3ee8b439` occurs 0 times in the file, and the nearest distinct float32 to `0.45454545` in that neighbourhood is 16 ULPs away.
- **Location**: A-1.10 `.rodata` `0x314af0`, `0x31be30`, `0x3bdd38`, `0x3bdd84`, `0x3beb78`, `0x3be190`; `.text` `0x998ae5c`
- **Interpretation**: These seven numbers are the complete set of constants the displayed grade needs, so a preview can be built from them without reading the binary again. E-0189's pack, E-0166's `0.14`/`0.001` and E-0056's field identity are unchanged; the new part is the encode constant's provenance: `.rodata 0x3bdd38` is a true `1/2.2`, so the shader text's `0.45449999` is the shortest decimal spelling of that float32 rather than evidence of a rounded source literal. The *consumer* of `0x3bdd38` is still untraced (E-0203, E-0166), so the "the shader uses this exact constant" step remains L2 and rests on E-0224 excluding an sRGB surface. Reproducer: `python3 scripts/grade_reference_dump.py` (needs the assembled splits).
- **Relates to**: H-3; Q-2, Q-4; E-0051, E-0056, E-0166, E-0189, E-0203, E-0224; T-59

### E-0286: A-2's `ConstrainValue` clamps with `fmov s1, #-1.0` and `movi d1, #0`, so the lower-bound vector A-1 keeps at `.rodata 0x3118f0` is `(-1, 0, 0, 0)` in the comparison build
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0295, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-3
- **Artifact**: A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`), VA `0x9bcb31c`
- **Method**: `scripts/assemble_apk_a2.sh` (code splits only, both hashes verified), `unzip` of `config.arm64_v8a.apk` into `workspace/`, LIEF 1.0.0 PT_LOAD mapping (A-2's il2cpp has VA − offset = `0x4000`), Capstone 5.0.7 over `0x9bcb31c`–`0x9bcb430`. No packs, no execution, nothing committed from the game.
- **Observation**: The body clamps each lane with a call to `0x52dc638` (`Mathf.Clamp`, three arguments in `s0`/`s1`/`s2`) and never loads a vector constant:
  ```
  09bcb3ac  fmov  s1, #-1.00000000     ; lower, lane 0 (brightnessOffset)
  09bcb3b4  fmov  s2, #1.00000000      ; upper, lane 0
  09bcb3c8  movi  d1, #0000000000000000 ; lower, lane 1 (saturation)
  09bcb3cc  fmov  s2, #2.00000000
  09bcb3e8  movi  d1, #0000000000000000 ; lower, lanes 2 and 3 (the two Range bounds)
  09bcb3ec  fmov  s2, #5.00000000
  ```
  with `str s0, [x19, #0x20]`/`#0x24`/`#0x28`/`#0x2c` after each call, i.e. `(bri, sat, min, max)` in that order, matching E-0212's field read.
- **Location**: A-2.7 VA `0x9bcb31c`–`0x9bcb430`; callee `0x52dc638`
- **Interpretation**: The four lower bounds are `(-1, 0, 0, 0)` and the four upper bounds `(1, 2, 5, 5)`; A-1's upper bound is the same vector at `.rodata 0x314af0` (E-0158, E-0212) and the same compiler would not change a float constant's value between builds that E-0205 finds arithmetically identical on this whole path. So A-1's unread `.rodata 0x3118f0` is `(-1, 0, 0, 0)` as an L2 inference, and the reference model (`scripts/grade_reference.py`) uses it as an assumption it labels as such. This does **not** close T-41: reading A-1's own bytes is what that task asks for, and five data-only attempts plus the two open PRs (#120, #131) have not produced them. Reading A-1's page `0x311` under E-0061's `0x9E` rule gives non-float bytes and under `0x19` gives nothing usable, so the page is not stored in either form this corpus has already identified; per rule 1 the transform was not investigated further.
- **Relates to**: Q-3; E-0158, E-0205, E-0212, E-0222; T-41, T-59; PRs #120, #131

### E-0287: The displayed path reproduces end to end from a share code in float32, and the neutral code is not an identity: its grade reduces to the 6500 K white-balance multiply alone
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0297, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); no game bytes are read at run time by the reproducer
- **Method**: `scripts/grade_reference.py` re-implements the CPU key path (E-0044 to E-0046, E-0158, E-0176 to E-0178, E-0212), the native CCT→RGB fit (E-0209), the Uber per-pixel form (E-0050, E-0051) and the encode (E-0166, E-0224) in float32, then applies them to display pixels. `scripts/test_grade_reference.py` runs 40 assertions, each citing the entry it encodes. Gates: the ACES inverse round-trips to 4 decimals over `0.001…4.0`, the default Range reproduces `keyLerp = (3.7037, −0.1111, 2, −2)`, and the Apex code reproduces the `docs/HOW_IT_WORKS.md` §3 uniform table when the white balance is forced to identity.
- **Observation**: With the neutral code `0_1_30_300_1000_1500_0_0_0_1000` × 4:
  ```
  key0      (1.03649, 0.97779, 1.01866, 1.0)
  key1Delta (0, 0, 0, 0)        key2Delta (0, 0, 0, 0)
  keyLerp   (3.7037, -0.11111, 2.0, -2.0)
  ```
  so the whole grade collapses to `rgb * (1.0365, 0.9778, 1.0187)` — E-0209's luma-normalised 6500 K vector. On already-graded display input (ACES and gamma undone, re-applied after) that is `(64,64,64) -> (65,63,64)`, `(158,158,158) -> (160,157,159)`, skin `(158,112,89) -> (160,111,90)`, i.e. `+1.9 / −1.2 / +0.8` 8-bit at worst. Also: the tone curve's `max(·, 1e-4)` floor makes display `0` come back as `4`; the Apex code composes to `key0 = (1.178, 1.140, 0.899, 0.980)`, not the `(1.137, 1.166, 0.883, 0.980)` printed in `docs/HOW_IT_WORKS.md` §3, which is the same code with the white-balance step removed (`temperature=None` returns it exactly); and a preview that skips the ACES inverse lifts `(64,64,64)` to `(104,101,103)`.
- **Location**: `scripts/grade_reference.py`, `scripts/test_grade_reference.py`; prose contract in `docs/GRADE_REFERENCE.md`
- **Interpretation**: The grade is a closed-form function of the 22 integers plus two inputs a share code cannot reach (exposure, bloom), so a preview needs no fitting and no LUT. Three consequences for Filter Lab, in order of size: the input must be taken back through ACES, not just through gamma (a 40-level error on a mid-grey otherwise); the shipped white balance is a fixed, non-identity multiply that even the "neutral" code applies, which `docs/HOW_IT_WORKS.md` §3's table and §5's recipe both omit; and the `1e-4` floor makes black non-zero. This is **not** L4: no number here has been compared with a screenshot of the running game, which stays T-9/T-34. New hypothesis **H-13** records the neutral-code claim.
- **Relates to**: H-3, H-7, H-12, new H-13; Q-2, Q-4; E-0044, E-0046, E-0050, E-0051, E-0063, E-0064, E-0158, E-0166, E-0176, E-0178, E-0189, E-0209, E-0212, E-0213, E-0216, E-0224; T-42, T-59

### E-0288: Re-implementing the key composition in float32 shows the Simple group's colour is a global factor on `key0` and both deltas, while its saturation cancels out of both delta alpha lanes
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0298, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), VAs `0x998337c` (`ApplyMasterOnRuntimeData`) and `0x9983504` (`CalculateShaderUniformData`) as read in E-0176 to E-0178
- **Method**: `scripts/grade_reference.py` `apply_master()` / `uniforms_from_code()`, asserted by `scripts/test_grade_reference.py`; the two tests vary one Simple field at a time and compare the resulting four uniforms. Base code is the E-0040 Apex code.
- **Observation**: (1) Changing only Simple's **saturation** from `1000` to `1500` leaves `key1Delta.w` and `key2Delta.w` bit-identical and moves `key0.w`; (2) changing only Simple's **tint** (13 → 70) rescales each of `key1Delta`'s first three lanes by the same per-channel factor, equal to the ratio of the two swatch colours; (3) Simple's brightness and the band's own brightness enter as a product `(1 + b_band)(1 + b_simple)`, so a band at bri `+1000` with a neutral Simple is exactly twice the same band at bri `0` — where the first attempt at this model applied `(1 + b)` twice and doubled it to 4×.
- **Location**: `scripts/grade_reference.py` (`apply_master`, `uniforms_from_code`); `scripts/test_grade_reference.py` `UniformTests`
- **Interpretation**: Confirms E-0178's "Simple is a frame-wide factor, not a band term" in numbers a preview can be held to, and pins where it *does* and does not cancel: saturation cancels in the delta alphas (as `docs/HOW_IT_WORKS.md` §3 states) but colour does not cancel anywhere, because it multiplies each band before the subtraction. The brightness product is the one place a straightforward reimplementation goes wrong, and it is worth stating explicitly because a preview that folds band brightness into the stored key colour, then applies Simple's gain, doubles it.
- **Relates to**: Q-2; E-0046, E-0176, E-0177, E-0178; T-59

### E-0289: The displayed grade ports to JavaScript from the same constants and agrees with the Python reference to below a millionth of a display unit, so a web preview can be checked against the corpus rather than against prose
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0300, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`) via the constants recorded in E-0285; the port itself reads no game bytes
- **Method**: `tools/webapp/grade.mjs` (ES module, no dependencies) re-implements `scripts/grade_reference.py` with `Math.fround` at every step. The golden table is emitted by the Python reference (`--emit-parity`) and embedded verbatim, so `node tools/webapp/grade.test.mjs` compares the two implementations rather than a hand-written expectation. Node v22.22.3.
- **Observation**: 14 parity cases (two codes × one uniform row plus six pixels each) agree to a worst absolute difference of `4.9e-7` in display units; 14 further structural tests pass, including the `1e-4` floor (`0 -> 4/255`), the `+0.01` repair, the hue wrap, and 15 truncation drifts in `[-1000..2000]`. Writing the port found one real bug in the Python reference: `grade_code` applied the grade but not the tone curve, so the display path was missing `aces_curve()`. The parity test caught it, the Python test suite had not, and both are fixed.
- **Location**: `tools/webapp/grade.mjs`, `tools/webapp/grade.test.mjs`; `docs/GRADE_REFERENCE.md` §6
- **Interpretation**: The grade is portable as a bounded amount of arithmetic on seven constants, with no game-derived asset, table or look-up needed, which is what a browser preview requires. Two things stay outside the port because a share code cannot reach them — exposure and bloom (E-0216, E-0071) — and the port exposes them as parameters instead of inventing values. Not L4: agreement between two of our own implementations says the maths is unambiguous, not that it matches the game (`T-9`, `T-34`). The LUT shortcut a preview may want is exact only for codes whose four bands are equal, because the Rec.709 luma couples the channels.
- **Relates to**: Q-2, Q-4; E-0044, E-0050, E-0051, E-0161, E-0216, E-0224, E-0285, E-0287; T-59

<!-- ID reservation: E-0289 to E-0302 (Arena PR #161/#164/#167 numbering, not ported) are taken on branch `arena/beea4664-codm-research`
     (PR #157, answered for issue #156), which is not merged here. This branch's own entries
     start at E-0290 so the two sets do not collide when both land. Do not renumber either
     side without checking the other branch first. -->

### E-0290: `WhiteBalanceToColorTemperature` re-read from both arms: E-0172's table is right, E-0296 (Arena PR #161/#164/#167 numbering, not ported) is withdrawn, and the lower branch of `t >= 6500` is a *narrower* slope, not a mirrored one
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0303, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Supersedes**: E-0296 (Arena PR #161/#164/#167 numbering, not ported) (its reading of the branch arms is wrong)
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), VAs `0x99832d8`–`0x9983378` (the function) and `0x99833cc`/`0x99833d0` (its two call-site constants)
- **Method**: `scripts/assemble_apk.sh` (code splits only, hash verified), LIEF 1.0.0 `PT_LOAD` mapping, Capstone 5.0.7 over `0x99832d8`–`0x9983378`, and every `adrp`+`ldr` resolved to its `.rodata` word. Re-implemented in `scripts/grade_reference.py` in float32 and pinned by `scripts/test_grade_reference.py`.
- **Observation**: The entry test is `fcmp s0, s1` / `b.mi 0x998330c`, so **`0x998330c` is the `t < 6500` arm**. Both arms compute `(s1 − s0)/d · m + s1`:
  ```
  0x998330c  fsub   s0, s1, s0     ; t < 6500: 6500 - t
  0x9983310  fsub   s2, s2, s1     ; d = 15000 - 6500 = 8500
  0x9983314  fdiv   s0, s0, s1     ; / 6500
  0x9983318  fmadd  s0, s0, s2, s1 ; * 8500 + 6500     -> 6500 + (6500-t)*8500/6500
  0x99832f4  fsub   s0, s0, s1     ; t >= 6500: t - 6500
  0x99832f8  fsub   s2, s2, s1     ; d = 8500
  0x99832fc  fneg   s0, s0
  0x9983300  fdiv   s0, s0, s2     ; / 8500
  0x9983304  fmadd  s0, s0, s1, s1 ; * 6500 + 6500     -> 6500 - (t-6500)*6500/8500
  ```
  `t = 0 → 15000`, `t = 5800 → 7415.38`, `t = 6500 → 6500`, `t = 7000 → 6117.65`, `t = 15000 → −13076.92`. Strictly decreasing and continuous at 6500 for all 15001 integer inputs, verified by sweep. The callee constants are `s1 = 6500.0` (`.rodata` `0x3be010`) and `s2 = 15000.0` (`0x3be170`), loaded at `0x99833cc`/`0x99833d0` immediately before `bl 0x99832d8` at `0x99833d4`.
- **Location**: A-1.10 `0x99832d8`–`0x9983378`; constants `.rodata 0x3be010`, `0x3be170`
- **Interpretation**: This **confirms E-0172's prose table in both direction and magnitude and withdraws E-0296 (Arena PR #161/#164/#167 numbering, not ported)**, which had read the two arms the other way round and concluded that the quoted `fmadd` could not produce the table's slope. The mistake was a control-flow one: `b.mi` jumps to `0x998330c`, so the body above the branch is the `t >= 6500` arm, and E-0296 (Arena PR #161/#164/#167 numbering, not ported) assumed the fall-through arm was the lower one. Two things do need correcting, and neither was in E-0296 (Arena PR #161/#164/#167 numbering, not ported): (1) E-0172's own wording puts `8500` in the multiplier of both arms, but `8500` is only the *divisor* in the lower arm and the *multiplier* in the upper arm, so the upper slope is `6500/8500 = 0.7647`, not `1.0`; (2) `CorrelatedColorTemperatureToRGB`'s `t²` coefficient is `0.000633715` (`0x3be3c8`, `0x1.4c3fc8p-11`), **not** the `0.000633687` E-0209 transcribed. That difference is `1.23e-9` in absolute terms and moves the white-balance vector bitwise at only 6434 of the 15001 temperatures, none of them a published one; the `[0,1]` clamp masks it everywhere it matters except a 13 K window (E-0291), so E-0209's published table and vectors stand unchanged. A float32 sweep of the two spellings is the reproducer.
- **Relates to**: H-12; Q-2; E-0089, E-0161, E-0172, E-0209, E-0214, E-0296 (Arena PR #161/#164/#167 numbering, not ported), E-0205; T-56, T-60; issue #79, #159

### E-0291: `masterTemperature`'s usable span is 0…15000 K with three clamp plateaus — the map is monotone throughout, and the binding limit is the callee's `K < 1000` floor (13693 K), not the remap's 15000 constant
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0304, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5…ff1d9`): `WhiteBalanceToColorTemperature` `0x99832d8`, `ApplyMasterOnRuntimeData` `0x998337c`, `CorrelatedColorTemperatureToRGB` `0x348e2b4`; no game bytes read at test time
- **Method**: `scripts/grade_reference.py` swept over all 15001 integer temperatures in float32, with the callee's `K > 40000` clamp, `K < 1000 → t = 1` guard and per-channel `[0, 1]` clamp applied separately so each plateau could be attributed to one site. `scripts/test_grade_reference.py` pins the anchors.
- **Observation**: The remap is strictly decreasing over the whole advertised span (`0 → 15000`, `15000 → −13076.92`), so the map from entered Kelvin to white-balance vector is **monotone everywhere**: 13694 distinct white-balance vectors over 15001 inputs, one flat run and no reversals. The three plateaus, each traceable to a named instruction:
  - **`K < 1000` floor, entered 13693…15000 K (1308 values, 8.7 % of the span).** `0x348e2d4`/`0x348e2e0` replace `t` with 1.0 whenever the remapped Kelvin is under 1000, so every temperature past 13693 K produces the identical vector `(3.0883, 0.1285, 0.0103)`. This is the **binding limit**: the top 8.7 % of the slider is a dead deep-orange white. The value 13693 follows from the remap algebra (`6500 − (t−6500)·6500/8500 < 1000`).
  - **Blue floor, entered 12662…13610 K (949 values).** The `t ≤ 6.57` branch's blue numerator goes negative and `fcmp/fcsel` at `0x348e420`/`0x348e424` pins it to 0, so the vector keeps moving through this band but only in red and green: `(2.3728, 0.4949, 0.0)` to `(3.0206, 0.1650, 0.0)`.
  - **Red ceiling, entered 6434…6446 K (13 values).** In the `t > 6.57` branch the `t²` fit overshoots 1.0 by at most `0.42 %` (`1.00416` at the peak) and the `fcsel` at `0x348e3b0` clamps it, giving `r == b` to 6 decimals across the window. This is a 13 K cosmetic ripple inside a 0.5 % band, not a dead zone: the vector keeps moving in green.
  - No channel ever hits the **low** clamp in the red or green lanes, and no channel ever exceeds 1 in the green or blue lanes.
- **Interpretation**: The issue's sketch (`6900 K` and `7200 K` giving the same vector, a dead band in the middle of the travel, non-monotone across the middle) **does not hold** under the corrected remap: those two inputs give `(1.0638, 0.9730, 0.9715)` and `(1.0865, 0.9689, 0.9335)`. The only dead band is at the *cold* end, and it belongs to the CCT callee, not to the remap: the remap's `15000` constant is not a limit at all, it is the slope arm. A UI should therefore expose roughly **0…13692 K** and expect a useful range far narrower: the white balance tears a mid-grey of 64 by more than 1/255 outside **6400…6700 K** and by more than 3/255 outside **6050…7150 K**, and at 15000 K a grey `(64, 64, 64)` renders as `(114, 21, 6)`. Two consequences for the model: the 13 K red ripple means the white-balance map is only *piecewise* smooth, so a preview that caches by temperature must key on the integer, not on a rounded bucket; and because the dead band's vector is a constant, no share code can distinguish 13693 K from 15000 K, which is a place a "temperature" field could be written to without changing a pixel.
- **Location**: A-1.10 `0x348e2b4`, `0x348e3b0`, `0x348e420`, `0x348e424`; `0x99832d8`–`0x9983378`; `docs/GRADE_REFERENCE.md` §2 and §7
- **Relates to**: H-12; Q-2, Q-4; E-0089, E-0172, E-0209, E-0214, E-0285, E-0287, E-0290; T-25, T-60; issue #79, #159

### E-0292: A default Capstone walk of A-1's `.text` decodes only about a quarter of the section, so any absent-by-scan claim made that way needs re-checking
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0306, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-0, Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `Cs.disasm(section_bytes, va)` with and without `skipdata=True` over `.text`, counting decoded instructions and comparing a `str* [#0x74]` census between the two settings. Capstone 5.0.7, Python 3.11.2.
- **Observation**: `.text` is 20,862,684 bytes. Without `skipdata`, Capstone decodes **1,412** instructions — under 6 KB, i.e. it stops at the *first* byte it cannot decode, at the very start of the section — and a scan for stores at `+0x74` returns **0** hits. With `skipdata=True` the same scan returns **452** over **5,215,671** decoded instructions. `scripts/ae_scene_writers.py` reproduces the pair; its own branch scan uses raw instruction words instead, because even `skipdata` invents a "instruction" for each undecodable byte and so cannot be trusted for a reachability claim.
- **Location**: A-1.10 section `.text` (`VA 0x3127a00`, size `0x13e56dc`)
- **Interpretation**: Capstone's generator stops at the first undecodable byte unless told to step over it, so a `for i in md.disasm(...)` loop over a whole section can silently return almost nothing **without raising**. Here it returned 1,412 instructions out of a 20.8 MB section and no error: a scan written that way reports "not found" while having looked at 0.07 % of the section, which is the worst failure mode for an absence claim because it looks like a clean negative. (An earlier note in this entry's first draft said it decoded "about a quarter"; that was my arithmetic error from assuming 5.2 M was the no-`skipdata` count, and the measured 1,412 is the point.) For absence claims the right instrument is raw-word bit arithmetic, which is also what caught the five call sites in E-0305 (Arena PR #161/#164/#167 numbering, not ported), or `skipdata=True` treated as a *lower bound* on what exists. Whether the undecodable regions are E-0299 (Arena PR #161/#164/#167 numbering, not ported)'s transformed pages or ordinary embedded data is not settled here.
- **Relates to**: Q-0, Q-2; E-0061, E-0227, E-0299 (Arena PR #161/#164/#167 numbering, not ported), E-0305 (Arena PR #161/#164/#167 numbering, not ported); T-44

### E-0293: 6.2 % of A-1's `.rodata` is high-entropy in 43 contiguous runs, and T-41's unread lower-bound page is inside the first one — so that vector is likely not stored as plain floats at all
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model); ported to PR #109 from Arena PR #161/#164/#167, where it was E-0307, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Level note**: L3 for the page census (a complete per-page count over the section); L2 for the claim that `0x3118f0` itself, rather than only its neighbourhood, is encrypted
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), `.rodata` `VA 0x30e0e0` size `0x8ce5e0`
- **Method**: Per-4 KB-page census over `.rodata` via LIEF `PT_LOAD` mapping: count distinct byte values, zero bytes and `0x9E` bytes in each page. A page is called "encrypted-like" if it has more than 200 distinct byte values **and** fewer than 40 zero bytes; that threshold is not fitted to the target and both statistics are reported so it can be moved.
- **Observation**: Of 2255 `.rodata` pages, 2116 are ordinary data (median **1978** zero bytes per page — dense tables, float arrays and string terminators) and **139** are encrypted-like (median **3** zero bytes, 256 distinct values), covering 569,344 bytes or **6.2 %** of the section. They form **43 contiguous runs**, not one block, e.g. `0x3100e0–0x3120e0`, `0x3a00e0–0x3a30e0`, `0x3c00e0–0x3c20e0`, `0x4290e0–0x4330e0`, `0x8a00e0–0x8a20e0`. `0x311000` — the page T-41 needs for `ConstrainValue`'s lower-bound vector, whose address A-1 loads but whose contents do not decode — is inside **the first run** (`0x3100e0–0x3120e0`). Its raw bytes at `0x3118f0` are `01 f0 44 fe 94 d2 18 ac 83 e4 5d d9 de 13 75 8d`; neither the raw form nor XOR `0x9E` (E-0061, E-0299 (Arena PR #161/#164/#167 numbering, not ported)) nor XOR `0x19` yields floats near `(-1, 0, 0, 0)`.
- **Location**: A-1.10 `.rodata` page runs as listed; the specific window `0x3118f0`–`0x311900`
- **Interpretation**: T-41 has been treated as "the vector is there and five data-only attempts plus two open PRs have failed to read it". This entry changes the character of that failure: the target page is not ordinary `.rodata` that was mis-decoded, it is one of a small set of encrypted-like runs, so **a byte-order or XOR-rule hunt cannot be expected to succeed** and further attempts of that kind should stop. The consequences are stated at the level the evidence supports: it is L2 that `0x3118f0` is itself encrypted rather than merely adjacent to encrypted data (the run is contiguous and the page statistics are per-page, not per-symbol, so a plain sub-region inside a run is not excluded); it is L3 that the page is inside an encrypted-like run. Under rule 1's last-resort clause this is now squarely a decryption question about a colour-filter constant, but the corpus has no key, the run boundaries do not suggest a shared one, and the value is already available as a labelled L2 inference from A-2 (E-0286), so the cheaper path remains treating `(-1, 0, 0, 0)` as an assumption. What this does retire is the *impression* that the vector is a few bytes away from being readable.
- **Relates to**: H-1; Q-2, Q-3; E-0061, E-0158, E-0212, E-0227, E-0286, E-0299 (Arena PR #161/#164/#167 numbering, not ported); T-41; PRs #120, #131

### E-0294: `ApplyMasterOnRuntimeData` has no neutral short-circuit: the white-balance multiply runs on every path, including the shipped 6500 K default
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #157, where it was E-0300, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `lib/unity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `scripts/assemble_apk.sh` (no `--packs`) rebuilt and SHA-256-verified A-1.1 and A-1.2; `unzip` extracted both members into `workspace/` only. `scripts/master_wb_math.py` reads the body with `tools/coi/elf_meta.py`'s `LibUnity` reader (E-0061 page rule) and Capstone 5.0.9 (bundled engine reports 5.0.7). Every branch, `csel`/`fcsel` and compare in `0x998337c`–`0x9983488` was enumerated; the `wb` multiply block is `0x9983420`–`0x9983474`.
- **Observation**: `ApplyMasterOnRuntimeData` (`0x998337c`) contains exactly eight control transfers, and all of them rejoin the arithmetic before the `wb` factor is applied:
```
099833a8: tbz   w9, #0, #0x998348c   ; one-time cctor stub, then back to 0x99833ac
099833bc: b.ge  #0x99834a4           ; hotfix-dispatch stub, then back to 0x99833c0
099833e4: tbz   w8, #8, #0x99833f0   ; skips only the 0x99833e8 arg load
099833ec: cbz   w8, #0x99834e8       ; calls native 0x3189188, then b #0x99833f0
09983488: ret                        ; the only exit
```
The `wb` chain itself is unconditional and has no compare against `6500.0f` or `1.0f`:
```
099833c8: ldr  s0, [x19, #0x20]    ; masterTemperature
099833cc: ldr  s1, [x8, #0x10]     ; [0x3be010] = 6500        balance point
099833d0: ldr  s2, [x9, #0x170]    ; [0x3be170] = 15000       max kelvin
099833d4: bl   #0x99832d8          ; WhiteBalanceToColorTemperature
099833f8: bl   #0xaa7a5a0          ; CorrelatedColorTemperatureToRGB -> (s0,s1,s2)
09983430: fdiv s0, s0, s3          ; R / L601(wb)     (s3 = 0.587*s1 + 0.299*s0 + 0.114*s2)
099833f0: mov  x0, xzr             ; no temperature argument of its own
```
`0x3be010` and `0x3be170` are the same two constants E-0172 records at `0x99832ec`'s call site.
- **Location**: `il2cpp` VA `0x998337c`–`0x9983488`; `.rodata` `0x3be010`, `0x3be170`, `0x3be64c` (0.587), `0x3bd828` (0.299), `0x3be360` (0.114)
- **Excerpt**:
```
09983404: adrp x9, #0x3be000
09983408: ldp  s5, s6, [x8, #0x10]     ; master colour r, g
0998340c: ldr  s3, [x9, #0x64c]        ; 0.587
09983414: ldr  s7, [x8, #0x18]         ; master colour b
09983418: ldr  s4, [x9, #0x828]        ; 0.299
09983420: fmul s3, s1, s3              ; 0.587 * wb.g
09983424: fmadd s3, s0, s4, s3         ; + 0.299 * wb.r
09983428: ldr  s4, [x9, #0x360]        ; 0.114
0998342c: fmadd s3, s2, s4, s3         ; + 0.114 * wb.b  = L601(wb)
09983430: fdiv s0, s0, s3              ; wb.r / L601
```
- **Interpretation**: The white-balance factor `wb.rgb / L601(wb)` is applied to every band key on every call. There is no branch that recognises `masterTemperature == 6500` and substitutes `(1,1,1)`, and no path that bypasses the two calls before the multiply. Since E-0209 shows `wb` at 6500 K is `(1.0, 0.94336, 0.98279)` — normalised `(1.0365, 0.9778, 1.0187)` — the shipped default is **not** an identity grade, and any BCGS uniform table that reproduces without this factor has the step omitted. What this does *not* establish: that a saved plan always reaches this function with 6500 (E-0283 shows stored fields override the constructor default), and that no caller passes a pre-folded key.
- **Relates to**: H-12, H-5; Q-2; E-0046, E-0172, E-0178, E-0209, E-0282, E-0283; issue #156 (T-59)

### E-0295: `E-0209`'s CCT→RGB and `E-0172`'s Kelvin remap both reproduce exactly from the instructions, so the white-balance vector is solid independently of any document
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #157, where it was E-0301, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/master_wb_math.py` (`--selftest` needs no game bytes; the run reads them). Two independent decoders: a Capstone 5.0.9 walk that resolves `adrp`+`ldr` pairs to `.rodata` addresses and reads them through `LibUnity.f32`, and `second_view()` which re-decodes the same body from raw instruction words (`ADRP` = `0x90000000` mask with a 21-bit page immediate; `LDR` SIMD&FP immediate = `0xBD400000`) with no disassembler at all. Both must find the same 24 constants or the script raises. Evaluation is float32 step by step in the body's order, then repeated in plain doubles as a third check.
- **Observation**: The independent decode finds exactly 24 `.rodata` float loads in `0x348e2b4`–`0x348e44c`, and the two decoders agree on all 24. The curve, with `t = K/1000` (exactly `1.0` when `K < 1000`), `K` clamped to `≤ 40000`, break at `t = 6.57` (constant `[0x3be0e0]`), every channel clamped to `[0,1]`:
```
t <  6.57:  r = 1                                                          (fmov s0,#1.0 @ 0x348e2d4)
            g = (-399.809 + 414.271t + 111.543t^2) / (2779.24 + 164.143t + 84.7356t^2)
            b = ( 348.963 - 523.53t  + 183.62t^2)  / (2848.82 - 214.52t  + 78.8614t^2)
t >= 6.57:  r = (1.35651 + 0.216422t + 0.000633715t^2) / (-3.24223 + 0.918711t)
            g = (1370.38 + 734.616t + 0.689955t^2)     / (-4625.69 + 1699.87t)
            b = 1
```
The two negatives in the blue branch (`-523.53` at `0x3be1ac`, `-214.52` at `0x3be7bc`) are stored negative in `.rodata` and the `fmadd` adds, so a hand transcription that writes `fmadd` with a positive constant gets blue wrong; the reader asserts all four negative constants come back negative. Evaluated at the five shipped values after E-0172's remap, the RGB column is (0.83919, 0.85917, 1.0), (0.93153, 0.91200, 1.0), (1.0, 0.94336, 0.98279), (1.0, 0.92206, 0.93085), (1.0, 0.90717, 0.89536) — E-0209's table to every printed digit.
- **Location**: `.text` `0x348e2b4`–`0x348e44c`; `.rodata` `0x3bd6a0`–`0x3bec44`; remap `0x99832d8`–`0x998331c`
- **Interpretation**: E-0209 and E-0172 are confirmed at instruction level and their normalised column is `RGB / Rec.601 luma` (dividing by Rec.709 does not reproduce it: 6500 K becomes `(1.0436, 0.9845, 1.0256)`, which matches no published row). Two consequences that matter for a preview: the low branch's `r` is a constant `1`, not a polynomial — the low branch's single division feeds `g` — and the remap's two branches are one predicate `(t − 6500)/8500` with a sign flip, so a shipped value **below** 6500 K raises the effective CCT (5800 → 7415.38 K) and one above lowers it (7000 → 6117.65 K). Both shipped-branch directions are exercised by the five values, so this is not a single-branch extrapolation. Limitation: `0x348e2b4` is reached through a constant-function-pointer resolver (`0x3bbf2a0` → `0x3bbe904`), and the `blr` in the managed wrapper is not re-traced here.
- **Relates to**: H-12; Q-2; E-0046, E-0172, E-0173, E-0209; issue #156 (T-59)

### E-0296: The published Apex `key0 ≈ (1.137, 1.166, 0.883, 0.980)` is the white balance **omitted**; with the shipped fold it is `(1.178, 1.140, 0.899, 0.980)`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent); ported to PR #109 from Arena PR #157, where it was E-0302, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `scripts/master_wb_math.py` (default run). Re-implements the whole CPU chain in float32 in instruction order — `GetRuntimeKeyValue` `0x9983720`, `ApplyMasterOnRuntimeData` `0x998337c`, `CalculateShaderUniformData`'s three `op_Subtraction`s `0x9983504`, `CaculateRuntimeKeyLerpValue` `0x998320c` including E-0212's clamp and `+0.01` repair — and evaluates the Apex (Cranked) code (E-0040) twice: once with `wb = (1,1,1)` and once with the factor E-0294 shows the code always applies. The constructor default is read from `BCGSColorGradingSetting..ctor` `0x9982cf0` at its real placement (`−0x60000`, E-0282) rather than assumed.
- **Observation**: The constructor writes `masterTemperature = 6500.0f` (built as `mov w8,#0x2000; movk w8,#0x45cb,lsl#16`, confirmed by the script's own decode). With `wb` off, every component reproduces the published table; with `wb` on, nothing does:
```
uniform      wb OFF (E-0047 / HOW_IT_WORKS §3)        wb ON (this run)
key0         ( 1.1367,  1.1663,  0.8828,  0.9800)     ( 1.1782,  1.1404,  0.8992,  0.9800)
key1Delta    ( 0.2535,  0.1412, -0.0421,  0.0400)     ( 0.2628,  0.1381, -0.0429,  0.0400)
key2Delta    (-0.1593, -0.0675,  0.2381, -0.0200)     (-0.1651, -0.0660,  0.2426, -0.0200)
keyLerpData  ( 3.7037, -0.1111,  2.0000, -2.0000)     ( 3.7037, -0.1111,  2.0000, -2.0000)
```
The on/off ratio of `key0` is `(1.0365, 0.9778, 1.0186)`, i.e. exactly E-0295's normalised 6500 K vector: the fold is one scalar-per-channel multiplier, so it cancels out of the two `key1Delta`/`key2Delta` differences only up to rounding and cannot touch `keyLerpData`.
- **Location**: VAs above; `.rodata` `0x3be010`, `0x3be170`
- **Excerpt**:
```
uniform            white balance OFF (docs/E-0047)        white balance ON (this script)
key0         (+1.1367, +1.1663, +0.8828, +0.9800)               (+1.1782, +1.1404, +0.8992, +0.9800)
key1Delta    (+0.2535, +0.1412, -0.0421, +0.0400)               (+0.2628, +0.1381, -0.0429, +0.0400)
key2Delta    (-0.1593, -0.0675, +0.2381, -0.0200)               (-0.1651, -0.0660, +0.2426, -0.0200)
```
- **Interpretation**: The table in E-0047 and in `docs/HOW_IT_WORKS.md` §3 (and therefore the Apex numbers repeated in `docs/FILTERLAB_MODEL.md` §3's H-4/H-5 lines) is `W(x)` with the white-balance term replaced by 1. It is arithmetically consistent with every other published constant, so nothing else is wrong; the single omitted step is `wb/L601(wb)`. Effect on a preview: `key0` is low by 3.6 % in red and high by 2.2 % in green. Run through the shader's own order (E-0050) — `lerp(L, rgb, k.w)`, then `k.rgb`, then ACES at `(2.51, 0.03, 2.43, 0.59)`/`0.14`, then `pow(1/2.2)` — over a 512-patch sweep of scene-linear values from 0.02 to 0.80, the largest per-channel change is **3 8-bit levels** (mean 1.8, mean signed `(+1.65, −1.06, +0.91)`), so it is a small **warm shift**, not noise. That is inside the "a few percent" bar `docs/HOW_IT_WORKS.md` §5 already sets, so it does not invalidate the preview by itself; but it is systematic (every pixel moves the same way) and free to fix, which is why the model should carry it. `docs/FILTERLAB_MODEL.md` §2/§3's "default white balance is 6500 K → neutral" is the sentence to correct. Limits: the 8-bit deltas come from a synthetic patch sweep, not game screenshots (no L4 claim), and exposure, the tone curve and `TonemappingRT` quantisation are held at their defaults. Separately, **the advertised temperature range is ambiguous**: the remap's documented span is 0–15000 K, but the curve's own channel clamps make the output constant outside roughly (6117, 7415) K, so a temperature far from 6500 K does **not** scale up as a preview author might assume — the ramp only becomes wide again below about 5000 K (5000 K gives `(0.9070, 0.9947, 1.2712)`, 10000 K gives `(1.4458, 0.8761, 0.4688)`), so the mapping is not monotone across the middle of its advertised range. That non-monotonicity is worth its own question before anyone exposes a temperature control in a preview.
- **Relates to**: H-12; Q-2; E-0046, E-0047, E-0172, E-0176, E-0178, E-0209, E-0212, E-0294, E-0295; issue #156 (T-59), T-42

### E-0297: `BRColorLabView` builds a Basic-panel slider's value as `clamp01((sel − lo) / (hi − lo))` and the Advanced path as `lerp(lo, hi, s)`, with `lo`/`hi` read from serialized view fields rather than compiled constants
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0229, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-5
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `assets/bin/Data/Managed/Metadata/global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `python3 tools/coi/elf_meta.py --apk-dir workspace/ex names <pattern>` for method VAs; then `scripts/bcgs_uniforms.py`'s `Bin` (E-0043 mapping, E-0061 page rule) with Capstone 5.0.7 to disassemble `BRColorLabView.GetBrightnessOffsetValue` (`0x8ce5d08`), `GetRealBrightnessOffsetValue` (`0x8ce5df8`), `GetSaturationValue` (`0x8ce5ec0`), `GetRealSaturationValue` (`0x8ce5f94`), `GetMasterColorKey` (`0x8ce67f0`) and the two call sites inside `OnColorProfileChange` (`0x8ce6248`, `0x8ce6528`). Direct-`bl` callers enumerated with `Bin.callers`; no other caller of the four helpers exists.
- **Observation**: `GetBrightnessOffsetValue(x0, s0, s1, s2)` returns `clamp01((s1 − s0) / (s2 − s0))`:
```
08ce5d58  fsub  s0, s8, s10          ; sel - lo   (s10 = s0 arg = lo)
08ce5d5c  fsub  s1, s9, s10          ; hi - lo    (s9 = s1 arg = hi, s8 = s2 arg = sel)
08ce5d6c  fdiv  s8, s0, s1           ; (sel - lo) / (hi - lo)
08ce5d80  fmov  s0, #1.00000000
08ce5d94  fcsel s0, s0, s8, gt       ; min(ratio, 1)
08ce5da0  fcsel s0, s1, s0, mi       ; 0 when ratio < 0  (s1 = 0.0, from movi d1)
```
`GetRealBrightnessOffsetValue(x0, s0 = lo, s1 = hi, w1 = which panel)` reads the slider object at `this+0x1e0` (w1 = 0) or `this+0x180` (w1 = 1), and returns `lerp(lo, hi, m)`:
```
08ce5e44  bl    #0x89a5b84           ; get_sliderValue
08ce5e48  fsub  s1, s9, s8           ; hi - lo
08ce5e54  fmadd s0, s0, s1, s8       ; lo + m*(hi - lo)
```
`GetSaturationValue` returns `clamp01(s0 / s1)` (`0x8ce5f08 fdiv s8, s9, s8`, same two `fcsel`s) and `GetRealSaturationValue` returns `m × s0` (`0x8ce5fdc` → `0x8ce5fe4 fmul s0, s0, s8`). The call sites pass serialized float fields of the view, not immediates: `OnColorProfileChange` calls `GetBrightnessOffsetValue(this+0x258, this+0x25c, m)` (`0x8ce6244`), `OnColorProfileChange` calls `GetSaturationValue(this+0x258, this+0x25c, m)` (`0x8ce6518`) and `GetRealSaturationValue(this+0x254, m)` (`0x8ce64d4`), and `GetMasterColorKey` calls `GetRealSaturationValue(this+0x254, m)` (`0x8ce685c`/`0x8ce6870`) and `GetRealBrightnessOffsetValue(this+0x258, this+0x25c, m)` (`0x8ce6874`–`0x8ce688c`). The hue path in the same function is `H = (hueSlider + this+0x260) × 45 / 360` with `45` loaded from `this+0x24c` and `360.0f` built as `0x43b40000` (`0x8ce6820`–`0x8ce6854`).
- **Location**: VAs above; `OnColorProfileChange` `0x8ce6050`, `GetMasterColorKey` `0x8ce67f0`
- **Interpretation**: This is the slider-position half of E-0044's `lerp(−1, 1, slider)` / `2 × slider`: both are "a ratio normalised over a span, then mapped onto a constant range", and the ratio is clamped to `[0, 1]`, so a share-code value outside the slider's span cannot be produced by dragging — only by import (E-0150 has no range checks). The spans themselves (`+0x254`, `+0x258`, `+0x25c`, `+0x260`, `+0x24c`) are **serialized prefab fields**, so their values live in the scene/prefab assets, not in the metadata; this entry does not establish them, and without them the exact panel position of a stored raw value cannot be computed (E-0230 (Arena PR #160 numbering, not ported)). One view only (single disassembler); no in-game confirmation (T-20b).
- **Relates to**: Q-5; E-0044, E-0150, E-0160, E-0161, E-0163; H-1, H-2

### E-0298: A web port has to keep three clamps that are not in Filter Lab's decoder, and one float32 truncation, or a legal share code renders differently in the preview than in the game
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0232, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); `scripts/bcgs_grade_model.py`
- **Method**: Implemented E-0157 (hue sectors), E-0158/E-0179 (`ConstrainValue`), E-0212 (`ConstrainKeys`) and E-0161 (`fcvtzs`) as written in those entries, then swept hue, tint and the Range fields to see which inputs reach a state Filter Lab's model cannot represent. Cross-checked the sector mapping by decoding swatch `k = 0…7` at tint `1000`.
- **Observation**: Swatch table at full tint — `HSVToRGB(k × 125 / 1000, 1, 1)`:
```
swatch  hue raw   colour              L601 (zone dimming)
   0        0     (1.00, 1.00, 0.00)   0.8860   <- pure Red
   1      125     (0.25, 1.00, 0.00)   0.6618   <- Orange
   2      250     (0.00, 1.00, 0.50)   0.6440
   3      375     (0.00, 0.75, 1.00)   0.5543
   4      500     (0.00, 0.00, 1.00)   0.1140
   5      625     (0.75, 0.00, 1.00)   0.3382
   6      750     (1.00, 0.00, 0.50)   0.3560
   7      875     (1.00, 0.25, 0.00)   0.4457
```
  Out-of-range hue, at tint `1000`: `1000 → (1, 1, 0)`; `1166 → (0.004, 1, 0)`; `1167 → (0, 0, 0)`; `−1 → (1, 0.994, 0)`; `−166 → (1, 0.004, 0)`; `−167 → (0, 0, 0)`. Tint above `1000` is HDR: tint `1300` at hue `176` gives `(−0.30, 1.00, −0.227)`. The range clamps are `(bri, sat, min, max) ≤ (1, 2, 5, 5)` after `R/1000` (so raw `1000/2000/5000/5000`), with a `+0.01` `≥` repair between neighbours; repaired values may exceed the `5` ceiling (E-0212).
- **Location**: `scripts/bcgs_grade_model.py` (`hsv_to_rgb`, `constrain_value`, `constrain_keys`, `key_lerp`)
- **Interpretation**: Four behaviours a preview must copy, none of which Filter Lab's `decode` does (docs/FILTERLAB_MODEL.md §1): (1) an out-of-range hue **zeroes the group's colour** instead of being rejected, which via `key.rgb` drives the whole frame's channels to zero; (2) `Tint > 1000` produces **negative** channels (`hdr: true` bypasses `Clamp01`), which survive into `key.rgb` because `ConstrainValue` clamps brightness and saturation only — not the colour; (3) the Range fields clamp to `5.0` after `R/1000`, so raw `6000` behaves as `5000` and a `+0.01` repair can push a band edge past `5`; (4) saturation below the key's floor clamps at `0` and above at `2`, so raw `2500` renders as `2000`. The swatch table also shows why E-0046's "orange dims to 0.739" line (E-0046 at `tint 100`, i.e. saturation `1.0`) and this table's `0.6618` differ: the dimming factor depends on the **tint** as well, because `HSVToRGB` desaturates the swatch toward white and white has a higher Rec.601 luma. Neither number is a constant per swatch.
- **Relates to**: Q-1, Q-5; E-0046, E-0150, E-0157, E-0158, E-0160, E-0161, E-0179, E-0212; H-1, H-2, H-4

### E-0299: E-0047's published Apex uniform example cannot be reproduced from the Apex share code: `key1Delta` and `key2Delta` have the wrong sign for `darkMax < midMin < midMax < brightMin`, and its `key0.rgb` needs a dark-group hue of about `890` raw, not `190`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0233, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); `scripts/bcgs_grade_model.py`
- **Method**: Ran the closed chain (E-0046 → E-0176 → E-0047) on docs/HOW_IT_WORKS.md §1's owner-confirmed Apex code `0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000`, with the white balance both at the shipped 6500 K and forced to the identity, and compared with E-0047's table. Then varied the dark group's hue over `0…1000` in steps of `5` and its brightness over four candidates to find which dark key would produce E-0047's `key0.rgb`.
- **Observation**: The model gives, at 6500 K / white balance off:
```
key0       (0.886, 1.104, 0.896, 0.980)   / (0.855, 1.129, 0.880, 0.980)
key1Delta  (0.034, 0.215, -0.064, 0.040)  / (0.033, 0.220, -0.063, 0.040)
key2Delta  (0.198, -0.107, 0.276, -0.020)/ (0.191, -0.109, 0.271, -0.020)
keyLerp    (3.704, -0.111, 2.000, -2.000)   <- agrees
```
  E-0047 publishes `key0 ≈ (1.137, 1.166, 0.883, 0.980)`, `key1Delta ≈ (0.254, 0.141, −0.042, 0.040)`, `key2Delta ≈ (−0.159, −0.068, 0.238, −0.020)`. Both `keyLerp` and the `.w` lanes agree exactly; only the RGB lanes of the two deltas and of `key0` differ. The closest dark-hue variants to E-0047's `key0.rgb` from this code are `hue 890, bri 100 → (1.109, 1.166, 0.973)` (green exact, red within `0.03`) with the blue channel still `0.09` off; no single dark key reproduces all three channels, and the white-balance mode changes `key0` far less than that.
- **Location**: `scripts/bcgs_grade_model.py` (`uniforms`); comparison target `docs/HOW_IT_WORKS.md` §3, E-0047
- **Interpretation**: The deltas' signs are fixed by the Range ordering (`key1Delta = W(mid) − W(dark)` with `darkMax < midMin`, E-0212) and by the shader's non-negative `saturate` weights (E-0050), so a negative `key1Delta` in **red** (blue is the only channel that is legitimately negative: `0.75072 < 0.80866`) and a positive `key2Delta` in red cannot come from the Apex code. E-0047 labels the table "Apex (Cranked), default white balance" and does not give the arithmetic behind it, so it reads as an illustrative worked example rather than a traced result; its `keyLerp` lane is right and its RGB lanes are not reproducible. This entry does not touch E-0047's structural claims (`key0 = W(dark)`, the two difference pairs, which E-0184 re-verified from the native lane trace, and no LUT); it marks the **numbers** in that example as unusable and gives a runnable replacement. That matters for the webapp because `docs/HOW_IT_WORKS.md` §3 repeats the same table.
- **Relates to**: Q-2, Q-3; E-0046, E-0047, E-0176, E-0184, E-0212, E-0231 (Arena PR #160 numbering, not ported); H-8

### E-0300: The `[+0xe0]` blend record is one object with the progress fraction at `+0x10`, target at `+0x18` and source at `+0x20`; every reader branches on `fraction < 1.0`, and in the readable image exactly one site writes the fraction
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0235, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: `Bin`/Capstone 5.0.7 with `workspace/recon/dv.py` for targeted disassembly and a resyncing linear sweep (`scripts/text_sweep.py`, `frac-read` and `frac-write` modes) for whole-image patterns, because `capstone.disasm(whole_text)` stops at the first word it cannot decode (see E-0302). Method names from `elf_meta.py methods` and the row→VA table. Sweep pattern for the readers: `fmov s0, #1.0` → `ldr s1, [xN, #0x10]` → `fcmp s1, s0`.
- **Observation**: the writer, in `0x73b1488` (`Lerp`, dtype 100684947), which is the last block before the function returns:
```asm
0x73b1dcc  bl   CopyFrom 0x998bea0          ; lerpProfile <- current
0x73b1dec  str  x20, [x8, #0x18]!           ; this = target profile   (inlined set_TargetProfile 0x98fd13c)
0x73b1e38  str  x21, [x8, #0x20]!           ; from = previous profile (inlined set_FromProfile 0x98fd194)
0x73b1e88  str  s8,  [x8, #0x10]            ; fraction <- the `t` argument
```
  and the reader, `GetBCGS` `0x9a16714` (dtype 100778046):
```asm
0x9a16740  ldr   x8, [x19, #0xe0]
0x9a16744  cbz   x8, 0x9a16760              ; no record -> [this+0xd0]
0x9a16748  fmov  s0, #1.00000000
0x9a1674c  ldr   s1, [x8, #0x10]            ; fraction
0x9a16750  fcmp  s1, s0
0x9a16754  b.lt  0x9a16824                  ; fraction < 1:  bl get_LerpProfile 0x998bd18
0x9a16758  ldr   x0, [x8, #0x18]            ; fraction >= 1: the target profile
```
  The same three-instruction test occurs **22 times** in the 179 MB `il2cpp` text, in `DoLerp` (`0x99067e8`), `get_realProfile` (`0x9a0f1e4`), `CheckSupportGodRay` (`0x9a10d68`), `CheckSupport` (`0x9a115a8`), `CheckSupportBloom` (6 sites), `GetBCGS` (2), `Update` and `UpdateParam` (2 each) at `0x9a306d4`–`0x9a31f2c`, `UpdateGodRayParam`, and the two bloom getters — i.e. every consumer of the post-effect profile, not just the grader. `get_LerpProfile` `0x998bd18` (dtype 100778178) and `get_Default` `0x998bc3c` (dtype 100778177) take no `this` in AArch64 (`x0 = x1 = xzr` at both call sites): they are static accessors returning the shared singleton.
- **Location**: VAs above; sweep in `scripts/text_sweep.py` (`frac-read`; `--check` re-runs the count)
- **Interpretation**: The layout is a three-field record, not a nested struct: `+0x10` float progress, `+0x18` target `CODPostEffectProfile`, `+0x20` source. The predicate is a **strict** `fraction < 1`, so `f = 1` and any value above it read as "finished", and a negative fraction reads as "not finished" and would hand back the lerp copy — a port must clamp, the game does not have to because `Lerp` clamps its own argument before storing it (E-0301). Ownership matters for T-33/T-47: the fraction is not advanced by the post-effect component or by `ApplyPostEffectProfile` (`0x9a16a9c` writes only `+0x18` via `set_TargetProfile`), it is advanced by one `Lerp` entry point that also writes both profile pointers, which makes "start a blend" and "advance a blend" the same call. That is a single-caller write in a 179 MB image, so the L3 caveat is narrow but real: a hotfix or a method on a relocated page could also write `+0x10`.
- **Relates to**: Q-2; E-0219; T-33, T-47

### E-0301: A blend **can** be mid-flight while the frame is graded, because the grade path re-reads the blend record every frame: `SetBCGSParam` calls `GetBCGS` and computes the uniforms from whatever it returns, and there are two independent blend drivers (style blend on the fraction, zone/range blend on its own timer)
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0236, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: Disassembled the four callers of `ApplyPostEffectProfile` and the three callers of `SetBCGSParam 0x9965324` (dtype 100814079), followed each blend driver's ramp arithmetic, and read the duration field out of the trigger-zone config list. All VAs from `elf_meta.py methods`.
- **Observation**: the grade path re-reads the record on every call, `SetBCGSParam 0x9965324`:
```asm
0x9965420  ldrb  w8, [x21, #0x930]        ; skip if the component is disabled
0x9965430  bl    GetBCGS 0x9a16714        ; -> the lerp copy, or the target
0x9965434  mov   x20, x0
0x9965454  bl    CalcUniforms 0x9983504   ; key0/key1/key2/keyLerp from THAT profile
```
  Driver 1, the style blend, `0x73b1488` `Lerp`: `t` arrives in `s0`, is stored to `+0x10` (E-0300), then `DoLerp 0x73b23c0` writes the interpolated sub-settings, and the same call ends with `SetBCGSParam`. It has **no** direct caller in the readable image. Driver 2, the zone/range blend, `Update` `0xc0ac0d0`–`0xc0ac1bc`:
```asm
0xc0ac170  bl    CountShowRange 0xc0ac224
0xc0ac1a0  fmov  s0, #1.00000000
0xc0ac1b0  fcsel s0, s0, s8, gt           ; clamp01(...)
0xc0ac1b8  fcsel s0, s1, s0, mi
0xc0ac1bc  bl    UpdatePostProcess 0xc0ac36c -> SetBCGSParam
```
  with `CountShowRange` returning `1 − sqrt(sqrDist)/radius`, and the ticker's own time ramp in `Update` `0x9904e48`–`0x9904eb0`:
```asm
0x9904e60  ldr   s9, [x8, #0x14]           ; duration, seconds
0x9904e8c  fdiv  s0, s8, s9                ; deltaTime / duration
0x9904e9c  fadd  s0, s10, s0               ; progress + that
0x9904eac  fcsel s0, s2, s1, mi            ; clamp to [0, 1]
0x9904eb0  str   s0, [x19, #0x78]          ; the ticker's own progress
```
- **Location**: VAs above; `Lerp 0x99053f4` (ticker, `t` at `+0x78`), `UpdatePostProcess 0xc0ac36c`, `UpdatePostProcessParams 0xc0ac480`, `CountShowRange 0xc0ac224`
- **Interpretation**: The answer to both halves of T-47 is **yes**. A blend is not a shader-side fade and not a queued swap: the CPU re-reads the blend record at grade time, so a mid-blend frame is graded with a profile that is itself the interpolated one, and `0 < f < 1` coexists with grading for the whole blend. Two drivers can be mid-flight at once and they do not share state — the style blend owns `[+0xe0]+0x10`, the zone/range blend owns its own `+0x78` and lerps into its own `BCGSColorGradingSetting` before pushing it. Consequences a webapp must copy: (1) interpolate the **profiles**, then recompute `key0/key1Δ/key2Δ/keyLerp` — never interpolate the uniforms, since `keyLerp = (1/(m0−d), …)` is a reciprocal of the band edges (E-0212) and a straight average of two uniforms is not the uniform of the average; (2) the zone ramp is `1 − dist/radius`, linear in distance, and the enter ramp is `dt/duration` clamped, linear in time; (3) duration lives in the trigger-zone config (`cfg+0x14`), i.e. per-zone asset data, not a compiled constant, so a preview's "blend speed" is a per-zone setting it cannot read from the share code. Everything here is L3; the one gap is that the style driver's caller list is empty, so **what** calls `Lerp 0x73b1488` (a hotfix, a UI action, or a serialized Unity message) is unproven.
- **Relates to**: Q-2, Q-6; E-0212, E-0219, E-0300; T-33, T-47

### E-0302: Correction — `0x9a0c4b0` is not the blend record's constructor; it belongs to a class that stores the float pair `(100, 150)` at `+0x18`, and two tooling traps (Capstone stops at the first undecodable word; `elf_meta.type_def` misreads type indices)
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena.ai Agent Mode); ported to PR #109 from Arena PR #160, where it was E-0237, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `lib/arm64-v8a/libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`)
- **Method**: Followed the constructor's own class-pointer load, read the `.rodata` literal it copies, and compared with what `set_TargetProfile 0x98fd13c` stores at the same displacement. Then re-ran two sweeps that had returned implausible results and checked the disassembler's coverage.
- **Observation**: the constructor's own body:
```asm
0x9a0c4b0  .ctor
0x9a0c4e4  adrp  x8, #0x3bb000
0x9a0c4ec  ldr   d0, [x8, #0x3c0]      ; .rodata 0x3bb3c0 = 100.0, 150.0
0x9a0c4f0  ldr   x0, [x9, #0x730]      ; its own class pointer, 0x1044e730
0x9a0c4f4  str   d0, [x19, #0x18]      ; a pair of floats
```
  against the setter that the blend record actually uses, `set_TargetProfile 0x98fd13c`: `str x1, [x0, #0x18]!` — a managed object reference at the same displacement. And the two tooling traps, measured:
```
capstone.disasm(whole 179,512,660-byte text)  -> 1993 instructions, stops at 0x450effc
resyncing 4-byte sweep, same text            -> 22 matches for the +0x10 test (E-0300)
elf_meta.Metadata.type_def(100779139)        -> unpack_from needs 8,112,347,916 bytes (buffer 63,951,972)
```
- **Location**: `0x9a0c4b0`, `.rodata 0x3bb3c0`, `0x98fd13c`; `scripts/text_sweep.py`, `tools/coi/elf_meta.py:122`
- **Interpretation**: Two claims from the T-47 reconnaissance are withdrawn. First, `0x9a0c4b0` cannot be the blend record's constructor: it initialises `+0x18`/`+0x1c` with `(100.0, 150.0)`, which are a range pair, and the same `+0x18` slot holds a profile pointer everywhere else; its class pointer (`0x1044e730`) is also not the one the profile setters use. The blend record is therefore constructed somewhere this image does not reach (the type row 160949's declaring type has only this one method bound), and its `+0x10` starts at whatever `set_instance_Profile 0x9a0f18c` hands it. Treat "fraction initial value = 0" as **unproven**. Second, the tooling: `Bin.code` is 179 MB of decoded text that is not uniformly decodable, so any `for ins in md.disasm(b.code, b.base)` sweep silently truncates after a few kilobytes — two of this session's sweeps returned 0 hits for that reason alone, and the same trap applies to `sweep`-style scripts written by other agents. The reliable form is a 4-byte resyncing loop (or a byte-word filter), as used for E-0300's 22-site count. Both caveats are recorded here rather than only in a chat log so a later agent does not trust a zero-hit result from a single `disasm` pass.
- **Corrects**: the 2026-11-26 T-47 reconnaissance notes, which recorded `0x9a0c4b0` as the blend record's constructor (`+0x18` from `.rodata 0x3bb3c0`)
- **Relates to**: Q-2; E-0300, E-0301; T-47

### E-0303: The profile-lerp fraction behind `CODPostEffectChain+0xe0` is advanced in one place — the post-effect-style / trigger-zone component's own `Update`, by `±deltaTime / [cfg+0x14]` — and switching Graphic Style or applying a share code never touches it
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0285, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): component `Update` `0x9904c00`, its `Lerp` `0x99053f4`, `DoLerp` `0x99061dc`, `ResetState` `0x98fee2c`, `set_PostEffectStyle` `0x98fe890`, `CODPostEffectChain.ApplyPostEffectProfile` `0x9a16a9c`
- **Method**: Capstone 5.0.7 over `tools/coi/elf_meta.py`'s `LibUnity.read` (E-0061's page rule), LIEF for the relocation table, and direct-`bl` cross-references decoded from real branch encodings over the whole `il2cpp` section. Every float store at displacement `0x10` was enumerated in the post-effect cluster (`0x98fd000`–`0x9907000`) and in `ApplyPostEffectProfile`; stack slots (`[sp]`, `[x29]`) were excluded. Reproduce with `workspace/tools/venv/bin/python scripts/posteffect_lerp_trace.py --selftest` then without `--selftest`.
- **Observation**: `ApplyPostEffectProfile` (`0x9a16a9c`) stores nothing at displacement `0x10` anywhere in its `0x270` bytes; its only connection to the lerp object is `get_LerpProfile` (`0x998bd18`) → `CopyFrom` (`0x998bea0`) into the shared live profile, and `set_TargetProfile` (`0x98fd13c`). The fraction at `[+0xe0]+0x10` has exactly three writers: the component's `Lerp` publishes its own copy `str s8,[x8,#0x10]` (`0x9905a4c`), and two functions zero it — `ResetState` `str wzr,[x19,#0x78]` (`0x98fef04`) and `set_PostEffectStyle` `str wzr,[x19,#0x78]` (`0x98fe90c`). The value itself is integrated in `Update` (`0x9904c00`): `ldr s9,[x8,#0x14]` (`[cfg+0x14]`, the duration), `ldr s10,[x19,#0x78]`, `bl get_deltaTime`, `fdiv s0,s8,s9` (`0x9904e8c`), `fadd s0,s10,s0` (`0x9904e9c`), then a `fcmp`/`fcsel` pair clamps to `[0,1]` and stores to `[this+0x78]` (`0x9904eb0`); the leaving branch is the same with `fsub s0,s10,s0` (`0x9905374`). `DoLerp` has one caller, the component's own `Lerp` (`0x9905750`), and calls `BCGSColorGradingSetting.Lerp` once per frame (`0x9906858`) with `get_LerpProfile()->[+0x20]` as destination.
- **Excerpt**:
  ```
  0x9904e60  ldr      s9, [x8, #0x14]
  0x9904e64  ldr      s10, [x19, #0x78]
  0x9904e8c  fdiv     s0, s8, s9
  0x9904e9c  fadd     s0, s10, s0
  0x9904eb0  str      s0, [x19, #0x78]
  0x9905368  fdiv     s0, s8, s9
  0x9905374  fsub     s0, s10, s0
  0x9905a4c  str      s8, [x8, #0x10]
  ```
- **Location**: VAs above
- **Interpretation**: This answers T-47's "who advances `+0xe0`". The blend is owned by one component (the post-effect-style / trigger-zone controller whose profiles come from `GetPostProfileByStyle` and whose `Update` also drives `PostEffectStyle` at `[this+0x78]`); it is linear in wall-clock time over a serialized duration `[cfg+0x14]`, not frame-counted, and it is the only thing that moves the fraction. Because the two style/apply entry points write neither the fraction nor its duration, a Graphic Style switch or a share-code apply does **not** start a blend by itself — consistent with E-0219, and it means the polarity question in the T-47 handoff (whether `GetBCGS` returns the live profile or the target while `t < 1`) does not bind on the apply path: `t` is 1.0 there (or 0.0 immediately after `ResetState`/`set_PostEffectStyle`, from which the component ramps it back up). The destination of the per-frame blend is the shared `get_LerpProfile()` object, i.e. the same object `GetBCGS` returns while a ramp is in flight, so in-flight frames are blended colour keys rather than one profile or the other. Which scenes carry this component, and what its default duration is, are not read here.
- **Relates to**: Q-2, Q-6; E-0158, E-0171, E-0186, E-0212, E-0219; T-33, T-47

### E-0304: While the profile-lerp fraction is below 1.0, `GetBCGS` returns the *target* profile, and only at or above 1.0 the shared live profile — the opposite way round from the T-47 handoff note
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0286, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `CODPostEffectChain.GetBCGS` `0x9a16714`, `get_LerpProfile` `0x998bd18`, `get_TargetProfile` `0x98fd134`, `get_FromProfile` `0x98fd18c`, `get_realProfile` `0x9a0f1dc`
- **Method**: Disassembly of `GetBCGS` end to end and of the four one-liner accessors it branches to; the lerp object's published fields were read from the component's `Lerp` (`0x99053f4`: `str x20,[x8,#0x18]`, `str x19,[x8,#0x20]`, `str s8,[x8,#0x10]`). `scripts/posteffect_lerp_trace.py` prints the block and asserts the branch target.
- **Observation**: `GetBCGS` loads `x8=[this+0xe0]`; if null it returns `[this+0xd0]`. Otherwise `s0=1.0`, `s1=[x8+0x10]` (the fraction), `fcmp s1,s0`, `b.lt 0x9a16824`; the fall-through at `0x9a16758` loads `x0=[x8+0x18]` and jumps to the common tail at `0x9a16764`. `0x9a16824` is `mov x0,xzr; mov x1,xzr; bl 0x998bd18` (`get_LerpProfile`). `get_TargetProfile` (`0x98fd134`) is `ldr x0,[x0,#0x18]`, `get_FromProfile` (`0x98fd18c`) is `ldr x0,[x0,#0x20]`, and the component's `Lerp` stores `x19` (its source profile) at `+0x20` and `x20` (its destination) at `+0x18`, so `+0x18` is the target and `+0x20` the live/from profile. `get_realProfile` (`0x9a0f1dc`) and the chain's own `realProfile` reader repeat the identical `fcmp`/`b.lt` shape with the same operands.
- **Excerpt**:
  ```
  0x9a16740  ldr      x8, [x19, #0xe0]
  0x9a16744  cbz      x8, #0x9a16760
  0x9a16748  fmov     s0, #1.00000000
  0x9a1674c  ldr      s1, [x8, #0x10]
  0x9a16750  fcmp     s1, s0
  0x9a16754  b.lt     #0x9a16824
  0x9a16758  ldr      x0, [x8, #0x18]
  0x98fd134  ldr      x0, [x0, #0x18]
  0x98fd18c  ldr      x0, [x0, #0x20]
  ```
- **Location**: VAs above
- **Interpretation**: The T-47 handoff note read this block as "`fcmp s1,#1.0; b.lt -> ldr x0,[x8,#0x18]`", i.e. target while below 1.0 and something else above. The branch goes the other way: below 1.0 the loader leaves for `get_LerpProfile`, at or above 1.0 the fall-through loads the target. Functionally this is harmless, because the component publishes its moving copy at `+0x10` alongside the two profiles and blends the shared live profile towards the target every frame (E-0303), so the shared object already carries the current mix; the branch is a liveness check, not the blend. It matters for anyone modelling a mid-transition frame from `GetBCGS` alone: the profile the grade receives during a ramp is `get_LerpProfile()`, whose BCGS is the per-frame lerp, and a `t` of exactly 1.0 is the only state that returns the target object itself. The polarity is L3 for the four accessors and the component's stores; what the grade does with a shared object that is also the CGSL destination is E-0303's reading, not re-derived here.
- **Relates to**: Q-2; E-0171, E-0219, E-0303, E-0305; T-47

### E-0305: In-flight profile blends are linear in the raw colour keys, so a mid-ramp frame's `keyLerpData` and per-band products are not a linear mix of the two endpoints
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0287, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-3
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `BCGSColorGradingSetting.Lerp` `0x99837d4`, `ColorKey.Lerp` `0x99839fc`, `ColorKey.CopyFrom` `0x9984028`, `CalculateShaderUniformData` `0x9983504`, `CaculateRuntimeKeyLerpValue` `0x998320c`
- **Method**: Read the lerp chain field by field against the uniform builder already recorded in E-0176/E-0184 and the `keyLerp` form in E-0186/E-0212, then evaluated the composite at the shipped default Range for `t = 0.5`. No game bytes are needed beyond the field offsets.
- **Observation**: `BCGSColorGradingSetting.Lerp` interpolates `[dst+0x20]` (the Range vector) as `a + (b−a)·clamp01(t)` (`0x9983880`, `fmadd s0,s1,s2,s0` on `fsub s1,s1,s0`) and delegates each colour key to `ColorKey.Lerp` `0x99839fc`, which uses `Color.Lerp` on colour (`+0x10`) and the same `fmadd` shape on brightness/saturation/min/max (`+0x20`, `+0x24`, `+0x28`, `+0x2c`). There is no field that is interpolated *after* the uniform build: `CalculateShaderUniformData` (`0x9983504`) and `CaculateRuntimeKeyLerpValue` (`0x998320c`) take no interpolation parameter and read the same `ColorKey` fields that `Lerp` just wrote.
- **Excerpt**:
  ```
  0x9983860  fmov     s2, #1.00000000
  0x998386c  fsub     s1, s1, s0
  0x9983870  fcmp     s8, s2
  0x9983874  fcsel    s2, s2, s8, gt
  0x9983880  fmadd    s0, s1, s2, s0
  0x9983884  str      s0, [x21, #0x20]
  0x9983b24  fsub     s1, s1, s0
  0x9983b28  fmadd    s0, s1, s8, s0
  0x9983b2c  str      s0, [x19, #0x28]
  ```
- **Location**: VAs above
- **Interpretation**: With E-0212's closed form, a Range of `(d, m0, m1, b0)` becomes `keyLerp = (1/(m0−d), −d/(m0−d), 1/(b0−m1), −m1/(b0−m1))`. Interpolating the four handles and then forming the reciprocals is **not** the same as interpolating the four `keyLerp` components, so a mid-ramp frame's band edges move non-linearly even though the handles move linearly; the same holds for the per-band products `(1+bri)·colour·L601(colour)` and for the `key0`/`key1Delta`/`key2Delta` differences, which are contrasts between two interpolated keys. Two consequences worth stating for the webapp: a preview that wants to show a transition must re-derive the uniforms from the interpolated *keys* each frame rather than cross-fading the two rendered images' uniforms, and a single still frame captured mid-transition cannot be decomposed into "X % of style A" without the transition's `t` and duration. The magnitude at the default Range is small because both endpoints share it; it is not zero when a code or zone moves the Range. Nothing here changes the steady-state model in `docs/FILTERLAB_MODEL.md` §3.
- **Relates to**: Q-2, Q-3; E-0046, E-0176, E-0184, E-0186, E-0212, E-0303, E-0304; T-47

### E-0306: `EnableAutoExposureInCurrentScene` is not a per-map authoring field: its setter recomputes it as `requested && !chain.IsEffectEnabled(9)`, tying the CPU probe path to the post-effect chain's own auto-exposure effect bit
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0288, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-1.1 `global-metadata.dat`
- **Method**: `tools/coi/elf_meta.py --disasm` around the two `set_EnableAutoExposureInCurrentScene` copies (`0xb81349c`, `0x9961a20`) and the one-line getter `0xb813494`; direct-`bl` cross-references decoded from real branch encodings over the whole `il2cpp` section for the setter; method names from the A-1.1 method table. The callers were resolved to owning methods from `/tmp/vamap.json` (493,116 rows, E-0043's code-pointer table).
- **Observation**: The B copy (`0xb81349c`) is readable end to end: it loads the post-effect chain singleton (`bl 0x9a0d0c0`, `get_Instance`), calls `bl 0x9a18790` (`IsEffectEnabled`, `mov w8,#1; lsl x8,x8,x1; ldp x9,x10,[x0,#0x1a8]; tst` — a bit test on the chain's enabling mask) with `w1 = 9`, XORs the result with 1, ANDs it with the incoming `w1`, and stores the byte at `[this+0x74]`. The getter is `ldrb w0,[x0,#0x74]; ret` (`0xb813494`). The setter has **no direct caller** anywhere in the section (the state is written once at scene setup and then only flipped by the callers below). The A-pair copy is called from seven sites, all inside gameplay controller methods that bracket a special camera: `StartVTOLController+0x1f8` and `EndVTOLController+0x4a8`, `StartChopperGunnerController+0x1f8` and `EndChopperGunnerController+0x3f8`, `StartAC130Controller+0x32c` and `EndAC130Controller+0x2f4`, and `Reset+0x394` — with `w1 = 0` at the three `Start*` sites and `w1 = 1` at the three `End*` sites plus `Reset`.
- **Excerpt**:
  ```
  b813558: mov      x0, xzr
  b81355c: mov      x1, xzr
  b813560: bl       #0x9a0d0c0        ; get_Instance (CODPostEffectChain)
  b813564: cbz      x0, #0xb813590
  b813568: mov      w1, #9
  b81356c: mov      x2, xzr
  b813570: bl       #0x9a18790        ; IsEffectEnabled(9)
  b813574: eor      w8, w0, #1
  b813578: and      w8, w8, #1
  b813580: strb     w8, [x19, #0x74]
  ```
- **Location**: VAs above
- **Interpretation**: This answers the "who sets it" half of T-44, and it is not a per-map asset: the field is a **runtime suppression latch**. The only writes are (a) the scripted killstreak cameras — `Start*` passes `0` and `End*` passes `1` for VTOL / Chopper Gunner / AC130, with `Reset` also passing `1` — which switch the CPU probe metering off while the player is looking through one of those views and back on afterwards, and (b) the B-copy setter, which recomputes the byte from the post-effect chain's effect bit 9 rather than from any scene or map data. So CPU auto-exposure follows the chain's own auto-exposure effect enablement, and E-0226's probe path is what runs when that bit is clear. Level is L2 rather than L3 because the A pair's `set_` VA (`0x9961a20`) resolves into the middle of a much larger routine whose field store at `0x99621bc` (`ApplyProbeAnchorForRenderers`) is a *different* `+0x74` on a *different* object (`[x19+0x220]`, a probe-anchor block, adjacent to `+0x70` and `+0x6c`), so the A-pair setter's own store was not located; the B pair is clean and self-contained. Not checked: what sets chain effect bit 9 (that is T-32's `m_UseAutoExposure` consumer side, E-0217/E-0226) and whether any asset can set the scene byte directly through a serialization path that does not go through this setter.
- **Relates to**: Q-2, Q-6; E-0187, E-0217, E-0226; T-32, T-44

### E-0307: Chain bit 9 is `UseComputeShaderForAutoExposure()` — the exact quantity `+0xd8`/`isCSAE` already holds — and `Update` re-derives `+0xd8` from it every frame, so the CPU probe path is the complement of the GPU compute path
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0289, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `UpdateFlag` `0x9a1e638`, `UseComputeShaderForAutoExposure` `0x9a1ee00`, `ShouldUseAutoExposureInCurrentQuality` `0x9a3add0`, `BeAbleToUseComputeShaderForAutoExposure` `0x9a3ae30`, `DeviceFitForComputeShader` `0x9a1dabc`, `Update` `0x9a301a0`, and `get_UseSSAO` `0x9a1eea0` for the contrast
- **Method**: `tools/coi/elf_meta.py --disasm` over `UpdateFlag` (0x7a8 bytes, every `+0x1a8` writer inspected), plus direct-`bl` cross-references decoded from real branch encodings for the two helpers and for `Update` (0x9c8 bytes). Method boundaries from the A-1.1 code-pointer table (E-0043). Reproduce with `workspace/tools/venv/bin/python scripts/autoexposure_flag_trace.py --selftest`.
- **Observation**: `UpdateFlag` clears `+0x1a8` (`str xzr,[x19,#0x1a8]`, `0x9a1e694`), then calls `UseComputeShaderForAutoExposure` (`bl 0x9a1ee00`, `0x9a1e6b8`) and stores its low bit to `+0xd8` (`and w11,w0,#1; strb w11,[x19,#0xd8]`, `0x9a1e6c0`/`0x9a1e6c8`), keeping the whole result in `w20`. Later it rebuilds the mask one bit at a time. Bit 9 (`0x200`) is ORed in from `w20` alone: `tst w20,#1; mov w9,#0x200; csel x9,x9,xzr,ne; orr x8,x8,x9` (`0x9a1e9d8`–`0x9a1e9f0`), in the same block where a separate `bl 0x9a1eea0` (`get_UseSSAO`) feeds bit 24 (`mov w8,#0x1000000`, `0x9a1e9c8`). `UseComputeShaderForAutoExposure` (`0x9a1ee00`) is `if (!ShouldUseAutoExposureInCurrentQuality()) return 0; else return BeAbleToUseComputeShaderForAutoExposure();` — the first is `profile.exposure+0xec` (`[x0+0xd0]→[+0x78]→ldrb [+0x10]`, `cmp w8,#4` at `0x9a3ade4`) and the second tail-calls `DeviceFitForComputeShader` (`0x9a1dabc`) when the profile's exposure block is present and enabled.
- **Excerpt**:
  ```
  0x9a1e6b8  bl       0x9a1ee00            ; UseComputeShaderForAutoExposure()
  0x9a1e6c0  and      w11, w0, #1
  0x9a1e6c8  strb     w11, [x19, #0xd8]    ; isCSAE, written before the mask is rebuilt
  0x9a1e9c4  bl       0x9a1eea0            ; get_UseSSAO -> bit 24
  0x9a1e9c8  mov      w8, #0x1000000
  0x9a1e9d0  mov      w9, #0x200           ; bit 9, from w20 (the AE result), not from this call
  0x9a1e9d8  tst      w20, #1
  0x9a1e9f0  str      x8, [x19, #0x1a8]
  0x9a3041c  ldr      w8, [x19, #0x1a8]
  0x9a3042c  ubfx     w8, w8, #9, #1
  0x9a30430  strb     w8, [x19, #0xd8]     ; isCSAE = bit 9 of (mask & disableMask)
  ```
- **Location**: VAs above
- **Interpretation**: This closes E-0306's open edge and completes T-32's "who enables it" half. Bit 9 is not set by any authoring field: it is recomputed once per `UpdateFlag` (only when the dirty byte `+0x1a2` is set, checked at `0x9a30434`/`0x9a30440`) from the profile's compute-support triple — quality index > 4, the profile's `exposure+0xec` enable byte, and the device fit — and `Update` copies it back out of the effective mask (`mask & +0x1b0`) into `+0xd8`. Since `UpdateFlag` also writes the same boolean to `+0xd8` directly at `0x9a1e6c8`, bit 9 adds nothing to `+0xd8` except the `& +0x1b0` interplay: the two writes agree unless the disable mask clears the bit. E-0217 read the `+0xd8` write at `0x9a1e6c8` and attributed it to a helper it did not name; the helper is `UseComputeShaderForAutoExposure`, which is the same predicate `ShouldUseAutoExposureInCurrentQuality`/`BeAbleToUseComputeShaderForAutoExposure` behind E-0217's own reading, so the two agree. With E-0306's `EnableAutoExposureInCurrentScene = requested && !IsEffectEnabled(9)`, the CPU probe path is therefore exactly the complement of the compute path — the structural reason E-0217's keyword gate and E-0226's CPU branch can never both be live. Not claimed here: the per-map value of `exposure+0xec` (still unread), and whether the `+0xec` byte read by `ShouldUseAutoExposureInCurrentQuality` is the same "quality index" E-0217 named.
- **Relates to**: Q-2, Q-6; E-0208, E-0217, E-0221, E-0226, E-0306; T-32, T-44

### E-0308: In `CODPostEffectChain.Update` the `isCSAE` decision is read from the mask `UpdateFlag` built one frame earlier, and the BCGS key apply (`UpdateParam`) is called before the AE histogram pass, so exposure is metered against an already-graded frame
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0290, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `CODPostEffectChain.Update` `0x9a301a0`, `UpdateFlag` `0x9a1e638`, `UpdateParam` `0x9a31c60`, `SetupCommandBuffer` `0x9a2d37c`, `SetupPostAllCommandBuffer` `0x9a2d494`, `SetupWorldCommandBuffer` `0x9a22110` and its relocated copy at `+0x30000` (`0x9a52110`)
- **Method**: Direct-`bl` cross-references decoded from real branch encodings over `Update` (0x9c8 bytes) and over `SetupCommandBuffer` (0x118 bytes, ending at the next metadata method start); every target resolved to its owning metadata method from the A-1.1 code-pointer table. The AE call site inside the relocated copy was found by scanning that copy's body for `bl` targets, not by assuming one.
- **Observation**: `Update` writes `+0xd8` (`strb w8,[x19,#0xd8]`, `0x9a30430`) and only then calls `UpdateFlag` (`bl 0x9a1e638`, `0x9a30444`), `UpdateEffectRT` (`0x9a305dc`), `UpdateParam` (`0x9a305e8`) and `SetupCommandBuffer` (`0x9a305f0`), in that order. `SetupCommandBuffer` (`0x9a2d37c`) calls, in order: `SetupCameraRT` `0x9a1fdac`, `ClearCommandBuffers` `0x9a13274`, `UpdatePPCameraDepth` `0x9a20184`, `SetupWorldCommandBuffer` `0x9a22110`, `SetupUICommandBuffer` `0x9a2c3fc`, `SetupPostAllCommandBuffer` `0x9a2d494`. The auto-exposure pass is *not* in `SetupWorldCommandBuffer`'s body at `0x9a22110` (which is only a 0x5c-byte guard plus a tail `b 0xd008b14`): the live body is the relocated copy at `0x9a52110`, and that body calls `bl 0x9a55b3c` at `0x9a5241c` — the `+0x30000` copy of `DoAutoExposureComputeShaderPass` `0x9a25b3c`. Immediately after that call the same body branches on the frame's `isCSAE` byte (`ldrb w8,[x19,#0xd8]`, `0x9a5243c`) to pick one of two icalls.
- **Excerpt**:
  ```
  0x9a3041c  ldr      w8, [x19, #0x1a8]    ; Update: mask built by the PREVIOUS frame's UpdateFlag
  0x9a3042c  ubfx     w8, w8, #9, #1
  0x9a30430  strb     w8, [x19, #0xd8]
  0x9a30444  bl       #0x9a1e638           ; UpdateFlag: rebuilds the mask for the NEXT frame
  0x9a305e8  bl       #0x9a31c60           ; UpdateParam: pushes this frame's BCGS keys
  0x9a305f0  bl       #0x9a2d37c           ; SetupCommandBuffer
  0x9a2d43c  bl       #0x9a2d494           ;   -> SetupPostAllCommandBuffer
  0x9a5241c  bl       #0x9a55b3c           ;     -> DoAutoExposureComputeShaderPass (+0x30000 copy)
  ```
- **Location**: VAs above
- **Interpretation**: This answers T-32's ordering half, and it comes out in two parts. **Lag:** `Update` reads bit 9 into `+0xd8` before calling `UpdateFlag`, so the `isCSAE` value frame *n*'s passes consume comes from the mask rebuilt during frame *n-1*; the mask written later in the same call is what frame *n+1* reads. **Position:** the histogram pass is recorded from `SetupPostAllCommandBuffer`, which `UpdateParam` precedes in the same `Update`, so the pass that meters the scene runs after this frame's BCGS keys were applied. Together that means the metered input is the previous frame's graded, tone-mapped output — the same conclusion E-0226 reached for the CPU probe path from the other side, and the reason the two exposure modes are interchangeable in the model. This also corrects E-0208/E-0217's *location* only, not their content: the AE pass is in the post-all command buffer reached through the relocated `SetupWorldCommandBuffer` copy, not in the `SetupWorldCommandBuffer` body at its metadata VA (E-0061's page rule applies to the page, not to whole-function relocation, and this function's body is stored +0x30000). Not derived here: the order *within* the recorded command buffer between this pass and the Uber draw (recorded order is not C call order and was not traced), and whether the pass writes the 1x1 texture `EXPOSURE_WITH_TEXTURE` samples.
- **Relates to**: Q-2, Q-4; E-0061, E-0208, E-0217, E-0221, E-0226, E-0307; T-32

### E-0309: `ApplyLobbyProfile` and `ApplyEffectiveProfile` both end in the same `ApplyPostEffectProfile` call, so lobby and match share one binding path; what differs is which asset each resolves, and lobby applies it before the match even starts
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0291, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `ApplyLobbyProfile` `0xc53b4c8`, `ResolveLobbyProfileAssetID` `0xc53b194`, `ApplyEffectiveProfile` `0xc538d2c`, `ApplyTemporaryOverridePostProfile` `0x66c689c`, `ResetTemporaryOverridePostProfile` `0x66c69f0`, `ApplyGraphicsStyle` `0x66c494c`, the ticker `Update` `0xc53ba74`, and `CODPostEffectChain.ApplyPostEffectProfile` `0x9a16a9c`
- **Method**: `tools/coi/elf_meta.py --disasm` over each method end to end, `bl` targets decoded from real encodings and resolved to metadata names, and field-store scans (`str`/`strb` unsigned-immediate, stack frames excluded) over each body to see which of the three fields each function writes. No asset packs opened.
- **Observation**: All three entry points terminate in the same call. `ApplyLobbyProfile` (`0xc53b4c8`) resolves an id with `bl 0xc53b194` (`ResolveLobbyProfileAssetID`, `0xc53b5bc`), and on its success path calls `ApplyPostEffectProfile` (`bl 0x9a16a9c`, `0xc53b888`) and then caches the profile pointer at `[this+0x38]` (`str x22,[x8,#0x38]!`, `0xc53b898`) and the id at `[this+0x18]` (`str w21,[x19,#0x18]`, `0xc53b8d4`). `ApplyEffectiveProfile` (`0xc538d2c`) instead builds the profile from owner overrides — `RemoveInvalidOverrides` (`0xc53a7cc`), `get_EnableTemporaryPostEffectOverride` (`0xc538994`), `FindEffectiveOverride` (`0xc53af68`), `EnsureOverrideProfile` (`0xc53abf8`) — then calls the same `ApplyPostEffectProfile` (`0xc539358`, with `w2 = 0` instead of lobby's `x2 = 0`), and writes `[this+0x48]` (`0xc5391c8`, `0xc539288`, `0xc5393ec`) and `[this+0x18]` (`0xc5393e8`). The ticker's `Update` (`0xc53ba74`) is the only caller of `ApplyEffectiveProfile` (`0xc53bb04`) and guards it with `[this+0x28]` (a "lobby profile active" byte), `EnableTemporaryPostEffectOverride`, `[this+0x48]` and `IsOverrideOwnerValid` (`0xc53a978`).
- **Excerpt**:
  ```
  c53b5bc  bl       0xc53b194        ; ApplyLobbyProfile -> ResolveLobbyProfileAssetID
  c53b888  bl       0x9a16a9c        ; ApplyPostEffectProfile
  c53b898  str      x22, [x8, #0x38]!; cache profile
  c53b8d4  str      w21, [x19, #0x18] ; cache id
  c539358  bl       0x9a16a9c        ; ApplyEffectiveProfile -> the same call
  c5391c8  str      ..., [x19, #0x48] ; override/effective slot
  c53baa0  ldrb     w8, [x19, #0x28] ; Update: lobby-profile-active gate
  c53bb04  bl       0xc538d2c        ; Update -> ApplyEffectiveProfile
  ```
- **Location**: VAs above
- **Interpretation**: T-30's first half: the binding *mechanism* is identical in lobby and match, so no code path distinguishes them at the chain. What distinguishes them is the source of the `CODPostEffectProfile` — a lobby-specific asset id resolved by `ResolveLobbyProfileAssetID`, versus the match path's override/effective set — and the timing: `ApplyLobbyProfile` runs while the lobby scene is up (E-0148's owner statement that the grade is not visible there is about the *pass*, not the *binding*), and its cached pointer at `+0x38` and id at `+0x18` are what the ticker later reacts to. The lobby-to-match transition therefore does not need a new "match profile" rule: the same setter is called again with whatever `ApplyEffectiveProfile` resolves. The asset side is L2, not L3: `ResolveLobbyProfileAssetID`'s lookup is an unlabelled icall chain (`0x6bfc380`, `0x8c8d7b4`, `0xb5a7918` all resolve to anonymous bodies), and the per-map asset census is #114, not this entry.
- **Relates to**: Q-6; E-0148, E-0171, E-0192; T-27, T-30, T-44

### E-0310: `ApplyGraphicsStyle` is gated by a `PlanData` asset and a `progression` index rather than by scene, and it shares its two fields with the temporary-override API — so Graphic Style is not "match-only", it is "any scene where a green plan asset and a progression index are set"
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0292, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L2
- **Status**: open
- **Question**: Q-6
- **Artifact**: A-1.2 `libunity.so`: `ApplyGraphicsStyle` `0x66c494c`, `ApplyTemporaryOverridePostProfile` `0x66c689c`, `ResetTemporaryOverridePostProfile` `0x66c69f0`
- **Method**: Disassembly of the three methods; the shared fields are established by store-site comparison (`[this+0x278]`, `[this+0x288]`) rather than by struct metadata, because A-1's `type_def` is unusable (E-0086).
- **Observation**: `ApplyGraphicsStyle` (`0x66c494c`) returns early unless `[this+0x278]` is non-null and its `+0x18` int is non-zero (`ldr x8,[x19,#0x278]; cbz; ldr w8,[x8,#0x18]; cbz`), and returns early again unless `[this+0x288]` differs from a singleton it fetches at `0x10495dd0` (`bl 0x73f2e30` with `x0 = 0`); it then walks a list from `0x7117878` indexed by an increasing `w20` compared against `[this+0x278]+0x18`. `ApplyTemporaryOverridePostProfile` (`0x66c689c`) stores its argument to exactly those two fields (`str x20,[x19,#0x288]`, `0x66c68ec`, plus the write-barrier record), and `ResetTemporaryOverridePostProfile` (`0x66c69f0`) clears them the same way. None of the three tests the active scene, the game mode, or the match state.
- **Excerpt**:
  ```
  66c4998  ldr      x8, [x19, #0x278]
  66c499c  cbz      x8, #0x66c49e0      ; no plan asset -> return
  66c49a0  ldr      w8, [x8, #0x18]
  66c49a4  cbz      w8, #0x66c49e0      ; progression index == 0 -> return
  66c68ec  str      x20, [x19, #0x288]  ; the temporary-override setter writes the same field
  66c49fc  ldr      x1, [x8, #0xdd0]    ; singleton fetched before the second gate
  ```
- **Location**: VAs above
- **Interpretation**: T-30's second half: there is no scene gate on the Graphic Style path. The only gates are "a plan asset is attached" (`+0x278`) and "its progression index is non-zero", and the two fields it reads are the same pair the temporary-override API writes — which is consistent with E-0303's finding that applying a style never starts a ramp. So the honest statement is weaker than "match-only": the path is reachable in any scene where the plan/progression data is present, and what keeps Graphic Style out of the lobby in practice is the data (a plan and progression index), not a branch. Level L2 because the gate's *inputs* (`+0x278`'s identity as a `PlanData` asset and the `+0x18` index's meaning) are inferred from the call shape and the `PlanData`/`GetGraphicStylePlanIndex` naming in A-1.1, not read from a struct definition. Where `+0x278` is populated, and whether any lobby scene ever has a non-zero progression index, are open.
- **Relates to**: Q-6; E-0171, E-0192, E-0309; T-27, T-30

### E-0311: `HasCustomColorProfile` is a per-player save check, and its consumer is `DelayCheckColorLab` → `OnChangeColorStyle`, which re-applies the colour lab on a style or player change
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0293, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `HasCustomColorProfile` `0x7e17018`, `DelayCheckColorLab` `0x7e16bd0`, `OnChangeColorStyle` `0x7e16ed4`, `GetCurrentGameModeType` `0x7e16d7c`, `GetPlayerBool` `0x9ac79bc`
- **Method**: Full disassembly of the three methods, `bl` targets decoded from real encodings and resolved to metadata names, and a whole-section `bl` cross-reference scan for `0x7e17018` (zero hits) and for `OnChangeColorStyle`. Method adjacency from the A-1.1 table shows the three are siblings in one class (rows 472779, 472780, 472782).
- **Observation**: `HasCustomColorProfile` (`0x7e17018`) reads two engine calls with null arguments — `bl 0x71322d4` (`get_IsInOpenWorldGame`) into `w19`, and `bl 0x71338b4` (`get_IsInPVPGame`), whose result it tests with `tbz w0,#0`; if not in a PVP game it returns `and w0,w19,#1` (open-world only), and otherwise it fetches a singleton from `0x10442b78`, takes its per-player save block at `[+0x78]→[+0]`, and tail-calls `GetCurrentPlayerBool` (`0x9ac79bc`) with a key from `.rodata` `0x10591ce0`. `DelayCheckColorLab` (`0x7e16bd0`) is a deferred poll: it fetches a manager singleton from `0x104431e8` (`[+0x78]→[+8]`), tests a dirty byte at `[manager+0x180]`, clears it (`strb wzr,[x8,#0x180]`, `0x7e16c78`) when this object's `[+0x658]` is null, and otherwise tail-calls `OnChangeColorStyle` (`b 0x7e16ed4`). `OnChangeColorStyle` (`0x7e16ed4`) computes `GetGraphicStylePlanIndex` on the manager (`bl 0x9763ddc`), and if this object's `[+0x658]` is non-null and the index is `>= 1` tail-calls `ApplyCustomColor` (`b 0xbbae4f0`) on it.
- **Excerpt**:
  ```
  7e17080  bl       0x71322d4     ; get_IsInOpenWorldGame
  7e17090  bl       0x71338b4     ; get_IsInPVPGame
  7e17094  tbz      w0, #0, #0x7e170e0   ; not PVP -> return open-world bit
  7e170dc  b        #0x9ac79bc    ; GetCurrentPlayerBool(singleton, key)
  7e16c78  strb     wzr, [x8, #0x180]    ; DelayCheckColorLab clears the dirty byte
  7e16c94  b        #0x7e16ed4    ; ... else OnChangeColorStyle(this)
  7e16f5c  bl       0x9763ddc     ; GetGraphicStylePlanIndex(manager)
  7e16f6c  cmp      w0, #1
  7e16f84  b        #0xbbae4f0    ; ApplyCustomColor(lab, planIndex) when index >= 1
  ```
- **Location**: VAs above
- **Interpretation**: This answers T-43's consumer half. The method has no direct caller because it is not called directly at all in this build — it is the query side of a save flag, and the code that *acts* on a colour-lab state is the poll-and-apply pair `DelayCheckColorLab` → `OnChangeColorStyle` → `ApplyCustomColor`. The poll is dirty-flagged rather than unconditional (`[manager+0x180]`), so a colour-lab re-apply happens when the style data changes, not every frame. The save flag's meaning is "in a PVP game, the current player's `<key>` bool is set; in an open-world game, the open-world bit" — i.e. it is a per-player, per-mode ownership check, not a per-style one. What I did not do: read the `.rodata` key's string (it is a managed string object, so it needs the metadata usage table rather than a byte read), and enumerate `DelayCheckColorLab`'s own callers (zero direct `bl` targets in the section, so it is invoked through the delegate/flow machinery the surrounding `On*` handlers use).
- **Relates to**: Q-1, Q-6; E-0229 (Arena PR #162 numbering, not ported), E-0310; T-43

### E-0312: the colour lab reaches the grade through `ApplyCustomColor`, which gates on a plan index `>= 1` and pushes both halves of that index into `+0xd8` before refreshing the profile
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0294, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-2
- **Artifact**: A-1.2 `libunity.so`: `ApplyCustomColor` `0xbbae4f0`, `CheckGetInitProfile` `0xbbab268`, `SetOverrideBCGS` `0x707f1b8`
- **Method**: Disassembly of `ApplyCustomColor` from entry through its two early-exit paths; the field write was located by reading the store operand rather than by a displacement scan (`stp w19,w19,[x20,#0xd8]` is a pair store, which a single-register scan misses).
- **Observation**: `ApplyCustomColor` (`0xbbae4f0`) takes the lab object and an `int` in `w1`; `cmp w19,#1; b.lt` returns immediately when that int is `< 1` (`0xbbae534`–`0xbbae548`). On the success path it stores the index into **both** halves of a pair at `[lab+0xd8]` (`stp w19,w19,[x20,#0xd8]`, `0xbbae550`), calls `CheckGetInitProfile` (`0xbbab268`), and then requires a non-null `[lab+0x98]` whose `+0x18` int is non-zero (`ldr x8,[x20,#0x98]; ldr w8,[x8,#0x18]; cbz`), reading a `-1` sentinel into `w8` before a stack-passed call at `0xbbae570`. The other colour-lab entry point, `OnChangeColorStyle`'s fall-through, tail-calls `SetOverrideBCGS` (`0x707f1b8`, `b 0x707f1b8` at `0x7e16fc4`) when the plan index is below 1.
- **Excerpt**:
  ```
  bbae534  cmp      w19, #1
  bbae538  b.ge     #0xbbae54c        ; index >= 1 -> proceed
  bbae548  ret                        ; index < 1 -> no-op
  bbae550  stp      w19, w19, [x20, #0xd8]   ; the plan index, in both halves
  bbae554  bl       0xbbab268         ; CheckGetInitProfile
  bbae558  ldr      x8, [x20, #0x98]
  bbae560  ldr      w8, [x8, #0x18]   ; same "plan asset + non-zero index" shape as E-0310
  7e16fc4  b        0x707f1b8         ; plan index < 1 -> SetOverrideBCGS instead
  ```
- **Location**: VAs above
- **Interpretation**: The colour lab's effect on the grade is structurally the same gate as Graphic Style's (E-0310): an asset plus a non-zero progression/plan index, with the `index < 1` case falling back to clearing the BCGS override rather than to a default profile. The one new fact is that the index is written to `[lab+0xd8]` as a 64-bit pair, i.e. the object keeps the index in two int slots (likely "requested" and "applied", the usual applied-state pattern), which is why the re-apply is idempotent-safe on a repeat poll. What is not established: what `+0xd8` does downstream (whether the second half is the applied mirror), which specific `CODPostEffectProfile` the colour lab swaps in (`ApplyPostEffectProfile` is not called in this body — the profile refresh is `CheckGetInitProfile`'s job), and where `[lab+0x98]` is populated. I am calling this L3 for the gate and the store, and leaving the profile-plumbing half explicitly open rather than inferring it.
- **Relates to**: Q-1, Q-2; E-0156, E-0191, E-0192, E-0310, E-0311; T-43, T-57

### E-0313: `GetGraphicStylePlanIndex` is a three-way switch over **separate** per-mode saved fields, so "the" plan index is really one index per mode (MP `+0x70`, BR `+0x78`, DMZ `+0x80`), and the colour-lab UI hard-codes BR
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0296, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-5
- **Artifact**: A-1.2 `libunity.so`: `GetGraphicStylePlanIndex` `0x9763ddc`, `SetGraphicStylePlanIndex` `0x9763e74`, `IsGraphicPlanExist` `0x9763c70`, per-mode accessors `0x97635f8`/`0x97636a0` (PVP), `0x9763820`/`0x97638c8` (BR), `0x9763a48`/`0x9763af0` (DMZ), `GetCurrentGameModeType` `0x7e16d7c`, `DelayCheckColorLab` `0x7e16bd0`
- **Method**: Disassembly of the getter, the setter, the three per-mode getter/setter pairs and `GetCurrentGameModeType`; a whole-section `bl`/`b` scan for all three entry points (49 sites); the mode argument at each site recovered with Capstone by replaying the caller's last write to `w1` (reset at every call, since the prologues are il2cpp hot-dispatch thunks and the write can sit ~20 instructions back).
- **Observation**: `GetGraphicStylePlanIndex(manager, mode)` (`0x9763ddc`) clears `w0` by default and switches on the mode argument: `cmp w1,#1` → `get_PvpGraphicStylePlanIndex`, `cmp w1,#2` → `get_BrGraphicStylePlanIndex`, `cmp w1,#0xa` → `get_DMZGraphicStylePlanIndex`, any other value → `0`. The three getters are separate methods with separate fields: each tests a cached byte (`[this+0x74]`, `[this+0x7c]`, `[this+0x84]`), and on a miss calls `GetCurrentPlayerInt(singleton 0x10442b78, key)` and stores the result with `stur x8,[x19,#0x70]` / `#0x78` / `#0x80`. `SetGraphicStylePlanIndex` (`0x9763e74`) is the same switch and tail-branches with `mov w1,w2` to the matching `set_Pvp/Br/DMZGraphicStylePlanIndex`, each of which does `SetCurrentPlayerInt` and then rewrites its own field. `GetCurrentGameModeType` (`0x7e16d7c`) returns `1` when `IsInPVPGame` (`0x71338b4`) is true, otherwise `10` when the game-mode object obtained from `GameInfo` (`0x7131d68`, `[+0x1f0]`) has a truthy virtual at `vtbl+0x710`, and `2` when it does not. Of the 49 call sites, the match-side pair (`DelayCheckColorLab+0x118`, `OnChangeColorStyle+0x88`) forwards that live value, while the colour-lab UI methods pass literals: `SetUIValues` ×6, `SetExistState`, `SetCoverToMpState` and `OnGraphicStyleToggleChange` all pass `2`; `UpdateData`/`ToListIndex` use `2` and `10`; `RestoreSettingsByType_Base_System` uses `1` and `2`.
- **Excerpt**:
  ```
  9763df4  cmp      w1, #0xa
  9763df8  b.eq     #0x9763e18        ; -> b 0x9763a48  get_DMZGraphicStylePlanIndex
  9763dfc  cmp      w1, #2
  9763e00  b.eq     #0x9763e14        ; -> b 0x9763820  get_BrGraphicStylePlanIndex
  9763e04  cmp      w1, #1
  9763e08  b.eq     #0x9763e1c        ; -> b 0x97635f8  get_PvpGraphicStylePlanIndex
  9763e0c  mov      w0, wzr           ; any other mode: no plan
  97636d0  stur     x8, [x19, #0x70]  ; PVP field
  97638b4  stur     x8, [x19, #0x78]  ; BR field
  9763adc  stur     x8, [x19, #0x80]  ; DMZ field
  ```
- **Location**: VAs above
- **Interpretation**: This answers the "five plans across MP/BR/DMZ" half of T-57 at the code level and it changes how the share-code field should be read: the 22-field share code carries one plan index, but the game stores it in three independent keys, so an MP plan, a BR plan and a DMZ plan are the same *slot number* with different content. A mode the switch does not know (anything but 1, 2, 10) yields `0`, which E-0312 showed is the "no custom colour, clear the BCGS override" path — so a live mode outside the three would silently drop the custom look rather than fall back to the MP plan. The UI pinning `2` inside the colour-lab scenes is consistent with the lab being BR-facing in this build, while the match-side path passes the live mode; I had assumed a shared index in E-0311 and that is wrong (see the correction there). What I did not establish: the on-save name of each key (the `.rodata` slots `0x105a1fa8`/`0x105a1fb0`/`0x105a1fb8` do not read as managed strings at rest, so they are runtime-interned), and which mode value a lobby or a firing-range scene produces — the `10` arm depends on a virtual call, not a constant.
- **Relates to**: Q-1, Q-5; E-0225, E-0311, E-0312; T-43, T-57

### E-0314: correction to E-0311 — `DelayCheckColorLab` re-applies only while the dirty byte is **set**, and its UI fallback calls `OpenPanelForce` with a clamped plan index, not `GetGraphicStylePlanIndex` alone
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0297, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1
- **Artifact**: A-1.2 `libunity.so`: `DelayCheckColorLab` `0x7e16bd0`, `OnChangeColorStyle` `0x7e16ed4`, `OpenPanelForce` `0xbbae32c`, `ApplyCustomColor` `0xbbae4f0`
- **Method**: Both control-flow targets decoded by hand from the encoded `cbz`/`cbnz` imm19 (not read off a listing), and each re-read at its destination; the `+0xd8` writers located by scanning for pair stores, which is the only way this field is written.
- **Observation**: In `DelayCheckColorLab`, `ldrb w8,[x20,#0x180]` is followed by `cbz w8,#0x7e16c84`, i.e. the **zero** case tail-calls `OnChangeColorStyle(this, null)` and the **set** case continues into the branch that reads `[this+0x658]`, computes `GetCurrentGameModeType(this)` and the plan index, clamps it with `csinc w1,w0,wzr,gt` (so `index <= 0` becomes `1`), calls `OpenPanelForce(lab, clampedIndex)` (`0xbbae32c`) and then falls into the clear path, `strb wzr,[x8,#0x180]`. `OpenPanelForce` itself is a second `+0xd8` writer: `cmp w20,#1` then `stp w20,w20,[x19,#0xd8]`, and it later reads the player int (`bl 0x9ac7810`, or `HasCurrentPlayerKey` `0x9ac7798`) into `CurProfileIndex` at `+0xd4`.
- **Excerpt**:
  ```
  7e16c40  ldrb     w8, [x20, #0x180]
  7e16c44  cbz      w8, #0x7e16c84     ; dirty byte clear -> OnChangeColorStyle(this, null)
  7e16c4c  cbnz     x8, #0x7e16c98     ; [this+0x658] set -> the UI path
  7e16cfc  csinc    w1, w0, wzr, gt    ; clamp: index <= 0 becomes 1
  7e16d04  bl       #0xbbae32c         ; OpenPanelForce(lab, clampedIndex)
  7e16c78  strb     wzr, [x8, #0x180]  ; ... and the dirty byte is cleared
  bbae370  cmp      w20, #1
  bbae374  stp      w20, w20, [x19, #0xd8]   ; the second +0xd8 writer
  ```
- **Location**: VAs above
- **Interpretation**: E-0311 described the poll as clearing the byte when `[+0x658]` is null and otherwise tail-calling `OnChangeColorStyle`; that is backwards on both counts — the zero case is the `OnChangeColorStyle` tail call, and the set case goes through `OpenPanelForce`. The substance of E-0311 (the poll is dirty-flagged, and the apply chain ends in `ApplyCustomColor` / `SetOverrideBCGS` on the plan index) stands, but the branch polarity in it does not, so this entry supersedes that part rather than being folded into it (rule 4). It also explains why the re-apply is safe to poll: the clamp turns "no plan" into plan 1 for the panel path, and only `ApplyCustomColor` itself keeps the `index < 1` early-out.
- **Relates to**: Q-1; E-0311, E-0312; T-43, T-57

### E-0315: On the tiers that can grade, MainRT is R11G11B10F and every scratch target in the post chain is float or half-float, so the only route to a Highlights band above the default Range is bloom added before the grade — not the scene target itself
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0298, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `CheckShouldUseHDR` `0x9a16958`, `CheckRTFormat` `0x9a16628`, `UpdateRT` `0x9a193e0`, `UpdateEffectRT` `0x9a1b9d0`, `CreateScreenRT` `0x9a1a5f4`, `CreateRT` `0x9a14a54`, `DoAutoExposureComputeShaderPass` `0x9a25b40`
- **Method**: Full disassembly of the two format decisions and of every `CreateScreenRT`/`CreateRT` call in the chain's RT maintenance methods, reading the format operand from the instruction that actually reaches the callee rather than from a fixed register name; branch targets decoded from the encoded `b.cond`/`tbz` immediates. Reproducer `scripts/hdr_grade_reachability.py --selftest` (5 assert groups).
- **Observation**: `CheckShouldUseHDR` (`0x9a16958`) returns `false` when `mDeviceLevel` (`+0xec`) is `< 4`, `false` again when `UseOnePassWithHigh` (`+0x204`) is `1`, `InLobby (+0xe8) || UseOnePassWithHigh` at level `4`, and `true` above `4`. `CheckRTFormat` (`0x9a16628`) then writes `0x16` (RGB111110Float) to `mRTFormat` (`+0x1c`) whenever that returned true, otherwise falls through `0x8` (RGBAFloat) → `0x2` (ARGBHalf) → `0x7` (RGHalf); the final value is also copied to `+0x65c`. `UpdateRT` creates `MainRT` through `CreateScreenRT` with `w4 = [this+0x1c]` and stores it at `+0x118`, so the graded scene target *is* `mRTFormat`. In `UpdateEffectRT`, the `0x40800000` branch creates `TonemappingRT` through `CreateRT` with `w5 = wzr` (format `0` = ARGB32) and the neighbouring branch creates an RFloat (`w5 = 0xd`) RT at `+0x740`; the RT at `+0x708` is created with `w4 = 4`. `DoAutoExposureComputeShaderPass` creates its two targets (`0x9a26544`, `0x9a266f8`) with `w4 = 2` (ARGBHalf). The two helpers take the format in *different* argument slots: `CreateRT` forwards `w5` into the `RenderTexture..ctor` (`mov w4, w22` at `0x9a14b98`), while `CreateScreenRT` keeps `w4`.
- **Excerpt**:
  ```
  9a1696c  ldr      w8, [x0, #0xec]        ; mDeviceLevel
  9a16970  cmp      w8, #4
  9a16974  b.lt     #0x9a16984           ; < 4 -> return false
  9a16978  ldr      w9, [x0, #0x204]      ; UseOnePassWithHigh
  9a1697c  cmp      w9, #1
  9a16980  b.ne     #0x9a1698c
  9a16994  ldrb     w8, [x0, #0xe8]        ; InLobby
  9a16998  orr      w8, w9, w8
  9a169a0  cset     w0, ne
  9a16650  mov      w8, #0x16              ; RGB111110Float
  9a16654  str      w8, [x19, #0x1c]      ; mRTFormat
  9a19b28  ldr      w4, [x19, #0x1c]      ; MainRT format = mRTFormat
  9a19b60  bl       #0x9a1a5f4            ; CreateScreenRT
  9a1c65c  mov      w5, wzr                ; TonemappingRT format = 0 (ARGB32)
  9a1c664  bl       #0x9a14a54            ; CreateRT
  ```
- **Location**: VAs above; `scripts/hdr_grade_reachability.py`
- **Interpretation**: This closes issue #51's file half against its own hypothesis. Highlights (`saturate(2L − 2)` at the default Range) is unreachable through the *scene target* on any tier that grades at all, and by two independent reasons: the grade only runs when `mRTFormat == 0x16` (E-0096, E-0102), and on exactly that path the target is float, so `L ≤ 1` is not enforced by the format. The remaining route, already recorded at L3 in E-0071, is the Uber composite's own `scene + max(bloom, 0)` with no clamp, and the bloom scratch RTs here are RFloat/ARGBHalf rather than LDR, so they can carry values above 1. What this does **not** settle: whether a given map's bloom intensity actually pushes any pixel over 1.0 — that needs the profile's `Bloom.intensity`/`threshold` per map (A-1.4, not read here) or the owner's in-game test, which stays with T-50. I am leaving #51 open for that half rather than claiming the level.
- **Relates to**: Q-2, Q-6; E-0071, E-0096, E-0102, E-0213, E-0215; H-8; issue #51

### E-0316: correction to E-0312's `+0xd8` guess — the pair is one int stored twice (`+0xdc` is never read), the real two slots are `+0xd4` (style, 1..5) and `+0xd8` (plan, 1..5), and `CopyProfiles` builds the grade in a scratch object rather than mutating the cached list
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent; model: Arena Agent Mode's default coding model); ported to PR #109 from Arena PR #162, where it was E-0299, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.2 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`): `ApplyPlanProfile` `0xbbae624`, `GetTargetProfiles` `0xbbae720`, `CopyProfiles` `0xbbab5a8`, `ApplyColorParam` `0xbbae834`, `CheckUpdatePlanProfile` `0xbbac128`, `OnEntranceClick` `0xbbae228`, `SwitchToPanel` `0xbbac630`, `OpenPanelForce` `0xbbae32c`, `ApplyCustomColor` `0xbbae4f0`, `OnDynamicItemClick` `0xbbb2de0`, `BCGSColorGradingSetting.CopyFrom` `0x9984028`, `SetOverrideBCGS` `0x707f1b8`
- **Method**: Whole-class scan of every 32-bit load/store and every `stp`/`ldp` in `0xbba0000`–`0xbbb3000` that lands on `/` `+0xd4`, `+0xd8` or `+0xdc` (all widths, plus `stur`/`strb`), then a whole-`.so` scan for any store touching `+0xdc`; each surviving site disassembled and its owner resolved through the method table. Caller census by decoding every `bl` immediate in the text segment against three entry points. Reproducer `scripts/colorlab_index_slots.py --selftest` (5 assert groups).
- **Observation**: The class writes `+0xd8` exactly **four** times: a lone `str w9,[x19,#0xd8]` in the constructor (`0xbbaabb4`) and three pair stores — `ApplyCustomColor+0x60`, `OpenPanelForce+0x48`, `SwitchToPanel+0x98` — each `stp wX,wX`, i.e. the same register in both halves (`Rt == Rt2`). Every pair store in the class body whose base displacement reaches `+0xdc` is one of those three, and a whole-`.so` scan finds no other store of any width at `+0xdc` inside the class. On the read side, the class loads a *64-bit pair* at `+0xd4` in `CheckUpdatePlanProfile` (`ldp w1,w8,[x20,#0xd4]`) and at `+0xd8` in `OnEntranceClick` (`ldp w1,w8,[x19,#0xd8]`), and never loads `+0xdc` alone. `CheckUpdatePlanProfile` switches on the second dword as a plan kind: `cmp w8,#2` → `+0xa8`, `#3` → `+0xb0`, `#4` → `+0xb8`, `#1` → `+0xa0`, default → `+0xc0`, and after the switch refuses an out-of-range style slot (`cmp w1,[list+0x18]; b.ge` out). `GetTargetProfiles` (`0xbbae720`) is the same five-way switch over the same five fields. `ApplyPlanProfile` calls it with the incoming plan index and *then* passes `[this+0xd4]` to the helper at `0x8387998`; `ApplyColorParam` likewise loads `[this+0xd4]` and bounds-checks it against `[list+0x18]`. On the write side `OnDynamicItemClick` validates the style against `[+0x90]→[+0x1a0]→+0x18` and stores it to `+0xd4` (`0xbbb2e34`), while `SwitchToPanel` accepts a plan index in `1..5` (`sub w8,w20,#1; cmp w8,#4; b.hi` out) and writes the pair. `CopyProfiles` (`0xbbab5a8`) takes `(this, dst, src)` and, for each source element, allocates a fresh `BCGSColorGradingSetting` (`bl 0x9982cf0`), runs `CopyFrom` on it (`bl 0x9984028`), and inserts that new object into `dst` (`bl 0x8381f8c`); `ApplyColorParam` then tail-calls `SetOverrideBCGS` (`b 0x707f1b8` at `0xbbae8cc`) with the object it just pulled out of the cached list.
- **Excerpt**:
  ```
  bbac178  ldp      w1, w8, [x20, #0xd4]    ; styleSlot, planKind
  bbac180  cmp      w8, #2                  ; kind switch: 1->+a0 2->+a8 3->+b0 4->+b8 else +c0
  bbac19c  ldr      x0, [x20, #0xa8]
  bbac1ac  b.ge     #0xbbac2a0             ; style slot >= list count -> bail
  bbae6a4  ldr      w1, [x19, #0xd4]       ; ApplyPlanProfile: style slot
  bbae878  ldr      w1, [x19, #0xd4]       ; ApplyColorParam: style slot
  bbae87c  ldr      w8, [x0, #0x18]        ; List<T>.Count
  bbae8cc  b        #0x707f1b8             ; SetOverrideBCGS
  bbaabb4  str      w9, [x19, #0xd8]       ; ctor: plan index, no pair
  bbac6c8  stp      w20, w20, [x19, #0xd8] ; SwitchToPanel: 1..5
  bbae2cc  ldp      w1, w8, [x19, #0xd8]   ; OnEntranceClick ...
  bbae2d0  cmp      w8, w1                ; ... unchanged-index guard
  bbab67c  bl       #0x9982cf0            ; CopyProfiles: new BCGSColorGradingSetting
  bbab68c  bl       #0x9984028            ; BCGSColorGradingSetting.CopyFrom
  ```
- **Location**: VAs above; `scripts/colorlab_index_slots.py`
- **Interpretation**: This corrects E-0312's interpretation, not its observation. The observation stands — `ApplyCustomColor` does write the plan index into both halves of `+0xd8` — but the reading of that as a "requested / applied" pair does not survive the census: the second half is written only by stores that put the *same* value there and is never loaded alone, so it carries no state. The two live slots are instead orthogonal: `+0xd8` is the **plan** (1–5, `0` = none, which is why `ApplyCustomColor` early-outs below 1) and `+0xd4` is the **style inside that plan** (0–4), used solely as an index into the cached per-style lists at `+0xa0`..`+0xc0`. The one pair read that does look like a state comparison is `OnEntranceClick`'s `ldp` + `cmp w8,w1`, but since the halves can only ever be equal, that branch is taken on every path — a same-index no-op guard, not a two-slot diff. I also cannot raise the T-48 thread here: `CopyProfiles` allocates a fresh setting per element, so the chain does **not** overwrite the cached base style's `BCGSColorGradingSetting` in place, which is the opposite of what a "the slot mutates the base" reading would need. What this does not settle: what `0x8387998` does with the style slot (T-48's remaining helper), where the cached lists are seeded from the used Graphic Styles at runtime, and why the pair form is used at all for a single int (nothing in the class distinguishes the halves, so it is most likely the compiler's 64-bit store for two adjacent fields where only the first is meaningful). L3 for the field map and the copy semantics; the seeding half stays open.
- **Relates to**: Q-1, Q-6; E-0312 (corrects its interpretation), E-0311, E-0313, E-0314, E-0225; issue #130; T-43, T-48

### E-0317: `HasCustomColorProfile` returns the `ApplyColorLabToPVP` pref only inside a PVP match and `get_IsInOpenWorldGame` everywhere else; a hotfix id can replace the whole body
- **Date**: 2026-11-26
- **Contributor**: Arena agent session (T-43); whole function re-read; ported to PR #109 from Arena PR #165/#166, where it was E-0305, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/t43_custom_color_profile_consumer.py` (VENV `workspace/tools/venv`: lief 1.0.0-b1, capstone 5.0.7), checks E-0317-*; decode `XOR 0x9E` per page class (E-0061), method names from `methodPointers` (E-0043). Address `0x7e17018`, row 472780 `GameBase.MatchGameUIScene`.
- **Observation**: The shipped body has two halves. The gate is `[0x1083c000+0x10]` vs `0x3_0000|c73b`; the byte table `[0x1083c000+0x18][0x3c73b]` then selects an override. Without an override the body is the native path below; with one it tail-calls `DelegateBridge.__Gen_Delegate_Imp26` with `w1 = 0x3_c73b`. The native path reads the open-world flag, then branches on PVP:
```
07e17080  bl   #0x71322d4   ; GamePlay.get_IsInOpenWorldGame
07e17084  mov  w19, w0
07e17090  bl   #0x71338b4   ; GamePlay.get_IsInPVPGame
07e17094  tbz  w0, #0, #0x7e170e0
07e170c4  adrp x8, #0x10591000
07e170cc  ldr  x1, [x8, #0xce0]   ; "ApplyColorLabToPVP"
07e170d0  mov  w2, wzr            ; default false
07e170dc  b    #0x9ac79bc         ; PlayerPrefsManager.GetCurrentPlayerBool
07e170e0  and  w0, w19, #1        ; not in PVP -> the open-world flag
07e170ec  ret
```
Both external calls are on plain (non-XOR) pages; `GetCurrentPlayerBool` is reached as a tail call, which is why a `bl`-only scan missed it (E-0227).
- **Location**: `il2cpp` VAs `0x7e17018`–`0x7e17138`; hotfix ids `0x3c73b` (this gate), `0x3c73a` (`DelayCheckColorLab`)
- **Interpretation**: Outside a live PVP match the method answers "is the player in an open-world map", not a colour question, so any call while in the lobby, in BR or in the range returns that flag. Inside PVP it returns the user's `GraphicStyleCoverToMp` toggle. Since the body can be replaced at runtime by hotfix `0x3c73b`, an in-game observation of this flag is the only way to confirm the shipped behaviour.
- **Relates to**: Q-1; Q-6; E-0210, E-0227; T-43

### E-0318: `ApplyColorLabToPVP` has exactly one literal slot and one code reader in A-1; its two writers are the relocated-page accessors `SettingsDataManager_Base.get/set_ColorLabForPVP`; the metadata header's literal section is 8 bytes per row, not 16
- **Date**: 2026-11-26
- **Contributor**: Arena agent session (T-43); ported to PR #109 from Arena PR #165/#166, where it was E-0306, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat` (`979908…` header `0xFAB11BAF`, 63,951,972 bytes); A-1.10 `libunity.so`
- **Method**: `scripts/t43_custom_color_profile_consumer.py`, checks E-0318-*. Literal rows read as `(int32 length, uint32 dataOffset)` 8-byte rows starting at section offset `0x108`, data blob at `0x82610` with no terminators. Encoder entries read as `(uint32 slotIndex, uint32 (kind << 29) | value)` 8-byte rows from `0x3565e88`; slot VAs from the relocation map at `0xf87e880 + 8·slot`.
- **Observation**: The row is `(18, 0x148c5c)` = row 37221. Three encoder entries point at it, all 8-byte rows, all kind 5, all one slot:
```
564381  0x2dbea  kind 5
752974  0x2dbea  kind 5
753882  0x2dbea  kind 5      slot 0x2dbea -> VA 0x10591ce0
```
An `adrp`+`ldr` scan of the whole `il2cpp` section for that VA returns exactly one site, `0x7e170c4` inside `HasCustomColorProfile`. The accessors `0x977000c` / `0x97700d8` only decode with the `+0x10000` page relocation (E-0227); both mark the same slot:
```
09770074  adrp x8, #0x105a1000
09770080  ldr  x1, [x8, #0xce0]   ; "ApplyColorLabToPVP"  (getter, caches the bool)
09770148  adrp x8, #0x105a1000
09770154  ldr  x1, [x8, #0xce0]   ; setter writes it, then SendUIEvent
```
- **Location**: metadata `0x108`+8·37221, `0x3565e88`+8·{564381, 752974, 753882}, `0xf87e880`+8·187370; code `0x7e170c4`, `0x9770074`, `0x9770148`
- **Interpretation**: Reads and writes are complete and symmetric, so the static picture of `ApplyColorLabToPVP` is closed: one writer pair, one reader. The earlier note that the header's literal section was 16 bytes per row (E-0062 lineage) would have shifted every row by one and made the string unresolvable; the 8-byte layout above reproduces row 37221 exactly and is what the script asserts.
- **Relates to**: E-0062, E-0227; T-43

### E-0319: `HasCustomColorProfile` is unreachable statically: no relocation holds its MethodInfo, its own class's vtable block omits its row, and it has no `bl` callers — the consumer is a delegated field read
- **Date**: 2026-11-26
- **Contributor**: Arena agent session (T-43); ported to PR #109 from Arena PR #165/#166, where it was E-0307, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-1, Q-6
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so`
- **Method**: `scripts/t43_custom_color_profile_consumer.py`, checks E-0319-*: the lief `R_AARCH64_RELATIVE` addend map, a raw `u64` search of the whole file, an AArch64 `bl`/`b` target scan of `il2cpp`, and the per-type vtable block decode (word 10 = base, word 18 = count, 80-byte type rows from `0x2fb3214`).
- **Observation**: The chain `methodIndex 191714 -> methodPointers[191714] = 0x7e17018 -> row 472780 "HasCustomColorProfile"` holds. Beyond that:
- Relocations whose addend or value is the code VA `0x7e17018`: exactly one, and it is the method-pointer slot `0xf63ff58` itself.
- Relocations whose addend is the MethodInfo VA `0xf63ff58`: none.
- Raw little-endian `u64` of `0x7e17018` anywhere in the 1.3 GB of `libunity.so`: 0.
- `bl`/`b` instructions targeting `0x7e17018` in `il2cpp`: 0.
- `MatchGameUIScene` (type 51920) has 285 rows; its vtable block is base 1,566,098, count 379, **all** kind 3, covering 124 distinct rows with duplicates. It includes `.ctor`-adjacent rows and `DelayCheckColorLab` (472783) but not `Init` (472759), `HasCustomColorProfile` (472780), `GetCurrentGameModeType` (472781), `OnChangeColorStyle` (472782), `OnShowBRColorLab` (472964) or `CheckCurColorType` (472966).
- **Location**: metadata `methodPointers` `0xf4c9848`+8·191714; type row `0x2fb3214`+80·51920; vtable entries `0x29661bc`+4·{1,566,098…1,566,476}
- **Interpretation**: No table places this MethodInfo, so no delegate or interface slot is built from it at load time. The method has no direct caller. It is therefore a normal instance method invoked through a delegate created in managed code (most plausibly a field read by another class), and the call site is not recoverable from A-1's data without a runtime trace. This closes the "find the consumer" question as far as static analysis allows: the consumer cannot be named; the value it reads can (E-0317, E-0318). The vtable block omitting prominent methods also shows it is not a full interface map, so its gaps carry no negative evidence on their own.
- **Relates to**: Q-1; Q-6; E-0043, E-0086, E-0227; T-43

### E-0320: `GetFullScreenRedBCGS` returns a separate clone of the active BCGS, so the share-code override and the profile are never mutated by the damage-tint effect
- **Date**: 2026-11-26
- **Contributor**: Arena agent session (T-46); whole function read; ported to PR #109 from Arena PR #165/#166, where it was E-0293, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.9 `global-metadata.dat`; A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`)
- **Method**: `scripts/t46_fullscreen_red_bcgs.py`, checks E-0320-* (lief 1.0.0-b1, capstone 5.0.7). The `0x9a4f`/`0x9a5f` page is stored `+0x10000` from its runtime VA; `.rodata` at `0x3ce040`/`0x3ce588` is stored `−0x10000`. Method names from the relocation-filled `methodPointers` table.
- **Observation**: The whole family is six contiguous `CODPostEffectChain` rows (typeDefinition row 19522): 161514 `GetBCGS` `0x9a16714`, 161515 `SetOverrideBCGS` `0x9a4fa28` → `+0x920`, 161516 `get_IsFullScreenRedEffectEnabled` `0x9a4fb44` → `+0x930`, 161517 `SetFullScreenRedEffect` `0x9a4fb4c`, 161518 `GetFullScreenRedBCGS` `0x9a4f7a8`, 161519 `ApplyFullScreenRedKey` `0x9a4fc54`. `GetFullScreenRedBCGS` allocates and caches a **new** setting at `chain+0x928`, reached through a computed base:
```
09a4f7f8  ldr  x21, [x19, #0x928]      ; cache
09a4f7fc  add  x22, x19, #0x928
09a4f804  adrp x8, #0x10456000         ; class ref for BCGSColorGradingSetting
09a4f80c  bl   allocator               ; new BCGSColorGradingSetting()
09a4f818  bl   .ctor
09a4f820  str  x21, [x22]              ; chain+0x928 = clone
09a4f868  bl   CopyFrom(clone, chain+0xd0, 0)
09a4f8dc  bl   ApplyFullScreenRedKey(key, clone+0x18)
09a4f908  bl   ApplyFullScreenRedKey(key, clone+0x28)
09a4f934  bl   ApplyFullScreenRedKey(key, clone+0x30)
09a4f960  bl   ApplyFullScreenRedKey(key, clone+0x38)
```
No store into `chain+0x920` (the override) or `chain+0xd0` (the profile) occurs anywhere in the function.
- **Location**: `il2cpp` `0x9a4f7a8`–`0x9a4f9d0` (stored `+0x10000`); field offsets `+0x920` override, `+0x928` red clone, `+0x930` enable, `+0xd0` profile
- **Interpretation**: `GetBCGS` tier (c) builds a private modified copy rather than mutating the share-code override or the profile. A saved plan or an imported code therefore survives the effect unchanged, and the pre-existing `m_OverrideBCGS` the issue also named (`+0x920`, `SetOverrideBCGS`) is a *different* field from the red clone's cache (`+0x928`) — the earlier reading that both were `+0x928` was wrong. The clone is refreshed on every call (`CopyFrom` each time), so the four modified keys do not accumulate across frames.
- **Relates to**: Q-2; Q-4; E-0192, E-0210, E-0211; T-46

### E-0321: `SetFullScreenRedEffect` is the only writer of the `+0x930` enable byte; the alpha it stores is `clamp(a, 0, 1)` and the setter ends by forcing the chain to update
- **Date**: 2026-11-26
- **Contributor**: Arena agent session (T-46); ported to PR #109 from Arena PR #165/#166, where it was E-0295, by Claude Code on 2026-11-26 (renumbered; review corrections are in E-0322, not in this text)
- **Level**: L3
- **Status**: open
- **Question**: Q-2, Q-4
- **Artifact**: A-1.9; A-1.10 (`7b4a28e5…1d9`)
- **Method**: `scripts/t46_fullscreen_red_bcgs.py`, checks E-0321-*: the setter body, plus a whole-`il2cpp` scan for `STRB` with unsigned offset `0x930` (`0x39000000` class, `imm12 = 0x930`).
- **Observation**: The setter writes four fields and clamps the fourth; the enable byte has exactly one writer in the family.
```
09a4fba4  and   w9, w20, #1
09a4fbac  strb  w9, [x19, #0x930]      ; enable = arg & 1
09a4fbcc  str   s9, [x19, #0x938]      ; colour
09a4fbd4  str   s8, [x19, #0x93c]      ; colour
09a4fbe0  fcmp  s10, s0                ; s0 = 1.0
09a4fbe8  fcsel s0, s0, s10, gt        ; min(a, 1)
09a4fbec  fcmp  s10, #0.0
09a4fbf0  fcsel s0, s1, s0, mi         ; max(.., 0), s1 = 0
09a4fbf4  str   s0, [x19, #0x934]
09a4fc00  b     #0x9a27e74             ; ForceUpdate (tail call)
```
The section-wide `STRB [xN, #0x930]` scan finds 77 sites; exactly one lies in this family, at stored `0x9a5fbac` = runtime `0x9a4fbac`. `get_IsFullScreenRedEffectEnabled` is `ldrb w0, [x0, #0x930]; ret`.
- **Location**: `il2cpp` `0x9a4fb44`–`0x9a4fc04` (stored `+0x10000`); `rodata` `0x3ce040` = `0.2f`, `0x3ce588` = `0.16f` at `−0x10000`
- **Interpretation**: The effect is enabled only through this setter, and the setter is a member of the same class, so a caller outside the family can switch it on but cannot bypass the alpha clamp. The setter always ends with `ForceUpdate`, so an enable/disable takes effect on the next update rather than at the next unrelated refresh. The clip `clamp(a,0,1)` means an "over-strength" tint cannot be requested past 1.0 even though the other three components are stored unclamped.
- **Relates to**: Q-2; Q-4; E-0320, E-0294 (Arena PR #165/#166 numbering, not ported); T-46
### E-0322: Review corrections to the second batch of ported Arena entries (E-0282 to E-0321), recorded without editing them
- **Date**: 2026-11-26
- **Contributor**: Claude Code (owner's session; reviews and one conflict check by delegated agents, key claims spot-checked in the binary)
- **Level**: L3
- **Status**: open
- **Question**: Q-2
- **Artifact**: A-1.10 `libunity.so`; A-1.9 metadata; the ported entries
- **Method**: As for E-0281: at the owner's request the landable entries from Arena PRs #154 to #167 were ported onto PR #109, renumbered, with their text otherwise unchanged. Not ported: PR #161/#164's withdrawn E-0296 and L2 E-0299; PR #167's E-0305 (corrected below) and E-0308; PR #160's duplicate E-0230, E-0231 and E-0234; PR #165/#166's T-46 E-0294; PR #168 (an `arena-slim`-only README note). References to unported entries are marked "(Arena PR #n numbering, not ported)".
- **Observation**: (1) **E-0282** (PR #154): the `BCGSColorGradingSetting` constructor stores `masterTemperature = 6500.0f` (`0x45cb2000`, `mov`/`movk`/`str [x19,#0x20]`, read at file `0x9922dd4` under XOR `0x9E`, page stored `−0x60000`; spot-checked), which settles the "constructor default unread" caveat in E-0273 to E-0276; with E-0209, a share code or custom plan therefore gets a non-neutral 6500 K white balance. (2) **E-0311** (PR #162's E-0293): its claim that `DelayCheckColorLab` is `HasCustomColorProfile`'s consumer is refuted: `DelayCheckColorLab` (`0x7e16bd0`–`0x7e16d78`) has no `bl` to `0x7e17018` and no `blr`; it reads a byte at `+0x180` and either tail-calls `OnChangeColorStyle(this, null)` or calls `OpenPanelForce`. E-0314 (its correction) stands. (3) **E-0317 to E-0319** (PR #165/#166, T-43) hold: no static caller of `HasCustomColorProfile` in raw `il2cpp` bytes; inside PVP it reads the `ApplyColorLabToPVP` pref, outside PVP it returns `get_IsInOpenWorldGame`; E-0319's "delegated field read" consumer is an L1 lead only. E-0318's 8-byte string-literal rows are right (66,721 rows chain from `0x108`), and no earlier entry used 16-byte rows. (4) **E-0303** (PR #162's E-0285): `+0x78` is the blend fraction `t`, advanced by `[cfg+0x14]` at `0x9904c00` (spot-checked), not a `PostEffectStyle`; this resolves the open time-blender config in E-0253. (5) PR #167's withdrawn-here E-0305 listed five writers of the scene auto-exposure switch; E-0233 has seven (VTOL start `0x70b13f0` false, VTOL end `0x70b1a48` true are missing), the field is `SceneSetting +0xac`, not `+0x74`, and the setter page is readable by E-0211's method. Its new point, a static byte `[x21+0x6d7]` bit 0 gating four of the sites, is a lead (L2). (6) **E-0292** (Capstone stops silently at the first undecodable word without skipdata) is real; `scripts/bcgs_uniforms.py`'s short windows are affected in the same way, so "absent by scan" claims made with it need a skipdata re-run. Separately, `Bin` only maps VAs ≥ `0x450d0dc`. (7) **E-0296** (PR #157's E-0302): drop its "non-monotone remap range" note in favour of E-0291 (monotone on both arms). (8) **E-0320/E-0321** (T-46) duplicate E-0232 and E-0264 to E-0268 in part; read them with E-0281 items 5–6.
- **Location**: VAs above
- **Interpretation**: Read the ported entries with these corrections.
- **Relates to**: Q-2; T-43; T-44; T-46; T-47; T-56; E-0209, E-0231, E-0232, E-0233, E-0253, E-0273 to E-0276, E-0281, E-0282 to E-0321

### E-0422: A-1 and A-2 both execute 22 unrolled codec blocks with the same get/apply call fingerprint, part-count check and per-field bounds checks; only the parser wrapper name differs
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, T-63 / T-82
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: `workspace/tools/venv/bin/python scripts/crossbuild_sharecode.py` (lief 1.0.0-d05b3499b, capstone 5.0.7, Python 3.11.2), steps 2–3. Method VAs come from each build's own 42-byte method rows and `methodPointers` table (E-0043, E-0204); code pages are read with E-0061 / E-0207. BL targets are counted from raw AArch64 `imm26` words, and Capstone 5.0.7 supplies the independent disassembly view for helper calls, static loads and parser shape. `cmp wN,#i` immediates are counted from raw `subs wzr` words.
- **Observation**: `GetPlanProfileCode` (`0xbbb088c` / `0x9811134`) has 22 `Format`, 22 `GetCurrentPlayerInt`, 43 `Concat`, one `PublishLog`. `ApplyPlanProfileCode` (`0xbbb17d8` / `0x98121bc`) has 22 `Format`, 22 `SetCurrentPlayerInt`, 21 `Concat`, one `Split`, one `PublishLog`, and one `mov w?,#0x5f` (`_`) immediate in both builds; the only immediate compares are one `cmp #i` for i=1..21 plus the static part-count compare. A-1's 22 parse calls target `Parse`; A-2's target `TryParse`. The part count is checked against a static 22 before any store in both builds.
- **Location**: `il2cpp` VAs above; `scripts/crossbuild_sharecode.py` `expected_calls()` / `cmp_imms()`
- **Excerpt**:
  ```
  A-1 Apply: Parse=22 SetCurrentPlayerInt=22 Concat=21 Split=1 '_'=1 cmp#1..#21=21
  A-2 Apply: TryParse=22 SetCurrentPlayerInt=22 Concat=21 Split=1 '_'=1 cmp#1..#21=21
  ```
- **Interpretation**: E-0326 established that the wire format's literal templates and method rows match. This entry adds the instruction-level view: the two builds also *do* the same 22 writes, 21 joins, exact part-count check and 21 array-bounds checks. The `Parse`/`TryParse` name difference is a wrapper difference, not a field-count or storage-order difference; E-0426 checks the grammar itself. One generator decoder is therefore sufficient for both builds.
- **Relates to**: H-1, Q-1; E-0063, E-0064, E-0149 to E-0151, E-0180, E-0326; issues #172, #208

### E-0423: A-2's codec literal lists are 0x76b6/0x76ac; their destination slots resolve through `0xe9b3f60 + 8*slot` to static fields loaded by the codec, while 0x6284/0x6285 are hotfix delegate indices
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, T-63 / T-82
- **Artifact**: A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`); A-2.7 `libunity.so` (`4e2e723d…b4919111`)
- **Method**: `scripts/crossbuild_sharecode.py` step 1b decodes E-0062's 6-byte list headers and 8-byte pairs in A-2.6, then disassembles A-2's two codec methods with Capstone and records every `adrp`/`ldr` static-field load from page `0xeb32000`. It also decodes the two scratch-probe guard IDs `0x6284`/`0x6285` and asserts they hold only `''` and `ts_` rather than codec templates.
- **Observation**: A-2 list `0x76b6` (get, 28 entries) and `0x76ac` (apply, 29 entries) hold the same 22 templates, `_` and log strings as A-1's `0x76f5`/`0x76eb`. Their type-5 destination slots span `0x2fd79..0x2fd9b`; with base `0xe9b3f60` these resolve to `0xeb32b28..0xeb32c38`, and every one of the 22 template addresses is loaded by `GetPlanProfileCode` or `ApplyPlanProfileCode`. The reproducer decodes usage lists `0x6284`/`0x6285` as exactly `['', 'ts_']`, with no codec templates, so the method-entry guard constants are **not** list IDs; a git-ignored scratch disassembly (`workspace/tools/a2_usage.py`) resolves them into the runtime hotfix delegate array (`0x343adfc` guard + `0x83368a0 Get` + `__Gen_Delegate_Imp…`).
- **Location**: A-2.6 pairs 23/24; A-2.7 `il2cpp` `0x9811134`, `0x98121bc`; static page `0xeb32000`
- **Excerpt**:
  ```
  slot 0x2fd79 -> 0xeb32b28  '{0}_ProfileIdx'
  slot 0x2fd89 -> 0xeb32ba8  '{0}{1}_Profile{2}'
  slot 0x2fd99 -> 0xeb32c28  '{0}_Bright3'
  slot 0x2fd9b -> 0xeb32c38  'ApplyPlanProfileCode {0} {1}'
  ```
- **Interpretation**: A-2 reaches the codec literals through a different startup/guard mechanism than A-1, but the literal slots and the code that loads them line up with E-0062's list layout. Treating the `0x6284`/`0x6285` guard constants as metadata-usage list indices was a scratch-probe dead end; this entry resolves it and gives future A-2 readers a content-based way to locate the codec in a third build.
- **Relates to**: H-1, Q-1; E-0062, E-0204, E-0326; issues #172, #208

### E-0424: Both builds divide the four Range fields and the four colour-key fields by `1000.0f` and call `HSVToRGB` with `hdr = true`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, Q-5; T-63 / T-82
- **Artifact**: A-1.10 `libunity.so`; A-2.7 `libunity.so` (hashes in E-0422)
- **Method**: `scripts/crossbuild_sharecode.py` steps 4–5 counts raw MOVZ `0x447a0000` (`1000.0f`) sites inside `GetOnePlanProfileFromLocal_New` and `LoadColorKeyFromPrefs`, uses Capstone to assert exactly four `scvtf` and four `fdiv` instructions in each load body, and checks the 3-argument `HSVToRGB` wrapper in both builds. A-2's `LoadColorKeyFromPrefs` page is read with the E-0425 relocation.
- **Observation**: `GetOnePlanProfileFromLocal_New` has four `1000.0f` immediates in both builds. `LoadColorKeyFromPrefs` has three in A-1 (the divisor is reused) and four in A-2, but all four bodies print `1000.0f x3|4 scvtf x4 fdiv x4`. Both builds' 3-argument `HSVToRGB` wrapper is exactly `mov w1,#1; b <4-arg body>`: A-1 `0xaa466f8` → `0xaa46700`, A-2 `0x52dc424` → `0x52dc42c`.
- **Location**: A-1 `0xbbaba30`, `0xbbb0548`, `0xaa466f8`; A-2 `0x980c170`, `0x9810ddc`, `0x52dc424`
- **Interpretation**: E-0326 deliberately stopped before post-parse interpretation. For the load path from the 22 stored integers to the four `ColorKey`s, the raw→float conversion and the HDR flag are now confirmed in both builds; the `÷1000` scale and `HSVToRGB(hdr=true)` are not A-1-only assumptions. This still does not claim an L4 picture match: white balance, exposure and ACES are separate stages (E-0209, E-0217).
- **Relates to**: H-1, H-2; E-0044, E-0157, E-0205, E-0209, E-0326; issues #172, #208

### E-0425: A-2's `LoadColorKeyFromPrefs` page `0x9810000` is stored `+0x10000` from its runtime VA under the E-0207 XOR; without that relocation only one of its four field reads decodes
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L2
- **Status**: supported
- **Question**: Q-1, Q-0; T-63 / T-82
- **Artifact**: A-2.7 `libunity.so` (`4e2e723d…b4919111`)
- **Method**: `scripts/crossbuild_sharecode.py` step 6 disassembles runtime VA `0x9810ddc` twice: once reading stored VA `0x9810ddc` and once reading stored VA `0x9820ddc`, applying XOR `0x19` to page class 0 (E-0207). BL targets are counted by name from raw words, and `page_delta_candidates()` repeats that count for all 65 relocations `VA ± n*0x10000` (`n = -32..32`). The following page `0x9811000` is plain.
- **Observation**: With the `+0x10000` relocation the method body has a normal `stp` prologue, four `Format` and four `GetCurrentPlayerInt` calls, one `HSVToRGB` and a `ret`; without it the first word is `0xb40008f6` (a `cbz`), only one `GetCurrentPlayerInt` is reachable, and the prologue is absent. The reproducer's named-BL search selects `+0x10000` as the only one of 65 candidates with four field reads.
- **Location**: runtime `0x9810ddc..0x9811134`; stored `0x9820ddc..0x9821134` for page `0x9810000`
- **Excerpt**:
  ```
  relocated + XOR 0x19: Format=4 GetCurrentPlayerInt=4 HSVToRGB=1 ret=1
  no relocation:        Format=1 GetCurrentPlayerInt=1 HSVToRGB=0 ret=0
  ```
- **Interpretation**: E-0207's "XOR plus page relocation" is not uniform: this colour-filter page needs an explicit per-page delta. Any A-2 page-class-0 conclusion drawn from a plain `va2off` read (including an earlier scratch `LoadColorKeyFromPrefs` result) is unreliable until the delta is applied. E-0326's section-level `0x4000` mapping and this page-level `0x10000` relocation are separate corrections.
- **Relates to**: Q-0, Q-1; E-0061, E-0207, E-0326; issues #172, #208

### E-0426: Both builds' `Number.Parse` bodies accept the same style-1 Int32 grammar; A-2 wraps the shared body in `TryParse` (zeroing the out value) and its `Split` thunk hard-codes `int.MaxValue`
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, H-1; T-63 / T-82
- **Artifact**: A-1.10 `libunity.so`; A-2.7 `libunity.so` (hashes in E-0422)
- **Method**: `scripts/crossbuild_sharecode.py` step 8 disassembles A-1 `0xa93cf68` and A-2 `0x51bb668` parse bodies, A-2's `TryParse` wrapper `0x51ab7b4`, A-2's `Split` thunk `0x51525cc`, and A-1's `ApplyPlanProfileCode` head. Helper BLs are counted by method name; `cmp w?,#imm` words are counted from raw `subs wzr` encodings; Capstone asserts the `sub w?,w?,#0x3a` digit-range check and `mov w?,#0x7ffffff8` Int32 overflow shape.
- **Observation**: Both parse bodies call `IsWhiteSpace`, `ProcessTrailingWhitespace` and `GetFormatException`, compare sign bytes `0x2b`/`0x2d`, contain the `#0x3a` digit-range and `#0x7ffffff8` overflow immediates, and are called with style `w2 = 1`. A-1's Apply calls the body directly 22 times and has 22 failure stubs that store `wzr` into the value slot. A-2's `TryParse` wrapper is `mov w2,#1; bl 0x51bb668; tbnz/tbz …; str wzr,[x19]` and its Apply calls that wrapper 22 times. A-1 passes `w2 = 0x7fffffff` at the `Split` call site; A-2 passes `x2 = 0` to an 8-byte thunk whose first instruction is `mov w2,#0x7fffffff` before tail-branching to the real `Split`.
- **Location**: A-1 `0xa93cf68`, `0xbbb18e8`; A-2 `0x51bb668`, `0x51ab7b4`, `0x51525cc`
- **Excerpt**:
  ```
  A-1: mov w2,#0x7fffffff ; bl Split        ; 22 x bl Parse ; 22 zero stubs
  A-2: mov x2,xzr ; bl 0x51525cc
       0x51525cc: mov w2,#0x7fffffff ; b 0x5286b30
       22 x bl TryParse -> mov w2,#1 ; bl Number.Parse ; out=0 on fail
  ```
- **Interpretation**: The accepted field grammar is the same `[whitespace][+|-]ASCII digits[whitespace]` within Int32 that E-0151 recorded for A-1; the Garena build does not introduce a second grammar. Failure handling differs in shape (exception out-param vs bool + zeroed out value) but both feed the same `ok`-chained import that rejects the whole code and stores zero from the bad field onward (E-0149). A host-language `Number`/`int()` coercion is still not a faithful web port; PR #195 / E-0323 records the Python/JS divergences and their fix.
- **Relates to**: H-1, Q-1; E-0149, E-0151, E-0323 (PR #195 branch numbering), E-0326; issues #172, #208

### E-0427: A-2 also ships no literal 22-integer neutral code, no `Invalid Share code` toast, and the same nine `PlanProfiles` prefix strings as A-1
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L2
- **Status**: supported
- **Question**: Q-1, H-1; T-63 / T-82
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-2.6 `global-metadata.dat` (`0f454662…2ff5`)
- **Method**: `scripts/crossbuild_sharecode.py` step 7 runs `scripts/il2cpp_string_census.py` on each metadata file and compares the three published counters. The census decodes all v23 string-literal rows (66,721 in A-1; 66,501 in A-2) and also whole-file byte scans for the 22-integer pattern and the toast text.
- **Observation**: The census prints the same three zero/nine counts for both metadata files; the nine `PlanProfiles` literal strings are identical.
  ```
  A-1: 22-integer share-code literals: 0 | Invalid Share literals=0 | PlanProfiles literals=9
  A-2: 22-integer share-code literals: 0 | Invalid Share literals=0 | PlanProfiles literals=9
  ```
  Both builds' nine prefixes are the same `{0}PlanProfiles`, `{0}PlanProfiles{1}`, `{0}PlanProfiles{1}_ProfileIdx`, `MP_PlanProfiles`, `PlanProfiles`, `DMZ_PlanProfiles`, `PlanProfiles{0}_ProfileIdx`, `MP_PlanProfiles{0}_ProfileIdx`, `DMZ_PlanProfiles{0}_ProfileIdx`.
- **Location**: A-1.9/A-2.6 literal tables and whole-file byte scans
- **Interpretation**: E-0327's byte-exact "no shipped neutral code" result was A-1 only; A-2 matches it. The per-mode prefix set and the absence of a canned failure toast are also cross-build constants, so the webapp must construct its own neutral code and cannot copy a default or toast string from either build.
- **Relates to**: H-1, Q-1; E-0164, E-0165, E-0327; issues #172, #208

### E-0428: Generator PR #44's `decode()` is stricter than both shipped parsers, so a code either game build would import can be rejected by the webapp
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1, H-1; T-63 / T-82
- **Artifact**: A-1.10 `libunity.so`; A-2.7 `libunity.so` (shipped parser facts E-0151, E-0422, E-0426); generator PR #44 `src/lib/codm.ts` at `ff756eade785ccc22b3fbdfda553edda72ad1afb` (external code read via `gh api`); `scripts/crossbuild_sharecode.py` (policy reproducer)
- **Method**: Fetched `src/lib/codm.ts` from the companion repository at PR #44's head and read `decode()`; compared its acceptance rule with E-0150/E-0151 and the A-1/A-2 instruction reads in `scripts/crossbuild_sharecode.py`. Step 9 and `--selftest` reproduce the divergence with pure-policy arithmetic (`+0`, `  0  `, `123456`, `-123456`) and no game file or network access. No game code executed.
- **Observation**: PR #44's `decode(code)` uses `code.trim().split("_")`, rejects `parts.length !== 22`, rejects any part failing `/^-?\d{1,5}$/`, maps with `Number`, then enforces panel-domain ranges on indices 0–5 and the 16 group fields. Both shipped parsers instead split on a single `_`, require exactly 22 parts, accept `[ws][+|-]ASCII digits[ws]` within Int32 with no five-digit cap, have **no** range checks in the import path, and store the parsed value unchanged. A-2's `int.MaxValue` `Split` thunk and `TryParse` wrapper do not narrow the grammar (E-0426).
- **Location**: generator `src/lib/codm.ts` `decode()` lines 98–118; A-1 `ApplyPlanProfileCode 0xbbb17d8`; A-2 `ApplyPlanProfileCode 0x98121bc`
- **Excerpt**:
  ```
  const parts = code.trim().split("_");
  if (parts.length !== 22 || parts.some((p) => !/^-?\d{1,5}$/.test(p))) return null;
  if (!inRange(n[0], [0, 4]) || !inRange(n[1], [0, 1])) return null;
  ```
- **Interpretation**: The webapp's validation is a deliberate UI/domain policy, not a mirror of the import path. To preview *every* code either build would import, a web port needs the explicit Int32 grammar and no import-time range clamps; to keep the generator's friendly rejection, it should document that codes with `+`, per-field whitespace, six-digit Int32 values or out-of-panel values are legal in game but rejected by the generator. This is a decoder-policy difference only: it changes which codes can be previewed, not the colour maths (E-0044 to E-0051, E-0176 to E-0184).
- **Relates to**: H-1, Q-1; E-0150, E-0151, E-0158, E-0422, E-0426; generator PR #44; issues #172, #208

### E-0429: A-2's `Number.Parse` body calls its own `System.Char.IsWhiteSpace` (method row 370, VA `0x51731ec`), not either of the other two `IsWhiteSpace` methods
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1; T-83
- **Artifact**: A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`); A-1.10 `libunity.so` (`7b4a28e5…16ed6169ff1d9`); A-2.7 `libunity.so` (`4e2e723d…77b4919111`)
- **Method**: `scripts/crossbuild_iswhitespace.py` reuses `scripts/crossbuild_sharecode.py`'s per-build 42-byte method rows and relocated `methodPointers` table (E-0043, E-0204), decodes every BL `imm26` word in A-1 `0xa93cf68` and A-2 `0x51bb668` parse bodies, and resolves each `IsWhiteSpace` VA back to its method row's `declaringType` at `+20` and the 80-byte `typeDefinitions` row (pair 19, E-0086; PR #195 / E-0324 corrected the offset). The declaring type is read from the metadata, not inferred from the method name.
- **Observation**: A-1's parse body has exactly one `IsWhiteSpace` BL, to `0xa8ed5a0` (row 370, `System.Char`). A-2's has exactly one, to `0x51731ec` (also row 370, `System.Char`). Both builds have the same three `IsWhiteSpace` rows: 370 and 371 are `System.Char`, row 13685 is `System.HalfString`; neither parse body calls row 371 or the `HalfString` method.
- **Location**: A-1 parse `0xa93d040` → `0xa8ed5a0`; A-2 parse `0x51bb714` → `0x51731ec`; `typeDefinitions` pair 19 at `0x2fb3214` (A-1) / `0x2f99944` (A-2)
- **Interpretation**: E-0426 established that both parse bodies use the same style-1 Int32 grammar and helper set; this entry pins the helper's identity in A-2. The Garena build's leading/trailing-whitespace skip really is .NET's `System.Char.IsWhiteSpace`, so a web port cannot assume a Garena-specific narrower helper without reading the body. It also resolves PR #195's branch-local E-0324 naming caveat for A-2 with the same metadata view.
- **Relates to**: H-1, Q-1; E-0043, E-0086, E-0151, E-0204, E-0426; PR #195 (branch-local E-0324/E-0325); issue #212

### E-0430: A-2's `IsWhiteSpace` body makes the same whitespace decisions as A-1's; it fuses A-1's `cmn`+`b.hi`/`b.lo` into `ccmn #2,hs`+`b.ls` but keeps the same category gate and two literal exceptions
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-1; T-83
- **Artifact**: A-1.10 `libunity.so`; A-2.7 `libunity.so` (hashes in E-0429)
- **Method**: `scripts/crossbuild_iswhitespace.py` disassembles both `System.Char.IsWhiteSpace` bodies with Capstone 5.0.7 and asserts the category-byte load, UTF-16 mask, `#0xb`/`#0xe` category gates, `char-14+6` TAB..CR range, `#0x85`/`#0x205f` exceptions and `ccmp #4,ne`/`cset eq` tail. `--selftest` checks PR #195's 13-case decision model, 20 `cmn`/`b.ls` range cases and the ARM NZCV constants `#2` (C=1,Z=0) and `#4` (Z=1). A-2's page class is plain; A-1's is plain too, so E-0207's XOR/relocation does not affect these two windows.
- **Observation**: Both bodies return false for category `< 11`, true for TAB..CR (`9..13`) regardless of category, true for category 11–13 (Zs/Zl/Zp), and true for category `>= 14` only at `U+0085` or `U+205F`; every other category `>= 14` code unit is false. A-1 uses `cmp w9,#0xb; b.hs` then `cmn w10,#6; b.hi` and `cmp w9,#0xe; b.lo`. A-2 uses `cmp w9,#0xb; b.lo`, then `cmp w9,#0xe` as the `hs` predicate of `ccmn w10,#6,#2,hs`; `b.ls` jumps to the literal-exception tail. For category 11–13 the `ccmn` is skipped and flag immediate `#2` sets C=1/Z=0, so `b.ls` is false and the method falls through to `mov w0,#1`. Both tails use `cmp w8,#0x85; mov w9,#0x205f; ccmp w8,w9,#4,ne; cset w0,eq`.
- **Location**: A-1 `0xa8ed5a0..0xa8ed65c`; A-2 `0x51731ec..0x5173298`
- **Excerpt**:
  ```
  A-1  cmp w9,#0xb ; b.hs ... ; sub w10,w8,#0xe ; cmn w10,#6 ; b.hi -> true
       cmp w9,#0xe ; b.lo -> true ; cmp w8,#0x85 ; mov w9,#0x205f
  A-2  cmp w9,#0xb ; b.lo -> false ; cmp w9,#0xe
       sub w10,w8,#0xe ; ccmn w10,#6,#2,hs ; b.ls -> exceptions
       cmp w8,#0x85 ; mov w9,#0x205f ; ccmp w8,w9,#4,ne ; cset w0,eq
  ```
- **Interpretation**: A-2 does not introduce a Garena-specific narrower whitespace table. The two builds are semantically identical at the control-flow level; only the IL2CPP codegen differs (a fused conditional compare vs separate branches). PR #195's L2 residual remains: neither body's runtime Unicode-category table bytes were read this session, so the exact per-codepoint category assignment is still L2, while the decision shape is L3. For a web port, the same explicit .NET-table whitespace class is correct for both builds.
- **Relates to**: H-1, Q-1; E-0151, E-0207, E-0425, E-0426; PR #195 (branch-local E-0324/E-0325); issue #212


### E-0431: A-2's 4-argument `HSVToRGB` body produces the same eight-sector hue wheel as A-1's shipped body and the reference model, despite a different register/prologue layout
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-5, H-2; T-84
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`)
- **Method**: `scripts/crossbuild_hsv_sectors.py` reuses PR #183 / E-0324's float32 A-1 sector emulator (adapted to `scripts/crossbuild_sharecode.py`'s per-build ELF/page reader) and adds an independent interpreter for A-2's 4-argument body. Both bodies are disassembled with Capstone 5.0.7, every arithmetic/branch instruction is followed in float32, and the eight canonical half-sector hues and the eight H-2 swatch hues are compared with each other and with `scripts/grade_reference.py`'s `hsv_to_rgb`. `--selftest` checks the float32/flag/target helpers without game files. No shader, LUT, asset pack or screenshot is read.
- **Observation**: A-1's shipped body at `0xaa46700` and A-2's at `0x52dc42c` both emit the stock wheel for sectors -1..6: `(1,0,0.5)`, `(1,0.5,0)`, `(0.5,1,0)`, `(0,1,0.5)`, `(0,0.5,1)`, `(0.5,0,1)`, `(1,0,0.5)`, `(1,0.5,0)`. The eight H-2 swatch hues (raw 0, 125, 250, ... 875) also match: red `(1,0,0)`, orange `(1,0.75,0)`, yellow `(0.5,1,0)`, lime `(0,1,0.25)`, cyan `(0,1,1)`, blue `(0,0.25,1)`, purple `(0.5,0,1)`, magenta `(1,0,0.75)`. A-2 uses `s9/s12/s13` and `s10/s11/s8` where A-1 uses `s0..s5`, and a `ccmp`-free straight-line dispatch, but all eight rows agree to `<1e-6` with A-1 and with `grade_reference.hsv_to_rgb`.
- **Location**: A-1 `0xaa46700..0xaa46930`; A-2 `0x52dc42c..0x52dc638`
- **Excerpt**:
  ```
  sector  A-1 shipped          A-2 shipped          model                match
      -1  (1.0, 0.0, 0.5)      (1.0, 0.0, 0.5)      (1.0, 0.0, 0.5)      ok
       0  (1.0, 0.5, 0.0)      (1.0, 0.5, 0.0)      (1.0, 0.5, 0.0)      ok
       1  (0.5, 1.0, 0.0)      (0.5, 1.0, 0.0)      (0.5, 1.0, 0.0)      ok
       2  (0.0, 1.0, 0.5)      (0.0, 1.0, 0.5)      (0.0, 1.0, 0.5)      ok
       3  (0.0, 0.5, 1.0)      (0.0, 0.5, 1.0)      (0.0, 0.5, 1.0)      ok
       4  (0.5, 0.0, 1.0)      (0.5, 0.0, 1.0)      (0.5, 0.0, 1.0)      ok
       5  (1.0, 0.0, 0.5)      (1.0, 0.0, 0.5)      (1.0, 0.0, 0.5)      ok
       6  (1.0, 0.5, 0.0)      (1.0, 0.5, 0.0)      (1.0, 0.5, 0.0)      ok
  ```
- **Interpretation**: E-0324 established the A-1 wheel from the binary and E-0424 established `hdr=true` wrapper parity; this entry closes the A-2 half of Q-5/H-2. The Garena build has no rotated, biased or permuted hue table — a web port needs one plain `HSVToRGB`, not a build-specific swatch table. The different IL2CPP register allocation and prologue are codegen, not colour maths. This is an L3 instruction comparison, not an L4 same-device picture match.
- **Relates to**: H-2, Q-5; E-0044, E-0157, E-0205, E-0206, E-0223, E-0324 (PR #183), E-0424; issue #214

### E-0432: A-2's `HSVToRGB` also preserves Tint 0 white, out-of-range black arms and the `hdr=true` 3-argument wrapper
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Question**: Q-5, H-2; T-84
- **Artifact**: A-1.10 `libunity.so`; A-2.7 `libunity.so` (hashes in E-0431)
- **Method**: The same `scripts/crossbuild_hsv_sectors.py` interpreter runs both bodies at `S=0`, raw hue `1167` and raw hue `-167`, and reads the first instruction word of each 3-argument wrapper. The raw MOVZ `mov w1,#1` encoding is checked against E-0424's wrapper VAs; no game code is executed.
- **Observation**: Both builds return `(1,1,1)` at `S=0` for any hue, `(0,0,0)` at hue `1167/1000` and `-167/1000`, and their 3-argument wrappers are exactly `mov w1,#1; b <4-arg>` at A-1 `0xaa466f8 -> 0xaa46700` and A-2 `0x52dc424 -> 0x52dc42c`. A-2's `hdr=false` clamp path (`fcsel` to `[0,1]`) is present but is bypassed whenever the wrapper's `w1=1` is used, exactly as in A-1.
- **Location**: A-2 clamp path `0x52dc5c0..0x52dc60c`; wrappers above
- **Interpretation**: E-0157's three boundary rules and E-0424's `hdr=true` flag are not A-1-only assumptions. Together with E-0431's eight-sector parity, the two builds' entire colour-key `HSVToRGB` path is the same at L3. White balance, exposure, ACES and display transfer remain separate stages, so this still does not claim an L4 picture match (E-0209, E-0217).
- **Relates to**: H-2, Q-5; E-0157, E-0209, E-0217, E-0424, E-0431; issue #214


### E-0433: A-2's `RGBToHSV` main body implements the same float32 inverse as A-1's, despite a different branch layout and store ordering
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Confidence**: high for the two shipped method bodies and the 4,139 deterministic RGB cases; the conclusion is instruction/output parity, not an L4 same-device picture match.
- **Question**: Q-5 / H-2, Q-1 / H-1; T-85
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`), A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`), A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`).
- **Method**: `scripts/crossbuild_rgbtohsv.py` resolves `RGBToHSV` from each build's own 42-byte metadata method rows, reads the 320-byte body through `scripts/crossbuild_sharecode.py`'s per-build ELF/page reader (A-2 XOR/relocation rules E-0061/E-0207/E-0425), and disassembles it with Capstone 5.0.7. A small float32 interpreter follows `fcmp`, `fcsel`, `fsub/fadd/fdiv`, `fmov`, `movi`, `str` and conditional branches; outputs H/S/V are read from the `x1/x2/x3` store pointers. It compares A-1, A-2 and `scripts/brcolorlab_state_audit.py::unity_rgb_to_hsv` (E-0160's exact A-1 mirror) on 125 grid points, the eight H-2 swatches, a 1,001-step hue sweep at four tints, and named boundary cases. `--selftest` checks float32/flag/target helpers and the model without game files. No shader, LUT, asset pack, screenshot or game process is used.
- **Observation**: A-1's method row resolves to `0xaa46548` and A-2's to `0x52dc274`; both bodies are leaf methods of exactly 320 bytes. A-2 moves the zero-V and zero-delta exits later, inverts two `b.ne`/`b.eq` tests and uses different join blocks, but keeps the same dominant-channel chain (`b > g && b > r`, else `g > r`, else red), the same `min`/`delta` arithmetic, the same hue offsets 0/2/4, the same `/6` normalisation and the same `h < 0 -> h += 1` tail. All 4,139 cases produce identical H/S/V to `<1e-6` in A-1, A-2 and the model. The eight swatch RGB keys reopen as H = 0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875 with S = V = 1 in both builds.
- **Location**: A-1 `0xaa46548..0xaa46688`; A-2 `0x52dc274..0x52dc3b4`
- **Excerpt**:
  ```
  A-1 RGBToHSV 0xaa46548 / helper 0xaa46688; A-2 RGBToHSV 0x52dc274 / helper 0x52dc3b4
  main body: 4139 cases, helper body: 4139 cases; A-1 == A-2 == A-1 float32 model
  Hue 1000 wrap: RGB (1.0, 0.5, 0.5) -> (0.0, 0.5, 1.0) in A-1, A-2 and model
  Tint 0:       RGB (1.0, 1.0, 1.0) -> (0.0, 0.0, 1.0) in A-1, A-2 and model
  ```
- **Interpretation**: E-0431/E-0432 established forward `HSVToRGB` parity; this entry establishes the inverse half. A Garena colour key is not reopened through a rotated or biased hue wheel, so a web port can use one shared `RGBToHSV` and does not need an A-2-specific hue/saturation readback. The codegen differences are branch scheduling only. This remains L3: it does not claim that a live device's whole colour pipeline or display transfer matches.
- **Relates to**: H-2, H-1, Q-5, Q-1; E-0043, E-0061, E-0160, E-0161, E-0204, E-0207, E-0253, E-0268, E-0324 (PR #183), E-0424, E-0425, E-0431, E-0432; issue #216

### E-0434: A-2's private `RGBToHSVHelper` also matches A-1, preserving hue-1.0 wrap, achromatic `S=0` and the Customize Colour raw Hue/Tint readback
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Confidence**: high for the two shipped helper bodies and the same 4,139 derived helper inputs; caller-side UI policy remains E-0160/E-0268's L3/L2 scope.
- **Question**: Q-5 / H-2, Q-1 / H-1; T-85
- **Artifact**: A-1.10 / A-2.7 `libunity.so` and A-1.9 / A-2.6 `global-metadata.dat` (hashes in E-0433).
- **Method**: The same `scripts/crossbuild_rgbtohsv.py` resolves `RGBToHSVHelper` from each build's metadata rows, asserts a 112-byte leaf body, and interprets its float32 instructions with `(hueOffset, maxChannel, c1, c2)` inputs derived from each RGB case's dominant channel. The A-1 helper body at `0xaa46688` defines that mapping: blue/green/red dominants pass offsets 4/2/0, `delta = max - min(c1,c2)`, `S = delta/max`, `H = ((c1-c2)/delta + offset)/6`, then `H += 1` if negative. Both helpers are compared with each other and with `unity_rgb_to_hsv` on the full case set; `--selftest` verifies the mapping and the wrap/achromatic model without game files.
- **Observation**: A-1's helper resolves to `0xaa46688` and A-2's to `0x52dc3b4`; both are 112-byte leaf methods. A-2 branches to a shared `str s0,[x1]; ret` epilogue and zeros `d1` on a different path, but uses the same `fcmp s1,#0` zero-V exit, `fcsel`-based `min(c1,c2)`, `d/max` saturation, offset, `/6`, and `h < 0` correction. All 4,139 helper cases match A-1, A-2 and the main-body model to `<1e-6`. Hue 1000 (`H=1.0`, `S=0.5`) yields RGB `(1,0.5,0.5)` and reopens as `(0,0.5,1)`; Tint 0 yields `(1,1,1)` and reopens as `(0,0,1)` in both builds.
- **Location**: A-1 `0xaa46688..0xaa466f8`; A-2 `0x52dc3b4..0x52dc424` (immediately before the 3-argument `HSVToRGB` wrapper at `0x52dc424`)
- **Interpretation**: The Garena build has no second, divergent inverse helper that could make `OnColorProfileChange` or `SaveColorKeyToPrefs` export a different raw Hue/Tint pair from the same RGB key. Together with E-0433 and E-0431/E-0432, the entire colour-key `HSVToRGB` / `RGBToHSV` round trip is build-independent at L3. It does not re-test E-0160's UI `S >= 0.01` clamp, E-0268's `0_9` drift, or any live-game behaviour; those remain owner integration/L4 questions.
- **Relates to**: H-2, H-1, Q-5, Q-1; E-0160, E-0161, E-0253, E-0268, E-0424, E-0431, E-0432, E-0433; issue #216


### E-0435: A-2's `SaveColorKeyToPrefs` body uses the same one-`RGBToHSV`, four-`1000f`, four-`fmul`, four-`fcvtzs`, four-store quantizer as A-1's
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Confidence**: high for the two shipped method bodies and their normalized instruction fingerprints; no live-game save or UI prefab rounding is claimed.
- **Question**: Q-1 / H-1, Q-5 / H-2; T-86
- **Artifact**: A-1.10 `libunity.so` (`7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9`) / A-1.9 `global-metadata.dat` (`4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4`); A-2.7 `libunity.so` (`4e2e723da70deefb2cb986375645ae2fcab47343472cb7fdfcb49077b4919111`) / A-2.6 `global-metadata.dat` (`0f4546625b24f33493ae83f7b2c37ed639eb72f4e3b8535619814db0e9f32ff5`).
- **Method**: `scripts/crossbuild_save_key.py` resolves `SaveColorKeyToPrefs`, `RGBToHSV` and `SetCurrentPlayerInt` from each build's own 42-byte metadata rows, reads the body through `scripts/crossbuild_sharecode.py`'s per-build ELF/page reader (A-2 XOR/relocation rules E-0061/E-0207/E-0425), and disassembles with Capstone 5.0.7. It normalizes away absolute VAs and compares: one `RGBToHSV` branch target, three `add x1/x2/x3, sp, #0x1c/#0x18/#0xc` out pointers, four `ldr` source slots (`[sp,#0x1c]`, `[sp,#0x18]`, `[x19,#0x20]`, `[x19,#0x24]`), four `mov w?,#0x447a0000` register builds of `1000.0f`, four `fmov` transfers, four `fmul`, four `fcvtzs w2,s?`, and four `SetCurrentPlayerInt` branch targets. `--selftest` checks the `1000.0f` bit pattern, `fcvtzs_1000` truncation and schema without game files. No shader, LUT, asset pack, screenshot or game process is used.
- **Observation**: A-1's method resolves to `0xbbb01e8` (864 bytes) and A-2's to `0x9810a30` (940 bytes). A-2 has a longer prologue, uses `s8` where A-1 uses `s0/s1`, resolves its literals through the `0xeb32000` static page, and ends with a `ret` instead of A-1's tail `b`, but the normalized fingerprint is identical: `fcvtzs=4`, `fmul=4`, `mov1000=4`, `fmov1000=4`, `fcvtzs_dest=('w2','w2','w2','w2')`, `sources=(sp+0x1c, sp+0x18, x19+0x20, x19+0x24)`, `rgb_out=(x1+0x1c, x2+0x18, x3+0xc)`, one `RGBToHSV` and four `SetCurrentPlayerInt` targets. Each build's `RGBToHSV` branch resolves to its own inverse: A-1 `0xaa46548`, A-2 `0x52dc274`.
- **Location**: A-1 `0xbbb01e8..0xbbb0548`; A-2 `0x9810a30..0x9810ddc`
- **Excerpt**:
  ```
  A-1 SaveColorKeyToPrefs 0xbbb01e8 (864 bytes): fcvtzs=4 fmul=4 1000f=4/4 ints=4
  A-2 SaveColorKeyToPrefs 0x9810a30 (940 bytes): fcvtzs=4 fmul=4 1000f=4/4 ints=4
  SaveColorKeyToPrefs normalized fingerprint: A-1 == A-2
  RGBToHSV BL resolves to each build's own inverse: A-1 0xaa46548, A-2 0x52dc274
  ```
- **Interpretation**: E-0161 / E-0253's A-1 truncation-toward-zero quantizer is not global-build-specific. Combined with E-0433/E-0434 (`RGBToHSV` parity), A-2 derives the same H/S floats from the same RGB key and stores the same four raw integers for hue, tint, brightness and saturation. The longer A-2 body is IL2CPP/prologue codegen, not a different wire format. This is L3 instruction parity; E-0161's in-game `numberOfSteps` / `DigitValueStep` readout remains L1 and is not re-tested.
- **Relates to**: H-1, H-2, Q-1, Q-5; E-0043, E-0061, E-0155, E-0161, E-0163, E-0204, E-0207, E-0253, E-0268, E-0422 to E-0428, E-0433, E-0434; issue #218

### E-0436: A-2's `SaveToLocal_New` also preserves the four Range `fcvtzs` stores and four `SaveColorKeyToPrefs` calls, so the save-side 22-field quantizer is build-independent
- **Date**: 2026-11-26
- **Contributor**: Arena Agent Mode (Arena coding agent + model)
- **Level**: L3
- **Status**: supported
- **Confidence**: high for the two shipped method bodies, their normalized fingerprints and the pure `fcvtzs_1000` model; owner-side live-game drift and UI prefab values remain outside this entry.
- **Question**: Q-1 / H-1, Q-5 / H-2; T-86
- **Artifact**: A-1.10 / A-2.7 `libunity.so` and A-1.9 / A-2.6 `global-metadata.dat` (hashes in E-0435).
- **Method**: The same `scripts/crossbuild_save_key.py` resolves `SaveToLocal_New` from each build's metadata rows and compares its normalized fingerprint: four `1000.0f` register builds, four `fmul`, four `fcvtzs w2,s?`, six `SetCurrentPlayerInt` targets (plan index, plan flag, four Range edges) and four `SaveColorKeyToPrefs` targets. It asserts each `SaveColorKeyToPrefs` branch equals the build's own method VA and that no `RGBToHSV` call appears in this outer method. A pure `brcolorlab_state_audit.py::fcvtzs_1000` model then checks canonical truncate-toward-zero results (`0.0099999905 -> 9`, `0.125 -> 125`, `1.0 -> 1000`, `-0.188 -> -188`). `--selftest` runs the same model without game files.
- **Observation**: A-1's method resolves to `0xbbafcd0` (1304 bytes) and A-2's to `0x9810480` (1456 bytes). Both have `fcvtzs=4`, `fmul=4`, `mov1000=4`, `fmov1000=4`, all four conversions to `w2`, six `SetCurrentPlayerInt` targets and exactly four `SaveColorKeyToPrefs` targets. A-2 has one unrelated `add x1,sp,#0x1c` in its longer body, which is excluded from the outer-method fingerprint because the H/S out pointers belong to the inner method (E-0435). The pure model gives `9`, `125`, `1000`, `-188` in both builds' instruction chain.
- **Location**: A-1 `0xbbafcd0..0xbbb01e8`; A-2 `0x9810480..0x9810a30`
- **Excerpt**:
  ```
  A-1 SaveToLocal_New 0xbbafcd0 (1304 bytes): fcvtzs=4 fmul=4 1000f=4/4 ints=6
  A-2 SaveToLocal_New 0x9810480 (1456 bytes): fcvtzs=4 fmul=4 1000f=4/4 ints=6
  SaveToLocal_New normalized fingerprint: A-1 == A-2
  pure fcvtzs_1000 model: 0.009999990463256836 -> 9, 0.125 -> 125, 1.0 -> 1000, -0.188 -> -188
  ```
- **Interpretation**: T-63/T-82 / E-0422–E-0428 already established load-side `÷1000` parity and the same 22-field templates; this entry closes the save-side integer-producing half. Together with E-0435 and T-85's inverse parity, an unchanged stored colour key exports the same raw 22 integers on A-2 as on A-1 at L3. It does not claim an L4 same-device picture match, does not re-open E-0161's prefab `numberOfSteps` question, and does not test PR #44's stricter generator decoder (E-0428).
- **Relates to**: H-1, H-2, Q-1, Q-5; E-0155, E-0161, E-0163, E-0253, E-0268, E-0422 to E-0428, E-0433, E-0434, E-0435; issue #218
