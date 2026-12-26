// Kärkna, road 41 (Kärevere–Kärkna) through the village: the two boys from Äksi (kids.js) hang about on the
// pavement on the flats' side of the road, across from the Tartu terminal's oil depot and the Terminal Oil
// station (Martin 10 Dec 2026). One has his hands in his hoodie's pocket and looks about, the other looks at his
// phone; both watch a car that comes by, and step back from one that comes at them.
// Built through the work queue the first time the car comes near, shown within VIEW metres.
import * as THREE from 'three';
import { buildBoy, BOYS, clearOfCar } from './kids.js';
import { jobs } from '../jobs.js';
import { heroBoy } from './heroes.js';

// the pavement south of the road by the middle block (Kakskärkna), from the Land Board's orthophoto and
// OpenStreetMap's footway; ROAD: the way the road runs there (towards Kärevere, west-north-west)
const SPOT = [-3061.0, -5927.4];
const ROAD = [-0.897, -0.442];
const APART = 1.15;                     // metres between them along the pavement

export function createKarkna(scene, world, opts = {}) {
  const VIEW = opts.view ?? 300;
  const face = Math.atan2(-ROAD[1], -ROAD[0]);         // yaw facing the road (forward = (sin yaw, -cos yaw))
  const toB = Math.atan2(ROAD[0], -ROAD[1]);           // yaw from the first boy to the second
  const H = [
    // the one with his hands in his pocket, turned half to his friend and half to the road
    { x: SPOT[0], z: SPOT[1], yaw: mid(face, toB) },
    // the one with the phone, a step along the pavement, turned back towards him
    { x: SPOT[0] + ROAD[0] * APART, z: SPOT[1] + ROAD[1] * APART, yaw: mid(face, toB + Math.PI) },
  ];
  const boys = [];
  let queued = false, t = 0;
  const clear = [0, 0];

  function* build() {
    // (both or none: each looks at the other, and the frame goes on while the second is still being made)
    const made = [];
    for (let i = 0; i < H.length; i++) {
      const o = { shadows: !!opts.shadows, seed: 3 + i * 2.3 }, fig = (yield* heroBoy(i, BOYS[i].stand, o)) || buildBoy(BOYS[i], o);
      fig.group.visible = false;
      scene.add(fig.group);
      made.push({ fig, ...H[i], ox: 0, oz: 0 });
      yield;
    }
    boys.push(...made);
  }

  function update(car, dt) {
    if (!car) return;
    const dx = car.x - SPOT[0], dz = car.z - SPOT[1], d2 = dx * dx + dz * dz;
    const near = d2 < VIEW * VIEW && world.ready(SPOT[0], SPOT[1]);
    if (!near) { for (const b of boys) b.fig.group.visible = false; return; }
    if (!queued) { queued = true; jobs.add(build, 'karkna boys'); }
    t += dt;
    const sp = Math.hypot(car.vx, car.vy);
    for (let i = 0; i < boys.length; i++) {
      const b = boys[i], o = boys[1 - i];
      // a car on the pavement or coming at them: a step or two back from it, then back to the spot
      let tx = 0, tz = 0;
      const ex = b.x - car.x, ez = b.z - car.z, e = Math.hypot(ex, ez);
      if (e < 5 && e > 1e-3) { tx = (ex / e) * (5 - e) * 0.8; tz = (ez / e) * (5 - e) * 0.8; }
      if (sp > 3) {
        const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), ahead = ex * fx + ez * fz, across = -ex * fz + ez * fx;
        if (ahead > 0 && ahead < sp * 1.5 + 4 && Math.abs(across) < 2.6) { const s = across >= 0 ? 1 : -1; tx += -fz * s * (3 - Math.abs(across)); tz += fx * s * (3 - Math.abs(across)); }
      }
      const l = Math.hypot(tx, tz);
      if (l > 3) { tx *= 3 / l; tz *= 3 / l; }
      const k = Math.min(1, dt * (l > 0.1 ? 5 : 1.2));
      b.ox += (tx - b.ox) * k; b.oz += (tz - b.oz) * k;
      // never under the car, whatever it does (Martin 10 Dec: "make sure that you cannot run into them")
      const push = clearOfCar(car, b.x + b.ox, b.z + b.oz, 0.7, clear);
      b.ox += push[0]; b.oz += push[1];
      const x = b.x + b.ox, z = b.z + b.oz;
      b.fig.group.position.set(x, world.heightAt(x, z), z);
      b.fig.group.rotation.y = -b.yaw;
      b.fig.group.visible = true;
      // where they look: a car near and moving, else (the one without the phone) now and then at his friend,
      // now and then along the road
      let want = 0;
      if (e < 45 && sp > 1) want = Math.atan2(-ex, ez) - b.yaw;          // yaw of the car seen from him, less his own
      else if (i === 0) {
        const w = Math.sin(t * 0.23) + 0.6 * Math.sin(t * 0.61);
        want = w > 0.7 ? Math.atan2(o.x - b.x, -(o.z - b.z)) - b.yaw : w < -0.9 ? 0.7 : 0;
      }
      b.fig.look(-want);
      b.fig.man?.far(e);
      b.fig.update(dt, 0);
    }
  }

  return { update, boys, spot: SPOT };
}

// the yaw halfway between two
function mid(a, b) { return a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) / 2; }
