// The maps in public/ (over 5 GB with Helsinki, 24 Dec 2026) go into the built site as hard links, not as a second copy on the disk: the site
// is built on Cloudflare's machine with 20 GB for the repository, its working tree and dist/ together, and copying them took most of a build's time.
// The same files under both names, so nothing may write INTO a file of dist/ in place (vite empties it by unlinking; vite-vectors.mjs only adds files).
// Where the disk cannot link (dist/ on another one), a file is copied as vite itself would.
import { copyFileSync, existsSync, linkSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';

export function linkedPublic() {
  let from = '', to = '', on = true, links = true;
  const lay = (a, b) => {
    mkdirSync(b, { recursive: true });
    for (const f of readdirSync(a, { withFileTypes: true })) {
      const src = join(a, f.name), dst = join(b, f.name);
      if (f.isDirectory()) { lay(src, dst); continue; }
      rmSync(dst, { force: true });   // (never written into: it may be the file in public/ itself)
      if (links && f.isFile()) {
        try { linkSync(src, dst); continue; } catch { links = false; }
      }
      copyFileSync(src, dst);
    }
  };
  return {
    name: 'linked-public',
    apply: 'build',
    config(c) { on = c.build?.copyPublicDir !== false; return { build: { copyPublicDir: false } }; },
    configResolved(c) { from = c.publicDir; to = join(c.root, c.build.outDir); },
    writeBundle() { if (on && from && existsSync(from)) lay(from, to); },
  };
}
