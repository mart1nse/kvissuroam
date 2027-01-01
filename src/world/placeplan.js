// The places a Blender recipe wrote, as a car meets them and as they are drawn: what Helsinki's (src/world/hel/marks.js), Riga's
// (src/world/riga/marks.js) and Hämeenlinna's (src/world/hml/places.js) share. AREAS is the city's remaster.json (what of the map's own houses a place stands instead of: src/world/tln/remasterkit.js),
// PLAN its plan.json, both written by tools/hel/blender/hel.py.
// plan.json, all in the game's metres:
//   slabs [[y, gx, gz(, top)], x, z, x, z ...]   a floor over that outline: y at its first point and how it rises towards x and z; `top`: a slope that comes
//                                                up to that height and goes on level there, its crest rounded over CREST metres to each side
//   walls [x0, z0, x1, z1, top(, low, half)]     stops a car below `top` (and above `low`) that comes from the side a walker from the first point to the second
//                                                has on the right hand (z runs south)
//   boxes [x, z, degrees, hx, hz, top(, low)]    a thing with four sides, a kiosk or a trailer: a car is stopped from all of them, below `top` (and above `low`)
//   posts [x, z, r, top]    free [x, z, degrees, hx, hz] the map's own walls taken from there    drop [base, x0, z0, x1, z1] its roofs
//   clear [x, z, x, z ...]  no tree or bush of the map's in there
//   trees [x, z, height, crown, 16 + kind]  a tree set there, after the clearings (src/trees/kinds.js)
//   ground [kind, x, z, x, z ...]  what the map's own ground is in there, painted and felt (GROUND)
//   bays [x0, z0, x1, z1, y0, y1, h, kg, wide]  one length of a fence, its feet at y0 and y1, h high: a car knocks it out whole (`f` of the city's loose.json, tools/loose/fences.mjs)
//   bare [x0, z0, x1, z1, y]  the map's own wall along there is not drawn up to y (src/world/tartu/bare.js): a front of the recipe stands in its place
import { addBare } from './tartu/bare.js';
import { SURFACE, surfaceArea } from './data.js';
import { takeWalls } from './tln/remasterkit.js';

const CREST = 1.4;
// (as src/world/hel/thunderground.js: the road picture's cover, its tone where it has one, what a wheel feels)
const GROUND = {
  gravel: ['#00f', null, SURFACE.GRAVEL], grass: ['#001400', null, SURFACE.GRASS], tarmac: ['#ff4c00', 'rgb(140,132,44)', SURFACE.PAVED],
  setts: ['#ff4c00', 'rgb(183,132,255)', SURFACE.PAVED], pavers: ['#ff4c00', 'rgb(60,132,255)', SURFACE.PAVED],
};

function box(P) {
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < P.length; i += 2) { x0 = Math.min(x0, P[i]); x1 = Math.max(x1, P[i]); z0 = Math.min(z0, P[i + 1]); z1 = Math.max(z1, P[i + 1]); }
  return { x0, z0, x1, z1 };
}
function inside(P, x, z) {
  let on = false;
  for (let i = 0, n = P.length, j = n - 2; i < n; j = i, i += 2) {
    const zi = P[i + 1], zj = P[j + 1];
    if (zi > z !== zj > z && x < ((P[j] - P[i]) * (z - zi)) / (zj - zi) + P[i]) on = !on;
  }
  return on;
}

function slab([[y0, gx, gz, top], ...xz]) {
  const P = Float64Array.from(xz), px = P[0], pz = P[1], g = Math.sqrt(gx * gx + gz * gz), slope = top !== undefined;
  return { ...box(P), at(x, z) {
    if (!inside(P, x, z)) return -Infinity;
    const y = y0 + gx * (x - px) + gz * (z - pz);
    if (!slope) return y;
    const t = (top - y) / g;                                  // (how far down the slope from its head)
    return t > CREST ? y : t < -CREST ? top : top - (g * (CREST + t) * (CREST + t)) / (4 * CREST);
  } };
}

function ledge([x0, z0, x1, z1, top, low, half = 0.15]) {
  const l = Math.hypot(x1 - x0, z1 - z0), nx = -(z1 - z0) / l, nz = (x1 - x0) / l;
  return { x: (x0 + x1) / 2, z: (z0 + z1) / 2, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: half, top, ...(low === null || low === undefined ? {} : { low }) };
}

// (a length of a fence that stands firm)
function fence(out, [x0, z0, x1, z1, y0, y1, h]) { const top = Math.max(y0, y1) + h; out.push(ledge([x0, z0, x1, z1, top]), ledge([x1, z1, x0, z0, top])); }

// (a thing's four sides: each a wall as thick as the thing, 0.8 m at most, so nobody comes to stand inside it)
function sides(out, [x, z, deg, hx, hz, top, low]) {
  const a = (deg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  for (const [nx, nz, deep, wide] of [[c, s, hx, hz], [-c, -s, hx, hz], [-s, c, hz, hx], [s, -c, hz, hx]]) {
    const t = Math.min(0.8, deep);
    out.push({ x: x + nx * (deep - t), z: z + nz * (deep - t), yaw: Math.atan2(-nx, -nz), hx: wide, hz: t, top, ...(low === undefined ? {} : { low }) });
  }
}

// what a car meets, all at the start: a few hundred figures
// (LOOSE: which of the posts and small boxes a car knocks over instead, tools/loose/plan.mjs; the place itself hands those over once it is built, layAreas)
export function planWorld(AREAS, PLAN, world, LOOSE = {}) {
  takeWalls(AREAS, world.walls);
  const ledges = [], posts = [], free = [], drop = [];
  for (const [name, p] of Object.entries(PLAN)) {
    const give = LOOSE[name]?.e || [], bays = !LOOSE[name]?.f && p.bays, P = new Set(give.flatMap((e) => e.p)), B = new Set(give.flatMap((e) => e.b));
    if (p.bare) addBare(p.bare);
    for (const s of p.slabs || []) world.addSlab(slab(s));
    for (const w of p.walls || []) ledges.push(ledge(w));
    if (bays) for (const b of bays) fence(ledges, b);
    (p.boxes || []).forEach((b, i) => { if (!B.has(i)) sides(ledges, b); });
    (p.posts || []).forEach(([x, z, r, top], i) => { if (!P.has(i)) posts.push([x, z, 1, 0, r, top, r]); });
    for (const [x, z, deg, hx, hz] of p.free || []) free.push({ x, z, yaw: (-deg * Math.PI) / 180, hx, hz });
    for (const [base, x0, z0, x1, z1] of p.drop || []) drop.push({ base, x0, z0, x1, z1 });
    for (const [kind, ...q] of p.ground || []) {
      const [cover, tone, feel] = GROUND[kind], outer = Array.from({ length: q.length / 2 }, (_, i) => [q[2 * i], q[2 * i + 1]]);
      (world.vectors.overPaint ||= []).push({ outer, cover });
      if (tone) (world.vectors.toneOver ||= []).push({ outer, tone });
      surfaceArea(outer, feel);
    }
    if (p.trees) world.addTrees(p.trees);
    for (const c of p.clear || []) { const P = Float64Array.from(c); world.addClearing({ ...box(P), test: (x, z) => inside(P, x, z), bushes: true }); }
  }
  world.addLedges(ledges); world.addPiers(posts);
  if (free.length) world.addFree(free);
  if (drop.length) world.dropRoofs(drop);
}

// a place's things that were to give way, solid after all: its models are of another bake than loose.json
export function standFirm(p, e, world) {
  const ledges = [];
  for (const i of e.b || []) sides(ledges, p.boxes[i]);
  if (e.f) for (const b of p.bays) fence(ledges, b);
  if (ledges.length) world.addLedges(ledges);
  if (e.p?.length) world.addPiers(e.p.map((i) => { const [x, z, r, top] = p.posts[i]; return [x, z, 1, 0, r, top, r]; }));
}
