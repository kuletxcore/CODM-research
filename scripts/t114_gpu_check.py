#!/usr/bin/env python3
"""T-114: run the shipped Uber grade fragment (Vulkan SPIR-V, E-0500) on a software Vulkan device
and compare it with scripts/uber_precision_model.py and the T-107 golden vectors.

No game bytes here. The fragment module is read from git-ignored workspace/uber/spirv/ (made by
`scripts/spirv_grade_oracle.py --extract`, which decodes SZSK[1] the way E-0500 did); nothing it
outputs is written outside workspace/ (AGENTS.md rule 2).

    scripts/assemble_apk.sh --packs && scripts/setup_smolv.sh && scripts/setup_decoders.sh pyooz
    workspace/tools/venv/bin/python scripts/spirv_grade_oracle.py --extract
    python3 scripts/make_golden.py workspace/t107/golden.json
    cc -O2 -o workspace/t114/vkh scripts/t114_vk_harness.c -lvulkan
    workspace/tools/venv/bin/python scripts/t114_gpu_check.py [--program 0] [--out workspace/t114/result.json]

Uniform block layout (std140, from the module's OpMemberDecorate offsets; names from the GLES3
twin of the same program, as spirv_grade_oracle.bind_names): 0 _OnePassToggle, 4 _CameraExposure,
8 _ExposueOffsetValue, 16 _aces_pack, 32 _aces_whitePoint_scalar, 48 key0, 64 key1Delta,
80 key2Delta, 96 keyLerpData, 112 _CornerVignetteColor, 128 _CornerVignetteSize,
132 _CornerVignetteSoftness, 136 _CornerVignetteOpacity. Values per code: key0/key1Delta/
key2Delta/keyLerpData from golden.json (grade_reference.uniforms_from_code, the E-0176..E-0179
formula that scripts/bcgs_uniforms.py traces), _aces_pack and the white point from
uber_precision_model.shader_uniforms, exposure 1, offset 0, one-pass toggle 0, vignette off.
Nothing is fitted or tuned.
"""
import argparse
import hashlib
import json
import os
import struct
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import uber_precision_model as U  # noqa: E402

W = os.path.join(ROOT, 'workspace/t114')
VERT = """#version 450
layout(location = 0) out vec2 vs_TEXCOORD0;
void main() {
    vec2 p = vec2((gl_VertexIndex << 1) & 2, gl_VertexIndex & 2);
    vs_TEXCOORD0 = p;
    gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
}
"""
LAYOUT = [('_OnePassToggle', 0, 1), ('_CameraExposure', 4, 1), ('_ExposueOffsetValue', 8, 1),
          ('_aces_pack', 16, 4), ('_aces_whitePoint_scalar', 32, 1), ('key0', 48, 4),
          ('key1Delta', 64, 4), ('key2Delta', 80, 4), ('keyLerpData', 96, 4),
          ('_CornerVignetteColor', 112, 4), ('_CornerVignetteSize', 128, 1),
          ('_CornerVignetteSoftness', 132, 1), ('_CornerVignetteOpacity', 136, 1)]


def ubo_bytes(vals):
    b = bytearray(144)
    for name, off, n in LAYOUT:
        v = np.atleast_1d(np.asarray(vals.get(name, (0.0,) * n), dtype=np.float64)).astype(np.float32)
        assert v.size == n, name
        struct.pack_into('<%df' % n, b, off, *v.tolist())
    return bytes(b)


def build_vert():
    os.makedirs(W, exist_ok=True)
    src, spv = os.path.join(W, 'fullscreen.vert'), os.path.join(W, 'fullscreen.vert.spv')
    open(src, 'w').write(VERT)
    subprocess.run(['glslangValidator', '-V', '--quiet', src, '-o', spv], check=True)
    return spv


def gpu(vert, frag, x, vals, fmt, tag):
    n = x.shape[0]
    rgba = np.concatenate([x, np.ones((n, 1))], axis=1).astype('<f4')
    inp, ub, out = (os.path.join(W, f'{tag}.{e}') for e in ('in', 'ubo', fmt))
    rgba.tofile(inp)
    open(ub, 'wb').write(ubo_bytes(vals))
    r = subprocess.run([os.path.join(W, 'vkh'), vert, frag, inp, ub, str(n), fmt, out],
                       check=True, capture_output=True, text=True)
    dt = '<f4' if fmt == 'f32' else 'u1'
    return np.fromfile(out, dtype=dt).reshape(n, 4)[:, :3].astype(np.float64), r.stderr.strip()


def uniforms(case):
    u = U.shader_uniforms(case['code'])
    vals = {'_CameraExposure': 1.0, '_aces_pack': u['pack'], '_aces_whitePoint_scalar': u['wp'],
            'key0': case['key0'], 'key1Delta': case['key1Delta'], 'key2Delta': case['key2Delta'],
            'keyLerpData': case['keyLerp'], '_CornerVignetteSoftness': 1.0}
    # consistency: golden's keys are the ones the model uses
    for a, b in (('key0', 'key0'), ('key1Delta', 'key1'), ('key2Delta', 'key2'), ('keyLerpData', 'lerp')):
        assert np.allclose(U.r32(np.array(vals[a])), U.r32(u[b]), rtol=0, atol=0), (case['name'], a)
    return vals, u


def to8_round(v):
    return np.floor(np.clip(v, 0, 1) * 255 + 0.5).astype(np.int64)


def neutral_inputs(u):
    """Scene-linear input per target byte 0..255 for the neutral code, per channel: bisection of
    the f64 model so that each channel's display value equals b/255 (then rounded to float32).
    Neutral keys are not white (key0 carries the profile's white balance), but with key1Delta =
    key2Delta = 0 and key0.w = 1 the luma term cancels, so the channels are independent."""
    t = np.repeat((np.arange(256) / 255.0)[:, None], 3, axis=1)
    lo, hi = np.zeros_like(t), np.full_like(t, 64.0)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        y = U.uber_block(mid, u, 'f64', fused=False)
        lo, hi = np.where(y < t, mid, lo), np.where(y < t, hi, mid)
    return U.r32(0.5 * (lo + hi))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--program', type=int, default=0)
    ap.add_argument('--golden', default=os.path.join(ROOT, 'workspace/t107/golden.json'))
    ap.add_argument('--out', default=os.path.join(W, 'result.json'))
    a = ap.parse_args()
    frag = os.path.join(ROOT, f'workspace/uber/spirv/prog{a.program:04d}.spv')
    spv_sha = hashlib.sha256(open(frag, 'rb').read()).hexdigest()
    gold = json.load(open(a.golden))
    gold_sha = hashlib.sha256(open(a.golden, 'rb').read()).hexdigest()
    x = np.array(gold['grid'], dtype=np.float64)
    vert = build_vert()
    rows, worst, device = [], [], None
    for c in gold['cases']:
        vals, u = uniforms(c)
        g32, device = gpu(vert, frag, x, vals, 'f32', 'case')
        g8, _ = gpu(vert, frag, x, vals, 'u8', 'case')
        gd, g8gold = np.array(c['display']), np.array(c['out8'])
        m_unf = U.uber_block(x, u, 'f32', fused=False)
        m_fma = U.uber_block(x, u, 'f32', fused=True)
        nan = int(np.isnan(g32).sum())
        d_gold = np.abs(g32 - gd)
        d8_gold = np.abs(to8_round(g32) - g8gold)
        d8_u8 = np.abs(g8 - g8gold)
        row = {'name': c['name'], 'code': c['code'], 'nan': nan,
               'max_abs_float_vs_golden': float(np.nanmax(d_gold)),
               'max_abs_float_vs_model_f32_unfused': float(np.nanmax(np.abs(g32 - m_unf))),
               'max_abs_float_vs_model_f32_fused': float(np.nanmax(np.abs(g32 - m_fma))),
               'max_8bit_vs_golden_out8 (f32 target, round)': int(d8_gold.max()),
               'max_8bit_vs_golden_out8 (UNORM8 target)': int(d8_u8.max()),
               'max_8bit_UNORM8_vs_round(f32 target)': int(np.abs(g8 - to8_round(g32)).max())}
        rows.append(row)
        for i in range(x.shape[0]):
            for ch in range(3):
                worst.append((float(d_gold[i, ch]), c['name'], c['code'], x[i].tolist(), 'RGB'[ch],
                              float(g32[i, ch]), float(gd[i, ch]), int(g8[i, ch]), int(g8gold[i, ch])))
    worst.sort(key=lambda t: -t[0])
    # neutral identity (E-0546)
    neu = next(c for c in gold['cases'] if c['name'] == 'neutral')
    vals, u = uniforms(neu)
    xn = neutral_inputs(u)
    n32, _ = gpu(vert, frag, xn, vals, 'f32', 'neutral')
    n8, _ = gpu(vert, frag, xn, vals, 'u8', 'neutral')
    src = np.arange(256)[:, None]
    dev_u8 = n8.astype(np.int64) - src
    dev_rd = to8_round(n32) - src
    neutral = {'max_abs_delta_bytes_ge4_UNORM8': int(np.abs(dev_u8[4:]).max()),
               'max_abs_delta_bytes_ge4_round_f32': int(np.abs(dev_rd[4:]).max()),
               'bytes_0_3_delta_UNORM8_rgb': dev_u8[:4].tolist(), 'bytes_0_3_delta_round_f32_rgb': dev_rd[:4].tolist(),
               'failing_bytes_ge4': sorted({int(b) for b in np.nonzero(dev_u8[4:] != 0)[0] + 4})}
    summ = {
        'spirv': os.path.relpath(frag, ROOT), 'spirv_sha256': spv_sha, 'golden_sha256': gold_sha,
        'device': device, 'cases': len(rows), 'inputs_per_case': int(x.shape[0]),
        'nan_total': sum(r['nan'] for r in rows),
        'max_float_vs_golden': max(r['max_abs_float_vs_golden'] for r in rows),
        'max_float_vs_model_unfused': max(r['max_abs_float_vs_model_f32_unfused'] for r in rows),
        'max_float_vs_model_fused': max(r['max_abs_float_vs_model_f32_fused'] for r in rows),
        'max_8bit_round_vs_golden': max(r['max_8bit_vs_golden_out8 (f32 target, round)'] for r in rows),
        'max_8bit_unorm_vs_golden': max(r['max_8bit_vs_golden_out8 (UNORM8 target)'] for r in rows),
        'neutral_identity': neutral,
    }
    summ['pass'] = bool(summ['max_8bit_unorm_vs_golden'] <= 1 and summ['max_8bit_round_vs_golden'] <= 1
                        and summ['nan_total'] == 0 and neutral['max_abs_delta_bytes_ge4_UNORM8'] == 0
                        and neutral['max_abs_delta_bytes_ge4_round_f32'] == 0)
    keys = ('abs_diff', 'case', 'code', 'input', 'channel', 'gpu_f32', 'golden_display', 'gpu_u8', 'golden_out8')
    out = {'summary': summ, 'per_code': rows, 'worst5': [dict(zip(keys, w)) for w in worst[:5]]}
    json.dump(out, open(a.out, 'w'), indent=1)
    print(json.dumps({'summary': summ, 'worst5': out['worst5']}, indent=1))


if __name__ == '__main__':
    main()
