// A judged run of Biķernieki's drift course in Riga (Martin, 1 Jan 2027: "review the dirft masters 2026 layout and check would it be possible to add also
// drift track here ... with always the drift scorin starting rom the score line ... simialr scoring as in ahveninsto"). The course is that event's of July 2026 as
// its briefing and his recordings have it (tools/riga/bikernieki/drift/course.py): from the score line before the circuit's last right hander down the
// straight the other way from the rallycross, and round the loop between the stands to a finish on the start straight. 476 m, six zones, three changes of side.
//
// The points, the combo, what is at stake and the judges' 100 are Ahvenisto's own rules (src/race/driftrun.js; what each means stands at the head of
// ahvdriftrun.js). What differs is the course's:
//  - LINE 60 is ten for each of the six zones; the flow's six are two for each change of side;
//  - an outside zone also pays for how near its border, kerb or wall the rear wheel runs (`rim`: CLOSE points at most times the combo, all of them some 0.3 m
//    from it). Ahvenisto's best runs fill every zone to the last, all of them alike, and the event's judges ask for just this here: "rear bumper barely
//    touching the wall". A brush of the loop's wall costs nothing there either.
import DRIFT from '../world/riga/bikernieki-drift.json';
import LAP from './bikernieki.json';
import { driftCourse } from './driftrun.js';
import { RUN_TOP, RUN_LEAST } from './driftruns.js';

export const RUN_V = 7;                                   // the rules' number: the server counts its kept runs again when it changes

// On along the circuit where the loop leaves it is no run any more: so many metres of it driven, OFF m from the course's middle
const OFF = 10, SURE = 10, WIDE = 3;
export function road() {
  const P = LAP.pts, n = P.length, a = Math.floor(n * 0.94), b = n - 2;
  let far = 0;
  return {
    reset() { far = 0; },
    step(x, z, dx, dz, d) {
      if (!(d > OFF)) { far = 0; return false; }
      let best = Infinity, i = a;
      for (let k = a; k <= b; k++) { const p = P[k], ex = x - p[0], ez = z - p[1], q = ex * ex + ez * ez; if (q < best) { best = q; i = k; } }
      if (Math.sqrt(best) < LAP.hw[i] + WIDE && dx * (P[i + 1][0] - P[i - 1][0]) + dz * (P[i + 1][1] - P[i - 1][1]) > 0) far += Math.sqrt(dx * dx + dz * dz);
      return far > SURE;
    },
  };
}
// (the way the slide goes in each: +1 a right hander's)
const WAY = { 1: 1, 2: -1, 3: -1, 4: -1, 5: 1, 6: -1 };
export const COURSE = driftCourse({
  mid: DRIFT.mid, edge: DRIFT.edge, marks: DRIFT.marks, back: 15, road, worth: [10, 10],
  zones: ({ zone, square }) => DRIFT.zones.map(([n, at]) => (Array.isArray(at[0]) ? zone(n, true, WAY[n], at, true) : square([at[0], at[1], at[2], n], WAY[n]))),
  legs: (Z, [, b, top]) => [[b, Z[0].s1 + 1, 1], [Z[1].s0 - 1, Z[3].s1 + 1, -1], [Z[4].s0 - 1, Z[4].s1 + 1, 1], [Z[5].s0 - 1, top, -1]],
});
export const { ZONES, LEGS, GATE, FINISH, onCourse, wayAt, driftJudge, runOf, runTrail } = COURSE;
export const FORK = DRIFT.fork;                           // m along it: where the loop leaves the circuit
// what the board's server goes by (worker/driftruns.js); round: m, the corners of its zones' lights (driftzonelights.js)
export const RULES = { ...COURSE, RUN_V, RUN_TOP, RUN_LEAST, track: 'driftrun', round: 0.35, lines: [DRIFT.line, DRIFT.finish] };      // (lines: the two bars of light across the road, where the scoring begins and ends)
