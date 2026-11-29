// Bake a single offline HTML file. Local inputs only; verify the public painter BEFORE bundling.
// node tools/webapp/garena239/build.mjs /path/to/pr47/codm.ts /path/to/main/codm.ts /path/to/esbuild
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const [source, main, compiler] = process.argv.slice(2);
if (!source || !main || !compiler) throw Error('Supply the local PR #47 and main codm.ts pins, then esbuild 0.25.12');
const hash = (bytes, encoding) => createHash('sha256').update(bytes).digest(encoding);
if (hash(readFileSync(source), 'hex') !== '775a62157c8f86f14c76f0426c4ec56f8842d5aa407012440b945ecfd443b3d6') throw Error('Incorrect companion codm.ts');
if (hash(readFileSync(main), 'hex') !== '62d31470da847c6e642841797dc855c84d0cf11b5a6e000c3dbad844757f56fa') throw Error('Incorrect main codm.ts');
if (execFileSync(resolve(compiler), ['--version'], { encoding: 'utf8' }).trim() !== '0.25.12') throw Error('Use esbuild 0.25.12');
for (const [stem, output] of [['page','Garena-239-offline'], ['pair-page','Garena-239-corrected-pair']]) {
  const js = execFileSync(resolve(compiler), [fileURLToPath(new URL(`${stem}.mjs`, import.meta.url)), '--bundle', '--minify', '--format=iife', '--target=es2020', '--legal-comments=none', `--alias:filterlab47=${resolve(source)}`, `--alias:filterlabMain=${resolve(main)}`], { encoding: 'utf8' }).replace(/<\/script/gi, '<\\/script');
  const html = readFileSync(new URL(`${stem}.html`, import.meta.url), 'utf8').replace('__SCRIPT_HASH__', hash(js,'base64')).replace('__SCRIPT__', () => js);
  const dst = fileURLToPath(new URL(`../../../workspace/${output}.html`, import.meta.url));
  writeFileSync(dst, html);
  console.log(`${hash(html,'hex')}  ${dst}`);
}
