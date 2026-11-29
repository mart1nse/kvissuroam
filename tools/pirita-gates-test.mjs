// The Pirita-Kose lap's hidden gates (src/race/lapgates.js, Martin 29 Nov 2026: "takin 10m from inside a corner is fine
// ... make sure you complete the lap in the correct order without skipping some parts"). Checks, with no server or page:
//   - no two gates' lines cross, and every gate's inside end is at least FREE metres from the road (the lap's road and the
//     real asphalt of its three sharp corners, piritaedge.js): a car up to 10 m past the inside crosses them all in turn;
//   - the centre line and racing lines up to 12 m over the insides pass every gate, by the page's rule (race.js, each
//     frame) and the server's (worker/index.js checkTrace, samples 8 m and 3 m apart);
//   - lines 16 m and more over the insides, and a straight line across each sharp corner, are cancelled and refused;
//   - leaving out any one gate gains under 1 m (one missed gate is forgiven);
//   - Toomemägi's gates are as they were.
//   node tools/pirita-gates-test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const here = (p) => new URL(p, import.meta.url);
const { lapGates, throughGate } = await import(here('../src/race/lapgates.js').href);
const { KOSE_IN, MERI_IN, meriIn, RUMMU_IN } = await import(here('../src/race/piritaedge.js').href);
const T = JSON.parse(readFileSync(here('../src/race/pirita.json')));
const TOOME = JSON.parse(readFileSync(here('../src/race/track.json')));
const P = T.pts, N = P.length, HW = T.hw, G = lapGates(T);
const FREE = 10;

// Toomemägi untouched
assert.equal(createHash('md5').update(JSON.stringify(lapGates(TOOME))).digest('hex'), 'c74ca66767cbc0e8eeb118f34b482ce1',
  "Toomemägi's gates changed (or its track.json did: then update this hash)");

// ---- the road: the lap's band and each sharp corner's asphalt (lap line to real edge), as points 0.5 m apart
const nrm = (i) => {
  const q = P[Math.min(N - 1, i + 2)], o = P[Math.max(0, i - 2)], tx = q[0] - o[0], tz = q[1] - o[1], l = Math.hypot(tx, tz);
  return [-tz / l, tx / l];
};
const road = [];
for (let i = 0; i < N; i++) { const [nx, nz] = nrm(i); for (let d = -HW[i]; d <= HW[i]; d += 0.5) road.push([P[i][0] + nx * d, P[i][1] + nz * d]); }
const CORNERS = {
  'Kose kurv': { i0: KOSE_IN.i0, i1: KOSE_IN.i1, edge: KOSE_IN.edge },
  'onto Merivälja': { i0: MERI_IN.i0, i1: MERI_IN.i1, edge: Array.from({ length: 41 }, (_, k) => meriIn(k / 40).slice(0, 2)) },
  'Rummu kurv': { i0: RUMMU_IN.from, i1: RUMMU_IN.end, edge: RUMMU_IN.arc },
};
for (const c of Object.values(CORNERS)) {
  for (let j = 0; j + 1 < c.edge.length; j++) {
    const a = c.edge[j], b = c.edge[j + 1], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.5);
    for (let t = 0; t < n; t++) {
      const q = [a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n];
      let best = null;
      for (let i = c.i0; i <= c.i1; i++) { const d = Math.hypot(q[0] - P[i][0], q[1] - P[i][1]); if (!best || d < best.d) best = { d, p: P[i] }; }
      const m = Math.ceil(best.d / 0.5);
      for (let u = 0; u <= m; u++) road.push([q[0] + (best.p[0] - q[0]) * u / m, q[1] + (best.p[1] - q[1]) * u / m]);
    }
  }
}
const CELL = 4, grid = new Map();
for (const r of road) { const k = `${Math.floor(r[0] / CELL)},${Math.floor(r[1] / CELL)}`; (grid.get(k) || grid.set(k, []).get(k)).push(r); }
const depth = (x, z) => {
  let m = Infinity;
  const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
  for (let R = 0; R < 20; R++) {
    for (let dx = -R; dx <= R; dx++) for (let dz = -R; dz <= R; dz++) {
      if (Math.max(Math.abs(dx), Math.abs(dz)) !== R) continue;
      const l = grid.get(`${cx + dx},${cz + dz}`);
      if (l) for (const r of l) m = Math.min(m, Math.hypot(r[0] - x, r[1] - z));
    }
    if (m < R * CELL) break;
  }
  return m;
};

// ---- the gates themselves
const cr = (px, pz, qx, qz, rx, rz) => (qx - px) * (rz - pz) - (qz - pz) * (rx - px);
const cross = (g, h) => cr(g.ax, g.az, g.bx, g.bz, h.ax, h.az) * cr(g.ax, g.az, g.bx, g.bz, h.bx, h.bz) < -1e-9 &&
  cr(h.ax, h.az, h.bx, h.bz, g.ax, g.az) * cr(h.ax, h.az, h.bx, h.bz, g.bx, g.bz) < -1e-9;
for (let k = 0; k < G.length; k++) for (let m = k + 1; m < Math.min(G.length, k + 6); m++) assert.ok(!cross(G[k], G[m]), `gates at ${G[k].i} and ${G[m].i} cross`);
const shallow = G.map((g) => ({ i: g.i, d: Math.min(depth(g.ax, g.az), depth(g.bx, g.bz)) })).filter((r) => r.d < FREE);
assert.deepEqual(shallow, [], `gates ending under ${FREE} m past the road`);
for (const [name, c] of Object.entries(CORNERS)) {
  const ins = G.filter((g) => g.i >= c.i0 && g.i <= c.i1).map((g) => Math.min(depth(g.ax, g.az), depth(g.bx, g.bz)));
  console.log(`${name}: ${ins.length} gates over it, ${Math.min(...ins).toFixed(1)}..${Math.max(...ins).toFixed(1)} m past its asphalt`);
}

// ---- drives
const page = (path) => {
  let gate = 0;
  for (let k = 1; k < path.length; k++) {
    const [ax, az] = path[k - 1], [bx, bz] = path[k];
    for (let j = gate; j < G.length; j++) {
      const g = G[j];
      if (!throughGate(g, ax, az, bx, bz)) continue;
      if (j === gate + 1) gate++;
      else if (j > gate) { if (g.strict) return `cancelled at ${g.i}`; break; }
      gate++;
    }
  }
  return gate === G.length ? 'ok' : `missing from ${G[gate].i}`;
};
const server = (path) => {
  let gate = 0;
  for (let k = 1; k < path.length; k++) {
    const [ax, az] = path[k - 1], [bx, bz] = path[k];
    for (;;) {
      if (G[gate] && throughGate(G[gate], ax, az, bx, bz)) gate++;
      else if (G[gate + 1] && throughGate(G[gate + 1], ax, az, bx, bz)) gate += 2;
      else break;
    }
  }
  return gate >= G.length ? 'ok' : `refused at ${G[gate].i}`;
};
const fine = (path, step = 0.5) => {
  const out = [];
  for (let k = 1; k < path.length; k++) {
    const a = path[k - 1], b = path[k], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step));
    for (let t = 0; t < n; t++) out.push([a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n]);
  }
  out.push(path[path.length - 1]);
  return out;
};
const every = (path, step) => {
  const out = [path[0]];
  let acc = 0;
  for (let k = 1; k < path.length; k++) { acc += Math.hypot(path[k][0] - path[k - 1][0], path[k][1] - path[k - 1][1]); if (acc >= step) { out.push(path[k]); acc = 0; } }
  out.push(path[path.length - 1]);
  return out;
};
const lap = (pts) => fine([...pts.slice(N - 5), ...pts, ...pts.slice(0, 5)]);
// the centre line moved towards each bend's inside, up to its road's edge and X metres past it
const racing = (X) => {
  const off = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const a = P[(i - 15 + N) % N], b = P[(i + 15) % N], p = P[i], [nx, nz] = nrm(i);
    const bow = ((a[0] + b[0]) / 2 - p[0]) * nx + ((a[1] + b[1]) / 2 - p[1]) * nz;
    off[i] = Math.max(-1, Math.min(1, bow)) * (HW[i] + X);
  }
  for (let it = 0; it < 20; it++) {
    const o = off.slice();
    for (let i = 2; i < N - 2; i++) o[i] = (off[i - 2] + off[i - 1] + off[i] + off[i + 1] + off[i + 2]) / 5;
    off.set(o);
  }
  return P.map((p, i) => { const [nx, nz] = nrm(i); return [p[0] + nx * off[i], p[1] + nz * off[i]]; });
};
const judge = (name, pts, honest) => {
  const path = lap(pts), r = [page(path), server(every(path, 8)), server(every(path, 3))];
  console.log(`${name.padEnd(34)} page: ${r[0].padEnd(18)} server (8 m): ${r[1].padEnd(16)} (3 m): ${r[2]}`);
  if (honest) assert.deepEqual(r, ['ok', 'ok', 'ok'], name);
  else assert.ok(r.every((x) => x !== 'ok'), name);
};
judge('centre line', P, true);
for (const X of [0, 5, 10, 12]) judge(`racing line, ${X} m over the insides`, racing(X), true);
for (const X of [16, 20, 30]) judge(`racing line, ${X} m over the insides`, racing(X), false);
for (const [name, c] of Object.entries(CORNERS)) judge(`straight across ${name}`, [...P.slice(0, c.i0 - 15), ...P.slice(c.i1 + 15)], false);

// ---- one gate left out gains little (the shortest way through the gates' lines, with and without it)
const taut = (segs) => {
  const n = segs.length, t = new Float64Array(n).fill(0.5);
  const at = (k) => { const g = segs[(k + n) % n], u = t[(k + n) % n]; return [g.ax + (g.bx - g.ax) * u, g.az + (g.bz - g.az) * u]; };
  for (let it = 0; it < 1500; it++) {
    for (let k = 0; k < n; k++) {
      const p = at(k - 1), q = at(k + 1), g = segs[k], dx = g.bx - g.ax, dz = g.bz - g.az, l = Math.hypot(dx, dz), ux = -dz / l, uz = dx / l;
      const sp = (p[0] - g.ax) * ux + (p[1] - g.az) * uz, sq = (q[0] - g.ax) * ux + (q[1] - g.az) * uz;
      const qx = sp * sq > 0 ? q[0] - 2 * sq * ux : q[0], qz = sp * sq > 0 ? q[1] - 2 * sq * uz : q[1];
      const s2 = (qx - g.ax) * ux + (qz - g.az) * uz, f = sp !== s2 ? sp / (sp - s2) : 0.5;
      const ix = p[0] + (qx - p[0]) * f, iz = p[1] + (qz - p[1]) * f;
      t[k] = Math.max(0, Math.min(1, ((ix - g.ax) * dx + (iz - g.az) * dz) / (dx * dx + dz * dz)));
    }
  }
  let L = 0;
  for (let k = 0; k < n; k++) { const a = at(k), b = at(k + 1); L += Math.hypot(a[0] - b[0], a[1] - b[1]); }
  return L;
};
const line = { i: 0, ax: P[0][0], az: P[0][1], bx: P[0][0] + 0.01, bz: P[0][1] };
const all = taut([line, ...G]);
let worst = { gain: 0 };
for (let k = 0; k < G.length; k++) {
  const gain = all - taut([line, ...G.filter((_, j) => j !== k)]);
  if (gain > worst.gain) worst = { gain, i: G[k].i };
}
console.log(`the shortest way through all ${G.length} gates: ${all.toFixed(0)} m; leaving one out gains at most ${worst.gain.toFixed(2)} m (at ${worst.i})`);
assert.ok(worst.gain < 1, 'one forgiven gate gains a metre or more');
console.log('ok: Pirita-Kose gates hold a car up to 10 m over the insides and stop deeper cuts');
