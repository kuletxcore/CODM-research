// Bundle with the companion's @/lib alias (see docs/SCREENSHOT_PARITY.md).
// Synthetic opaque pixels only. 'GPU' here is a real WebGL readback, not a JS shader port.
import { DEFAULT_CODE, applyGrade, decode, gradePlan, gradeUniforms, paintGrade, satGain } from '@/lib/codm';
import { createGradeGpu } from '@/lib/gpuGrade';

function probe() {
  const width = 16, height = 16;
  const src = document.createElement('canvas');
  src.width = width; src.height = height;
  const ctx = src.getContext('2d');
  const image = ctx.createImageData(width, height);
  for (let j = 0; j < width * height; j++) {
    image.data.set([(j * 13) & 255, (j * 7 + 20) & 255, (240 - j) & 255, 255], 4 * j);
  }
  image.data.set([160, 145, 130, 255], 0);
  ctx.putImageData(image, 0, 0);
  const display = document.createElement('canvas');
  const gpu = createGradeGpu(display);
  if (!gpu) throw new Error('WebGL painter unavailable; do not label a CPU fallback as a GPU test');
  const gl = display.getContext('webgl');
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  const report = { renderer: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'not exposed', rows: [] };
  gpu.setSource(src);
  for (const raw of [-500, 0, 1000, 2000]) {
    const f = DEFAULT_CODE.split('_'); f[9] = String(raw);
    const settings = decode(f.join('_'));
    if (!settings) throw new Error(`rejected ${raw}`);
    const plan = gradePlan(settings), u = gradeUniforms(settings);
    if (u.useGameModel !== 1 || u.key0[3] !== raw / 1000) throw new Error('unexpected painter or key');
    const cpu = image.data.slice();
    applyGrade(cpu, settings);
    // Intervene on only one input at a time, no changes to the companion module.
    const paintOne = (p) => {
      const px = image.data.slice(0, 4); paintGrade(px, p); return [...px.slice(0, 3)];
    };
    const withLegacy = paintOne({ ...plan, sat: plan.sat.slice().fill(99) });
    const withKey = plan.key0.slice(); withKey[3] = 0;
    gpu.render(settings, 0); // no split, pin or overlay
    const out = new Uint8Array(width * height * 4);
    gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, out);
    if (gl.getError() !== gl.NO_ERROR) throw new Error('WebGL readback failed');
    let exact = 0, max = 0;
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      const i = 4 * (y * width + x), j = 4 * ((height - 1 - y) * width + x);
      const e = Math.max(...[0, 1, 2].map(ch => Math.abs(cpu[i + ch] - out[j + ch])));
      if (!e) exact++;
      max = Math.max(max, e);
    }
    const origin = 4 * width * (height - 1);
    report.rows.push({ raw, keyW: u.key0[3], legacySatGain: satGain(settings.zones.global.sat),
      cpu: [...cpu.slice(0, 3)], gpu: [...out.slice(origin, origin + 3)],
      withLegacy, withZeroKey: paintOne({ ...plan, key0: withKey }), exactOf256: exact, maxChannelError: max });
  }
  gpu.dispose();
  const [neg, zero, reset] = report.rows, same = (a, b) => a.join() === b.join();
  if (!same(neg.cpu, neg.withLegacy) || !same(neg.withZeroKey, zero.cpu) || same(neg.cpu, zero.cpu) ||
      same(neg.gpu, zero.gpu) || !same(reset.gpu, [160, 145, 130]) || reset.exactOf256 !== 256) {
    throw new Error('signed-key or identity control failed: ' + JSON.stringify(report));
  }
  return report;
}

// Avoid silently publishing an empty table if the software/browser lacks WebGL.
try { document.body.textContent = JSON.stringify(probe()); }
catch (e) { document.body.textContent = 'FAIL: ' + e.message; throw e; }
