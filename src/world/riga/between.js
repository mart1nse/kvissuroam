// What lies between Biķernieki's start straight and the speedway (?riga=1&city=riga; Martin, 1 Jan 2027, with a slanted photograph: "detail everythign in between with high
// quality in blender. also add the tarmac part as with much reality as possible"): an apron of old tarmac laid in slabs, its faded bays and circles, a green fence under red
// creeper, the timekeepers' hut on its legs, containers, kerbs, weeds. Its ground is in the map's squares and photo, its wear a picture of Blender's, what stands where is
// between-plan.json (tools/riga/between/README.md). Nobody stands there. Nothing of it lies within either track's limits.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { underLeaves } from '../leaftop.js';
import { keepWet } from '../wettop.js';
import { packedSteps } from '../../ktx2.js';
import { skyPics } from '../../sky/skypics.js';
import { bakedCopies, bakedLot, bakedModels } from '../tln/bake.js';
import { createShelf } from '../shelf.js';
import { cutOut } from '../loosecut.js';
import { askGear, askTurf } from './bikturf.js';
import { plants } from './bikplants.js';
import PLAN from './between-plan.json';

const inRing = (r, x, z) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > z) !== (r[j][1] > z) && x < ((r[j][0] - r[i][0]) * (z - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
const X0 = 7905, Z0 = -1602, X1 = 8030, Z1 = -1384;
const onHard = (x, z) => {
  if (x < X0 || x > X1 || z < Z0 || z > Z1) return false;
  for (let i = 0; i < PLAN.tar.length; i++) if (inRing(PLAN.tar[i], x, z)) return !inRing(PLAN.island, x, z);
  for (let i = 0; i < PLAN.gravel.length; i++) if (inRing(PLAN.gravel[i], x, z)) return true;
  for (let i = 0; i < PLAN.concrete.length; i++) if (inRing(PLAN.concrete[i], x, z)) return true;
  return false;
};
// what a car knocks over, kg; the hut, the containers and the concrete blocks stay where they are
const KG = { ycab: 130, ylamp: 120, slimpole: 45, whitepost: 6, portaloo: 95, pallets: 90, drum: 60, ycube1: 55, ycube2: 55, leanboard: 18, bagheap: 190, gend: 12 }, BAY_KG = 26;
const firm = (s) => !KG[PLAN.things[s[6]][0]];

// ---- before the map squares load (src/world/riga/world.js)
export function betweenWorld(world) {
  const v = world.vectors, areas = (v.areas ||= []), over = (v.overPaint ||= []), tones = (v.toneOver ||= []);
  for (const outer of PLAN.tar) { areas.push({ t: 1, outer, holes: [PLAN.island] }); over.push({ outer, holes: [PLAN.island], cover: '#f00' }); tones.push({ outer, tone: 'rgb(168,129,44)' }); }
  for (const outer of PLAN.concrete) { areas.push({ t: 1, outer, holes: [] }); over.push({ outer, cover: '#f00' }); tones.push({ outer, tone: 'rgb(188,133,44)' }); }
  for (const outer of PLAN.gravel) { over.push({ outer, cover: '#00f' }); tones.push({ outer, tone: 'rgb(200,130,0)' }); }
  over.push({ outer: PLAN.island, cover: '#000' });
  const was = v.markSkip;
  v.markSkip = (x, z, level) => onHard(x, z) || (was ? was(x, z, level) : false);
  v.markSkip.baked = true;
  world.addClearing({ bushes: true, test: onHard });
  world.addSolids(PLAN.solids.filter(firm).map(([x, z, yaw, hx, hz, tall]) => ({ x, z, yaw, hx, hz, tall })));
}

const NEAR = 62, FAR = 420, SMALL = [38, 260], BIG = { deckhut: [75, 500], ybox1: [60, 500], ybox2: [60, 500], slimpole: [45, 420], ylamp: [50, 420] }, SQUARE = 50, TAR_UP = 0.012;

// the wear of the tarmac: red how much darker (under a half) or paler (over it) than the ground's own, green old white paint, kept as it is baked; laid over the road that is there
function wearPaint(map, sharp) {
  const m = new THREE.MeshLambertMaterial({ map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  m.onBeforeCompile = (sh) => {
    if (sharp) sh.uniforms.uSharp = sharp;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>${sharp ? '\nuniform sampler2D uSharp;' : ''}`).replace('#include <map_fragment>', `{
        vec2 w = texture2D(${sharp ? 'uSharp' : 'map'}, vMapUv).rg;
        float d = 1.0 - 2.0 * w.r, s = smoothstep(0.06, 0.8, w.g);
        float a = d > 0.02 ? min(1.0, 1.15 * (d - 0.02)) : 0.62 * max(0.0, -d - 0.02);
        diffuseColor.rgb = mix(d > 0.0 ? vec3(0.030, 0.028, 0.031) : vec3(0.50, 0.475, 0.45), vec3(0.70, 0.69, 0.68), s);
        diffuseColor.a = mix(a, 0.72, s);
      }`);
  };
  m.customProgramCacheKey = () => `between tarmac ${!!sharp}`;
  underLeaves(m); keepWet(m);
  return m;
}

export function createBetween(scene, world, { shadows = true, phone = false, renderer = null, fine = false } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'between';
  scene.add(group);
  const h = (x, z) => world.heightAt(x, z), f = phone ? 0.6 : 1, on = createShelf(group, phone), sharp = { value: null };
  let built = false, done = false;
  // (a fine lot and a plain one share a ball, so one of the two is drawn at any distance)
  const share = (made) => {
    const ball = new THREE.Sphere(), of = (m) => (m.isInstancedMesh ? m.boundingSphere : m.geometry.boundingSphere);
    made.forEach((m, i) => { if (i) ball.union(of(m)); else ball.copy(of(m)); });
    for (const m of made) { if (m.isInstancedMesh) m.boundingSphere = ball; else m.geometry.boundingSphere = ball.clone(); if (m.userData.beyond) m.userData.casts = true; on.add(m); }
  };

  // ---- the tarmac's joints, mends, tyre marks and paint: one thin sheet over the apron, as wide as its picture
  function* tar() {
    let map;
    fetch(`${import.meta.env.BASE_URL}data/riga/bake/between-apron.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${r.status}`)))).then((b) => createImageBitmap(b, phone ? { resizeWidth: 1024, resizeHeight: 256, resizeQuality: 'high' } : undefined))
      .then((b) => { map = new THREE.Texture(b); map.flipY = false; map.anisotropy = phone ? 2 : 8; map.name = 'between apron'; map.needsUpdate = true; }, (e) => { console.warn('between apron', e?.message || e); map = null; });
    while (map === undefined) yield 'wait';
    if (!map) return;
    jobs.upload(map); yield;
    const [ox, oz, ax, az, a0, a1, c0, c1] = PLAN.frame, step = phone ? 2 : 1, na = Math.round((a1 - a0) / step), nc = Math.round((c1 - c0) / step), no = new Int32Array((na + 1) * (nc + 1)).fill(-1), pos = [], uv = [], idx = [];
    const corner = (i, j) => {
      const k = j * (na + 1) + i;
      if (no[k] < 0) { const a = a0 + i * step, c = c0 + j * step, x = ox + ax * a + az * c, z = oz + az * a - ax * c; no[k] = pos.length / 3; pos.push(x, h(x, z) + TAR_UP, z); uv.push(i / na, j / nc); }
      return no[k];
    };
    const hard = (i, j) => { const a = a0 + (i + 0.5) * step, c = c0 + (j + 0.5) * step; return onHard(ox + ax * a + az * c, oz + az * a - ax * c); };
    for (let j = 0; j < nc; j++) {
      for (let i = 0; i < na; i++) { if (!hard(i, j)) continue; const p = corner(i, j), q = corner(i + 1, j), r = corner(i + 1, j + 1), s = corner(i, j + 1); idx.push(p, q, r, p, r, s); }
      if (jobs.late()) yield;
    }
    const g = new THREE.BufferGeometry(), nor = new Int8Array((pos.length / 3) * 4);
    for (let i = 1; i < nor.length; i += 4) nor[i] = 127;
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2)); g.setIndex(pos.length / 3 < 65536 ? new THREE.BufferAttribute(new Uint16Array(idx), 1) : new THREE.BufferAttribute(new Uint32Array(idx), 1));
    // (u runs along the apron and v away to the oval: a left-handed pair seen from above, turned round where it is)
    const t = g.index.array; if ((pos[3] - pos[0]) * (pos[8] - pos[2]) - (pos[5] - pos[2]) * (pos[6] - pos[0]) > 0) for (let i = 0; i < t.length; i += 3) { const s = t[i + 1]; t[i + 1] = t[i + 2]; t[i + 2] = s; }
    g.computeBoundingBox(); g.computeBoundingSphere(); g.userData.boxed = true;
    sharp.value = map;
    const m = new THREE.Mesh(g, wearPaint(map, fine ? sharp : null));
    m.name = 'between tarmac'; m.receiveShadow = true; m.renderOrder = -1; m.matrixAutoUpdate = false; m.userData.noOcc = m.userData.ahead = true; m.userData.within = 520 * f;
    group.add(m);
    yield;
  }
  // (a good computer reads it four times as fine once all else stands, as the speedway's: 4 MB on the card)
  function sharpen() {
    skyPics(`${import.meta.env.BASE_URL}data/riga/bake/between-apron-fine.bin`, (_, t) => {
      if (!t.isCompressedTexture) return;
      t.anisotropy = 16; t.name = 'between apron, fine'; t.needsUpdate = true;
      jobs.add(function* () { yield* packedSteps(renderer, t); yield 'frame'; sharp.value = t; }, 'the apron, fine');
    });
  }

  function* build() {
    yield* tar();
    yield* askTurf(phone);
    yield* askGear(phone);
    const M = yield* bakedModels('between');
    if (!M) return;
    yield 'frame';
    // ---- what stands once, the fence bay by bay with it, so a car takes a bay down and not the row
    const lots = new Map(), feet = new Map();
    for (const s of PLAN.solids) if (!firm(s)) { let l = feet.get(s[6]); if (!l) feet.set(s[6], (l = [])); l.push(s); }
    const lot = (name, x, z, y, yaw, kg, hx, hz) => {
      if (!M[name]) { console.warn(`between: no model ${name}`); return; }
      const big = BIG[name], kind = big || (name === 'gfence' || name[1] === 'c' ? [NEAR, FAR] : SMALL), key = `${kind[0]} ${Math.floor(x / SQUARE)} ${Math.floor(z / SQUARE)}`;
      let l = lots.get(key);
      if (!l) lots.set(key, (l = { kind, fine: [], far: [], loose: new Map(), key }));
      const own = kg ? { name, x, y, z, yaw, kg, hx, hz, pieces: [], box: [9e9, 9e9, 9e9, -9e9, -9e9, -9e9] } : null, put = (list, m) => { const e = [m, x, y, z, yaw]; list.push(e); if (own) l.loose.set(e, own); };
      put(l.fine, M[name]);
      if (M[`${name}far`]) put(l.far, M[`${name}far`]);
    };
    for (const [name, x, z, yaw, out] of PLAN.bays) lot(name, x, z, h(x, z) + out, yaw, BAY_KG, 1.2, 0.07);
    PLAN.things.forEach(([name, x, z, yaw, up], i) => { const s = feet.get(i)?.[0]; lot(name, x, z, h(x, z) + up - 0.02, yaw, KG[name] || 0, s ? s[3] : 0.06, s ? s[4] : 0.06); });
    yield;
    for (const l of lots.values()) {
      const [near, far] = l.kind, plain = l.far.length, made = yield* bakedLot(l.fine, { loose: l.loose, shadows: shadows && !plain, within: plain ? near * f : far * f, name: 'between things' });
      if (plain) made.push(...(yield* bakedLot(l.far, { loose: l.loose, shadows, beyond: near * f, within: far, name: 'between far things' })));
      yield;
      share(made);
      if (l.loose.size) world.giveWay?.(`between ${l.key}`, [...new Set(l.loose.values())].map((o) => {
        const c = Math.cos(o.yaw), s = Math.sin(o.yaw), r = Math.max(0.07, Math.min(o.hx, o.hz)), tall = o.box[4], wide = o.hx > r + 0.1;
        return { id: `w:${o.name}_${o.x}_${o.z}`, x: o.x, y: o.y, z: o.z, cs: c, sn: s, mass: o.kg, reach: r, span: wide ? [[-o.hx + r, 0, r], [0, 0, r], [o.hx - r, 0, r]] : undefined, stands: [r, tall], long: tall > 3 ? tall : 0, feel: tall > 3 ? undefined : feelOf(o.name, M[o.name]), ...cutOut(o.pieces, o.x, o.y, o.z, o.box) };
      }));
      yield;
      yield* on.flush(4);
      yield;
    }
    // ---- kerb stones, loose stones and weeds: copies by squares of ground, near the car alone
    const few = new Map(), copy = (name, e) => { const k = `${name} ${Math.floor(e[0] / SQUARE)} ${Math.floor(e[2] / SQUARE)}`; let l = few.get(k); if (!l) few.set(k, (l = [])); l.push(e); };
    for (const [n, x, z, yaw] of PLAN.kerbs) { const c = Math.cos(yaw) / 2, s = -Math.sin(yaw) / 2, a = h(x - c, z - s), b = h(x + c, z + s), e = [x, (a + b) / 2 - 0.01, z, yaw, undefined, 1, b - a]; copy(`ekerb${n}`, e); copy('ekerbfar', e); }
    yield;
    for (const [n, x, z, yaw, k] of PLAN.grit) copy(`grit${n}`, [x, h(x, z), z, yaw, undefined, k]);
    PLAN.weeds.forEach(([n, x, z, yaw, k], i) => { if (!phone || i % 2 === 0) copy(`weed${n}`, [x, h(x, z) - 0.02, z, yaw, undefined, k]); });
    yield;
    for (const [key, list] of few) {
      const name = key.split(' ')[0], far = name.endsWith('far'), kerb = name.startsWith('ekerb');
      for (const m of bakedCopies(M[name], list, { shadows: false, within: far ? 260 * f : kerb ? 32 * f : name[0] === 'w' ? 85 * f : 60 * f, beyond: far ? 32 * f : 0, name: `between ${name}` })) on.add(m);
      if (jobs.late()) yield;
    }
    yield* on.flush();
    yield* plants(group, h, { shadows, phone, list: PLAN.plants });
    done = true;
    if (fine) sharpen();
  }
  const ready = () => world.ready(7935, -1540) && world.ready(7980, -1490) && world.ready(8015, -1410) && world.ready(7975, -1443) && world.ready(7925, -1570);
  return {
    group,
    info: () => ({ built, done, sharp: sharp.value?.name, things: PLAN.things.length, bays: PLAN.bays.length }),
    update(car) {
      const d = phone ? 220 : 380;
      if (built || !car || car.x < X0 - d || car.x > X1 + d || car.z < Z0 - d || car.z > Z1 + d || !ready()) return;
      built = true;
      jobs.add(build, 'between the circuit and the speedway', ready);
    },
  };
}
// where it touches the ground once it has fallen: the corners of its own box; a thin one stands on a line, so that it goes over
const felt = new Map();
function feelOf(name, model) {
  let l = felt.get(name);
  if (l) return l;
  const b = [9e9, 9e9, 9e9, -9e9, -9e9, -9e9];
  for (const { geo } of model) { geo.boundingBox || geo.computeBoundingBox(); const { min, max } = geo.boundingBox; ['x', 'y', 'z'].forEach((k, i) => { b[i] = Math.min(b[i], min[k]); b[i + 3] = Math.max(b[i + 3], max[k]); }); }
  const mid = (b[2] + b[5]) / 2, thin = b[5] - b[2] < 0.6 && b[4] - b[1] > 1.6 * (b[5] - b[2]);
  felt.set(name, (l = []));
  for (const u of [b[0], b[3]]) for (const y of [b[1], b[4]]) for (const v of [b[2], b[5]]) l.push([u, y, thin && y === b[1] ? mid + (v - mid) * 0.1 : v]);
  return l;
}
