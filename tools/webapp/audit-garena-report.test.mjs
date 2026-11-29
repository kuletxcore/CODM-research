import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { audit, tailBound } from './audit-garena-report.mjs';

const bytes = readFileSync(new URL('../../evidence/measurements/garena-239-v1.json', import.meta.url));
const report = () => JSON.parse(bytes);
test('owner-issued JSON, not a synthetic fixture or a new decode', () => {
  assert.equal(createHash('sha256').update(bytes).digest('hex'),'24c8d7b9888ced422e68355481f90e546fbe4f6e14d3540821841ba838310876');
  const r = audit(report());
  assert.equal(r.n,503025); assert.equal(r.unavoidable_misses,352470);
  assert.deepEqual(r.summary.map(v=>v.exact),[296415,348320,91231,4144,7776,59357]);
  assert.deepEqual(r.known_minus_pr47.Ylt85,{exact_rgb:51520,abs_sum:-108589});
  assert.deepEqual(r.pr47_tail_green_blue.map(v=>[v.tail_at_least,v.error_at_least,v.count_at_least]),
    [[2269,211,850],[2269,215,383]]);
});
test('reject inconsistent control support, partition, denominator, ceiling or code', () => {
  for (const change of [r=>r.overlap_in_crop_xyxy[2]--, r=>r.statistics.A2_minus_A1.brightInterior.n--,
    r=>r.statistics.main_minus_B.Ylt85.exact_rgb++, r=>r.statistics.known_source_minus_B.all.mae=0,
    r=>r.ceiling_A1_to_B.exact_upper_count=59356, r=>r.red_code=r.base_code]) {
    const r=report(); change(r); assert.throws(()=>audit(r));
  }
});
test('conservative channel bound survives interpolation, rounding and overlapping bad controls', () => {
  const round=x=>Math.round(1000*x)/1000;
  for (const n of [1,19,20,21,101,1000,2001,45362]) {
    const errors=Array.from({length:n},(_,i)=>i%97), a=errors.map((_,i)=>i%137===0 ? 20 : 0),
      b=errors.map((_,i)=>i%163===0 ? 39 : 0);
    const ordered=[...errors].sort((x,y)=>x-y), pos=(n-1)*.95, frac=pos%1;
    const q=round((1-frac)*ordered[Math.floor(pos)]+frac*ordered[Math.ceil(pos)]);
    const mean=xs=>round(xs.reduce((x,y)=>x+y,0)/n);
    const t=tailBound(n,q,mean(a),mean(b),20);
    const actual=errors.filter((v,i)=>v>=t.error_at_least && a[i]<20 && b[i]<20).length;
    assert.ok(t.count_at_least<=actual,`unsafe bound for n=${n}`);
  }
});
