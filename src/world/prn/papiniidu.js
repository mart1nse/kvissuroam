// Papiniidu sild, the Via Baltica over the Pärnu river (Martin, 8 Dec 2026: "the papiniidu sild and its underpasses
// need some work. again smoothness of coming onto and off the bridge. then it appears that there is a bit of the river
// painted on top of the bridge. also the underpass is blocked by a walking path which should be reoriented 90 degrees"),
// from his Street View shots of Sept 2025, his air photos and the Land Board's orthophoto (measured, never pasted):
//   - the deck at the photo's width: the map's was 47.5 m wide, so 9 to 11 m of river photo lay on each side of its top;
//     now 28.5 m (the west pavement, four lanes, the east service path) and 2 m west, onto the photo's bridge;
//   - the east service path painted as the concrete it is, not as gravel (the tan strip down the bridge's east side);
//   - the footpath ramp: the map had it as a slab along the bridge, climbing from the north bank right through the
//     Tammiste tee underpass. It runs west along Tammiste tee's south side, from the ground by the river path up to the
//     bridge's west pavement (the air photo's ramp and its shadow, 2.6 m wide on round columns), and the bridge's railing
//     opens where it joins.
// Both ends of the bridge were graded in the map data so the road meets the deck without a step (tools/prn/papiniidu-sild.py).
// Nothing is built here: the deck's top, railings, lamps and piers are drawn by src/world/decks.js as for any bridge.

const HW = 14.25, SHIFT = 2.0;                 // half width, and how far west of the map's middle the photo's bridge lies
const RAMP = { top: [6204.3, 2728.6], foot: [6106.6, 2705.5], hw: 1.3, ease: 9 };
const GROUND = [5.15, 4.85, 4.68, 4.49, 4.26];   // the ground along the ramp from its foot to the bridge (the map's, every quarter)
const groundAt = (u) => { const f = Math.min(3.999, u * 4), i = Math.floor(f); return GROUND[i] + (GROUND[i + 1] - GROUND[i]) * (f - i); };
const JOIN = [2722, 2735];                      // where on the bridge's west edge the ramp comes in (z)

const bridge = (decks) => decks.find((d) => d.name === 'Tallinna-Pärnu-Ikla tee' && d.pts.length > 100 && Math.hypot(d.pts[0][0] - 6223.25, d.pts[0][1] - 2701) < 3);
const oldRamp = (decks) => decks.find((d) => d.kind === 1 && d.pts.length > 10 && Math.hypot(d.pts[0][0] - 6201.77, d.pts[0][1] - 2743.42) < 3);

// The deck's top height along its middle at z (after the move), for the ramp's top.
function deckY(d, z) {
  const P = d.pts;
  for (let i = 0; i < P.length - 1; i++) {
    if (z >= P[i][1] && z <= P[i + 1][1]) return P[i][2] + ((P[i + 1][2] - P[i][2]) * (z - P[i][1])) / (P[i + 1][1] - P[i][1]);
  }
  return P[0][2];
}

// Before the map's squares load (main.js, the Pärnu branch).
export function papiniiduDeck(decks) {
  const d = bridge(decks);
  if (!d) return null;
  const P = d.pts, a = P[0], b = P[P.length - 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / L, nz = (b[0] - a[0]) / L;
  d.pts = P.map((q) => [q[0] + nx * SHIFT, q[1] + nz * SHIFT, ...q.slice(2)]);
  d.hw = HW;
  if (d.ws) d.ws = d.ws.map(() => HW);
  // the railing along the west edge opens where the ramp comes in (bit 1 the left, west, edge; 2 the east)
  const r0 = d.rail ? d.rail[0] : 0, r1 = d.rail ? d.rail[1] : d.pts.length - 1;
  d.rs = d.pts.map((q, i) => (i < r0 || i > r1 ? 0 : q[1] > JOIN[0] && q[1] < JOIN[1] ? 2 : 3));
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const q of d.pts) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); z0 = Math.min(z0, q[1]); z1 = Math.max(z1, q[1]); }
  d.x0 = x0 - HW - 2; d.x1 = x1 + HW + 2; d.z0 = z0 - HW - 2; d.z1 = z1 + HW + 2;
  delete d.len;                                  // (measured again, at the new width: piers, lamps)

  // the ramp: from the ground at its foot up to the deck, a steady grade eased in at both ends
  const r = oldRamp(decks);
  if (r) {
    const [tx, tz] = RAMP.top, [fx, fz] = RAMP.foot, len = Math.hypot(tx - fx, tz - fz), n = Math.round(len / 3);
    const yTop = deckY(d, tz), yFoot = GROUND[0], E = RAMP.ease;
    // slope shape: 0 at the ends, rising over E metres to a flat middle; its integral scaled to the rise
    const shape = (s) => Math.min(1, s / E, (len - s) / E);
    const cum = [0];
    for (let k = 1; k <= n; k++) { const s0 = ((k - 1) / n) * len, s1 = (k / n) * len; cum.push(cum[k - 1] + (shape(s0) + shape(s1)) / 2 * (s1 - s0)); }
    const pts = [], pr = [];
    for (let k = 0; k <= n; k++) {
      const u = k / n, x = fx + (tx - fx) * u, z = fz + (tz - fz) * u, y = +(yFoot + (yTop - yFoot) * (cum[k] / cum[n])).toFixed(2);
      pts.push([+x.toFixed(2), +z.toFixed(2), y, y]);
      if (k > 0 && k < n - 1 && k % 4 === 0 && y - groundAt(u) > 2.2) pr.push([x, z]);
    }
    r.pts = pts; r.hw = RAMP.hw; r.ws = null; r.pr = pr;
    // railings where it stands clear of the ground, none on the last metres into the bridge
    r.rs = pts.map((q, k) => (k < n - 1 && q[2] - groundAt(k / n) > 0.5 ? 3 : 0));
    r.x0 = Math.min(fx, tx) - 4; r.x1 = Math.max(fx, tx) + 4; r.z0 = Math.min(fz, tz) - 4; r.z1 = Math.max(fz, tz) + 4;
    delete r.len;
  }
  return d;
}

// The east service path along the bridge is concrete (the map had it as a gravel track: a tan strip on the deck).
const PAVED = [[[6183.5, 2975.5], [6226.2, 2737.4]], [[6226.2, 2737.4], [6229.5, 2718.8]]];
export function papiniiduVectors(vectors) {
  for (const r of vectors.roads) {
    if (r.s !== 2 || r.pts.length !== 2) continue;
    const [a, b] = r.pts;
    if (PAVED.some(([p, q]) => Math.hypot(a[0] - p[0], a[1] - p[1]) < 1 && Math.hypot(b[0] - q[0], b[1] - q[1]) < 1)) delete r.s;
  }
}
