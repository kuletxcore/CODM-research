#!/usr/bin/env bash
# Fetch and verify the owner-approved decoders (AGENTS.md § Critical tool exceptions)
# into the git-ignored workspace/tools/. Every download is checked against a pinned hash
# before use; any mismatch stops the script. This only fetches and verifies: building the
# ooz/oozextract harnesses stays as described in AGENTS.md.
#   scripts/setup_decoders.sh [pyooz|ooz|oozextract|all]   (default: all)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
T="$ROOT/workspace/tools"
OOZ_COMMIT=05038060aa68f9187ae9923b2388ca8db40e58d1
mkdir -p "$T"

pyooz() {
  [ -x "$T/venv/bin/pip" ] || python3 -m venv "$T/venv"
  "$T/venv/bin/pip" install --require-hashes --only-binary :all: --no-deps \
    -r "$ROOT/tools/requirements-pyooz.txt"
}

ooz() {
  local d="$T/ooz"
  [ -d "$d/.git" ] || git clone --quiet https://github.com/powzix/ooz "$d"
  git -C "$d" fetch --quiet origin "$OOZ_COMMIT"
  git -C "$d" -c advice.detachedHead=false checkout --quiet "$OOZ_COMMIT"
  [ "$(git -C "$d" rev-parse HEAD)" = "$OOZ_COMMIT" ] || { echo "ooz: wrong commit" >&2; exit 1; }
  (cd "$d" && sha256sum -c --strict "$ROOT/tools/ooz.sha256")
}

oozextract() {
  local d="$T/oozextract" f="oozextract-0.5.7.crate"
  mkdir -p "$d"
  curl -fsSL -A codm-research -o "$d/$f" "https://static.crates.io/crates/oozextract/$f"
  (cd "$d" && sha256sum -c --strict "$ROOT/tools/$f.sha256")
  # In the harness's Cargo.toml use: oozextract = "=0.5.7", and build with `cargo build --locked`.
  # Cargo.lock must record checksum 890a74cc43300b8e482f62f989bcab89ec760921b0cea87aa5bbb7fdfef1c013.
}

case "${1:-all}" in
  pyooz) pyooz ;; ooz) ooz ;; oozextract) oozextract ;;
  all) pyooz; ooz; oozextract ;;
  *) echo "usage: $0 [pyooz|ooz|oozextract|all]" >&2; exit 2 ;;
esac
