// Vallikraavi (Martin, 16 Nov): the entry from Küüni and its first right corner
//   - the Wilde and Vilde statue (two men on a bench, on stepped granite) by the brick corner house
//   - the red no-entry and no-stopping signs on the right at the entry
//   - at the right corner: a stone wall with a flight of steps rising along the house front, so the
//     road meets a wall instead of the sharp edge of the house
import * as THREE from 'three';
import { createTrack } from './race.js';
import { crashHit } from '../cars/crash.js';
import { TOOME_PREVIEW } from '../city.js';
import { stoneSteps } from './vallisteps.js';
import { kitNow, tinted } from '../world/blenderkit.js';

const SIGN0 = 10, PROHIBIT = SIGN0 + 1, NO_ENTRY = SIGN0 + 2;
const ENTRY_SIGN = 90;                       // lap index of the signs, right side against the wall (Martin's pink box)
// Martin (19 Nov): back against the brick house front of Vallikraavi 4 (wall B1 in vallistreet.js, 3 m out),
// then slid along it towards the road (14.5 m along the wall) so a driver coming up sees it; the granite
// steps end about 1.5 m short of the road edge
const STATUE = { at: [1464.37, 3056.63] };
const STEPS = { i0: 94, side: 1, off: 0.25, depth: 2.6, flight: [95, 104], rise: 0.17, top: 1.25 };
// the corner of the house the steps run up to (its wall meets the road here)
const HOUSE = [1434.0, 3088.8];
const STONE = 0x8a7764, GRANITE = 0x9b8f8c, BRONZE = 0x4a3a2c, RAIL = 0x9aa0a8;

const bearing = (dx, dz) => (Math.atan2(dx, -dz) * 180) / Math.PI;

function edgePoint(track, i, side, off) {
  const k = ((i % track.N) + track.N) % track.N;
  const [tx, tz] = track.tan[k], o = track.HW[k] + off;
  return [track.P[k][0] - tz * side * o, track.P[k][1] + tx * side * o];
}

export function valliProps() {
  const track = createTrack();
  const back = bearing(-track.tan[ENTRY_SIGN][0], -track.tan[ENTRY_SIGN][1]);
  const a = edgePoint(track, ENTRY_SIGN, 1, 0.35), b = edgePoint(track, ENTRY_SIGN + 1, 1, 0.35);
  return [[NO_ENTRY, a[0], a[1], back], [PROHIBIT, b[0], b[1], back]];
}

// the mapped stone wall along the steps is drawn by the steps themselves now (Martin: the steps reach
// back to the house), so leave its segments out of the map walls
export function valliWalls(vectors) {
  const track = createTrack();
  const zone = [];
  for (let i = STEPS.i0 - 2; i <= STEPS.flight[1] + 3; i++) zone.push(edgePoint(track, i, STEPS.side, 1.2));
  const inZone = (x, z) => zone.some(([px, pz]) => Math.hypot(px - x, pz - z) < 2.2);
  const out = [];
  for (const w of vectors.walls || []) {
    let run = [w[0]];
    for (let i = 0; i < w.length - 1; i++) {
      const a = w[i], b = w[i + 1];
      if (inZone((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) { if (run.length > 1) out.push(run); run = [b]; } else run.push(b);
    }
    if (run.length > 1) out.push(run);
  }
  vectors.walls = out;
}

export function createValli(world, group, merged) {
  const track = createTrack();
  const solids = [];             // [a, b, half thickness] segments the car bumps into
  const circles = [];            // {x, z, r}
  let statue = null, steps = null;

  function buildStatue() {
    const [x, z] = STATUE.at;
    
    // side-on to the street (Martin): the two men sit along the road, so a driver coming up sees
    // them in profile across the bench; the steps face the oncoming cars
    const nr = track.nearest(x, z), tn = track.tan[Math.max(0, nr.i)];
    const yaw = Math.atan2(-tn[0], -tn[1]);
    const y = world.heightAt(x, z);
    // the remaster's: the same steps, bench and men as Blender shaped them (tools/tartu/blender/kit.py `writers`)
    const fine = TOOME_PREVIEW && kitNow()?.head.units.writers ? tinted(kitNow(), 'writers', { stone: 0xffffff, bronze: 0xffffff }) : null;
    if (fine) {
      statue = new THREE.Mesh(fine, new THREE.MeshLambertMaterial({ vertexColors: true }));
      statue.position.set(x, y, z); statue.rotation.y = yaw;
      statue.castShadow = statue.receiveShadow = true;
      group.add(statue);
      circles.push({ x, z, r: 1.3 });
      return;
    }
    const parts = [];
    const put = (g, lx, ly, lz, c) => {          // local: x across, z forward (away from the house)
      g.rotateY(yaw);
      const cs = Math.cos(yaw), sn = Math.sin(yaw);
      g.translate(x + lx * cs + lz * sn, y + ly, z - lx * sn + lz * cs);
      parts.push([g, c]);
    };
    // three granite steps, widest at the bottom
    put(new THREE.BoxGeometry(4.2, 0.16, 3.0), 0, 0.08, 0.3, GRANITE);
    put(new THREE.BoxGeometry(3.6, 0.16, 2.4), 0, 0.24, 0.1, GRANITE);
    put(new THREE.BoxGeometry(3.0, 0.16, 1.8), 0, 0.4, -0.1, GRANITE);
    // the bench between them and the two seated men facing each other across it
    put(new THREE.BoxGeometry(0.9, 0.08, 0.45), 0, 0.82, -0.3, BRONZE);
    put(new THREE.BoxGeometry(0.08, 0.34, 0.4), -0.4, 0.65, -0.3, BRONZE);
    put(new THREE.BoxGeometry(0.08, 0.34, 0.4), 0.4, 0.65, -0.3, BRONZE);
    for (const s of [-1, 1]) {
      const sx = s * 0.75;
      put(new THREE.BoxGeometry(0.42, 0.45, 0.42), sx, 0.71, -0.3, BRONZE);               // seat block
      put(new THREE.BoxGeometry(0.36, 0.62, 0.26), sx, 1.24, -0.38, BRONZE);              // torso
      put(new THREE.BoxGeometry(0.4, 0.16, 0.24), sx - s * 0.22, 0.98, -0.25, BRONZE);    // thighs, towards the bench
      put(new THREE.BoxGeometry(0.14, 0.48, 0.14), sx - s * 0.38, 0.72, -0.2, BRONZE);    // shins
      const head = new THREE.IcosahedronGeometry(0.13, 1);
      put(head, sx, 1.68, -0.38, BRONZE);
      put(new THREE.CylinderGeometry(0.15, 0.16, 0.06, 10), sx, 1.82, -0.38, BRONZE);    // hat brim
    }
    // the lamp post behind them
    put(new THREE.CylinderGeometry(0.04, 0.05, 2.4, 8), 0, 1.68, -1.1, BRONZE);
    put(new THREE.BoxGeometry(0.2, 0.3, 0.2), 0, 2.95, -1.1, 0x2e2a26);
    statue = merged(parts);
    statue.castShadow = statue.receiveShadow = true;
    group.add(statue);
    circles.push({ x, z, r: 1.3 });
  }

  // ---- steps and stone wall on the right of the first right corner
  // The front of the steps is one straight line (Martin's blue line, 17 Nov) from the start of the
  // flight to the road corner of the house, so the stone reaches the house wall without a gap of road.
  const front = [];
  {
    const A = edgePoint(track, STEPS.i0, STEPS.side, STEPS.off), [hx, hz] = HOUSE;
    const dx = hx - A[0], dz = hz - A[1], L = Math.hypot(dx, dz), ux = dx / L, uz = dz / L;
    // away from the road: the side of the line the track centre is not on
    let nx = -uz, nz = ux;
    const m = track.P[STEPS.i0 + 6];
    if ((m[0] - A[0]) * nx + (m[1] - A[1]) * nz > 0) { nx = -nx; nz = -nz; }
    const n = Math.max(2, Math.round(L / 0.55));
    let hint = STEPS.i0;
    for (let k = 0; k <= n; k++) {
      const x = A[0] + ux * L * (k / n), z = A[1] + uz * L * (k / n);
      const near = track.nearest(x, z, hint);
      hint = near.i;
      front.push({ x, z, i: near.i + near.t, nx, nz });
    }
    // solid in the obstacle field too, so the car stops at the stone and the kerb glow keeps off it
    const solid = [];
    for (let k = 0; k < front.length - 1; k += 3) {
      const a = front[k], b = front[Math.min(front.length - 1, k + 3)];
      const l = Math.hypot(b.x - a.x, b.z - a.z), d = 1.2;
      solid.push({ x: (a.x + b.x) / 2 + nx * d / 2, z: (a.z + b.z) / 2 + nz * d / 2, yaw: Math.atan2(-(b.z - a.z), b.x - a.x), hx: l / 2 + 0.05, hz: d / 2 });
    }
    world.addSolids?.(solid);
  }
  function buildSteps() {
    const parts = [], segs = [];
    const [f0, f1] = STEPS.flight;
    const ground = (x, z) => world.heightAt(x, z);
    for (let k = 0; k < front.length - 1; k++) {
      const a = front[k], b = front[k + 1];
      // how far back the wall reaches: to the house, at most `depth`
      let depth = STEPS.depth;
      for (let d = 1.4; d < STEPS.depth; d += 0.1) {       // the first 1.2 m is our own solid in the field
        let run = 0;
        while (run < 1.5 && world.sdfAt(a.x + a.nx * (d + run), a.z + a.nz * (d + run)) < 0.05) run += 0.25;
        if (run >= 1.5) { depth = d + 0.15; break; }
      }
      const t = (a.i - f0) / (f1 - f0);
      const h = a.i < f0 ? 0.18 : a.i > f1 ? STEPS.top : Math.max(0.18, Math.ceil(t * (STEPS.top / STEPS.rise)) * STEPS.rise);
      const mx = (a.x + b.x) / 2, mz = (a.z + b.z) / 2, dx = b.x - a.x, dz = b.z - a.z, l = Math.hypot(dx, dz);
      const y = Math.min(ground(a.x, a.z), ground(b.x, b.z));
      const nx = (a.nx + b.nx) / 2, nz = (a.nz + b.nz) / 2;
      if (h > 0.3) solids.push([[a.x, a.z], [b.x, b.z], 0.12]);
      if (TOOME_PREVIEW) { segs.push({ h, y, depth }); continue; }       // (the remaster draws them its own way, vallisteps.js)
      const cx = mx + nx * depth / 2, cz = mz + nz * depth / 2;
      const box = new THREE.BoxGeometry(l + 0.04, h + 0.3, depth);
      box.rotateY(-Math.atan2(dz, dx));
      box.translate(cx, y - 0.3 + (h + 0.3) / 2, cz);
      parts.push([box, a.i >= f0 && a.i <= f1 ? GRANITE : STONE]);
      // a coping stone on the wall part, a hand rail up the flight
      if (a.i > f1) {
        const cap = new THREE.BoxGeometry(l + 0.04, 0.08, 0.5);
        cap.rotateY(-Math.atan2(dz, dx));
        cap.translate(mx + nx * 0.22, y + h + 0.04, mz + nz * 0.22);
        parts.push([cap, 0xa59a8e]);
      }
      if (a.i >= f0 - 1) {
        const ry = y + h + 0.9;
        const rail = new THREE.BoxGeometry(l + 0.02, 0.05, 0.05);
        rail.rotateY(-Math.atan2(dz, dx));
        rail.translate(mx + nx * 0.12, ry, mz + nz * 0.12);
        parts.push([rail, RAIL]);
        if (k % 3 === 0) {
          const post = new THREE.CylinderGeometry(0.025, 0.025, 0.9, 6);
          post.translate(a.x + a.nx * 0.12, y + h + 0.45, a.z + a.nz * 0.12);
          parts.push([post, RAIL]);
        }
      }
    }
    steps = TOOME_PREVIEW ? stoneSteps(front, segs, STEPS) : merged(parts);
    if (steps) { steps.castShadow = steps.receiveShadow = true; group.add(steps); }
  }

  const near = (x, z, px, pz) => Math.hypot(px - x, pz - z) < 700;
  const CL = [1, 1, -1, -1, 0, 0, 1, -1], CW = [1, -1, 1, -1, 1, -1, 0, 0];
  const statueRef = STATUE.at;
  return {
    update(x, z) {
      if (!statue && near(x, z, ...statueRef) && world.ready(...statueRef)) buildStatue();
      if (!steps && near(x, z, front[0].x, front[0].z) && front.every((p) => world.ready(p.x, p.z))) buildSteps();
    },
    collide(car, pushOutOfCircles) {
      if (Math.hypot(car.x - front[0].x, car.z - front[0].z) > 200) return;
      if (circles.length) pushOutOfCircles(car, circles, circles[0].r);
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      const hl = car.halfLen, hw = car.halfWid;
      // (the car's corners and sides' middles by index, the walls by index: this runs every frame of a Toomemägi lap, and
      // a list of eight pairs made anew and each wall taken apart made 32 KB of garbage a frame, the night of 19 Dec 2026)
      for (let c = 0; c < 8; c++) {
        const lx = CL[c] * hl, ly = CW[c] * hw;
        const px = car.x + fx * lx + rx * ly, pz = car.z + fz * lx + rz * ly;
        for (let k = 0; k < solids.length; k++) {
          const S = solids[k], a = S[0], b = S[1], half = S[2];
          const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz;
          const t = Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / l2));
          const ox = px - (a[0] + dx * t), oz = pz - (a[1] + dz * t), d = Math.hypot(ox, oz);
          // the wall's road face: push back towards the road side only
          const l = Math.sqrt(l2), nx = dz / l, nz = -dx / l;
          const side = ox * nx + oz * nz;
          if (d > half + 1.2 || t <= 0 || t >= 1) continue;
          // which side is the road: the side the track centre is on
          // (worked out once a wall: it is the wall's own, and track.nearest makes an object a call)
          let cs = S[3];
          if (cs === undefined) { const n = track.nearest(a[0], a[1]); cs = S[3] = (track.P[n.i][0] - a[0]) * nx + (track.P[n.i][1] - a[1]) * nz > 0 ? 1 : -1; }
          const pen = half - side * cs;
          if (pen <= 0 || pen > 1.4) continue;
          car.x += nx * cs * pen; car.z += nz * cs * pen;
          const wvx = car.vx * fx + car.vy * rx, wvz = car.vx * fz + car.vy * rz;
          const vn = wvx * nx * cs + wvz * nz * cs;
          if (vn < 0) {
            crashHit(car, nx * cs, nz * cs, wvx, wvz);          // (fast and square: onto its roof, cars/crash.js)
            const nvx = wvx - 1.25 * vn * nx * cs, nvz = wvz - 1.25 * vn * nz * cs;
            car.vx = nvx * fx + nvz * fz; car.vy = nvx * rx + nvz * rz;
            car.yawRate *= 0.6;
            car.hit = Math.max(car.hit, -vn);
          }
        }
      }
    },
  };
}
