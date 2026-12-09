// The Audru rallycross's lorry tyre walls and tractor tyre in the real game (Pärnu, ?audru=1; Martin 7 Dec 2026: "currently
// they are like a brick wall and you can ride the wall and it carries you. As it is rubber it should give some resistance
// and also deform on impact"; the tractor tyre "bouncy and will move on very hard impact just a bit"). A car coasting into
// them square on and at a slant, slow and fast (src/world/prn/rallycross.js, src/cars/tyrewall.js):
//  - it never ends up on or over a wall (no riding: the body never higher than a kerb's knock over the ground) and is
//    stopped on the course's side of it, at the latest by the bank behind;
//  - the stacks give (shoved back, squeezed) and the garage stands them up again;
//  - the tractor tyre throws a slow car back and stays put; a very hard hit shoves it, a little;
//  - a car brushing along a wall over the bottom tyres only is hardly slowed, rocked or turned (a cushion, 9 Dec 2026).
//   node tools/rx-tyre-wall-test.mjs [car]        (vite dev server on :5173, Playwright)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const carId = process.argv[2] || 'focus';
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 360 } });
await ctx.routeWebSocket('**/api/ws**', (ws) => ws.close({ code: 1006 }));
await ctx.route('**/api/**', (r) => r.fulfill({ json: {} }));
const p = await ctx.newPage();
p.on('pageerror', (e) => console.log('PAGEERR', e.message));
await p.goto(`http://127.0.0.1:${process.env.PORT || 5173}/?drive&nointro&audru=1&city=parnu`, { timeout: 240000 });
await p.waitForFunction(() => window.__game?.world && window.__game.car && window.__game.mode === 'drive', null, { timeout: 240000 });
await p.evaluate(async (id) => { if (__game.car.spec.id !== id) await __game.setCar?.(id); }, carId).catch(() => {});
await p.click('[data-act="track-rx"]');
await p.waitForFunction(() => __game.rxPlace()?.info().done, null, { timeout: 120000 }).catch(() => {});
const info = await p.evaluate(() => __game.rxPlace().info());
check(info.done && info.walls === 9 && info.stacks > 120, 'walls and finish line built', JSON.stringify(info));

// a drive into a wall: from the course, `ang` degrees off square, coasting in at kmh
const into = (wall, frac, kmh, ang) => p.evaluate(async ([wall, frac, kmh, ang]) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car, w = g.world;
  const { tyreWallInfo } = await import('/src/cars/tyrewall.js');
  g.rxPlace().mend();
  const W = RX.walls.find((q) => q.name === wall), k = Math.round((W.pts.length - 1) * frac), m = W.pts[k], [bx, bz] = W.back[k];
  // the way in: towards the wall (along its back), turned by ang
  const a = (ang * Math.PI) / 180, dx = bx * Math.cos(a) - bz * Math.sin(a), dz = bx * Math.sin(a) + bz * Math.cos(a);
  const x0 = m[0] - dx * 9, z0 = m[1] - dz * 9;
  g.place({ x: x0, z: z0, yaw: Math.atan2(dx, -dz) });
  await w.loadAround?.(x0, z0, 150);
  g.rxPlace().update(car);                  // (the stops behind the walls go in once the ground there is in)
  for (let t = 0; t < 30; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  const v0 = kmh / 3.6;
  car.vx = v0; car.vy = 0; car.yawRate = 0;
  let over = -Infinity, rise = 0, vAfter = 0, back = -Infinity;
  const wallInfo = () => tyreWallInfo(w).find((q) => q.name === `rallycross ${wall}`);
  for (let t = 0; t < 180; t++) {
    g.sim(1 / 60, {});
    g.rxPlace().tick(car, 1 / 60);
    // how far past the stacks' line the car's middle went (along the wall's back), how high its body rose over the ground
    back = Math.max(back, (car.x - m[0]) * bx + (car.z - m[1]) * bz);
    rise = Math.max(rise, car.y - w.heightAt(car.x, car.z));
    if (t === 60) vAfter = Math.hypot(car.vx, car.vy) * 3.6;
  }
  const wi = wallInfo();
  const end = (car.x - m[0]) * bx + (car.z - m[1]) * bz;
  // the garage stands them up
  g.rxPlace().mend();
  const after = wallInfo();
  return { back, end, rise, vAfter, moved: wi.moved, most: wi.most, lost: wi.lost, mended: after.moved === 0 && after.lost === 0 };
}, [wall, frac, kmh, ang]);

for (const [wall, frac, kmh, ang] of [['esses right', 0.5, 30, 0], ['esses right', 0.5, 80, 0], ['pond corner', 0.5, 60, 35], ['top left', 0.4, 110, 0], ['hairpin island', 0.5, 50, 20], ['esses right', 0.5, 140, 0], ['esses right', 0.3, 120, 45], ['top left', 0.7, 150, 10], ['spur wedge', 0.5, 50, 0], ['spur wedge', 0.3, 90, 20], ['spur wedge', 0.6, 120, 0], ['fork nose', 0.5, 40, 0], ['fork nose', 0.2, 80, 15], ['fork nose', 0.8, 120, 0]]) {
  const r = await into(wall, frac, kmh, ang);
  const d = `${kmh} km/h ${ang} deg: car's middle at most ${r.back.toFixed(2)} m past the stacks' line, ends ${r.end.toFixed(2)}, body up ${r.rise.toFixed(2)} m, ${r.vAfter.toFixed(0)} km/h 1 s on, ${r.moved} stacks moved (most ${r.most} m), ${r.lost} tyres thrown`;
  check(r.back < 0 && r.end < 0, `${wall}: stopped on the course's side, never on the wall`, d);
  check(r.rise < 0.9, `${wall}: not carried up on it`, d);
  check(r.moved > 0, `${wall}: the stacks give`, d);
  check(r.mended, `${wall}: the garage stands them up again`);
}

// brushing the bottom tyres (Martin 9 Dec 2026 21:42: "make it even less impactful when hittin the bottom layer tires"):
// along a wall a few degrees in towards it, the car's side over the bottom tyres short of the upper ones. Against the same
// drive past nothing (aimed 0.5 m off the stacks): at most 2.5 km/h more lost in 70 frames, the body rocked under 4 deg,
// turned under 6 deg, no stack shoved
const brush = (wall, frac, kmh, ang, depth) => p.evaluate(async ([wall, frac, kmh, ang, depth]) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car, w = g.world;
  const { tyreWallInfo } = await import('/src/cars/tyrewall.js');
  g.rxPlace().mend();
  const W = RX.walls.find((q) => q.name === wall), k = Math.round((W.pts.length - 1) * frac), m = W.pts[k], [bx, bz] = W.back[k];
  const o = W.pts[Math.min(W.pts.length - 1, k + 1)], q0 = W.pts[Math.max(0, k - 1)];
  let ux = o[0] - q0[0], uz = o[1] - q0[1]; const ul = Math.hypot(ux, uz); ux /= ul; uz /= ul;
  const a = (ang * Math.PI) / 180, dx = ux * Math.cos(a) + bx * Math.sin(a), dz = uz * Math.cos(a) + bz * Math.sin(a);
  const off = 0.5 + (car.halfWid || 0.9) - depth, x0 = m[0] - bx * off - dx * 14, z0 = m[1] - bz * off - dz * 14;
  await w.loadAround?.(x0, z0, 150);
  g.place({ x: x0, z: z0, yaw: Math.atan2(dx, -dz) });
  g.rxPlace().update(car);
  for (let t = 0; t < 30; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  const yaw0 = car.yaw;
  let roll = 0;
  for (let t = 0; t < 70; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); roll = Math.max(roll, Math.abs(car.roll || 0)); }
  const wi = tyreWallInfo(w).find((q) => q.name === `rallycross ${wall}`);
  const r = { v: Math.hypot(car.vx, car.vy) * 3.6, roll: roll * 57.3, turned: Math.abs(car.yaw - yaw0) * 57.3, moved: wi.moved };
  g.rxPlace().mend();
  return r;
}, [wall, frac, kmh, ang, depth]);
for (const [wall, frac, kmh, ang, depth] of [['esses right', 0.5, 70, 3, 0.1], ['esses right', 0.5, 70, 6, 0.1], ['top left', 0.4, 80, 4, 0.1], ['pond corner', 0.5, 60, 5, 0.15]]) {
  const r = await brush(wall, frac, kmh, ang, depth), ref = await brush(wall, frac, kmh, 0, -0.5);
  const d = `${kmh} km/h ${ang} deg: ${r.v.toFixed(1)} km/h 70 frames on (past nothing ${ref.v.toFixed(1)}), rocked ${r.roll.toFixed(1)} deg, turned ${r.turned.toFixed(1)} deg, ${r.moved} stacks moved`;
  check(ref.v - r.v < 2.5 && r.roll < 4 && r.turned < 6 && r.moved === 0, `${wall}: brushing the bottom tyres hardly slows or rocks the car`, d);
}

// over the bank from behind (Martin 8 Dec 2026: "make the earth wall behind tire stacks liek an actual bump, so i can drive
// over it"): from the grass 10 m behind a wall, square at it, at kmh: the car climbs the bank to its top
const over = (wall, kmh) => p.evaluate(async ([wall, kmh]) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car, w = g.world;
  g.rxPlace().mend();
  const W = RX.walls.find((q) => q.name === wall), k = W.pts.length >> 1, m = W.pts[k], [bx, bz] = W.back[k];
  const x0 = m[0] + bx * 10, z0 = m[1] + bz * 10;
  await w.loadAround?.(x0, z0, 150);
  g.place({ x: x0, z: z0, yaw: Math.atan2(-bx, bz) });
  g.rxPlace().update(car);
  for (let t = 0; t < 30; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  let near = Infinity, up = 0;
  const ground = (x, z) => w.heightAt(x, z) - w.kerbAt(x, z);
  for (let t = 0; t < 150; t++) {
    g.sim(1 / 60, { up: t < 90 }); g.rxPlace().tick(car, 1 / 60);
    near = Math.min(near, (car.x - m[0]) * bx + (car.z - m[1]) * bz);
    up = Math.max(up, w.heightAt(car.x, car.z) - Math.max(ground(m[0] + bx * 6, m[1] + bz * 6), ground(m[0] - bx * 3, m[1] - bz * 3)));
  }
  return { near, up };
}, [wall, kmh]);
for (const wall of ['esses right', 'pond corner']) {
  const r = await over(wall, 45);
  check(r.near < 1.6 && r.up > 0.5, `${wall}: driven over its bank from behind`, `car's middle came to ${r.near.toFixed(2)} m from the stacks' line (- past it), up the bank ${r.up.toFixed(2)} m over the ground either side`);
}

// onto the bank round a wall's end (Martin 8 Dec 2026 15:34: "i would liek to drive over the earth heaps from every
// side"): from 12 m out past an end stack, aimed 2 m behind the stacks' line, along the wall and at 25 degrees in
// towards its back, at 30 km/h: the car gets onto the bank and on along it (no stop throws it back to the course)
const roundEnd = (wall, which, ang, kmh) => p.evaluate(async ([wall, which, ang, kmh]) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car, w = g.world;
  g.rxPlace().mend();
  const W = RX.walls.find((q) => q.name === wall), n = W.pts.length, k = which ? n - 1 : 0, k2 = which ? n - 4 : 3;
  const m = W.pts[k], o = W.pts[k2], l = Math.hypot(m[0] - o[0], m[1] - o[1]), ux = (m[0] - o[0]) / l, uz = (m[1] - o[1]) / l;
  const [bx, bz] = W.back[k], a = (ang * Math.PI) / 180, dx = -ux * Math.cos(a) + bx * Math.sin(a), dz = -uz * Math.cos(a) + bz * Math.sin(a);
  const x0 = m[0] + bx * 2 - dx * 12, z0 = m[1] + bz * 2 - dz * 12;
  await w.loadAround?.(x0, z0, 150);
  g.place({ x: x0, z: z0, yaw: Math.atan2(dx, -dz) });
  g.rxPlace().update(car);
  for (let t = 0; t < 30; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  let up = 0, along = -1e9, back = 0;
  for (let t = 0; t < 150; t++) {
    g.sim(1 / 60, { up: 0.5 }); g.rxPlace().tick(car, 1 / 60);
    // (how high the ground under the car stands over the ground 6 m further behind the wall, off the bank)
    up = Math.max(up, w.heightAt(car.x, car.z) - w.heightAt(car.x + bx * 6, car.z + bz * 6));
    along = Math.max(along, (car.x - m[0]) * -ux + (car.z - m[1]) * -uz);
    back = (car.x - m[0]) * bx + (car.z - m[1]) * bz;
  }
  return { up, along, back, v: Math.hypot(car.vx, car.vy) * 3.6 };
}, [wall, which, ang, kmh]);
for (const wall of ['esses right', 'pond corner', 'top left']) for (const which of [0, 1]) for (const ang of [0, 25]) {
  const r = await roundEnd(wall, which, ang, 30);
  check(r.up > 0.3 && r.along > 5 && r.back > 0, `${wall}: onto its bank round its ${which ? 'far' : 'near'} end at ${ang} deg`, `up ${r.up.toFixed(2)} m, ${r.along.toFixed(1)} m in past the end stack, ${r.back.toFixed(1)} m behind the stacks' line, ${r.v.toFixed(0)} km/h`);
}

// the tractor tyre: slow, the car bounces back off it and it stays; very hard, it shifts a little
const tractor = (kmh) => p.evaluate(async (kmh) => {
  const RX = (await import('/src/race/audrurx.json')).default, g = __game, car = g.car, w = g.world;
  const { tyreWallInfo } = await import('/src/cars/tyrewall.js');
  g.rxPlace().mend();
  const [tx, tz] = RX.tractor, W0 = RX.walls[0].pts;
  // (from the hairpin's middle, square at it)
  let best = Infinity, bi = 0; for (let i = 40; i < 100; i++) { const d = Math.hypot(RX.pts[i][0] - tx, RX.pts[i][1] - tz); if (d < best) { best = d; bi = i; } }
  const sx = RX.pts[bi][0], sz = RX.pts[bi][1], l = Math.hypot(tx - sx, tz - sz), dx = (tx - sx) / l, dz = (tz - sz) / l;
  g.place({ x: tx - dx * 8, z: tz - dz * 8, yaw: Math.atan2(dx, -dz) });
  for (let t = 0; t < 30; t++) { g.sim(1 / 60, {}); g.rxPlace().tick(car, 1 / 60); }
  car.vx = kmh / 3.6; car.vy = 0; car.yawRate = 0;
  let back = -Infinity, vBack = 0;
  for (let t = 0; t < 150; t++) {
    g.sim(1 / 60, {});
    g.rxPlace().tick(car, 1 / 60);
    back = Math.max(back, (car.x - tx) * dx + (car.z - tz) * dz);
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), vx = car.vx * fx + car.vy * Math.cos(car.yaw), vz = car.vx * fz + car.vy * Math.sin(car.yaw);
    vBack = Math.min(vBack, vx * dx + vz * dz);
  }
  const ti = tyreWallInfo(w).find((q) => q.name === 'rallycross tractor tyre');
  g.rxPlace().mend();
  return { back, vBack: vBack * 3.6, most: ti.most };
}, kmh);
const t1 = await tractor(20);
check(t1.most < 0.01 && t1.vBack < -2, 'tractor tyre at 20 km/h: the car bounces back, the tyre stays', `back at ${(-t1.vBack).toFixed(1)} km/h, tyre moved ${t1.most} m`);
const t2 = await tractor(85);
check(t2.most > 0.02 && t2.most <= 0.8 && t2.back < 0, 'tractor tyre at 85 km/h: shoved a little, the car stopped short of it', `tyre moved ${t2.most} m, car's middle ${t2.back.toFixed(2)} m to it`);
console.log(fails ? `${fails} FAILED` : 'all ok');
await b.close();
process.exit(fails ? 1 : 0);
