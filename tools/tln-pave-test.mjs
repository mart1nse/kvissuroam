// Tallinn's real pavements and kerbs (src/world/tln/pave.js, tools/tln/pave.py; behind ?fin=1). On a dev server, two minutes:
//   node tools/tln-pave-test.mjs [port=5198]
// - the ground is up by the kerb's height behind a kerb, level on the carriageway and where the kerb is let down;
// - what is drawn is the ground the wheels stand on;
// - a car driven slowly over the kerbs of several streets comes up on the pavement; it is not stopped or thrown;
// - the pavements left behind go, and `&pave=0` and a plain page have none.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const port = +(process.argv.find((a) => a.startsWith('port=')) || 'port=5198').slice(5);
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await (await b.newContext({ viewport: { width: 480, height: 270 } })).newPage();
const errors = [];
let bad = 0;
const say = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); };
p.on('pageerror', (e) => errors.push(e.message));
const open = async (q) => {
  await p.goto(`http://127.0.0.1:${port}/?drive&nointro&city=tallinn&xmas=0&gfx=low${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car && __game.race?.()?.track, null, { timeout: 240000 });
};
const settle = (n) => p.waitForFunction((n) => { const i = __game.pave().info(); return i.built >= n && i.built === i.tiles && !i.easing; }, n, { timeout: 120000 });
await open('&fin=1');
await p.evaluate(() => __game.place({ x: -5560, z: 2792, yaw: Math.PI / 2 }));
await settle(6);
const r = await p.evaluate(async () => {
  const W = __game.world, g = __game, out = { cars: [], places: [] }, raw = (x, z) => W.heightAt(x, z) - W.kerbAt(x, z);
  // from a street's middle to its side: the first rise on the way
  const kerb = (x, z, dx, dz) => { for (let r = 1; r < 9; r += 0.01) if (W.kerbAt(x + dx * r, z + dz * r) > 0.05) return r; return 0; };
  const places = [], roads = [...W.vectors.roads];
  for (const q of roads) {
    if (q.w < 3 || places.length >= 14) continue;
    for (let i = 1; i < q.pts.length; i++) {
      const [ax, az] = q.pts[i - 1], [bx, bz] = q.pts[i], l = Math.hypot(bx - ax, bz - az), mx = (ax + bx) / 2, mz = (az + bz) / 2;
      if (l < 14 || Math.hypot(mx + 5560, mz - 2792) > 220) continue;
      const nx = -(bz - az) / l, nz = (bx - ax) / l;
      for (const s of [1, -1]) {
        const r = kerb(mx, mz, nx * s, nz * s);
        if (r < 2.2 || W.kerbAt(mx + nx * s * (r + 0.5), mz + nz * s * (r + 0.5)) < 0.1 || W.kerbAt(mx + nx * s * (r + 1.3), mz + nz * s * (r + 1.3)) < 0.1) continue;        // (room for a car before it and on it)
        places.push({ x: mx, z: mz, dx: nx * s, dz: nz * s, r });
        out.places.push([+r.toFixed(2), +W.kerbAt(mx + nx * s * (r + 0.5), mz + nz * s * (r + 0.5)).toFixed(3), +Math.max(W.kerbAt(mx, mz), W.kerbAt(mx + nx * s * (r - 0.06), mz + nz * s * (r - 0.06))).toFixed(3)]);
        break;
      }
    }
  }
  // (a few streets are so narrow that a post or the house stops the nose first)
  for (const q of places) {
    g.place({ x: q.x, z: q.z, yaw: Math.atan2(q.dx, -q.dz) + 0.9 }); g.sim(0.8, {});
    const c = g.car;
    let most = 0, top = 0, slow = 99, tilt = 0, on = 0;
    for (let i = 0; i < 300; i++) {
      g.sim(1 / 60, { up: c.vx < 4 ? 0.5 : 0 });
      for (const [f, s] of [[1.3, 0.75], [1.3, -0.75]]) if (W.kerbAt(c.x + Math.sin(c.yaw) * f + Math.cos(c.yaw) * s, c.z - Math.cos(c.yaw) * f + Math.sin(c.yaw) * s) > 0.1) top = Math.max(top, 0.12);
      most = Math.max(most, c.y - raw(c.x, c.z)); if (top && on++ < 12) slow = Math.min(slow, c.vx);           // (after that a house may stand before it)
      tilt = Math.max(tilt, Math.abs(c.roll || 0), Math.abs(c.pitch || 0));
      if ((c.x - q.x) * q.dx + (c.z - q.z) * q.dz > q.r + 0.6) break;
    }
    out.cars.push([top, +most.toFixed(3), slow === 99 ? null : +slow.toFixed(1), +tilt.toFixed(2)]);
  }
  return out;
});
await p.evaluate(() => __game.place({ x: -5560, z: 2792, yaw: Math.PI / 2 }));
await settle(6);
const d = await p.evaluate(() => {
  const W = __game.world, off = [];
  let n = 0;
  for (const m of __game.scene.getObjectByName('pavements').children) {
    const P = m.geometry.attributes.position, L = m.geometry.attributes.aLayer;
    const I = m.geometry.index;
    for (let t = 0; t < I.count; t += 21) {
      const [a, b, c] = [I.getX(t), I.getX(t + 1), I.getX(t + 2)];
      if (L.getX(a) === 6 || m.geometry.attributes.normal.getY(a) < 0.99) continue;
      if (Math.abs((P.getX(b) - P.getX(a)) * (P.getZ(c) - P.getZ(a)) - (P.getZ(b) - P.getZ(a)) * (P.getX(c) - P.getX(a))) < 0.2) continue;       // (a sliver on the kerb's own 3 cm of face)
      const x = (P.getX(a) + P.getX(b) + P.getX(c)) / 3 + m.position.x, z = (P.getZ(a) + P.getZ(b) + P.getZ(c)) / 3 + m.position.z, e = (P.getY(a) + P.getY(b) + P.getY(c)) / 3 - W.heightAt(x, z);
      n++;
      if (e < -0.02 || e > 0.05) off.push([+x.toFixed(1), +z.toFixed(1), +e.toFixed(3)]);
    }
  }
  return { n, off: off.length, ex: off.slice(0, 5), info: __game.pave().info() };
});
say(r.places.length >= 6 && r.places.every((q) => q[1] > 0.1 && q[1] < 0.13 && q[2] < 0.03), `${r.places.length} kerbs: the pavement up behind each, the street beside it level ${JSON.stringify(r.places)}`);
say(r.cars.filter((q) => q[0]).length >= r.cars.length * 0.7, `a car at 4 m/s gets its front wheels up on ${r.cars.filter((q) => q[0]).length} of ${r.cars.length}`);
say(r.cars.every((q) => q[1] < 0.4 && q[3] < 0.25), `and is not thrown: ${Math.max(...r.cars.map((q) => q[1]))} m up at most, ${Math.max(...r.cars.map((q) => q[3]))} rad of lean`);
say(r.cars.every((q) => q[2] === null || q[2] > 1), `nor stopped: ${Math.min(...r.cars.filter((q) => q[2] !== null).map((q) => q[2]))} m/s at the slowest ${JSON.stringify(r.cars)}`);
say(d.n > 500 && d.off < d.n * 0.02, `what is drawn lies on what the wheels stand on: ${d.off} of ${d.n} triangles off ${JSON.stringify(d.ex)}`);
await p.evaluate(() => __game.place({ x: -4000, z: 2737, yaw: 0 }));
await p.waitForTimeout(4000);
say(await p.evaluate(() => __game.pave().info().tiles === 0), 'left behind, they go');
await open('&fin=1&pave=0');
say(await p.evaluate(async () => { await __game.world.loadAround(-5560, 2792, 200); return !__game.pave() && __game.world.kerbAt(-5574, 2796) === 0; }), '&pave=0 has none');
await open('');
say(await p.evaluate(() => !__game.pave()), 'nor has a plain page');
say(!errors.length, `page errors: ${errors.slice(0, 3).join(' | ') || 'none'}`);
await b.close();
process.exit(bad ? 1 : 0);
