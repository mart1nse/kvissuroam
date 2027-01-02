// Biķernieki's rallycross track (Martin, 27 Dec 2026: "build also the bikernieki rx track. joker not needed"): 1,313 m inside the circuit, over its start
// straight the other way. Its course is src/race/bikrx.json (tools/riga/bikernieki/rx/course.py), what stands by it bikrx-plan.json, set down with the
// circuit's own (biksides.js). Here is its ground: tarmac, and the pale part ("still some kind of gravel. something very flat and firm it seems"): crushed
// stone and cement laid by an asphalt paver, made to raise dust and to hold less than tarmac (tools/riga/bikernieki/README.md has the sources).
import { jobs } from '../../jobs.js';
import { flatPaint } from '../tln/culture.js';
import { inRing, RXT } from './biktrack.js';
import { exactEdge } from './bikedge.js';
import { kerbRuns } from './bikkerbs.js';
import { bedAt, BED_HOLD } from '../../race/bikrxgrip.js';
import PLAN from './bikrx-plan.json';
import CORNER from './bikdrift-plan.json';

const TARMAC = 'rgb(140,122,68)', PALE = 'rgb(240,130,0)';      // (over 0.9 the ground's program draws the firm bed: gHard in src/world/terrain.js)
const { LEN, half, at, find, inBox } = RXT;

// a ring of the road from m0 to m1, q0 to q1 as shares of its half width
function strip(m0, m1, q0 = -1, q1 = 1, more = 0.3) {
  const a = [], b = [], n = Math.max(1, Math.ceil((m1 - m0) / 2));
  for (let k = 0; k <= n; k++) { const m = m0 + ((m1 - m0) * k) / n, w = half(m) + more; a.push(at(m, w * q0).slice(0, 2)); b.push(at(m, w * q1).slice(0, 2)); }
  return [...a, ...b.reverse()];
}
// what is painted into the map's squares, before the circuit's own (src/world/riga/bikernieki.js: bikWorld)
export function rxGround(v) {
  // (pieces of 60 m: each square's painter leaves out what is not in it)
  for (let m = 0; m < LEN; m += 60) {
    const outer = strip(m, Math.min(LEN, m + 60.2));
    v.areas.push({ t: 1, outer, holes: [] }); v.overPaint.push({ outer, cover: '#f00' }); v.toneOver.push({ outer, tone: TARMAC });
  }
}
export function rxWorld(world, joined) {
  const v = world.vectors;
  // the pale stretches, straight seams to the tarmac
  for (const [m0, m1] of PLAN.pale) {
    for (let m = m0; m < m1; m += 60) {
      const e = Math.min(m1, m + (m1 - m < 80 ? 80 : 60));
      // (each a metre into the next, or their soft edges leave a line of tarmac across the bed)
      const to = Math.min(m1, e + 1);
      v.overPaint.push({ outer: strip(m, to), cover: '#00f' }); v.toneOver.push({ outer: strip(m, to, -1, 1, 1.6), tone: PALE });
      if (e === m1) break;
    }
  }
  const was = v.markSkip;
  v.markSkip = (x, z, level) => (inBox(x, z) && find(x, z).out < 0.7) || (was ? was(x, z, level) : false);
  v.markSkip.baked = true;
  world.addClearing({ bushes: true, test: (x, z) => inBox(x, z) && find(x, z).out < 1.6 });
  exactEdge(world, RXT, kerbRuns(RXT), joined);
  world.gravelAt = bedAt(RXT, PLAN.pale);
  world.gravelOverPaved = true;
  world.firmBed = true;                                                // (a tyre rubs off on it, it does not dig: src/skidmarks.js)
  world.gravelHold = BED_HOLD;                                        // (0.88 of tarmac's grip there)
  world.dustAt = world.gravelAt;                                      // (src/smoke.js, src/world/rpl/splash.js)
}
export const onPale = (x, z) => { const f = find(x, z); return f.i >= 0 && f.out < 0.1 && PLAN.pale.some(([a, b]) => f.m >= a && f.m < b); };
export const onDust = (x, z) => PLAN.areas.dust.some((r) => inRing(r, x, z));

// its painted lines: both borders where they show, the start's boxes and lines (rx/survey.py); and those of the corner it shares with the drift course and the
// circuit (../drift/plan.py), where neither track has lines of its own
const WHITE = 0xdcdad4, WORN = 0xbdbab5;
const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);
export function* rxLines(group, h, { phone = false } = {}) {
  const paint = flatPaint(h, 0.014), rnd = rndOf(2016);
  for (const [look, wide, flat] of [...PLAN.lines, ...CORNER.lines]) {
    for (let i = 2; i < flat.length; i += 2) {
      const ax = flat[i - 2], az = flat[i - 1], dx = flat[i] - ax, dz = flat[i + 1] - az, long = Math.sqrt(dx * dx + dz * dz), n = Math.max(1, Math.round(long / 1.5));
      if (long < 1e-3) continue;
      const nx = (-dz / long) * wide / 2, nz = (dx / long) * wide / 2;
      for (let k = 0; k < n; k++) {
        if (rnd() < 0.06) continue;                                    // (worn away here and there)
        const a = k / n, b = (k + 1) / n, x0 = ax + dx * a, z0 = az + dz * a, x1 = ax + dx * b, z1 = az + dz * b;
        paint.quad([x0 - nx, z0 - nz], [x1 - nx, z1 - nz], [x1 + nx, z1 + nz], [x0 + nx, z0 + nz], look === 'worn' || rnd() < 0.2 ? WORN : WHITE, 1);
      }
    }
    if (jobs.late()) yield;
  }
  const m = paint.mesh();
  m.name = 'bikernieki rallycross lines'; m.userData.within = phone ? 120 : 260;
  for (const o of [m, m.userData.thin]) if (o) o.userData.ahead = true;
  group.add(m);
}
