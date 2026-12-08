// Pictures of the Audru kerbs (Martin 7 Dec 2026: the flag bands, 20 cm narrower, the close-up's profile):
//   node tools/audru-kerb-shots.mjs <out dir> [names...]      (vite dev server on :5198, Playwright; software drawing, slow)
// Shots, each by a kerb of src/world/prn/audru-dress.json: `low` a kerb from 0.75 m up, 2.6 m in on the track (as his close-up), `graze` along it from 0.45 m,
// `above` from 14 m over a kerb (as his air photo), `corner` a corner's kerb from 4 m in on the track, `hairpin` the
// hairpin's inside from above. The car is put 60 m behind the camera, out of the picture.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const LAP = JSON.parse(readFileSync(new URL('../src/race/audru.json', import.meta.url)));
const DRESS = JSON.parse(readFileSync(new URL('../src/world/prn/audru-dress.json', import.meta.url)));
const P = LAP.pts, HW = LAP.hw, N = P.length;
const nrm = (i) => { const a = P[(i + N - 1) % N], b = P[(i + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; };
const at = (i, off) => { i = ((i % N) + N) % N; const [nx, nz] = nrm(i); return [P[i][0] + nx * off, P[i][1] + nz * off]; };
const kerb = (a, s) => DRESS.kerbs.find((k) => k.a === a && k.s === s);
// [eye lap point, eye side offset (m from the middle, + = the kerb's side), eye up, target lap point, target offset, target up, fov]
function shot(k, ei, eo, eu, ti, to, tu, fov) {
  const e = at(k.a + ei, k.s * eo(HW[(k.a + ei) % N])), t = at(k.a + ti, k.s * to(HW[(k.a + ti) % N]));
  return { cam: [e[0], eu, e[1], t[0], tu, t[1], fov], car: at(k.a + ei - 30, 0), carYaw: k.a + ei - 30 };
}
const SHOTS = {
  low: () => shot(kerb(880, -1), 14, (h) => h - 2.6, 0.75, 17, (h) => h + 0.5, 0.05, 40),
  graze: () => shot(kerb(880, -1), 14, (h) => h - 1.0, 0.45, 20, (h) => h + 0.5, 0.05, 40),
  lowfar: () => shot(kerb(836, 1), 20, (h) => h - 1.6, 0.6, 28, (h) => h + 0.5, 0.05, 45),
  above: () => shot(kerb(836, 1), 18, (h) => h + 0.6, 14, 24, (h) => h + 0.6, 0, 45),
  above2: () => shot(kerb(880, -1), 18, (h) => h + 0.6, 14, 24, (h) => h + 0.6, 0, 45),
  corner: () => shot(kerb(1364, 1), 3, (h) => h - 4, 1.6, 10, (h) => h + 0.5, 0, 50),
  corner2: () => shot(kerb(1062, -1), 3, (h) => h - 4, 1.6, 10, (h) => h + 0.5, 0, 50),
  top: () => shot(kerb(140, 1), 16, (h) => h + 1.5, 22, 17, (h) => h + 1.5, 0, 50),
  hairpin: () => shot(kerb(140, 1), 2, (h) => h - 6, 9, 16, (h) => h + 0.6, 0, 55),
};
const [out, ...names] = process.argv.slice(2);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto('http://127.0.0.1:5198/?drive&nointro&audru=1&city=parnu');
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(6000);
for (const name of names.length ? names : Object.keys(SHOTS)) {
  const s = SHOTS[name]();
  const yi = ((s.carYaw % N) + N) % N, a = P[yi], c = P[(yi + 1) % N];
  await p.evaluate(async ([x, z, yaw, tx, tz]) => { await __game.world.loadAround(tx, tz, 300); __game.place({ x, z, yaw }); }, [s.car[0], s.car[1], Math.atan2(c[0] - a[0], -(c[1] - a[1])), s.cam[3], s.cam[5]]);
  await p.waitForTimeout(+process.env.WAIT || 14000);
  await p.evaluate((c) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6]]; }, s.cam);
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(8000);
  await p.screenshot({ path: `${out}/${name}.png`, timeout: 180000 });
  console.log(name);
}
await b.close();
