// Pictures of the Audru rallycross's start gantry and its tyre walls' feet (src/world/prn/rallycross.js):
// node tools/rx-arch-shots.mjs <out dir> [only] (vite dev server on PORT, 5198 by default; Playwright, software drawing)
//  start: from behind the start corridor's line at a driver's eye; above: the gantry and corridor from above;
//  side: the gantry from the corridor's side; feet / feet2: along two walls low from the course, the lowest tyres out and in;
//  finish, finishtop, finishdown, finishout: the finish line's gantry coming to it, from above, straight down, from past it.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2] || '/tmp/rx-arch-shots', only = process.argv[3];
(await import('fs')).mkdirSync(out, { recursive: true });
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +(process.env.DSF || 1) });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(() => { for (const el of document.querySelectorAll('#hud, #lap, #rxlap, #minimap, #trackpills, #topbar, #online')) el.style.visibility = 'hidden'; });
const cam = (c) => p.evaluate(([c]) => { const g = __game; window.__cam = [c[0], c[1] + g.world.heightAt(c[0], c[2]), c[2], c[3], c[4] + g.world.heightAt(c[3], c[5]), c[5], c[6] || 55]; }, [c]);
const shoot = async (name) => { await p.waitForTimeout(+(process.env.WAIT || 9000)); await p.screenshot({ path: `${out}/${name}.png` }); console.log(name); };
const S = await p.evaluate(async () => {
  const RX = (await import('/src/race/audrurx.json')).default, C = RX.corridor, a = C.pts[C.spawn], b = C.pts[C.spawn + 3];
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
  return { a, P: RX.pts, t: [(b[0] - a[0]) / l, (b[1] - a[1]) / l], walls: Object.fromEntries(RX.walls.map((w) => [w.name, w])) };
});
const [ax, az] = S.a, [tx, tz] = S.t, nx = -tz, nz = tx;
await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw: 0 }); }, [ax, az]);
await p.waitForTimeout(15000);
await p.evaluate(() => __game.place({ x: 150, z: 60, yaw: 0 }));
await p.waitForTimeout(4000);
const views = {
  start: [ax - tx * 16, 1.3, az - tz * 16, ax + tx * 20, 2.5, az + tz * 20, 60],
  above: [ax - tx * 18 + nx * 2, 26, az - tz * 18 + nz * 2, ax + tx * 6, 0, az + tz * 6, 55],
  down: [ax - tx * 0.5 + nx * 1, 40, az - tz * 0.5 + nz * 1, ax + nx * 1, 0, az + nz * 1, 40],
  side: [ax + nx * 22 + tx * 10, 3, az + nz * 22 + tz * 10, ax, 3, az, 55],
};
const along = (name, k0, k1) => { const w = S.walls[name], m = w.pts[k0], e = w.pts[k1], [bx, bz] = w.back[k0]; return [m[0] - bx * 1.6, 0.55, m[1] - bz * 1.6, e[0] - w.back[k1][0] * 0.3, 0.35, e[1] - w.back[k1][1] * 0.3, 55]; };
views.feet = along('pond left', 2, 14);
views.feet2 = along('esses right', 4, 16);
// the spur wedge's row (from the concrete link, and from above) and the braking area where the course leaves the circuit
{ const w = S.walls['spur wedge'], m = w.pts[4], [bx, bz] = w.back[4], e = w.pts[0], f = w.pts[7];
  views.spur = [m[0] - bx * 7 + (e[0] - f[0]) * 0.8, 1.6, m[1] - bz * 7 + (e[1] - f[1]) * 0.8, m[0], 0.5, m[1], 55];
  views.spurtop = [m[0] - bx * 2 + (e[0] - f[0]) * 1.5, 30, m[1] - bz * 2 + (e[1] - f[1]) * 1.5, m[0] + (f[0] - e[0]) * 0.4, 0, m[1] + (f[1] - e[1]) * 0.4, 50]; }
views.braking = [S.P[1012][0] - (S.P[1022][0] - S.P[1012][0]) * 1.2, 30, S.P[1012][1] - (S.P[1022][1] - S.P[1012][1]) * 1.2, S.P[1016][0], 0, S.P[1016][1], 50];
// the finish gantry (after the hook's hairpin): from a driver's eye coming to it, from above, and from the island's side
{ const i = 123, f = S.P[i], g = S.P[i - 12], h = S.P[i + 12];
  views.finish = [g[0] - (f[0] - g[0]) * 0.4, 1.3, g[1] - (f[1] - g[1]) * 0.4, h[0], 2.5, h[1], 60];
  views.finishtop = [g[0] - (f[0] - g[0]) * 0.6, 28, g[1] - (f[1] - g[1]) * 0.6, f[0], 0, f[1], 55];
  views.finishdown = [f[0] + 0.5, 34, f[1] + 0.5, f[0], 0, f[1], 45];
  views.finishout = [h[0] + (h[0] - f[0]) * 0.6, 1.5, h[1] + (h[1] - f[1]) * 0.6, f[0], 2.5, f[1], 60]; }
for (const [k, v] of Object.entries(views)) {
  if (only && !only.split(',').includes(k)) continue;
  await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 250); __game.rxPlace().update({ x, z }); }, [v[3], v[5]]);
  await cam(v); await shoot(k);
}
await b.close();
