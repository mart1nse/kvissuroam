// Iglupark and the old Noblessner slipway, on the quay between Lennusadam and Noblessner harbour (Martin, 1 Dec 2026:
// "on the other side there is the iglupark", with his Street View shots of May 2024 along the quay). Measured on the
// Land Board's 10 cm air photo (never pasted). Tallinn only.
//   - the sauna pods: black barrels of tarred shingles with rounded ends, a dark door and a round window at one end,
//     each where the air photo has it; the row by the water stands on timber decks;
//   - the old shipyard's crane runway along the gravel walk on its white posts, the blue gantry across it with
//     WELCOME (N) NOBLESSNER, the green IGLUPARK board, the stacked yellow containers by the gate;
//   - the white pavilions with glass roofs and the sail shades between the pods at the south-east end;
//   - the slipway: the steel-grid platform at the quay with its rails and a gabion, the transfer track's two rusty
//     girders running inland, rails across the grass of the old slip;
//   - the tall posts with string lights along the water's edge.
// Built in steps through the work queue when the car comes within 400 m; three small pictures (shingles, the
// gantry's banner, the steel grid) go to the graphics card a step each.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { frame } from '../handbuilt.js';
import { flatPaint } from './culture.js';
import { TALLINN } from '../../city.js';
import * as plant from '../plantings.js';

// the quay's frame: u along it to the south-east, v inland (to the south-west); its origin at the slipway's platform
const F = frame([-6397, 1166], [0.857, 0.514]);
const { at, YAW } = F;
const MID = at(10, 0);
// the pods: the two ends of each (map points) as the air photo has them; deck: on a timber deck (the row by the water)
const PODS = [
  { a: [-6447.8, 1113.8], b: [-6441.2, 1116.2], deck: true }, { a: [-6433.6, 1118.4], b: [-6431.4, 1125.2], deck: true },
  { a: [-6425.4, 1127.0], b: [-6418.6, 1130.0], deck: true }, { a: [-6413.8, 1133.4], b: [-6409.2, 1138.6], deck: true },
  { a: [-6403.6, 1141.0], b: [-6396.4, 1143.6], deck: true }, { a: [-6383.0, 1141.0], b: [-6378.0, 1146.0], deck: true },
  { a: [-6453.2, 1122.8], b: [-6446.2, 1126.6] }, { a: [-6442.4, 1129.0], b: [-6435.6, 1133.0] }, { a: [-6431.4, 1135.8], b: [-6424.6, 1139.6] },
  { a: [-6419.8, 1142.4], b: [-6413.2, 1146.0] }, { a: [-6409.4, 1149.6], b: [-6402.6, 1153.4] }, { a: [-6389.0, 1152.4], b: [-6383.6, 1154.6] },
  { a: [-6379.2, 1163.0], b: [-6373.4, 1166.0] }, { a: [-6380.6, 1172.2], b: [-6375.4, 1174.8] }, { a: [-6365.4, 1165.6], b: [-6360.6, 1167.4] },
  { a: [-6358.0, 1170.8], b: [-6353.0, 1173.2] }, { a: [-6351.0, 1174.4], b: [-6345.0, 1177.0] }, { a: [-6345.0, 1181.4], b: [-6339.0, 1184.0] },
  { a: [-6338.0, 1187.4], b: [-6331.0, 1190.6] }, { a: [-6352.4, 1192.0], b: [-6346.6, 1195.0] },
];
const PAVILIONS = [[-6371.0, 1183.0], [-6353.0, 1188.5]];
const SAILS = [[-6367.0, 1175.5], [-6361.0, 1178.5], [-6356.0, 1181.0], [-6351.0, 1182.5]];
const RUN = { u0: -26, u1: 52, v: 4.6, h: 6.2, step: 13 };            // the crane runway: from, to along u, half its width, height
const GANTRY = 47;                                                    // where the blue gantry crosses
const CONTAINERS = [[57, 9.5, 0], [57, 12.4, 0], [57, 11.0, 1]];      // (u, v, storey)
const LIGHTS = { u0: -6, u1: 20, v: -21.5, step: 6.5 };               // the string-light posts along the water
// the plant in each pod's planter by its door, as the map's leafy lumps (src/world/plantings.js)
if (TALLINN) for (const { a, b } of PODS) {
  const dx = b[0] - a[0], dz = b[1] - a[1], d = Math.hypot(dx, dz), l = Math.max(4.4, d), ux = dx / d, uz = dz / d, e = F.sv(...b)[1] > F.sv(...a)[1] ? 1 : -1;
  const ex = (a[0] + b[0]) / 2 + ux * e * (l / 2 + 0.28), ez = (a[1] + b[1]) / 2 + uz * e * (l / 2 + 0.28);
  plant.shrub(ex + uz * 1.3, ez - ux * 1.3, 0.6, 0.95);
}

export function iglaClear(data) {
  const out = new Set();
  const pod = (x, z) => PODS.some(({ a, b }) => {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), u = ((x - a[0]) * dx + (z - a[1]) * dz) / l, v = (-(x - a[0]) * dz + (z - a[1]) * dx) / l;
    return u > -2.5 && u < l + 2.5 && Math.abs(v) < 3;
  });
  const hit = (x, z) => {
    const [u, v] = F.sv(x, z);
    return pod(x, z) || (u > RUN.u0 - 1 && u < RUN.u1 + 1 && Math.abs(Math.abs(v) - RUN.v) < 1) || (Math.abs(u - CONTAINERS[0][0]) < 7 && v > 7 && v < 15)
      || PAVILIONS.some(([px, pz]) => Math.hypot(x - px, z - pz) < 4.5) || (Math.abs(v - LIGHTS.v) < 1 && u > LIGHTS.u0 - 1 && u < LIGHTS.u1 + 1);
  };
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) if (hit(a[k + 1], a[k + 2])) out.add(`${key}:${k / data.stride}`);
  }
  return out;
}

const rand = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
// weathered grey shingles in rows, each row overlapping the one under it
function paintShingles(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height, r = rand(9), rows = 8, cols = 10;
  g.fillStyle = '#4e4c4a'; g.fillRect(0, 0, W, H);
  for (let j = 0; j < rows; j++) {
    const y = (j * H) / rows, sh = H / rows, o = (j % 2) * (W / cols / 2);
    for (let i = -1; i <= cols; i++) {
      const x = o + (i * W) / cols, w = W / cols - 1, t = 92 + r() * 40;
      g.fillStyle = `rgb(${t + 4},${t + 2},${t})`; g.fillRect(x, y, w, sh - 1);
      g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(x, y + sh - 3, w, 3);
      g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x, y, 2, sh - 2);
    }
  }
}
function paintBanner(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#2b3a5c'; g.fillRect(0, 0, W, H);
  g.strokeStyle = '#e9edf2'; g.lineWidth = Math.max(1, H * 0.04); g.strokeRect(H * 0.06, H * 0.06, W - H * 0.12, H - H * 0.12);
  g.fillStyle = '#eef1f4'; g.textBaseline = 'middle'; g.textAlign = 'center';
  g.font = `700 ${Math.round(H * 0.5)}px "Helvetica Neue", Arial, sans-serif`;
  g.fillText('WELCOME', W * 0.25, H * 0.53); g.fillText('NOBLESSNER', W * 0.74, H * 0.53);
  g.lineWidth = Math.max(1, H * 0.06); g.beginPath(); g.arc(W * 0.475, H * 0.5, H * 0.3, 0, Math.PI * 2); g.stroke();
  g.font = `700 ${Math.round(H * 0.36)}px "Helvetica Neue", Arial, sans-serif`; g.fillText('N', W * 0.475, H * 0.53);
}
function paintBoard(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#4f6b55'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#e9eee6'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `700 ${Math.round(W * 0.1)}px "Helvetica Neue", Arial, sans-serif`;
  g.fillText('SAUNAD / MAJUTUS', W / 2, H * 0.1); g.fillText('KONTORID / BAARID', W / 2, H * 0.18);
  g.fillStyle = '#7fb0cf'; g.fillRect(W * 0.08, H * 0.3, W * 0.84, H * 0.18);
  g.fillStyle = '#dfe7ef'; g.fillRect(W * 0.08, H * 0.36, W * 0.84, H * 0.03);
  g.fillStyle = '#e9eee6'; g.font = `700 ${Math.round(W * 0.12)}px "Helvetica Neue", Arial, sans-serif`;
  g.fillText('IGLUPARK', W / 2, H * 0.86);
  for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(233,238,230,0.5)'; g.fillRect(W * 0.15, H * (0.56 + k * 0.05), W * 0.7, H * 0.012); }
}
function paintGrid(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.fillStyle = '#8b9095'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#4a4f54';
  for (let i = 0; i < 16; i++) g.fillRect((i * W) / 16, 0, Math.max(1, W / 64), H);
  for (let j = 0; j < 4; j++) g.fillRect(0, (j * H) / 4, W, Math.max(1, H / 40));
}

export function createIglupark(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  // the old slipway field inland of the crane runway is rough grass over rails with a few young trees, not a wood
  world.addClearing({ bushes: true, test: (x, z) => { const [u, v] = F.sv(x, z); if (u < -36 || u > 54 || v < 5 || v > 88) return false; return ((Math.floor(x * 0.7) * 73856093) ^ (Math.floor(z * 0.7) * 19349663)) % 9 !== 0; } });

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    const s = paintScale(), texs = [];
    const tex = (w, h, paint, rep) => {
      const cv = document.createElement('canvas');
      cv.width = Math.max(8, Math.round(w * s)); cv.height = Math.max(8, Math.round(h * s));
      paint(cv);
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
      if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      texs.push(t);
      return t;
    };
    const p = new Parts(), solids = [];
    const B = (u, v, w, h, d, hex, y, yaw = YAW) => { const [x, z] = at(u, v); p.box(w, h, d, hex, x, (y ?? gy(x, z)) + h / 2, z, yaw); };

    // ---- the pods: one barrel shape, each pod its own length and direction
    const shingles = tex(128, 128, paintShingles, true);
    shingles.repeat.set(6, 3);
    yield;
    {
      const R = 1.45, geo = new THREE.CapsuleGeometry(R, 1, 6, 14).rotateZ(Math.PI / 2);   // along x, 1 m between the domes
      geo.scale(1, 1.05, 1);
      const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ map: shingles }), PODS.length);
      const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), sc = new THREE.Vector3(), ps = new THREE.Vector3();
      PODS.forEach(({ a, b, deck }, k) => {
        const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.max(4.4, Math.hypot(dx, dz)), cx = (a[0] + b[0]) / 2, cz = (a[1] + b[1]) / 2;
        const yaw = Math.atan2(-dz, dx), g = gy(cx, cz) + (deck ? 0.35 : 0);
        ps.set(cx, g + 1.05, cz); q.setFromAxisAngle(up, yaw); sc.set(l / (1 + 2 * R), 1, 1);
        im.setMatrixAt(k, m.compose(ps, q, sc));
        const ux = dx / Math.hypot(dx, dz), uz = dz / Math.hypot(dx, dz);
        // the door at the end nearer the walk (larger v), a round window over it, a step
        const [, va] = F.sv(...a), [, vb] = F.sv(...b), e = vb > va ? 1 : -1, ex = cx + ux * e * (l / 2 - 0.12), ez = cz + uz * e * (l / 2 - 0.12);
        p.box(0.12, 1.85, 0.85, 0x3a4148, ex, g + 0.95, ez, yaw);
        p.box(0.14, 0.05, 0.95, 0x8b8f93, ex, g + 1.9, ez, yaw);
        p.add(new THREE.CylinderGeometry(0.2, 0.2, 0.06, 10).rotateZ(Math.PI / 2), 0xb9c7cf, ex + ux * e * 0.04, g + 1.55, ez + uz * e * 0.04, yaw);
        p.box(0.6, 0.18, 1.2, 0x9b7b58, ex + ux * e * 0.4, g + 0.09, ez + uz * e * 0.4, yaw);
        if (deck) p.box(l + 1.6, 0.35, 3.8, 0xa58a66, cx, g - 0.175, cz, yaw);
        else p.box(l + 0.4, 0.3, 3.0, 0xcfc8ba, cx, g + 0.0, cz, yaw);   // its concrete footing
        // a firewood box and a planter beside the door
        const sx = -uz, sz = ux;
        p.box(0.9, 0.8, 0.6, 0x6b5440, ex + ux * e * 0.4 + sx * 1.3, g + 0.4, ez + uz * e * 0.4 + sz * 1.3, yaw);
        p.box(0.5, 0.5, 0.5, 0x3d3a36, ex + ux * e * 0.4 - sx * 1.3, g + 0.25, ez + uz * e * 0.4 - sz * 1.3, yaw);
        solids.push({ x: cx, z: cz, yaw, hx: l / 2, hz: deck ? 1.9 : 1.5, tall: 2.6 });
      });
      im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere();
      im.castShadow = shadows; im.receiveShadow = true; im.matrixAutoUpdate = false;
      group.add(im);
    }
    yield 'frame';
    jobs.upload(shingles);
    yield;

    // ---- the crane runway: white posts in pairs, the two beams, the blue gantry with its banner
    const W = 0xe8e6e0;
    for (let u = RUN.u0; u <= RUN.u1 + 0.1; u += RUN.step) for (const v of [-RUN.v, RUN.v]) {
      B(u, v, 0.45, RUN.h, 0.45, W);
      const [x, z] = at(u, v); solids.push({ x, z, yaw: YAW, hx: 0.3, hz: 0.3 });
    }
    for (const v of [-RUN.v, RUN.v]) {
      const [x, z] = at((RUN.u0 + RUN.u1) / 2, v), g = gy(x, z);
      p.box(RUN.u1 - RUN.u0 + 0.6, 0.7, 0.5, W, x, g + RUN.h + 0.35, z, YAW);
      p.box(RUN.u1 - RUN.u0 + 0.6, 0.1, 0.8, 0xd5d3cc, x, g + RUN.h + 0.75, z, YAW);
      // the lattice under the beam: short diagonals
      for (let u = RUN.u0 + 1; u < RUN.u1 - 0.5; u += 2.2) {
        const [dx, dz] = at(u + 1.1, v);
        p.add(new THREE.BoxGeometry(2.4, 0.08, 0.08).rotateZ(((Math.floor((u - RUN.u0) / 2.2) % 2) ? 1 : -1) * 0.38), 0xdcdad3, dx, g + RUN.h - 0.4, dz, YAW);
      }
      p.box(RUN.u1 - RUN.u0, 0.1, 0.1, 0xdcdad3, x, g + RUN.h - 0.85, z, YAW);
    }
    // the string of bulbs sagging between the beams' posts
    const bulbs = new Parts();
    for (let u = RUN.u0; u < RUN.u1; u += 0.9) {
      const t = ((u - RUN.u0) % RUN.step) / RUN.step, [x, z] = at(u, -RUN.v + 0.3), g = gy(x, z);
      bulbs.add(new THREE.SphereGeometry(0.07, 5, 4), 0xfff1c9, x, g + RUN.h - 0.9 - Math.sin(t * Math.PI) * 1.1, z);
    }
    // the gantry: blue truss across the walk, the hoist hanging from it, the banner on its south-east face
    {
      const blue = 0x3d5a8f;
      for (const v of [-RUN.v - 1.5, RUN.v + 1.5]) B(GANTRY, v, 0.4, RUN.h + 1.8, 0.4, blue);
      const [x, z] = at(GANTRY, 0), g = gy(x, z);
      p.box(0.5, 0.5, 2 * RUN.v + 4, blue, x, g + RUN.h + 1.6, z, YAW);
      p.box(0.4, 0.4, 2 * RUN.v + 4, blue, x, g + RUN.h + 0.2, z, YAW);
      for (let v = -RUN.v - 1.2; v < RUN.v + 1.2; v += 1.3) {
        const [tx, tz] = at(GANTRY, v + 0.65);
        p.add(new THREE.BoxGeometry(0.08, 1.75, 0.08).rotateX(((Math.round(v * 10) % 2) ? 1 : -1) * 0.6), blue, tx, g + RUN.h + 0.9, tz, YAW);
      }
      // the hoist: a yellow block on its chains
      const [hx, hz] = at(GANTRY - 0.4, 1.5);
      p.box(0.7, 0.8, 0.6, 0xd8a640, hx, g + RUN.h - 0.6, hz, YAW);
      p.box(0.04, 1.0, 0.04, 0x55585c, hx, g + RUN.h + 0.3, hz, YAW);
      solids.push(...[-RUN.v - 1.5, RUN.v + 1.5].map((v) => { const [sx, sz] = at(GANTRY, v); return { x: sx, z: sz, yaw: YAW, hx: 0.3, hz: 0.3 }; }));
    }
    yield;
    // ---- the yellow containers by the gate, the green board, white fences
    for (const [u, v, st] of CONTAINERS) {
      const [x, z] = at(u, v), g = gy(x, z) + st * 2.6;
      p.box(12.2, 2.6, 2.45, 0xe0b23c, x, g + 1.3, z, YAW);
      for (let k = -5.8; k <= 5.8; k += 0.6) { const [rx, rz] = at(u + k, v - 1.25); p.box(0.08, 2.4, 0.06, 0xc99c2f, rx, g + 1.3, rz, YAW); }
      p.box(12.2, 0.1, 2.5, 0xb88f30, x, g + 2.62, z, YAW);
    }
    { const [x, z] = at(57, 11); solids.push({ x, z, yaw: YAW, hx: 6.1, hz: 2.6, tall: 5.2 }); }
    // the white fence of diagonal boards along the gate's north side
    for (let k = 0; k < 4; k++) {
      const u = GANTRY - 9 + k * 2.1, [x, z] = at(u, -RUN.v - 2.2), g = gy(x, z);
      p.box(2.0, 1.3, 0.1, 0xefefeb, x, g + 0.65, z, YAW);
      for (let j = 0; j < 5; j++) { const [dx, dz] = at(u - 0.8 + j * 0.4, -RUN.v - 2.27); p.add(new THREE.BoxGeometry(0.06, 1.4, 0.04).rotateZ(0.7), 0x5b5e63, dx, g + 0.65, dz, YAW); }
    }
    yield;

    // ---- the pavilions (white frames, glass roofs) and the sail shades
    for (const [x, z] of PAVILIONS) {
      const g = gy(x, z);
      p.box(6.4, 0.25, 4.8, 0xd8d2c6, x, g + 0.12, z, YAW);
      for (const [a, b] of [[-3, -2.2], [3, -2.2], [-3, 2.2], [3, 2.2], [0, -2.2], [0, 2.2]]) {
        p.box(0.18, 2.9, 0.18, 0xf2f1ec, x + Math.cos(YAW) * a + Math.sin(YAW) * b, g + 1.7, z - Math.sin(YAW) * a + Math.cos(YAW) * b, YAW);
      }
      p.box(6.6, 0.22, 5.0, 0xf2f1ec, x, g + 3.2, z, YAW);
      p.box(6.2, 0.05, 4.6, 0x9fb3bd, x, g + 3.33, z, YAW);
      // the railing of diagonal laths round its open sides
      p.box(6.2, 0.9, 0.06, 0xf0efea, x + Math.sin(YAW) * 2.2, g + 0.7, z + Math.cos(YAW) * 2.2, YAW);
      p.box(6.2, 0.9, 0.06, 0xf0efea, x - Math.sin(YAW) * 2.2, g + 0.7, z - Math.cos(YAW) * 2.2, YAW);
      solids.push({ x, z, yaw: YAW, hx: 3.2, hz: 2.4, tall: 3.3 });
    }
    {
      const pos = [], idx = [];
      SAILS.forEach(([x, z], k) => {
        const g = gy(x, z), r = 2.8, a0 = YAW + k * 0.9, o = pos.length / 3;
        for (let i = 0; i < 3; i++) { const a = a0 + (i * Math.PI * 2) / 3; pos.push(x + Math.cos(a) * r, g + (i ? 3.0 : 3.9), z + Math.sin(a) * r); }
        idx.push(o, o + 1, o + 2);
        for (let i = 0; i < 3; i++) { const a = a0 + (i * Math.PI * 2) / 3; p.box(0.1, i ? 3.0 : 3.9, 0.1, 0x8e9296, x + Math.cos(a) * r, g + (i ? 1.5 : 1.95), z + Math.sin(a) * r); }
      });
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setIndex(idx); geo.computeVertexNormals();
      const sm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: 0xf3f0e8, side: THREE.DoubleSide }));
      sm.castShadow = shadows; sm.matrixAutoUpdate = false; group.add(sm);
    }
    yield;

    // ---- the slipway: the steel-grid platform at the quay, its railing, the transfer track's girders inland
    const grid = tex(128, 64, paintGrid, true);
    grid.repeat.set(3, 3);
    {
      const [x, z] = at(0, 0), g = gy(x, z) + 0.12, pos = [], uv = [];
      for (const [u, v] of [[-5, -4], [5, -4], [5, 4], [-5, 4]]) { const [px, pz] = at(u, v); pos.push(px, g, pz); uv.push((u + 5) / 10, (v + 4) / 8); }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex([0, 2, 1, 0, 3, 2]); geo.computeVertexNormals();
      if (geo.attributes.normal.getY(0) < 0) geo.setIndex([0, 1, 2, 0, 2, 3]);
      geo.computeVertexNormals();
      const gm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: grid, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
      gm.receiveShadow = true; gm.matrixAutoUpdate = false; group.add(gm);
      // the rusty frame round it and the galvanised railing on its inland side
      B(0, -4.1, 10.4, 0.25, 0.3, 0x7d4b36, g - 0.12);
      B(0, 4.1, 10.4, 0.25, 0.3, 0x7d4b36, g - 0.12);
      for (let u = -4.5; u <= 4.6; u += 1.5) B(u, 4.4, 0.06, 1.0, 0.06, 0xa9aeb2, g);
      B(0, 4.4, 9.2, 0.06, 0.06, 0xa9aeb2, g + 1.0);
      B(0, 4.4, 9.2, 0.05, 0.05, 0xa9aeb2, g + 0.5);
      // the gabion and the arrow disc
      B(2.5, -1.5, 1.1, 1.0, 1.1, 0x8c8a85, g);
      const [ax, az] = at(-1.5, 0.5); p.add(new THREE.CylinderGeometry(0.9, 0.9, 0.02, 16), 0xe5e5e1, ax, g + 0.01, az);
      const [cx, cz] = at(2.5, -1.5); solids.push({ x: cx, z: cz, yaw: YAW, hx: 0.6, hz: 0.6 });
    }
    // the transfer track: two girders running inland, sleepers across them now and then
    for (const du of [-3.0, 3.0]) {
      const [x, z] = at(du, 40), g = gy(x, z);
      p.box(0.9, 0.45, 72, 0x7a4a35, x, g + 0.2, z, YAW);
      p.box(0.3, 0.08, 72, 0x5e3a2c, x, g + 0.47, z, YAW);
    }
    for (let v = 6; v < 76; v += 4) B(0, v, 7.0, 0.15, 0.5, 0x6d4a37);
    // the information board by the platform and the IGLUPARK board by the gate
    const board = tex(96, 160, paintBoard, false);
    {
      const boardAt = [[-4, 7.5], [GANTRY - 4, -RUN.v - 1.2]], pos = [], uv = [], idx = [];
      for (const [u, v] of boardAt) {
        const [x, z] = at(u, v), g = gy(x, z);
        B(u - 0.65, v, 0.12, 2.6, 0.12, 0x3f4c43); B(u + 0.65, v, 0.12, 2.6, 0.12, 0x3f4c43);
        const o = pos.length / 3, w = 1.2, y0 = g + 0.55, y1 = g + 2.55;
        const [lx, lz] = at(u - w / 2, v + 0.08), [rx, rz] = at(u + w / 2, v + 0.08);
        pos.push(rx, y0, rz, lx, y0, lz, lx, y1, lz, rx, y1, rz); uv.push(0, 0, 1, 0, 1, 1, 0, 1);
        idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
        p.box(w + 0.1, 2.1, 0.06, 0x3f4c43, x, y0 + 1.0, z, YAW);
        solids.push({ x, z, yaw: YAW, hx: 0.75, hz: 0.2 });
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.setIndex(idx); geo.computeVertexNormals();
      const bm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: board, side: THREE.DoubleSide }));
      bm.matrixAutoUpdate = false; group.add(bm);
    }
    yield 'frame';
    jobs.upload(grid);
    yield 'frame';
    jobs.upload(board);
    yield;

    // ---- the posts with string lights along the water
    for (let u = LIGHTS.u0; u <= LIGHTS.u1 + 0.1; u += LIGHTS.step) {
      B(u, LIGHTS.v, 0.2, 4.6, 0.2, 0xb8ac98);
      const [x, z] = at(u, LIGHTS.v); solids.push({ x, z, yaw: YAW, hx: 0.15, hz: 0.15 });
      if (u + LIGHTS.step > LIGHTS.u1 + 0.1) break;
      for (let k = 1; k < 8; k++) {
        const t = k / 8, [bx, bz] = at(u + t * LIGHTS.step, LIGHTS.v), g = gy(bx, bz);
        bulbs.add(new THREE.SphereGeometry(0.08, 5, 4), 0xfff1c9, bx, g + 4.4 - Math.sin(t * Math.PI) * 0.9, bz);
      }
    }
    // the railing along the edge between the posts
    { const [x, z] = at((LIGHTS.u0 + LIGHTS.u1) / 2, LIGHTS.v + 0.4), g = gy(x, z); p.box(LIGHTS.u1 - LIGHTS.u0, 0.08, 0.08, 0xb8ac98, x, g + 1.05, z, YAW); p.box(LIGHTS.u1 - LIGHTS.u0, 0.08, 0.08, 0xb8ac98, x, g + 0.55, z, YAW); }
    yield;

    // ---- the banner on the gantry
    const banner = tex(512, 64, paintBanner, false);
    {
      const [x, z] = at(GANTRY + 0.35, 0), g = gy(x, z), half = 4.2, y0 = g + RUN.h + 0.5, y1 = g + RUN.h + 1.55;
      const [lx, lz] = at(GANTRY + 0.35, -half), [rx, rz] = at(GANTRY + 0.35, half);
      const geo = new THREE.BufferGeometry();
      // seen from the south-east (larger u): left is -v
      geo.setAttribute('position', new THREE.Float32BufferAttribute([lx, y0, lz, rx, y0, rz, rx, y1, rz, lx, y1, lz], 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
      geo.setIndex([0, 1, 2, 0, 2, 3]); geo.computeVertexNormals();
      const bm = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: banner, side: THREE.DoubleSide }));
      bm.matrixAutoUpdate = false; group.add(bm);
      p.box(0.12, 1.15, 8.6, 0x2b3a5c, x - Math.cos(YAW) * 0.05, (y0 + y1) / 2, z + Math.sin(YAW) * 0.05, YAW);
    }
    yield 'frame';
    jobs.upload(banner);
    yield;

    // ---- the slip's rails across the grass, flat on the ground
    {
      const fp = flatPaint(gy, 0.03);
      for (let v = 10; v <= 58; v += 6) for (const dv of [-0.75, 0.75]) {
        const a = at(-45, v + dv - 0.07), b = at(-4, v + dv - 0.07), c = at(-4, v + dv + 0.07), d = at(-45, v + dv + 0.07);
        fp.quad(a, b, c, d, 0x84604c, 10);
        const a2 = at(4, v + dv - 0.07), b2 = at(40, v + dv - 0.07), c2 = at(40, v + dv + 0.07), d2 = at(4, v + dv + 0.07);
        fp.quad(a2, b2, c2, d2, 0x84604c, 9);
        if (jobs.late()) yield;
      }
      group.add(fp.mesh());
    }

    const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    const pm = p.mesh(mat);
    if (pm) { pm.castShadow = shadows; pm.receiveShadow = true; pm.matrixAutoUpdate = false; group.add(pm); }
    const lm = bulbs.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }));
    if (lm) { lm.matrixAutoUpdate = false; group.add(lm); }
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 400 || !world.ready(...MID) || !world.ready(-6450, 1120) || !world.ready(-6340, 1200) || !world.ready(...at(0, 70))) return;
      built = true;
      jobs.add(build, 'iglupark');
    },
  };
}
