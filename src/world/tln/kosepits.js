// The pit straight of the Pirita-Kose circuit ("Boksid" on the map: Rummu tee and Kose tee where Kose tee turns off to
// the south-west, 300 m before Kose kurv), 1 Dec 2026, Martin's Tallinn car places: "very nice expert detailing ... Tone
// of the tarmac, lines, facades kerbstones everything".
//
// What is there today is tarmac and paint only, no building: for 115 m the road is three lanes wide, and an 8 m strip of
// tarmac lies along its south edge from Kose tee's mouth, the old pit strip. The tarmac's edges are the city's base map
// (the map's ground has them already, and its 1 m surface cells), the lines are measured on the Maa-amet 10 cm air photo
// straightened along the road (s along it to the east from A, t across it to the south; the map's road runs at t 3.9)
// and on street photos of October 2023 and 2025:
//   t -1.8..-1.0  the tarmac's north edge (the map's road ends at -0.4)
//   t -0.3        the north edge line, 3 m dashes and 3 m gaps
//   t  2.7        the line between the westbound lane and the pocket for turning left into Kose tee: 1 m dashes and
//                 3 m gaps from s 45 to 112; solid from there to the pocket's end, a round line from s 3 at t 2.7
//                 to s 13 at t 4.9
//   t  5.2        a double solid line from the pocket's end to s 107, drawn in to the road's own middle line by s 120
//   t  8.3        the eastbound lane's south edge line, 3 and 3
//   t  9.45       a second dashed line beside it: the pit strip's
//   t 15.4..17.2  the pit strip's outer edge, run in to the road between s 110 and 135
// Guessed: the solid part of the pocket's line (under tree shadows on the photo), the dashes' phase, how far the lines
// run under the shadows at both ends, and that the strip has no more lines further out (all shadow on the photo).
// The strip gets the lap road's tone (the photo's tree shadows lay on it in blotches), sand and needles lie along both
// outer edges as elsewhere in these woods, and the trees the survey put on the tarmac are gone.
// The lap's own lines, sand strips and spectators' tape give way along the stretch (pirita.js asks pitsAt and pitsOn).
import LAP from '../../race/pirita.json';

const A = [-347.0, 355.5], D = [0.9793, 0.2032], N = [-D[1], D[0]];
const P = (s, t) => [A[0] + s * D[0] + t * N[0], A[1] + s * D[1] + t * N[1]];
const st = (x, z) => [(x - A[0]) * D[0] + (z - A[1]) * D[1], (x - A[0]) * N[0] + (z - A[1]) * N[1]];
const ease = (a, b, s) => { const k = Math.min(1, Math.max(0, (s - a) / (b - a))); return k * k * (3 - 2 * k); };

const S0 = -10, S1 = 140;                // the stretch along which the lap's own paint gives way
const MID = 3.91, ROAD = [-0.39, 8.21];  // the map's road: its middle and its edges
const LAP_EDGE = 3.1;                    // the lap's edge lines, out from the middle (pirita.js ZONES)
// how much of the widening is there at s: 0 outside the stretch, 1 along the pocket
const wide = (s) => ease(S0 + 2, 10, s) * (1 - ease(104, 128, s));
const northTar = (s) => -1.8 + 0.75 * ease(40, 90, s);
const northLine = (s) => MID - LAP_EDGE - 1.1 * wide(s);
const southLine = (s) => MID + LAP_EDGE + 1.3 * ease(S0 + 2, 10, s) * (1 - ease(112, 136, s));
// the pit strip's outer edge, from the base map's ground: [s, t]
const EDGE = [[22, 19.5], [26, 18.6], [35, 15.7], [50, 15.4], [70, 16.3], [90, 17.2], [110, 16.0], [120, 14.0], [128, 11.5], [135, 9.3], [142, 9.0]];
const stripEdge = (s) => {
  if (s <= EDGE[0][0]) return s < 2 ? 9.8 : 30;                                      // (Kose tee's mouth: tarmac on to the south)
  for (let k = 1; k < EDGE.length; k++) if (s <= EDGE[k][0]) { const a = EDGE[k - 1], b = EDGE[k]; return a[1] + ((b[1] - a[1]) * (s - a[0])) / (b[0] - a[0]); }
  return 9.0;
};
// the strip, a third of a metre inside its edges (for its tone)
const STRIP = (() => {
  const a = [], b = [];
  for (let s = 22; s <= 140.01; s += 2) { a.push(P(s, ROAD[1] - 0.3)); b.push(P(s, Math.max(ROAD[1], stripEdge(s) - 0.3))); }
  return [...a, ...b.reverse()];
})();

// is the point on the stretch's tarmac (the road with what is added either side), out to `margin` beyond it
export function pitsOn(x, z, margin = 0) {
  const [s, t] = st(x, z);
  return s > S0 && s < S1 && t > northTar(s) - margin && t < stripEdge(s) + margin;
}
// the lap's points along the stretch: its own lines and sand strips are left out there
const I = (() => {
  let i0 = -1, i1 = -1;
  LAP.pts.forEach((p, i) => { const [s, t] = st(p[0], p[1]); if (Math.abs(t - MID) < 3 && s > S0 && s < S1) { if (i0 < 0) i0 = i; i1 = i; } });
  return [i0, i1];
})();
export const pitsAt = (i) => i >= I[0] && i <= I[1];
export const PITS_SPAN = I;

// the ground's paint (src/world/roadtex.js)
export function pitsVectors(vectors, tone = 'rgb(177,123,60)') {
  const over = (vectors.overPaint ||= []), tones = (vectors.toneOver ||= []), bars = (vectors.extraBars ||= []);
  tones.push({ outer: STRIP.map(([x, z]) => [x, z]), tone });
  const bar = (s0, t0, s1, t1, w = 0.13) => { const a = P(s0, t0), b = P(s1, t1); bars.push(a[0], a[1], b[0], b[1], w, 0); };
  // a line along the stretch at t(s): dashes of `on` with gaps of `gap` (solid with no gap, in 2 m pieces)
  const line = (t, s0, s1, on, gap = 0) => { for (let s = s0; s + on <= s1 + 0.01; s += on + gap) bar(s, t(s), s + on, t(s + on)); };
  // the two outer edge lines, out from the lap's own at both ends
  line(northLine, S0, S1, 3, 3);
  line(southLine, 27, S1, 3, 3);
  line(southLine, S0, 2, 3, 3);                                    // (Kose tee's mouth lies between)
  // the pit strip's own line beside the edge line
  line(() => 9.45, 30, 122, 3, 3);
  // the turning pocket: its dashed side, the solid part towards the junction, its rounded end
  line(() => 2.7, 45, 112, 1, 3);
  line(() => 2.7, 13, 45, 2);
  for (let k = 0; k < 6; k++) { const q = (a) => [3 + 9.75 * Math.sin(a), 4.9 - 2.2 * Math.cos(a)], a = q((k * Math.PI) / 12), b = q(((k + 1) * Math.PI) / 12); bar(a[0], a[1], b[0], b[1]); }
  // the double line, and the single one it becomes, in to the road's middle
  for (const o of [-0.11, 0.11]) line(() => 5.2 + o, 13, 107, 2);
  line((s) => 5.2 + (MID - 5.2) * ease(107, 120, s), 107, 121, 2);
  // the road's own middle line at both ends, as on the rest of the lap (3 m dashes, 1 m gaps)
  line(() => MID, S0, 2, 3, 1);
  line(() => MID, 121, S1, 3, 1);
  // sand and needles along the two outer edges
  for (const [edge, side, s0, s1, seed] of [[northTar, -1, S0, S1, 1.7], [stripEdge, 1, 30, S1, 4.1]]) {
    let run = [];
    const flush = () => { if (run.length > 2) over.push({ cover: 'rgb(0,0,255)', outer: [...run.map((p) => p[0]), ...run.slice().reverse().map((p) => p[1])] }); run = []; };
    for (let s = s0; s <= s1; s += 2.5) {
      const w = 0.25 + 1.0 * Math.max(0, 0.5 + 0.35 * Math.sin(s * 0.13 + seed) + 0.25 * Math.sin(s * 0.37 + seed * 2));
      run.push([P(s, edge(s) + side * 0.05), P(s, edge(s) + side * (0.05 + w))]);
      if (run.length >= 16) { const last = run[run.length - 1]; flush(); run.push(last); }
    }
    flush();
  }
}

// the map's trees on the tarmac go (the tree survey put some on the pit strip, under the crowns that hang over it)
export function pitsWorld(world) {
  world.addClearing({ test: (x, z) => pitsOn(x, z, 0.4) });
}
