// Where Hämeenlinna's and Helsinki's birds are (Martin, 26 Dec 2026: gulls asleep on the posts of the harbours, crows that lift off a square as one comes
// near), and the posts themselves. `?birds=0` without. The birds: src/world/birds.js. The great squares and parks are a list; everywhere else the map says it: a few crows on
// a lawn here and there, beside the race tracks too, pigeons on a paved yard no car drives through. Along a quay old mooring posts stand in the water
// (tools/fin/blender/birds.py), by twos and threes with long gaps, most with a gull on it, asleep, and out over the water some go round. Nothing of it is met by a car.
import * as THREE from 'three';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { HEL, HML } from '../../city.js';
import { SURFACE } from '../data.js';
import { BIRDS, birdUnits, createBirds } from '../birds.js';

// x, z, how many, within how many metres
const PIGEONS = HML ? [[2490, 976, 22, 9], [2476, 1006, 9, 5], [3262, 300, 12, 6]]
  : [[-62, 9725, 28, 11], [-30, 9752, 12, 6], [387, 9950, 30, 12], [360, 9975, 10, 5], [441, 10153, 16, 8], [342, 8879, 26, 10], [-889, 10624, 18, 8], [-510, 9867, 22, 8], [-371, 9481, 18, 10], [454, 8314, 12, 6]];
const CROWS = HML ? [[2469, 1231, 7, 9], [2084, -10, 8, 12], [2806, 910, 5, 8]]
  : [[80, 10175, 7, 9], [30, 10180, 5, 6], [542, 11382, 9, 14], [105, 9351, 8, 12], [-51, 9012, 7, 10], [-93, 10370, 5, 6], [-370, 10361, 8, 10], [-1727, 8491, 8, 12], [368, 10730, 6, 9]];
// (the race tracks' own tarmac is no road to the map: no pigeons are looked for there)
const TRACKS = HML ? [-520, 230, -130, 450] : !HEL ? [] : [780, 1870, 7770, 8760, -450, 550, -8800, -8000];

const C = 128, part = (a, b) => { const s = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return s - Math.floor(s); };

/** rings(): the outlines of the map's waters (shore.js), or null while they are not known; road(x, z, r): the nearest street. Another city hands over its own
 *  places and water (createBirds's), what else puts them up, and the boxes [x0, x1, z0, z1, ...] where the map is not asked for any, or (tracks) for no pigeons. */
export function createFlocks(scene, world, { phone = false, rings = null, road = null, places = null, water = [], scare = null, keep = null, none = [], tracks = TRACKS } = {}) {
  if (!BIRDS) return null;
  const list = (l, kind) => l.map(([x, z, n, r]) => ({ x, z, n: phone ? Math.ceil(n * 0.6) : n, r, kind }));
  const birds = createBirds(scene, world, { phone, places: places || [...list(PIGEONS, 'pigeon'), ...list(CROWS, 'crow')], water, scare });
  const group = still(new THREE.Group()), cells = new Map(), NEAR = phone ? 150 : 260; group.name = 'mooring posts'; scene.add(group);
  let lx = 1e9, lz = 1e9, late = false, geo = null, mat = null, posts = 0;
  const inside = (l, x, z) => { for (let i = 0; i < l.length; i += 4) if (x > l[i] && x < l[i + 1] && z > l[i + 2] && z < l[i + 3]) return true; return false; };

  function look(c, i, j) {
    const x0 = i * C, z0 = j * C;
    for (let q = 0; q < 3 && c.birds.length < 2; q++) {
      const a = part(i + q * 7.7, j), b = part(j + q * 3.3, i), x = x0 + a * C, z = z0 + b * C, s = part(x, z); if (s > 0.4 || inside(none, x, z) || world.sdfAt(x, z) < 6) continue;
      const on = world.surfaceAt(x, z), n = part(z, x);
      if (on === SURFACE.GRASS) c.birds.push(birds.add({ x, z, kind: 'crow', n: 2 + ((n * 4) | 0), r: 3 + 4 * b }));
      else if (on === SURFACE.PAVED && s < 0.3 && !inside(tracks, x, z) && !(road && road(x, z, 13))) c.birds.push(birds.add({ x, z, kind: 'pigeon', n: phone ? 5 : 6 + ((n * 9) | 0), r: 3 + 3 * a }));
    }
  }
  // along one edge of an outline: groups of posts where the land beside it is a quay
  function edge(r, x0, z0, ax, az, bx, bz, out) {
    const L = Math.hypot(bx - ax, bz - az); if (L < 3) return;
    const ux = (bx - ax) / L, uz = (bz - az) / L, nx = -uz * r.in, nz = ux * r.in;      // (n: into the water)
    for (let t = 4 + part(ax, az) * 14; t < L - 1; t += 38 + 90 * part(t, ax)) {
      const x = ax + ux * t, z = az + uz * t; if (x < x0 || x >= x0 + C || z < z0 || z >= z0 + C) continue;
      const sx = x - nx * 2.5, sz = z - nz * 2.5, up = world.heightAt(sx, sz) - r.level;
      if (up < 0.4 || up > 2.4 || world.surfaceAt(sx, sz) === SURFACE.GRASS || world.surfaceAt(sx, sz) === SURFACE.WATER || world.sdfAt(x, z) < 2) continue;
      const n = 2 + ((part(z, x) * 2.4) | 0), sit = []; let mx = 0, mz = 0;
      for (let k = 0; k < n; k++) {
        const d = 1.7 + 0.8 * part(k, x), at = (k - (n - 1) / 2) * (2.6 + 1.9 * part(x, k)), px = x + ux * at + nx * d, pz = z + uz * at + nz * d;
        if (world.surfaceAt(px + nx, pz + nz) !== SURFACE.WATER) continue;
        const tall = up + 0.4 + 0.55 * part(px, k);                                 // (its head: over the quay, so that who drives there sees it)
        out.push(px, r.level + tall, pz, part(pz, px));
        if (part(px, pz) < 0.72) { sit.push(px, r.level + tall - 0.015, pz); mx += px; mz += pz; }
      }
      const s = sit.length / 3; if (s) out.places.push({ x: mx / s, z: mz / s, y: 0, r: 3, n: s, kind: 'gull', sit, asleep: 0.6 });
      if (part(x, z * 3) < 0.4) out.places.push({ x: x + nx * 38, z: z + nz * 38, y: r.level, r: 20 + 14 * part(z, 2), n: phone ? 1 : 2 + ((part(x, 8) * 2) | 0), high: 8 + 9 * part(z, 5) });
    }
  }
  function build(c, i, j) {
    c.state = 1;
    jobs.add(function* () {
      look(c, i, j); yield;
      const x0 = i * C, z0 = j * C, out = []; out.places = [];
      for (const r of rings?.() || []) {
        if (r.x1 < x0 || r.x0 >= x0 + C || r.z1 < z0 || r.z0 >= z0 + C) continue;
        const p = r.p, n = p.length;
        for (let k = 0; k < n; k++) {
          const a = p[k], b = p[k + 1 === n ? 0 : k + 1]; if (jobs.late()) yield;
          if (Math.max(a[0], b[0]) < x0 || Math.min(a[0], b[0]) >= x0 + C || Math.max(a[1], b[1]) < z0 || Math.min(a[1], b[1]) >= z0 + C) continue;
          edge(r, x0, z0, a[0], a[1], b[0], b[1], out);
        }
      }
      for (const p of out.places) c.birds.push(birds.add(p));
      if (!out.length) { c.state = 2; return; }
      if (!geo) {
        let u = null, bad = false; birdUnits().then((l) => { u = l.get('post'); }, () => { bad = true; }); while (!u && !bad) yield 'wait';
        if (!u) return;
        const v = new Float32Array(u.nv * 3), col = new Float32Array(u.nv * 3), n = new Int8Array(u.nv * 4);
        for (let k = 0; k < u.nv; k++) for (let q = 0; q < 3; q++) { v[k * 3 + q] = u.position[k * 4 + q] / 10000 - (q === 1 ? 1.4 : 0); n[k * 4 + q] = u.normal[k * 4 + q]; const g = u.aCol[k * 4 + q] / 255; col[k * 3 + q] = g * g * (0.3 + 0.7 * g); }
        geo = new THREE.BufferGeometry(); geo.setIndex(new THREE.BufferAttribute(u.index, 1)); geo.setAttribute('position', new THREE.BufferAttribute(v, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(n, 4, true)); geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
        mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      }
      if (c.state !== 1) return;
      const n = out.length / 4, m = new THREE.InstancedMesh(geo, mat, n), q = new THREE.Matrix4(), e = new THREE.Euler(), s = new THREE.Vector3(1, 1, 1), at = new THREE.Vector3(), t = new THREE.Quaternion(); m.position.set(x0 + C / 2, 0, z0 + C / 2);
      for (let k = 0; k < n; k++) { const o = k * 4, w = out[o + 3]; e.set((w - 0.5) * 0.07, w * 44, (part(w, 2) - 0.5) * 0.07); m.setMatrixAt(k, q.compose(at.set(out[o] - x0 - C / 2, out[o + 1], out[o + 2] - z0 - C / 2), t.setFromEuler(e), s.setScalar(1))); }
      m.computeBoundingSphere(); m.name = 'mooring posts'; m.userData.within = NEAR + 60; m.castShadow = !phone; m.receiveShadow = true;
      group.add(m); c.mesh = m; c.state = 2; posts += n;
    }, 'birds and posts');
  }
  return {
    birds,
    update(car) {
      birds.update(car);
      if (!car || (rings && !rings()) || (!late && Math.abs(car.x - lx) + Math.abs(car.z - lz) < 20)) return;
      lx = car.x; lz = car.z; late = false;
      const R = Math.ceil(NEAR / C), ci = Math.floor(lx / C), cj = Math.floor(lz / C);
      for (let j = cj - R; j <= cj + R; j++) for (let i = ci - R; i <= ci + R; i++) {
        const dx = Math.max(i * C - lx, lx - i * C - C, 0), dz = Math.max(j * C - lz, lz - j * C - C, 0); if (dx * dx + dz * dz > NEAR * NEAR) continue;
        const key = i * 4096 + j; let c = cells.get(key); if (!c) cells.set(key, c = { i, j, state: 0, mesh: null, birds: [] });
        if (c.state === 0) { if (world.ready((i + 0.5) * C, (j + 0.5) * C)) build(c, i, j); else late = true; }
      }
      if (keep?.()) return;                                         // (while lapping they stay)
      for (const [k, c] of cells) {
        const dx = (c.i + 0.5) * C - lx, dz = (c.j + 0.5) * C - lz; if (c.state === 1 || dx * dx + dz * dz < (NEAR + C * 2) * (NEAR + C * 2)) continue;
        if (c.mesh) { group.remove(c.mesh); c.mesh.dispose(); }
        for (const p of c.birds) birds.drop(p);
        cells.delete(k);
      }
    },
    frame: birds.frame,
    info: () => ({ ...birds.info(), cells: cells.size, posts }),
  };
}
