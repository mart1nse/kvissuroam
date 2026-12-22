// The world's loader (src/world/data.js) made ready for a test that runs in Node without a page: its text written into the
// test's own folder as data.mjs, with the test's jobs.mjs beside it, a city.mjs saying where the map is (the test's `fetch`
// reads from there) and the rest of its imports found where they are. A new import of data.js gets its line here, once
// for all the tests.
//   writeWorld(root, dir);  const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

export function writeWorld(root, dir) {
  if (!existsSync(join(dir, 'city.mjs'))) writeFileSync(join(dir, 'city.mjs'), "export const DATA = 'data/';\n");
  // (Tallinn's pavements come with ?fin=1 alone: src/world/tln/pavefile.js)
  writeFileSync(join(dir, 'pavefile.mjs'), 'export const askPave = () => null;\n');
  const own = { '../city.js': './city.mjs', '../jobs.js': './jobs.mjs', './tln/pavefile.js': './pavefile.mjs' };
  const src = readFileSync(join(root, 'src/world/data.js'), 'utf8').replace('import.meta.env.BASE_URL', "''")
    .replace(/^(import .* from )'(\.[^']+)';/gm, (_, head, from) => `${head}'${own[from] || pathToFileURL(join(root, 'src/world', from)).href}';`);
  writeFileSync(join(dir, 'data.mjs'), src);
}
