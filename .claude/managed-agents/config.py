"""Shared settings and created-resource IDs. Keys come from the environment, never from this repo (AGENTS.md rule 5)."""
import json
import os
from pathlib import Path

import anthropic

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STATE = HERE / ".state.json"  # git-ignored: IDs of resources this setup created
HANDLE = os.environ.get("CODM_AGENT_HANDLE", "codm-claude")  # prefix on every resource name
COMMANDER_MODEL = os.environ.get("CODM_COMMANDER_MODEL", "claude-opus-5-5")
INVESTIGATOR_MODEL = os.environ.get("CODM_INVESTIGATOR_MODEL", "claude-haiku-5-5")
SYSTEM_PROMPT = (HERE / "system-prompt.md").read_text(encoding="utf-8")
SKILLS = REPO / ".claude" / "skills"
BRANCH = "claude/compassionate-lamport-voqpq1"
REPO_URL = "https://github.com/kuletxcore/CODM-research"
READ_ONLY_MEMORY = ["Evidence.md", "docs/PROGRESS.md", "AGENTS.md"]
SESSION_BUDGET_USD = os.environ.get("CODM_SESSION_BUDGET_USD", "20")

# Web tools stay off: the research needs repo, footage and binary only.
AGENT_TOOLSET = {
    "type": "agent_toolset_20260401",
    "default_config": {"enabled": True, "permission_policy": {"type": "auto"}},
    "configs": [{"name": "web_fetch", "enabled": False}, {"name": "web_search", "enabled": False}],
}


def client():
    return anthropic.Anthropic()


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(**kv):
    state = load_state() | kv
    STATE.write_text(json.dumps(state, indent=2))
    return state


def name(suffix):
    return f"{HANDLE}-{suffix}"
