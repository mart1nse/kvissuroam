// Beside Pirita tee (piritatee.js, whose road frame this uses: s metres along the road, o metres across it, the land
// side positive): the three car parks and the seaside promenade's lamps and benches. Martin, 30 Nov 2026, on the list
// of Tallinn's car places: "very nice expert detailing ... Tone of the tarmac, lines, facades kerbstones everything".
//
//  - The Russalka car park on the sea side (s 86 to 247): parallel bays along the footway, a row square to the road
//    in its west half and one at 45 degrees in its east half, a lane out to the road at either end.
//  - The car park below the song festival grounds' sea gate (s 1328 to 1440, land side): one row of 37 bays behind
//    a strip of lawn, a broken line along the lane, a crossing at either end.
//  - The car park before the Maarjamäe memorial (s 1850 to 2012, land side): bays along the kerb on the road's side,
//    bays at 45 degrees on the other, the coaches' bays at its west end.
//  - The promenade by the sea wall (s 545 to 1955): a lamp every 19 m in the lawn by its land edge, a bench at every
//    third.
//
// Measured on the Land Board's 2025 air photo at 10 cm a pixel, straightened along the road (nothing of the photo is
// pasted): the lots' kerbs, the bay lines (peaks of brightness along each row), the promenade's edge every 20 m.
// Not measured: the lamps' own places (their spacing is read between a few of them), the benches (a guess), which
// bays have cars. The blue bays and the zigzags are not painted.
import { surfaceArea, SURFACE } from '../data.js';
import { inRing } from './culture.js';

const RUSS = [[100.5, -22.8], [228, -22.8], [236.5, -17.5], [243, -10.5], [247, -6.6], [247.6, -4.5], [231, -4.5], [231.5, -6.6], [229, -9.9], [148.5, -9.9], [148.5, -10.3], [105, -10.3], [97.5, -6.6], [97, -4.5], [85.6, -4.5], [86, -6.6], [97, -20.5]];
// (its two mouths reach 2 m into the road's own tarmac, so that no kerb is drawn across them)
const GATE = [[1328.5, 32.6], [1440, 32.6], [1440, 49.3], [1328.5, 49.3]];
// (the two mouths of the third reach the road's own kerb: `lout` there)
const memorial = (lout) => [[1850.6, lout(1850.6) - 0.1], [1867.2, lout(1867.2) - 0.1], [1868.5, 24.7], [2001.2, 24.7], [2002.2, lout(2002.2) - 0.1], [2011.5, lout(2011.5) - 0.1], [2003.4, 37.6], [1882, 37.6]];
const TONE = { russ: 'rgb(196,133,44)', gate: 'rgb(176,131,50)', memorial: 'rgb(168,130,52)' };

// the promenade's land edge: [s, o]
const EDGE = [[540, -23.6], [560, -23.2], [580, -22.8], [600, -22.2], [620, -21.5], [640, -20.3], [660, -19.2], [680, -18.9], [700, -18.8], [720, -18.6], [740, -18.6], [760, -18.4], [820, -17.8],
  [840, -17.4], [860, -17.2], [880, -16.9], [900, -16.6], [920, -16.3], [940, -16.1], [960, -15.6], [980, -14.8], [1000, -16.8], [1020, -18.4], [1040, -19.3], [1060, -19.8], [1080, -20.1], [1100, -20.5],
  [1120, -22.0], [1140, -23.4], [1160, -24.7], [1180, -25.3], [1200, -25.3], [1220, -24.7], [1240, -23.7], [1260, -23.5], [1280, -22.7], [1300, -22.5], [1320, -21.9], [1340, -21.7], [1360, -21.5],
  [1380, -21.3], [1400, -21.0], [1420, -20.6], [1440, -20.5], [1460, -20.3], [1480, -20.2], [1500, -20.0], [1520, -19.6], [1540, -19.3], [1560, -19.3], [1580, -19.3], [1600, -19.5], [1620, -19.7],
  [1640, -20.0], [1660, -20.2], [1680, -20.5], [1700, -20.7], [1780, -21.4], [1800, -21.7], [1820, -21.8], [1840, -22.1], [1860, -22.5], [1880, -23.7], [1900, -25.1], [1920, -27.0], [1940, -28.9], [1960, -30.2]];
const edge = (s) => {
  let k = 0;
  while (k < EDGE.length - 2 && EDGE[k + 1][0] < s) k++;
  const a = EDGE[k], b = EDGE[k + 1];
  return a[1] + ((b[1] - a[1]) * (s - a[0])) / (b[0] - a[0]);
};
const LAMP_GAP = 19, BLOCK = [1712, 1778];             // (the concrete block on the shore there: no lamps before it)

// ---------------------------------------------------------------------------------------------------------------------
// the bay lines, each [s0, o0, s1, o1]
function lines() {
  const out = [];
  // Russalka: the marks of the bays along the footway, the row square to the road, the row at 45 degrees
  for (let k = 0; k <= 20; k++) out.push([102.7 + 5.86 * k, -22.7, 102.7 + 5.86 * k, -20.7]);
  for (let k = 0; k <= 15; k++) out.push([108.5 + 2.5 * k, -15.3, 108.5 + 2.5 * k, -10.45]);
  for (let k = 0; k <= 19; k++) out.push([152.0 + 3.75 * k, -13.6, 148.4 + 3.75 * k, -10.0]);
  // the sea gate's: 37 bays of 2.74 m
  for (let k = 0; k <= 37; k++) out.push([1332.9 + 2.743 * k, 32.75, 1332.9 + 2.743 * k, 37.6]);
  // the memorial's: the coaches' bays, the bays along the kerb, the 45 degree row
  for (const s of [1882.9, 1896.8, 1910.3]) out.push([s, 24.8, s, 26.9], [s, 35.5, s, 37.5]);
  for (let k = 0; k <= 12; k++) out.push([1923.1 + 6.31 * k, 24.8, 1923.1 + 6.31 * k, 26.9]);
  for (let k = 0; k <= 16; k++) out.push([1938.0 + 3.856 * k, 32.5, 1943.0 + 3.856 * k, 37.5]);
  return out;
}

// what the map's ground must know before a map square loads: the lots are tarmac, the lawn by Russalka's west row is not
export function seasideSurface(at, lout) {
  const ring = (r) => r.map(([s, o]) => { const p = at(s, o); return [p[0], p[1]]; });
  for (const r of [RUSS, GATE, memorial(lout)]) surfaceArea(ring(r), SURFACE.PAVED);
}

export function seasideVectors(vectors, at, lout) {
  const over = (vectors.overPaint ||= []), tone = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  // a lot's outline in map metres, a point every 6 m along its long sides (the road bends)
  const ring = (r) => {
    const out = [];
    for (let k = 0; k < r.length; k++) {
      const a = r[k], b = r[(k + 1) % r.length], n = Math.max(1, Math.ceil(Math.abs(b[0] - a[0]) / 6));
      for (let j = 0; j < n; j++) { const p = at(a[0] + ((b[0] - a[0]) * j) / n, a[1] + ((b[1] - a[1]) * j) / n); out.push([p[0], p[1]]); }
    }
    return out;
  };
  const lots = [];
  for (const [r, t] of [[RUSS, TONE.russ], [GATE, TONE.gate], [memorial(lout), TONE.memorial]]) {
    const outer = ring(r);
    over.push({ cover: '#ff0', outer });
    tone.push({ outer, tone: t });
    lots.push(outer);
  }
  // the map's lanes through the lots: no lines of their own there
  const box = lots.map((r) => [Math.min(...r.map((p) => p[0])), Math.min(...r.map((p) => p[1])), Math.max(...r.map((p) => p[0])), Math.max(...r.map((p) => p[1]))]);
  const inLot = (x, z) => lots.some((r, k) => x > box[k][0] && x < box[k][2] && z > box[k][1] && z < box[k][3] && inRing(r, x, z));
  for (const r of vectors.roads) {
    if (!r.pts || r.pts.length < 2 || r.nomark || !r.pts.some((p) => inLot(p[0], p[1]))) continue;
    const keep = r.markKeep;
    r.markKeep = (x, z) => !inLot(x, z) && (!keep || keep(x, z));
  }
  const bar = (s0, o0, s1, o1, w = 0.12) => { const a = at(s0, o0), b = at(s1, o1); bars.push(a[0], a[1], b[0], b[1], w, 0); };
  for (const [s0, o0, s1, o1] of lines()) bar(s0, o0, s1, o1);
  // the broken line along the sea gate lot's lane, and the crossing at either end of it
  for (let s = 1331; s < 1436; s += 3) bar(s, 38.7, s + 1.5, 38.7);
  for (const [a, b] of [[1323.4, 1328.2], [1439.2, 1443.8]]) for (let o = 39.1; o < 44.6; o += 1) bar(a, o, b, o, 0.5);
}

// Props: [kind, x, z, bearing, extra] (src/world/props.js)
const BENCH = 3, PARK = 41;
export function seasideProps(at) {
  const out = [], bearing = (tx, tz) => (Math.atan2(tx, -tz) * 180) / Math.PI;
  let n = 0;
  for (let s = 545; s < 1956; s += LAMP_GAP, n++) {
    if (s > BLOCK[0] && s < BLOCK[1]) continue;
    // (the lamp's arm reaches out over the promenade, toward the sea; a bench faces the sea from the same line)
    const p = at(s, edge(s) + 0.9), sea = bearing(p[3], -p[2]);
    out.push([PARK, p[0], p[1], sea, 0]);
    if (n % 3 === 1) { const q = at(s + LAMP_GAP / 2, edge(s + LAMP_GAP / 2) + 0.7); out.push([BENCH, q[0], q[1], sea, 0]); }
  }
  // the three benches of the coach stops along the sea gate lot's far kerb
  for (const s of [1361, 1390, 1413]) { const p = at(s, 48.6); out.push([BENCH, p[0], p[1], bearing(p[3], -p[2]), 0]); }
  return out;
}

// Parked cars (src/world/parked.js): [x, z, yaw, id, paint]; forward is (sin yaw, -cos yaw)
export function seasideCars(at) {
  const out = [], IDS = ['passat', 'rav4', 'mazda6', 'modely', 'accord', 'bz4x', 'model3', 'mercglc', 'f31', 'merce'], PAINTS = ['black', 'white', 'grey', 'silver', 'black', 'blue', 'white', 'grey', 'bmwred'];
  let seed = 4417, made = 0;
  const rnd = () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
  // a car at (s, o) heading (ds, do) in the road's frame
  const car = (s, o, ds, d) => {
    const p = at(s, o), l = Math.hypot(ds, d) || 1, dx = (p[2] * ds - p[3] * d) / l, dz = (p[3] * ds + p[2] * d) / l;
    out.push([p[0], p[1], Math.atan2(dx, -dz) + (rnd() - 0.5) * 0.05, IDS[Math.floor(rnd() * IDS.length)], PAINTS[made++ % PAINTS.length]]);
  };
  // each row: how many bays, the share that is taken, and the car of bay j
  const row = (n, share, most, put) => { let got = 0; for (let j = 0; j < n && got < most; j++) if (rnd() < share) { put(j); got++; } };
  row(20, 0.22, 4, (j) => car(102.7 + 5.86 * (j + 0.5), -21.75, rnd() < 0.5 ? 1 : -1, 0));                 // Russalka: along the footway,
  row(15, 0.45, 6, (j) => car(108.5 + 2.5 * (j + 0.5), -12.75, 0, rnd() < 0.75 ? 1 : -1));                  // square to the road,
  row(19, 0.4, 7, (j) => car(150.2 + 3.75 * (j + 0.5), -11.7, -1, 1));                                     // at 45 degrees
  row(37, 0.24, 8, (j) => car(1332.9 + 2.743 * (j + 0.5), 35.2, 0, rnd() < 0.8 ? -1 : 1));                 // the sea gate's row
  row(12, 0.2, 2, (j) => car(1923.1 + 6.31 * (j + 0.5), 25.85, 1, 0));                                     // the memorial's: along the kerb,
  row(16, 0.25, 4, (j) => car(1940.5 + 3.856 * (j + 0.5), 35.0, 1, 1));                                    // at 45 degrees
  return out;
}
