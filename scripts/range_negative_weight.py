#!/usr/bin/env python3
"""
Demonstrate generator PR #44's paired Range clamp can invert Midtones weight.

Shipped: 4-edge repair d<m0<m1<b0 via +0.01 (keyLerp = 1/(m0-d), -d/(m0-d), 1/(b0-m1), -m1/(b0-m1))
Generator: two independent pairs s0,s1 and h0,h1 with only +1e-6 per pair.

Accepted code: 0_1_500_1000_600_700_0_0_0_1000_... (Range 500,1000,600,700) is inside
generator's 0..1000 decode check, so a preview that uses packedKeys will render
it with w1-w2<0 at L~0.65, while shipped keeps w1-w2>=0.

Probe uses the same zone keys as T-69 but any distinct keys show the sign flip.
"""
import sys
sys.path.insert(0, "scripts")
from grade_reference import parse_code, uniforms_from_code, key_lerp

def gen_lerp(r0,r1,r2,r3):
    s0=r0/1000.0
    s1=max(r1/1000.0, s0+1e-6)
    h0=r2/1000.0
    h1=max(r3/1000.0, h0+1e-6)
    return (1/(s1-s0), -s0/(s1-s0), 1/(h1-h0), -h0/(h1-h0))

def shipped_lerp(r0,r1,r2,r3):
    return key_lerp(r0,r1,r2,r3)

def weights(L, lerp):
    x,y,z,w=lerp
    w1=max(0,min(1, L*x+y))
    w2=max(0,min(1, L*z+w))
    return w1,w2,w1-w2

# Single accepted code: distinct hues so sign matters
code_str="0_1_500_1000_600_700_0_0_0_1000_0_1000_0_1000_333_1000_0_1000_666_1000_0_1000"
vals=parse_code(code_str)
assert vals, "parse failed"
print("code", code_str)
print("fields Range", vals[2:6])
sL=shipped_lerp(*vals[2:6])
gL=gen_lerp(*vals[2:6])
print("shipped keyLerp", sL)
print("gen keyLerp", gL)
for L in [0.4,0.6,0.65,0.8,1.0]:
    print(f"L={L:.2f} shipped w1,w2,mid {weights(L,sL)} gen w1,w2,mid {weights(L,gL)}")

u=uniforms_from_code(vals, temperature=None)
k0,k1,k2,_=u
print("key0",k0,"k1Delta",k1,"k2Delta",k2)
# Evaluate final interpolated key at probe L=0.65
L=0.65
for label, lerp in [("shipped", sL), ("gen", gL)]:
    w1,w2,mid=weights(L, lerp)
    rk=k0[0]+k1[0]*w1+k2[0]*w2
    gk=k0[1]+k1[1]*w1+k2[1]*w2
    bk=k0[2]+k1[2]*w1+k2[2]*w2
    wk=k0[3]+k1[3]*w1+k2[3]*w2
    print(f"{label} at L={L} key ({rk:.4f},{gk:.4f},{bk:.4f},{wk:.4f}) w1={w1:.2f} w2={w2:.2f} mid={mid:.2f}")
    if label=="gen":
        assert mid<0, "generator should give negative mid at this L"
    else:
        assert mid>=0, "shipped should keep mid >=0"

# default Range negative control: no negative at any L
dL=shipped_lerp(30,300,1000,1500)
gDL=gen_lerp(30,300,1000,1500)
for L in [0.0,0.5,1.0,1.5]:
    assert weights(L,dL)[2]>=0 and weights(L,gDL)[2]>=0, "default should not give negative"
print("selftest pass: shipped keeps mid >=0, gen gives mid <0 at probe, default is clean")
