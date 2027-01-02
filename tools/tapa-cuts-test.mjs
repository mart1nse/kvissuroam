// Tapa's autocross rules without a page (src/race/taparules.js, rxwheels.js; Martin, 24 Dec 2026: "implement track limits (4
// wheels over edge + 50cm). also add the gates and reverse blocks and the usual shebang"): drives made by hand through the
// lap's own judge, as the page and the room's check have it.
//  - the course's middle, either border with two wheels on it and a wide outside line all the way round count with no seconds;
//  - four wheels 0.4 m over the edge are free, 0.6 m cost 2 s and 1.7 m 5 s in that part of the lap, on either side;
//  - driving back along the lap is counted, paid back by going on, and ends the lap past BACK_MAX metres;
//  - of all straight short cuts from one place of the lap to another up to MAXD metres on, none saves time after its seconds;
//  - the room's check (worker/rxcheck.js) takes an honest drive with the page's seconds and refuses one that hides them.
//   node tools/tapa-cuts-test.mjs [MAXD=300]        (about 20 s; exit code 1 when one does not hold)
//   node tools/tapa-cuts-test.mjs track=vantaa      (Vantaa's kart track, src/race/vantaarules.js: 0.2 m free, 24 Dec 2026)
//   node tools/tapa-cuts-test.mjs track=bikrx part=1/4   (Biķernieki's rallycross, src/race/bikrxrules.js, 30 Dec 2026; parts 1 to 4 side by side)
//   node tools/tapa-cuts-test.mjs track=vanamoisa part=1/4   (the Vanamõisa ringrada, src/race/vanamoisarules.js, 2 Jan 2027; parts 1 to 4 side by side)
//   node tools/tapa-cuts-test.mjs track=ahvenisto   (Ahvenisto's rallycross, src/race/ahvrxrules.js, 26 Dec 2026)
// and where lines are drawn further out (src/race/ahvrxrelax.js): laps anywhere on that ground count with no seconds, on the page and in the room, the
// seconds go by the metres past its lines, and the short cuts are tried from and to those lines too.
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
// part=2/4: the short cuts from the second quarter of the lap alone (a track with ground drawn out all round it has many; the parts run side by side)
const [PART, PARTS] = (process.argv.find((a) => a.startsWith('part='))?.slice(5) || '1/1').split('/').map(Number);
const root = new URL('..', import.meta.url).href;
// cutAt: a bend whose inside the room's check is tried with, its points; midAt, midSide: a place with no line drawn; kinks: its borders turn sharply in places; all: a line is drawn all the way round, so nothing is counted from a border
const TRACK = { tapa: ['src/race/taparules.js', 'TAPA_RX', 'TAPA_CHECK', { v: 19, free: 0.5, midAt: 600, cutAt: [326, 352, 1] }],
  vantaa: ['src/race/vantaarules.js', 'VANTAA_RX', 'VANTAA_CHECK', { v: 24, free: 0.2, midAt: 700, cutAt: [70, 110, 1] }],
  bikrx: ['src/race/bikrxrules.js', 'BIKRX_RX', 'BIKRX_CHECK', { v: 20, free: 0.3, kinks: true, all: true, midAt: 700, cutAt: [462, 516, 1], relax: ['src/race/bikrxrelax.js', 'BIKRX_RELAX'] }],
  speedway: ['src/race/speedwayrules.js', 'SPEED_RX', 'SPEED_CHECK', { v: 17, free: 0.2, edge: 1, midAt: 20, cutAt: [100, 190, 1] }],
  vanamoisa: ['src/race/vanamoisarules.js', 'VANAMOISA_RX', 'VANAMOISA_CHECK', { v: 38, free: 0.3, midAt: 700, cutAt: [1540, 1590, 1] }],
  ahvenisto: ['src/race/ahvrxrules.js', 'AHVRX_RX', 'AHVRX_CHECK', { v: 15, free: 0.5, kinks: true, midAt: 520, midSide: -1, cutAt: [264, 306, -1], relax: ['src/race/ahvrxrelax.js', 'AHVRX_RELAX'] }] }[process.argv.find((a) => a.startsWith('track='))?.slice(6) || 'tapa'];
const R = (await import(root + TRACK[0]))[TRACK[1]], CFG = TRACK[3];
const { BACK_MAX } = await import(root + 'src/race/rxwheels.js');
const CHECK = (await import(root + 'worker/rxcheck.js'))[TRACK[2]];
const { P, N, NX, NZ, WL, WR, FINISH_I, SECTORS, WHEELS, newLap, judgeStep, lapDone } = R;
const MAXD = +(process.argv.slice(2).find((a) => /^\d+$/.test(a)) || 300), V = CFG.v, DIMS = WHEELS.DIMS, HALF = DIMS[2];
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
const wrap = (i) => ((i % N) + N) % N;
// a place beside point i: m metres to the left of the middle (right under 0), and past(side, m): the car's middle so that its
// near wheels are m past that border when it drives along it
const at = (i, m) => [P[i][0] + NX[i] * m, P[i][1] + NZ[i] * m];
// (where two wheels are enough the outer pair is what counts, and the middle lies that much inside)
const HERE = WHEELS.two ? -HALF : HALF, wheelsPast = WHEELS.two ? WHEELS.pair : WHEELS.least;
const beyond = (i, side, m) => (side > 0 ? WL[i] + m + HERE : -(WR[i] + m + HERE));
// ---- the lines drawn further out: each one's side (1 left), its first point and how many on it reaches
const LINES = CFG.relax ? (await import(root + CFG.relax[0]))[CFG.relax[1]] : [];
const nearEdge = (q) => { let b = null; for (const s of [1, -1]) for (let i = 0; i < N; i++) { const e = (s > 0 ? R.RX.L : R.RX.R)[i], d = Math.hypot(e[0] - q[0], e[1] - q[1]); if (!b || d < b.d) b = { d, s, i }; } return b; };
const ZONES = LINES.map((c) => { const a = nearEdge(c[0]), b = nearEdge(c[c.length - 1]); return { c, s: a.s, i: a.i, n: wrap(b.i - a.i), same: a.s === b.s, off: Math.max(a.d, b.d) }; });
const drawn = (i, side, room = 0) => ZONES.some((z) => z.s === side && wrap(i - z.i + room) <= z.n + 2 * room);
// (and no further than where the course beside one is this stretch: behind a tight bend the line across the road runs on beside what was driven before it, and a car that got there would have turned back)
const before = (q, i) => { const d = wrap(i - q); return d > 20 && d < N / 2; };
// metres the course goes out to at point i, to its left (side 1) or right: its border, or the line's furthest there
const reach = [1, -1].map((s) => P.map((_, i) => { const w = (s > 0 ? WL : WR)[i]; if (!drawn(i, s)) return w; let d = w; for (let e = w + 0.25; e < w + 40; e += 0.25) { const [x, z] = at(i, s * e), q = R.where(x, z, i); if (WHEELS.wide(q, x, z) > 0 || before(q.i, i)) break; d = e; } return d; }));
const out = (i, side) => reach[side > 0 ? 0 : 1][wrap(i)];
// a drive through places a metre or so apart: its seconds, or why it was cancelled
function drive(pts, { v = V, st = newLap() } = {}) {
  for (let k = 1; k < pts.length; k++) {
    const a = pts[k - 1], b = pts[k], c = pts[Math.min(k + 1, pts.length - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const yaw = Math.atan2(c[0] - a[0], -(c[1] - a[1]));
    const ev = judgeStep(st, b[0], b[1], l / v, yaw, DIMS);
    if (ev?.cancel) return { why: ev.cancel, at: st.i, st };
  }
  return { why: '', pen: st.pen, st };
}
const round = (f) => Array.from({ length: N + 1 }, (_, k) => { const i = wrap(FINISH_I + k); return at(i, f(i)); });
// ---- whole laps
for (const [name, f] of [['the middle', () => 0], ['two wheels over the left border', (i) => WL[i]], ['two wheels over the right border', (i) => -WR[i]],
  [`four wheels ${(CFG.free - 0.2).toFixed(1)} m past the outside of every bend`, (i) => (WHEELS.IN[i] ? beyond(i, -WHEELS.IN[i], CFG.free - 0.2) : 0)]]) {
  // (the change from one side to the other over some 20 m, as a car does)
  const m = Array.from({ length: N }, (_, i) => f(i)), s = m.map((_, i) => { let q = 0; for (let k = -10; k <= 10; k++) q += m[wrap(i + k)]; const lim = beyond(i, q >= 0 ? 1 : -1, CFG.free - 0.2); return Math.sign(q) * Math.min(Math.abs(q) / 21, Math.abs(lim)); });
  const d = drive(round((i) => (name.startsWith('four') ? s[i] : m[i])));
  // (over a border where two wheels cost: 2 s in every part of the lap)
  if (CFG.edge && name.includes('left')) { check(!d.why && d.pen === 2 * WHEELS.parts, `a lap with ${name} costs 2 s in each of its ${WHEELS.parts} parts`, d.why || `+${d.pen} s`); continue; }
  check(!d.why && !d.pen && lapDone(d.st), `a lap along ${name} counts with no seconds`, d.why ? `${d.why} at ${d.at}` : `+${d.pen} s`);
}
// ---- the limits beside every tenth point, 20 m along each border
{
  const [LO, MID, HI] = [CFG.free - 0.1, CFG.free + 0.1, CFG.free + 1.2].map((v) => +v.toFixed(1)), got = { [LO]: {}, [MID]: {}, [HI]: {} };
  for (const m of [LO, MID, HI]) for (const side of [1, -1]) for (let i = 0; i < N; i += 10) {
    if (Math.abs(i - FINISH_I) < 20 || Math.abs(i - FINISH_I) > N - 20 || drawn(i, side, 14) || (CFG.edge === side && m === LO)) continue;
    const pts = []; let mouth = false;
    for (let k = -4; k <= 4; k++) { const q = at(wrap(i + k), beyond(wrap(i + k), side, m)); pts.push(q); mouth ||= [0, 1.5, 3, 4].some((e) => R.inCorridor(...at(wrap(i + k), beyond(wrap(i + k), side, e - 1)))); }
    if (mouth) continue;                   // (the start straight's mouth is the track's)
    const st = newLap(); st.i = wrap(i - 4); st.sec = R.where(...at(wrap(i - 4), 0)).sec;
    const d = drive(pts, { st }), key = d.why || `+${d.pen}`;
    (got[m][key] ||= []).push(`${i}${side > 0 ? 'L' : 'R'}`);
  }
  const say = (g) => Object.entries(g).map(([k, v]) => `${k}: ${v.length}${v.length < 6 ? ` (${v.join(' ')})` : ''}`).join(', ');
  const share = (g, k) => (g[k]?.length || 0) / Object.values(g).reduce((s, v) => s + v.length, 0);
  if (!CFG.all) {
  // (round the outside of a hairpin the car's wheels stand up to a tenth of a metre further out than its middle's own line)
  check(share(got[LO], '+0') > (CFG.kinks ? 0.98 : CFG.free > 0.3 ? 0.999 : 0.98), `four wheels ${LO} m over the edge are free all round`, say(got[LO]));
  // (twice where the stretch goes over from one part of the lap to the next; at a hairpin's tip a wheel can still be inside)
  check(share(got[MID], '+2') + share(got[MID], '+4') > (CFG.free > 0.3 && !CFG.kinks ? 0.98 : 0.96), `${MID} m over costs 2 s`, say(got[MID]));
  check(share(got[HI], '+5') + share(got[HI], '+10') > 0.98, `${HI} m over costs 5 s`, say(got[HI]));
  }
  // once a part, the bigger of the two
  const st = newLap(), i = CFG.midAt; st.i = i - 8; st.sec = R.where(...at(i, 0)).sec;
  const row = (m) => Array.from({ length: 9 }, (_, k) => at(i - 4 + k, m)), sd = CFG.midSide || 1;
  const off = (m) => (CFG.all ? sd * (out(i, sd) + m + HERE) : beyond(i, sd, m)), seq = [row(off(CFG.free + 0.2)), row(0), row(off(CFG.free + 0.3)), row(off(1.8)), row(off(1.9))].map((p) => { drive(p, { st }); return st.pen; });
  check(seq.join() === '2,2,2,5,5', 'once a part of the lap, first a little and then far: 5 s in all', seq.join(' '));
}
// ---- the border that two wheels are enough for: the near pair 0.1 m past it is free, 0.3 m costs 2 s, beside every tenth point; also askew, as in a slide
if (CFG.edge) {
  const got = {}, near = (m, turn) => { for (let i = 0; i < N; i += 10) {
    const st = newLap(); st.i = i; st.sec = R.where(...at(i, 0)).sec;
    const s = CFG.edge, yaw = Math.atan2(P[wrap(i + 1)][0] - P[wrap(i - 1)][0], -(P[wrap(i + 1)][1] - P[wrap(i - 1)][1])) + turn;
    // (the middle moved out until the second deepest wheel is m past)
    let e = 0; while (e < WL[i] + 6 && WHEELS.pair(...at(i, s * e), yaw, DIMS, i, s) < m) e += 0.01;
    judgeStep(st, ...at(i, s * e), 0.1, yaw, DIMS); const k = `${m}/${turn}`; (got[k] ||= {})[st.pen] = (got[k][st.pen] || 0) + 1;
  } };
  for (const turn of [0, 0.5, -0.5]) { near(0.1, turn); near(0.3, turn); }
  check(Object.entries(got).every(([k, v]) => Object.keys(v).join() === (k.startsWith('0.1') ? '0' : '2')), 'two wheels 0.1 m over the white line are free, 0.3 m cost 2 s, straight or in a slide', JSON.stringify(got));
}
// ---- the ground drawn further out
if (ZONES.length) {
  check(ZONES.every((z) => z.same && z.off < 0.3 && z.n > 10 && z.n < N / 2), `${ZONES.length} drawn lines, each from a border to the same one`, ZONES.map((z) => `${'R L'[z.s + 1]} ${wrap(z.i - FINISH_I)} to ${wrap(z.i + z.n - FINISH_I)} m, ${Math.max(...Array.from({ length: z.n }, (_, k) => out(z.i + k, z.s) - (z.s > 0 ? WL : WR)[wrap(z.i + k)])).toFixed(0)} m out`).join('; '));
  // laps that go out to anywhere on it, wandering as they like, and the first right along every line; by the page's judge and by the room's, ten places a second
  let seed = 5, why = {}, no = {}, LAPS = 80;
  const rnd = () => (seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
  for (let l = 0; l < LAPS; l++) {
    const o = new Float64Array(N);
    for (const z of ZONES) {
      const a = rnd() * 7, b = rnd() * 7, w1 = 5 + rnd() * 20, w2 = 5 + rnd() * 9;
      for (let k = 0; k <= z.n; k++) { const i = wrap(z.i + k), u = l ? Math.min(1, Math.max(0, 0.5 + 0.45 * Math.sin(k / w1 + a) + 0.25 * Math.sin(k / w2 + b))) : 1; o[i] = z.s * Math.max(0, out(i, z.s) - (WHEELS.two ? 2.2 : 0.3)) * u * Math.min(1, k / 8, (z.n - k) / 8); }
    }
    // (two wheels: a car goes out and in at 35 degrees at most, or its nose is over where a line comes in square)
    if (WHEELS.two) for (const d of [1, -1]) for (let q = 0; q < 2 * N; q++) { const i = d > 0 ? q % N : N - 1 - q % N, b = o[wrap(i + d)]; o[i] = Math.sign(o[i]) * Math.min(Math.abs(o[i]), (Math.sign(b) === Math.sign(o[i]) ? Math.abs(b) : 0) + 0.7 * Math.hypot(P[1][0] - P[0][0], P[1][1] - P[0][1])); }
    // (over the line inside its arch)
    for (let k = -9; k <= 9; k++) o[wrap(FINISH_I + k)] *= Math.min(1, Math.max(0, (Math.abs(k) - 3) / 6));
    const pts = [], raw = round((i) => o[i]);
    for (let k = 1; k < raw.length; k++) { const p = raw[k - 1], q = raw[k], n = Math.max(1, Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]))); for (let u = 0; u < n; u++) pts.push([p[0] + (q[0] - p[0]) * u / n, p[1] + (q[1] - p[1]) * u / n]); }
    const d = drive(pts), key = d.why ? `${d.why} at ${wrap(d.at - FINISH_I)} m` : d.pen || !lapDone(d.st) ? `+${d.pen} s` : '';
    if (key) why[key] = (why[key] || 0) + 1;
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]), c = CHECK.rxCheck(xs, zs, 0, xs.map((_, k) => { const a = Math.max(0, k - 1), b = Math.min(xs.length - 1, k + 1); return Math.atan2(xs[b] - xs[a], -(zs[b] - zs[a])); }), DIMS);
    if (c) no[c] = (no[c] || 0) + 1;
  }
  check(!Object.keys(why).length, `${LAPS} laps all over it count with no seconds`, Object.keys(why).length ? JSON.stringify(why) : '');
  check(!Object.keys(no).length, 'the room takes each of them', Object.keys(no).length ? JSON.stringify(no) : '');
  // past a line, beside every 2 m of it: a car along it, its near wheels so far past
  const FR = +(CFG.free - 0.2).toFixed(1), got = { [FR]: {}, 0.9: {}, 2: {} };
  for (const m of [FR, 0.9, 2]) for (const z of ZONES) for (let j = 1; j + 2 < z.c.length; j++) {
    const [ax, az] = z.c[j], [bx, bz] = z.c[j + 1], l = Math.hypot(bx - ax, bz - az), tx = (bx - ax) / l, tz = (bz - az) / l;
    for (let u = 1; u < l; u += 2) {
      const e = -z.s * (HERE + m), x = ax + tx * u - tz * e, y = az + tz * u + tx * e;
      let i = z.i, b = Infinity;
      for (let k = 0; k <= z.n; k++) { const p = P[wrap(z.i + k)], v = Math.hypot(p[0] - x, p[1] - y); if (v < b) { b = v; i = wrap(z.i + k); } }
      const w = R.where(x, y, i), v = wheelsPast(x, y, Math.atan2(tx, -tz), DIMS, i, w.off) - WHEELS.free, key = v > WHEELS.step ? '+5' : v > 0 ? '+2' : '+0';
      got[m][key] = (got[m][key] || 0) + 1;
    }
  }
  const part = (g, k) => (g[k] || 0) / Object.values(g).reduce((s, v) => s + v, 0);
  // (not in a bow of a line, or where a line comes back to its border: less than that has been left there)
  check(part(got[FR], '+0') > (WHEELS.two ? 0.996 : 0.999) && part(got[0.9], '+2') > 0.9 && part(got[2], '+5') > 0.9, `${FR} m past a line is free, 0.9 m costs 2 s, 2 m 5 s`, JSON.stringify(got));
}
// ---- the wrong way
{
  const back = (m, i = 700) => { const st = newLap(); drive(round(() => 0).slice(0, wrap(i - FINISH_I) + 1), { st }); return drive(Array.from({ length: m + 1 }, (_, k) => at(wrap(i - k), 0)), { st, v: 8 }); };
  const ok = back(BACK_MAX - 5), no = back(BACK_MAX + 5);
  check(!ok.why && Math.abs(ok.st.back - (BACK_MAX - 5)) < 2, `${BACK_MAX - 5} m back along the lap: it goes on, told`, `${ok.st.back} m counted ${ok.why}`);
  const on = drive(Array.from({ length: N }, (_, k) => at(wrap(700 - BACK_MAX + 5 + k), 0)).slice(0, wrap(FINISH_I - 700) + BACK_MAX - 4), { st: ok.st });
  check(!on.why && !on.st.back && !on.pen && lapDone(on.st), 'and driven on from there it counts', on.why || `back ${on.st.back}, +${on.pen} s`);
  check(no.why === 'WRONG WAY', `${BACK_MAX + 5} m back ends it`, no.why || 'still on');
  const rev = drive(round(() => 0).reverse());
  check(rev.why === 'WRONG WAY', 'so does a lap started the wrong way round', rev.why || 'counts');
}
// ---- the short cuts: straight from the middle or 1.15 m past the border (the free half metre) at i to the same at j
{
  const sec = (i) => Math.floor((wrap(i - FINISH_I) / N) * SECTORS) % SECTORS, tally = {}, best = [];
  const ends = (i) => { const o = [at(i, 0), at(i, beyond(i, 1, CFG.free - 0.05)), at(i, beyond(i, -1, CFG.free - 0.05))]; for (const s of [1, -1]) if (drawn(i, s)) for (const u of [0.5, 1]) o.push(at(i, s * (out(i, s) * u + (s > 0 ? WL : WR)[i] * (1 - u) + (u === 1 ? HERE + CFG.free - 0.1 : 0)))); return o; };
  for (let i = Math.floor((PART - 1) * N / PARTS / 3) * 3; i < Math.floor(PART * N / PARTS / 3) * 3 + (PART === PARTS ? 3 : 0) && i < N; i += CFG.all ? 6 : 3) for (let dj = 8; dj <= MAXD; dj += CFG.all ? 6 : 4) {
    const j = wrap(i + dj);
    if (wrap(j - FINISH_I) < wrap(i - FINISH_I)) continue;
    for (const [ka, A] of ends(i).entries()) for (const [kb, B] of ends(j).entries()) {
      const l = Math.hypot(B[0] - A[0], B[1] - A[1]), away = (E, m) => Math.hypot(E[0] - P[m][0], E[1] - P[m][1], 12) - 12, saved = dj - l - away(A, i) - away(B, j); // (the way out to a place beside the course and back, over 12 m of it each: drawn ground reaches 37 m out)
      if (saved < 4) continue;
      const st = newLap(), n = Math.ceil(l), pts = [];
      st.i = i; st.sec = sec(i);
      for (let k = 0; k <= n; k++) pts.push([A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n]);
      // (then ten metres on along the course from where it came back)
      for (let k = 1; k <= 12; k++) pts.push(at(wrap(j + k), kb ? (kb < 3 ? beyond(wrap(j + k), kb === 1 ? 1 : -1, CFG.free - 0.05) : (B[0] - P[j][0]) * NX[j] + (B[1] - P[j][1]) * NZ[j]) * (1 - k / 12) : 0));
      let d = drive(pts, { st });
      // (one that would pay is driven 200 m on: beside a stretch of the lap that runs close by, the judge says so a little later)
      if (!d.why && d.pen && saved / V > d.pen) d = drive(Array.from({ length: 201 }, (_, k) => at(wrap(j + 12 + k), 0)), { st });
      const key = d.why || `+${d.pen} s`;
      tally[key] = (tally[key] || 0) + 1;
      if (!d.why) best.push({ net: saved / V - d.pen, saved, pen: d.pen, from: `${i}${' LR'[ka] || '+'}`, to: `${j}${' LR'[kb] || '+'}` });
    }
  }
  best.sort((a, b) => b.net - a.net);
  const free = best.filter((b) => !b.pen).sort((a, b) => b.saved - a.saved)[0], paid = best.filter((b) => b.pen)[0];
  console.log('     short cuts that save over 4 m:', JSON.stringify(tally));
  if (free) console.log(`     the most a drive inside the limits saves on the middle line: ${free.saved.toFixed(1)} m (${free.from} to ${free.to}), the racing line's own`);
  check(!paid || paid.net <= 0, 'no drive over the limits saves time after its seconds', paid ? `best ${paid.net.toFixed(2)} s: ${paid.saved.toFixed(1)} m, +${paid.pen} s, ${paid.from} to ${paid.to}` : '');
}
// ---- the room's check
{
  // (ten samples a second at 19 m/s, a bend driven half a metre past what is free on the inside)
  const line = (cut) => { const xs = [], zs = [], ys = []; for (let s = 0; s <= N; s += 1.9) { const i = wrap(FINISH_I + Math.round(s)), b = cut && i > CFG.cutAt[0] && i < CFG.cutAt[1] ? beyond(i, CFG.cutAt[2], CFG.free + 0.5) + (CFG.all ? CFG.cutAt[2] * (out(i, CFG.cutAt[2]) - (CFG.cutAt[2] > 0 ? WL : WR)[i]) : 0) : 0, q = at(i, b); xs.push(q[0]); zs.push(q[1]); }
    for (let k = 0; k < xs.length; k++) { const a = Math.max(0, k - 1), b = Math.min(xs.length - 1, k + 1); ys.push(Math.atan2(xs[b] - xs[a], -(zs[b] - zs[a]))); } return [xs, zs, ys]; };
  const [ax, az, ay] = line(false), [bx, bz, by] = line(true);
  check(CHECK.rxCheck(ax, az, 0, ay, DIMS) === '', 'the room takes a clean lap\'s drive', CHECK.rxCheck(ax, az, 0, ay, DIMS));
  check(CHECK.rxCheck(bx, bz, 2, by, DIMS) === '', 'and one with 2 s for a cut in its time', CHECK.rxCheck(bx, bz, 2, by, DIMS));
  check(/penalties/.test(CHECK.rxCheck(bx, bz, 0, by, DIMS)), 'and refuses the same without them', CHECK.rxCheck(bx, bz, 0, by, DIMS));
}
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
