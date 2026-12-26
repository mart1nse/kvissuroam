// Tallinn's Blender remaster changes nothing a car meets where laps are timed and races run (Martin 22 Dec 2026: "do not
// touch the pirita kose circuit as of yet in order to maintain lap time continuity"; TLN_PREVIEW in src/city.js,
// live since 24 Dec 2026). The page of before (?blender=0) and everybody's are taken to the same places and compared, as tools/toome-parity.mjs
// does for Toomemägi: at each station the world round it (the ground's height, what a car stands on, surface, kerb, walls'
// distance field, ceilings, roofs, solids, trunks, piers, rails, ledges) and drives of 2.5 s through the game's own physics.
//   area=velo    a 2 m grid over the whole velodrome (stands, field, tunnels, bank) and 24 stations: round the track, up on
//                the stands, through both tunnels, over the field (some 2 minutes)
//   area=lap     the Pirita-Kose lap: 16 m to each side every 4 m and two drives, every 100 m (from= to= in lap points)
// prove=1: the new page gets a post 4 cm thick by each station and must be found out.
// off= on=: two other pages ("off=city=tallinn" "on=city=tallinn&fin=1": everybody's and the one with the later effects)
//   node tools/tln-parity.mjs [port=5173] [area=velo] [from=0] [to=] [prove=1]
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const port = arg('port', 5173), area = arg('area', 'velo'), prove = arg('prove', '') === '1';
const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/pirita.json', import.meta.url))), P = LAP.pts, N = P.length;

// stations: { x, z, yaw, grid: [points] }
const C = [-849.67, -9.96], CS = 0.6917, SN = -0.7222, xz = (u, v) => [C[0] + u * CS - v * SN, C[1] + u * SN + v * CS];
const head = (a, b) => Math.atan2(b[0] - a[0], -(b[1] - a[1]));
const stations = [];
if (area === 'velo') {
  const se = (t, q) => (Math.abs(Math.cos(t) / q[0]) ** q[2] + Math.abs(Math.sin(t) / q[1]) ** q[2]) ** (-1 / q[2]);
  const mid = (t, k) => { const r = se(t, [58.7, 30.6, 3.26]) * (1 - k) + se(t, [71.8, 40.8, 2.86]) * k; return xz(r * Math.cos(t), r * Math.sin(t)); };
  const pts = [];
  for (let u = -100; u <= 90; u += 2) for (let v = -62; v <= 82; v += 2) pts.push(xz(u, v));
  for (let k = 0; k < 12; k++) { const t = (k / 12) * Math.PI * 2, a = mid(t, 0.35), b = mid(t + 0.03, 0.35); stations.push({ x: a[0], z: a[1], yaw: head(a, b), grid: pts.filter((_, i) => i % 12 === k) }); }
  // (up over the top on to each stand, both tunnels from both ends, the field across, along the benches, goals and masts)
  for (const [u, v, U, V] of [[-10, 36, -10, 50], [20, 36, 22, 50], [0, -36, 2, -50], [-30, -36, -30, -50], [46.5, 4, 46.5, 20], [34, 65.3, 40, 63.5], [-44, 12, -56, 12], [-94, 3.5, -88, 7], [-30, 0, 46, 0], [30, 5, -46, 0], [-36, -25, 20, -28.5], [36, 36, 46, 46]]) { const a = xz(u, v), b = xz(U, V); stations.push({ x: a[0], z: a[1], yaw: head(a, b), grid: [] }); }
} else {
  const from = +arg('from', 0), to = Math.min(N, +arg('to', N)), step = Math.round(100 / (LAP.length / N));
  for (let i = from; i < to; i += step) {
    const grid = [];
    for (let k = i; k < i + step; k += 2) { const a = P[(k + N - 1) % N], b = P[(k + 1) % N], q = P[k % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; for (let m = -16; m <= 16; m += 2) grid.push([q[0] - ((b[1] - a[1]) / l) * m, q[1] + ((b[0] - a[0]) / l) * m]); }
    stations.push({ x: P[i][0], z: P[i][1], yaw: head(P[(i + N - 1) % N], P[(i + 1) % N]), grid, name: `lap point ${i}` });
  }
}

// what the remaster sets down anew, off both laps (veloblend.js START_NEW): solids there and what is asked by the
// distance to them are left out of the comparison
// (and the level landing before the main stand's glass, 7 m and more past the track's top, which a car stands on as it is drawn
// since the look went live, 24 Dec 2026, velodroom.js LANDING; and the start's curved wall, as tall as it is drawn: 2.2 m for 1.4)
const NEW = [[-940.9, 26.4], [-925, 49.5], [-946.1, 32.6], [-939.0, 51.0], [-913.2, 54.4]];

async function run(q, post) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), out = { q, st: [], errors: [] };
  try {
    const ctx = await b.newContext({ viewport: { width: 320, height: 180 } });
    await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'w201'); localStorage.setItem('kvissuroam.gfx', 'low'); window.__frames = 0; const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (f) => raf((t) => { window.__frames++; f(t); }); });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => out.errors.push(e.message));
    await page.goto(`http://127.0.0.1:${port}/?drive&nointro&${q}`, { timeout: 120000 });
    await page.waitForFunction(() => window.__game?.step && __game.car && __game.world, null, { timeout: 120000 });
    out.flag = await page.evaluate(async () => (await import('/src/city.js')).TLN_PREVIEW);
    const settle = async (s, r, want) => {
      await page.evaluate(async ([x, z, yaw, r]) => { await __game.world.loadAround(x, z, r); __game.place({ x, z, yaw }); }, [s.x, s.z, s.yaw, r]);
      let calm = 0, at = 0;
      for (let k = 0; k < 600 && calm < want; k++) {
        await page.waitForTimeout(80);
        const [ok, f] = await page.evaluate((velo) => { const g = __game, w = g.world; g.jobs.drain(); return [w.ready(g.car.x, g.car.z) && w.pending() === 0 && g.jobs.pending === 0 && (!velo || g.velodroom().info().built), __frames]; }, area === 'velo');
        calm = ok ? calm + Math.max(0, f - at) : 0; at = f;
      }
      if (calm < want) out.errors.push(`${s.x.toFixed(0)}, ${s.z.toFixed(0)} never settled`);
    };
    await settle(stations[0], 500, 20);
    if (area === 'velo') await settle(stations[6], 500, 10);
    for (const [k, s] of stations.entries()) {
      if (area !== 'velo') await settle(s, 260, 25);
      if (post) await page.evaluate(([x, z, yaw]) => __game.world.addSolids([{ x: x + Math.sin(yaw) * 6, z: z - Math.cos(yaw) * 6, yaw: 0, hx: 0.02, hz: 0.02 }]), [s.x, s.z, s.yaw]);
      out.st.push(await page.evaluate(probe, { s, k, NEW, drives: area === 'velo' ? [0, 0.35, -0.35] : [0, 0.3] }));
    }
  } finally { await b.close(); }
  return out;
}
function probe({ s, k, NEW, drives }) {
  const uv = (x, z) => { const a = x + 849.67, b = z + 9.96; return [a * 0.6917 - b * 0.7222, a * 0.7222 + b * 0.6917]; };
  const landing = (x, z, m = 0) => { const [u, v] = uv(x, z); return u > -27 - m && u < 32 + m && v > (Math.abs(u - 2) > 20 ? 45.2 : 46.4) - m && v < 50.2; };
  const wall = (b) => Math.abs(Math.hypot(b.x + 936.5, b.z - 49.5) - 6) < 0.05;
  const g = __game, w = g.world, car = g.car, rows = [], out = [], tmp = [], rail = {};
  const q = (v) => (v == null || v === false ? 'n' : v === true ? 't' : typeof v === 'number' ? (Number.isFinite(v) ? Math.round(v * 1e4) : String(v)) : typeof v === 'object' ? 'o' : String(v));
  for (const [x, z] of s.grid) {
    if (landing(x, z)) continue;
    const fresh = NEW.some(([X, Z]) => Math.hypot(x - X, z - Z) < 14.5), y0 = w.heightAt(x, z), y = w.groundAt(x, z, y0 + 0.6), r = [y0, y, w.surfaceAt(x, z, y), w.kerbAt(x, z), fresh ? 'new' : w.sdfAt(x, z), w.ceilAt(x, z, y), w.topAt(x, z), w.deckUnder(x, z, y)?.name, w.roofAt?.(x, z)].map(q);
    out.length = 0; w.solidsNear(x, z, 2, out); r.push('s ' + out.filter((b) => !NEW.some(([X, Z]) => Math.hypot(b.x - X, b.z - Z) < 0.3)).map((b) => [b.x, b.z, b.hx, b.hz, b.yaw, wall(b) ? 0 : b.tall].map(q).join(',')).sort().join(' '));
    tmp.length = 0; w.trunksNear?.(x, z, 2, tmp); r.push('t ' + tmp.map((t) => (typeof t === 'number' ? q(t) : [t.x ?? t[0], t.z ?? t[1], t.r ?? t[2]].map(q).join(','))).sort().join(' '));
    r.push(q(w.pierAt(x, z, y, 1, rail) && rail.x), q(w.railPush(x, z, y, 1, rail) && rail.x), q(w.ledgePush(x, z, y, 1, rail) && rail.x), fresh ? 'new' : q(w.wallTop?.(x, z, y)));
    rows.push(`${x.toFixed(1)}, ${z.toFixed(1)}: ${r.join(';')}`);
  }
  const KEEP = new Set(['x', 'z', 'y', 'yaw', 'hy', 'a', 'b', 'iz', 'halfLen', 'halfWid', 'topH']);
  for (const turn of drives) {
    let seed = (k * 7919 + Math.round(turn * 100) + 12345) >>> 0; const rnd = Math.random;
    // (a new three.js object's id is four throws of its own: a post knocked loose is made of more pieces on one page than on the other)
    Math.random = () => { if (/generateUUID/.test(new Error().stack)) return rnd(); seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
    g.place({ x: s.x, z: s.z, yaw: s.yaw + turn });
    for (const f of Object.keys(car)) if (typeof car[f] === 'number' && !KEEP.has(f)) car[f] = 0;
    car.gear = 1; car.rpm = 750; car.load = 1; car.surface = 1; car.goodX = car.x; car.goodZ = car.z; car.goodYaw = car.yaw; car.goodY = car.y; car.lastGround = null; car.vx = 14;
    let up = false;
    for (let t = 0; t < 150; t++) {
      g.step({ throttle: t < 90 ? 0.7 : 0, brake: t >= 90 ? 0.5 : 0, steer: 0 }, 1);
      if ((up ||= landing(car.x, car.z, 3))) { rows.push(`drive ${turn}: up to the landing`); break; }        // (its nose is 2.4 m ahead of it)
      if (t % 15 === 14) rows.push(`drive ${turn} t${t}: ${[car.x, car.z, car.y, car.yaw, car.vx, car.vy, car.hit, car.surface].map(q).join(',')}`);
    }
    Math.random = rnd;
  }
  return rows;
}

const t0 = Date.now(), [A, B] = await Promise.all([run(arg('off', 'city=tallinn&blender=0'), false), run(arg('on', 'city=tallinn'), prove)]);
let fail = 0, bad = 0;
for (const r of [A, B]) { console.log(`${r.q}: remaster ${r.flag ? 'on' : 'off'}, ${r.errors.length} errors ${r.errors.slice(0, 3).join(' | ')}`); if (r.errors.length) fail++; }
if (!arg('off', '') && (A.flag || !B.flag)) { console.log('FAIL the switch'); fail++; }
for (const [k, a] of A.st.entries()) {
  const b = B.st[k], d = a.map((v, i) => (v === b[i] ? -1 : i)).filter((i) => i >= 0);
  if (!d.length) continue;
  if (++bad <= 12) console.log(`DIFF ${stations[k].name || `station ${k}`} (${stations[k].x.toFixed(0)}, ${stations[k].z.toFixed(0)}): ${d.length} of ${a.length}, the first\n   ${a[d[0]]}\n   ${b[d[0]]}`);
}
const secs = ((Date.now() - t0) / 1000).toFixed(0);
if (prove) { console.log(bad === stations.length ? `ok   the added post was found at every station (${secs} s)` : `FAIL found at ${bad} of ${stations.length}`); process.exit(bad === stations.length ? 0 : 1); }
console.log(bad || fail ? `FAIL ${bad} of ${stations.length} stations differ (${secs} s)` : `ok   all ${stations.length} stations the same, ${A.st.reduce((n, r) => n + r.length, 0)} figures' rows (${secs} s)`);
process.exit(bad || fail ? 1 : 0);
