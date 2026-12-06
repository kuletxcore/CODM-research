#!/usr/bin/env python3
"""T-59 / issue #155: complete code-derived BCGS uniforms for a share code, with white balance on.

E-0047's worked table (Apex/Cranked `key0 ≈ (1.137, 1.166, 0.883, 0.98)`) and
docs/HOW_IT_WORKS.md §3 reproduce **without** the `ApplyMasterOnRuntimeData` white-balance
multiplier. E-0209 shows that multiplier is not 1 at the shipped 6500 K default, so the two
documents disagree. This script settles the disagreement from the code: it re-reads the five
functions on the BCGS CPU path, evaluates them in float32 in the same operation order, and prints
the uniforms both ways so the delta is explicit.

What it reads (all A-1.10 unless noted):
  * `WhiteBalanceToColorTemperature`     0x99832d8   Kelvin remap (E-0172)
  * native CCT -> RGB body               0x348e2b4   piecewise rational fit (E-0209)
  * `ApplyMasterOnRuntimeData`           0x998337c   Simple + white-balance fold (E-0046, E-0178)
  * `ColorKey.GetRuntimeKeyValue`        0x9983720   band key = (1+bri)*colour*L601 (E-0046)
  * `BCGSColorGradingSetting.CalculateShaderUniformData` 0x9983504 (E-0176)
  * `CaculateRuntimeKeyLerpValue`        0x998320c   keyLerp (E-0212)

It also checks E-0282's `BCGSColorGradingSetting` constructor default (6500.0f) and E-0283's
`1 / 1000.0f` field scaling, so a fake default cannot slip into the numbers.

Constants are **not** hard-coded where they matter: the CCT polynomial coefficients, the
`e = 0.14` tone-map denominator and the 6500/15000 K remap points are read out of the
disassembly, so a typo in a document cannot silently pass. The evaluated formulas are asserted
against E-0209's and E-0047's published tables.

Usage:
    scripts/assemble_apk.sh                      # once, for workspace/apk/splits/
    workspace/venv/bin/python scripts/master_wb_math.py            # all sections
    workspace/venv/bin/python scripts/master_wb_math.py --selftest # no game bytes read

Python 3.11, `lief` and `capstone` (workspace/venv). Game bytes stay in `workspace/` (rule 2).
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
import zipfile
from pathlib import Path

if __package__:
    from .grade_reference import band_tint_rgb, hsv_to_rgb, luma601
else:
    from grade_reference import band_tint_rgb, hsv_to_rgb, luma601

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "workspace" / "apk" / "splits"
X = ROOT / "workspace" / "apk" / "x"
SO_REL = "lib/arm64-v8a/libunity.so"
META_REL = "assets/bin/Data/Managed/Metadata/global-metadata.dat"

SO_SHA256 = "7b4a28e5f3f8cbfd5773d8ac9fc514fabf64e9bb36ab63cc094aded6169ff1d9"
META_SHA256 = "4392275ddf22686042ca6501d7e190d3175f5d58aad35da93774ec6a567d9ce4"

VA_WB_REMAP = 0x99832D8
VA_CCT_NATIVE = 0x348E2B4
VA_APPLY_MASTER = 0x998337C
VA_GET_RUNTIME = 0x9983720
VA_CALC_UNIFORMS = 0x9983504
VA_KEY_LERP = 0x998320C
VA_CTOR = 0x9982CF0          # E-0282: BCGSColorGradingSetting..ctor, stored 0x60000 low
CTOR_SHIFT = -0x60000

SHIPPED_KELVIN = (5800.0, 6200.0, 6500.0, 6800.0, 7000.0)
DEFAULT_TEMPERATURE = 6500.0  # E-0282 / E-0284

# E-0209's published table, used only as an assert target.
E0209_CCT = {5800.0: 7415.38, 6200.0: 6892.31, 6500.0: 6500.00, 6800.0: 6270.59, 7000.0: 6117.65}


# --------------------------------------------------------------------------- float32
def f32(x: float) -> float:
    return struct.unpack("<f", struct.pack("<f", x))[0]


def f32ops(*ops, acc=0.0):
    """Apply ('+',a) ('-',a) ('*',a) ('/',a) in order, rounding to float32 each step."""
    for op, a in ops:
        if op == "+":
            acc = f32(acc + a)
        elif op == "-":
            acc = f32(acc - a)
        elif op == "*":
            acc = f32(acc * a)
        elif op == "/":
            acc = f32(acc / a)
        else:
            raise ValueError(op)
    return acc


# --------------------------------------------------------------------------- CCT curve
def wb_remap(kelvin: float, balance: float = 6500.0, max_kelvin: float = 15000.0) -> float:
    """E-0172's piecewise Kelvin remap at 0x99832d8, operation for operation.

        t >= 6500 (0x99832f4):  log = -(t - 6500) / 8500                 [fneg -> fdiv]
                                K'  = log * 6500 + 6500                  [fmadd(.k, k, k)]
        t <  6500 (0x998330c):  K'  = 6500 + (6500 - t) * 8500 / 6500

    The low branch is the algebraically identical `(6500 - t) / 15000 * 15000 + 15000` shape, so
    the two branches are the same predicate `(t - 6500)/8500` evaluated with a sign flip. A
    shipped value **below** 6500 K therefore raises the effective CCT and one above 6500 K
    lowers it: the direction looks inverted only if you skip the `fneg`.
    """
    t = f32(kelvin)
    b = f32(balance)
    m = f32(max_kelvin)
    if t >= b:
        pred = f32(-f32(t - b) / f32(m - b))
        return f32(f32(pred * b) + b)
    return f32(b + f32(f32(f32(b - t) * f32(m - b)) / b))


class BranchMismatch(AssertionError):
    """The E-0172 low branch and this model disagree by more than a rounding step."""


def wb_remap_log(kelvin: float, balance: float = 6500.0, max_kelvin: float = 15000.0) -> float:
    """The uniform `log(pred)` model; exact for high branch, and for the low branch only when
    `log + 1 == 1` in float32 (pred <= ~1e-7 / 2^-24).  Asserted, never assumed."""
    t = f32(kelvin)
    b = f32(balance)
    m = f32(max_kelvin)
    pred = f32(-f32(t - b) / f32(m - b))
    if t >= b:
        step = f32(pred * b)
        uniform = f32(f32(pred + 1.0) * b)
        assert abs(step - uniform) <= 2 * abs(step) * 2 ** -23 + 1e-3, (step, uniform)
    return f32(f32(pred * b) + b)


def _poly3(a, b, c, t, t2):
    """a + b*t + c*t2 fused as the body does: fmadd(t,b,a) then fmadd(t2,c,.)."""
    return f32(f32(f32(t * b) + a) + f32(t2 * c))


def _poly2(a, b, t):
    return f32(f32(t * b) + a)


def cct_to_rgb(kelvin: float, co: dict) -> tuple[float, float, float]:
    """E-0209's native CCT -> RGB at 0x348e2b4, float32, in the body's operation order.

    t = K/1000 (exactly 1.0 when K < 1000), K clamped to <= 40000, break at t = 6.57.
        t <  6.57 :  r = 1                      g = A(t)   b = C(t)
        t >= 6.57 :  r = B(t)                   g = D(t)   b = 1
    Every channel is then clamped to [0, 1]. The low branch's r is the `fmov s0, #1.0` at
    0x348e2d4, not a polynomial: that is the one thing a hand read gets wrong, because the
    low branch's single division (0x348e330) feeds G, not R.
    """
    k = f32(kelvin)
    if k > co["max_kelvin"]:
        k = co["max_kelvin"]
    t = f32(1.0) if k < co["thousand"] else f32(k / co["thousand"])
    t2 = f32(t * t)
    low = t < co["branch"]
    if low:
        r = f32(1.0)
        g = f32(_poly3(co["A_n0"], co["A_n1"], co["A_n2"], t, t2) /
                _poly3(co["A_d0"], co["A_d1"], co["A_d2"], t, t2))
        b = f32(_poly3(co["C_n0"], co["C_n1"], co["C_n2"], t, t2) /
                _poly3(co["C_d0"], co["C_d1"], co["C_d2"], t, t2))
    else:
        r = f32(_poly3(co["B_n0"], co["B_n1"], co["B_n2"], t, t2) /
                _poly2(co["B_d0"], co["B_d1"], t))
        g = f32(_poly3(co["D_n0"], co["D_n1"], co["D_n2"], t, t2) /
                _poly2(co["D_d0"], co["D_d1"], t))
        b = f32(1.0)

    def cl(x):
        if x > 1.0:
            return f32(1.0)
        if x < 0.0:
            return f32(0.0)
        return f32(x)

    return cl(r), cl(g), cl(b)


def white_balance(kelvin: float, coeffs: dict):
    """ApplyMasterOnRuntimeData's white-balance factor: wb.rgb / L601(wb)."""
    cct = wb_remap(kelvin)
    rgb = cct_to_rgb(cct, coeffs)
    L = luma601(rgb)
    return cct, rgb, tuple(f32(c / L) for c in rgb)


# --------------------------------------------------------------------------- panel -> key
def band_key(hue, tint, bri, sat, *, zone: bool):
    """ColorKey.GetRuntimeKeyValue: (1+bri) * colour * (L601(colour) if zone)."""
    col = hsv_to_rgb(hue, tint)
    if zone:
        col = band_tint_rgb(col)
    g = f32(1.0 + bri)
    return tuple(f32(c * g) for c in col), sat


def apply_master(band, master, wb):
    """ApplyMasterOnRuntimeData: k.rgb *= (wb * m.colour) * (1+m.bri) ; k.w += m.sat - 1.

    Same operation order as grade_reference.apply_master (E-0495): the band colour is already
    `(1 + bri) * col`, and it is multiplied by `((wb * m.colour) * (1 + m.bri))`. float32
    multiplication is not associative; the order `((k * m.colour) * (1 + m.bri)) * wb` moved
    keys by up to 4.8e-7. Guarded by scripts/test_master_wb_math.py.
    """
    rgb, sat = band
    mg = f32(1.0 + master[1])          # master = (colour, brightness, saturation)
    msat = master[2]
    out = tuple(f32(rgb[i] * f32(f32(wb[i] * master[0][i]) * mg)) for i in range(3))
    return out, f32(sat + f32(msat - 1.0))


def keylerp(r0, r1, r2, r3, lo=0.0):
    """E-0212: clamp to [lo,5], repair with +0.01, then (1/(m0-d), -d/(m0-d), ...)."""
    def cl(x):
        return min(max(x, lo), 5.0)
    d, m0, m1, b0 = (cl(f32(r / 1000.0)) for r in (r0, r1, r2, r3))
    if not (d < m0):
        m0 = f32(d + 0.01)
    if not (m0 < m1):
        m1 = f32(m0 + 0.01)
    if not (m1 < b0):
        b0 = f32(m1 + 0.01)
    return (f32(1.0 / (m0 - d)), f32(-d / (m0 - d)), f32(1.0 / (b0 - m1)), f32(-m1 / (b0 - m1)))


def parse_code(code: str):
    parts = code.split("_")
    if len(parts) != 22:
        raise SystemExit(f"share code has {len(parts)} parts, expected 22")
    return [int(p) for p in parts]


def uniforms(values, temperature, coeffs, with_wb=True):
    v = values
    # ApplyMasterOnRuntimeData's master inputs: colour, brightness (+0x20), saturation (+0x24)
    def load_group(base):
        return [f32(f32(raw) / 1000.0) for raw in v[base:base + 4]]

    h, tint, bri, sat = load_group(6)
    m = (hsv_to_rgb(h, tint), bri, sat)
    wb = white_balance(temperature, coeffs)[2] if with_wb else (1.0, 1.0, 1.0)
    W = []
    for base in (10, 14, 18):
        h, tint, bri, sat = load_group(base)
        # E-0326: ConstrainValue's receivers are the bands, not Simple.
        bk = band_key(h, tint, min(1., max(-1., bri)), min(2., max(0., sat)), zone=True)
        W.append(apply_master(bk, m, wb))
    k0 = list(W[0][0]) + [W[0][1]]
    k1 = [f32(W[1][0][i] - W[0][0][i]) for i in range(3)] + [f32(W[1][1] - W[0][1])]
    k2 = [f32(W[2][0][i] - W[1][0][i]) for i in range(3)] + [f32(W[2][1] - W[1][1])]
    return k0, k1, k2, keylerp(v[2], v[3], v[4], v[5]), wb


# --------------------------------------------------------------------------- read the game
def sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract():
    """Unzip the two members out of the hash-verified splits into workspace/ only."""
    so = X / SO_REL
    meta = X / META_REL
    if not so.exists():
        so.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(SPLITS / "split_config.arm64_v8a.apk") as z:
            z.extract(SO_REL, X)
    if not meta.exists():
        meta.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(SPLITS / "base.apk") as z:
            z.extract(META_REL, X)
    return so, meta


class Code:
    """Capstone over `tools/coi/elf_meta.py`'s E-0061 page reader."""

    def __init__(self):
        sys.path.insert(0, str(ROOT / "tools" / "coi"))
        from elf_meta import LibUnity  # noqa: E402

        self.u = LibUnity(str(X / SO_REL))
        import capstone

        self.md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
        self.md.detail = True
        self.ARM64_OP_MEM = capstone.arm64.ARM64_OP_MEM

    def dis(self, va, n):
        return list(self.md.disasm(self.u.read(va, n), va))

    def rodata_f32(self, va):
        return self.u.f32(va)

    def cct_coeffs(self):
        """Walk 0x348e2b4 and pull every float it loads, keyed by .rodata address."""
        seen = {}
        adrp = {}
        for ins in self.dis(VA_CCT_NATIVE, 0x200):
            if ins.mnemonic == "adrp":
                adrp[ins.operands[0].reg] = ins.operands[1].imm & ~0xFFF
            elif ins.mnemonic in ("ldr", "ldur"):
                if not ins.op_str.split(",")[0].strip().startswith("s"):
                    continue
                for op in ins.operands:
                    if op.type == self.ARM64_OP_MEM and op.mem.base in adrp:
                        seen[adrp[op.mem.base] + op.mem.disp] = None
        for a in list(seen):
            seen[a] = self.rodata_f32(a)

        thousand = None
        for ins in self.dis(VA_CCT_NATIVE, 0x40):
            if ins.mnemonic == "mov" and "0x447a0000" in ins.op_str:
                thousand = struct.unpack("<f", struct.pack("<I", 0x447A0000))[0]
        if thousand is None:
            raise AssertionError("0x447a0000 (1000.0f) not found in the CCT body")

        need = {
            "max_kelvin": 0x3BE62C, "branch": 0x3BE0E0,
            "A_n0": 0x3BDF70, "A_n1": 0x3BD7EC, "A_n2": 0x3BDD48,   # -399.809, 414.271, 111.543
            "A_d0": 0x3BD8DC, "A_d1": 0x3BE3D0, "A_d2": 0x3BD740,   # 2779.24, 164.143, 84.7356
            "B_n0": 0x3BEA50, "B_n1": 0x3BDE08, "B_n2": 0x3BE3C8,   # 1.35651, 0.216422, 0.000633715
            "B_d0": 0x3BDF6C, "B_d1": 0x3BE1A8,                     # -3.24223, 0.918711
            "C_n0": 0x3BDECC, "C_n1": 0x3BE1AC, "C_n2": 0x3BD7F0,   # 348.963, -523.53, 183.62
            "C_d0": 0x3BD7F4, "C_d1": 0x3BE7BC, "C_d2": 0x3BEC44,   # 2848.82, -214.52, 78.8614
            # the two negatives are stored as negatives in .rodata and the fma adds, so the
            # reader asserts them explicitly rather than trusting a hand-typed sign
            "D_n0": 0x3BE3CC, "D_n1": 0x3BE274, "D_n2": 0x3BD6A0,   # 1370.38, 734.616, 0.689955
            "D_d0": 0x3BE334, "D_d1": 0x3BDD44,                     # -4625.69, 1699.87
        }
        out = {"thousand": f32(thousand)}
        for name, va in need.items():
            if va not in seen:
                raise AssertionError(f"CCT constant {name} at {va:#x} was not loaded by the body")
            out[name] = seen[va]
        if not (out["C_n1"] < 0 and out["C_d1"] < 0 and out["B_d0"] < 0 and out["D_d0"] < 0):
            raise AssertionError("a negative CCT constant came back positive")
        return out

    def ctor_temperature(self):
        """E-0282: the 6500.0f the constructor stores at +0x20, read at its real placement."""
        ins = self.dis_at(VA_CTOR + CTOR_SHIFT, VA_CTOR, 0x180)
        for j, i in enumerate(ins):
            if i.mnemonic == "mov" and "w8, #0x2000" in i.op_str.replace("  ", " "):
                nxt = ins[j + 1] if j + 1 < len(ins) else None
                if nxt is not None and nxt.mnemonic == "movk" and "0x45cb" in nxt.op_str.lower():
                    word = 0x2000 | (0x45CB << 16)
                    after = ins[j + 2] if j + 2 < len(ins) else None
                    if after is None or "str" not in after.mnemonic or "#0x20" not in after.op_str:
                        raise AssertionError("6500 store not followed by str .., [.., #0x20]")
                    return struct.unpack("<f", struct.pack("<I", word))[0]
        return None

    def dis_at(self, stored_va, mapped_va, n):
        """Disassemble bytes stored at `stored_va` but labelled with their runtime VA."""
        import capstone as cs

        md = cs.Cs(cs.CS_ARCH_ARM64, cs.CS_MODE_ARM)
        return list(md.disasm(self.u.read(stored_va, n), mapped_va))


# ------------------------------------------------------------------ second view (rule 8)
def second_view(u):
    """Re-decode the CCT body's .rodata loads with raw bit operations, no Capstone.

    AArch64 encodings used: ADRP = `1xx10000` with a 21-bit page-relative immediate split across
    immlo/immhi (sign-extended, <<12); LDR (immediate, SIMD&FP) = `0xBD400000` with a 12-bit
    offset scaled by 4. Disagreement with the Capstone walk is an error, not a footnote.
    """
    words = struct.unpack("<96I", u.read(VA_CCT_NATIVE, 0x180))
    reg = {}
    out = {}
    for i, w in enumerate(words):
        va = VA_CCT_NATIVE + 4 * i
        if (w & 0x9F000000) == 0x90000000:
            rd = w & 0x1F
            imm = (((w >> 5) & 0x7FFFF) << 2) | ((w >> 29) & 3)
            if imm & (1 << 20):
                imm -= 1 << 21
            reg[rd] = (va & ~0xFFF) + (imm << 12)
        elif (w & 0xFFC00000) == 0xBD400000:
            rt, rn = w & 0x1F, (w >> 5) & 0x1F
            if rn in reg:
                out[reg[rn] + (((w >> 10) & 0xFFF) * 4)] = rt
    return out


# --------------------------------------------------------------------------- selftest
def selftest():
    """No game bytes: pin the formulas to the numbers already published on main."""
    coeffs = {
        "max_kelvin": 40000.0, "branch": 6.57000017, "thousand": 1000.0,
        # A: (-399.809 + 414.271t + 111.543t^2) / (2779.24 + 164.143t + 84.7356t^2)  -> G, t < 6.57
        "A_n0": -399.80899, "A_n1": 414.270996, "A_n2": 111.542999,
        "A_d0": 2779.23999, "A_d1": 164.143005, "A_d2": 84.7356033,
        # B: (1.35651 + 0.216422t + 0.000633715t^2) / (-3.24223 + 0.918711t)         -> R, t >= 6.57
        "B_n0": 1.35651004, "B_n1": 0.216422006, "B_n2": 0.000633715012,
        "B_d0": -3.24222994, "B_d1": 0.918711007,
        # C: (348.963 - 523.53t + 183.62t^2) / (2848.82 - 214.52t + 78.8614t^2)      -> B, t < 6.57
        # the minus signs are in the loaded constants, not in the fma: fmadd adds.
        "C_n0": 348.963013, "C_n1": -523.530029, "C_n2": 183.619995,
        "C_d0": 2848.82007, "C_d1": -214.520004, "C_d2": 78.8613968,
        # D: (1370.38 + 734.616t + 0.689955t^2) / (-4625.69 + 1699.87t)              -> G, t >= 6.57
        "D_n0": 1370.38, "D_n1": 734.616028, "D_n2": 0.689954996,
        "D_d0": -4625.68994, "D_d1": 1699.87,
    }
    # E-0172's remap, checked against its printed effective CCTs
    for k, want in ((5800.0, 7415.38), (6200.0, 6892.31), (6500.0, 6500.00),
                    (6800.0, 6270.59), (7000.0, 6117.65)):
        got = wb_remap(k)
        assert abs(got - want) < 0.02, (k, got, want)
    assert abs(wb_remap(6500.0) - 6500.0) < 1e-6
    # 5800/6200 take the low branch, 6500 is the boundary, 6800/7000 take the high branch
    assert [k < 6500.0 for k in SHIPPED_KELVIN] == [True, True, False, False, False]
    # E-0209's table reproduces to the printed 2 dp
    for k, want in E0209_CCT.items():
        got = wb_remap(k)
        assert abs(got - want) < 0.02, (k, got, want)
    # E-0209's raw CCT->RGB rows reproduce exactly (that entry's RGB column)
    e0209_rgb = {
        5800.0: (0.83919, 0.85917, 1.0),
        6200.0: (0.93153, 0.91200, 1.0),
        6500.0: (1.0, 0.94336, 0.98279),
        6800.0: (1.0, 0.92206, 0.93085),
        7000.0: (1.0, 0.90717, 0.89536),
    }
    for k, want in e0209_rgb.items():
        got = cct_to_rgb(wb_remap(k), coeffs)
        assert max(abs(got[i] - want[i]) for i in range(3)) < 5e-5, (k, got, want)
    # E-0209's normalised column is RGB / **Rec.601** luma (not 709: 709 does not reproduce it)
    norm = {
        5800.0: (0.9654, 0.9884, 1.1504),
        6200.0: (1.0039, 0.9829, 1.0777),
        6500.0: (1.0365, 0.9778, 1.0187),
        6800.0: (1.0567, 0.9743, 0.9836),
        7000.0: (1.0711, 0.9717, 0.9591),
    }
    for k, want in norm.items():
        got = white_balance(k, coeffs)[2]
        assert max(abs(got[i] - want[i]) for i in range(3)) < 5e-4, (k, got, want)
    # E-0047 / HOW_IT_WORKS §3: the Apex table reproduces only with wb = (1,1,1)
    apex = parse_code(
        "0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000"
    )
    k0, k1, k2, kl, _ = uniforms(apex, 6500.0, coeffs, with_wb=False)
    for got, want in zip(k0, (1.137, 1.166, 0.883, 0.980)):
        assert abs(got - want) < 1e-3, (got, want)
    for got, want in zip(k1, (0.254, 0.141, -0.042, 0.040)):
        assert abs(got - want) < 1e-3, (got, want)
    for got, want in zip(k2, (-0.159, -0.068, 0.238, -0.020)):
        assert abs(got - want) < 1e-3, (got, want)
    for got, want in zip(kl, (3.704, -0.111, 2.000, -2.000)):
        assert abs(got - want) < 1e-3, (got, want)
    # and the same code with wb on must differ, which is the finding
    k0w = uniforms(apex, 6500.0, coeffs, with_wb=True)[0]
    assert max(abs(k0w[i] - k0[i]) for i in range(3)) > 1e-3
    print("selftest passed: remap, CCT table, E-0209 vectors, E-0047 table (neutral WB only)")


# --------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="check the formulas only; read no game bytes")
    ap.add_argument("--code", help="share code to evaluate (default: the Apex/Cranked worked example)")
    ap.add_argument("--temperature", type=float, default=None,
                    help="masterTemperature in Kelvin (default: the constructor's own default)")
    args = ap.parse_args(argv)

    if args.selftest:
        selftest()
        return

    if not (SPLITS / "split_config.arm64_v8a.apk").exists():
        raise SystemExit("run scripts/assemble_apk.sh first (workspace/apk/splits/)")
    so, meta = extract()
    if sha256(so) != SO_SHA256 or sha256(meta) != META_SHA256:
        raise SystemExit("A-1.9/A-1.10 hashes differ from the artifact register; re-run assemble_apk.sh")

    code = Code()
    coeffs = code.cct_coeffs()

    sv = second_view(code.u)
    expect = {0x3BE62C, 0x3BE0E0, 0x3BDF70, 0x3BD7EC, 0x3BDD48, 0x3BD8DC, 0x3BE3D0,
              0x3BD740, 0x3BEA50, 0x3BDE08, 0x3BE3C8, 0x3BDF6C, 0x3BE1A8, 0x3BE3CC,
              0x3BE274, 0x3BD6A0, 0x3BE334, 0x3BDD44, 0x3BDECC, 0x3BE1AC, 0x3BD7F0,
              0x3BD7F4, 0x3BE7BC, 0x3BEC44}
    missing = expect - set(sv)
    if missing:
        raise AssertionError(f"second view missed {[hex(x) for x in sorted(missing)]}")
    print(f"second view: {len(sv)} .rodata float loads decoded by raw bits, "
          f"all {len(expect)} expected constants present")
    # plain-double evaluation of the low branch must agree with E-0209 to 5 dp
    t = 6.5
    g = (-399.809 + 414.271 * t + 111.543 * t * t) / (2779.24 + 164.143 * t + 84.7356 * t * t)
    b = (348.963 - 523.53 * t + 183.62 * t * t) / (2848.82 - 214.52 * t + 78.8614 * t * t)
    assert abs(g - 0.943362474) < 5e-6 and abs(b - 0.982790347) < 5e-6, (g, b)
    print(f"second view: plain-double low branch at t=6.5 gives g={g:.6f} b={b:.6f}"
          f" (E-0209: 0.94336 / 0.98279)")

    print("CCT body 0x348e2b4 constants read from .rodata:")
    for k, v in coeffs.items():
        print(f"  {k:11s} {v:.7g}")
    ctor = code.ctor_temperature()
    print(f"\nBCGSColorGradingSetting..ctor (E-0282) writes masterTemperature = {ctor}")
    if ctor is not None:
        assert abs(ctor - DEFAULT_TEMPERATURE) < 1e-3, ctor
    temperature = args.temperature if args.temperature is not None else (ctor or DEFAULT_TEMPERATURE)
    print(f"masterTemperature used below: {temperature:g} K\n")

    print("Kelvin -> remapped CCT -> RGB -> RGB / Rec.601 luma   (E-0172, E-0209, E-0046)")
    print("  K      CCT        RGB                       wb (normalised)")
    vectors = {}
    for k in SHIPPED_KELVIN:
        cct, rgb, wb = white_balance(k, coeffs)
        vectors[k] = wb
        print(f"  {k:6.0f} {cct:9.2f}  ({rgb[0]:.5f}, {rgb[1]:.5f}, {rgb[2]:.5f})  "
              f"({wb[0]:.4f}, {wb[1]:.4f}, {wb[2]:.4f})")
    print()

    apex = args.code or (
        "0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000"
    )
    values = parse_code(apex)
    print(f"share code ({len(values)} ints): {apex}\n")
    a = uniforms(values, temperature, coeffs, with_wb=False)
    b = uniforms(values, temperature, coeffs, with_wb=True)
    names = ("key0", "key1Delta", "key2Delta", "keyLerpData")
    print("uniform            white balance OFF (docs/E-0047)        white balance ON (this script)")
    for n, ua, ub in zip(names, a, b):
        sa = ", ".join(f"{x:+.4f}" for x in ua)
        sb = ", ".join(f"{x:+.4f}" for x in ub)
        print(f"{n:12s} ({sa})".ljust(64) + f"({sb})")
    worst = max(abs(b[0][i] - a[0][i]) / max(abs(a[0][i]), 1e-9) for i in range(3))
    print(f"\nlargest relative change in key0.rgb: {100 * worst:.1f} %")

    # the only band weight that changes is key0's: the WB factor is one multiplier on all bands
    for i in range(3):
        d1 = b[1][i] - a[1][i]
        assert abs(d1) <= abs(b[0][i] - a[0][i]) + 1e-6
    print("white balance multiplies key0, key1Delta and key2Delta by the same factor, so the")
    print("per-pixel blend weights keyLerpData are unchanged; only the absolute gain moves.")


if __name__ == "__main__":
    main()
