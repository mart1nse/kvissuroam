// Each city's vectors.json packed as vectors.kvv (src/world/vecpack.js), gzipped: written into the built site beside the
// JSON, and made on the spot by the dev server. So the packed file is always the JSON's own and nobody has to make it
// again after a bake.
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { encodeVectors } from '../src/world/vecpack.js';

const DIRS = ['', 'tln/', 'prn/', 'rpl/', 'hml/'];
const pack = (file, level) => gzipSync(encodeVectors(readFileSync(file, 'utf8')), { level });

export function packedVectors() {
  let from = 'public', to = 'dist';
  return {
    name: 'packed-vectors',
    configResolved(c) { from = c.publicDir; to = join(c.root, c.build.outDir); },
    configureServer(server) {
      const kept = new Map();
      server.middlewares.use((req, res, next) => {
        const m = /\/data\/((?:tln|prn|rpl|hml)\/)?vectors\.kvv(?:$|\?)/.exec(req.url || '');
        if (!m) return next();
        const file = join(from, 'data', m[1] || '', 'vectors.json');
        if (!existsSync(file)) return next();
        const at = statSync(file).mtimeMs, k = kept.get(file);
        const it = k && k.at === at ? k : { at, buf: pack(file, 6) };
        kept.set(file, it);
        res.setHeader('content-type', 'application/octet-stream'); res.setHeader('content-length', it.buf.length); res.end(it.buf);
      });
    },
    closeBundle() {
      for (const d of DIRS) {
        const file = join(from, 'data', d, 'vectors.json'), out = join(to, 'data', d);
        if (existsSync(file) && existsSync(out)) writeFileSync(join(out, 'vectors.kvv'), pack(file, 9));
      }
    },
  };
}
