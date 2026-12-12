# CODM Filter Research

Research notes on how Call of Duty: Mobile's **Graphic Style colour filters** work inside the app: how the game stores the filter settings, how it turns them into a colour grade, and how that grade is applied to the frame you see.

This is the companion to [CODM Filter Lab](https://github.com/kuletxcore/CODM-share-code-generator) ([live site](https://codm.kuletxcore.workers.dev)), the fan-made share-code generator. Filter Lab's preview was fitted to before/after screenshots. This repo confirms, corrects or replaces that fitted model with evidence from the shipped app, using [REA (Reverse Engineer Anything)](https://github.com/morluto/rea) as the analysis bridge for AI agents.

> **Scope:** read-only research into one feature: the colour filter. This is not a game-hacking, cheat, modding or anti-cheat project. Game binaries and asset packs have been removed from this public repository. See [Scope and rules](#scope-and-rules).

## Where things are

| File | What it holds |
| --- | --- |
| [Evidence.md](Evidence.md) | **The evidence log.** Every concrete finding, with its source, method and confidence level. If it isn't here, it isn't a finding. |
| [docs/PROGRESS.md](docs/PROGRESS.md) | Research questions, task board and who is working on what. Start here to contribute. |
| [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) | End-to-end plain-language write-up of the colour grade path. |
| [docs/wiki/](docs/wiki/) | Prepared pages for the GitHub Wiki (Home, How-It-Works, Share-Code-Format). Copy these after creating the first wiki page. |
| [docs/FILTERLAB_MODEL.md](docs/FILTERLAB_MODEL.md) | Filter Lab's model pinned at one commit. |
| [docs/ARENA_FINDINGS.md](docs/ARENA_FINDINGS.md) | Index of Arena findings. |
| [docs/IMPORT_FLOW.md](docs/IMPORT_FLOW.md) | How to apply a share code in game. |
| [AGENTS.md](AGENTS.md) | Instructions for AI agents. |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contributor guide. |

## Status

The research is substantially complete. The colour grade path has been recovered at L3. See [docs/PROGRESS.md](docs/PROGRESS.md) and [Evidence.md](Evidence.md). Game files have been purged.

## Getting started

```bash
git clone https://github.com/kuletxcore/CODM-research && cd CODM-research
python3 scripts/check_evidence.py
```

Read [AGENTS.md](AGENTS.md), [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md), and [Evidence.md](Evidence.md).

## Scope and rules

In scope: share-code mapping, colour maths, rendering path, Customize Color UI.

Out of scope: cheats, anti-cheat, patching, network/account/store research, publishing game binaries.

## Disclaimer

Fan-made research for educational purposes only. Not affiliated with Activision, TiMi, or Tencent. No game binaries are present.

## Licence

Code MIT; research notes and screenshots CC BY 4.0. See [LICENSE](LICENSE).

Made with Claude Code, Grok Bot and other agents.