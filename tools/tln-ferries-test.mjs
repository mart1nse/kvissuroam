// The two ferries at Tallinn's passenger port and the quay between them (src/world/tln/ferries.js), driven at with a car. On a dev
// server, about a minute:
//   node tools/tln-ferries-test.mjs [port=5198]
// - the quay carries a car at its own height right to its edge, and there is water outside the wall;
// - the lanes along both ships, past the ramp and over the yard are open; each ship's side, a tower, a trailer stop a car;
// - the ramp is driven up to the gate before Megastar's bow and down again; nobody gets under its low end or over the gate.
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const PLAN = JSON.parse(readFileSync(new URL('../src/world/tln/ferryplan.json', import.meta.url)));
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
let bad = 0;
const errors = [], say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const p = await (await b.newContext({ viewport: { width: 320, height: 180 } })).newPage();
p.on('pageerror', (e) => errors.push(e.message));
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=tallinn&xmas=0&gfx=low`);
await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 120000 });
await p.evaluate(() => { __game.place({ x: -4345, z: 2205, yaw: 0 }); return __game.world.loadAround(-4345, 2130, 330); });
await p.waitForFunction(() => { const i = __game.ferries?.()?.info?.(); return i && i.done === 3 && i.solid && __game.jobs.pending < 1; }, null, { timeout: 120000 });

const flat = await p.evaluate((P) => {
  const w = __game.world, bad = [], W = P.water;
  let n = 0;
  for (let i = 0; i < W.length - 1; i++) {
    const dx = W[i + 1][0] - W[i][0], dz = W[i + 1][1] - W[i][1], l = Math.hypot(dx, dz), nx = -dz / l, nz = dx / l;       // (inland)
    for (let a = 3; a < l - 3; a += 1.5) {
      const x = W[i][0] + (dx / l) * a, z = W[i][1] + (dz / l) * a;
      for (const e of [0.2, 1.5, 3, 4.5, 5.5]) { n++; const y = w.groundAt(x + nx * e, z + nz * e, 5, 5); if (Math.abs(y - P.top) > 0.09) bad.push([+(x + nx * e).toFixed(1), +(z + nz * e).toFixed(1), e, +y.toFixed(2)]); }
      const ox = x - nx * 0.6, oz = z - nz * 0.6;
      let on = false; for (let k = 0, j = P.apron.length - 1; k < P.apron.length; j = k++) { const A = P.apron[k], B = P.apron[j]; if (A[1] > oz !== B[1] > oz && ox < A[0] + ((B[0] - A[0]) * (oz - A[1])) / (B[1] - A[1])) on = !on; }
      if (!on) { n++; const y = w.heightAt(ox, oz); if (y > 0.3) bad.push(['wet', +ox.toFixed(1), +oz.toFixed(1), +y.toFixed(2)]); }
    }
  }
  return { n, k: bad.length, bad: bad.slice(0, 8) };
}, PLAN);
say(flat.k === 0, `${flat.n} places along the quay's edge, ${flat.k} wrong ${JSON.stringify(flat.bad)}`);

// along the points of `way` at most v m/s for `secs`: how far short of its end the car's middle stays, and its heights
const go = (list) => p.evaluate((list) => {
  const g = __game, c = g.car, out = {};
  for (const [name, way, secs, v = 9] of list) {
    const yaw0 = Math.atan2(way[1][0] - way[0][0], -(way[1][1] - way[0][1]));
    g.place({ x: way[0][0], z: way[0][1], yaw: yaw0, ...(way[0][2] ? { y: way[0][2] } : {}) }); g.sim(0.5, {});
    let k = 1, slow = 0, was = c.yaw, high = c.y, low = c.y, t = 0; const end = way[way.length - 1];
    for (; t < secs * 60; t++) {
      while (k < way.length - 1 && Math.hypot(way[k][0] - c.x, way[k][1] - c.z) < 7) k++;
      const want = Math.atan2(way[k][0] - c.x, -(way[k][1] - c.z)), turn = (c.yaw - was) * 60, d = Math.atan2(Math.sin(want - c.yaw), Math.cos(want - c.yaw)) - turn * 0.35;       // (where it will point in a third of a second)
      was = c.yaw;
      g.sim(1 / 60, { up: c.vx < v ? 0.9 : 0, down: c.vx > v + 1.5 ? 0.4 : 0, left: d < -0.03, right: d > 0.03 });
      high = Math.max(high, c.y); low = Math.min(low, c.y);
      if (k === way.length - 1 && Math.hypot(end[0] - c.x, end[1] - c.z) < 2) break;
      if (t > 90 && Math.abs(c.vx) < 0.6 && ++slow > 90) break;
    }
    out[name] = { left: +Math.hypot(end[0] - c.x, end[1] - c.z).toFixed(1), x: +c.x.toFixed(1), z: +c.z.toFixed(1), y: +c.y.toFixed(2), high: +high.toFixed(2), low: +low.toFixed(2), s: +(t / 60).toFixed(1) };
  }
  return out;
}, list);
const R = PLAN.ramp.pts, up = R.filter((_, i) => i % 3 === 0).map((q) => [q[0], q[1]]), end = R[R.length - 1], foot = [R[0][0] + 1, R[0][1] + 14];
const ways = {
  silja: [[[-4420.4, 2143.2], [-4254, 1964.6]], 45], megastar: [[[-4246.5, 1976], [-4304.7, 2104.9], [-4314.2, 2131.4], [-4328, 2154.8]], 40], yard: [[[-4392, 2190], [-4350, 2208], [-4300, 2236], [-4262, 2240]], 30],
  under: [[[-4345, 2233], [-4305, 2233]], 14], up: [[foot, ...up, [end[0], end[1]]], 40, 11], fast: [[foot, ...up, [end[0], end[1]]], 40, 24], down: [[[end[0] - 2, end[1] + 5, 11.2], ...up.slice(1, -2).reverse(), foot], 40, 9],
};
const w = await go(Object.entries(ways).map(([k, a]) => [k, ...a]));
for (const k of ['silja', 'megastar', 'yard', 'under']) say(w[k].left < 2.5 && w[k].high < 3.4 && w[k].low > 1.5, `${k}: the way is open ${JSON.stringify(w[k])}`);
for (const k of ['up', 'fast']) say(w[k].left < 6 && w[k].y > 10.9 && w[k].y < 12.2, `${k} the ramp to the gate: ${JSON.stringify(w[k])}`);
say(w.down.left < 2.5 && w.down.y < 3.2, `down the ramp: ${JSON.stringify(w.down)}`);
// driven straight at: [from, at], seconds, and half the thing's depth that way: the car's middle ends that far and its nose (2.2 m) off, a metre more at most
const S = PLAN.ships, side = (n, a, off) => { const [x, z, yaw] = S[n], c = Math.cos(yaw), s = Math.sin(yaw); return [x + c * a + s * off, z - s * a + c * off]; };
const hits = {
  megastarSide: [side('megastar', -70, 26), side('megastar', -70, 0), 12, 15.45], siljaSide: [side('silja', -18, -26), side('silja', -18, 0), 12, 16.3],
  tower: [[-4316, 2140], [-4323, 2138], 8, 1.3], trailer: [[-4345, 2243], [-4352.2, 2231], 10, 1.4], lowEnd: [[-4312, 2262], [-4325.4, 2262], 10, 3.9], lift: [[-4336, 2112], [-4329.8, 2102.6], 8, 3.5],
};
const h = await go(Object.entries(hits).map(([k, [a, q, s]]) => [k, [a, q], s, 6]));
for (const [k, [, , , half]] of Object.entries(hits)) say(h[k].left > half + 1.7 && h[k].left < half + 3.3 && h[k].high < 3.6, `${k} stops a car ${h[k].left} m from its middle: ${JSON.stringify(h[k])}`);
say(!errors.length, `no errors ${errors.slice(0, 3).join(' | ')}`);
await b.close();
console.log(bad ? `${bad} FAILED` : 'all fine');
process.exit(bad ? 1 : 0);
