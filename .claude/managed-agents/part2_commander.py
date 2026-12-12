"""Part 2: a commander that hands one claimed task to each investigator thread.

Only the commander has next_entry_id and commits, so parallel investigators never collide on IDs.

  python3 part2_commander.py setup
  python3 part2_commander.py run "Pick up the open footage tasks in docs/PROGRESS.md"
"""
import argparse
import json

from config import AGENT_TOOLSET, COMMANDER_MODEL, INVESTIGATOR_MODEL, SYSTEM_PROMPT, client, load_state, name, save_state
from part1_agent import drive, start_session, upload_skills
from part3_memory import memory_resources
from tools import TOOL_DEFS

INVESTIGATOR_SYSTEM = SYSTEM_PROMPT + """

You are an investigator. You get one task from the commander. Do it, write draft Evidence.md entries without IDs
(use E-NEW-1, E-NEW-2, ...) to /mnt/session/outputs/, and report back what you found and at what level.
Never commit, push or allocate entry IDs."""

COMMANDER_SYSTEM = SYSTEM_PROMPT + """

You are the commander. Read docs/PROGRESS.md and the open T-n issues, skip claimed ones, and give each investigator
one narrow task with the paths, the scope rule and the report format it needs. Keep scope checks, entry IDs
(next_entry_id), check_evidence, check_ids and the commit for yourself. Do not delegate a task smaller than one
footage clip or one method."""


def setup(c):
    state = load_state()
    skills = state.get("skills") or upload_skills(c)
    investigator_tools = [AGENT_TOOLSET, *[t for t in TOOL_DEFS if t["name"] != "next_entry_id"]]
    investigator = c.beta.agents.create(
        name=name("investigator"),
        description="Reads one owner clip or one method and drafts Evidence.md entries. Give it one claimed task.",
        model=INVESTIGATOR_MODEL, system=INVESTIGATOR_SYSTEM, tools=investigator_tools, skills=skills,
    )
    commander = c.beta.agents.create(
        name=name("commander"), model=COMMANDER_MODEL, system=COMMANDER_SYSTEM,
        tools=[AGENT_TOOLSET, *TOOL_DEFS], skills=skills,
        multiagent={
            "type": "multiagent_20261001",
            "subagents": {"type": "enabled", "predefined_agents": [investigator.id, {"type": "self"}],
                          "inline_agents": {"type": "disabled"}},
            # One task per investigator; no fan-out over hundreds of items, so workflow runs stay off.
            "workflows": {"type": "disabled"},
        },
    )
    return save_state(investigator=investigator.id, commander=commander.id)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("setup")
    r = sub.add_parser("run")
    r.add_argument("task")
    r.add_argument("--env", choices=["cloud", "self_hosted"], default="cloud")
    a = ap.parse_args()
    c = client()
    if a.cmd == "setup":
        print(json.dumps(setup(c), indent=2))
    else:
        sid = start_session(c, load_state()["commander"], a.env, a.task[:80], memory=memory_resources())
        drive(c, sid, {"type": "user.message", "content": [{"type": "text", "text": a.task}]})
        save_state(last_session=sid)


if __name__ == "__main__":
    main()
