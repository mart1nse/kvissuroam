// A bus parked across the way from a spawn to a lap's start line (Martin 22 Dec 2026, at Rapla's SUPERMOTO gantry: "you
// cant start a lap"). Two browsers in a city's room: B is a bus driven in and left standing across the way (its own start
// lane over), A is put on the spawn by H and driven through where it stands. A must come to the line without a knock, its
// lap running, and the bus must not move; and a car that did not come from a spawn still hits it.
// Needs the game served with its server (npm run build && npx wrangler dev --port 8787) and Playwright.
// Usage: node tools/start-way-test.mjs [city=rapla,parnu,tallinn] [port=8787] [shots=<folder>]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const PORT = arg.port || 8787;
const J = (f) => JSON.parse(fs.readFileSync(new URL(`../src/race/${f}.json`, import.meta.url)));
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
let fails = 0;
const check = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) fails++; };

const open = async (city, car) => {
  const b = await chromium.launch({ args }), p = await b.newPage({ viewport: { width: 800, height: 450 } });
  p.on('pageerror', (e) => console.log('PAGEERR', city, car, e.message));
  await p.goto(`http://localhost:${PORT}/?city=${city}&q=low&rich=0&trees=old`);
  await p.waitForFunction(() => window.__game?.car, null, { timeout: 240000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying, null, { timeout: 180000 });
  await p.evaluate(() => { const r = __game.renderer; r.realRender = r.render; r.render = () => {}; });
  return [b, p];
};
const key = (p, type, code) => p.evaluate(([t, c]) => window.dispatchEvent(new KeyboardEvent(t, { code: c, bubbles: true })), [type, code]);
// points along a course's middle, from index a to b (round its end)
const along = (P, a, b) => { const o = []; for (let i = a; i <= b; i++) o.push(P[i % P.length]); return o; };
// the bus left at point q of the way, across it
const park = async (B, q, q1) => {
  const pose = { x: q[0], z: q[1], yaw: Math.atan2(q1[0] - q[0], -(q1[1] - q[1])) + Math.PI / 2 };
  await B.evaluate((o) => { __game.place(o); __game.lane().end(); }, pose);
  await B.waitForTimeout(3500);
};
const at = (B) => B.evaluate(() => ({ x: __game.car.x, z: __game.car.z }));
// A driven along points at 12 m/s, each step from where the last left it, so a push shows: the most it was knocked
// (car.hit) and thrown off its way, and whether the passing through was on all along
const drive = (A, pts) => A.evaluate(async (pts) => {
  const c = __game.car;
  let hit = 0, push = 0, off = 0, offAt = null, last = null, t = performance.now(), k = 0, u = 0;
  c.hit = 0;
  while (k < pts.length - 1) {
    await new Promise((r) => requestAnimationFrame(r));
    const now = performance.now(), dt = Math.min(0.1, (now - t) / 1000); t = now;
    if (last) push = Math.max(push, Math.hypot(c.x - last.x, c.z - last.z) - 12 * dt - 0.5);
    hit = Math.max(hit, c.hit || 0);
    let go = 12 * dt;
    while (go > 0 && k < pts.length - 1) {
      const l = Math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) || 1e-6;
      if (u * l + go < l) { u += go / l; go = 0; } else { go -= (1 - u) * l; u = 0; k++; }
    }
    const a = pts[k], b = pts[Math.min(k + 1, pts.length - 1)], a0 = k < pts.length - 1 ? a : pts[k - 1];
    const fx = b[0] - a0[0], fz = b[1] - a0[1];
    c.x = a[0] + (b[0] - a[0]) * u; c.z = a[1] + (b[1] - a[1]) * u; c.yaw = Math.atan2(fx, -fz); c.vx = 12; c.vy = c.yawRate = 0;
    last = { x: c.x, z: c.z };
    if (!__game.lane().on && !__game.race().running && !__game.rx?.running && !__game.velo?.on) { off++; offAt ||= [k]; offAt[1] = k; }
  }
  return { hit: +hit.toFixed(2), push: +push.toFixed(2), off, offAt, race: !!__game.race().running, rx: !!__game.rx?.running, velo: !!__game.velo?.on };
}, pts);

// each way: its name, the points driven from the spawn, which of them the bus stands on, what runs at its end
const near = (P, x, z) => P.reduce((b, p, i) => { const d = Math.hypot(p[0] - x, p[1] - z); return d < b[0] ? [d, i] : b; }, [1e9, -1])[1];
const WAYS = {
  rapla: () => {
    const K = J('rapla').pts, S = J('raplasm'), i = near(K, 17.85, 30.9);
    return [
      { name: 'SUPERMOTO', pts: [...along(K, i, 451), ...along(S.pts, 10, S.finish + 6)], bus: along(S.pts, S.finish - 7, S.finish - 6), runs: 'rx' },
      { name: 'KART', pts: along(K, i, K.length + 4), bus: along(K, K.length - 12, K.length - 11), runs: 'race' },
    ];
  },
  parnu: () => {
    const C = J('audru').pts, R = J('audrurx');
    return [
      { name: 'RALLYCROSS', pts: along(R.pts, 1034, R.pts.length + R.finish + 6), bus: along(R.pts, R.finish - 8, R.finish - 7), runs: 'rx' },
      { name: 'AUDRU CIRCUIT', pts: along(C, near(C, 229, 131) + 2, C.length + 4), bus: along(C, C.length - 12, C.length - 11), runs: 'race' },
    ];
  },
  // (the velodrome's drive: from the pad along START_DRIVE and through its tunnel; TUN2 in src/world/tln/velodroom.js)
  tallinn: async (A) => {
    const toXZ = (u, v) => [-849.67 + u * 0.6917 + v * 0.7222, -9.96 - u * 0.7222 + v * 0.6917];
    const tun = [[-94, 3.5], [-88, 7], [-82, 10], [-76.5, 11.5], [-66, 12], [-56.3, 12], [-48, 12]].map(([u, v]) => toXZ(u, v));
    const pad = await A.evaluate(() => [__game.car.x, __game.car.z, __game.car.yaw]);
    const E = tun[0], O = [E[0] + (E[0] - tun[1][0]) / 7 * 12, E[1] + (E[1] - tun[1][1]) / 7 * 12], pts = [];
    const p1 = [pad[0] + Math.sin(pad[2]) * 18, pad[1] - Math.cos(pad[2]) * 18];
    for (let k = 0; k <= 40; k++) { const t = k / 40, a = (1 - t) ** 3, b = 3 * (1 - t) ** 2 * t, c = 3 * (1 - t) * t * t, d = t ** 3; pts.push([0, 1].map((j) => a * pad[j] + b * p1[j] + c * O[j] + d * E[j])); }
    return [{ name: 'VELODROME', pts: [...pts, ...tun.slice(1)], bus: [tun[0], tun[1]], runs: 'velo' }];
  },
};

for (const city of (arg.city || 'rapla,parnu,tallinn').split(',')) {
  const [[ba, A], [bb, B]] = await Promise.all([open(city, 'crv'), open(city, 'bus')]);
  await key(B, 'keydown', 'Space');                                       // (handbrake on)
  await A.evaluate(() => __game.goHome()); await A.waitForTimeout(1000);
  for (const w of await WAYS[city](A)) {
    await park(B, ...w.bus);
    // from the spawn (5 s standing there first: the 2 s after any move are long over)
    await A.evaluate(() => __game.goHome()); await A.waitForTimeout(5000);
    const n = await A.evaluate(() => __game.lane().on);
    // (a bus on a slope creeps some 5 cm a second by itself, its handbrake on; one that is hit goes 10 m and more)
    const b0 = await at(B), r = await drive(A, w.pts), b = await at(B);
    const moved = Math.hypot(b.x - b0.x, b.z - b0.z);
    check(n && r.hit < 0.5 && r.push < 0.3 && moved < 0.8 && !r.off && r[w.runs], `${city} ${w.name}: H, then through a bus across the way: knock ${r.hit}, pushed ${r.push} m, bus moved ${moved.toFixed(2)} m, ${r[w.runs] ? 'at the lap' : 'NOT at the lap'}${r.off ? `, ${r.off} frames not passing through (points ${r.offAt.join(' to ')} of ${w.pts.length})` : ''}`);
    if (arg.shots) {
      // (how A sees it from 9 m short of it)
      await A.evaluate(() => __game.goHome()); await A.waitForTimeout(1000);
      const k = near(w.pts, ...w.bus[0]);
      let back = k, d = 0; while (back > 0 && d < 10) { d += Math.hypot(w.pts[back][0] - w.pts[back - 1][0], w.pts[back][1] - w.pts[back - 1][1]); back--; }
      const a = w.pts[back], c = w.pts[back + 2];
      await A.evaluate(([a, c]) => { __game.renderer.render = __game.renderer.realRender; const g = __game.car; const hold = () => { g.x = a[0]; g.z = a[1]; g.yaw = Math.atan2(c[0] - a[0], -(c[1] - a[1])); g.vx = g.vy = g.yawRate = 0; if (!window.__free) requestAnimationFrame(hold); }; window.__free = false; hold(); }, [a, c]);
      await A.waitForTimeout(25000);
      await A.screenshot({ path: `${arg.shots}/way-${city}-${w.name.toLowerCase().replace(/ /g, '-')}.png`, timeout: 180000 });
      await A.evaluate(() => { window.__free = true; __game.renderer.render = () => {}; });
      await A.waitForTimeout(300);
    }
    // the same with the way from the spawn over, as a car that drove here from elsewhere: it hits
    const k = near(w.pts, ...w.bus[0]);
    let back = k, d = 0; while (back > 0 && d < 14) { d += Math.hypot(w.pts[back][0] - w.pts[back - 1][0], w.pts[back][1] - w.pts[back - 1][1]); back--; }
    await A.evaluate((a) => { __game.place({ x: a[0], z: a[1], yaw: 0 }); __game.lane().end(); }, w.pts[back]);
    await A.waitForTimeout(3000);
    const s = await drive(A, w.pts.slice(back, k + 1));
    check(s.hit > 0.5 || s.push > 0.3, `${city} ${w.name}: not from a spawn, the bus still stands in the way: knock ${s.hit}, pushed ${s.push} m`);
  }
  await ba.close(); await bb.close();
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
