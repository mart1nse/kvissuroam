// Pictures of a car going into the Pirita lap's giving tyre walls and the bridge's bollards (Martin 1 Dec 2026):
//   node tools/tyre-wall-shots.mjs <out dir> [case,...] [port = 5173]
// cases: meri (Merivälja, 4 deep), meri3 (3 deep), raiduri (Kloostrimetsa, 4 deep), rummu (1 deep), bollard (bridge).
// Needs the vite dev server and Playwright. Each case: the car put on the road short of the wall, aimed in at an angle,
// set going; pictures from beside at moments of the car's own clock, the wall's state printed; then the garage.
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const out = process.argv[2], which = (process.argv[3] || 'meri,raiduri,rummu,bollard').split(','), port = process.argv[4] || 5173;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await b.newPage({ viewport: { width: 960, height: 540 }, deviceScaleFactor: 1 });
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${port}/?drive&nointro&tln=1&city=tallinn`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.pirita(), null, { timeout: 240000 });
await p.waitForTimeout(3000);
const CASES = {
  meri: { wall: 'meri', k: 22, angle: 35, kmh: 70, back: 9 },
  meri3: { wall: 'meri', k: 110, angle: 25, kmh: 90, back: 9 },
  raiduri: { wall: 'raiduri', k: 5, angle: 70, kmh: 55, back: 9 },
  rummu: { wall: 'rummu', k: 120, angle: 20, kmh: 100, back: 9 },
  bollard: { bollard: 3, kmh: 60 },
};
for (const name of which) {
  const C = CASES[name];
  // where the car goes, where it aims, where the camera looks from
  const plan = await p.evaluate(async (C) => {
    const P = __game.pirita(), { roadSideOf } = await import('/src/world/tln/tyrewear.js');
    if (C.bollard !== undefined) {
      // (the bridge's bollards build with the bridge: go there first)
      const at = P.at, s = P.sild;
      return { bollard: true };
    }
    const w = C.wall === 'meri' ? P.meriTyres.wall : C.wall === 'raiduri' ? P.raiduri.wall : P.kurv.wall;
    const side = C.wall === 'raiduri' ? -1 : 1;
    const F = w[C.k], [rx, rz] = roadSideOf(w, C.k, side);       // towards the road
    const a = w[Math.max(0, C.k - 1)], b2 = w[Math.min(w.length - 1, C.k + 1)], l = Math.hypot(b2[0] - a[0], b2[1] - a[1]);
    const ux = (b2[0] - a[0]) / l, uz = (b2[1] - a[1]) / l;
    // aim: into the wall (-r) at `angle` off the wall's way, going along it the way it runs
    const an = (C.angle * Math.PI) / 180, dx = ux * Math.cos(an) - rx * Math.sin(an), dz = uz * Math.cos(an) - rz * Math.sin(an);
    const x = F[0] - dx * C.back, z = F[1] - dz * C.back;
    return { x, z, yaw: Math.atan2(dx, -dz), F, cam: [F[0] + rx * 9 + ux * 7, 0, F[1] + rz * 9 + uz * 7] };
  }, C);
  if (plan.bollard) {
    // the bridge: place the car there, wait for it to build, then aim at a bollard
    await p.evaluate(async () => { const s = __game.pirita().at; const q = [-805, -333]; await __game.world.loadAround(q[0], q[1], 400); __game.place({ x: q[0], z: q[1], yaw: 0.8 }); });
    await p.waitForFunction(() => __game.pirita().sild.bollards.length > 0, null, { timeout: 240000 });
    Object.assign(plan, await p.evaluate((C) => {
      const B = __game.pirita().sild.bollards[0], q = B.list[C.bollard];
      // the lap point nearest it: the road's way and the way to the road
      const L = __game.pirita().at;
      let best = 1e9, bs = 0;
      for (let s = 0; s < 6000; s += 2) { const p = L(s); const d = Math.hypot(p[0] - q.x0, p[1] - q.z0); if (d < best) { best = d; bs = s; } }
      const p0 = L(bs - 1), p1 = L(bs + 1), l = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]), ux = (p1[0] - p0[0]) / l, uz = (p1[1] - p0[1]) / l;
      const c = L(bs), tx = c[0] - q.x0, tz = c[1] - q.z0, tl = Math.hypot(tx, tz);
      const x = q.x0 - ux * 12 + (tx / tl) * 2.2, z = q.z0 - uz * 12 + (tz / tl) * 2.2;
      const dx = q.x0 - x, dz = q.z0 - z;
      return { x, z, yaw: Math.atan2(dx, -dz), F: [q.x0, q.z0], cam: [q.x0 + (tx / tl) * 9 + ux * 6, 0, q.z0 + (tz / tl) * 9 + uz * 6] };
    }, C));
  }
  await p.evaluate(async (pl) => { await __game.world.loadAround(pl.x, pl.z, 400); __game.place({ x: pl.x, z: pl.z, yaw: pl.yaw }); }, plan);
  await p.waitForTimeout(12000);
  await p.evaluate((pl) => {
    const g = __game, y = g.world.topAt(pl.F[0], pl.F[1], 1);
    window.__cam = [pl.cam[0], y + 3.2, pl.cam[2], pl.F[0], y + 0.5, pl.F[1], 55];
  }, plan);
  await p.waitForTimeout(2500);
  await p.screenshot({ path: `${out}/${name}-0-before.png` });
  const t0 = await p.evaluate((kmh) => { const c = __game.car; c.vx = kmh / 3.6; c.vy = 0; c.yawRate = 0; return c.time; }, C.kmh);
  for (const at of [0.45, 0.8, 1.4, 3.0]) {
    await p.waitForFunction(([t0, at]) => __game.car.time - t0 >= at, [t0, at], { timeout: 240000, polling: 16 });
    const st = await p.evaluate(async () => {
      const { tyreWallInfo, flyingInfo } = await import('/src/cars/tyrewall.js');
      const c = __game.car, B = __game.pirita().sild.bollards;
      return { kmh: +(Math.hypot(c.vx, c.vy) * 3.6).toFixed(0), roll: +(c.roll * 57.3).toFixed(1), pitch: +(c.pitch * 57.3).toFixed(1), y: +(c.y - __game.world.heightAt(c.x, c.z)).toFixed(2), walls: tyreWallInfo(__game.world).filter((w) => w.moved || w.lost), ...flyingInfo(), bollards: B.map((b) => b.info()), fly: B.flatMap((b) => b.list.filter((q) => q.state === 1).map((q) => [q.x, q.y, q.z, q.vx, q.vy, q.vz, q.ang].map((v) => +v.toFixed(2)))) };
    });
    console.log(name, at, JSON.stringify(st));
    await p.screenshot({ path: `${out}/${name}-${String(at).replace('.', '')}.png` });
  }
  // the garage puts it back
  await p.evaluate(() => { __game.pirita().mend(); });
  await p.waitForTimeout(1500);
  const after = await p.evaluate(async () => { const { tyreWallInfo, flyingInfo } = await import('/src/cars/tyrewall.js'); return { walls: tyreWallInfo(__game.world).filter((w) => w.moved || w.lost).length, ...flyingInfo(), bollards: __game.pirita().sild.bollards.map((b) => b.info()) }; });
  console.log(name, 'after the garage', JSON.stringify(after));
  await p.evaluate(() => { window.__cam = null; });
}
await b.close();
