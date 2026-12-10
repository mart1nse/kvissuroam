// Two boys of about eleven (146 cm): the pair who run along with the Äksi jogger (aksi.js) and hang about on
// the pavement by the flats in Kärkna (karkna.js). Built on the jogger's frame and gait (jogger.js) at 0.79 of
// his size with a child's bigger head; pastel clothes (a mint hoodie, a lilac jacket and a pale blue cap).
// Local frame like the jogger: facing -z, y up, metres, feet on y = 0.
// Light: one material per colour and one geometry per shape, shared by every boy in the game (Lambert, the
// jogger's shader program: nothing new to compile), and about 45 small pieces a boy.
//
// update(dt, speed, dist): runs the gait at `speed` (m/s), the stride driven by the distance run when given.
// At speed 0 he stands in his own way (`stand`: 'pockets' hands in the hoodie's pocket, 'phone' looking at a
// phone), shifting his weight; look(yaw) turns his head (radians, + to his left) towards something.
import * as THREE from 'three';
import { span, bend } from './squatter.js';

const SIZE = 0.79;                                  // 146 cm against the jogger's 185
export const STRIDE = 1.72 * SIZE;                         // metres a stride at the jogger's gait
const SHIN = 0.455, THIGH = 0.47, TORSO = 0.53, ANKLE = 0.085, UPPER = 0.315, FORE = 0.285;
const HIP = 0.955;
const SKIN = 0xf0cdb4, EYE = 0x2a2620;

export const BOYS = [
  { top: 0x9fd8c8, pants: 0x5b6170, shoe: 0xeceaf0, sole: 0xb7b9c4, hair: 0x8a5a36, hood: true, stand: 'pockets' },   // mint hoodie, grey joggers
  { top: 0xc3b2e6, pants: 0x2e3550, shoe: 0x3a3d4a, sole: 0xeeeeee, hair: 0xd8b878, cap: 0x8fb8e8, zip: 0x8f82b4, stand: 'phone' },   // lilac jacket, pale blue cap
];

// Where someone on foot at (x, z) has to be moved so that the car can never touch him (Martin 10 Dec 2026: "make
// sure that you cannot run into them"): outside the car's body grown by `m` metres, as it is now and where it will
// be in 0.15 and 0.3 s. Out by the nearer side, and always to the side of a car that is moving. Adds to `out`'s
// [dx, dz] (0, 0 when he is clear) and returns it.
const AHEAD = [0, 0.15, 0.3];
export function clearOfCar(car, x, z, m = 0.7, out = [0, 0]) {
  out[0] = out[1] = 0;
  if (!car) return out;
  const s = Math.sin(car.yaw), c = Math.cos(car.yaw);          // forward (s, -c), right (c, s)
  const wvx = car.vx * s + car.vy * c, wvz = -car.vx * c + car.vy * s;
  const hl = (car.halfLen ?? 2.4) + m, hw = (car.halfWid ?? 1.0) + m, moving = Math.abs(car.vx) > 1.5;
  for (const t of AHEAD) {
    const px = x + out[0] - car.x - wvx * t, pz = z + out[1] - car.z - wvz * t;
    const along = px * s - pz * c, across = px * c + pz * s;
    if (Math.abs(along) >= hl || Math.abs(across) >= hw) continue;
    const da = hl - Math.abs(along), dw = hw - Math.abs(across);
    if (dw <= da || moving) { const k = (across >= 0 ? 1 : -1) * (dw + 0.01); out[0] += c * k; out[1] += s * k; }
    else { const k = (along >= 0 ? 1 : -1) * (da + 0.01); out[0] += s * k; out[1] -= c * k; }
  }
  return out;
}

const mats = new Map(), geos = new Map();
const mat = (hex) => { let m = mats.get(hex); if (!m) mats.set(hex, (m = new THREE.MeshLambertMaterial({ color: hex }))); return m; };
const geo = (key, make) => { let g = geos.get(key); if (!g) geos.set(key, (g = make())); return g; };

export function buildBoy(look = BOYS[0], { shadows = false, seed = 0 } = {}) {
  const g = new THREE.Group();
  g.scale.setScalar(SIZE);
  const skin = mat(SKIN), top = mat(look.top), pants = mat(look.pants), shoeM = mat(look.shoe), sole = mat(look.sole), hairM = mat(look.hair);
  const mesh = (gm, m, parent = g) => { const o = new THREE.Mesh(gm, m); parent.add(o); return o; };
  const limb = (r0, r1, m) => mesh(geo(`c${r0}/${r1}`, () => new THREE.CylinderGeometry(r1, r0, 1, 8, 1)), m);
  const ball = (r, m, parent = g) => mesh(geo(`s${r}`, () => new THREE.SphereGeometry(r, 10, 8)), m, parent);

  // legs: track trousers to the ankle, trainers
  const legs = [-1, 1].map((s) => {
    const foot = new THREE.Group(); g.add(foot);
    mesh(geo('shoe', () => new THREE.BoxGeometry(0.1, 0.08, 0.27).translate(0, 0.045, -0.06)), shoeM, foot);
    mesh(geo('toe', () => new THREE.CapsuleGeometry(0.045, 0.03, 3, 8).rotateZ(Math.PI / 2).translate(0, 0.04, -0.19)), shoeM, foot);
    mesh(geo('sole', () => new THREE.BoxGeometry(0.108, 0.025, 0.3).translate(0, 0.012, -0.065)), sole, foot);
    return { s, foot, thigh: limb(0.085, 0.07, pants), shin: limb(0.07, 0.055, pants), knee: ball(0.07, pants), hipBall: ball(0.088, pants), ankle: ball(0.055, pants) };
  });

  // torso: hips in the trousers, the hoodie or jacket a little loose over a slim body
  const torso = new THREE.Group(); g.add(torso);
  mesh(geo('pelvis', () => new THREE.BoxGeometry(0.3, 0.19, 0.2).translate(0, 0.03, 0)), pants, torso);
  mesh(geo('belly', () => new THREE.CapsuleGeometry(0.135, 0.17, 4, 10).scale(1.08, 1, 0.82).translate(0, 0.2, 0)), top, torso);
  mesh(geo('chest', () => new THREE.CapsuleGeometry(0.15, 0.16, 4, 10).scale(1.08, 1, 0.78).translate(0, 0.37, 0)), top, torso);
  mesh(geo('hem', () => new THREE.CylinderGeometry(0.158, 0.168, 0.15, 12).scale(1, 1, 0.84).translate(0, 0.06, 0)), top, torso);    // (long enough to cover the hips)
  for (const s of [-1, 1]) { const d = ball(0.065, top, torso); d.position.set(s * 0.17, 0.47, 0.01); }
  mesh(geo('neck', () => new THREE.CylinderGeometry(0.048, 0.054, 0.12, 8).translate(0, 0.575, 0)), skin, torso);
  if (look.hood) {
    // the hood lying on the back of the neck, and the front pocket
    mesh(geo('hood', () => new THREE.SphereGeometry(0.12, 10, 8).scale(1.15, 0.7, 0.75).translate(0, 0.56, 0.12)), top, torso);
    mesh(geo('pocket', () => new THREE.BoxGeometry(0.22, 0.1, 0.03).translate(0, 0.17, -0.115)), top, torso);
  }
  if (look.zip) mesh(geo('zip', () => new THREE.BoxGeometry(0.012, 0.46, 0.012).translate(0, 0.32, -0.126)), mat(look.zip), torso);

  // head: a child's, bigger for the body; short hair, or a cap with the hair showing at the back
  const headG = new THREE.Group(); headG.position.y = 0.62; torso.add(headG);
  const headS = new THREE.Group(); headS.scale.setScalar(1.17); headG.add(headS);
  mesh(geo('head', () => new THREE.SphereGeometry(0.1, 14, 10).scale(0.9, 1.06, 1).translate(0, 0.1, 0)), skin, headS);
  mesh(geo('nose', () => new THREE.ConeGeometry(0.014, 0.03, 5).rotateX(-Math.PI / 2).translate(0, 0.09, -0.1)), skin, headS);
  for (const s of [-1, 1]) {
    const e = ball(0.011, mat(EYE), headS); e.position.set(s * 0.033, 0.12, -0.088);
    const ear = ball(0.022, skin, headS); ear.scale.set(0.5, 1, 0.8); ear.position.set(s * 0.09, 0.1, 0.005);
  }
  if (look.cap) {
    const capM = mat(look.cap);
    mesh(geo('capDome', () => new THREE.SphereGeometry(0.108, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2).scale(0.95, 0.85, 1.02).translate(0, 0.13, 0.005)), capM, headS);
    mesh(geo('capPeak', () => new THREE.CylinderGeometry(0.085, 0.085, 0.008, 12, 1, false, Math.PI / 2, Math.PI).scale(1, 1, 1.15).translate(0, 0.135, -0.07).rotateX(-0.12)), capM, headS);
    mesh(geo('hairBack', () => new THREE.SphereGeometry(0.1, 10, 8).scale(0.94, 0.62, 0.7).translate(0, 0.085, 0.035)), hairM, headS);
  } else {
    mesh(geo('hairCap', () => new THREE.SphereGeometry(0.107, 12, 8, 0, Math.PI * 2, 0, Math.PI * 0.6).scale(0.95, 1.05, 1.05).rotateX(0.42).translate(0, 0.11, 0.01)), hairM, headS);
    mesh(geo('fringe', () => new THREE.SphereGeometry(0.09, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.35).scale(1, 0.55, 0.9).translate(0, 0.155, -0.035)), hairM, headS);
  }

  // arms in long sleeves, bare hands
  const arms = [-1, 1].map((s) => ({ s, upper: limb(0.052, 0.046, top), fore: limb(0.046, 0.04, top), elbow: ball(0.046, top), hand: ball(0.04, skin) }));
  // his phone (the one who looks at it): held in both hands
  const phone = look.stand === 'phone' ? mesh(geo('phone', () => new THREE.BoxGeometry(0.075, 0.012, 0.15)), mat(0x1d1e24)) : null;
  g.traverse((o) => { if (o.isMesh) { o.castShadow = shadows; o.receiveShadow = false; } });

  // ---- pose
  const hip = new THREE.Vector3(), Hp = new THREE.Vector3(), A = new THREE.Vector3(), K = new THREE.Vector3();
  const S = new THREE.Vector3(), E = new THREE.Vector3(), Hd = new THREE.Vector3(), pole = new THREE.Vector3();
  const tEuler = new THREE.Euler();
  let phase = 0, breath = seed, run = 0, t = seed * 7.3, lookWant = 0, lookShown = 0;
  const stand = look.stand;
  function pose() {
    const k = run, still = 1 - k, lean = 0.13 * k;
    // standing: the weight goes slowly from one foot to the other; a tap of a foot now and then
    const sway = still * 0.035 * Math.sin(t * 0.45);
    const tap = still * Math.pow(Math.max(0, Math.sin(t * 0.8 + seed)), 12) * 0.05;
    hip.set(sway, HIP + still * 0.04 - Math.abs(sway) * 0.4 + k * 0.035 * Math.cos(2 * phase), 0);
    torso.position.copy(hip);
    const hunch = stand === 'phone' ? 0.12 * still : 0.03 * still;
    torso.rotation.set(-lean - hunch, 0.09 * k * Math.sin(phase) + still * 0.06 * Math.sin(t * 0.21), -sway * 0.9);
    lookShown += (lookWant - lookShown) * 0.08;
    const down = stand === 'phone' ? 0.42 * still : 0;
    headG.rotation.set(lean * 0.8 + hunch * 0.3 + down + Math.sin(breath) * 0.02, -0.05 * k * Math.sin(phase) + still * lookShown, sway * 0.6);
    for (const L of legs) {
      const s = L.s, th = phase + (s > 0 ? Math.PI : 0);
      const c = Math.cos(th), sn = Math.sin(th);
      const swing = sn < 0;
      const fz = -0.43 * c * k, fy = swing ? -sn * (0.13 + 0.1 * Math.max(0, c)) * k : 0;
      A.set(s * (0.1 + 0.03 * still), ANKLE + fy + (s > 0 ? tap : 0), fz + (swing ? 0.05 * -sn * k : 0) + still * s * 0.04);
      Hp.set(hip.x + s * 0.1, hip.y - 0.02, hip.z);
      pole.set(0, 0.1, -1);
      bend(A, Hp, SHIN, THIGH, pole, K);
      span(L.shin, A, K); span(L.thigh, K, Hp);
      L.knee.position.copy(K); L.hipBall.position.copy(Hp); L.ankle.position.copy(A);
      L.foot.position.set(A.x, A.y - ANKLE, A.z + 0.03);
      L.foot.rotation.set(swing ? 0.5 * -sn * k * (c < 0 ? 1 : 0.4) : 0.12 * k * (c - 0.3) * (c > 0.3 ? 1 : 0), 0, 0);
    }
    tEuler.copy(torso.rotation);
    for (const Ar of arms) {
      const s = Ar.s, th = phase + (s > 0 ? 0 : Math.PI);
      S.set(s * 0.19, TORSO - 0.06, 0.01).applyEuler(tEuler).add(hip);
      if (k > 0.5 || !stand) {
        const sw = Math.cos(th) * k;
        Hd.set(s * (0.16 - 0.03 * Math.max(0, -sw)), S.y - 0.42 + k * (0.17 + 0.06 * Math.max(0, -sw)) - (1 - k) * 0.12, -0.02 + 0.16 * sw - 0.06 * k);
        pole.set(s * 0.25, -0.6, 1);
      } else if (stand === 'phone') {
        // both hands together in front of the chest, the phone between them
        Hd.set(s * 0.045, 0.36, -0.22).applyEuler(tEuler).add(hip);
        pole.set(s * 0.7, -1, 0.2);
      } else {
        // hands in the hoodie's front pocket, elbows out a little
        Hd.set(s * 0.06, 0.17, -0.15).applyEuler(tEuler).add(hip);
        pole.set(s * 1, -0.4, 0.5);
      }
      bend(S, Hd, UPPER, FORE, pole, E);
      span(Ar.upper, S, E); span(Ar.fore, E, Hd);
      Ar.elbow.position.copy(E); Ar.hand.position.copy(Hd);
    }
    if (phone) {
      phone.visible = still > 0.5;
      phone.position.copy(arms[0].hand.position).add(arms[1].hand.position).multiplyScalar(0.5);
      phone.position.y += 0.03; phone.position.z += 0.01;
      phone.rotation.set(-0.75 - hunch, 0, 0);
    }
  }
  function update(dt, speed, dist) {
    const want = Math.min(1, speed / 2.0);
    run += (want - run) * Math.min(1, dt * 4);
    if (dist !== undefined) phase = (dist / STRIDE) * 2 * Math.PI;
    else phase += dt * (run > 0.05 ? 2 * Math.PI * 1.6 : 0);
    breath += dt * 2.4; t += dt;
    pose();
  }
  // turn the head towards something: yaw relative to where he faces, + to his left
  function lookTo(yaw) { lookWant = Math.max(-1.1, Math.min(1.1, Math.atan2(Math.sin(yaw), Math.cos(yaw)))); }
  pose();
  return { group: g, update, look: lookTo };
}
