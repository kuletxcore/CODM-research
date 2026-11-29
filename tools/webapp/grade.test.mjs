/**
 * Parity tests for the JavaScript port. `node tools/webapp/grade.test.mjs`
 *
 * The golden values in `PARITY_CASES` are generated from the Python reference, so a green run
 * here means the two implementations agree; it does not mean either matches the game (that is
 * L4, T-9/T-34). If you change a constant, regenerate with:
 *   python3 scripts/grade_reference.py --emit-parity
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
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

// Independent from the Python parity table: E-0056/E-0080 stored-coefficient form.
test('ACES uses the uploaded coefficient scale', () => {
  const [a, b, c, d] = G.PARAMS.acesPack;
  for (const x of [0.01, 0.18, 1.0]) {
    const expected = x * (a * x + b) / (x * (c * x + d) + 1);
    close(G.acesChannel(x), expected, 1e-6, `ACES ${x}`);
  }
});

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

test('Range offsets use direct division in both pairs (E-0454)', () => {
  const slope = Math.fround(8 / 3), offset = Math.fround(-5 / 3);
  assert.notEqual(Math.fround(-0.625 * slope), offset); // the discriminating interval is 5/8..1
  assert.deepEqual(G.keyLerp(125, 250, 625, 1000), [8, -1, slope, offset]);
  assert.deepEqual(G.keyLerp(625, 1000, 1250, 1500), [slope, offset, 4, -5]);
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

const cases = JSON.parse(readFileSync(new URL('./color-key-cases.json', import.meta.url), 'utf8'));
test('sector permutations and fused swatch interpolation', () => {
  for (const [h, t, rgb] of cases.hueTintRGB) assert.deepEqual(G.hsvToRgb(h / 1000, t / 1000), rgb);
  assert.equal(G.hsvToRgb(.001, .14)[1], 0.8608400225639343);
});

test('the folded saturation, not the input, can be -1 or 3', () => {
  for (const { name, raw, alpha } of cases.fold) {
    const values = G.parseCode(G.NEUTRAL_CODE);
    raw.forEach((s, i) => { values[9 + 4*i] = s; });
    const { key0, key1, key2 } = G.uniformsFromCode(values);
    assert.deepEqual([key0[3], key1[3], key2[3]], alpha, name);
  }
  const values = G.parseCode(G.NEUTRAL_CODE);
  values[13] = 1;
  assert.equal(G.uniformsFromCode(values).key0[3], G.f(.001)); // master offset rounded first
  values[9] = 2100; values[13] = 1000;
  assert.equal(G.uniformsFromCode(values).key0[3], G.f(2.1));  // no ConstrainValue on Simple here
});

test('ordered Range keeps the middle weight non-negative on the crossed-pair control', () => {
  for (const { raw, atLuma, ramps } of cases.range) {
    const r = G.keyLerp(...raw);
    assert.deepEqual([0, 2].map(i => Math.max(0, Math.min(1, atLuma*r[i] + r[i+1]))), ramps);
  }
});

test('load/save is not a lossless hue/tint codec, even excluding hue aliases', () => {
  assert.throws(() => G.saveLoadedHueTint(1001, 500), RangeError);
  assert.deepEqual(G.saveLoadedHueTint(499, 251), [498, 250]);
  assert.deepEqual(G.saveLoadedHueTint(1000, 500), [0, 500]);
  assert.deepEqual(G.saveLoadedHueTint(125, 0), [0, 0]);
  const counts = [0, 0, 0, 0]; // both same, only hue changes, only tint changes, both change
  for (let h = 0; h < 1000; h++) for (let t = 1; t <= 1000; t++) {
    const [sh, st] = G.saveLoadedHueTint(h, t);
    if ((sh !== h && sh !== h-1) || (st !== t && st !== t-1)) assert.fail(`unexpected drift at ${h},${t}`);
    counts[Number(sh !== h) + 2 * Number(st !== t)]++;
  }
  assert.deepEqual(counts, [696466, 138534, 120671, 44329]);
});

test('direct reload/save orbits settle, including aliases (independent of the Python graph)', () => {
  const depths = new Map();
  let longest = 0, maxTintLoss = 0, maxChromaticHueLoss = 0, endWhite = 0;
  for (let h = 0; h <= 1000; h++) for (let t = 0; t <= 1000; t++) {
    let x = h, y = t, depth = 0;
    for (;;) {
      const [a, b] = G.saveLoadedHueTint(x, y);
      if (a === x && b === y) break;
      if (a > x || b > y) assert.fail(`not a decreasing edge at ${x},${y}`);
      x = a; y = b; depth++;
    }
    const group = t === 0 ? 'achromatic' : h === 1000 ? 'full turn' : 'canonical';
    const counts = depths.get(group) ?? [];
    counts[depth] = (counts[depth] ?? 0) + 1;
    depths.set(group, counts);
    if (group !== 'canonical') continue;
    longest = Math.max(longest, depth);
    maxTintLoss = Math.max(maxTintLoss, t - y);
    if (y) maxChromaticHueLoss = Math.max(maxChromaticHueLoss, h - x);
    else {
      if (t > 2) assert.fail(`unexpected white endpoint from ${h},${t}`);
      endWhite++;
    }
    if (h === 999 && t === 3) assert.deepEqual([depth, x, y], [83, 916, 3]);
  }
  const canonical = depths.get('canonical');
  assert.deepEqual(canonical.slice(0, 3), [696466, 205766, 62262]);
  assert.deepEqual([longest, canonical[longest], maxTintLoss, maxChromaticHueLoss, endWhite], [83, 1, 3, 83, 2000]);
  assert.deepEqual(depths.get('achromatic'), [1, 1000]);
  assert.deepEqual(depths.get('full turn').slice(1), [955, 40, 5]);
  if (process.argv.includes('--depths')) console.log('canonical depths (index = changing saves):', JSON.stringify(canonical));
});

test('pre-Simple band RGB: rounded reciprocal and fused luma each matter', () => {
  const word = x => new Uint32Array(Float32Array.of(x).buffer)[0].toString(16).padStart(8, '0');
  for (const { h, t, luma, splitLuma, rgb, multiplyRed } of cases.bandPrecision) {
    const c = G.hsvToRgb(h/1000, t/1000), L = G.luma601(c);
    assert.equal(word(L), luma);
    const products = c.map((x, i) => G.f(x * G.PARAMS.luma601[i]));
    assert.equal(word(G.f(products[0] + products[1]) + products[2]), splitLuma);
    assert.equal(word(c[0] * L), multiplyRed);
    assert.deepEqual(G.colorKey([h, t, 0, 1000], true)[0].map(word), rgb);
    assert.deepEqual(G.colorKey([h, t, 0, 1000], false)[0], c);
  }
  assert.deepEqual(G.colorKey([1167, 500, 0, 1000], true)[0], [0,0,0]);
});

test('equal band keys do not make a whole-grade per-channel LUT exact', () => {
  for (const [raw, red] of [[500, [.2509765625, .55859375]], [1000, [.3125, .3125]]]) {
    const v = G.parseCode(G.NEUTRAL_CODE);
    v[8] = 250; v[9] = raw;
    const u = G.uniformsFromCode(v, null); // identity WB to isolate saturation
    assert.deepEqual([u.key0, u.key1, u.key2], [[1.25,1.25,1.25,raw/1000], [0,0,0,0], [0,0,0,0]]);
    assert.deepEqual([[.25,.125,.125],[.25,.75,.75]].map(px => G.gradeLinear(px, u)[0]), red);
    const [a, b] = [[128,64,64],[128,192,192]].map(px => Math.round(255 * G.gradeDisplay(px.map(x => x/255), u)[0]));
    assert.equal(a === b, raw === 1000);
  }
});

test('parse rejects a wrong part count and does no range checking', () => {
  assert.throws(() => G.parseCode('0_1'));
  const v = G.parseCode(G.NEUTRAL_CODE.replace('_30_', '_9999_'));
  assert.equal(v[2], 9999);
});

test('parse grammar is ASCII digits/sign but .NET-wide whitespace (T-72 / E-0346)', () => {
  const withField6 = (field) => {
    const parts = G.NEUTRAL_CODE.split('_');
    parts[6] = field;
    return parts.join('_');
  };
  // E-0151's byte-range digit/sign test is ASCII-only, but its whitespace skip calls a
  // function named IsWhiteSpace -- wider than the ECMAScript WhiteSpace/LineTerminator set
  // that String.prototype.trim() uses (it misses NEL U+0085 and wrongly treats U+FEFF as ws).
  for (const ws of ['\u00a0', '\u0085', '\u1680', '\u180e', '\u2000', '\u2028', '\u2029', '\u202f', '\u205f', '\u3000']) {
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
