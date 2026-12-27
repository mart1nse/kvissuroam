// Landmarks of the Toomemägi lap as Blender made them (tools/tartu/blender/landmarks.py and its neighbours, from street photographs and the
// map's own walls; Martin, 22 Dec 2026: "review all the elements that have been created by hand earlier, and use blender to
// convert these ... start with the toomemägi lap"). A page with TOOME_PREVIEW alone (?city=tartu&fin=1).
// The drawing alone: each stands before the map's own walls, which the car meets as it did, and its walls are noted
// (noteWall) so that no recipe's window, gutter or cornice is set on them; an office house whose windows stand deep in it has
// its map walls left out of the drawing altogether (bare.js). A file each, fetched as the car comes near:
// one piece a kind of surface (concrete with the grain every place shares, glass that mirrors the street, what shines of
// its own), of kinds the page has anyway. Rapla's (src/world/rpl/marks.js) and Rõngu's (rongu/marks.js) are set down by the same lines.
import * as THREE from 'three';
import { loadUnits, spent, tinted } from '../blenderkit.js';
import { cardOnly } from '../cardonly.js';
import { grainy, metreUV } from '../grain.js';
import { hasRooms, landGlass, placeRooms, roomSteps } from '../landrooms.js';
import { bakeMat } from '../tln/bake.js';
import { slim } from '../slim.js';
import { noteWall } from '../houseskin.js';
import { leafyPlants, wallOf } from '../streetkit.js';
import { still, oneGo } from '../../still.js';
import { jobs } from '../../jobs.js';
import { BARE, came } from './bare.js';

// a, b: the front's ends on the map, a to the left as seen from the street; y: the height its y 0 stands at.
// walls: what of the map's walls it covers, metres along from a, metres out from the front's line
const at = (s) => [1485.0 + 0.77051 * s, 3237.5 - 0.63743 * s];         // (kontserdimaja.js's frame, s metres along)
export const PLACES = [
  {
    // Küüni 7, the Kesklinna centre by the start line
    file: 'kuuni7', a: [1605.9, 3063.35], b: [1571.35, 3026.35], y: 4.65, near: 560,
    walls: [[0, 50.62, 0], [0, 6.6, -0.5], [13.05, 37.1, -3.2]], ends: [[13.05, -3.2, 0, 1], [37.1, -3.2, 0, -1]],
    signs: [[1579.92, 3040.07]],                 // (the map's Biomarket post, which stood in the house and out of its terrace)
  },
  // the Vanemuine concert house: what a car drives on and meets there is src/world/kontserdimaja.js's, y 0 its terrace
  { file: 'kontserdimaja', a: at(41), b: at(0), y: 20, near: 480 },
  // St Mary's church, whose tower is seen from far down Pepleri and over the roofs (pepleri.js's frame, 11 m to each side of its door)
  { file: 'maarja', a: [1105.41, 3259.058], b: [1086.29, 3269.942], y: 31.15, near: 700 },
  // the office houses at the junction where a lap starts, Playtech and SEB with the white house beside it: their steps, podium
  // and poster stand are src/race/playtech.js's
  { file: 'playtech', a: [1590.75, 3127.25], b: [1613.55, 3104.05], y: 9.0, near: 560 },
  { file: 'seb', a: [1547.35, 3168.25], b: [1572.65, 3147.95], y: 9.3, near: 560 },
  // the stone wall up Vanemuise beside SEB (vanemuise.py), on the map's own line from end to end, whose plain block is left out of the
  // drawing (vaneWallHide); each stretch has its stones round near the car and flat past that
  { file: 'vanemuise', a: [1452.7, 3246.9], b: [1547.4, 3168.3], y: 16, near: 560, fine: 55,
    // what grows behind it and hangs over its cap from 21 to 62 m up the street: [along from a, up, out, width, height, turn, green]
    bushes: Array.from({ length: 30 }, (_, i) => {
      const f = (k) => Math.abs(Math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1, s = 21 + 1.4 * i + 0.8 * f(1);
      return [123.07 - s, 0.5 + (s - 20) * 0.071 + 0.2 * f(2), -0.35 - 1.1 * f(3), 1.7 + 1.0 * f(4), 1.0 + 0.8 * f(5), 6.28 * f(6), 0.66 + 0.24 * f(7)];
    }) },
  // the Catholic church on Veski and the villa beside it, measured from the 2024 laser flight (katoliku.py, veski5.py); the
  // churchyard's wall and gate and all that a car meets there are src/world/katoliku2.js's
  { file: 'katoliku', a: [669.742, 2611.647], b: [691.03, 2617.202], y: 29.0, near: 700 },
  { file: 'veski5', a: [645.546, 2639.749], b: [658.698, 2624.682], y: 30.0, near: 480 },
  // the white house of the 1930s where the lap turns off Veski (kuperjanovi5.py; the one built by hand is src/world/kuperjanovi.js's)
  { file: 'kuperjanovi5', a: [899.7, 3280.15], b: [871.45, 3286.2], y: 31.4, near: 480 },
  // Tüümian on Lai, the DUO lofts (tyymian.py), and what stands out from the pink house beside it (lai34.py; its walls are src/world/laifronts.js's)
  { file: 'tyymian', a: [1284.4, 2468.8], b: [1248.5, 2483.3], y: 3.6, near: 480 },
  { file: 'lai34', a: [1312.7, 2456.45], b: [1294.32, 2463.31], y: 3.3, near: 320 },
  // Elva 35b with its fence and garden (tools/tartu/blender/elva), clear panes and lit rooms behind them; its plants and what a car meets are src/world/elva35b.js's
  { file: 'elva35b', a: [209, 4745], b: [249, 4745], y: 38.7, near: 420 },
  // the houses and gardens round the runners in Äksi (tools/heroes/blender/aksi, measured on the slanted air photographs of 2024), in the map's own
  // axes about a middle; what a car meets of the gardens is src/world/angerja.js's
  ...[['aksikoll', -1762, -13280, 23], ['aksipruun', -1757, -13238, 24], ['aksilaane', -1800, -13225, 24], ['aksipohi', -1808, -13291, 23], ['aksiaed', -1739, -13238, 24]]
    .map(([file, x, z, y]) => ({ file, a: [x - 20, z], b: [x + 20, z], y, near: 420 })),
];

export const vaneWallHide = (a) => Math.abs(a[0] - 1452.7) < 0.5 && Math.abs(a[1] - 3246.9) < 0.5;       // (createWalls' `hide`)

const GRAIN = { wall: 'concrete', render: 'render', stone: 'stone', mortar: 'stone', brick: 'brick', lime: 'brick', wood: 'wood', trim: 'concrete' }, WIDE = { lime: 2.6 };       // (lime: coursed limestone, the brick's picture at two and a half times its size)
const FINE = 70;                                         // (trim: glazing bars, a roof's waves and folds, gutters, handles: drawn from this near alone, in no shadow)

export function createLandmarks(scene, world, { shadows = true, places = PLACES, dir = 'tartu' } = {}) {
  const skip = world.signSkip;
  world.signSkip = (x, z) => places.some((p) => p.signs?.some(([a, b]) => Math.abs(a - x) < 1.5 && Math.abs(b - z) < 1.5)) || !!skip?.(x, z);
  const list = places.map((p) => {
    const L = Math.hypot(p.b[0] - p.a[0], p.b[1] - p.a[1]), ux = (p.b[0] - p.a[0]) / L, uz = (p.b[1] - p.a[1]) / L, nx = -uz, nz = ux;       // (n: out to the street)
    const at = (s, d) => [p.a[0] + ux * s + nx * d, p.a[1] + uz * s + nz * d];
    for (const [s0, s1, d] of p.walls || []) noteWall({ ...wallOf(at(s0, d), at(s1, d), 0), glassy: true });
    for (const [s, d0, d1, way] of p.ends || []) noteWall({ ...wallOf(way > 0 ? at(s, d1) : at(s, d0), way > 0 ? at(s, d0) : at(s, d1), 0), glassy: true });
    for (const [x0, z0, x1, z1, y] of BARE[p.file] || []) noteWall({ ...wallOf([x0, z0], [x1, z1], y), glassy: true });
    const [x, z] = at(L / 2, 0);
    return { ...p, at, x, z, yaw: Math.atan2(nx, nz), built: false };
  });

  function* build(p) {
    let file;
    const url = `/data/${p.dir || dir}/bake/lm-${p.file}.bin`;
    loadUnits(url).then((f) => { file = f; });
    while (file === undefined) yield 'wait';
    if (!file) { came[p.file] = false; return; }
    const group = still(new THREE.Group()), rooms = hasRooms('glass', p.file);      // (what is behind its windows: src/world/landrooms.js)
    for (const [name, make] of [
      ['wall', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete')],
      ['render', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'render')],
      ['stone', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'stone')],
      ['mortar', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'stone')],
      ['brick', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'brick')],
      ['lime', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'brick')],
      ['glass', () => rooms ? landGlass() : Object.assign(new THREE.MeshLambertMaterial({ vertexColors: true }), { userData: { glassWin: true } })],
      ['lit', () => new THREE.MeshBasicMaterial({ vertexColors: true })],
      ['wood', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'wood')],
      ['trim', () => grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete')],
      ['clear', () => { const m = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.5, side: THREE.DoubleSide }); oneGo(m); return m; }],       // (a railing's tinted panes)
      ['things', () => new THREE.MeshBasicMaterial({ vertexColors: true })],       // (what stands in a lit room, its light worked out in the corners: seen from near alone)
      ['pane', () => bakeMat('clear')],                                             // (clear glass before such a room, the street mirrored in it)
    ]) {
      if (p.fine && name === 'stone') { yield* nearAndFar(p, file, group, make()); continue; }
      const parts = [];
      let level = 0;                                     // (corners of what lies level; the upright boards come after them)
      for (const piece of name === 'wood' ? ['wood', 'board'] : [name]) for (const unit in file.head.units) {
        if (file.head.units[unit].pieces[piece]) { const g = tinted(file, unit, { [piece]: 0xffffff }); parts.push(g); if (piece === name) level += g.attributes.position.count; }
        if (jobs.late()) yield;
      }
      if (!parts.length) continue;
      yield;
      const g = joined(parts);
      if (jobs.late()) yield;
      if (GRAIN[name]) metreUV(g, GRAIN[name], WIDE[name]);
      if (name === 'wood') turned(g.attributes.uv.array, level);
      if (jobs.late()) yield;
      slim(g);
      if (rooms && name === 'glass') { yield* roomSteps(g, p.file); placeRooms(g, p.x, p.y, p.z, p.yaw); }
      const m = new THREE.Mesh(g, make());
      m.castShadow = shadows && !!GRAIN[name] && name !== 'trim'; m.receiveShadow = shadows && !['lit', 'things', 'clear', 'pane'].includes(name);
      m.userData.within = name === 'trim' || name === 'things' ? p.fine || FINE : p.near;
      cardOnly(g);
      group.add(m);
      yield;
    }
    group.position.set(p.x, p.y, p.z); group.rotation.y = p.yaw;
    group.name = `landmark ${p.file}`;
    scene.add(group);
    if (p.bushes) {
      const green = still(new THREE.Group()), plants = leafyPlants(green, shadows);
      for (const [s, y, d, w, h, turn, g] of p.bushes) { const [x, z] = p.at(s, d); plants.bush(x, p.y + y, z, w, h, turn, [g * 0.9, g, g * 0.86]); }
      const im = plants.finish();
      if (im) { im.userData.within = 260; scene.add(green); }
    }
    p.group = group; came[p.file] = true;
    spent(url);
  }

  // a mesh a unit: `stone` as near as p.fine metres (a phone 0.6 of it), `far` past that, which throws the shadow of both (`casts`, src/still.js)
  function* nearAndFar(p, file, group, mat) {
    const near = p.fine * (shadows ? 1 : 0.6);
    for (const unit in file.head.units) {
      const pair = ['stone', 'far'].map((piece) => { const g = tinted(file, unit, { [piece]: 0xffffff }); metreUV(g, 'stone'); slim(g); return g; });
      pair[0].computeBoundingSphere(); pair[1].boundingSphere = pair[0].boundingSphere.clone();
      pair.forEach((g, far) => {
        const m = new THREE.Mesh(g, mat);
        m.receiveShadow = shadows; m.castShadow = shadows && !!far;
        if (far) { m.userData.beyond = near; m.userData.casts = true; } else m.userData.within = near;
        cardOnly(g); group.add(m);
      });
      yield;
    }
  }

  return {
    update(c) {
      for (const p of list) if (!p.built && Math.abs(c.x - p.x) < p.near && Math.abs(c.z - p.z) < p.near) { p.built = true; jobs.add(function* () { yield* build(p); }, `landmark ${p.file}`); }
    },
    info: () => list.map((p) => ({ file: p.file, built: !!p.group })),
  };
}

// some indexed geometries as one
// upright boards: the grain runs up them
export function turned(uv, from) { for (let i = from * 2; i < uv.length; i += 2) { const u = uv[i]; uv[i] = uv[i + 1]; uv[i + 1] = u; } }

export function joined(gs) {
  const n = gs.reduce((s, g) => s + g.attributes.position.count, 0), out = new THREE.BufferGeometry();
  for (const name of ['position', 'normal', 'color']) {
    const a = new Float32Array(n * 3);
    let o = 0;
    for (const g of gs) { a.set(g.attributes[name].array, o); o += g.attributes[name].array.length; }
    out.setAttribute(name, new THREE.BufferAttribute(a, 3));
  }
  const idx = new (n < 65536 ? Uint16Array : Uint32Array)(gs.reduce((s, g) => s + g.index.count, 0));
  let v = 0, t = 0;
  for (const g of gs) { const q = g.index.array; for (let i = 0; i < q.length; i++) idx[t + i] = q[i] + v; v += g.attributes.position.count; t += q.length; }
  out.setIndex(new THREE.BufferAttribute(idx, 1));
  return out;
}
