#!/bin/sh
# Starts DietCode's MCP server with the direct ScaleDown key read from the git-ignored key file.
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
SCALEDOWN_API_KEY="$(cat "$ROOT/workspace/tools/sdcli/.sdkey")" SCALEDOWN_BASE_URL=https://api.scaledown.ai \
  exec node "$ROOT/workspace/tools/dietcode/dist/src/index.js"
