#!/usr/bin/env python3
"""Bounded, all-lane check of A-1's built-in BCGS uniform composition.

Run after scripts/assemble_apk.sh, using a venv with capstone and pyelftools.
Only the named colour-filter windows are decoded with the established E-0061
rule. No general native scan, game execution or decoded file output is performed.
The three null guards are explicit NON-NULL preconditions, not ignored branches.
The alternate implementation selected before this window is NOT analysed.
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPLIT_HASH = "121eb9b7e64c2103bdc6cb7a932e08b6f58406cac95ca20479f13a080cffafef"
BANDS = {0x28: "dark", 0x30: "middle", 0x38: "bright"}
CALLS = {0x9983720: "raw", 0x998337c: "master", 0xaac088c: "subtract",
         0x998320c: "range"}
GUARDS = {0x9983558: 0x99836f4, 0x9983564: 0x9983700, 0x9983588: 0x9983710}


class Unsupported(ValueError):
    pass


def required(value):
    if value is None:
        raise Unsupported("use of unknown or call-clobbered value")
    return value


class LaneTrace:
    """Small instruction interpreter, NOT a general AArch64 symbolic executor.

    Float expressions are strings; master operates on a WHOLE four-lane tuple,
    without assuming it is componentwise or reimplementing its colour maths.
    AAPCS64 low scalar s8..s15 survive calls; other s registers are invalidated.
    x0..x18 are invalidated on calls. Every output byte offset is retained.
    """
    def __init__(self, calls, guards):
        self.calls, self.guards = calls, guards
        self.x = {f"x{i}": None for i in range(31)}
        self.x.update(x21="self", x23="out0", x22="out1", x20="out2", x19="out3")
        self.s = {f"s{i}": None for i in range(32)}
        self.stack, self.outputs, self.preconditions, self.call_log = {}, {}, [], []

    def call(self, target):
        kind = self.calls.get(target)
        if kind is None:
            raise Unsupported(f"unrecognised call {target:#x}")
        values = None
        if kind == "raw":
            band = required(self.x["x0"])
            if band not in BANDS.values():
                raise Unsupported("runtime-key input is not an identified band")
            values = [f"raw({band})[{i}]" for i in range(4)]
        elif kind == "master":
            if self.x["x0"] != "self":
                raise Unsupported("master transform lacks setting object")
            vector = tuple(required(self.s[f"s{i}"]) for i in range(4))
            values = [f"W{vector!r}[{i}]" for i in range(4)]
        elif kind == "subtract":
            values = [f"({required(self.s[f's{i}'])} - {required(self.s[f's{i+4}'])})"
                      for i in range(4)]
        elif kind == "range":
            if self.x["x0"] != "self":
                raise Unsupported("range call lacks setting object")
            values = [f"range[{i}]" for i in range(4)]
        else:
            raise Unsupported(f"unrecognised call summary {kind}")
        for i in list(range(8)) + list(range(16, 32)):
            self.s[f"s{i}"] = None
        for i in range(19):
            self.x[f"x{i}"] = None
        self.s.update({f"s{i}": value for i, value in enumerate(values)})
        self.call_log.append(kind)

    def step(self, ins):
        m, o = ins.mnemonic, ins.op_str
        if m == "bl":
            self.call(int(o.removeprefix("#"), 0))
            return
        if m == "cbz":
            match = re.fullmatch(r"x0, #(0x[0-9a-f]+)", o)
            if (not match or self.guards.get(ins.address) != int(match[1], 0)
                    or self.x["x0"] not in BANDS.values()):
                raise Unsupported("unrecognised branch/precondition")
            self.preconditions.append(self.x["x0"])
            return
        match = re.fullmatch(r"(x\d+), (x\d+|xzr)", o)
        if m == "mov" and match:
            self.x[match[1]] = 0 if match[2] == "xzr" else required(self.x[match[2]])
            return
        match = re.fullmatch(r"(s\d+), (s\d+)", o)
        if m == "fmov" and match:
            self.s[match[1]] = required(self.s[match[2]])
            return
        match = re.fullmatch(r"x0, \[x21, #(0x[0-9a-f]+)\]", o)
        if m == "ldr" and match and self.x["x21"] == "self":
            offset = int(match[1], 0)
            if offset not in BANDS:
                raise Unsupported("unknown setting field")
            self.x["x0"] = BANDS[offset]
            return
        match = re.fullmatch(r"([sx]\d+), ([sx]\d+), \[(sp|x\d+)(?:, #(0x[0-9a-f]+|\d+))?\]", o)
        if m in ("stp", "ldp") and match:
            a, b, base, off = match.groups()
            if a[0] != b[0]:
                raise Unsupported("mixed register widths")
            offset, width = int(off or "0", 0), 4 if a.startswith("s") else 8
            registers = self.s if width == 4 else self.x
            if base == "sp":
                for reg, at in ((a, offset), (b, offset + width)):
                    key = (width, at)
                    if m == "stp":
                        value = required(registers[reg])
                        # Invalidate overlapping values even when a different width was used.
                        for old_width, old_at in list(self.stack):
                            if at < old_at + old_width and old_at < at + width:
                                del self.stack[(old_width, old_at)]
                        self.stack[key] = value
                    else:
                        # Epilogue x restores can be unknown, but any subsequent use fails.
                        registers[reg] = self.stack.get(key)
                        if width == 4:
                            required(registers[reg])
                return
            slot = required(self.x.get(base))
            if m == "stp" and width == 4 and slot in ("out0", "out1", "out2", "out3"):
                for reg, at in ((a, offset), (b, offset + width)):
                    key = (slot, at)
                    if at not in (0, 4, 8, 12) or key in self.outputs:
                        raise Unsupported("overlapping or out-of-range output store")
                    self.outputs[key] = required(registers[reg])
                return
        raise Unsupported(f"unsupported instruction at {ins.address:#x}: {m} {o}")

    def run(self, instructions):
        for ins in instructions:
            self.step(ins)
        expected = {(f"out{i}", offset) for i in range(4) for offset in (0, 4, 8, 12)}
        if self.outputs.keys() != expected:
            raise Unsupported("incomplete output vectors")
        return {f"out{i}": [self.outputs[(f"out{i}", off)] for off in (0, 4, 8, 12)]
                for i in range(4)}


class ScopedImage:
    def __init__(self, split):
        from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
        from elftools.elf.elffile import ELFFile
        with split.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != SPLIT_HASH:
            raise ValueError("A-1.2 archive hash mismatch")
        with zipfile.ZipFile(split) as archive:
            self.data = archive.read("lib/arm64-v8a/libunity.so")
        elf = ELFFile(io.BytesIO(self.data))
        self.loads = [(s["p_vaddr"], s["p_offset"], s["p_filesz"])
                      for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
        self.md = Cs(CS_ARCH_ARM64, CS_MODE_ARM)

    def dis(self, va, size):
        # Only the composition method and its vector-subtraction cross-check.
        if not any(start <= va and va + size <= end for start, end in
                   ((0x9983504, 0x9983694), (0xaac088c, 0xaac08a0))):
            raise ValueError("outside approved colour-math windows")
        for v, off, length in self.loads:
            if v <= va and va + size <= v + length:
                raw = self.data[off + va - v:off + va - v + size]
                decoded = bytes(b ^ (0x9e if ((va + i) & 0xf000) in
                                      (0, 0x1000, 0x2000, 0xf000) else 0)
                                for i, b in enumerate(raw))
                instructions = list(self.md.disasm(decoded, va))
                if sum(i.size for i in instructions) != size:
                    raise Unsupported("incomplete disassembly")
                return instructions
        raise ValueError("unmapped VA")


def native_report(split):
    image = ScopedImage(split)
    # Independently validate the concrete math of the subtraction summary.
    subtraction = image.dis(0xaac088c, 20)
    expected = {("fsub", f"s{i}, s{i}, s{i+4}") for i in range(4)}
    if {(i.mnemonic, i.op_str) for i in subtraction[:-1]} != expected or subtraction[-1].mnemonic != "ret":
        raise Unsupported("subtraction callee no longer matches summary")
    entry = image.dis(0x9983504, 0x50)
    assignments = {i.op_str for i in entry if i.mnemonic == "mov" and i.op_str.startswith("x")}
    if assignments != {"x19, x4", "x20, x3", "x22, x2", "x23, x1", "x21, x0", "x0, x21"}:
        raise Unsupported("entry argument-to-output mapping changed")
    # Bound the conclusion to fallthrough of the entry guard and successful constrain call.
    if [(i.mnemonic, i.op_str) for i in entry[-3:]] != [
            ("b.ge", "#0x9983694"), ("mov", "x0, x21"), ("bl", "#0x9982f88")]:
        raise Unsupported("entry boundary no longer matches preconditions")
    trace = LaneTrace(CALLS, GUARDS)
    outputs = trace.run(image.dis(0x9983554, 0x120))
    raw = lambda band: tuple(f"raw({band})[{i}]" for i in range(4))
    w = lambda band, i: f"W{raw(band)!r}[{i}]"
    expected_outputs = {
        "out0": [w("dark", i) for i in range(4)],
        "out1": [f"({w('middle', i)} - {w('dark', i)})" for i in range(4)],
        "out2": [f"({w('bright', i)} - {w('middle', i)})" for i in range(4)],
        "out3": [f"range[{i}]" for i in range(4)],
    }
    if outputs != expected_outputs:
        raise Unsupported("all-lane composition differs from expected chain")
    if trace.preconditions != ["dark", "middle", "bright"]:
        raise Unsupported("nonnull precondition list changed")
    if trace.call_log != ["raw", "raw", "raw", "master", "master", "master",
                          "subtract", "subtract", "range"]:
        raise Unsupported("call sequence changed")
    return {"artifact": "A-1.2", "scope": "built-in fallthrough path only",
            "preconditions": ["entry guard falls through", "ConstrainKeys returns"]
                             + [f"{band} key non-null" for band in trace.preconditions],
            "call_sequence": trace.call_log, "all_16_lanes_checked": True,
            "subtraction_summary_cross_checked": True, "outputs": outputs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", type=Path,
                        default=ROOT / "workspace/apk/splits/split_config.arm64_v8a.apk")
    args = parser.parse_args()
    print(json.dumps(native_report(args.split), indent=2))


if __name__ == "__main__":
    main()
