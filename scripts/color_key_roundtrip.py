#!/usr/bin/env python3
"""Census the preference load → unchanged colour key → save (not Share or a slider edit).

Run `python3 scripts/color_key_roundtrip.py`. Synthetic integer inputs only; no game
files, screenshots or external packages. See E-0334 for the native call sites.
"""
from collections import Counter

if __package__:
    from .grade_reference import f32, hsv_to_rgb, rgb_to_hsv
else:
    from grade_reference import f32, hsv_to_rgb, rgb_to_hsv


def save_rgb(rgb) -> tuple[int, int]:
    """Write H/T from the current in-memory colour, without reloading either field."""
    h, s, _ = rgb_to_hsv(*rgb)
    return int(f32(h * 1000)), int(f32(s * 1000))


def save_pair(hue: int, tint: int) -> tuple[int, int]:
    """Reconstruct this group's RGB at V=1, then quantize its H and S on save."""
    return save_rgb(hsv_to_rgb(f32(hue / 1000), f32(tint / 1000)))


def census() -> dict[str, Counter]:
    # Keep aliases out of the numeric population: white has no hue and a full
    # turn is red. Count *pairs*, not components. No table of a million RGBs.
    groups = {name: Counter() for name in ('canonical', 'achromatic', 'full_turn')}
    category = {(False, False): 'same', (True, False): 'hue only',
                (False, True): 'tint only', (True, True): 'both'}
    for h in range(1001):
        for s in range(1001):
            pop = 'achromatic' if s == 0 else 'full_turn' if h == 1000 else 'canonical'
            sh, ss = save_pair(h, s)
            group = groups[pop]
            group['total'] += 1
            group[category[sh != h, ss != s]] += 1
            group['any increase'] += (sh > h or ss > s)
            group['max |Δh|'] = max(group['max |Δh|'], abs(sh - h))
            group['max |Δt|'] = max(group['max |Δt|'], abs(ss - s))
    return groups


if __name__ == '__main__':
    fields = ('total', 'same', 'hue only', 'tint only', 'both', 'max |Δh|', 'max |Δt|', 'any increase')
    print('population\t' + '\t'.join(fields))
    for name, counts in census().items():
        print(name + '\t' + '\t'.join(str(counts[k]) for k in fields))
