// Bollards a car breaks off and sends flying (Martin, 1 Dec 2026, of the black bollards along the Pirita bridge's
// footways: "Make the Pirita tee bridge bollard brake and flu away"; the garage stands them up again).
//
// All of a place's bollards are one instanced mesh of one small shape (a black post with a white band). A car whose
// outline reaches one snaps it off at its foot: it flies off the way the car goes, faster than the car (it is light),
// up and tumbling end over end, bounces with a clank and lies where it stops, or goes into the river. The car feels a
// knock and loses a little speed. Nothing runs while the car is more than a few tens of metres away and none is moving.
import * as THREE from 'three';

const R = 0.09;                          // m: a bollard's radius
const SNAP_V = 1.2;                      // m/s: slower than this a car only leans on it

// list: [{ x, y, z, nx, nz, wall }] each one's foot, and a railing `wall` metres from it the way (nx, nz) if there is one;
// h its height. Built in the place's queued job.
export function breakableBollards(world, group, list, { h = 0.95, name = 'bollards', shape: made = null } = {}) {
  const geo = made || shape(h);              // (made: Blender's, 0.95 m high, lapshapes.js)
  const mesh = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ vertexColors: true }), list.length);
  mesh.name = name;
  mesh.castShadow = true;
  mesh.matrixAutoUpdate = false;
  const B = list.map((p) => ({ nx: p.nx || 0, nz: p.nz || 0, wall: p.wall ?? Infinity, x0: p.x, y0: p.y, z0: p.z, x: p.x, y: p.y, z: p.z, vx: 0, vy: 0, vz: 0, ax: 1, az: 0, ang: 0, spin: 0, yaw: 0, state: 0, t: 0 }));
  let cx = 0, cz = 0;
  for (const b of B) { cx += b.x0 / B.length; cz += b.z0 / B.length; }
  let reach = 0;
  for (const b of B) reach = Math.max(reach, Math.hypot(b.x0 - cx, b.z0 - cz));
  const m4 = new THREE.Matrix4(), rot = new THREE.Matrix4(), ax = new THREE.Vector3();
  const put = (k) => {
    const b = B[k];
    if (b.state === 0) { m4.makeTranslation(b.x0, b.y0, b.z0); mesh.setMatrixAt(k, m4); return; }
    // (turning round its middle: the shape's foot is at 0, so down by half, turned, then to where its middle is)
    m4.makeTranslation(0, -h / 2, 0);
    m4.premultiply(rot.makeRotationY(b.yaw));
    m4.premultiply(rot.makeRotationAxis(ax.set(b.ax, 0, b.az), b.ang));
    m4.setPosition(b.x, b.y, b.z);
    mesh.setMatrixAt(k, m4);
  };
  B.forEach((_, k) => put(k));
  mesh.instanceMatrix.needsUpdate = true;
  mesh.computeBoundingSphere();
  group.add(mesh);
  let moving = 0;

  return {
    mesh, list: B,
    info: () => ({ standing: B.filter((b) => b.state === 0).length, flying: B.filter((b) => b.state === 1).length, down: B.filter((b) => b.state === 2).length }),
    // every frame after the car has moved: returns { snapped (the car's speed at the hardest), landed (m/s) }
    tick(car, dt) {
      const out = { snapped: 0, landed: 0 };
      if (!car) return out;
      dt = Math.min(dt || 0.016, 0.05);
      const near = Math.hypot(car.x - cx, car.z - cz) < reach + 8;
      if (!near && !moving) return out;
      let changed = false;
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      const wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz, sp = Math.hypot(wvx, wvz);
      const hl = (car.halfLen || 2.2) + R, hw = (car.halfWid || 0.9) + R;
      for (let k = 0; k < B.length; k++) {
        const b = B[k];
        if (b.state === 0) {
          if (!near || sp < SNAP_V || Math.abs((car.y ?? b.y0) - b.y0) > 1.6) continue;
          const ex = b.x0 - car.x, ez = b.z0 - car.z, lx = ex * fx + ez * fz, ly = ex * rx + ez * rz;
          if (Math.abs(lx) > hl || Math.abs(ly) > hw) continue;
          // snapped off at the foot: off the way the car goes, faster, up, tumbling end over end (round an axis across
          // its way), and a little to the side it was met on
          const side = Math.abs(ly) > (car.halfWid || 0.9) * 0.6 ? Math.sign(ly) : 0, k2 = 0.85 + Math.random() * 0.25;
          b.state = 1; moving++;
          b.vx = wvx * k2 + rx * side * (1 + sp * 0.1) + (Math.random() - 0.5) * 1.5;
          b.vz = wvz * k2 + rz * side * (1 + sp * 0.1) + (Math.random() - 0.5) * 1.5;
          b.vy = 1.5 + Math.min(sp, 30) * (0.12 + Math.random() * 0.08);
          const l = Math.hypot(b.vx, b.vz) || 1;
          b.ax = -b.vz / l; b.az = b.vx / l;            // (the top goes on ahead: round the axis across its way)
          b.spin = (6 + Math.min(sp, 30) * 0.35) * (0.7 + Math.random() * 0.6);
          b.x = b.x0; b.z = b.z0; b.y = b.y0 + h / 2; b.ang = 0; b.yaw = 0;
          out.snapped = Math.max(out.snapped, sp);
          // the car: a knock, a little of its speed
          car.vx *= 0.975;
          car.hit = Math.max(car.hit || 0, Math.min(2, sp * 0.06));
          car.jolt = Math.max(car.jolt || 0, 0.35);
        }
        if (b.state !== 1) continue;
        b.vy -= 9.81 * dt;
        b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt;
        b.ang += b.spin * dt;
        // (a railing behind it: off it back the other way, below its top)
        const past = (b.x - b.x0) * b.nx + (b.z - b.z0) * b.nz - b.wall;
        if (past > 0 && b.y < b.y0 + 1.4) {
          b.x -= b.nx * past; b.z -= b.nz * past;
          const vn = b.vx * b.nx + b.vz * b.nz;
          if (vn > 0) { b.vx -= b.nx * vn * 1.35; b.vz -= b.nz * vn * 1.35; out.landed = Math.max(out.landed, vn); }
        }
        // its middle comes down to a radius over the ground lying, half its height standing on end
        const g = world.floorAt ? world.floorAt(b.x, b.z, b.y) : world.heightAt(b.x, b.z);
        const lift = R + (h / 2 - R) * Math.abs(Math.cos(b.ang));
        if (b.y < g + lift) {
          b.y = g + lift;
          if (b.vy < -1.5) {
            out.landed = Math.max(out.landed, -b.vy);
            b.vy = -b.vy * 0.3; b.vx *= 0.6; b.vz *= 0.6; b.spin *= 0.5;
          } else {
            b.vy = 0;
            const s = Math.hypot(b.vx, b.vz), keep = s > 0 ? Math.max(0, s - 9 * dt) / s : 0;
            b.vx *= keep; b.vz *= keep;
            // it falls over onto its side and rolls to a stop
            const flat = Math.PI / 2 + Math.round((b.ang - Math.PI / 2) / Math.PI) * Math.PI;
            b.ang += (flat - b.ang) * (1 - Math.exp(-dt * 8));
            b.spin *= Math.exp(-dt * 8);
            if (s < 0.1 && Math.abs(flat - b.ang) < 0.02) { b.ang = flat; b.state = 2; moving--; b.y = g + R; }
          }
        }
        // (into the river: gone)
        if (b.y < g - 5 || (world.waterLevelAt && b.y < world.waterLevelAt(b.x, b.z) - 1)) { b.state = 2; moving--; b.y = -200; }
        put(k);
        changed = true;
      }
      if (changed) { mesh.instanceMatrix.needsUpdate = true; mesh.frustumCulled = moving === 0; if (!moving) mesh.computeBoundingSphere(); }
      return out;
    },
    // the garage: every one stood up again
    mend() {
      let any = false;
      for (let k = 0; k < B.length; k++) if (B[k].state !== 0) { B[k].state = 0; put(k); any = true; }
      moving = 0;
      if (any) { mesh.instanceMatrix.needsUpdate = true; mesh.frustumCulled = true; mesh.computeBoundingSphere(); }
    },
  };
}

// a bollard: a black post with a white band near its top and a dark cap, its foot at 0
function shape(h) {
  const parts = [[new THREE.CylinderGeometry(R, R, h, 8, 1, false).translate(0, h / 2, 0), 0x1d1f22],
    [new THREE.CylinderGeometry(R + 0.005, R + 0.005, 0.08, 8, 1, true).translate(0, h - 0.23, 0), 0xe8e8e6]];
  const pos = [], nor = [], col = [], c = new THREE.Color();
  for (const [g0, hex] of parts) {
    const g = g0.toNonIndexed();
    c.set(hex);
    pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array);
    for (let k = 0; k < g.attributes.position.count; k++) col.push(c.r, c.g, c.b);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return g;
}
