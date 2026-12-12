#!/usr/bin/env python3
"""Shader oracle: run the decoded Vulkan Uber grade block itself (E-0500) on the CPU.

A minimal, self-written SPIR-V reader and interpreter (no spirv-cross, glslang, SPIRV-Tools or
GPU driver: AGENTS.md rule 7). It walks the binary words of a grade fragment module, executes
the fragment entry point SIMD-style over N pixels in numpy, and returns the encoded display
value. The sampled scene pixel and the uniform block are supplied by the caller; nothing is
read from a device.

    workspace/tools/venv/bin/python scripts/spirv_grade_oracle.py --extract
        rebuild SZSK[1] via scripts/uber_shader_census.py's own reader, decode every SMOL-V
        stage with workspace/tools/smolv/smolv_decode, write the 448 grade fragments to
        workspace/uber/spirv/ (rule 2: git-ignored, never commit)
    ... --disasm N            text listing of grade fragment program N into workspace/uber/
    ... --classes             group the 448 fragments by grade-block shape
    ... --compare [--quick]   oracle vs scripts/uber_precision_model.py on the synthetic grid
    ... --golden PATH         numbers-only golden vectors (inputs, uniforms, E, bytes)

Precision modes:
    f32  every float result rounded to binary32 (a highp GPU)
    f16  every result whose id is decorated RelaxedPrecision (or that is loaded through a
         RelaxedPrecision variable / struct member) is rounded to binary16 after binary32
         evaluation; transcendental ops are evaluated in float64 then rounded (best case)

Grade fragments are the stage-1 modules holding OpConstant 0x3ee8b439 (E-0500).
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import struct
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
SPV_DIR = os.path.join(ROOT, 'workspace/uber/spirv')
ENC_BITS = 0x3ee8b439

# ------------------------------------------------------------------------------------------
# Extraction (reuses the census script's own pak/bundle/SZSK readers)
# ------------------------------------------------------------------------------------------


def extract(apk=None, decoder=None):
    import mmap
    import subprocess
    import tempfile
    import uber_shader_census as C
    apk = apk or os.path.join(ROOT, 'workspace/apk/splits/split_AssetPackMain.apk')
    decoder = decoder or os.path.join(ROOT, 'workspace/tools/smolv/smolv_decode')
    off, size = C.stored_member(apk, C.PAK)
    with open(apk, 'rb') as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
        files = C.index_nodes(m, off, size)
        hit = None
        for fk, recs in files.items():
            recs.sort()
            if recs[0][0] != 0:
                continue
            try:
                d = C.unityfs_dir(C.decode(m, *recs[0][1:]))
            except Exception:
                continue
            if d and any(n == C.CAB for n, _, _ in d[1]):
                hit = (fk, recs, d)
                break
        fk, recs, (data0, names) = hit
        bundle = b''.join(C.decode(m, *r[1:]) for r in recs)
    node_off = [o for n, o, _ in names if n == C.CAB][0]
    _, _, _, _, blob = C.shader26(bundle, data0, node_off)
    assert hashlib.sha256(blob).hexdigest() == C.SHADER26_SHA256
    import re
    at = [mm.start() for mm in re.finditer(b'SZSK', blob)]
    vk, _, _ = C.szsk(blob, at[1])
    progs = C.gpu_programs(vk)
    snips, payload = [], bytearray()
    for i, (_, typ, kws, code) in enumerate(progs):
        if typ != 25 or not code:
            continue
        for k in range(5):
            o, n = struct.unpack('<II', code[4 + 8 * k:12 + 8 * k])
            if n:
                snips.append((i, k, kws))
                payload += struct.pack('<I', n) + code[o:o + n]
    with tempfile.TemporaryDirectory() as t:
        src, dst = os.path.join(t, 'in.bin'), os.path.join(t, 'out.bin')
        open(src, 'wb').write(payload)
        subprocess.run([decoder, src, dst], check=True, capture_output=True)
        out = open(dst, 'rb').read()
    mods, j = [], 0
    while j < len(out):
        n = struct.unpack('<I', out[j:j + 4])[0]
        mods.append(out[j + 4:j + 4 + n])
        j += 4 + n
    os.makedirs(SPV_DIR, exist_ok=True)
    index = []
    enc = struct.pack('<I', ENC_BITS)
    for (i, k, kws), mod in zip(snips, mods):
        if k != 1:
            continue
        words = struct.unpack('<%dI' % (len(mod) // 4), mod)
        consts = {w for w in _consts(words)}
        if ENC_BITS not in consts:
            continue
        name = f'prog{i:04d}.spv'
        with open(os.path.join(SPV_DIR, name), 'wb') as fh:
            fh.write(mod)
        index.append({'program': i, 'file': name, 'keywords': kws,
                      'sha256': hashlib.sha256(mod).hexdigest()})
    with open(os.path.join(SPV_DIR, 'index.json'), 'w') as fh:
        json.dump(index, fh, indent=1)
    del enc
    return {'shader26_sha256': C.SHADER26_SHA256, 'grade_fragments': len(index)}


def _consts(words):
    p = 5
    while p < len(words):
        op, n = words[p] & 0xffff, words[p] >> 16
        if op == 43 and n == 4:
            yield words[p + 3]
        p += n


# ------------------------------------------------------------------------------------------
# SPIR-V reader
# ------------------------------------------------------------------------------------------

OPNAMES = {
    5: 'Name', 6: 'MemberName', 11: 'ExtInstImport', 12: 'ExtInst', 14: 'MemoryModel',
    15: 'EntryPoint', 16: 'ExecutionMode', 17: 'Capability', 19: 'TypeVoid', 20: 'TypeBool',
    21: 'TypeInt', 22: 'TypeFloat', 23: 'TypeVector', 24: 'TypeMatrix', 25: 'TypeImage',
    26: 'TypeSampler', 27: 'TypeSampledImage', 28: 'TypeArray', 30: 'TypeStruct',
    32: 'TypePointer', 33: 'TypeFunction', 41: 'ConstantTrue', 42: 'ConstantFalse',
    43: 'Constant', 44: 'ConstantComposite', 54: 'Function', 55: 'FunctionParameter',
    56: 'FunctionEnd', 57: 'FunctionCall', 59: 'Variable', 61: 'Load', 62: 'Store',
    65: 'AccessChain', 71: 'Decorate', 72: 'MemberDecorate', 79: 'VectorShuffle',
    80: 'CompositeConstruct', 81: 'CompositeExtract', 82: 'CompositeInsert', 86: 'SampledImage',
    87: 'ImageSampleImplicitLod', 88: 'ImageSampleExplicitLod', 110: 'ConvertSToF',
    111: 'ConvertUToF', 109: 'ConvertFToS', 113: 'FConvert', 124: 'Bitcast', 126: 'SNegate',
    127: 'FNegate', 128: 'IAdd', 129: 'FAdd', 130: 'ISub', 131: 'FSub', 132: 'IMul',
    133: 'FMul', 136: 'FDiv', 141: 'FMod', 142: 'VectorTimesScalar', 143: 'MatrixTimesScalar',
    144: 'VectorTimesMatrix', 145: 'MatrixTimesVector', 148: 'Dot', 154: 'Any', 155: 'All',
    164: 'LogicalEqual', 166: 'LogicalOr', 167: 'LogicalAnd', 168: 'LogicalNot', 169: 'Select',
    170: 'IEqual', 171: 'INotEqual', 173: 'SGreaterThan', 175: 'SGreaterThanEqual',
    177: 'SLessThan', 180: 'FOrdEqual', 182: 'FOrdNotEqual', 184: 'FOrdLessThan',
    186: 'FOrdGreaterThan', 188: 'FOrdLessThanEqual', 190: 'FOrdGreaterThanEqual',
    245: 'Phi', 246: 'LoopMerge', 247: 'SelectionMerge', 248: 'Label', 249: 'Branch',
    250: 'BranchConditional', 252: 'Kill', 253: 'Return', 254: 'ReturnValue', 207: 'DPdx',
    208: 'DPdy', 209: 'Fwidth', 156: 'IsNan', 157: 'IsInf', 166.5: '',
}
GLSL = {1: 'Round', 2: 'RoundEven', 3: 'Trunc', 4: 'FAbs', 6: 'FSign', 8: 'Floor', 9: 'Ceil',
        10: 'Fract', 13: 'Sin', 14: 'Cos', 26: 'Pow', 27: 'Exp', 28: 'Log', 29: 'Exp2',
        30: 'Log2', 31: 'Sqrt', 32: 'InverseSqrt', 37: 'FMin', 40: 'FMax', 43: 'FClamp',
        46: 'FMix', 48: 'Step', 49: 'SmoothStep', 50: 'Fma', 66: 'Length', 67: 'Distance',
        68: 'Cross', 69: 'Normalize', 38: 'UMin', 39: 'SMin', 41: 'UMax', 42: 'SMax',
        44: 'UClamp', 45: 'SClamp'}
# ops whose first two operands are (result type, result id)
TYPED = {12, 43, 44, 59, 61, 65, 79, 80, 81, 82, 86, 87, 88, 109, 110, 111, 113, 124, 126, 127,
         128, 129, 130, 131, 132, 133, 136, 141, 142, 143, 144, 145, 148, 154, 155, 164, 166, 167,
         168, 169, 170, 171, 173, 175, 177, 180, 182, 184, 186, 188, 190, 207, 208, 209, 245,
         156, 157, 41, 42, 54, 55, 57}


class Module:
    def __init__(self, data: bytes):
        w = struct.unpack('<%dI' % (len(data) // 4), data)
        assert w[0] == 0x07230203, 'not SPIR-V'
        self.words = w
        self.version, self.generator, self.bound = w[1], w[2], w[3]
        self.ins = []
        p = 5
        while p < len(w):
            op, n = w[p] & 0xffff, w[p] >> 16
            self.ins.append((op, tuple(w[p + 1:p + n])))
            p += n
        self.names, self.member_names = {}, {}
        self.dec = collections.defaultdict(dict)
        self.mdec = collections.defaultdict(dict)
        self.types, self.consts, self.vars = {}, {}, {}
        self.result_type = {}
        self.ext = {}
        for op, o in self.ins:
            if op == 5:
                self.names[o[0]] = _str(o[1:])
            elif op == 6:
                self.member_names[(o[0], o[1])] = _str(o[2:])
            elif op == 71:
                self.dec[o[0]][o[1]] = o[2:]
            elif op == 72:
                self.mdec[(o[0], o[1])][o[2]] = o[3:]
            elif op == 11:
                self.ext[o[0]] = _str(o[1:])
            elif 19 <= op <= 33:
                self.types[o[0]] = (OPNAMES.get(op, op), o[1:])
            if op in TYPED and len(o) >= 2:
                self.result_type[o[1]] = o[0]
            if op == 43:
                self.consts[o[1]] = ('scalar', o[0], o[2:])
            elif op == 44:
                self.consts[o[1]] = ('composite', o[0], o[2:])
            elif op in (41, 42):
                self.consts[o[1]] = ('bool', o[0], op == 41)
            elif op == 59:
                self.vars[o[1]] = (o[0], o[2])
        self.relaxed = {i for i, d in self.dec.items() if 0 in d}

    # type helpers
    def tname(self, t):
        k, a = self.types[t]
        if k == 'TypeFloat':
            return f'f{a[0]}'
        if k == 'TypeInt':
            return f'{"i" if a[1] else "u"}{a[0]}'
        if k == 'TypeVector':
            return f'{self.tname(a[0])}x{a[1]}'
        if k == 'TypePointer':
            return f'*{self.tname(a[1])}'
        if k == 'TypeStruct':
            return self.names.get(t, f'struct{t}')
        return k[4:]

    def ncomp(self, t):
        k, a = self.types[t]
        return a[1] if k == 'TypeVector' else 1

    def is_float(self, t):
        k, a = self.types[t]
        if k == 'TypeVector':
            return self.is_float(a[0])
        return k == 'TypeFloat'

    def scalar_value(self, cid):
        kind, t, v = self.consts[cid]
        k, a = self.types[t]
        if k == 'TypeFloat':
            return struct.unpack('<f', struct.pack('<I', v[0]))[0]
        if k == 'TypeInt':
            x = v[0]
            return x - (1 << 32) if a[1] and x >= 1 << 31 else x
        return v[0]

    def entry(self):
        for op, o in self.ins:
            if op == 15:
                return o[1]


def _str(words):
    b = struct.pack('<%dI' % len(words), *words)
    return b[:b.index(b'\0')].decode('latin1')


def disasm(mod: Module):
    lines = []
    for op, o in mod.ins:
        name = OPNAMES.get(op, f'op{op}')
        if op in (5, 6, 11):
            continue
        if op == 12:
            rest = f'{GLSL.get(o[3], o[3])} ' + ' '.join(f'%{x}' for x in o[4:])
            head = f'%{o[1]} = ExtInst {mod.tname(o[0])} '
        elif op == 43:
            v = mod.scalar_value(o[1])
            head, rest = f'%{o[1]} = Constant {mod.tname(o[0])} ', f'{v!r} (0x{o[2]:08x})'
        elif op in TYPED and len(o) >= 2 and o[0] in mod.types:
            head = f'%{o[1]} = {name} {mod.tname(o[0])} '
            rest = ' '.join(f'%{x}' if (x in mod.result_type or x in mod.types or x in mod.vars
                                         or x in mod.consts) else str(x) for x in o[2:])
            if op == 79:
                rest = ' '.join(f'%{x}' for x in o[2:4]) + ' ' + ' '.join(str(x) for x in o[4:])
            if op in (81, 82):
                n = 3 if op == 81 else 4
                rest = ' '.join(f'%{x}' for x in o[2:n]) + ' ' + ' '.join(str(x) for x in o[n:])
        else:
            head, rest = f'{name} ', ' '.join(str(x) for x in o)
        tag = ''
        if len(o) >= 2 and op in TYPED and o[1] in mod.relaxed:
            tag = '  ; RP'
        nm = mod.names.get(o[1]) if len(o) >= 2 and op in TYPED else None
        if nm:
            tag += f'  ; {nm}'
        lines.append(head + rest + tag)
    return lines




# ------------------------------------------------------------------------------------------
# Names: the SPIR-V is stripped (no OpName/OpMemberName for the block). Unity compiled the
# GLES3 and Vulkan programs from the same source in the same order, so the GLES3 fragment's
# uniform declarations (same program index, E-0500) give the member names; --classes checks
# that the member type sequence matches in every one of the 448.
# ------------------------------------------------------------------------------------------
import re  # noqa: E402

GLES_DIR = os.path.join(ROOT, 'workspace/uber/gles3')
_NC = {'float': 1, 'vec2': 2, 'vec3': 3, 'vec4': 4}


def bind_names(mod: Module, program: int):
    g = open(os.path.join(GLES_DIR, f'prog{program:04d}.txt'), 'rb').read().decode('latin1')
    f = g[g.find('#ifdef FRAGMENT'):]
    decl = re.findall(r'^uniform\s+(?:\w+\s+)?(float|vec4|vec3|vec2|sampler2D)\s+(\w+)', f, re.M)
    uni = [(t, n) for t, n in decl if t != 'sampler2D']
    smp = [n for t, n in decl if t == 'sampler2D']
    structs = [t for t, (k, _) in mod.types.items() if k == 'TypeStruct']
    if structs:
        st = structs[0]
        mt = [mod.ncomp(x) for x in mod.types[st][1]]
        if mt != [_NC[t] for t, _ in uni]:
            raise SystemExit(f'program {program}: uniform layout mismatch')
        for i, (_, n) in enumerate(uni):
            mod.member_names[(st, i)] = n
    # Samplers are named by role, not by declaration order (the Vulkan bindings are not in
    # GLES3 declaration order): the exposure texture is the one read with an explicit LOD
    # inside the grade block; every other sampler is a plain texture (the grade input is
    # injected, so its contents do not matter).
    sv = [v for v, (pt, sc) in mod.vars.items() if sc == 0]
    if len(sv) != len(smp):
        raise SystemExit(f'program {program}: sampler count mismatch')
    loads = {o[1]: o[2] for op, o in mod.ins if op == 61}
    sampled = {o[1]: o[2] for op, o in mod.ins if op == 86}
    explicit = set()
    for op, o in mod.ins:
        if op == 88:
            img = sampled.get(o[2], o[2])
            explicit.add(loads.get(img))
    for v in sv:
        b = mod.dec[v].get(33, (0,))[0]
        mod.names[v] = f'tex{b}'
    if '_CameraExposureTexture' in smp:
        assert len(explicit & set(sv)) == 1, f'program {program}: exposure texture not unique'
        mod.names[(explicit & set(sv)).pop()] = '_CameraExposureTexture'
    return mod


def grade_anchor(mod: Module):
    """Ids of the luma OpDot, the variable it reads the pixel from, and the encode OpExtInst."""
    f = lambda x: struct.unpack('<I', struct.pack('<f', x))[0]  # noqa: E731
    luma = {c for c, (k, t, v) in mod.consts.items() if k == 'scalar' and v[0] == f(0.2125)}
    lumav = {c for c, (k, t, v) in mod.consts.items() if k == 'composite' and luma & set(v)}
    enc = {c for c, (k, t, v) in mod.consts.items() if k == 'scalar' and v[0] == ENC_BITS}
    encv = {c for c, (k, t, v) in mod.consts.items() if k == 'composite' and enc & set(v)}
    prod = {o[1]: (op, o) for op, o in mod.ins if op in TYPED and len(o) >= 2}
    dots = [o for op, o in mod.ins if op == 148 and lumav & set(o[2:4])]
    assert len(dots) == 1, f'{len(dots)} luma dots'
    dot = dots[0]
    src = dot[2] if dot[3] in lumav else dot[3]
    load = src
    while prod[load][0] in (79, 81):
        load = prod[load][1][2]
    assert prod[load][0] == 61, 'luma operand not from a load'
    var = prod[load][1][2]
    # the encode is the first Exp2 after the multiply by {0.4545f x3} (or a scalar 0.4545f)
    order = [(op, o) for op, o in mod.ins]
    k = next(i for i, (op, o) in enumerate(order)
             if op in (133, 142) and (encv | enc) & set(o[2:4]))
    encode = [next(o[1] for op, o in order[k:] if op == 12 and o[3] == 29)]
    return {'dot': dot[1], 'load': load, 'var': var, 'encode': encode[0],
            'input_relaxed': var in mod.relaxed, 'dot_relaxed': dot[1] in mod.relaxed}


# ------------------------------------------------------------------------------------------
# Interpreter
# ------------------------------------------------------------------------------------------


def r32(x):
    return np.asarray(x, dtype=np.float64).astype(np.float32).astype(np.float64)


def r16(x):
    return np.asarray(x, dtype=np.float64).astype(np.float16).astype(np.float64)


class Interp:
    """Executes the fragment entry point over N pixels, SIMD in numpy.

    A value is a list of float64 arrays, one per component, already rounded to the precision
    of its result id: binary32, or binary16 in f16 mode when the id (or the variable or block
    member it is loaded from or stored to) is RelaxedPrecision. Every op is evaluated exactly
    in float64 on its (rounded) operands and rounded once, i.e. correctly rounded, which is the
    best case a GPU can do. OpDot has no defined internal order: `dot` picks 'unfused' (each
    product and partial sum rounded), 'fma' (first product rounded, then fused adds) or
    'exact' (rounded once).
    """

    def __init__(self, mod: Module, prec='f32', dot='unfused'):
        # 'f16' rounds operands and results of relaxed ops; 'f16r' rounds results only
        self.f16_operands = prec == 'f16'
        prec = 'f16' if prec in ('f16', 'f16r') else prec
        self.m, self.prec, self.dot = mod, prec, dot
        self.relaxed_member = {k for k, d in mod.mdec.items() if 0 in d}
        self.ops = collections.Counter()
        start = next(i for i, (op, o) in enumerate(mod.ins) if op == 54 and o[1] == mod.entry())
        self.body = []
        for op, o in mod.ins[start + 1:]:
            if op == 56:
                break
            self.body.append((op, o))
        self.labels = {o[0]: i for i, (op, o) in enumerate(self.body) if op == 248}

    def R(self, vals, relaxed):
        if self.prec == 'f16' and relaxed:
            return [r16(v) for v in vals]
        return [r32(v) for v in vals]

    def run(self, n, uniforms, samples, inject=None, capture=()):
        m = self.m
        self.n = n
        env, mem = {}, {}
        self.env, self.mem = env, mem
        for cid, (kind, t, v) in m.consts.items():
            if kind == 'scalar':
                env[cid] = [np.full(n, float(m.scalar_value(cid)))]
            elif kind == 'composite':
                env[cid] = [env[c][0] for c in v]
            else:
                env[cid] = [np.full(n, bool(v))]
        for vid, (pt, sc) in m.vars.items():
            vt = m.types[pt][1][1]
            if m.types[vt][0] == 'TypeStruct':
                val = []
                for i, mt in enumerate(m.types[vt][1]):
                    nm = m.member_names.get((vt, i))
                    if nm not in uniforms:
                        val.append(None)
                        continue
                    u = np.asarray(uniforms[nm], dtype=np.float64)
                    if u.ndim == 2:                             # per-pixel (n, comps)
                        comps = [u[:, c].copy() for c in range(u.shape[1])]
                    elif u.ndim == 1 and u.shape[0] == n and m.ncomp(mt) == 1 and n > 4:
                        comps = [u.copy()]                      # per-pixel scalar
                    else:
                        comps = [np.full(n, float(c)) for c in np.atleast_1d(u)]
                    assert len(comps) == m.ncomp(mt), nm
                    val.append(self.R(comps, (vt, i) in self.relaxed_member))
                mem[vid] = val
            elif sc == 1:                                       # varyings: centre of screen
                mem[vid] = [np.full(n, 0.5)] * m.ncomp(vt)
            elif sc in (3, 6, 7) and m.types[vt][0] in ('TypeVector', 'TypeFloat'):
                mem[vid] = [np.zeros(n)] * m.ncomp(vt)          # output, private, local
            else:
                mem[vid] = None
        self.samples = samples
        captured = {}
        pc, steps, prev, cur = 0, 0, None, None
        body, labels = self.body, self.labels
        while pc < len(body):
            op, o = body[pc]
            steps += 1
            if steps > 100000:
                raise RuntimeError('runaway')
            self.ops[OPNAMES.get(op, op)] += 1
            if op == 248:
                prev, cur = cur, o[0]
            elif op == 59:                                      # local: undefined -> 0
                vt = m.types[o[0]][1][1]
                mem[o[1]] = ([np.zeros(n)] * m.ncomp(vt)
                             if m.types[vt][0] in ('TypeVector', 'TypeFloat') else None)
            elif op == 61:
                if inject and o[1] == inject[0]:
                    mem[inject[1]] = [np.asarray(c, dtype=np.float64) for c in inject[2]]
                    mem[inject[1]] = self.R(mem[inject[1]], self._relaxed_ptr(inject[1]))
                    inject = None
                if o[2] in m.vars and m.vars[o[2]][1] == 0:     # sampler handle
                    env[o[1]] = ('image', o[2])
                else:
                    env[o[1]] = self.R(self._load(o[2]),
                                       o[1] in m.relaxed or self._relaxed_ptr(o[2]))
            elif op == 62:
                self._store(o[0], self.R(env[o[1]], self._relaxed_ptr(o[0])))
            elif op == 65:
                env[o[1]] = ('ptr', self._base(o[2]), self._path(o[2]) +
                             tuple(int(env[i][0][0]) for i in o[3:]))
            elif op == 249:
                pc = labels[o[0]]
                continue
            elif op == 250:
                c = env[o[0]][0]
                if np.all(c):
                    pc = labels[o[1]]
                elif not np.any(c):
                    pc = labels[o[2]]
                else:
                    raise RuntimeError('divergent branch')
                continue
            elif op in (246, 247):
                pass
            elif op == 245:
                for k in range(2, len(o), 2):
                    if o[k + 1] == prev:
                        env[o[1]] = env[o[k]]
            elif op in (252, 253, 254):
                break
            else:
                env[o[1]] = self.exec(op, o)
                if o[1] in capture:
                    captured[o[1]] = env[o[1]]
            pc += 1
        return captured

    # memory --------------------------------------------------------------------------------
    def _base(self, p):
        v = self.env.get(p)
        return v[1] if isinstance(v, tuple) else p

    def _path(self, p):
        v = self.env.get(p)
        return v[2] if isinstance(v, tuple) else ()

    def _relaxed_ptr(self, p):
        base, path = self._base(p), self._path(p)
        if base in self.m.relaxed:
            return True
        pt = self.m.vars[base][0]
        vt = self.m.types[pt][1][1]
        if path and self.m.types[vt][0] == 'TypeStruct':
            return (vt, path[0]) in self.relaxed_member
        return False

    def _load(self, p):
        base, path = self._base(p), self._path(p)
        v = self.mem[base]
        if v is None:
            raise RuntimeError(f'load of unbound variable %{base} {self.m.names.get(base, "")}')
        for k in path:
            v = v[k]
            if v is None:
                raise RuntimeError(f'unbound member %{base}{path}')
        return [v] if isinstance(v, np.ndarray) else list(v)

    def _store(self, p, val):
        base, path = self._base(p), self._path(p)
        if not path:
            self.mem[base] = list(val)
            return
        if len(path) != 1 or self.mem[base] is None:
            if self.mem[base] is None and len(path) == 1:
                vt = self.m.types[self.m.vars[base][0]][1][1]
                self.mem[base] = [np.full(self.n, np.nan)] * self.m.ncomp(vt)
            else:
                raise RuntimeError('unsupported store')
        cur = list(self.mem[base])
        while len(cur) <= path[0]:
            cur.append(np.zeros(self.n))
        cur[path[0]] = val[0]
        self.mem[base] = cur

    # arithmetic ----------------------------------------------------------------------------
    def exec(self, op, o):
        m, env = self.m, self.env
        t, rid, a = o[0], o[1], o[2:]
        rel = rid in m.relaxed
        g = env.__getitem__
        if self.prec == 'f16' and rel and self.f16_operands and op not in (86, 87, 88):
            # a RelaxedPrecision op runs in binary16: its float operands (constants included)
            # are converted to half before the op
            def g(i):
                v = env[i]
                if isinstance(v, tuple) or (v and v[0].dtype == bool):
                    return v
                return [r16(c) for c in v]
        R = lambda vals: self.R(vals, rel)  # noqa: E731
        with np.errstate(all='ignore'):
            if op == 12:
                nm = GLSL.get(a[1], a[1])
                x = [g(i) for i in a[2:]]
                f1 = {'Exp2': np.exp2, 'Log2': np.log2, 'Exp': np.exp, 'Log': np.log,
                      'FAbs': np.abs, 'Sqrt': np.sqrt, 'Floor': np.floor,
                      'InverseSqrt': lambda v: 1 / np.sqrt(v), 'Fract': lambda v: v - np.floor(v)}
                if nm in f1:
                    return R([f1[nm](v) for v in x[0]])
                if nm == 'Pow':
                    return R([np.power(p, q) for p, q in zip(*x)])
                if nm == 'FMin':
                    return R([np.minimum(p, q) for p, q in zip(*x)])
                if nm == 'FMax':
                    return R([np.maximum(p, q) for p, q in zip(*x)])
                if nm == 'FClamp':
                    return R([np.minimum(np.maximum(v, lo), hi) for v, lo, hi in zip(*x)])
                if nm == 'FMix':
                    return R([p + (q - p) * s for p, q, s in zip(*x)])
                if nm == 'Fma':
                    return R([p * q + r for p, q, r in zip(*x)])
                if nm == 'Step':
                    return R([(v >= e).astype(np.float64) for e, v in zip(*x)])
                if nm == 'Length':
                    return R([np.sqrt(sum(v * v for v in x[0]))])
                if nm == 'Normalize':
                    ln = np.sqrt(sum(v * v for v in x[0]))
                    return R([v / ln for v in x[0]])
                raise RuntimeError(f'unhandled GLSL.std.450 {nm}')
            if op in (129, 131, 133, 136, 141):
                f = {129: np.add, 131: np.subtract, 133: np.multiply, 136: np.divide,
                     141: np.mod}[op]
                return R([f(p, q) for p, q in zip(g(a[0]), g(a[1]))])
            if op == 127:
                return R([-v for v in g(a[0])])
            if op == 142:
                s = g(a[1])[0]
                return R([v * s for v in g(a[0])])
            if op == 148:
                x, y = g(a[0]), g(a[1])
                if self.dot == 'exact':
                    return R([sum(p * q for p, q in zip(x, y))])
                acc = R([x[0] * y[0]])[0]
                for p, q in zip(x[1:], y[1:]):
                    acc = R([acc + p * q])[0] if self.dot == 'fma' else R([acc + R([p * q])[0]])[0]
                return [acc]
            if op == 80:
                comps = [c for i in a for c in g(i)]
                return R(comps) if m.is_float(t) else comps
            if op == 81:
                v = g(a[0])
                for idx in a[1:]:
                    v = [v[idx]]
                return R(v) if m.is_float(t) else v
            if op == 82:
                comp = list(g(a[1]))
                comp[a[2]] = g(a[0])[0]
                return R(comp)
            if op == 79:
                both = list(g(a[0])) + list(g(a[1]))
                return R([both[i] if i != 0xffffffff else np.zeros(self.n) for i in a[2:]])
            if op == 169:
                c, x, y = g(a[0]), g(a[1]), g(a[2])
                if len(c) == 1 and len(x) > 1:
                    c = c * len(x)
                return R([np.where(cc, p, q) for cc, p, q in zip(c, x, y)]) \
                    if m.is_float(t) else [np.where(cc, p, q) for cc, p, q in zip(c, x, y)]
            cmp = {184: np.less, 186: np.greater, 188: np.less_equal, 190: np.greater_equal,
                   180: np.equal, 182: np.not_equal, 170: np.equal, 171: np.not_equal,
                   173: np.greater, 175: np.greater_equal, 177: np.less,
                   166: np.logical_or, 167: np.logical_and, 164: np.equal}
            if op in cmp:
                return [cmp[op](p, q) for p, q in zip(g(a[0]), g(a[1]))]
            if op == 168:
                return [np.logical_not(p) for p in g(a[0])]
            if op in (154, 155):
                f = np.any if op == 154 else np.all
                return [f(np.array(g(a[0])), axis=0)]
            if op == 86:
                return ('sampled', a[0])
            if op in (87, 88):
                h = self.env[a[0]]
                if h[0] == 'sampled':
                    h = self.env[h[1]]
                var = h[1]
                nm = m.names.get(var, str(var))
                if nm not in self.samples:
                    raise RuntimeError(f'sample of unbound texture {nm}')
                return R([np.broadcast_to(np.asarray(c, dtype=np.float64), (self.n,))
                          for c in self.samples[nm]])
            if op == 124:                                       # Bitcast f32 <-> int
                src = g(a[0])
                if m.is_float(t):
                    return [np.asarray(v, np.int64).astype(np.uint32).view(np.float32)
                            .astype(np.float64) for v in src]
                return [r32(v).astype(np.float32).view(np.int32).astype(np.int64) for v in src]
            if op in (110, 111, 113):
                return R(g(a[0]))
            if op in (109,):
                return [np.trunc(v) for v in g(a[0])]
            if op in (128, 130, 132):
                f = {128: np.add, 130: np.subtract, 132: np.multiply}[op]
                return [f(p, q) for p, q in zip(g(a[0]), g(a[1]))]
            if op == 126:
                return [-v for v in g(a[0])]
        raise RuntimeError(f'unhandled op {OPNAMES.get(op, op)}')

    def _load_src(self, img_id):
        for op, o in self.body:
            if op == 61 and o[1] == img_id:
                return o[2]
        raise RuntimeError('image not from a load')


# ------------------------------------------------------------------------------------------
# Oracle API
# ------------------------------------------------------------------------------------------

_MODS = {}


def load_program(program: int):
    if program not in _MODS:
        mod = Module(open(os.path.join(SPV_DIR, f'prog{program:04d}.spv'), 'rb').read())
        bind_names(mod, program)
        _MODS[program] = (mod, grade_anchor(mod))
    return _MODS[program]


def oracle(program, x, u, E, prec='f32', dot='unfused', full_output=False):
    """Run program's fragment with scene-linear x (N,3) injected as the grade input.

    u: dict with key0, key1, key2, lerp, pack, wp (float32 uploads, as
    uber_precision_model.shader_uniforms builds them). Every other texture samples 0; the
    vignette, one-pass toggle and exposure offset are 0. E goes to _CameraExposure, or to the
    exposure texture in EXPOSURE_WITH_TEXTURE variants. Returns the encoded display value
    (N,3) captured at the encode exp2, or the fragment output with full_output.
    """
    mod, anc = load_program(program)
    n = x.shape[0]
    uni = {'_OnePassToggle': 0.0, '_CameraExposure': E, '_ExposueOffsetValue': 0.0,
           '_aces_pack': u['pack'], '_aces_whitePoint_scalar': u['wp'],
           'key0': u['key0'], 'key1Delta': u['key1'], 'key2Delta': u['key2'],
           'keyLerpData': u['lerp'], '_CornerVignetteColor': (0, 0, 0, 0),
           '_CornerVignetteSize': 0.0, '_CornerVignetteSoftness': 1.0,
           '_CornerVignetteOpacity': 0.0}
    for (st, i), nm in list(mod.member_names.items()):
        if nm not in uni:
            nc = mod.ncomp(mod.types[st][1][i])
            uni[nm] = (0.0,) * nc if nc > 1 else 0.0
    zero = [np.zeros(n)] * 4
    samples = {nm: zero for v, nm in mod.names.items() if v in mod.vars}
    if '_CameraExposureTexture' in samples:
        samples['_CameraExposureTexture'] = [np.broadcast_to(np.asarray(E, float), (n,))] * 4
    it = Interp(mod, prec, dot)
    inj = (anc['load'], anc['var'], [x[:, 0], x[:, 1], x[:, 2], np.ones(n)])
    cap = it.run(n, uni, samples, inject=inj, capture={anc['encode']})
    if full_output:
        outs = [v for v, (pt, sc) in mod.vars.items() if sc == 3]
        return np.stack(it.mem[outs[0]][:3], axis=1), it
    return np.stack(cap[anc['encode']], axis=1), it


def to8(v):
    """UNORM8 store: round half up; NaN -> 0 (Vulkan leaves NaN conversion undefined; 0 is
    what common GPUs write) -- NaN outputs are reported separately."""
    v = np.where(np.isnan(v), 0.0, v)
    return np.floor(np.clip(v, 0, 1) * 255 + 0.5).astype(np.int64)


def to8_even(v):
    return np.rint(np.clip(v, 0, 1) * 255).astype(np.int64)


def grade_signature(program):
    """Opcode + RelaxedPrecision sequence of the grade block (luma dot .. encode exp2), with
    every float constant it uses, normalised so that variants can be grouped."""
    mod, anc = load_program(program)
    it = Interp(mod)
    body = it.body
    i0 = next(i for i, (op, o) in enumerate(body) if op == 148 and o[1] == anc['dot'])
    i1 = next(i for i, (op, o) in enumerate(body) if op == 12 and o[1] == anc['encode'])
    sig = []
    for op, o in body[i0:i1 + 1]:
        if op in (61, 62, 65, 79, 80):
            continue
        name = OPNAMES.get(op, op) if op != 12 else GLSL.get(o[3], o[3])
        rp = 'r' if (op in TYPED and o[1] in mod.relaxed) else 'f'
        ks = []
        for x in (o[4:] if op == 12 else o[2:]):
            if x in mod.consts and mod.consts[x][0] == 'scalar' and mod.is_float(mod.consts[x][1]):
                ks.append(f'{mod.scalar_value(x):.9g}')
            elif x in mod.consts and mod.consts[x][0] == 'composite':
                ks.append('(' + ','.join(f'{mod.scalar_value(c):.9g}' for c in mod.consts[x][2]
                                         if c in mod.consts and mod.consts[c][0] == 'scalar') + ')')
        sig.append(f'{name}:{rp}' + (f'[{";".join(ks)}]' if ks else ''))
    return tuple(sig), anc


def classes():
    idx = json.load(open(os.path.join(SPV_DIR, 'index.json')))
    groups = collections.defaultdict(list)
    for e in idx:
        sig, anc = grade_signature(e['program'])
        exp_tex = 'EXPOSURE_WITH_TEXTURE' in e['keywords']
        groups[(sig, anc['input_relaxed'], exp_tex)].append(e['program'])
    out = []
    for (sig, inrel, exptex), progs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        out.append({'programs': len(progs), 'first': progs[0], 'input_relaxed': inrel,
                    'exposure_texture': exptex, 'block_ops': len(sig),
                    'relaxed_ops': sum(s.split('[')[0].endswith(':r') for s in sig),
                    'sig_sha256': hashlib.sha256('|'.join(sig).encode()).hexdigest()[:16],
                    'members': progs})
    return out


# ------------------------------------------------------------------------------------------
# Comparison against the hand port (scripts/uber_precision_model.py) on a synthetic grid
# ------------------------------------------------------------------------------------------
EXPOSURES = (0.5, 0.75, 1.0, 1.3, 1.5, 2.0)
REPRESENTATIVES = {0: 'plain (mediump input, _CameraExposure uniform)',
                   1: 'EXPOSURE_WITH_TEXTURE (mediump input)',
                   56: 'highp composite input, _CameraExposure uniform',
                   57: 'highp composite input, EXPOSURE_WITH_TEXTURE'}
KEYPARITY = '/home/user/codm-share-code-generator/src/lib/keyParity.json'


def scene_values():
    """Per-channel scene-linear values: 0, a log grid 2^-14..60, negatives near 0."""
    pos = np.geomspace(2.0 ** -14, 60.0, 224)
    neg = -np.geomspace(1e-6, 2e-3, 12)
    edge = np.array([0.0, 1e-4, 50.0, 50.001, 50.002, 50.003, 60.0])
    return np.concatenate([neg, [0.0], pos, edge])


def grid(n, rng):
    v = scene_values()
    x = v[rng.integers(0, len(v), size=(n, 3))]
    g = n // 5                                         # greys
    x[:g] = v[rng.integers(0, len(v), size=g)][:, None]
    return x


def codes():
    data = json.load(open(KEYPARITY))
    return [row[0] for row in data], data


def uniforms_for(code):
    import uber_precision_model as U
    return U.shader_uniforms(code)


def keyparity_check():
    import uber_precision_model as U  # noqa: F401
    cs, data = codes()
    bad = 0
    for code, k0, k1, k2, lerp in data:
        u = uniforms_for(code)
        for a, b in ((u['key0'], k0), (u['key1'], k1), (u['key2'], k2), (u['lerp'], lerp)):
            bad += not np.array_equal(r32(np.array(a)), r32(np.array(b)))
    return {'codes': len(data), 'vec4_mismatches_vs_repo_builder': bad}


def compare(programs=tuple(REPRESENTATIVES), per_combo=1280, seed=7, dot='unfused',
            max_codes=None):
    import uber_precision_model as U
    cs, _ = codes()
    if max_codes:
        cs = cs[:max_codes]
    report = {'keyparity': keyparity_check(), 'dot_mode': dot, 'per_combo': per_combo,
              'exposures': EXPOSURES, 'codes': len(cs), 'programs': {}}
    for prog in programs:
        _, anc = load_program(prog)
        highp = not anc['input_relaxed']
        rows = {}
        for prec in ('f32', 'f16'):
            tot = collections.Counter()
            classes_ = collections.Counter()
            examples = []
            rng = np.random.default_rng(seed)
            for code in cs:
                u = uniforms_for(code)
                xs = [grid(per_combo, rng) for _ in EXPOSURES]
                X = np.concatenate(xs)
                Ev = np.repeat(np.array(EXPOSURES), per_combo)
                y, _ = oracle(prog, X, u, Ev, prec, dot)
                hand = np.concatenate([U.uber_block(xx, dict(u, exposure=E), prec, fused=False,
                                                    highp_input=highp)
                                       for xx, E in zip(xs, EXPOSURES)])
                if prec == 'f32':
                    yb, hb = to8(y), to8(hand)
                else:
                    yb, hb = to8(y), to8(hand)
                same_f = (y == hand) | (np.isnan(y) & np.isnan(hand))
                d = yb != hb
                tot['samples'] += X.shape[0]
                tot['channels'] += d.size
                tot['channel_byte_diff'] += int(d.sum())
                tot['pixel_byte_diff'] += int(d.any(axis=1).sum())
                tot['channel_float_diff'] += int((~same_f).sum())
                tot['nan_oracle'] += int(np.isnan(y).sum())
                tot['nan_hand'] += int(np.isnan(hand).sum())
                tot['ties_floor_vs_rint'] += int((to8(y) != to8_even(np.nan_to_num(y))).sum())
                for i, c in zip(*np.nonzero(d)):
                    cls = classify(X[i], c, u, Ev[i])
                    classes_[(cls, int(yb[i, c] - hb[i, c]))] += 1
                    if len(examples) < 12:
                        examples.append({'x': X[i].tolist(), 'E': float(Ev[i]), 'ch': int(c),
                                         'oracle': float(y[i, c]), 'hand': float(hand[i, c]),
                                         'code': code})
            rows[prec] = {**dict(tot),
                          'byte_agreement_channels': 1 - tot['channel_byte_diff'] / tot['channels'],
                          'byte_agreement_pixels': 1 - tot['pixel_byte_diff'] / tot['samples'],
                          'float_agreement_channels': 1 - tot['channel_float_diff'] / tot['channels'],
                          'disagreement_classes': {f'{k[0]} {k[1]:+d}': v for k, v in
                                                   sorted(classes_.items(), key=lambda kv: -kv[1])},
                          'examples': examples}
        report['programs'][prog] = {'variant': REPRESENTATIVES.get(prog, ''), 'highp_input': highp,
                                    **rows}
    return report


def classify(x, c, u, E):
    """Which part of the input space a disagreeing channel sits in (descriptive only)."""
    L = 0.2125 * x[0] + 0.7154 * x[1] + 0.0721 * x[2]
    lerp = u['lerp']
    w1 = L * lerp[0] + lerp[1]
    w2 = L * lerp[2] + lerp[3]
    if not np.isfinite(x).all():
        return 'non-finite-input'
    if (x < 0).any():
        return 'negative-lane'
    if x[c] * E >= 50.0 * 0.9:
        return 'clip'
    if x[c] * E < 1e-3:
        return 'floor'
    if min(abs(w1), abs(w1 - 1), abs(w2), abs(w2 - 1)) < 2e-3:
        return 'range-edge'
    return 'interior'


def hand_port_f32_luma(x, u, prec, highp):
    """Diagnostic: the hand port with its luma constants kept binary32 in highp-input variants
    (the SPIR-V OpDot there is not RelaxedPrecision, so its constant operands stay float32)."""
    import inspect
    import uber_precision_model as U
    if not hasattr(U, '_uber_block_f32luma'):
        src = inspect.getsource(U.uber_block)
        src = src.replace('c709 = R(np.array(SHADER_LUMA709))',
                          'c709 = (r32 if highp_input else R)(np.array(SHADER_LUMA709))')
        src = src.replace('def uber_block(', 'def _uber_block_f32luma(')
        exec(src, U.__dict__)
    return U._uber_block_f32luma(x, u, prec, fused=False, highp_input=highp)


# ------------------------------------------------------------------------------------------
# Golden vectors (numbers only: no shader text, ids, offsets or file names)
# ------------------------------------------------------------------------------------------
PRECISIONS = {'f32': 0, 'f16': 0, 'f16-highp-input': 56}


def golden_inputs():
    g = np.concatenate([[0.0], np.geomspace(2.0 ** -14, 60.0, 40)])
    greys = g[:, None].repeat(3, axis=1)
    special = [
        [-1e-3, -1e-3, -1e-3], [-1e-4, 0.0, 1e-4], [-2e-3, 0.5, 0.18], [0.5, -2e-3, 0.18],
        [0.18, 0.5, -2e-3], [-1e-6, -1e-6, 0.0],
        [1e-4, 1e-4, 1e-4], [5e-5, 5e-5, 5e-5], [2e-4, 1e-4, 5e-5],
        [50.0, 50.0, 50.0], [50.001, 50.001, 50.001], [50.002, 50.002, 50.002],
        [50.003, 50.003, 50.003], [60.0, 0.18, 0.18], [0.18, 60.0, 0.18], [0.18, 0.18, 60.0],
        [25.001, 25.001, 25.001], [33.335, 33.335, 33.335], [38.463, 38.463, 38.463],
        [66.67, 66.67, 66.67], [100.004, 100.004, 100.004],
    ]
    rng = np.random.default_rng(2026)
    v = scene_values()
    rand = v[rng.integers(0, len(v), size=(128 - len(g) - len(special), 3))]
    return r32(np.concatenate([greys, np.array(special), rand]))


def range_edge_inputs(lerp):
    out = []
    for a, b in ((lerp[0], lerp[1]), (lerp[2], lerp[3])):
        if a == 0:
            continue
        for w in (0.0, 1.0):
            L = (w - b) / a
            if L > 0:
                for f in (1 - 1e-3, 1.0, 1 + 1e-3):
                    out.append([L * f] * 3)
    return r32(np.array(out)) if out else np.zeros((0, 3))


def golden():
    import uber_precision_model as U
    cs, _ = codes()
    X = golden_inputs()
    cases = []
    nonfinite = 0
    for code in cs:
        u = uniforms_for(code)
        Xe = range_edge_inputs(u['lerp'])
        allx = np.concatenate([X, Xe])
        for E in EXPOSURES:
            for pname, prog in PRECISIONS.items():
                prec = 'f32' if pname == 'f32' else 'f16'
                y, _ = oracle(prog, allx, u, E, prec)
                nonfinite += int((~np.isfinite(y)).sum())
                b = to8(y)
                cases.append({
                    'name': f'{code}@E{E}:{pname}', 'code': code,
                    'keys': [list(map(float, u['key0'])), list(map(float, u['key1'])),
                             list(map(float, u['key2'])), list(map(float, u['lerp']))],
                    'exposure': E, 'precision': pname,
                    'out': b[:len(X)].tolist(),
                    'range_edge_inputs': Xe.tolist(), 'range_edge_out': b[len(X):].tolist()})
    return {
        'about': 'Golden vectors for the colour grade maths: scene-linear RGB in, 8-bit display '
                 'out. Numbers only. out[i] is the grade of inputs[i] for the case keys and '
                 'exposure; range_edge_inputs are greys at the case\'s Range band edges.',
        'schema': {'inputs': 'scene-linear RGB, float32 values',
                   'keys': '[key0, key1Delta, key2Delta, keyLerp], float32 vec4s',
                   'exposure': 'E, multiplied after the key: max(E + 0, 0)',
                   'precision': 'f32 = binary32 throughout; f16 = every relaxed op in binary16 '
                                '(operands and result, correctly rounded), mediump input; '
                                'f16-highp-input = same, but the luma dot and the saturation '
                                'multiply-add stay binary32',
                   'quantize': 'floor(clamp(v, 0, 1) * 255 + 0.5); NaN -> 0',
                   'unfused': 'no fused multiply-add anywhere'},
        'constants': {'aces_pack': list(map(float, uniforms_for(cs[0])['pack'])),
                      'white_point_upload': float(uniforms_for(cs[0])['wp']),
                      'white_point_add': float(np.float32(0.001)),
                      'luma': [float(np.float32(c)) for c in (0.2125, 0.7154, 0.0721)],
                      'aces_e': float(np.float32(0.14)), 'floor': float(np.float32(1e-4)),
                      'encode_exponent': float(np.float32(0.4545))},
        'inputs': X.tolist(),
        'cases': cases,
        'nonfinite_outputs': nonfinite,
    }, U


def check_golden(path):
    """Re-derive every golden byte with the hand port (f32 and f16, the latter with f32 luma
    constants for the highp-input precision) and count disagreements."""
    import uber_precision_model as U
    d = json.load(open(path))
    X = np.array(d['inputs'])
    bad = collections.Counter()
    for c in d['cases']:
        k0, k1, k2, lerp = (np.array(v) for v in c['keys'])
        u = dict(uniforms_for(c['code']), exposure=c['exposure'])
        assert np.array_equal(r32(u['key0']), r32(k0))
        allx = np.concatenate([X, np.array(c['range_edge_inputs']).reshape(-1, 3)])
        want = np.array(c['out'] + c['range_edge_out'])
        p = c['precision']
        prec = 'f32' if p == 'f32' else 'f16'
        highp = p == 'f16-highp-input'
        h = to8(U.uber_block(allx, u, prec, fused=False, highp_input=highp))
        h2 = to8(hand_port_f32_luma(allx, u, prec, highp))
        bad[f'{p}:hand_port'] += int((h != want).sum())
        bad[f'{p}:hand_port_f32_luma'] += int((h2 != want).sum())
        bad[f'{p}:channels'] += want.size
    return dict(bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--extract', action='store_true')
    ap.add_argument('--disasm', type=int, metavar='PROGRAM')
    ap.add_argument('--classes', action='store_true')
    ap.add_argument('--compare', action='store_true')
    ap.add_argument('--quick', action='store_true', help='10 codes x 256 pixels')
    ap.add_argument('--dot', default='unfused', choices=('unfused', 'fma', 'exact'))
    ap.add_argument('--all-programs', action='store_true',
                    help='with --compare: every one of the 448 on a small grid')
    ap.add_argument('--golden', metavar='PATH')
    ap.add_argument('--check-golden', metavar='PATH')
    a = ap.parse_args()
    if a.extract:
        print(json.dumps(extract()))
    if a.disasm is not None:
        mod, _ = load_program(a.disasm)
        path = os.path.join(ROOT, f'workspace/uber/prog{a.disasm}_disasm.txt')
        open(path, 'w').write('\n'.join(disasm(mod)))
        print(path)
    if a.classes:
        print(json.dumps([{k: v for k, v in c.items() if k != 'members'} for c in classes()],
                         indent=1))
    if a.compare:
        if a.all_programs:
            idx = json.load(open(os.path.join(SPV_DIR, 'index.json')))
            progs = tuple(e['program'] for e in idx)
            summary, failed = {}, {}
            for p in progs:
                try:
                    r = compare((p,), per_combo=16, max_codes=4, dot=a.dot)
                    v = r['programs'][p]
                    summary[p] = {q: v[q]['channel_byte_diff'] for q in ('f32', 'f16')}
                except Exception as e:  # noqa: BLE001
                    failed[p] = str(e)[:80]
            print(json.dumps({'programs': len(progs), 'ran': len(summary),
                              'failed': failed,
                              'any_byte_diff': {p: s for p, s in summary.items()
                                                if s['f32'] or s['f16']},
                              'samples_each': 16 * 6 * 4}, indent=1))
        else:
            kw = dict(per_combo=256, max_codes=10) if a.quick else {}
            print(json.dumps(compare(dot=a.dot, **kw), indent=1, default=str))
    if a.golden:
        g, _ = golden()
        os.makedirs(os.path.dirname(os.path.abspath(a.golden)), exist_ok=True)
        with open(a.golden, 'w') as fh:
            json.dump(g, fh, separators=(',', ':'))
        print(json.dumps({'path': a.golden, 'cases': len(g['cases']),
                          'inputs': len(g['inputs']), 'nonfinite': g['nonfinite_outputs']}))
    if a.check_golden:
        print(json.dumps(check_golden(a.check_golden), indent=1))


if __name__ == '__main__':
    main()
