// The lower panes of Sireli 7a's glazed gable (sireli.js), the way in from the terrace (Martin, 27 Dec 2026: "drive thourgh the windowy part so
// you can enter the livign room / kitchen"): a pane bursts as the car touches it (shards.js), the slim posts beside it are knocked flat, and all of it
// stands again once the car has gone. Nothing of it stops a car.
import * as THREE from 'three';
import { BOX } from '../race/landmarks.js';
import { bakeMat } from './tln/bake.js';
import { glassShards } from './shards.js';
import { stats } from '../stats.js';

const SHARDS = 110, MEND = 70;          // (pieces a pane; m from the house at which it is whole again)

// group: the scene's; local: the house's own frame (x = e, z = -n, heights over y0); e: the glass's plane; bays: [[n0, n1] ...]; posts: [n ...];
// foot, top: heights; at: (e, n) -> the map
export function breakGlass(world, group, local, { e, bays, posts, foot, top, floor, y0, at, hex, shadows }) {
  const [ox, oz] = at(0, 0), [ex, ez] = at(1, 0), eX = ex - ox, eZ = ez - oz;               // (one metre of e on the map; n is (eZ, -eX))
  const [mx, mz] = at(e, (bays[0][0] + bays[bays.length - 1][1]) / 2);
  const shards = glassShards(world, group, SHARDS * bays.length, { floor: () => y0 + floor });
  const panes = bays.map(([n0, n1]) => {
    const g = new THREE.PlaneGeometry(n1 - n0, top - foot).rotateY(-Math.PI / 2).translate(e, (foot + top) / 2, -(n0 + n1) / 2);
    const m = new THREE.Mesh(g, bakeMat('clear'));
    m.userData.within = 120; m.name = 'sireli pane';
    local.add(m);
    return { m, n0, n1, broken: false };
  });
  const paint = new THREE.MeshLambertMaterial({ color: hex }), bar = BOX(0.08, top - foot, 0.09).translate(0, (top - foot) / 2, 0);
  const sticks = posts.map((n) => {
    const m = new THREE.Mesh(bar, paint);
    m.position.set(e, foot, -n); m.castShadow = shadows; m.receiveShadow = true; m.userData.within = 160; m.name = 'sireli post';
    local.add(m);
    return { m, n, th: 0, om: 0, way: 1 };
  });
  let busy = false;

  function mend() {
    for (const q of panes) { q.broken = false; q.m.visible = true; }
    for (const q of sticks) { q.th = q.om = 0; q.m.rotation.z = 0; q.m.updateMatrix(); }
    shards.clear(); busy = false;
  }
  function touch(car, sound) {
    const h = car.y - y0 - floor;
    if (h > top - floor || h < -1.2) return;
    // the car's outline in the house's frame, and what of the glass's plane lies in it
    const dx = car.x - ox, dz = car.z - oz, ce = dx * eX + dz * eZ, cn = dx * eZ - dz * eX;
    const sin = Math.sin(car.yaw), cos = Math.cos(car.yaw), fe = sin * eX - cos * eZ, fn = sin * eZ + cos * eX;      // (its nose's way)
    const hl = car.halfLen + 0.04, hw = car.halfWid + 0.04, d = e - ce;
    let lo = Infinity, hi = -Infinity;
    for (let i = 0; i <= 12; i++) {                                    // (across it, a strip along its length at a time)
      const s = hw * (i / 6 - 1), a = fn * s, b = -fe * s;
      if (Math.abs(fe) < 1e-3) { if (Math.abs(d - a) < 0.1) { lo = Math.min(lo, cn - hl); hi = Math.max(hi, cn + hl); } continue; }
      const t = (d - a) / fe;
      if (Math.abs(t) <= hl) { const n = cn + b + fn * t; lo = Math.min(lo, n); hi = Math.max(hi, n); }
    }
    if (lo > hi) return;
    const vf = car.vx, vr = car.vy, ve = vf * fe + vr * fn, vn = vf * fn - vr * fe, v = Math.sqrt(ve * ve + vn * vn), way = ve < 0 ? -1 : 1;
    let broke = 0;
    for (const q of panes) {
      if (q.broken || q.n1 < lo || q.n0 > hi) continue;
      q.broken = true; q.m.visible = false; broke++; busy = true;
      const k = 1 / Math.max(v, 1), de = ve * k + way * 0.3, dn = vn * k;
      shards.burst(at(e, q.n0), at(e, q.n1), y0 + foot, y0 + top, de * eX + dn * eZ, de * eZ - dn * eX, Math.max(v, 1.5), SHARDS);
    }
    for (const q of sticks) if (q.th === 0 && q.n > lo && q.n < hi) { q.way = way; q.th = 0.02; q.om = Math.min(6, 1.2 + v * 0.6); busy = true; }
    if (broke) { sound?.smash?.(broke, Math.max(0.35, Math.min(1.5, v / 8))); stats.smash('glass', broke); }
  }

  return {
    panes, sticks, mend,
    update(car, dt, sound) {
      if (!car) return;
      const d = Math.abs(car.x - mx) + Math.abs(car.z - mz);
      if (d < 8) touch(car, sound); else if (busy && d > MEND) mend();
      if (!busy) return;
      shards.update(dt);
      for (const q of sticks) {
        if (q.th === 0 || q.th >= 1.55) continue;
        q.om += 9 * Math.sin(q.th) * dt; q.th = Math.min(1.55, q.th + q.om * dt);      // (it falls about its foot the way the car went)
        q.m.rotation.z = -q.way * q.th; q.m.updateMatrix();
      }
    },
  };
}
