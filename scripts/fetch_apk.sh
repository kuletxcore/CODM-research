#!/usr/bin/env bash
# Download the CODM 1.0.60 bundle (artifact A-1) into workspace/apk/ and verify its SHA-256.
# Usage: scripts/fetch_apk.sh [URL]   (default: the mirror listed in docs/PREPWORK.md §3)
set -euo pipefail
NAME="com.activision.callofduty.shooter_1.0.60-17120_2arch_5feat_1476a746535d7566dc220cdcd69c7e6b_apkmirror.com.apkm"
SHA256="639d19284f86ff282e82cd6e06edbeed5418043393ff9d0ccbc28867ebce92f9"
URL="${1:-https://filebin.net/vfjbut90j8stz2uk/$NAME}"
DEST="$(cd "$(dirname "$0")/.." && pwd)/workspace/apk"
mkdir -p "$DEST"
cd "$DEST"
if [ -f "$NAME" ] && echo "$SHA256  $NAME" | sha256sum -c --quiet 2>/dev/null; then
  echo "Already present and verified: workspace/apk/$NAME"; exit 0
fi
echo "Downloading ~2.1 GB from $URL"
curl -fL --retry 4 --retry-delay 5 -o "$NAME.part" "$URL"
echo "$SHA256  $NAME.part" | sha256sum -c --quiet || { echo "SHA-256 mismatch: not the A-1 file" >&2; rm -f "$NAME.part"; exit 1; }
mv "$NAME.part" "$NAME"
echo "Verified: workspace/apk/$NAME"
echo "Extract splits with: unzip -o -d workspace/apk/splits workspace/apk/$NAME"
