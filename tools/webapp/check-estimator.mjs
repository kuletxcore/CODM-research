/** E-0336/0338/0340: synthetic matched images through the actual PR #44 estimator and CPU painter.
 * Load the pinned public source as in docs/COLOR_KEY_CHECKS.md. No DOM, images, or game data.
 */
import assert from 'node:assert/strict';
import { loadFilterLab44 } from './filterlab-fixture.mjs';

// Four identical opaque pixels per patch: zoneStats samples every fourth RGBA pixel.
function patches(colours) {
  return Uint8ClampedArray.from(colours.flatMap(c => Array.from({ length: 4 }, () => [...c, 255]).flat()));
}
const grey = v => [v, v, v];
const first = data => Array.from(data.subarray(0, 3));
const stripReds = data => Array.from(data.filter((_, i) => i % 16 === 0));

export function checkEstimator(g) {
  const defaults = g.defaultSettings();
  const paint = (data, settings) => {
    const result = data.slice();  // applyGrade is in-place; never grade the base twice
    g.applyGrade(result, settings);
    return result;
  };
  const darken = g.defaultSettings();
  darken.zones.highlights.bri = 25; // pure Highlights gain = 0.5; the other zones are neutral
  const { ramp } = g.gradePlan(darken);
  const weight = rgb => {
    const L = g.luma709(...rgb.map(c => g.toLight(c / 255)));
    return Math.min(1, Math.max(0, L * ramp[2] + ramp[3]));
  };

  // Encoded luma's maximum is at white (all three coefficients are positive).
  assert.equal(defaults.highlightPos, 1000);
  assert.ok(g.luma(1, 1, 1) <= defaults.highlightPos / 1000);
  const greys = Array.from({ length: 256 }, (_, v) => weight(grey(v)));
  assert.equal(greys.findIndex(w => w > 0), 231);
  assert.equal(greys.findIndex(w => w === 1), 241);
  // A nonzero weight need not change the rounded display byte.
  assert.deepEqual(stripReds(paint(patches([231, 232].map(grey)), darken)), [231, 231]);

  const base = patches([160, 193, 230, 231, 241, 250].map(grey));
  const target = paint(base, darken);
  const fit = g.analyse(target, base);
  const replay = paint(base, fit);
  assert.deepEqual(stripReds(target), [160, 193, 230, 231, 223, 241]);
  assert.deepEqual(fit.zones.highlights, defaults.zones.highlights);
  assert.deepEqual([fit.zones.midtones.sat, fit.zones.midtones.bri], [15, 45]);
  assert.deepEqual(stripReds(replay), [154, 187, 227, 228, 241, 250]);
  // Positive control: the same estimator DOES respond to a Midtones-only change.
  const mid = g.defaultSettings();
  mid.zones.midtones.bri = 70;
  assert.equal(g.analyse(paint(base, mid), base).zones.midtones.bri, 63);
  // The missing Highlights fit does not require zero chroma.
  const colour = patches([[246, 242, 238]]);
  const colourTarget = paint(colour, darken);
  const colourFit = g.analyse(colourTarget, colour);
  assert.deepEqual(first(colourTarget), [233, 225, 218]);
  assert.deepEqual(colourFit.zones.highlights, defaults.zones.highlights);
  assert.equal(colourFit.zones.midtones.bri, 25);
  assert.deepEqual(paint(colour, colourFit), colour);
  console.log('Highlights: first positive/full grey weights at 231/241;',
    'base → target → fit replay:', stripReds(base), stripReds(target), stripReds(replay));

  // Unidentifiable chroma: compare an identical grey pair with just one extra red byte.
  const heldOut = patches([[170, 200, 160]]);
  for (const [rgb, sat, out] of [
    [[193, 193, 193], 15, [187, 195, 186]],
    [[194, 193, 193], 50, [170, 200, 160]],
  ]) {
    const same = patches([rgb]);
    const inferred = g.analyse(same, same);
    const expected = g.defaultSettings();
    expected.zones.midtones.sat = sat;
    assert.equal(g.encode(inferred), g.encode(expected)); // check ALL 22 integers
    assert.deepEqual(paint(same, inferred), same);       // zero training error in BOTH cases
    assert.deepEqual(first(paint(heldOut, inferred)), out);
    console.log('Identity pair:', rgb, 'fitted Midtones sat:', sat, 'held-out RGB:', out);
  }

  // Counterfactual mask check, not a modified analyse(): use the SAME forward linear-light
  // definition on both sides. Paired pixels retain their correspondence after they move bands.
  for (const [from, to, ws, wt] of [[193, 193, 0, 0], [241, 223, 1, 0], [250, 241, 1, 1]]) {
    const actual = first(paint(patches([grey(from)]), darken));
    assert.deepEqual(actual, grey(to));
    assert.deepEqual([weight(grey(from)), weight(actual)], [ws, wt]);
    const sourceLight = g.toLight(from / 255);
    const gain = g.toLight(to / 255) / sourceLight;
    // The observed target represents a byte bin. On the pure plateaus the known
    // input-side gain must lie in its interval, not necessarily equal the centre.
    const bounds = [-0.5, 0.5].map(d => g.toLight((to + d) / 255) / sourceLight);
    const knownGain = ws ? 0.5 : 1;
    assert.ok(bounds[0] < knownGain && knownGain < bounds[1]);
    console.log(`Mask: ${from} → ${to}; source/target W_H=${ws}/${wt}; paired gain=${gain.toFixed(6)}`,
      'bin', bounds.map(x => +x.toFixed(6)));
  }
}

if (import.meta.main) checkEstimator(await loadFilterLab44());
