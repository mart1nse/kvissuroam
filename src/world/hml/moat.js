// The water round Häme Castle (27 Dec 2026; Martin: "around häme castle, there should be water in the trench around it and bridges over it?"). The map's ground
// goes on over the trench as high as its banks (tools/fin/castle-moat.py says why); here it is dug out, for the eye (`groundCuts`: a clean edge along the stone walls, a phone's
// coarser ground too) and for the wheels alike. The water in it is the map's own, the walls and bridges are Blender's (tools/hel/blender/linnanvalli.py).
import MOAT from './moat.json';

const { bed: BED, cut: CUT } = MOAT;
const quads = CUT.map((c) => Float64Array.from(c));
let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
for (const q of quads) for (let i = 0; i < 8; i += 2) { x0 = Math.min(x0, q[i]); x1 = Math.max(x1, q[i]); z0 = Math.min(z0, q[i + 1]); z1 = Math.max(z1, q[i + 1]); }

// which quads reach into a square of 16 m, so a wheel beside the moat asks two or three of them
const SIDE = 16, NX = Math.ceil((x1 - x0) / SIDE), cells = Array.from({ length: NX * Math.ceil((z1 - z0) / SIDE) }, () => []);
for (const q of quads) {
  const i0 = Math.floor((Math.min(q[0], q[2], q[4], q[6]) - x0) / SIDE), i1 = Math.min(NX - 1, Math.floor((Math.max(q[0], q[2], q[4], q[6]) - x0) / SIDE));
  const j0 = Math.floor((Math.min(q[1], q[3], q[5], q[7]) - z0) / SIDE), j1 = Math.min(cells.length / NX - 1, Math.floor((Math.max(q[1], q[3], q[5], q[7]) - z0) / SIDE));
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) cells[j * NX + i].push(q);
}
function within(q, x, z) {
  let left = 0;
  for (let i = 0; i < 8; i += 2) {
    const j = (i + 2) & 7, d = (q[j] - q[i]) * (z - q[i + 1]) - (q[j + 1] - q[i + 1]) * (x - q[i]);
    if (d > 1e-9) left |= 1; else if (d < -1e-9) left |= 2;
  }
  return left !== 3;
}
export function inMoat(x, z) {
  if (x < x0 || x > x1 || z < z0 || z > z1) return false;
  const list = cells[Math.min(cells.length / NX - 1, Math.floor((z - z0) / SIDE)) * NX + Math.min(NX - 1, Math.floor((x - x0) / SIDE))];
  for (let k = 0; k < list.length; k++) if (within(list[k], x, z)) return true;
  return false;
}

export function moatWorld(world) {
  const mine = quads.map((q) => ({ q: [[q[0], q[1]], [q[2], q[3]], [q[4], q[5]], [q[6], q[7]]], y: () => BED })), cuts = world.groundCuts;
  world.groundCuts = (step) => (cuts ? [...cuts(step), ...mine] : mine);
  world.addBump({ x0, x1, z0, z1, noKerb: true, clearOf: () => true, at: (x, z) => (inMoat(x, z) ? BED - world.rawAt(x, z) : 0) });
  for (const d of world.decks) if (d.name && NAMES.has(d.name)) d.own = 1;          // (the bridges are drawn by the recipe, tops and all: decks.js leaves them)
}
const NAMES = new Set(['Linnan rantasilta', 'Linnan pitkä silta', 'Linnan itäsilta', 'Linnan eteläsilta', 'Vankilan kivisilta', 'Vallin kävelysilta', 'Pihan kivisilta']);
