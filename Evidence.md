# Evidence log

The single record of what this project knows about how CODM's colour filters work, and how strongly it knows it. Every conclusion in the README, the docs or the companion [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) should trace back to an entry here.

> Fan-made research, not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. No game files, assets or decompiled source are stored here; excerpts are kept to the few lines a claim needs.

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
| A-1 | Call of Duty: Mobile APK | 1.0.60 | [APKMirror release page](https://www.apkmirror.com/apk/activision-publishing-inc/call-of-duty-legends-of-war/call-of-duty-mobile-1-0-60-release/call-of-duty-mobile-1-0-60-android-apk-download/) | _pending_ | _not yet_: APKMirror returns a Cloudflare challenge (HTTP 403) to the analysis container | See docs/PREPWORK.md §3 |

## Hypotheses under test

These are the claims the research sets out to confirm or refute. H-1 to H-8 come from Filter Lab's README and its calibration notes ([docs/AFTER-MERGE.md §7](https://github.com/kuletxcore/CODM-share-code-generator/blob/main/docs/AFTER-MERGE.md#7-calibrating-the-preview)), fitted to in-game screenshots. They are **L1** at best until code backs them.

| ID | Claim | Current level | Entries |
| --- | --- | --- | --- |
| H-1 | The share code is 22 integers: preset slot, enabled, 4 Range values (shadows handle, shadows falloff, highlights handle, highlights falloff), then 4 groups (Simple, Shadows, Midtones, Highlights) of `hue_tint_brightness_saturation`. | L1 | E-0002 |
| H-2 | Hue is stored as `swatch × 125 + slider × 1.25` over 8 swatches 45° apart. | L1 | E-0002 |
| H-3 | Grading runs in linear HDR light **before** a Reinhard-style tone map (`v = l / (1 − l)` undoes it). | L1 | E-0003 |
| H-4 | Tint multiplies by a per-swatch colour with weight `1 − (1 − tint/100)^1.5`; the swatch colours are not a plain hue wheel. | L1 | E-0003 |
| H-5 | A Shadows/Midtones/Highlights tint also darkens, by an amount that depends on the swatch's luminance. | L1 | E-0003 |
| H-6 | Saturation is applied before tint; Saturation 100 ≈ 1.75× chroma. | L1 | E-0003 |
| H-7 | Brightness is an exposure gain: 0 is black, linear rise above 50 to ≈2.4× at 100 (≈3.3× for Shadows). | L1 | E-0003 |
| H-8 | Range handles are positions in linear light; with the default highlights range (1000, 1500) the Highlights group has no effect. | L1 | E-0003 |
| H-9 | The game is built on Unity with IL2CPP, so filter logic splits between C# (in `libil2cpp.so` + `global-metadata.dat`) and shaders/LUTs in asset bundles. | L0 | E-0004 |
| H-10 | The filter is built on Unity's own "Shadows, Midtones, Highlights" colour adjustment (which also has 4 range values: shadows start/end, highlights start/end), probably baked into a LUT. | L0 | E-0004 |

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
