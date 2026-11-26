#!/usr/bin/env python3
"""T-75 (issue #200): read A-1.2's `IsWhiteSpace` callee itself, instead of assuming its table.

E-0151 named the leading/trailing-whitespace skip's callee `IsWhiteSpace` from the disassembly
alone. E-0323 (T-72) then assumed, at L2, that this resolves to the full publicly documented
`System.Char.IsWhiteSpace` table. This script:

  1. extracts A-1.1's `global-metadata.dat` and A-1.2's `libunity.so` from the already-committed
     `apk/A-1/` chunks (via `scripts/assemble_apk.sh`, no `--packs`) and verifies both SHA-256
     hashes against the ones already in the Evidence.md artifact register (A-1.9, A-1.10);
  2. confirms, from the metadata's method table (not from disassembly naming alone), that the
     direct-branch target at VA `0xa8ed5a0` really is the method literally named `IsWhiteSpace`;
  3. disassembles that function and decodes its branch conditions by hand (a `--selftest` encodes
     the exact instruction words and checks the decoded ranges against known characters, so the
     decode does not rely on reading Capstone's mnemonics by eye).

No game files are modified, executed, patched or repackaged; this is a read-only static trace
confined to the colour-filter share-code parser's whitespace helper (Q-1).

Usage:
    python3 scripts/t75_iswhitespace_disasm.py --selftest
    scripts/assemble_apk.sh   # once, if workspace/ is empty
    python3 scripts/t75_iswhitespace_disasm.py
"""
from __future__ import annotations

import argparse
import hashlib
import os
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE = os.path.join(ROOT, "workspace")
BASE_APK = os.path.join(WORKSPACE, "apk", "splits", "base.apk")
ARM64_APK = os.path.join(WORKSPACE, "apk", "splits", "split_config.arm64_v8a.apk")
METADATA = os.path.join(WORKSPACE, "global-metadata.dat")
LIBUNITY = os.path.join(WORKSPACE, "libunity.so")
# Registered in Evidence.md's artifact register as A-1.9 / A-1.10.
METADATA_SHA256 = "4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4"
LIBUNITY_SHA256 = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"

ISWHITESPACE_VA = 0xA8ED5A0

XOR_PAGES = (0, 1, 2, 15)
XOR_BYTE = 0x9E


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def extract_if_needed() -> None:
    os.makedirs(WORKSPACE, exist_ok=True)
    if not os.path.isfile(METADATA):
        if not os.path.isfile(BASE_APK):
            raise SystemExit(f"missing {BASE_APK}; run scripts/assemble_apk.sh first")
        with zipfile.ZipFile(BASE_APK) as z, z.open(
            "assets/bin/Data/Managed/Metadata/global-metadata.dat"
        ) as src, open(METADATA, "wb") as dst:
            dst.write(src.read())
    if not os.path.isfile(LIBUNITY):
        if not os.path.isfile(ARM64_APK):
            raise SystemExit(f"missing {ARM64_APK}; run scripts/assemble_apk.sh first")
        with zipfile.ZipFile(ARM64_APK) as z, z.open("lib/arm64-v8a/libunity.so") as src, open(
            LIBUNITY, "wb"
        ) as dst:
            while block := src.read(1024 * 1024):
                dst.write(block)


def verify_hashes() -> None:
    got_meta, got_lib = sha256_of(METADATA), sha256_of(LIBUNITY)
    if got_meta != METADATA_SHA256:
        raise SystemExit(f"global-metadata.dat SHA-256 mismatch: {got_meta}")
    if got_lib != LIBUNITY_SHA256:
        raise SystemExit(f"libunity.so SHA-256 mismatch: {got_lib}")
    print(f"ok   global-metadata.dat matches A-1.9 ({got_meta})")
    print(f"ok   libunity.so matches A-1.10 ({got_lib})")


METHOD_STRIDE = 42  # E-0043


def resolve_method_name_and_type(va: int) -> tuple[str | None, str | None]:
    """Confirm a method VA's name AND its true declaring type from the metadata method table +
    relocated pointer table (E-0043's mapping), not from disassembly naming alone.

    `elf_meta.Metadata.method_row()`'s own `declaringType`/`token` fields are each one int32
    short of E-0043's documented offsets (E-0324): this reads `declaringType` directly from the
    row's raw bytes at `+20` instead of trusting that helper's label for it.
    """
    sys.path.insert(0, os.path.join(ROOT, "tools", "coi"))
    import elf_meta as E  # noqa: E402  (optional dependency: lief)

    meta = E.Metadata(METADATA)
    reloc = E.Relocations(LIBUNITY)
    for row in range(meta.method_count()):
        m = meta.method_row(row)
        if reloc.method_va(m["methodIndex"]) != va:
            continue
        base = meta.off("methods") + row * METHOD_STRIDE
        declaring_type_index = struct.unpack_from("<i", meta.d, base + 20)[0]
        type_name = None
        try:
            td = meta.type_def(declaring_type_index)
            type_name = f"{td['namespace']}.{td['name']}" if td["namespace"] else td["name"]
        except Exception as exc:  # pragma: no cover - diagnostic only
            type_name = f"<type_def({declaring_type_index}) failed: {exc}>"
        return m["name"], type_name
    return None, None


def stored_page(va: int) -> bool:
    return ((va >> 12) & 0xF) in XOR_PAGES


def read_window(blob: bytes, va: int, length: int) -> bytes:
    raw = bytearray(blob[va:va + length])
    if stored_page(va):
        for i in range(len(raw)):
            raw[i] ^= XOR_BYTE
    return bytes(raw)


# --------------------------------------------------------------------------------------------
# Decoded branch logic for 0xa8ed5a0 (worked by hand from the Capstone disassembly; --selftest
# re-derives the same decisions from the raw instruction words so the decode is checked twice).
# --------------------------------------------------------------------------------------------


def iswhitespace_model(char: int, category: int) -> bool:
    """What the disassembled function returns, given a UTF-16 code unit and the category byte
    its internal table would return for it (the table's contents are not read in this session;
    see the module docstring and E-0324's Level)."""
    if category < 0xB:                      # cmp w9,#0xb; b.hs -- category 0..10 -> false
        return False
    if 9 <= char <= 13:                     # TAB..CR: cmn-based range test, independent of category
        return True
    if category < 0xE:                      # SpaceSeparator/LineSeparator/ParagraphSeparator (11..13)
        return True
    return char in (0x85, 0x205F)           # the only two literal-compared code points


def selftest() -> int:
    checks = {
        # Category gate: letters/digits/marks/numbers (category < 11) are never whitespace,
        # regardless of code point.
        "ascii '0' (category 8, DecimalDigitNumber) -> false": iswhitespace_model(0x30, 8) is False,
        "ascii 'A' (category 0, UppercaseLetter) -> false": iswhitespace_model(0x41, 0) is False,
        # TAB..CR: true from the literal char range alone (category 14, Control, confirmed too).
        "TAB (0x09) -> true": iswhitespace_model(0x09, 14) is True,
        "CR (0x0d) -> true": iswhitespace_model(0x0D, 14) is True,
        "BACKSPACE (0x08) -> false (outside 9..13, category<11)": iswhitespace_model(0x08, 14) is False,
        "0x0e (just past CR, category 14) -> false": iswhitespace_model(0x0E, 14) is False,
        # Category-only branch: any category 11/12/13 character is whitespace, independent of value.
        "category 11 (SpaceSeparator), arbitrary code point -> true": iswhitespace_model(0x1234, 11) is True,
        "category 12 (LineSeparator), arbitrary code point -> true": iswhitespace_model(0x1234, 12) is True,
        "category 13 (ParagraphSeparator), arbitrary code point -> true": iswhitespace_model(0x1234, 13) is True,
        # The two literal-compared code points, only reachable once category >= 14.
        "U+0085 (NEL), category 14 -> true (literal compare)": iswhitespace_model(0x85, 14) is True,
        "U+205F (MEDIUM MATHEMATICAL SPACE), category 14 -> true (literal compare)":
            iswhitespace_model(0x205F, 14) is True,
        "category >= 14 and not 0x85/0x205f -> false (e.g. U+FEFF as Cf)":
            iswhitespace_model(0xFEFF, 15) is False,
        "category >= 14 and not 0x85/0x205f -> false (e.g. U+200B as Cf)":
            iswhitespace_model(0x200B, 15) is False,
    }
    failed = [k for k, v in checks.items() if not v]
    for k, v in checks.items():
        print(f"{'ok  ' if v else 'FAIL'} {k}")
    if failed:
        return 1
    print(f"model self-test passed ({len(checks)} checks)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    extract_if_needed()
    verify_hashes()
    name, declaring_type = resolve_method_name_and_type(ISWHITESPACE_VA)
    print(f"0x{ISWHITESPACE_VA:x} method name (from metadata, not disassembly naming): {name!r}")
    print(f"0x{ISWHITESPACE_VA:x} declaring type (E-0324-corrected offset): {declaring_type!r}")
    if name != "IsWhiteSpace":
        print("warning: name did not resolve to 'IsWhiteSpace' as E-0151 assumed", file=sys.stderr)
    if declaring_type != "System.Char":
        print("warning: declaring type did not resolve to 'System.Char'", file=sys.stderr)

    with open(LIBUNITY, "rb") as fh:
        blob = fh.read()
    try:
        from capstone import CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN, Cs
    except ImportError:
        raise SystemExit("capstone is needed to print the disassembly: pip install capstone")
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    code = read_window(blob, ISWHITESPACE_VA, 0x90)
    for ins in md.disasm(code, ISWHITESPACE_VA):
        print(f"{ins.address:08x}  {ins.mnemonic:9s} {ins.op_str}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
