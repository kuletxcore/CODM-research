#!/usr/bin/env python3
"""Synthetic neutral-source screenshot experiment; no game files or images.

The source is a modelled, neutral BCGS frame, not an arbitrary screenshot.
ACES, exposure and white balance are assumed known and unchanged. Inputs are
chosen away from the tone-map floor, white point and display clipping. This is
an experiment, not an inverse for an unknown source grade.
"""
import grade_reference as g

NEUTRAL = g.parse_code(g.NEUTRAL_CODE)
APEX = g.parse_code("0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_131_310_220_1020_0_0_0_1000")
SCENES = ((0.18, 0.18, 0.18), (0.30, 0.18, 0.10), (0.08, 0.24, 0.45))


def experiment(scene, target):
    """Return synthetic source, ground truth, naive and baseline-corrected displays."""
    n = g.uniforms_from_code(NEUTRAL)
    target_u = g.uniforms_from_code(target)
    source = g.grade_display_from_linear(scene, n)
    truth = g.grade_display_from_linear(scene, target_u)
    # Reverse only gamma and ACES: this yields WB * scene, not scene.
    recovered = tuple(g.inverse_aces(c) for c in g.decode(source))
    naive = g.grade_display_from_linear(recovered, target_u)
    wb = g.white_balance()
    scene_recovered = tuple(g.f32(c / w) for c, w in zip(recovered, wb))
    corrected = g.grade_display_from_linear(scene_recovered, target_u)
    return source, truth, naive, corrected


def main():
    print('Values in display levels (0–255), unrounded; no quantization or clipping.')
    for target_name, target in (("neutral", NEUTRAL), ("apex", APEX)):
        for scene in SCENES:
            source, truth, naive, corrected = experiment(scene, target)
            delta = lambda x: tuple(round(255 * (a-b), 4) for a, b in zip(x, truth))
            print(f'{target_name:7s} scene={scene} source={tuple(round(255*x, 4) for x in source)} '
                  f'naive-minus-truth={delta(naive)} corrected-minus-truth={delta(corrected)}')


if __name__ == '__main__':
    main()
