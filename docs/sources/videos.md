# Source notes: the two REA videos

Notes from the two videos that started this project, taken from their English auto-captions with `yt-dlp` on 2026-11-23. The full transcripts are not stored here; these are summaries with short quotes. They describe REA and a working method. Neither video is evidence about CODM.

## 1. "AI GAME HACKING" by cazz (2026-11-14, 9 min)

<https://youtu.be/VwtL2C6Ihoo>

The creator builds a cheat for another game with an AI agent and REA. **The cheat-building, and the advice on wording prompts so commercial models don't refuse, are out of scope here and not followed.** What carries over:

- REA is an MCP server that gives an agent 200+ reverse-engineering tools and drives native engines (IDA Pro, Ghidra, Kuna, Hopper). Setup is `npx rea-agents@latest setup`: choose agents, review the changes, approve. Ghidra is the free engine to start with.
- Begin with an overview pass ("identify its architecture, important modules, interesting functions, and available symbols … explain what we should investigate next"), then narrow to one system.
- Have the agent keep investigation notes, recording addresses, names and structures, and "keep track of which conclusions have actually been verified". This repo's [Evidence.md](../../Evidence.md) and its L0–L4 levels follow that advice.
- AI analysis "isn't necessarily accurate by default": models misread pseudocode and invent relationships, so "forcing the agent to prove its hypotheses from underlying evidence is of the utmost importance."

## 2. "How to Reverse Engineer ANYTHING (Full Guide)" by CyberFlow (2026-11-15, 10 min)

<https://youtu.be/DiEJJLDwgf4>

An overview of REA and the projects attributed to it. Points that carry over:

- REA "doesn't decompile anything itself". It hands the agent tools that drive Ghidra, IDA, Hopper and its own analysers, including for Android apps and game files. Every answer should say where it was found and what is still unknown.
- Get REA only from the official sources: the `morluto/rea` repo, the `rea-agents` npm package, or rea.tools. Fake repos hand out zips.
- Independent tests were mixed. REA did best on "one narrow question about a known part of a program", not as a "just go hack it button". Hence the narrow questions in [docs/PROGRESS.md](../PROGRESS.md).
- The projects that held up were the ones checked against the original: function-by-function byte matches, or comparison with real source. This repo's equivalent is checking code-level findings against Filter Lab's in-game calibration screenshots (level L4).
- Rules quoted from REA's own notes: it is not a sandbox; whatever it finds goes to the AI model in use, so don't feed it private data; IDA, Hopper and JEB need real licences; "studying how a feature works is very different from cloning a product and selling it."
