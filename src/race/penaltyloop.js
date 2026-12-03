// The penalty loop of a velodrome race (Martin 3 Dec 2026: "every time a player gets 2s or either 5s there will be a
// penalty loop on the next straight. so essentially the car goes through a loop (up and down like the small kids loop
// tracks for toy cars), where the car is not controlled by the human so it gets back to exactly the same spot where the
// loop started from. preferably loop will be done on the next straight in a time where players steering input and car
// itself is as straight as possible. this will ensure the racer who finishes first actually is first. loop time is
// then the current penalty time. 2s one loop, 5 sec 2 loops").
//
// The seconds owed (src/race/veloracerules.js) wait for a moment on a straight where the car runs straight on the track
// (ready). Then the car is taken out of the driver's hands: up a see-through loop of track that stands there for it, round
// once (twice for 5 s) in exactly the seconds owed, and down onto the spot where it went in, at the speed it went in with,
// facing the same way. Its physics do not run meanwhile; the others see it go round by its positions (pitch is sent as
// any car's) and the loop's ring from the race's state ('rl', worker/race.js), and the server serves the seconds when it
// sees the car come back down there (worker/velofollow.js).
//
// Light: one ring of two thin neon hoops and a faint see-through band, made once and moved, a few more for the others'
// loops (as many as loop at the same moment); no pictures.
import * as THREE from 'three';
import { where, FIN_U, STRAIGHT_U } from './velorules.js';
import { nearest, at as courseAt, LEN } from './veloline.js';
import { loopsFor } from './veloracerules.js';

const R_MIN = 3.6, R_MAX = 9;          // m: the loop's size, from the speed it is entered at (one turn in its time)
const FLAT_U = 24;                     // |u| under this the straight is flat (the banking rises past 26 m)
const W = 3.4;                         // m across the loop's track

// The pose on a loop: e from 0 to 1 over the whole of it; into out { x, y, z, pitch, fwd (m/s along), up (m/s) }
export function loopPose(l, e, out) {
  const turns = l.n, phi = Math.PI * 2 * turns * Math.max(0, Math.min(1, e)), w = (Math.PI * 2 * turns) / l.T;
  const fx = Math.sin(l.yaw), fz = -Math.cos(l.yaw), R = l.R;
  out.x = l.x + fx * R * Math.sin(phi); out.z = l.z + fz * R * Math.sin(phi); out.y = l.y + R * (1 - Math.cos(phi));
  out.pitch = phi;
  out.fwd = R * w * Math.cos(phi); out.up = R * w * Math.sin(phi);
  return out;
}

function ring(scene) {
  const g = new THREE.Group();
  const neon = (hex) => new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: 0.9, depthWrite: false });
  // two hoops at the track's edges (a hoop of radius 1, made bigger by the group's scale) and the band between
  const hoop = new THREE.TorusGeometry(1, 0.012, 6, 64);
  const a = new THREE.Mesh(hoop, neon(0x7ff3ff)), b = new THREE.Mesh(hoop, neon(0xff9be6));
  a.position.x = -W / 2; b.position.x = W / 2;
  a.rotation.y = b.rotation.y = Math.PI / 2;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, W, 64, 1, true),
    new THREE.MeshBasicMaterial({ color: 0xd9c8ff, transparent: true, opacity: 0.22, side: THREE.DoubleSide, depthWrite: false }));
  band.rotation.z = Math.PI / 2;
  g.add(a, b, band);
  g.visible = false;
  g.userData.parts = [a, b, band];
  scene.add(g);
  return g;
}
// put a ring where loop l stands: its middle R over where it went in, its hoops across the car's way
function setRing(g, l) {
  g.position.set(l.x, l.y + l.R, l.z);
  g.rotation.set(0, -l.yaw, 0, 'YXZ');
  // (the hoops' and the band's radius: R, scaled on the two axes across the car's way; the band's length stays W)
  const [a, b, band] = g.userData.parts;
  a.scale.setScalar(l.R); b.scale.setScalar(l.R);
  a.scale.z = b.scale.z = 1;
  band.scale.set(l.R, 1, l.R);
  g.visible = true;
}

export function createPenaltyLoop({ scene, warm = null }) {
  let owed = 0;               // s still to serve
  let wait = false;           // owed on this straight: the loop waits for the next one (past a bend)
  let cur = null;             // the loop going on: { x, y, z, yaw, R, n, T (ms), t (s gone), sec, keep: car state }
  let mine = null;            // our ring
  const others = new Map();   // racer id -> their ring
  const pose = {};
  const make = () => (warm ? warm.scope(() => ring(scene)) : ring(scene));

  return {
    get owed() { return owed; },
    get active() { return !!cur; },
    owe(sec) { owed += sec; wait = true; },
    // a new race, or out of it: nothing owed, no loop
    reset(car = null) {
      if (cur && car) this.end(car);
      owed = 0; cur = null; wait = false;
      if (mine) mine.visible = false;
    },
    // Is this a moment to go round? On a straight, the car on the track and running straight along it, fast enough,
    // and not so near the line that the loop would reach over it. strict: the first half of the straight asks for a
    // straighter car than the second (there it takes the best it gets before the bend).
    ready(car) {
      if (owed <= 0 || cur) return false;
      if (car.crash || car.tipped || car.airborne || car.inWater) return false;
      const w = where(car.x, car.z);
      // ("on the next straight": not the one it was owed on; a bend in between)
      if (wait) { if (Math.abs(w.u) >= STRAIGHT_U) wait = false; else return false; }
      if (Math.abs(w.u) > FLAT_U || w.din > -1.2 || w.dout > -1.2) return false;
      if (!(car.vx > 6)) return false;
      const n = nearest(car.x, car.z), tan = courseAt(n.s).yaw;
      let d = car.yaw - tan; d = Math.atan2(Math.sin(d), Math.cos(d));
      // (the way along the straight: u grows on the home straight, falls on the far one; the half still ahead)
      const along = w.v > 0 ? w.u : -w.u, late = along > 2;
      const lim = late ? 0.22 : 0.09;
      if (Math.abs(d) > lim || Math.abs(car.steer) > (late ? 0.18 : 0.07) || Math.abs(car.yawRate) > (late ? 0.25 : 0.1)) return false;
      // (the loop goes R ahead and back: not over the line)
      const R = this.size(car.vx);
      if (w.v > 0 && w.u < FIN_U + 1 && w.u > FIN_U - R - 4) return false;
      if (n.s > LEN - R - 6 || n.s < 1) return false;
      return Math.abs(w.u) < STRAIGHT_U;
    },
    size(v) { const { n, dur } = loopsFor(Math.max(owed, 1)); return Math.max(R_MIN, Math.min(R_MAX, (v * (dur / n)) / (Math.PI * 2))); },
    // Into the loop: the car's state kept, what is owed now served (all of it, in one go). Returns the loop's figures
    // for the server ({ x, z, y, yaw, R, n, T }).
    start(car) {
      const { n, dur } = loopsFor(owed);
      const R = this.size(car.vx);
      cur = { x: car.x, y: car.y, z: car.z, yaw: car.yaw, R, n, T: dur * 1000, t: 0, sec: owed,
        keep: { vx: car.vx, vy: car.vy, yawRate: car.yawRate, pitch: car.pitch, roll: car.roll, y: car.y, hy: car.hy } };
      owed = 0;
      car.looping = true;
      mine ||= make();
      setRing(mine, cur);
      return { x: cur.x, z: cur.z, y: cur.y, yaw: cur.yaw, R, n, T: cur.T };
    },
    // One frame of it (instead of the car's physics). true while it goes on.
    drive(car, dt) {
      if (!cur) return false;
      cur.t += dt;
      const e = (cur.t * 1000) / cur.T;
      if (e >= 1) { this.end(car); return false; }
      loopPose(cur, e, pose);
      car.x = pose.x; car.z = pose.z; car.y = car.hy = pose.y;
      car.pitch = pose.pitch; car.roll = 0; car.yaw = cur.yaw;
      // (the speed along the ground the others' pages draw it between its positions with; up, for its sound)
      car.vx = pose.fwd; car.vy = 0; car.yawRate = 0; car.vyUp = 0;
      // (drawn as the physics has it, not leaned over its wheels: main.js settles the lean only on the ground)
      car.airborne = true;
      return true;
    },
    // out of the loop: where it went in, as it went in
    end(car) {
      if (!cur) return;
      const k = cur.keep;
      car.x = cur.x; car.z = cur.z; car.yaw = cur.yaw; car.y = k.y; car.hy = k.hy;
      car.vx = k.vx; car.vy = k.vy; car.yawRate = k.yawRate; car.pitch = k.pitch; car.roll = k.roll; car.vyUp = 0;
      car.airborne = false; car.airTime = 0;
      car.looping = false;
      cur = null;
      if (mine) mine.visible = false;
    },
    // the others' loops, from the race's state: racer id -> their loop (worker/race.js r.lp) and the server's clock
    show(loops, now) {
      for (const [id, g] of others) if (!loops.has(id)) g.visible = false;
      for (const [id, l] of loops) {
        const on = now >= l.at - 200 && now <= l.at + l.T + 400;
        let g = others.get(id);
        if (!on) { if (g) g.visible = false; continue; }
        if (!g) others.set(id, (g = make()));
        if (g.userData.at !== l.at) { g.userData.at = l.at; setRing(g, l); }
        g.visible = true;
      }
    },
  };
}
