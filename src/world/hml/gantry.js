// The black gantry over Ahvenisto's start and finish line with LINNARING on its beam (Martin, 26 Dec 2026, a blue line drawn over a picture of the
// straight: "remove drift gantry and ad our good old black gantry over the whole track. with LINNARING text"): the one of Audru and Rapla
// (src/race/arch.js, the sign src/world/prn/audruads.js), here from the far side of the rail beyond the rallycross's way off the line to behind the pit
// wall, so that all three tracks go under it. The pink posts of light and START · FINISH that stood there are left out in src/race/decor.js; the
// chequered band on the road stays.
// Over LINNARING stands the circuit's own logo (the same evening: "perhaps incorporate the ahvenisto logo here too. above linnaring? feel free to
// incfease the height of the part the text is on in order to no make it smaller"): LINNARING is as big as it was. The two stand close, one centred over
// the other, and the sun beside them, half way up the pair (an hour on: "make the ahvenisto logo a touch smaller, bring it closer to LINNARING logo and
// center ahvenisto text with LINNARING text. Reduce the gantry text pat height. Move the logo on the left higher so it is centered between the two texts
// and marker the logo bigger"; then "Move texts more to the left. In the logo, remove the blue background. make ahvenisto text smaller a bit"; then
// "Move everything more to the left").
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, linnaringGantryPicture, gantryLift, drawLinnaringBanner, drawSunMark } from '../prn/audruads.js';
import { drawAhvenisto, TALL } from './ahvenistologo.js';

// the towers' inner faces, metres to the left and the right of the road's middle at the line: the rail's back is at 10.8, the pit wall's at 7.05.
// Each tower is 1.45 m wide; the beam's foot CLEAR m over the road (decor.js has the same)
const LEFT = 11.35, RIGHT = 7.5, CLEAR = 4.6;
// the sign in LINNARING's own units (77 to a metre). LONG, HIGH: the black. WORDS: how wide LINNARING is, its capitals' middle MID down and CAP high;
// LOGO: how wide Ahvenisto's is, its foot (the A's tail) GAP over the capitals. SUN: the sun's width, SIDE left of the words, FROM the black's left end; EDGE: the black over and under
const LONG = 1440, WORDS = 800, CAP = 88, LOGO = 610, GAP = 16, SUN = 136, SIDE = 26, FROM = 100, EDGE = 24;
const LOGO_H = LOGO / 1000 * TALL, HIGH = Math.round(EDGE + LOGO_H + GAP + CAP + EDGE), MID = HIGH - EDGE - CAP / 2;
function sign(g) {
  const x = FROM, mid = x + SUN + SIDE + WORDS / 2, k = SUN / 20;
  // (of the mark's 32 units the sun has 6 to 26 across and 7 to 25 down)
  drawSunMark(g, x - 6 * k, HIGH / 2 - 16 * k, 32 * k, { tile: null });
  // (its slanted letters stand 9 to the right of where they are set)
  g.save(); g.translate(mid - 9 - LONG / 2, MID - 100); drawLinnaringBanner(g, LONG, 200, 'kw'); g.restore();
  drawAhvenisto(g, mid - LOGO / 2, EDGE, LOGO);
}

export const ahvenistoSign = () => linnaringGantryPicture(LONG, HIGH, sign);

// (P: the lap's points, the first one on the line)
export function* buildGantry(group, world, P) {
  while (!audruAdsReady()) yield 'wait';
  const [x, z] = P[0], l = Math.hypot(P[1][0] - x, P[1][1] - z), tx = (P[1][0] - x) / l, tz = (P[1][1] - z) / l, half = (LEFT + RIGHT) / 2, mid = (RIGHT - LEFT) / 2;
  yield 'frame';
  const pic = ahvenistoSign();
  const arch = buildArch({ group, world, x: x - tz * mid, z: z + tx * mid, tx, tz, half, clear: CLEAR, neon: true, lines: false, lift: gantryLift(half, pic) });
  linnaringGantry(arch, arch.depth, { pic });
  arch.group.name = 'ahvenisto gantry';
  yield;
}
