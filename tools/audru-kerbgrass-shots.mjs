// Pictures from above of the grass behind the Audru kerbs (Martin 8 Dec 2026: "fill the area right after the kerbs with grass
// where it seems grass is missing. go around the track"):
//   node tools/audru-kerbgrass-shots.mjs <out dir> [kerb ids like 1211R 140L ...]      (vite dev server on :5198, Playwright)
// One shot a kerb of src/world/prn/audru-dress.json, straight down from over its middle, the lap running across the picture
// and the kerb's grass side at the top. The car is put 80 m back along the lap, out of the picture.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/audru.json', import.meta.url)));
const DRESS = JSON.parse(readFileSync(new URL('../src/world/prn/audru-dress.json', import.meta.url)));
const P = LAP.pts, HW = LAP.hw, N = P.length;
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };
const at = (i, off) => { i = ((Math.round(i) % N) + N) % N; const [nx, nz] = nrm(i); return [P[i][0] + nx * off, P[i][1] + nz * off]; };
const id = (k) => `${k.a}${k.s === 1 ? 'L' : 'R'}`;
const [out, ...names] = process.argv.slice(2);
const kerbs = DRESS.kerbs.filter((k) => !names.length || names.includes(id(k)));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`);
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
for (const k of kerbs) {
  const mid = k.a + k.n / 2, off = HW[Math.round(mid) % N] + k.w + 2;
  const h = Math.max(22, (k.n + 14) / (2 * Math.tan((20 * Math.PI) / 180) * (16 / 9)));
  const e = at(mid, k.s * off), t = at(mid, k.s * (off + 1.5));
  const c0 = at(mid - 80, 0), c1 = at(mid - 79, 0);
  await p.evaluate(async ([x, z, yaw, tx, tz]) => { await __game.world.loadAround(tx, tz, 300); __game.place({ x, z, yaw }); }, [c0[0], c0[1], Math.atan2(c1[0] - c0[0], -(c1[1] - c0[1])), e[0], e[1]]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  await p.evaluate(([e, t, h]) => { const g = __game; const y = g.world.heightAt(e[0], e[1]); window.__cam = [e[0], y + h, e[1], t[0], y, t[1], 40]; }, [e, t, h]);
  await p.waitForTimeout(8000);
  await p.screenshot({ path: `${out}/${id(k)}.png`, timeout: 180000 });
  console.log(id(k));
}
await b.close();
