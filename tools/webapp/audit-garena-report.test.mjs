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
const measuredPair = readFileSync(new URL('../../evidence/measurements/garena-239-actual-pair-v2.json', import.meta.url));
test('owner-designated actual pair: new role hashes, correct-code rows, not a replay of any earlier submission', () => {
  assert.equal(createHash('sha256').update(measuredPair).digest('hex'),'26e1b5e96b446495a8f99063143d93ea2189c5034b3e3cafb45086a3f94e7af4');
  const r=JSON.parse(measuredPair), a=audit(r);
  const second=JSON.parse(readFileSync(new URL('../../evidence/measurements/garena-239-fixed-images-v1-as-run.json', import.meta.url)));
  const priorHashes=new Set([report(),second].flatMap(v=>Object.values(v.files).map(f=>f.sha256)));
  // The 23:50 pair (E-0489) was superseded for this test. Don't republish its withdrawn report.
  priorHashes.add('50e44a17b06405c9595f44c0e75a74fb1a97d64b0a7874d7ff4251bccd93914c');
  priorHashes.add('da04c20342834b7ad1b50622ac8d746df7bd5e8a22f8f4d52ed44da162d2c54b');
  assert.equal(priorHashes.size,8);
  for (const f of Object.values(r.files)) assert.equal(priorHashes.has(f.sha256),false);
  assert.deepEqual([r.files.normal.bytes,r.files.red.bytes],[1729228,1758250]);
  assert.equal(a.prior_replay,'different files or role assignment');
  assert.deepEqual([a.n,a.distinct_source_rgb,a.ceiling,a.unavoidable_misses,a.independent_repeat_controls],
    [494852,25815,163676,331176,0]);
  assert.deepEqual(a.summary.map(v=>[v.comparison,v.exact,r.statistics[v.comparison].all.abs_sum]),
    [['unchanged',124677,21980603],['main',19635,15900147],['pr47',21794,10875232],['posted_base',96632,10761062],['legacy_pr47',8154,18735351]]);
});
test('reject pair reports with changed role confirmation, decode, registration, file metadata, pin or replay label', () => {
  for (const change of [r=>r.role_assignment='unconfirmed',r=>r.decoded='linear HDR',r=>r.registration='refitted',
    r=>r.files.red.bytes=0,r=>r.format_note='lossless',r=>r.files.normal.sha256=r.files.red.sha256,
    r=>r.legacy_comparator_red_code=r.red_code,r=>r.prior_replay='matched previous image-only and old-target totals']) {
    const r=JSON.parse(measuredPair); change(r); assert.throws(()=>audit(r));
  }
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
