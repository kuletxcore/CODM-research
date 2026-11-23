# CODM Filter Research

Research notes on how Call of Duty: Mobile's **Graphic Style colour filters** work inside the app: how the game stores the filter settings, how it turns them into a colour grade, and how that grade is applied to the frame you see.

This is the companion to [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) ([live site](https://codm.kuletxcore.workers.dev)), the fan-made share-code generator. Filter Lab's preview was fitted to before/after screenshots. This repo tries to confirm, correct or replace that fitted model with evidence from the shipped app, using [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) as the analysis bridge for AI agents.

> **Scope:** read-only research into one feature: the colour filter. This is not a game-hacking, cheat, modding or anti-cheat project. See [Scope and rules](#scope-and-rules).

## Where things are

| File | What it holds |
| --- | --- |
| [Evidence.md](Evidence.md) | **The evidence log.** Every concrete finding, with its source, method and confidence level. If it isn't here, it isn't a finding. |
| [docs/PROGRESS.md](docs/PROGRESS.md) | Research questions, task board and who is working on what. Start here to contribute. |
| [docs/FILTERLAB_MODEL.md](docs/FILTERLAB_MODEL.md) | Filter Lab's model pinned at one commit: every fitted constant, the H-1 to H-8 confirm/refute worksheet, and where the fit is weakest. The baseline for T-9. |
| [docs/PREPWORK.md](docs/PREPWORK.md) | What the analysis environment needs, and what was verified on 2026-11-23. |
| [docs/DECOMPILATION_PLAN.md](docs/DECOMPILATION_PLAN.md) | The runbook for the first analysis pass on the 1.0.60 APK. |
| [docs/sources/videos.md](docs/sources/videos.md) | Notes from the two REA videos that started this project. |
| [docs/AGENT_PROMPT.md](docs/AGENT_PROMPT.md) | A copy-paste prompt that onboards any coding agent. |
| [SECURITY.md](SECURITY.md) | How to report a leak, and security review guidelines for every PR. |
| [AGENTS.md](AGENTS.md) | Instructions for any AI agent (Claude Code, Codex, Gemini, Cursor, Copilot, Aider, …). |
| [.mcp.json](.mcp.json) | Project-scoped REA MCP server, pinned to `rea-agents@6.10.1`. |

## Status

- **2026-11-23:** groundwork laid. REA 6.10.1 is installed and its MCP server verified (263 tools, including Android package, IL2CPP metadata and asset-catalog inspectors). No analysis engine (JADX, Ghidra) is installed yet, and the APK has not been obtained (APKMirror blocks automated downloads).
- **2026-11-23 (later):** the 1.0.60 bundle (artifact A-1, 2.1 GB `.apkm`) is sourced from its public APKMirror page and verified by hash with `scripts/fetch_apk.sh`. The repo never hosts or links a copy of the game.
- **Analysis starts no earlier than Thursday 2026-11-26, 06:00 Asia/Manila (2026-11-25 22:00 UTC)**, when the owner's weekly usage limits reset. Until then, nothing decompiles the APK.

## Scope and rules

In scope:

- How the 22-number share code maps to internal settings.
- The colour maths: colour space, tone mapping, tint, saturation, brightness, the shadows/midtones/highlights ranges, and LUT baking if there is one.
- Where in the rendering pipeline the grade runs (post-process pass, shader, LUT texture) and how the Customize Color screens display values.

Out of scope, and not accepted here:

- Cheats, ESP, aim assistance, wallhacks, or anything that gives a gameplay advantage.
- Bypassing, studying or disabling anti-cheat, integrity checks, encryption keys or DRM.
- Patching, repackaging, injecting into, or running modified builds of the game, and using anything here online.
- Account, server, network-protocol or monetisation (store, currency, gacha) research.
- Publishing the game's binaries, assets, shaders or decompiled source anywhere public. Findings are written up as behaviour and maths, with short excerpts only where a claim needs one.

## Game files (private repo only)

This repository is **private**. So that sandboxed agents (Arena and others) can work without file-host access, it carries A-1's two code splits, `base.apk` and `split_config.arm64_v8a.apk`, as chunks under `apk/A-1/`. Rebuild and verify them with `scripts/assemble_apk.sh`. **The repo must not be made public while `apk/` exists**; to publish the research, remove `apk/` and purge it from history first. Nothing else from the game is committed, and no copy is hosted anywhere else.

## Contributing

Humans and agents follow the same rules: read [AGENTS.md](AGENTS.md), pick a task from [docs/PROGRESS.md](docs/PROGRESS.md) and claim it in its GitHub issue, and record results in [Evidence.md](Evidence.md) using its entry format. Run `python3 scripts/check_evidence.py` before you push; CI runs the same check.

## Disclaimer

A fan-made research project, for research and educational purposes only. Not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. Call of Duty and Call of Duty: Mobile are trademarks of their respective owners. Nothing here is an official specification: every finding is the contributors' interpretation of observed behaviour and of the publicly downloadable app, and may be wrong. This private repository holds A-1's two code splits for its contributors only (see Game files); no assets or decompiled source are stored.

## Licence

Code is MIT; the written research and contributors' own screenshots are CC BY 4.0. Neither covers the game or its files. Details in [LICENSE](LICENSE).

Made with Claude Code and other LLMs.
