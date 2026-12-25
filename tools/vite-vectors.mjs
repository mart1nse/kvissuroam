// Each city's vectors.json packed as vectors.kvv and its coarse.bin as coarse.kvc (src/world/vecpack.js), gzipped: written into the built site beside the
// ones they are made of, and made on the spot by the dev server. So the packed file is always their own and nobody has to make it
// again after a bake.
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { encodeCoarse, encodeVectors } from '../src/world/vecpack.js';

const DIRS = ['', 'tln/', 'prn/', 'rpl/', 'hml/', 'hel/', 'riga/', 'rongu/', 'tapa/'];  // (rongu, tapa: the towns at the end of a city's road, their far ground's heights alone, tools/attach)
const MADE = { 'vectors.kvv': 'vectors.json', 'coarse.kvc': 'coarse.bin' };
const pack = (file, level) => gzipSync(file.endsWith('.json') ? encodeVectors(readFileSync(file, 'utf8')) : encodeCoarse(readFileSync(file), JSON.parse(readFileSync(join(file, '..', 'meta.json'), 'utf8')).coarse.nx), { level });

export function packedVectors() {
  let from = 'public', to = 'dist';
  return {
    name: 'packed-vectors',
    configResolved(c) { from = c.publicDir; to = join(c.root, c.build.outDir); },
    configureServer(server) {
      const kept = new Map();
      server.middlewares.use((req, res, next) => {
        const m = /\/data\/((?:tln|prn|rpl|hml|hel|riga|rongu|tapa)\/)?(vectors\.kvv|coarse\.kvc)(?:$|\?)/.exec(req.url || '');
        if (!m) return next();
        const file = join(from, 'data', m[1] || '', MADE[m[2]]);
        if (!existsSync(file)) return next();
        const at = statSync(file).mtimeMs, k = kept.get(file);
        const it = k && k.at === at ? k : { at, buf: pack(file, 6) };
        kept.set(file, it);
        res.setHeader('content-type', 'application/octet-stream'); res.setHeader('content-length', it.buf.length); res.end(it.buf);
      });
    },
    closeBundle() {
      for (const d of DIRS) {
        for (const [made, of] of Object.entries(MADE)) {
          const file = join(from, 'data', d, of), out = join(to, 'data', d);
          if (existsSync(file) && existsSync(out)) writeFileSync(join(out, made), pack(file, 9));
        }
      }
    },
  };
}
