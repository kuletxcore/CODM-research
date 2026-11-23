#!/usr/bin/env python3
"""Exact inverse of the Uber colour-grade tone curve, with the profile's own coefficients.

The shader's tone map (docs/HOW_IT_WORKS.md section 3, E-0051) is

    y = x * (p0*x + p1) / (x * (p2*x + p3) + 0.14)

where `p` is `_aces_pack`, uploaded by the CPU as the profile's stored quadruple
times 0.14 (E-0056). Because that multiply cancels the shader's `+0.14`, the curve a
preview has to invert is the profile's STORED quadruple with constant term 1:

    y = x*(a*x + b) / (x*(c*x + d) + 1)

Inverting is a quadratic. Solving `y*(x*(c*x+d)+1) = x*(a*x+b)` for x:

    (y*c - a)*x^2 + (y*d - b)*x + y = 0

and the root a preview needs is the one with the MINUS sign:

    x = (-(y*d - b) - sqrt((y*d - b)^2 - 4*(y*c - a)*y)) / (2*(y*c - a))

Why the minus sign, and why this matters: for every profile group read so far
`a > c`, so the leading coefficient `(y*c - a)` is NEGATIVE, and the product of the
roots is `y/(y*c - a)`, also negative. Exactly one root is positive and it is the
MINUS root. Taking the plus root yields a small negative number for every `y` in
(0, 1] - a silently wrong inverse that round-trips to 0.0 instead of `y`.
scripts/compare_models.py-style checks are in `selftest()`; run this file directly.

Usage:
    python3 scripts/aces_inverse.py            # selftest + profile table
    python3 scripts/aces_inverse.py 0.5 0.9    # invert specific display values
"""
import math
import sys

# The three profile groups read from CODPostEffectProfile records (E-0072), stored form.
PROFILES = {
    'common':       (17.928499, 0.214285, 17.3571, 4.21428),   # Narkowicz / 0.14
    'WinnerCircle': (1.429277, 0.702480, 1.367991, 0.794256),
    'GameFrontEnd': (11.85357, 0.410767, 11.04023, 3.768189),
}


def forward(x, pack):
    """Scene-linear -> tone-mapped linear, on the stored quadruple (constant term 1)."""
    a, b, c, d = pack
    if x <= 0.0:
        return 0.0
    return x * (a * x + b) / (x * (c * x + d) + 1.0)


def inverse(y, pack):
    """Tone-mapped linear -> scene-linear. Exact on y in (0, 1]; returns 0 for y <= 0.

    Raises ValueError when y is above the curve's asymptote a/c, where no inverse exists.
    """
    a, b, c, d = pack
    if y <= 0.0:
        return 0.0
    if y >= a / c:
        raise ValueError(
            'y=%r is at or above the asymptote a/c=%r; the curve never reaches it on [0, inf)'
            % (y, a / c))
    A, B, C = y * c - a, y * d - b, y
    disc = B * B - 4.0 * A * C
    if disc < 0.0:                      # only from rounding at the asymptote
        disc = 0.0
    r1 = (-B + math.sqrt(disc)) / (2.0 * A)
    r2 = (-B - math.sqrt(disc)) / (2.0 * A)
    # one root is positive and one negative; pick by sign, not by a fixed +/- symbol
    x = r1 if r1 > 0.0 else r2
    return x if x > 0.0 else 0.0


def saturation_point(pack):
    """Scene-linear value at which the curve reaches y = 1; everything above maps to ~1.

    Note the opposite root choice from `inverse()`: here the constant term is -1 so the
    product of the roots is negative and the positive root is the PLUS one. This is not a
    general rule - with `a > c` on every profile seen, the constant term decides the sign,
    which is exactly why the root is picked by sign below rather than by a fixed symbol.
    """
    a, b, c, d = pack
    A, B, C = a - c, b - d, -1.0        # y = 1 substituted into A, B, C above
    r1 = (-B + math.sqrt(B * B - 4.0 * A * C)) / (2.0 * A)
    r2 = (-B - math.sqrt(B * B - 4.0 * A * C)) / (2.0 * A)
    return r1 if r1 > 0.0 else r2


def display_to_scene_linear(display, pack, gamma=2.2):
    """Undo the game's pow(., 1/2.2) encode (`^gamma`), then the tone curve. Clips at white."""
    lin = min(max(display, 0.0) ** gamma, 1.0)
    return inverse(lin, pack)


def selftest():
    """Every claim this module makes, checked numerically. Returns True on success."""
    ok = True
    for name, pack in PROFILES.items():
        # 1. round trip through the minus root, over the whole LDR range
        worst = 0.0
        for i in range(1, 200001):
            y = i / 200000.0
            worst = max(worst, abs(forward(inverse(y, pack), pack) - y))
        good = worst < 1e-12
        ok &= good
        print('  %-13s round-trip max err %.2e  %s' % (name, worst, 'ok' if good else 'FAIL'))

        # 2. the plus root is wrong: show it goes negative, so nobody reintroduces it
        a, b, c, d = pack
        A, B, C = 0.5 * c - a, 0.5 * d - b, 0.5
        plus = (-B + math.sqrt(B * B - 4 * A * C)) / (2 * A)
        good = plus < 0.0 < inverse(0.5, pack)
        ok &= good
        print('  %-13s at y=0.5: minus root %+.4f (correct), plus root %+.4f  %s'
              % (name, inverse(0.5, pack), plus, 'ok' if good else 'FAIL'))

        # 3. the saturation point reproduces y = 1
        xs = saturation_point(pack)
        good = abs(forward(xs, pack) - 1.0) < 1e-9
        ok &= good
        print('  %-13s saturates at x=%.4f (fwd = %.9f)  %s'
              % (name, xs, forward(xs, pack), 'ok' if good else 'FAIL'))

        # 4. inverse() refuses values above the asymptote instead of returning junk
        try:
            inverse(a / c + 1e-3, pack)
            ok = False
            print('  %-13s above-asymptote guard FAIL' % name)
        except ValueError:
            pass
    return ok


def main(argv):
    if len(argv) == 1:
        print('selftest')
        if not selftest():
            return 1
        print()
        print('%-13s %10s %8s %10s' % ('profile', 'asymptote', 'y=1 at x', 'white x'))
        for name, pack in PROFILES.items():
            print('%-13s %10.4f %8.3f %10.3f'
                  % (name, pack[0] / pack[2], saturation_point(pack), inverse(1.0, pack)))
        return 0
    pack = PROFILES['common']
    for arg in argv[1:]:
        y = float(arg)
        print('%.4f -> scene-linear %.6f' % (y, inverse(y, pack)))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
