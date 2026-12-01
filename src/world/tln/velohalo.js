// The Pirita velodrome's lap marked out (Martin, 1 Dec 2026: "You can start adding the halo tracks ... make an arch with
// the halo filled into it to mark it"): neon lines on the track where its penalties begin (src/race/velorules.js), and
// an arch over the finish line with a sheet of light in it. Pastel everything else (the arch's frame).
//   - cyan along the inside edge (the blue band's inner edge): the car's middle over it is +2 s; a fainter cyan a
//     metre into the turf: past it +5 s
//   - pink along the outside edge (the top of the banking) on the straights only, and a fainter one a metre past it on
//     the lip; in the bends the top is free and has no line
//   - the arch across the home straight at the line (13.45 m past its middle, the air photo's wide white line): two
//     pastel posts, one on the turf and one past the top, a beam, neon tubes round the opening and the sheet of light
//     the cars drive through
// One mesh for the lines (light added to the picture, no shadows), one for the arch's frame and tubes, one for its
// sheet: built once in the velodrome's job, nothing per frame.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { glowTex } from '../../race/decor.js';
import { IN, OUT, se, toXZ, CS, SN, FIN_U, FIN_V0, FIN_V1, STRAIGHT_U, NEAR_M } from '../../race/velorules.js';

const NT = 720;
const CYAN = new THREE.Color(0x2ff3ff), PINK = new THREE.Color(0xff4fd8);

// a point `off` metres outward from edge E at angle t (along the edge's normal, in u, v)
function edgeAt(E, t, off) {
  const r = se(t, E), u = r * Math.cos(t), v = r * Math.sin(t);
  const t2 = t + 1e-3, r2 = se(t2, E), du = r2 * Math.cos(t2) - u, dv = r2 * Math.sin(t2) - v, l = Math.hypot(du, dv);
  // (t rises anticlockwise in u, v: the outward normal is the tangent turned a quarter clockwise)
  return [u + (dv / l) * off, v - (du / l) * off];
}

// height(x, z): the ground with the banking (world.heightAt once the velodrome's bump is in)
export function haloLines(height) {
  const pos = [], col = [], idx = [];
  const W = 0.1;
  // a band along edge E between offsets o (its middle) +- W, coloured by c(t) (black: none, the light is added)
  const band = (E, o, c) => {
    const base = pos.length / 3;
    for (let i = 0; i <= NT; i++) {
      const t = (i / NT) * Math.PI * 2, k = c(t);
      for (const s of [-W, W]) {
        const [u, v] = edgeAt(E, t, o + s), [x, z] = toXZ(u, v);
        pos.push(x, height(x, z) + 0.1, z); col.push(k.r, k.g, k.b);
      }
      if (i) { const a = base + (i - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    }
  };
  const tmp = new THREE.Color();
  const dim = (c, f) => tmp.copy(c).multiplyScalar(f);
  // (the outer lines on the straights only, fading out over the last 4 m)
  const onStraight = (t, E) => { const u = Math.abs(se(t, E) * Math.cos(t)); return Math.max(0, Math.min(1, (STRAIGHT_U - u) / 4)); };
  band(IN, 0.2, () => dim(CYAN, 1));                          // (just on the track: the kerb stones stand on the edge itself)
  band(IN, -NEAR_M, () => dim(CYAN, 0.45));
  band(OUT, 0, (t) => dim(PINK, onStraight(t, OUT)));
  band(OUT, NEAR_M, (t) => dim(PINK, 0.45 * onStraight(t, OUT)));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeBoundingSphere();
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  m.matrixAutoUpdate = false; m.renderOrder = 3; m.name = 'velodrome halo lines';
  return m;
}

// the arch over the line: { frame, sheet, solids }
export function finishArch(height, shadows = true) {
  const V0 = FIN_V0 - 2.6, V1 = FIN_V1 + 1.3;                    // the posts' middles: on the turf, and past the top
  const [ax, az] = toXZ(FIN_U, V0), [bx, bz] = toXZ(FIN_U, V1);
  const ya = height(ax, az), yb = height(bx, bz);
  const top = Math.max(ya, yb) + 5.6;                              // the beam's underside
  const yaw = Math.atan2(-CS, -SN);                                // (a box's x across the track, towards the main building)
  const p = new Parts(), FRAME = 0xe4dcef, CAP = 0xcfc6e0;
  const post = (x, z, y0) => { p.box(0.5, top + 0.75 - y0 + 0.3, 0.5, FRAME, x, (top + 0.75 + y0 - 0.3) / 2, z, yaw); p.box(0.8, 0.12, 0.8, CAP, x, y0 + 0.04, z, yaw); };
  post(ax, az, ya); post(bx, bz, yb);
  const span = V1 - V0, [mx, mz] = toXZ(FIN_U, (V0 + V1) / 2);
  p.box(span + 0.5, 0.75, 0.55, FRAME, mx, top + 0.375, mz, yaw);
  p.box(span + 0.7, 0.08, 0.65, CAP, mx, top + 0.79, mz, yaw);
  // neon tubes round the opening (lit: their own mesh, plain colours)
  const n = new Parts();
  n.box(span - 0.5, 0.07, 0.07, 0x2ff3ff, mx, top - 0.04, mz, yaw);
  n.box(span - 0.5, 0.06, 0.06, 0xff4fd8, mx, top + 0.6, mz, yaw);
  const tube = (x, z, y0) => n.box(0.07, top - y0, 0.07, 0x2ff3ff, x, (top + y0) / 2, z, yaw);
  const [ix, iz] = toXZ(FIN_U, V0 + 0.3), [ox, oz] = toXZ(FIN_U, V1 - 0.3);
  tube(ix, iz, height(ix, iz)); tube(ox, oz, height(ox, oz));
  const frame = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
  frame.castShadow = shadows; frame.receiveShadow = true; frame.matrixAutoUpdate = false; frame.name = 'velodrome arch';
  const tubes = n.mesh(new THREE.MeshBasicMaterial({ vertexColors: true }));
  tubes.matrixAutoUpdate = false;
  frame.add(tubes);
  // the sheet of light: from the track (its banking, across) up to the beam, between the posts' inner faces
  const pos = [], uv = [], idx = [], N = 16, w0 = V0 + 0.3, w1 = V1 - 0.3;
  for (let k = 0; k <= N; k++) {
    const v = w0 + ((w1 - w0) * k) / N, [x, z] = toXZ(FIN_U, v), y = height(x, z) + 0.02;
    pos.push(x, y, z, x, top - 0.05, z); uv.push(k / N, 0, k / N, 1);
    if (k) { const a = (k - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx); g.computeBoundingSphere();
  const tex = glowTex();
  const sheet = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide, opacity: 0.85 }));
  sheet.matrixAutoUpdate = false; sheet.renderOrder = 4; sheet.name = 'velodrome arch light';
  // (the posts are solid; the sheet is light)
  const solids = [[ax, az, ya], [bx, bz, yb]].map(([x, z]) => ({ x, z, yaw, hx: 0.3, hz: 0.3, tall: 8 }));
  return { frame, sheet, tex, solids };
}
