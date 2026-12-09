// How far the grass is free out from each border of the Audru rallycross's gravel (and its blends): world.surfaceAt in the
// game along each border's outward way, 0.25 m steps to 8 m, until the map's paved class (1) or water (4). Writes
// tools/race/audru-rx/room.json for tools/race/rx-throw.py. (dev server on PORT, default 5198; 9 Dec 2026)
//   node tools/race/audru-rx/room.mjs
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage();
await p.goto(`http://127.0.0.1:${process.env.PORT || 5198}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
const out = await p.evaluate(async () => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, w = g.world, P = RX.pts, N = P.length;
  const [G0, G1] = RX.gravel, lo = Math.floor(G0 - RX.blend), hi = Math.ceil(G1 + RX.blend);
  await w.loadAround(200, 40, 500);
  for (let k = 0; k < 200 && !w.ready(200, 40); k++) await new Promise((r) => setTimeout(r, 100));
  const res = { L: [], R: [] };
  for (const side of ['L', 'R']) {
    for (let i = 0; i < N; i++) {
      if (i < lo || i > hi) { res[side].push(0); continue; }
      const [bx, bz] = RX[side][i], dx = bx - P[i][0], dz = bz - P[i][1], l = Math.hypot(dx, dz) || 1;
      let room = 8;
      for (let d = 0.25; d <= 8; d += 0.25) {
        const s = w.surfaceAt(bx + (dx / l) * d, bz + (dz / l) * d);
        if (s === 1 || s === 4) { room = d - 0.25; break; }
      }
      res[side].push(room);
    }
  }
  return { lo, hi, ...res };
});
fs.writeFileSync(new URL('./room.json', import.meta.url), JSON.stringify({ note: 'm of free grass out from each border (world surfaceAt, 0.25 m steps to 8 m, paved or water stops it), course points ' + out.lo + '..' + out.hi + '; measured in the game 9 Dec 2026 (tools/race/audru-rx/room.mjs)', L: out.L, R: out.R }));
console.log('points', out.lo, out.hi, 'L under 3 m', out.L.filter((v, i) => i >= out.lo && i <= out.hi && v < 3).length, 'R under 3 m', out.R.filter((v, i) => i >= out.lo && i <= out.hi && v < 3).length);
await b.close();
