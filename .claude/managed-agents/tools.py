"""Custom tools that run on the owner's machine, so game files never leave it. Only results go back to the model."""
import json
import re
import subprocess
import sys

from config import REPO


def _run(*cmd):
    p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True)
    return {"ok": p.returncode == 0, "output": (p.stdout + p.stderr)[-4000:]}


def check_evidence():
    return _run(sys.executable, "scripts/check_evidence.py")


def check_ids():
    return _run(sys.executable, ".claude/skills/evidence-entry/check_ids.py")


def next_entry_id():
    ids = map(int, re.findall(r"^#{2,3}\s+E-(\d{4})\b", (REPO / "Evidence.md").read_text(encoding="utf-8"), re.M))
    return {"next": f"E-{max(ids) + 1:04d}"}


TOOLS = {
    "check_evidence": (check_evidence, "Run scripts/check_evidence.py on the working tree."),
    "check_ids": (check_ids, "Fail on duplicate Evidence.md IDs or references to missing entries."),
    "next_entry_id": (next_entry_id, "Return the next free Evidence.md entry ID. Commander only."),
}


def dispatch(name, args):
    if name not in TOOLS:
        return {"ok": False, "output": f"unknown tool {name}"}
    return TOOLS[name][0](**(args or {}))


if __name__ == "__main__":
    for n in TOOLS:
        print(n, json.dumps(dispatch(n, {}))[:200])
