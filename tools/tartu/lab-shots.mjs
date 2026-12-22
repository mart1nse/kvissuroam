// Pictures of Tartu's houses by themselves (houselab.html), some seconds each where the whole game takes a minute:
//   node tools/tartu/lab-shots.mjs <out dir> name:x,z,yaw(degrees, 0 north, 90 east)[,up,look,fov] ...    (dev server on :5198)
// `street` points are found as in house-shots.mjs: name:@x,z[,turn]  stands on the nearest street, looking along it.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [out, ...views] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const roads = JSON.parse(readFileSync(new URL('../../public/data/vectors.json', import.meta.url))).roads.filter((r) => /Tänav|Tee|maantee|Põhi|Tugi|Kõrval/i.test(r.type) && !r.e);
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
await p.goto(`http://127.0.0.1:5198/tools/tartu/houselab.html${process.env.Q ? '?' + process.env.Q : ''}`);
await p.waitForFunction(() => window.lab, null, { timeout: 30000 });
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
