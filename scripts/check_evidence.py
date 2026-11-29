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
# Only A-1's and A-2's committed splits (README "Game files"); any other name or A-n directory fails.
APK_CHUNK = re.compile(
    r"^(apk/A-1/((base|split_config\.arm64_v8a|split_AssetPack(Main|Patch1|Config))\.apk\.part\d{2}|CHUNKS\.sha256)"
    r"|apk/A-2/((com\.garena\.game\.codm|config\.arm64_v8a|AssetPack(Main|Patch1|Config))\.apk\.part\d{2}|CHUNKS\.sha256))\Z"
)
SHA256 = re.compile(r"\b[0-9a-f]{64}\b", re.I)

# Mirrors .gitignore; this catches files force-added past it.
BANNED_SUFFIXES = (".apk", ".apkm", ".apks", ".xapk", ".obb", ".dex", ".so", ".unity3d", ".bundle", ".assets", ".ress")
BANNED_NAMES = re.compile(r"(^|/)(global-metadata\.dat|\.env(\..*)?|[^/]*cookies[^/]*\.(txt|json))$", re.I)


def entries(text):
    """Yield entries under '## Entries'; the calibration entries use ## instead of ###."""
    _, _, tail = text.partition("\n## Entries")
    parts = re.split(r"^#{2,3} (E-\d{4}):[ \t]*(.*)$", tail, flags=re.M)
    for i in range(1, len(parts), 3):
        yield parts[i], parts[i + 1].strip(), parts[i + 2]


def fields(body):
    out = {}
    # Tolerates a trailing "*" after the bold label ("**Date***:"), as older copies of the template had.
    for m in re.finditer(r"^- \*\*([^*]+)\*\*\**:[ \t]*(.*)$", body, flags=re.M):
        out[m.group(1).strip()] = m.group(2).strip()
    return out


def artifact_register(text):
    """IDs (A-1, A-2, ...) from the first column of the '## Artifact register' table."""
    _, _, tail = text.partition("\n## Artifact register")
    section = tail.split("\n## ", 1)[0]
    return set(re.findall(r"^\|\s*(A-\d+)\s*\|", section, flags=re.M))


def check_artifact(where, level, artifact, register, errors):
    for ref in re.findall(r"\bA-\d+\b", artifact):
        if ref not in register:
            errors.append(f"{where}: Artifact cites {ref}, which is not in the artifact register")
    if level == "L2" and artifact.startswith("n/a") and not artifact.startswith("n/a (tooling)"):
        errors.append(f"{where}: L2 needs a shipped file (A-n or SHA-256), or 'n/a (tooling)' for facts about the tools")
    if level in {"L3", "L4"}:
        cited = any(r in register for r in re.findall(r"\bA-\d+\b", artifact))
        if artifact.startswith("n/a") or not (cited or SHA256.search(artifact)):
            errors.append(f"{where}: {level} must cite an artifact-register ID (A-n) or a SHA-256")


def check_evidence(errors):
    text = EVIDENCE.read_text(encoding="utf-8")
    register = artifact_register(text)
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
        check_artifact(where, f.get("Level"), f.get("Artifact", ""), register, errors)
        for block in re.findall(r"```.*?\n(.*?)```", body, flags=re.S):
            if block.count("\n") > MAX_EXCERPT_LINES:
                errors.append(f"{where}: excerpt longer than {MAX_EXCERPT_LINES} lines")
    for ref in set(re.findall(r"(?:superseded|refuted) by (E-\d{4})", text)):
        if ref not in seen:
            errors.append(f"Evidence.md: status points to unknown entry {ref}")


def apk_path_allowed(path: str) -> bool:
    """True if path is one of the committed A-1 chunk names. Uses fullmatch so a trailing newline cannot sneak through."""
    return bool(APK_CHUNK.fullmatch(path))


def selftest_apk_chunk() -> int:
    ok = {
        "base chunk": apk_path_allowed("apk/A-1/base.apk.part00"),
        "arm64 chunk": apk_path_allowed("apk/A-1/split_config.arm64_v8a.apk.part01"),
        "main pack chunk": apk_path_allowed("apk/A-1/split_AssetPackMain.apk.part02"),
        "hashes file": apk_path_allowed("apk/A-1/CHUNKS.sha256"),
        "rejects trailing newline": not apk_path_allowed("apk/A-1/base.apk.part00\n"),
        "rejects extra suffix": not apk_path_allowed("apk/A-1/base.apk.part00.bak"),
        "A-2 base chunk": apk_path_allowed("apk/A-2/com.garena.game.codm.apk.part00"),
        "A-2 main pack chunk": apk_path_allowed("apk/A-2/AssetPackMain.apk.part10"),
        "A-2 hashes file": apk_path_allowed("apk/A-2/CHUNKS.sha256"),
        "rejects A-2 out-of-scope pack": not apk_path_allowed("apk/A-2/AssetPackVideo.apk.part00"),
        "rejects A-1 names in A-2": not apk_path_allowed("apk/A-2/base.apk.part00"),
        "rejects other apk dir": not apk_path_allowed("apk/A-3/base.apk.part00"),
    }
    failed = [k for k, v in ok.items() if not v]
    for k, v in ok.items():
        print(f"{'ok  ' if v else 'FAIL'} {k}")
    if failed:
        return 1
    print("apk allowlist selftest passed")
    return 0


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
        elif path.startswith("apk/") and not APK_CHUNK.fullmatch(path):
            errors.append(f"{path}: apk/ holds only A-1's and A-2's split chunks (*.apk.partNN) and CHUNKS.sha256 (AGENTS.md rule 2)")
        elif path.startswith("workspace/") and path != "workspace/README.md":
            errors.append(f"{path}: workspace/ is for local files only")


def main():
    if "--selftest" in sys.argv:
        # The duplicate-ID check must see entries at both heading depths, but not the template.
        sample = "### E-0000: template\n## Entries\n### E-0001: first\nbody\n## E-0001: collision\nmore\n"
        if [(i, t) for i, t, _ in entries(sample)] != [("E-0001", "first"), ("E-0001", "collision")]:
            return 1
        return selftest_apk_chunk()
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
