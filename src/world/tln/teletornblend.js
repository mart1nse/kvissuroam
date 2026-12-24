// The TV tower and the garden before it from Blender on a page with TLN_PREVIEW (live since 24 Dec 2026): the round building with its panels, its
// balcony and what stands on its roof, the shaft's round windows, the deck, the lattice and the mast; the entrance walk in granite
// slabs, its halls and glass wall's frames, the kiosk, the tanker, the ambulance, the playground, the café and the flags
// (tools/tln/blender/tvtower.py; Martin, 22 Dec 2026: "go over all the POI points and all what has been created by hand previously").
// Only what is drawn: everything a car meets, the glass that breaks, the lawn roof, the lift and the jump are teletorn.js's and
// teletornfront.js's as they were, and should a file not come, they draw their own shapes too.
import * as THREE from 'three';
import { RICH_TOWN, TLN_PREVIEW } from '../../city.js';
import { haze } from '../../still.js';
import { grassTex } from '../streetkit.js';
import { askBake, bakedMesh, bakedModels } from './bake.js';

export const TT_BLEND = TLN_PREVIEW;
// how near the car is when the tower's file is asked for and when it is built, m (a town's haze hides it long before)
const ASK = RICH_TOWN ? 1000 : 5000, NEAR = RICH_TOWN ? 900 : 4500;
// how far the small things show: the tower's, the walk's, the garden's
const small = typeof matchMedia !== 'undefined' && matchMedia('(pointer: coarse)').matches;
const FINE = small ? { tower: 90, gate: 45, yard: 45 } : { tower: 220, gate: 90, yard: 100 };

// is it time to build the tower? (never on a lap: the Pirita-Kose lap is 1.1 km away)
export function askTower(car, [x, z], busy) {
  if (busy) return false;
  const d = Math.sqrt((car.x - x) ** 2 + (car.z - z) ** 2);
  if (d < ASK) askBake('tvtower');
  return d < NEAR;
}

// (what the plain look's lines write into where Blender's stands: nothing)
export const NOTHING = { box() {}, add() {}, put() {} };

const HEAD = 235;                                        // (the recipe counts the deck's and the mast's heights from here)
// a file's models put into the group where the tower's middle stands; false when the file cannot be had
function* laid(name, group, g, [x, z], shadows, looks) {
  const M = yield* bakedModels(name);
  if (!M) return false;
  for (const [model, o] of Object.entries(looks)) for (const { part, geo } of M[model] || []) {
    const m = bakedMesh(part, geo, { x, y: g + (o.up || 0), z, shadows: shadows && !o.fine, within: o.within, name: `tv tower ${model}` });
    if (o.fine) haze.inAside(m, false);                  // (the car's mirror needs none of the small things)
    group.add(m);
    yield;
  }
  return true;
}

export const towerSteps = (group, g, at, { shadows }) => laid('tvtower', group, g, at, shadows, {
  foot: {}, foot_fine: { fine: true, within: FINE.tower }, head: { up: HEAD }, head_fine: { up: HEAD, fine: true, within: FINE.tower },
});
export const gardenSteps = (group, g, at, { shadows }) => laid('tvgarden', group, g, at, shadows, {
  gate: {}, gate_fine: { fine: true, within: FINE.gate }, yard: { within: 420 }, yard_fine: { fine: true, within: FINE.yard },
});

// Grass over the tower's own picture on the ground (the air photo shows the tower lying there), its open edges fading out over some
// metres into the field round it. strips: [{ z0, z1, west: (z) => x, east: (z) => x, soft: [west side, east side] in m }...]
export function grassOver(h, strips) {
  const pos = [], uv = [], col = [], idx = [], NX = 7, NZ = 26, END = 5;
  const tone = new THREE.Color(0xdfe2bc);
  for (const { z0, z1, west, east, soft } of strips) {
    const o = pos.length / 3;
    for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) {
      const z = z0 + ((z1 - z0) * j) / NZ, a = west(z), b = east(z), x = a + ((b - a) * i) / NX;
      const ragged = 0.75 + 0.5 * Math.abs(Math.sin(z * 0.9 + i * 1.7));                       // (not an even edge)
      const rim = Math.min(soft[0] ? (x - a) / (soft[0] * ragged) : 1, soft[1] ? (b - x) / (soft[1] * ragged) : 1, (z - z0) / END, (z1 - z) / END);
      pos.push(x, h(x, z) + 0.04, z); uv.push(x, z); col.push(tone.r, tone.g, tone.b, Math.max(0, Math.min(1, rim)));
    }
    for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const p = o + j * (NX + 1) + i, q = p + NX + 1; idx.push(p, q, q + 1, p, q + 1, p + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 4));
  g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: grassTex(1), vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'tv tower grass';
  return m;
}
