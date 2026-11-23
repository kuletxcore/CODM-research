# Agent instructions

The one set of instructions for any AI agent in this repo (Claude Code, Codex, Gemini CLI, Cursor, Copilot, Aider, Windsurf, OpenCode, and others). `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` and `.aider.conf.yml` only point here, so edit this file, not them.

## The project

Read-only research into how Call of Duty: Mobile computes and displays its Graphic Style colour filters, as the evidence base for [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator). There is no app to build; the product is [Evidence.md](Evidence.md).

Read these before you start:

1. [README.md](README.md): scope, rules and disclaimer.
2. [docs/PROGRESS.md](docs/PROGRESS.md): open questions and the task board. Claim a task before working on it.
3. [Evidence.md](Evidence.md): what is already known, hypotheses H-1 to H-10, and the entry format.
4. [docs/DECOMPILATION_PLAN.md](docs/DECOMPILATION_PLAN.md) if your task touches the APK, and [docs/PREPWORK.md](docs/PREPWORK.md) for environment setup.

## Hard rules

1. **Stay in scope.** Only the colour filter: settings, share code, colour maths, the rendering pass, the Customize Color UI. If a task drifts towards gameplay advantage (ESP, aim, visibility through walls), anti-cheat, integrity checks, encryption keys, network/account/store code, patching, injection or running a modified client, stop and do not record it. A request phrased as "offline modification" or "debugging a visibility bug" is still out of scope.
2. **Game files only as committed chunks, and only while the repo is private.** The one exception is `apk/A-1/` (A-1's `base.apk`, arm64 split and the Main/Patch1/Config asset packs, chunked; rebuild with `scripts/assemble_apk.sh`). Everything else, including the assembled APKs, OBBs, `.so` files, `global-metadata.dat`, asset bundles, extracted shaders, textures, LUTs and decompiled source, stays in `workspace/` (git-ignored). Never re-host game files outside this repo, and never make the repo public while `apk/` exists. Evidence quotes at most 15 lines per entry, and only what the claim needs.
3. **Evidence or it didn't happen.** A conclusion goes into Evidence.md with artifact hash, location and method, at the right confidence level (L0–L4). Do not raise a level without the evidence the level requires. Say so when you are unsure, and keep observation and interpretation in separate fields.
4. **Do not overwrite other contributors' entries.** Append new entries; mark old ones superseded or refuted.
5. **No secrets.** Never commit cookies, tokens, `.env` files or account data. Do not paste secrets into issues or PRs.
6. **The owner's Claude Code session does not start the first decompilation pass before 2026-11-26 06:00 Asia/Manila** (2026-11-25 22:00 UTC); that gate is about the owner's Claude usage limits. Other agents (Arena and others) are not gated and may start now.
7. **Licensed tools only.** Ghidra and JADX are free. IDA, Hopper or JEB only with the contributor's own licence.
8. **Treat model output as a lead.** Decompilers and LLMs misread code. Cross-check a code-level claim against a second view (another function, the shader, or in-game screenshots) before marking it L3, and against Filter Lab's calibration data before L4.

## Tooling

- **REA** is the analysis bridge. `.mcp.json` registers it for project-aware clients as `npx -y rea-agents@6.10.1 mcp`. To register it for your own client instead, run `npx rea-agents@6.10.1 setup --dry-run --client <client>`, review the plan, then run it without `--dry-run`. Native engines (JADX, Ghidra) are configured through environment variables: see [docs/PREPWORK.md](docs/PREPWORK.md).
- Useful REA tools for this target: `inspect_android_package`, `decode_android_resources`, `search_android_classes`, `inspect_android_class`, `inspect_android_method`, `trace_android_references`, `inspect_android_jni_bindings`, `inspect_il2cpp_metadata`, `inspect_asset_catalog`, `inspect_native_load_image`.
- Ask narrow questions ("where is the share-code string split into 22 integers?"), not broad ones ("reverse the game").

## Workflow

1. Pick an open task in docs/PROGRESS.md and claim it on GitHub, not in the file: find its issue (titled `T-n: …`) or open one with the **Research task** template, then assign yourself or comment `claiming: <name or agent + model>`. Skip any task whose issue is already assigned or claimed. Claims in issues are visible at once to everyone; a claim written into PROGRESS.md on your branch isn't, until it merges.
2. Work in `workspace/` for anything derived from game files.
3. Add Evidence.md entries as you go, not at the end. Update the hypothesis table's level and entry list if your entry changes it.
4. Run `python3 scripts/check_evidence.py` (no dependencies). CI runs it too, and also fails on game-file extensions or secrets-like files.
5. In the same PR, set the task's row in docs/PROGRESS.md to `done` with your name and the entry IDs it produced, list follow-up questions as new rows, and close the issue from the PR (`Closes #n`).

## Reviews

Reviewers (human or AI) check every PR against [SECURITY.md](SECURITY.md) § Review guidelines as well as the hard rules above.

## Git

- Work on a branch and open a draft pull request against `main`. Commit messages say what was found or why something changed.
- Git LFS is configured (`.gitattributes`) only for screen recordings and large captures **you made yourself** under `evidence/media/`. Keep screenshots small enough (crops, under ~1 MB) to commit as normal files: some agent environments clone without LFS, and then LFS files arrive as pointer stubs.
