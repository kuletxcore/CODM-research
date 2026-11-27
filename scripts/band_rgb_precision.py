#!/usr/bin/env python3
"""T-78: compare two independent rounding substitutions at the unit-brightness band key.

No display/ACES/WB or game data. Optional --libm checks the two model multiply-adds
on every swatch against the host math library's single-rounded float fmaf operation.
"""
import argparse
import struct

if __package__:
    from .grade_reference import PARAMS, band_tint_rgb, f32, hsv_to_rgb, luma601
else:
    from grade_reference import PARAMS, band_tint_rgb, f32, hsv_to_rgb, luma601


def host_fmaf():
    from ctypes import CDLL, c_float
    from ctypes.util import find_library
    lib = find_library('m')
    if not lib:
        raise RuntimeError('--libm requires a host libm with fmaf')
    fma = CDLL(lib).fmaf
    fma.argtypes, fma.restype = (c_float, c_float, c_float), c_float
    return fma


def census(fma=None):
    kr, kg, kb = PARAMS['luma601']['value']
    changes = {'split dot only': 0, 'multiply only': 0, 'both shortcuts': 0}
    max_ulps, witness = 0, None
    words = struct.Struct('<3I')
    triple = struct.Struct('<3f')
    for hue in range(1000):
        for tint in range(1, 1001):
            c = hsv_to_rgb(hue / 1000, tint / 1000)
            r, g, b = c
            lum = luma601(c)
            if fma and lum != fma(kb, b, fma(kr, r, f32(kg * g))):
                raise AssertionError(f'float32 fmaf disagrees at {(hue,tint)}')
            native_order = band_tint_rgb(c)
            split = f32(f32(f32(kr * r) + f32(kg * g)) + f32(kb * b))
            inv_split = f32(1 / split)
            multiply_only = tuple(f32(x * lum) for x in c)
            both = tuple(f32(x * split) for x in c)
            changes['split dot only'] += tuple(f32(x / inv_split) for x in c) != native_order
            changes['multiply only'] += multiply_only != native_order
            changes['both shortcuts'] += both != native_order
            if native_order != both:
                # All components on this lattice are nonnegative, so unsigned
                # float word distance measures ULPs, including at a binade edge.
                left = words.unpack(triple.pack(*native_order))
                right = words.unpack(triple.pack(*both))
                distances = tuple(abs(a - b) for a, b in zip(left, right))
                if max(distances) > max_ulps:
                    max_ulps = max(distances)
                    ch = distances.index(max_ulps)
                    witness = (hue, tint, 'RGB'[ch], hex(left[ch]), hex(right[ch]))
    return changes, max_ulps, witness


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--libm', action='store_true', help='also check each luma against host fmaf')
    args = ap.parse_args()
    changes, worst, witness = census(host_fmaf() if args.libm else None)
    for label, count in changes.items():
        print(f'{label}: {count} / 1000000 RGB triples differ')
    print('max component word distance for both shortcuts:', worst, '| first witness:', witness)
    if args.libm:
        print('host fmaf: all 1000000 lumas agree')
