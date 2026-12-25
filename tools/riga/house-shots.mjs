// Pictures of Riga's houses by themselves (houselab.html), some seconds each where the whole game takes minutes:
//   node tools/riga/house-shots.mjs <out dir> name:x,z,yaw(degrees, 0 north, 90 east)[,up,look,fov] ...    (dev server on :5198)
//   name:@x,z[,turn,up,look,off]  stands on the nearest street, looking along it (off: so many degrees to the side)
// TRIAL=<folder>: the map's files from there where it has them (RIGA_OUT of the tools), without touching public/data; Q=phone&parts=0.
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...views] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const roads = JSON.parse(readFileSync(new URL('../../public/data/riga/vectors.json', import.meta.url))).roads.filter((r) => r.w >= 5 && !r.e);
function street(x, z, turn) {
  let best = 1e9, a, d, w;
  for (const r of roads) for (let i = 1; i < r.pts.length; i++) {
    const [ax, az] = r.pts[i - 1], [bx, bz] = r.pts[i], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz) || 1, u = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l / l)), D = Math.hypot(ax + dx * u - x, az + dz * u - z);
    if (D < best) { best = D; a = [ax + dx * u, az + dz * u]; d = [dx / l, dz / l]; w = r.w; }
  }
  if (turn) d = [-d[0], -d[1]];
  return [a[0] - d[1] * w * 0.2, a[1] + d[0] * w * 0.2, Math.atan2(d[0], -d[1]) * 180 / Math.PI];
}
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GL Driver Message/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 1500)); });
if (process.env.TRIAL) await p.route('**/data/riga/**', (r) => { const f = `${process.env.TRIAL}/${new URL(r.request().url()).pathname.split('/data/riga/')[1]}`; return existsSync(f) ? r.fulfill({ body: readFileSync(f), contentType: 'application/octet-stream' }) : r.continue(); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/tools/riga/houselab.html?city=riga&riga=1${process.env.Q ? '&' + process.env.Q : ''}`, { timeout: 120000 });
await p.waitForFunction(() => window.lab, null, { timeout: 120000 });
for (const v of views) {
  const [name, rest] = v.split(':');
  let a;
  if (rest[0] === '@') { const [x, z, turn, up, look, off = 0] = rest.slice(1).split(',').map(Number); a = [...street(x, z, turn), up || 1.6, look || 1.5]; a[2] += off; } else a = rest.split(',').map(Number);
  a[2] *= Math.PI / 180;
  const r = await p.evaluate((a) => lab.view(...a), a);
  await p.locator('#c').screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 90 });
  console.log(name, r.join(' '), JSON.stringify(await p.evaluate(() => lab.parts || null)), a.map((q) => +q.toFixed(2)).join(','));
}
await b.close();
