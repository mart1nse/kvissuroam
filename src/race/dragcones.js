// The drag strip's road cones (Martin 3 Dec 2026: "make the drag cones hitable and fly away. also make them a bit larger
// and show the lower part that is broader for stability"): 90 cm cones, the orange body with a rounded tip and two
// white bands on the broad square foot real ones stand on, its edges bevelled and a raised ring where the body sits.
//
// All of them are three instanced meshes (body, bands, foot) sharing one matrix a cone, so a knocked cone only moves:
// nothing is built, compiled or sent to the card when it is hit. A car (ours, or anybody else's drawn near the strip)
// that touches one sends it off with the car's speed and a tumble (the ground step of src/race/knock.js); a cone
// lying about can be kicked again. They are light things: our car loses a very little speed to each (more for a
// square hit than a brush along its side), and lane judging (src/race/dragrules.js: the car's own place across the
// strip) is as it was. reset() stands them all up again: each time a car is put on the line,
// and when the strip is left far behind.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { settle } from './knock.js';
import { stats } from '../stats.js';

const CB = 0.07, CH = 0.83;                   // the foot's height, the body's above it
const FOOT = 0.27;                            // half the foot's side at the ground
const R0 = 0.2, R1 = 0.028;                   // the body's radius at its foot and at its tip
const MASS = 3.5;
const COM = 0.24;                             // (the heavy foot: the middle of its weight low down)
const REACH = 0.24;                           // how near a car's side its middle must come to touch it
const NEAR = 320;                             // a car this near the strip's middle is looked at

const bodyR = (y) => R0 - (R0 - R1) * ((y - CB) / CH);

function geometries(size) {
  const body = mergeGeometries([
    new THREE.CylinderGeometry(R1, R0, CH, 14, 1, true).translate(0, CB + CH / 2, 0),
    new THREE.SphereGeometry(R1, 8, 3, 0, Math.PI * 2, 0, Math.PI / 2).translate(0, CB + CH, 0),
  ]);
  // the two reflective bands, just proud of the body
  const band = (y0, y1) => new THREE.CylinderGeometry(bodyR(y1) + 0.004, bodyR(y0) + 0.004, y1 - y0, 14, 1, true).translate(0, (y0 + y1) / 2, 0);
  const bands = mergeGeometries([band(0.52, 0.64), band(0.33, 0.43)]);
  // the foot: a square slab with bevelled edges (four sides of a cylinder turned to the square), the ring the body sits in
  const foot = mergeGeometries([
    new THREE.CylinderGeometry(FOOT * Math.SQRT2 * 0.86, FOOT * Math.SQRT2, CB * 0.75, 4, 1).rotateY(Math.PI / 4).translate(0, CB * 0.375, 0),
    new THREE.CylinderGeometry(FOOT * Math.SQRT2 * 0.8, FOOT * Math.SQRT2 * 0.86, CB * 0.25, 4, 1, true).rotateY(Math.PI / 4).translate(0, CB * 0.875, 0),
    new THREE.CylinderGeometry(R0 + 0.012, R0 + 0.03, 0.045, 14, 1, true).translate(0, CB + 0.0225, 0),
  ].map((g) => g.index ? g.toNonIndexed() : g).map((g) => { g.deleteAttribute('uv'); return g; }));
  if (size !== 1) for (const g of [body, bands, foot]) g.scale(size, size, size);
  return { body, bands, foot };
}

// spots: [[x, z, yaw]]; groundY(x, z); size: of the drag strip's 90 cm cone (the Audru circuit's are smaller, 0.6);
// near: metres from mid within which a car is looked at
// own: other light things that a car sends off the same way (the straw bales by Rapla's jumps, src/world/rpl/supermoto.js): { forms
// [[geometry, material]...], hx, hz, h (half sizes on the ground, the height), mass, free (they take no speed from the car) }
// look: [geometry, material] drawn in place of the plain cone's three, of the same outline (the drag strip's from Blender, dragthings.js)
export function createCones({ group, spots, groundY, mid, sound = null, size = 1, near = NEAR, color = 0xff5a14, footColor = 0xc8400c, own = null, look = null }) {
  const n = spots.length, g = own || look ? null : geometries(size);
  const k3 = size * size * size, CBs = CB * size, CHs = CH * size, FOOTs = FOOT * size, R1s = R1 * size, COMs = own ? own.h / 2 : COM * size, touch = own ? own.hx * 0.7 : REACH * size;
  // (the foot a darker orange than the body: it reads on the grey runway, as the black one did not)
  const meshes = (own ? own.forms : look ? [look] : [[g.body, new THREE.MeshLambertMaterial({ color })], [g.bands, new THREE.MeshLambertMaterial({ color: 0xf4f4f0 })], [g.foot, new THREE.MeshLambertMaterial({ color: footColor })]])
    .map(([geo, mat]) => new THREE.InstancedMesh(geo, mat, n));
  // (they fly about, so their bounds are the spots' own and 90 m more all round, further than a cone can land; without any
  // the Audru circuit's were drawn in every picture of a drive through Pärnu's centre, 5 km off, 22 Dec 2026)
  let sx = 0, sz = 0, sr = 0;
  for (const [x, z] of spots) { sx += x / n; sz += z / n; }
  for (const [x, z] of spots) sr = Math.max(sr, Math.hypot(x - sx, z - sz));
  const round = new THREE.Sphere(new THREE.Vector3(sx, n ? groundY(sx, sz) : 0, sz), sr + 90);
  for (const m of meshes) { m.boundingSphere = round; group.add(m); }

  // the points of a cone that meet the ground, from its middle of weight: the foot's eight corners and the tip
  const corners = [];
  if (own) { for (const y of [0, own.h]) for (const a of [-1, 1]) for (const b of [-1, 1]) corners.push(new THREE.Vector3(a * own.hx, y - COMs, b * own.hz)); } else {
    for (const y of [0, CBs]) for (const a of [-1, 1]) for (const b of [-1, 1]) corners.push(new THREE.Vector3(a * FOOTs * (y ? 0.86 : 1), y - COMs, b * FOOTs * (y ? 0.86 : 1)));
    corners.push(new THREE.Vector3(0, CBs + CHs + R1s - COMs, 0));
  }
  const mass = own ? own.mass : MASS * k3, I = own ? mass * (4 * own.hx * own.hx + own.h * own.h) / 12 : mass * (FOOTs * FOOTs * 2 + (CBs + CHs) * (CBs + CHs)) / 12 + 0.02 * k3;

  const cones = spots.map(([x, z, yaw]) => ({
    x, z, yaw, y: groundY(x, z), down: false, sleep: true, hitT: -9,
    p: new THREE.Vector3(), q: new THREE.Quaternion(), v: new THREE.Vector3(), w: new THREE.Vector3(), mass, I, corners, rest: 0,
  }));
  const m4 = new THREE.Matrix4(), off = new THREE.Matrix4().makeTranslation(0, -COMs, 0), one = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
  const v3 = new THREE.Vector3(), w3 = new THREE.Vector3();
  function put(i) {
    const c = cones[i];
    m4.compose(c.p, c.q, one).multiply(off);
    for (const m of meshes) m.setMatrixAt(i, m4);
  }
  function stand(i) {
    const c = cones[i];
    c.p.set(c.x, c.y + COMs, c.z); c.q.setFromAxisAngle(up, c.yaw);
    c.v.set(0, 0, 0); c.w.set(0, 0, 0); c.down = false; c.sleep = true; c.rest = 0; c.hitT = -9;
    put(i);
  }
  for (let i = 0; i < n; i++) stand(i);
  let clock = 0;
  const dirty = () => { for (const m of meshes) m.instanceMatrix.needsUpdate = true; };

  // a car's pose for the test: { x, z, y, fx, fz, rx, rz, vx, vz (world, m/s), speed, hl, hw }
  function hit(c, k) {
    const dx = c.p.x - k.x, dz = c.p.z - k.z;
    if (dx * dx + dz * dz > 36 || Math.abs(c.p.y - k.y) > 2.5) return false;
    const r = own ? touch : (c.down ? 0.4 : REACH) * size;
    if (Math.abs(dx * k.fx + dz * k.fz) > k.hl + r || Math.abs(dx * k.rx + dz * k.rz) > k.hw + r) return false;
    if (clock - c.hitT < (c.down ? 0.5 : 0)) return false;
    const along = c.v.x * k.fx + c.v.z * k.fz;
    if (c.down && along >= k.speed) return false;
    const side = Math.sign(dx * k.rx + dz * k.rz) || (Math.random() < 0.5 ? -1 : 1);
    // (off at a little more than the car's speed, out to its side, up the more the faster; it tumbles over the push)
    const kk = 1.05 + Math.random() * 0.3, s = k.speed;
    c.v.set(k.vx * kk + k.rx * side * s * (0.12 + Math.random() * 0.12), Math.min(5, 0.8 + s * 0.13) * (0.6 + Math.random() * 0.7), k.vz * kk + k.rz * side * s * (0.12 + Math.random() * 0.12));
    v3.set(k.vz, 0, -k.vx).normalize().multiplyScalar(-(2 + s * 0.3) * (0.7 + Math.random() * 0.6));
    c.w.copy(v3).add(w3.set(0, (Math.random() - 0.5) * s * 0.4, 0));
    const lying = c.down;
    if (!c.down) stats.smash('prop');
    c.down = true; c.sleep = false; c.rest = 0; c.hitT = clock;
    // what it costs the car (Martin 3 Dec: "add a very slight penalty for hitting the cone. brushing vs hitting
    // different"): how square the hit was, 0 for the cone just touching the car's side, 1 for one well inside its width
    // (the nose or tail into it); a standing cone takes 0.2 % of the speed brushed and up to 1.2 % squarely (about
    // 1.7 km/h at 140), one already lying about a third of that
    const sq = Math.min(1, Math.max(0, (k.hw + r - Math.abs(dx * k.rx + dz * k.rz)) / (r + 0.35)));
    if (!own?.free) k.loss += (0.002 + 0.01 * sq) * (lying ? 0.33 : 1) * Math.min(1, size * 1.4);
    return true;
  }

  // the remote cars' speeds, from where they were drawn the frame before
  const last = new Map();
  const pose = { x: 0, z: 0, y: 0, fx: 0, fz: 0, rx: 0, rz: 0, vx: 0, vz: 0, speed: 0, hl: 2.3, hw: 0.95, loss: 0 };
  function test(k) {
    if (k.speed < 1) return 0;
    let n = 0;
    for (const c of cones) if (hit(c, k)) n++;
    if (n && sound) sound(Math.min(1.4, 0.4 + k.speed / 30));
    return n;
  }

  // car: our own (vx along, vy across, in its own axes); others: [{ id, x, z, yaw }] drawn now, or null
  function update(car, dt, others = null) {
    dt = Math.min(dt || 0.016, 0.05);
    clock += dt;
    if (car && Math.hypot(car.x - mid[0], car.z - mid[1]) < near) {
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      Object.assign(pose, { x: car.x, z: car.z, y: car.y, fx, fz, rx, rz, vx: car.vx * fx + car.vy * rx, vz: car.vx * fz + car.vy * rz,
        speed: Math.hypot(car.vx, car.vy), hl: car.halfLen || 2.3, hw: car.halfWid || 0.95, loss: 0 });
      test(pose);
      // (our own car only: the others' pages take their own)
      if (pose.loss > 0) { const f = Math.max(0.95, 1 - pose.loss); car.vx *= f; car.vy *= f; }
    }
    if (others && dt > 0) {
      for (const o of others) {
        if (o.x == null || Math.hypot(o.x - mid[0], o.z - mid[1]) > near) { last.delete(o.id); continue; }
        const was = last.get(o.id);
        if (was) {
          const vx = (o.x - was.x) / dt, vz = (o.z - was.z) / dt, s = Math.hypot(vx, vz);
          // (a jump of the drawn car, not a drive: no knock)
          if (s < 120) {
            const fx = Math.sin(o.yaw), fz = -Math.cos(o.yaw);
            Object.assign(pose, { x: o.x, z: o.z, y: groundY(o.x, o.z) + 0.5, fx, fz, rx: -fz, rz: fx, vx, vz, speed: s, hl: 2.3, hw: 0.95, loss: 0 });
            test(pose);
          }
          was.x = o.x; was.z = o.z;
        } else last.set(o.id, { x: o.x, z: o.z });
      }
    }
    let any = false;
    for (let i = 0; i < n; i++) {
      const c = cones[i];
      if (c.sleep) continue;
      settle(c, c.p, c.q, dt / 2, groundY); settle(c, c.p, c.q, dt / 2, groundY);
      put(i); any = true;
    }
    if (any) dirty();
  }

  // all of them up where they stood
  function reset() {
    let any = false;
    for (let i = 0; i < n; i++) if (cones[i].down) { stand(i); any = true; }
    if (any) dirty();
    last.clear();
  }

  // the ground under them read again (it came after they were stood: the Audru circuit's, src/world/prn/audru.js)
  function reground() {
    let any = false;
    for (let i = 0; i < n; i++) {
      const c = cones[i], y = groundY(c.x, c.z);
      if (Math.abs(y - c.y) < 0.005) continue;
      c.y = y;
      if (!c.down) { stand(i); any = true; }
    }
    if (any) dirty();
  }

  return { update, reset, reground, meshes, get knocked() { return cones.filter((c) => c.down).length; } };
}
