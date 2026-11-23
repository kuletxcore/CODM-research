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
| T-3 | Get the 1.0.60 APK into the analysis environment | done | owner + Claude Code, 2026-11-23 | A-1 (artifact register), source: APKMirror (docs/PREPWORK.md §3), verified with `scripts/fetch_apk.sh` |
| T-4 | ~~Single APK or bundle?~~ It's an `.apkm` bundle with 5 asset packs (A-1). Still open: whether the filter shaders ship in it or arrive later in downloaded resource packs | blocked | Arena Agent Mode (Arena coding agent), 2026-11-23 | Blocked, no entries yet: the Arena sandbox can't start REA, install JADX/Ghidra or reach APKMirror or the owner's shared folder (E-0005). Ready for the next attempt: `scripts/inventory_bundle.py` (entry names, sizes and counts only) |
| T-5 | Install the JADX provider (`REA_JADX_MCP_JAR`) and Ghidra ≥ 12.2 (`GHIDRA_INSTALL_DIR`). GitHub release downloads are blocked in the cloud container: docs/PREPWORK.md §2 | open | | |
| T-6 | First pass, Q-0: engine and layout of the APK (runbook step 1–3). **Not before 2026-11-26 06:00 Asia/Manila.** | open | | |
| T-7 | First pass, Q-1: find the share-code parser (runbook step 4) | open | | |
| T-8 | First pass, Q-2/Q-4: find the colour-grading shader or LUT builder (runbook step 5–6) | open | | |
| T-9 | Compare code-level findings with Filter Lab's calibrated model and open issues in the companion repo where they differ | open | | |
| T-10 | Unblock T-4: run `scripts/inventory_bundle.py` on A-1.1 to A-1.8 in an environment that has the bundle and the engines (or take the owner-run, names-only listing of the same archives) and record the shader/LUT inventory as T-4's evidence | open | | |
