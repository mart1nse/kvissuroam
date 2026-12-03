// The penalty loop of a velodrome race (Martin 3 Dec 2026: "every time a player gets 2s or either 5s there will be a
// penalty loop on the next straight. so essentially the car goes through a loop (up and down like the small kids loop
// tracks for toy cars), where the car is not controlled by the human so it gets back to exactly the same spot where the
// loop started from. preferably loop will be done on the next straight in a time where players steering input and car
// itself is as straight as possible. this will ensure the racer who finishes first actually is first. loop time is
// then the current penalty time. 2s one loop, 5 sec 2 loops").
//
// Where (Martin 3 Dec 2026, a second go: "lets define that the penalty lap will always come in the middle of the lap ...
// it is always know that it will happen and you could already show the loop infront of you when you turn onto the
// straigth. the loop adjust pased on your trajectory constantly"): always half way along a straight (u = 0, the home
// straight's middle is 13 m short of the finish line). Whatever is owed when the car gets there is served there in one
// go, whatever the car is doing (straight or not, on the track or a wheel off it). From the moment something is owed
// the loop stands faint ahead in the middle of the next straight, where the car's way meets it, and follows the car's
// line until the car is in it. Then the car is taken out of the driver's hands: up the loop, round once (twice for
// 5 s) in exactly the seconds owed, and down onto the spot where it went in, at the speed it went in with, facing the
// same way. Its physics do not run meanwhile; the others see it go round by its positions (pitch is sent as any car's)
// and the loop's ring from the race's state ('rl', worker/race.js), and the server serves the seconds when it sees
// the car come back down there (worker/velofollow.js).
//
// The edge cases: a penalty earned before a straight's middle (wide out of the bend onto it, over the line on the
// straight itself) is served at that middle with what was owed before, as long as there are LEAD metres left to see
// the loop come; less than that, or past the middle, at the next straight's. Nothing is judged in the loop. A car in
// the air, crashed or on its side as it reaches the middle goes round as soon as it is fit again on that straight;
// not before its end (or 4 m short of the finish line's reach), the next straight's middle. On the last lap what is
// left after the home straight's middle is added to the time at the finish (worker/race.js r.pa).
//
// Light: one ring of two thin neon hoops and a faint see-through band, made once and moved, a few more for the others'
// loops (as many as loop at the same moment); no pictures.
import * as THREE from 'three';
import { where, toXZ, FIN_U, STRAIGHT_U } from './velorules.js';
import { nearest, at as courseAt } from './veloline.js';
import { loopsFor } from './veloracerules.js';

const R_MIN = 3.6, R_MAX = 9;          // m: the loop's size, from the speed it is entered at (one turn in its time)
const FLAT_U = 24;                     // |u| under this the straight is flat (the banking rises past 26 m)
const W = 3.4;                         // m across the loop's track
const LEAD = 6;                        // m before a middle: a penalty earned closer waits for the next straight's
const SHOW_U = STRAIGHT_U + 10;        // |u| under this (coming onto the straight) the loop ahead shows
// the middles of the two straights on the course's middle line (s), and the middle line's v there
const S_MID = [1, -1].map((sg) => nearest(...toXZ(0, sg * 35.7)).s);

// The pose on a loop: e from 0 to 1 over the whole of it; into out { x, y, z, pitch, yaw, roll, fwd (m/s along the
// path) }. The loop stands upright (Martin 3 Dec 2026, a second look: "make the loop straight again, however the left
// hand loop's border will have to extend lower as it is lower on the banking"): the car's middle goes round in a
// vertical circle; across the loop's track its floor slopes as the track under where it went in leans (l.roll, the
// ground's roll there), the hoop on the low side lower, the other higher (setRing: the ring sheared, not turned). The
// car's attitude in it: the way it went in (yaw, kept: the chase camera follows it), the way round (pitch) and that
// lean, turned over with it (upside down at the top, the other way round in the game's angles).
export function loopPose(l, e, out) {
  const turns = l.n, phi = Math.PI * 2 * turns * Math.max(0, Math.min(1, e)), w = (Math.PI * 2 * turns) / l.T;
  const fx = Math.sin(l.yaw), fz = -Math.cos(l.yaw), R = l.R, r = l.roll || 0;
  const a = R * Math.sin(phi), b = R * (1 - Math.cos(phi));
  out.x = l.x + fx * a; out.z = l.z + fz * a; out.y = l.y + b;
  out.yaw = l.yaw; out.pitch = phi; out.roll = r * Math.cos(phi);
  out.fwd = R * w;
  return out;
}

function ring(scene) {
  const g = new THREE.Group();
  const neon = (hex) => new THREE.MeshBasicMaterial({ color: hex, transparent: true, opacity: 0.9, depthWrite: false });
  // two hoops at the track's edges (a hoop of radius 1, made bigger by the group's scale) and the band between
  const hoop = new THREE.TorusGeometry(1, 0.02, 6, 64);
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
const SM = new THREE.Matrix4();
function setRing(g, l) {
  const r = l.roll || 0;
  // (upright, its middle R over where the car went in; sheared across the car's way so each hoop's foot is where the
  // track is: the right side (local +x) lower by tan(roll) a metre for a positive roll, as physics.js's groundRoll)
  g.matrixAutoUpdate = false;
  SM.set(1, 0, 0, 0, -Math.tan(r), 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1);
  g.matrix.makeRotationY(-l.yaw).multiply(SM).setPosition(l.x, l.y + l.R, l.z);
  g.matrixWorldNeedsUpdate = true;
  // (the hoops' and the band's radius: R, scaled on the two axes across the car's way; the band's length stays W)
  const [a, b, band] = g.userData.parts;
  a.scale.setScalar(l.R); b.scale.setScalar(l.R);
  a.scale.z = b.scale.z = 1;
  band.scale.set(l.R, 1, l.R);
  g.visible = true;
}
// the lean of the ground under a car (its wheels' contact; physics.js groundRoll), as far as a loop leans
const lean = (car) => Math.max(-0.4, Math.min(0.4, car.groundRoll ?? car.roll ?? 0));
// a ring's look: in a loop, or waiting ahead
function fade(g, k) {
  if (g.userData.k === k) return;
  g.userData.k = k;
  const [a, b, band] = g.userData.parts;
  // (ahead the band a little stronger: from behind, the way the car comes, the hoops are edge on)
  a.material.opacity = b.material.opacity = 0.9; band.material.opacity = k < 1 ? 0.34 : 0.22;
}

export function createPenaltyLoop({ scene, warm = null }) {
  let owed = 0;               // s to serve at the next straight's middle
  let later = 0;              // s earned too near or past a middle: the one after
  let prevU = null;           // the car's u last frame (the middle is u = 0, crossed the way the cars go)
  let late = false;           // at the middle, not fit to go round: as soon as it is, on this straight
  let cur = null;             // the loop going on: { x, y, z, yaw, R, n, T (ms), t (s gone), sec, keep: car state }
  let mine = null;            // our ring (ahead, faint; then the loop)
  let ahead = null;           // where it stands ahead: { x, y, z, yaw, R } (eased toward the car's line)
  const others = new Map();   // racer id -> their ring
  const pose = {};
  const make = () => (warm ? warm.scope(() => ring(scene)) : ring(scene));
  // (along the straight the way the cars go: u grows on the home straight (v > 0), falls on the far one)
  const along = (w) => (w.v > 0 ? w.u : -w.u);
  const fit = (car) => !(car.crash || car.tipped || car.airborne || car.inWater);
  // the last place on this straight a late loop may start: short of the finish line's reach, or the banking
  const lastAlong = (w, R) => (w.v > 0 ? FIN_U - R - 4 : FLAT_U);
  const hide = () => { if (mine && !cur) mine.visible = false; ahead = null; };

  return {
    // all that is owed (the HUD, the finish)
    get owed() { return owed + later; },
    get active() { return !!cur; },
    owe(sec, car = null) {
      // (too near a middle to see it come, or past it on this straight: the next one's)
      const w = car && where(car.x, car.z), a = w && along(w);
      if (w && Math.abs(w.u) < STRAIGHT_U && a > -LEAD && !(late && a < lastAlong(w, R_MAX))) later += sec;
      else owed += sec;
    },
    // a new race, or out of it: nothing owed, no loop
    reset(car = null) {
      if (cur && car) this.end(car);
      owed = later = 0; cur = null; prevU = null; late = false;
      hide();
    },
    // Each frame out of a loop: the loop ahead follows the car's line; true when the car is at the middle and goes
    // round now
    ready(car) {
      if (cur) return false;
      const w = where(car.x, car.z), a = along(w), was = prevU;
      prevU = a;
      const onStraight = Math.abs(w.u) < STRAIGHT_U;
      // (crossed a middle the way the cars go, on a straight: what was earned too late for this one is due next)
      const crossed = onStraight && was != null && was < 0 && a >= 0 && a - was < 12;
      let go = false;
      if (crossed) {
        if (owed > 0) { if (fit(car)) go = true; else late = true; }
      } else if (late) {
        if (!onStraight || a >= lastAlong(w, this.size(car.vx))) late = false;
        else if (fit(car)) go = true;
      }
      // (off the straight, into the bend: what was earned too late for its middle is the next one's)
      if (!onStraight && later > 0 && !late) { owed += later; later = 0; }
      if (go) { late = false; return true; }
      this.aim(car, w, a);
      return false;
    },
    // the loop ahead: in the middle of the straight coming, where the car's way meets it, as big as its speed makes it
    aim(car, w, a) {
      if (owed <= 0 && !late) { hide(); return; }
      if (!late && !(a < 0 && Math.abs(w.u) < SHOW_U)) { hide(); return; }
      const sMid = S_MID[w.v > 0 ? 0 : 1];
      const R = this.size(Math.max(car.vx, 8));
      let x, z, yaw;
      if (late) { x = car.x; z = car.z; yaw = car.yaw; }
      else {
        const mid = courseAt(sMid), fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw);
        const tx = Math.sin(mid.yaw), tz = -Math.cos(mid.yaw), c = fx * tx + fz * tz;
        // (headed along the straight: where its way meets the middle; still turning onto it: across from where it is)
        let lat = nearest(car.x, car.z).lat;
        if (c > 0.8) { const d = -a / c; lat = nearest(car.x + fx * d, car.z + fz * d).lat; }
        const hw = mid.hw + 1;
        lat = Math.max(-hw, Math.min(hw, lat));
        const q = courseAt(sMid, lat);
        x = q.x; z = q.z;
        // (facing the way the car will go in: its heading, as far as it is along the straight)
        let d = car.yaw - mid.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
        yaw = mid.yaw + Math.max(-0.35, Math.min(0.35, d));
      }
      const y = car.y;
      const roll = lean(car);
      if (!ahead) ahead = { x, y, z, yaw, R, roll };
      else {
        const k = 0.15;
        let d = yaw - ahead.yaw; d = Math.atan2(Math.sin(d), Math.cos(d));
        ahead.x += (x - ahead.x) * k; ahead.z += (z - ahead.z) * k; ahead.y += (y - ahead.y) * k;
        ahead.yaw += d * k; ahead.R += (R - ahead.R) * k; ahead.roll += (roll - ahead.roll) * k;
      }
      mine ||= make();
      setRing(mine, ahead);
      fade(mine, 0.8);
    },
    size(v) { const { n, dur } = loopsFor(Math.max(owed, 1)); return Math.max(R_MIN, Math.min(R_MAX, (v * (dur / n)) / (Math.PI * 2))); },
    // Into the loop: the car's state kept, what is owed now served (all of it, in one go). Returns the loop's figures
    // for the server ({ x, z, y, yaw, R, n, T }).
    start(car) {
      const { n, dur } = loopsFor(owed);
      const R = this.size(car.vx);
      cur = { x: car.x, y: car.y, z: car.z, yaw: car.yaw, roll: lean(car), R, n, T: dur * 1000, t: 0, sec: owed,
        keep: { vx: car.vx, vy: car.vy, yawRate: car.yawRate, pitch: car.pitch, roll: car.roll, y: car.y, hy: car.hy } };
      owed = 0; ahead = null;
      car.looping = true;
      mine ||= make();
      setRing(mine, cur);
      fade(mine, 1);
      return { x: cur.x, z: cur.z, y: cur.y, yaw: cur.yaw, roll: Math.round(cur.roll * 1000) / 1000, R, n, T: cur.T };
    },
    // One frame of it (instead of the car's physics). true while it goes on.
    drive(car, dt) {
      if (!cur) return false;
      cur.t += dt;
      const e = (cur.t * 1000) / cur.T;
      if (e >= 1) { this.end(car); return false; }
      loopPose(cur, e, pose);
      car.x = pose.x; car.z = pose.z; car.y = car.hy = pose.y;
      car.pitch = pose.pitch; car.roll = pose.roll; car.yaw = pose.yaw;
      // (its speed along the loop, all the way round: the engine, the speedometer and the others' pages keep the pace it
      // went in with; the revs and the throttle stay as they were, the physics not running. Martin 3 Dec 2026: "keep my
      // car sound when on the loops")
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
      cur = null; prevU = null;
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
        if (g.userData.at !== l.at) { g.userData.at = l.at; setRing(g, l); fade(g, 1); }
        g.visible = true;
      }
    },
  };
}
