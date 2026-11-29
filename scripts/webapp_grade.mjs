#!/usr/bin/env node
// Grade a raw 8-bit RGB buffer with the Filter Lab web app's own painter.
//
//   node --experimental-strip-types scripts/webapp_grade.mjs <codm.ts> <code> <in.rgb> <out.rgb>
//        [--variant shipped|neutral-undo] [--width W]
//
// `scripts/calibrate_footage.py --model webapp` expects exactly this contract
// (CODM_WEBAPP_HARNESS + CODM_WEBAPP_CODM), and `scripts/webapp_parity.py` uses it to
// hold the shipped painter against the code-derived reference model.
//
// Two variants:
//   shipped       `applyGrade(data, decode(code))` from codm.ts, unchanged.
//   neutral-undo  the proposal from issue #236: divide each decoded pixel by the neutral
//                 code's per-channel key (the 6500 K white balance the source screenshot
//                 already carries) *before* the luma/band weights and the saturation fold,
//                 so the painter sees the same scene-linear pixel the shader saw. Implemented
//                 here, outside codm.ts, so the shipped behaviour stays measurable.
//
// Nothing game-derived is read or written: this only runs the public web app over pixels.

import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const args = process.argv.slice(2);
const flag = (name, dflt) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : dflt;
};
const positional = args.filter((a, i) => !a.startsWith("--") && !(i > 0 && args[i - 1].startsWith("--")));
const [codmPath, code, inPath, outPath] = positional;
if (!codmPath || !code || !inPath || !outPath) {
  console.error("usage: webapp_grade.mjs <codm.ts> <code> <in.rgb> <out.rgb> [--variant shipped|neutral-undo]");
  process.exit(2);
}
const variant = flag("variant", "shipped");

const M = await import(pathToFileURL(resolve(codmPath)).href);
const { decode, applyGrade, packedKeys, defaultSettings, toLight, toDisplay, luma709 } = M;

const settings = decode(code);
if (!settings) {
  console.error(`the web app rejects share code ${code}`);
  process.exit(3);
}

const raw = readFileSync(inPath);
if (raw.length % 3 !== 0) {
  console.error("input must be raw 8-bit RGB");
  process.exit(2);
}
const pixels = raw.length / 3;
const data = new Uint8ClampedArray(pixels * 4);
for (let i = 0; i < pixels; i++) {
  data[i * 4] = raw[i * 3];
  data[i * 4 + 1] = raw[i * 3 + 1];
  data[i * 4 + 2] = raw[i * 3 + 2];
  data[i * 4 + 3] = 255;
}

if (variant === "shipped") {
  applyGrade(data, settings);
} else if (variant === "neutral-undo") {
  // The source screenshot already carries the neutral code's grade, which is the 6500 K white
  // balance multiply. Undo it per channel to recover the scene, then apply the *absolute* keys
  // (the same ones the shader gets). That is the game's own structure:
  //     L = luma709(scene);  rgb = lerp(L, scene, ks) * key_C;  display = tone(exposure * rgb)
  const n = packedKeys(defaultSettings());
  const wb = [n.key0.r, n.key0.g, n.key0.b];
  const abs = packedKeys(settings);
  const sub = (a, b) => [a.r - b.r, a.g - b.g, a.b - b.b, a.s - b.s];
  const key0 = [abs.key0.r, abs.key0.g, abs.key0.b, abs.key0.s];
  const key1Delta = sub(abs.midtones, abs.shadows);
  const key2Delta = sub(abs.highlights, abs.midtones);
  const ramp = abs.ramp;
  const exposure = 1;
  const still = key0.every((v, i) => v === (i === 3 ? 1 : wb[i])) &&
    key1Delta.every((v) => v === 0) && key2Delta.every((v) => v === 0);
  for (let i = 0; i < data.length; i += 4) {
    const r0 = still ? data[i] : toLight(data[i] / 255) / wb[0];
    const g0 = still ? data[i + 1] : toLight(data[i + 1] / 255) / wb[1];
    const b0 = still ? data[i + 2] : toLight(data[i + 2] / 255) / wb[2];
    if (still) continue;
    const L = luma709(r0, g0, b0);
    const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
    const w1 = clamp01(L * ramp[0] + ramp[1]);
    const w2 = clamp01(L * ramp[2] + ramp[3]);
    const ks = key0[3] + key1Delta[3] * w1 + key2Delta[3] * w2;
    const kr = key0[0] + key1Delta[0] * w1 + key2Delta[0] * w2;
    const kg = key0[1] + key1Delta[1] * w1 + key2Delta[1] * w2;
    const kb = key0[2] + key1Delta[2] * w1 + key2Delta[2] * w2;
    data[i] = toDisplay((L + (r0 - L) * ks) * kr * exposure) * 255;
    data[i + 1] = toDisplay((L + (g0 - L) * ks) * kg * exposure) * 255;
    data[i + 2] = toDisplay((L + (b0 - L) * ks) * kb * exposure) * 255;
  }
} else {
  console.error(`unknown variant ${variant}`);
  process.exit(2);
}

const out = Buffer.alloc(pixels * 3);
for (let i = 0; i < pixels; i++) {
  out[i * 3] = data[i * 4];
  out[i * 3 + 1] = data[i * 4 + 1];
  out[i * 3 + 2] = data[i * 4 + 2];
}
writeFileSync(outPath, out);
