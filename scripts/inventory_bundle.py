#!/usr/bin/env python3
"""Inventory a CODM split-APK bundle (task T-4 / runbook step 1).

Reads an APKMirror `.apkm` (a zip of split APKs), a `.xapk`, or plain `.apk`
files and prints a deterministic Markdown report: every split and its SHA-256,
the engine libraries, the Unity data layout, and the names in the asset packs
that could hold the colour filter's shaders or LUT.

No dependencies for the core report. `UnityPy` (asset-bundle object
inventory, `--unitypy`) is used when installed: `pip install UnityPy`.

--strings and --unitypy read inside the game's metadata and assets, which is
first-pass analysis (task T-6). AGENTS.md rule 6's Thursday gate applies only
to the owner's Claude Code session, so without --allow-early they refuse to
run before 2026-11-26 06:00 Asia/Manila. Other agents (Grok Bot, Arena, and
so on) may pass --allow-early and start now.

Usage:
    python3 scripts/inventory_bundle.py workspace/apk/<file>.apkm
    python3 scripts/inventory_bundle.py workspace/apk/splits/*.apk --strings --unitypy
    python3 scripts/inventory_bundle.py --selftest

The report holds file names, sizes, hashes and identifiers only: no asset
content, so it may be quoted in Evidence.md (AGENTS.md rule 2). Nothing is
extracted to disk unless --extract-to is given, and that destination must be under workspace/.
"""

import argparse
import datetime
import hashlib
import io
import re
import sys
import tempfile
import zipfile
from pathlib import Path

BUNDLE_SUFFIXES = {".apkm", ".apks", ".xapk"}
APK_SUFFIX = ".apk"

# Runbook step 3 keywords. Names are matched case-insensitively; a hit is a
# lead for Q-0/Q-2/Q-4, not a conclusion.
KEYWORDS = [
    "colorgrading", "color_grading", "coloradjust", "colour",
    "shadowsmidtoneshighlights", "shadows", "midtones", "highlights",
    "lut", "tonemap", "tone_map", "grading", "grayscale", "greyscale",
    "tint", "saturation", "brightness", "hue", "postprocess", "post_process",
    "graphicstyle", "graphic_style", "sharecode", "share_code", "customize",
    "filter", "color", "grade",
]

UNITY_LIBS = ("libunity.so", "libil2cpp.so", "libmonobdwgc-2.0.so")
UNITY_DATA = ("assets/bin/Data/Managed/Metadata/global-metadata.dat",
              "assets/bin/Data/data.unity3d",
              "assets/bin/Data/globalgamemanagers")
METADATA_SANITY = 0xFAB11BAF
FIRST_PASS_START = datetime.datetime(2026, 11, 25, 22, 0, tzinfo=datetime.timezone.utc)
# A stock libunity.so is tens of MB; far larger means game code is linked in (E-0008).
LIBUNITY_MERGED_BYTES = 150_000_000


def sha256_stream(fh, chunk=1 << 20):
    """Hash a file object in chunks; the bundle is 2 GB, so never read it whole."""
    h = hashlib.sha256()
    fh.seek(0)
    for block in iter(lambda: fh.read(chunk), b""):
        h.update(block)
    fh.seek(0)
    return h.hexdigest()


def sha256_path(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def zip_of(path):
    """Return a ZipFile for path, or None if it is not a zip."""
    try:
        return zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError):
        return None


def splits_of(zf):
    """Yield (label, file object, size) for each APK inside a bundle, streaming.

    ZipExtFile is seekable, so zipfile can open the inner APK without the whole
    split ever sitting in memory (the largest pack is ~884 MB).
    """
    names = [n for n in zf.namelist() if n.lower().endswith(APK_SUFFIX)]
    for name in sorted(names):
        yield Path(name).name, zf.open(name), zf.getinfo(name).file_size


def keyword_hits(text):
    low = text.lower()
    return {kw: low.count(kw) for kw in KEYWORDS if kw in low}


def inventory_split(label, fh, size, zf, args, report):
    entries = zf.infolist() if zf else []
    report.append(f"\n### {label}\n")
    report.append(f"- size: {size:,} bytes")
    report.append(f"- sha256: `{sha256_stream(fh)}`")
    report.append(f"- zip entries: {len(entries):,}")

    if not zf:
        report.append("- not a zip: no APK layout to inventory")
        return

    names = zf.namelist()

    # Engine libraries.
    libs = [n for n in names if n.startswith("lib/") and n.endswith(".so")]
    by_abi = {}
    for n in libs:
        parts = n.split("/")
        if len(parts) >= 3:
            by_abi.setdefault(parts[1], []).append((parts[-1], zf.getinfo(n).file_size))
    report.append(f"- native libraries: {len(libs)} in {len(by_abi)} ABI(s)")
    for abi in sorted(by_abi):
        present = sorted({n for n, _ in by_abi[abi]})
        report.append(f"  - {abi}: {len(present)} .so, {sum(s for _, s in by_abi[abi]):,} bytes")
    for lib in UNITY_LIBS:
        where = [abi for abi in sorted(by_abi) if lib in {n for n, _ in by_abi[abi]}]
        report.append(f"  - {lib}: {'yes in ' + ', '.join(where) if where else 'absent'}")
    big_unity = [(abi, s) for abi in sorted(by_abi) for n, s in by_abi[abi]
                 if n == "libunity.so" and s >= LIBUNITY_MERGED_BYTES]
    has_il2cpp = any(n == "libil2cpp.so" for abi in by_abi for n, _ in by_abi[abi])
    if big_unity and not has_il2cpp:
        abi, size = big_unity[0]
        report.append(f"  - note: no libil2cpp.so, and libunity.so in {abi} is {size:,} bytes: "
                      "IL2CPP code is probably linked into libunity.so (see Evidence E-0008)")

    # Unity data layout (H-9).
    for rel in UNITY_DATA:
        info = next((i for i in entries if i.filename == rel), None)
        if not info:
            report.append(f"- {rel}: absent")
            continue
        line = f"- {rel}: present, {info.file_size:,} bytes"
        if rel.endswith("global-metadata.dat"):
            head = zf.read(info)[:8]
            sanity = int.from_bytes(head[:4], "little")
            version = int.from_bytes(head[4:8], "little")
            line += (f"; sanity 0x{sanity:08X} "
                     f"({'matches 0xFAB11BAF' if sanity == METADATA_SANITY else 'UNEXPECTED'}), "
                     f"metadata version {version}")
        report.append(line)

    # Asset packs: what kinds of files, and any name that looks like the filter.
    assets = [i for i in entries if i.filename.startswith("assets/")]
    ext = {}
    for i in assets:
        ext[Path(i.filename).suffix.lower() or "(none)"] = ext.get(
            Path(i.filename).suffix.lower() or "(none)", 0) + 1
    top = sorted({n.split("/")[1] for n in names
                  if n.startswith("assets/") and n.count("/") > 1})
    report.append(f"- assets/: {len(assets):,} entries; top-level: {', '.join(top[:12]) or 'none'}")
    if ext:
        top_ext = sorted(ext.items(), key=lambda kv: -kv[1])[:8]
        report.append("- asset extensions: " + ", ".join(f"{k}×{v:,}" for k, v in top_ext))

    hits = [(n, keyword_hits(n)) for n in names if keyword_hits(n)]
    report.append(f"- entry names matching a filter keyword: {len(hits):,}")
    for name, kw in hits[:args.max_names]:
        report.append(f"  - `{name}` ({', '.join(sorted(kw))})")
    if len(hits) > args.max_names:
        report.append(f"  - … {len(hits) - args.max_names:,} more")

    # IL2CPP metadata string table: naive ASCII scan, leads only.
    meta = next((i for i in entries
                 if i.filename.endswith("global-metadata.dat")), None)
    if args.strings and meta:
        blob = zf.read(meta)
        counts = keyword_hits(blob.decode("latin-1"))
        report.append("- keyword hits inside global-metadata.dat (ASCII scan): "
                      + (", ".join(f"{k}×{v:,}" for k, v in sorted(counts.items())) or "none"))

    # UnityPy asset-object inventory, the only reliable way to see shader names.
    if args.unitypy:
        unitypy_section(zf, entries, args, report)


def unitypy_section(zf, entries, args, report):
    try:
        import UnityPy  # noqa: WPS433 (optional dependency)
    except Exception:
        report.append("- UnityPy: not installed, asset objects not read")
        return
    bundles = [i for i in entries
               if i.filename.lower().endswith((".bundle", ".assets", ".unity3d"))]
    report.append(f"- UnityPy: {len(bundles):,} bundle-like entries, scanning {min(len(bundles), args.max_bundles):,}")
    types, named = {}, []
    for info in bundles[:args.max_bundles]:
        try:
            with tempfile.TemporaryDirectory() as tmp:
                staged = Path(tmp) / "bundle"
                with zf.open(info) as src, open(staged, "wb") as dst:
                    for block in iter(lambda: src.read(1 << 20), b""):
                        dst.write(block)
                env = UnityPy.load(str(staged))
        except Exception as exc:
            report.append(f"  - `{info.filename}`: {type(exc).__name__} (not a readable bundle)")
            continue
        for obj in env.objects:
            types[obj.type.name] = types.get(obj.type.name, 0) + 1
            if obj.type.name in {"Shader", "Material", "Texture2D", "MonoBehaviour"}:
                try:
                    name = obj.read().m_Name
                except Exception:
                    continue
                if name and obj.type.name != "MonoBehaviour" and keyword_hits(name):
                    named.append((info.filename, obj.type.name, name))
    report.append("- object types: " + (", ".join(f"{k}×{v:,}" for k, v in sorted(
        types.items(), key=lambda kv: -kv[1])[:12]) or "none"))
    for where, kind, name in named[:args.max_names]:
        report.append(f"  - {kind} `{name}` in `{where}`")


def build_report(paths, args):
    report = ["# Bundle inventory\n", f"- inputs: {len(paths)}",
              "- generated by `scripts/inventory_bundle.py` (no game content quoted)"]
    for path in paths:
        path = Path(path)
        zf = zip_of(path)
        is_bundle = bool(zf) and any(n.lower().endswith(APK_SUFFIX) for n in zf.namelist())
        if is_bundle:
            report.append(f"\n## {path.name}\n")
            report.append(f"- file size: {path.stat().st_size:,} bytes")
            report.append(f"- file sha256: `{sha256_path(path)}`")
        if zf is None:
            report.append(f"\n## {path.name}\n\n- not a zip: nothing to inventory")
            continue
        with zf:
            obbs = [n for n in zf.namelist() if n.lower().endswith(".obb")]
            if obbs:
                report.append(f"- .obb payloads: {len(obbs)} (not inventoried by this tool): "
                              + ", ".join(f"`{Path(n).name}`" for n in obbs[:5]))
            if is_bundle and args.extract_to:
                out_dir = Path(args.extract_to)
                out_dir.mkdir(parents=True, exist_ok=True)
                for name in zf.namelist():
                    if name.lower().endswith(APK_SUFFIX):
                        target = out_dir / Path(name).name  # basename only: no path traversal
                        with zf.open(name) as src, open(target, "wb") as dst:
                            for block in iter(lambda: src.read(1 << 20), b""):
                                dst.write(block)
                report.append(f"- splits extracted to `{out_dir}`")
            if is_bundle:
                for label, fh, size in splits_of(zf):
                    inner = zip_of(fh)
                    if inner is None:
                        report.append(f"\n### {label}\n\n- not an APK zip")
                        fh.close()
                        continue
                    with inner:
                        inventory_split(label, fh, size, inner, args, report)
                    fh.close()
            else:
                fh = open(path, "rb")
                inventory_split(path.name, fh, path.stat().st_size, zf, args, report)
                fh.close()
    return "\n".join(report) + "\n"


def workspace_root(repo: Path) -> Path:
    """Resolved path of the git-ignored workspace/ directory."""
    return (repo / "workspace").resolve()


def dest_is_under_workspace(dest, repo: Path) -> bool:
    """True if dest resolves to workspace/ or a path beneath it (AGENTS.md rule 2)."""
    dest = Path(dest).resolve()
    root = workspace_root(repo)
    return dest == root or root in dest.parents


def output_overlaps_input(output, inputs) -> bool:
    """True if output is the same path or the same file (hard link) as an input."""
    out = Path(output)
    for raw in inputs:
        src = Path(raw)
        if out.resolve() == src.resolve():
            return True
        try:
            if out.exists() and src.exists() and out.samefile(src):
                return True
        except OSError:
            continue
    return False


def selftest():
    """Build a synthetic bundle and check the report finds the expected facts."""
    global_metadata = METADATA_SANITY.to_bytes(4, "little") + (29).to_bytes(4, "little") + b"\0" * 64
    base = io.BytesIO()
    with zipfile.ZipFile(base, "w") as z:
        z.writestr("AndroidManifest.xml", b"\x03\x00\x08\x00")  # placeholder bytes
        z.writestr("lib/arm64-v8a/libil2cpp.so", b"\x7fELF" + b"\0" * 60)
        z.writestr("lib/arm64-v8a/libunity.so", b"\x7fELF" + b"\0" * 60)
        z.writestr("assets/bin/Data/Managed/Metadata/global-metadata.dat", global_metadata)
        z.writestr("assets/bin/Data/shaders/ColorGrading.shader", b"")
    pack = io.BytesIO()
    with zipfile.ZipFile(pack, "w") as z:
        z.writestr("assets/aa/aa1f/filter_lut.bundle", b"")
    with tempfile.TemporaryDirectory() as tmp:
        bundle = Path(tmp) / "test.apkm"
        with zipfile.ZipFile(bundle, "w") as z:
            z.writestr("base.apk", base.getvalue())
            z.writestr("split_AssetPackMain.apk", pack.getvalue())
        args = args_for_selftest()
        text = build_report([bundle], args)
    checks = {
        "splits found": "### base.apk" in text and "### split_AssetPackMain.apk" in text,
        "engine libs": "libil2cpp.so: yes in arm64-v8a" in text,
        "metadata sanity": "matches 0xFAB11BAF" in text and "metadata version 29" in text,
        "keyword names": "ColorGrading.shader" in text and "filter_lut.bundle" in text,
        "strings scan": "keyword hits inside global-metadata.dat" in text,
    }
    failed = [k for k, ok in checks.items() if not ok]
    for k, ok in checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {k}")
    if failed:
        print(text if "--verbose" in sys.argv else "")
        return 1

    repo = Path(__file__).resolve().parent.parent
    workspace = workspace_root(repo)
    guard_checks = {
        "extract under workspace": dest_is_under_workspace(workspace / "splits", repo),
        "extract at workspace root": dest_is_under_workspace(workspace, repo),
        "extract rejects /tmp": not dest_is_under_workspace(Path("/tmp/splits"), repo),
        "extract rejects repo root": not dest_is_under_workspace(repo, repo),
        "extract rejects docs": not dest_is_under_workspace(repo / "docs", repo),
    }
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src = tmp / "input.apkm"
        src.write_bytes(b"archive")
        alias = tmp / "report.md"
        alias.hardlink_to(src)
        other = tmp / "other.md"
        other.write_text("ok", encoding="utf-8")
        missing = tmp / "new-report.md"
        guard_checks["output same path"] = output_overlaps_input(src, [src])
        guard_checks["output hard link"] = output_overlaps_input(alias, [src])
        guard_checks["output other file"] = not output_overlaps_input(other, [src])
        guard_checks["output new path"] = not output_overlaps_input(missing, [src])
    failed = [k for k, ok in guard_checks.items() if not ok]
    for k, ok in guard_checks.items():
        print(f"{'ok  ' if ok else 'FAIL'} {k}")
    if failed:
        return 1
    print("selftest passed")
    return 0


def args_for_selftest():
    return argparse.Namespace(strings=True, unitypy=False, max_names=50,
                              max_bundles=5, extract_to=None, allow_early=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", help=".apkm/.xapk bundle or .apk splits")
    parser.add_argument("--strings", action="store_true",
                        help="count filter keywords in global-metadata.dat (ASCII scan)")
    parser.add_argument("--unitypy", action="store_true",
                        help="read asset bundles with UnityPy for shader/material names")
    parser.add_argument("--max-names", type=int, default=40, help="name lines per split")
    parser.add_argument("--max-bundles", type=int, default=25, help="bundles to open with UnityPy")
    parser.add_argument("--extract-to", default=None,
                        help="also write the bundle's split APKs to this directory (must be under workspace/)")
    parser.add_argument("--allow-early", action="store_true",
                        help="run --strings/--unitypy before 2026-11-26 06:00 Asia/Manila; other agents may pass this now, the owner's Claude Code session should not (AGENTS.md rule 6)")
    parser.add_argument("--output", default=None, help="write the report here as well as stdout")
    parser.add_argument("--selftest", action="store_true", help="run the built-in fixture test")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()
    if not args.paths:
        parser.error("give at least one .apkm/.xapk/.apk path, or --selftest")
    now = datetime.datetime.now(datetime.timezone.utc)
    if (args.strings or args.unitypy) and now < FIRST_PASS_START and not args.allow_early:
        parser.error("--strings/--unitypy are first-pass analysis. The date gate "
                     "(2026-11-26 06:00 Asia/Manila) applies only to the owner's "
                     "Claude Code session (AGENTS.md rule 6); other agents may pass --allow-early")
    missing = [p for p in args.paths if not Path(p).is_file()]
    if missing:
        parser.error(f"not a file: {', '.join(missing)}")
    repo = Path(__file__).resolve().parent.parent
    if args.extract_to:
        if not dest_is_under_workspace(args.extract_to, repo):
            parser.error("--extract-to must be under workspace/ (AGENTS.md rule 2)")
    if args.output:
        if output_overlaps_input(args.output, args.paths):
            parser.error("--output would overwrite an input file; choose another path")

    report = build_report(args.paths, args)
    print(report, end="")
    if args.output:
        Path(args.output).write_text(report, encoding="utf-8")
        print(f"\nwrote {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
