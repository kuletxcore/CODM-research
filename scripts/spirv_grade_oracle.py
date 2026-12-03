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
# Interpreter
# ------------------------------------------------------------------------------------------


def r32(x):
    return np.asarray(x, dtype=np.float64).astype(np.float32).astype(np.float64)


def r16(x):
    return np.asarray(x, dtype=np.float64).astype(np.float16).astype(np.float64)


class Interp:
    """Executes the fragment entry point over N pixels.

    Values are lists of numpy float64 arrays (one per component), each already rounded to the
    precision of its result. Pointers are ('var', id, path) tuples. Uniform-block members and
    other inputs are bound by name; the sampled colour is returned for every texture sample
    of a binding named in `samples` (default: _MainTex -> scene pixel).
    """

    def __init__(self, mod: Module, prec='f32', trace=False):
        self.m = mod
        self.prec = prec
        self.trace = trace
        self.unhandled = collections.Counter()
        self.op_counts = collections.Counter()
        self.rounded16 = collections.Counter()
        # ids whose stored values must be rounded to f16: RelaxedPrecision variables and
        # struct members
        self.relaxed_member = {(s, i) for (s, i), d in mod.mdec.items() if 0 in d}

    def _round(self, rid, vals, force16=False):
        out = [r32(v) for v in vals]
        if self.prec == 'f16' and (force16 or rid in self.m.relaxed):
            out = [r16(v) for v in out]
            self.rounded16['result'] += 1
        return out

    def run(self, n, uniforms, samples, inputs=None, stop_at=None):
        m = self.m
        self.n = n
        self.samples = samples
        env = {}
        self.env_ref = env
        mem = {}
        for cid in m.consts:
            kind, t, v = m.consts[cid]
            if kind == 'scalar':
                env[cid] = [np.full(n, float(m.scalar_value(cid)))]
            elif kind == 'composite':
                env[cid] = [env[c][0] for c in v]
            else:
                env[cid] = [np.full(n, bool(v))]
        # bind module-scope variables
        for vid, (pt, sc) in m.vars.items():
            vt = m.types[pt][1][1]
            nm = m.names.get(vid, '')
            kind = m.types[vt][0]
            if kind == 'TypeStruct':
                members = m.types[vt][1]
                val = []
                for i, mt in enumerate(members):
                    mn = m.member_names.get((vt, i), f'm{i}')
                    nc = m.ncomp(mt) if mt in m.types else 1
                    if mn in uniforms:
                        u = np.atleast_1d(np.asarray(uniforms[mn], dtype=np.float64))
                        comps = [np.full(n, float(u[c])) if u.ndim == 1 and len(u) == nc and n
                                 else np.broadcast_to(u[..., c] if u.ndim > 1 else u[c], (n,))
                                 for c in range(nc)] if nc > 1 else \
                            [np.broadcast_to(u, (n,)) if u.size == n else np.full(n, float(u[0]))]
                        comps = [r32(c) for c in comps]
                        if self.prec == 'f16' and (vt, i) in self.relaxed_member:
                            comps = [r16(c) for c in comps]
                    else:
                        comps = None
                    val.append(comps)
                mem[vid] = val
            elif nm in (inputs or {}):
                mem[vid] = [np.asarray(c, dtype=np.float64) for c in inputs[nm]]
            else:
                mem[vid] = None
        self.mem = mem
        fn = m.entry()
        # locate function body
        start = next(i for i, (op, o) in enumerate(m.ins) if op == 54 and o[1] == fn)
        body = []
        for op, o in m.ins[start + 1:]:
            if op == 56:
                break
            body.append((op, o))
        labels = {o[0]: i for i, (op, o) in enumerate(body) if op == 248}
        pc = 0
        steps = 0
        out = None
        prev_label = None
        cur_label = None
        while pc < len(body):
            op, o = body[pc]
            steps += 1
            if steps > 200000:
                raise RuntimeError('runaway')
            self.op_counts[OPNAMES.get(op, op)] += 1
            if op == 248:
                prev_label, cur_label = cur_label, o[0]
                pc += 1
                continue
            if op == 59:   # function-local variable
                mem[o[1]] = None
            elif op == 61:
                env[o[1]] = self._round(o[1], self._load(o[2]), self._ptr_relaxed(o[2]))
            elif op == 62:
                self._store(o[0], env[o[1]])
                if self._ptr_relaxed(o[0]) and self.prec == 'f16':
                    self._store(o[0], [r16(v) for v in env[o[1]]])
            elif op == 65:
                env[o[1]] = ('ptr', o[2], tuple(int(env[i][0][0]) for i in o[3:]))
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
                pairs = o[2:]
                for k in range(0, len(pairs), 2):
                    if pairs[k + 1] == prev_label:
                        env[o[1]] = env[pairs[k]]
            elif op in (252,):
                out = 'kill'
                break
            elif op in (253, 254):
                break
            else:
                env[o[1]] = self.exec(op, o, env)
            if stop_at is not None and len(o) >= 2 and o[1] == stop_at:
                return env[o[1]]
            pc += 1
        self.env = env
        return out

    def _ptr_relaxed(self, p):
        m = self.m
        if isinstance(p, tuple):
            return False
        return p in m.relaxed

    def _load(self, pid):
        env = self.env_ref
        if pid in self.mem:
            v = self.mem[pid]
            if v is None:
                raise RuntimeError(f'load of unbound %{pid} {self.m.names.get(pid, "")}')
            return v
        ptr = env[pid]
        assert ptr[0] == 'ptr'
        base = self.mem[ptr[1]]
        v = base
        for k in ptr[2]:
            v = v[k]
            if v is None:
                raise RuntimeError(f'unbound member {ptr} {self.m.names.get(ptr[1])}')
        if isinstance(v, np.ndarray):
            return [v]
        return v

    def _store(self, pid, val):
        if pid in self.mem:
            self.mem[pid] = list(val)
            return
        ptr = self.env_ref[pid]
        base = self.mem[ptr[1]]
        if base is None:
            raise RuntimeError('store into unbound aggregate')
        if len(ptr[2]) == 1:
            if isinstance(base[0], np.ndarray):   # vector component
                base[ptr[2][0]] = val[0]
            else:
                base[ptr[2][0]] = list(val)
        else:
            raise RuntimeError('deep store')

    def exec(self, op, o, env):
        m = self.m
        t, rid = o[0], o[1]
        a = o[2:]
        g = lambda i: env[i]  # noqa: E731
        if op == 12:
            f = a[1]
            args = [g(x) for x in a[2:]]
            nm = GLSL.get(f, f)
            n = len(args[0])
            if nm == 'Exp2':
                r = [np.exp2(x) for x in args[0]]
            elif nm == 'Log2':
                with np.errstate(divide='ignore', invalid='ignore'):
                    r = [np.log2(x) for x in args[0]]
            elif nm == 'Exp':
                r = [np.exp(x) for x in args[0]]
            elif nm == 'Log':
                with np.errstate(divide='ignore', invalid='ignore'):
                    r = [np.log(x) for x in args[0]]
            elif nm == 'Pow':
                with np.errstate(divide='ignore', invalid='ignore'):
                    r = [np.power(x, y) for x, y in zip(args[0], args[1])]
            elif nm == 'FMin':
                r = [np.minimum(x, y) for x, y in zip(args[0], args[1])]
            elif nm == 'FMax':
                r = [np.maximum(x, y) for x, y in zip(args[0], args[1])]
            elif nm == 'FClamp':
                r = [np.minimum(np.maximum(x, lo), hi) for x, lo, hi in zip(*args)]
            elif nm == 'FMix':
                r = [x + (y - x) * s for x, y, s in zip(*args)]
            elif nm == 'Fma':
                r = [x * y + z for x, y, z in zip(*args)]
            elif nm == 'FAbs':
                r = [np.abs(x) for x in args[0]]
            elif nm == 'Sqrt':
                r = [np.sqrt(x) for x in args[0]]
            elif nm == 'InverseSqrt':
                r = [1 / np.sqrt(x) for x in args[0]]
            elif nm == 'Floor':
                r = [np.floor(x) for x in args[0]]
            elif nm == 'Fract':
                r = [x - np.floor(x) for x in args[0]]
            elif nm == 'Step':
                r = [(x >= e).astype(np.float64) for e, x in zip(args[0], args[1])]
            elif nm == 'Length':
                r = [np.sqrt(sum(x * x for x in args[0]))]
            else:
                self.unhandled[f'GLSL.{nm}'] += 1
                r = [np.full(self.n, np.nan)] * m.ncomp(t)
            del n
            return self._round(rid, r)
        if op in (129, 131, 133, 136):
            x, y = g(a[0]), g(a[1])
            with np.errstate(divide='ignore', invalid='ignore'):
                f = {129: np.add, 131: np.subtract, 133: np.multiply, 136: np.divide}[op]
                return self._round(rid, [f(p, q) for p, q in zip(x, y)])
        if op == 127:
            return self._round(rid, [-v for v in g(a[0])])
        if op == 142:
            s = g(a[1])[0]
            return self._round(rid, [v * s for v in g(a[0])])
        if op == 148:
            x, y = g(a[0]), g(a[1])
            # dot as written by a straightforward implementation: products then sum in order
            acc = x[0] * y[0]
            for p, q in zip(x[1:], y[1:]):
                acc = acc + p * q
            return self._round(rid, [acc])
        if op == 80:
            comps = []
            for x in a:
                comps.extend(g(x))
            return self._round(rid, comps) if m.is_float(t) else comps
        if op == 81:
            v = g(a[0])
            for idx in a[1:]:
                v = [v[idx]]
            return v
        if op == 82:
            obj, comp = g(a[0]), list(g(a[1]))
            comp[a[2]] = obj[0]
            return comp
        if op == 79:
            v1, v2 = g(a[0]), g(a[1])
            both = list(v1) + list(v2)
            return [both[i] if i != 0xffffffff else np.zeros(self.n) for i in a[2:]]
        if op == 169:
            c, x, y = g(a[0]), g(a[1]), g(a[2])
            if len(c) == 1 and len(x) > 1:
                c = c * len(x)
            return [np.where(cc, p, q) for cc, p, q in zip(c, x, y)]
        if op in (184, 186, 188, 190, 180, 182):
            f = {184: np.less, 186: np.greater, 188: np.less_equal, 190: np.greater_equal,
                 180: np.equal, 182: np.not_equal}[op]
            return [f(p, q) for p, q in zip(g(a[0]), g(a[1]))]
        if op in (170, 171, 173, 175, 177):
            f = {170: np.equal, 171: np.not_equal, 173: np.greater, 175: np.greater_equal,
                 177: np.less}[op]
            return [f(p, q) for p, q in zip(g(a[0]), g(a[1]))]
        if op in (166, 167):
            f = np.logical_or if op == 166 else np.logical_and
            return [f(p, q) for p, q in zip(g(a[0]), g(a[1]))]
        if op == 168:
            return [np.logical_not(p) for p in g(a[0])]
        if op in (154, 155):
            f = np.logical_or.reduce if op == 154 else np.logical_and.reduce
            return [f(np.array(g(a[0])), axis=0)]
        if op == 86:
            return ('sampled', a[0])
        if op in (87, 88):
            si = g(a[0])
            img_var = self._image_var(a[0])
            nm = self.m.names.get(img_var, str(img_var))
            if nm not in self.samples:
                raise RuntimeError(f'sample of unbound texture {nm}')
            v = self.samples[nm]
            del si
            return self._round(rid, [np.asarray(c, dtype=np.float64) for c in v])
        if op in (110, 111, 113, 109, 128, 130, 132, 126):
            x = g(a[0])
            if op == 126:
                return [-v for v in x]
            if op in (128, 130, 132):
                f = {128: np.add, 130: np.subtract, 132: np.multiply}[op]
                return [f(p, q) for p, q in zip(x, g(a[1]))]
            return self._round(rid, x) if m.is_float(t) else [np.trunc(v) for v in x]
        self.unhandled[OPNAMES.get(op, op)] += 1
        raise RuntimeError(f'unhandled op {OPNAMES.get(op, op)}')

    def _image_var(self, sid):
        # find the OpLoad that produced the sampled image's image operand
        for op, o in self.m.ins:
            if op == 86 and o[1] == sid:
                img = o[2]
                for op2, o2 in self.m.ins:
                    if op2 == 61 and o2[1] == img:
                        return o2[2]
        return None


def run_module(mod, x, uniforms, prec='f32', extra_samples=None, inputs=None):
    """x: (N,3) scene-linear; returns the interpreter (its .mem holds the outputs)."""
    it = Interp(mod, prec)
    n = x.shape[0]
    samples = {'_MainTex': [x[:, 0], x[:, 1], x[:, 2], np.ones(n)]}
    if extra_samples:
        samples.update(extra_samples)
    it.result = it.run(n, uniforms, samples, inputs or {})
    return it


if __name__ == '__main__' and '--extract-only' in sys.argv:
    print(json.dumps(extract()))
