import { decode, applyGrade } from 'filterlab47';
import { decode as mainDecode, applyGrade as mainApply } from 'filterlabMain';
import { BASE2, RED2, PRIOR, LABELS, scorePair, replayStatus } from './fixed-pair.mjs';

const $=id=>document.getElementById(id), labs={preview:{decode,applyGrade},main:{decode:mainDecode,applyGrade:mainApply}};
const status=s=>{ $('status').textContent=s; }, context=c=>c.getContext('2d',{colorSpace:'srgb',willReadFrequently:true});
let pair=[], version=0;
$('baseCode').textContent=BASE2; $('redCode').textContent=RED2;
function clearResult(){ $('result').hidden=true; $('json').value=''; }
async function readImage(file) {
  if (!file.size || file.size>32*1024*1024) throw Error('Choose original images under 32 MiB each.');
  const sig=new Uint8Array(await file.slice(0,32).arrayBuffer());
  const png=[137,80,78,71,13,10,26,10].every((v,i)=>v===sig[i]);
  if (png ? (sig[24]!==8 || ![2,6].includes(sig[25])) : !(sig[0]===255 && sig[1]===216 && sig[2]===255))
    throw Error('Expected JPEG or 8-bit RGB/RGBA PNG bytes.');
  if (!globalThis.crypto?.subtle || typeof createImageBitmap!=='function') throw Error('Open the downloaded file in a current browser with local image decoding and SHA-256 support.');
  const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',await file.arrayBuffer()));
  const sha256=Array.from(digest,v=>v.toString(16).padStart(2,'0')).join('');
  const bitmap=await createImageBitmap(file);
  try {
    if (bitmap.width!==PRIOR.width || bitmap.height!==PRIOR.height) throw Error('This replay needs the 2644 × 1208 files. Do not enlarge a thumbnail.');
    const [x,y,w,h]=PRIOR.crop, crop=document.createElement('canvas'); crop.width=w; crop.height=h;
    const g=context(crop); g.drawImage(bitmap,x,y,w,h,0,0,w,h); const bytes=g.getImageData(0,0,w,h).data; crop.width=crop.height=1;
    const thumb=document.createElement('canvas'); thumb.width=350; thumb.height=Math.round(350*bitmap.height/bitmap.width);
    context(thumb).drawImage(bitmap,0,0,thumb.width,thumb.height);
    return {name:file.name,thumb,bytes,meta:{sha256,container:png?'PNG':'JPEG',bytes:file.size}};
  } finally { bitmap.close(); }
}
function showRoles() {
  clearResult();
  for(const [i,[id,title]] of [['normalCard','Normal · base'],['redCard','Midtones red 100']].entries()) {
    const card=$(id), heading=document.createElement('strong'), file=document.createElement('span');
    heading.textContent=title; file.textContent=pair[i].name; card.replaceChildren(heading,pair[i].thumb,file);
  }
  $('origin').textContent=pair[0].meta.sha256===PRIOR.normal && pair[1].meta.sha256===PRIOR.red ?
    'Both hashes and roles match A1 and B in the posted report. Check the previews before confirming.' :
    'Not the earlier file/role assignment. Use Swap if needed. This selection will be scored as shown, not certified as a replay.';
  $('roles').hidden=false; status('Ready. Confirm Normal and Red above.');
}
$('pick').onchange=async()=>{
  const token=++version, files=Array.from($('pick').files); pair=[]; clearResult(); $('roles').hidden=true;
  $('normalCard').replaceChildren(); $('redCard').replaceChildren();
  try {
    if(files.length!==2) throw Error('Choose exactly two pictures: Normal and Midtones red.');
    status('Reading both images locally…'); const a=await readImage(files[0]), b=await readImage(files[1]);
    if(token!==version) return;
    if(a.meta.sha256===b.meta.sha256) throw Error('These are the same file. Select one Normal and one Red image.');
    pair=a.meta.sha256===PRIOR.red && b.meta.sha256===PRIOR.normal ? [b,a] : [a,b]; showRoles();
  } catch(e) { if(token===version) status(e.message); }
};
$('swap').onclick=()=>{ if(pair.length===2){pair.reverse(); showRoles();} };
function display(r) {
  $('rows').replaceChildren();
  for(const [name,row] of Object.entries(r.statistics)) {
    const tr=document.createElement('tr');
    const fmt=v=>v>0&&v<.001?'<0.001':v.toFixed(3);
    for(const text of [LABELS[name],`${row.all.exact_rgb.toLocaleString()} / ${row.all.n.toLocaleString()}`,fmt(row.all.mae),row.brightInterior.n?fmt(row.brightInterior.mae):'No samples']) {
      const cell=document.createElement('td');cell.textContent=text;tr.append(cell);
    } $('rows').append(tr);
  }
  $('caption').textContent=`${r.pixels.toLocaleString()} shared pixels. Best possible lookup using Normal RGB alone: ${r.ceiling_normal_to_red.exact_upper_count.toLocaleString()} exactly.`;
  $('warnings').textContent=`${r.format_note} Replay: ${r.prior_replay}.`;
  $('json').value=JSON.stringify(r); $('result').hidden=false; $('result').scrollIntoView({block:'start'});
}
$('run').onclick=async()=>{
  if(pair.length!==2) return;
  clearResult(); $('run').disabled=$('pick').disabled=$('swap').disabled=true;
  try {
    status('Comparing the corrected settings on original-size pixels…'); await new Promise(done=>setTimeout(done,30));
    const [normal,red]=pair, r=scorePair(labs,normal.bytes,red.bytes,PRIOR.crop[2],PRIOR.crop[3]);
    Object.assign(r,{width:PRIOR.width,height:PRIOR.height,crop_xywh:[...PRIOR.crop],registration:'fixed dx=dy=0; no new shift fit',
      decoded:'browser canvas sRGB RGBA8',files:{normal:normal.meta,red:red.meta},role_assignment:'user confirmed previews',
      format_note:pair.some(f=>f.meta.container==='JPEG')?'Decoded JPEG input; not lossless evidence.':'PNG containers; native lossless capture not verified.'});
    r.prior_replay=replayStatus(r); display(r); status('Done. Only the numeric report is needed on #239.');
  } catch(e) { status('Could not score: '+e.message); }
  finally { $('run').disabled=$('pick').disabled=$('swap').disabled=false; }
};
$('copy').onclick=async()=>{
  try { await navigator.clipboard.writeText($('json').value); status('Numeric report copied.'); }
  catch { $('json').focus(); $('json').select(); status('Report selected. Use Copy on this device.'); }
};
$('save').onclick=()=>{
  const url=URL.createObjectURL(new Blob([$('json').value+'\n'],{type:'application/json'}));
  const a=document.createElement('a'); a.href=url; a.download='garena-239-corrected-pair.json'; a.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
};
