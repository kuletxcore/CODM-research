// Exercise the delivered file:// page without any screenshot from the issue.
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { PRIOR, BASE2, RED2 } from './fixed-pair.mjs';
import { audit } from '../audit-garena-report.mjs';
const [prefix,chrome]=process.argv.slice(2), require=createRequire(resolve(prefix,'package.json'));
const pp=require('puppeteer-core'), packaged=!chrome&&require('@sparticuz/chromium');
const browser=await pp.launch(chrome?{executablePath:resolve(chrome),headless:true}:
  {executablePath:await packaged.executablePath(),args:packaged.args,headless:true});
const workspace=fileURLToPath(new URL('../../../workspace/',import.meta.url)), tmp=mkdtempSync(join(workspace,'pair-test-'));
try {
  const page=await browser.newPage(), requests=[], errors=[];
  page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());}); page.on('pageerror',e=>errors.push(e.message));
  await page.setViewport({width:390,height:822,deviceScaleFactor:1,isMobile:true,hasTouch:true}); await page.setOfflineMode(true);
  const src=[[0,0,0],[55,55,55],[96,115,134],[160,145,130],[192,192,192],[225,225,225],[235,235,235],[238,238,238],[255,255,255]];
  const dst=[[4,4,4],[55,55,55],[82,91,109],[120,81,70],[110,4,4],[162,4,4],[219,202,202],[234,231,231],[255,255,255]];
  const files=['invented-normal.png','invented-red.png','invented-lossy.png','invented-copy.png'].map(name=>join(tmp,name));
  for (const [role,palette] of [src,dst].entries()) {
    const [png,jpeg]=await page.evaluate(({w,h,palette})=>{
      const c=document.createElement('canvas'); c.width=w; c.height=h; const ctx=c.getContext('2d'),img=ctx.createImageData(w,h);
      for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4; img.data.set(palette[(x+2*y)%9],i); img.data[i+3]=255;}
      ctx.putImageData(img,0,0);return [c.toDataURL().split(',')[1],c.toDataURL('image/jpeg',.88).split(',')[1]];
    },{w:PRIOR.width,h:PRIOR.height,palette});
    writeFileSync(files[role],Buffer.from(png,'base64'));
    if(role)writeFileSync(files[2],Buffer.from(jpeg,'base64'));else writeFileSync(files[3],Buffer.from(png,'base64'));
  }
  await page.goto(pathToFileURL(join(workspace,'Garena-239-corrected-pair.html')).href);
  async function select(...inputs){await(await page.$('#pick')).uploadFile(...inputs);await page.waitForFunction(()=>!document.querySelector('#roles').hidden);}
  async function run(){await page.click('#run');await page.waitForFunction(()=>!document.querySelector('#result').hidden);return JSON.parse(await page.$eval('#json',t=>t.value));}
  await select(files[0],files[1]); const r=await run();
  assert.equal(r.schema,'garena-239/pair-v2');assert.deepEqual([r.base_code,r.red_code],[BASE2,RED2]);
  const [x0,y0,w,h]=PRIOR.crop, n=w*h;let exact=0,bright=0;
  for(let y=y0;y<y0+h;y++)for(let x=x0;x<x0+w;x++){const v=(x+2*y)%9; if(v===1||v===8)exact++;if(v>=4&&v<=7)bright++;}
  assert.equal(r.statistics.unchanged.all.exact_rgb,exact);assert.equal(r.statistics.unchanged.brightInterior.n,bright);
  assert.equal(r.statistics.posted_base.all.exact_rgb,n);assert.equal(r.ceiling_normal_to_red.exact_upper_count,n);assert.equal(r.independent_repeat_controls,0);
  assert.equal(audit(r).n,n); assert.throws(()=>audit({...r,red_code:r.legacy_comparator_red_code}));
  assert.throws(()=>audit({...r,prior_replay:'matched previous image-only and old-target totals'}));
  assert.match(r.prior_replay,/different files/); assert.ok(!JSON.stringify(r).includes('invented-')); assert.equal(await page.$$eval('#rows tr',v=>v.length),5);
  await page.click('#swap');assert.equal(await page.$eval('#json',e=>e.value),''); const reversed=await run();
  assert.equal(reversed.files.red.sha256,r.files.normal.sha256);assert.ok(reversed.statistics.posted_base.all.abs_sum>0);
  await select(files[0],files[2]);const lossy=await run();assert.equal(lossy.files.red.container,'JPEG');assert.match(lossy.format_note,/not lossless/);
  await(await page.$('#pick')).uploadFile(files[0],files[3]);await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('same file'));
  assert.equal(await page.$eval('#json',e=>e.value),''); assert.equal(await page.$eval('#roles',e=>e.hidden),true);
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);assert.deepEqual(requests,[]);assert.deepEqual(errors,[]);
  console.log(`OK: offline mobile-width pair page, ${n} synthetic crop pixels, correct reference, swap, JPEG sniff, duplicate refusal; zero HTTP requests.`);
} finally {await browser.close();rmSync(tmp,{recursive:true,force:true});}
