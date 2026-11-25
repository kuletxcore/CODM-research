#!/usr/bin/env bash
# Usage: scripts/assemble_apk_a2.sh [--packs]
# Rebuild A-2's (Garena 1.6.59) code splits, and with --packs the Main/Patch1/Config asset packs, from the chunks
# in apk/A-2/ into workspace/apk/a2/, and verify each against its SHA-256 in Evidence.md (A-2.1 to A-2.5).
# A-2 is for comparison with A-1 only. The chunks exist only because this repo is PRIVATE; see README "Game files".
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/apk/A-2"
OUT="$ROOT/workspace/apk/a2"
mkdir -p "$OUT"
declare -A WANT=(
  [com.garena.game.codm.apk]=6c819169a2ca9cd01c23285fe52945f93d92abaedb1f7926da68290b150e886c
  [config.arm64_v8a.apk]=23766431e05e11d5bb8377b2a888804b6df58af01364988705fe7c40001af4f2
  [AssetPackMain.apk]=a2a8637c73dd9a4362f450801b2c6331e62a23dc2f924c4f9a0b2633eba46f73
  [AssetPackPatch1.apk]=6fcb391d74a3178271fd5393b719c467c1df46b424a7a24db90d4a6bb26e8798
  [AssetPackConfig.apk]=01851d6fa6ad0196793f61a4494e682ea8f16d60cb92d53b63b87fc0b7524cb7
)
CODE_ONLY=1; [ "${1:-}" = "--packs" ] && CODE_ONLY=0
if [ "$CODE_ONLY" = 1 ]; then PATTERN='^[0-9a-f]{64}  (com\.garena\.game\.codm|config\.arm64_v8a)\.apk\.part[0-9]{2}$'; else PATTERN='^[0-9a-f]{64}  '; fi
(cd "$SRC" && grep -E "$PATTERN" CHUNKS.sha256 | sha256sum -c --quiet) || { echo "A chunk is corrupt or an LFS stub: re-clone" >&2; exit 1; }
for name in "${!WANT[@]}"; do
  if [ "$CODE_ONLY" = 1 ] && [[ "$name" == AssetPack* ]]; then continue; fi
  cat "$SRC/$name".part* > "$OUT/$name"
  echo "${WANT[$name]}  $OUT/$name" | sha256sum -c --quiet || { echo "$name: SHA-256 mismatch" >&2; exit 1; }
  echo "Verified: workspace/apk/a2/$name"
done
