// The Delta centre in Tartu, driven through (src/world/delta.js, tools/tartu/blender/delta.py): a robot goes in and out by every door, through
// the halls, the courtyard, the way under the south wing and the office block, at its walls from both sides, and is dropped on its roofs.
//   node tools/tartu/delta-test.mjs [port=5198] [q=<extra query>] [touch]      (dev server; about a minute, the drives need no drawing)
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), touch = args.includes('touch');
const PLAN = JSON.parse(readFileSync(new URL('../../src/world/tartu/deltaplan.json', import.meta.url)));
// (all in the house's frame: u along the forecourt, v along the river)
const DRIVES = {
  'Narva mnt, the long hall, the foyer, out to the river': [[117, 22.5], [107.7, 15], [98, 14.6], [75, 14.8], [50, 14.8], [42, 20], [33, 34], [22, 37], [8, 37.2], [-7, 37.2]],
  'the main entrance to the forecourt': [[108, 31], [100.4, 24.6], [92, 17], [75, 14.8], [55, 14.8], [48.2, 8], [48.2, -10]],
  'the forecourt straight through to the courtyard': [[48.2, -14], [48.2, 1], [48.2, 16], [48.2, 32], [48.2, 42]],
  'the courtyard, the corner door, the river': [[46, 43], [34, 38.6], [24, 37], [8, 37.2], [-7, 37.2]],
  'the river, the south hall, the way under the house, the pavilion, its tip': [[-9, 37.2], [2, 37.2], [13, 38], [15.6, 47], [12, 70], [9.3, 88], [8.2, 100], [7, 112], [5.3, 124], [5.2, 134]],
  'the courtyard, the yard door, the office hall, the street': [[50, 38], [61.6, 43.6], [70, 49.6], [79, 51.4], [87, 57]],
  'between the houses, the north door, the office corridor, its south door': [[75.4, 34.5], [75.2, 44], [69, 50.5], [60, 60.5], [48, 75.5], [39, 85.5], [35, 93]],
  'under the south wing, courtyard to river': [[30, 94], [16, 94.4], [-7, 94.4]],
};
const WALLS = [[[70, 15], [70, 24]], [[70, 15], [70, 5]], [[20, -10], [20, 8]], [[-9, 70], [8, 70]], [[42, 52], [18, 52]], [[14, 60], [4, 60]], [[78, 74], [60, 62]], [[58, 62], [66, 68]]];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext(touch ? { viewport: { width: 422, height: 195 }, hasTouch: true, isMobile: true } : { viewport: { width: 320, height: 180 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
const p = await ctx.newPage(), bad = [];
p.on('pageerror', (e) => { bad.push(e.message); console.log('PAGE ERROR', e.message); });
await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&city=tartu&xmas=0&gfx=low${opt('q', '')}`, { timeout: 120000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
await p.evaluate(async () => { __game.renderer.render = () => {}; __game.place({ x: 1601, z: 2236, yaw: -1 }); await __game.world.loadAround(1575, 2260, 250); });
await p.waitForTimeout(1500);
const R = await p.evaluate(({ PLAN, DRIVES, WALLS }) => {
  const g = __game, c = g.car, { o: O, yaw } = PLAN, C = Math.cos(yaw), S = Math.sin(yaw), X = (u, v) => O[0] + u * C + v * S, Z = (u, v) => O[1] - u * S + v * C;
  const uv = () => { const x = c.x - O[0], z = c.z - O[1]; return [x * C - z * S, x * S + z * C].map((q) => +q.toFixed(1)); };
  const turn = (tx, tz) => { const a = Math.atan2(tx - c.x, -(tz - c.z)) - c.yaw; return Math.atan2(Math.sin(a), Math.cos(a)); };
  const start = (a, to) => { g.place({ x: X(...a), z: Z(...a), yaw: Math.atan2(X(...to) - X(...a), -(Z(...to) - Z(...a))) }); g.sim(0.7, {}); };
  const drive = (W, most = 8) => {
    start(W[0], W[1]);
    let k = 1, t = 0, low = 1, up = -1;
    for (; t < 60 && k < W.length; t += 1 / 60) {
      const tx = X(...W[k]), tz = Z(...W[k]);
      if (Math.hypot(tx - c.x, tz - c.z) < 2.6) { k++; continue; }
      const e = turn(tx, tz);
      g.sim(1 / 60, { up: c.vx < most ? 0.7 : 0, left: Math.max(0, Math.min(1, -e * 3)), right: Math.max(0, Math.min(1, e * 3)) });
      up = Math.max(up, c.y); low = Math.min(low, c.y);
    }
    return { got: k, of: W.length, at: uv(), t: +t.toFixed(1), y: [+low.toFixed(2), +up.toFixed(2)] };
  };
  const out = { drives: {}, walls: [], roofs: [] };
  for (const [n, W] of Object.entries(DRIVES)) out.drives[n] = [drive(W), drive([...W].reverse())];
  for (const [a, to] of WALLS) {
    start(a, to);
    for (let t = 0; t < 4; t += 1 / 60) g.sim(1 / 60, { up: 1 });
    const q = uv(), d = Math.hypot(to[0] - a[0], to[1] - a[1]);
    out.walls.push({ from: a, to, at: q, through: ((q[0] - a[0]) * (to[0] - a[0]) + (q[1] - a[1]) * (to[1] - a[1])) / d > d * 0.8 });
  }
  for (const [u, v, y] of [[60, 8, 17.8], [10, 80, 14.2], [60, 62, 19.9]]) {
    start([u, v], [u + 1, v]); c.airborne = true; c.airTime = 0.5; c.hy = c.y = 24; g.sim(2.5, {});
    out.roofs.push([u, v, y, +c.y.toFixed(2)]);
  }
  return out;
}, { PLAN, DRIVES, WALLS });
for (const [n, L] of Object.entries(R.drives)) L.forEach((r, i) => { const ok = r.got === r.of; if (!ok) bad.push(n); console.log(ok ? 'ok  ' : 'STUCK', i ? 'back:' : '     ', n, ok ? `${r.t} s, floor ${r.y.join(' to ')}` : `${r.got} of ${r.of}, at ${r.at}, ${r.y}`); });
for (const w of R.walls) { if (w.through) bad.push('wall'); console.log(w.through ? 'THROUGH' : 'ok  ', 'a wall at full throttle from', w.from.join(','), 'to', w.to.join(','), 'stood at', w.at.join(',')); }
for (const [u, v, y, at] of R.roofs) { const ok = Math.abs(at - y) < 0.6; if (!ok) bad.push('roof'); console.log(ok ? 'ok  ' : 'WRONG', 'dropped on the roof at', u, v, 'stands at', at, 'of', y); }
await b.close();
console.log(bad.length ? `${bad.length} wrong` : 'all right');
process.exit(bad.length ? 1 : 0);
