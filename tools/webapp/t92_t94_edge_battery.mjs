/**
 * T-92..T-94 edge battery, webapp-mirror half (issue #224).
 *
 * Reads the battery as JSON on stdin (same shape `scripts/t92_t94_edge_battery.py --json`
 * emits) and evaluates it with this file's neighbour `grade.mjs`, the Filter Lab port target.
 * Output JSON has the same shape as the Python side, so the Python driver can diff the two
 * implementations at 1e-6. Run via:
 *
 *   python3 scripts/t92_t94_edge_battery.py --selftest
 *
 * or directly:
 *
 *   node tools/webapp/t92_t94_edge_battery.mjs < battery.json
 */
import { readFileSync } from 'node:fs';
import { parseCode, uniformsFromCode, gradeLinear, acesChannel, encode } from './grade.mjs';

const payload = JSON.parse(readFileSync(0, 'utf8'));
const { codes, pixels, accept, reject } = payload;

const out = { uniforms: {}, pixels: {}, parser: {} };

for (const [name, code] of Object.entries(codes)) {
  const u = uniformsFromCode(parseCode(code));
  out.uniforms[name] = [u.key0, u.key1, u.key2, u.lerp];
  out.pixels[name] = {};
  for (const [pname, px] of Object.entries(pixels)) {
    const lin = gradeLinear(px, u);
    const aces = lin.map(acesChannel);
    out.pixels[name][pname] = { linear: lin, aces, display: encode(aces) };
  }
}

const tryParse = (code) => {
  try {
    return { accept: true, values: parseCode(code) };
  } catch (e) {
    return { accept: false, error: String(e.message ?? e) };
  }
};
for (const [name, code] of Object.entries(accept)) out.parser[name] = tryParse(code);
for (const [name, code] of Object.entries(reject)) out.parser[name] = tryParse(code);

process.stdout.write(JSON.stringify(out));
