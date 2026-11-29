// Audit *aggregates*, not pixels. Usage: node tools/webapp/audit-garena-report.mjs [report.json]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { BASE, RED, PIN, MAIN_PIN, ROLES, TIMES, MAX_PIXELS } from './garena239/score.mjs';
import { BASE2, RED2, LABELS, PRIOR, replayStatus } from './garena239/fixed-pair.mjs';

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

function summarize(s, names, controlNames, n, ceiling, aEnds, bEnds) {
  const summary = [];
  for (const name of names) {
    const rows = s[name];
    assert.equal(rows.all.n,n);
    for (const region of regions) {
      const row = rows[region];
      assert.ok(int(row.n,0,n) && row.n === s[names[0]][region].n, `different support: ${name}/${region}`);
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
    // Base-to-target ceiling constrains predictions, not same-look controls.
    if (!controlNames.includes(name)) assert.ok(rows.all.exact_rgb <= ceiling, 'prediction exceeds ceiling');
    summary.push({ comparison:name, exact:rows.all.exact_rgb, percent:100*rows.all.exact_rgb/n, mae:rows.all.mae });
  }
  const endpoints=s[names[0]].endpoints.n;
  assert.ok(int(aEnds,0,endpoints) && int(bEnds,0,endpoints) && aEnds+bEnds>=endpoints, 'endpoint union');
  return summary;
}

function auditPair(r) {
  assert.deepEqual([r.base_code,r.red_code,r.legacy_comparator_red_code,r.main_pin,r.preview_pin],[BASE2,RED2,RED,MAIN_PIN,PIN]);
  assert.deepEqual(r.crop_xywh,PRIOR.crop); assert.equal(r.width,PRIOR.width); assert.equal(r.height,PRIOR.height);
  assert.equal(r.pixels,PRIOR.crop[2]*PRIOR.crop[3]); assert.equal(r.independent_repeat_controls,0);
  assert.equal(r.registration,'fixed dx=dy=0; no new shift fit');
  assert.equal(r.decoded,'browser canvas sRGB RGBA8'); assert.equal(r.role_assignment,'user confirmed previews');
  assert.deepEqual(Object.keys(r.files).sort(),['normal','red']);
  const files=Object.values(r.files);
  for (const f of files) assert.ok(['JPEG','PNG'].includes(f.container) && /^[a-f0-9]{64}$/.test(f.sha256) && int(f.bytes,1,32*1024*1024));
  assert.notEqual(r.files.normal.sha256,r.files.red.sha256,'same file in both roles');
  assert.equal(r.format_note,files.some(f=>f.container==='JPEG') ? 'Decoded JPEG input; not lossless evidence.' : 'PNG containers; native lossless capture not verified.');
  const names=Object.keys(LABELS); assert.deepEqual(Object.keys(r.statistics).sort(),[...names].sort());
  const {exact_upper_count:ceiling,distinct_source_rgb:distinct}=r.ceiling_normal_to_red;
  assert.ok(int(distinct,1,r.pixels) && int(ceiling,distinct,r.pixels));
  const summary=summarize(r.statistics,names,[],r.pixels,ceiling,r.endpoint_pixels.normal,r.endpoint_pixels.red);
  assert.equal(r.prior_replay,replayStatus(r),'inconsistent replay fingerprint');
  return {schema:r.schema,scored_base_code:r.base_code,scored_red_code:r.red_code,prior_replay:r.prior_replay,
    n:r.pixels,summary,distinct_source_rgb:distinct,ceiling,ceiling_percent:100*ceiling/r.pixels,
    unavoidable_misses:r.pixels-ceiling,independent_repeat_controls:0};
}

export function audit(r) {
  if (r.schema==='garena-239/pair-v2') return auditPair(r);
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
  const s=r.statistics, summary=summarize(s,[...controls,...predictions],controls,n,ceiling,r.endpoint_pixels.A1,r.endpoint_pixels.B);
  const bright = s.pr47_minus_B.brightInterior;
  const hashes=ROLES.map(k=>r.files[k].sha256);
  const distinctFiles=hashes.every(h=>typeof h==='string' && /^[a-f0-9]{64}$/.test(h)) && new Set(hashes).size===4;
  const brightTail = !distinctFiles ? null : bright.n ? [1,2].map(c=>tailBound(bright.n,bright.p95_abs_rgb[c],
    s[controls[0]].brightInterior.mae_rgb[c],s[controls[1]].brightInterior.mae_rgb[c],20)) : [];
  return { n, summary, scored_base_code:r.base_code, scored_red_code:r.red_code,
    control_files:distinctFiles?'four distinct hashes':'repeated or missing file hashes; no independent drift bound',
    distinct_source_rgb:distinct, ceiling, ceiling_percent:100*ceiling/n,
    unavoidable_misses:n-ceiling, bright_nonendpoint_n:bright.n, pr47_tail_green_blue:brightTail,
    known_minus_pr47:Object.fromEntries(bands.map(b=>[b,Object.fromEntries(['exact_rgb','abs_sum'].map(k=>
      [k,(s.known_source_minus_B[b][k]??0)-(s.pr47_minus_B[b][k]??0)]))])) };
}

if (process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  const path=process.argv[2] ?? new URL('../../evidence/measurements/garena-239-v1.json',import.meta.url);
  console.log(JSON.stringify(audit(JSON.parse(readFileSync(path,'utf8'))),null,2));
}
