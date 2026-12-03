---
name: arena-slim-sync
description: Sync arena-slim to the Claude branch after a push, without the asset-pack chunks, the large media files, or the files kept only on this branch. Use after every push to claude/compassionate-lamport-voqpq1.
---

# arena-slim sync

arena-slim mirrors this branch for Arena agents, minus what doesn't fit or isn't theirs.

## Left out of arena-slim

- `apk/` asset-pack chunks. Only the six A-1/A-2 code-split chunks and the two `CHUNKS.sha256` files stay.
- Every `evidence/media/` file over 2 MB (2097152 bytes).
- `.claude/skills/` and `.claude/managed-agents/`: the skills and the Managed Agents setup are kept only on this branch.
- `tools/dietcode-guard/` and `scripts/setup_dietcode.sh`: DietCode is approved on this branch only (AGENTS.md).
- AGENTS.md's "Managed Agents cloud sandbox" and "DietCode" exception rows: they apply to this branch only (owner, 2026-11-29 and 2026-12-01; the ScaleDown rows likewise).

## Steps

Work in a separate worktree under the scratchpad, never in the main checkout.

```bash
git fetch origin arena-slim claude/compassionate-lamport-voqpq1
git checkout --detach origin/arena-slim
git read-tree origin/claude/compassionate-lamport-voqpq1
git ls-tree -r -l origin/claude/compassionate-lamport-voqpq1 \
  | awk '($5 ~ /^evidence\/media\// && $4 > 2097152) || ($5 ~ /^apk\// && $5 !~ /^apk\/A-[12]\/(base|split_config\.arm64_v8a|com\.garena\.game\.codm|config\.arm64_v8a)\.apk\.part[0-9]+$|CHUNKS\.sha256$/) || $5 ~ /^\.claude\/(skills|managed-agents)\// || $5 ~ /^tools\/dietcode-guard\// || $5 == "scripts/setup_dietcode.sh"{print $5}' \
  > drop.txt
git rm -q --cached --pathspec-from-file=drop.txt
git checkout-index -a -f && git clean -fdq
grep -vE '^\| \*\*(Managed Agents cloud sandbox|DietCode|ScaleDown[^*]*)\*\*' AGENTS.md > AGENTS.md.tmp && mv AGENTS.md.tmp AGENTS.md && git add AGENTS.md
```

Then commit with the message "arena-slim: sync with PR #109 head (<sha>), minus asset-pack chunks, large media and Claude-only files" plus the attribution trailer, and push with `git push origin HEAD:arena-slim`.

## Verify before pushing

- `git ls-tree -r --name-only HEAD | grep '^apk/.*part'` lists exactly six chunks.
- `git ls-tree -r -l HEAD | awk '$4>2097152'` lists only those six chunks.
- `git ls-tree -r --name-only HEAD | grep -E '^(\.claude/(skills|managed-agents)/|tools/dietcode-guard/|scripts/setup_dietcode\.sh)'` prints nothing.
- `grep -cE 'Managed Agents cloud sandbox|DietCode|ScaleDown' AGENTS.md` prints 0.
- If any check fails, don't push. Rebuild instead.
