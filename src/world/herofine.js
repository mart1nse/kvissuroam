// The local heroes as Blender made them (tools/heroes, src/world/figure.js; Martin, 26 Dec 2026: "remake the local heroes ... do it all in blender"), moving as the
// plain ones do: the same clock, the same places, the same hands. The plain ones (jogger.js, kids.js, discgolf.js, terracemum.js) are what stands there with
// ?blender=0 and where a file did not come. Every one: { group, update or pose, man }, in the frame of the plain one: facing -z, y up, the feet on y = 0.
import * as THREE from 'three';
import { Figure } from './figure.js';

const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), Z = new THREE.Vector3(0, 0, 1);
const ease = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
const hip = new THREE.Vector3(), chest = new THREE.Vector3(), lean = new THREE.Quaternion(), nod = new THREE.Quaternion(), q = new THREE.Quaternion(), foot = new THREE.Quaternion(), toe = new THREE.Quaternion();
const ankle = new THREE.Vector3(), pole = new THREE.Vector3(), hand = new THREE.Vector3(), back = new THREE.Vector3(), along = new THREE.Vector3(), t0 = new THREE.Vector3(), t1 = new THREE.Vector3(), elbow = new THREE.Vector3();
const spot = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], m4 = new THREE.Matrix4(), TAIL = [new THREE.Quaternion(), new THREE.Quaternion(), new THREE.Quaternion()], e3 = new THREE.Euler();

// a smooth line through [u, value, u, value ...] at u
function through(k, u) {
  const n = k.length >> 1; let i = 0;
  while (i < n - 2 && u > k[i * 2 + 2]) i++;
  const a = k[i * 2], b = k[i * 2 + 2], pa = k[i * 2 + 1], pb = k[i * 2 + 3], w = b - a, t = (u - a) / w;
  const ma = i ? (pb - k[i * 2 - 1]) / (b - k[i * 2 - 2]) : (pb - pa) / w, mb = i < n - 2 ? (k[i * 2 + 5] - pa) / (k[i * 2 + 4] - a) : (pb - pa) / w;
  const t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * pa + (t3 - 2 * t2 + t) * w * ma + (3 * t2 - 2 * t3) * pb + (t3 - t2) * w * mb;
}
// A way of going, for one of a given build: the foot stands still on the ground for `duty` of a stride of `long` m, rolls off over the ball of the foot, and
// swings through the air to where it comes down next. up: how high it is lifted, off: how far the heel is up as the toes leave (rad)
class Gait {
  constructor(man, { long, duty, front, off, up, heel, reach }) {
    Object.assign(this, { long, duty, front, off, heel, ANKLE: man.ANKLE, BALL: man.ANKLE * 0.3, SOLE: man.SOLE });
    this.y = this.z = this.pitch = this.toe = 0;
    this.stand(1);
    const { y, z } = this;
    this.ys = [0, y, 0.16, y + up * 0.62, 0.4, man.ANKLE + up, 0.62, man.ANKLE + up * 0.5, 0.84, man.ANKLE + reach * 0.7, 1, this.landY()];
    this.zs = [0, z, 0.15, z + long * (1 - duty) * 0.1, 0.36, mix(z, front, 0.16), 0.58, mix(z, front, 0.56), 0.86, front - 0.05, 1, front];
    this.ps = [0, off, 0.18, off * 1.25, 0.42, off * 0.9, 0.64, off * 0.3, 0.86, -heel, 1, -heel];
  }
  landY() { return this.ANKLE + Math.sin(this.heel) * 0.05; }
  stand(v) {                                                     // v: 0 it comes down .. 1 the toes leave
    const { ANKLE, BALL, SOLE } = this, flat = this.front + this.long * this.duty * v, r = Math.max(0, (v - 0.5) / 0.5), p = this.off * r * r * (1.6 - 0.6 * r), h = ANKLE - BALL;
    this.y = BALL + h * Math.cos(p) + SOLE * Math.sin(p); this.z = flat - SOLE - h * Math.sin(p) + SOLE * Math.cos(p); this.pitch = p; this.toe = 0;
    if (v < 0.16) { const d = 1 - v / 0.16; this.pitch = -this.heel * d; this.toe = this.pitch; this.y += Math.sin(this.heel) * 0.05 * d; }
  }
  at(c) {                                                        // c: how far through the stride this foot is, 0 to 1
    c -= Math.floor(c);
    if (c < this.duty) return this.stand(c / this.duty);
    const u = (c - this.duty) / (1 - this.duty);
    this.y = through(this.ys, u); this.z = through(this.zs, u); this.pitch = through(this.ps, u); this.toe = this.pitch * Math.min(1, u * 3) * 0.8;
  }
}
// one leg by the gait, k of it (0: standing, the foot `out` m from the middle and `ahead` m before it)
function step(man, g, s, c, k, wide, out, ahead, tap = 0) {
  g.at(c);
  ankle.set(mix(s * out, s * wide, k), mix(man.ANKLE + tap, g.y, k), mix(-ahead, g.z, k));
  foot.setFromAxisAngle(X, -g.pitch * k); toe.setFromAxisAngle(X, -g.toe * k);
  if (k < 1) { q.setFromAxisAngle(Y, -s * 0.16 * (1 - k)); foot.premultiply(q); toe.premultiply(q); }
  pole.set(s * 0.1, 0.1, -1);
  man.leg(s, ankle, pole, foot, toe);
}
const shoulder = (man, s, out) => out.set(s * man.WIDE, man.SHOULDER, man.DEEP).applyQuaternion(lean).add(hip);
function wideOf(man) { const J = man.file.J; man.WIDE = J.uarmR.x / man.k; man.DEEP = (J.uarmR.z - man.root.z) / man.k; }
// an arm that swings bent, w: -1 back .. 1 forward; where the hand and the elbow's way are (hand, pole)
function swung(man, s, w, open) {
  shoulder(man, s, t0);
  const a = mix(-1.05, 0.02, (w + 1) / 2), up = mix(0.02, 0.6, (w + 1) / 2), F = man.FORE + man.PALM;
  elbow.set(s * open, -Math.cos(a), -Math.sin(a)).normalize().multiplyScalar(man.UPPER).add(t0);
  hand.set(-s * mix(0.12, 0.42, (w + 1) / 2), Math.sin(up), -Math.cos(up)).normalize().multiplyScalar(F).add(elbow);
  pole.copy(elbow).sub(t1.addVectors(t0, hand).multiplyScalar(0.5));
}

// --------------------------------------------------------------- the jogger and the two boys
const RUN = { long: 1.72, duty: 0.37, front: -0.28, off: 0.8, up: 0.23, heel: 0.05, reach: 0.05 };
// the trunk and the legs of somebody who runs, k of it
function run(man, g, c, k, still, tail) {
  const L = man.THIGH + man.SHIN, phase = c * 2 * Math.PI;
  hip.set(0, man.ANKLE + L * mix(0.985, 0.938, k) + k * 0.026 * Math.cos(2 * (phase - 0.435 * 2 * Math.PI)), 0);
  const turn = 0.16 * k * Math.cos(phase), bend = 0.12 * k;
  e3.set(-bend, turn, 0.02 * k * Math.sin(phase)); lean.setFromEuler(e3);
  e3.set(bend * 0.85, -turn * 0.9, 0); nod.setFromEuler(e3);
  if (still) still();
  man.body(hip, lean, nod, 0.3);
  if (tail) {
    const bob = Math.sin(2 * phase - 0.9) * k, side = Math.sin(phase - 0.5) * k;
    e3.set(-0.16 * k - 0.1 * bob, 0, 0.2 * side); TAIL[0].setFromEuler(e3); e3.set(0.05 - 0.09 * bob, 0, 0.13 * Math.sin(phase - 1.1) * k); TAIL[1].setFromEuler(e3); e3.set(0.05 - 0.1 * bob, 0, 0.13 * Math.sin(phase - 1.7) * k); TAIL[2].setFromEuler(e3);
    man.tail(TAIL[0], TAIL[1], TAIL[2]);
  }
}
export function runnerFine(file, shadows) {
  const group = new THREE.Group(), man = new Figure(file, 1, shadows), g = new Gait(man, RUN);
  wideOf(man); group.add(man.mesh);
  let c = 0;
  function pose() {
    run(man, g, c, 1, null, true);
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, at = c + (i ? 0.5 : 0);
      step(man, g, s, at, 1, 0.075, 0.1, 0);
      swung(man, s, -Math.cos((at - 0.02) * 2 * Math.PI), 0.24);          // (each arm goes with the other leg)
      man.arm(s, hand, pole);
    }
    man.done();
  }
  // dist: m run so far, which drives the stride, so the feet stay where they stand
  function update(dt, speed, dist) { c = dist !== undefined ? dist / RUN.long : c + dt * speed / RUN.long; pose(); }
  pose();
  return { group, update, man };
}
// one of the two boys: `size` as in kids.js; stand: 'pockets' or 'phone'; phone: a mesh for his hands
export function boyFine(file, { size, stride, stand, phone = null, seed = 0, shadows = false }) {
  const group = new THREE.Group(), man = new Figure(file, size, shadows), g = new Gait(man, RUN);
  wideOf(man); group.scale.setScalar(size); group.add(man.mesh); if (phone) group.add(phone);
  let c = 0, k = 0, t = seed * 7.3, want = 0, shown = 0;
  const reading = stand === 'phone';
  function still() {                                              // standing: the weight goes slowly from one foot to the other
    const w = 1 - k, sway = w * 0.032 * Math.sin(t * 0.45), hunch = (reading ? 0.1 : 0.03) * w;
    hip.x += sway; hip.y -= Math.abs(sway) * 0.3;
    e3.set(-hunch, w * 0.06 * Math.sin(t * 0.21), -sway * 0.9); q.setFromEuler(e3); lean.multiply(q);
    shown += (want - shown) * 0.08;
    e3.set(w * ((reading ? -0.36 : 0) + Math.sin(t * 2.4 + seed) * 0.012), w * shown, sway * 0.6); q.setFromEuler(e3); nod.multiply(q);
  }
  function pose() {
    run(man, g, c, k, still, false);
    const w = 1 - k, tap = w * Math.pow(Math.max(0, Math.sin(t * 0.8 + seed)), 12) * 0.03;
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, at = c + (i ? 0.5 : 0);
      step(man, g, s, at, k, 0.08, 0.125, s * 0.05, i ? tap : 0);
      if (k > 0.5) { swung(man, s, -Math.cos((at - 0.02) * 2 * Math.PI) * k, 0.26); man.arm(s, hand, pole); }
      else if (reading) {                                         // both hands together before his chest, the phone between them
        hand.set(s * 0.042, man.SHOULDER * 0.64, -0.27).applyQuaternion(lean).add(hip); pole.set(s * 0.55, -1, 0.35);
        back.set(s * 0.75, -0.55, -0.35).normalize(); along.set(-s * 0.16, 0.62, -0.75).normalize();
        man.arm(s, hand, pole, back, along);
      } else {                                                    // in the hoodie's pocket, the elbows out a little
        hand.set(s * 0.07, 0.14, -0.13).applyQuaternion(lean).add(hip); pole.set(s, -0.5, 0.75);
        back.set(s * 0.25, 0, -1).normalize(); along.set(-s, -0.25, -0.12).normalize();
        man.arm(s, hand, pole, back, along);
      }
    }
    man.done();
    if (phone) {
      phone.visible = k < 0.5;
      man.grip(-1, -0.03, spot[0]); man.grip(1, -0.03, spot[1]);
      phone.position.addVectors(spot[0], spot[1]).multiplyScalar(0.5); phone.position.y += 0.045; phone.position.z -= 0.03;
      phone.rotation.set(0.72, 0, 0);
    }
  }
  function update(dt, speed, dist) {
    k += (Math.min(1, speed / 2) - k) * Math.min(1, dt * 4);
    if (speed > 1 && k > 0.985) k = 1; else if (!speed && k < 0.004) k = 0;
    if (dist !== undefined) c = dist / stride; else if (k > 0.05) c += dt * 1.6;
    t += dt; pose();
  }
  // turn the head towards something: yaw from where he faces, + to his left
  const look = (yaw) => { want = Math.max(-1.1, Math.min(1.1, Math.atan2(Math.sin(yaw), Math.cos(yaw)))); };
  pose();
  return { group, update, look, man };
}

// --------------------------------------------------------------- the family at their disc golf
// P: one of discgolf.js's people; stride: m of ground a stride. pose(q) as there; carry(right, n, disc): the n-th disc of a hand laid into it, in the group's parent's frame
export function putterFine(file, P, stride, shadows) {
  const group = new THREE.Group(), man = new Figure(file, P.scale, shadows), g = new Gait(man, { long: stride / P.scale, duty: 0.6, front: -0.36 * stride / P.scale, off: 0.62, up: 0.07, heel: 0.26, reach: 0.025 });
  wideOf(man); group.scale.setScalar(P.scale); group.add(man.mesh);
  const L = man.THIGH + man.SHIN, ways = [new THREE.Quaternion(), new THREE.Quaternion()], holds = [new THREE.Vector3(), new THREE.Vector3()];
  const to = (x, y, z, bx, by, bz, ax, ay, az, k) => { if (k <= 0) return; t1.set(x, y, z); hand.lerp(t1, k); t1.set(bx, by, bz); back.lerp(t1, k); t1.set(ax, ay, az); along.lerp(t1, k); };
  function pose(p) {
    const k = p.walk, u = p.putt, st = p.stance, c = p.phase / (2 * Math.PI), r = p.reach;
    // the putt: rock back and down, push forward and up, hold it, come back
    const wind = u < 0 ? 0 : ease(u / 0.42) * (1 - ease((u - 0.44) / 0.14)), go = u < 0 ? 0 : ease((u - 0.44) / 0.16) * (1 - ease((u - 0.82) / 0.18));
    const down = r * (0.1 + 0.33 * p.low);
    hip.set(0, man.ANKLE + L * mix(0.985, 0.965, Math.max(k, st)) - 0.014 * k * Math.cos(4 * Math.PI * c) - 0.05 * wind * st - down, st * (0.08 * wind - 0.11 * go) + r * 0.1);
    const bend = 0.04 * k + 0.07 * st + 0.09 * wind + 0.2 * go + r * (0.4 + 0.45 * p.low) - 0.05 * p.slump - 0.08 * p.cheer, turn = 0.09 * k * Math.cos(p.phase) + 0.12 * st - 0.16 * go;
    e3.set(-bend, turn, 0); lean.setFromEuler(e3);
    e3.set(bend * 0.6 + Math.sin(p.breath) * 0.012 - 0.3 * p.slump + 0.25 * p.cheer, -turn * 0.8, 0); nod.setFromEuler(e3);
    man.body(hip, lean, nod, 0.45);
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1;
      // the right foot forward for a putt, the left behind and up on its toes as the disc goes
      if (k > 0 || !st) step(man, g, s, c + (i ? 0.5 : 0), k, 0.07, 0.11, r * (i ? 0.12 : -0.14));
      else {
        const f = i ? 0 : 0.75 * go * st + 0.25 * st, h = man.ANKLE * 0.7, S = man.SOLE;
        ankle.set(s * 0.105, man.ANKLE + S * Math.sin(f) - h * (1 - Math.cos(f)) + (i ? 0 : 0.05 * go * st), st * (i ? -0.2 : 0.2 + 0.05 * go) - S * (1 - Math.cos(f)));
        foot.setFromAxisAngle(X, -f); q.setFromAxisAngle(Y, -s * 0.2); foot.premultiply(q); pole.set(s * 0.1, 0.1, -1);
        man.leg(s, ankle, pole, foot, i || go > 0.3 ? foot : q);
      }
    }
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1, w = -Math.cos((c + (i ? 0.5 : 0)) * 2 * Math.PI) * k;
      shoulder(man, s, chest);
      const down1 = (man.UPPER + man.FORE + man.PALM) * 0.965;
      // hanging at his side, swinging a little as he walks
      hand.set(s * (man.WIDE + 0.045), chest.y - down1 * (1 - 0.03 * Math.abs(w)), chest.z - 0.015 - 0.16 * w); back.set(s, 0, 0.1); along.set(-s * 0.05, -1, -0.12 - 0.3 * w);
      if (i) {
        // the putting hand under its disc: before the belly, down by the thigh, pushed out to the height of his chest
        to(0.13, hip.y + 0.08, -0.31, 0.5, -0.82, -0.1, -0.72, -0.05, -0.68, st);
        to(0.17, hip.y - 0.16, -0.15, 0.75, -0.62, -0.1, -0.5, -0.4, -0.75, wind * st);
        to(0.11, hip.y + 0.38, -0.66, 0.5, -0.85, 0.1, -0.12, 0.12, -1, go * st);
      } else {
        to(-0.3, chest.y - 0.36, 0.24, -1, 0.1, 0.1, -0.2, -0.75, 0.6, go * st * 0.9);
      }
      if (i || p.low < 0.5) to(s * 0.12, Math.max(0.1, mix(0.83, 0.15, p.low)), -0.5 - 0.06 * p.low, s * 0.2, 0.8, -0.5, 0, -0.55, -0.85, i ? r : r * 0.5);
      to(s * 0.3, chest.y + 0.42, -0.06, s * 0.2, 0.1, 1, s * 0.1, 1, -0.1, p.cheer);                      // both arms up
      to(s * 0.185, hip.y + 0.1, -0.03, s * 0.55, 0.25, -0.8, -s * 0.3, -0.75, -0.6, p.slump * (1 - r));                  // the hands on his hips
      pole.set(s * mix(0.3, 1.4, p.slump), -0.5, 1);
      back.normalize(); along.addScaledVector(back, -along.dot(back)).normalize();
      man.arm(s, hand, pole, back, along);
      // what he holds lies along the palm, the fingers under its rim
      t0.crossVectors(along, back); m4.makeBasis(along, t1.copy(back).negate(), t0.negate()); ways[i].setFromRotationMatrix(m4);
      holds[i].copy(hand).addScaledVector(along, 0.1 / P.scale).addScaledVector(back, -0.034 / P.scale); if (p.slump > 0) holds[i].x += s * 0.09 * p.slump / P.scale;
    }
    man.done();
  }
  function carry(right, n, disc) {
    const i = right ? 1 : 0;
    t0.set(0, 0.017 * n / P.scale, 0).applyQuaternion(ways[i]).add(holds[i]);
    disc.position.copy(t0).multiplyScalar(P.scale).applyQuaternion(group.quaternion).add(group.position); disc.quaternion.multiplyQuaternions(group.quaternion, ways[i]);
  }
  return { group, pose, carry, man };
}
// The mother in her armchair (terracemum.js; its clock). glass: a mesh or group whose 0, 0, 0 is where the fingers hold the stem; seat: how high the chair's cushion is
export function mumFine(file, glass, { scale, seat }, shadows) {
  const group = new THREE.Group(), man = new Figure(file, scale, shadows), at = new THREE.Vector3(0, man.root.y / scale, -0.07), drop = 0;
  wideOf(man); group.scale.setScalar(scale); group.add(man.mesh, glass);
  function pose(sip, look, breath) {
    const b = 0.36 - 0.12 * sip + Math.sin(breath) * 0.008;
    hip.copy(at); hip.y -= drop; lean.setFromAxisAngle(X, b);
    e3.set(-b * 0.8 + 0.1 * sip, look * (1 - sip), 0); nod.setFromEuler(e3);
    man.body(hip, lean, nod, 0.4); man.legsRest();
    // the left hand on the arm of the chair, the right with the glass over the other one, or at her lips
    hand.set(-0.4, 0.69 / scale, -0.2); back.set(-0.15, 1, 0.1).normalize(); along.set(0.12, -0.12, -1).normalize(); pole.set(-0.9, -0.5, 0.6); man.arm(-1, hand, pole, back, along);
    man.held('head', man.file.J.lip, t0); t0.divideScalar(man.k); t0.z -= 0.05; t0.y -= 0.12;
    hand.set(0.36, 0.77 / scale, -0.3).lerp(t0, sip);
    back.set(1, 0.05, mix(0.1, -0.5, sip)).normalize(); along.set(mix(-0.1, -0.75, sip), mix(-0.05, 0.25, sip), -1).normalize(); along.addScaledVector(back, -along.dot(back)).normalize(); pole.set(0.7, -0.8, 0.4);
    man.arm(1, hand, pole, back, along); man.done();
    man.grip(1, -0.028, glass.position); glass.rotation.set(0.75 * sip * sip, 0, -0.1 * (1 - sip));
  }
  pose(0, 0, 0);
  return { group, pose, man };
}
