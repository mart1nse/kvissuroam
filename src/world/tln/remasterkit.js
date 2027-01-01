// What is made in Blender set down over the map's own houses, a file an area: what src/world/tln/remaster.js (Tallinn, Rapla) and src/world/hel/marks.js
// (Helsinki) share. An area is a line its recipe wrote (tools/tln/blender/place.py): the point its models are measured from, the
// map's houses they take the place of (`houses`: hidden whole, or their roof and the walls along `walls` left out), a house newer
// than the map (`blocks`) and the boxes no shop sign of the map's hangs in (`signs`).
// (`sq`: the square that holds a house whose middle stands in the next one)
// - A model whose name ends in `fine` is drawn from near only (FINE m), throws no shadow and is in no mirror; so are small things of the others by
//   their part (WITHIN), but for the shadow.
import * as THREE from 'three';
import { RICH_LOOK, RICH_TOWN } from '../../city.js';
import { jobs } from '../../jobs.js';
import { haze, still } from '../../still.js';
import { cutOut } from '../loosecut.js';
import { addHouseColours } from '../streetkit.js';
import { askBake, bakedMesh, bakedModels, dropBake } from './bake.js';

// m from the car to the area's point (the richer look's haze hides what is past 330 m). Tartu and Tallinn say that they have that look by a name of
// their own (RICH_TOWN), which this had lost: from 24 to 28 Dec 2026 every sight of theirs within 2.2 km was built and held, all thirteen of Tartu's
// from the garage on, 24 of the 98 MB of lists a phone's page had there.
const NEAR = RICH_LOOK || RICH_TOWN ? 700 : 2200, REST = 600;
const WITHIN = { metal: 170, sheet: 320, lamp: 420 }, FINE = 200;
const OFF = 0.5;                                    // m: how near a new wall's line the map's own wall is to be left out
const S = 640, G0 = -800;                           // the map's squares

// a wall's or a roof's triangle of the map's house that the new models stand in place of
const cutter = (lines, roof) => (x, z, top, foot, kind) => {
  if (kind === 1) return roof;
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i], dx = l[2] - l[0], dz = l[3] - l[1], n = dx * dx + dz * dz, t = ((x - l[0]) * dx + (z - l[1]) * dz) / n;
    if (t < -0.01 || t > 1.01) continue;
    const ox = x - l[0] - dx * t, oz = z - l[1] - dz * t;
    if (ox * ox + oz * oz < OFF * OFF) return true;
  }
  return false;
};

// the map's houses under the new ones (after every place has given its own colours)
export function takeWalls(AREAS, walls) {
  if (!walls || !walls.sectors) return;
  for (const A of Object.values(AREAS)) {
    for (const h of A.houses) {
      const [sx, sz] = h.sq ? h.sq.split('_').map(Number) : [Math.floor((h.x - G0) / S), Math.floor((h.z - G0) / S)], key = `${sx}_${sz}`, x0 = G0 + sx * S, z0 = G0 + sz * S;
      const a = (walls.sectors[key] ||= []), extra = ((walls.extra ||= {})[key] ||= {});
      const own = { reach: h.reach || 45, ...(h.hide ? { hide: true } : { cut: cutter(A.walls, !!h.roof) }), ...(h.style === undefined ? null : { style: h.style }), ...(h.carport ? { shelter: true } : null) };      // (carport: a bare roof on posts, which scenery.js knows apart; style: scenery.js's kind of house, where its size said another)
      let n = 0;
      // (every part of that house the map holds under the same number: the front stood before one part and the wall of the
      // other, uncut, showed through its great window: the Art Hall)
      for (let i = 0; i < a.length; i += 4) {
        if (a[i] !== h.base || Math.hypot(a[i + 1] / 10 + x0 - h.x, a[i + 2] / 10 + z0 - h.z) > 30) continue;
        a[i + 3] = (a[i + 3] & 0x1000000) | h.wall;
        extra[i / 4] = { ...extra[i / 4], ...own };
        n++;
      }
      if (!n) addHouseColours(walls, key, x0, z0, [{ base: h.base, x: h.x, z: h.z, wall: h.wall, ...own }]);
    }
  }
}

// (walls with a top of their own, one a side, and a slab over them: a box of addSolids would stand on that slab again)
function block(world, [x, z, a, l, w, low, top]) {
  const c = Math.cos(a), s = Math.sin(a), R = (l + w) / 2;
  world.addLedges([[c, s, l, w], [-c, -s, l, w], [-s, c, w, l], [s, -c, w, l]].map(([nx, nz, deep, wide]) =>
    ({ x: x + nx * (deep / 2 - 0.8), z: z + nz * (deep / 2 - 0.8), yaw: Math.atan2(-nx, -nz), hx: wide / 2, hz: 0.8, low, top: top - 0.3 })));
  world.addSlab({ x0: x - R, x1: x + R, z0: z - R, z1: z + R, at: (px, pz) => (Math.abs((px - x) * c + (pz - z) * s) < l / 2 && Math.abs((pz - z) * c - (px - x) * s) < w / 2 ? top : -Infinity) });
}

// A phone draws the ground from every second of its points (`stride` 2, main.js terrainStride), and over a hollow between them that stands up to 5 cm over the map's
// own sheet, the city's pavements with it (pavetile.js): a square's stones, laid 4 cm over that sheet, went under it in jagged patches (Doma laukums, 27 Dec 2026).
// So what lies within a hand of the ground is lifted by as much as the ground round it stands proud (1.1 m each way, as the stones' triangles are 3 m long), lines and
// lids and the foot of a wall with it, and what stands higher less and less. Only drawn so: the wheels go by the sheet, as everywhere on a phone.
const REACH = [[0, 0], [1.1, 0], [-1.1, 0], [0, 1.1], [0, -1.1]];
function liftLow(world, P, [x, y, z], stride, from, to) {
  for (let i = from; i < to; i += 3) {
    const X = P[i] + x, Z = P[i + 2] + z, dy = P[i + 1] + y - world.rawAt(X, Z);
    if (dy < -0.06 || dy > 0.4) continue;
    let up = 0;
    for (let k = 0; k < 5; k++) { const u = world.drawnOver(X + REACH[k][0], Z + REACH[k][1], stride); if (u > up) up = u; }
    P[i + 1] += dy < 0.2 ? up : up * (0.4 - dy) / 0.2;
  }
}
const STEP = 1500 * 3, AROUND = [[0, 0], [110, 110], [-110, 110], [110, -110], [-110, -110]];      // figures a step; m

// (A phone lets an area's models go again and builds them anew from the file as it comes back, in every city: one of seventy such places held every one
// the car had passed, 100 MB after 26 km through Riga. What a car meets of them is the world's own and stays. Always REST m past where they are built,
// never by a figure of its own: let go at 1.3 km and built within 2.2 km, two of Tartu's were fetched, built and let go again every ten seconds on every
// phone, in the garage too, from 26 to 28 Dec 2026.
// near(): a phone short of memory says how far from the car they are worth anything to it, by its own haze; their file is asked for only 250 m before
// that, as it lies there unpacked till then. loose, firm: the city's loose.json, and what makes such a thing solid after all; bays(place): the lengths of its fences, `f` there. keep(car): nothing is let go meanwhile, a lap, or each lap would build it again)
export function layAreas(AREAS, scene, world, { shadows = true, phone = !shadows, near = null, keep = null, dir = '', stride = 1, loose = null, firm = null, bays = null, before = null } = {}) {
  const bare = [];                                  // (no shop sign of the map's own where a model has its house's: x0, z0, x1, z1)
  for (const A of Object.values(AREAS)) { for (const b of A.blocks || []) block(world, b); bare.push(...(A.signs || [])); }
  if (bare.length) { const prev = world.signSkip; world.signSkip = (x, z) => bare.some((b) => x > b[0] && x < b[2] && z > b[1] && z < b[3]) || (prev ? prev(x, z) : false); }
  const group = still(new THREE.Group());
  scene.add(group);
  const areas = Object.entries(AREAS).map(([name, A]) => ({ name, at: A.at, asked: false, built: false, done: false, own: [], since: 0 }));

  function* build(A) {
    const t0 = performance.now();
    if (before && before[A.name]) yield* before[A.name](phone);                  // (a place whose shapes wear a paint of its own: its picture first)
    const M = yield* bakedModels(dir + A.name);
    if (!M) return;
    const [x, y, z] = A.at, give = world.giveWay && loose?.[A.name], cut = give ? new Map() : null;
    for (const [model, parts] of Object.entries(M)) {
      const fine = model.endsWith('fine') ? FINE * (phone ? 0.45 : 1) : 0;
      for (const { part, geo } of parts) {
        if (stride > 1) { const P = geo.attributes.position.array; for (let i = 0; i < P.length; i += STEP) { liftLow(world, P, A.at, stride, i, Math.min(P.length, i + STEP)); if (jobs.late()) yield; } }
        const within = fine || WITHIN[part] || 0, own = give && give.m[`${model} ${part}`];
        if (own) { if (own[0] === geo.attributes.position.count && own[1] * 3 === geo.index.count) geo.setIndex(new THREE.BufferAttribute(geo.index.array.slice(), 1)); else cut.old = true; }      // (a list of its own: the file's is there for the next time)
        const m = bakedMesh(part, geo, { x, y, z, shadows: shadows && !fine && part !== 'sheet', within, name: `${A.name} ${model}`, cut: !!own });
        if (own) cut.set(`${model} ${part}`, m);
        if (within) haze.inAside(m, false);
        group.add(m); A.own.push(m);
        yield;
      }
    }
    if (give) {
      if (cut.old || cut.size < Object.keys(give.m).length) { console.warn(`${A.name}: baked anew since tools/loose/plan.mjs, its posts stand firm`); if (!A.firm) { A.firm = true; if (give.f) firm(A.name, give); for (const e of give.e || []) firm(A.name, e); } } else world.giveWay(`place ${A.name}`, [...(give.e || []).map((e, i) => given(A, e, i, cut)), ...(give.f || []).map((t, i) => length(bays(A.name)[i], t, `f:${A.name}_${i}`, cut, Object.keys(give.m)))]);
    }
    A.done = true; A.ms = Math.round(performance.now() - t0);
  }

  // (a post, a lamp, a box as src/world/props.js wants it: tools/loose/plan.mjs says what is of it)
  function given(A, { at: [a, b, c], box: q, kg, r, t }, i, cut) {
    const x = A.at[0] + a, y = A.at[1] + b, z = A.at[2] + c, w = Math.max(q[3] - q[0], q[5] - q[2]), h = q[4] - b;
    return { id: `p:${A.name}_${i}`, x, y, z, up: true, mass: kg, reach: Math.max(0.08, r[0][2]), span: r.length > 1 ? r : undefined, stands: [Math.max(0.1, r[0][2]), h], long: h > 3 && h > 3 * w ? h : 0,
      ...cutOut(Object.entries(t).map(([k, l]) => [cut.get(k), l.map((n) => n * 3)]), x, y, z, [q[0] - a, q[1] - b, q[2] - c, q[3] - a, q[4] - b, q[5] - c]) };
  }

  // (a length of a fence, `bays` of plan.json; t: for each of the place's pieces in turn its triangles there, as runs)
  function length([x0, z0, x1, z1, y0, y1, h, kg, wide], t, id, cut, pieces) {
    const L = Math.hypot(x1 - x0, z1 - z0), c = (x1 - x0) / L, s = (z1 - z0) / L, x = (x0 + x1) / 2, z = (z0 + z1) / 2, y = Math.min(y0, y1), n = Math.ceil(L / 0.9), e = 0.06;
    const hx = Math.abs(x1 - x0) / 2 + e, hz = Math.abs(z1 - z0) / 2 + e, H = Math.max(y0, y1) - y + h, a = (y0 - y), b = (y1 - y);
    return { id, x, y, z, cs: c, sn: -s, mass: kg, reach: 0.12, lies: true, span: Array.from({ length: n + 1 }, (_, i) => [(i / n - 0.5) * L, 0, 0.1]),
      feel: [[-L / 2, a, -e], [-L / 2, a, e], [L / 2, b, -e], [L / 2, b, e], [-L / 2, a + h, -e], [-L / 2, a + h, e], [L / 2, b + h, -e], [L / 2, b + h, e], [0, (a + b) / 2, 0], [0, (a + b + h) / 2, 0], [0, (a + b) / 2 + h, 0]],
      ...cutOut(pieces.flatMap((k, i) => (t[i] ? [[cut.get(k), t[i].map((v) => v * 3)]] : [])), x, y, z, [-hx, 0, -hz, hx, H, hz]) };
  }

  function* leave(A) {
    if (loose?.[A.name]) world.giveWay?.(`place ${A.name}`);
    while (A.own.length) { const m = A.own.pop(); group.remove(m); m.geometry.dispose(); if (jobs.late()) yield; }
    A.built = A.asked = false; A.since = 0;
  }

  return {
    info: () => areas.map((A) => ({ name: A.name, built: A.built, done: A.done, ms: A.ms })),
    update(car) {
      if (!car) return;
      const far = near ? Math.min(NEAR, near()) : NEAR, ask = far + (near ? 250 : 600), rest = far + REST;
      for (let i = 0; i < areas.length; i++) {
        const A = areas[i];
        if (A.built && !(phone && A.done)) continue;
        const d = Math.hypot(car.x - A.at[0], car.z - A.at[2]);
        if (A.built) {
          if (d < rest || (keep && keep(car))) { A.since = 0; continue; }
          A.since ||= performance.now();
          if (performance.now() - A.since < 8000) continue;
          A.done = false;
          jobs.add(function* () { yield* leave(A); }, `remaster ${A.name} rests`);
          return;
        }
        if (d > ask) { if (A.asked && d > ask + 300) A.asked = !dropBake(dir + A.name); continue; }
        if (!A.asked) { A.asked = true; askBake(dir + A.name); }
        if (d > far) continue;
        A.built = true;
        // (not before the ground under it is in, where it is read)
        jobs.add(function* () { yield* build(A); }, `remaster ${A.name}`, stride > 1 ? () => AROUND.every(([x, z]) => world.ready(A.at[0] + x, A.at[2] + z)) : null);
        return;
      }
    },
  };
}
