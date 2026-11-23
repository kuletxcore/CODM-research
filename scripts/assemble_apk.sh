#!/usr/bin/env bash
# Rebuild A-1's code splits from the chunks in apk/A-1/ into workspace/apk/splits/
# and verify each against its SHA-256 in Evidence.md (A-1.1, A-1.2).
# The chunks exist only because this repo is PRIVATE; see README "Game files".
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/apk/A-1"
OUT="$ROOT/workspace/apk/splits"
mkdir -p "$OUT"
(cd "$SRC" && sha256sum -c --quiet CHUNKS.sha256) || { echo "A chunk is corrupt or an LFS stub: re-clone" >&2; exit 1; }
declare -A WANT=(
  [base.apk]=938708201bc48bbb1279a66e88a3b00d7cb216109c5d4f380bd36fa412466300
  [split_config.arm64_v8a.apk]=121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef
)
for name in "${!WANT[@]}"; do
  cat "$SRC/$name".part* > "$OUT/$name"
  echo "${WANT[$name]}  $OUT/$name" | sha256sum -c --quiet || { echo "$name: SHA-256 mismatch" >&2; exit 1; }
  echo "Verified: workspace/apk/splits/$name"
done
