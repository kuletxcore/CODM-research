#!/usr/bin/env python3
"""Who writes `_ExposueOffsetValue`, the constant Uber adds to `_CameraExposure`? (T-52 / E-0234)

Usage:
  scripts/assemble_apk.sh                       # once, to get workspace/apk/splits/
  python3 -m venv workspace/tools/venv && workspace/tools/venv/bin/pip install lief capstone
  workspace/tools/venv/bin/python scripts/exposure_offset_trace.py

Uber's grade block multiplies the graded colour by `max(_ExposueOffsetValue + _CameraExposure, 0)`
(E-0050, E-0208), and E-0187 left open which of those two uniforms carries the CPU exposure
that E-0059/E-0187 compute. This script answers that from A-1 without executing anything:

  1. `_ExposueOffsetValue` occurs exactly once in the whole code split — as a metadata string
     literal (A-1.9) — and never as ASCII in `libunity.so`. So its only users are the IL2CPP
     methods that load that literal slot; there is no native engine writer.
  2. That literal slot (VA 0x1059f6c0) is loaded from an `adrp`+`ldr` pair in exactly three
     places in the `il2cpp` section: two `Shader.SetGlobalFloat(string, float)` calls and one
     read-only log site. The two writers are `GameEngine.WeaponFireComponent_Annihilator`'s
     `SetSpecial` (writes the `.rodata` float at 0x3be890 = -0.3f) and `OnDeactive` (writes 0.0).
  3. It is absent from the `ShaderIDs` static-field fill (`.cctor` 0xb227594), which is where the
     post-effect property names get their cached `Shader.PropertyToID` ints. `_CameraExposure` is
     cached there at static-field offset +0x54 (its neighbour `_TempLobbyDofRT` lands on +0x50),
     and `SetExposureParam` (0xb8149ec) uploads its value through exactly that slot.

Everything printed is a name, an address or one instruction; the binaries stay in `workspace/`
(rule 2). Nothing here patches, runs or repacks anything.

Asserts make a drift in any of the above fail loudly instead of printing a plausible answer.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bcgs_uniforms as B  # noqa: E402  (Bin: metadata + il2cpp section + E-0061 page rule)

# E-0062 literal plumbing
LIT_STR = 0x82610
LIT_TABLE = 0x108

# the three names this trace is about (slot VAs = addresses the code loads the literal from)
SLOT_OFFSET_VALUE = 0x1059f6c0   # _ExposueOffsetValue
SLOT_CAM_EXPOSURE = 0x105d13d0   # _CameraExposure
SLOT_CAM_EXPOSURE_TEX = 0x105d13d8

# code sites
SET_SPECIAL = 0x69b3a94          # GameEngine.WeaponFireComponent_Annihilator.SetSpecial
ON_DEACTIVE = 0x69b40a8          # ...OnDeactive
SET_EXPOSURE_PARAM = 0xb8149ec   # CODPostEffectChain.SetExposureParam (second copy)
SHADER_IDS_CCTOR = 0xb227594     # ShaderIDs .cctor
SET_GLOBAL_FLOAT_STR = 0xaaaa1bc  # UnityEngine.Shader.SetGlobalFloat(string, float)
SET_GLOBAL_FLOAT_ID = 0xaaaa1fc   # UnityEngine.Shader.SetGlobalFloat(int, float)

RODATA_OFFSET_VALUE = 0x3be890    # the float SetSpecial uploads
STATIC_FIELD_CAM_EXPOSURE = 0x54  # ShaderIDs static-field offset holding PropertyToID("_CameraExposure")


def literal_table_entries(meta):
    """(value, string) for every usable entry of the string-literal table (E-0062)."""
    out, v, o = [], 0, LIT_TABLE
    while o + 8 <= LIT_STR:
        length, doff = struct.unpack_from("<II", meta, o)
        if 0 < length < 80:
            out.append((v, meta[LIT_STR + doff:LIT_STR + doff + length].decode("latin1")))
        o += 8
        v += 1
    return out


def adrp_xrefs(b, target):
    """Every `adrp`+`[base, #off]` pair in the il2cpp section whose computed address is `target`."""
    import capstone
    import re
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    words = memoryview(b.code).cast("I")
    page = target & ~0xFFF
    hits = []
    for i, w in enumerate(words):
        if (w & 0x9F000000) != 0x90000000:          # ADRP
            continue
        rd = w & 0x1F
        imm = (((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3)
        if imm & (1 << 20):
            imm -= 1 << 21
        pc = b.base + 4 * i
        if (pc & ~0xFFF) + (imm << 12) != page:
            continue
        for ins in md.disasm(b.read(pc, 0x30), pc):
            for mo in re.finditer(r"\[[xw]%d(?:, #(0x[0-9a-f]+|\d+))?\]" % rd, ins.op_str):
                off = int(mo.group(1), 0) if mo.group(1) else 0
                if page + off == target:
                    hits.append((pc, ins.mnemonic, ins.op_str))
            if ins.address > pc + 0x2C:
                break
    return hits


def calls_to(b, target, code_only=True):
    """Direct `bl` call sites of `target` (indirect dispatch is invisible to this, by design)."""
    words = memoryview(b.code).cast("I")
    out = []
    for i, w in enumerate(words):
        if (w & 0xFC000000) != 0x94000000:          # BL
            continue
        imm = w & 0x03FFFFFF
        if imm & 0x02000000:
            imm -= 0x04000000
        pc = b.base + 4 * i
        if pc + imm * 4 == target:
            out.append(pc)
    return out


def main():
    b = B.Bin()
    print("artifact A-1.9 global-metadata.dat / A-1.10 libunity.so")

    # 1. the name is metadata-only
    meta_hits = [v for v, s in literal_table_entries(b.meta) if s == "_ExposueOffsetValue"]
    so_bytes = open(B.SO, "rb").read()
    so_hits = so_bytes.count(b"_ExposueOffsetValue")
    print("  literal-table entries named _ExposueOffsetValue: %d %s" % (len(meta_hits), meta_hits))
    print("  occurrences of the ASCII name in libunity.so:    %d" % so_hits)
    assert meta_hits == [64242], "literal index moved"
    assert so_hits == 0, "a native writer exists; this trace no longer covers every writer"

    # 2. every reference to the literal slot
    refs = adrp_xrefs(b, SLOT_OFFSET_VALUE)
    print("  adrp+ldr references to slot %#x: %d" % (SLOT_OFFSET_VALUE, len(refs)))
    for pc, m, ops in refs:
        print("    %#x  %-4s %-22s in %s" % (pc, m, ops, b.name_at(b.owner_of(pc))))
    assert len(refs) == 3, "unexpected reference count"
    sites = sorted(pc for pc, _, _ in refs)
    assert sites == [0x69b3b30, 0x69b40ec, 0xa44f9a0], [hex(x) for x in sites]

    # 3. the two writers, and the value they upload
    import capstone
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)

    special = list(md.disasm(b.read(0x69b3b30, 0x20), 0x69b3b30))
    ops = ["%s %s" % (i.mnemonic, i.op_str) for i in special]
    print("  SetSpecial %#x:" % SET_SPECIAL)
    for o in ops:
        print("    " + o)
    assert ops[0] == "adrp x8, #0x1059f000", ops[0]
    assert ops[3] == "ldr x1, [x8, #0x6c0]", ops[3]
    assert ops[4] == "adrp x8, #0x3be000" and ops[5] == "ldr s0, [x8, #0x890]", ops[4:6]
    assert special[6].mnemonic == "bl" and int(special[6].op_str[1:], 16) == SET_GLOBAL_FLOAT_STR
    value = struct.unpack("<f", b.raw(RODATA_OFFSET_VALUE, 4))[0]
    print("    -> Shader.SetGlobalFloat(\"_ExposueOffsetValue\", %#x = %r)" % (
        struct.unpack("<I", b.raw(RODATA_OFFSET_VALUE, 4))[0], round(value, 6)))
    assert abs(value + 0.3) < 1e-7, value

    deactive = ["%s %s" % (i.mnemonic, i.op_str) for i in md.disasm(b.read(0x69b40e8, 0x1C), 0x69b40e8)]
    print("  OnDeactive %#x:" % ON_DEACTIVE)
    for o in deactive:
        print("    " + o)
    assert deactive[0] == "movi d0, #0000000000000000", deactive[0]
    assert "ldr x1, [x8, #0x6c0]" in deactive
    print("    -> Shader.SetGlobalFloat(\"_ExposueOffsetValue\", 0.0f)")

    # 4. the exposure path uses the cached int of _CameraExposure, not this name
    cctor = ["%s %s" % (i.mnemonic, i.op_str) for i in md.disasm(b.read(0xb2278a8, 0x38), 0xb2278a8)]
    print("  ShaderIDs .cctor %#x:" % SHADER_IDS_CCTOR)
    for o in cctor:
        print("    " + o)
    assert cctor[2] == "ldr x19, [x9, #0x3d0]", cctor[2]           # the _CameraExposure literal
    assert cctor[4] == "str w0, [x8, #0x50]", cctor[4]             # .. and _TempLobbyDofRT before it
    assert cctor[11] == "ldr x19, [x9, #0x3d8]", cctor[11]         # the _CameraExposureTexture literal
    assert cctor[13] == "str w0, [x8, #0x%x]" % STATIC_FIELD_CAM_EXPOSURE, cctor[13]

    sep = ["%s %s" % (i.mnemonic, i.op_str) for i in md.disasm(b.read(0xb814ae0, 0x18), 0xb814ae0)]
    print("  SetExposureParam %#x:" % SET_EXPOSURE_PARAM)
    for o in sep:
        print("    " + o)
    assert sep[4] == "ldr w1, [x8, #0x%x]" % STATIC_FIELD_CAM_EXPOSURE, sep[4]
    assert sep[5].startswith("bl #0xaaaa1fc"), sep[5]            # Shader.SetGlobalFloat(int, float)
    print("    -> Shader.SetGlobalFloat(ShaderIDs._CameraExposure, gain)")

    # 5. dispatch: SetSpecial is reached only from OnActive; OnDeactive has no direct bl caller
    special_callers = calls_to(b, SET_SPECIAL)
    deactive_callers = calls_to(b, ON_DEACTIVE)
    print("  direct callers of SetSpecial:  %s" % [hex(p) + " in " + str(b.name_at(b.owner_of(p))) for p in special_callers])
    print("  direct callers of OnDeactive:  %s" % [hex(p) for p in deactive_callers])
    assert len(special_callers) == 1 and b.name_at(b.owner_of(special_callers[0])) == "OnActive"
    assert deactive_callers == []

    print("OK: _ExposueOffsetValue is written only by the Annihilator component (-0.3f on "
          "OnActive, 0.0f on OnDeactive); the CPU exposure reaches Uber as _CameraExposure "
          "(ShaderIDs static +0x%x)." % STATIC_FIELD_CAM_EXPOSURE)


if __name__ == "__main__":
    main()
