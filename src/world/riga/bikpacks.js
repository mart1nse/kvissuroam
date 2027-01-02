// The walls of tyres strapped tight in black belts beside Biķernieki's drift course, and the blocks at their ends (Martin, 2 Jan 2027, with a picture of the long one on the
// west side: "soften the tire stacks"): they give under a car from every side, face, ends and back, and spring back but for some two fifths of the dent, which stay until the garage.
// Numbers alone, no page needed (tools/bik-gives-test.mjs); bikbays.js makes them with the rallycross's own, bikgive.js draws them.
//
// A thick one is a ring of points under half a metre apart, each with its way in, round a firm core (tools/riga/bikernieki/drift/plan.py, SOFT: the same figures). A wall of one row
// is a line of points down its middle with nothing firm in it: pushed from either side it goes back whole.
import { addTyreWall } from '../../cars/tyrewall.js';
import PLAN, { SETS } from './bikplan.js';

// long: a bay, m; per: its points; deep: how thick; room: how far the face and the ends go in, behind: the back; the rest as KIND in bikbays.js has it
const RING = { ring: true, room: 0.5, behind: 0.4, r: 0.4, keep: 0.4, slope: 0.21, rub: 0.5, thin: 0.6, rise: 0.08, crease: 0.4, near: 42, reach: 620, high: 1 };
const ROW = { ...RING, ring: false, room: 0.42, r: 0.35, thin: 0.15 };
export const PACK = {
  dmpack: { ...RING, long: 2.5, per: 6, deep: 1.9, names: ['dmpackb', 'dmpacka'] }, dmnear: { ...RING, long: 2.5, per: 6, deep: 2.2, high: 0.9, names: ['dmnearb', 'dmneara'], cloth: 'norx' },
  dmblock: { ...RING, long: 6.3, per: 14, deep: 2.5 }, dmblock2: { ...RING, long: 2.6, per: 6, deep: 1.3, room: 0.42, behind: 0.3, r: 0.33 },
  // (the rallycross's straight wall: tyres before a row of concrete, so its back gives little; its bays go in pairs, as drift/plan.py's `joints` lays its core)
  rxnear: { ...RING, long: 2.5, per: 6, deep: 1.5, room: 0.45, behind: 0.2, names: ['rxnear', 'rxnear'] }, rxnearend: { ...RING, long: 2.7, per: 6, deep: 1.95, room: 0.45 },
  dmpack1: { ...ROW, long: 1.3, per: 3, deep: 0.66 }, dmrow: { ...ROW, long: 2, per: 5, deep: 0.66, high: 0.65 }, dmend: { ...ROW, long: 2.3, per: 6, deep: 0.75, r: 0.38, high: 0.95 },
};
// (a cloth hung before one goes with it: its bays lie on the wall's own.)
export const PRINT = { dmprint: ['dmprintb', 'dmprinta'] };
const CORNER = 1.3;                                                            // (a corner goes in aslant, so a little further)
const named = (kind, side, n, i, names) => names[(side > 0 ? n - 1 - i : i) % names.length];          // (a print goes over two bays, in the order a driver reads them)

// every such wall as bikbays.js's runs are: its bays, its points, the boards (`rampAt`) where one of its ends meets something firm
export function packsOf(world, { baysOf, rampAt }) {
  const made = [], prints = [];
  const add = (kind, set, bays) => {
    const K = PACK[kind], { per, r, deep } = K, n = bays.length, last = n * per - 1, points = [], foot = [];
    bays.forEach((b, i) => { const c = Math.cos(b.yaw), s = Math.sin(b.yaw), o = bays[i + 1] || bays[i - 1]; b.back = o ? ((o.x - b.x) * c - (o.z - b.z) * s) * (bays[i + 1] ? 1 : -1) < 0 : false; foot.push({ x: b.x + (s * deep) / 2, z: b.z + (c * deep) / 2, yaw: b.yaw, hx: b.half, hz: deep / 2, tall: K.high }); });
    // (a point v behind the face, the t-th along the whole run; `in` the way it goes, along the run and into it)
    const at = (t, v, along, into, room) => {
      const b = bays[Math.floor(t / per)], j = t % per, c = Math.cos(b.yaw), s = Math.sin(b.yaw), way = b.back ? -1 : 1, e = b.half - r;
      let u = ((j + 0.5) / per - 0.5) * 2 * b.half;
      if (t === 0) u = -e; else if (t === last) u = e;
      u *= way;
      const a = along * way, l = Math.sqrt(a * a + into * into);
      points.push({ x: b.x + u * c + v * s, z: b.z - u * s + v * c, bx: (a * c + into * s) / l, bz: (into * c - a * s) / l, room, tyres: 5, link: true });
    };
    const ends = Math.max(1, Math.round((deep - 2 * r) / 0.45) - 1);
    if (K.ring) {
      const end = (t, in_, from, step) => { for (let q = 1; q <= ends; q++) at(t, from + (step * q * (deep - 2 * r)) / (ends + 1), in_, 0, K.room); };
      for (let t = 0; t <= last; t++) at(t, r, t === 0 ? 1 : t === last ? -1 : 0, 1, t === 0 || t === last ? K.room * CORNER : K.room);
      end(last, -1, r, 1);
      for (let t = last; t >= 0; t--) at(t, deep - r, t === 0 ? 1 : t === last ? -1 : 0, -1, t === 0 || t === last ? K.behind * CORNER : K.behind);
      end(0, 1, deep - r, -1);
    } else for (let t = 0; t <= last; t++) at(t, deep / 2, 0, 1, K.room);
    points[points.length - 1].link = false;
    const ramps = [0, n - 1].map((i, k) => {
      const b = bays[i], c = Math.cos(b.yaw), s = Math.sin(b.yaw), way = (k ? 1 : -1) * (b.back ? -1 : 1);
      return rampAt(b.x + way * b.half * c, b.z - way * b.half * s, way * c, -way * s, s, c, K.room, set ? [...PLAN.solids, ...SETS[set]] : undefined);
    }).filter(Boolean);
    if (ramps.length && world.addSolids && !set) world.addSolids(ramps);
    const W = addTyreWall(world, points, { name: 'soft wall', r, h: K.high / 5, most: 1, soft: { slope: K.slope, keep: K.keep, rub: K.rub, ring: K.ring } });
    const run = { kind, set, K, bays, W, poles: [], ramps, foot, ends: K.ring ? ends : 0, pack: true };
    made.push(run);
    return run;
  };
  for (const run of PLAN.runs) {
    const K = PACK[run[0]], P = PRINT[run[0]];
    if (!K && !P) continue;
    const bays = [...baysOf(run, K ? K.long : 2.5, (P || K.names || '').length > 1)].map(([x, z, yaw, half, k], i, l) => ({ x, z, yaw, half, k, back: false, name: P || K.names ? named(run[0], run[1], l.length, i, P || K.names) : run[0] }));
    if (K) add(run[0], run[5], bays); else prints.push(...bays.map((b) => ({ ...b, set: run[5] })));
  }
  for (const [name, x, z, yaw, , set] of PLAN.things) if (PACK[name]) add(name, set, [{ x, z, yaw, half: PACK[name].long / 2, k: 1, back: false, name }]);
  // (each cloth's bay to the wall's behind it)
  for (const p of prints) for (const run of made) for (const b of run.bays) if (!p.on && (b.x - p.x) ** 2 + (b.z - p.z) ** 2 < 0.25 && Math.cos(b.yaw - p.yaw) > 0.99) { p.on = true; (b.hung ||= []).push(p); }
  for (const p of prints) if (!p.on) console.warn('bikernieki: a print with no wall behind it', p.x, p.z);
  return made;
}
// what of the plan is made here, and not by biksides.js
export const packed = (name) => !!PACK[name] || !!PRINT[name];
// their outlines as boxes: what a stack sent rolling stops at
export const outlines = (world) => (world.bikGives || []).filter((r) => r.pack && (!r.set || r.set === 'norx')).flatMap((r) => r.foot.map((b) => [b.x, b.z, b.yaw, b.hx, b.hz, b.tall]));
