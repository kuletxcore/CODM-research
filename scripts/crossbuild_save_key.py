#!/usr/bin/env python3
"""T-86 / issue #218: compare A-1 and A-2 Customize Colour save quantization.

E-0161 / E-0253 established A-1's `SaveToLocal_New` / `SaveColorKeyToPrefs`
truncation toward zero (`float32 × 1000f` then `fcvtzs`). T-63 / T-82
established A-2's load-side `÷1000` chains and codec shape; T-85 established
A-2's `RGBToHSV` inverse parity. This reproducer asks the complementary
save-side question: does the Garena build call its own `RGBToHSV`, build
`1000.0f` in a register, multiply the same four source slots (H, S,
`ColorKey+0x20`, `ColorKey+0x24`), convert with `fcvtzs`, and store four
integers through `SetCurrentPlayerInt`, with `SaveToLocal_New` still doing four
Range `fcvtzs` stores and four `SaveColorKeyToPrefs` calls?

It resolves all methods from each build's own 42-byte metadata rows, reads the
bodies through `scripts/crossbuild_sharecode.py`'s per-build ELF/page reader
(A-2 XOR/relocation rules E-0061 / E-0207 / E-0425), disassembles them with
Capstone, and compares normalized instruction fingerprints plus a pure
`fcvtzs_1000` model. Static, colour-filter-only reads from the git-ignored
assembled code splits (no --packs, no shaders/LUTs/`.pak`, no footage, no
modified client, nothing executed). No game bytes are committed.

Usage:
    workspace/tools/venv/bin/python scripts/crossbuild_save_key.py --selftest
    workspace/tools/venv/bin/python scripts/crossbuild_save_key.py

`--selftest` uses no game files: it checks the float32 bit pattern of 1000.0f,
`fcvtzs_1000` truncation, branch-target parsing and the expected fingerprint
schema.
"""
import hashlib
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

FLOAT_1000_BITS = 0x447A0000
SOURCE_SLOTS = (("sp", 0x1C), ("sp", 0x18), ("x19", 0x20), ("x19", 0x24))
RGB_OUT = (("x1", 0x1C), ("x2", 0x18), ("x3", 0xC))


def f32(x):
    return struct.unpack("<f", struct.pack("<f", float(x)))[0]


def parse_hex(token):
    return int(token[1:], 16) if token.startswith("#0x") else None


def branch_target(op_str):
    for tok in op_str.replace(",", " ").split():
        if tok.startswith("#0x"):
            return int(tok[3:], 16)
    return None


def fingerprint(build, name):
    """Normalized instruction fingerprint for one save body; no absolute VAs."""
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN
    va = build.va_of(name)
    end = build.method_end(va)
    md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
    code = build.read(va, end - va)
    out = {"va": va, "size": end - va, "fcvtzs": 0, "fmul": 0,
           "mov1000": 0, "fmov1000": 0, "fcvtzs_dest": [],
           "sources": [], "rgb_out": [], "targets": {}}
    for i in md.disasm(code, va):
        m, ops = i.mnemonic, [o.strip() for o in i.op_str.split(",")]
        if m == "fcvtzs":
            out["fcvtzs"] += 1
            out["fcvtzs_dest"].append(ops[0])
        elif m == "fmul":
            out["fmul"] += 1
        elif m == "mov" and len(ops) == 2 and parse_hex(ops[1]) == FLOAT_1000_BITS:
            out["mov1000"] += 1
        elif m == "fmov" and len(ops) == 2 and ops[1].startswith("w"):
            out["fmov1000"] += 1
        elif m == "ldr" and ops[0].startswith("s") and "[" in i.op_str:
            mem = i.op_str.split("[", 1)[1].split("]", 1)[0].replace(" ", "")
            parts = mem.split(",")
            if len(parts) == 2:
                base, off = parts[0], parse_hex(parts[1])
                if off is not None and (base, off) in SOURCE_SLOTS:
                    out["sources"].append((base, off))
        elif m == "add" and len(ops) == 3 and ops[0].startswith("x") and ops[1] == "sp":
            off = parse_hex(ops[2])
            if off is not None and (ops[0], off) in RGB_OUT:
                out["rgb_out"].append((ops[0], off))
        elif m in ("bl", "b"):
            t = branch_target(i.op_str)
            if t is None:
                continue
            for nm in build.v2n.get(t, []):
                if nm in ("RGBToHSV", "SaveColorKeyToPrefs", "SetCurrentPlayerInt"):
                    out["targets"].setdefault(nm, []).append(t)
    for k in ("fcvtzs_dest", "sources", "rgb_out"):
        out[k] = tuple(out[k])
    out["targets"] = {k: tuple(v) for k, v in out["targets"].items()}
    return out


def summary(fp, name):
    """Fingerprint without absolute VAs; `rgb_out` is meaningful only in the key method."""
    keys = ("fcvtzs", "fmul", "mov1000", "fmov1000", "fcvtzs_dest", "sources", "rgb_out")
    if name == "SaveToLocal_New":
        keys = keys[:-1]        # an unrelated sp-relative add appears only in A-2's longer body
    return {k: fp[k] for k in keys} | {
        "target_counts": {k: len(v) for k, v in fp["targets"].items()}
    }


def assert_targets(tag, name, fp, build):
    if name == "SaveColorKeyToPrefs":
        rgb = fp["targets"].get("RGBToHSV", ())
        assert len(rgb) == 1 and rgb[0] == build.va_of("RGBToHSV"), (tag, name, rgb)
        ints = fp["targets"].get("SetCurrentPlayerInt", ())
        assert len(ints) == 4 and all(t in build.name2va["SetCurrentPlayerInt"] for t in ints), \
            (tag, name, ints)
        assert fp["sources"] == SOURCE_SLOTS, (tag, name, fp["sources"])
        assert set(fp["rgb_out"]) == set(RGB_OUT), (tag, name, fp["rgb_out"])
        assert set(fp["fcvtzs_dest"]) == {"w2"}, (tag, name, fp["fcvtzs_dest"])
    else:
        calls = fp["targets"].get("SaveColorKeyToPrefs", ())
        assert len(calls) == 4 and all(t == build.va_of("SaveColorKeyToPrefs") for t in calls), \
            (tag, name, calls)
        ints = fp["targets"].get("SetCurrentPlayerInt", ())
        assert len(ints) == 6 and all(t in build.name2va["SetCurrentPlayerInt"] for t in ints), \
            (tag, name, ints)
        assert "RGBToHSV" not in fp["targets"], (tag, name, "unexpected RGBToHSV")


def full_run():
    import crossbuild_sharecode as C
    import brcolorlab_state_audit as M
    assert struct.unpack("<I", struct.pack("<f", 1000.0))[0] == FLOAT_1000_BITS
    builds = {t: C.Build(t, *C.extract(t)) for t in ("A-1", "A-2")}
    for tag, b in builds.items():
        print("%s libunity.so sha256 %s" % (tag, hashlib.sha256(b.so).hexdigest()))
        print("%s metadata sha256   %s" % (tag, hashlib.sha256(b.meta).hexdigest()))
    fingerprints = {}
    for tag, b in builds.items():
        for name in ("SaveColorKeyToPrefs", "SaveToLocal_New"):
            fp = fingerprint(b, name)
            fingerprints[(tag, name)] = fp
            assert_targets(tag, name, fp, b)
            print("%s %s %#x (%d bytes): fcvtzs=%d fmul=%d 1000f=%d/%d ints=%d" % (
                tag, name, fp["va"], fp["size"], fp["fcvtzs"], fp["fmul"],
                fp["mov1000"], fp["fmov1000"],
                len(fp["targets"].get("SetCurrentPlayerInt", ()))))
    for name in ("SaveColorKeyToPrefs", "SaveToLocal_New"):
        s1 = summary(fingerprints[("A-1", name)], name)
        s2 = summary(fingerprints[("A-2", name)], name)
        assert s1 == s2, (name, s1, s2)
        print("%s normalized fingerprint: A-1 == A-2 %s" % (name, s1))
    print("RGBToHSV BL resolves to each build's own inverse: A-1 %#x, A-2 %#x" % (
        fingerprints[("A-1", "SaveColorKeyToPrefs")]["targets"]["RGBToHSV"][0],
        fingerprints[("A-2", "SaveColorKeyToPrefs")]["targets"]["RGBToHSV"][0]))
    # Pure model: the same instruction chain produces the same stored integers.
    model_cases = ((f32(0.0099999905), 9), (0.125, 125), (1.0, 1000), (-0.188, -188))
    print("pure fcvtzs_1000 model: " + ", ".join(
        "%r -> %d" % (x, M.fcvtzs_1000(x)) for x, _ in model_cases))
    for x, want in model_cases:
        assert M.fcvtzs_1000(x) == want, (x, M.fcvtzs_1000(x), want)
    print("A-2 uses a longer prologue and different registers but the same save quantizer.")
    print("All cross-build save-key checks passed.")


def selftest():
    import brcolorlab_state_audit as M
    assert struct.unpack("<I", struct.pack("<f", 1000.0))[0] == FLOAT_1000_BITS
    assert f32(0.1 + 0.2) != 0.3
    assert parse_hex("#0x447a0000") == FLOAT_1000_BITS
    assert branch_target("w8, #0x52dc5bc") == 0x52DC5BC
    assert M.fcvtzs_1000(f32(0.0099999905)) == 9
    assert M.fcvtzs_1000(0.125) == 125
    assert M.fcvtzs_1000(1.0) == 1000
    assert M.fcvtzs_1000(-0.188) == -188       # trunc toward zero, not floor
    assert SOURCE_SLOTS == (("sp", 0x1C), ("sp", 0x18), ("x19", 0x20), ("x19", 0x24))
    assert set(RGB_OUT) == {("x1", 0x1C), ("x2", 0x18), ("x3", 0xC)}
    print("selftest passed (no game files read): 1000f bits, fcvtzs, targets, schema")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    full_run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
