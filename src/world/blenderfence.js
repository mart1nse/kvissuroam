// A garden fence made in Blender that a car drives through (Martin, 27 Dec 2026, of Elva 35b: "make the elva house fence break so you can
// drive into the garden"; the shapes: fence_units() in tools/tartu/blender/elva/elva35b.py). A file with a unit a panel, each as long, as high and as
// leaning as it stands there, so it is no row of copies as breakfence.js's are: the whole fence is one piece, one material, one drawing.
// A panel the car reaches leaves that piece (its triangles are folded up in the list) and flies as pieces of its own: the frame with most of its
// boards, and the three boards that come off it. Where they have come to rest they are written back into the one piece, so a fence that lies about
// costs what it did standing. Nothing of it is solid; knocked down it stays so, as the game's other fences do.
import * as THREE from 'three';
import { loadUnits, spent, tinted } from './blenderkit.js';
import { grainy, metreUV } from './grain.js';
import { slim } from './slim.js';
import { still } from '../still.js';
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { onFences } from './breakfence.js';
import { joined, turned } from './tartu/landmarks.js';

const LOSE = ['lose0', 'lose1', 'lose2'], NAILED = ['wood', 'board'], SNAP = 0.07, LAND = 0.05, OFF_WALL = 0.6;      // (s between two sounds; m)

// in a queued build: at, [x, y, z] of the file's middle on the map (its axes are the map's); end(s, v) a panel's end on the map
export function* blenderFence(scene, world, url, at, end, { shadows = true, within = 330 } = {}) {
  let file;
  loadUnits(url).then((f) => { file = f; });
  while (file === undefined) yield 'wait';
  if (!file) return null;
  // the one piece: the frames, then every upright board
  const parts = [], panels = [];
  for (const name in file.head.units) {
    const [s0, v0, s1, v1] = file.head.units[name].kinds, a = end(s0, v0), b = end(s1, v1), x = (a[0] + b[0]) / 2, z = (a[1] + b[1]) / 2;
    panels.push({ x, z, y: world.heightAt(x, z), dx: (b[0] - a[0]) / 2, dz: (b[1] - a[1]) / 2, down: false, parts: [] });
  }
  let v = 0, t = 0, level = 0;
  for (const piece of [...NAILED, ...LOSE]) {
    if (piece === 'board') level = v;
    let k = 0;
    for (const name in file.head.units) {
      const p = panels[k++], g = file.head.units[name].pieces[piece] && tinted(file, name, { [piece]: 0xffffff });
      if (!g) continue;
      const n = g.attributes.position.count, m = g.index.count;
      if (piece === 'board') p.parts[0].runs.push([v, n, t, m]); else p.parts.push({ runs: [[v, n, t, m]], x: 0, y: 0, z: 0 });
      parts.push(g); v += n; t += m;
    }
    if (jobs.late()) yield;
  }
  const geo = joined(parts);
  metreUV(geo, 'wood'); turned(geo.attributes.uv.array, level); slim(geo);
  yield;
  const pos = geo.attributes.position, nor = geo.attributes.normal, idx = geo.index, reach = { x: 0, z: 0, r: 0 };
  // (the middle each piece turns about, in the file's own axes)
  for (const p of panels) for (const q of p.parts) {
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const [a, n] of q.runs) for (let i = a; i < a + n; i++) for (let c = 0; c < 3; c++) { const w = pos.array[i * 3 + c]; if (w < lo[c]) lo[c] = w; if (w > hi[c]) hi[c] = w; }
    q.x = (lo[0] + hi[0]) / 2; q.y = (lo[1] + hi[1]) / 2; q.z = (lo[2] + hi[2]) / 2;
  }
  const mat = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'wood');
  const group = still(new THREE.Group()), mesh = new THREE.Mesh(geo, mat);
  geo.computeBoundingSphere(); geo.boundingSphere.radius += 15;                          // (what lies about may lie outside it)
  mesh.castShadow = mesh.receiveShadow = shadows; mesh.userData.within = within; mesh.userData.noOcc = true;
  group.position.set(at[0], at[1], at[2]); group.name = 'garden fence that breaks'; group.add(mesh); scene.add(group);
  spent(url);
  for (const p of panels) { reach.x += p.x / panels.length; reach.z += p.z / panels.length; }
  for (const p of panels) reach.r = Math.max(reach.r, Math.hypot(p.x - reach.x, p.z - reach.z) + 8);

  // a piece taken out of the whole, as a thing of its own round its middle
  function loose(q) {
    const g = new THREE.BufferGeometry(), n = q.runs.reduce((s, r) => s + r[1], 0), P = new Float32Array(n * 3), N = new Int8Array(n * 4), C = new Float32Array(n * 3), U = new Float32Array(n * 2), I = [];
    const col = geo.attributes.color, uv = geo.attributes.uv;
    let o = 0;
    q.list = [];
    for (const [a, m, t0, len] of q.runs) {
      for (let i = 0; i < m; i++, o++) {
        P[o * 3] = pos.array[(a + i) * 3] - q.x; P[o * 3 + 1] = pos.array[(a + i) * 3 + 1] - q.y; P[o * 3 + 2] = pos.array[(a + i) * 3 + 2] - q.z;
        for (let c = 0; c < 4; c++) N[o * 4 + c] = nor.array[(a + i) * 4 + c];
        C[o * 3] = col.getX(a + i); C[o * 3 + 1] = col.getY(a + i); C[o * 3 + 2] = col.getZ(a + i);
        U[o * 2] = uv.getX(a + i); U[o * 2 + 1] = uv.getY(a + i);
      }
      const kept = idx.array.slice(t0, t0 + len);
      q.list.push(kept);
      for (const i of kept) I.push(i - a + o - m);
      idx.array.fill(a, t0, t0 + len); idx.addUpdateRange(t0, len);
    }
    idx.needsUpdate = true;
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
    g.setIndex(I); slim(g);
    const m = new THREE.Mesh(g, mat);
    m.castShadow = m.receiveShadow = shadows; m.position.set(at[0] + q.x, at[1] + q.y, at[2] + q.z);
    return m;
  }
  // and back into it, where it lies
  const w = new THREE.Vector3();
  function settle(q) {
    const m = q.mesh, P = m.geometry.attributes.position, N = m.geometry.attributes.normal;
    let o = 0;
    q.runs.forEach(([a, n, t0, len], k) => {
      for (let i = a; i < a + n; i++, o++) {
        w.fromBufferAttribute(P, o).applyQuaternion(m.quaternion).add(m.position); pos.setXYZ(i, w.x - at[0], w.y - at[1], w.z - at[2]);
        w.fromBufferAttribute(N, o).applyQuaternion(m.quaternion); nor.setXYZ(i, w.x, w.y, w.z);
      }
      pos.addUpdateRange(a * 3, n * 3); nor.addUpdateRange(a * 4, n * 4);
      idx.array.set(q.list[k], t0); idx.addUpdateRange(t0, len);
    });
    pos.needsUpdate = nor.needsUpdate = idx.needsUpdate = true; mesh.userData.shadowNow = true;
    scene.remove(m); m.geometry.dispose(); q.mesh = q.list = null;
  }

  const flying = [], spin = new THREE.Quaternion(), axis = new THREE.Vector3(), rnd = (a, b) => a + Math.random() * (b - a);
  let time = 0, snapped = -1, landed = -1;
  function knock(p, wx, wz, speed) {
    p.down = true;
    p.parts.forEach((q, i) => {
      q.mesh = loose(q);
      const push = i ? rnd(0.5, 1.05) : rnd(0.5, 0.75);
      q.vx = wx * push + rnd(-1, 1) * (i ? 1.6 : 0.7); q.vz = wz * push + rnd(-1, 1) * (i ? 1.6 : 0.7); q.vy = 1.2 + Math.min(speed, 20) * (i ? 0.17 : 0.11) + Math.random();
      // (over the way it is thrown, a board turning flat as well)
      const l = Math.hypot(wx, wz) || 1; q.ax = wz / l; q.az = -wx / l; q.ay = i ? rnd(-0.8, 0.8) : rnd(-0.2, 0.2); q.spin = rnd(2.5, 6) * (i ? 1.3 : 0.8);
      q.flat = null; flying.push(q);
    });
    // (seen at once, not let in by the warmer: its program is the fence's own)
    warm.outside(() => { for (const q of p.parts) scene.add(q.mesh); });
    mesh.userData.shadowNow = true;
  }
  const away = [0, 0], up = new THREE.Vector3(0, 1, 0), out = new THREE.Vector3();
  function tick(car, dt, sound) {
    time += dt;
    const near = Math.abs(car.x - reach.x) < reach.r && Math.abs(car.z - reach.z) < reach.r;
    if (!near && !flying.length) return;
    let hit = 0, fell = 0, speed = 0;
    if (near) {
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = -fz, rz = fx, wx = car.vx * fx + car.vy * rx, wz = car.vx * fz + car.vy * rz;
      speed = Math.sqrt(wx * wx + wz * wz);
      const hl = (car.halfLen || 2.2) + 0.12, hw = (car.halfWid || 0.9) + 0.1;
      if (speed > 0.5) for (let k = 0; k < panels.length; k++) {
        const p = panels[k];
        if (p.down || Math.abs((car.y ?? p.y) - p.y) > 2) continue;
        const dx = p.x - car.x, dz = p.z - car.z;
        if (dx * dx + dz * dz > 25) continue;
        const a = dx * fx + dz * fz, b = dx * rx + dz * rz, c = p.dx * fx + p.dz * fz, d = p.dx * rx + p.dz * rz;
        for (let e = -1; e <= 1; e += 0.25) if (Math.abs(a + c * e) < hl && Math.abs(b + d * e) < hw) {
          knock(p, wx, wz, speed); hit++;
          car.hit = Math.max(car.hit || 0, Math.min(2.5, speed * 0.08)); car.vx *= 0.985;
          break;
        }
      }
    }
    for (let i = flying.length - 1; i >= 0; i--) {
      const q = flying[i], m = q.mesh;
      q.vy -= 9.81 * dt; m.position.x += q.vx * dt; m.position.y += q.vy * dt; m.position.z += q.vz * dt;
      // (off a house's wall, a tree or a tub it bounces back a little and drops)
      const d = world.sdfAt(m.position.x, m.position.z);
      if (d < OFF_WALL) {
        world.sdfGrad(m.position.x, m.position.z, away);
        const into = q.vx * away[0] + q.vz * away[1], back = (OFF_WALL - d) * 0.5;
        if (into < 0) { q.vx -= 1.3 * into * away[0]; q.vz -= 1.3 * into * away[1]; }
        m.position.x += away[0] * back; m.position.z += away[1] * back;
      }
      if (q.flat === null) { axis.set(q.ax, q.ay, q.az).normalize(); m.quaternion.premultiply(spin.setFromAxisAngle(axis, q.spin * dt)); }
      const g = world.heightAt(m.position.x, m.position.z);
      // (its broad side laid down as it touches the ground, over a quarter of a second)
      if (q.flat === null && m.position.y < g + 0.45 && q.vy < 0) { q.flat = 0; q.vy *= 0.4; fell = Math.max(fell, 3); }
      if (q.flat !== null) {
        q.flat += dt; out.fromArray(q.face ||= faceOf(q)).applyQuaternion(m.quaternion);
        if (out.y < 0) out.negate();
        // (along the ground as it slopes there, or a long piece goes into it at one end)
        const { x, z } = m.position;
        up.set(world.heightAt(x - 0.7, z) - world.heightAt(x + 0.7, z), 1.4, world.heightAt(x, z - 0.7) - world.heightAt(x, z + 0.7)).normalize();
        axis.crossVectors(out, up); const s = axis.length();
        if (s > 1e-4) m.quaternion.premultiply(spin.setFromAxisAngle(axis.divideScalar(s), Math.asin(Math.min(1, s)) * Math.min(1, dt * 11)));
        const drag = Math.max(0, 1 - 5 * dt); q.vx *= drag; q.vz *= drag;
        const low = g + 0.08 + 0.4 * Math.max(0, 1 - q.flat / 0.3);
        if (m.position.y < low) { m.position.y = low; q.vy = 0; }
        if (q.flat > 0.9 && q.vx * q.vx + q.vz * q.vz < 0.04) { settle(q); flying.splice(i, 1); }
      }
    }
    if (!sound?.wood) return;
    if (hit && time - snapped > SNAP) { snapped = time; sound.wood('snap', Math.min(1.3, (0.35 + speed / 22) * (1 + 0.15 * (hit - 1)))); }
    if (fell && time - landed > LAND) { landed = time; sound.wood('land', Math.min(1, fell / 6)); }
  }
  // which way a panel's boards face, in its own axes
  function faceOf(q) { const p = panels.find((o) => o.parts.includes(q)), l = Math.hypot(p.dx, p.dz) || 1; return [-p.dz / l, 0, p.dx / l]; }
  onFences(tick);
  return { panels, flying, info: () => ({ panels: panels.length, down: panels.filter((p) => p.down).length, flying: flying.length }) };
}
