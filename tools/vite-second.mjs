// The game's page at a second address, /play, and the page it lies on its side in at /turned2: the same files, but answered with a header that has Safari's engine start a process of its own for
// a page that comes from the first address, and for one that goes back to it (why: goPage in src/iphone.js). The built site has them as copies, their header in public/_headers; the dev server
// answers them itself, header and all.
import { copyFileSync } from 'node:fs';
import { join } from 'node:path';

const FIRST = { '/play': '/', '/turned2': '/turned.html' };

export function secondAddress() {
  let from = '', to = '';
  const answer = (server) => {
    server.middlewares.use((q, r, next) => {
      const at = q.url.indexOf('?'), path = at < 0 ? q.url : q.url.slice(0, at);
      if (Object.hasOwn(FIRST, path)) { r.setHeader('Cross-Origin-Opener-Policy', 'same-origin'); q.url = FIRST[path] + (at < 0 ? '' : q.url.slice(at)); }
      next();
    });
  };
  return {
    name: 'second-address',
    configureServer: answer,
    configurePreviewServer: answer,
    configResolved(c) { from = c.publicDir; to = join(c.root, c.build.outDir); },
    writeBundle() { copyFileSync(join(to, 'index.html'), join(to, 'play.html')); copyFileSync(join(from, 'turned.html'), join(to, 'turned2.html')); },
  };
}
