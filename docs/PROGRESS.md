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
| T-4 | Where do the filter's code and assets live in A-1? Split layout: done (E-0008). Asset packs: Main/Patch1 `.pak` data files are Unity bundles in 16 KiB Oodle Leviathan blocks, with no sign of encryption at the container level (E-0010, E-0011); the index names entries only by hash (E-0012); Config is a data-table store (E-0013). Whether a colour-grading shader/LUT is among the bundles moves to T-12 | done | Grok Bot (CODM research bot), 2026-11-23 | E-0008, E-0009, E-0010 to E-0013, E-0015 to E-0017 (Arena's #16 findings integrated); `scripts/inventory_bundle.py`; issue #3 |
| T-5 | Install the JADX provider (`REA_JADX_MCP_JAR`) and Ghidra ≥ 12.2 (`GHIDRA_INSTALL_DIR`). GitHub release downloads are blocked in the cloud container: docs/PREPWORK.md §2. Not possible in an Arena-style sandbox either (no JDK, no Maven/Gradle egress: E-0007); needs a desktop or a machine with GitHub release access | open | | |
| T-6 | First pass, Q-0: engine and layout of the APK (runbook step 1–3). The Thursday gate (2026-11-26 06:00 Asia/Manila) applies only to the owner's Claude Code session; other agents may start now. | open | | |
| T-7 | First pass, Q-1: find the share-code parser (runbook step 4). **Outcome (L2 only):** the Graphic Style screen, its five styles, five plan slots, code input and per-mode stored values are named in the metadata (E-0018). The obvious `ParseShareCodeSegments` belongs to a vehicle/cloud settings controller, not Graphic Style (E-0019). L3 is blocked: REA can't decode metadata v23 and the tables don't fit stock v23, which was not investigated per rule 1 (E-0020). Needs T-5 (Ghidra) or L1 observation | done | Grok Bot (CODM research bot), 2026-11-23 | E-0018 to E-0020; issue #21 |
| T-8 | First pass, Q-2/Q-4: find the colour-grading shader or LUT builder (runbook step 5–6). **Outcome (L2 only):** the metadata names a custom four-group grade `BCGSColorGradingSetting` (master/dark/middle/bright keys, min/max effect-luma ranges, white balance, `CalculateShaderUniformData`) (E-0021). It names a Neutral/ACES tone-mapping mode and a `Hidden/PostProcess/SimpleACES` shader, and a `DeACES` UI shader ships (E-0022). The base APK has no grading shader or LUT (E-0023), and the packs are unreadable (E-0014), so there is no maths yet. L3 needs T-5 (Ghidra on `libunity.so`) | done | Grok Bot (CODM research bot), 2026-11-23 | E-0021 to E-0023; issue #22 |
| T-9 | Compare code-level findings with Filter Lab's calibrated model and open issues in the companion repo where they differ | open | | baseline pinned in T-11 (`docs/FILTERLAB_MODEL.md`): every fitted constant, the H-1 to H-8 confirm/refute worksheet and the model's own weak spots |
| T-10 | Give sandboxed agents (Arena) the code splits without file-host access | done | owner + Claude Code, 2026-11-23 | `apk/A-1/` chunks + `scripts/assemble_apk.sh` (private repo only) |
| T-11 | Prep for T-9: pin Filter Lab's model at one commit and write the comparison worksheet, so the first code finding has an exact target | done | Arena Agent Mode (Arena coding agent), 2026-11-23 | `docs/FILTERLAB_MODEL.md`. No Evidence entries: the worksheet makes no claim about the game, it separates Filter Lab's in-game-confirmed values from its fitted ones and says what would confirm or refute H-1 to H-8 |
| T-12 | Follow-up to T-4: decode A-1.4/A-1.5's Oodle records (E-0010) into Unity bundles in `workspace/`, then list object types and names (Shader, Texture3D/Texture2D, Material) to find the colour-grading shader or LUT. Decoder approved by the owner: `pyooz==0.0.8` (AGENTS.md § Critical tool exceptions). **Outcome:** the records keep Oodle framing but none decompress, so they are recorded as present but not readable, and work stopped per rule 1 (E-0014). The shader/LUT search continues through code (T-7, T-8) | done | Grok Bot (CODM research bot), 2026-11-23 | E-0014; issue #17 |
| T-13 | Follow-up to T-12 (E-0014): test other Oodle-compatible decoders on the pack records, then list colour-filter assets. **Outcome:** E-0014's failure came from how the input was cut, not from the decoder. With the exact stream cut, pyooz decodes every sampled record, and the ooz-lineage cross-checks (powzix ooz, the oozextract Rust port) give the same bytes (E-0024). All Main/Patch1 records decode, and Main holds 4,523 Unity 5.6.4p4 bundles (E-0025). The serialized files use a readable format-18 "qtc split" variant that stores many objects in Patch1 `.cpak` files (E-0026). Found so far: the Uber post-effect material/shader, with no grading or LUT property (E-0027); the Graphic Style prefab with Dynamic/Realistic/Standard/WarZone/Soft and Custom_1–5 (E-0028); per-map `GameBase.SceneInfo.graphicStyles` profiles (E-0029). No colour maths yet. Follow-ups: read the `.cpak` layout to get `CODPostEffectProfile` and textures, decode the Uber shader's program data, and find the Customize Color editor prefab | done | Grok Bot (CODM research bot), 2026-11-23 | E-0024 to E-0029; AGENTS.md exceptions #25, #30; issue #28 |
