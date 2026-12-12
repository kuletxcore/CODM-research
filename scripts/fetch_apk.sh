#!/usr/bin/env bash
# Put the CODM 1.0.60 global bundle (artifact A-1) into workspace/apk/ and verify its SHA-256.
#
# Usage: scripts/fetch_apk.sh <path-to-downloaded.apkm>   (a file you downloaded from APKMirror)
#        scripts/fetch_apk.sh -                           (reads a direct download URL from stdin, hidden;
#                                                          keeps it out of shell history and process arguments)
#        scripts/fetch_apk.sh <URL>                       (works, but the URL lands in shell history; prefer -)
# Source page: see docs/PREPWORK.md §3. The link is never printed, so it can't leak into logs.
set -euo pipefail
NAME="com.activision.callofduty.shooter_1.0.60-17120_2arch_5feat_1476a746535d7566dc220cdcd69c7e6b_apkmirror.com.apkm"
SHA256="639d19284f86ff282e82cd6e06edbeed5418043393ff9d0ccbc28867ebce92f9"
SOURCE="${1:-}"
DEST="$(cd "$(dirname "$0")/.." && pwd)/workspace/apk"
mkdir -p "$DEST"

if [ -f "$DEST/$NAME" ] && (cd "$DEST" && echo "$SHA256  $NAME" | sha256sum -c --quiet 2>/dev/null); then
  echo "Already present and verified: workspace/apk/$NAME"; exit 0
fi
if [ "$SOURCE" = "-" ]; then
  if [ -t 0 ]; then printf 'Download URL (input hidden): ' >&2; IFS= read -rs SOURCE; echo >&2; else IFS= read -r SOURCE; fi
fi
if [ -z "$SOURCE" ]; then
  echo "Download the 1.0.60 global bundle from its APKMirror page (docs/PREPWORK.md §3), then run:" >&2
  echo "  scripts/fetch_apk.sh <path-to-downloaded.apkm>" >&2
  exit 2
fi

if [ -f "$SOURCE" ]; then
  echo "Copying local file"
  cp "$SOURCE" "$DEST/$NAME.part"
else
  echo "Downloading ~2.1 GB (link not shown)"
  # Pass the URL to curl through a config on stdin, not argv, so `ps` can't show it.
  printf 'url = "%s"\n' "${SOURCE//\"/\\\"}" | curl -fsSL --retry 4 --retry-delay 5 -o "$DEST/$NAME.part" --config -
fi

cd "$DEST"
if ! echo "$SHA256  $NAME.part" | sha256sum -c --quiet 2>/dev/null; then
  echo "SHA-256 mismatch: this is not the A-1 file (wrong version or variant?)" >&2
  rm -f "$NAME.part"; exit 1
fi
mv "$NAME.part" "$NAME"
echo "Verified: workspace/apk/$NAME"
echo "Extract splits with: unzip -o -d workspace/apk/splits workspace/apk/$NAME"
