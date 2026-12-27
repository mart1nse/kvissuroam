// Toomemägi's remaster changes nothing physical (Martin 22 Dec 2026, of ChatGPT's plan in agents/from-chatgpt.md: "Freeze
// every physical boundary and timing rule for existing lap records"; TOOME_PREVIEW in src/city.js, every Tartu page's since
// 24 Dec 2026). Two pages, `?city=tartu&blender=0` (the city as it was) and `?city=tartu`, are taken round the lap the same
// way and compared:
//  - the world under the lap: at every 2 m along it and every metre 16 m to each side, the ground's height and what a car
//    standing there stands on, its surface, a kerb, the walls' distance field, ceilings, decks, piers, railings, ledges,
//    solids and tree trunks near it, and the count and places of the world's walls, decks and gates;
//  - short drives: at each station (every 80 m) the car is put on the lap's line pointing along it and 20 degrees to each
//    side, at 65 km/h, and driven 2.5 s through the game's own physics and what it bumps into and knocks over in Tartu
//    (`__game.step`: stepCar, the trackside's walls and kerbs and trees, the props, the shelters, Orident's glass, the
//    fences), its place, heading, speed and height every quarter second, and Orident's state after it.
// Each station waits until the world round it has loaded and the places near it have built, so a remastered piece that
// builds later or differently is compared once it is there. The figures are rounded to a tenth of a millimetre.
// Needs the dev server (npx vite --port 5198) and Playwright. The whole lap in three parts side by side
// (from=0 to=800, from=800 to=1600, from=1600) is some 10 minutes on this machine. Run it on a copy of the tree with its
// own server (port=5199): a file saved meanwhile reloads the page under it.
//   node tools/toome-parity.mjs [port=5198] [every=40] [from=0] [to=2390] [json=out.json] [only=off|on] [on=city=tartu] [prove=1]
//        [at=1840,1920] (those stations alone: the ones a run found, after a fix)
//   lap=audru | lap=rx: the same for the Audru circuit and its rallycross (Pärnu's page as everybody has it since 23 Dec 2026,
//   PRN_PREVIEW, against ?blender=0, the page of before), and once for the whole place, the paddock and the way in too: every thin solid and the walls' distance
//   field metre by metre (area=0 without)
//   lap=raadi | lap=drag | lap=erm: the same along the Majoraadi stage and the drag strip of a Tartu page, and along the ERM jump: from
//   the runway up over the roof's middle and on over the 790 m of ground west of it a jump comes down on
//   lap=kart | lap=sm: Rapla's two laps (the same: RPL_PREVIEW against ?blender=0), the kart track's whole place too; what the paddock has
//   new (the solids of src/world/rpl/trackplan.json, none within 16.5 m of a lap) is told apart and must all stand there
// prove=1: the second page gets a post 4 cm thick 5 m to the side of each station, and must be found out (exit 0 when it is).
// Exit code 1 on any difference, with the first ones listed by station and what differed.
import { createRequire } from 'module';
import fs from 'fs';
import { ermAt } from '../src/world/ermroof.js';

const require = createRequire(import.meta.url);
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || `${k}=${d}`).slice(k.length + 1);
const port = arg('port', 5198), every = +arg('every', 40), only = arg('only', ''), json = arg('json', ''), prove = arg('prove', '') === '1';
const COURSE = {
  // (open: houses beside the lap that one drives into since 27 Dec 2026, [corner, along, across, how wide, how deep]: what stands and lies behind their
  // front wall is another on purpose and is not compared; everything before it and all drives are. The Vanemuine concert house, from 0.6 m behind its wall)
  toome: { file: 'track', q: 'city=tartu&blender=0', on: 'city=tartu', flag: 'TOOME_PREVIEW', open: [{ o: [1488.95, 3242.27], d: [0.770, -0.637], n: [0.637, 0.770], w: 41, l: 42 }] },
  audru: { file: 'audru', q: 'audru=1&city=parnu&blender=0', on: 'audru=1&city=parnu', flag: 'PRN_PREVIEW', area: [-460, -470, 420, 640] },
  raadi: { file: 'raadi', q: 'city=tartu&blender=0', on: 'city=tartu', flag: 'TOOME_PREVIEW' },
  drag: { file: 'dragpath', q: 'city=tartu&blender=0', on: 'city=tartu', flag: 'TOOME_PREVIEW' },
  // (under: the entrance and its hall, open to drive through since 26 Dec 2026, lie under the roof there: the roof's own figure alone is held to)
  erm: { file: 'ermjump', q: 'city=tartu&blender=0', on: 'city=tartu', flag: 'TOOME_PREVIEW', under: [240, 280, 320] },
  rx: { file: 'audrurx', q: 'audru=1&city=parnu&blender=0', on: 'audru=1&city=parnu', flag: 'PRN_PREVIEW' },
  kart: { file: 'rapla', q: 'city=rapla&blender=0', on: 'city=rapla', flag: 'RPL_PREVIEW', area: [-240, -260, 260, 220] },
  sm: { file: 'raplasm', q: 'city=rapla&blender=0', on: 'city=rapla', flag: 'RPL_PREVIEW' },
}[arg('lap', 'toome')];
// (the ERM jump is no course: a straight line, 2 m a point, over the hall's roof from 500 m east of its middle to 960 m west)
const LAP = COURSE.file === 'ermjump' ? { length: 1460, pts: Array.from({ length: 731 }, (_, k) => ermAt(500 - k * 2, 0)) } : JSON.parse(fs.readFileSync(new URL(`../src/race/${COURSE.file}.json`, import.meta.url)));
// what stands there new on the flagged page, on purpose: [x, z, turn, half sizes] of each solid (a thick one is in the walls'
// distance field, not in the solids' list: `fresh` says how far the nearest new one is, and where it is the nearest thing the
// field may differ)
const NEW = COURSE.file.startsWith('rapla') ? JSON.parse(fs.readFileSync(new URL('../src/world/rpl/trackplan.json', import.meta.url))).solids : [];
const fresh = (x, z) => Math.min(1e3, ...NEW.map(([X, Z, yaw, hx, hz]) => { const c = Math.cos(yaw), s = Math.sin(yaw), dx = x - X, dz = z - Z; return Math.hypot(Math.max(0, Math.abs(c * dx - s * dz) - hx), Math.max(0, Math.abs(s * dx + c * dz) - hz)); }));
const N = LAP.pts.length, at = arg('at', '').split(',').filter(Boolean).map(Number);
const from = at.length ? Math.min(...at) : +arg('from', 0), to = at.length ? Math.max(...at) + 1 : Math.min(N, +arg('to', N));
const CALM = +arg('calm', 40);      // frames in a row with nothing loading or queued before a station is read
const stations = [...at];
if (!at.length) for (let i = from; i < to; i += every) stations.push(i);

async function run(q, post = false) {
  const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
  const out = { q, stations: [], errors: [] };
  try {
    const ctx = await b.newContext({ viewport: { width: 400, height: 225 } });
    await ctx.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'w201'); localStorage.setItem('kvissuroam.gfx', 'low'); });
    await ctx.addInitScript(() => { window.__frames = 0; const raf = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = (f) => raf((t) => { window.__frames++; f(t); }); });
    const page = await ctx.newPage();
    page.on('pageerror', (e) => out.errors.push(e.message));
    await page.goto(`http://localhost:${port}/?${q}`, { timeout: 300000 });
    await page.waitForFunction(() => window.__game?.step && __game.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 300000 });
    out.flag = await page.evaluate(async (f) => (await import('/src/city.js'))[f], COURSE.flag);
    // Put somewhere and settled: the ground round it loaded and nothing queued for `want` of the game's own frames in a
    // row (a place builds from its `update`, one place a frame, and the trackside's pieces a few a frame). Every square of
    // the map within `r` m is asked for by name: the game itself loads by where the camera is and how fast, and a drive
    // that ended in a wall left it waiting for the next one.
    const settle = async (i, r, want) => {
      await page.evaluate(async ([x, z, yaw, r]) => { await __game.world.loadAround(x, z, r); __game.place({ x, z, yaw }); }, [...pose(i), r]);
      let calm = 0, at = await page.evaluate(() => __frames);
      for (let k = 0; k < 400 && calm < want; k++) {
        await page.waitForTimeout(100);
        const [s, f] = await page.evaluate(() => { const g = __game, w = g.world; g.jobs.drain(); return [w.ready(g.car.x, g.car.z) && w.pending() === 0 && g.jobs.pending === 0, __frames]; });
        calm = s ? calm + (f - at) : 0;
        at = f;
        if (k % 40 === 39) await page.evaluate(([x, z, , r]) => __game.world.loadAround(x, z, r), [...pose(i), r]);
      }
      if (calm < want) out.errors.push(`station ${i} never settled`);
    };
    // (first once past the whole stretch and 300 points to each side: some places build only when several squares of the
    // map are loaded together, Kroonuaia's wants five, so when they are there hangs on how the squares came in)
    const t1 = Date.now();
    for (let i = from - 300; i < to + 300; i += 100) await settle(((i % N) + N) % N, 700, 10);
    // (the Majoraadi stage builds itself behind the loading bar, or as somebody drives up to it. This page stays in the menu, so where the start was too
    // slow for the first it is told once more here, its ground in: 26 Dec 2026, its arches were on one of the two pages alone)
    if (COURSE.file === 'raadi') { await settle(440, 700, 10); await page.evaluate(() => __game.stage().prebuild()); await settle(440, 700, 10); }
    console.log(`${q.padEnd(22)} the places built, ${((Date.now() - t1) / 1000).toFixed(0)} s`);
    // the whole place once: what stands anywhere in it
    if (COURSE.area && arg('area', '1') !== '0') {
      const [x0, z0, x1, z1] = COURSE.area;
      await page.evaluate(async ([x, z, r]) => { await __game.world.loadAround(x, z, r); }, [(x0 + x1) / 2, (z0 + z1) / 2, Math.hypot(x1 - x0, z1 - z0) / 2]);
      await settle(from, 700, CALM);
      const r = await page.evaluate(place, COURSE.area);
      out.area = r;
      console.log(`${q.padEnd(22)} the whole place: ${r.solids.length} thin solids, ${r.walls} m2 within walls`);
    }
    for (const i of stations) {
      const far = !NEW.length ? null : Array.from({ length: every }, (_, k) => { const j = (i + k) % N, a = LAP.pts[(j + N - 1) % N], b = LAP.pts[(j + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l; return Array.from({ length: 33 }, (_, m) => fresh(LAP.pts[j][0] + nx * (m - 16), LAP.pts[j][1] + nz * (m - 16))); });
      const t0 = Date.now();
      await settle(i, 260, CALM);
      if (post) await page.evaluate(([x, z, yaw]) => __game.world.addSolids([{ x: x + Math.cos(yaw) * 5, z: z + Math.sin(yaw) * 5, yaw: 0, hx: 0.02, hz: 0.02 }]), pose(i));
      const r = await page.evaluate(probe, { i, P: LAP.pts, N, every, NEW, far, OPEN: COURSE.open || [] });
      out.stations.push(r);
      console.log(`${q.padEnd(22)} station ${String(i).padStart(4)}  ${r.hash}  ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    }
  } finally { await b.close(); }
  return out;
}

function pose(i) {
  const P = LAP.pts, a = P[(i + N - 1) % N], c = P[(i + 1) % N];
  return [P[i][0], P[i][1], Math.atan2(c[0] - a[0], -(c[1] - a[1]))];
}

// in the page: every thin solid of a place, and the walls' distance field at each metre of it
function place([x0, z0, x1, z1]) {
  const w = __game.world, out = [], sdf = [];
  w.solidsNear((x0 + x1) / 2, (z0 + z1) / 2, Math.max(x1 - x0, z1 - z0) / 2, out);
  let walls = 0;
  for (let z = z0; z < z1; z++) { const row = []; for (let x = x0; x < x1; x++) { const d = w.sdfAt(x, z); if (d < 0) walls++; row.push(Math.round(Math.min(d, 9) * 100)); } sdf.push(row); }
  return { solids: out.map((b) => [b.x.toFixed(2), b.z.toFixed(2), b.hx.toFixed(2), b.hz.toFixed(2), b.yaw.toFixed(3), b.tall ?? ''].join(' ')).sort(), sdf, walls };
}

// in the page: the world along this station's stretch and three drives from it
function probe({ i, P, N, every, NEW, far, OPEN }) {
  const open = (x, z) => OPEN.some(({ o, d, n, w, l }) => { const a = x - o[0], b = z - o[1], s = a * d[0] + b * d[1], t = a * n[0] + b * n[1]; return s > -1 && s < w && t > 0 && t < l; });
  const g = __game, w = g.world, car = g.car;
  const q = (v) => (v == null || v === false ? 'n' : v === true ? 't' : typeof v === 'number' ? (Number.isFinite(v) ? Math.round(v * 1e4) : String(v)) : typeof v === 'object' ? 'o' : String(v));
  let h = 0x811c9dc5;
  const mix = (s) => { s = String(s); for (let k = 0; k < s.length; k++) { h ^= s.charCodeAt(k); h = Math.imul(h, 16777619) >>> 0; } };
  const parts = {}, rows = [], near = new Set(), trace = [], say = (k, v) => { mix(v); trace.push(`${k} ${v}`); };      // (the drives' figures kept, so a difference can be named)
  const part = (name, fn) => { const h0 = h; h = 0x811c9dc5; fn(); parts[name] = h.toString(16); h = (h0 ^ h) >>> 0; mix(name); };
  const nrm = (k) => { const a = P[(k + N - 1) % N], b = P[(k + 1) % N], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; };
  const out = [], tmp = [], rail = {}, old = (b) => !NEW.some(([x, z]) => Math.abs(b.x - x) < 0.02 && Math.abs(b.z - z) < 0.02);
  const KEEP = new Set(['x', 'z', 'y', 'yaw', 'hy', 'a', 'b', 'iz', 'halfLen', 'halfWid', 'topH']);
  const row = (v) => { mix(v); rows.push(v); };
  part('ground', () => {
    for (let k = i; k < i + every; k++) {
      const j = k % N, [nx, nz] = nrm(j);
      for (let m = -16; m <= 16; m++) {
        const x = P[j][0] + nx * m, z = P[j][1] + nz * m; if (open(x, z)) { row('open'); continue; }
        const y0 = w.heightAt(x, z), y = w.groundAt(x, z, y0 + 0.6);
        row([q(y0), q(y), q(w.surfaceAt(x, z, y)), q(w.kerbAt(x, z)), far && far[k - i][m + 16] <= w.sdfAt(x, z) + 0.6 ? 'new' : q(w.sdfAt(x, z)), q(w.ceilAt(x, z, y)), q(w.topAt(x, z)), q(w.deckUnder(x, z, y)?.name), q(w.roofAt?.(x, z))].join(','));
      }
    }
  });
  part('things', () => {
    for (let k = i; k < i + every; k += 2) {
      const j = k % N, [nx, nz] = nrm(j);
      for (let m = -16; m <= 16; m += 2) {
        const x = P[j][0] + nx * m, z = P[j][1] + nz * m; if (open(x, z)) continue;
        const y = w.groundAt(x, z, w.heightAt(x, z) + 0.6);
        out.length = 0; w.solidsNear(x, z, 2, out); const had = out.filter(old); mix('s' + had.length); for (const b of had) { const v = `solid at ${b.x.toFixed(2)}, ${b.z.toFixed(2)}, half sizes ${b.hx.toFixed(2)} x ${b.hz.toFixed(2)}, turned ${b.yaw.toFixed(3)}, tall ${q(b.tall)}`; mix(v); near.add(v); }
        tmp.length = 0; w.trunksNear?.(x, z, 2, tmp); mix('t' + tmp.length); for (const t of tmp) { const v = 'trunk ' + (typeof t === 'number' ? q(t) : [q(t.x ?? t[0]), q(t.z ?? t[1]), q(t.r ?? t[2])].join(',')); mix(v); near.add(v); }
        mix([q(w.pierAt(x, z, y, 1, rail) && rail.x), q(w.railPush(x, z, y, 1, rail) && rail.x), q(w.ledgePush(x, z, y, 1, rail) && rail.x), q(w.wallTop?.(x, z, y))].join(','));
      }
    }
  });
  part('lists', () => {
    // (within 7 km: a town at the end of the city's road, Rõngu, is on the new page alone and brings walls and decks of its own, 7.4 km from the drag strip)
    const here = (x, z) => Math.hypot(x - P[i][0], z - P[i][1]) < 7000, walls = (w.vectors.walls || []).filter((l) => !Array.isArray(l?.[0]) || here(l[0][0], l[0][1]));
    mix('w' + walls.length + ',' + JSON.stringify(walls).length);
    mix('d' + w.decks.filter((d) => here(d.pts[0][0], d.pts[0][1])).length);
  });
  // the drives: along the line and 20 degrees to each side, the props and glass as the drives before left them
  const a = P[(i + N - 1) % N], c = P[(i + 1) % N], yaw = Math.atan2(c[0] - a[0], -(c[1] - a[1]));
  for (const turn of [0, 0.35, -0.35]) {
    part('drive' + turn, () => {
      trace.push(`drive ${turn}`);
      // (what a knocked thing does is thrown by Math.random: the same throws on both pages, from the station and the drive)
      // (three.js draws four of them for the id of every mesh it makes, and a knocked lamp is one mesh more where it shows
      // its Blender shape: those take no throw from the drive)
      let seed = (i * 7919 + Math.round(turn * 100) + 12345) >>> 0;
      const rnd = Math.random;
      Math.random = () => { if (/generateUUID/.test(new Error().stack)) return rnd(); seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0; return seed / 4294967296; };
      g.place({ x: P[i][0], z: P[i][1], yaw: yaw + turn });
      // (a car put somewhere keeps what its last frames left in it, its wheels' spin, its clock, the ground's slope as it
      // was eased: every figure of it but where it is starts from nothing)
      for (const k of Object.keys(car)) if (typeof car[k] === 'number' && !KEEP.has(k)) car[k] = 0;
      car.gear = 1; car.rpm = 750; car.load = 1; car.surface = 1; car.goodX = car.x; car.goodZ = car.z; car.goodYaw = car.yaw; car.goodY = car.y; car.lastGround = null;
      car.vx = 18;
      for (let t = 0; t < 150; t++) {
        g.step({ throttle: t < 90 ? 0.6 : 0, brake: t >= 90 ? 0.5 : 0, steer: 0 }, 1);
        // (as far as something that stands there new, off the lap: the drives part there on purpose)
        if (NEW.length && NEW.some((b) => Math.abs(b[0] - car.x) < 5 + b[3] + b[4] && Math.abs(b[1] - car.z) < 5 + b[3] + b[4])) { say(`t${t}`, 'at something new'); break; }
        if (t % 15 === 14) say(`t${t}`, [q(car.x), q(car.z), q(car.y), q(car.yaw), q(car.vx), q(car.vy), q(car.hit), q(car.surface)].join(','));
      }
      Math.random = rnd;
      // (Orident's glass: how far its frame is bent has a kink rolled by Math.random as the house is built, orident.js
      // `noise`, so whether it is bent is compared, not how far)
      const o = g.orident()?.info?.();
      if (o) o.dent = o.dent > 0.01;
      say('orident', o ? JSON.stringify(o) : 'n');
    });
  }
  return { i, hash: h.toString(16), parts, trace, rows, near: [...near] };
}

const runs = [];
if (only !== 'on') runs.push(await run(arg('off', COURSE.q)));
const NEW_PAGE = COURSE.on || `${COURSE.q}&fin=1`, ON = arg('on', NEW_PAGE);   // (on=city=tartu: the plain page twice, how much the check itself wobbles; off=city=tartu "on=city=tartu&fin=1": everybody's page and the later effects')
if (only !== 'off') runs.push(await run(ON, prove));
if (json) fs.writeFileSync(json, JSON.stringify(runs, null, 1));
let fail = 0;
for (const r of runs) {
  console.log(`${r.q}: remaster ${r.flag ? 'on' : 'off'}, ${r.errors.length} page errors${r.errors.length ? ': ' + r.errors.slice(0, 3).join(' | ') : ''}`);
  if (r.errors.length) fail++;
}
if (runs.length === 2) {
  const [A, B] = runs;
  if (ON === NEW_PAGE && (A.flag || !B.flag)) { console.log('FAIL the switch: the first page must be off and the second on'); fail++; }
  if (A.area) {
    const lone = (a, b) => { const has = new Set(b); return a.filter((v) => !has.has(v)); }, one = lone(A.area.solids, B.area.solids), more = lone(B.area.solids, A.area.solids);
    const isNew = (v) => { const [x, z] = v.split(' ').map(Number); return NEW.some((q) => Math.abs(q[0] - x) < 0.02 && Math.abs(q[1] - z) < 0.02); }, two = more.filter((v) => !isNew(v));
    if (NEW.length) {
      // (each new solid in the list, or a wall in the field at its middle)
      const there = NEW.filter(([x, z]) => more.some((v) => { const [X, Z] = v.split(' ').map(Number); return Math.abs(X - x) < 0.02 && Math.abs(Z - z) < 0.02; }) || B.area.sdf[Math.round(z) - COURSE.area[1]]?.[Math.round(x) - COURSE.area[0]] < 60).length;
      console.log(`${there === NEW.length ? 'ok  ' : 'FAIL'} the whole place: ${there} of the ${NEW.length} new solids stand on the second page`); if (there !== NEW.length) fail++;
    }
    let n = 0, first = '';
    A.area.sdf.forEach((r, z) => r.forEach((v, x) => { if (Math.abs(v - B.area.sdf[z][x]) > 1 && !(NEW.length && fresh(COURSE.area[0] + x, COURSE.area[1] + z) <= v / 100 + 0.6)) { if (!n++) first = `at ${COURSE.area[0] + x}, ${COURSE.area[1] + z}: ${v / 100} / ${B.area.sdf[z][x] / 100} m`; } }));
    console.log(one.length || two.length || n ? `DIFF the whole place: ${one.length} thin solids only on the first page (${one.slice(0, 3).join(' | ')}), ${two.length} only on the second (${two.slice(0, 3).join(' | ')}), the walls' distance at ${n} places (${first})` : 'ok   the whole place: the same solids and walls');
    if (one.length || two.length || n) fail++;
  }
  let diff = 0;
  for (let k = 0; k < A.stations.length; k++) {
    const sa = A.stations[k], sb = B.stations[k];
    if (sa.hash === sb.hash) continue;
    if (COURSE.under?.includes(sa.i)) {
      const roof = (v) => v.slice(v.lastIndexOf(',')), n = sa.rows.filter((v, i) => roof(v) !== roof(sb.rows[i])).length, more = Object.keys(sa.parts).filter((p) => sa.parts[p] !== sb.parts[p] && !/^(ground|things|drive)/.test(p));
      if (!n && !more.length) { console.log(`ok   station ${sa.i}: its roof the same, the ground floor under it another on purpose`); continue; }
    }
    diff++;
    const what = Object.keys(sa.parts).filter((p) => sa.parts[p] !== sb.parts[p]);
    if (diff <= 20) console.log(`DIFF station ${sa.i} (lap point ${sa.i}, ${((sa.i * (LAP.length || 0)) / N).toFixed(0)} m): ${what.join(', ')}`);
    if (diff > 20) continue;
    for (const [one, other, who] of [[sa, sb, 'first'], [sb, sa, 'second']]) { const has = new Set(other.near), odd = one.near.filter((v) => !has.has(v)); if (odd.length) console.log(`     ${odd.length} only on the ${who} page: ${odd.slice(0, 4).join(' | ')}`); }
    const g = sa.rows.map((v, n) => (v === sb.rows[n] ? -1 : n)).filter((n) => n >= 0);
    if (g.length) { const n = g[0], j = (sa.i + Math.floor(n / 33)) % N; console.log(`     ${g.length} of ${sa.rows.length} ground points differ, the first beside lap point ${j} (${LAP.pts[j].map(Math.round)}), ${n % 33 - 16} m to its side: ${sa.rows[n]} / ${sb.rows[n]}`); }
    const l = sa.trace.findIndex((v, n) => v !== sb.trace[n]);
    if (l >= 0) console.log(`     first in ${sa.trace.slice(0, l + 1).reverse().find((v) => v.startsWith('drive'))}:\n       ${sa.trace[l]}\n       ${sb.trace[l]}`);
  }
  if (prove) { const all = diff === A.stations.length; console.log(all ? 'ok   the added post was found at every station' : `FAIL the added post was missed at ${A.stations.length - diff} stations`); process.exit(all ? 0 : 1); }
  console.log(diff ? `FAIL ${diff} of ${A.stations.length} stations differ` : `ok   all ${A.stations.length} stations the same, the world and the drives`);
  if (diff) fail++;
}
process.exit(fail ? 1 : 0);
