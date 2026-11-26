/** Load only the public codm.ts revision used by the optional companion probes.
 * No fetch. See docs/COLOR_KEY_CHECKS.md for the pinned download command.
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

export async function loadFilterLab44() {
  const source = new URL('../../workspace/web44/codm.ts', import.meta.url);
  const bytes = readFileSync(source);
  if (createHash('sha256').update(bytes).digest('hex') !==
      '36c3d27b506b9ce4665c08096922941d21151e7f88e7a052e77e254625e5bca9') {
    throw new Error('expected PR #44 codm.ts at ff756eade785ccc22b3fbdfda553edda72ad1afb');
  }
  return import(source.href);
}
