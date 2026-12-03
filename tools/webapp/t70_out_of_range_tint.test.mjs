// Synthetic cross-check for T-70 / issue #190. This does not use the checked-in ACES helper,
// because this arena-slim base predates T-71's correction of stored-vs-uploaded coefficients.
// It follows E-0056 explicitly: upload = stored pack * 0.14, shader denominator adds 0.14.
import assert from 'node:assert/strict';
import {
  NEUTRAL_CODE, PARAMS, encode, f, gradeLinear, parseCode, uniformsFromCode,
} from './grade.mjs';

function acesUploaded(x) {
  const scale = PARAMS.acesScale;
  const pack = PARAMS.acesPack.map((v) => f(v * scale));
  const top = f(PARAMS.whitePoint + PARAMS.whitePointEps);
  x = f(x);
  if (x > top) x = top;
  const num = f(x * f(f(pack[0] * x) + pack[1]));
  const den = f(f(x * f(f(pack[2] * x) + pack[3])) + scale);
  let y = den === 0 ? 0 : f(num / den);
  if (y < f(1e-4)) y = f(1e-4);
  return y;
}

function run(hue, tint) {
  const values = parseCode(NEUTRAL_CODE);
  values[14] = hue;
  values[15] = tint;
  const linear = gradeLinear([0.4, 0.4, 0.4], uniformsFromCode(values));
  return { values, linear, display: encode(linear.map(acesUploaded)) };
}

// Display values use the shader's encode exponent float32(0.4545) (E-0494) and the white
// balance from the disassembled fmadd order (E-0495). With float32(1/2.2) they were
// (0.5621519089, 0.5991906524, 0.6105127931) and (0.8234657645, 0.8773608804, 0.8827433586).
const cases = [
  { hue: 500, tint: 1500, expected: [0.5621842742, 0.5992212892, 0.6105428934] },
  { hue: 0, tint: -500, expected: [0.8234817386, 0.8773723245, 0.8827543855] },
];
for (const c of cases) {
  const { values, linear, display } = run(c.hue, c.tint);
  assert.equal(values[14], c.hue);
  assert.equal(values[15], c.tint);
  for (let i = 0; i < 3; i++) assert.ok(Math.abs(display[i] - c.expected[i]) < 2e-7);
  console.log(`${c.hue}/${c.tint}: pre-ACES ${JSON.stringify(linear)} → ${JSON.stringify(display)}`);
}
console.log('T-70 JavaScript vectors: PASS (2 cases)');
