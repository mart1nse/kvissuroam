// Ahvenisto's rallycross under the wheels and to the eye: its two gravel parts beside the circuit, and the 120 m it shares with the drift course's
// loop, which are gravel or the loop's own tarmac by the way the car came (Martin, 25 Dec 2026: "start whichever trac you want going over the
// start line and thien yiyu have options where turn by your won. without separate modes per se"). The course: src/race/ahvrx.json; which way a
// car has gone: src/race/ahvrxway.js; what gives way to it for good: rxground.js.
//  - always gravel: painted into the ground's road picture (its blue, as every gravel road's), and gravel to a wheel;
//  - shared: a paler blue the ground's program knows (src/world/rxfront.js): a front rolls out from the mouth, gravel before it.
// Nothing here is a mesh, a picture or a program. The circuit's own tarmac is never touched: its edge asks first.
import COURSE from '../../race/ahvrx.json';
import { SURFACE } from '../data.js';
import { markMesh } from '../tln/multiply.js';
import { within } from './rxground.js';
import { lastSandTracks } from './seen.js';
import { RX_FRONT, MOUTH, REACH, EDGE } from '../rxfront.js';
import { createRxHalo } from '../prn/rxhalo.js';
import { createLapLine } from '../../race/lapline.js';
import { DATA } from '../../city.js';
import * as THREE from 'three';

const SPEED = 55, AWAY = -20, WHOLE = REACH + 12;          // m/s of the front; where it waits; all of it gravel
const MEETS = 652;                                       // the course's point at the drift course's barrier
const always = within(COURSE.always), both = within(COURSE.both), F = RX_FRONT.value;

export function rallycrossWorld(world) {
  const over = (world.vectors.overPaint ||= []);
  // ('lighten': the higher of the two in each colour, so a road's red under it stays)
  for (const outer of COURSE.soft) over.push({ cover: 'rgb(0,0,128)', op: 'lighten', outer });
  for (const outer of COURSE.always) over.push({ cover: '#00f', outer });
  for (const outer of COURSE.both) over.push({ cover: 'rgb(0,0,200)', op: 'lighten', outer });
  const before = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = before.call(this, x, z, y);
    if (s === SURFACE.GRAVEL || x < -90 || x > 150 || z < -30 || z > 215 || !gravelHere(x, z)) return s;
    return this.ahvenistoEdge.at(x, z) === SURFACE.PAVED ? s : SURFACE.GRAVEL;
  };
  world.surfaceAt.map = before.map;
}
// (a wheel's own ground on it, as the car that asks came: what raises its dust, tracklitter.js)
export const gravelUnder = (world, x, z) => x > -90 && x < 150 && z > -30 && z < 215 && gravelHere(x, z) && world.ahvenistoEdge.at(x, z) !== SURFACE.PAVED;
const gravelHere = (x, z) => always(x, z) || (F.z > -EDGE && both(x, z) && Math.sqrt((x - MOUTH[0]) ** 2 + (z - MOUTH[1]) ** 2) < F.z);

// how far the things have come up that stand on the shared tarmac for a car on the rallycross alone (rxside.js): 0 none of them there, 1 up
export const RX_THERE = { up: 0 };
// the front a frame on: out while `on`, back in otherwise; `now`: at once (the car was put somewhere)
export function rallycrossFront(on, dt, now = false) {
  const to = on ? WHOLE : AWAY;
  F.z = now ? to : on ? Math.min(to, F.z + SPEED * dt) : Math.max(to, F.z - SPEED * dt);
  RX_THERE.up = now ? +on : on ? Math.min(1, RX_THERE.up + dt * 2) : Math.max(0, RX_THERE.up - dt * 2);
  if (shared) shared.visible = F.z > 40;
  if (sharedLine) sharedLine.visible = F.z > 40;
}
// how far inside the shared gravel a place is, m (outside it under 0)
export function sharedDepth(x, z) {
  let d = 1e9;
  for (const r of COURSE.both) for (let k = 0, q = r.length - 1; k < r.length; q = k++) {
    const ax = r[q][0], az = r[q][1], ex = r[k][0] - ax, ez = r[k][1] - az, f = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1))), dx = x - ax - ex * f, dz = z - az - ez * f;
    d = Math.min(d, dx * dx + dz * dz);
  }
  d = Math.sqrt(d);
  return both(x, z) ? d : -d;
}
export const onGravel = (x, z) => always(x, z) || both(x, z);

// its glowing edges (src/world/prn/rxhalo.js; src/race/ahvtracks.js says when): the gravel's own stretches, and in a piece of their own those on the
// circuit's road and the drift course's, which show while the car is on the rallycross alone
export function rallycrossHalo(scene, world, circuit) {
  const drift = COURSE.pts.slice(MEETS, COURSE.gravel[1][1] + 1);
  return createRxHalo(scene, world, { course: COURSE, circuit: { pts: circuit.pts.concat(drift), hw: circuit.hw.concat(drift.map(() => 9)) },
    name: 'ahvenisto rallycross halo', band: 0.45, fence: 0, lift: 0.03, spread: 0.1, bandA: 0.6, smooth: 1, edge: 1.5 });
}

// ---- what the cars have worn into it: a packed darker way along the line they take and the tracks of single wheels beside it, laid as the circuit's
// own wear is (src/world/tln/multiply.js, its one program): one piece on what is always gravel, one on the shared stretch, which shows with the gravel
const PACKED = [0.86, 0.84, 0.82], TRACK = [0.87, 0.85, 0.83], LOOSE = [1.1, 1.08, 1.05];
let shared = null, sharedLine = null;
// ---- its worn line and tyre marks (Martin, 26 Dec 2026: "Ahven rallycross, add ideal worn line"; tools/fin/ahvenisto-rx-line.py), drawn as every lap's line is
// (src/race/lapline.js): packed dark gravel where that always lies and rubber on the circuit's road, there for everybody as the circuit's own line is; and on the
// stretch shared with the drift loop a line of its own that shows with the gravel. `&pline=0` leaves it out, and the drawn way of before stands in its place
export const RX_LINE = !/[?&](pline|finline)=0/.test(location.search);
export function createRallycrossLine(group, world) {
  if (!RX_LINE) return null;
  let lx = NaN, lz = NaN, hard = 0, loose = 0;
  // (how much round a point is road and how much gravel, with a little of the grass beside it: four reads half a metre apart)
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; hard = 0; loose = 0;
    for (let k = 0; k < 4; k++) {
      const px = x + (k & 1 ? 0.25 : -0.25), pz = z + (k & 2 ? 0.25 : -0.25);
      if (always(px, pz)) loose += 0.25; else if (both(px, pz)) continue; else if (world.surfaceAt(px, pz) === SURFACE.PAVED) hard += 0.25; else loose += 0.08;
    }
  };
  const near = (x, z) => (always(x, z) ? 0 : (both(x - 0.25, z) ? 0.25 : 0) + (both(x + 0.25, z) ? 0.25 : 0) + (both(x, z - 0.25) ? 0.25 : 0) + (both(x, z + 0.25) ? 0.25 : 0));
  const common = { lap: COURSE, url: `${DATA}ahvrx-line.json`, y: (x, z) => world.heightAt(x, z), ready: (x, z) => world.ready(x, z), rubber: [0.66, 0.66, 0.68], tyre: [0.56, 0.56, 0.58], soilTint: [0.47, 0.42, 0.37], soilW: 1, core: 1.3, drop: Infinity };
  sharedLine = new THREE.Group(); sharedLine.name = 'ahvenisto rallycross line, shared'; sharedLine.visible = F.z > 40; group.add(sharedLine);
  const lines = [createLapLine(group, { ...common, label: 'ahvenisto rallycross line', share: (x, z) => { read(x, z); return hard; }, soil: (x, z) => { read(x, z); return loose; } }),
    createLapLine(sharedLine, { ...common, label: 'ahvenisto rallycross line, shared', share: () => 0, soil: near })];
  return { update(car) { for (const l of lines) l.update(car); }, info: () => lines.map((l) => l.info()) };
}
// (the line: the middle pulled straight like a string, 2 m clear of either border)
export function drivenLine() {
  const P = COURSE.pts, L = COURSE.L, R = COURSE.R, n = P.length, nx = new Float64Array(n), nz = new Float64Array(n), wl = new Float64Array(n), wr = new Float64Array(n), x = Float64Array.from(P, (p) => p[0]), z = Float64Array.from(P, (p) => p[1]);
  for (let i = 0; i < n; i++) { const dx = L[i][0] - P[i][0], dz = L[i][1] - P[i][1], l = Math.hypot(dx, dz) || 1; nx[i] = dx / l; nz[i] = dz / l; wl[i] = Math.max(0, l - 2); wr[i] = Math.max(0, Math.hypot(R[i][0] - P[i][0], R[i][1] - P[i][1]) - 2); }
  for (let k = 0; k < 500; k++) for (let i = 0; i < n; i++) {
    const a = (i + n - 6) % n, b = (i + 6) % n, o = Math.max(-wr[i], Math.min(wl[i], ((x[a] + x[b]) / 2 - P[i][0]) * nx[i] + ((z[a] + z[b]) / 2 - P[i][1]) * nz[i]));
    x[i] = P[i][0] + nx[i] * o; z[i] = P[i][1] + nz[i] * o;
  }
  return { n, at: (i, o) => { i = ((i % n) + n) % n; return [x[i] + nx[i] * o, z[i] + nz[i] * o]; } };
}
export function* rallycrossWear(group, world, haze) {
  const line = drivenLine();
  yield;
  let seed = 1985;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647), y = (x, z) => world.heightAt(x, z);
  const parts = COURSE.gravel.flatMap(([a, b], k) => (k ? [[a, MEETS, false], [MEETS, b, true]] : [[a, b, false]]));
  for (const over of [false, true]) {
    const marks = markMesh(y);
    for (const [a, b, sh] of parts) {
      if (sh !== over) continue;
      const lay = (s, e, o, w, F) => { const pts = []; const way = Math.sign(e - s) || 1; for (let i = s; (e - i) * way >= 0; i += 1.5 * way) pts.push(line.at(Math.round(i), typeof o === 'function' ? o(i) : o)); if ((e - s) % 1.5) pts.push(line.at(Math.round(e), typeof o === 'function' ? o(e) : o)); if (pts.length > 2) marks.ribbon(pts, w, F, 2); };
      // (each in two halves laid from its ends: a ribbon comes in over its first 3 m and would stop short at its last, a straight edge across the way out)
      const mid = Math.round((a + b) / 2), halves = (...of) => { lay(a, mid, ...of); lay(b, mid, ...of); };
      if (!RX_LINE) { halves(0, 5.4, PACKED); halves(0.3, 2.6, PACKED); }
      if (!RX_LINE) for (const o of [-1.0, 0.85]) halves((i) => o + 0.35 * Math.sin(i * 0.05 + o), 0.7, TRACK);
      yield;
      for (let s = a + rnd() * 8; s < b - 10; s += 5 + rnd() * 9) {
        const e = Math.min(b, s + 14 + rnd() * 34), o = (rnd() + rnd() - 1) * 3.4, w = rnd() * 6, k = 0.02 + rnd() * 0.05;
        for (const q of [-0.75, 0.75]) lay(s, e, (i) => o + q + 0.9 * Math.sin(w + i * k), 0.26 + rnd() * 0.16, rnd() < 0.2 ? LOOSE : TRACK);
        if (rnd() < 0.3) yield;
      }
    }
    if (!over) lastSandTracks(marks, TRACK);
    const m = marks.mesh();
    if (!m) continue;
    m.name = over ? 'ahvenisto rallycross tracks, shared' : 'ahvenisto rallycross tracks'; m.userData.within = 240;
    haze.inAside(m, false);
    if (over) { shared = m; m.visible = F.z > 40; }
    group.add(m);
    yield;
  }
}
