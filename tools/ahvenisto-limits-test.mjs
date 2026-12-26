// The Ahvenisto circuit's track limits and hidden gates (src/race/ahvlimits.js, raplagates.js), no page: some 10 seconds.
//   node tools/ahvenisto-limits-test.mjs [page]        (page: laps through the lap timer of a real page too; vite dev server on 5198, Playwright, a minute)
// Its last part holds the ground Martin drew (src/race/ahvrelax.js): nothing counted anywhere on it and no gate missed, the seconds
// counted from its line outwards, and no short cut over it that counts and saves more than its seconds.
import { readFileSync } from 'node:fs';
import { ahvLimits, AHV_FREE, AHV_OUT_MORE } from '../src/race/ahvlimits.js';
import { raplaLimits, partsOf, DIMS, LIGHT, PEN } from '../src/race/raplalimits.js';
import { lapGates, throughGate } from '../src/race/lapgates.js';
import { AHV_RELAX } from '../src/race/ahvrelax.js';
const LAP = JSON.parse(readFileSync(new URL('../src/race/ahvenisto.json', import.meta.url)));
const P = LAP.pts, N = P.length, HW = LAP.hw;
let bad = 0;
const ok = (c, what, more = '') => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}${more ? '  (' + more + ')' : ''}`); if (!c) bad++; };
const lim = ahvLimits(LAP);
// the lap's right at point i, and which side a bend's inside is (the chord's bow over 5 points)
const nrm = (i) => { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [-dz / l, dx / l]; };
const yawAt = (i) => { const a = P[(i - 1 + N) % N], b = P[(i + 1) % N]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); };
const bowAt = (i, w = 10) => { const a = P[(i - w + N) % N], b = P[(i + w) % N], [nx, nz] = nrm(i); return ((a[0] + b[0]) / 2 - P[i][0]) * nx + ((a[1] + b[1]) / 2 - P[i][1]) * nz; };
// a drive along the middle, one sample a point, with the car moved sideways by off(i) metres (to the right)
const drive = (off) => { const xs = [], zs = [], ws = []; for (let i = 0; i <= N; i++) { const j = i % N, [nx, nz] = nrm(j), o = off(j); xs.push(P[j][0] + nx * o); zs.push(P[j][1] + nz * o); ws.push(yawAt(j)); } return [xs, zs, ws]; };
ok(lim.penIn(...drive(() => 0), DIMS) === 0, 'a lap along the middle costs nothing');
ok(lim.penIn(...drive((i) => 0.4 * Math.sin(i / 9) * HW[i]), DIMS) === 0, 'weaving inside the lines costs nothing');
// the sharpest bends: the point where the chord bows most, and its inside
const bends = []; for (let i = 0; i < N; i++) { const b = bowAt(i); if (Math.abs(b) > 3 && Math.abs(b) >= Math.abs(bowAt((i + 1) % N)) && Math.abs(b) >= Math.abs(bowAt((i - 1 + N) % N))) bends.push([i, Math.sign(b)]); }
ok(bends.length >= 6, 'bends found', bends.length);
const h = DIMS[2];
// (the drawn ground: each line's side, 1 right, -1 left, its first lap point and how many on it reaches; and the bends of the white
// line's own rule, those with none of it at their apex on the side looked at)
const edge = (i, s) => { i = (i % N + N) % N; const [nx, nz] = nrm(i); return [P[i][0] + nx * s * HW[i], P[i][1] + nz * s * HW[i]]; };
const nearEdge = (q) => { let b = null; for (const s of [1, -1]) for (let i = 0; i < N; i++) { const e = edge(i, s), d = Math.hypot(e[0] - q[0], e[1] - q[1]); if (!b || d < b.d) b = { d, s, i }; } return b; };
const zones = AHV_RELAX.map((c) => { const a = nearEdge(c[0]), b = nearEdge(c[c.length - 1]); return { c, s: a.s, i: a.i, n: (b.i - a.i + N) % N, same: a.s === b.s, off: Math.max(a.d, b.d) }; });
const drawn = (i, s, room = 6) => zones.some((z) => z.s === s && (i - z.i + room + N) % N <= z.n + 2 * room);
let inLight = 0, inPen = 0, ins = 0;
for (const [i, s] of bends) {
  // all four wheels a little past the inside line at the apex: the car's middle HW + half track + d
  const one = (side, d) => { const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 ? side * (HW[j] + h + d) : 0)); return lim.penIn(xs, zs, ws, DIMS); };
  if (!drawn(i, s)) {
    ins++;
    if (one(s, 0.2) === 0 && one(s, AHV_FREE + 0.15) === LIGHT) inLight++;
    if (one(s, AHV_FREE + 1.3) === PEN) inPen++;
  }
}
ok(ins && inLight === ins, 'inside of every bend with no ground drawn: 0.2 m past free, 0.45 m past +2 s', `${inLight}/${ins} of ${bends.length}`);
ok(inPen === ins, 'inside of the same: 1.6 m past +5 s', `${inPen}/${ins}`);
// everywhere else that no ground is drawn: how far past the white line the innermost wheel may be, FREE or OUT_MORE more
{
  const seen = {};
  for (let i = 0; i < N; i += 3) for (const s of [1, -1]) {
    if (drawn(i, s, 9)) continue;
    const [nx, nz] = nrm(i), at = (d) => { const e = s * (HW[i] + h + d); return lim.over(P[i][0] + nx * e, P[i][1] + nz * e, yawAt(i), DIMS, i)?.[1] ?? 0; };
    let d = 0; while (d < 3 && !(at(d) > 0.2)) d += 0.05;
    const r = Math.abs(d - AHV_FREE) < 0.15 ? 'in' : Math.abs(d - AHV_FREE - AHV_OUT_MORE) < 0.15 ? 'out' : 'other';
    seen[r] = (seen[r] || 0) + 1;
  }
  ok(seen.in > 50 && seen.out > 10 && !seen.other, `with no ground drawn: free up to ${AHV_FREE} m past the white line, or ${AHV_FREE + AHV_OUT_MORE} on a part's outside`, JSON.stringify(seen));
}
// a part charged once: twice over the same inside costs the same
{ const [i, s] = bends.find(([i, s]) => !drawn(i, s, 12)); const [xs, zs, ws] = drive((j) => (Math.abs(j - i) <= 2 || Math.abs(j - i - 6) <= 1 ? s * (HW[j] + h + 0.6) : 0)); ok(lim.penIn(xs, zs, ws, DIMS) === LIGHT, 'a bend charged once a lap'); }
// Rapla's own limits are what they were
const R = JSON.parse(readFileSync(new URL('../src/race/rapla.json', import.meta.url)));
ok(raplaLimits(R).starts.join() === partsOf(R.pts).join(), "Rapla's parts unchanged");
// the gates: every 10 m or so, none near the crossing, checkpoints kept
const g = lapGates(LAP), hid = g.filter((q) => q.cp < 0);
ok(g.filter((q) => q.cp >= 0).length === LAP.checkpoints.length, 'checkpoint gates kept', g.filter((q) => q.cp >= 0).map((q) => q.i).join());
let gap = 0; for (let k = 1; k < g.length; k++) gap = Math.max(gap, g[k].i - g[k - 1].i);
ok(hid.length > 200 && gap * 2 <= 60, 'a hidden gate every 10 m, the longest gap under 60 m', `${hid.length} gates, longest ${gap * 2} m`);
// the crossing: where the lap passes within 16 m of a far part of itself
const far = []; for (let i = 0; i < N; i += 1) for (let j = 0; j < N; j += 1) if (Math.abs(((j - i + N + N / 2) % N) - N / 2) > 14 && Math.hypot(P[i][0] - P[j][0], P[i][1] - P[j][1]) < 16) { far.push(i); break; }
ok(far.length > 0 && far.length < 40, 'the crossing found and small', `points ${far[0]}..${far[far.length - 1]}, ${far.length}`);
ok(!hid.some((q) => far.includes(q.i)), 'no hidden gate at the crossing');

// ---- the ground Martin drew (26 Dec 2026)
ok(zones.every((z) => z.same && z.off < 0.02 && z.n > 10 && z.n < 200), `${zones.length} drawn lines, each from a white line to the same one`);
const Z0 = [0, 0, 0];
// how far out the limit lies at each lap point, right and left
const LIM = [1, -1].map((s) => P.map((_, i) => { const [nx, nz] = nrm(i); let d = HW[i]; for (let e = HW[i]; e < HW[i] + 60; e += 0.25) { if (lim.least(P[i][0] + nx * s * e, P[i][1] + nz * s * e, 0, Z0, i) > 0) break; d = e; } return d; }));
const limitAt = (i, s) => LIM[s > 0 ? 0 : 1][(i % N + N) % N];
// a lap's gates as the server takes them (worker/index.js checkTrace): the next one, or the one after it
const pass = (gate, a, b) => { for (;;) { if (g[gate] && throughGate(g[gate], a[0], a[1], b[0], b[1])) gate++; else if (g[gate + 1] && throughGate(g[gate + 1], a[0], a[1], b[0], b[1])) gate += 2; else return gate; } };
const gates = (pts, from = 0) => { for (let k = 1; k < pts.length; k++) from = pass(from, pts[k - 1], pts[k]); return from; };
const yaws = (pts) => pts.map((_, k) => { const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)]; return Math.atan2(b[0] - a[0], -(b[1] - a[1])); });
const secs = (pts, ws = yaws(pts)) => lim.penIn(pts.map((p) => p[0]), pts.map((p) => p[1]), ws, DIMS);
let seed = 5; const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
// laps that go out to anywhere on every zone's ground, wandering in and out as they like, and one right along every line
{
  let pen = 0, short = 0;
  const LAPS = 60;
  for (let l = 0; l < LAPS; l++) {
    const o = new Float64Array(N);
    for (const z of zones) {
      const w1 = 5 + rnd() * 20, w2 = 5 + rnd() * 9, a = rnd() * 7, b = rnd() * 7;
      for (let k = 0; k <= z.n; k++) {
        const i = (z.i + k) % N, u = l ? Math.min(1, Math.max(0, 0.5 + 0.45 * Math.sin(k / w1 + a) + 0.25 * Math.sin(k / w2 + b))) : 1;
        // (whole again by its ends, a car's width inside its line)
        o[i] = z.s * Math.max(0, limitAt(i, z.s) - 0.3) * u * Math.min(1, k / 6, (z.n - k) / 6);
      }
    }
    const pts = []; for (let i = 0; i <= N; i++) { const j = i % N, [nx, nz] = nrm(j); pts.push([P[j][0] + nx * o[j], P[j][1] + nz * o[j]]); }
    if (secs(pts)) pen++;
    if (gates(pts) !== g.length) short++;
  }
  ok(!pen, `${LAPS} laps all over the drawn ground cost nothing`, pen && `${pen} did`);
  ok(!short, 'and miss no gates', short && `${short} did`);
}
// past a line, beside every 2 m of it: the innermost wheel up to FREE past it free, then +2 s, a metre further +5 s
{
  let all = 0, bad0 = 0, bad2 = 0, bad5 = 0;
  for (const z of zones) for (let j = 1; j + 2 < z.c.length; j++) {
    const [ax, az] = z.c[j], [bx, bz] = z.c[j + 1], l = Math.hypot(bx - ax, bz - az), tx = (bx - ax) / l, tz = (bz - az) / l;
    for (let u = 1; u < l; u += 2) {
      // (outwards: to the right of the line's way for a line on the lap's right)
      const at = (d) => { const e = h + d, q = [ax + tx * u - tz * z.s * e, az + tz * u + tx * z.s * e]; let i = z.i, b = Infinity; for (let k = 0; k <= z.n; k++) { const p = P[(z.i + k) % N], v = Math.hypot(p[0] - q[0], p[1] - q[1]); if (v < b) { b = v; i = (z.i + k) % N; } } return lim.over(q[0], q[1], Math.atan2(tx, -tz), DIMS, i)?.[1] ?? 0; };
      // (not in a bow of the line, or by the white line's own room or another line, where less than that has been left)
      const m0 = at(0.15), m2 = at(0.9), m5 = at(1.9);
      all++;
      if (m0 > 0.2) bad0++;
      if (!(m2 > 0.2 && m2 <= 1.2)) bad2++;
      if (!(m5 > 1.2)) bad5++;
    }
  }
  ok(!bad0, 'a wheel 0.15 m past any drawn line is free', `${all} places`);
  ok(bad2 < all * 0.1, '0.9 m past it: +2 s nearly everywhere', `${all - bad2}/${all}`);
  ok(bad5 < all * 0.1, '1.9 m past it: +5 s nearly everywhere', `${all - bad5}/${all}`);
}
// short cuts: a straight line from one lap point to one up to 440 m on, from and to the limits, the white lines and the middle
{
  const S = [0]; for (let i = 0; i < N; i++) S.push(S[i] + Math.hypot(P[(i + 1) % N][0] - P[i][0], P[(i + 1) % N][1] - P[i][1]));
  const mid = Array.from({ length: N + 1 }, (_, i) => P[i % N]), by = [0];
  for (let i = 1; i <= N; i++) by.push(pass(by[i - 1], mid[i - 1], mid[i]));
  ok(by[N] === g.length, 'the middle passes every gate');
  const FAST = 25, WIN = 30, sides = (i) => [0.5 - limitAt(i, -1), -HW[i], 0, HW[i], limitAt(i, 1) - 0.5];
  let tried = 0, counts = 0, pays = 0, most = [0, 0, 0];
  for (let a = 2; a < N - 8; a += 4) for (let n = 6; n <= 220 && a + n <= N - 2; n += 3) {
    const b = a + n, na = nrm(a), nb = nrm(b);
    for (const sa of sides(a)) for (const sb of sides(b)) {
      const A = [P[a][0] + na[0] * sa, P[a][1] + na[1] * sa], B = [P[b][0] + nb[0] * sb, P[b][1] + nb[1] * sb], l = Math.hypot(B[0] - A[0], B[1] - A[1]), saved = S[b] - S[a] - l;
      if (saved < 4) continue;
      tried++;
      const cut = [], m = Math.ceil(l); for (let k = 0; k <= m; k++) cut.push([A[0] + (B[0] - A[0]) * k / m, A[1] + (B[1] - A[1]) * k / m]);
      const end = Math.min(N, b + WIN);
      if (gates([P[a], ...cut, ...mid.slice(b, end + 1)], by[a]) !== by[end]) continue;
      counts++;
      const pen = secs(cut);
      if (pen && saved / FAST > pen) pays++;
      if (!pen && saved > most[0]) most = [saved, a * 2, b * 2];
    }
  }
  ok(!pays, 'no short cut that counts saves more than its seconds', `${tried} tried, ${counts} count`);
  ok(most[0] < 20, 'and none over the free ground alone saves 20 m', `${most[0].toFixed(1)} m at the most, from ${most[1]} to ${most[2]} m`);
}

// ---- the same through the page's own lap timer (race.js): its seconds, its 300 m off the track, its gates
if (process.argv.includes('page')) {
  const { createRequire } = await import('node:module');
  const require = createRequire(import.meta.url);
  const { chromium } = require(require.resolve('playwright', { paths: [process.cwd(), '/opt/node22/lib/node_modules', ...(process.env.NODE_PATH || '').split(':')] }));
  // a lap from 20 points before the line to 20 after it, o(i) metres to the right of the middle, in steps of 0.5 m or so
  const path = (o) => {
    const q = []; for (let i = -20; i <= N + 20; i++) { const j = (i + N) % N, [nx, nz] = nrm(j), m = i < 0 || i > N ? 0 : o(j); q.push([P[j][0] + nx * m, P[j][1] + nz * m]); }
    const out = []; for (let k = 0; k + 1 < q.length; k++) { const [a, b] = [q[k], q[k + 1]], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.5)), w = Math.atan2(b[0] - a[0], -(b[1] - a[1])); for (let e = 0; e < n; e++) out.push([a[0] + (b[0] - a[0]) * e / n, a[1] + (b[1] - a[1]) * e / n, w]); }
    return out;
  };
  const wide = (past = -0.3, only = null) => { const o = new Float64Array(N); for (const z of only ? [only] : zones) for (let k = 0; k <= z.n; k++) { const i = (z.i + k) % N; if (i > 4 && i < N - 4) o[i] = z.s * (limitAt(i, z.s) + past) * Math.min(1, k / 6, (z.n - k) / 6); } return (i) => o[i]; };
  const long = zones.reduce((a, b) => (Math.max(...P.map((_, i) => (drawn(i, b.s, 0) && (i - b.i + N) % N <= b.n ? limitAt(i, b.s) : 0))) > Math.max(...P.map((_, i) => (drawn(i, a.s, 0) && (i - a.i + N) % N <= a.n ? limitAt(i, a.s) : 0))) ? b : a));
  const cut = path(() => 0);
  const [a, b] = [2140, 2290].map((m) => cut.findIndex(([x, z]) => Math.hypot(x - P[m / 2][0], z - P[m / 2][1]) < 0.6));
  const n = Math.ceil(Math.hypot(cut[b][0] - cut[a][0], cut[b][1] - cut[a][1]) / 0.5), w = Math.atan2(cut[b][0] - cut[a][0], -(cut[b][1] - cut[a][1]));
  const over = [...cut.slice(0, a), ...Array.from({ length: n }, (_, k) => [cut[a][0] + (cut[b][0] - cut[a][0]) * k / n, cut[a][1] + (cut[b][1] - cut[a][1]) * k / n, w]), ...cut.slice(b)];
  const cases = [
    ['a lap along the middle', path(() => 0), 0],
    ['a lap right along every drawn line', path(wide()), 0],
    [`3 m past the deepest one alone (${long.i * 2} m on)`, path(wide(3, long)), null],
    ['a cut over the inside of the hairpin at 2200 m, between two drawn lines', over, 'refused'],
  ];
  const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const page = await br.newPage({ viewport: { width: 640, height: 360 } });
  await page.goto(`http://localhost:5198/?fin=1&city=hameenlinna&q=low`, { timeout: 240000 });
  await page.waitForFunction(() => window.__game?.race?.() && __game.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 240000 });
  await page.evaluate(() => { const r = __game.race(); window.__lapUpdate = r.update; r.update = () => {}; });
  for (const [name, pts, want] of cases) {
    const r = await page.evaluate(async ([pts, spec]) => {
      const race = __game.race(), n0 = race.laps.length, { createRxWay } = await import('/src/race/ahvrxway.js'), way = createRxWay(race.track);
      let time = 1000, gravel = false; const said = [];
      race.cancel('', false);
      document.querySelector('#lapmsg').classList.remove('cancel');
      for (const [x, z, yaw] of pts) {
        time += 0.033;
        way.update(x, z, 0.033); gravel ||= way.sure;
        __lapUpdate.call(race, { x, z, yaw, time, vx: 30, spec }, 'w201', '190E');
        const t = document.querySelector('#toast')?.textContent; if (t && /LIMITS|CANCEL|MISSED/.test(t) && said.at(-1) !== t) said.push(t);
        const m = document.querySelector('#lapmsg.cancel')?.textContent; if (m && said.at(-1) !== m) said.push(m);
      }
      const l = race.laps.length > n0 ? race.laps.at(-1) : null;
      race.cancel('', false);
      return { lap: !!l, pen: l?.pen || 0, said, gravel };
    }, [pts, { wheelbase: 2.665, cgFront: 0.47, track: 1.428 }]);
    const fine = want === 'refused' ? !r.lap : r.lap && !r.gravel && (want == null ? r.pen > 0 : r.pen === want);
    ok(fine, `page: ${name}`, JSON.stringify(r));
  }
  await br.close();
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
