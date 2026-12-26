// The black gantry over Ahvenisto's start and finish line with LINNARING on its beam (Martin, 26 Dec 2026, a blue line drawn over a picture of the
// straight: "remove drift gantry and ad our good old black gantry over the whole track. with LINNARING text"): the one of Audru and Rapla
// (src/race/arch.js, the sign src/world/prn/audruads.js), here from the far side of the rail beyond the rallycross's way off the line to behind the pit
// wall, so that all three tracks go under it. The pink posts of light and START · FINISH that stood there are left out in src/race/decor.js; the
// chequered band on the road stays.
// Over LINNARING stands the circuit's own logo (the same evening: "perhaps incorporate the ahvenisto logo here too. above linnaring? feel free to
// incfease the height of the part the text is on in order to no make it smaller"): LINNARING is as big as it was, the black part higher by the logo.
import { buildArch } from '../../race/arch.js';
import { audruAdsReady, linnaringGantry, linnaringGantryPicture, gantryLift } from '../prn/audruads.js';
import { drawAhvenisto, TALL } from './ahvenistologo.js';

// the towers' inner faces, metres to the left and the right of the road's middle at the line: the rail's back is at 10.8, the pit wall's at 7.05.
// Each tower is 1.45 m wide; the beam's foot CLEAR m over the road (decor.js has the same)
const LEFT = 11.35, RIGHT = 7.5, CLEAR = 4.6;
// the sign in LINNARING's own units (77 to a metre): how long the black is, how wide the logo, the black over it, and how far its foot may reach into the
// free black over LINNARING's letters (38 there)
const LONG = 1440, LOGO = 800, TOP = 24, INTO = 8;

// (P: the lap's points, the first one on the line)
export function* buildGantry(group, world, P) {
  while (!audruAdsReady()) yield 'wait';
  const [x, z] = P[0], l = Math.hypot(P[1][0] - x, P[1][1] - z), tx = (P[1][0] - x) / l, tz = (P[1][1] - z) / l, half = (LEFT + RIGHT) / 2, mid = (RIGHT - LEFT) / 2;
  yield 'frame';
  const high = LOGO / 1000 * TALL, pic = linnaringGantryPicture(LONG, Math.round(TOP + high - INTO), (g) => drawAhvenisto(g, (LONG - LOGO) / 2, TOP, LOGO));
  const arch = buildArch({ group, world, x: x - tz * mid, z: z + tx * mid, tx, tz, half, clear: CLEAR, neon: true, lines: false, lift: gantryLift(half, pic) });
  linnaringGantry(arch, arch.depth, { pic });
  arch.group.name = 'ahvenisto gantry';
  yield;
}
