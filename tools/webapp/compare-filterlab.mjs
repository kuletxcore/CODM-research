/** Synthetic controls for generator PR #44. See docs/COLOR_KEY_CHECKS.md for the pinned invocation.
 * Accepts the companion's public API; no downloads, APKs, DOM or renderer needed.
 * Change only alpha or only the Range uniforms in a second copy of the SAME preview plan.
 * In particular both runs use the companion's own input inverse, exposure and output curve.
 */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { NEUTRAL_CODE, parseCode, uniformsFromCode } from './grade.mjs';

const cases = JSON.parse(readFileSync(new URL('./color-key-cases.json', import.meta.url), 'utf8'));

export function compareFilterLab({ decode, gameHue, gradePlan, paintGrade }) {
  for (const [h, tint, rgb] of cases.hueTintRGB) {
    if (tint === 1000 && h >= 0 && h < 1000) assert.deepEqual(gameHue(h * 360 / 1000), rgb);
  }
  const rows = [];
  function compare(name, fields, probe, change) {
    const settings = decode(fields.join('_'));
    if (!settings) throw new Error(`Companion rejected ${name}`);
    const stock = gradePlan(settings);
    if (stock.neutral) throw new Error(`Fixture unexpectedly takes the neutral bypass: ${name}`);
    const control = { ...stock };
    const values = change(control, uniformsFromCode(fields));
    const render = (plan) => {
      const bytes = Uint8ClampedArray.of(...probe, 255);
      paintGrade(bytes, plan);
      assert.equal(bytes[3], 255);
      return bytes.slice(0, 3).join(',');
    };
    rows.push({ name, ...values, stockRGB: render(stock), controlRGB: render(control) });
  }
  for (const { name, raw, alpha } of cases.fold) {
    const fields = parseCode(NEUTRAL_CODE);
    raw.forEach((sat, i) => { fields[9 + 4 * i] = sat; });
    compare(name, fields, [160, 145, 130], (plan, u) => {
      const keys = ['key0', 'key1Delta', 'key2Delta'];
      const stock = keys.map((k) => plan[k][3]);
      const folded = [u.key0[3], u.key1[3], u.key2[3]];
      assert.deepEqual(folded, alpha);
      keys.forEach((k, i) => { plan[k] = plan[k].slice(); plan[k][3] = folded[i]; });
      return { stockAlpha: stock.join(','), controlAlpha: folded.join(',') };
    });
  }
  for (const { name, raw, atLuma, ramps } of cases.range) {
    const fields = parseCode(NEUTRAL_CODE);
    fields.splice(2, 4, ...raw);
    fields[12] = fields[20] = -500; fields[16] = 500; // band gains 0.5, 1.5, 0.5
    compare(name, fields, [193, 193, 193], (plan, u) => {
      const weights = (r) => [0, 2].map((i) => Math.max(0, Math.min(1, atLuma * r[i] + r[i+1])));
      const stock = weights(plan.ramp);
      plan.ramp = Float64Array.from(u.lerp);
      assert.deepEqual(weights(plan.ramp), ramps);
      return { stockRamps: stock.join(','), controlRamps: ramps.join(',') };
    });
  }
  return rows;
}

// Node >= 24.2. Optional integration check; normal port tests need no downloaded source.
if (import.meta.main) {
  const source = new URL('../../workspace/web44/codm.ts', import.meta.url);
  const hash = createHash('sha256').update(readFileSync(source)).digest('hex');
  assert.equal(hash, '36c3d27b506b9ce4665c08096922941d21151e7f88e7a052e77e254625e5bca9',
    'expected the PR #44 source pinned in docs/COLOR_KEY_CHECKS.md');
  const rows = compareFilterLab(await import(source.href));
  const named = (s) => rows.find(({ name }) => name === s);
  assert.deepEqual([named('mixed bands').stockRGB, named('mixed bands').controlRGB],
    ['170,142,107', '174,141,97']);
  assert.deepEqual([named('crossed pairs').stockRGB, named('crossed pairs').controlRGB],
    ['4,4,4', '148,148,148']);
  for (const name of ['neutral Simple', 'default edges', 'already ordered']) {
    assert.equal(named(name).stockRGB, named(name).controlRGB, name);
  }
  console.table(rows);
}
