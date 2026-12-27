// Does a whole lap of Pirita-Kose take the same time with the lap's new look and without it? (Martin, 27 Dec 2026, of the lap redone in
// Blender: "make sure that tha track drives the same in terms of lap times")
//   node tools/pirita-same-lap-test.mjs [port=5198] [car=w201] [off=city=tallinn&blender=0] [on=city=tallinn] [from=0] [to=]
// (dev server.) Two pages, each with the game's own physics and the same robot drivers going round the lap together, 100 m at a time while the
// map loads ahead: `line` keeps to the road's middle, `quick` brakes late and leans on the tyres' grip, `wide` runs along the right hand edge,
// where the tyre walls, sacks and rails stand, `left` along the left one. Each one's time, place and speed is compared every 100 m, the lap's time to the step
// (1/60 s). tools/tln-parity.mjs holds what stands where; this holds what it is like to drive past it.
import { createRequire } from 'module';
import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const LAP = JSON.parse(fs.readFileSync(new URL('../src/race/pirita.json', import.meta.url))), P = LAP.pts, HW = LAP.hw, N = P.length;
const from = +arg('from', 0), to = Math.min(N, +arg('to', N)), STEP = Math.round(100 / (LAP.length / N)), WAYS = { line: [3.2, 0], quick: [6, 0], wide: [4.5, 1], left: [4.5, -1] };

// one driver's piece of the lap, from where it stood to the next stop
function drive({ way: [grip, side], key, i0, i1, P, HW, step }) {
  const g = __game, car = g.car, N = P.length, S = (window.__robots ||= {}), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  const flat = (o) => { const r = {}; for (const k of Object.keys(o)) { const v = o[k]; if (typeof v === 'number' || typeof v === 'boolean' || v === null) r[k] = v; else if (ArrayBuffer.isView(v)) r[k] = v.slice(); else if (Array.isArray(v) && v.every((q) => typeof q === 'number')) r[k] = v.slice(); } return r; };
  const back = (r) => { for (const k of Object.keys(r)) { const v = r[k]; if (ArrayBuffer.isView(v)) car[k].set(v); else if (Array.isArray(v)) car[k] = v.slice(); else car[k] = v; } };
  let me = S[key];
  const onRoad = (i) => {
    const a = P[i % N], b = P[(i + 1) % N];
    g.place({ x: a[0], z: a[1], yaw: Math.atan2(b[0] - a[0], -(b[1] - a[1])) });
    for (const f of Object.keys(car)) if (typeof car[f] === 'number' && !/^(x|z|y|yaw|hy|a|b|iz|halfLen|halfWid|topH)$/.test(f)) car[f] = 0;
    car.gear = 1; car.rpm = 750; car.load = 1; car.surface = 1; car.goodX = car.x; car.goodZ = car.z; car.goodYaw = car.yaw; car.goodY = car.y; car.lastGround = null;
  };
  if (!me) {
    onRoad(i0);
    me = S[key] = { i: i0, k: 0, hits: 0, put: 0 };
  } else back(me.car);
  // (every stack back in its place, and from here on the stacks move with the robot's steps alone, not with the page's frames, whose number differs)
  const T = window.__tyres; T.mendTyreWalls(g.world); g.pirita()?.mend();
  const bend = (i) => { const a = P[(i - 5 + N) % N], b = P[i % N], c = P[(i + 5) % N]; return Math.abs(wrap(Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]))) / 10; };
  let seed = (i0 * 7919 + key.length * 77 + 12345) >>> 0; const rnd = Math.random;
  Math.random = () => { if (/generateUUID/.test(new Error().stack)) return rnd(); seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
  let n = 0;
  while (me.i < i1) {
    let d = 1e9, j = me.i;
    for (let m = me.i; m <= me.i + 8; m++) { const q = P[m % N], e = Math.hypot(car.x - q[0], car.z - q[1]); if (e < d) { d = e; j = m; } }
    me.i = j;
    // (off into the woods, or fast against something for good: back on the road, as a player's H; counted)
    if (d > 14 || ++n > 1200) { onRoad(j + 4); me.i = j + 4; me.put++; me.back = me.still = n = 0; me.k++; continue; }
    let sp = 60; for (let a = 0; a < 70; a += 2) sp = Math.min(sp, Math.sqrt(grip / Math.max(bend(j + a), 1e-4) + 2 * 5 * a * step));
    const v = Math.hypot(car.vx, car.vy), t = j + 3 + Math.round(v * 0.22), a = P[t % N], b = P[(t + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, o = side * (HW[t % N] - 0.6);
    const e = wrap(Math.atan2(a[0] - ((b[1] - a[1]) / l) * o - car.x, -(a[1] + ((b[0] - a[0]) / l) * o - car.z)) - car.yaw);
    // (stood still against something: back off for a second)
    me.still = v < 0.7 && me.k > 120 ? (me.still || 0) + 1 : 0; if (me.still > 40) me.back = 70;
    if (me.back > 0) { me.back--; g.step({ down: 1, steer: -Math.sign(e) }, 1); } else g.step({ up: Math.max(0, Math.min(1, (Math.max(7, sp) - car.vx) * 0.6)), down: car.vx > sp + 1 ? 0.8 : 0, steer: Math.max(-1, Math.min(1, e * 1.8)) }, 1);
    T.tickTyreWalls(g.world, car, 1 / 60);
    me.k++; if (car.hit > 0.5) me.hits++;
  }
  Math.random = rnd; me.car = flat(car);
  const q = (v) => Math.round(v * 1e4);
  return { t: me.k, row: [me.k, me.hits, q(car.x), q(car.z), q(car.y), q(car.yaw), q(car.vx), q(car.vy)].join(','), v: car.vx * 3.6, hits: me.hits, put: me.put };
}

async function run(q) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), out = { q, st: {}, errors: [] };
  try {
    const ctx = await b.newContext({ viewport: { width: 320, height: 180 } });
    await ctx.addInitScript((car) => { localStorage.setItem('kvissuroam.car', car); localStorage.setItem('kvissuroam.gfx', 'low'); }, arg('car', 'w201'));
    const p = await ctx.newPage();
    p.on('pageerror', (e) => out.errors.push(e.message));
    await p.goto(`http://127.0.0.1:${arg('port', 5198)}/?drive&nointro&${q}`, { timeout: 120000 });
    await p.waitForFunction(() => window.__game?.step && __game.car && __game.world, null, { timeout: 120000 });
    await p.evaluate(async () => { window.__tyres = await import('/src/cars/tyrewall.js'); });
    out.car = await p.evaluate(() => __game.car.spec.id);
    for (let i = from; i < to; i += STEP) {
      const m = P[Math.min(N - 1, i + (STEP >> 1))], calm = i === from ? 20 : 6;
      await p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 280); __game.place({ x, z, yaw: 0 }); }, m);
      for (let k = 0, ok = 0; k < 600 && ok < calm; k++) { await p.waitForTimeout(60); ok = await p.evaluate(() => { const g = __game; g.jobs.drain(); return g.world.ready(g.car.x, g.car.z) && g.world.pending() === 0 && g.jobs.pending === 0; }) ? ok + 1 : 0; if (k === 599) out.errors.push(`lap point ${i} never settled`); }
      for (const [key, way] of Object.entries(WAYS)) (out.st[key] ||= []).push(await p.evaluate(drive, { way, key, i0: i, i1: Math.min(to, i + STEP), P, HW, step: LAP.length / N }));
    }
  } finally { await b.close(); }
  return out;
}
const t0 = Date.now(), [A, B] = await Promise.all([run(arg('off', 'city=tallinn&blender=0')), run(arg('on', 'city=tallinn'))]);
let bad = 0;
for (const r of [A, B]) if (r.errors.length) { bad++; console.log(`FAIL ${r.q}: ${r.errors.slice(0, 3).join(' | ')}`); }
for (const key of Object.keys(WAYS)) {
  const a = A.st[key], b = B.st[key], at = a.findIndex((r, i) => r.row !== b[i].row), T = (r) => (r.at(-1).t / 60).toFixed(3);
  console.log(`${at < 0 ? 'ok  ' : 'DIFF'} ${A.car} ${key.padEnd(5)} before ${T(a)} s, now ${T(b)} s, fastest ${Math.max(...a.map((r) => r.v)).toFixed(0)} km/h, in touch with something ${a.at(-1).hits} steps${a.at(-1).put ? `, put back on the road ${a.at(-1).put} times` : ''}`);
  if (at >= 0) { bad++; console.log(`     first at lap point ${from + (at + 1) * STEP}\n     ${a[at].row}\n     ${b[at].row}`); }
}
console.log(`${bad ? 'FAIL' : 'ok  '} ${((Date.now() - t0) / 1000).toFixed(0)} s`);
process.exit(bad ? 1 : 0);
