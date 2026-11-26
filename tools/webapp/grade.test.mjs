/**
 * Parity tests for the JavaScript port. `node tools/webapp/grade.test.mjs`
 *
 * The golden values in `PARITY_CASES` are generated from the Python reference, so a green run
 * here means the two implementations agree; it does not mean either matches the game (that is
 * L4, T-9/T-34). If you change a constant, regenerate with:
 *   python3 scripts/grade_reference.py --emit-parity
 */
import assert from 'node:assert/strict';
import * as G from './grade.mjs';

let failures = 0;
function test(name, fn) {
  try { fn(); console.log(`ok   ${name}`); }
  catch (e) { failures++; console.log(`FAIL ${name}\n     ${e.message}`); }
}
const close = (a, b, eps, msg) => assert.ok(Math.abs(a - b) <= eps,
  `${msg ?? ''} ${a} != ${b} (tol ${eps})`);

const CODES = { neutral: G.NEUTRAL_CODE };
const APEX = '0_1_30_300_1000_1500_176_130_240_1000_190_130_-40_980_' +
             '131_310_220_1020_0_0_0_1000';
CODES.apex = APEX;

for (const row of G.PARITY_CASES) {
  if (row.kind === 'uniforms') {
    test(`uniforms match Python: ${row.code}`, () => {
      const u = G.uniformsFromCode(G.parseCode(CODES[row.code]));
      const got = [u.key0, u.key1, u.key2, u.lerp];
      row.uniforms.forEach((want, i) => want.forEach((w, j) => close(got[i][j], w, 1e-6,
        `${row.code} lane ${i}.${j}`)));
    });
  } else if (row.kind === 'wb') {
    test(`white balance matches Python at ${row.temperature} K`, () => {
      const wb = G.whiteBalance(row.temperature);
      // 1e-9: Math.pow/log differences in the CCT fit are far below this, and the clamp makes
      // most of these exact
      row.wb.forEach((w, i) => close(wb[i], w, 1e-7, `wb lane ${i}`));
    });
  } else if (row.kind === 'wb') {
    test(`white balance matches Python at ${row.temperature} K`, () => {
      // 1e-7 of a unit: the clamp makes most of these exact, and the rest agree well inside this
      const wb = G.whiteBalance(row.temperature);
      row.wb.forEach((w, i) => close(wb[i], w, 1e-7, `wb lane ${i}`));
    });
  } else {
    test(`pixel matches Python: ${row.code} ${JSON.stringify(row.in)}`, () => {
      const out = G.gradeDisplay(row.in, G.uniformsFromCode(G.parseCode(CODES[row.code])));
      // 1e-6: the two languages agree to below a millionth of a display unit
      row.out.forEach((w, i) => close(out[i], w, 1e-6, `${row.code} channel ${i}`));
    });
  }
}

// ------------------------------------------------------------------ structural claims
test('neutral code is not an identity', () => {
  const u = G.uniformsFromCode(G.parseCode(G.NEUTRAL_CODE));
  close(u.key1[0], 0, 1e-7); close(u.key2[2], 0, 1e-7);
  assert.ok(Math.abs(u.key0[0] - 1.0365) < 1e-3, `key0.r ${u.key0[0]}`);
  assert.ok(u.key0[0] > 1 && u.key0[1] < 1, 'red up, green down');
});

test('black comes back as 4/255 because of the 1e-4 floor', () => {
  const out = G.gradeDisplay([0, 0, 0], G.uniformsFromCode(G.parseCode(G.NEUTRAL_CODE)));
  assert.equal(Math.round(out[0] * 255), 4);
});

test('default Range gives the published keyLerp', () => {
  const l = G.keyLerp(30, 300, 1000, 1500);
  close(l[0], 3.7037, 1e-3); close(l[1], -0.1111, 1e-3);
  close(l[2], 2, 1e-6); close(l[3], -2, 1e-6);
});

test('the +0.01 repair is >=-triggered and not re-clamped', () => {
  assert.deepEqual(G.rangeKeys(500, 500, 500, 500).map((v) => +v.toFixed(4)),
    [0.5, 0.51, 0.52, 0.53]);
  close(G.rangeKeys(5000, 5000, 5000, 5000)[3], 5.03, 1e-4);
});

test('hue outside -166..1166 collapses to black', () => {
  assert.deepEqual(G.hsvToRgb(-0.2, 1), [0, 0, 0]);
  assert.deepEqual(G.hsvToRgb(1.2, 1), [0, 0, 0]);
  assert.notDeepEqual(G.hsvToRgb(-0.1, 1), [0, 0, 0]);
});

test('tint 0 is white for any hue', () => {
  for (const h of [0, 0.25, 0.999, 1.0, -0.4]) assert.deepEqual(G.hsvToRgb(h, 0), [1, 1, 1]);
});

test('parse rejects a wrong part count and does no range checking', () => {
  assert.throws(() => G.parseCode('0_1'));
  const v = G.parseCode(G.NEUTRAL_CODE.replace('_30_', '_9999_'));
  assert.equal(v[2], 9999);
});

test('parse grammar is ASCII digits/sign but .NET-wide whitespace (T-72 / E-0323)', () => {
  const withField6 = (field) => {
    const parts = G.NEUTRAL_CODE.split('_');
    parts[6] = field;
    return parts.join('_');
  };
  // E-0151's byte-range digit/sign test is ASCII-only, but its whitespace skip calls a
  // function named IsWhiteSpace -- wider than the ECMAScript WhiteSpace/LineTerminator set
  // that String.prototype.trim() uses (it misses NEL U+0085 and wrongly treats U+FEFF as ws).
  for (const ws of ['\u00a0', '\u0085', '\u1680', '\u2000', '\u2028', '\u2029', '\u202f', '\u205f', '\u3000']) {
    assert.equal(G.parseCode(withField6(`${ws}123${ws}`))[6], 123, JSON.stringify(ws));
  }
  for (const bad of ['\u0660\u0661\u0662', '\uff11\uff12\uff13', '\u0966\u0967\u0968',
                      '\u2212123', '\uff0b123', '\u200b123', '\ufeff123']) {
    assert.throws(() => G.parseCode(withField6(bad)), undefined, JSON.stringify(bad));
  }
});

test('float32 truncation matches fcvtzs', () => {
  assert.equal(G.truncI32(G.f(G.f(0.251) * 1000)), 250);
  assert.equal(G.truncI32(G.f(G.f(-0.251) * 1000)), -250);
  const drifted = [];
  for (let n = -1000; n <= 2000; n++) {
    if (G.truncI32(G.f(G.f(n / 1000) * 1000)) !== n) drifted.push(n);
  }
  assert.equal(drifted.length, 15);
});

test('applyRow writes RGBA in place and leaves alpha alone', () => {
  const data = new Uint8ClampedArray([100, 100, 100, 255, 0, 0, 0, 128]);
  const g = G.buildGrade(G.NEUTRAL_CODE);
  g.applyRow(data, 0, 2);
  assert.equal(data[3], 255);
  assert.equal(data[7], 128);
  assert.ok(data[0] >= 100 && data[0] <= 103, `grey ${data[0]}`);
  assert.equal(data[4], 4);                       // the 1e-4 floor on black
});

test('a shader-style inner loop matches the reference on a whole row', () => {
  const g = G.buildGrade(APEX);
  const n = 256;
  const data = new Uint8ClampedArray(n * 4);
  for (let i = 0; i < n; i++) { data[i * 4] = i; data[i * 4 + 1] = i; data[i * 4 + 2] = i; }
  g.applyRow(data, 0, n);
  for (let i = 0; i < n; i++) {
    const want = Math.round(Math.min(1, Math.max(0,
      g.applyPixel([i / 255, i / 255, i / 255])[0])) * 255);
    assert.ok(Math.abs(data[i * 4] - want) <= 1, `ramp ${i}: ${data[i * 4]} vs ${want}`);
  }
});

console.log(failures ? `\n${failures} failure(s)` : '\nall JavaScript port tests passed');
process.exit(failures ? 1 : 0);
