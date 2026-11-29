// No owner pixel data required. Usage: node --experimental-strip-types .../check-pair.mjs pr47.ts main.ts
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { BASE2, RED2, PRIOR, scorePair, postedBaseReference, replayStatus } from './fixed-pair.mjs';
import { BASE, RED } from './score.mjs';
import { audit } from '../audit-garena-report.mjs';
const hash=b=>createHash('sha256').update(b).digest('hex');
async function pinned(path,digest) {
  assert.equal(hash(readFileSync(path)),digest); return import(pathToFileURL(resolve(path)));
}
const labs={preview:await pinned(process.argv[2],'775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6'),
  main:await pinned(process.argv[3],'62d31470da847c6e642841797dc855c84d0cf11b5a6e000c3dbad844757f56fa')};
const source=BASE2.split('_'), target=RED2.split('_');
assert.deepEqual(source.flatMap((s,i)=>s===target[i]?[]:[[i,+s,+target[i]]]),[[7,23,24],[15,0,1000]]);
assert.notEqual(BASE,BASE2); assert.notEqual(RED,RED2);
const rgba=arr=>Uint8ClampedArray.from(arr.flatMap(ch=>[...ch,255]));
const input=rgba([[0,0,0],[55,55,55],[96,115,134],[160,145,130],[192,192,192],[225,225,225],[235,235,235],[238,238,238],[255,255,255]]);
// Nine RGB triplets (including the floor and bright shoulder) from Python calibrate_footage.predict.
const observed=rgba([[4,4,4],[55,55,55],[82,91,109],[120,81,70],[110,4,4],[162,4,4],[219,202,202],[234,231,231],[255,255,255]]);
assert.deepEqual(postedBaseReference(input),observed);
const d=scorePair(labs,input,observed,9,1);
assert.deepEqual([d.base_code,d.red_code,d.legacy_comparator_red_code],[BASE2,RED2,RED]);
assert.equal(d.schema,'garena-239/pair-v2'); assert.equal(d.independent_repeat_controls,0);
assert.deepEqual(Object.keys(d.statistics),['unchanged','main','pr47','posted_base','legacy_pr47']);
assert.deepEqual(Object.values(d.statistics).map(s=>[s.all.exact_rgb,s.all.abs_sum]),[[2,1302],[0,1766],[4,38],[9,0],[2,410]]);
for (const row of Object.values(d.statistics)) {
  for (const k of ['n','exact_rgb','abs_sum']) {
    assert.equal(row.all[k],row.Ylt85[k]+row.Y85to169[k]+row.Yge170[k]);
    assert.equal(row.all[k],row.endpoints[k]+row.interior[k]);
  }
}
const invalid=input.slice(); invalid[3]=127; assert.throws(()=>scorePair(labs,input,invalid,9,1),/Opaque/);
assert.throws(()=>scorePair(labs,input,observed,8,1),/equally sized/);
const codes=target.slice(); codes[7]=source[7];
const grey=rgba(Array.from({length:256},(_,v)=>[v,v,v])), actual=postedBaseReference(grey), one=postedBaseReference(grey,BASE2,codes.join('_'));
let diff=0,max=0; for(let i=0;i<grey.length;i+=4) {
  const delta=Math.max(...[0,1,2].map(c=>Math.abs(actual[i+c]-one[i+c])));diff+=Number(!!delta);max=Math.max(max,delta);
} assert.deepEqual([diff,max],[8,1]); // 256 synthetic greys, NOT an image-wide bound

const bytes=readFileSync(new URL('../../../evidence/measurements/garena-239-fixed-images-v1-as-run.json',import.meta.url));
assert.equal(hash(bytes),'06c5980e243a3f51e8095b724bc49d2fabdc8dec68b7fba461d43e1c8471bac2');
const r=JSON.parse(bytes), a=audit(r);
assert.equal(a.pr47_tail_green_blue,null); // zero drift with the same file is not a noise/control measurement
assert.deepEqual([r.files.A0.sha256,r.files.A1.sha256,r.files.B.sha256,r.files.A2.sha256],[PRIOR.normal,PRIOR.normal,PRIOR.red,PRIOR.normal]);
assert.deepEqual(r.crop_xywh,PRIOR.crop);
const check={files:{normal:r.files.A1,red:r.files.B},width:r.width,height:r.height,crop_xywh:r.crop_xywh,
  statistics:{unchanged:r.statistics.A1_minus_B_unchanged,legacy_pr47:r.statistics.pr47_minus_B},ceiling_normal_to_red:r.ceiling_A1_to_B};
assert.match(replayStatus(check),/^matched/); check.statistics.unchanged.all.abs_sum--; assert.match(replayStatus(check),/totals differ/);
assert.match(replayStatus({...check,files:{normal:r.files.B,red:r.files.A1}}),/different files or role/);
console.log('OK: second-report provenance, two actual exports, stock pins, Python reference, exact and band totals, replay fingerprint and absent independent controls.');
