#!/usr/bin/env python3
"""Check Evidence.md entries and keep game files and secrets out of the repo.

No dependencies; run from anywhere: python3 scripts/check_evidence.py
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "Evidence.md"

REQUIRED = ["Date", "Contributor", "Level", "Status", "Question", "Artifact", "Method", "Observation"]
LEVELS = {"L0", "L1", "L2", "L3", "L4"}
STATUS = re.compile(r"^(open|supported|(superseded|refuted) by E-\d{4})$")
MAX_EXCERPT_LINES = 15

# Mirrors .gitignore; this catches files force-added past it.
BANNED_SUFFIXES = (".apk", ".apkm", ".apks", ".xapk", ".obb", ".dex", ".so", ".unity3d", ".bundle", ".assets", ".ress")
BANNED_NAMES = re.compile(r"(^|/)(global-metadata\.dat|\.env(\..*)?|[^/]*cookies[^/]*\.(txt|json))$", re.I)


def entries(text):
    """Yield (id, title, body) for each '### E-NNNN: title' section under '## Entries'."""
    _, _, tail = text.partition("\n## Entries")
    parts = re.split(r"^### (E-\d{4}):[ \t]*(.*)$", tail, flags=re.M)
    for i in range(1, len(parts), 3):
        yield parts[i], parts[i + 1].strip(), parts[i + 2]


def fields(body):
    out = {}
    for m in re.finditer(r"^- \*\*([^*]+)\*\*:[ \t]*(.*)$", body, flags=re.M):
        out[m.group(1).strip()] = m.group(2).strip()
    return out


def check_evidence(errors):
    text = EVIDENCE.read_text(encoding="utf-8")
    seen = set()
    found = list(entries(text))
    if not found:
        errors.append("Evidence.md: no entries found under '## Entries'")
    for eid, title, body in found:
        where = f"Evidence.md {eid}"
        if eid in seen:
            errors.append(f"{where}: duplicate ID")
        seen.add(eid)
        if not title:
            errors.append(f"{where}: missing one-line claim after the ID")
        f = fields(body)
        for name in REQUIRED:
            if not f.get(name):
                errors.append(f"{where}: missing required field '{name}'")
        if f.get("Date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["Date"]):
            errors.append(f"{where}: Date must be YYYY-MM-DD")
        if f.get("Level") and f["Level"] not in LEVELS:
            errors.append(f"{where}: Level must be one of L0-L4, got '{f['Level']}'")
        if f.get("Status") and not STATUS.match(f["Status"]):
            errors.append(f"{where}: Status must be open, supported, or 'superseded/refuted by E-NNNN'")
        if f.get("Level") in {"L2", "L3", "L4"} and f.get("Artifact", "").startswith("n/a") and "tooling" not in f.get("Artifact", ""):
            errors.append(f"{where}: {f['Level']} needs a real artifact (file, version, SHA-256)")
        for block in re.findall(r"```.*?\n(.*?)```", body, flags=re.S):
            if block.count("\n") > MAX_EXCERPT_LINES:
                errors.append(f"{where}: excerpt longer than {MAX_EXCERPT_LINES} lines")
    for ref in set(re.findall(r"(?:superseded|refuted) by (E-\d{4})", text)):
        if ref not in seen:
            errors.append(f"Evidence.md: status points to unknown entry {ref}")


def check_tree(errors):
    try:
        files = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True
        ).stdout.decode().split("\0")
    except (OSError, subprocess.CalledProcessError):
        return
    for path in filter(None, files):
        low = path.lower()
        if low.endswith(BANNED_SUFFIXES) or BANNED_NAMES.search(low):
            errors.append(f"{path}: game files and secrets must not be committed (AGENTS.md rule 2/5)")
        elif path.startswith("workspace/") and path != "workspace/README.md":
            errors.append(f"{path}: workspace/ is for local files only")


def main():
    errors = []
    check_evidence(errors)
    check_tree(errors)
    for e in errors:
        print(f"error: {e}")
    if errors:
        return 1
    print("Evidence.md and tracked files look fine.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
