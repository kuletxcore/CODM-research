// T-119: check Filter Lab's CPU grade (public generator, src/lib/codm.ts) against the
// research T-107 golden vectors (scripts/make_golden.py), which the shipped Uber shader
// reproduces at 0 8-bit levels (E-0551). Maths only: reads a local generator checkout,
// no game bytes. Needs Node >= 22.18 (runs codm.ts with built-in type stripping).
//
//   python3 scripts/make_golden.py workspace/t107/golden.json
//   node scripts/filterlab_port_check.mjs <generator-checkout> workspace/t107/golden.json
//
// Prints a JSON summary; exits 1 if any key, display value or byte differs.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [genDir, goldenPath = "workspace/t107/golden.json"] = process.argv.slice(2);
if (!genDir) {
  console.error("usage: node scripts/filterlab_port_check.mjs <generator-checkout> [golden.json]");
  process.exit(2);
}
const M = await import(pathToFileURL(resolve(genDir, "src/lib/codm.ts")).href);
const g = JSON.parse(readFileSync(goldenPath, "utf8"));

const q8 = (v) => (Number.isNaN(v) ? 0 : Math.floor(Math.min(Math.max(v, 0), 1) * 255 + 0.5));
const res = { cases: g.cases.length, inputs: g.grid.length, decode_fail: [], key_rel_err_max: 0,
  display_abs_max: 0, bytes_off: 0, bytes_off_uint8clamped: 0, worst_8bit: 0, channels: 0, worst: [] };

for (const c of g.cases) {
  const s = M.decode(c.code);
  if (!s) { res.decode_fail.push(c.name); continue; }
  const p = M.packedKeys(s);
  const mine = [
    [p.key0.r, p.key0.g, p.key0.b, p.key0.s],
    [p.key1Delta.r, p.key1Delta.g, p.key1Delta.b, p.key1Delta.s],
    [p.key2Delta.r, p.key2Delta.g, p.key2Delta.b, p.key2Delta.s],
    Array.from(p.ramp),
  ];
  const want = [c.key0, c.key1Delta, c.key2Delta, c.keyLerp];
  want.forEach((row, i) => row.forEach((w, j) => {
    res.key_rel_err_max = Math.max(res.key_rel_err_max, Math.abs(mine[i][j] - w) / Math.max(1, Math.abs(w)));
  }));
  // The app's own keys through the app's own grade block, at E = 1 like the golden.
  const blk = M.makeGradeBlock({ key0: mine[0], key1Delta: mine[1], key2Delta: mine[2], ramp: mine[3], exposure: 1, precision: "f32" });
  const o = [0, 0, 0];
  const u8 = new Uint8ClampedArray(1); // what paintGameGrade stores into ImageData
  g.grid.forEach((rgb, n) => {
    blk(rgb[0], rgb[1], rgb[2], o);
    for (let ch = 0; ch < 3; ch++) {
      const v = o[ch], want8 = c.out8[n][ch];
      res.channels++;
      res.display_abs_max = Math.max(res.display_abs_max, Math.abs((Number.isNaN(v) ? 0 : v) - c.display[n][ch]));
      u8[0] = v * 255;
      const d = Math.abs(q8(v) - want8);
      if (d) res.bytes_off++;
      if (u8[0] !== want8) res.bytes_off_uint8clamped++;
      res.worst_8bit = Math.max(res.worst_8bit, d, Math.abs(u8[0] - want8));
      if (d) res.worst.push([d, c.name, rgb, ch, q8(v), want8]);
    }
  });
}
res.worst = res.worst.sort((a, b) => b[0] - a[0]).slice(0, 5);

// Neutral round trip through the app's input decode (display -> light / E -> grade -> x E -> display).
res.neutral_roundtrip = {};
for (const E of [0.65, 1, 1.4, 2]) {
  const blk = M.makeGradeBlock({ key0: [1, 1, 1, 1], key1Delta: [0, 0, 0, 0], key2Delta: [0, 0, 0, 0],
    ramp: [3.7037036, -0.11111111, 2, -2], exposure: E, precision: "f32" });
  const o = [0, 0, 0], u8 = new Uint8ClampedArray(1), moved = [];
  for (let v = 0; v < 256; v++) {
    const l = M.toLight(v / 255) / E;
    blk(l, l, l, o);
    u8[0] = o[0] * 255;
    if (u8[0] !== v) moved.push(`${v}->${u8[0]}`);
  }
  res.neutral_roundtrip[`E=${E}`] = moved;
}
console.log(JSON.stringify(res, null, 1));
const ok = !res.decode_fail.length && res.key_rel_err_max === 0 && res.display_abs_max === 0 && !res.bytes_off && !res.bytes_off_uint8clamped;
process.exit(ok ? 0 : 1);
