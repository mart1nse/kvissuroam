// Raketti, the tower at Linnanmäki that shoots people straight up, takes a car (Martin, 28 Dec 2026: "in linnanmäki, i think there is something that shoots you
// straight up. perhaps allow for the car to go onto it, and theen shoot to the air?").
// Its carriage rests at the foot with a deck for a car on its west side, a ramp up to it from three sides. A car that comes onto the deck is drawn to its middle and
// a count from three begins: steering turns the disc under it, so it is aimed, brake lets it off. Then up at 40 m/s; near the mast's head the carriage stops and the
// car flies on, some 80 m higher, and once it is clear of the head it is given speed the way its nose points, more with gas held. No parachute: it lands on its wheels.
// The shapes, and where they stand, are tools/hel/blender/raketti.py's (raketti.json, bake/raketti.bin); the ramps, the walls and the mast linnanmaki.py's.
// Asked by main.js once each: before(), after() round the car's physics step, show() for the others' cars, view() for the camera, update() as every place's.
// (as the TV tower's lift, src/world/tln/teletornlift.js: the deck is a vehicle top, src/cars/tops.js, moved with the car on it before the step)
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { askBake, bakedMesh, bakedModels } from '../tln/bake.js';
import PLACE from './raketti.json';

const { rest: REST, half: HALF, foot: FOOT } = PLACE, [X, Z] = PLACE.at;
const FAR = 700, NEAR = 560;               // m: its file is asked for, and it is built
const BOARD = 0.5, COUNT = 3;              // s: the car drawn to the middle, the count
const UP = 40, ACC = 48, STOP = 150;       // the shot, m/s and m/s²
const LET_GO = 45, TOP = 53;               // m over its rest: where the car flies on, and the highest the carriage may go
const DOWN = 11, SLOW = 4;                 // m/s, m/s²: its way back
const HEAD = FOOT + 62.5;                  // m: over the mast's head, where a car may go sideways
const PUSH = 21, PUSH_GAS = 36, PUSH_A = 34;       // m/s, m/s²: the way the nose points
const TURN = 1.7;                          // rad/s: the disc under a car that steers
const TOPS = [], NONE = [];
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a)), ease = (k) => k * k * (3 - 2 * k);

export function createRaketti(scene, world, { shadows = true, note = () => {}, clunk = () => {} } = {}) {
  const top = { x: X, z: Z, y: REST - 0.1, yaw: 0, hl: HALF, hw: HALF, h: 0.1, flat: true, paved: true, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 };
  TOPS[0] = top;
  let asked = false, built = false, ready = false, topsOn = false;
  let deck = null, disc = null, fire = null;
  let h = 0, v = 0;                         // the carriage over its rest, its pace
  let st = 'idle', t = 0, leave = false, braked = false, said = 0, gas = 0;      // idle, board, count, shoot, fly
  const at = { x: 0, z: 0, yaw: 0, aim: 0, px: 0, pz: 0, y: 0 };
  let guest = false;                        // (another player's car is on it, as this page sees it)
  const cam = { k: 0, a: 0, up: 2.4, r: 11 }, eye = new THREE.Vector3(), look = new THREE.Vector3();

  const put = (to) => { h = to < 0 ? 0 : to > TOP ? TOP : to; top.y = REST + h - 0.1; };
  const draw = (yaw) => {
    if (!ready) return;
    deck.position.y = h; disc.position.y = REST + h; disc.rotation.y = -yaw;
    fire.visible = st === 'shoot' || (guest && v > 8);
    if (fire.visible) fire.scale.y = 0.8 + 0.25 * Math.sin(performance.now() * 0.045);
  };
  const over = (car, m) => Math.abs(car.x - X) < m && Math.abs(car.z - Z) < m;

  function* build() {
    const M = yield* bakedModels('raketti');
    if (!M) return;
    const set = (model, group) => { for (const { part, geo } of M[model]) { const m = bakedMesh(part, geo, { shadows: shadows && part !== 'lamp', within: NEAR + 100, name: `raketti ${model}` }); haze.inAside(m, false); group.add(m); } };
    deck = new THREE.Group(); disc = new THREE.Group(); fire = new THREE.Group();
    set('deck', deck); set('disc', disc); set('fire', fire);
    for (const m of deck.children) m.position.y = REST;
    deck.position.set(X, 0, Z); disc.position.set(X, REST, Z); fire.position.y = REST;
    deck.add(fire);
    scene.add(deck, disc);
    ready = true;
    draw(0); fire.visible = false;
  }

  // the carriage by itself: up to a stop once the car is off it, a moment there, and down again
  function coast(car, dt) {
    if (v > 0) { v = Math.max(0, v - STOP * dt); if (v === 0) t = 0; } else if (h > 0) {
      v = Math.max(-DOWN, v - SLOW * dt, -Math.sqrt(2 * SLOW * h) - 0.3);
      // (never down onto a car that stands under it)
      if (h < 5 && car && car.y < REST + h - 1 && over(car, HALF + 2.5)) v = 0;
    } else v = 0;
    if (v) { put(h + v * dt); if (h === 0) { v = 0; if (car && over(car, 60)) clunk('lid', 0.8); } }
  }

  return {
    info: () => ({ ready, st, h, v, aim: at.aim, at: PLACE.at, rest: REST, top: LET_GO, guest }),
    carried: () => st === 'board' || st === 'count' || st === 'shoot',
    update(car) {
      if (built || !car) return;
      const d = Math.abs(car.x - X) + Math.abs(car.z - Z);
      if (d > FAR) return;
      if (!asked) { asked = true; askBake('raketti'); }
      if (d > NEAR) return;
      built = true;
      jobs.add(build, 'raketti');
    },
    // before the car's physics step: true while the tower has the car
    before(car, ctl, dt, busy = false) {
      if (!ready || !car) return false;
      const near = over(car, 60);
      if (near !== topsOn) { topsOn = near; world.setTops('raketti', near ? TOPS : NONE); }
      if (st === 'idle') {
        if (!guest) coast(near ? car : null, dt);
        if (!near) return false;
        const on = Math.abs(car.y - REST - h) < 0.6;
        if (leave && (!over(car, HALF + 0.8) || !on)) leave = false;
        if (leave || busy || guest || h > 0 || !on || !over(car, 1.7) || car.crash || car.tipped || car.rocket?.flight || car.vx * car.vx + car.vy * car.vy > 400) return false;
        st = 'board'; t = 0; braked = false; said = 0;
        at.x = car.x; at.z = car.z; at.yaw = at.aim = car.yaw;
        note('RAKETTI', 900);
      }
      if (st === 'fly') { gas = ctl?.up || 0; coast(null, dt); return false; }
      // (put somewhere else since the last frame: R, H, the map, the garage, a race's grid)
      if (busy || car.crash || Math.abs(car.x - (st === 'board' && t ? at.px : st === 'board' ? at.x : X)) > 0.6 || Math.abs(car.z - (st === 'board' && t ? at.pz : st === 'board' ? at.z : Z)) > 0.6 || Math.abs(car.y - REST - h) > 2) { st = 'idle'; leave = true; return false; }
      t += dt;
      const turn = (ctl?.right || 0) - (ctl?.left || 0), brake = (ctl?.down || 0) > 0.3 || !!ctl?.hand;
      if (st !== 'shoot') {
        at.aim = wrap(at.aim + turn * TURN * dt);
        // (the brake that stopped it here has to be let go first)
        if (!brake) braked = true; else if (braked) { st = 'idle'; leave = true; note('OFF YOU GO', 900); return false; }
      }
      if (st === 'board') {
        const k = ease(Math.min(1, t / BOARD));
        at.px = at.x + (X - at.x) * k; at.pz = at.z + (Z - at.z) * k;
        if (t >= BOARD) { st = 'count'; t = 0; }
      } else if (st === 'count') {
        const n = Math.ceil(COUNT - t);
        if (n > 0 && n !== said) { said = n; note(n === 2 ? '2 · BRAKE TO GET OFF' : `${n} · STEER TO AIM`, 1100); clunk('grate', 0.5); }
        if (t >= COUNT) { st = 'shoot'; t = 0; v = 0; note('RAKETTI!', 900); clunk('lid', 1); }
      } else {
        v = Math.min(UP, v + ACC * dt);
        const d = v * dt;
        put(h + d);
        car.y += d; car.hy += d;
        if (car.lastGround !== null && car.lastGround !== undefined) car.lastGround += d;       // (no bump felt from the floor rising)
        if (car.roofG) for (let i = 0; i < car.roofG.length; i += 3) car.roofG[i] += d;
      }
      return true;
    },
    // after it: the car held where the tower has it, let go at the top, given its way over the head
    after(car, dt) {
      if (!ready || !car) return;
      if (st === 'board' || st === 'count' || st === 'shoot') {
        car.x = st === 'board' ? at.px : X; car.z = st === 'board' ? at.pz : Z; car.yaw = at.aim;
        car.vx = car.vy = car.yawRate = 0;
        const y = REST + h;
        if (Math.abs(car.y - y) > 0.3 || car.airborne) { car.y = car.hy = y; car.vyUp = 0; car.airborne = false; car.airTime = 0; }
        if (st === 'shoot' && h >= LET_GO) {
          st = 'fly'; t = 0;
          car.hy = car.y = y + 0.3; car.vyUp = UP; car.airborne = true; car.airTime = 0.02;
          car.pitch = car.roll = car.pitchRate = car.rollRate = 0;
          at.px = car.x; at.pz = car.z; at.y = car.y;
          note('GAS TO FLY FURTHER', 1500);
        }
      } else if (st === 'fly') {
        t += dt;
        const x = car.x - at.px, z = car.z - at.pz;
        if (x * x + z * z > 25 || Math.abs(car.y - at.y) > 12 || car.crash || (t > 0.3 && !car.airborne) || t > 14) { st = 'idle'; leave = false; draw(at.aim); return; }
        at.px = car.x; at.pz = car.z; at.y = car.y;
        if (car.y > HEAD && car.vyUp > -8 && t < 5) { const to = gas > 0.3 ? PUSH_GAS : PUSH; if (car.vx < to) car.vx = Math.min(to, car.vx + PUSH_A * dt); }
      }
      draw(at.aim);
    },
    // another player's car on it: the carriage goes where that car is, unless ours is there
    show(remotes, car) {
      if (!ready) return;
      let o = null;
      if (st === 'idle' && !(car && over(car, HALF + 0.5) && Math.abs(car.y - REST - h) < 3)) {
        for (let i = 0; i < remotes.length; i++) { const r = remotes[i]; if (r && r.y > REST + 0.5 && r.y < REST + LET_GO + 2 && over(r, 1.2) && (h > 0 || r.y < REST + 14)) { o = r; break; } }
      }
      // (a car that comes down past it again is none of its)
      if (o && o.y - REST < h - 0.5) o = null;
      if (o) { v = UP; put(o.y - REST); at.aim = o.yaw ?? at.aim; }
      guest = !!o;
      if (st === 'idle') draw(at.aim);
    },
    // the camera while it has the car: from the open side in the count, below it on the way up, round behind it in the air (main.js driveCam). Gives the view's angle.
    view(camPos, camLook, tg, fov, dt, on) {
      const has = on && ready && (st === 'fly' ? t < 3.2 : st !== 'idle'), behind = at.aim + Math.PI;
      if (has && cam.k === 0) { cam.a = -2.8; cam.up = 2.6; cam.r = 11.5; }
      cam.k += ((has ? 1 : 0) - cam.k) * (1 - Math.exp(-(has ? 3 : 1.6) * dt));
      if (!has && cam.k < 0.003) cam.k = 0;
      if (cam.k === 0) return fov;
      const s = 1 - Math.exp(-2.2 * dt), fly = st === 'fly' || st === 'idle';
      cam.up += ((st === 'shoot' ? -7 : fly ? 3.6 : 2.6) - cam.up) * s;
      cam.r += ((st === 'shoot' ? 13 : fly ? 12 : 11.5) - cam.r) * s;
      if (fly) cam.a += wrap(behind - cam.a) * s;
      eye.set(tg.x + Math.sin(cam.a) * cam.r, tg.y + cam.up, tg.z - Math.cos(cam.a) * cam.r);
      const floor = world.heightAt(eye.x, eye.z) + 1.2;
      if (eye.y < floor) eye.y = floor;
      look.set(tg.x, tg.y + 1.2, tg.z);
      const k = ease(cam.k);
      camPos.lerp(eye, k); camLook.lerp(look, k);
      return fov + ((st === 'shoot' ? 78 : 66) - fov) * k;
    },
  };
}
