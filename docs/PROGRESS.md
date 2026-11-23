# Progress and task board

This table is the summary; **claims happen in GitHub issues**, so parallel agents see them immediately. To claim a task, find its issue (`T-n: …`) or open one with the Research task template, then assign yourself or comment `claiming: <name or agent + model>`. When your PR finishes the task, it sets `State` to `done`, fills in `Owner` and the Evidence.md entries it produced, and closes the issue. Add follow-ups as new rows; don't delete rows.

States: `open` · `claimed` · `blocked` · `done`.

## Research questions

| ID | Question | Hypotheses | Answered by |
| --- | --- | --- | --- |
| Q-0 | What is the app built on, and where could the filter live (C#/IL2CPP, native, shader, LUT asset)? | H-9, H-10 | |
| Q-1 | How is the 22-number share code parsed, validated and stored? Field names, types, clamps. | H-1, H-2 | |
| Q-2 | What colour maths does the grade apply, in what order and in what colour space? | H-3 to H-7 | |
| Q-3 | How do the Range handles turn into shadows/midtones/highlights weights? | H-8, H-10 | |
| Q-4 | Is the grade baked into a LUT? If so: size, format, when it is rebuilt, where tone mapping sits. | H-10 | |
| Q-5 | How does the Customize Color UI map raw values to what it displays (0–100 sliders, 8 swatches, rounding)? | H-2 | |
| Q-6 | Does the grade differ by graphics quality, device tier or mode (MP, BR, DMZ: Recon)? | | |

## Tasks

| ID | Task | State | Owner | Output |
| --- | --- | --- | --- | --- |
| T-1 | Lay groundwork: repo structure, evidence log, agent instructions, disclaimer, CI check | done | Claude Code, 2026-11-23 | E-0001 to E-0004 |
| T-2 | Install REA and verify the MCP server | done | Claude Code, 2026-11-23 | E-0001 |
| T-3 | **Get the 1.0.60 APK into the analysis environment.** APKMirror serves a Cloudflare challenge to the cloud container, even on the direct `download/?key=…` link. Options in docs/PREPWORK.md §3. Record the SHA-256 in Evidence.md's artifact register. | blocked | | |
| T-4 | Find out whether the filter shaders ship in A-1 (the `.apkm` bundle) or arrive later in downloaded resource packs. Instrument ready (`scripts/inventory_bundle.py`); **blocked**: the bundle's bytes cannot enter this sandbox yet (E-0006, T-10) | blocked | Arena agent (Claude), 2026-11-23 | E-0005 to E-0007; `scripts/inventory_bundle.py` (self-tested) |
| T-5 | Install the JADX provider (`REA_JADX_MCP_JAR`) and Ghidra ≥ 12.2 (`GHIDRA_INSTALL_DIR`). GitHub release downloads are blocked in the cloud container: docs/PREPWORK.md §2. **Not possible in an agent sandbox** (no JDK, no Maven/Gradle egress: E-0007); needs a desktop or a machine with GitHub release access | open | | |
| T-6 | First pass, Q-0: engine and layout of the APK (runbook step 1–3). **Not before 2026-11-26 06:00 Asia/Manila.** | open | | |
| T-7 | First pass, Q-1: find the share-code parser (runbook step 4) | open | | |
| T-8 | First pass, Q-2/Q-4: find the colour-grading shader or LUT builder (runbook step 5–6) | open | | |
| T-9 | Compare code-level findings with Filter Lab's calibrated model and open issues in the companion repo where they differ | open | | |
| T-10 | **Get A-1's bytes into the analysis workspace.** In an agent sandbox the shell has no route to APKMirror, APKPure, filebin or Drive, and the Drive connector base64s a download into the model's context (100 MB cap), so a 2.0 GiB bundle cannot arrive that way (E-0006). Needs a workspace upload/attachment of the file, or the inventory run where the file already is | blocked | Arena agent (Claude) + owner, 2026-11-23 | E-0006 |
