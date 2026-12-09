// Orange barrier net on wooden stakes at the Audru rallycross (Martin 9 Dec 2026: "find a few very logcial places where to
// add a few strips of this orange rollabel "fencing" net. wooden sticks (do not have to be perfectly veritcal and on same
// heightds) and the net in between", his photo of a building site's orange plastic mesh).
//
// Where, as a club would put it up on a race day: round the head of the drain ditch south of the pond (by the circuit's
// straight, an open trench in the grass); along the pond's east shore where the course runs 7 m from it (3 m back from
// the water); and a spectators' line outside the top bend, 8 m past the gravel, in two pieces with a way through.
//
// Stakes 4.5 cm square, 1.15-1.45 m out of the ground, about 2.6 m apart, each leaning its own few degrees; the net about
// a metre tall, tied a little lower or higher on each stake, sagging between them and bellied by the wind. Its mesh is a
// 64 px picture of four holes (rounded, 7 x 8 cm) repeated: close by the holes are cut out (alphaTest), from afar the
// picture's smaller copies blend it into a see-through orange band, as the far end of his photo.
//
// A car that runs into a span pushes it over: its two stakes fall away from the car (most of the way down, in a third of
// a second) and the net between them lies along the ground; the spans beside them hang down to the fallen stakes. A
// little speed is lost, nothing more (it is a plastic net). reset() stands everything up again (the garage, a new place).
// Two draw calls: the stakes instanced, the net one mesh (moved only while something falls).
import * as THREE from 'three';
import { keepColour } from '../pastel.js';

// the strips: [x, z] along the ground (the game's frame), corner: a stake at every point (else spread evenly along)
export const STRIPS = [
  { name: 'ditch', corner: true, pts: [[169.0, 84.5], [169.4, 95.9], [172.4, 96.4], [175.6, 95.7], [175.7, 84.5]] },
  { name: 'pond shore', pts: [[152.4, -65.0], [152.7, -62.2], [153.1, -59.0], [153.4, -55.9], [153.8, -52.7], [154.2, -49.6], [154.0, -45.4], [153.5, -42.4], [153.1, -39.4], [152.6, -36.4], [151.3, -32.4]] },
  { name: 'top bend east', pts: [[198.3, -108.7], [196.5, -111.8], [194.0, -114.6], [191.4, -117.2], [189.1, -120.1], [186.8, -123.5], [183.9, -126.6], [180.4, -128.8]] },
  { name: 'top bend west', pts: [[170.5, -132.9], [167.1, -134.6], [163.5, -136.0], [159.4, -136.6], [153.9, -136.3], [150.2, -135.8], [145.6, -135.8], [140.0, -135.2], [136.1, -134.2]] },
];
const GAP = 2.6;                  // m between stakes, about
const SECTION = 0.045;            // m, a stake's side
const FOOT = 0.25;                // m of it in the ground
const NET_UP = [1.0, 1.08];       // m, the net's top on a stake (as tied)
const NET_LOW = [0.02, 0.12];     // m, its bottom edge above the ground
const COLS = 6;                   // columns of a span's sheet
const CELL = [0.09, 0.1];         // m, one hole and its strands
const FALL_T = 0.35;              // s, a stake going over
// (a sun-bleached orange, softer than a new net's (OKLab chroma 0.13 against about 0.19), kept past the pastel pass: at the
// pastel's 0.05 it read as salmon pink, not as the orange net he asked for)
const NET_COLOUR = '#ee9a55';
const STAKE_COLOUR = 0xc4a578;   // weathered pine (kept: the pastel pass and the pink light made it mauve)
keepColour(NET_COLOUR, STAKE_COLOUR);
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

// the mesh: four holes on 64 px, strands orange, holes see-through
function netPicture() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  g.fillStyle = '#fff';
  g.fillRect(0, 0, 64, 64);
  g.globalCompositeOperation = 'destination-out';
  for (const ox of [0, 32]) for (const oy of [0, 32]) {
    g.beginPath();
    g.roundRect(ox + 5, oy + 4.5, 22, 23, 6);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

// the stakes and spans along the strips, from a seed (the same every time)
export function netLayout(groundY) {
  let sd = 917;
  const r = () => ((sd = (Math.imul(sd, 1103515245) + 12345) >>> 0) / 4294967296);
  const stakes = [], spans = [];
  for (const s of STRIPS) {
    const at = [];
    if (s.corner) {
      for (let k = 0; k < s.pts.length; k++) {
        at.push(s.pts[k]);
        if (k === s.pts.length - 1) break;
        const [ax, az] = s.pts[k], [bx, bz] = s.pts[k + 1], n = Math.max(1, Math.round(Math.hypot(bx - ax, bz - az) / GAP));
        for (let j = 1; j < n; j++) { const t = (j + (r() - 0.5) * 0.25) / n; at.push([ax + (bx - ax) * t, az + (bz - az) * t]); }
      }
    } else {
      // (evenly along the whole line, each a little off)
      const cum = [0];
      for (let k = 1; k < s.pts.length; k++) cum.push(cum[k - 1] + Math.hypot(s.pts[k][0] - s.pts[k - 1][0], s.pts[k][1] - s.pts[k - 1][1]));
      const len = cum[cum.length - 1], n = Math.max(1, Math.round(len / GAP));
      for (let j = 0; j <= n; j++) {
        const d = Math.min(len, Math.max(0, (len * j) / n + (j && j < n ? (r() - 0.5) * 0.5 : 0)));
        let k = 1;
        while (k < cum.length - 1 && cum[k] < d) k++;
        const t = (d - cum[k - 1]) / (cum[k] - cum[k - 1] || 1), [ax, az] = s.pts[k - 1], [bx, bz] = s.pts[k];
        at.push([ax + (bx - ax) * t, az + (bz - az) * t]);
      }
    }
    const first = stakes.length;
    for (const [x, z] of at) {
      // (leaning its own way: mostly a few degrees, now and then more)
      const tilt = (r() < 0.2 ? 5 + r() * 6 : r() * 4.5) * (Math.PI / 180), dir = r() * Math.PI * 2;
      const up = new THREE.Vector3(Math.sin(tilt) * Math.cos(dir), Math.cos(tilt), Math.sin(tilt) * Math.sin(dir));
      stakes.push({
        x, z, y: groundY(x, z) - 0.02, len: 1.15 + r() * 0.3, spin: r() * Math.PI, shade: 0.82 + r() * 0.3,
        top: NET_UP[0] + r() * (NET_UP[1] - NET_UP[0]), low: NET_LOW[0] + r() * (NET_LOW[1] - NET_LOW[0]),
        up0: up, up1: up.clone(), up: up.clone(), t: 1, down: false,
      });
    }
    for (let k = first; k < stakes.length - 1; k++) {
      const a = stakes[k], b = stakes[k + 1], dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz);
      spans.push({ a: k, b: k + 1, l, tx: dx / l, tz: dz / l, nx: -dz / l, nz: dx / l, sag: 0.04 + r() * 0.08, belly: (r() - 0.5) * 0.14, down: false, strip: s.name });
    }
  }
  return { stakes, spans };
}

export function createNets({ group, groundY, shadows = true }) {
  const { stakes, spans } = netLayout(groundY);

  // the stakes: one instanced box, its foot in the ground (it leans from there)
  const sg = new THREE.BoxGeometry(SECTION, 1, SECTION);
  sg.translate(0, 0.5, 0);
  const sm = new THREE.InstancedMesh(sg, new THREE.MeshLambertMaterial({ color: STAKE_COLOUR }), stakes.length);
  sm.name = 'rallycross net stakes';
  sm.castShadow = shadows; sm.receiveShadow = false;
  const col = new THREE.Color();
  stakes.forEach((s, i) => sm.setColorAt(i, col.setRGB(s.shade, s.shade * (0.96 + (i % 3) * 0.02), s.shade * 0.94)));
  const Y = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion(), qs = new THREE.Quaternion(), m4 = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  const putStake = (i) => {
    const s = stakes[i];
    q.setFromUnitVectors(Y, s.up).multiply(qs.setFromAxisAngle(Y, s.spin));
    m4.compose(v.set(s.x, s.y - FOOT, s.z), q, sc.set(1, s.len + FOOT, 1));
    sm.setMatrixAt(i, m4);
  };
  stakes.forEach((_, i) => putStake(i));

  // the net: a sheet of COLS columns a span, its own corners (UVs from the standing net: the holes stretch as it falls)
  const vn = spans.length * (COLS + 1) * 2;
  const pos = new Float32Array(vn * 3), uv = new Float32Array(vn * 2), idx = [];
  let along = 0;
  spans.forEach((sp, k) => {
    const o = k * (COLS + 1) * 2;
    for (let c = 0; c <= COLS; c++) {
      const u = (along + (sp.l * c) / COLS) / (CELL[0] * 2);
      uv.set([u, 0, u, 1 / (CELL[1] * 2)], (o + c * 2) * 2);
      if (c) { const p = o + (c - 1) * 2; idx.push(p, p + 2, p + 1, p + 1, p + 2, p + 3); }
    }
    along += sp.l;
  });
  const ng = new THREE.BufferGeometry();
  ng.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  ng.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  ng.setIndex(idx);
  const nm = new THREE.Mesh(ng, new THREE.MeshLambertMaterial({ map: netPicture(), color: NET_COLOUR, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide }));
  nm.name = 'rallycross net';
  nm.castShadow = false; nm.receiveShadow = true;
  // (where a stake holds the net, h up it)
  const tie = (s, h, out) => out.set(s.x + s.up.x * (h + FOOT), s.y - FOOT + s.up.y * (h + FOOT), s.z + s.up.z * (h + FOOT));
  const A = new THREE.Vector3(), B = new THREE.Vector3(), a0 = new THREE.Vector3(), b0 = new THREE.Vector3();
  function shape(k) {
    const sp = spans[k], a = stakes[sp.a], b = stakes[sp.b], o = k * (COLS + 1) * 2;
    tie(a, a.top, A); tie(b, b.top, B);
    tie(a, a.low, a0); tie(b, b.low, b0);
    // (a fallen span: its sheet lies flatter, its middle on the ground)
    const lie = sp.down ? 1 : 0;
    for (let c = 0; c <= COLS; c++) {
      const t = c / COLS, w = 4 * t * (1 - t);
      const gx = a.x + (b.x - a.x) * t, gz = a.z + (b.z - a.z) * t, gy = groundY(gx, gz);
      let tx = A.x + (B.x - A.x) * t + sp.nx * sp.belly * w, tz = A.z + (B.z - A.z) * t + sp.nz * sp.belly * w;
      let ty = A.y + (B.y - A.y) * t - sp.sag * w;
      const bx = a0.x + (b0.x - a0.x) * t + sp.nx * sp.belly * w * 0.4, bz = a0.z + (b0.z - a0.z) * t + sp.nz * sp.belly * w * 0.4;
      let by = Math.max(gy + 0.01, a0.y + (b0.y - a0.y) * t);
      if (lie) ty = Math.max(gy + 0.05, ty - 0.25 * w);
      ty = Math.max(gy + 0.04, ty);
      pos.set([bx, by, bz, tx, ty, tz], (o + c * 2) * 3);
    }
  }
  spans.forEach((_, k) => shape(k));
  ng.computeVertexNormals();
  ng.computeBoundingSphere();
  ng.boundingSphere.radius += 2;
  nm.userData.within = 400;
  sm.userData.within = 400;
  group.add(sm, nm);

  // what a car is near: each strip's box
  const boxes = STRIPS.map((s) => {
    const xs = s.pts.map((p) => p[0]), zs = s.pts.map((p) => p[1]);
    return { name: s.name, x0: Math.min(...xs) - 8, x1: Math.max(...xs) + 8, z0: Math.min(...zs) - 8, z1: Math.max(...zs) + 8 };
  });
  const near = (x, z) => boxes.some((b) => x > b.x0 && x < b.x1 && z > b.z0 && z < b.z1);

  let moving = false;
  // knock span k over, away from a car going (vx, vz)
  function knock(k, vx, vz) {
    const sp = spans[k];
    sp.down = true;
    const side = Math.sign(vx * sp.nx + vz * sp.nz) || 1, s = Math.hypot(vx, vz) || 1;
    // (away from the car, a little the car's way along the line)
    let fx = sp.nx * side * 0.8 + (vx / s) * 0.35, fz = sp.nz * side * 0.8 + (vz / s) * 0.35;
    const fl = Math.hypot(fx, fz); fx /= fl; fz /= fl;
    for (const i of [sp.a, sp.b]) {
      const st = stakes[i];
      if (st.down) continue;
      const ang = (58 + Math.random() * 22) * (Math.PI / 180);
      st.up0.copy(st.up); st.up1.set(fx * Math.sin(ang), Math.cos(ang), fz * Math.sin(ang)).normalize();
      st.t = 0; st.down = true;
    }
    moving = true;
  }

  // does a car (x, z, fx, fz forward, hl, hw) reach span k's line between its stakes
  function reaches(k, c) {
    const sp = spans[k], a = stakes[sp.a];
    const dx = c.x - a.x, dz = c.z - a.z, along = dx * sp.tx + dz * sp.tz, across = dx * sp.nx + dz * sp.nz;
    const fn = Math.abs(c.fx * sp.nx + c.fz * sp.nz), ft = Math.abs(c.fx * sp.tx + c.fz * sp.tz);
    const exN = c.hl * fn + c.hw * ft, exT = c.hl * ft + c.hw * fn;      // (the car's reach across the line and along it)
    return Math.abs(across) < exN + 0.05 && along > -exT + 0.2 && along < sp.l + exT - 0.2;
  }
  const pose = { x: 0, z: 0, fx: 0, fz: 0, hl: 2.3, hw: 0.95 };
  function test(x, z, y, yaw, vx, vz, hl, hw) {
    if (!near(x, z) || Math.hypot(vx, vz) < 0.8) return 0;
    Object.assign(pose, { x, z, fx: Math.sin(yaw), fz: -Math.cos(yaw), hl, hw });
    let m = 0;
    for (let k = 0; k < spans.length; k++) {
      const sp = spans[k];
      if (sp.down || !reaches(k, pose)) continue;
      if (Math.abs(y - groundY(x, z)) > 2.2) continue;     // (flying over it)
      knock(k, vx, vz); m++;
    }
    return m;
  }

  const last = new Map();
  // car: our own (vx along, vy across, in its own axes); others: [{ id, x, z, yaw }] drawn now, or null
  function update(car, dt, others = null) {
    dt = Math.min(dt || 0.016, 0.05);
    if (car) {
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      const m = test(car.x, car.z, car.y, car.yaw, car.vx * fx + car.vy * rx, car.vx * fz + car.vy * rz, car.halfLen || 2.3, car.halfWid || 0.95);
      if (m) {
        const f = Math.pow(0.985, m);
        car.vx *= f; car.vy *= f;
        car.jolt = Math.max(car.jolt || 0, 0.12);
        car.netHit = (car.netHit || 0) + m;              // (for the tests)
      }
    }
    if (others && dt > 0) {
      for (const o of others) {
        if (o.x == null || !near(o.x, o.z)) { last.delete(o.id); continue; }
        const was = last.get(o.id);
        if (was) {
          const vx = (o.x - was.x) / dt, vz = (o.z - was.z) / dt;
          if (Math.hypot(vx, vz) < 120) test(o.x, o.z, groundY(o.x, o.z) + 0.5, o.yaw, vx, vz, 2.3, 0.95);
          was.x = o.x; was.z = o.z;
        } else last.set(o.id, { x: o.x, z: o.z });
      }
    }
    if (!moving) return;
    moving = false;
    stakes.forEach((s, i) => {
      if (s.t >= 1) return;
      s.t = Math.min(1, s.t + dt / FALL_T);
      const e = s.t * s.t;                                    // (gathering speed as it goes over)
      s.up.copy(s.up0).lerp(s.up1, e).normalize();
      putStake(i);
      if (s.t < 1) moving = true;
    });
    sm.instanceMatrix.needsUpdate = true;
    spans.forEach((_, k) => shape(k));
    ng.attributes.position.needsUpdate = true;
    ng.computeVertexNormals();
  }

  function reset() {
    if (!stakes.some((s) => s.down)) { last.clear(); return; }
    for (let i = 0; i < stakes.length; i++) { const s = stakes[i]; s.up.copy(s.up1.copy(s.up0.copy(restUp[i]))); s.t = 1; s.down = false; putStake(i); }
    for (const sp of spans) sp.down = false;
    sm.instanceMatrix.needsUpdate = true;
    spans.forEach((_, k) => shape(k));
    ng.attributes.position.needsUpdate = true;
    ng.computeVertexNormals();
    moving = false; last.clear();
  }
  const restUp = stakes.map((s) => s.up.clone());

  return {
    update, reset, stakes: sm, net: nm, spanList: spans, stakeList: stakes,
    get count() { return spans.length; },
    get knocked() { return spans.filter((s) => s.down).length; },
  };
}
