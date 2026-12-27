// How the streets of the new cities are worn (Martin, 26 Dec 2026: "regular roads in new cities and countries - is ther epossibility to add variance a bit there
// too. like soome heavy used street lanes have more of a double track look, also a bit perhaps worn into lower", then of eight more ideas "do all except 4, with maybe
// more focus on 3, 5 and 7 (7 with even blender if possible? ...) also for riga whichs is wet you can use 4"). Helsinki, Hämeenlinna and Riga; `?roadwear=0` without.
// Tartu, Tallinn, Pärnu and Rapla have its broken edges alone, and what lies loose there (he, the same afternoon: "The coarse tarmac edges are amazing. I think is Def one
// thing for other worlds too"; with ?fin=1, EE_MORE): nothing of it is felt by a wheel, none within 60 m of a timed lap (`EDGES`).
// How much drives in which lane, where it stops, where a street has cracked, been dug up or has no kerb is worked out beforehand (tools/bake/roadwear.py), a
// file a map square. For each tile of 160 m near the car two pieces are made of it (src/world/wear/shape.js, in the shape worker; src/world/wear/look.js how they
// are drawn): what multiplies the road (tracks, stopping zones, oil, strips) and what lies on it (sealed cracks, broken edges). And the tracks, the ripples
// and the strips are what the wheels meet: `world.addBump`. Nothing of it on a bridge, on stone, on gravel or by a timed lap.
import * as THREE from 'three';
import { parts } from '../cities/parts.js';
import { CITY, DATA, EE_MORE, HEL, HML, RIGA } from '../city.js';
import { jobs } from '../jobs.js';
import { createLitter } from '../race/litter.js';
import { haze, still } from '../still.js';
import { cardOnly } from './cardonly.js';
import { askShape, waitedOut } from './shapework.js';
import { DAMP, gravelPile } from './terrain.js';
import { THIN } from './thinfade.js';
import { CELL, G, G0, S, TILE, feelAt, tilesOf, wholeWear } from './wear/shape.js';
import { WEAR, markMaterial, markPictures, trackMaterial, waterMaterial } from './wear/look.js';
import { wornLines } from './wear/paint.js';

const EDGES = !(HEL || HML || RIGA);                              // (a city with the broken edges alone)
export const ROAD_WEAR = (!EDGES || EE_MORE) && !(typeof location !== 'undefined' && /[?&]roadwear=0/.test(location.search));
/** The sliders' figures (src/tune.js: ROAD WEAR, WORN PAINT, WATER IN THE TRACKS): what is asked of one it has not is undefined. */
export const roadWorn = {
  of: { rwear: WEAR.road, ...(EDGES ? {} : { rpaint: WEAR.paint }), ...(RIGA ? { rwater: WEAR.water } : {}) },
  get(k) { return ROAD_WEAR ? this.of[k]?.value : undefined; },
  set(k, v) { if (this.of[k]) this.of[k].value = Math.min(2, Math.max(0, v)); },
};
let HAS = new Set();                                              // (the squares that have a file: `wearSquares` in src/cities/<city>.js, Estonia's in estonia.js)

/** Before any map square is asked for: a square's wear comes with it (s.wear: { buf, tiles }, or null). */
export function roadWearWorld(world) {
  if (!ROAD_WEAR) return;
  HAS = new Set(parts[CITY].wearSquares);
  if (!EDGES) world.wornLines = wornLines;                        // (src/world/roads.js: a square's painted lines)
  world.onSectorAsk((s) => {
    const key = `${s.sx}_${s.sz}`;
    s.wear = null;
    if (!HAS.has(key)) return null;
    return fetch(`${DATA}wear/${key}.bin`).then((r) => (r.ok ? r.arrayBuffer() : null)).then((buf) => { if (buf) s.wear = { buf, tiles: tilesOf(buf) }; }).catch((e) => console.warn(`road wear ${key}: ${e.message}`));
  });
}

// What lies loose at a broken edge (tools/bake/blender/roadwear.py), and flies from under a wheel (src/race/litter.js has the figures' names)
const LOOSE = {
  chunk: { cap: 120, see: 48, lift: 0.4, out: 0.6, spin: 1, rattle: 1, breaks: ['crumble', 3], spare: 0, phone: 0.8, glow: 0.04 },
  crumble: { cap: 320, see: 32, lift: 0.8, out: 0.8, spin: 3, rattle: 0.7, spare: 60, glow: 0.04 },
  stone: { cap: 460, of: 'gravel', see: 28, lift: 1, out: 0.9, spin: 5, rattle: 0.8, spare: 70, tint: [0xe9dfd0, 0x99928a], glow: 0.04 },
}, NAMES = Object.keys(LOOSE);

// a piece out of its lists (how it is worn and where it goes; a mark's: its colour, how much of it shows, which way it faces)
function pieceOf(d, mark) {
  const geo = new THREE.BufferGeometry(), B = d.box;
  geo.setAttribute('position', new THREE.BufferAttribute(d.pos, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(d.uv, 2));
  geo.setAttribute(mark ? 'color' : 'aW', new THREE.BufferAttribute(d.w, 4, true));
  geo.setAttribute(mark ? 'normal' : 'aD', new THREE.BufferAttribute(d.d, 4, true));
  geo.setIndex(new THREE.BufferAttribute(d.idx, 1));
  geo.boundingBox = new THREE.Box3(new THREE.Vector3(B[0], B[1], B[2]), new THREE.Vector3(B[3], B[4], B[5])); geo.userData.boxed = true;
  geo.boundingSphere = geo.boundingBox.getBoundingSphere(new THREE.Sphere());
  return cardOnly(geo);
}

/** sun: the light's way (for the shade of what lies loose); sound(kind, level): a stone under the car. */
export function createRoadWear(scene, world, { phone = false, sun = null, sound = null, send = null, keep = null } = {}) {
  if (!ROAD_WEAR || !HAS.size || !gravelPile()) return null;
  const group = still(new THREE.Group()), near = phone ? 90 : 135, close = phone ? 48 : 80;
  WEAR.far.value.set(near * 0.6, near); WEAR.near.value.set(close * 0.6, close);
  group.name = 'road wear';
  scene.add(group);
  const keys = [...HAS].map((k) => k.split('_').map(Number));
  const sx0 = Math.min(...keys.map((k) => k[0])), sx1 = Math.max(...keys.map((k) => k[0])) + 1, sz0 = Math.min(...keys.map((k) => k[1])), sz1 = Math.max(...keys.map((k) => k[1])) + 1;
  const X0 = G0 + sx0 * S, Z0 = G0 + sz0 * S, NX = (sx1 - sx0) * 4, table = new Array(NX * (sz1 - sz0) * 4).fill(null), live = new Map(), easing = new Set();
  // (ground a hand lower, not a kerb: `noKerb`; the pavements over it are laid on the map's own ground, so nothing of it is in their way: `clearOf`)
  if (!EDGES) world.addBump({
    x0: X0, z0: Z0, x1: G0 + sx1 * S - 0.001, z1: G0 + sz1 * S - 0.001, noKerb: true, clearOf: () => true,
    at(x, z) {
      const a = Math.floor((x - X0) / TILE), b = Math.floor((z - Z0) / TILE), F = table[b * NX + a];
      return F === null ? 0 : F.k * feelAt(F, x - X0 - a * TILE, z - Z0 - b * TILE);
    },
  });
  let lastX = 1e9, lastZ = 1e9, again = 0, was = 0, at = null, pics;
  markPictures(phone).then((p) => { pics = p; });
  const litter = createLitter({ world, phone, sun, kinds: LOOSE, units: ['data/litter/road.bin'], room: phone ? 1600 : 6000, most: 16, sound });
  let lies = false, rains = false, kept = 1;
  // (what wears a program that is wanted later, at the first crack or the first rain: a point far under the ground that is never drawn, made ready with the scene)
  const speck = (material) => {
    const geo = new THREE.BufferGeometry(), at = new Float32Array(9);
    geo.setAttribute('position', new THREE.BufferAttribute(at, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(6), 2));
    for (const k of ['color', 'normal', 'aW', 'aD']) geo.setAttribute(k, new THREE.BufferAttribute(new Int8Array(12), 4, true));
    const m = new THREE.Mesh(geo, material);
    m.name = 'road wear, made ready'; m.position.y = -900; m.receiveShadow = true; m.userData.within = 1;
    haze.inAside(m, false);
    group.add(m);
  };
  if (!EDGES) speck(trackMaterial(THIN));
  if (RIGA) speck(waterMaterial());
  jobs.add(function* () {
    while (pics === undefined) yield 'wait';
    if (pics) for (const t of [pics.map, pics.relief]) if (t) { yield 'frame'; if (send) send(t); else jobs.sendNow(t); }
    if (pics) speck(markMaterial(pics));
    yield* litter.build(group, litter.list());
    lies = true;
  }, 'road wear, pictures');
  function* build(k, e, buf, rec) {
    const g = world.groundOf(e.x, e.z, TILE), bytes = buf.slice(rec.at, rec.end), q = { kind: 'wear', bytes, H: g?.H, hs: g?.hs, hoff: g?.hoff, ox: e.x, oz: e.z, step: phone ? 3.2 : 2.4, crumbs: true };
    if (!g) {
      // (a raised shape that is ground stands on it: its heights one by one)
      const n = G + 1, H = new Float32Array(n * n);
      for (let j = 0; j < n; j++) { for (let i = 0; i < n; i++) H[j * n + i] = world.rawAt(Math.min(e.x + i * CELL, e.x + TILE - 0.001), Math.min(e.z + j * CELL, e.z + TILE - 0.001)); if (jobs.late()) yield; }
      q.H = H; q.hs = 1; q.hoff = 0;
    }
    const a = askShape(q);
    while (a.got === undefined) { yield 'wait'; waitedOut(a); }
    if (live.get(k) !== e) return;                                // (the car has gone on meanwhile)
    const got = a.got || wholeWear(q);
    if (got.road) {
      const geo = pieceOf(got.road);
      put(e, geo, trackMaterial(THIN), 'road wear', 1, near);
      if (RIGA) { e.water = put(e, geo, waterMaterial(), 'road wear, water', 1.05, near); e.water.visible = rains; }
    }
    if (!EDGES) { e.feel = got.feel; table[e.cell] = got.feel; }
    // (under the car's own wheels it comes up over a second, not at once)
    if (e.feel && at && at.x > e.x - 4 && at.x < e.x + TILE + 4 && at.z > e.z - 4 && at.z < e.z + TILE + 4) easing.add(got.feel); else if (e.feel) got.feel.k = 1;
    if (!got.mark && !got.bits.length) return;
    while (!lies) yield 'wait';
    if (live.get(k) !== e) return;
    if (got.mark && pics) { yield 'frame'; const m = put(e, pieceOf(got.mark, true), markMaterial(pics), 'road marks', 1.1, close); m.receiveShadow = true; }
    const B = got.bits, n = B.length / 6;
    if (!n) return;
    const list = litter.list();
    for (let i = 0; i < n; i++) { const o = i * 6, w = world.heightAt(B[o], B[o + 2]); if (Math.abs(w - B[o + 1]) < 0.4) list.put(NAMES[B[o + 5]], B[o], w, B[o + 2], B[o + 3], B[o + 4], (i * 0.618) % 1); if (jobs.late()) yield; }
    if (live.get(k) === e) e.loose = litter.add(list);
  }
  function put(e, geo, material, name, order, within) {
    const m = new THREE.Mesh(geo, material);
    m.name = name; m.position.set(e.x, 0, e.z); m.renderOrder = order; m.userData.reach = within; m.userData.within = within * kept; m.userData.ahead = true;
    haze.inAside(m, false);
    group.add(m); e.meshes.push(m);
    return m;
  }
  const api = {
    group,
    info: () => { let tris = 0, n = 0; for (const e of live.values()) for (const m of e.meshes) { n++; tris += m.geometry.index.count / 3; } return { tiles: live.size, pieces: n, tris, loose: litter.info() }; },
    /** What a graphics level keeps of it (its `fx`: 1 all, under 0.6 the lower rungs): how far off it is drawn, how much lies loose. */
    detail(k) {
      const f = k >= 0.6 ? 1 : 0.68;
      if (f === kept) return;
      kept = f;
      WEAR.far.value.set(near * 0.6 * f, near * f); WEAR.near.value.set(close * 0.6 * f, close * f);
      for (const e of live.values()) for (const m of e.meshes) m.userData.within = m.userData.reach * f;
    },
    /** Once a frame: round whom, the player's own car or null, the time since the last, the other cars: what lies loose flies from under a wheel. */
    frame(round, own, dt, others) { if (lies && round) litter.update(round, own, dt, others); },
    update(car) {
      if (!car) return;
      at = car;
      const now = performance.now(), dt = Math.min(0.1, (now - was) / 1000);
      was = now;
      if (RIGA && rains !== DAMP.rain.value > 0) { rains = !rains; for (const e of live.values()) if (e.water) e.water.visible = rains; }
      for (const F of easing) { F.k = Math.min(1, F.k + dt); if (F.k === 1) easing.delete(F); }
      if (Math.abs(car.x - lastX) + Math.abs(car.z - lastZ) < 12 && (again === 0 || now < again)) return;
      lastX = car.x; lastZ = car.z; again = 0;
      const get = near + 25;
      for (let a = Math.floor((car.x - get - G0) / S); a <= Math.floor((car.x + get - G0) / S); a++) for (let b = Math.floor((car.z - get - G0) / S); b <= Math.floor((car.z + get - G0) / S); b++) {
        if (!HAS.has(`${a}_${b}`)) continue;
        const s = world.squareOf(a, b);
        if (!s) { again = now + 500; continue; }                  // (its square still on its way)
        if (!s.wear) continue;
        for (const rec of s.wear.tiles) {
          const x = G0 + a * S + rec.tx * TILE, z = G0 + b * S + rec.tz * TILE, k = `${x}_${z}`;
          if (live.has(k)) continue;
          const dx = Math.max(x - car.x, 0, car.x - x - TILE), dz = Math.max(z - car.z, 0, car.z - z - TILE);
          if (dx * dx + dz * dz > get * get) continue;
          const e = { meshes: [], feel: null, loose: null, x, z, cell: Math.round((z - Z0) / TILE) * NX + Math.round((x - X0) / TILE) }, { buf } = s.wear;
          live.set(k, e);
          jobs.add(function* () { yield* build(k, e, buf, rec); }, 'road wear');
        }
      }
      if (keep?.()) return;                                         // (while lapping what the first lap brought stays, or each lap laid it all again)
      for (const [k, e] of live) {
        if (Math.max(e.x - car.x, car.x - e.x - TILE, e.z - car.z, car.z - e.z - TILE) < get + 50) continue;
        live.delete(k);
        for (const m of e.meshes) { group.remove(m); m.geometry.dispose(); }
        if (e.feel) { table[e.cell] = null; easing.delete(e.feel); }
        if (e.loose) litter.drop(e.loose);
      }
    },
  };
  return api;
}
