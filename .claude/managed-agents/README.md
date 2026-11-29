# Managed Agents setup (Claude branch only)

How this branch's research workflow maps onto [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview). It is kept only on `claude/compassionate-lamport-voqpq1`: the `arena-slim-sync` skill leaves `.claude/managed-agents/` and `.claude/skills/` out of `arena-slim`, and nothing here changes AGENTS.md, `scripts/` or CI.

Nothing here holds keys or game files. API keys never go in this repo (AGENTS.md rule 5).

## Resources

| Managed Agents resource | This repo |
| --- | --- |
| Agent: system prompt | [system-prompt.md](system-prompt.md) |
| Agent: skills | `.claude/skills/`: `research-task`, `owner-clip-analysis`, `evidence-entry`, `arena-port`, `arena-slim-sync` |
| Memory store, read-only | `Evidence.md`, `docs/PROGRESS.md`, `AGENTS.md` |
| Memory store, read-write | the agent's notebook: drafts and open questions, never game bytes |
| Output | Evidence.md entries, `scripts/` reproducers, a draft PR or a push to this branch |
| Commander and investigators | one commander reads PROGRESS.md and the open issues and gives each investigator one claimed task; only the commander allocates entry IDs and commits |

## Environment choice

| Work | Environment | Why |
| --- | --- | --- |
| Binary, metadata, asset packs (`research-task`) | Self-hosted sandbox on the owner's machine | Game files stay on the worker. Only tool inputs and outputs reach Anthropic, kept within rule 2's 15-line excerpt limit. The repo-clone resource isn't available there, so stage `workspace/` with `scripts/assemble_apk.sh` first. |
| Footage, Evidence.md, Arena ports | Cloud environment, cloning this branch | Owner footage and text only. Sandbox state is stored by Anthropic until deleted, and Managed Agents isn't eligible for zero data retention. |

Before any game-derived file goes into a cloud sandbox, the owner approves it as a new row in AGENTS.md's tool exceptions. Delete sessions and uploaded files when a run ends.

## Scheduling

A scheduled deployment (cron with an IANA time zone, with a per-run budget) can run `arena-port` and `arena-slim-sync` nightly. Requests need the `managed-agents-2026-04-01` beta header. Choose the model per agent; a cheaper model is enough for investigators doing footage reads.

## Files

Laid out in the workshop's four parts. Our own code; the Managed Agents calls are stubs to fill in on Thursday.

| File | Part |
| --- | --- |
| `config.py` | handle, models, beta header, prompt, memory paths; keys only from the environment |
| `tools.py` | working local custom tools: `check_evidence`, `check_ids`, `next_entry_id` (`python3 tools.py` runs all three) |
| `part1_agent.py` | environment, research agent, skill, custom tools, session event loop |
| `part2_commander.py` | commander and investigators; only the commander allocates IDs and commits |
| `part3_memory.py` | read-only and read-write memory stores |
| `part4_outputs.py` | fetch draft entries, check them locally, commit |
| `cleanup.py` | delete only resources named with the handle |
