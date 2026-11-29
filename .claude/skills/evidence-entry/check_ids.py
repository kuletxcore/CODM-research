#!/usr/bin/env python3
"""Fail on duplicate Evidence.md IDs or cross-references to IDs that do not exist."""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1] if len(sys.argv) > 1 else "Evidence.md").read_text(encoding="utf-8")
heads = re.findall(r"^#{2,3}\s+E-(\d{4})\b", text, re.M)
seen, dups = set(), set()
for h in heads:
    (dups if h in seen else seen).add(h)
# E-0000 is the template's placeholder; these ranges are reserved by open PRs #71 and #84 (docs/PROGRESS.md).
# 0491-0502: reserved for the #251, #253, #249 and #252 handoffs (owner coordination comment on PR #109, 2026-11-29).
RESERVED = {f"{n:04d}" for n in [*range(104, 118), *range(125, 133), *range(491, 503)]} | {"0000"}
refs = set(re.findall(r"\bE-(\d{4})\b", text)) - RESERVED
missing = sorted(refs - seen)
for d in sorted(dups):
    print(f"duplicate entry ID: E-{d}")
for m in missing:
    print(f"reference to missing entry: E-{m}")
print(f"{len(heads)} entries, highest E-{max(heads)}, {len(dups)} duplicates, {len(missing)} missing references")
sys.exit(1 if dups or missing else 0)
