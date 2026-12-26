// What lies loose on the Helsinki Thunder circuit and stirs as a car goes by (Martin, 26 Dec 2026: "do 1, 2, 3, 4 in blender of course"): dry leaves where
// the wind has left them at the wall's foot (the thick of them are pictures: thundermarks.js), a paper cup, torn barrier tape and a handbill here and there, splinters of
// bumper and crumbs of concrete under the scrapes. How a tyre throws them and a car's wind takes them is src/race/litter.js; what they look like tools/race/blender/street.py.
// And the rubber of the races beside the line (thundermarbles.js). And the clunk of our own wheels over the iron in the road (src/audio-cover.js). Only for the eye and the ear: the car feels nothing of either.
import { LITTER, createLitter } from '../../race/litter.js';
import { wheelsOff, wheelsOver, wheelsWas } from '../ironclunk.js';
import { GAPS, STANDS, edgeAt, find, wall } from './thunderplan.js';
import { MARBLES, RUBBER, layMarbles } from './thundermarbles.js';
import { across, drifts, iron, own } from './thunderwear.js';

const leaf = { see: 38, lift: 1.6, out: 0.8, spin: 3, float: 2.2, sway: 0.2, wind: 1, air: 3.6, back: 0.45, glow: 0.2, shade: 0.75 };
const splinter = { see: 26, lift: 0.8, out: 1, spin: 4, phone: 0.5 };
const KINDS = {
  birch: { ...leaf, tint: [0xffd684, 0xe0a050] }, lime: { ...leaf, tint: [0xf4c690, 0xc08a5c] }, maple: { ...leaf, tint: [0xffa468, 0xd47444] },   // (pale and red enough: under the northern lights, which have little red, a brown leaf is black and a yellow one green)
  cup: { see: 48, lift: 0.7, out: 1.1, spin: 3, float: 0.5, wind: 0.55, air: 2.6, back: 0.25, phone: 0.7 },
  tape: { see: 55, lift: 0.28, out: 0.4, float: 1, sway: 0.08, spin: 0, wind: 0.6, air: 2.2, back: 0.8, phone: 1, shade: 0.3 },
  flyer: { see: 48, lift: 0.5, out: 0.8, spin: 1, float: 2, sway: 0.25, wind: 0.9, air: 3, back: 0.4, phone: 0.7, glow: 0.05, shade: 0.6 },
  splinta: splinter, splintb: splinter, splintc: splinter, chunk: { see: 26, lift: 0.7, out: 0.8, spin: 5, phone: 0.5, tint: [0xc9c5bc, 0x8f8b84] },
  ...(MARBLES ? RUBBER : {}),
};
const LEAVES = ['birch', 'lime', 'birch', 'maple', 'lime', 'birch'], SPLINTERS = ['splinta', 'splintb', 'splintc'];

export function createThunderLitter({ world, phone = false, sun, clunk = null }) {
  const litter = LITTER && sun ? createLitter({ world, phone, sun, kinds: KINDS, units: ['data/litter/street.bin', ...(MARBLES ? ['data/litter/units.bin'] : [])], mayLand: (x, z) => { const q = find(x, z); return q.i >= 0 && q.out < -0.12; } }) : null;
  let iro = null;

  // ---- the clunk: the iron by squares of the ground, asked of the way each of our wheels went since the last frame
  const CELL = 8, key = (x, z) => Math.floor(x / CELL) * 100003 + Math.floor(z / CELL), was = wheelsWas();
  function lids() {
    iro = new Map();
    for (const q of iron()) { const r = q.tile[0] === 'c' ? 0.1 : q.tile[0] === 'g' ? 0.29 : 0.33, kind = q.tile[0] === 'c' ? 'cap' : q.tile[0] === 'g' ? 'grate' : 'lid'; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const k = key(q.x + a * CELL, q.z + b * CELL); let l = iro.get(k); if (!l) iro.set(k, (l = [])); l.push({ x: q.x, z: q.z, r, kind }); } }
  }

  return {
    // in the circuit's own queued job. h: the road's height; pieces: what lies under the scrapes (rubs() in thunderwear.js); line: the worn line, or null
    *build(group, h, pieces, line) {
      if (clunk) { lids(); yield; }
      if (!litter) return;
      const L = litter.list(), W = wall(), lay = (kind, x, z, turn, size, tint, up = 0) => { const y = h(x, z); L.put(kind, x, y + up, z, turn, size, tint, (h(x + 0.3, z) - y) / 0.3, (h(x, z + 0.3) - y) / 0.3); };
      let n = 0;
      for (const d of drifts(() => true)) {
        const s = W[d.i], many = Math.round(12 * d.t * (0.5 + own(d.i, 71)));
        for (let j = 0; j < many; j++) {
          const r = own(d.i, 72 + j), q = own(d.i, 92 + j), t = own(d.i, 112 + j), out = d.out + 0.03 + 0.06 * q + (0.25 + 0.5 * d.t) * q * q * q + (r > 0.94 ? 0.9 * t : 0);
          lay(LEAVES[Math.floor(own(d.i, 132 + j) * 6)], s.a[0] + (s.b[0] - s.a[0]) * t - Math.sin(s.yaw) * out, s.a[1] + (s.b[1] - s.a[1]) * t - Math.cos(s.yaw) * out, r * 6.28, 1 + 0.7 * t, own(d.i, 152 + j), 0.012 * (1 - q) * d.t);
        }
        if (++n % 60 === 0) yield;
      }
      // a leaf here and there across the road; a cup, a bit of tape, a handbill by the wall, more of them by the stands and where people walk in
      for (let i = 0; i < 260; i++) { const st = own(i, 201) * 1526, [x, z] = across(st, 0.06 + 0.88 * own(i, 202)); lay(LEAVES[i % 6], x, z, own(i, 203) * 6.28, 1 + 0.5 * own(i, 204), own(i, 205)); }
      yield;
      const spots = []; for (let i = 0; i < 64; i++) spots.push([own(i, 211) < 0.5 ? 1 : -1, own(i, 212) * 1526]);
      for (const [side, st, k] of STANDS) for (let j = 0; j < 2 + k / 4; j++) spots.push([side, st + (own(st + j, 213) - 0.5) * 2.4 * k]);
      for (const [side, a, b] of GAPS) spots.push([side, a - 3 - 5 * own(a, 214)], [side, b + 2 + 5 * own(b, 215)]);
      spots.forEach(([side, st], i) => { const [x, z] = edgeAt(side, st, -0.16 - 0.8 * own(i, 216) ** 2), p = own(i, 217); lay(p < 0.44 ? 'cup' : p < 0.72 ? 'flyer' : 'tape', x, z, own(i, 218) * 6.28, 0.9 + 0.2 * own(i, 219), 0); });
      for (const b of pieces) lay(b.kind > 2 ? 'chunk' : SPLINTERS[b.kind], b.x, b.z, b.turn, b.kind > 2 ? 0.45 + 0.4 * b.k : b.k, b.kind > 2 ? own(b.x, b.z) : b.colour);
      yield;
      yield* litter.build(group, L, MARBLES ? yield* layMarbles(L, h, line, phone) : null);
    },
    // once a frame: round whom it is drawn, our own car or null (watching, a menu), the time, the other cars
    update(at, car, dt, others) {
      litter?.update(at, car, dt, others);
      if (clunk && car && iro && !car.airborne && !car.inWater) wheelsOver(car, was, iro.get(key(car.x, car.z)), clunk); else wheelsOff(was);
    },
    info: () => ({ ...litter?.info(), iron: iro ? iron().length : 0 }), litter,
  };
}
