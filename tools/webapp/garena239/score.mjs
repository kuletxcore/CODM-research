// #239: operates only on equally sized, opaque RGBA8 scene crops. No DOM or I/O.
export const PIN = '87fc7d833ed28dad9e2c9920234dd2c1248470df';
export const MAIN_PIN = '48d28a9ffc3bbc83ab4104596f11e5bdcbb31ab5';
export const BASE = '0_1_50_300_1000_1500_0_24_0_1000_0_0_0_1000_0_0_0_1000_0_0_0_1000';
export const RED  = '0_1_50_150_1000_1100_0_24_0_1000_0_9_0_1000_0_996_0_1000_0_0_0_1000';
export const ROLES = ['A0', 'A1', 'B', 'A2'];
export const TIMES = ['204850', '204857', '204905', '204922'];
export const MAX_PIXELS = 524288;
const clamp = x => Math.max(0, Math.min(1, x));
const round = x => Math.round(x * 1000) / 1000;
const y709 = (p, i) => 0.2125 * p[i] + 0.7154 * p[i + 1] + 0.0721 * p[i + 2];
const rgb = (p, i) => (p[i] << 16) | (p[i + 1] << 8) | p[i + 2];

export function paint({ preview: companion, main }, input) {
  const a = companion.decode(BASE), b = companion.decode(RED);
  if (!a || !b) throw Error('Pinned decoder rejected a posted code');
  const mainSettings = main.decode(RED);
  if (!mainSettings) throw Error('Pinned main decoder rejected the target; no substituted render');
  const publicMain = input.slice();
  main.applyGrade(publicMain, mainSettings);
  const stock = input.slice();
  companion.applyGrade(stock, b); // the actual stock preview, including its own implicit baseline
  // Independent of the stock previewKeys shortcut. The POSTED base is a pure RGB gain;
  // all three target bands have unit S. This is not an inverse for arbitrary looks or clipping.
  const src = companion.packedKeys(a), dst = companion.packedKeys(b), u = companion.gradeUniforms(b);
  const channels = ['r', 'g', 'b'];
  if (!channels.every(c => src.key0[c] > 0 && src.key1Delta[c] === 0 && src.key2Delta[c] === 0) ||
      ![src, dst].every(k => k.key0.s === 1 && k.key1Delta.s === 0 && k.key2Delta.s === 0)) {
    throw Error('This pair no longer has positive constant source gain and unit saturation');
  }
  const tables = channels.map(c => Float64Array.from({ length: 256 }, (_, v) => companion.toLight(v / 255) / src.key0[c]));
  const out = input.slice();
  const [wr, wg, wb] = u.luma709, [m, t, n, s] = dst.ramp;
  for (let i = 0; i < input.length; i += 4) {
    const l = tables[0][input[i]] * wr + tables[1][input[i + 1]] * wg + tables[2][input[i + 2]] * wb;
    const w1 = clamp(l * m + t), w2 = clamp(l * n + s);
    for (let j = 0; j < 3; j++) {
      const c = channels[j], gain = dst.key0[c] + dst.key1Delta[c] * w1 + dst.key2Delta[c] * w2;
      out[i + j] = 255 * companion.toDisplay(tables[j][input[i + j]] * gain * u.exposure);
    }
  }
  return { publicMain, stock, knownSource: out };
}

function gradients(p, w, h) {
  const l = Float32Array.from({ length: w * h }, (_, i) => y709(p, 4 * i));
  const gx = new Float32Array(l.length), gy = new Float32Array(l.length);
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) {
    const i = y * w + x;
    gx[i] = l[i + 1] - l[i - 1]; gy[i] = l[i + w] - l[i - w];
  }
  return { gx, gy };
}

// Fixed grid and support for ALL offsets. Match edge orientation up to sign: the red
// grade can reverse light/dark contrast. No painter, target fit or pixel residual used.
// Positive dx means match A1(x,y) with the other frame at (x+dx,y+dy).
function estimate(a, b, w, h, r) {
  const pad = r + 1, step = Math.max(1, Math.ceil(Math.sqrt((w - 2 * pad) * (h - 2 * pad) / 4096)));
  const grid = [];
  let a2 = 0;
  for (let y = pad; y < h - pad; y += step) for (let x = pad; x < w - pad; x += step) {
    const i = y * w + x; grid.push(i); a2 += a.gx[i] ** 2 + a.gy[i] ** 2;
  }
  const scores = [];
  if (a2) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
    let ab = 0, b2 = 0;
    const d = dy * w + dx;
    for (const i of grid) {
      const bx = b.gx[i + d], by = b.gy[i + d];
      ab += Math.abs(a.gx[i] * bx + a.gy[i] * by); b2 += bx * bx + by * by;
    }
    if (b2) scores.push({ dx, dy, corr: ab / Math.sqrt(a2 * b2) });
  }
  scores.sort((u, v) => v.corr - u.corr || (u.dx ** 2 + u.dy ** 2) - (v.dx ** 2 + v.dy ** 2));
  if (!scores.length) return { dx: 0, dy: 0, warning: 'No gradient signal; zero shift used' };
  const { dx, dy, corr } = scores[0], gap = corr - (scores[1]?.corr ?? corr);
  return { dx, dy, polarity_free_gradient_cosine: round(corr), gap_to_second: round(gap),
    warning: Math.max(Math.abs(dx), Math.abs(dy)) === r ? 'Peak at search boundary' :
      corr < 0.5 || gap < 0.01 ? 'Weak or ambiguous peak' : null };
}

const regions = ['all', 'Ylt85', 'Y85to169', 'Yge170', 'endpoints', 'interior', 'brightInterior'];
const measures = ['A1_minus_A0', 'A2_minus_A1', 'A1_minus_B_unchanged', 'main_minus_B', 'pr47_minus_B', 'known_source_minus_B'];
function accumulator() {
  return { n: 0, exact: 0, signed: [0, 0, 0], abs: [0, 0, 0], hist: new Uint32Array(3 * 256) };
}
function add(row, r, g, b) {
  row.n++; if (r === 0 && g === 0 && b === 0) row.exact++;
  row.signed[0] += r; row.signed[1] += g; row.signed[2] += b;
  r = Math.abs(r); g = Math.abs(g); b = Math.abs(b);
  row.abs[0] += r; row.abs[1] += g; row.abs[2] += b;
  row.hist[r]++; row.hist[256 + g]++; row.hist[512 + b]++;
}
function finish(row) {
  const { n, exact, signed, abs, hist } = row;
  if (!n) return { n: 0 }; // an empty band is not a perfect match
  const at = (c, rank) => {
    let sum = 0;
    for (let i = 0; i < 256; i++) if ((sum += hist[256 * c + i]) > rank) return i;
    throw Error('invalid histogram');
  };
  const pos = (n - 1) * 0.95, f = pos % 1;
  const absSum = abs[0] + abs[1] + abs[2];
  return { n, exact_rgb: exact, abs_sum: absSum, mae: absSum / (3 * n),
    signed_rgb: signed.map(x => round(x / n)), mae_rgb: abs.map(x => round(x / n)),
    p95_abs_rgb: [0, 1, 2].map(c => round((1 - f) * at(c, Math.floor(pos)) + f * at(c, Math.ceil(pos)))) };
}

// A 48-bit pair is an exact JS integer. Sorting bounds memory even on a phone.
function ceiling(pairs) {
  pairs.sort();
  let last = -1, lastSource = -1, run = 0, best = 0, total = 0, unique = 0;
  for (const pair of pairs) {
    const source = Math.floor(pair / 0x1000000);
    if (pair !== last) {
      best = Math.max(best, run); run = 0;
      if (source !== lastSource) { total += best; best = 0; unique++; lastSource = source; }
      last = pair;
    }
    run++;
  }
  return { exact_upper_count: total + Math.max(best, run), distinct_source_rgb: unique };
}
const endpoint = (p, i) => p[i] === 0 || p[i] === 255 || p[i + 1] === 0 || p[i + 1] === 255 || p[i + 2] === 0 || p[i + 2] === 255;
// Also used by the two-file replay. Additional exports don't change the issued v1 bundle.
export { accumulator, add, ceiling, endpoint, finish, regions, rgb, y709 };

export function score(painters, frames, w, h, align = true) {
  if (![w, h].every(n => Number.isInteger(n) && n >= 48) || w * h > MAX_PIXELS) throw Error('Invalid crop size');
  for (const k of ROLES) {
    const p = frames[k];
    if (!(p instanceof Uint8ClampedArray) || p.length !== w * h * 4) throw Error('Need four equally sized RGBA8 crops');
    for (let i = 3; i < p.length; i += 4) if (p[i] !== 255) throw Error('Select an opaque crop');
  }
  const { A0, A1, B, A2 } = frames, radius = 12, shifts = {};
  const anchor = align ? gradients(A1, w, h) : null;
  for (const k of ROLES) shifts[k] = align && k !== 'A1' ? estimate(anchor, gradients(frames[k], w, h), w, h, radius) : { dx: 0, dy: 0 };
  const xs = ROLES.map(k => shifts[k].dx), ys = ROLES.map(k => shifts[k].dy);
  const left = -Math.min(...xs), top = -Math.min(...ys), right = w - Math.max(...xs), bottom = h - Math.max(...ys);
  const pairs = new Float64Array((right - left) * (bottom - top));
  const { publicMain, stock, knownSource } = paint(painters, A1);
  const d = k => 4 * (shifts[k].dx + w * shifts[k].dy), d0 = d('A0'), db = d('B'), d2 = d('A2');
  const stats = measures.map(() => regions.map(accumulator));
  let n = 0, ae = 0, be = 0;
  for (let y = top; y < bottom; y++) for (let x = left; x < right; x++) {
    const i = 4 * (y * w + x), j = i + db, l = y709(A1, i), band = l < 85 ? 1 : l < 170 ? 2 : 3;
    const ea = endpoint(A1, i), eb = endpoint(B, j), ep = ea || eb;
    if (ea) ae++; if (eb) be++;
    pairs[n++] = rgb(A1, i) * 0x1000000 + rgb(B, j);
    const sample = (m, pred, pi, obs, oi) => {
      const r = pred[pi] - obs[oi], g = pred[pi + 1] - obs[oi + 1], b = pred[pi + 2] - obs[oi + 2];
      const rows = stats[m]; add(rows[0], r, g, b); add(rows[band], r, g, b); add(rows[ep ? 4 : 5], r, g, b);
      if (band === 3 && !ep) add(rows[6], r, g, b);
    };
    sample(0, A1, i, A0, i + d0); sample(1, A2, i + d2, A1, i); sample(2, A1, i, B, j);
    sample(3, publicMain, i, B, j); sample(4, stock, i, B, j); sample(5, knownSource, i, B, j);
  }
  return { registration: align ? 'integer-gradient +/-12; other frame sampled at A1+(dx,dy)' : 'none', shifts,
    overlap_in_crop_xyxy: [left, top, right, bottom], pixels: n, endpoint_pixels: { A1: ae, B: be },
    ceiling_A1_to_B: ceiling(pairs), statistics: Object.fromEntries(measures.map((m, i) =>
      [m, Object.fromEntries(regions.map((r, j) => [r, finish(stats[i][j])]))])) };
}
