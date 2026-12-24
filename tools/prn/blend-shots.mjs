// The Pärnu preview's places as the Blender pass sees them (Martin, 22 Dec 2026): the Audru circuit's trackside, pits,
// paddock and way in, and the town's. The same views with and without, for a before and after.
//   node tools/prn/blend-shots.mjs <out dir> [q=<extra query, such as blender=0 for the town as it was>] [phone] [names...]
// (a view of one's own: name:ex,up,ez,tx,ty,tz[,fov], the eye and what it looks at, heights over the ground)
// (vite dev server on PORT, 5198 by default; Playwright, software drawing: a check of the look only. The page is small
// while it builds, a dozen frames a second for one, and full size only for the picture)
import { mkdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const P = JSON.parse(readFileSync(new URL('../../src/race/audru.json', import.meta.url))).pts, N = P.length;
// L: a lap point, the eye ahead, up and to the right of it as the lap goes, what it looks at the same; G: the eye and the
// target in the game's own frame, both over the ground there; F: in the pits' frame (r along the rows, p to the paddock)
const L = function (i, e, t, fov = 50) {
  const Q = this?.P || P, a = Q[i % Q.length], b = Q[(i + 1) % Q.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), fx = (b[0] - a[0]) / l, fz = (b[1] - a[1]) / l;
  const at = (f, r) => [a[0] + fx * f - fz * r, a[1] + fz * f + fx * r], q = at(e[0], e[2]), w = at(t[0], t[2]);
  return [q[0], e[1], q[1], w[0], t[1], w[1], fov];
};
const RX = JSON.parse(readFileSync(new URL('../../src/race/audrurx.json', import.meta.url)));
const X = (...a) => L.apply({ P: RX.pts }, a);                       // the same along the rallycross course
const G = (ex, up, ez, tx, ty, tz, fov = 50) => [ex, up, ez, tx, ty, tz, fov];
const F = (er, eh, ep, lr, lh, lp, fov = 55) => { const w = (r, p) => [0.8161 * r + 0.5775 * p, 0.5775 * r - 0.8161 * p], e = w(er, ep), l = w(lr, lp); return [e[0], eh, e[1], l[0], lh, l[1], fov]; };
// M: before the Mud Baths' front (s along it, up, t out from it)
const M = (es, eh, et, ls, lh, lt, fov = 55) => { const w = (s, t) => [2737.5 + 0.853 * s + 0.522 * t, 3086.9 + 0.522 * s - 0.853 * t], e = w(es, et), l = w(ls, lt); return [e[0], eh, e[1], l[0], lh, l[1], fov]; };
const VIEWS = {
  mud: M(0, 1.7, 34, 0, 5, 0), mudl: M(-38, 1.7, 12, -10, 4.5, -4), mudr: M(34, 1.7, 16, 6, 4.5, -4), mudp: M(20, 1.7, 14, 27, 2.8, -7, 60), mudc: M(5, 1.7, 9, -2, 4, 0, 65), mudb: M(-60, 2, -30, -34, 3, -22, 60),
  mudgarden: M(-14, 6, 66, 4, 0.5, 26, 60), mudg2: M(10, 1.7, 22, 20, 0.6, 40, 60), steffani: G(2792, 1.8, 3122, 2797, 2, 3142, 60),
  straight: L(1500, [0, 1.3, 0], [60, 1.6, 4]), gantry: L(1562, [0, 1.4, 0], [50, 3.4, 0]), line: L(1578, [0, 1.4, -2], [16, 4.2, 1], 60),
  wall: L(20, [0, 1.2, 0], [14, 1.0, 9], 60), wallend: L(100, [-6, 1.6, -4], [25, 0.8, 8], 55), post1: G(-206, 1.9, -8, -217, 1.4, -10, 55),
  hairpin: G(-262, 1.5, -122, -284, 0.9, -150, 60), boards: G(-242, 1.7, -160, -236, 1.0, -183, 60), rail1: G(-205, 1.4, -112, -220, 0.8, -118, 55),
  belt: G(-262, 1.5, 214, -240, 0.9, 243, 60), hut: G(-100, 1.8, 395, -88, 1.3, 401, 55), fast: L(812, [0, 1.4, 0], [30, 1.4, -10]), angle: G(-60, 1.6, 6, -40, 0.8, -26, 55),
  tyres: G(105, 1.5, -190, 97, 0.7, -200, 60), pile: G(-262, 1.3, -66, -268, 0.6, -70, 60),
  tower: F(-6, 1.7, -146, 6, 6, -163), stairs: F(-14, 1.7, -160, -2, 4.5, -171, 60), towertop: F(30, 9, -140, 6, 9, -165), flags: F(-30, 1.8, -160, -10, 3, -170),
  pitlane: F(130, 2.2, -187.5, 85, 1.6, -180), garage: F(152, 1.8, -187, 164, 1.3, -179.5, 60), garage2: F(85.9, 1.6, -189, 85.9, 1.3, -176, 60), lift: F(104, 1.8, -186.5, 115, 1.0, -180, 60),
  backs: F(70, 1.7, -160, 84, 1.7, -171, 60), yard: F(222, 3, -80, 248, 1.5, -125, 60), yard2: F(236, 1.8, -122, 247, 1.3, -130, 60), tractor: F(233, 1.8, -88, 239.5, 1.1, -95, 55),
  tents: F(62, 2.0, -126, 74, 1.1, -136, 60), marquee: F(116, 2, -92, 130, 1.8, -103, 60), hut2: F(240, 1.8, -84, 245, 1.4, -72, 60),
  fork: G(-232, 1.8, -192, -214, 1.5, -207, 60), pylon: G(-194, 1.8, -216.5, -207.6, 3, -212.2, 55), arch: G(-184, 1.7, -62, -180, 3.5, -40, 55), tanks: G(-184, 1.7, -36, -189.4, 1, -26, 60), mouth: G(62, 1.7, -372, 55, 0.8, -345, 60), rxtyres: X(150, [0, 1.4, 0], [22, 0.8, -3], 60), rxridges: X(300, [0, 1.4, 0], [16, 0.5, 3], 60), rxfinish: X(100, [0, 1.6, 0], [24, 2.6, 0], 60),
  rxtractor: G(RX.tractor[0] - 6, 1.6, RX.tractor[1] - 5, RX.tractor[0], 2.2, RX.tractor[1], 62), rxstones: X(500, [0, 1.3, 1], [14, 0.4, 4], 60),
  pylona: G(60, 1.8, -398, 70, 3, -386, 55),
};
const args = process.argv.slice(2), out = args.shift(), q = (args.find((a) => a.startsWith('q=')) || 'q=').slice(2), phone = args.includes('phone');
const names = args.filter((a) => !a.startsWith('q=') && a !== 'phone');
mkdirSync(out, { recursive: true });
const FULL = phone ? { width: 844, height: 390 } : { width: 1280, height: 720 }, SMALL = phone ? { width: 422, height: 195 } : { width: 400, height: 225 };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(phone ? { viewport: SMALL, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: SMALL });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
p.on('console', (m) => { if (m.type() === 'error' && !/WebSocket|404|ERR_/.test(m.text())) console.log('CONSOLE', m.text().slice(0, 300)); });
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&city=parnu${q ? '&' + q : ''}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.waitForTimeout(+process.env.BUILD || 25000);
await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e !== __game.renderer.domElement : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
let last = null;
for (const word of names.length ? names : Object.keys(VIEWS)) {
  const [name, own] = word.split(':'), c = own ? G(...own.split(',').map(Number)) : VIEWS[name];
  if (!c) { console.log('no view', name); continue; }
  // (the car stands behind the eye, out of the picture)
  const dx = c[3] - c[0], dz = c[5] - c[2], l = Math.hypot(dx, dz), far = !last || Math.hypot(last[0] - c[0], last[1] - c[2]) > 60;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [c[0] - dx / l * 9, c[2] - dz / l * 9]);
  await p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6]]; }, [c]);
  // (until what the spot queued stands, then a moment for the pictures)
  await p.waitForTimeout(far ? 2500 : 600);
  await p.waitForFunction(() => __game.jobs.pending < 1, null, { timeout: 30000, polling: 300 }).catch(() => console.log('still building'));
  await p.waitForTimeout(far ? +process.env.WAIT || 3000 : 1000);
  await p.setViewportSize(FULL);
  await p.waitForTimeout(phone ? 1500 : 3500);
  const r = await p.evaluate(() => { const i = __game.renderer.info.render; return `${i.calls} pieces, ${Math.round(i.triangles / 1000)} k triangles`; });
  await p.screenshot({ path: `${out}/${name}.jpg`, type: 'jpeg', quality: 90, timeout: 180000 });
  console.log(name.padEnd(9), r);
  await p.setViewportSize(SMALL);
  last = [c[0], c[2]];
}
await b.close();
