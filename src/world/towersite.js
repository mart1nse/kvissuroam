// A tower one is lifted up in a car, drives round the top of and jumps off: where each thing of it stands. Tallinn's TV tower (src/world/tln/teletornlift.js) and the
// Olympic Stadium's in Helsinki (src/world/hel/stadiontower.js) are one each; the lift is src/world/towerlift.js, the jump src/world/towerjump.js. Plain sums with
// nothing imported: the recipe of the stadium's deck asks it too (tools/hel/blender/stadiontower.py).
//
// towerSite({ at, floor | topY, out, ang, r, hl, hw, jumpAng, jumpHw, boardEnd, kick, lip, target, ... }):
//   at [x, z] the tower's middle; floor: the terrace's floor over the tower's foot, or topY its height on the map; inner, out: the terrace from and to (m from the middle);
//   ang the way to the lift, jumpAng to the jump's board (x = cos, z = sin); r the lift's middle from the tower's; hl, hw the platform's half length and width;
//   the words and the browser's keys are the place's own
export function towerSite(o) {
  const S = { hl: 4, hw: 3, flare: 1.6, flareL: 4.5, boardEnd: o.out + 9.1, kick: 6, lip: 0.42, ...o };
  const [TX, TZ] = S.at, { out: OUT, ang: ANG, jumpAng: JA, hw: HW, jumpHw: JW, flare: FLARE, flareL: FLARE_L } = S;
  S.u = [Math.cos(ANG), Math.sin(ANG)]; S.v = [-S.u[1], S.u[0]];                // out from the tower, and across the lift
  S.j = [Math.cos(JA), Math.sin(JA)]; S.k = [-S.j[1], S.j[0]];                    // out along the board, and across it
  S.lift = [TX + S.u[0] * S.r, TZ + S.u[1] * S.r];
  S.gap = { at: Math.atan2(S.u[0], S.u[1]), half: Math.asin((HW + 0.35) / OUT) };   // (three's cylinder angle: x = sin, z = cos)
  S.jumpD0 = OUT - 1.2;
  // the bridge's and the board's sides (walls, glass) from this far out: the terrace's outer line passes inside
  S.side0 = OUT + 1.7;
  // (on the board: the terrace's slab leaves it out, the board is a vehicle top of its own)
  S.onBoard = (x, z) => { const dx = x - TX, dz = z - TZ; return dx * S.j[0] + dz * S.j[1] > S.jumpD0 + 0.4 && Math.abs(-dx * S.j[1] + dz * S.j[0]) < JW + 0.3; };
  // (the bridge's top past the terrace's edge: no floor of the terrace's there, as on the board, or a car on it is not up
  // over the podium's wall in the map's field and stops at it)
  S.onBridge = (x, z) => { const dx = x - TX, dz = z - TZ; return dx * S.u[0] + dz * S.u[1] > 0 && Math.abs(-dx * S.u[1] + dz * S.u[0]) < HW + 0.3; };
  const GAPS = [[ANG, HW], [JA, JW]];
  S.byGap = (x, z) => {
    const dx = x - TX, dz = z - TZ;
    return GAPS.some(([a, w]) => dx * Math.cos(a) + dz * Math.sin(a) > 0 && Math.abs(-dx * Math.sin(a) + dz * Math.cos(a)) < w + FLARE_L + 0.5);
  };
  // The rail as it runs (1 Dec 2026): round the terrace between the gaps, and at each gap flaring out over its last
  // FLARE_L m to FLARE m past the rail's line, with the terrace's floor out to it (byGap). A car on the outer line hangs
  // out past the rail's line by its corners and drifts on out across a gap at speed; the rail ending square at the gap
  // stopped it dead (45 km/h at the bridge's and the board's sides), now its corner meets a flare's slant and glances
  // off. railPieces(r): from each gap to the next, the rail's inner face as points [dx, dz] round the tower's middle,
  // going round with the angle; the physics' boxes (towerlift.js) and the drawn rail (teletornfront.js) follow them.
  S.railPieces = (r = OUT) => {
    const at = (t, rr) => [Math.cos(t) * rr, Math.sin(t) * rr];
    const side = (a, s, lat, rr) => at(a + s * Math.asin(lat / rr), rr);
    const G = GAPS.map(([a, w]) => [((a % (Math.PI * 2)) + Math.PI * 2) % (Math.PI * 2), w]).sort((p, q) => p[0] - q[0]);
    return G.map(([a, w], i) => {
      const [b, wb] = G[(i + 1) % G.length];
      const t0 = a + Math.asin((w + FLARE_L) / r);
      let t1 = b - Math.asin((wb + FLARE_L) / r);
      while (t1 <= t0) t1 += Math.PI * 2;
      // (each end goes on half a metre out along the bridge's or the board's side: the flare's end is then no end, a
      // car crossing the gap wide meets its slant, not a square end that stops it)
      // (the flare a smooth curve into the rail's line, in short pieces as the ring's: a sharp bend's corner stood out into
      // the outer line and stopped a car at 35 km/h)
      const flare = (g, wg, sg) => Array.from({ length: 7 }, (_, k) => { const u = k / 6; return side(g, sg, wg + 0.45 + u * (FLARE_L - 0.45), r + FLARE * (1 - u) ** 2); });
      const n = Math.max(1, Math.ceil((t1 - t0) / (Math.PI / 24))), P = [side(a, 1, w + 0.45, r + FLARE + 0.5), ...flare(a, w, 1)];
      for (let k = 1; k < n; k++) P.push(at(t0 + ((t1 - t0) * k) / n, r));
      P.push(...flare(b, wb, -1).reverse(), side(b, -1, wb + 0.45, r + FLARE + 0.5));
      return P;
    });
  };
  // the board: flat from the terrace's edge, then its kicker of `kick` m to its end, `lip` the slope there
  S.kickH = (S.lip * S.kick) / 2;
  S.kickAt = (s) => (s <= S.boardEnd - S.kick ? 0 : s >= S.boardEnd ? S.kickH : (S.lip / (2 * S.kick)) * (s - (S.boardEnd - S.kick)) ** 2);
  return S;
}
