#!/usr/bin/env bash
# Sets up DietCode (AGENTS.md tool row, Claude branch only) with guarded hooks and its MCP server.
# Builds the pinned commit under git-ignored workspace/, writes .claude/settings.local.json (kept out of git
# via .git/info/exclude) and registers the MCP server at local scope. Never runs `dietcode setup`.
# The ScaleDown key is not in the repo: put it in workspace/tools/sdcli/.sdkey (mode 600) yourself.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT"
PIN=e86ba25330d7038950e37de34d796cd34519e7eb
D=workspace/tools/dietcode
if [ ! -d "$D/.git" ]; then git clone https://github.com/scaledown-team/DietCode "$D"; fi
(cd "$D" && git fetch -q origin && git checkout -q "$PIN" && test "$(git rev-parse HEAD)" = "$PIN" \
  && npm ci --ignore-scripts && npx tsc)
G="$ROOT/tools/dietcode-guard"; chmod +x "$G/mcp.sh" "$G/guard.mjs"
cat > .claude/settings.local.json <<JSON
{
  "hooks": {
    "UserPromptSubmit": [{"matcher": "", "hooks": [{"type": "command", "command": "node $G/guard.mjs user-prompt-submit", "timeout": 70}]}],
    "PostToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": "node $G/guard.mjs post-tool-use", "timeout": 70}]}],
    "PreCompact": [{"matcher": "", "hooks": [{"type": "command", "command": "node $G/guard.mjs pre-compact", "timeout": 70}]}]
  }
}
JSON
grep -qx '.claude/settings.local.json' .git/info/exclude || echo '.claude/settings.local.json' >> .git/info/exclude
claude mcp remove --scope local dietcode >/dev/null 2>&1 || true
claude mcp add --scope local dietcode -- "$G/mcp.sh"
mkdir -p workspace/tools/sdcli
if [ -s workspace/tools/sdcli/.sdkey ]; then chmod 600 workspace/tools/sdcli/.sdkey; echo "key file present"
else echo "No key yet: save it to workspace/tools/sdcli/.sdkey (mode 600). Until then the hooks pass everything through unchanged."; fi
echo "Done. Restart Claude Code to load the hooks and MCP server."
