// Adapter for scripts/calibrate_footage.py. Node >=22.18. No dependencies or network.
// Supply an explicit, trusted companion codm.ts; never substitute a research port on rejection.
import { readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [modulePath, code, src, dst] = process.argv.slice(2);
if (!dst) throw new Error('usage: paint-rgb.mjs <codm.ts> <code> <in.rgb> <out.rgb>');
const workspace = realpathSync(fileURLToPath(new URL('../../workspace/', import.meta.url)));
const outputDir = relative(workspace, realpathSync(dirname(resolve(dst))));
if (isAbsolute(outputDir) || outputDir === '..' || outputDir.startsWith('..' + sep)) {
  throw new Error('Keep scratch RGB in workspace/');
}
const { decode, applyGrade } = await import(pathToFileURL(resolve(modulePath)).href);
const settings = decode(code);
if (!settings) {
  console.error('The supplied companion revision rejects this code');
  process.exit(65); // data, not a loader/renderer failure
}
const rgb = readFileSync(src);
if (!rgb.length || rgb.length % 3 !== 0) throw new Error('Expected nonempty packed RGB24');
const rgba = new Uint8ClampedArray(rgb.length / 3 * 4);
for (let i = 0, j = 0; i < rgb.length; i += 3, j += 4) {
  rgba[j] = rgb[i]; rgba[j + 1] = rgb[i + 1]; rgba[j + 2] = rgb[i + 2]; rgba[j + 3] = 255;
}
applyGrade(rgba, settings);
for (let i = 0, j = 0; i < rgb.length; i += 3, j += 4) {
  rgb[i] = rgba[j]; rgb[i + 1] = rgba[j + 1]; rgb[i + 2] = rgba[j + 2];
}
writeFileSync(dst, rgb, { flag: 'wx', mode: 0o600 });
