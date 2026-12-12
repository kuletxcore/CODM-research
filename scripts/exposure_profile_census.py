#!/usr/bin/env python3
"""E-0533..E-0535: read every CODPostEffectProfile's ExposureSetting and CSAEConfig from A-1's Main pack.

Rebuilds files from `AssetBundle_base_0.pak` nodes (E-0220 layout: node = u32 self, u32 link,
u32 node_size, key8; tag 0x10, u32 len, 04000300, u32 blocksize, Oodle payload of len-8 bytes;
the last 16 bytes of the node are filekey8 + u64 blockidx), decodes each block with pyooz 0.0.8
(AGENTS.md tool row), and finds profile bodies by the default ACES anchor (aces_a..d == aces_pack,
E-0214). Word layout: E-0188 (BCGS 0-33, Exposure 34.., ACES 65+4(k-2)..; keyframes are 4 words).
CSAEConfig starts at word 166+4(k-2) (E-0223). Prints numbers only; writes nothing.

Usage (pack unzipped into workspace/packs/main by `unzip split_AssetPackMain.apk 'assets/AssetBundle/base/*'`):
  workspace/tools/venv/bin/python -I scripts/exposure_profile_census.py [--pak PATH] [name-regex]
--pak reads another pack of the same layout (E-0536: A-2's Main and Patch1 `AssetBundle_base_0.pak`).
"""
import re
import struct
import sys
from pathlib import Path

import ooz  # pyooz 0.0.8

ROOT = Path(__file__).resolve().parents[1]
PAK = ROOT / "workspace/packs/main/assets/AssetBundle/base/AssetBundle_base_0.pak"
ACES = struct.pack("<f", 17.928499)
EXP = ["enabled", "exposureEV", "noTargetCamEV", "useRealCameraParameter", "shutter", "ISO", "aperture",
       "m_UseAutoExposure", "neutralGrey", "maxDynamicEv", "minDynamicEv", "lit2darkSpeed", "dark2litSpeed",
       "probeForwardDistance", "probeHitBackwardOffset", "forwardDist", "checkInterval",
       "previewWithLightprobeInEditor", "isUseCurve"]
CSAE = ["enabled", "targetMidGrey", "lowPercent", "highPercent", "minEV", "maxEV", "compensation",
        "speedDown", "speedUp", "fixedEyeAdaptation", "isDebugEV", "DebugValue", "CalcInGamma", "isUseCurMapping"]
INTS = {"enabled", "useRealCameraParameter", "m_UseAutoExposure", "previewWithLightprobeInEditor", "isUseCurve",
        "fixedEyeAdaptation", "isDebugEV", "CalcInGamma", "isUseCurMapping"}


def walk(d):
    blocks, o = {}, 0x1A000
    while o + 0x24 <= len(d):
        self_, _, ns = struct.unpack_from("<III", d, o)
        if self_ != o or ns == 0:
            o += 8
            continue
        tag, ln = struct.unpack_from("<II", d, o + 0x14)
        if tag == 0x10:
            bs = struct.unpack_from("<I", d, o + 0x20)[0]
            bi = struct.unpack_from("<Q", d, o + ns - 8)[0]
            blocks.setdefault(d[o + ns - 16:o + ns - 8], {})[bi] = (o + 0x24, ln - 8, bs)
        o += ns
    return blocks


def curve(b, s, w):
    n = struct.unpack_from("<i", b, s + 4 * w)[0]
    keys = [struct.unpack_from("<4f", b, s + 4 * (w + 1 + 4 * j)) for j in range(n)]
    return keys, w + 1 + 4 * n + 3  # + pre/post infinity, rotation order


def fmt(names, ints, flts):
    return " ".join(f"{n}={i if n in INTS else round(f, 5)}" for n, i, f in zip(names, ints, flts))


def profiles(b):
    for m in re.finditer(re.escape(ACES), b):
        p = m.start()
        if struct.unpack_from("<4f", b, p) != struct.unpack_from("<4f", b, p + 16):
            continue
        for k in range(40):
            s = p - (77 + 4 * (k - 2)) * 4
            if s >= 0 and struct.unpack_from("<i", b, s + 212)[0] == k and struct.unpack_from("<i", b, s + 136)[0] in (0, 1):
                break
        else:
            continue
        name = "?"
        for n in range(1, 120):
            ls = s - (n + 3) // 4 * 4 - 4
            if ls >= 0 and struct.unpack_from("<i", b, ls)[0] == n and all(32 <= c < 127 for c in b[ls + 4:ls + 4 + n]):
                name = b[ls + 4:ls + 4 + n].decode()
                break
        yield name, s, k


def main():
    args = sys.argv[1:]
    pak = PAK
    if args[:1] == ["--pak"]:
        pak, args = Path(args[1]), args[2:]
    pat = re.compile(args[0] if args else ".")
    d = pak.read_bytes()
    seen = 0
    for fk, bl in walk(d).items():
        nb = max(bl) + 1
        if any(i not in bl for i in range(nb)):
            continue
        try:
            b = b"".join(ooz.decompress(d[bl[i][0]:bl[i][0] + bl[i][1]], bl[i][2]) for i in range(nb))
        except Exception:
            continue
        if ACES not in b:
            continue
        for name, s, k in profiles(b):
            seen += 1
            if not pat.search(name):
                continue
            ei = struct.unpack_from("<19i", b, s + 136)
            ef = struct.unpack_from("<19f", b, s + 136)
            keys, _ = curve(b, s, 53)
            c0 = 166 + 4 * (k - 2)
            ci = struct.unpack_from("<14i", b, s + 4 * c0)
            cf = struct.unpack_from("<14f", b, s + 4 * c0)
            lkeys = curve(b, s, c0 + 14)[0] if ci[13] in (0, 1) else []
            print(f"{name}  [file {fk.hex()}]")
            print("  Exposure:", fmt(EXP, ei, ef))
            print("  curve keys (time,value,in,out):", [tuple(round(x, 4) for x in kk) for kk in keys])
            print("  CSAE:", fmt(CSAE, ci, cf))
            print("  lumCurveMap keys:", [tuple(round(x, 4) for x in kk) for kk in lkeys])
    print(f"profiles found: {seen}")


if __name__ == "__main__":
    main()
