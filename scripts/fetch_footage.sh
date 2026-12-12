#!/usr/bin/env bash
# Fetch one or more evidence videos on demand, without cloning the multi-GB media branches.
#
#   scripts/fetch_footage.sh --list                       # what can be fetched, and from where
#   scripts/fetch_footage.sh <clip-folder> [<clip> ...]   # join + verify into workspace/footage/
#   scripts/fetch_footage.sh --all                        # every clip that lives in a branch
#
# <clip-folder> is a folder name under evidence/media/ (see evidence/media/FOOTAGE_INDEX.md).
# The chunks live only on MEDIA_REF (default: the branch below, pinned by commit). This keeps a
# blob-less partial clone in workspace/footage/cache.git and asks GitHub for exactly the blobs a
# clip needs, so a working branch (arena-slim and its children) stays at README + SHA256SUMS.
# Output: workspace/footage/<clip>/<clip>.<ext>, checked with that folder's SHA256SUMS; the
# chunks are deleted after the join unless KEEP_PARTS=1. workspace/ is git-ignored (rule 2).
#
# Clips marked "Drive only" in the index are not in any branch. A sandbox cannot reach
# drive.google.com; fetch them with the Google Drive connector (download_file, file IDs in the
# index) into workspace/footage/<clip>/ and run this script with --verify <clip>.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MEDIA_BRANCH="${MEDIA_BRANCH:-claude/compassionate-lamport-voqpq1}"
MEDIA_COMMIT="${MEDIA_COMMIT:-6fb8a2b}"        # tree checked 2026-11-29: all 17 clips, every part
REPO_URL="${REPO_URL:-https://github.com/kuletxcore/CODM-research.git}"
CACHE="$ROOT/workspace/footage/cache.git"
OUT="$ROOT/workspace/footage"

die() { echo "fetch_footage: $*" >&2; exit 1; }

cache() {
  if [ ! -d "$CACHE" ]; then
    mkdir -p "$OUT"
    git clone --quiet --bare --filter=blob:none --single-branch --branch "$MEDIA_BRANCH" \
      "$REPO_URL" "$CACHE"
    git -C "$CACHE" config gc.auto 0
    git -C "$CACHE" config maintenance.auto false
  fi
  git -C "$CACHE" cat-file -e "$MEDIA_COMMIT^{commit}" 2>/dev/null \
    || git -C "$CACHE" fetch --quiet --filter=blob:none origin "$MEDIA_BRANCH"
  git -C "$CACHE" cat-file -e "$MEDIA_COMMIT^{commit}" || die "commit $MEDIA_COMMIT not on $MEDIA_BRANCH"
}

# Never use `git ls-tree -l` here: printing sizes makes a blob-less clone download every blob.
parts_of() {
  git -C "$CACHE" ls-tree --name-only "$MEDIA_COMMIT" "evidence/media/$1/" | grep -E '\.part[0-9]+$' || true
}

verify() {
  local clip="$1" dir="$OUT/$1"
  [ -f "$ROOT/evidence/media/$clip/SHA256SUMS" ] || die "no evidence/media/$clip/SHA256SUMS"
  cp "$ROOT/evidence/media/$clip/SHA256SUMS" "$dir/SHA256SUMS"
  (cd "$dir" && sha256sum -c --ignore-missing --strict SHA256SUMS)
}

fetch() {
  local clip="$1" dir="$OUT/$1" parts joined ext
  [ -d "$ROOT/evidence/media/$clip" ] || die "unknown clip folder: $clip"
  parts="$(parts_of "$clip")"
  [ -n "$parts" ] || die "$clip has no chunks on $MEDIA_BRANCH@$MEDIA_COMMIT (Drive only? see FOOTAGE_INDEX.md)"
  mkdir -p "$dir"
  while read -r p; do
    [ -n "$p" ] || continue
    git -C "$CACHE" cat-file blob "$(git -C "$CACHE" rev-parse "$MEDIA_COMMIT:$p")" > "$dir/$(basename "$p")"
  done <<< "$parts"
  ext="$(basename "$(head -n1 <<< "$parts")" | sed -E 's/.*\.([a-z0-9]+)\.part[0-9]+$/\1/')"
  joined="$dir/$clip.$ext"
  cat "$dir/$clip.$ext".part* > "$joined"
  verify "$clip"
  [ "${KEEP_PARTS:-0}" = 1 ] || rm -f "$dir/$clip.$ext".part*
  echo "ok: ${joined#$ROOT/}"
}

case "${1:-}" in
  ""|-h|--help) sed -n '2,20p' "$0" ;;
  --list)
    cache
    for d in "$ROOT"/evidence/media/*/; do
      c="$(basename "$d")"
      n="$(parts_of "$c" | grep -c . || true)"
      if [ "$n" -gt 0 ]; then echo "branch  $n part(s)  $c"; else echo "drive   (connector)  $c"; fi
    done ;;
  --verify) shift; for c in "$@"; do verify "$c"; done ;;
  --all)
    cache
    for d in "$ROOT"/evidence/media/*/; do
      c="$(basename "$d")"
      [ -n "$(parts_of "$c")" ] && fetch "$c"
    done ;;
  *) cache; for c in "$@"; do fetch "$c"; done ;;
esac
