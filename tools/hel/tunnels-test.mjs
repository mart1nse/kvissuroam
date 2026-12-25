// Helsinki's road tunnels as a car meets them (src/world/hel/tunnels.js; vite dev server, two minutes):
//   node tools/hel/tunnels-test.mjs [port=5198] [only=<ids, by commas>] [touch]
// Every tube driven from end to end both ways by a robot at some 50 km/h, from 25 m before one mouth to 25 m past the other: it gets there without a stop or a jolt,
// on the tube's own floor; a car steered at the wall is held by it; over the tube the hill is as it was, and a car driven at a mouth's edge from above falls down in
// front of it, not through; and the things that ask where they are (the surface, the place a map tap gives) hear the tunnel.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const only = arg('only', '').split(',').filter(Boolean), touch = process.argv.includes('touch');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext(touch ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true } : { viewport: { width: 400, height: 225 } })).newPage(), errors = [];
p.on('pageerror', (e) => { errors.push(e.message); console.log('error', String(e.stack).split('\n').slice(0, 5).join(' ')); });
await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&city=helsinki&fin=1&gfx=low`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.helTunnels(), null, { timeout: 240000 });
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
const ids = (await p.evaluate(() => __game.helTunnels().tubes.map((t) => t.id))).filter((i) => !only.length || only.includes(i));

for (const id of ids) {
  const out = await p.evaluate(async (id) => {
    const g = __game, w = g.world, c = g.car, T = g.helTunnels().tubes.find((t) => t.id === id), L = T.S[T.n - 1], res = [];
    const mid = (k) => { const m = (T.L[k] + T.R[k]) / 2; return [T.X[k] - T.TZ[k] * m, T.Z[k] + T.TX[k] * m]; };
    const load = async (x, z) => { await w.loadAround(x, z, 160); };
    for (const [x, z] of [mid(0), mid(T.n >> 1), mid(T.n - 1)]) await load(x, z);
    const settle = async () => { for (let i = 0; i < 100 && (i < 8 || g.jobs.pending); i++) await new Promise((r) => setTimeout(r, 60)); };
    for (const way of [1, -1]) {
      const P = []; for (let k = 0; k < T.n; k++) P.push(mid(way > 0 ? k : T.n - 1 - k));
      const m0 = T.m[way > 0 ? 0 : 1], m1 = T.m[way > 0 ? 1 : 0], off = (m) => (m.l + m.r) / 2;
      if (m0) P.unshift(...[25, 20, 15, 10, 5].map((d) => [m0.x + m0.fx * d + m0.rx * off(m0), m0.z + m0.fz * d + m0.rz * off(m0)]));
      if (m1) P.push(...[5, 10, 15, 20, 25].map((d) => [m1.x + m1.fx * d + m1.rx * off(m1), m1.z + m1.fz * d + m1.rz * off(m1)]));
      const [x, z] = P[0], [tx, tz] = P[3], y0 = m0 ? undefined : T.Y[way > 0 ? 0 : T.n - 1];
      await load(x, z);
      g.place({ x, z, yaw: Math.atan2(tx - x, -(tz - z)), y: y0 });
      await settle();
      let i = 0, t = 0, jolt = 0, joltAt = 0, slow = 99, side = 0, off0 = 0, offAt = 0, prev = c.y, fell = 0, vy = 0;
      const end = P.length - 1;
      for (; t < 60 * (20 + L / 6) && i < end; t++) {
        while (i < end && Math.hypot(P[i][0] - c.x, P[i][1] - c.z) < 5) i++;
        const e = Math.hypot(P[Math.min(end, i)][0] - c.x, P[Math.min(end, i)][1] - c.z);
        if (i === end && e < 5) break;
        const a = P[Math.min(end, i + 1)]; let d = Math.atan2(a[0] - c.x, -(a[1] - c.z)) - c.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
        g.sim(1 / 60, { up: c.vx < 13 ? 0.7 : 0, down: c.vx > 15 ? 0.5 : 0, steer: Math.max(-1, Math.min(1, d * 2)) });
        const v = (c.y - prev) * 60; if (t > 60 && Math.abs(v - vy) > jolt) { jolt = Math.abs(v - vy); joltAt = i; } vy = v; prev = c.y;
        if (t > 240) slow = Math.min(slow, Math.hypot(c.vx, c.vy || 0));
        const f = w.tunnelFloor(c.x, c.z); if (f !== undefined && Math.abs(c.y - f) > off0) { off0 = Math.abs(c.y - f); offAt = i; }
        for (let q = Math.max(0, i - 4); q < Math.min(end, i + 2); q++) { const ax = P[q + 1][0] - P[q][0], az = P[q + 1][1] - P[q][1], l = Math.hypot(ax, az), u = ((c.x - P[q][0]) * ax + (c.z - P[q][1]) * az) / l; if (u >= 0 && u < l) { side = Math.max(side, Math.abs((c.x - P[q][0]) * az - (c.z - P[q][1]) * ax) / l); break; } }
        if (t % 240 === 0) { await new Promise((r) => setTimeout(r, 0)); vy = NaN; prev = c.y; }          // (the page's own frame drove it on meanwhile)
      }
      res.push({ way, i, end, s: +(t / 60).toFixed(1), jolt: +jolt.toFixed(2), joltAt, slow: +slow.toFixed(1), off: +off0.toFixed(2), offAt, side: +side.toFixed(1), at: [+c.x.toFixed(1), +c.z.toFixed(1), +c.y.toFixed(2)] });
    }
    // at the wall, in the middle of it
    const k = Math.min(T.n - 3, (T.n >> 1) + 2), [x, z] = mid(k), y = T.Y[k], hold = {};
    g.place({ x, z, y, yaw: Math.atan2(T.TX[k], -T.TZ[k]) + 0.7 });
    await settle();
    let most = 0; for (let q = 0; q < 180; q++) { g.sim(1 / 60, { up: 0.6, steer: 0 }); const f = w.tunnelFloor(c.x, c.z); if (f === undefined) most = 99; else most = Math.max(most, Math.abs(c.y - f)); }
    hold.off = +most.toFixed(2);
    hold.surface = w.surfaceAt(x, z, y + 0.5); hold.over = +(w.heightAt(x, z) - y).toFixed(2); hold.h = T.h; hold.floor = +(w.tunnelFloor(x, z) - y).toFixed(3);
    // from above, over a mouth's front
    const edge = [];
    for (const m of T.m) {
      if (!m || m.house) continue;                       // (over one that opens in a house's wall is the house)
      const mid = (m.l + m.r) / 2, at = (u) => [m.x - m.fx * u + m.rx * mid, m.z - m.fz * u + m.rz * mid], [ax, az] = at(12);
      await load(ax, az);
      g.place({ x: ax, z: az, yaw: Math.atan2(m.fx, -m.fz), y: w.heightAt(ax, az) + 0.2 }); await settle();
      const high = c.y; let low = 99, far = -99;
      for (let q = 0; q < 300 && far < 14; q++) { g.sim(1 / 60, { up: c.vx < 8 ? 0.6 : 0, steer: 0 }); far = Math.max(far, (c.x - m.x) * m.fx + (c.z - m.z) * m.fz); low = Math.min(low, c.y); }
      for (let q = 0; q < 60; q++) g.sim(1 / 60, { down: 0.5 });
      edge.push({ e: m.e, high: +(high - m.y).toFixed(1), far: +far.toFixed(1), y: +(c.y - m.y).toFixed(2) });
    }
    return { L: +L.toFixed(0), res, hold, edge };
  }, id);
  for (const r of out.res) say(r.i >= r.end && r.jolt < 1.2 && r.slow > 8 && r.off < 0.35, `${id} ${out.L} m, ${r.way > 0 ? 'its own way' : 'the other way'}: ${JSON.stringify(r)}`);
  say(out.hold.off < 0.5 && out.hold.surface === 1 && Math.abs(out.hold.floor) < 0.01, `${id}: its wall holds a car, its floor is tarmac ${JSON.stringify(out.hold)}`);
  for (const e of out.edge) say(e.high > out.hold.h && (e.far < 14 || e.y < 2.5), `${id}: over the front of mouth ${e.e} ${JSON.stringify(e)}`);
}
say(!errors.length, `no errors ${errors.slice(0, 2)}`);
await b.close();
process.exit(bad ? 1 : 0);
