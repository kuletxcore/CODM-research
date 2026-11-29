import { decode, applyGrade, packedKeys, gradeUniforms, toLight, toDisplay } from 'filterlab47';
import { decode as mainDecode, applyGrade as mainPaint } from 'filterlabMain';
import { BASE, RED, PIN, MAIN_PIN, ROLES, TIMES, MAX_PIXELS, score } from './score.mjs';

// Only functions used by this check enter the bundle, not the app UI or its photo catalog.
const painters = { preview: { decode, applyGrade, packedKeys, gradeUniforms, toLight, toDisplay },
  main: { decode: mainDecode, applyGrade: mainPaint } };
const $ = id => document.getElementById(id), slots = {}, imageFiles = {}, coord = ['x', 'y', 'w', 'h'];
const time = i => TIMES[i].replace(/(..)(..)(..)/, '$1:$2:$3');
const setStatus = s => { $('status').textContent = s; };
const ctx = canvas => canvas.getContext('2d', { colorSpace: 'srgb', willReadFrequently: true });
const thumb = document.createElement('canvas');
let width = 0, height = 0, generation = 0, drag = null, busy = false;
$('baseCode').textContent = BASE; $('redCode').textContent = RED;

function rectangle() {
  const [x, y, w, h] = coord.map(id => $(id).valueAsNumber);
  if (![x,y,w,h].every(Number.isInteger) || x < 0 || y < 0 || w < 48 || h < 48 || w*h > MAX_PIXELS || x+w > width || y+h > height) return null;
  return { x, y, w, h };
}
function sync() {
  $('result').hidden = true; $('json').value = '';
  const ready = ROLES.every(k => imageFiles[k]);
  $('run').disabled = busy || !ready || !rectangle();
  setStatus(!ready ? 'Waiting for all four screenshots.' : !rectangle() ? 'Select a valid scene rectangle on A1.' : 'Ready. No pixels will be uploaded.');
}
function draw() {
  if (!width) return;
  const c = $('preview'), g = ctx(c);
  g.drawImage(thumb, 0, 0);
  const [x,y,w,h] = coord.map(id => $(id).valueAsNumber);
  if (![x,y,w,h].every(Number.isFinite)) return;
  const sx = c.width / width, sy = c.height / height;
  g.strokeStyle = rectangle() ? '#ffed68' : '#ff9b79'; g.lineWidth = 3; g.strokeRect(x*sx,y*sy,w*sx,h*sy);
}
async function format(file) {
  if (!file || file.size > 32*1024*1024) throw Error('Choose a PNG or JPEG under 32 MiB.');
  const s = new Uint8Array(await file.slice(0, 32).arrayBuffer());
  if ([137,80,78,71,13,10,26,10].every((b,i) => s[i] === b)) {
    if (s[24] !== 8 || ![2,6].includes(s[25])) throw Error('Use an 8-bit RGB/RGBA PNG, not a palette, greyscale or high-bit-depth file.');
    return 'PNG';
  }
  if (s[0] === 255 && s[1] === 216 && s[2] === 255) return 'JPEG';
  throw Error('Unrecognized image bytes. Use the original PNG/JPEG; renaming is not a conversion.');
}
async function bitmap(file) {
  await format(file);
  if (typeof createImageBitmap !== 'function') throw Error('Open this HTML file in a browser with local image decoding (e.g. current Chrome).');
  const b = await createImageBitmap(file);
  if (b.width*b.height > 20000000 || b.width > 8192 || b.height > 8192) { b.close(); throw Error('Image exceeds the 20 MP / 8192-pixel limit.'); }
  return b;
}
async function preview() {
  const token = ++generation; width = height = 0;
  coord.forEach(id => { $(id).value = ''; }); $('preview').hidden = true; $('placeholder').hidden = false; sync();
  if (!imageFiles.A1) return;
  const b = await bitmap(imageFiles.A1);
  try {
    if (token !== generation) return;
    width = b.width; height = b.height;
    thumb.width = Math.min(width, 1000); thumb.height = Math.round(height*thumb.width/width);
    ctx(thumb).drawImage(b,0,0,thumb.width,thumb.height);
    const c = $('preview'); c.width = thumb.width; c.height = thumb.height; c.hidden = false; $('placeholder').hidden = true;
    draw(); sync();
  } finally { b.close(); }
}
function assign(k, file) {
  imageFiles[k] = file; slots[k].textContent = file ? file.name : 'No file selected';
}
for (const [i, k] of ROLES.entries()) {
  const label = document.createElement('label'); label.className = 'slot'; label.append(`${k} · ${time(i)} · ${k === 'B' ? 'red' : 'base'}`);
  const input = document.createElement('input'); input.type = 'file'; input.accept = 'image/png,image/jpeg'; input.id = 'file'+k;
  const note = document.createElement('span'); note.textContent = 'No file selected'; slots[k] = note;
  input.onchange = () => { $('batch').value = ''; assign(k,input.files[0]); sync(); if (k === 'A1') preview().catch(e => setStatus(e.message)); };
  label.append(input,note); $('slots').append(label);
}
$('batch').onchange = async () => {
  // A replacement batch must not leave a runnable set or report from the previous selection.
  const selected = Array.from($('batch').files), match = {};
  ROLES.forEach(k => { $('file'+k).value = ''; assign(k,null); });
  await preview();
  for (const f of selected) {
    const matches = ROLES.filter((k,i) => new RegExp(`(?:^|\\D)${TIMES[i]}(?:\\D|$)`).test(f.name));
    if (matches.length !== 1 || match[matches[0]]) { setStatus('Could not assign times unambiguously. Use the four labelled pickers.'); return; }
    match[matches[0]] = f;
  }
  if (Object.keys(match).length !== 4) { setStatus('Select all four originals, or use the individual pickers.'); return; }
  ROLES.forEach(k => assign(k,match[k]));
  try { await preview(); } catch (e) { setStatus(e.message); }
};
coord.forEach(id => { $(id).oninput = () => { draw(); sync(); }; }); $('align').onchange = sync;
const canvas = $('preview');
function point(e) {
  const r = canvas.getBoundingClientRect();
  return [Math.round(Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*width), Math.round(Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))*height)];
}
function updateDrag(e) {
  if (!drag || e.pointerId !== drag.id) return;
  const [x,y] = point(e), v = [Math.min(x,drag.x), Math.min(y,drag.y), Math.abs(x-drag.x), Math.abs(y-drag.y)];
  coord.forEach((id,i) => { $(id).value = v[i]; }); draw(); sync();
}
canvas.onpointerdown = e => { if (busy || !width) return; const [x,y]=point(e); drag={ x,y,id:e.pointerId }; canvas.setPointerCapture(e.pointerId); updateDrag(e); };
canvas.onpointermove = updateDrag; canvas.onpointerup = e => { updateDrag(e); drag = null; }; canvas.onpointercancel = () => { drag = null; };
async function loadFrame(file, box) {
  const b = await bitmap(file);
  try {
    if (b.width !== width || b.height !== height) throw Error('Image dimensions differ. Do not resize frames to make them fit.');
    const c = document.createElement('canvas'); c.width = box.w; c.height = box.h; const g = ctx(c);
    g.drawImage(b,box.x,box.y,box.w,box.h,0,0,box.w,box.h); // 1:1, never grade the thumbnail
    const data = g.getImageData(0,0,box.w,box.h).data; c.width = c.height = 1;
    const digest = globalThis.crypto?.subtle && await crypto.subtle.digest('SHA-256',await file.arrayBuffer());
    const sha256 = digest ? Array.from(new Uint8Array(digest), v=>v.toString(16).padStart(2,'0')).join('') : null;
    return { data, meta: { container: await format(file), bytes: file.size, sha256 } };
  } finally { b.close(); }
}
const names = ['Base repeat · A1 − A0','Return · A2 − A1','No change · A1 − B','Public main − B','PR #47 stock − B','Posted source gain − B'];
function display(report) {
  $('caption').textContent = `${report.pixels.toLocaleString()} pixels in the shared overlap. Even a lookup allowed to memorize this one RGB pair can match at most ${report.ceiling_A1_to_B.exact_upper_count.toLocaleString()} exactly.`;
  const notes = [report.format_note];
  if (ROLES.some(k => report.shifts[k].warning)) notes.push('At least one registration is ambiguous, flat or at the limit. Inspect the crop and compare again without alignment.');
  if (new Set(Object.values(report.files).map(f => f.sha256).filter(Boolean)).size < ROLES.length && ROLES.every(k => report.files[k].sha256)) notes.push('Some input file hashes are identical; confirm the assignments.');
  notes.push('A close mean is not an exact match. Check both unchanged-look comparisons first.');
  $('warnings').textContent = notes.join(' '); const body = $('rows'); body.replaceChildren();
  Object.values(report.statistics).forEach((r,i) => {
    const tr = document.createElement('tr');
    const mae = r.all.mae > 0 && r.all.mae < 0.001 ? '<0.001' : r.all.mae.toFixed(3);
    for (const s of [names[i], `${r.all.exact_rgb.toLocaleString()} / ${r.all.n.toLocaleString()}`,mae, r.brightInterior.signed_rgb?.join(', ') ?? 'No samples']) {
      const td = document.createElement('td'); td.textContent = s; tr.append(td);
    } body.append(tr);
  });
  $('json').value = JSON.stringify(report); $('result').hidden = false;
}
$('run').onclick = async () => {
  const box = rectangle(); if (busy || !box) return; busy = true; $('files').disabled = $('settings').disabled = $('run').disabled = true; $('result').hidden = true;
  try {
    const frames = {}, files = {};
    for (const k of ROLES) { setStatus(`Reading ${k} locally…`); const f = await loadFrame(imageFiles[k],box); frames[k]=f.data; files[k]=f.meta; }
    setStatus('Comparing the same scene pixels for every model…'); await new Promise(resolve => setTimeout(resolve, 25));
    display({ schema:'garena-239/v1', main_pin:MAIN_PIN, preview_pin:PIN, base_code:BASE, red_code:RED,
      time_by_role:Object.fromEntries(ROLES.map((k,i)=>[k,time(i)])), decoded:'browser canvas sRGB RGBA8',
      format_note: ROLES.some(k => files[k].container === 'JPEG') ? 'JPEG input: these are decoded bytes, not a lossless capture test.' : 'PNG containers; native lossless capture is not verified.',
      width,height,crop_xywh:[box.x,box.y,box.w,box.h],files,
      ...score(painters,frames,box.w,box.h,$('align').checked) });
    setStatus('Done. Only share the numeric report if you choose.'); $('result').scrollIntoView({block:'start'});
  } catch (e) { setStatus('Could not score: '+e.message); }
  finally { busy = false; $('files').disabled = $('settings').disabled = false; $('run').disabled = !rectangle() || !ROLES.every(k => imageFiles[k]); }
};
$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText($('json').value); setStatus('Report copied.'); }
  catch { $('json').focus(); $('json').select(); setStatus('Report selected. Use Copy on your device.'); }
};
$('save').onclick = () => {
  const url = URL.createObjectURL(new Blob([$('json').value+'\n'], {type:'application/json'}));
  const link = document.createElement('a'); link.href=url; link.download='garena-239-report.json'; link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
};
