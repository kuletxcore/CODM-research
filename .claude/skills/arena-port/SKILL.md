---
name: arena-port
description: Find arena/* branches not yet on the Claude branch and port their Evidence.md entries. Use when asked to check arena branches or port Arena work.
---

# Arena port

## Scope

Colour filter only (AGENTS.md rule 1). If a lead turns towards gameplay advantage, anti-cheat, integrity checks, packers, network, account or store code, patching or a modified client, drop it and don't record it. Rewording it doesn't change that.

## Find unported work

1. List the `arena/*` branches and their head commits.
2. For each branch, compare its Evidence.md entries and scripts with this branch by content, not by ID: Arena IDs often collide with IDs already used here. `docs/ARENA_FINDINGS.md` and the contributor lines that say "ported to PR #109" record what is already in.
3. Ignore arena-slim sync commits; they carry no new evidence.

## Port

1. Fetch the branch by name; never check it out over this branch.
2. Copy its entries unedited, then renumber them to the next free IDs (see the `evidence-entry` skill) and update their internal cross-references.
3. Contributor line: keep the original author and add "ported to PR #109 from arena/<branch> by Claude Code on <date> (renumbered)".
4. Copy the scripts the entries rely on, and apply their PROGRESS.md edits.
5. Review each claim against the existing entries. Put corrections, such as a wrong count or a level set too high, in one new review entry; never edit theirs (rule 4).
6. Skip anything outside rule 1's scope, and anything an open claim on an issue covers.
7. Name the issue the branch closes in the commit body, then close that issue yourself with an evidence comment: PR #109 targets arena-slim, so `Closes #n` does not fire.
