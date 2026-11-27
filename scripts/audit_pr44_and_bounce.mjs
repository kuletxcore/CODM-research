#!/usr/bin/env node
/**
 * T-91 (issue #222): reproducible verification of:
 *   1. E-0398: Uber GLES3 pre-ACES negative-channel bounce (unclamped below 0)
 *      vs LOD 120/100 and Filter Lab PR #44 (max(0, v)), plus double +0.001
 *      white-point bias (50.002 vs 50.001).
 *   2. E-0399: PR #44 (ff756ea) preview/UI defects (gpuGrade.ts neutral floor
 *      0..3 -> 4, TonalScope.tsx inverted Highlights ramp on post-grade [0,1]
 *      display luma, FilterLab.tsx crossed-Range onRange without ConstrainKeys).
 *   3. E-0400: 6500 K WB non-commutation at Simple sat=0 on realistic swatches
 *      and full 33-Look (+ Cranked) audit when workspace/web44/ is present.
 *
 * Usage:
 *   node scripts/audit_pr44_and_bounce.mjs --selftest
 *   node --experimental-strip-types scripts/audit_pr44_and_bounce.mjs
 */

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import * as ref from "../tools/webapp/grade.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

// Shipped Uber GLES3 Narkowicz ACES coefficients (E-0050, E-0051, E-0056, E-0189, E-0208)
const ACES_A = 2.5099899;
const ACES_B = 0.0299999;
const ACES_C = 2.4299939;
const ACES_D = 0.5899992;
const ACES_E = 0.14;
const ACES_FLOOR = 1e-4;
const GAMMA_ENC = 0.4545;
const WB6500 = ref.whiteBalance(6500);

function uberAces(x, wp = 50.002) {
  const c = Math.min(x, wp);
  return Math.max((c * (ACES_A * c + ACES_B)) / (c * (ACES_C * c + ACES_D) + ACES_E), ACES_FLOOR);
}

function uberAcesInv(y) {
  if (y <= ACES_FLOOR) return 0;
  const cap = ACES_A / ACES_C;
  if (y >= cap) y = cap * (1 - 1e-6);
  const A = y * ACES_C - ACES_A;
  const B = y * ACES_D - ACES_B;
  const C = y * ACES_E;
  const disc = Math.max(0, B * B - 4 * A * C);
  const rt = Math.sqrt(disc);
  const r1 = (-B + rt) / (2 * A);
  const r2 = (-B - rt) / (2 * A);
  return Math.max(0, r1 > 0 ? r1 : r2);
}

function evalSceneLinear(rgbLin, code, preClamp = false) {
  const u = ref.uniformsFromCode(ref.parseCode(code));
  const [r, g, b] = rgbLin;
  const L = 0.2125 * r + 0.7154 * g + 0.0721 * b;
  const w1 = Math.min(1, Math.max(0, L * u.lerp[0] + u.lerp[1]));
  const w2 = Math.min(1, Math.max(0, L * u.lerp[2] + u.lerp[3]));
  const k = [0, 1, 2, 3].map((j) => u.key0[j] + u.key1[j] * w1 + u.key2[j] * w2);
  let out = [r, g, b].map((v, j) => (L + (v - L) * k[3]) * k[j]);
  const preMin = Math.min(...out);
  if (preClamp) out = out.map((v) => Math.max(0, v));
  const disp = out.map((v) =>
    Math.round(Math.min(1, Math.max(0, uberAces(v))) ** GAMMA_ENC * 255),
  );
  return { disp, preMin, out };
}

function gpuSimPixel(r8, g8, b8, plan) {
  const f32 = Math.fround;
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const acesInv1 = (y) => {
    y = f32(y);
    if (y <= f32(1e-4)) return 0;
    const cap = f32(f32(2.51) / f32(2.43));
    y = Math.min(y, f32(cap * f32(0.999999)));
    const A = f32(f32(y * f32(2.43)) - f32(2.51));
    const B = f32(f32(y * f32(0.59)) - f32(0.03));
    const C = f32(y * f32(0.14));
    const disc = Math.max(0, f32(f32(B * B) - f32(f32(4) * f32(A * C))));
    const rt = f32(Math.sqrt(disc));
    const r1 = f32(f32(-B + rt) / f32(f32(2) * A));
    const r2 = f32(f32(-B - rt) / f32(f32(2) * A));
    return Math.max(0, r1 > 0 ? r1 : r2);
  };
  const acesFwd = (x) => {
    x = Math.max(0, f32(x));
    return Math.max(
      f32(
        f32(x * f32(f32(2.51) * x + f32(0.03))) /
          f32(f32(x * f32(f32(2.43) * x + f32(0.59))) + f32(0.14)),
      ),
      f32(1e-4),
    );
  };
  let r = acesInv1(f32(Math.pow(clamp(r8 / 255, 0, 1), 2.2)));
  let g = acesInv1(f32(Math.pow(clamp(g8 / 255, 0, 1), 2.2)));
  let bl = acesInv1(f32(Math.pow(clamp(b8 / 255, 0, 1), 2.2)));
  const L = f32(f32(0.2125) * r + f32(0.7154) * g + f32(0.0721) * bl);
  const [lx, ly, lz, lw] = plan.ramp;
  const w1 = clamp(f32(L * f32(lx) + f32(ly)), 0, 1);
  const w2 = clamp(f32(L * f32(lz) + f32(lw)), 0, 1);
  const kr = f32(f32(plan.key0[0]) + f32(plan.key1Delta[0]) * w1 + f32(plan.key2Delta[0]) * w2);
  const kg = f32(f32(plan.key0[1]) + f32(plan.key1Delta[1]) * w1 + f32(plan.key2Delta[1]) * w2);
  const kb = f32(f32(plan.key0[2]) + f32(plan.key1Delta[2]) * w1 + f32(plan.key2Delta[2]) * w2);
  const ks = f32(f32(plan.key0[3]) + f32(plan.key1Delta[3]) * w1 + f32(plan.key2Delta[3]) * w2);
  r = f32(f32(L + f32(r - L) * ks) * kr);
  g = f32(f32(L + f32(g - L) * ks) * kg);
  bl = f32(f32(L + f32(bl - L) * ks) * kb);
  return [
    Math.round(clamp(Math.pow(acesFwd(r), 1 / 2.2), 0, 1) * 255),
    Math.round(clamp(Math.pow(acesFwd(g), 1 / 2.2), 0, 1) * 255),
    Math.round(clamp(Math.pow(acesFwd(bl), 1 / 2.2), 0, 1) * 255),
  ];
}

function runSelftest() {
  // 1. Pre-ACES negative bounce algebra (E-0398)
  const zeroCross = -ACES_B / ACES_A;
  assert.ok(Math.abs(zeroCross - -0.0119522) < 1e-6);
  const denMin = ACES_E - (ACES_D * ACES_D) / (4 * ACES_C);
  assert.ok(denMin > 0.104 && denMin < 0.105);
  const qa = ACES_A - ACES_C;
  const qb = ACES_B - ACES_D;
  const qc = -ACES_E;
  const negOne = (-qb - Math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa);
  assert.ok(Math.abs(negOne - -0.241658) < 1e-5);
  assert.ok(Math.abs(uberAces(negOne) - 1.0) < 1e-6);

  // Double +0.001 white-point add (50.001 vs 50.002 vs unclamped) has zero 8-bit effect
  assert.equal(Math.round(Math.min(1, uberAces(50.001, 50.001)) ** GAMMA_ENC * 255), 255);
  assert.equal(Math.round(Math.min(1, uberAces(50.002, 50.002)) ** GAMMA_ENC * 255), 255);
  assert.ok(uberAces(50.001, 50.001) > 1.028);

  // Realistic gameplay swatch bounce under legal Simple sat=75 & sat=100
  const foliage = [0.05, 0.5, 0.05];
  const sat75 = "0_1_30_300_1000_1500_0_0_0_1500_0_0_0_1000_0_0_0_1000_0_0_0_1000";
  const sat100 = "0_1_30_300_1000_1500_0_0_0_2000_0_0_0_1000_0_0_0_1000_0_0_0_1000";
  const f75u = evalSceneLinear(foliage, sat75, false);
  const f75c = evalSceneLinear(foliage, sat75, true);
  assert.deepEqual(f75u.disp, [144, 209, 142]);
  assert.deepEqual(f75c.disp, [4, 209, 4]);
  const f100u = evalSceneLinear(foliage, sat100, false);
  const f100c = evalSceneLinear(foliage, sat100, true);
  assert.deepEqual(f100u.disp, [255, 214, 255]);
  assert.deepEqual(f100c.disp, [4, 214, 4]);

  // 2. WebGL gpuGrade.ts neutral floor lift 0..3 -> 4 (E-0399)
  const neutralPlan = {
    ramp: [1 / 0.27, -0.03 / 0.27, 2, -2],
    key0: [1, 1, 1, 1],
    key1Delta: [0, 0, 0, 0],
    key2Delta: [0, 0, 0, 0],
  };
  for (let v = 0; v <= 3; v++) {
    assert.deepEqual(gpuSimPixel(v, v, v, neutralPlan), [4, 4, 4]);
  }
  assert.deepEqual(gpuSimPixel(4, 4, 4, neutralPlan), [4, 4, 4]);

  // 3. TonalScope.tsx inverted Highlights ramp (E-0399)
  const lum230 = 230 / 255;
  const wTS_def230 = Math.min(1, Math.max(0, (lum230 - 0.5) / 0.5));
  const wCODM_def230 = Math.min(1, Math.max(0, (uberAcesInv(lum230 ** (1 / GAMMA_ENC)) - 1.0) / 0.5));
  assert.ok(wTS_def230 > 0.8 && wCODM_def230 === 0);

  // 4. 6500 K WB non-commutation at Simple sat=0 (E-0400)
  const sat0 = "0_1_30_300_1000_1500_0_0_0_0_0_0_0_1000_0_0_0_1000_0_0_0_1000";
  const grey0 = evalSceneLinear([0.18, 0.18, 0.18], sat0, false).disp;
  assert.deepEqual(grey0, [142, 138, 141]); // R-G = +4, B-G = +3 (vs PR #44 neutral [139,139,139])

  console.log("audit_pr44_and_bounce selftest passed (all E-0398/E-0399/E-0400 assertions OK)");
}

async function runFullPR44() {
  runSelftest();
  const codmPath = path.join(ROOT, "workspace/web44/src/lib/codm.ts");
  if (!fs.existsSync(codmPath)) {
    console.log("workspace/web44/src/lib/codm.ts not present; selftest complete.");
    return;
  }
  const { LOOKS, PRESETS, applyGrade, decode, defaultSettings, encode, gradePlan, packedKeys } =
    await import(codmPath);

  const cube = [];
  for (let r = 0; r <= 255; r += 17)
    for (let g = 0; g <= 255; g += 17)
      for (let b = 0; b <= 255; b += 17)
        cube.push([r, g, b]);
  const cubeBuf = new Uint8ClampedArray(cube.length * 4);
  for (let i = 0; i < cube.length; i++) {
    cubeBuf[i * 4] = cube[i][0];
    cubeBuf[i * 4 + 1] = cube[i][1];
    cubeBuf[i * 4 + 2] = cube[i][2];
    cubeBuf[i * 4 + 3] = 255;
  }

  let totalLooks = 0;
  let satCapHits = 0;
  let rtDrifts = 0;
  let bounceLooks = 0;
  let max251Looks = 0;

  for (const l of LOOKS) {
    for (const [nm, code] of [[l.name, l.code], ...(l.cranked ? [[`${l.name} (Cranked)`, l.cranked]] : [])]) {
      totalLooks++;
      const s = decode(code);
      assert.ok(s, `decode failed on ${nm}`);
      if (encode(s) !== code) rtDrifts++;
      const u = ref.uniformsFromCode(ref.parseCode(code));
      const p = packedKeys(s);
      const codmSats = [u.key0[3], u.key0[3] + u.key1[3], u.key0[3] + u.key1[3] + u.key2[3]];
      const pr44Sats = [p.shadows.s, p.midtones.s, p.highlights.s];
      if (Math.max(...codmSats.map((v, i) => Math.abs(v - pr44Sats[i]))) > 0.005) satCapHits++;

      // Check bounce across cube
      let maxBounce = 0;
      for (const [r8, g8, b8] of cube) {
        const r = uberAcesInv((r8 / 255) ** (1 / GAMMA_ENC)) / WB6500[0];
        const g = uberAcesInv((g8 / 255) ** (1 / GAMMA_ENC)) / WB6500[1];
        const bl = uberAcesInv((b8 / 255) ** (1 / GAMMA_ENC)) / WB6500[2];
        const L = 0.2125 * r + 0.7154 * g + 0.0721 * bl;
        const w1 = Math.min(1, Math.max(0, L * u.lerp[0] + u.lerp[1]));
        const w2 = Math.min(1, Math.max(0, L * u.lerp[2] + u.lerp[3]));
        const k = [0, 1, 2, 3].map((j) => u.key0[j] + u.key1[j] * w1 + u.key2[j] * w2);
        const pre = [r, g, bl].map((v, j) => (L + (v - L) * k[3]) * k[j]);
        for (const ch of pre) {
          if (ch < -ACES_B / ACES_A) {
            const d0 = Math.round(Math.min(1, uberAces(ch)) ** GAMMA_ENC * 255);
            const d1 = Math.round(Math.min(1, uberAces(0)) ** GAMMA_ENC * 255);
            maxBounce = Math.max(maxBounce, Math.abs(d0 - d1));
          }
        }
      }
      if (maxBounce > 0) bounceLooks++;
      if (maxBounce === 251) max251Looks++;
    }
  }

  assert.equal(totalLooks, 33);
  assert.equal(satCapHits, 0);
  assert.equal(rtDrifts, 0);
  assert.equal(bounceLooks, 22);
  assert.equal(max251Looks, 11);

  // Neutral CPU vs GPU
  const defPlan = gradePlan(defaultSettings());
  const cpuDef = new Uint8ClampedArray(cubeBuf);
  applyGrade(cpuDef, defaultSettings());
  let defDiffCh = 0;
  for (let i = 0; i < cube.length; i++) {
    const g = gpuSimPixel(cube[i][0], cube[i][1], cube[i][2], defPlan);
    for (let c = 0; c < 3; c++) if (cpuDef[i * 4 + c] !== g[c]) defDiffCh++;
  }
  assert.equal(defDiffCh, 768);

  console.log(
    `PR #44 full audit passed: ${totalLooks} LOOKS (+Cranked), ${PRESETS.length} PRESETS, ` +
      `satCapHits=${satCapHits}, rtDrifts=${rtDrifts}, bounceLooks=${bounceLooks}/33 ` +
      `(max251=${max251Looks}), neutralCpuVsGpuDiffCh=${defDiffCh}/14739`,
  );
}

if (process.argv.includes("--selftest")) {
  runSelftest();
} else {
  await runFullPR44();
}
