// The second #239 upload is a pair, not an A-A-B-A run. No fabricated controls.
import { PIN, MAIN_PIN, RED as LEGACY_RED, MAX_PIXELS, accumulator, add, ceiling,
  endpoint, finish, regions, rgb, y709 } from './score.mjs';
import { acesChannel, decode, encode, gradeLinear, inverseAces, parseCode, uniformsFromCode } from '../grade.mjs';

export const BASE2 = '0_1_50_300_1000_1500_0_23_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000';
export const RED2  = '0_1_50_300_1000_1500_0_24_0_1000_0_0_0_1000_0_1000_0_1000_0_0_0_1000';
// Issued v1 report in comment 7258276967; role assignment is confirmed in the UI, not inferred from a clock.
export const PRIOR = Object.freeze({ width:2644, height:1208, crop:Object.freeze([398,332,1282,386]),
  normal:'a3ac6d4681f92315049367703fc0a6dcd140486a9282d62aa3690ce13dd009a0',
  red:'b5508b51aef1faf7e89e492438bbfbccf2d8222ecdd8be12f61968300ba31f3e',
  unchangedExact:98375, unchangedSum:22625098, distinct:25347, ceiling:139408,
  legacy47Exact:4400, legacy47Sum:20582473 });
export const LABELS = Object.freeze({ unchanged:'Normal unchanged', main:'Main · corrected red',
  pr47:'Draft #47 · corrected red', posted_base:'Posted base · reference model', legacy_pr47:'Draft #47 · previous red (control)' });

function render(lab, input, code) {
  const settings = lab.decode(code);
  if (!settings) throw Error('Pinned painter rejected an export; no substitute render');
  const out = input.slice(); lab.applyGrade(out,settings); return out;
}

// Independent float32 research reference, not another stock web painter. Cached per RGB;
// the registered source has constant positive gain and S=1. Exposure=1 is an assumption.
export function postedBaseReference(input, baseCode=BASE2, redCode=RED2) {
  const a=uniformsFromCode(parseCode(baseCode)), b=uniformsFromCode(parseCode(redCode));
  if (a.key0[3]!==1 || !a.key0.slice(0,3).every(x=>x>0) || [...a.key1,...a.key2].some(x=>x!==0))
    throw Error('Cannot undo this source as a constant RGB gain');
  const linear=Float32Array.from({length:256},(_,v)=>inverseAces(decode([v/255])[0]));
  const seen=new Map(), out=input.slice();
  for(let i=0;i<out.length;i+=4) {
    const key=rgb(input,i); let val=seen.get(key);
    if (val===undefined) {
      const scene=a.key0.slice(0,3).map((g,c)=>Math.fround(linear[input[i+c]]/g));
      const triplet=encode(gradeLinear(scene,b,1).map(acesChannel)).map(x=>Math.min(255,Math.max(0,Math.round(255*x))));
      val=(triplet[0]<<16)|(triplet[1]<<8)|triplet[2]; seen.set(key,val);
    }
    out[i]=val>>>16; out[i+1]=(val>>>8)&255; out[i+2]=val&255;
  }
  return out;
}

export function scorePair(labs, normal, red, w, h) {
  const n=w*h;
  if (![w,h].every(v=>Number.isInteger(v)&&v>0) || n>MAX_PIXELS || ![normal,red].every(p=>
    p instanceof Uint8ClampedArray && p.length===4*n)) throw Error('Expected two equally sized RGBA8 crops');
  for(let i=3;i<normal.length;i+=4) if(normal[i]!==255 || red[i]!==255) throw Error('Opaque crops required');
  const methods={unchanged:normal,main:render(labs.main,normal,RED2),pr47:render(labs.preview,normal,RED2),
    posted_base:postedBaseReference(normal),legacy_pr47:render(labs.preview,normal,LEGACY_RED)};
  const predictions=Object.entries(methods).map(([key,bytes])=>({key,bytes,rows:regions.map(accumulator)}));
  const pairs=new Float64Array(n); let aEnds=0,bEnds=0;
  for(let k=0;k<n;k++) {
    const i=4*k, l=y709(normal,i), band=l<85?1:l<170?2:3;
    const ae=endpoint(normal,i), be=endpoint(red,i), ep=ae||be;
    aEnds+=Number(ae); bEnds+=Number(be); pairs[k]=rgb(normal,i)*0x1000000+rgb(red,i);
    for(const {bytes,rows} of predictions) {
      const r=bytes[i]-red[i], g=bytes[i+1]-red[i+1], b=bytes[i+2]-red[i+2];
      add(rows[0],r,g,b); add(rows[band],r,g,b); add(rows[ep?4:5],r,g,b);
      if(band===3&&!ep) add(rows[6],r,g,b);
    }
  }
  return {schema:'garena-239/pair-v2',base_code:BASE2,red_code:RED2,legacy_comparator_red_code:LEGACY_RED,
    main_pin:MAIN_PIN,preview_pin:PIN,independent_repeat_controls:0,pixels:n,
    endpoint_pixels:{normal:aEnds,red:bEnds},ceiling_normal_to_red:ceiling(pairs),
    statistics:Object.fromEntries(predictions.map(({key,rows})=>[key,Object.fromEntries(regions.map((region,i)=>[region,finish(rows[i])]))]))};
}

// Only compare v1 and v2 totals when they refer to the original files, direction and support.
export function replayStatus(r) {
  if (r.files.normal.sha256!==PRIOR.normal || r.files.red.sha256!==PRIOR.red) return 'different files or role assignment';
  if (r.width!==PRIOR.width || r.height!==PRIOR.height || !PRIOR.crop.every((v,i)=>r.crop_xywh[i]===v)) return 'different crop';
  const a=r.statistics.unchanged.all, b=r.statistics.legacy_pr47.all, c=r.ceiling_normal_to_red;
  return a.exact_rgb===PRIOR.unchangedExact && a.abs_sum===PRIOR.unchangedSum && c.distinct_source_rgb===PRIOR.distinct &&
    c.exact_upper_count===PRIOR.ceiling && b.exact_rgb===PRIOR.legacy47Exact && b.abs_sum===PRIOR.legacy47Sum ?
    'matched previous image-only and old-target totals' : 'same files; decoded or old-target totals differ';
}
