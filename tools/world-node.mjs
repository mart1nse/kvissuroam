// The world's loader (src/world/data.js) made ready for a test that runs in Node without a page: its text written into the
// test's own folder as data.mjs, with the test's jobs.mjs beside it, a city.mjs saying where the map is (the test's `fetch`
// reads from there) and the rest of its imports found where they are. A new import of data.js gets its line here, once
// for all the tests.
//   writeWorld(root, dir);  const { loadWorldData } = await import(pathToFileURL(join(dir, 'data.mjs')));
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

export function writeWorld(root, dir) {
  if (!existsSync(join(dir, 'city.mjs'))) writeFileSync(join(dir, 'city.mjs'), "export const DATA = 'data/', ATTACHED = '', TOWN_DATA = '';\n");
  // (what else the loader asks of the city: a test that wrote its own city.mjs before the name came gets it off, or its import fails)
  const city = readFileSync(join(dir, 'city.mjs'), 'utf8'), more = ['TARTU', 'RIGA', 'TOWN_GREEN', 'BORN_NEW'].filter((n) => !city.includes(n));
  if (more.length) writeFileSync(join(dir, 'city.mjs'), city + `export const ${more.map((n) => `${n} = false`).join(', ')};\n`);
  // (Tallinn's pavements and the kinds of its ground are left out, and the town past the city's edge: src/world/tln/pavefile.js,
  // coverfile.js, src/world/attached.js)
  writeFileSync(join(dir, 'pavefile.mjs'), 'export const askPave = () => null;\n');
  writeFileSync(join(dir, 'coverfile.mjs'), 'export const askCover = () => null, mendSurfaces = () => {};\n');
  writeFileSync(join(dir, 'attached.mjs'), 'export const withTown = (city) => city, townVectors = (v) => v;\n');
  // (nor the few great old trees a car meets a thicker stem of, src/trees/kinds.js)
  writeFileSync(join(dir, 'kinds.mjs'), 'export const OLD_TREES = false, GREAT_R = 0.85, greatAt = () => 0;\n');
  const own = { '../trees/kinds.js': './kinds.mjs', '../city.js': './city.mjs', '../jobs.js': './jobs.mjs', './tln/pavefile.js': './pavefile.mjs', './tln/coverfile.js': './coverfile.mjs', './attached.js': './attached.mjs' };
  const src = readFileSync(join(root, 'src/world/data.js'), 'utf8').replace('import.meta.env.BASE_URL', "''")
    .replace(/^(import .* from )'(\.[^']+)';/gm, (_, head, from) => `${head}'${own[from] || pathToFileURL(join(root, 'src/world', from)).href}';`);
  writeFileSync(join(dir, 'data.mjs'), src);
}
