// The posts, lamps, boxes and boards that give way in Riga and Helsinki (src/world/loosecut.js, `guests` in src/world/props.js), driven at on a page (dev server):
//   node --import ./tools/draw-nothing.mjs tools/loose/drive-test.mjs city=riga|helsinki [port=5198] [n=12] [at=x,z ...] [touch] [shots=<dir>, without draw-nothing]
// At each spot the n nearest are driven at with 50 km/h from the side that is free: each has to fall, take less than all of the car's speed, and come to rest
// near the ground; and what was knocked over still lies there when its place is built again. A minute or two a city.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const city = arg('city', 'riga'), touch = process.argv.includes('touch'), N = +arg('n', 8), shots = arg('shots', '');
const SPOTS = { riga: [[600, 900], [7969, -1464], [472, 521], [1414, -1921], [2766, 1923], [-98, 1113], [-1113, -389], [7916, -2143]], helsinki: [[-214, 9850], [480, 10192], [6617, 564], [5657, 739], [-5752, 4731], [-1152, 7623], [6122, 422], [-4775, -6403]] };
const given = process.argv.filter((a) => a.startsWith('at=')).map((a) => a.slice(3).split(',').map(Number)), spots = given.length ? given : SPOTS[city];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: shots ? { width: 960, height: 540 } : { width: 400, height: 225 } })).newPage(), errors = [];
p.on('pageerror', (e) => { errors.push(e.message); console.log('error', String(e.stack).split('\n').slice(0, 5).join(' ')); });
p.on('console', (m) => { if (/stand firm/.test(m.text())) { errors.push(m.text()); console.log(m.text()); } });
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=${city}${city === 'riga' ? '&riga=1' : ''}&gfx=${shots ? 'high' : 'low'}`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
for (const [x, z] of spots) {
  const r = await p.evaluate(async ([x, z, N]) => {
    const g = __game, c = g.car, w = g.world, P = g.props(), wait = (ms) => new Promise((r) => setTimeout(r, ms));
    const go = async (x, z, yaw) => { await w.loadAround(x, z, 160); g.place({ x, z, yaw }); for (let i = 0; i < 300 && (i < 15 || g.jobs.pending); i++) await wait(100); };
    await go(x, z, 0);
    const all = P.given(), near = all.filter((e) => !e.gone).map((e) => [Math.hypot(e.x - x, e.z - z), e]).sort((a, b) => a[0] - b[0]).slice(0, N).map((q) => q[1]), out = [];
    for (const e of near) {
      if (e.gone) continue;
      // the freest way at it: least in the way over 12 m
      const ways = [];
      for (let k = 0; k < 24; k++) {
        const a = k * Math.PI / 12, ux = Math.cos(a), uz = Math.sin(a);
        let free = 0;
        for (let d = 1.6; d < 13; d += 0.5) { if (w.sdfAt(e.x - ux * d, e.z - uz * d) < 1.25 || Math.abs(w.floorAt(e.x - ux * d, e.z - uz * d, e.y + 1) - e.y) > 0.5) break; free = d; }
        if (free > 5) ways.push([free, ux, uz]);
      }
      ways.sort((a, b) => b[0] - a[0]);
      // (a rail, a wall or a parked car may stand between all the same: then from another side; near: how near the car came to it)
      let v0 = 0, near = 99, v2 = 0, v1 = 0;
      for (let t = 0; t < 8 && t < ways.length && !e.gone && near > 1.15; t++) {
        const [free, ux, uz] = ways[Math.floor(t * ways.length / Math.min(8, ways.length))], back = Math.min(free, 11);
        g.place({ x: e.x - ux * back, z: e.z - uz * back, yaw: Math.atan2(ux, -uz), y: w.floorAt(e.x - ux * back, e.z - uz * back, e.y + 1) });
        g.step({}, 10); c.vx = 50 / 3.6;
        for (let k = 0; k < 90 && !e.gone; k++) { v0 = c.vx; g.step({}, 1); near = Math.min(near, Math.hypot(c.x - e.x, c.z - e.z)); }
        v1 = c.vx; g.step({}, 5); v2 = c.vx;
      }
      if (!e.gone && near > 1.15) { out.push({ id: e.id, skip: 1 }); continue; }
      if (window.__shot) await window.__shot(e.id);
      for (let i = 0; i < 700 && P.moving(); i++) { c.vx *= 0.9; c.vy *= 0.9; g.step({}, 1); }
      const bodies = P.bodies(e.id), far = bodies.map((q) => +(q.p[1] - w.floorAt(q.p[0], q.p[2], q.p[1] + 1)).toFixed(2));
      out.push({ id: e.id, near: +near.toFixed(1), fell: e.gone, mass: e.mass, before: +(v0 * 3.6).toFixed(0), after: +(Math.min(v1, v2) * 3.6).toFixed(0), pieces: bodies.length, over: far, thrown: +Math.max(0, ...bodies.map((q) => Math.hypot(q.p[0] - e.x, q.p[2] - e.z))).toFixed(1), rest: !P.moving(), up: bodies.some((q) => q.ax && Math.abs(q.ax[1]) > 0.8) });
    }
    return { all: all.length, out };
  }, [x, z, N]);
  for (const e of r.out) if (e.skip) console.log(`--    ${e.id} no room`); else say(e.fell && e.after > e.before * 0.35 && e.pieces && e.over.every((h) => h > -0.4 && h < 2.5) && e.rest && !e.up, JSON.stringify(e));
  // gone from here and back: they lie where they came to rest
  const ids = r.out.filter((e) => e.fell).map((e) => e.id);
  const kept = await p.evaluate(async ([x, z, ids]) => {
    const g = __game, P = g.props(), wait = (ms) => new Promise((r) => setTimeout(r, ms)), was = ids.map((id) => P.bodies(id).map((q) => q.p));
    g.place({ x: x + 2600, z: z + 300, yaw: 0 }); for (let i = 0; i < 60; i++) await wait(100);
    const left = P.given().filter((e) => ids.includes(e.id)).length;
    await g.world.loadAround(x, z, 160); g.place({ x, z, yaw: 0 }); for (let i = 0; i < 300 && (i < 15 || g.jobs.pending); i++) await wait(100);
    let off = 0, miss = 0; ids.forEach((id, i) => { const now = P.bodies(id); if (now.length !== was[i].length) miss++; else now.forEach((q, k) => { off = Math.max(off, Math.hypot(q.p[0] - was[i][k][0], q.p[1] - was[i][k][1], q.p[2] - was[i][k][2])); }); });
    return { left, miss, off: +off.toFixed(2) };
  }, [x, z, ids]);
  say(!kept.miss && kept.off < 0.05, `${x},${z}: ${r.all} give way round there; gone and back ${JSON.stringify(kept)}`);
}
say(!errors.length, `no errors ${errors.slice(0, 2)}`);
await b.close();
process.exit(bad ? 1 : 0);
