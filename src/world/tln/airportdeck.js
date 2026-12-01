// The physics of Tallinn airport's departures deck (src/world/tln/airport.js draws it): the deck's edge, the ramps up
// to it, the slabs a car stands on, the walls along their edges. Kept apart from the drawing so that the test in node
// (tools/airport-test.mjs) has it without three.js's pictures.
export const DECK = 44.85;                       // the forecourt and the parking house's top
export const SEC = '-3_9', SX0 = -2720, SZ0 = 4960;
export const DEBUG = typeof location !== 'undefined' && /apdebug/.test(location.search);

// the deck's edge (the model's block 3858 at its top level, simplified to half a metre), going round
export const OUT = [[-2690.0, 5203.5], [-2682.8, 5198.8], [-2686.5, 5192.0], [-2738.8, 5225.0], [-2740.5, 5225.8], [-2744.2, 5225.2], [-2756.8, 5206.2], [-2757.2, 5204.5],
  [-2756.2, 5200.8], [-2719.2, 5177.0], [-2723.5, 5170.2], [-2759.2, 5193.0], [-2762.8, 5193.8], [-2766.2, 5191.8], [-2777.2, 5173.8], [-2777.8, 5172.2], [-2776.5, 5168.5],
  [-2696.5, 5117.2], [-2692.5, 5115.5], [-2684.2, 5114.2], [-2637.5, 5114.2], [-2637.5, 5121.5], [-2641.0, 5121.5], [-2641.0, 5128.0], [-2641.8, 5326.5], [-2678.0, 5326.5],
  [-2680.2, 5325.8], [-2696.0, 5301.2], [-2695.0, 5296.8], [-2680.8, 5288.0], [-2680.8, 5278.2], [-2698.8, 5289.5], [-2702.2, 5289.8], [-2704.0, 5289.0], [-2716.5, 5269.8],
  [-2716.8, 5267.5], [-2716.0, 5265.5], [-2714.2, 5264.0], [-2682.8, 5244.0], [-2687.0, 5237.2], [-2719.0, 5257.2], [-2721.0, 5257.8], [-2722.8, 5257.8], [-2725.5, 5255.5],
  [-2736.8, 5237.8], [-2736.5, 5233.8], [-2735.0, 5232.0]];
export const BX0 = -2778, BX1 = -2637, BZ0 = 5114, BZ1 = 5327;          // its box
export const FACE = -2641.9;                                            // the terminal's glass front (x), from z 5121.5 to 5326.5
export const FZ0 = 5121.5, FZ1 = 5326.5, FTOP = 50.45;
// the forecourt across, x: the walk along the glass, the two front lanes, the island, the covered walk, the parking lane
export const WALK = -2646.5, LANE0 = -2655, ISLE = -2657.5, COVER = -2666.5, LANE1 = -2676;
export const COV_Z0 = 5139, COV_Z1 = 5307;                              // the covered walk's length
export const GAPS = [5180, 5225, 5270];                                 // the crossings over the front lanes to the covered walk
// the ramps: centre line from the foot up, half widths to the left and right of it (looking up), the flat end
export const RAMPS = [
  { id: 'south', pts: [[-2639.5, 5379], [-2642.5, 5369], [-2646, 5356], [-2648, 5342], [-2649, 5330], [-2649, 5320]], wl: 4.3, wr: 6.5, walk: 2.2, flat: 7 },
  { id: 'north', pts: [[-2655, 5076], [-2655, 5119]], wl: 13, wr: 13, walk: 0, flat: 6 },
];
export const RB = { x: -2639.5, z: 5393.5 };                            // the roundabout's middle
export const SIGN = { x: -2789, z: 5182 };                              // the letters on the grass by Tartu mnt
export const FLAGS = [[-2623, 5386], [-2619, 5386], [-2615, 5386]];
// the Concordes: where the nose is, and which way the nose points (unit vector)
export const PLANES = [{ air: 'ee1', nose: [-2537, 5263], dir: [0, -1] }, { air: 'ee2', nose: [-2456, 5325], dir: [0, 1] }];
// the stands round the pier (lead-in lines), their numbers
export const STANDS_N = [[-2546, 3], [-2505, 4], [-2464, 5], [-2423, 6]], STANDS_S = [[-2537, 7], [-2497, 8], [-2456, 9], [-2416, 10]];

export const deg = Math.PI / 180;
export const inPoly = (P, x, z) => {
  let ins = false;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const a = P[i], b = P[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) ins = !ins;
  }
  return ins;
};
export const AREA = OUT.reduce((s, p, i) => { const q = OUT[(i + 1) % OUT.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;

// ---------------------------------------------------------------- the ramps (shared by the physics and the drawing)
export function measure(r) {
  if (r.cum) return r;
  r.cum = [0];
  for (let i = 1; i < r.pts.length; i++) r.cum.push(r.cum[i - 1] + Math.hypot(r.pts[i][0] - r.pts[i - 1][0], r.pts[i][1] - r.pts[i - 1][1]));
  r.len = r.cum[r.cum.length - 1];
  return r;
}
// the point at s along the centre line, its direction and its right-hand side ((-dz, dx): east for a ramp going north)
export function along(r, s) {
  measure(r);
  let i = 0;
  while (i < r.pts.length - 2 && r.cum[i + 1] < s) i++;
  const a = r.pts[i], b = r.pts[i + 1], l = r.cum[i + 1] - r.cum[i], f = (s - r.cum[i]) / l;
  const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
  return { x: a[0] + (b[0] - a[0]) * f, z: a[1] + (b[1] - a[1]) * f, dx, dz, nx: -dz, nz: dx };
}
// s along and d across (to the right) of a point, or null when it is off the ramp
export function onRamp(r, x, z) {
  measure(r);
  let best = null, bd = 1e9;
  for (let i = 0; i < r.pts.length - 1; i++) {
    const a = r.pts[i], b = r.pts[i + 1], l = r.cum[i + 1] - r.cum[i], dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
    const t = Math.max(0, Math.min(l, (x - a[0]) * dx + (z - a[1]) * dz)), px = a[0] + dx * t, pz = a[1] + dz * t;
    const dd = Math.hypot(x - px, z - pz);
    if (dd < bd) { bd = dd; best = { s: r.cum[i] + t, d: (x - px) * -dz + (z - pz) * dx }; }
  }
  if (!best || best.s <= 0 || best.s >= r.len || best.d < -r.wl || best.d > r.wr) return null;
  return best;
}
// the height of the ramp's top at s: from the ground at its foot up to the deck, eased at both ends
export function rampY(r, s, foot) {
  const s1 = r.len - r.flat, t = Math.max(0, Math.min(1, s / s1)), a = 0.18;
  const e = t < a ? (t * t) / (2 * a * (1 - a)) : t > 1 - a ? 1 - ((1 - t) * (1 - t)) / (2 * a * (1 - a)) : (t - a / 2) / (1 - a);
  return foot + (DECK - foot) * e;
}

// The props the map has where the deck, the ramps and the roundabout's island are (lamps and signs at the old
// ground would stand up through the deck)
export function airportClear(data) {
  const out = new Set();
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) {
      const x = a[k + 1], z = a[k + 2];
      if (x < BX0 - 30 || x > -2600 || z < 5060 || z > 5420) continue;
      if (inPoly(OUT, x, z) || RAMPS.some((r) => onRamp(r, x, z)) || Math.hypot(x - RB.x, z - RB.z) < 7.5) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}

// ---------------------------------------------------------------- the deck for the physics
// which deck edges get the wall (and the parapet): not the terminal's side, nor where a ramp comes on
export function edgeKind(x, z) {
  if (x > -2643) return 'none';
  if (z < 5116 && x > -2668.2) return 'ramp';
  if (z > 5325 && x > -2653.6 && x < -2642.2) return 'ramp';
  return 'wall';
}

// boxes over the deck (strips 3 m deep across it, from its edge to the terminal's glass), for world.addFree
function freeBoxes() {
  const cuts = (z) => {
    const xs = [];
    for (let i = 0, j = OUT.length - 1; i < OUT.length; j = i++) {
      const a = OUT[i], b = OUT[j];
      if ((a[1] > z) !== (b[1] > z)) xs.push(a[0] + ((z - a[1]) * (b[0] - a[0])) / (b[1] - a[1]));
    }
    xs.sort((p, q) => p - q);
    const out = [];
    for (let k = 0; k + 1 < xs.length; k += 2) out.push([xs[k], xs[k + 1]]);
    return out;
  };
  const boxes = [];
  for (let z = BZ0; z < BZ1; z += 3) {
    const iv = [...cuts(z + 0.01), ...cuts(z + 1.5), ...cuts(Math.min(BZ1, z + 3) - 0.01)].sort((p, q) => p[0] - q[0]), merged = [];
    for (const q of iv) { const m = merged[merged.length - 1]; if (m && q[0] <= m[1] + 1) m[1] = Math.max(m[1], q[1]); else merged.push(q.slice()); }
    for (const [x0, x1r] of merged) { const x1 = Math.min(x1r, -2642.3); if (x1 > x0) boxes.push({ x: (x0 + x1) / 2, z: z + 1.5, yaw: 0, hx: (x1 - x0) / 2 + 0.3, hz: 1.6 }); }
  }
  // and where the ramps come onto it
  boxes.push({ x: -2648.5, z: 5326.5, yaw: 0, hx: 6.5, hz: 3.5 }, { x: -2655, z: 5114.2, yaw: 0, hx: 13.5, hz: 3.5 });
  return boxes;
}

export function airportDeck(world) {
  // ---- known to the physics from the start: the deck, the ramps, their parapets, their joins freed of the map's wall
  const foot = new Map();
  const footAt = (r, d) => {
    const k = `${r.id}:${Math.round(d)}`;
    let y = foot.get(k);
    if (y === undefined) {
      const p = along(r, 0), fx = p.x + p.nx * d, fz = p.z + p.nz * d;
      if (!world.ready(fx, fz)) return null;
      y = world.heightAt(fx, fz); foot.set(k, y);
    }
    return y;
  };
  world.addSlab({ x0: BX0, x1: BX1, z0: BZ0, z1: BZ1, at: (x, z) => (inPoly(OUT, x, z) ? DECK : -Infinity) });
  for (const r of RAMPS) {
    measure(r);
    const xs = [], zs = [];
    for (const [x, z] of r.pts) { xs.push(x); zs.push(z); }
    const m = Math.max(r.wl, r.wr) + 1;
    world.addSlab({
      x0: Math.min(...xs) - m, x1: Math.max(...xs) + m, z0: Math.min(...zs) - m, z1: Math.max(...zs) + m,
      at(x, z) {
        const o = onRamp(r, x, z);
        if (!o) return -Infinity;
        const f = footAt(r, r.id === 'north' ? o.d : 0);
        return f === null ? -Infinity : rampY(r, o.s, f);
      },
    });
  }
  // the map's own block (the old deck as one house) out of the way: its walls freed in strips over the deck and its
  // roofs dropped, so that the deck's own edges and parapets are what a car meets
  world.addFree(freeBoxes());
  world.dropRoofs?.([{ base: 3858, x0: BX0 - 2, z0: BZ0 - 2, x1: -2641.5, z1: BZ1 + 2 }, { base: 4832, x0: -2670, z0: 5130, x1: -2650, z1: 5315 }]);
  // the walls along the edges are laid when the ground is known (heights from it), once
  let ledged = false;
  function ledges() {
    ledged = true;
    const keepOut = [], keepOn = [];
    // one-sided walls (src/world/data.js ledgePush: a car is put back out along n), the box's back face on the line
    // a..b and the box on n's side of it: a car behind the line is never pushed by it
    const wall = (to, a, b, n, top, low = -Infinity) => {
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 0.2) return;
      to.push({ x: (a[0] + b[0]) / 2 + n[0] * 0.3, z: (a[1] + b[1]) / 2 + n[1] * 0.3, yaw: Math.atan2(-n[0], -n[1]), hx: len / 2, hz: 0.3, top, low });
    };
    // the deck's edge: cars below kept out (the wall faces out), cars on the deck kept on it (the parapet faces in)
    const sgn = AREA > 0 ? 1 : -1;
    for (let i = 0; i < OUT.length; i++) {
      const a = OUT[i], b = OUT[(i + 1) % OUT.length], len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(len / 5));
      const ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len, inn = [-uz * sgn, ux * sgn], out = [-inn[0], -inn[1]];
      for (let k = 0; k < n; k++) {
        const p = [a[0] + (ux * len * k) / n, a[1] + (uz * len * k) / n], q = [a[0] + (ux * len * (k + 1)) / n, a[1] + (uz * len * (k + 1)) / n];
        if (edgeKind((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) !== 'wall') continue;
        wall(keepOut, p, q, out, DECK + 1.1);
        wall(keepOn, p, q, inn, DECK + 1.1, DECK - 1.2);
      }
    }
    // the ramps' sides: the same, the parapet where the ramp is well up off the ground
    for (const r of RAMPS) {
      for (let s = 0; s < r.len - 2; s += 3) {
        const s1 = Math.min(r.len, s + 3), A = along(r, s), B = along(r, s1);
        const f = footAt(r, 0) ?? world.heightAt(A.x, A.z), ya = rampY(r, s, f), yb = rampY(r, s1, f);
        for (const [side, w] of [[-1, r.wl], [1, r.wr]]) {
          const pa = [A.x + A.nx * side * w, A.z + A.nz * side * w], pb = [B.x + B.nx * side * w, B.z + B.nz * side * w];
          const g = Math.min(world.heightAt(...pa), world.heightAt(...pb)), lo = Math.min(ya, yb), out = [A.nx * side, A.nz * side];
          if (lo - g < 0.25) continue;
          wall(keepOut, pa, pb, out, Math.max(ya, yb) + 1.0);
          if (lo - g > 0.9) wall(keepOn, pa, pb, [-out[0], -out[1]], Math.max(ya, yb) + 1.0, lo - 0.5);
        }
      }
    }
    // (the first wall that touches a car is the one it feels: the ones keeping cars out come first, so that a car down
    // at the foot of a low stretch is never pulled in by a parapet)
    world.addLedges(keepOut.concat(keepOn));
  }

  return {
    footAt,
    get ledged() { return ledged; },
    update(car) { if (!ledged && car && Math.hypot(car.x - MID[0], car.z - MID[1]) < 900 && NEED.every((q) => world.ready(...q))) ledges(); },
  };
}
const MID = [-2600, 5230];
export const NEED = [[-2700, 5220], [-2645, 5380], [-2655, 5080], [-2500, 5280], [-2789, 5182]];
