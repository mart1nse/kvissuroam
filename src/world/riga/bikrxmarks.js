// What the races have worn into the rallycross's firm bed (Martin, 29 Dec 2026: "revamp the tire marks, check the videos how they looked ... a combination of
// fain black rubber tire marks + then some tracks ... perhaps main place where the pieces of blacks lines, were the landing of the jump?"): short black slabs
// where cars come down, streaks drawing together under the brakes, broken arcs and torn up grit through the bends. Which lies where is
// tools/riga/bikernieki/rx/marks.py's; drawn by the cars' own marks' program (firmMark in src/skidmarks.js, so none more), a mesh a stretch.
// ?pline=0 without, as the worn lines; the picture comes all the same.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { DATA } from '../../city.js';
import { cardOnly } from '../cardonly.js';
import { haze } from '../../still.js';

const STRETCH = 90, TILE = 1.4;                         // m a mesh covers; (as src/skidmarks.js)
// what each kind is laid with: its colour, how many times as wide as its rubber it is drawn, how much grit (over 1: nothing but that)
const KINDS = [{ c: [18, 18, 21], k: 1.8, s: 0 }, { c: [122, 106, 88], k: 1.9, s: 0.5 }, { c: [128, 120, 110], k: 1, s: 2 }];
const AS_IS = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' };

export function* wornBed(group, world, h, { phone = false } = {}) {
  const mat = world.markPaint;
  if (!mat) return;
  let pic, list;
  fetch(`${DATA}bake/rxmarks.webp`).then((r) => r.blob()).then((b) => createImageBitmap(b, AS_IS)).then((b) => { pic = b; }, () => { pic = null; });
  fetch(`${DATA}bikrx-marks.json`).then((r) => r.json()).then((j) => { list = j; }, () => { list = null; });
  while (pic === undefined || list === undefined) yield 'wait';
  if (!pic) return;
  const t = new THREE.Texture(pic);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.flipY = false; t.anisotropy = phone ? 2 : 8; t.needsUpdate = true;
  jobs.sendNow(t);
  mat.uniforms.firmMap.value = t;                       // (the cars' own marks read it too)
  if (!list || /[?&]pline=0/.test(location.search)) return;
  yield 'frame';
  // by the piece of ground a mark begins on
  const cells = new Map(), [ox, oz] = list.from;
  for (const m of list.marks) {
    const key = `${Math.floor((ox + m[1] / 100) / STRETCH)},${Math.floor((oz + m[2] / 100) / STRETCH)}`;
    let c = cells.get(key);
    if (!c) cells.set(key, (c = []));
    c.push(m);
  }
  let seed = 0;
  const one = (g, m) => {
    const K = KINDS[m[0]], c = (m.length - 1) / 4, start = (seed = (seed * 7 + 0.317) % 1) * 9;
    let v = start;
    for (let k = 0; k < c; k++) {
      const o = 1 + k * 4, a = 1 + Math.max(0, k - 1) * 4, b = 1 + Math.min(c - 1, k + 1) * 4;
      const dx = m[b] - m[a], dz = m[b + 1] - m[a + 1], l = Math.sqrt(dx * dx + dz * dz) || 1, hw = (m[o + 2] / 200) * K.k, x = ox + m[o] / 100, z = oz + m[o + 1] / 100;
      if (k) { const ex = m[o] - m[o - 4], ez = m[o + 1] - m[o - 3]; v += Math.sqrt(ex * ex + ez * ez) / 100 / TILE; }
      for (let sd = -1; sd < 2; sd += 2) {
        const n = g.n++, vx = x - (dz / l) * hw * sd, vz = z + (dx / l) * hw * sd;
        g.pos[n * 3] = vx; g.pos[n * 3 + 1] = h(vx, vz) + 0.02; g.pos[n * 3 + 2] = vz;
        g.uv[n * 2] = sd < 0 ? 0 : 1; g.uv[n * 2 + 1] = v;
        g.tint[n * 4] = K.c[0]; g.tint[n * 4 + 1] = K.c[1]; g.tint[n * 4 + 2] = K.c[2]; g.tint[n * 4 + 3] = m[o + 3] * 2.55;
        g.look[n * 4 + 2] = -127; g.slip[n] = K.s;
      }
      if (k) { const n = g.n; g.idx.set([n - 4, n - 3, n - 2, n - 2, n - 3, n - 1], g.i); g.i += 6; }
    }
  };
  for (const marks of cells.values()) {
    let n = 0;
    for (const m of marks) n += (m.length - 1) / 2;
    const g = { n: 0, i: 0, pos: new Float32Array(n * 3), uv: new Float32Array(n * 2), tint: new Uint8Array(n * 4), look: new Int8Array(n * 4), slip: new Float32Array(n), idx: new Uint16Array((n / 2 - marks.length) * 6) };
    for (const m of marks) { one(g, m); if (jobs.late()) yield; }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(g.pos, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(g.uv, 2));
    geo.setAttribute('tint', new THREE.BufferAttribute(g.tint, 4, true)); geo.setAttribute('look', new THREE.BufferAttribute(g.look, 4, true));
    geo.setAttribute('slip', new THREE.BufferAttribute(g.slip, 1)); geo.setIndex(new THREE.BufferAttribute(g.idx, 1));
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.name = 'bikernieki rallycross marks'; mesh.renderOrder = 1.6; mesh.userData.within = phone ? 90 : 170; mesh.userData.ahead = true;
    haze.inAside(mesh, false);
    cardOnly(geo);
    group.add(mesh);
    yield;
  }
}
