// The hidden gates of Rapla's kart track (KART), a gate every GAP lap points (about 10 m) all the way round.
//
// Martin, 19 Dec 2026: "are there the gates aswell so you cant skip any corner?", and to a gate every 10 m: "yep. then
// check it there are some cuting scenarios available". The circuit folds back on itself, so the gates every 50 m of
// lapgates.js left three stretches of 100 to 200 m with none (lap points 50 to 150, 225 to 325, 375 to 425): there a cut
// over a hairpin's infield cost only the track limits' seconds (raplalimits.js), and nothing at all past DEEP metres.
//
// Each gate is a line square to the lap. On the inside of a bend, and on a straight, it reaches IN metres past the track
// limit there (the white line, or Martin's blue line where he drew one, raplarelax.js), so the limits' own penalties judge
// a corner cut up to that far, and a car further over the inside misses two gates in a row and the lap does not count. On
// the outside of a bend it reaches OUT metres past the limit: running wide gains nothing, so only a car out beside
// another part of the lap misses a gate there. No gate reaches nearer another part's limit than MARGIN (a
// checkpoint no nearer that part than its own), and on a bend the inside end keeps a tenth of the bend's
// radius from its middle, so two gates never cross.
//
// Shared by the game (race.js) and the server (worker/index.js, worker/follow.js), through lapgates.js.
import { raplaLimits } from './raplalimits.js';

const GAP = 5;            // lap points between gates (the points are 2 m apart)
const IN = 3;             // m past the limit a gate reaches on a bend's inside and on a straight
const OUT = 12;           // ... on a bend's outside
const NEAR = 14;          // lap points: further along the lap than this, the ground is another part of the lap's
const BOW = 0.6;          // m the chord over BOW_W points either side bows before the point is on a bend
const BOW_W = 10;
const NEAR_CP = 3;        // lap points: no hidden gate this close to a checkpoint
const SKIP = 6;           // ... nor this close to the start line
const MARGIN = 1.5;       // m short of another part's limit a gate stops
const STEP = 0.5;         // m a gate's end is sought in
const MOST = 60;          // ... no further past the white line than this (the deepest ground Martin drew: 42 m, at Ahvenisto)

// (lim: another track's limits, ahvlimits.js; clear: metres round the lap's crossing of itself with no hidden gate, as the
// other road there is under or over this one and a car on it would cross the gate's line; own: metres past its own part's limit a
// hidden gate always reaches, whatever other part of the lap is near)
// (wide: another track's OUT; inn: its IN)
export function* raplaGatesSteps(track, gates, lim = raplaLimits(track), clear = 0, own = -Infinity, wide = OUT, inn = IN) {
  const P = track.pts, HW = track.hw, N = P.length, CP = track.checkpoints;
  const at = (i) => P[(i % N + N) % N];
  const round = (a, b) => Math.abs(((a - b + N + N / 2) % N) - N / 2);      // (lap points between two, the shorter way)
  const Z = [0, 0, 0];
  for (let i = SKIP; i <= N - SKIP; i++) {
    const k = CP.indexOf(i);
    if (k < 0 && (i % GAP || CP.some((c) => Math.abs(c - i) < NEAR_CP))) continue;
    if (k < 0 && clear && P.some((q, j) => Math.abs(((j - i + N + N / 2) % N) - N / 2) > NEAR && (q[0] - P[i][0]) ** 2 + (q[1] - P[i][1]) ** 2 < clear * clear)) continue;
    const p = P[i], q = at(i + 2), o = at(i - 2);
    let tx = q[0] - o[0], tz = q[1] - o[1];
    const tl = Math.hypot(tx, tz) || 1;
    tx /= tl; tz /= tl;
    const nx = -tz, nz = tx;                  // to the right of the way the lap goes
    // the bend: which side the chord bows to, and its radius (from the points 4 either side)
    const a = at(i - BOW_W), b = at(i + BOW_W);
    const bow = ((a[0] + b[0]) / 2 - p[0]) * nx + ((a[1] + b[1]) / 2 - p[1]) * nz;   // > 0: the inside is right
    const inside = Math.abs(bow) > BOW ? Math.sign(bow) : 0;
    const c4 = at(i - 4), d4 = at(i + 4);
    const ab = Math.hypot(p[0] - c4[0], p[1] - c4[1]), bc = Math.hypot(d4[0] - p[0], d4[1] - p[1]), ac = Math.hypot(d4[0] - c4[0], d4[1] - c4[1]);
    const area2 = Math.abs((p[0] - c4[0]) * (d4[1] - c4[1]) - (p[1] - c4[1]) * (d4[0] - c4[0]));
    const R = area2 > 1e-6 ? (ab * bc * ac) / (2 * area2) : Infinity;
    // how far out the gate reaches on one side (sg 1 right, -1 left), from the lap's line
    const reach = (sg) => {
      const want = inside === sg ? inn : wide;
      const most = inside === sg ? 0.9 * R : Infinity;
      let d = HW[i], mine = true;
      for (let e = HW[i]; e < HW[i] + MOST && e <= most; e += STEP) {
        const x = p[0] + nx * sg * e, z = p[1] + nz * sg * e;
        // (the lap's nearest point over all of it: the limits' own search looks only near the point it is given. Nearer
        // another part of the lap, the gate goes on only up to that part's own limit; a checkpoint, which cancels the
        // lap when touched out of turn, not at all)
        let j = i, bd = Infinity;
        for (let q = 0; q < N; q++) { const dd = (P[q][0] - x) ** 2 + (P[q][1] - z) ** 2; if (dd < bd) { bd = dd; j = q; } }
        const m = lim.least(x, z, 0, Z, i);
        // (but where own is given never short of this part's own limit and own metres past it: a line Martin drew can run
        // right along another part's, and a gate short of it would be missed by a car that is still on the track)
        mine &&= m <= own;
        if (round(j, i) > NEAR && (k >= 0 || (!mine && lim.least(x, z, 0, Z, j) <= MARGIN))) break;
        if (m > want) break;
        d = e;
      }
      return d;
    };
    const er = reach(1), el = reach(-1);
    gates.push({ i, x: p[0], z: p[1], ax: p[0] + nx * er, az: p[1] + nz * er, bx: p[0] - nx * el, bz: p[1] - nz * el, cp: k, strict: k >= 0 });
    yield;
  }
}
