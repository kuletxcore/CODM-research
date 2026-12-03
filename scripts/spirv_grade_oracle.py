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


