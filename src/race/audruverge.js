// The grass right behind the Audru circuit's kerbs (Martin 9 Dec 2026: "make the grass that is behind the kerbs a bit more
// slippery, like some area of it, so if you cut then it is not that beneficial ... would it make sense that sometimes when
// you go over the kerb, the grass is a little bit lower right aside the kerb, so there is potential for either scraping a
// bit of speed with the bottom of the car or ... overall grip is not that great").
// What each wheel finds there, read by the car's physics (src/cars/physics.js, world.verge), and only there: a wheel alone
// on this grass has its own grip and ground, where the axle's middle on the kerb used to give both its wheels the kerb's.
//  - slippery patches (damp, worn to the earth, sand thrown up from the kerb): the grass's grip down to GRIP_IN of it
//    behind an inside kerb, GRIP_OUT behind an outside one, strongest in the first 1.5 m and gone by 3.2 m, in patches
//    along the kerb that never line up;
//  - behind about half of each inside kerb's length, a dip a wheel drops into off the kerb's grass side, 4 to 8 cm deep,
//    across its first 1.8 m (worn out by the cars that cut there), its ground soft: it drags the wheel in it (DIP_CRR at
//    the deepest), and a low car's floor scrapes the kerb's top meanwhile (physics.js: VERGE_SCRAPE).
// Positions only (a lap point a cell, a few tables); no scene, nothing drawn. The server's lap check runs on its own
// flat world and knows nothing of this.

export const GRIP_IN = 0.62, GRIP_OUT = 0.8;     // the grass's grip at its most slippery behind an inside and an outside kerb
export const DIP_MIN = 0.04, DIP_MAX = 0.08;     // m deep
export const DIP_CRR = 0.06;                     // more rolling drag at the dip's deepest (soft ground, the tyre ploughing)
const SLICK_FULL = 1.5, SLICK_END = 3.2;         // m behind the kerb: as slippery as it gets to here, nothing past there
const DIP_DROP = 0.2, DIP_FLAT = 0.8, DIP_END = 1.8;     // m behind the kerb: the dip's edge, its floor's end, its far side
const CELL = 12;

const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
// a smooth wobble along the lap, -1..1, of its own for each seed (two waves that never line up)
const wave = (i, a, b) => 0.6 * Math.sin(i * 0.23 + a) + 0.4 * Math.sin(i * 0.087 + b);

// lap: { pts, hw }; kerbs: [{ a, n, s, w }] (src/world/prn/audru-dress.json); surface(x, z): the ground's class there
// before any kerb is paved over it (0 grass)
export function createVerge(lap, kerbs, surface) {
  const P = lap.pts, HW = lap.hw, N = P.length;
  const wrap = (i) => ((i % N) + N) % N;
  const NX = new Float32Array(N), NZ = new Float32Array(N);
  for (let i = 0; i < N; i++) { const a = P[wrap(i - 1)], b = P[wrap(i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; NX[i] = (b[1] - a[1]) / l; NZ[i] = -(b[0] - a[0]) / l; }
  // each side's kerb at each lap point: its width (0: none), how near an end (0 at it, 1 two points in), inside a bend or
  // not, and its seeds
  const side = { 1: mk(), '-1': mk() };
  const insides = [];
  function mk() { return { w: new Float32Array(N), end: new Float32Array(N), inside: new Uint8Array(N), seed: new Float32Array(N) }; }
  kerbs.forEach((k, ki) => {
    // (the way the lap bends along the kerb: each point's offset from the chord 6 points either side of it, toward the
    // bend's inside, on average; a kerb on a straight's end, under 15 cm, is an outside one)
    let bow = 0;
    for (let j = 0; j <= k.n; j++) { const m = wrap(k.a + j), A = P[wrap(m - 6)], B = P[wrap(m + 6)], M = P[m]; bow += ((A[0] + B[0]) / 2 - M[0]) * NX[m] + ((A[1] + B[1]) / 2 - M[1]) * NZ[m]; }
    const inside = bow / (k.n + 1) * k.s > 0.15;
    insides.push(inside);
    const S = side[k.s];
    for (let j = 0; j <= k.n; j++) {
      const i = wrap(k.a + j);
      S.w[i] = k.w; S.end[i] = Math.min(1, Math.min(j, k.n - j) / 2); S.inside[i] = inside ? 1 : 0; S.seed[i] = ki * 1.7 + 0.4;
    }
  });
  // lap points by cell
  const grid = new Map(), key = (ix, iz) => (ix + 4096) * 8192 + (iz + 4096);
  for (let i = 0; i < N; i++) {
    const k = key(Math.floor(P[i][0] / CELL), Math.floor(P[i][1] / CELL));
    let l = grid.get(k);
    if (!l) grid.set(k, (l = []));
    l.push(i);
  }
  const nearest = (x, z) => {
    const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL);
    let best = 1e9, bi = -1;
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      const l = grid.get(key(cx + dx, cz + dz));
      if (!l) continue;
      for (let j = 0; j < l.length; j++) { const p = P[l[j]], d = (p[0] - x) ** 2 + (p[1] - z) ** 2; if (d < best) { best = d; bi = l[j]; } }
    }
    return bi;
  };
  // what is under (x, z), into out[o..o+2]: [the grass's grip share, the dip's depth (m), more rolling drag]; false (and
  // [1, 0, 0]) where there is none of it
  function at(x, z, out, o = 0) {
    out[o] = 1; out[o + 1] = 0; out[o + 2] = 0;
    const i = nearest(x, z);
    if (i < 0) return false;
    const lat = (x - P[i][0]) * NX[i] + (z - P[i][1]) * NZ[i], s = lat >= 0 ? 1 : -1, S = side[s];
    const w = S.w[i];
    if (!w) return false;
    const b = Math.abs(lat) - HW[i] - w;       // m behind the kerb's grass side
    if (b < 0 || b > SLICK_END || surface(x, z) !== 0) return false;
    const e = S.end[i], sd = S.seed[i], inside = S.inside[i] === 1;
    // slippery: in patches along the kerb (from a third to all of it), the strongest nearest the kerb
    const along = 0.65 + 0.35 * wave(i, sd, sd * 2.3);
    const across = 1 - smooth((b - SLICK_FULL) / (SLICK_END - SLICK_FULL));
    out[o] = 1 - (1 - (inside ? GRIP_IN : GRIP_OUT)) * along * across * e;
    // the dip: behind inside kerbs only, along about half of each
    if (inside && b < DIP_END) {
      const there = smooth((wave(i, sd * 3.1 + 1, sd * 0.7 + 2) + 0.1) / 0.35);
      if (there > 0) {
        const deep = DIP_MIN + (DIP_MAX - DIP_MIN) * (0.5 + 0.5 * Math.sin(i * 0.31 + sd * 5));
        const shape = b < DIP_DROP ? smooth(b / DIP_DROP) : b < DIP_FLAT ? 1 : 1 - smooth((b - DIP_FLAT) / (DIP_END - DIP_FLAT));
        const d = deep * shape * there * e;
        out[o + 1] = d; out[o + 2] = DIP_CRR * d / DIP_MAX;
      }
    }
    return true;
  }
  // (for tests: which kerbs are on a bend's inside, in DRESS.kerbs' order)
  return { at, insides };
}
