// Rapla KART: can a lap be cut? (Martin, 19 Dec 2026: "are there the gates aswell so you cant skip any corner?" and
// "yep. then check it there are some cuting scenarios available".) No page: the gates (src/race/raplagates.js through
// lapgates.js) and the track limits (src/race/raplalimits.js) judged as the game and the server judge them.
//
// 1. Laps that must count, with no gate missed: the lap's middle, the racing line (src/race/raplaline.json), along each
//    limit (white or blue line) on both sides, and wide out of every bend.
// 2. Every short cut: a straight line from lap point a to lap point b (6 to 200 points on, 12 to 400 m), from either
//    edge or the middle to either edge or the middle, the rest of the lap driven on its middle. A cut either misses a gate
//    pair (the lap does not count) or pays the limits' seconds; one that counts and saves more metres than its seconds
//    cover at FAST m/s is listed, and the test fails on any.
//   node tools/rapla-cuts-test.mjs            (a few seconds; `map` also draws /tmp/rapla-gates.svg)
import { readFileSync, writeFileSync } from 'node:fs';
const here = (p) => new URL(p, import.meta.url);
const T = JSON.parse(readFileSync(here('../src/race/rapla.json')));
const LINE = JSON.parse(readFileSync(here('../src/race/raplaline.json'))).pts;
const { lapGates, throughGate } = await import(here('../src/race/lapgates.js').href);
const { raplaLimits, DIMS } = await import(here('../src/race/raplalimits.js').href);
const P = T.pts, N = P.length, HW = T.hw, G = lapGates(T), L = raplaLimits(T);
const FAST = 25;          // m/s: what a metre saved is worth at most (90 km/h, faster than anyone goes round a bend there)
let fails = 0;
const say = (ok, what) => { console.log((ok ? 'ok   ' : 'FAIL ') + what); if (!ok) fails++; };

// the right of the lap at point i
const NR = P.map((_, i) => {
  const a = P[(i - 1 + N) % N], b = P[(i + 1) % N], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
  return [-dz / l, dx / l];
});
const off = (i, s) => { i = (i % N + N) % N; return [P[i][0] + NR[i][0] * s, P[i][1] + NR[i][1] * s]; };
// the lap's gates as the game takes them: in order, one missed forgiven when the next is passed, a strict one touched too
// early cancels; at the line, any left is a lap not counted. pts: the drive from the line round to the line.
function judge(pts) {
  let gate = 0, cancelled = false;
  for (let k = 1; k < pts.length && !cancelled; k++) {
    const [px, pz] = pts[k - 1], [x, z] = pts[k];
    for (let j = gate; j < G.length; j++) {
      const g = G[j];
      if (!throughGate(g, px, pz, x, z)) continue;
      if (j === gate + 1) gate++;
      else if (j > gate) { if (g.strict) cancelled = true; break; }
      gate++;
    }
  }
  const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]), yaws = pts.map((p, k) => {
    const q = pts[Math.min(pts.length - 1, k + 1)], o = pts[Math.max(0, k - 1)];
    return Math.atan2(q[0] - o[0], -(q[1] - o[1]));
  });
  return { missed: G.length - gate, cancelled, pen: L.penIn(xs, zs, yaws, DIMS, 0) };
}
// a drive along the lap at the side offset s(i), points 0..N (and on to the line)
const along = (s) => { const o = []; for (let i = 0; i <= N; i++) o.push(off(i, s(i % N))); return o; };
const length = (pts) => { let l = 0; for (let k = 1; k < pts.length; k++) l += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]); return l; };
// the limit's distance from the lap's middle at point i on side sg (1 right), the car's middle there
function limitAt(i, sg) {
  let d = HW[i];
  for (let e = HW[i]; e < HW[i] + 30; e += 0.1) {
    const [x, z] = off(i, sg * e);
    if (L.least(x, z, 0, [0, 0, 0], i) > 0) break;
    d = e;
  }
  return d;
}
const LIM = [P.map((_, i) => limitAt(i, 1)), P.map((_, i) => limitAt(i, -1))];

// 0. no gate reaches over another part of the lap's road (a car there would touch it out of turn)
{
  let worst = Infinity, at = '';
  for (const g of G) for (let j = 0; j < N; j++) {
    if (Math.abs(((j - g.i + N + N / 2) % N) - N / 2) <= 20) continue;
    const dx = g.bx - g.ax, dz = g.bz - g.az, t = Math.max(0, Math.min(1, ((P[j][0] - g.ax) * dx + (P[j][1] - g.az) * dz) / (dx * dx + dz * dz)));
    const d = Math.hypot(g.ax + dx * t - P[j][0], g.az + dz * t - P[j][1]) - HW[j];
    if (d < worst) { worst = d; at = `gate at ${g.i}, the road at ${j}`; }
  }
  say(worst > 1, `the gates keep off the other parts' roads: ${worst.toFixed(1)} m at the nearest (${at})`);
}
// 1. laps that count
console.log(`${G.length} gates (${G.filter((g) => g.cp >= 0).length} checkpoints), every ${(T.length / G.length).toFixed(1)} m on average`);
const counts = (name, pts, pen) => {
  const r = judge(pts);
  say(!r.missed && !r.cancelled && (pen == null || r.pen === pen), `${name}: ${r.missed} gates missed${r.cancelled ? ', cancelled' : ''}, +${r.pen} s`);
};
counts('the middle', along(() => 0), 0);
// (the racing line: its points from the line round to the line)
{
  let k0 = 0, bd = Infinity;
  LINE.forEach((p, k) => { const d = Math.hypot(p[0] - P[2][0], p[1] - P[2][1]); if (d < bd) { bd = d; k0 = k; } });
  const pts = [P[0]];
  for (let k = 0; k < LINE.length; k++) pts.push(LINE[(k0 + k) % LINE.length]);
  pts.push(P[0]);
  counts('the racing line', pts, null);
}
// along each limit with the car's middle 0.5 m inside it (its wheels on the line: no seconds), and 0.5 m past it
counts('along the right limit', along((i) => LIM[0][i] - 0.5), null);
counts('along the left limit', along((i) => -(LIM[1][i] - 0.5)), null);
counts('0.5 m past the right limit all round', along((i) => LIM[0][i] + 0.5), null);
counts('0.5 m past the left limit all round', along((i) => -(LIM[1][i] + 0.5)), null);
// wide out of every bend: the outside's limit and 8 m more (on the outside of a bend only, the middle elsewhere)
{
  const side = P.map((_, i) => {
    const a = P[(i - 10 + N) % N], b = P[(i + 10) % N], p = P[i];
    const bow = ((a[0] + b[0]) / 2 - p[0]) * NR[i][0] + ((a[1] + b[1]) / 2 - p[1]) * NR[i][1];
    return Math.abs(bow) > 0.6 ? Math.sign(bow) : 0;
  });
  for (const extra of [4, 8]) {
    // (each bend's outside alone, eased in and out over 6 points; the rest on the middle)
    const s = P.map((_, i) => (side[i] ? -side[i] * (LIM[side[i] > 0 ? 1 : 0][i] + extra) : 0));
    const sm = s.map((_, i) => { let m = 0; for (let d = -6; d <= 6; d++) { const v = s[(i + d + N) % N]; if (Math.abs(v) > Math.abs(m)) m = v * (1 - Math.abs(d) / 7); } return m; });
    const r = judge(along((i) => sm[i]));
    say(!r.missed && !r.cancelled, `${extra} m past the limit on every bend's outside: ${r.missed} gates missed${r.cancelled ? ', cancelled' : ''}`);
  }
}

// 2. short cuts. The drive up to a is the middle's, so the gates stand as the middle left them there; after the cut
// the drive is judged for WIN more points, and the lap counts if it is then at the middle's gate again.
const centre = along(() => 0);
const WIN = 30;
const gateAt = new Int32Array(N + 1);         // gates the middle has passed by lap point i
{
  let g = 0;
  for (let i = 1; i <= N; i++) { while (g < G.length && throughGate(G[g], ...centre[i - 1], ...centre[i])) g++; gateAt[i] = g; }
}
function window(pts, g0) {
  let gate = g0;
  for (let k = 1; k < pts.length; k++) {
    const [px, pz] = pts[k - 1], [x, z] = pts[k];
    for (let j = gate; j < G.length; j++) {
      const g = G[j];
      if (!throughGate(g, px, pz, x, z)) continue;
      if (j === gate + 1) gate++;
      else if (j > gate) { if (g.strict) return -1; break; }
      gate++;
    }
  }
  return gate;
}
const sides = (i) => [-HW[i], 0, HW[i]];
let tried = 0, refused = 0, paid = 0;
const pays = [], best = [0, 0, 0, 0], LIGHT_S = 2, PEN_S = 5;
for (let a = 2; a < N - 8; a++) for (let span = 6; span <= 200 && a + span <= N - 2; span += 2) {
  const b = a + span;
  for (const sa of sides(a)) for (const sb of sides(b)) {
    const A = off(a, sa), B = off(b, sb);
    const chord = Math.hypot(B[0] - A[0], B[1] - A[1]);
    let lap = 0;
    for (let i = a; i < b; i++) lap += Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]);
    const saved = lap - chord;
    if (saved < 4) continue;                          // (a line along the lap: nothing to win)
    tried++;
    const pts = [centre[a]];
    const n = Math.ceil(chord / 0.5);
    for (let k = 0; k <= n; k++) pts.push([A[0] + (B[0] - A[0]) * k / n, A[1] + (B[1] - A[1]) * k / n]);
    const end = Math.min(N, b + WIN);
    for (let i = b; i <= end; i++) pts.push(centre[i]);
    const g = window(pts, gateAt[a]);
    if (g !== gateAt[end]) { refused++; continue; }
    paid++;
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]), yaws = pts.map((p, k) => {
      const q = pts[Math.min(pts.length - 1, k + 1)], o = pts[Math.max(0, k - 1)];
      return Math.atan2(q[0] - o[0], -(q[1] - o[1]));
    });
    const pen = L.penIn(xs, zs, yaws, DIMS, 0);
    // (no seconds: every wheel stayed on the track's side of a limit, which is driving the track, not cutting it)
    if (pen && saved / FAST > pen) pays.push({ a, b, sa, sb, saved, pen });
    if (pen) best[pen === LIGHT_S ? 0 : pen === PEN_S ? 1 : 2] = Math.max(best[pen === LIGHT_S ? 0 : pen === PEN_S ? 1 : 2], saved);
    else best[3] = Math.max(best[3], saved);
  }
}
console.log(`short cuts tried ${tried}: lap not counted ${refused}, counted ${paid}`);
console.log(`  most metres saved by a line that counts: inside the limits ${best[3].toFixed(1)}, +2 s ${best[0].toFixed(1)}, +5 s ${best[1].toFixed(1)}, more ${best[2].toFixed(1)}`);
pays.sort((p, q) => q.saved / FAST - q.pen - (p.saved / FAST - p.pen));
for (const p of pays.slice(0, 20)) console.log(`  pays: point ${p.a} (${p.sa.toFixed(1)}) to ${p.b} (${p.sb.toFixed(1)}): ${p.saved.toFixed(1)} m saved, +${p.pen} s`);
say(!pays.length, `no short cut that counts saves more than its seconds (at ${FAST} m/s): ${pays.length}`);

if (process.argv.includes('map')) {
  const xs = P.map((p) => p[0]), zs = P.map((p) => p[1]);
  const x0 = Math.min(...xs) - 30, z0 = Math.min(...zs) - 30, w = Math.max(...xs) - x0 + 30, h = Math.max(...zs) - z0 + 30, S = 6;
  const pl = (pts, c, sw) => `<polyline fill="none" stroke="${c}" stroke-width="${sw}" points="${pts.map((p) => `${((p[0] - x0) * S).toFixed(1)},${((p[1] - z0) * S).toFixed(1)}`).join(' ')}"/>`;
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${w * S}" height="${h * S}"><rect width="100%" height="100%" fill="#223"/>`;
  svg += pl(along((i) => LIM[0][i]), '#f55', 1.5) + pl(along((i) => -LIM[1][i]), '#f55', 1.5);
  svg += pl(along((i) => HW[i]), '#fff', 1) + pl(along((i) => -HW[i]), '#fff', 1);
  for (const g of G) svg += pl([[g.ax, g.az], [g.bx, g.bz]], g.cp >= 0 ? '#ff0' : '#5ef', 1.5);
  writeFileSync('/tmp/rapla-gates.svg', svg + '</svg>');
  console.log('map /tmp/rapla-gates.svg');
}
if (fails) { console.log(`${fails} FAILED`); process.exit(1); }
console.log('all hold');
