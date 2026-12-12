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


# Rule 2: game files and anything derived from them never leave this machine. Only tracked text outside these
# paths is readable from a session; workspace/ (git-ignored) is where game files live, for the self-hosted worker.
BLOCKED_PREFIXES = ("apk/", "workspace/", "evidence/media/", ".claude/managed-agents/.state.json")
BLOCKED_SUFFIXES = (".apk", ".so", ".dat", ".pak", ".bundle", ".mkv", ".mp4", ".png", ".jpg", ".jpeg", ".env")
MAX_BYTES = 200_000


def _tracked():
    p = subprocess.run(["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True)
    return [f for f in p.stdout.decode().split("\0")
            if f and not f.startswith(BLOCKED_PREFIXES) and not f.lower().endswith(BLOCKED_SUFFIXES)]


def list_repo_files(prefix=""):
    files = [f for f in _tracked() if f.startswith(prefix)]
    return {"ok": True, "files": files[:500], "truncated": len(files) > 500}


def read_repo_file(path):
    if path not in set(_tracked()):
        return {"ok": False, "output": f"{path}: not a readable text file (rule 2 keeps game files and media local)"}
    data = (REPO / path).read_bytes()
    if b"\0" in data[:8192]:
        return {"ok": False, "output": f"{path}: binary file"}
    return {"ok": True, "path": path, "truncated": len(data) > MAX_BYTES,
            "content": data[:MAX_BYTES].decode("utf-8", "replace")}


def next_entry_id():
    ids = map(int, re.findall(r"^#{2,3}\s+E-(\d{4})\b", (REPO / "Evidence.md").read_text(encoding="utf-8"), re.M))
    return {"next": f"E-{max(ids) + 1:04d}"}


TOOLS = {
    "list_repo_files": (list_repo_files, "List readable tracked text files in the owner's checkout of the Claude branch, by path prefix. Game files, apk/ chunks, workspace/ and media are never listed."),
    "read_repo_file": (read_repo_file, "Read one tracked text file (Evidence.md, docs/, scripts/, AGENTS.md...) from the owner's checkout. Refuses game files and media."),
    "check_evidence": (check_evidence, "Run scripts/check_evidence.py on the owner's checkout. Call before every commit."),
    "check_ids": (check_ids, "Fail on duplicate Evidence.md IDs or references to missing entries. Call before every commit."),
    "next_entry_id": (next_entry_id, "Return the next free Evidence.md entry ID from the owner's checkout. Commander only."),
}

_ARGS = {"list_repo_files": {"prefix": {"type": "string", "description": "Path prefix, e.g. docs/ or scripts/"}},
         "read_repo_file": {"path": {"type": "string", "description": "Repo-relative path"}}}
TOOL_DEFS = [
    {"type": "custom", "name": n, "description": d,
     "input_schema": {"type": "object", "properties": _ARGS.get(n, {}),
                      "required": ["path"] if n == "read_repo_file" else [], "additionalProperties": False}}
    for n, (_, d) in TOOLS.items()
]


def dispatch(name, args):
    if name not in TOOLS:
        return {"ok": False, "output": f"unknown tool {name}"}
    try:
        return TOOLS[name][0](**(args or {}))
    except Exception as e:  # tool failures go back to the model, not up the stack
        return {"ok": False, "output": f"{type(e).__name__}: {e}"}


if __name__ == "__main__":
    for n in TOOLS:
        print(n, json.dumps(dispatch(n, {}))[:200])
