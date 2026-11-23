#!/usr/bin/env python3
"""Read-only inventory of the CODM 1.0.60 bundle (artifact A-1 and its splits).

Purpose: answer docs/PROGRESS.md **T-4** ("do the filter's shaders/LUTs ship in the
bundle, or arrive later in downloaded resource packs?") without shipping game files
anywhere. This prints *entry names, sizes and counts only* - it never writes, and
never prints, the contents of any file inside the archive.

It also recurses into nested zips (Play Asset Delivery packs sometimes wrap their
payload) to the depth given by --depth, again names only.

Usage:
    python3 scripts/inventory_bundle.py workspace/apk/splits
    python3 scripts/inventory_bundle.py workspace/apk/*.apkm
    python3 scripts/inventory_bundle.py workspace/apk/splits/base.apk --all
    python3 scripts/inventory_bundle.py workspace/apk/splits --json > workspace/t4.json

Stdlib only, no dependencies. Python 3.9+.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import zipfile

# Search vocabulary from docs/DECOMPILATION_PLAN.md step 3, narrowed to the colour
# filter: shader/LUT assets and the names a grading pass would ship under.
DEFAULT_PATTERN = (
    r"shader|lut|colou?r|grade|grading|filter|style|tonemap|tone_map|saturat|"
    r"tint|shadow|midtone|highlight|postfx|post_fx|postprocess|post_process|"
    r"graphic|hue|curve|exposure|gamma"
)
# Unity asset/bundle extensions worth counting even when the name does not match.
ASSET_EXTS = {
    ".shader", ".shadervariants", ".compute", ".cginc", ".hlsl", ".glsl",
    ".assets", ".bundle", ".unity3d", ".resS", ".resource", ".mat", ".anim",
    ".texture2d", ".cubemap", ".exr", ".png", ".jpg", ".zip", ".apk", ".obb",
}
ZIP_MAGIC = b"PK\x03\x04"


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_of(names: list[str], depth: int = 2) -> dict[str, int]:
    """Count entries per leading path segment, so a huge listing stays readable."""
    counts: dict[str, int] = {}
    for n in names:
        parts = [p for p in n.split("/") if p]
        key = "/".join(parts[:depth]) if parts else "(root)"
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def scan_zip(zf: zipfile.ZipFile, pattern: re.Pattern, depth: int,
             label: str) -> dict:
    infos = zf.infolist()
    names = [i.filename for i in infos]
    hits = [i for i in infos if pattern.search(i.filename)]
    ext_counts: dict[str, int] = {}
    for n in names:
        ext = os.path.splitext(n)[1].lower()
        if ext in ASSET_EXTS:
            ext_counts[ext] = ext_counts.get(ext, 0) + 1

    result = {
        "archive": label,
        "entries": len(infos),
        "uncompressed_bytes": sum(i.file_size for i in infos),
        "matched_entries": len(hits),
        "extension_counts": dict(sorted(ext_counts.items())),
        "tree": tree_of(names),
        "matches": [
            {"name": i.filename, "size": i.file_size, "compressed": i.compress_size}
            for i in hits
        ],
        "nested": [],
    }

    # Recurse into nested archives (PAD packs, zip chunks) by name only.
    if depth > 0:
        nested = [i for i in infos
                  if i.filename.lower().endswith((".zip", ".apk", ".jar"))
                  and i.file_size > 0]
        for info in nested[:40]:
            try:
                with tempfile.NamedTemporaryFile(suffix=".zip", delete=True) as tmp:
                    with zf.open(info) as src:
                        while True:
                            chunk = src.read(1 << 20)
                            if not chunk:
                                break
                            tmp.write(chunk)
                    tmp.flush()
                    with zipfile.ZipFile(tmp.name) as inner:
                        result["nested"].append(
                            scan_zip(inner, pattern, depth - 1,
                                     f"{label}!{info.filename}")
                        )
            except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
                result["nested"].append({
                    "archive": f"{label}!{info.filename}",
                    "error": f"{type(exc).__name__}: {exc}",
                })
    return result


def scan_file(path: str, pattern: re.Pattern, depth: int) -> dict:
    entry = {
        "file": os.path.basename(path),
        "path": os.path.abspath(path),
        "bytes": os.path.getsize(path),
        "sha256": sha256(path),
        "status": None,
        "archives": [],
    }
    try:
        with zipfile.ZipFile(path) as zf:
            entry["archives"].append(
                scan_zip(zf, pattern, depth, os.path.basename(path)))
            entry["status"] = "ok"
    except zipfile.BadZipFile:
        with open(path, "rb") as f:
            magic = f.read(4)
        entry["status"] = ("not a zip (magic %r)" % magic) if magic != ZIP_MAGIC \
            else "zip with no readable central directory"
    return entry


def render(results: list[dict], show_all: bool) -> None:
    for res in results:
        print(f"\n=== {res['file']}")
        print(f"    sha256 : {res['sha256']}")
        print(f"    bytes  : {res['bytes']:,}")
        print(f"    status : {res['status']}")
        for arc in res["archives"]:
            render_archive(arc, show_all, indent="    ")


def render_archive(arc: dict, show_all: bool, indent: str) -> None:
    if "error" in arc:
        print(f"{indent}! {arc['archive']}: {arc['error']}")
        return
    print(f"{indent}{arc['archive']}: {arc['entries']:,} entries, "
          f"{arc['uncompressed_bytes']:,} bytes uncompressed")
    if arc["extension_counts"]:
        exts = ", ".join(f"{k}x{v}" for k, v in arc["extension_counts"].items())
        print(f"{indent}  asset-ish extensions: {exts}")
    print(f"{indent}  top-level tree:")
    for key, n in list(arc["tree"].items())[:25]:
        print(f"{indent}    {n:>6}  {key}")
    if len(arc["tree"]) > 25:
        print(f"{indent}    … {len(arc['tree']) - 25} more groups")
    print(f"{indent}  name matches: {arc['matched_entries']:,}")
    if show_all:
        for name in sorted(i["name"] for i in arc["matches"]):
            print(f"{indent}    {name}")
    else:
        # Unfiltered listings on an 800 MB pack run to thousands of lines; print a
        # bounded preview and let --all ask for the rest.
        for item in arc["matches"][:400]:
            print(f"{indent}    {item['size']:>10,}  {item['name']}")
        if len(arc["matches"]) > 400:
            print(f"{indent}    … {len(arc['matches']) - 400} more "
                  f"(rerun with --all)")
    for nested in arc["nested"]:
        render_archive(nested, show_all, indent + "  ")


def collect(paths: list[str]) -> list[str]:
    files: list[str] = []
    for p in paths:
        if os.path.isdir(p):
            for root, _dirs, names in os.walk(p):
                for n in sorted(names):
                    if n.lower().endswith((".apk", ".apkm", ".xapk", ".zip")):
                        files.append(os.path.join(root, n))
        elif os.path.isfile(p):
            files.append(p)
        else:
            print(f"skip (not found): {p}", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+", help="bundle .apkm, split .apk files, or a directory")
    ap.add_argument("--pattern", default=DEFAULT_PATTERN,
                    help="override the case-insensitive regex used to select names")
    ap.add_argument("--depth", type=int, default=2,
                    help="how deep to recurse into nested archives (default 2)")
    ap.add_argument("--all", action="store_true",
                    help="print every matching name instead of a bounded preview")
    ap.add_argument("--json", action="store_true",
                    help="emit JSON instead of the human-readable report")
    args = ap.parse_args()

    try:
        pattern = re.compile(args.pattern, re.IGNORECASE)
    except re.error as exc:
        print(f"bad --pattern: {exc}", file=sys.stderr)
        return 2

    files = collect(args.paths)
    if not files:
        print("nothing to scan", file=sys.stderr)
        return 2

    results = [scan_file(f, pattern, args.depth) for f in files]
    if args.json:
        print(json.dumps({"pattern": args.pattern, "results": results}, indent=2))
    else:
        render(results, args.all)
        print("\nOnly entry names, sizes and counts are printed: no file contents.")
        print("Record results as Evidence.md entries citing the artifact ID (A-1.x) "
              "and this script's output; see T-4 in docs/PROGRESS.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
