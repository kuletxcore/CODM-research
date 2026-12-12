#!/usr/bin/env python3
"""E-0494: rebuild CODM/PostEffect/Uber from A-1's Main pack and census its grade programs.

    scripts/assemble_apk.sh --packs          # or join the split_AssetPackMain chunks yourself
    scripts/setup_decoders.sh pyooz          # AGENTS.md tool exception (hash-pinned pyooz 0.0.8)
    workspace/tools/venv/bin/pip install lz4 zstandard
    workspace/tools/venv/bin/python scripts/uber_shader_census.py [--apk PATH] [--dump]

Steps (formats from E-0024, E-0025, E-0206, E-0220): walk the data nodes of
`assets/AssetBundle/base/AssetBundle_base_0.pak` (stored, uncompressed, inside the split APK),
decode each 16 KiB block with pyooz (exact Oodle cut), find the UnityFS file whose directory
names `CAB-868ac26fe1c0428efea1a226b42fe77f`, rebuild it from its blocks in index order, read
the serialized file's object table, take Shader path ID 26 (checked against E-0206's SHA-256),
unpack its two SZSK containers (zstd frames) and scan the GLES3 fragment programs.

Prints a JSON census only: counts, precision qualifiers, the encode literal. With `--dump`
the program texts go to workspace/uber/gles3/ (rule 2: never commit them). The use is the one
AGENTS.md allows for pyooz: rebuilding Unity bundles to read colour-filter assets.

`--vulkan` (E-0500) also reads `SZSK[1]`: Unity GpuProgram blobs of type 25 (SPIR-V) whose code
holds up to five (offset, size) stage snippets, each SMOL-V. They are decoded with the pinned
decoder from `scripts/setup_smolv.sh`. For the grade fragments (those with `OpConstant
0x3ee8b439`), the census reports which arithmetic results that consume each grade constant are
decorated `RelaxedPrecision` (SPIR-V's mediump).
"""
import argparse
import collections
import hashlib
import json
import mmap
import os
import re
import struct
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAK = 'assets/AssetBundle/base/AssetBundle_base_0.pak'
CAB = 'CAB-868ac26fe1c0428efea1a226b42fe77f'
SHADER26_SHA256 = 'c2d0d8959a15505d8be8baa8dd57b3b1b17beebe5281591126ab5c5fb972ac68'  # E-0206
NODE = re.compile(rb"\x10\x00\x00\x00(....)\x04\x00\x03\x00(....)", re.S)


def stored_member(apk, name):
    info = zipfile.ZipFile(apk).getinfo(name)
    if info.compress_type != 0:
        raise SystemExit(f'{name} is compressed in the zip; extract it first')
    with open(apk, 'rb') as fh:
        fh.seek(info.header_offset)
        h = fh.read(30)
        n, e = struct.unpack('<HH', h[26:30])
    return info.header_offset + 30 + n + e, info.file_size


def index_nodes(m, off, size):
    """Data nodes: u32 self, u32 link, u32 size, key8, tag 16, len, 04000300, blocksize,
    Oodle payload, pad, filekey8, u64 blockidx (E-0220)."""
    files = collections.defaultdict(list)
    for mt in NODE.finditer(m, off, off + size):
        a = mt.start() - 20
        so, _, ns = struct.unpack('<III', m[a:a + 12])
        if so != a - off:
            continue
        ln, bs = struct.unpack('<I', mt.group(1))[0], struct.unpack('<I', mt.group(2))[0]
        fk = m[a + ns - 16:a + ns - 8].hex()
        bi = struct.unpack('<Q', m[a + ns - 8:a + ns])[0]
        files[fk].append((bi, a, ln, bs))
    return files


def decode(m, a, ln, bs):
    import ooz  # pyooz 0.0.8
    p = m[a + 36:a + 36 + ln]
    if p[0:2] == b'\xcc\x0c':                       # stored block (E-0025)
        return bytes(p[2:2 + bs])
    qs = (int.from_bytes(p[2:5], 'big') & 0x3FFFF) + 1
    out = ooz.decompress(bytes(p[0:qs + 5]), bs)    # exact Oodle cut (E-0024)
    if len(out) != bs:
        raise RuntimeError('short block')
    return out


def unityfs_dir(b0):
    import lz4.block
    if not b0.startswith(b'UnityFS\x00'):
        return None
    i = 12
    i = b0.index(b'\0', i) + 1
    i = b0.index(b'\0', i) + 1
    _, csz, usz, flags = struct.unpack('>QIII', b0[i:i + 20])
    i += 20
    if flags & 0x80 or len(b0) < i + csz:
        return None
    info = lz4.block.decompress(b0[i:i + csz], uncompressed_size=usz)
    k = 16
    nb = struct.unpack('>I', info[k:k + 4])[0]
    k += 4 + nb * 10
    nn = struct.unpack('>I', info[k:k + 4])[0]
    k += 4
    names = []
    for _ in range(nn):
        o, s, _ = struct.unpack('>QQI', info[k:k + 20])
        k += 20
        e = info.index(b'\0', k)
        names.append((info[k:e].decode('latin1'), o, s))
        k = e + 1
    return i + csz, names


def shader26(bundle, data0, node_off):
    base = data0 + node_off
    _, _, ver, doff = struct.unpack('>IIII', bundle[base:base + 16])
    p = base + 20
    p = bundle.index(b'\0', p) + 1                  # unity version ("5.6.4p4\n2")
    p += 4 + 1 + 4                                  # platform, typetree flag, extra u32
    tc = struct.unpack('<I', bundle[p:p + 4])[0]
    p += 4
    types = []
    for _ in range(tc):                            # no type trees in this bundle
        cid = struct.unpack('<i', bundle[p:p + 4])[0]
        p += 4 + 1 + 2 + (16 if cid in (114,) or cid < 0 else 0) + 16
        types.append(cid)
    oc = struct.unpack('<I', bundle[p:p + 4])[0]
    p += 4
    objs = {}
    for _ in range(oc):
        pid = struct.unpack('<q', bundle[p:p + 8])[0]
        _, start, size, ti = struct.unpack('<IIIi', bundle[p + 8:p + 24])
        p += 24
        objs[pid] = (start, size, types[ti])
    start, size, cid = objs[26]
    blob = bundle[base + doff + start:base + doff + start + size]
    return ver, oc, collections.Counter(v[2] for v in objs.values()), cid, blob


def szsk(blob, at):
    import zstandard
    _, count, toff, _, doff, csz, usz = struct.unpack('<4s6I', blob[at:at + 28])
    table = [struct.unpack('<II', blob[at + toff + 8 * i:at + toff + 8 * i + 8]) for i in range(count)]
    comp = blob[at + doff:at + doff + csz]
    out, pos, frames = bytearray(), 0, 0
    while pos < len(comp):
        d = zstandard.ZstdDecompressor().decompressobj()
        out += d.decompress(comp[pos:])
        pos = len(comp) - len(d.unused_data)
        frames += 1
    assert len(out) == usz
    return [bytes(out[o:o + s]) for o, s in table], frames, usz


def census(gles):
    def frag(p):
        i = p.find(b'#ifdef FRAGMENT')
        return p[i:p.rfind(b'#endif')].decode('latin1') if i >= 0 else ''
    grade = [i for i, p in enumerate(gles) if 'key0' in frag(p) and '_aces_pack' in frag(p)]
    uni, enc, default, temps = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    for i in grade:
        f = frag(gles[i])
        for u in ('key0', 'key1Delta', 'key2Delta', 'keyLerpData', '_aces_pack',
                  '_aces_whitePoint_scalar', '_ExposueOffsetValue', '_CameraExposure'):
            m = re.search(r'uniform\s+(\w+)\s+(?:float|vec4)\s+' + u + ';', f)
            uni[f'{u}:{m.group(1) if m else "absent"}'] += 1
        m = re.search(r'uniform\s+(\w+)\s+sampler2D _MainTex;', f)
        uni[f'_MainTex:{m.group(1) if m else "absent"}'] += 1
        default[' '.join(re.findall(r'precision (\w+) float;', f))] += 1
        for lit in re.findall(r'log2\(\w+(?:\.\w+)?\);\s*\n\s*[\w.]+ = [\w.]+ \* vec3\(([0-9.e+-]+),', f):
            enc[lit] += 1
        decl = dict((m.group(2), m.group(1) or 'highp')
                    for m in re.finditer(r'^(?:(lowp|mediump|highp)\s+)?(?:float|vec[234])\s+(u_xlat\w+);', f, re.M))
        s = re.search(r'\n\s*[\w.]+ = dot\(([\w.]+)\.xyz, vec3\(0\.212500006', f)
        e = f.find('exp2(', s.start())
        block = f[s.start():f.find('\n', e)]
        lhs = set(re.findall(r'\n\s*(u_xlat\w+?)(?:\.\w+)? =', block))
        temps['results:' + ','.join(sorted({decl.get(v, '?') for v in lhs}))] += 1
        temps['input:' + decl.get(s.group(1).split('.')[0], '?')] += 1
    return {'grade_programs': len(grade),
            'distinct_fragment_texts': len({hashlib.sha256(frag(gles[i]).encode()).hexdigest() for i in grade}),
            'default_float_precision': dict(default), 'uniform_precision': dict(sorted(uni.items())),
            'grade_block_variables': dict(temps), 'encode_literal': dict(enc),
            'literal_0.454545468_anywhere': sum(frag(gles[i]).count('0.454545468') for i in grade)}


def gpu_programs(entries):
    """Unity 5.6 GpuProgram blob: version, type, 16 bytes, keywords (aligned strings), code."""
    progs = []
    for e in entries:
        ver, typ, count = struct.unpack('<II16xI', e[:0x1c])
        p, kws = 0x1c, []
        for _ in range(count):
            n = struct.unpack('<I', e[p:p + 4])[0]
            kws.append(e[p + 4:p + 4 + n].decode())
            p += 4 + ((n + 3) & ~3)
        n = struct.unpack('<I', e[p:p + 4])[0]
        progs.append((ver, typ, kws, e[p + 4:p + 4 + n]))
    return progs


def spirv_census(entries, decoder):
    import subprocess
    import tempfile
    progs = gpu_programs(entries)
    snips, blob = [], bytearray()
    for i, (_, typ, _, code) in enumerate(progs):
        if typ != 25 or not code:
            continue
        for k in range(5):
            o, n = struct.unpack('<II', code[4 + 8 * k:12 + 8 * k])
            if n:
                assert code[o:o + 4] == b'LOMS', 'not SMOL-V'
                snips.append((i, k))
                blob += struct.pack('<I', n) + code[o:o + n]
    with tempfile.TemporaryDirectory() as t:
        src, dst = os.path.join(t, 'in.bin'), os.path.join(t, 'out.bin')
        open(src, 'wb').write(blob)
        subprocess.run([decoder, src, dst], check=True, capture_output=True)
        out = open(dst, 'rb').read()
    mods, j = [], 0
    while j < len(out):
        n = struct.unpack('<I', out[j:j + 4])[0]
        mods.append(out[j + 4:j + 4 + n])
        j += 4 + n
    f = lambda x: struct.unpack('<I', struct.pack('<f', x))[0]  # noqa: E731
    want = {'encode 0.4545f': 0x3ee8b439, 'luma 0.2125f': f(0.2125), 'aces 0.14f': f(0.14),
            'white point 0.001f': f(0.001), 'floor 1e-4f': f(1e-4)}
    ops = {129: 'FAdd', 131: 'FSub', 133: 'FMul', 136: 'FDiv', 142: 'VectorTimesScalar', 148: 'Dot'}
    glsl = {29: 'Exp2', 30: 'Log2', 37: 'FMin', 40: 'FMax'}
    uses = collections.defaultdict(collections.Counter)
    tally = collections.Counter()
    for (i, k), m in zip(snips, mods):
        w = struct.unpack('<%dI' % (len(m) // 4), m)
        assert w[0] == 0x07230203
        ins, p = [], 5
        while p < len(w):
            ins.append((w[p] & 0xffff, w[p + 1:p + (w[p] >> 16)]))
            p += w[p] >> 16
        consts = {o[1]: o[2] for op, o in ins if op == 43}
        tally[f'stage{k}'] += 1
        tally['snippets with 1/2.2f'] += 0x3ee8ba2f in consts.values()
        if k != 1 or 0x3ee8b439 not in consts.values():
            continue
        tally['grade fragments'] += 1
        tally['grade fragments with 1/2.2f'] += 0x3ee8ba2f in consts.values()
        relaxed = {o[0] for op, o in ins if op == 71 and o[1] == 0}
        tally['RelaxedPrecision uniform members'] += sum(1 for op, o in ins if op == 72 and o[2] == 0)
        for name, bits in want.items():
            ids = {c for c, v in consts.items() if v == bits}
            ids |= {o[1] for op, o in ins if op == 44 and ids & set(o[2:])}
            for op, o in ins:
                if op in ops and ids & set(o[2:]):
                    uses[name][f'{ops[op]}:{"relaxed" if o[1] in relaxed else "full"}'] += 1
                elif op == 12 and ids & set(o[4:]):
                    uses[name][f'{glsl.get(o[3], o[3])}:{"relaxed" if o[1] in relaxed else "full"}'] += 1
        for op, o in ins:
            if op == 12 and o[3] in (29, 30):
                uses['log2/exp2 results'][f'{glsl[o[3]]}:{"relaxed" if o[1] in relaxed else "full"}'] += 1
    return {'gpu_program_version': progs[0][0], 'types': dict(collections.Counter(p[1] for p in progs)),
            'empty_programs': sum(1 for p in progs if not p[3]), 'smolv_snippets': len(snips),
            'decoded_spirv': len(mods), **dict(tally), 'constant_uses': {k: dict(v) for k, v in uses.items()}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apk', default=os.path.join(ROOT, 'workspace/apk/splits/split_AssetPackMain.apk'))
    ap.add_argument('--dump', action='store_true')
    ap.add_argument('--vulkan', metavar='SMOLV_DECODE', nargs='?',
                    const=os.path.join(ROOT, 'workspace/tools/smolv/smolv_decode'),
                    help='also census SZSK[1] (built by scripts/setup_smolv.sh)')
    a = ap.parse_args()
    off, size = stored_member(a.apk, PAK)
    with open(a.apk, 'rb') as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        files = index_nodes(m, off, size)
        hit = None
        for fk, recs in files.items():
            recs.sort()
            if recs[0][0] != 0:
                continue
            try:
                d = unityfs_dir(decode(m, *recs[0][1:]))
            except Exception:
                continue
            if d and any(n == CAB for n, _, _ in d[1]):
                hit = (fk, recs, d)
                break
        if not hit:
            raise SystemExit(f'{CAB} not found')
        fk, recs, (data0, names) = hit
        assert [r[0] for r in recs] == list(range(len(recs))), 'block gap'
        bundle = b''.join(decode(m, *r[1:]) for r in recs)
    node_off = [o for n, o, _ in names if n == CAB][0]
    ver, oc, classes, cid, blob = shader26(bundle, data0, node_off)
    sha = hashlib.sha256(blob).hexdigest()
    if sha != SHADER26_SHA256:
        raise SystemExit(f'Shader path 26 SHA-256 {sha} != E-0206')
    at = [mm.start() for mm in re.finditer(b'SZSK', blob)]
    gles, frames0, usz0 = szsk(blob, at[0])
    vk, frames1, usz1 = szsk(blob, at[1])
    out = {'pak_files': len(files), 'bundle_filekey': fk, 'bundle_blocks': len(recs),
           'bundle_bytes': len(bundle), 'bundle_sha256': hashlib.sha256(bundle).hexdigest(),
           'serialized_version': ver, 'objects': oc, 'classes': dict(classes),
           'shader26_bytes': len(blob), 'shader26_sha256': sha, 'szsk_offsets': at,
           'szsk0': {'entries': len(gles), 'zstd_frames': frames0, 'bytes': usz0},
           'szsk1': {'entries': len(vk), 'zstd_frames': frames1, 'bytes': usz1}}
    out.update(census(gles))
    if a.vulkan:
        out['vulkan'] = spirv_census(vk, a.vulkan)
    if a.dump:
        d = os.path.join(ROOT, 'workspace/uber/gles3')
        os.makedirs(d, exist_ok=True)
        for i, p in enumerate(gles):
            with open(os.path.join(d, f'prog{i:04d}.txt'), 'wb') as fh:
                fh.write(p)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    sys.exit(main())
