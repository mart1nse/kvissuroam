// A bus parked across the way from a spawn to a lap's start line (Martin 22 Dec 2026, at Rapla's SUPERMOTO gantry: "you
// cant start a lap"). Two browsers in a city's room: B is a bus driven in and left standing across the way (its own start
// lane over), A is put on the spawn by H and driven through where it stands. A must come to the line without a knock, its
// lap running, and the bus must not move (src/race/startlane.js); the same for a car that drove there from elsewhere
// (src/race/gatezone.js); and out on the lap, away from the line, the standing bus is hit as before.
// Needs the game served with its server (npm run build && npx wrangler dev --port 8787) and Playwright.
// Usage: node tools/start-way-test.mjs [city=rapla,parnu,tallinn,tartu,tapa,helsinki,vantaa,hameenlinna,riga] [only=<a track's name there>] [port=8787] [shots=<folder>]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const PORT = arg.port || 8787;
const J = (f) => JSON.parse(fs.readFileSync(new URL(`../src/race/${f}.json`, import.meta.url)));
const args = ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'];
let fails = 0;
const check = (ok, what) => { console.log(ok ? 'ok  ' : 'FAIL', what); if (!ok) fails++; };

// (Tapa's autocross is on Tallinn's map: city=tapa; Helsinki Thunder and Vantaa's kart track on Helsinki's, behind the flag: city=helsinki, city=vantaa)
const PAGE = { tapa: 'tallinn', helsinki: 'helsinki&fin=1', vantaa: 'helsinki&fin=1', hameenlinna: 'hameenlinna&fin=1', riga: 'riga&riga=1' };
const open = async (city, car) => {
  const b = await chromium.launch({ args }), p = await b.newPage({ viewport: { width: 800, height: 450 } });
  p.on('pageerror', (e) => console.log('PAGEERR', city, car, e.message));
  await p.goto(`http://localhost:${PORT}/?city=${PAGE[city] || city}&q=low&rich=0&trees=old${city === 'tartu' ? '&vanamoisa=1' : ''}`);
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
    if (!__game.lane().on && !__game.race().running && !__game.rx?.running && !__game.velo?.on && !__game.speedLap?.()?.running) { off++; offAt ||= [k]; offAt[1] = k; }
  }
  return { hit: +hit.toFixed(2), push: +push.toFixed(2), off, offAt, race: !!__game.race().running, rx: !!__game.rx?.running, velo: !!__game.velo?.on, speed: !!__game.speedLap?.()?.running };
}, pts);

// each way: its name, the points driven from the spawn, which of them the bus stands on, what runs at its end
const near = (P, x, z) => P.reduce((b, p, i) => { const d = Math.hypot(p[0] - x, p[1] - z); return d < b[0] ? [d, i] : b; }, [1e9, -1])[1];
const WAYS = {
  rapla: () => {
    const K = J('rapla').pts, S = J('raplasm'), i = near(K, 17.85, 30.9);
    return [
      { name: 'SUPERMOTO', pts: [...along(K, i, 451), ...along(S.pts, 10, S.finish + 6)], bus: along(S.pts, S.finish - 7, S.finish - 6), runs: 'rx', out: along(S.pts, 200, 216) },
      { name: 'KART', pts: along(K, i, K.length + 4), bus: along(K, K.length - 12, K.length - 11), runs: 'race', out: along(K, 250, 258) },
    ];
  },
  parnu: () => {
    const C = J('audru').pts, R = J('audrurx');
    return [
      { name: 'RALLYCROSS', pts: along(R.pts, 1034, R.pts.length + R.finish + 6), bus: along(R.pts, R.finish - 8, R.finish - 7), runs: 'rx', out: along(R.pts, 500, 516) },
      { name: 'AUDRU CIRCUIT', pts: along(C, near(C, 229, 131) + 2, C.length + 4), bus: along(C, C.length - 12, C.length - 11), runs: 'race', out: along(C, 700, 708) },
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
    const K = J('pirita').pts, n = K.length;
    return [{ name: 'PIRITA-KOSE', pts: along(K, n - 60, n + 4), bus: along(K, n - 12, n - 11), runs: 'race', put: n - 60, out: along(K, 1400, 1408) }, { name: 'VELODROME', pts: [...pts, ...tun.slice(1)], bus: [tun[0], tun[1]], runs: 'velo' }];
  },
  // (from the start straight, where its button puts a car, onto the ring and over the line)
  tapa: () => {
    const T = J('tapacross'), C = T.corridor.pts.slice(T.corridor.spawn), join = near(T.pts, ...C.at(-1));
    return [{ name: 'AUTOCROSS', pts: [...C, ...along(T.pts, join + 3, T.finish + 6)], bus: along(T.pts, T.finish - 8, T.finish - 7), runs: 'rx', put: true, out: along(T.pts, 600, 616) }];
  },
  // (from the rolling start's place 56 m before the line)
  vantaa: () => {
    const T = J('vantaa'), n = T.pts.length;
    return [{ name: 'VANTAA KART', pts: along(T.pts, 1230, n + T.finish + 6), bus: along(T.pts, n + T.finish - 12, n + T.finish - 11), runs: 'rx', put: true, out: along(T.pts, 600, 616) }];
  },
  // (Helsinki is behind the flag too)
  helsinki: () => { const T = J('thunder'), K = T.pts, n = K.length; return [{ name: 'HELSINKI THUNDER', pts: along(K, T.spawn + 2, n + 4), bus: along(K, n - 12, n - 11), runs: 'race', out: along(K, 900, 908) }]; },
  // (Ahvenisto's circuit from the hairpin's exit, and its rallycross from its button's place 123 m before the same line, and the DRIFT button's 20 m before it: the lap's clock is the
  // circuit's until the turn onto the gravel; out on the lap the bus stands where it is level, it rolls off a slope)
  hameenlinna: () => {
    const T = J('ahvenisto'), K = T.pts, n = K.length, R = J('ahvrx'), m = R.pts.length;
    return [{ name: 'AHVENISTO', pts: along(K, T.spawn + 2, n + 4), bus: along(K, n - 12, n - 11), runs: 'race', out: along(K, 690, 698) },
      { name: 'RALLYCROSS', pts: along(R.pts, 824, m + R.finish + 16), bus: along(R.pts, m + R.finish - 12, m + R.finish - 11), runs: 'race', put: true, out: along(R.pts, 600, 616) },
      { name: 'DRIFT', pts: along(K, n - 10, n + 4), bus: along(K, n - 5, n - 4), runs: 'race', put: true, out: along(K, 690, 698) }];
  },
  // (Riga's Biķernieki behind ?riga=1, 24 Dec 2026)
  riga: () => { const T = J('bikernieki'), K = T.pts, n = K.length; return [{ name: 'BIKERNIEKI', pts: along(K, T.spawn + 2, n + 4), bus: along(K, n - 12, n - 11), runs: 'race', out: along(K, 900, 908) },
    // (and the rallycross over the same line the other way: its button's place to the line)
    { name: 'RALLYCROSS', pts: along(J('bikrx').pts, J('bikrx').spawn + 2, J('bikrx').pts.length + 8), bus: along(J('bikrx').pts, J('bikrx').pts.length - 24, J('bikrx').pts.length - 22), runs: 'rx', put: true, out: along(J('bikrx').pts, 640, 656) },
    // (its speedway from its own button's place, 27 Dec 2026)
    ...(() => { const S = J('speedway'), Q = S.pts; return [{ name: 'SPEEDWAY', pts: along(Q, S.spawn + 2, Q.length + S.finish + 4), bus: along(Q, S.finish - 12, S.finish - 11), runs: 'speed', put: true, out: along(Q, 225, 233) }]; })()]; },
  // (Majoraadi: its button puts a car on the line at once; driven to, the circle round the line does, so the bus stands before
  // that, on the way the stage's first metres point back along)
  tartu: () => {
    const K = J('track').pts, n = K.length, R = J('raadi').pts, l = Math.hypot(R[6][0] - R[0][0], R[6][1] - R[0][1]);
    const back = (m) => [R[0][0] - (R[6][0] - R[0][0]) / l * m, R[0][1] - (R[6][1] - R[0][1]) / l * m];
    return [
      { name: 'TOOMEMÄGI', pts: along(K, near(K, ...K[J('track').spawn]) + 2, n + 4), bus: along(K, n - 12, n - 11), runs: 'race', out: along(K, 1200, 1208) },
      { name: 'MAJORAADI', pts: [18, 15, 12, 9, 6, 3, 0].map(back), bus: [back(6), back(5)], runs: 'stage', round: true },
      // (the Vanamõisa ringrada from its button's place 210 m before the line, 2 Jan 2027)
      (() => { const V = J('vanamoisa'), Q = V.pts, m = Q.length; return { name: 'VANAMÕISA', pts: along(Q, m - 103, m + 4), bus: along(Q, m - 12, m - 11), runs: 'rx', put: true, out: along(Q, 500, 508) }; })(),
    ];
  },
};

for (const city of (arg.city || 'rapla,parnu,tallinn,tartu').split(',')) {
  const [[ba, A], [bb, B]] = await Promise.all([open(city, 'crv'), open(city, 'bus')]);
  await key(B, 'keydown', 'Space');                                       // (handbrake on)
  await A.evaluate(() => __game.goHome()); await A.waitForTimeout(1000);
  const P = (q, q1) => ({ x: q[0], z: q[1], yaw: Math.atan2(q1[0] - q[0], -(q1[1] - q[1])) });
  // (from the spawn: H, or put on the lap's road before the line, as R and the map do)
  const spawn = (w) => A.evaluate((o) => { if (o) __game.place(o); else __game.goHome(); }, w.put === undefined ? null : P(w.pts[0], w.pts[1]));
  const said = (r, moved, w) => `knock ${r.hit}, pushed ${r.push} m, bus moved ${moved.toFixed(2)} m, ${r[w.runs] ? 'at the lap' : 'NOT at the lap'}`;
  for (const w of (await WAYS[city](A)).filter((w) => !arg.only || w.name === arg.only)) {
    await park(B, ...w.bus);
    // (a bus on a slope creeps some 5 cm a second by itself, its handbrake on; one that is hit goes 10 m and more)
    const through = async (pts) => { const b0 = await at(B), r = await drive(A, pts), b = await at(B); return [r, Math.hypot(b.x - b0.x, b.z - b0.z)]; };
    const clean = (r, moved) => r.hit < 0.5 && r.push < 0.3 && moved < 0.8 && r[w.runs];
    if (!w.round) {
      // from the spawn (5 s standing there first: the 2 s after any move are long over)
      await spawn(w); await A.waitForTimeout(5000);
      const n = await A.evaluate(() => __game.lane().on), [r, moved] = await through(w.pts);
      check(n && clean(r, moved) && !r.off, `${city} ${w.name}: from the spawn, through a bus across the way: ${said(r, moved, w)}${r.off ? `, ${r.off} frames not passing through (points ${r.offAt.join(' to ')} of ${w.pts.length})` : ''}`);
    }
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
    // driven there from elsewhere (no way from a spawn on), from 14 m before the bus
    const k = near(w.pts, ...w.bus[0]);
    let back = k, d = 0; while (back > 0 && d < 14) { d += Math.hypot(w.pts[back][0] - w.pts[back - 1][0], w.pts[back][1] - w.pts[back - 1][1]); back--; }
    // (home first, and a frame there: a lap still on from the drive before is over)
    const round = async (pts) => { await A.evaluate(() => __game.goHome()); await A.waitForTimeout(500); await A.evaluate((o) => { __game.place(o); __game.lane().end(); }, P(pts[0], pts[1])); await A.waitForTimeout(3000); };
    await round(w.pts.slice(back));
    {
      const [r, moved] = await through(w.pts.slice(back));
      if (w.runs === 'stage') { await A.waitForTimeout(1500); r.stage = await A.evaluate(() => ['count', 'run'].includes(__game.stage?.()?.phase ?? __game.stage?.phase)); }
      // (r.off: with nothing of its own on that lets it through, no way from a spawn, no lap)
      check(clean(r, moved) && r.off, `${city} ${w.name}: driven round to it, through the bus across the way: ${said(r, moved, w)}${r.off ? '' : ', not driven round: something of its own was on all the way'}`);
    }
    // out on the lap the bus still stands in the way
    if (w.out) {
      await park(B, w.out.at(-1), [2 * w.out.at(-1)[0] - w.out.at(-2)[0], 2 * w.out.at(-1)[1] - w.out.at(-2)[1]]);
      await round(w.out);
      const s = await drive(A, w.out);
      check(s.hit > 0.5 || s.push > 0.3, `${city} ${w.name}: out on the lap a standing bus is hit: knock ${s.hit}, pushed ${s.push} m`);
    }
  }
  await ba.close(); await bb.close();
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
