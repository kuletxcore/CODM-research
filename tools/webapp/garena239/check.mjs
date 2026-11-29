// Optional offline integration tests, run with the same pinned local companion as build.mjs.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { paint, score, BASE, RED, MAX_PIXELS } from './score.mjs';
const [path, mainPath] = process.argv.slice(2);
assert.ok(path && mainPath, 'give verified PR #47 and main codm.ts paths');
assert.equal(createHash('sha256').update(readFileSync(path)).digest('hex'), '775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6');
assert.equal(createHash('sha256').update(readFileSync(mainPath)).digest('hex'), '62d31470da847c6e642841797dc855c84d0cf11b5a6e000c3dbad844757f56fa');
const lab = { preview: await import(pathToFileURL(resolve(path))), main: await import(pathToFileURL(resolve(mainPath))) };
const f = BASE.split('_'), t = RED.split('_');
assert.deepEqual(f.flatMap((v,i) => v === t[i] ? [] : [[i,+v,+t[i]]]), [[3,300,150],[5,1500,1100],[11,0,9],[15,0,996]]);
const probe = Uint8ClampedArray.from([[0,0,0],[55,55,55],[96,115,134],[160,145,130],[192,192,192],[225,225,225],[238,238,238],[255,255,255]].flatMap(c=>[...c,255]));
const painted = paint(lab, probe);
// Expected triples independently computed with calibrate_footage.predict(..., posted red, posted base).
const expected = [[4,4,4],[55,54,54],[57,42,52],[80,4,4],[111,4,4],[163,6,6],[238,238,238],[255,255,255]];
assert.deepEqual([...painted.knownSource], expected.flatMap(c=>[...c,255]));
assert.deepEqual([...painted.stock.slice(8,11)], [59,46,56]);
assert.deepEqual([...painted.publicMain.slice(8,11)], [45,1,2]);
assert.deepEqual([...probe.slice(8,11)], [96,115,134]); // input not overwritten

const w = 113, h = 91, a = new Uint8ClampedArray(w*h*4);
let seed = 239;
for (let i=0; i<a.length; i+=4) {
  seed = (Math.imul(seed,1664525) + 1013904223) >>> 0;
  const v = seed >>> 24; a.set([v,v,Math.min(v+10,255),255],i);
}
function shift(p, dx, dy) {
  const out = new Uint8ClampedArray(p.length);
  for (let y=0;y<h;y++) for (let x=0;x<w;x++) {
    const i=4*(y*w+x), j=4*(((y+dy+h)%h)*w+(x+dx+w)%w); out.set(p.subarray(i,i+4),j);
  }
  return out;
}
const target = paint(lab,a).knownSource;
const frames={A0:shift(a,3,-2),A1:a,B:shift(target,-4,3),A2:shift(a,-2,-1)};
const r=score(lab,frames,w,h,true);
assert.deepEqual(Object.values(r.shifts).map(({dx,dy})=>[dx,dy]), [[3,-2],[0,0],[-4,3],[-2,-1]]);
assert.deepEqual(r.overlap_in_crop_xyxy,[4,2,w-3,h-3]);
assert.equal(r.pixels,(w-7)*(h-5));
for (const key of ['A1_minus_A0','A2_minus_A1','known_source_minus_B']) assert.equal(r.statistics[key].all.exact_rgb,r.pixels);
assert.equal(r.ceiling_A1_to_B.exact_upper_count,r.pixels);
for (const m of Object.values(r.statistics)) {
  assert.equal(m.interior.n+m.endpoints.n,r.pixels);
  assert.equal(m.Ylt85.n+m.Y85to169.n+m.Yge170.n,r.pixels);
  assert.ok(m.brightInterior.n < m.Yge170.n);
}

// An edge remains at the same coordinate even if contrast reverses completely.
const inverse=a.map((v,i)=>i%4===3 ? v : 255-v);
const flipped=score(lab,{...frames,B:shift(inverse,5,2)},w,h,true);
assert.deepEqual([flipped.shifts.B.dx,flipped.shifts.B.dy],[5,2]);

// Flat crops must not report convincing registration; one byte mismatch is a triplet miss.
const flat=a.slice(); for (let i=0;i<flat.length;i+=4) flat.set([74,112,59,255],i);
const on=paint(lab,flat).knownSource; on[1]++;
const z=score(lab,{A0:flat,A1:flat,B:on,A2:flat},w,h,true);
assert.match(z.shifts.B.warning,/No gradient/);
assert.equal(z.ceiling_A1_to_B.exact_upper_count,w*h-1);
assert.equal(z.statistics.known_source_minus_B.all.exact_rgb,w*h-1);
assert.equal(z.statistics.known_source_minus_B.all.mae,1/(3*w*h));
assert.deepEqual(z.statistics.known_source_minus_B.brightInterior,{n:0});
// With exactly 5% of pixels at error 20, linearly interpolated p95 is 1 (not 0 or 20).
const p=new Uint8ClampedArray(60*50*4).fill(100); for(let i=3;i<p.length;i+=4)p[i]=255;
const q=p.slice(); for (let i=0;i<150;i++)q[4*i]+=20;
const s=score(lab,{A0:p,A1:q,B:q,A2:p},60,50,false).statistics;
assert.deepEqual(s.A1_minus_A0.all.p95_abs_rgb,[1,0,0]); assert.deepEqual(s.A1_minus_A0.all.signed_rgb,[1,0,0]);
assert.deepEqual(s.A2_minus_A1.all.signed_rgb,[-1,0,0]);
assert.throws(()=>score(lab,frames,MAX_PIXELS,48),/Invalid crop/);
assert.throws(()=>score(lab,{...frames,A1:probe},w,h),/equally sized/);
const translucent=a.slice();translucent[3]=99;assert.throws(()=>score(lab,{...frames,B:translucent},w,h),/opaque/);
console.log('OK: owner codes, independent reference vectors, real painter, alignment/common support, endpoint bands, ceiling, signed controls, p95, rejection checks.');
