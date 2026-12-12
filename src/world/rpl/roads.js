// Rapla, the main road's own things (Martin, 12 Dec 2026, kaardista "create rapla city": "make sure that main roads
// and streets get as much details as possible"), from his Street View shots of Viljandi mnt and Jaama tn and measured
// on the Land Board's air photo (never pasted):
//   - the four crossings of Viljandi mnt with a refuge in the middle (by the Konsum Ehituskeskus, by Hepa, at Jaama
//     tn, by the school path): the kerbed island with its pale paving, a keep-right sign on a blue and white post on
//     each nose, the zebra where the photo has it (the survey's zebras there lay 1 to 2 m off, some twice);
//   - the station's turning circle: the ring of setts round the flower bed, its kerb, the broken white line round it;
//   - the steel guard rails between the carriageway and the foot and cycle path: along Viljandi mnt south-east of the
//     Konsum Ehituskeskus, round the bend of the Juuru road by the railway, the short ones at the junctions. They
//     stand where OpenStreetMap has them, moved off the map's road and path where the two met; solid to cars.
// Nothing here stands on a carriageway or a path: the islands are the road's own, the rails its edge. No street name.
import * as THREE from 'three';
import { areaKit, frame } from '../handbuilt.js';
import { groundTexturesSteps } from '../arhitekti.js';
import { createSites } from './kit.js';

const ZEBRA = 7, KEEPPOST = 46;
const unit = (u) => { const l = Math.hypot(u[0], u[1]); return [u[0] / l, u[1] / l]; };
const bearing = (u) => (Math.atan2(u[0], -u[1]) * 180 / Math.PI + 360) % 360;       // compass bearing of a map direction
const r2 = (v) => Math.round(v * 100) / 100;

// o: the middle of the zebra, u: the way the road runs, w: the zebra's width across it; the island from s0 to s1 along
// the road from o, v to the side of the road's middle (to the right of u), `half` wide each way
const CROSSINGS = [
  { name: 'ehituskeskus', o: [-378.6, 3628.4], u: [0.687, 0.726], w: 10.4, s0: -3.2, s1: 3.5, v: 0.2, half: 1.1 },
  { name: 'hepa', o: [-428.3, 3588.3], u: [0.82, 0.57], w: 9.8, s0: -4.2, s1: 1.6, v: 0, half: 1.1 },
  { name: 'jaama', o: [-693.65, 3459.65], u: [0.917, 0.399], w: 9.2, s0: -9.6, s1: -2.6, v: 0.5, half: 1.0 },      // (the island lies past the zebra here)
  { name: 'kooli', o: [-772.7, 3423.3], u: [0.894, 0.447], w: 10, s0: -2.9, s1: 1.6, v: 0.1, half: 1.1 },
].map((c) => ({ ...c, u: unit(c.u), F: frame(c.o, c.u) }));

// the zebras and the keep-right posts are the map's own props (they fall when hit): src/world/props.js
export function raplaRoadProps() {
  const out = [];
  for (const c of CROSSINGS) {
    out.push([ZEBRA, c.o[0], c.o[1], r2(bearing(c.u)), c.w]);
    const a = c.F.at(c.s0 + 0.5, c.v), b = c.F.at(c.s1 - 0.5, c.v);
    out.push([KEEPPOST, r2(a[0]), r2(a[1]), r2(bearing([-c.u[0], -c.u[1]]))], [KEEPPOST, r2(b[0]), r2(b[1]), r2(bearing(c.u))]);
  }
  return out;
}
// the survey's zebras at these crossings make way for the measured ones
export function raplaRoadClear(data) {
  const out = new Set();
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) {
      if (a[k] !== ZEBRA) continue;
      const x = a[k + 1], z = a[k + 2];
      if (CROSSINGS.some((c) => Math.hypot(x - c.o[0], z - c.o[1]) < 9.5)) out.add(`${key}:${k / data.stride}`);
    }
  }
  return out;
}

const KERB = 0xd2cfd8, PAVING = 0xdccfc0, WHITE = 0xf3f1ee, STEEL = 0x8d9096;
const dress = (group, within) => group.traverse((o) => { if (o.isMesh) o.userData.within = within; });

const islands = (list) => function* (world, group, shadows) {
  yield* groundTexturesSteps();
  yield 'frame';
  const A = areaKit(world, group, { shadows }), { p, h } = A;
  for (const c of list) {
    const mid = (c.s0 + c.s1) / 2, len = c.s1 - c.s0 - 2 * c.half;
    A.box(c.F, mid, c.v, len, c.half * 2, -0.15, 0.13, KERB);
    A.box(c.F, mid, c.v, len + 0.1, c.half * 2 - 0.3, 0.13, 0.15, PAVING);
    for (const s of [c.s0 + c.half, c.s1 - c.half]) {
      const [x, z] = c.F.at(s, c.v), y = h(x, z);
      p.add(new THREE.CylinderGeometry(c.half, c.half, 0.28, 14), KERB, x, y - 0.01, z);
      p.add(new THREE.CylinderGeometry(c.half - 0.15, c.half - 0.15, 0.02, 14), PAVING, x, y + 0.14, z);
    }
    yield;
  }
  yield* A.K.finishSteps();
  dress(group, 380);
};

// the station's turning circle: its middle, the flower bed's and the ring's radius
export const CIRCLE = { at: [-568.6, 3336.0], bed: 2.9, ring: 6.05 };
function* circle(world, group, shadows) {
  yield* groundTexturesSteps();
  yield 'frame';
  const A = areaKit(world, group, { shadows }), { p, h, K } = A;
  const [cx, cz] = CIRCLE.at, R = CIRCLE.ring, r0 = CIRCLE.bed, F = frame(CIRCLE.at, [1, 0]);
  const out = (t) => Math.sqrt(Math.max(0, R * R - t * t)), inn = (t) => (Math.abs(t) < r0 ? Math.sqrt(r0 * r0 - t * t) : 0);
  K.ribbon(F, -R, R, (t) => -out(t), (t) => -inn(t), 'paver', true, 2);
  yield;
  K.ribbon(F, -R, R, inn, out, 'paver', true, 2);
  yield;
  for (let k = 0; k < 20; k++) {                                   // the bed's kerb stones
    const a = (k / 20) * Math.PI * 2, x = cx + Math.cos(a) * r0, z = cz + Math.sin(a) * r0;
    p.box(0.16, 0.3, 0.94, KERB, x, h(x, z) + 0.02, z, -a);
  }
  for (let k = 0; k < 24; k++) {                                   // the broken white line round the ring
    const a = (k / 24) * Math.PI * 2, x = cx + Math.cos(a) * (R - 0.1), z = cz + Math.sin(a) * (R - 0.1);
    p.box(0.14, 0.02, 0.85, WHITE, x, h(x, z) + 0.1, z, -a);
  }
  yield;
  yield* A.K.finishSteps();
  dress(group, 380);
}

// the guard rails (OpenStreetMap's, fitted between the map's road and path), a point every 5 m or less
const RAILS = [
  [[-962.6, 3344.6], [-959.0, 3346.4], [-955.3, 3348.2], [-952.0, 3349.7], [-948.1, 3351.6]],
  [[-407.1, 3613.6], [-407.2, 3614.9], [-406.9, 3616.6], [-405.7, 3617.9], [-404.0, 3619.7], [-401.7, 3621.6]],
  [[-280.7, 3784.4], [-282.8, 3780.8], [-284.9, 3777.2], [-286.9, 3773.6], [-288.9, 3769.9], [-290.7, 3766.1], [-293.3, 3762.2], [-295.8, 3758.3], [-298.4, 3754.4], [-300.9, 3750.5], [-303.4, 3746.6], [-305.7, 3743.2], [-307.9, 3739.8], [-310.1, 3736.4], [-312.3, 3733.0], [-314.6, 3729.6], [-317.1, 3725.7], [-319.6, 3721.8], [-322.2, 3717.9], [-324.7, 3714.0], [-327.3, 3710.1], [-329.8, 3706.2], [-332.0, 3702.9], [-334.2, 3699.5], [-336.4, 3696.1], [-338.6, 3692.7], [-340.8, 3689.4], [-342.9, 3686.2], [-345.3, 3683.0], [-347.8, 3679.5], [-350.4, 3676.0], [-353.1, 3672.5], [-355.9, 3669.1], [-358.7, 3665.7], [-361.3, 3662.3], [-364.0, 3658.8]],
  [[-269.4, 3460.2], [-273.3, 3463.0], [-277.3, 3465.7], [-281.3, 3468.3], [-285.2, 3471.0], [-289.1, 3473.6], [-293.0, 3476.2], [-297.1, 3478.9], [-301.2, 3481.7], [-305.3, 3484.4], [-309.5, 3487.2], [-313.6, 3489.9], [-317.7, 3492.7], [-320.8, 3494.8], [-323.7, 3497.0], [-326.3, 3499.3], [-328.9, 3501.6], [-331.4, 3503.9]],
  [[-338.4, 3514.0], [-340.7, 3518.1], [-341.8, 3520.8], [-342.8, 3523.4], [-343.3, 3526.5], [-343.8, 3529.5], [-344.5, 3534.0], [-345.0, 3537.2], [-344.7, 3540.5], [-344.4, 3543.8], [-344.1, 3547.1], [-343.8, 3550.6], [-342.6, 3554.1], [-341.0, 3558.3], [-339.0, 3562.4], [-336.9, 3566.1], [-334.3, 3569.4], [-332.0, 3572.5], [-329.7, 3575.5], [-327.3, 3578.5], [-324.5, 3582.1], [-321.3, 3585.4], [-318.1, 3588.8]],
  [[-260.5, 3468.1], [-261.3, 3467.3], [-262.2, 3467.0], [-263.0, 3467.5], [-263.8, 3468.0], [-267.4, 3470.4], [-271.0, 3472.8], [-274.6, 3475.1], [-278.2, 3477.5], [-281.8, 3479.9], [-285.4, 3482.2], [-289.0, 3484.6]],
];
// a rail is solid from the start, whether its steel has been built yet or not
export function raplaRoadsWorld(world) {
  const solids = [];
  for (const r of RAILS) for (let i = 0; i + 1 < r.length; i++) {
    const a = r[i], b = r[i + 1], dx = b[0] - a[0], dz = b[1] - a[1];
    solids.push({ x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, yaw: Math.atan2(-dz, dx), hx: Math.hypot(dx, dz) / 2, hz: 0.1 });
  }
  world.addSolids(solids);
}
const rails = (list) => function* (world, group, shadows) {
  yield* groundTexturesSteps();
  yield 'frame';
  const A = areaKit(world, group, { shadows });
  for (const k of list) {
    const r = RAILS[k];
    for (let i = 0; i + 1 < r.length; i += 8) { A.guardrail(r.slice(i, i + 9)); yield; }
    for (const q of [r[0], r[r.length - 1]]) A.p.box(0.16, 0.34, 0.1, STEEL, q[0], A.h(q[0], q[1]) + 0.6, q[1]);      // the rounded end pieces
  }
  yield* A.K.finishSteps();
  dress(group, 420);
};

const SITES = [
  { name: 'crossings east', at: [-403, 3608], near: 380, need: [[-378.6, 3628.4], [-428.3, 3588.3]], build: islands(CROSSINGS.slice(0, 2)) },
  { name: 'crossings west', at: [-733, 3441], near: 380, need: [[-693.65, 3459.65], [-772.7, 3423.3]], build: islands(CROSSINGS.slice(2)) },
  { name: 'turning circle', at: CIRCLE.at, near: 380, need: [CIRCLE.at], build: circle },
  { name: 'rails viljandi mnt', at: [-330, 3700], near: 420, need: [[-281, 3784], [-364, 3659], [-404, 3618]], build: rails([1, 2]) },
  { name: 'rails juuru tee', at: [-320, 3520], near: 420, need: [[-269, 3460], [-345, 3537], [-318, 3589]], build: rails([3, 4, 5]) },
  { name: 'rail west', at: [-955, 3348], near: 380, need: [[-955, 3348]], build: rails([0]) },
];

export function createRaplaRoads(scene, world, opts) { return createSites(scene, world, SITES, 'rpl roads', opts); }
