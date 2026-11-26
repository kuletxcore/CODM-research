#!/usr/bin/env python3
"""Synthetic neutral-source screenshot experiment; no game files or images.

The source is a modelled, neutral BCGS frame, not an arbitrary screenshot.
ACES, exposure and white balance are assumed known and unchanged. Inputs are
chosen away from the tone-map floor, white point and display clipping. This is
an experiment, not an inverse for an unknown source grade (E-0323).

`grade_code()` in `grade_reference` inverts only gamma and ACES, so on a picture
that the game already graded it recovers `source_white_balance * scene`, not the
scene. For a source known to carry the neutral 6500 K grade, divide that vector
out before applying the target grade; otherwise the neutral term is applied
twice and the band weights are evaluated on the wrong luma.
"""
import grade_reference as g

NEUTRAL = g.parse_code(g.NEUTRAL_CODE)
APEX = g.parse_code("0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000")
WARM = g.parse_code("0_1_30_300_1000_1500_156_130_240_700_190_130_-40_980_131_310_220_900_0_0_0_1000")
SCENES = ((0.18, 0.18, 0.18), (0.30, 0.18, 0.10), (0.08, 0.24, 0.45))
# (name, share code, source master temperature in K): the source grade is *known*, never guessed.
CASES = (("neutral", NEUTRAL, 6500), ("apex", APEX, 6500), ("warm", WARM, 6500),
         ("neutral@4500K-source", NEUTRAL, 4500), ("neutral@11000K-source", NEUTRAL, 11000))


def experiment(scene, target, source_temperature=6500.0, temperature=6500.0):
    """Return synthetic source, ground truth, naive and baseline-corrected displays.

    `source_temperature` is the master temperature the synthetic source is graded with (the
    "known baseline"); `temperature` is the target grade's own master temperature.
    """
    n = g.uniforms_from_code(NEUTRAL, source_temperature)
    target_u = g.uniforms_from_code(target, temperature)
    source = g.grade_display_from_linear(scene, n)
    truth = g.grade_display_from_linear(scene, target_u)
    # Reverse only gamma and ACES: this yields WB * scene, not scene.
    recovered = tuple(g.inverse_aces(c) for c in g.decode(source))
    naive = g.grade_display_from_linear(recovered, target_u)
    wb = g.white_balance(source_temperature)
    scene_recovered = tuple(g.f32(c / w) for c, w in zip(recovered, wb))
    corrected = g.grade_display_from_linear(scene_recovered, target_u)
    return source, truth, naive, corrected


def rows():
    """One dict per case and scene, errors in unquantized 8-bit display levels."""
    for name, target, source_temperature in CASES:
        for scene in SCENES:
            source, truth, naive, corrected = experiment(scene, target, source_temperature)
            levels = lambda x: tuple(round(255.0 * (a - b), 4) for a, b in zip(x, truth))
            yield {
                "case": name,
                "source_temperature": source_temperature,
                "scene": list(scene),
                "source_display": [round(255.0 * x, 4) for x in source],
                "naive_minus_truth_levels": levels(naive),
                "corrected_minus_truth_levels": levels(corrected),
            }


def main():
    print('Values in display levels (0-255), unrounded; no quantization or clipping.')
    for r in rows():
        print(f'{r["case"]:20s} scene={tuple(r["scene"])} '
              f'source={tuple(r["source_display"])} '
              f'naive-minus-truth={tuple(r["naive_minus_truth_levels"])} '
              f'corrected-minus-truth={tuple(r["corrected_minus_truth_levels"])}')


def selftest() -> int:
    """Assert E-0323's headline numbers; exit non-zero if the reference model moved."""
    bad = 0
    for r in rows():
        worst_naive = max(abs(x) for x in r["naive_minus_truth_levels"])
        worst_fixed = max(abs(x) for x in r["corrected_minus_truth_levels"])
        ok = worst_naive > 0.1 and worst_fixed < 0.001
        print(f'{"ok  " if ok else "FAIL"} {r["case"]:20s} scene={tuple(r["scene"])} '
              f'max|naive|={worst_naive:.4f} max|corrected|={worst_fixed:.4f}')
        bad += not ok
    print("neutral-baseline selftest", "passed" if not bad else f"FAILED ({bad} cases)")
    return 1 if bad else 0


if __name__ == '__main__':
    import sys
    sys.exit(selftest() if '--selftest' in sys.argv else (main() or 0))
