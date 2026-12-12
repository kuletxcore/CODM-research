import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import test from 'node:test';
import { analyze, bandBounds, bands, crossTargets, probeReport } from './pr47-range-tint-bound.mjs';
import { y709 } from './garena239/score.mjs';

test('crossed codes change just Range (3,5) or tints (11,15), never the base or Simple', () => {
  const {C,T,R,L}=crossTargets();
  const diff=(a,b)=>a.split('_').flatMap((v,i)=>v!==b.split('_')[i] ? [i] : []);
  for (const [a,b] of [[C,T],[R,L]]) assert.deepEqual(diff(a,b),[11,15]);
  for (const [a,b] of [[C,R],[T,L]]) assert.deepEqual(diff(a,b),[3,5]);
});

test('range-only lower bounds use the opposite fixed-Range distance; count bound allows ties and losses', () => {
  // Three pixels, one varying channel; improvements for L vs C are +8, -2, 0.
  const target=[0,4,2], C=[8,4,3], T=[5,3,3], R=[0,5,2], L=[0,6,3];
  const dist=(a,b)=>a.map((v,i)=>Math.abs(v-b[i]));
  const loss=a=>dist(a,target).reduce((x,y)=>x+y,0), n=C.length;
  const max=(a,b)=>({max_l1:Math.max(...dist(a,b))});
  const maxima={CT:max(C,T),RL:max(R,L),CL:max(C,L)};
  const v=bandBounds(n,loss(C),loss(L),maxima);
  assert.equal(v.abs_sum_previous_minus_corrected,-6);
  const expected=v.range_mae_previous_minus_corrected;
  assert.deepEqual(expected.corrected_tints,[-9/9,-3/9]);
  assert.deepEqual(expected.previous_tints,[-15/9,3/9]);
  for (const [gain,[lo,hi]] of [[loss(R)-loss(C),expected.corrected_tints],[loss(L)-loss(T),expected.previous_tints]]) {
    assert.ok(lo<=gain/(3*n) && gain/(3*n)<=hi);
  }
  assert.deepEqual(v.pixels_strictly_closer_at_least,{corrected:0,previous:1});
  assert.deepEqual(bandBounds(n,loss(L),loss(C),maxima).pixels_strictly_closer_at_least,{corrected:1,previous:0});
  const zero={max_l1:0};
  assert.deepEqual(bandBounds(1,3,3,{CT:zero,RL:zero,CL:zero}).pixels_strictly_closer_at_least,{corrected:0,previous:0});
  assert.throws(()=>bandBounds(n,25,0,maxima),/exceeds maximum/);
});

const source=process.env.GARENA_PR47_CPU;
test('stock #47 over the complete RGB8 cube, with single-pixel witnesses and measured-report bounds',
  {skip:source ? false : 'set GARENA_PR47_CPU to the pinned codm.ts for the exhaustive check'}, async () => {
    const res=await analyze(source,JSON.parse(readFileSync(probeReport,'utf8')));
    const lab=await import(pathToFileURL(resolve(source)));
    const render=(name,rgb)=>{
      const out=Uint8ClampedArray.from([...rgb,255]); lab.applyGrade(out,lab.decode(res.codes[name])); return out;
    };
    assert.deepEqual(bands.map(b=>res.rgb8_extrema[b].inputs),[4495284,7786640,4495292]);
    assert.deepEqual(bands.map(b=>['CT','RL','CL'].map(k=>res.rgb8_extrema[b][k].max_l1)),[[15,15,294],[15,15,301],[16,16,249]]);
    for (const [i,b] of bands.entries()) for (const pair of ['CT','RL','CL']) {
      const {input_rgb:rgb,max_l1}=res.rgb8_extrema[b][pair], y=y709(rgb,0);
      assert.equal(y<85?0:y<170?1:2,i);
      const a=render(pair[0],rgb), z=render(pair[1],rgb);
      assert.equal([0,1,2].reduce((s,k)=>s+Math.abs(a[k]-z[k]),0),max_l1);
    }
    const mid=res.on_report_bounds.Y85to169;
    assert.deepEqual([mid.n,mid.abs_sum_previous_minus_corrected,mid.pixels_strictly_closer_at_least],
      [69029,6382622,{corrected:21205,previous:0}]);
    for (const v of Object.values(mid.range_mae_previous_minus_corrected)) assert.deepEqual(v,[5347187/(3*69029),7418057/(3*69029)]);
    // Historical aggregates from the superseded 23:50 submission, NOT the intended 00:08 pair.
    const previous=bandBounds(133356,16075268,2094557,res.rgb8_extrema.Y85to169);
    assert.deepEqual(previous.pixels_strictly_closer_at_least,{corrected:0,previous:46448});
    for (const v of Object.values(previous.range_mae_previous_minus_corrected)) assert.equal(v[1],-11980371/(3*133356));
  });
