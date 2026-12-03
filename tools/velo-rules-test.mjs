// The Pirita velodrome lap's rules (src/race/velorules.js) and the server's check of a drive (worker/velocheck.js),
// on made-up drives round the oval: a clean lap, laps over the inside and outside lines, over the top in a bend,
// across the turf, the wrong way.   node tools/velo-rules-test.mjs
import { se, IN, OUT, toXZ, toUV, FIN_U, newLap, judgeStep, crossed, lapDone, where, STAND_ROOM } from '../src/race/velorules.js';
import { veloCheck } from '../worker/velocheck.js';
let fails = 0;
const check = (ok, what, d = '') => { if (!ok) fails++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}${d ? `  (${d})` : ''}`); };
// a drive at s across the track (0 inside edge, 1 outside; <0 into the turf, >1 over the top) by angle, the way the
// cars go (t falling), from the line round to the line, 0.1 s apart at speed m/s; off(t) gives s at each angle
function lap(off, speed = 30) {
  const tAt = (t) => { const s = off(t), ri = se(t, IN), ro = se(t, OUT); const d = s < 0 ? ri + s : s > 1 ? ro + (s - 1) : ri + (ro - ri) * s; return toXZ(d * Math.cos(t), d * Math.sin(t)); };
  // start on the line: find t where u = FIN_U on the mid line
  let t = Math.PI / 2;
  for (let k = 0; k < 60; k++) { const [x, z] = tAt(t); const [u] = toUV(x, z); t += (u - FIN_U) * 0.004; }
  const t0 = t, pts = [tAt(t)];
  let travelled = 0;
  while (t > t0 - Math.PI * 2) {
    let step = 0.1 * speed;
    while (step > 0) { const a = tAt(t), b = tAt(t - 0.001); const l = Math.hypot(b[0] - a[0], b[1] - a[1]); t -= 0.001; step -= l; travelled += l; }
    pts.push(tAt(Math.max(t, t0 - Math.PI * 2)));
  }
  pts[pts.length - 1] = tAt(t0 - Math.PI * 2);
  return { xs: pts.map((p) => p[0]), zs: pts.map((p) => p[1]), m: travelled };
}
// the page's own judging of a drive (frame by frame here at 0.1 s): pen, cancel
function page({ xs, zs }) {
  const st = newLap();
  for (let i = 1; i < xs.length; i++) {
    const ev = judgeStep(st, xs[i], zs[i], 0.1);
    if (ev?.cancel) return { cancel: ev.cancel, pen: st.pen };
  }
  return { pen: st.pen, done: lapDone(st) };
}
const mid = lap(() => 0.5);
check(Math.abs(mid.m - 350) < 20, 'the mid line round is about 350 m', `${mid.m.toFixed(0)} m`);
let r = page(mid);
check(r.done && r.pen === 0, 'a clean lap: round, no penalties', JSON.stringify(r));
check(veloCheck(mid.xs, mid.zs, 0) === '', 'the server takes it', veloCheck(mid.xs, mid.zs, 0));
// (the inside line half a metre onto the track since Martin's 1 Dec ask: 0.08 of the way across is 0.8 m and more)
const ins = lap(() => 0.08);
check(page(ins).pen === 0, 'on the track past the inside line all round: free');
r = page(lap(() => 0.02));
check(r.pen === 2, 'within half a metre of the turf all round: charged', JSON.stringify(r));
// a bend's inside half a metre into the turf (2 s), and one 2 m in (5 s)
const cut1 = lap((t) => (Math.abs(Math.cos(t)) > 0.95 && Math.cos(t) > 0 ? -0.2 : 0.1));
r = page(cut1);
check(r.pen === 2 && r.done, 'half a metre over the inside line in the east bend: +2', JSON.stringify(r));
check(veloCheck(cut1.xs, cut1.zs, 2) === '', 'the server takes it with its +2');
check(veloCheck(cut1.xs, cut1.zs, 0) !== '', 'and not without', veloCheck(cut1.xs, cut1.zs, 0));
const cut2 = lap((t) => (Math.abs(Math.cos(t)) > 0.95 && Math.cos(t) > 0 ? -2 : 0.1));
r = page(cut2);
check(r.pen === 5 && r.done, '2 m over: +5', JSON.stringify(r));
// over the top in a bend: free; over the outside line on a straight: +2 / +5
const top = lap((t) => (Math.abs(Math.cos(t)) > 0.97 ? 1.2 : 0.8));
r = page(top);
check(r.pen === 0 && r.done, 'over the top in both bends: free', JSON.stringify(r));
const out = lap((t) => (Math.abs(Math.sin(t)) > 0.995 && Math.sin(t) < 0 ? 2.0 : 0.8));
r = page(out);
check(r.pen === 2, 'over the outside line on the far straight: +2', JSON.stringify(r));
// a long way round on the turf: cancelled
const long = lap((t) => (Math.cos(t) > 0.3 ? -0.6 : 0.3));
r = page(long);
check(!!r.cancel, 'the whole east bend in the turf: cancelled', JSON.stringify(r));
check(veloCheck(long.xs, long.zs, 5) !== '', 'the server refuses it too', veloCheck(long.xs, long.zs, 5));
// across the turf from straight to straight
{
  const a = lap(() => 0.3), n = a.xs.length, k0 = Math.floor(n * 0.2), k1 = Math.floor(n * 0.55);
  const xs = [...a.xs.slice(0, k0)], zs = [...a.zs.slice(0, k0)];
  const [x0, z0] = [a.xs[k0], a.zs[k0]], [x1, z1] = [a.xs[k1], a.zs[k1]], l = Math.hypot(x1 - x0, z1 - z0), m = Math.ceil(l / 3);
  for (let i = 0; i < m; i++) { xs.push(x0 + ((x1 - x0) * i) / m); zs.push(z0 + ((z1 - z0) * i) / m); }
  xs.push(...a.xs.slice(k1)); zs.push(...a.zs.slice(k1));
  r = page({ xs, zs });
  check(!!r.cancel, 'across the turf: cancelled', JSON.stringify(r));
  check(veloCheck(xs, zs, 10) !== '', 'and refused by the server', veloCheck(xs, zs, 10));
}
// the wrong way
{
  const xs = mid.xs.slice(0, 40).concat(mid.xs.slice(0, 40).reverse()), zs = mid.zs.slice(0, 40).concat(mid.zs.slice(0, 40).reverse());
  r = page({ xs, zs });
  check(r.cancel === 'WRONG WAY', 'turned back: WRONG WAY', JSON.stringify(r));
}
// the line: crossed forwards on the home straight, not backwards
{
  const [ax, az] = toXZ(FIN_U - 1, 35), [bx, bz] = toXZ(FIN_U + 1, 35);
  check(crossed(ax, az, bx, bz) > 0 && crossed(bx, bz, ax, az) < 0, 'the line counts forwards only');
  const [cx, cz] = toXZ(FIN_U - 1, -35), [dx, dz] = toXZ(FIN_U + 1, -35);
  check(crossed(cx, cz, dx, dz) < 0, 'not on the far straight');
}
// in front of the grandstands the outside border is STAND_ROOM further out (Martin 3 Dec 2026)
{
  const past = (u, sv, d) => { let v = sv * 38; for (let i = 0; i < 400; i++) { const w = where(...toXZ(u, v)); if (Math.abs(w.dout - d) < 0.01) break; v += sv * (d - w.dout) * 0.8; } return toXZ(u, v); };
  const pen = (u, sv, d) => { const st = newLap(0); let ev = null; const p = past(u, sv, d); for (let i = 0; i < 6; i++) ev = judgeStep(st, p[0], p[1], 0.05) || ev; return st.pen; };
  check(pen(0, 1, STAND_ROOM - 0.15) === 0, `by the main stand: ${STAND_ROOM - 0.15} m past the top is still the track`);
  check(pen(0, -1, STAND_ROOM - 0.15) === 0, 'by the far stand: the same');
  check(pen(0, 1, STAND_ROOM + 0.3) > 0, `by the main stand: ${STAND_ROOM + 0.3} m past the top is charged`);
  check(pen(-31, 1, 0.35) > 0, 'on the home straight short of the main stand: 0.35 m past the top is charged as before');
}
console.log(fails ? `${fails} FAILED` : 'all ok');
process.exit(fails ? 1 : 0);
