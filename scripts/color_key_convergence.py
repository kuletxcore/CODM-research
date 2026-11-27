#!/usr/bin/env python3
"""T-76: iterate the documented preference load/save map; no client or UI simulation.

Depth counts *changing* reload/save transitions. A stable key has depth zero.
This is not repeated writes of a single unmodified in-memory RGB value.
Run: python3 scripts/color_key_convergence.py (stdlib; no files read or written).
"""
from array import array
from collections import Counter
from dataclasses import dataclass, field

if __package__:
    from .color_key_roundtrip import save_pair
else:
    from color_key_roundtrip import save_pair


@dataclass
class Summary:
    depths: Counter = field(default_factory=Counter)
    ends_white: int = 0
    longest: tuple = ()       # depth, start and terminal pair
    hue_drop: tuple = ()      # positive tint at BOTH ends (avoids white's hue alias)
    tint_drop: tuple = ()

    def observe(self, start, end, depth):
        self.depths[depth] += 1
        self.ends_white += end[1] == 0
        # Keep the first witness in (hue, tint) order on a tie.
        if not self.longest or depth > self.longest[0]:
            self.longest = depth, start, end
        dt = start[1] - end[1]
        if not self.tint_drop or dt > self.tint_drop[0]:
            self.tint_drop = dt, start, end
        dh = start[0] - end[0]
        if end[1] and start[0] < 1000 and (not self.hue_drop or dh > self.hue_drop[0]):
            self.hue_drop = dh, start, end


def orbit(pair):
    """Direct replay for individual witnesses. Include the terminal pair just once."""
    while True:
        yield pair
        after = save_pair(*pair)
        if after == pair:
            return
        if not (0 <= after[0] <= pair[0] and 0 <= after[1] <= pair[1]):
            raise ValueError(f'not a non-increasing transition: {pair} -> {after}')
        pair = after


def census():
    stride = 1001
    # A changing successor is earlier in lexicographic order. Check the order
    # on EVERY edge before using its cached result rather than assuming convergence.
    depth = array('H', [0]) * stride**2
    terminal = array('I', [0]) * stride**2
    groups = {key: Summary() for key in ('canonical', 'achromatic', 'full_turn')}
    for h in range(stride):
        for t in range(stride):
            sh, st = save_pair(h, t)
            if not (0 <= sh <= h and 0 <= st <= t):
                raise ValueError(f'not a non-increasing transition: {(h, t)} -> {(sh, st)}')
            i, j = h * stride + t, sh * stride + st
            if i == j:
                terminal[i] = i
            else:
                depth[i], terminal[i] = depth[j] + 1, terminal[j]
            pop = 'achromatic' if t == 0 else 'full_turn' if h == 1000 else 'canonical'
            groups[pop].observe((h, t), divmod(terminal[i], stride), depth[i])
    return groups


if __name__ == '__main__':
    for name, stats in census().items():
        print(f'{name}: {sum(stats.depths.values())} starts; changing saves: {dict(sorted(stats.depths.items()))}')
        print('  terminating at white:', stats.ends_white, '| longest:', stats.longest)
        print('  max non-alias hue loss:', stats.hue_drop or 'n/a', '| max tint loss:', stats.tint_drop)
        print('  longest witness:', ' -> '.join(map(str, orbit(stats.longest[1]))))
