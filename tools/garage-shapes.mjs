// The tracks' outlines in the garage (src/garagemap/shapes.json: the neon line on each card, the ribbon on the map), made out of the
// laps' own courses. Martin, 31 Dec 2026: "track outlines are a bit not smooth in places". They had been kept in whole metres, half a
// metre off here and there, which on a kart track 270 m across bent a straight line by 20 to 30 degrees from one point to the next.
// Evenly spaced points, the course's own small steps evened out over some three thousandths of the outline's size, kept to about a
// ten-thousandth of it: [x, y, height], metres from the outline's middle, y to the south. outline() in src/garagemap/data.js draws a curve
// through them. After a new or changed course: node tools/garage-shapes.mjs   (check: only says how even each one is)
// The heights are src/race/heights.json's (tools/track-heights.mjs, before this one).
import { readFileSync, writeFileSync } from 'node:fs';
const J = (f) => JSON.parse(readFileSync(new URL(`../src/${f}.json`, import.meta.url)));
const OUT = new URL('../src/garagemap/shapes.json', import.meta.url), old = JSON.parse(readFileSync(OUT)), HIGH = J('race/heights');
const from = (pts, i = 0) => [...pts.slice(i), ...pts.slice(0, i)], lap = (f) => { const d = J(`race/${f}`); return from(d.pts, d.finish); };
const raadi = J('race/raadi');
// id: [its course from the line on, its heights, how many points]
const TRACKS = {
  toome: [lap('track'), HIGH['tartu:toome'], 260], raadi: [raadi.pts.slice(raadi.start, raadi.finish + 1), HIGH['tartu:raadi'], 200],
  vanamoisa: [J('race/vanamoisa').pts, HIGH['tartu:rx'], 260], pirita: [lap('pirita'), HIGH['tallinn:toome'], 260], velo: [from(J('race/velopath').pts, 41), null, 200],
  audru: [lap('audru'), HIGH['parnu:toome'], 200], audrurx: [lap('audrurx'), HIGH['parnu:rx'], 200],
  kart: [lap('rapla'), HIGH['rapla:toome'], 200], sm: [lap('raplasm'), HIGH['rapla:rx'], 200],
  ahvenisto: [lap('ahvenisto'), HIGH['hameenlinna:toome'], 200], ahvrx: [lap('ahvrx'), HIGH['hameenlinna:rx'], 200], ahvdrift: [J('world/hml/ahvenisto-drift').mid, null, 200],
  thunder: [lap('thunder'), null, 260], bikernieki: [lap('bikernieki'), HIGH['riga:toome'], 260], bikrx: [lap('bikrx'), HIGH['riga:rx'], 200], speedway: [lap('speedway'), null, 200], bikdrift: [J('world/riga/bikernieki-drift').mid, null, 200],
};
const EVEN = 0.0032, FINE = 2000;          // (how far the evening reaches, as a share of the outline's size; steps of the course worked on)

function shape([pts, high, n], loop) {
  // the course in FINE even steps
  const q = loop ? [...pts, pts[0]] : pts, s = [0];
  for (let i = 1; i < q.length; i++) s.push(s[i - 1] + Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]));
  const L = s[s.length - 1], N = loop ? FINE : FINE + 1, step = L / FINE;
  const at = (list, w, d, k) => { let i = k.i; while (i < w.length - 2 && w[i + 1] < d) i++; k.i = i; const f = Math.min(1, (d - w[i]) / ((w[i + 1] - w[i]) || 1)); return list[i].map((v, c) => v + (list[i + 1][c] - v) * f); };
  let k = { i: 0 }; const p = Array.from({ length: N }, (_, i) => at(q, s, i * step, k));
  const box = (l) => [0, 1].map((c) => { const v = l.map((a) => a[c]); return [Math.min(...v), Math.max(...v)]; });
  const [bx, by] = box(p), size = Math.max(bx[1] - bx[0], by[1] - by[0]), sig = EVEN * size / step, R = Math.ceil(sig * 3);
  // evened (an open course keeps its ends: mirrored through them)
  const pick = (i, c) => (loop ? p[(i + N * 4) % N][c] : i < 0 ? 2 * p[0][c] - p[-i][c] : i >= N ? 2 * p[N - 1][c] - p[2 * N - 2 - i][c] : p[i][c]);
  const e = p.map((_, i) => [0, 1].map((c) => { let a = 0, w = 0; for (let j = -R; j <= R; j++) { const g = Math.exp(-(j * j) / (2 * sig * sig)); a += g * pick(i + j, c); w += g; } return a / w; }));
  const [ex, ey] = box(e), mx = (ex[0] + ex[1]) / 2, my = (ey[0] + ey[1]) / 2, dec = Math.max(1, Math.ceil(Math.log10(5000 / size)));
  const hs = high && high.map((h) => [h]), hw = high && high.map((_, i) => i / (high.length - 1)); k = { i: 0 };
  return Array.from({ length: n }, (_, i) => { const f = i / (loop ? n : n - 1), a = e[Math.round(f * FINE) % (loop ? FINE : FINE + 1)]; return [+(a[0] - mx).toFixed(dec), +(a[1] - my).toFixed(dec), high ? +at(hs, hw, f, k)[0].toFixed(1) : 0]; });
}
// how much the bend changes from one point to the next, in degrees (the mean and the worst): a smooth line's hardly does
export function jump(pts, loop) {
  const n = pts.length, t = [];
  for (let i = 0; i < (loop ? n : n - 2); i++) { const [a, b, c] = [0, 1, 2].map((j) => pts[(i + j) % n]), v = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]); t.push(Math.atan2(Math.sin(v), Math.cos(v)) * 180 / Math.PI); }
  const d = t.slice(1).map((v, i) => Math.abs(v - t[i]));
  return `${(d.reduce((a, b) => a + b, 0) / d.length).toFixed(1).padStart(5)} mean ${Math.max(...d).toFixed(0).padStart(4)} worst`;
}
const out = { ...old };
for (const id in TRACKS) { const loop = id !== 'raadi' && id !== 'bikdrift'; out[id] = { loop, pts: shape(TRACKS[id], loop) }; console.log(id.padEnd(11), 'was', old[id] ? jump(old[id].pts, loop) : '(new)', '  now', jump(out[id].pts, loop)); }
if (process.argv[2] !== 'check') writeFileSync(OUT, JSON.stringify(out));
