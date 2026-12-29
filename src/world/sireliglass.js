// The lower panes of Sireli 7a's glazed gable (sireli.js), the way in from the terrace (Martin, 27 Dec 2026: "drive thourgh the windowy part so
// you can enter the livign room / kitchen"): a pane bursts as the car touches it (shards.js), the slim posts beside it are knocked flat, and all of it
// stands again once the car has gone. Nothing of it stops a car.
// And a glass railing on an upper floor (Martin, 29 Dec 2026, upstairs in the Kaubamaja: "could i drive through the glass here and jump down?"; `glass` in a
// hall's plan, src/world/tartu/halls.js): each pane has its piece of the handrail on it, which goes down with it onto whatever floor lies there.
import * as THREE from 'three';
import { BOX } from '../race/landmarks.js';
import { bakeMat } from './tln/bake.js';
import { glassShards } from './shards.js';
import { stats } from '../stats.js';

const SHARDS = 110, MEND = 70;          // (pieces a pane; m from the house at which it is whole again)

// group: the scene's; local: the house's own frame (x = e, z = -n, heights over y0); e: the glass's plane; bays: [[n0, n1] ...]; posts: [n ...];
// foot, top: heights; at: (e, n) -> the map. hand: a handrail on the panes { w, h, hex }; rest: (x, z) -> the height things come to lie at, if not the floor's; mendAt: MEND's own figure here
export function breakGlass(world, group, local, { e, bays, posts, foot, top, floor, y0, at, hex, shadows, hand = null, rest = null, name = 'sireli', mendAt = MEND }) {
  const [ox, oz] = at(0, 0), [ex, ez] = at(1, 0), eX = ex - ox, eZ = ez - oz;               // (one metre of e on the map; n is (eZ, -eX))
  const [mx, mz] = at(e, (bays[0][0] + bays[bays.length - 1][1]) / 2);
  const shards = glassShards(world, group, SHARDS * bays.length, { floor: rest || (() => y0 + floor) });
  const wood = hand && new THREE.MeshBasicMaterial({ color: hand.hex }), lie = hand ? hand.h / 2 + 0.01 : 0;       // (lit as the hall round it is: no lamp of the scene reaches in there)
  function handrail(n0, n1) {
    const m = new THREE.Mesh(BOX(hand.w, hand.h, n1 - n0), wood), n = (n0 + n1) / 2, y = top + hand.h / 2;
    m.position.set(e, y, -n); m.userData.within = 120; m.name = `${name} handrail`;
    local.add(m);
    return { m, n, y, ve: 0, vy: 0, vn: 0, turn: 0, roll: 0, state: 0 };         // (0 on its glass, 1 falling, 2 lying)
  }
  // (it flies on with some of the car's speed, turning as it goes, and lies flat where it comes down)
  function fall(q, dt) {
    const p = q.m.position, r = q.m.rotation;
    q.vy -= 9.81 * dt; p.x += q.ve * dt; p.y += q.vy * dt; p.z -= q.vn * dt; r.y += q.turn * dt; r.z += q.roll * dt;
    const at0 = at(p.x, -p.z), y = (rest ? rest(at0[0], at0[1]) - y0 : floor) + lie;
    if (p.y < y) { p.y = y; r.z = 0; if (q.vy < -2) { q.vy *= -0.2; q.ve *= 0.4; q.vn *= 0.4; q.turn *= 0.4; q.roll = 0; } else q.state = 2; }
    q.m.updateMatrix();
  }
  const panes = bays.map(([n0, n1]) => {
    const g = new THREE.PlaneGeometry(n1 - n0, top - foot).rotateY(-Math.PI / 2).translate(e, (foot + top) / 2, -(n0 + n1) / 2);
    const m = new THREE.Mesh(g, bakeMat('clear'));
    m.userData.within = 120; m.name = `${name} pane`;
    local.add(m);
    return { m, n0, n1, broken: false, rail: hand ? handrail(n0, n1) : null };
  });
  const paint = new THREE.MeshLambertMaterial({ color: hex }), bar = BOX(0.08, top - foot, 0.09).translate(0, (top - foot) / 2, 0);
  const sticks = posts.map((n) => {
    const m = new THREE.Mesh(bar, paint);
    m.position.set(e, foot, -n); m.castShadow = shadows; m.receiveShadow = true; m.userData.within = 160; m.name = `${name} post`;
    local.add(m);
    return { m, n, th: 0, om: 0, way: 1 };
  });
  let busy = false;

  function mend() {
    for (const q of panes) {
      q.broken = false; q.m.visible = true;
      const r = q.rail;
      if (r?.state) { r.state = 0; r.m.position.set(e, r.y, -r.n); r.m.rotation.set(0, 0, 0); r.m.updateMatrix(); }
    }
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
      if (q.rail) { const r = q.rail, a = Math.random() - 0.5; r.state = 1; r.ve = ve * (0.8 + 0.2 * a) + way * 0.6; r.vn = vn * 0.8 + a; r.vy = 1.5 + Math.random(); r.turn = a * 5; r.roll = way * -3; }
      const k = 1 / Math.max(v, 1), de = ve * k + way * 0.3, dn = vn * k;
      shards.burst(at(e, q.n0), at(e, q.n1), y0 + foot, y0 + top, de * eX + dn * eZ, de * eZ - dn * eX, Math.max(v, 1.5), SHARDS);
    }
    for (const q of sticks) if (q.th === 0 && q.n > lo && q.n < hi) { q.way = way; q.th = 0.02; q.om = Math.min(6, 1.2 + v * 0.6); busy = true; }
    if (broke) { sound?.smash?.(broke, Math.max(0.35, Math.min(1.5, v / 8))); stats.smash('glass', broke); }
  }

  return {
    panes, sticks, mend,
    dispose() { shards.dispose(); for (const q of panes) { q.m.geometry.dispose(); q.rail?.m.geometry.dispose(); } wood?.dispose(); paint.dispose(); bar.dispose(); },
    update(car, dt, sound) {
      if (!car) return;
      const d = Math.abs(car.x - mx) + Math.abs(car.z - mz);
      if (d < 8) touch(car, sound); else if (busy && d > mendAt) mend();
      if (!busy) return;
      shards.update(dt);
      if (hand) for (const q of panes) if (q.rail.state === 1) fall(q.rail, dt);
      for (const q of sticks) {
        if (q.th === 0 || q.th >= 1.55) continue;
        q.om += 9 * Math.sin(q.th) * dt; q.th = Math.min(1.55, q.th + q.om * dt);      // (it falls about its foot the way the car went)
        q.m.rotation.z = -q.way * q.th; q.m.updateMatrix();
      }
    },
  };
}
