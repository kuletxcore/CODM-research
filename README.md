# CODM Filter Research

Research notes on how Call of Duty: Mobile's **Graphic Style colour filters** work inside the app: how the game stores the filter settings, how it turns them into a colour grade, and how that grade is applied to the frame you see.

This is the companion to [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) ([live site](https://codm.kuletxcore.workers.dev)), the fan-made share-code generator. Filter Lab's preview was fitted to before/after screenshots. This repo confirms, corrects or replaces that fitted model with evidence from the shipped app, using [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) as the analysis bridge for AI agents.

> **Scope:** read-only research into one feature: the colour filter. This is not a game-hacking, cheat, modding or anti-cheat project. Game binaries and asset packs have been removed from this public repository. See [Scope and rules](#scope-and-rules).

## Where things are

| File | What it holds |
| --- | --- |
| [Evidence.md](Evidence.md) | **The evidence log.** Every concrete finding, with its source, method and confidence level. If it isn't here, it isn't a finding. |
| [docs/PROGRESS.md](docs/PROGRESS.md) | Research questions, task board and who is working on what. Start here to contribute. |
| [docs/FILTERLAB_MODEL.md](docs/FILTERLAB_MODEL.md) | Filter Lab's model pinned at one commit: every fitted constant, the H-1 to H-8 confirm/refute worksheet, and where the fit is weakest. The baseline for T-9. |
| [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) | End-to-end plain-language write-up: share code → panel → BCGS keys → Uber shader → ACES output, with an Apex (Cranked) worked example and static-sRGB replication notes (E-0044 to E-0054). |
| [docs/ARENA_FINDINGS.md](docs/ARENA_FINDINGS.md) | Index of every Arena branch and PR: task, final E-IDs, one-line findings with levels, what was superseded, and state today. |
| [docs/IMPORT_FLOW.md](docs/IMPORT_FLOW.md) | How to apply a Filter Lab share code in game (owner- and site-provided context, E-0037 to E-0041): the site's seven steps, confirmed by the owner. Recordings and screenshots are not in the repo. |
| [docs/PREPWORK.md](docs/PREPWORK.md) | What the analysis environment needs, and what was verified on 2026-11-23. |
| [docs/DECOMPILATION_PLAN.md](docs/DECOMPILATION_PLAN.md) | The runbook for the first analysis pass on the 1.0.60 APK. |
| [docs/sources/videos.md](docs/sources/videos.md) | Notes from the two REA videos that started this project. |
| [docs/AGENT_PROMPT.md](docs/AGENT_PROMPT.md) | A copy-paste prompt that onboards any coding agent. |
| [SECURITY.md](SECURITY.md) | How to report a leak, and security review guidelines for every PR. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Practical contributor guide: setup, claiming a task, evidence format, in-game media, and the PR flow. [AGENTS.md](AGENTS.md) remains binding. |
| [AGENTS.md](AGENTS.md) | Instructions for any AI agent (Claude Code, Codex, Gemini, Cursor, Copilot, Aider, …), including the hard rules and critical tool exceptions. |
| [.mcp.json](.mcp.json) | Project-scoped REA MCP server, pinned to `rea-agents@6.10.1`. |

## Status

The research is substantially complete. The colour grade path (BCGS keys, zone weights, ACES tonemap, gamma) has been recovered at L3 from the shipped binaries and validated against owner footage and the Filter Lab model. See [docs/PROGRESS.md](docs/PROGRESS.md) and [Evidence.md](Evidence.md) for the full task board and findings. Remaining items are primarily owner footage for specific edge cases or generator-side decisions.

## Getting started

```bash
git clone https://github.com/kuletxcore/CODM-research && cd CODM-research
python3 scripts/check_evidence.py  # run before every push; CI runs it too
```

Then read, in order: [AGENTS.md](AGENTS.md) (hard rules are binding), [docs/PROGRESS.md](docs/PROGRESS.md), [Evidence.md](Evidence.md), [docs/DECOMPILATION_PLAN.md](docs/DECOMPILATION_PLAN.md) and [docs/FILTERLAB_MODEL.md](docs/FILTERLAB_MODEL.md).

## Scope and rules

In scope:

- How the 22-number share code maps to internal settings.
- The colour maths: colour space, tone mapping, tint, saturation, brightness, the shadows/midtones/highlights ranges, and LUT baking if there is one.
- Where in the rendering pipeline the grade runs (post-process pass, shader, LUT texture) and how the Customize Color screens display values.

Out of scope, and not accepted here:

- Cheats, ESP, aim assistance, wallhacks, or anything that gives a gameplay advantage.
- Bypassing, studying or disabling anti-cheat, integrity checks, encryption keys or DRM. The one exception is rule 1's last-resort clause in [AGENTS.md](AGENTS.md): encryption may be broken only as a last resort when it is blocking the required colour-filter files and values, and only for those.
- Patching, repackaging, injecting into, or running modified builds of the game, and using anything here online.
- Account, server, network-protocol or monetisation (store, currency, gacha) research.
- Publishing the game's binaries, assets, shaders or decompiled source. Findings are written up as behaviour and maths, with short excerpts only where a claim needs one. All game files have been purged from this repository.

## Disclaimer

A fan-made research project, for research and educational purposes only. Not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. Call of Duty and Call of Duty: Mobile are trademarks of their respective owners. Nothing here is an official specification: every finding is the contributors' interpretation of observed behaviour and of the publicly downloadable app, and may be wrong. No game binaries or asset packs are present in this public repository.

## Licence

Code is MIT; the written research and contributors' own screenshots are CC BY 4.0. Neither covers the game or its files. Details in [LICENSE](LICENSE).

Made with Claude Code, Grok Bot and other agents.
