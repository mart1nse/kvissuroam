// The Audru circuit's paint (Pärnu, ?audru=1; Martin 5 Dec 2026: "let's start building it ... Don't build the parts
// you need photos for"): the white edge lines and the blue and white kerbs, where the air photo shows them
// (tools/race/audru-dress.py reads them off the Land Board's photo into audru-dress.json, a point every 2 m).
// Flat strips just over the ground, two meshes in all, built once through the work queue when the car is at the
// circuit. Nothing here stops a car. The start lights, the gantry, the marshal posts, the signs and the stands wait
// for Martin's photos.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import DRESS from './audru-dress.json';

const CENTRE = [20, 220], NEAR = 900;
const STRIPE = 2.5;          // m of a kerb's one colour, as on the photo
// (the kerbs' own colours, already pale: a washed light blue and an off white)
const BLUE = 0x7fb4e6, WHITE = 0xeeeae2, LINE = 0xe6e3dc;

export function createAudru(scene, world) {
  const group = still(new THREE.Group());
  group.name = 'audru';
  scene.add(group);
  let built = false, done = false;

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
    done = true;
  }

  return {
    info: () => ({ built, done, kerbs: DRESS.kerbs.length, lines: DRESS.lines.length }),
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
