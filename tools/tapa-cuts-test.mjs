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
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function load(u, c, n) {
  if (u.endsWith('.json')) return { format: 'json', source: (await import('node:fs')).readFileSync(new URL(u)), shortCircuit: true };
  return n(u, c);
}`));
const root = new URL('..', import.meta.url).href;
// cutAt: a bend whose inside the room's check is tried with, its points
const TRACK = { tapa: ['src/race/taparules.js', 'TAPA_RX', 'TAPA_CHECK', { v: 19, free: 0.5, midAt: 600, cutAt: [326, 352, 1] }],
  vantaa: ['src/race/vantaarules.js', 'VANTAA_RX', 'VANTAA_CHECK', { v: 24, free: 0.2, midAt: 700, cutAt: [70, 110, 1] }] }[process.argv.find((a) => a.startsWith('track='))?.slice(6) || 'tapa'];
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
const beyond = (i, side, m) => (side > 0 ? WL[i] + m + HALF : -(WR[i] + m + HALF));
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
  check(!d.why && !d.pen && lapDone(d.st), `a lap along ${name} counts with no seconds`, d.why ? `${d.why} at ${d.at}` : `+${d.pen} s`);
}
// ---- the limits beside every tenth point, 20 m along each border
{
  const [LO, MID, HI] = [CFG.free - 0.1, CFG.free + 0.1, CFG.free + 1.2].map((v) => +v.toFixed(1)), got = { [LO]: {}, [MID]: {}, [HI]: {} };
  for (const m of [LO, MID, HI]) for (const side of [1, -1]) for (let i = 0; i < N; i += 10) {
    if (Math.abs(i - FINISH_I) < 20 || Math.abs(i - FINISH_I) > N - 20) continue;
    const pts = []; let mouth = false;
    for (let k = -4; k <= 4; k++) { const q = at(wrap(i + k), beyond(wrap(i + k), side, m)); pts.push(q); mouth ||= [0, 1.5, 3, 4].some((e) => R.inCorridor(...at(wrap(i + k), beyond(wrap(i + k), side, e - 1)))); }
    if (mouth) continue;                   // (the start straight's mouth is the track's)
    const st = newLap(); st.i = wrap(i - 4); st.sec = R.where(...at(wrap(i - 4), 0)).sec;
    const d = drive(pts, { st }), key = d.why || `+${d.pen}`;
    (got[m][key] ||= []).push(`${i}${side > 0 ? 'L' : 'R'}`);
  }
  const say = (g) => Object.entries(g).map(([k, v]) => `${k}: ${v.length}${v.length < 6 ? ` (${v.join(' ')})` : ''}`).join(', ');
  const share = (g, k) => (g[k]?.length || 0) / Object.values(g).reduce((s, v) => s + v.length, 0);
  // (round the outside of a hairpin the car's wheels stand up to a tenth of a metre further out than its middle's own line)
  check(share(got[LO], '+0') > (CFG.free > 0.3 ? 0.999 : 0.98), `four wheels ${LO} m over the edge are free all round`, say(got[LO]));
  // (twice where the stretch goes over from one part of the lap to the next; at a hairpin's tip a wheel can still be inside)
  check(share(got[MID], '+2') + share(got[MID], '+4') > (CFG.free > 0.3 ? 0.98 : 0.96), `${MID} m over costs 2 s`, say(got[MID]));
  check(share(got[HI], '+5') + share(got[HI], '+10') > 0.98, `${HI} m over costs 5 s`, say(got[HI]));
  // once a part, the bigger of the two
  const st = newLap(), i = CFG.midAt; st.i = i - 8; st.sec = R.where(...at(i, 0)).sec;
  const row = (m) => Array.from({ length: 9 }, (_, k) => at(i - 4 + k, m));
  const seq = [row(beyond(i, 1, CFG.free + 0.2)), row(0), row(beyond(i, 1, CFG.free + 0.3)), row(beyond(i, 1, 1.8)), row(beyond(i, 1, 1.9))].map((p) => { drive(p, { st }); return st.pen; });
  check(seq.join() === '2,2,2,5,5', 'once a part of the lap, first a little and then far: 5 s in all', seq.join(' '));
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
  const ends = (i) => [at(i, 0), at(i, beyond(i, 1, CFG.free - 0.05)), at(i, beyond(i, -1, CFG.free - 0.05))];
  for (let i = 0; i < N; i += 3) for (let dj = 8; dj <= MAXD; dj += 4) {
    const j = wrap(i + dj);
    if (wrap(j - FINISH_I) < wrap(i - FINISH_I)) continue;
    for (const [ka, A] of ends(i).entries()) for (const [kb, B] of ends(j).entries()) {
      const l = Math.hypot(B[0] - A[0], B[1] - A[1]), saved = dj - l;
      if (saved < 4) continue;
      const st = newLap(), n = Math.ceil(l), pts = [];
      st.i = i; st.sec = sec(i);
      for (let k = 0; k <= n; k++) pts.push([A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n]);
      // (then ten metres on along the course from where it came back)
      for (let k = 1; k <= 12; k++) pts.push(at(wrap(j + k), kb ? beyond(wrap(j + k), kb === 1 ? 1 : -1, CFG.free - 0.05) * (1 - k / 12) : 0));
      let d = drive(pts, { st });
      // (one that would pay is driven 200 m on: beside a stretch of the lap that runs close by, the judge says so a little later)
      if (!d.why && d.pen && saved / V > d.pen) d = drive(Array.from({ length: 201 }, (_, k) => at(wrap(j + 12 + k), 0)), { st });
      const key = d.why || `+${d.pen} s`;
      tally[key] = (tally[key] || 0) + 1;
      if (!d.why) best.push({ net: saved / V - d.pen, saved, pen: d.pen, from: `${i}${' LR'[ka]}`, to: `${j}${' LR'[kb]}` });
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
  const line = (cut) => { const xs = [], zs = [], ys = []; for (let s = 0; s <= N; s += 1.9) { const i = wrap(FINISH_I + Math.round(s)), b = cut && i > CFG.cutAt[0] && i < CFG.cutAt[1] ? beyond(i, CFG.cutAt[2], CFG.free + 0.5) : 0, q = at(i, b); xs.push(q[0]); zs.push(q[1]); }
    for (let k = 0; k < xs.length; k++) { const a = Math.max(0, k - 1), b = Math.min(xs.length - 1, k + 1); ys.push(Math.atan2(xs[b] - xs[a], -(zs[b] - zs[a]))); } return [xs, zs, ys]; };
  const [ax, az, ay] = line(false), [bx, bz, by] = line(true);
  check(CHECK.rxCheck(ax, az, 0, ay, DIMS) === '', 'the room takes a clean lap\'s drive', CHECK.rxCheck(ax, az, 0, ay, DIMS));
  check(CHECK.rxCheck(bx, bz, 2, by, DIMS) === '', 'and one with 2 s for a cut in its time', CHECK.rxCheck(bx, bz, 2, by, DIMS));
  check(/penalties/.test(CHECK.rxCheck(bx, bz, 0, by, DIMS)), 'and refuses the same without them', CHECK.rxCheck(bx, bz, 0, by, DIMS));
}
console.log(fails ? `\n${fails} FAILED` : '\nall hold');
process.exit(fails ? 1 : 0);
