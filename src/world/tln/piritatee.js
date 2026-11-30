// Pirita tee as it is, from past Russalka to the turn-round before the Rummu lights: 2.36 km of Tallinn's seaside road,
// "the classic summer cruise" (Martin, 30 Nov 2026, on the list of Tallinn's car places: "very nice expert detailing ...
// Tone of the tarmac, lines, facades kerbstones everything"). Tallinn only.
//
// The map had it as one four-lane street with a solid middle line and a narrower road beside it. The real road is two
// carriageways with a lawn between them, each with two car lanes and, by its outer kerb, a bus lane kept apart by a
// buffer strip: a solid line either side, low yellow separators along its middle and a blue and white post now and
// then. The sea side carries the traffic toward the city.
//
// Measured on the Land Board's 2025 air photo at 10 cm a pixel, straightened along the road (piritateedata.js; nothing
// of the photo is pasted): both carriageways' kerbs, the outlines of the median's lawn islands with their turning
// pockets and openings, the lines' places across each carriageway (peaks of brightness along the road), the lane
// lines' dashes (1.3 m every 4 m, the photo's autocorrelation), where the bus lane's edge is a broken line (3 m and
// 3 m: where traffic crosses it), the seven crossings, the concrete pads at the eight bus stops. Street photos of
// 2024 to 2026 (Mapillary) show the separators, the posts and the twin lamps in the median.
//
//  ptVectors(vectors): before the map is painted. The two carriageways' tarmac from kerb to kerb with the lawn
//    islands cut out of it, its tone, the pads, and every line; the map's own lines there are switched off.
//  ptProps(): the crossings with their lights, the median's twin lamps (props.js TWINLAMP).
//  createPiritaTee(scene, world): the separators and posts, built a stretch at a time as the car comes near.
// The car parks beside the road and the promenade's lamps are in piritaseaside.js, which works in this road's frame.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { inRing } from './culture.js';
import { surfaceArea, SURFACE } from '../data.js';
import { TALLINN } from '../../city.js';
import { PT } from './piritateedata.js';
import { seasideSurface, seasideVectors, seasideProps, seasideCars } from './piritaseaside.js';

const P = PT.line, NP = P.length, S0 = PT.S0, S1 = PT.S1;
const SS = new Float64Array(NP);
for (let i = 1; i < NP; i++) SS[i] = SS[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
const TAN = P.map((_, i) => {
  const a = P[Math.max(0, i - 1)], b = P[Math.min(NP - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  return [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
});
// the point s metres along the road, o metres to the right (the land side): [x, z, tx, tz]
function at(s, o = 0) {
  let i = Math.min(NP - 2, Math.max(0, Math.floor(s / 5)));
  while (i > 0 && SS[i] > s) i--;
  while (i < NP - 2 && SS[i + 1] <= s) i++;
  const t = (s - SS[i]) / (SS[i + 1] - SS[i]);
  let tx = TAN[i][0] + (TAN[i + 1][0] - TAN[i][0]) * t, tz = TAN[i][1] + (TAN[i + 1][1] - TAN[i][1]) * t;
  const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
  return [P[i][0] + (P[i + 1][0] - P[i][0]) * t - tz * o, P[i][1] + (P[i + 1][1] - P[i][1]) * t + tx * o, tx, tz];
}
// ... and back: [s, o] of a map point near the road (null when it is over 80 m from the line's points)
const BOX = [Infinity, Infinity, -Infinity, -Infinity];
for (const [x, z] of P) { BOX[0] = Math.min(BOX[0], x); BOX[1] = Math.min(BOX[1], z); BOX[2] = Math.max(BOX[2], x); BOX[3] = Math.max(BOX[3], z); }
function to(x, z) {
  if (x < BOX[0] - 80 || x > BOX[2] + 80 || z < BOX[1] - 80 || z > BOX[3] + 80) return null;
  let bi = 0, bd = Infinity;
  for (let i = 0; i < NP; i += 4) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } }
  for (let i = Math.max(0, bi - 4); i <= Math.min(NP - 1, bi + 4); i++) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } }
  if (bd > 6400) return null;
  let s = SS[bi];
  for (let k = 0; k < 3; k++) { const p = at(s); s += (x - p[0]) * p[2] + (z - p[1]) * p[3]; }
  const p = at(s);
  return [s, -(x - p[0]) * p[3] + (z - p[1]) * p[2]];
}
const bearing = (tx, tz) => (Math.atan2(tx, -tz) * 180) / Math.PI;

// a kerb's place across the road at s: a line through its measured points
function across(list) {
  let k = 0;
  return (s) => {
    if (s <= list[0][0]) return list[0][1];
    if (s >= list[list.length - 1][0]) return list[list.length - 1][1];
    if (list[k][0] > s) k = 0;
    while (list[k + 1][0] < s) k++;
    const a = list[k], b = list[k + 1];
    return a[1] + ((b[1] - a[1]) * (s - a[0])) / (b[0] - a[0]);
  };
}
const SEA = across(PT.kerb.sea), LIN = across(PT.kerb.landIn), LOUT = across(PT.kerb.landOut);
const SEA_W = 13.55;                                  // the sea carriageway, kerb to kerb
const SMED = (s) => SEA(s) + SEA_W;                   // its kerb by the median
// The lines across each carriageway, in metres from its own first kerb (the sea kerb; the land carriageway's kerb by
// the median): the edge line, the buffer's two lines (the bus lane is outside them), the lane line, the other edge
const SEA_LINE = { edge: 0.62, bufA: 4.35, bufB: 5.75, lane: 8.95, med: 12.35 };
const LAND_LINE = { med: 0.55, lane: 4.1, bufA: 7.6, bufB: 8.6, edgeIn: 0.5 };   // edgeIn: in from the outer kerb
const LANE_DASH = [1.3, 2.7], BROKEN = [3, 3], POCKET = [1, 1];

// the median's lawn islands: is there lawn at (s, o)?
const ISLES = PT.isles.map((r) => ({ r, s0: Math.min(...r.map((p) => p[0])), s1: Math.max(...r.map((p) => p[0])) }));
const lawn = (s, o) => ISLES.some((q) => s >= q.s0 && s <= q.s1 && inRing(q.r, s, o));
const inAny = (list, s, by = 0) => list.some(([a, b]) => s >= a - by && s <= b + by);
// the tarmac of the two carriageways and what lies between them
const inBand = (x, z, by = 0) => { const q = to(x, z); return !!q && q[0] > S0 && q[0] < S1 && q[1] > SEA(q[0]) - by && q[1] < LOUT(q[0]) + by; };

// The ground itself, for the tyres and for the map's own paving (the baked 1 m grid still has the old road: patches of
// its tarmac showed as grey discs in the new lawn, and the new lanes over the old lawn drove as grass): tarmac across
// both carriageways and the openings between them, grass on the islands. Stamped slice by slice as a map square loads.
if (TALLINN) {
  seasideSurface(at, LOUT);
  const quad = (a, b, o0a, o1a, o0b, o1b, code) => surfaceArea([at(a, o0a), at(b, o0b), at(b, o1b), at(a, o1a)].map(([x, z]) => [x, z]), code);
  for (let a = S0; a < S1; a += 6) {
    const b = Math.min(S1, a + 6.4);
    quad(a, b, SEA(a) - 0.2, SMED(a), SEA(b) - 0.2, SMED(b), SURFACE.PAVED);
    quad(a, b, LIN(a), LOUT(a) + 0.2, LIN(b), LOUT(b) + 0.2, SURFACE.PAVED);
  }
  for (let a = S0; a < S1; a += 2) {
    // between the carriageways at this slice: runs of lawn and of tarmac, 0.5 m at a time
    const m = a + 1, o0 = SMED(m) - 0.3, o1 = LIN(m) + 0.3;
    let from = o0, green = lawn(m, o0);
    for (let o = o0 + 0.5; ; o += 0.5) {
      const end = o >= o1, g = end ? !green : lawn(m, o);
      if (g !== green) { quad(a, a + 2.2, from, end ? o1 : o, from, end ? o1 : o, green ? SURFACE.GRASS : SURFACE.PAVED); from = o; green = g; }
      if (end) break;
    }
  }
}

const TONE = { road: 'rgb(157,124,56)', bus: 'rgb(150,123,58)', pad: 'rgb(203,134,40)' };
const DRIVE = new Set(['Tänav', 'Muu tee', 'Põhimaantee', 'Kõrvalmaantee', 'Tugimaantee', 'Ramp või ühenduste']);

// ---------------------------------------------------------------------------------------------------------------------
// The map: before it is painted
export function ptVectors(vectors) {
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // the map's own lines keep off the measured stretch (its four-lane street and the road beside it lie in it)
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || !DRIVE.has(r.type) || r.nomark) continue;
    let hit = false;
    for (let k = 0; k < r.pts.length - 1 && !hit; k++) {
      const a = r.pts[k], b = r.pts[k + 1], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 10));
      for (let j = 0; j <= n && !hit; j++) hit = inBand(a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n, 0.5);
    }
    if (!hit) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inBand(x, z, 0.5) && (!keep || keep(x, z));
  }
  // tarmac from the sea kerb to the land kerb, in pieces of 30 m (each a little over the next, so no seam shows) ...
  const ring = (a, b, f0, f1, step = 5) => {
    const out = [];
    for (let s = a; s < b; s += step) out.push(at(s, f0(s)));
    out.push(at(b, f0(b)));
    for (let s = b; s > a; s -= step) out.push(at(s, f1(s)));
    out.push(at(a, f1(a)));
    return out.map(([x, z]) => [x, z]);
  };
  for (let a = S0; a < S1; a += 30) {
    const outer = ring(a, Math.min(S1, a + 30.6), SEA, LOUT);
    over.push({ cover: '#ff0', outer });
    tone.push({ outer, tone: TONE.road });
  }
  // ... the bus lanes a shade darker (newer tarmac on the photo), the bus stops' concrete pads pale
  for (let a = S0; a < S1; a += 60) {
    const b = Math.min(S1, a + 60.6);
    tone.push({ outer: ring(a, b, (s) => SEA(s) + 0.4, (s) => SEA(s) + SEA_LINE.bufA), tone: TONE.bus });
    tone.push({ outer: ring(a, b, (s) => LIN(s) + LAND_LINE.bufB, (s) => LOUT(s) - 0.4), tone: TONE.bus });
  }
  for (const [a, b] of PT.pads.sea) tone.push({ outer: ring(a, b, (s) => SEA(s) + 0.2, (s) => SEA(s) + SEA_LINE.bufA + 0.3), tone: TONE.pad });
  for (const [a, b] of PT.pads.land) tone.push({ outer: ring(a, b, (s) => LIN(s) + LAND_LINE.bufA + 0.4, (s) => LOUT(s) - 0.2), tone: TONE.pad });
  // ... and the lawn islands of the median cut out of it (their edges every 5 m along the road, which bends)
  for (const { r } of ISLES) {
    const outer = [];
    for (let k = 0; k < r.length; k++) {
      const a = r[k], b = r[(k + 1) % r.length], n = Math.max(1, Math.ceil(Math.abs(b[0] - a[0]) / 5));
      for (let j = 0; j < n; j++) { const p = at(a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n); outer.push([p[0], p[1]]); }
    }
    over.push({ cover: '#000', outer });
  }

  // the lines
  const bar = (a, b, w) => bars.push(a[0], a[1], b[0], b[1], w, 0);
  const zebra = [PT.zebras.map((z) => z[0]), PT.zebras.map((z) => z[1])];
  const clearOf = (side, s, by) => !zebra[side].some((z) => Math.abs(s - z) < by);
  // a line o(s) metres across, from S0 to S1: solid in pieces of 4 m, or [dash, gap]; keep(s) says where
  const line = (side, o, pattern, w, keep = null) => {
    const [on, gap] = pattern || [4, 0];
    for (let s = S0; s + on <= S1 + 0.01; s += on + gap) {
      const sm = s + on / 2;
      if (!clearOf(side, sm, 2.6 + on / 2) || (keep && !keep(sm))) continue;
      bar(at(s, o(s)), at(s + on, o(s + on)), w);
    }
  };
  // the sea carriageway (traffic toward the city, down the road's metres)
  line(0, (s) => SEA(s) + SEA_LINE.edge, null, 0.13);
  line(0, (s) => SEA(s) + SEA_LINE.bufA, null, 0.13, (s) => !inAny(PT.broken.sea, s));
  line(0, (s) => SEA(s) + SEA_LINE.bufB, null, 0.13, (s) => !inAny(PT.broken.sea, s));
  line(0, (s) => SEA(s) + (SEA_LINE.bufA + SEA_LINE.bufB) / 2, BROKEN, 0.25, (s) => inAny(PT.broken.sea, s));
  line(0, (s) => SEA(s) + SEA_LINE.lane, LANE_DASH, 0.13);
  // (the edge line by the median: solid along the lawn, short dashes past a turning pocket, none through an opening)
  const open = (s) => { for (let o = SMED(s) + 0.8; o < LIN(s) - 0.4; o += 0.8) if (lawn(s, o)) return false; return true; };
  line(0, (s) => SEA(s) + SEA_LINE.med, null, 0.13, (s) => lawn(s, SMED(s) + 0.7));
  line(0, (s) => SEA(s) + SEA_LINE.med, POCKET, 0.13, (s) => !lawn(s, SMED(s) + 0.7) && !open(s));
  // the land carriageway (traffic toward Pirita)
  line(1, (s) => LIN(s) + LAND_LINE.med, null, 0.13, (s) => lawn(s, LIN(s) - 0.7));
  line(1, (s) => LIN(s) + LAND_LINE.med, POCKET, 0.13, (s) => !lawn(s, LIN(s) - 0.7) && !open(s));
  line(1, (s) => LIN(s) + LAND_LINE.lane, LANE_DASH, 0.13);
  line(1, (s) => LIN(s) + LAND_LINE.bufA, null, 0.13, (s) => !inAny(PT.broken.land, s));
  line(1, (s) => LIN(s) + LAND_LINE.bufB, null, 0.13, (s) => !inAny(PT.broken.land, s));
  line(1, (s) => LIN(s) + (LAND_LINE.bufA + LAND_LINE.bufB) / 2, BROKEN, 0.25, (s) => inAny(PT.broken.land, s));
  line(1, (s) => LOUT(s) - LAND_LINE.edgeIn, null, 0.13);
  // stop lines before each crossing, across the car lanes and the bus lane
  for (const [zs, zl] of PT.zebras) {
    bar(at(zs + 3.9, SEA(zs) + 0.5), at(zs + 3.9, SEA(zs) + SEA_LINE.med), 0.4);
    bar(at(zl - 3.9, LIN(zl) + LAND_LINE.med), at(zl - 3.9, LOUT(zl) - 0.5), 0.4);
  }
  seasideVectors(vectors, at, LOUT);            // the car parks beside the road (piritaseaside.js)
}

// ---------------------------------------------------------------------------------------------------------------------
// Props: [kind, x, z, bearing, extra] (src/world/props.js)
const SIGNAL = 2, ZEBRA = 7, ROADLAMP = 43, TWINLAMP = 57;
const LAMP_GAP = 42;                 // between the median's masts, as their heads show on the air photo
let propsMade = null;
export function ptProps() {
  if (propsMade) return propsMade;
  const out = [];
  for (const [zs, zl] of PT.zebras) {
    // each carriageway's crossing, 4 m of stripes from kerb to kerb, and a light either side at its stop line
    const a = at(zs, SEA(zs) + SEA_W / 2), b = at(zl, (LIN(zl) + LOUT(zl)) / 2);
    out.push([ZEBRA, a[0], a[1], bearing(a[2], a[3]), Math.floor(SEA_W)], [ZEBRA, b[0], b[1], bearing(b[2], b[3]), Math.floor(LOUT(zl) - LIN(zl))]);
    for (const o of [SEA(zs) - 0.7, SMED(zs) + 0.7]) { const p = at(zs + 4.6, o); out.push([SIGNAL, p[0], p[1], bearing(p[2], p[3]), 0]); }
    for (const o of [LIN(zl) - 0.7, LOUT(zl) + 0.7]) { const p = at(zl - 4.6, o); out.push([SIGNAL, p[0], p[1], bearing(p[2], p[3]) + 180, 0]); }
  }
  // the twin lamps down the median, by the sea carriageway's kerb; where the lawn is wide the land carriageway has
  // its own row
  const nearZebra = (s) => PT.zebras.some((z) => Math.abs(s - z[0]) < 7 || Math.abs(s - z[1]) < 7);
  for (let s = S0 + 9; s < S1 - 4; s += LAMP_GAP) {
    const wide = LIN(s) - SMED(s) > 11;
    if (nearZebra(s)) continue;
    if (lawn(s, SMED(s) + 1.5) && lawn(s, SMED(s) + 0.6)) {
      const p = at(s, SMED(s) + 1.5);
      out.push([wide ? ROADLAMP : TWINLAMP, p[0], p[1], bearing(p[2], p[3]) + (wide ? -90 : 90), 0]);
    }
    const s2 = s + LAMP_GAP / 2;
    if (wide && s2 < S1 - 4 && lawn(s2, LIN(s2) - 1.5) && lawn(s2, LIN(s2) - 0.6)) { const p = at(s2, LIN(s2) - 1.5); out.push([ROADLAMP, p[0], p[1], bearing(p[2], p[3]) + 90, 0]); }
  }
  out.push(...seasideProps(at));                // the promenade's lamps and benches
  return (propsMade = out);
}
// the cars standing in the car parks beside the road (src/world/parked.js)
export const PT_CARS = TALLINN ? seasideCars(at) : [];

// ---------------------------------------------------------------------------------------------------------------------
// Built near the car: the buffers' yellow separators (one every 3 m) and their blue and white posts (every 24 m)
const CHUNK = 240, SEP_GAP = 3, POST_EVERY = 8;
const YELLOW = 0xd9b21f, BLUE = 0x2456a6, WHITE = 0xe9ecef;

export function createPiritaTee(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: true });
  const C = new THREE.Color();
  const chunks = [];
  for (let a = S0; a < S1; a += CHUNK) {
    const b = Math.min(S1, a + CHUNK), m = at((a + b) / 2, 8);
    chunks.push({ a, b, x: m[0], z: m[1], built: false, done: false });
  }
  let made = 0;

  function* build(ch) {
    const pos = [], col = [], idx = [];
    // a box lying along the road at (x, z): l long, w wide, from y0 to y1 over the ground
    const box = (p, l, w, y0, y1, hex) => {
      const [x, z, tx, tz] = p, g = world.heightAt(x, z), o = pos.length / 3;
      C.setHex(hex);
      for (const [dl, dw, dy] of [[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]) {
        // (the top a little smaller than the foot: a separator's rounded shoulders)
        const k = dy ? 0.8 : 1;
        pos.push(x + (tx * dl * l * k) / 2 - (tz * dw * w * k) / 2, g + (dy ? y1 : y0), z + (tz * dl * l * k) / 2 + (tx * dw * w * k) / 2);
        col.push(C.r, C.g, C.b);
      }
      idx.push(o, o + 4, o + 1, o + 1, o + 4, o + 5, o + 1, o + 5, o + 2, o + 2, o + 5, o + 6, o + 2, o + 6, o + 3, o + 3, o + 6, o + 7, o + 3, o + 7, o, o, o + 7, o + 4, o + 4, o + 7, o + 5, o + 5, o + 7, o + 6);
    };
    const rows = [
      [(s) => SEA(s) + (SEA_LINE.bufA + SEA_LINE.bufB) / 2, PT.broken.sea, 0],
      [(s) => LIN(s) + (LAND_LINE.bufA + LAND_LINE.bufB) / 2, PT.broken.land, 1],
    ];
    for (const [o, broken, side] of rows) {
      let n = Math.round((ch.a - S0) / SEP_GAP);
      for (let s = S0 + n * SEP_GAP; s < ch.b; s += SEP_GAP, n++) {
        if (s < ch.a || inAny(broken, s, 1.5) || PT.zebras.some((z) => Math.abs(s - z[side]) < 6)) continue;
        const p = at(s, o(s));
        if (n % POST_EVERY === 0) {
          box(p, 0.3, 0.2, 0, 0.06, 0x2b2c30);
          box(p, 0.09, 0.09, 0.06, 0.8, BLUE);
          for (const y of [0.42, 0.62]) box(p, 0.1, 0.1, y, y + 0.09, WHITE);
        } else box(p, 0.95, 0.17, 0, 0.065, YELLOW);
        if (n % 24 === 0 && jobs.late()) yield;
      }
    }
    yield;
    if (idx.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx);
      const flat = g.toNonIndexed();
      g.dispose();
      flat.computeVertexNormals(); flat.computeBoundingSphere();
      const mesh = new THREE.Mesh(flat, mat);
      mesh.matrixAutoUpdate = false; mesh.castShadow = false; mesh.receiveShadow = shadows;
      group.add(mesh);
      made += idx.length / 30;
    }
    ch.done = true;
  }

  return {
    info: () => ({ chunks: chunks.length, built: chunks.filter((c) => c.done).length, parts: made, zebras: PT.zebras.length, isles: ISLES.length }),
    at, to,
    update(car) {
      if (!car) return;
      for (const ch of chunks) {
        if (ch.built || Math.hypot(car.x - ch.x, car.z - ch.z) > 420) continue;
        if (![at(ch.a, 0), at((ch.a + ch.b) / 2, 20), at(ch.b, 0)].every((q) => world.ready(q[0], q[1]))) continue;
        ch.built = true;
        jobs.add(function* () { yield* build(ch); }, 'pirita tee separators');
      }
    },
  };
}
