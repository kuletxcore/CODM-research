# Managed Agents setup (Claude branch only)

How this branch's research workflow maps onto [Claude Managed Agents](https://platform.claude.com/docs/en/managed-agents/overview). It is kept only on `claude/compassionate-lamport-voqpq1`: the `arena-slim-sync` skill leaves `.claude/managed-agents/` and `.claude/skills/` out of `arena-slim`, and nothing here changes AGENTS.md, `scripts/` or CI.

Nothing here holds keys or game files. API keys never go in this repo (AGENTS.md rule 5).

## Resources

| Managed Agents resource | This repo |
| --- | --- |
| Agent: system prompt | [system-prompt.md](system-prompt.md) |
| Agent: skills | `.claude/skills/`: `research-task`, `owner-clip-analysis`, `evidence-entry`, `arena-port`, `arena-slim-sync` |
| Memory store, read-only | `Evidence.md`, `docs/PROGRESS.md`, `AGENTS.md` (text only; Evidence.md excerpts stay within 15 lines) |
| Memory store, read-write | the agent's notebook: drafts and open questions, never game bytes |
| Output | Evidence.md entries, `scripts/` reproducers, a draft PR or a push to this branch |
| Commander and investigators | one commander reads PROGRESS.md and the open issues and gives each investigator one claimed task; only the commander allocates entry IDs and commits |

## Environment choice

| Work | Environment | Why |
| --- | --- | --- |
| Binary, metadata, asset packs (`research-task`) | Self-hosted sandbox on the owner's machine | Game files stay on the worker. Only tool inputs and outputs reach Anthropic, kept within rule 2's 15-line excerpt limit. The repo-clone resource isn't available there, so stage `workspace/` with `scripts/assemble_apk.sh` first. |
| Evidence.md, docs, scripts, Arena ports | Cloud environment, no repository mount | Reads tracked text through the local `read_repo_file` tool. Sandbox state is stored by Anthropic until deleted, and Managed Agents isn't eligible for zero data retention. |

Rule 2 stays intact: game files live only in the git-ignored `workspace/` on the owner's machine. Cloud sessions never mount the repository, because a `github_repository` resource clones the whole branch, `apk/` chunks included. `read_repo_file` and `list_repo_files` refuse `apk/`, `workspace/`, `evidence/media/`, binaries and media. Footage analysis therefore runs on the self-hosted worker too. Delete sessions when a run ends.

## Scheduling

A scheduled deployment (cron with an IANA time zone, with a per-run budget) can run `arena-port` and `arena-slim-sync` nightly. Requests need the `managed-agents-2026-04-01` beta header. Choose the model per agent; a cheaper model is enough for investigators doing footage reads.

## Files

Laid out in the workshop's four parts. Our own code; every call was checked against the `anthropic` 2.14.0 Python SDK's signatures. None has been run against the API yet.

| File | What it does |
| --- | --- |
| `config.py` | handle, models (Opus commander, Haiku investigators), branch, session budget, toolset with web tools off; IDs saved to the git-ignored `.state.json` |
| `tools.py` | local custom tools: `list_repo_files` and `read_repo_file` (tracked text only, rule-2 guarded), `check_evidence`, `check_ids`, `next_entry_id` |
| `part1_agent.py` | `setup --env cloud\|self_hosted`: environment, uploads four skills, research agent. `run "<task>"`: session with a budget, stream-first event loop answering custom tools locally |
| `part2_commander.py` | `setup`: investigator (no `next_entry_id`) plus commander with a roster of investigator and self, workflows off. `run "<task>"`: commander session with both memory stores |
| `part3_memory.py` | `setup`: read-only reference store seeded from Evidence.md, PROGRESS.md and AGENTS.md, plus a read-write notebook. `refresh`: re-seed after the branch moves |
| `part4_outputs.py` | downloads a session's `/mnt/session/outputs/` files to the git-ignored `outputs/`, then runs both checks |
| `worker.py` | self-hosted worker for binary work: tools run on your machine in this checkout |
| `cleanup.py` | lists, then deletes or archives only resources named with the handle |

## Running it

Needs `pip install anthropic` and an API key in a workspace with a spend limit. Run from your checkout of the Claude branch: the custom tools read it locally.

```bash
python3 part3_memory.py setup
python3 part1_agent.py setup --env cloud
python3 part2_commander.py setup
python3 part2_commander.py run "Pick up the open footage tasks in docs/PROGRESS.md"
python3 part4_outputs.py
```

For binary or footage work, run `scripts/assemble_apk.sh` (game files land in `workspace/`) and `part1_agent.py setup --env self_hosted`, create the environment key in the Console, then start `worker.py` before running sessions with `--env self_hosted`.
