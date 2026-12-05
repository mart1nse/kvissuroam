// The Audru circuit's paint (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it ... Don't build the parts
// you need photos for"): the white edge lines and the blue and white kerbs, where the air photo shows them
// (tools/race/audru-dress.py reads them off the Land Board's photo into audru-dress.json, a point every 2 m).
// Flat strips just over the ground, two meshes in all, built once through the work queue when the car is at the
// circuit. And its walls from the 2024 lidar (tools/race/audru-walls.py): the pit wall as a low concrete wall, the
// black tyre walls as stacks of tyres; those stop a car from the start. The start lights, the gantry, the marshal posts, the signs and the stands wait
// for Martin's photos.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { tyrePile, instanced } from '../tln/culture.js';
import DRESS from './audru-dress.json';

const CENTRE = [20, 220], NEAR = 900;
const STRIPE = 2.5;          // m of a kerb's one colour, as on the photo
// (the kerbs' own colours, already pale: a washed light blue and an off white)
const BLUE = 0x7fb4e6, WHITE = 0xeeeae2, LINE = 0xe6e3dc;
const CONCRETE = 0xcfcbd6, CONCRETE_TOP = 0xdedbe4, TYRE = [0x2b2a31, 0x34333b, 0x24232a];
const PIT_T = 0.3, TYRE_D = 0.62;      // m: the pit wall's thickness, a tyre across

export function createAudru(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false;
  // what stops a car, known at once: a box a wall's stretch between two of its points
  {
    const solids = [];
    for (const w of DRESS.walls || []) {
      for (let j = 0; j + 1 < w.pts.length; j++) {
        const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
        if (len > 6 || len < 0.01) continue;
        solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: len / 2 + 0.05, hz: w.k === 'p' ? PIT_T / 2 : TYRE_D / 2 });
      }
    }
    world.addSolids(solids);
  }

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    // ---- the kerbs: a strip of the kerb's width outward from its inner edge, a colour every STRIPE metres
    {
      const pos = [], col = [], idx = [];
      const cb = new THREE.Color(BLUE), cw = new THREE.Color(WHITE);
      for (const k of DRESS.kerbs) {
        let run = 0;
        for (let j = 0; j + 1 < k.pts.length; j++) {
          const a = k.pts[j], b = k.pts[j + 1], len = Math.hypot(b[0] - a[0], b[1] - a[1]);
          if (len > 6) { run = 0; continue; }       // (a gap in the run)
          const c = Math.floor(run / STRIPE) & 1 ? cw : cb, o = pos.length / 3;
          run += len;
          for (const [q, d] of [[a, -0.05], [a, k.w], [b, -0.05], [b, k.w]]) { const x = q[0] + q[2] * d, z = q[1] + q[3] * d; pos.push(x, h(x, z) + 0.045, z); col.push(c.r, c.g, c.b); }
          idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
        }
        if (jobs.late()) yield;
      }
      group.add(strip(pos, col, idx));
    }
    yield;
    // ---- the white edge lines: 15 cm wide along each run
    {
      const pos = [], col = [], idx = [];
      const c = new THREE.Color(LINE);
      for (const l of DRESS.lines) {
        for (let j = 0; j + 1 < l.length; j++) {
          const a = l[j], b = l[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) continue;
          const nx = -dz / len * 0.075, nz = dx / len * 0.075, o = pos.length / 3;
          for (const [q, s] of [[a, -1], [a, 1], [b, -1], [b, 1]]) { const x = q[0] + nx * s, z = q[1] + nz * s; pos.push(x, h(x, z) + 0.03, z); col.push(c.r, c.g, c.b); }
          idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
        }
        if (jobs.late()) yield;
      }
      group.add(strip(pos, col, idx));
    }
    yield;
    // ---- the pit wall: a low concrete wall, its two faces and its top in one mesh
    {
      const pos = [], col = [], idx = [];
      const side = new THREE.Color(CONCRETE), topc = new THREE.Color(CONCRETE_TOP);
      const quad = (p0, p1, p2, p3, c) => { const o = pos.length / 3; for (const q of [p0, p1, p2, p3]) { pos.push(q[0], q[1], q[2]); col.push(c.r, c.g, c.b); } idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); };
      for (const w of DRESS.walls || []) {
        if (w.k !== 'p') continue;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) continue;
          const nx = -dz / len * PIT_T / 2, nz = dx / len * PIT_T / 2, ya = h(a[0], a[1]), yb = h(b[0], b[1]);
          const al = [a[0] + nx, ya - 0.1, a[1] + nz], ar = [a[0] - nx, ya - 0.1, a[1] - nz], bl = [b[0] + nx, yb - 0.1, b[1] + nz], br = [b[0] - nx, yb - 0.1, b[1] - nz];
          const up = (q, y) => [q[0], y + w.h, q[2]];
          quad(al, bl, up(al, ya), up(bl, yb), side); quad(br, ar, up(br, yb), up(ar, ya), side);
          quad(up(al, ya), up(bl, yb), up(ar, ya), up(br, yb), topc);
        }
        if (jobs.late()) yield;
      }
      if (idx.length) {
        const g = new THREE.BufferGeometry();
        g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
        g.setIndex(idx); g.computeVertexNormals();
        const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
        m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false;
        group.add(m);
      }
    }
    yield;
    // ---- the tyre walls: stacks a tyre apart along each, as high as the lidar found the wall
    {
      const list = [], cols = TYRE.map((c) => new THREE.Color(c));
      let seed = 11;
      const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
      for (const w of DRESS.walls || []) {
        if (w.k !== 't') continue;
        let carry = 0;
        for (let j = 0; j + 1 < w.pts.length; j++) {
          const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], len = Math.hypot(dx, dz);
          if (len > 6 || len < 0.01) { carry = 0; continue; }
          for (let d = carry; d < len; d += TYRE_D) { const x = a[0] + dx * d / len, z = a[1] + dz * d / len; list.push([x, h(x, z) - 0.02, z, rnd() * 6.283, w.h / 0.4, cols[(rnd() * cols.length) | 0]]); }
          carry = (carry - len) % TYRE_D; if (carry < 0) carry += TYRE_D;
        }
        if (jobs.late()) yield;
      }
      const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
      for (const im of instanced(tyrePile(), mat, list, 120)) { im.castShadow = shadows; im.userData.within = 600; group.add(im); yield; }
    }
    done = true;
  }

  return {
    info: () => ({ built, done, kerbs: DRESS.kerbs.length, lines: DRESS.lines.length, walls: (DRESS.walls || []).length }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > NEAR) return;
      if (!world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'audru circuit paint');
    },
  };
}

let mat = null;
function strip(pos, col, idx) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  mat ||= new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const m = new THREE.Mesh(g, mat);
  m.receiveShadow = true; m.matrixAutoUpdate = false;
  return m;
}
