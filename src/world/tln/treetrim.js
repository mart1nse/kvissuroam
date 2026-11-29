// The broad trees by the Pirita-Kose lap at the west end of Kloostrimetsa tee, past the houses and the Raiduri bend
// to the left turn onto Merivälja tee, made slimmer and lifted (Martin, 29 Nov 2026: "quite a few wide trees limiting the visibility of the track and braking
// area. make the widest ones a bit narrower from the bottom part at least and perhaps again move the start of the
// branches higher so that there would be trunks to higher up"). A lime or an oak there whose crown is wide is drawn
// narrower and taller: its crown starts higher up the stem, over a longer bare trunk. Nothing new is drawn: the same
// tree, scaled otherwise (scenery.js keeps its species).
import LAP from '../../race/pirita.json';

const P = LAP.pts, HW = LAP.hw;
const I0 = 2020, I1 = 2210;                  // lap points: from the houses past Raiduri tee to the turn's braking
const NEAR = 14;                             // m from the road's edge
const WIDE = 7;                              // m of crown and more: the wide ones
const SLIM = 0.68, LIFT = 1.4;               // the crown's width and the tree's height, times
const BOX = (() => {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let i = I0; i < I1; i++) { x0 = Math.min(x0, P[i][0]); x1 = Math.max(x1, P[i][0]); z0 = Math.min(z0, P[i][1]); z1 = Math.max(z1, P[i][1]); }
  return [x0 - NEAR - 10, z0 - NEAR - 10, x1 + NEAR + 10, z1 + NEAR + 10];
})();

// species as scenery.js numbers them (0 lime, 2 oak). Returns [height, crown] or null to leave the tree as it is.
export function trimTree(x, z, h, crown, species) {
  if ((species !== 0 && species !== 2) || crown < WIDE) return null;
  if (x < BOX[0] || x > BOX[2] || z < BOX[1] || z > BOX[3]) return null;
  let best = Infinity, bi = -1;
  for (let i = I0; i < I1; i += 2) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < best) { best = d; bi = i; } }
  if (Math.sqrt(best) - HW[bi] > NEAR) return null;
  return [h * LIFT, crown * SLIM];
}
