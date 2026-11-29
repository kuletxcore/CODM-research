"""Shared settings. Keys come from the environment, never from this repo (AGENTS.md rule 5)."""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HANDLE = os.environ.get("CODM_AGENT_HANDLE", "codm-claude")  # namespaces every resource this setup creates
COMMANDER_MODEL = os.environ.get("CODM_COMMANDER_MODEL", "claude-opus-5-5")
INVESTIGATOR_MODEL = os.environ.get("CODM_INVESTIGATOR_MODEL", "claude-haiku-5-5")
BETA = "managed-agents-2026-04-01"
SYSTEM_PROMPT = (Path(__file__).parent / "system-prompt.md").read_text(encoding="utf-8")
SKILLS = REPO / ".claude" / "skills"
READ_ONLY_MEMORY = [REPO / "Evidence.md", REPO / "docs" / "PROGRESS.md", REPO / "AGENTS.md"]
