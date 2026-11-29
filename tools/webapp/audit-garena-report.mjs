// Audit *aggregates*, not pixels. Usage: node tools/webapp/audit-garena-report.mjs [report.json]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { BASE, RED, PIN, MAIN_PIN, ROLES, TIMES, MAX_PIXELS } from './garena239/score.mjs';

const controls = ['A1_minus_A0', 'A2_minus_A1'];
const predictions = ['A1_minus_B_unchanged', 'main_minus_B', 'pr47_minus_B', 'known_source_minus_B'];
const bands = ['Ylt85', 'Y85to169', 'Yge170'];
const regions = ['all', ...bands, 'endpoints', 'interior', 'brightInterior'];
const int = (x, lo, hi) => Number.isSafeInteger(x) && x >= lo && x <= hi;
const near = (x, y) => Math.abs(x - y) < 1e-10;

// The worst n-ceil(.95*(n-1)) samples are at least the interpolated p95. The base
// controls need not be statistically independent or have errors in the same pixels.
export function tailBound(n, p95, repeatMae, returnMae, threshold) {
  assert.ok(int(n, 1, MAX_PIXELS) && int(threshold, 1, 255));
  const tail = n - Math.ceil(95 * (n - 1) / 100);
  // Each nonnegative MAE is rounded to 0.001. Upper-bound its sum in INTEGER arithmetic,
  // including a half-step tie conservatively. Per-control count >= threshold is <= sum/threshold.
  const controlMax = [repeatMae, returnMae].map(m => {
    const upperSum = Math.floor(n * (2 * Math.round(1000 * m) + 1) / 2000);
    return Math.floor(upperSum / threshold);
  });
  return { error_at_least: Math.ceil(p95 - 0.0005), tail_at_least: tail,
    both_controls_below: threshold, count_at_least: Math.max(0, tail - controlMax[0] - controlMax[1]) };
}

export function audit(r) {
  assert.equal(r.schema, 'garena-239/v1');
  assert.deepEqual([r.base_code, r.red_code, r.main_pin, r.preview_pin], [BASE, RED, MAIN_PIN, PIN]);
  const [x,y,w,h] = r.crop_xywh, n = r.pixels;
  assert.ok([x,y,w,h,r.width,r.height].every(Number.isSafeInteger) && x >= 0 && y >= 0 && w >= 48 && h >= 48 &&
    w*h <= MAX_PIXELS && x+w <= r.width && y+h <= r.height, 'crop bounds');
  for (const [i,k] of ROLES.entries()) {
    assert.equal(r.time_by_role[k], TIMES[i].replace(/(..)(..)(..)/, '$1:$2:$3'));
    assert.ok(['PNG','JPEG'].includes(r.files[k].container));
    assert.ok(int(r.shifts[k].dx,-12,12) && int(r.shifts[k].dy,-12,12));
  }
  assert.deepEqual([r.shifts.A1.dx,r.shifts.A1.dy], [0,0]);
  const xs = ROLES.map(k => r.shifts[k].dx), ys = ROLES.map(k => r.shifts[k].dy);
  const overlap = [0-Math.min(...xs), 0-Math.min(...ys), w-Math.max(...xs), h-Math.max(...ys)];
  assert.deepEqual(r.overlap_in_crop_xyxy, overlap);
  assert.equal(n, (overlap[2]-overlap[0])*(overlap[3]-overlap[1]));
  const {exact_upper_count: ceiling, distinct_source_rgb: distinct} = r.ceiling_A1_to_B;
  assert.ok(int(distinct,1,n) && int(ceiling,distinct,n));
  const s = r.statistics, summary = [];
  for (const name of [...controls,...predictions]) {
    const rows = s[name];
    assert.equal(rows.all.n,n);
    for (const region of regions) {
      const row = rows[region];
      assert.ok(int(row.n,0,n) && row.n === s[controls[0]][region].n, `different support: ${name}/${region}`);
      if (!row.n) { assert.deepEqual(row,{n:0}); continue; }
      assert.ok(int(row.exact_rgb,0,row.n) && int(row.abs_sum,row.n-row.exact_rgb,765*(row.n-row.exact_rgb)));
      assert.ok(near(row.mae,row.abs_sum/(3*row.n)), `MAE denominator: ${name}/${region}`);
      for (const key of ['mae_rgb','p95_abs_rgb','signed_rgb']) {
        assert.ok(Array.isArray(row[key]) && row[key].length===3 && row[key].every(v=>Number.isFinite(v) &&
          near(v,Math.round(v*1000)/1000) && v <= 255 && v >= (key==='signed_rgb' ? -255 : 0)));
      }
      assert.ok(row.signed_rgb.every((v,c)=>Math.abs(v)<=row.mae_rgb[c]+0.001), 'bias exceeds MAE');
      assert.ok(Math.abs(row.mae_rgb.reduce((a,b)=>a+b)/3-row.mae) <= 0.000500001, 'rounded channel MAEs');
    }
    for (const parts of [bands, ['endpoints','interior']]) for (const k of ['n','exact_rgb','abs_sum']) {
      assert.equal(parts.reduce((v,b)=>v+(rows[b][k]??0),0),rows.all[k],`${name}: ${parts} do not partition ${k}`);
    }
    assert.ok(rows.brightInterior.n <= Math.min(rows.Yge170.n,rows.interior.n) &&
      rows.Yge170.n-rows.brightInterior.n <= rows.endpoints.n);
    // A1 -> B ceiling constrains the four deterministic predictions, NOT the two repeat controls.
    if (predictions.includes(name)) assert.ok(rows.all.exact_rgb <= ceiling, 'prediction exceeds ceiling');
    summary.push({ comparison:name, exact:rows.all.exact_rgb, percent:100*rows.all.exact_rgb/n, mae:rows.all.mae });
  }
  const {A1,B} = r.endpoint_pixels, endpoints = s[controls[0]].endpoints.n;
  assert.ok(int(A1,0,endpoints) && int(B,0,endpoints) && A1+B >= endpoints, 'endpoint union');
  const bright = s.pr47_minus_B.brightInterior;
  const brightTail = bright.n ? [1,2].map(c=>tailBound(bright.n,bright.p95_abs_rgb[c],
    s[controls[0]].brightInterior.mae_rgb[c],s[controls[1]].brightInterior.mae_rgb[c],20)) : [];
  return { n, summary, distinct_source_rgb:distinct, ceiling, ceiling_percent:100*ceiling/n,
    unavoidable_misses:n-ceiling, bright_nonendpoint_n:bright.n, pr47_tail_green_blue:brightTail,
    known_minus_pr47:Object.fromEntries(bands.map(b=>[b,Object.fromEntries(['exact_rgb','abs_sum'].map(k=>
      [k,(s.known_source_minus_B[b][k]??0)-(s.pr47_minus_B[b][k]??0)]))])) };
}

if (process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  const path=process.argv[2] ?? new URL('../../evidence/measurements/garena-239-v1.json',import.meta.url);
  console.log(JSON.stringify(audit(JSON.parse(readFileSync(path,'utf8'))),null,2));
}
