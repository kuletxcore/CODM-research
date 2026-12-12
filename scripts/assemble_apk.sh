#!/usr/bin/env bash
# Usage: scripts/assemble_apk.sh [--packs]
# Rebuild A-1's code splits (and with --packs, the Main/Patch1/Config asset packs) from the chunks in apk/A-1/ into workspace/apk/splits/
# and verify each against its SHA-256 in Evidence.md (A-1.1, A-1.2).
# The chunks exist only because this repo is PRIVATE; see README "Game files".
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/apk/A-1"
OUT="$ROOT/workspace/apk/splits"
mkdir -p "$OUT"
declare -A WANT=(
  [base.apk]=938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300
  [split_config.arm64_v8a.apk]=121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef
  [split_AssetPackMain.apk]=cf4df60d5ee602ea7738fb08923b3989436437a8d2e0425e089a5edd6b016286
  [split_AssetPackPatch1.apk]=b00ead8b529fa62aca8784a3ec04b8088d7682d3080421936ef7ae3b7cfbb92a
  [split_AssetPackConfig.apk]=4ba53a6a74f58f3e0487aef3ab2e37e5f9ce692ebb70daac3b8e676b0eb716a1
)
# Code splits always; asset packs (~1.6 GB) only with --packs.
CODE_ONLY=1; [ "${1:-}" = "--packs" ] && CODE_ONLY=0
# Verify only the chunks being assembled, so a code-only run doesn't read the ~1.6 GB of pack chunks.
if [ "$CODE_ONLY" = 1 ]; then PATTERN='^[0-9a-f]{64}  (base|split_config\.arm64_v8a)\.apk\.part[0-9]{2}$'; else PATTERN='^[0-9a-f]{64}  '; fi
(cd "$SRC" && grep -E "$PATTERN" CHUNKS.sha256 | sha256sum -c --quiet) || { echo "A chunk is corrupt or an LFS stub: re-clone" >&2; exit 1; }
for name in "${!WANT[@]}"; do
  if [ "$CODE_ONLY" = 1 ] && [[ "$name" == split_AssetPack* ]]; then continue; fi
  cat "$SRC/$name".part* > "$OUT/$name"
  echo "${WANT[$name]}  $OUT/$name" | sha256sum -c --quiet || { echo "$name: SHA-256 mismatch" >&2; exit 1; }
  echo "Verified: workspace/apk/splits/$name"
done
