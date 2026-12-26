// The ERM's entrance driven through (src/world/ermfront.js, tools/tartu/blender/erm.py): a robot goes in by the main doors, round the hall and
// out again, at its walls from both sides, is dropped on the roof over it, and drives off the roof's west edge, which is to fly as far as on
// the page of before (?blender=0, the flat front). In the house's frame: s along it, v across.
//   node tools/tartu/erm-test.mjs [port=5198] [q=<extra query>] [touch] [only=drives|jumps]      (dev server; a minute and a half, no drawing)
import { createRequire } from 'node:module';
import { ROOF, ermAt } from '../../src/world/ermroof.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const args = process.argv.slice(2), opt = (k, d) => (args.find((a) => a.startsWith(`${k}=`)) || `${k}=${d}`).slice(k.length + 1), touch = args.includes('touch'), only = opt('only', '');
const DRIVES = {
  'the forecourt, the doors, the hall, the corridor, the crossing hall': [[-176, -8], [-160, -2], [-138, 3], [-124, 3.2], [-116, 3.4], [-108, 2.4], [-97, 1], [-85, 0.6], [-73, 0.6], [-60, 0.6], [-49, 0.6]],
  'across the crossing hall': [[-50, -9], [-50, 2], [-50, 11]],
  'round the tickets, past the library': [[-116, 3.4], [-108, 5], [-97, 9.5], [-93.4, 16], [-90, 20.6], [-80, 20.4], [-77, 14], [-77, 5], [-83, 1.2], [-97, 1.6], [-108, 3], [-116, 3.4], [-126, 3.2]],
  'to the south window': [[-108, 4], [-98, 10], [-93.4, 18], [-91.4, 28]],
  'the west end of the hall': [[-98, 2], [-105, -2], [-107.4, -8.4]],
  'the cloakroom': [[-104, 2], [-97, -1.4], [-93.6, -7.6]],
  'along the glass, from the paved way to the south lawn': [[-176, -47], [-164, -34], [-146, -26], [-131, -8], [-126, 3], [-134, 12], [-150, 23], [-172, 34]],
};
// (at the funnel from outside, at the hall's from inside, the doors' glass, the tickets, the long walls from the lawn)
const WALLS = [[[-146, -10], [-132, -28]], [[-146, 10], [-140, 32]], [[-132, -1.6], [-112, -1.6]], [[-101, -8], [-122, -8]], [[-104, 6], [-104, 24]], [[-98, 10], [-78, 10]], [[-65, 1], [-65, -14]], [[-65, 0], [-65, 14]], [[-52, 0], [-34, 0]], [[-90, 2], [-90, 30]], [[-120, -56], [-120, -26]], [[-120, 58], [-120, 26]], [[-93.6, -7], [-93.6, -24]]];
const ROOFS = [[-150, 0], [-125, 4], [-92, 8], [-60, 0], [-166, -34], [-166, 34]];
const JUMPS = [[-6, 90], [12, 130], [-20, 160]];                      // (across the roof, km/h)
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), bad = [];
async function page(q) {
  const ctx = await b.newContext(touch ? { viewport: { width: 422, height: 195 }, hasTouch: true, isMobile: true } : { viewport: { width: 320, height: 180 } });
  await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
  const p = await ctx.newPage();
  p.on('pageerror', (e) => { bad.push(e.message); console.log('PAGE ERROR', e.message); });
  await p.goto(`http://127.0.0.1:${opt('port', '5198')}/?drive&nointro&city=tartu&xmas=0&gfx=low&${q}${opt('q', '') && '&' + opt('q', '')}`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 120000 });
  const [x, z] = ermAt(-190, -10);
  await p.evaluate(async ([x, z]) => { __game.renderer.render = () => {}; __game.place({ x, z, yaw: 1 }); await __game.world.loadAround(x, z, 520); }, [x, z]);
  await p.waitForFunction(([x, z]) => __game.erm.roofAt(x, z) > 0 && __game.jobs.pending < 1, ermAt(-100, 0), { timeout: 60000, polling: 100 });
  return p;
}
const FR = { O: ermAt(0, 0), U: [ermAt(1, 0)[0] - ermAt(0, 0)[0], ermAt(1, 0)[1] - ermAt(0, 0)[1]] };
const run = (p, o) => p.evaluate(({ O, U, DRIVES, WALLS, ROOFS, JUMPS }) => {
  const g = __game, c = g.car, V = [-U[1], U[0]], X = (s, v) => O[0] + U[0] * s + V[0] * v, Z = (s, v) => O[1] + U[1] * s + V[1] * v;
  const sv = () => { const x = c.x - O[0], z = c.z - O[1]; return [x * U[0] + z * U[1], x * V[0] + z * V[1]].map((q) => +q.toFixed(1)); };
  const turn = (tx, tz) => { const a = Math.atan2(tx - c.x, -(tz - c.z)) - c.yaw; return Math.atan2(Math.sin(a), Math.cos(a)); };
  const start = (a, to) => { g.place({ x: X(...a), z: Z(...a), y: g.world.groundAt(X(...a), Z(...a), 24.2), yaw: Math.atan2(X(...to) - X(...a), -(Z(...to) - Z(...a))) }); g.sim(0.7, {}); };
  const drive = (W, most = 7) => {
    start(W[0], W[1]);
    let k = 1, t = 0, low = 99, up = -1;
    for (; t < 60 && k < W.length; t += 1 / 60) {
      const tx = X(...W[k]), tz = Z(...W[k]);
      if (Math.hypot(tx - c.x, tz - c.z) < 2.2) { k++; continue; }
      const e = turn(tx, tz);
      g.sim(1 / 60, { up: c.vx < most ? 0.7 : 0, down: c.vx > most + 1.5 ? 0.5 : 0, left: Math.max(0, Math.min(1, -e * 3)), right: Math.max(0, Math.min(1, e * 3)) });
      up = Math.max(up, c.y); low = Math.min(low, c.y);
    }
    return { got: k, of: W.length, at: sv(), t: +t.toFixed(1), y: [+low.toFixed(2), +up.toFixed(2)] };
  };
  const out = { drives: {}, walls: [], roofs: [], jumps: [] };
  for (const [n, W] of Object.entries(DRIVES)) out.drives[n] = [drive(W), drive([...W].reverse())];
  for (const [a, to] of WALLS) {
    start(a, to);
    for (let t = 0; t < 4; t += 1 / 60) g.sim(1 / 60, { up: 1 });
    const q = sv(), d = Math.hypot(to[0] - a[0], to[1] - a[1]);
    out.walls.push({ from: a, to, at: q, through: ((q[0] - a[0]) * (to[0] - a[0]) + (q[1] - a[1]) * (to[1] - a[1])) / d > d * 0.85 });
  }
  const onRoof = (s, v, dir) => { start([s, v], [s + dir, v]); c.airborne = true; c.airTime = 0.5; c.hy = c.y = 40; g.sim(2.5, {}); };
  for (const [s, v] of ROOFS) { onRoof(s, v, 1); out.roofs.push([s, v, +c.y.toFixed(2)]); }
  for (const [v, kmh] of JUMPS) {
    onRoof(-120, v, -1); const from = +c.y.toFixed(2);
    c.vx = kmh / 3.6; let off = null, down = null;
    for (let t = 0; t < 12 && !down; t += 1 / 60) {
      const was = c.airborne; g.sim(1 / 60, { up: sv()[0] > -165 ? 1 : 0 });
      if (!was && c.airborne && sv()[0] < -160) off = [...sv(), +c.y.toFixed(2), +(c.vx * 3.6).toFixed(1)];
      if (off && !c.airborne && c.y < 30) down = [...sv(), +c.y.toFixed(2), +t.toFixed(2)];
    }
    out.jumps.push({ v, kmh, from, off, down });
  }
  return out;
}, { O: FR.O, U: FR.U, DRIVES: {}, WALLS: [], ROOFS: [], JUMPS: [], ...o });
const [now, was] = await Promise.all([
  page('').then((p) => run(p, { ...(only !== 'jumps' && { DRIVES, WALLS, ROOFS }), ...(only !== 'drives' && { JUMPS }) })),
  only === 'drives' ? null : page('blender=0').then((p) => run(p, { JUMPS })),
]);
for (const [n, L] of Object.entries(now.drives)) L.forEach((r, i) => { const ok = r.got === r.of; if (!ok) bad.push(n); console.log(ok ? 'ok  ' : 'STUCK', i ? 'back:' : '     ', n, ok ? `${r.t} s, floor ${r.y.join(' to ')}` : `${r.got} of ${r.of}, at ${r.at}, ${r.y}`); });
for (const w of now.walls) { if (w.through) bad.push('wall'); console.log(w.through ? 'THROUGH' : 'ok  ', 'a wall at full throttle from', w.from.join(','), 'to', w.to.join(','), 'stood at', w.at.join(',')); }
for (const [s, v, at] of now.roofs) { const y = ROOF(s), ok = Math.abs(at - y) < 0.6; if (!ok) bad.push('roof'); console.log(ok ? 'ok  ' : 'WRONG', 'dropped on the roof at', s, v, 'stands at', at, 'of', y.toFixed(2)); }
was?.jumps.forEach((a, i) => {
  const q = now.jumps[i], far = (j) => (j.off && j.down ? Math.hypot(j.down[0] - j.off[0], j.down[1] - j.off[1]) : 0), ok = far(a) > 20 && Math.abs(far(a) - far(q)) < 0.6;
  if (!ok) bad.push('jump'); console.log(ok ? 'ok  ' : 'WRONG', `a jump off the west edge at ${q.kmh} km/h, ${q.v} m across: ${far(q).toFixed(2)} m, ${far(a).toFixed(2)} m on the page of before; off at`, String(q.off), 'down at', String(q.down));
});
await b.close();
console.log(bad.length ? `${bad.length} wrong` : 'all right');
process.exit(bad.length ? 1 : 0);
