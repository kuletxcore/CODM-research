// T-108. No image input: exhaustive RGB8 output-distance bounds for the pinned stock CPU painter.
// node --experimental-strip-types tools/webapp/pr47-range-tint-bound.mjs /path/to/pr47/codm.ts [pair-v2.json]
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { MAX_PIXELS, PIN, RED, y709 } from './garena239/score.mjs';
import { RED2 } from './garena239/fixed-pair.mjs';
import { audit } from './audit-garena-report.mjs';

export const bands = ['Ylt85', 'Y85to169', 'Yge170'];
export const probeReport = new URL('../../evidence/measurements/garena-239-actual-pair-v2.json', import.meta.url);
const sourceSha = '775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6';

export function crossTargets() {
  const c = RED2.split('_'), l = RED.split('_');
  assert.deepEqual(c.flatMap((v,i) => v === l[i] ? [] : [i]), [3,5,11,15]);
  const fromLegacy = fields => c.map((v,i) => fields.includes(i) ? l[i] : v).join('_');
  return { C:RED2, T:fromLegacy([11,15]), R:fromLegacy([3,5]), L:RED };
}

// Count each (R,G,B) exactly once, in 256 red planes. Keep maxima by the scorer's actual
// *input* brightness bins; the cube is not a sample of the owner's colour distribution.
export function sweep(lab) {
  const codes = crossTargets();
  const settings = ['C','T','R','L'].map(k => {
    const v = lab.decode(codes[k]); assert.ok(v, `stock decoder rejected target ${k}`); return v;
  });
  const input = new Uint8ClampedArray(256*256*4);
  const outputs = settings.map(() => new Uint8ClampedArray(input.length));
  const [C,T,R,L] = outputs;
  const ext = () => ({ max_l1:-1, input_rgb:null });
  const bins = bands.map(() => ({ inputs:0, CT:ext(), RL:ext(), CL:ext() }));
  const observe = (ext, a, b, i, r, g, blue) => {
    const l1 = Math.abs(a[i]-b[i]) + Math.abs(a[i+1]-b[i+1]) + Math.abs(a[i+2]-b[i+2]);
    if (l1 > ext.max_l1) { ext.max_l1=l1; ext.input_rgb=[r,g,blue]; }
  };
  for (let j=0;j<65536;j++) { input[4*j+1]=j>>>8; input[4*j+2]=j&255; input[4*j+3]=255; }
  for (let r=0;r<256;r++) {
    for (let i=0;i<input.length;i+=4) input[i]=r;
    outputs.forEach((out,k) => { out.set(input); lab.applyGrade(out,settings[k]); });
    for (let i=0;i<input.length;i+=4) {
      const y=y709(input,i), bin=bins[y<85?0:y<170?1:2], g=input[i+1], b=input[i+2];
      bin.inputs++;
      observe(bin.CT,C,T,i,r,g,b); // tint change, corrected Range held fixed
      observe(bin.RL,R,L,i,r,g,b); // tint change, previous Range held fixed
      observe(bin.CL,C,L,i,r,g,b); // total change, also bounds per-pixel loss improvement
    }
  }
  assert.equal(bins.reduce((n,b)=>n+b.inputs,0),256**3);
  return Object.fromEntries(bands.map((name,i)=>[name,bins[i]]));
}

// e_P = ||P - observed||_1 on one pixel; |e_P-e_Q| <= ||P-Q||_1. All arithmetic
// up to the final division is in integer byte levels, not rounded MAEs or signed RGB means.
export function bandBounds(n, sumC, sumL, {CT,RL,CL}) {
  assert.ok(Number.isSafeInteger(n) && n > 0 && n <= MAX_PIXELS);
  assert.ok([sumC,sumL].every(s => Number.isSafeInteger(s) && s >= 0 && s <= 765*n));
  for (const x of [CT,RL,CL]) assert.ok(Number.isInteger(x.max_l1) && x.max_l1>=0 && x.max_l1<=765);
  const gap=sumL-sumC; // positive means the corrected target fits better
  assert.ok(Math.abs(gap)<=n*CL.max_l1,'reported gap exceeds maximum possible for this painter and band');
  const interval=max=>[(gap-n*max)/(3*n),(gap+n*max)/(3*n)];
  const count=g=>g>0 ? Math.ceil(g/CL.max_l1) : 0;
  return { n, abs_sum_previous_minus_corrected:gap, observed_mae_previous_minus_corrected:gap/(3*n),
    // Previous Range loss minus corrected Range loss, with tints held fixed:
    // S_R-S_C = gap+(S_R-S_L); S_L-S_T = gap+(S_C-S_T).
    range_mae_previous_minus_corrected:{corrected_tints:interval(RL.max_l1), previous_tints:interval(CT.max_l1)},
    pixels_strictly_closer_at_least:{corrected:count(gap),previous:count(-gap)} };
}

export async function analyze(source, report) {
  assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'),sourceSha,'wrong codm.ts');
  const verified=audit(report); assert.equal(verified.schema,'garena-239/pair-v2');
  const bins=sweep(await import(pathToFileURL(resolve(source))));
  const bounds={};
  for (const band of bands) {
    const c=report.statistics.pr47[band], l=report.statistics.legacy_pr47[band];
    bounds[band]=c.n ? bandBounds(c.n,c.abs_sum,l.abs_sum,bins[band]) : {n:0};
  }
  return {preview_pin:PIN, stock_cpu_sha256:sourceSha, codes:crossTargets(), rgb8_extrema:bins,
    normal_sha256:report.files.normal.sha256, red_sha256:report.files.red.sha256,
    crop_xywh:report.crop_xywh, on_report_bounds:bounds};
}

if (process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  const [source, path=probeReport]=process.argv.slice(2);
  assert.ok(source,'give the local pinned #47 codm.ts');
  console.log(JSON.stringify(await analyze(source,JSON.parse(readFileSync(path,'utf8'))),null,2));
}
