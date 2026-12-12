"""Part 1: environment, skills, one research agent with local custom tools, and a session event loop.

  python3 part1_agent.py setup --env cloud        # or --env self_hosted for binary work (run worker.py on your machine)
  python3 part1_agent.py run "T-n: <one narrow question>"
"""
import argparse
import json
import os
import sys

from config import (AGENT_TOOLSET, BRANCH, COMMANDER_MODEL, REPO_URL, SESSION_BUDGET_USD, SKILLS, SYSTEM_PROMPT,
                    client, load_state, name, save_state)
from tools import TOOL_DEFS, dispatch

SKILL_NAMES = ["research-task", "owner-clip-analysis", "evidence-entry", "arena-port"]


def create_environment(c, kind):
    if kind == "self_hosted":
        # Game files stay on the worker; the networking block does not apply.
        config = {"type": "self_hosted"}
    else:
        config = {"type": "cloud",
                  "networking": {"type": "limited", "allow_package_managers": True, "allow_mcp_servers": False}}
    env = c.beta.environments.create(name=name(f"env-{kind}"), config=config)
    save_state(**{f"env_{kind}": env.id})
    return env.id


def upload_skills(c):
    refs = []
    for skill in SKILL_NAMES:
        root = SKILLS / skill
        files = [(f"{skill}/{p.relative_to(root)}", p.read_bytes()) for p in sorted(root.rglob("*")) if p.is_file()]
        created = c.skills.create(files=files, display_name=name(skill))
        refs.append({"type": "custom", "skill_id": created.id, "version": "latest"})
    save_state(skills=refs)
    return refs


def create_agent(c, skills):
    agent = c.beta.agents.create(
        name=name("research"),
        model=COMMANDER_MODEL,
        system=SYSTEM_PROMPT,
        tools=[AGENT_TOOLSET, *TOOL_DEFS],
        skills=skills,
    )
    save_state(agent=agent.id)
    return agent.id


def approve(event):
    # Unattended runs deny every paused call; at a terminal, ask the owner.
    if not sys.stdin.isatty():
        return False
    return input(f"\nAllow {event.name} {json.dumps(event.input)[:300]}? [y/N] ").strip().lower() == "y"


def drive(c, session_id, kickoff):
    """Stream-first event loop: answer custom tools locally and paused calls by approve()."""
    with c.beta.sessions.events.stream(session_id=session_id) as stream:
        c.beta.sessions.events.send(session_id=session_id, events=[kickoff])
        for event in stream:
            if event.type == "agent.message":
                for block in event.content:
                    if block.type == "text":
                        print(block.text, end="", flush=True)
            elif event.type == "agent.custom_tool_use":
                result = dispatch(event.name, event.input)
                c.beta.sessions.events.send(session_id=session_id, events=[{
                    "type": "user.custom_tool_result",
                    "custom_tool_use_id": event.id,
                    "content": [{"type": "text", "text": json.dumps(result)}],
                }])
            elif event.type in ("agent.tool_use", "agent.mcp_tool_use") and event.evaluated_permission == "ask":
                c.beta.sessions.events.send(session_id=session_id, events=[{
                    "type": "user.tool_confirmation",
                    "tool_use_id": event.id,
                    "result": "allow" if approve(event) else "deny",
                }])
            elif event.type == "session.error":
                print(f"\n[session.error] {event}", file=sys.stderr)
            elif event.type == "session.status_idle" and event.stop_reason.type != "requires_action":
                return
            elif event.type == "session.status_terminated":
                return


def start_session(c, agent_id, env_kind, title, memory=()):
    state = load_state()
    resources = list(memory)
    if env_kind == "cloud":
        # Clones the whole branch, apk/ and video chunks included: allowed only by AGENTS.md's
        # "Managed Agents cloud sandbox" exception (Claude branch only). Delete sessions with cleanup.py after a run.
        resources.append({"type": "github_repository", "url": REPO_URL, "mount_path": "/workspace/CODM-research",
                          "authorization_token": os.environ["GITHUB_TOKEN"],
                          "checkout": {"type": "branch", "name": BRANCH}})
    session = c.beta.sessions.create(
        agent=agent_id, environment_id=state[f"env_{env_kind}"], title=name(title), resources=resources,
        budget={"type": "limit", "max_list_cost": {"amount": SESSION_BUDGET_USD, "currency": "USD"}},
    )
    print(f"session {session.id}: https://platform.claude.com/workspaces/default/sessions/{session.id}")
    return session.id


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--env", choices=["cloud", "self_hosted"], default="cloud")
    r = sub.add_parser("run")
    r.add_argument("task")
    r.add_argument("--env", choices=["cloud", "self_hosted"], default="cloud")
    a = ap.parse_args()
    c = client()
    if a.cmd == "setup":
        create_environment(c, a.env)
        state = load_state()
        create_agent(c, state.get("skills") or upload_skills(c))
        print(json.dumps(load_state(), indent=2))
    else:
        sid = start_session(c, load_state()["agent"], a.env, a.task[:80])
        drive(c, sid, {"type": "user.message", "content": [{"type": "text", "text": a.task}]})


if __name__ == "__main__":
    main()
