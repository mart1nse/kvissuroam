// The SkyWheel on Katajanokka turns, and takes a car for a ride (Martin, 28 Dec 2026: "skywheel helsinki - make it possible to dfive on to it and then it will take you
// for a loop. you can use arrows to look rigth left and jump of at any time"). In the place of three of its cabins hangs an open gondola with a floor for a car. It waits
// at the deck as a car comes near; driven onto, it takes the car once round. The arrows turn the view, GAS (or the handbrake) leaps off that way, BRAKE holds the wheel.
//
// The stand, deck and ramps, and what a car meets of them, are tools/hel/blender/allas.py's; what turns is skywheel.py's, whose figures R, HANG and SLOT are the ones
// here. The gondola's floor is a vehicle's top to the wheels (src/cars/tops.js), carried as the TV tower's lift is (src/world/tln/teletornlift.js).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { askBake, bakedModels, bakedMesh, bakeMat } from '../tln/bake.js';

export const HUB = [769.6, 24.3, 10275.8];
const R = 17.9, HANG = 2.61, M = 30, SLOT = (2 * Math.PI) / M, CABINS = M - 3;
const HX = 1.2, HZ = 3.0, STEP = 0.14;                 // (the gondola's floor: half its width, half its length along the wheel, how much it stands over the deck)
const BOTTOM = HUB[1] - R - HANG;                       // (the floor's height at the deck)
const NEAR = 900, HOME = 95, TURN = 2 * Math.PI;
const RIDE = TURN / 42, SOFT = 0.055, IDLE = TURN / 75, FETCH = 0.75;      // (rad/s: a ride's pace, how softly it starts and stops in rad/s², nobody on it, the gondola coming down for a car)
const BOARD_S = 0.8, OFF_S = 0.7, AIM_S = 0.28, LONG = 2.75;               // (LONG: half the longest car it takes)
const EAST = Math.PI / 2;
const turnTo = (a, b) => Math.atan2(Math.sin(b - a), Math.cos(b - a));
const ease = (k) => k * k * (3 - 2 * k);

// (its lines stand over the dial, some 28 letters wide at most)
export function createSkywheel(scene, world, { shadows = true, note = () => {} } = {}) {
  let asked = false, built = false, ready = false, group = null, rotor = null, gondola = null;
  const pools = [], others = [], m = new THREE.Matrix4();
  // (where the gondola is, from the bottom, on its way south, up and round; how fast it goes)
  let th = 1.1, w = IDLE, far = 1e9, seen = false;
  let st = 'idle', t = 0, gone = 0, leave = false, armed = false, noteAt = 0, topsOn = false, theirs = null, noted = 0;
  const from = { x: 0, z: 0, yaw: 0 }, last = { x: 0, y: 0, z: 0, yaw: 0 };
  let along = 0;                                         // (the way the car stands on it: 0 north, π south)
  const cam = { k: 0, a: 0, w: 0, t: 0, dir: 1 }, pos = new THREE.Vector3(), look = new THREE.Vector3();
  const top = { x: HUB[0], z: 0, y: 0, yaw: 0, hl: HZ, hw: HX, h: STEP, flat: true, paved: true, bevel: 0.4, drop: STEP, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 }, TOPS = [top], NONE = [];
  const zOf = (a) => HUB[2] + R * Math.sin(a), yOf = (a) => HUB[1] - R * Math.cos(a) - HANG;

  function* build() {
    const got = yield* bakedModels('skywheel');
    if (!got) return;
    group = new THREE.Group(); group.name = 'SkyWheel';
    // (its pieces go where they are put by hand each frame: no ball kept round them, no box behind which they are taken to be hidden)
    group.userData.noGroupCull = group.userData.noOcc = true;
    const whole = (name) => {
      const g = new THREE.Group(); g.name = `SkyWheel ${name}`;
      for (const { part, geo } of got[name]) { const o = bakedMesh(part, geo, { x: 0, y: 0, z: 0, shadows: shadows && part !== 'lamp', name: `SkyWheel ${name}` }); o.userData.noOcc = true; g.add(o); }
      return g;
    };
    rotor = whole('rotor'); rotor.position.set(...HUB); group.add(rotor);
    yield;
    gondola = whole('gondola'); group.add(gondola);
    for (let k = 0; k < 3; k++) { const o = gondola.clone(); o.visible = false; others.push(o); group.add(o); }
    for (const { part, geo } of got.cabin) {
      const im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies'), CABINS);
      im.name = 'SkyWheel cabins'; im.castShadow = shadows && part !== 'lamp'; im.receiveShadow = true; im.userData.noOcc = true;
      im.boundingSphere = new THREE.Sphere(new THREE.Vector3(...HUB), R + 4);
      im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      pools.push(im); group.add(im);
    }
    put();
    haze.inAside(group, false);                          // (not in the car's mirror: some hundred spokes a few dots wide there)
    scene.add(group);
    ready = true;
  }

  // everything where the wheel's turn has it
  function put() {
    rotor.rotation.x = -th;
    gondola.position.set(HUB[0], yOf(th), zOf(th));
    top.x = HUB[0]; top.z = zOf(th); top.y = yOf(th) - STEP; top.bevel = st === 'idle' ? 0.4 : 0;
    for (let i = 0; i < CABINS; i++) {
      const a = th + (i + 2) * SLOT;
      let k = 1;
      for (let j = 0; j < others.length; j++) if (others[j].visible && Math.abs(turnTo(a, others[j].userData.a)) < 0.32) k = 0;      // (somebody else's gondola is there)
      m.makeScale(k, k, k).setPosition(HUB[0], HUB[1] - R * Math.cos(a), zOf(a));
      for (let j = 0; j < pools.length; j++) m.toArray(pools[j].instanceMatrix.array, i * 16);
    }
    for (let j = 0; j < pools.length; j++) pools[j].instanceMatrix.needsUpdate = true;
  }

  const home = () => Math.abs(turnTo(th, 0)) < 0.002;
  const free = (msg, ms = 1400) => { st = 'idle'; leave = true; if (msg) note(msg, ms); };

  // The wheel with nobody of ours on it: down for a car that is near, else with whoever rides it, else slowly round.
  function idle(d, dt) {
    const left = turnTo(th, 0);
    if (d < HOME) {
      if (home()) { th = 0; w = 0; return; }
      const v = Math.sign(left) * Math.min(FETCH, Math.sqrt(2 * 0.5 * Math.abs(left)) + 0.03);
      w += (v - w) * Math.min(1, dt * 4);
      th = Math.abs(w * dt) >= Math.abs(left) && Math.sign(w) === Math.sign(left) ? 0 : th + w * dt;
      if (Math.abs(turnTo(th, 0)) < 0.002) th = 0;
    } else if (theirs !== null) { th += turnTo(th, theirs) * Math.min(1, dt * 6); w = 0; }
    else { w += (IDLE - w) * Math.min(1, dt); th += w * dt; }
    if (th > Math.PI) th -= TURN; else if (th < -Math.PI) th += TURN;
  }

  return {
    info: () => ({ ready, st, th, w, gone, home: home(), theirs, cam: { ...cam }, others: others.filter((o) => o.visible).length, at: [HUB[0], yOf(th), zOf(th)] }),
    carried: () => st !== 'idle',
    // the file as the car comes, its pieces in the queue
    update(at) {
      far = Math.hypot(at.x - HUB[0], at.z - HUB[2]);
      if (!asked && far < NEAR + 500) { asked = true; askBake('skywheel'); }
      if (!built && far < NEAR) { built = true; jobs.add(build, 'the SkyWheel'); }
    },
    // the others' cars that ride it, and the wheel itself when nobody of ours drives (once a frame, after `before` or without it)
    show(remotes, car, dt, driving) {
      if (!ready) return;
      seen = far < NEAR + 100;
      group.visible = seen;
      let n = 0; theirs = null;
      for (let i = 0; seen && i < remotes.length; i++) {
        const o = remotes[i];
        if (!o || o.y === undefined || Math.abs(o.x - HUB[0]) > 0.7 || o.y < BOTTOM + 0.6) continue;
        const dy = o.y + HANG - HUB[1], dz = o.z - HUB[2], r = Math.hypot(dy, dz);
        if (Math.abs(r - R) > 0.8) continue;
        const a = Math.atan2(dz, -dy);
        if (theirs === null) theirs = a;
        if (n >= others.length || Math.abs(turnTo(a, th)) < 0.1) continue;
        const g = others[n++]; g.userData.a = a; g.visible = true; g.position.set(HUB[0], yOf(a), zOf(a));
      }
      for (; n < others.length; n++) others[n].visible = false;
      if (!seen) return;
      if (!driving && st !== 'idle') free();
      if (st === 'idle') { idle(driving ? far : 1e9, dt); put(); }
    },
    // before the car's step. True while the wheel has the car: the controls are the ride's then
    before(car, ctl, dt, busy = false) {
      if (!ready || !car) return false;
      const near = far < 60;
      if (st !== 'idle' && (Math.abs(car.x - last.x) > 0.6 || Math.abs(car.z - last.z) > 0.6 || Math.abs(car.y - last.y) > 2.5)) free();       // (put somewhere else: R, H, the map, the garage)
      const gas = (ctl?.up || 0) > 0.3 || !!ctl?.handbrake, dx = car.x - HUB[0], dz = car.z - HUB[2], floor = Math.abs(car.y - BOTTOM) < 0.6;
      if (st === 'idle') {
        if (leave && (Math.abs(dx) > 4.2 || Math.abs(dz) > 5)) leave = false;
        if (!leave && near && home() && floor && !busy && !car.crash && !car.tipped && !car.airborne && !car.rocket?.flight && Math.abs(dx) < 1.1 && Math.abs(dz) < 1.9) {
          const v = Math.hypot(car.vx, car.vy), now = performance.now();
          if (car.halfLen > LONG) { if (now > noted) { noted = now + 4000; note('TOO LONG FOR THE SKYWHEEL', 1800); } }
          else if (v > 11) { if (now > noted) { noted = now + 2500; note('SLOWER ONTO THE SKYWHEEL', 1500); } }
          else {
            st = 'board'; t = 0; gone = 0; th = w = 0; armed = false;
            from.x = car.x; from.z = car.z; from.yaw = car.yaw;
            along = Math.cos(car.yaw) >= 0 ? 0 : Math.PI;          // (turned the shorter way along the wheel)
            note('◀ ▶ LOOK · GAS JUMPS OFF', 4000); noteAt = now + 4000;
          }
        }
      }
      if (st !== 'idle') {
        if (!gas) armed = true;
        t += dt;
        const y0 = yOf(th), z0 = zOf(th);
        if (st === 'board') { if (t >= BOARD_S) { st = 'ride'; t = 0; } }
        else if (st === 'ride' || st === 'aim') {
          // (it eases off before the deck; BRAKE holds it wherever it is)
          const leftOver = TURN - gone, want = (ctl?.down || 0) > 0.3 ? 0 : Math.min(RIDE, Math.sqrt(2 * SOFT * Math.max(0, leftOver)) + 0.012);
          w += Math.max(-0.35 * dt, Math.min(SOFT * 1.6 * dt, want - w));
          gone += w * dt; th = turnTo(0, gone);
          if (st === 'ride' && armed && gas && !(gone < 0.02 && t < 0.3)) { st = 'aim'; t = 0; from.yaw = last.yaw; }
          else if (st === 'ride' && gone >= TURN - 0.002) { th = w = 0; st = 'off'; t = 0; from.yaw = last.yaw; }
          else if (st === 'aim' && t >= AIM_S) this.leap(car);
        } else if (st === 'off' && t >= OFF_S) free('ONCE ROUND THE SKYWHEEL', 2200);
        if (st !== 'idle') {
          const dy = yOf(th) - y0; car.y += dy; car.hy += dy; car.z += zOf(th) - z0;
          if (car.lastGround !== null && car.lastGround !== undefined) car.lastGround += dy;      // (no bump felt from the floor rising)
          if (car.roofG) for (let i = 0; i < car.roofG.length; i += 3) car.roofG[i] += dy;
          const now = performance.now();
          if (st === 'ride' && now > noteAt) { noteAt = now + 500; note(`${Math.round(yOf(th) - BOTTOM)} M UP · GAS JUMPS OFF`, 900); }
        }
      }
      if (st !== 'idle') put();
      const want = near && (st !== 'idle' || home());
      if (want !== topsOn) { topsOn = want; world.setTops('skywheel', want ? TOPS : NONE); }
      return st !== 'idle';
    },
    // the way a leap goes: where the view looks, but never along the wheel, whose rims stand there, and straight across it by the deck, for its legs and rails
    way() {
      const s = Math.sin(cam.a), c = Math.cos(cam.a), least = Math.max(0.6, 0.98 - Math.max(0, yOf(th) - BOTTOM - 3) * 0.1), side = Math.abs(s) < least ? (s < 0 ? -least : least) : s;
      return Math.atan2(side, (c < 0 ? -1 : 1) * Math.sqrt(1 - side * side));
    },
    // off it, with the wheel's own way through the air
    leap(car) {
      const yaw = this.way(), vz = R * Math.cos(th) * w, vy = R * Math.sin(th) * w;
      st = 'idle'; leave = true;
      world.setTops('skywheel', NONE); topsOn = false;
      car.yaw = yaw; car.yawRate = 0;
      car.vx = 13 - Math.cos(yaw) * vz; car.vy = Math.sin(yaw) * vz;
      car.y += 0.12; car.hy += 0.12; car.vyUp = 3 + vy; car.airborne = true;
      last.yaw = yaw;
      note('OFF THE SKYWHEEL', 1200);
    },
    // after the car's step: held where the gondola has it
    after(car) {
      if (!ready || !car || st === 'idle') return;
      let x = HUB[0], z = zOf(th), yaw = along;
      if (st === 'board') { const e = ease(Math.min(1, t / BOARD_S)); x = from.x + (x - from.x) * e; z = from.z + (z - from.z) * e; yaw = from.yaw + turnTo(from.yaw, along) * e; }
      else if (st === 'off') yaw = from.yaw + turnTo(from.yaw, EAST) * ease(Math.min(1, t / OFF_S));
      else if (st === 'aim') yaw = from.yaw + turnTo(from.yaw, this.way()) * ease(Math.min(1, t / AIM_S));
      car.x = x; car.z = z; car.yaw = yaw; car.vx = car.vy = car.yawRate = 0;
      const y = yOf(th);
      if (Math.abs(car.y - y) > 0.3 || car.airborne) { car.y = car.hy = y; car.vyUp = 0; car.airborne = false; car.airTime = 0; }
      last.x = x; last.y = car.y; last.z = z; last.yaw = yaw;
    },
    // The view on it: behind and over the car, looking out past it. It starts towards the city's centre and drifts round slowly; the arrows turn it, and after the
    // first press it stays where it was turned. Hands back the lens it wants.
    view(tg, camPos, camLook, fov, dt, steer, off, smooth) {
      const on = st !== 'idle' && st !== 'off' && !off;
      if (on && cam.k === 0) { cam.a = -EAST - 0.35; cam.t = cam.w = 0; cam.dir = 1; }
      cam.k += ((on ? 1 : 0) - cam.k) * (1 - Math.exp(-(on ? 1.6 : 2.6) * Math.min(dt, 0.25)));
      if (!on && cam.k < 0.002) cam.k = 0;
      if (!(cam.k > 0)) return fov;
      if (on) {
        if (Math.abs(steer) > 0.05) cam.dir = 0;
        const want = Math.abs(steer) > 0.05 ? steer * 1.1 : cam.dir * 0.05 * Math.min(1, cam.t / 3);
        cam.w += (want - cam.w) * (1 - Math.exp(-6 * Math.min(dt, 0.25)));
        cam.t += dt; cam.a += dt * cam.w;
      }
      const ax = Math.sin(cam.a), az = -Math.cos(cam.a);
      pos.set(tg.x - ax * 9.5, tg.y + 3.4, tg.z - az * 9.5);
      pos.y = Math.max(pos.y, world.heightAt(pos.x, pos.z) + 1.6);
      look.set(tg.x + ax * 12, tg.y - 0.2, tg.z + az * 12);
      const k = smooth(cam.k);
      camPos.lerp(pos, k); camLook.lerp(look, k);
      return fov + (66 - fov) * k;
    },
    // what of it moves by itself, for the picture built up over several frames (main.js moversPut): under our car its gondola, which is asked for first and throws no
    // corner shade on what it passes; then the wheel, if there is room for one box more
    moving(temporal, n, most, small, ours) {
      if (!ready || !seen || n >= most) return n;
      if (ours) { if (st === 'idle') return n; temporal.mover(gondola, GLO, GHI, NOROAD); small?.goes(gondola.matrixWorld, 1.4, 2.8, 3.1); return n + 1; }
      if (far > 260 || (st === 'idle' && w === 0)) return n;
      temporal.mover(rotor, RLO, RHI, NOROAD);
      return n + 1;
    },
  };
}
const GLO = new THREE.Vector3(-1.4, -0.25, -3.1), GHI = new THREE.Vector3(1.4, 2.8, 3.1), RLO = new THREE.Vector3(-2.2, -R - 0.6, -R - 0.6), RHI = new THREE.Vector3(2.2, R + 0.6, R + 0.6), NOROAD = [0, -1e4, 0, 0, 0];
