// What stands on the circuit's own road for whoever drives the rallycross track inside it (Martin, 27 Dec 2026: "build also the bikernieki rx track"). Its first
// bend leaves the start straight for the loop the drift cars go round, and past the grass triangle it comes back onto that straight by the stands: at both
// places the circuit's road lies open to a rallycross car, and a lap of the circuit goes over that very ground. So, as at Ahvenisto (rallycross.js, whose
// standing word is "without separate modes per se"), what closes it comes up out of the road for a car on the rallycross's way and goes down again behind it:
// nobody on the circuit sees or meets it. At the first bend that is the black strapped wall of the real events (YARD and CROSS in tools/riga/bikernieki/corner.py,
// the set `rx` of bikswitch.js); here are the stacks by the stands and along the next bend.
//
// Which way a car is on says the way it drives: the two tracks share some 300 m, and every metre of them the other way round.
import { RXT, CIRCUIT } from './biktrack.js';

// [from, to, a stack every so many metres, how far past the right border], metres along the rallycross track
const ROWS = [[187, 222, 4.6, 1.5], [307, 332, 2.3, 1.1]];
const SURE = 14;               // m its way that make a car the rallycross's, and m against it that make it the circuit's
const GONE = 24, GONE_S = 1.2;      // m from the course for so long
const FACES = 0.7;             // the cosine between a car's nose and the course, for one that is put there
// (cut: the car, or whoever is looked at, was put somewhere in this frame, and whatever comes and goes stands as it is to at once: bikswitch.js)
export const RX_RISE = { up: 0, on: false, cut: true };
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

// once a frame for the car that is looked at: is it on the rallycross's way? One that is put on its course with the nose its way is at once (Martin, 2 Jan 2027, of
// "when I am on RX spawn": the drift's crowd stood in its first bend until it had driven 14 m): its spawn, R and H, the portal's way out, a race's grid. The
// circuit's start and the drift's look the other way or lie elsewhere. Whoever is put anywhere else is on neither until they have driven.
// (each has a memory of its own: ours is as it was after another one was watched)
const memory = () => ({ x: NaN, z: 0, along: 0, away: 0, on: false });
const OURS = memory(), SEEN = memory();
let who = null;                // whom we look at, null our own
const faces = (x, z, yaw) => {
  if (!RXT.inBox(x, z)) return false;
  const w = RXT.find(x, z);
  return w.i >= 0 && w.out < 1.5 && Math.sin(yaw) * RXT.RZ[w.i] + Math.cos(yaw) * RXT.RX[w.i] > FACES;
};
// (leap: m in this frame that nobody drives)
function drives(M, x, z, yaw, dt, leap) {
  const dx = x - M.x, dz = z - M.z, far = Math.sqrt(dx * dx + dz * dz);
  M.x = x; M.z = z;
  if (!(far < leap)) { M.on = faces(x, z, yaw); M.along = M.on ? SURE : 0; M.away = 0; return false; }
  if (!RXT.inBox(x, z)) M.on = false;
  else {
    const w = RXT.find(x, z);
    if (w.i < 0 || w.out > GONE) { M.away += dt; if (M.away > GONE_S) M.on = false; }
    else {
      M.away = 0;
      // (metres made good its way, forgotten off its tarmac)
      if (w.out < 1.5) {
        const go = dx * RXT.RZ[w.i] - dz * RXT.RX[w.i];
        M.along = Math.max(-SURE, Math.min(SURE, M.along + go));
        if (M.along >= SURE) M.on = true; else if (M.along <= -SURE) M.on = false;
      }
    }
  }
  return true;
}
function rise(on, now, dt) {
  const to = +(RX_RISE.on = on);
  RX_RISE.cut = now;
  if (now) RX_RISE.up = to;
  if (RX_RISE.up !== to) RX_RISE.up = to ? Math.min(1, RX_RISE.up + dt * 2) : Math.max(0, RX_RISE.up - dt * 2);
  return on;
}
// (not: on a drift run. It goes round the same loop as the rallycross, the other way, and its end runs down the start straight the rallycross's own way:
// src/race/bikdriftlap.js)
export function rxWay(x, z, yaw, dt, not = false) {
  const back = who !== null, stayed = drives(OURS, x, z, yaw, dt, Math.min(30, 4 + 130 * dt));
  if (not) { OURS.along = 0; OURS.on = false; }
  who = null;
  return rise(OURS.on, back || !stayed, dt);
}
// another car that is watched (main.js's seenTrack): a replay's own track says it (Martin, 31 Dec 2026: "if i watch the RX replay there are RX props
// shown"), so the rows stand there from its first frame, whatever it is wound to; a player's drive does, as ours
export function rxLook(at, dt) {
  const cut = who !== at.who;
  if (cut) { who = at.who; SEEN.x = NaN; }
  const stayed = drives(SEEN, at.x, at.z, at.yaw, dt, 30);
  return rise(at.lap ? at.lap === 'rx' : SEEN.on, cut || !stayed, dt);
}
