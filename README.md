# CODM Filter Research

Research notes on how Call of Duty: Mobile's **Graphic Style colour filters** work inside the app: how the game stores the filter settings, how it turns them into a colour grade, and how that grade is applied to the frame you see.

This is the companion to [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) ([live site](https://codm.kuletxcore.workers.dev)), the fan-made share-code generator. Filter Lab's preview was fitted to before/after screenshots. This repo tries to confirm, correct or replace that fitted model with evidence from the shipped app, using [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) as the analysis bridge for AI agents.

> **Scope:** read-only research into one feature: the colour filter. This is not a game-hacking, cheat, modding or anti-cheat project. The repository is **private**. See [Scope and rules](#scope-and-rules).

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
| [docs/RUNTIME_CHECKLIST.md](docs/RUNTIME_CHECKLIST.md) | The device-only checks left after the code reads: surface format, live exposure, import tests, and what a T-34 calibration pair must contain. |
| [docs/sources/videos.md](docs/sources/videos.md) | Notes from the two REA videos that started this project. |
| [docs/AGENT_PROMPT.md](docs/AGENT_PROMPT.md) | A copy-paste prompt that onboards any coding agent. |
| [SECURITY.md](SECURITY.md) | How to report a leak, and security review guidelines for every PR. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Practical contributor guide: setup, claiming a task, evidence format, in-game media, and the PR flow. [AGENTS.md](AGENTS.md) remains binding. |
| [AGENTS.md](AGENTS.md) | Instructions for any AI agent (Claude Code, Codex, Gemini, Cursor, Copilot, Aider, …), including the hard rules and critical tool exceptions. |
| [.mcp.json](.mcp.json) | Project-scoped REA MCP server, pinned to `rea-agents@6.10.1`. |

## Status (2026-11-23)

Groundwork is in place: REA 6.10.1 is installed, the global 1.0.60 build (artifact A-1) is assembled from the private `apk/A-1/` chunks with `scripts/assemble_apk.sh`, and analysis has started. Findings now span **L0** (external/site claims), **L1** (owner recordings and exported codes), **L2** (file layout and names) and **L3** (colour-key maths on the BCGS CPU path, E-0044 to E-0048). The grading shader has not been read, so on-screen colour is not at L4, and H-10 (Unity SMH / a baked LUT) stays tentative until that pass. The detailed entries live in [Evidence.md](Evidence.md); the task board is in [docs/PROGRESS.md](docs/PROGRESS.md).

### What Grok Bot found today

**The asset packs.** The Main and Patch1 `.pak` files are long runs of small records with Oodle Leviathan framing. Many Main records carry a plaintext `UnityFS` label, so the packs look like Unity asset bundles split into 16 KiB compressed chunks (E-0010 to E-0013). Arena's draft added that the indexes carry more `QTSF` tags than hashed names, and that `libunity.so` has a Leviathan-specific decoder string (E-0015, E-0016). Its lower record counts came from a regex that skipped length bytes equal to `0x0A`, so the original counts stand (E-0017). The Config pack is a data-table store, not a bundle container, and is probably not where the filter lives.

The owner approved a narrow decompressor exception in [AGENTS.md](AGENTS.md) for `pyooz==0.0.8` (later joined by two cross-check decoders). `pyooz` could not unpack any of the records, even though their Oodle framing is self-consistent, so the packs are recorded as **present but not readable** (E-0014). That also makes E-0010's earlier "no sign of encryption" note less certain. Two further Oodle-compatible decoders are approved and are being tested, in case `ooz` simply doesn't match this Oodle build. If the payloads turn out to be more than plain compression, AGENTS.md (updated in PR #26) allows breaking encryption only as a last resort, and only when it is blocking colour-filter research.

**The Graphic Style UI and the grade.** The metadata names the Graphic Style screen: five built-in styles (Realistic, Black Ops, Modern Warfare, Soft, Warzone), five custom plan slots, a share-code input, and one stored value per mode (MP, BR, DMZ, PvE) (E-0018). The obvious parser names (`ParseShareCodeSegments`, `BuildShareCodeString`) belong to a vehicle settings screen, so the real 22-number parser is still unidentified (E-0019).

The grade itself is a custom type, `BCGSColorGradingSetting`: a master setting plus dark, middle and bright keys, min/max luma ranges, and white balance, fed to a shader through `CalculateShaderUniformData`. Nothing in the names points to a LUT (E-0021). The app also names a Neutral/ACES tone-mapping mode and a `Hidden/PostProcess/SimpleACES` shader, and "Reinhard" appears nowhere (E-0022). That is a lead against Filter Lab's H-3 fit, which undoes a Reinhard-style curve — the game's curve is probably ACES-family — but it is still names only, not maths. The grading shader and any LUT are not in the base APK (E-0023), and with the packs unreadable they are a dead end for shader source until a decoder works.

### What's next

- Finish testing the other approved Oodle-compatible decoders on the same pack records (in flight). If one works, list the bundles for the grading shader or LUT.
- **T-5:** install Ghidra and follow string cross-references in `libunity.so` to the grading and share-code code. That is the remaining route to the actual maths (L3).

### The Thursday gate

The Thursday analysis gate in [AGENTS.md](AGENTS.md) rule 6 — no first decompilation pass before **2026-11-26 06:00 Asia/Manila** (2026-11-25 22:00 UTC) — applies **exclusively to the owner's Claude Code session**. That time is when Claude Code's weekly usage quota resets. It is not a repo-wide freeze, and it does not apply to Grok Bot or any other agent. Those may start analysis at any time, as rule 6 already says.

## Getting started

```bash
git clone --single-branch --branch main --depth 1 https://github.com/kuletxcore/CODM-research && cd CODM-research   # main only, no history: other branches carry several GB of chunks and media
scripts/assemble_apk.sh            # A-1 base.apk + arm64 split -> workspace/apk/splits/, hash-checked
scripts/assemble_apk.sh --packs    # also the Main/Patch1/Config asset packs (~1.6 GB more), for shader/LUT work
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
- Publishing the game's binaries, assets, shaders or decompiled source anywhere public. Findings are written up as behaviour and maths, with short excerpts only where a claim needs one.

## Game files (private repo only)

This repository is **private**. So that sandboxed agents (Arena and others) can work without file-host access, it carries A-1's two code splits, `base.apk` and `split_config.arm64_v8a.apk`, as chunks under `apk/A-1/`. Rebuild and verify them with `scripts/assemble_apk.sh`. Since 2026-11-26 it also carries the Garena 1.6.59 comparison build (A-2) as code-split chunks (base and arm64 split) plus `CHUNKS.sha256` under `apk/A-2/`, rebuilt with `scripts/assemble_apk_a2.sh` (no `--packs`; the Main/Patch1/Config packs are not on this branch). **The repo must not be made public while `apk/` exists**; to publish the research, remove `apk/` and purge it from history first. Nothing else from the game is committed, and no copy is hosted anywhere else. Everything derived from the game (assembled APKs, `.so` files, extracted assets, decompressed packs) stays in `workspace/`, which is git-ignored.

## Contributing

Humans and agents follow the same rules. The practical guide is [CONTRIBUTING.md](CONTRIBUTING.md); the hard rules in [AGENTS.md](AGENTS.md) are binding. Pick a task from [docs/PROGRESS.md](docs/PROGRESS.md) and claim it in its GitHub issue, and record results in [Evidence.md](Evidence.md) using its entry format. Run `python3 scripts/check_evidence.py` before you push; CI runs the same check.

## Disclaimer

A fan-made research project, for research and educational purposes only. Not affiliated with, endorsed by or connected to Activision, TiMi Studio Group or Tencent. Call of Duty and Call of Duty: Mobile are trademarks of their respective owners. Nothing here is an official specification: every finding is the contributors' interpretation of observed behaviour and of the publicly downloadable app, and may be wrong. This private repository holds A-1's two code splits for its contributors only (see Game files); no assets or decompiled source are stored.

## Licence

Code is MIT; the written research and contributors' own screenshots are CC BY 4.0. Neither covers the game or its files. Details in [LICENSE](LICENSE).

Made with Claude Code, Grok Bot and other agents.
