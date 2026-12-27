// What stands on the circuit's own road for whoever drives the rallycross track inside it (Martin, 27 Dec 2026: "build also the bikernieki rx track"). Its first
// bend leaves the start straight and its fourth the straight by the stands: in his recordings tyre walls shut the circuit's road there, and a
// lap of the circuit goes over that very ground. So, as at Ahvenisto (rallycross.js, whose standing word is "without separate modes per se"), these stacks
// come up out of the road for a car on the rallycross's way and go down again behind it: nobody on the circuit sees or meets them.
//
// Which way a car is on says the way it drives: the two tracks share some 300 m, and every metre of them the other way round.
import { RXT, CIRCUIT } from './biktrack.js';

// [from, to, a stack every so many metres, how far past the right border], metres along the rallycross track
const ROWS = [[97, 125, 2.3, 1.1], [150, 192, 4.6, 1.5], [277, 302, 2.3, 1.1]];
const SURE = 14;               // m its way that make a car the rallycross's, and m against it that make it the circuit's
const GONE = 24, GONE_S = 1.2;      // m from the course for so long
export const RX_RISE = { up: 0, on: false };
export const sunk = () => 1.4 * (1 - RX_RISE.up) ** 2;

// the stacks, a list a row: { x, z, bx, bz } (away from the course)
export function risingRows() {
  const rows = [];
  for (const [from, to, step, off] of ROWS) {
    const row = [];
    let last = null;
    for (let m = from; m <= to; m += 0.2) {
      const [x, z, bx, bz] = RXT.border(m, 1, off);
      if (last && Math.hypot(x - last.x, z - last.z) < step) continue;
      // (only on the circuit's own tarmac, where nothing else of the plans can be)
      if (CIRCUIT.find(x, z).out > 0.3 || RXT.find(x, z).out < off - 0.3) continue;
      row.push((last = { x, z, bx, bz }));
    }
    rows.push(row);
  }
  return rows;
}

// once a frame for the car that is looked at: is it on the rallycross's way? (One put somewhere else is on neither until it has driven.)
let x0 = NaN, z0 = 0, along = 0, away = 0;
export function rxWay(x, z, dt) {
  const dx = x - x0, dz = z - z0, far = Math.sqrt(dx * dx + dz * dz);
  x0 = x; z0 = z;
  if (!(far < 30)) { along = away = RX_RISE.up = 0; RX_RISE.on = false; return false; }
  if (!RXT.inBox(x, z)) RX_RISE.on = false;
  else {
    const w = RXT.find(x, z);
    if (w.i < 0 || w.out > GONE) { away += dt; if (away > GONE_S) RX_RISE.on = false; }
    else {
      away = 0;
      // (metres made good its way, forgotten off its tarmac)
      if (w.out < 1.5) {
        const go = dx * RXT.RZ[w.i] - dz * RXT.RX[w.i];
        along = Math.max(-SURE, Math.min(SURE, along + go));
        if (along >= SURE) RX_RISE.on = true; else if (along <= -SURE) RX_RISE.on = false;
      }
    }
  }
  const to = +RX_RISE.on;
  if (RX_RISE.up !== to) RX_RISE.up = to ? Math.min(1, RX_RISE.up + dt * 2) : Math.max(0, RX_RISE.up - dt * 2);
  return RX_RISE.on;
}
