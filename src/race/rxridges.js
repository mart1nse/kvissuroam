// The Audru rallycross's cut markers (Martin 9 Dec 2026): low long ridges along each bend's +2 s line (rxrules.js: the
// inside border + CUT_FREE + his moved zones), as the lane dividers of a cross-country ski race. Of the mock-ups he picked
// the long shape ("lets use the longer shape, add a bit of less of them far away form the apexes") in charcoal with a
// white LINNARING and the logo's sun ("the black linnaring ones look cool!"), and how they meet a car: "if i brush them,
// then are pushed to the side. perhaps in some occasions (some higgher angles or some random less than 50%) also i could
// drive over them with a small felt bump in the car".
//
// So: a ridge 1.3 m long, 0.34 m wide, 0.24 m tall with sloped ends, 2.2 m apart at a bend's apex (its sharpest turn)
// and further apart towards its ends (5.6 m). None on the Audru circuit's own bends or within 3 m of its road (his rule:
// no objects on the circuit's road), none on the course, by a tyre wall or by the finish gantry.
//
// One instanced mesh: a hit ridge only moves (nothing built, compiled or sent to the card). A car that meets a standing
// one either drives over it (at most about half the time, more likely the squarer it crosses: the ridge stays, nudged,
// the car gets a small bump on its front wheels and then its rear) or pushes it aside: it slides and spins off low, out
// to the side it was on (the ground step of src/race/knock.js). Lying ones are pushed again. reset() stands them up.
import * as THREE from 'three';
import * as R from './rxrules.js';
import LAP from './audru.json';
import { settle } from './knock.js';
import { roundAll } from '../still.js';
import { stoneKnock } from '../cars/stones.js';
import { stats } from '../stats.js';
import { HOME } from '../world/prn/audruhome.js';
import { TRACTOR_R } from '../world/tln/tyrewear.js';

const BL = 1.3, BW = 0.34, TL = 0.9, H = 0.24;       // m: base length and width, top edge length, height
const MASS = 6;
const NEAR_A = 2.2, FAR_A = 5.6;                       // m apart at the apex, at the bend's ends
const COLOURS = { body: '#3a3b42', word: '#efebe8', sun: '#e59ac4' };
const wrap = (i) => ((i % R.N) + R.N) % R.N;
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

// the circuit's road: how far (x, z) is inside its edge (m, + inside), from its lap points on a 20 m grid
const CP = LAP.pts, CHW = LAP.hw, GC = 20, grid = new Map();
CP.forEach(([x, z], i) => { const k = `${Math.floor(x / GC)},${Math.floor(z / GC)}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); });
function inCircuit(x, z) {
  let v = -Infinity;
  const cx = Math.floor(x / GC), cz = Math.floor(z / GC);
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (const i of grid.get(`${cx + dx},${cz + dz}`) || []) v = Math.max(v, CHW[i] - Math.hypot(CP[i][0] - x, CP[i][1] - z));
  return v;
}

// a bend's ridges: { x, z, yaw } along its +2 s line, from the apex out both ways
function bendSpots(k) {
  const out = []; let acc = 0, prev = null, onCircuit = false;
  // (its points in the course's order: the bend over point 0 from its first point before the end round past 0)
  let i0 = 0;
  if (R.BEND_K[0] === k && R.BEND_K[R.N - 1] === k) while (i0 > -R.N && R.BEND_K[wrap(i0 - 1)] === k) i0--;
  for (let j = i0; j < i0 + R.N; j++) {
    const i = wrap(j);
    if (R.BEND_K[i] !== k) continue;
    if (inCircuit(R.P[i][0], R.P[i][1]) > 0) onCircuit = true;
    const sd = R.BEND[i], d = (sd > 0 ? R.WL[i] : R.WR[i]) + R.CUT_FREE + R.SHIFT[i];
    const q = [R.P[i][0] + sd * R.NX[i] * d, R.P[i][1] + sd * R.NZ[i] * d];
    if (prev) acc += Math.hypot(q[0] - prev[0], q[1] - prev[1]);
    const a = R.P[wrap(i - 10)], b = R.P[i], c = R.P[wrap(i + 10)];
    let turn = Math.atan2(c[0] - b[0], c[1] - b[1]) - Math.atan2(b[0] - a[0], b[1] - a[1]);
    turn = Math.abs(Math.atan2(Math.sin(turn), Math.cos(turn)));
    prev = q; out.push({ q, acc, turn, i });
  }
  if (onCircuit || out.length < 3) return [];
  let ax = 0;
  for (let j = 1; j < out.length; j++) if (out[j].turn > out[ax].turn) ax = j;
  const A = out[ax].acc, L0 = A - out[0].acc || 1, L1 = out[out.length - 1].acc - A || 1, end = out[out.length - 1].acc;
  const step = (s) => NEAR_A + (FAR_A - NEAR_A) * Math.pow(Math.min(1, s < A ? (A - s) / L0 : (s - A) / L1), 1.3);
  const at = (s) => {
    let j = 1;
    while (j < out.length - 1 && out[j].acc < s) j++;
    const a = out[j - 1], b = out[j], u = (s - a.acc) / ((b.acc - a.acc) || 1);
    return { x: a.q[0] + (b.q[0] - a.q[0]) * u, z: a.q[1] + (b.q[1] - a.q[1]) * u, yaw: Math.atan2(b.q[0] - a.q[0], b.q[1] - a.q[1]), k, i: a.i };
  };
  const pick = [];
  for (let s = A; s <= end - 0.7; s += step(s)) pick.push(at(s));
  for (let s = A - step(A); s >= out[0].acc + 0.7; s -= step(s)) pick.push(at(s));
  return pick;
}

// every bend's, less those in the way: on the course (its middle within 1 m of it), within 3 m of the circuit's road, by
// a tyre wall's stack or the tractor tyre, by the finish gantry's towers
export function ridgeSpots(RX) {
  const stacks = RX.walls.flatMap((w) => w.pts), [tx, tz] = RX.tractor;
  const towers = [[R.FINISH[0], R.FINISH[1]], RX.R[R.FINISH_I]];
  const spots = [];
  for (let k = 0; k < R.BENDS; k++) {
    for (const s of bendSpots(k)) {
      const ex = Math.sin(s.yaw) * BL / 2, ez = Math.cos(s.yaw) * BL / 2;
      const ends = [[s.x - ex, s.z - ez], [s.x, s.z], [s.x + ex, s.z + ez]];
      if (ends.some(([x, z]) => R.where(x, z).out < 1 || R.inCorridor(x, z))) continue;
      if (ends.some(([x, z]) => inCircuit(x, z) > -3)) continue;
      if (ends.some(([x, z]) => stacks.some((p) => Math.hypot(p[0] - x, p[1] - z) < 1.1) || Math.hypot(tx - x, tz - z) < TRACTOR_R + 1.1)) continue;
      if (ends.some(([x, z]) => towers.some((p) => Math.hypot(p[0] - x, p[1] - z) < 2.2))) continue;
      if (ends.some(([x, z]) => Math.hypot(x - HOME.x, z - HOME.z) < 20)) continue;   // (the spawn's apron: Martin 9 Dec, none there)
      if (spots.some((o) => Math.hypot(o.x - s.x, o.z - s.z) < 1.9)) continue;      // (where two bends' rows meet)
      spots.push(s);
    }
  }
  return spots;
}

// the ridge: its long faces carry the picture (u along, v up), the ends the picture's plain corner
function ridgeGeometry() {
  const pos = [], uv = [];
  const quad = (p, t) => { for (const k of [0, 1, 2, 0, 2, 3]) { pos.push(...p[k]); uv.push(...t[k]); } };
  const uz = (z) => (z + BL / 2) / BL;
  quad([[-BW / 2, 0, -BL / 2], [-BW / 2, 0, BL / 2], [0, H, TL / 2], [0, H, -TL / 2]], [[0, 0], [1, 0], [uz(TL / 2), 1], [uz(-TL / 2), 1]]);
  quad([[BW / 2, 0, BL / 2], [BW / 2, 0, -BL / 2], [0, H, -TL / 2], [0, H, TL / 2]], [[0, 0], [1, 0], [1 - uz(-TL / 2), 1], [1 - uz(TL / 2), 1]]);
  for (const s of [-1, 1]) {
    const tri = s < 0 ? [[-BW / 2, 0, -BL / 2], [0, H, -TL / 2], [BW / 2, 0, -BL / 2]] : [[BW / 2, 0, BL / 2], [0, H, TL / 2], [-BW / 2, 0, BL / 2]];
    for (const p of tri) { pos.push(...p); uv.push(0.01, 0.03); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.computeVertexNormals();
  return g;
}

// the long face's picture (1.3 m by 0.29 m up the slope): charcoal, the logo's sun disc with its three cuts and the
// wordmark in white, both in the middle of the face (the top edge is 0.9 m of the 1.3)
function facePicture(phone, COLOURS) {
  const W = phone ? 256 : 512, Hh = Math.round(W * 0.22);
  const c = document.createElement('canvas'); c.width = W; c.height = Hh;
  const x = c.getContext('2d'), s = W / 512;
  x.fillStyle = COLOURS.body; x.fillRect(0, 0, W, Hh);
  const cy = Hh * 0.52, r = Hh * 0.26, sx = W * 0.5 - 118 * s;
  x.fillStyle = COLOURS.sun; x.beginPath(); x.arc(sx, cy, r, 0, Math.PI * 2); x.fill();
  x.fillStyle = COLOURS.body;
  for (const [o, h] of [[0.12, 0.08], [0.32, 0.1], [0.55, 0.14]]) x.fillRect(sx - r, cy + r * (0.05 + o * 1.5), 2 * r, r * h * 1.5 + 1);
  x.fillStyle = COLOURS.word; x.textBaseline = 'middle'; x.textAlign = 'left';
  x.font = `italic 900 ${Math.round(Hh * 0.36)}px "Avenir Next", "Futura", "Century Gothic", "Trebuchet MS", sans-serif`;
  x.fillText('LINNARING', sx + r + 10 * s, cy + 2 * s);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// spots: from ridgeSpots; groundY(x, z); mid, near: a car this near mid is looked at
// colours: the face's body, word and sun (Rapla's supermoto loop has its own); glow: how much of the face shines
// unlit (0 here: a pastel neon row there, Martin 15 Dec 2026, "this time make them in a lighter neony color")
export function createRidges({ group, spots, groundY, mid, near = 650, phone = false, shadows = true, sound = null, colours = COLOURS, glow = 0, name = 'rallycross ridges' }) {
  const n = spots.length;
  const face = facePicture(phone, colours);
  const mat = new THREE.MeshLambertMaterial({ map: face });
  if (glow > 0) { mat.emissive.setScalar(glow); mat.emissiveMap = face; }
  const mesh = new THREE.InstancedMesh(ridgeGeometry(), mat, Math.max(1, n));
  mesh.count = n; mesh.name = name;
  mesh.castShadow = shadows; mesh.receiveShadow = false;
  group.add(mesh);

  // the points of one that meet the ground, from its middle of weight (a third up): the base's corners and the top's ends
  const COM = H / 3, corners = [];
  for (const a of [-1, 1]) for (const b of [-1, 1]) corners.push(new THREE.Vector3(a * BW / 2, -COM, b * BL / 2));
  for (const b of [-1, 1]) corners.push(new THREE.Vector3(0, H - COM, b * TL / 2));
  const I = MASS * (BL * BL + BW * BW) / 12;
  const up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), m4 = new THREE.Matrix4(), off = new THREE.Matrix4().makeTranslation(0, -COM, 0);
  const rs = spots.map(({ x, z, yaw }) => ({
    x, z, yaw, y: groundY(x, z), down: false, sleep: true, hitT: -9, over: false,
    p: new THREE.Vector3(), q: new THREE.Quaternion(), v: new THREE.Vector3(), w: new THREE.Vector3(), mass: MASS, I, corners, rest: 0,
  }));
  const put = (i) => { const c = rs[i]; m4.compose(c.p, c.q, one).multiply(off); mesh.setMatrixAt(i, m4); };
  function stand(i) {
    const c = rs[i];
    c.p.set(c.x, c.y + COM - 0.02, c.z); c.q.setFromAxisAngle(up, c.yaw);
    c.v.set(0, 0, 0); c.w.set(0, 0, 0); c.down = false; c.sleep = true; c.rest = 0; c.hitT = -9; c.over = false;
    put(i);
  }
  for (let i = 0; i < n; i++) stand(i);
  if (n) roundAll(mesh, 40);                     // (they move about, and are spread over the whole course)
  mesh.instanceMatrix.needsUpdate = true;

  let clock = 0;
  const bumps = [];                              // our car's rear wheels' bump to come: { t, k, side }
  const ax = new THREE.Vector3();
  // does the car's body (k: x, z, fx, fz, rx, rz, hl, hw) reach the ridge c (its ends and middle), reach m out
  function touches(c, k, reach) {
    ax.set(0, 0, 1).applyQuaternion(c.q);
    for (const t of [-0.5, 0, 0.5]) {
      const dx = c.p.x + ax.x * BL * t - k.x, dz = c.p.z + ax.z * BL * t - k.z;
      if (Math.abs(dx * k.fx + dz * k.fz) < k.hl + reach && Math.abs(dx * k.rx + dz * k.rz) < k.hw + reach) return true;
    }
    return false;
  }

  // a car's pose: { x, z, y, fx, fz, rx, rz, vx, vz (world, m/s), speed, hl, hw, loss, own }
  function hit(c, k) {
    const dx = c.p.x - k.x, dz = c.p.z - k.z;
    if (dx * dx + dz * dz > 36 || Math.abs(c.p.y - k.y) > 2.5) return false;
    const reach = c.down ? 0.18 : 0.12;
    if (!touches(c, k, reach)) { if (c.over && clock - c.hitT > 0.3) c.over = false; return false; }
    if (c.over) { c.hitT = clock; return false; }                  // (being driven over: once, until the car is off it)
    if (clock - c.hitT < (c.down ? 0.5 : 0)) return false;
    const s = k.speed, side = Math.sign(dx * k.rx + dz * k.rz) || (Math.random() < 0.5 ? -1 : 1);
    // how square the car crosses it: 0 along it, 1 straight across
    ax.set(0, 0, 1).applyQuaternion(c.q);
    const across = Math.abs(ax.x * (k.vz / (s || 1)) - ax.z * (k.vx / (s || 1)));
    // driven over: one in eight crossing at a slant, up to nearly half straight across
    if (!c.down && Math.random() < 0.12 + 0.36 * smooth((Math.asin(Math.min(1, across)) - 0.45) / 0.95)) {
      c.over = true; c.hitT = clock;
      // (nudged a little the car's way, a few degrees turned)
      c.v.set(k.vx * 0.04, 0.3, k.vz * 0.04); c.w.set(0, (Math.random() - 0.5) * 1.5, 0); c.sleep = false; c.rest = 0;
      k.loss += 0.003;
      if (k.own) { k.bump(1, side); bumps.push({ t: clock + Math.min(0.4, (k.hl * 1.2) / Math.max(2, s)), side }); }
      return true;
    }
    // pushed aside: off low and sliding, out to its side, turning about the upright and a little over
    const kk = 0.55 + Math.random() * 0.35;
    c.v.set(k.vx * kk + k.rx * side * s * (0.15 + Math.random() * 0.15), Math.min(2.2, 0.3 + s * 0.05) * (0.5 + Math.random() * 0.7), k.vz * kk + k.rz * side * s * (0.15 + Math.random() * 0.15));
    c.w.set((Math.random() - 0.5) * s * 0.12, side * (1.5 + s * 0.15) * (0.6 + Math.random() * 0.8), (Math.random() - 0.5) * s * 0.12);
    const lying = c.down;
    if (!c.down) stats.smash('prop');
    c.down = true; c.sleep = false; c.rest = 0; c.hitT = clock;
    const sq = Math.min(1, Math.max(0, (k.hw + reach - Math.abs(dx * k.rx + dz * k.rz)) / (reach + 0.35)));
    k.loss += (0.003 + 0.01 * sq) * (lying ? 0.33 : 1);
    return true;
  }

  // the small bump of a ridge under a wheel pair (1 front, -1 rear), the car's side it was on
  let ownCar = null;
  function bump(end, side) {
    const car = ownCar;
    if (!car || car.airborne || car.crash || car.tip) return;
    const s = Math.hypot(car.vx, car.vy), k = Math.sqrt(Math.min(1, s / 20));
    car.vyUp = Math.max(car.vyUp || 0, 0.25 + 0.35 * k);
    stoneKnock(car, end * (0.5 + 1.0 * k), -side * (0.3 + 0.6 * k));
    car.jolt = Math.max(car.jolt || 0, 0.25 + 0.3 * k);
    car.kerbHit = Math.max(car.kerbHit || 0, 0.15 + 0.25 * k);
    car.ridgeBump = (car.ridgeBump || 0) + 1;          // (for the tests)
  }

  const last = new Map();
  const pose = { x: 0, z: 0, y: 0, fx: 0, fz: 0, rx: 0, rz: 0, vx: 0, vz: 0, speed: 0, hl: 2.3, hw: 0.95, loss: 0, own: false, bump };
  function test(k) {
    if (k.speed < 1) return 0;
    let m = 0;
    for (const c of rs) if (hit(c, k)) m++;
    if (m && sound) sound(Math.min(1, 0.3 + k.speed / 40));
    return m;
  }

  // car: our own (vx along, vy across, in its own axes); others: [{ id, x, z, yaw }] drawn now, or null
  function update(car, dt, others = null) {
    if (!n) return;
    dt = Math.min(dt || 0.016, 0.05);
    clock += dt;
    ownCar = car;
    if (car && Math.hypot(car.x - mid[0], car.z - mid[1]) < near) {
      const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
      Object.assign(pose, { x: car.x, z: car.z, y: car.y, fx, fz, rx, rz, vx: car.vx * fx + car.vy * rx, vz: car.vx * fz + car.vy * rz,
        speed: Math.hypot(car.vx, car.vy), hl: car.halfLen || 2.3, hw: car.halfWid || 0.95, loss: 0, own: true });
      test(pose);
      if (pose.loss > 0) { const f = Math.max(0.95, 1 - pose.loss); car.vx *= f; car.vy *= f; }
      for (let j = bumps.length - 1; j >= 0; j--) if (clock >= bumps[j].t) { bump(-1, bumps[j].side); bumps.splice(j, 1); }
    } else bumps.length = 0;
    if (others && dt > 0) {
      for (const o of others) {
        if (o.x == null || Math.hypot(o.x - mid[0], o.z - mid[1]) > near) { last.delete(o.id); continue; }
        const was = last.get(o.id);
        if (was) {
          const vx = (o.x - was.x) / dt, vz = (o.z - was.z) / dt, s = Math.hypot(vx, vz);
          if (s < 120) {
            const fx = Math.sin(o.yaw), fz = -Math.cos(o.yaw);
            Object.assign(pose, { x: o.x, z: o.z, y: groundY(o.x, o.z) + 0.5, fx, fz, rx: -fz, rz: fx, vx, vz, speed: s, hl: 2.3, hw: 0.95, loss: 0, own: false });
            test(pose);
          }
          was.x = o.x; was.z = o.z;
        } else last.set(o.id, { x: o.x, z: o.z });
      }
    }
    let any = false;
    for (let i = 0; i < n; i++) {
      const c = rs[i];
      if (c.sleep) continue;
      settle(c, c.p, c.q, dt / 2, groundY); settle(c, c.p, c.q, dt / 2, groundY);
      put(i); any = true;
    }
    if (any) mesh.instanceMatrix.needsUpdate = true;
  }

  // all of them back where they stood
  function reset() {
    let any = false;
    for (let i = 0; i < n; i++) { const c = rs[i]; if (c.down || !c.sleep || c.p.x !== c.x || c.p.z !== c.z) { stand(i); any = true; } }
    if (any) mesh.instanceMatrix.needsUpdate = true;
    last.clear(); bumps.length = 0;
  }

  return { update, reset, mesh, get count() { return n; }, get knocked() { return rs.filter((c) => c.down).length; }, spots: rs };
}
