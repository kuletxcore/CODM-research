// Optional end-to-end check. Uses only invented RGB values; never looks for owner photos.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { ROLES, TIMES } from './score.mjs';

const [toolDir, chrome] = process.argv.slice(2);
assert.ok(toolDir, 'Supply the npm prefix containing puppeteer-core, then optionally a local Chrome executable');
const require = createRequire(resolve(toolDir, 'package.json'));
const puppeteer = require('puppeteer-core');
const packaged = !chrome && require('@sparticuz/chromium');
const browser = await puppeteer.launch(chrome ? { executablePath: resolve(chrome), headless: true } :
  { executablePath: await packaged.executablePath(), args: packaged.args, headless: true });
const workspace = fileURLToPath(new URL('../../../workspace/', import.meta.url));
const tmp = mkdtempSync(join(workspace,'garena239-test-'));
try {
  const page = await browser.newPage(), requests = [], errors = [];
  page.on('request', r => { if (/^https?:/.test(r.url())) requests.push(r.url()); });
  page.on('pageerror', e => errors.push(e.message));
  await page.setViewport({width:390,height:800,isMobile:true,hasTouch:true,deviceScaleFactor:1});
  await page.setOfflineMode(true);
  // Expected B bytes from the Python reference, NOT a call to the JS painter under test.
  const src = [[0,0,0],[55,55,55],[96,115,134],[160,145,130],[192,192,192],[225,225,225],[238,238,238],[255,255,255]];
  const dst = [[4,4,4],[55,54,54],[57,42,52],[80,4,4],[111,4,4],[163,6,6],[238,238,238],[255,255,255]];
  const W=1217, H=279, pattern=Buffer.alloc(W*H), shifts=[[3,-2],[0,0],[-4,3],[-2,-1]];
  let seed=239;
  for (let i=0;i<pattern.length;i++) { seed=(Math.imul(seed,1664525)+1013904223)>>>0; pattern[i]=seed>>>29; }
  const files = {};
  for (const [k,role] of ROLES.entries()) {
    const [png,jpg] = await page.evaluate(({W,H,bytes,palette,dx,dy}) => {
      const pattern=atob(bytes), c=document.createElement('canvas'); c.width=W; c.height=H;
      const g=c.getContext('2d'), img=g.createImageData(W,H);
      for (let y=0;y<H;y++) for(let x=0;x<W;x++) {
        const j=((y-dy+H)%H)*W+(x-dx+W)%W, i=4*(y*W+x);
        img.data.set(palette[pattern.charCodeAt(j)],i); img.data[i+3]=255;
      }
      g.putImageData(img,0,0);
      return [c.toDataURL('image/png').split(',')[1],c.toDataURL('image/jpeg',.88).split(',')[1]];
    }, {W,H,bytes:pattern.toString('base64'),palette:role==='B'?dst:src,dx:shifts[k][0],dy:shifts[k][1]});
    files[role]=join(tmp,`synthetic-${TIMES[k]}.png`); writeFileSync(files[role],Buffer.from(png,'base64'));
    if (role==='B') { files.lossy=join(tmp,'lossy-with-png-extension.png'); writeFileSync(files.lossy,Buffer.from(jpg,'base64')); }
  }
  await page.goto(pathToFileURL(join(workspace,'Garena-239-offline.html')).href);
  await (await page.$('#batch')).uploadFile(files.B,files.A2,files.A0,files.A1);
  await page.waitForFunction(()=>!document.querySelector('#preview').hidden);
  const canvas=await page.$('#preview'); assert.equal(await canvas.evaluate(c=>c.width),1000); // intentionally NOT W
  await canvas.evaluate(c=>c.scrollIntoView({block:'center'}));
  const bb=await canvas.boundingBox(), mouse=page.mouse;
  await mouse.move(bb.x+.1*bb.width,bb.y+.1*bb.height); await mouse.down();
  await mouse.move(bb.x+.6*bb.width,bb.y+.75*bb.height); await mouse.up();
  assert.ok(Math.abs(await page.$eval('#w',v=>v.valueAsNumber)-.5*W)<8);
  assert.equal(await page.$eval('#run',b=>b.disabled),false);
  const box=[846,38,243,173], [x0,y0,w,h]=box;
  await page.evaluate(values=>['x','y','w','h'].forEach((id,i)=>{
    const el=document.getElementById(id); el.value=values[i]; el.dispatchEvent(new Event('input'));
  }),box);
  async function run() {
    await page.click('#run');
    await page.waitForFunction(()=>!document.querySelector('#result').hidden || document.querySelector('#status').textContent.startsWith('Could not score'));
    return JSON.parse(await page.$eval('#json',t=>t.value));
  }
  const r=await run(), n=(w-7)*(h-5);
  assert.deepEqual([r.width,r.height,...r.crop_xywh],[W,H,...box]);
  assert.deepEqual(Object.values(r.shifts).map(s=>[s.dx,s.dy]),shifts);
  assert.deepEqual(r.overlap_in_crop_xyxy,[4,2,w-3,h-3]);
  assert.equal(r.pixels,n); assert.equal(r.ceiling_A1_to_B.exact_upper_count,n);
  assert.equal(r.ceiling_A1_to_B.distinct_source_rgb,8);
  for(const k of ['A1_minus_A0','A2_minus_A1','known_source_minus_B']) assert.equal(r.statistics[k].all.exact_rgb,n);
  for(const k of ['A1_minus_B_unchanged','main_minus_B','pr47_minus_B']) assert.ok(r.statistics[k].all.abs_sum>0);
  let endpoints=0, brightInterior=0;
  for(let y=2;y<h-3;y++) for(let x=4;x<w-3;x++) {
    const value=pattern[(y0+y)*W+x0+x]; // independent expected masks in the original image, NOT a thumbnail
    if(value===0 || value===7) endpoints++; else if(value>=4) brightInterior++;
  }
  assert.equal(r.statistics.known_source_minus_B.endpoints.n,endpoints);
  assert.equal(r.statistics.known_source_minus_B.brightInterior.n,brightInterior);
  assert.match(r.format_note,/not verified/); assert.ok(!JSON.stringify(r).includes('synthetic-'));
  assert.equal(await page.$$eval('#rows tr',rows=>rows.length),6);
  await (await page.$('#fileB')).uploadFile(files.lossy);
  const lossy=await run(); assert.equal(lossy.files.B.container,'JPEG'); assert.match(lossy.format_note,/JPEG/);
  assert.ok(lossy.statistics.known_source_minus_B.all.abs_sum>0);
  await (await page.$('#batch')).uploadFile(files.A0); // invalid replacement must clear the old score
  await page.waitForFunction(()=>document.querySelector('#run').disabled && document.querySelector('#json').value==='');
  assert.equal(await page.$eval('#result',s=>s.hidden),true);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  assert.deepEqual(errors,[]); assert.deepEqual(requests,[]);
  console.log(`OK: local HTML, shuffled roles, mobile-width drag, 1:1 crop, shifts, 6 rows, ${n} shared pixels, PNG vs JPEG bytes, no stale report, no HTTP requests.`);
} finally {
  await browser.close(); rmSync(tmp,{recursive:true,force:true});
}
