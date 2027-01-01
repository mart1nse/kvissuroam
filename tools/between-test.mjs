// The apron between Biķernieki's circuit and the speedway (Martin, 1 Jan 2027: "open up the barriers so you can drive between the events more freely"; tools/riga/between/README.md):
// a car drives from the circuit's start straight over the apron onto the shale and back, by several ways through each of the two openings, and nothing stops it; down the apron's whole length;
// what stands there falls when it is hit, and the hut does not.
//   node --import ./tools/draw-nothing.mjs tools/between-test.mjs [port=5198]        (vite dev server; Playwright; about a minute)
import { createRequire } from 'module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const PORT = (process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5), PLAN = JSON.parse(readFileSync(new URL('../src/world/riga/between-plan.json', import.meta.url)));
let bad = 0;
const check = (n, ok, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${n}${note ? `  (${note})` : ''}`); if (!ok) bad++; };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 480, height: 270 } }), p = await ctx.newPage(), errs = new Set();
p.on('pageerror', (e) => errs.add(e.message));
await p.goto(`http://127.0.0.1:${PORT}/?drive&nointro&linelog=0&gfx=low&riga=1&city=riga`, { waitUntil: 'domcontentloaded', timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
await p.evaluate(async () => { await __game.world.loadAround(7965, -1510, 300); __game.place({ x: 7960, z: -1500, yaw: 2.7 }); });
await p.waitForFunction(() => __game.between?.()?.done && __game.speedway?.()?.done && __game.bik?.()?.done, null, { timeout: 240000 });
const r = await p.evaluate(async (PLAN) => {
  const g = __game, car = g.car, [ox, oz, ax, az] = PLAN.frame, at = (a, c) => [ox + ax * a + az * c, oz + az * a - ax * c];
  // along the points by the keys, no faster than v; where it came to a stop or was thrown about, or nothing
  const drive = (pts, v) => {
    const [x0, z0] = pts[0], [x1, z1] = pts[1]; g.place({ x: x0, z: z0, yaw: Math.atan2(x1 - x0, -(z1 - z0)) }); g.sim(0.1, {}); car.vx = v;
    const line = []; for (let n = 1; n < pts.length; n++) { const [a, b] = [pts[n - 1], pts[n]], m = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1])); for (let j = 0; j < m; j++) line.push([a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m]); }
    let k = 0, slow = 0, hit = 0;            // (k: the metre of the line it is at; it looks 6 m ahead)
    for (let i = 0; i < 2400; i++) {
      const off = (n) => Math.hypot(line[n][0] - car.x, line[n][1] - car.z);
      for (let n = k; n < Math.min(line.length, k + 8); n++) if (off(n) < off(k)) k = n;
      if (k > line.length - 4) return hit > 3 ? `hit something, ${hit.toFixed(1)} m/s lost at once` : null;
      const [tx, tz] = line[Math.min(line.length - 1, k + 6)], dx = tx - car.x, dz = tz - car.z;
      const e = Math.atan2(Math.sin(Math.atan2(dx, -dz) - car.yaw), Math.cos(Math.atan2(dx, -dz) - car.yaw)), was = Math.hypot(car.vx, car.vy || 0);
      g.sim(1 / 60, { up: was < v ? 0.7 : 0, left: e < -0.03 ? Math.min(1, -e * 3) : 0, right: e > 0.03 ? Math.min(1, e * 3) : 0 });
      const now = Math.hypot(car.vx, car.vy || 0); hit = Math.max(hit, was - now); slow = now < 0.7 ? slow + 1 : 0;
      if (slow > 90) return `stands at ${car.x.toFixed(1)}, ${car.z.toFixed(1)} ${k} m along`;
    }
    return `not there after 40 s, at ${car.x.toFixed(1)}, ${car.z.toFixed(1)}, ${k} m along`;
  };
  const o = { ways: {}, along: {}, fell: [], firm: null };
  // the road's mouth: 7920,-1556 to 7929,-1537.7
  const mouth = (t) => [7920 + 9 * t, -1556 + 18.3 * t];
  for (const t of [0.15, 0.45, 0.72]) for (const s of [-1.8, 0, 1.8]) {
    const m = mouth(t), way = [[m[0] - 9, m[1] - 4.4], m, at(4, 6), at(18 + s, 15), at(20.4 + s, 24), at(20.4 + s, 36.3), at(20.4 + s, 42)];
    for (const [n, w] of [['in', way], ['out', [...way].reverse()]]) { const e = drive(w, 9); if (e) o.ways[`${n}, mouth ${t}, gate ${s}`] = e; }
  }
  for (const c of [7, 10, 12.5]) { const e = drive([at(8, c), at(60, c), at(110, c), at(128, 10.5), at(158, 11)], 16); if (e) o.along[c] = e; }
  return o;
}, PLAN);
check('circuit to shale and back through both openings, 18 ways', !Object.keys(r.ways).length, JSON.stringify(r.ways));
check('down the whole apron at 60 km/h, three ways', !Object.keys(r.along).length, JSON.stringify(r.along));
// ---- what falls: driven at square on
const f = await p.evaluate(async (PLAN) => {
  const g = __game, car = g.car, o = {};
  const at = (name, x, z, yaw, side = 1) => {
    const fx = Math.sin(yaw) * side, fz = Math.cos(yaw) * side;
    g.place({ x: x + fx * 9, z: z + fz * 9, yaw: Math.atan2(-fx, fz) }); g.sim(0.1, {}); car.vx = 13;
    for (let i = 0; i < 70; i++) g.sim(1 / 60, { up: 0.5 });
    o[name] = +((-fx) * (car.x - x) + (-fz) * (car.z - z)).toFixed(1);      // how far past it the car's middle is (behind the fence stands the circuit's own wall)
  };
  const B = PLAN.bays[Math.floor(PLAN.bays.length * 0.6)], T = (n) => PLAN.things.find((t) => t[0] === n);
  at('fence', B[1], B[2], B[3], -1);
  for (const n of ['ycab', 'portaloo', 'deckhut']) { const t = T(n); at(n, t[1], t[2], t[3], -1); }
  const t = PLAN.things.filter((q) => q[0] === 'whitepost').pop(); at('whitepost', t[1], t[2], Math.atan2(-PLAN.frame[3], PLAN.frame[2]), 1); const one = o.whitepost; at('whitepost', t[1], t[2], Math.atan2(-PLAN.frame[3], PLAN.frame[2]), -1); o.whitepost = Math.max(one, o.whitepost);
  return o;
}, PLAN);
for (const n of ['fence', 'ycab', 'portaloo', 'whitepost']) check(`${n} gives way`, f[n] > (n === 'fence' ? -1.5 : 0), `${f[n]} m past it`);
check('the hut stands', f.deckhut < 0, `${f.deckhut}`);
check('no errors on the page', !errs.size, [...errs].slice(0, 3).join(' | '));
await b.close();
console.log(bad ? `${bad} do not hold` : 'all hold');
process.exit(bad ? 1 : 0);
