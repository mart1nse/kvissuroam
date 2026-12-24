// Where in Helsinki, beside Vantaa's kart track, the wheels have Rapla's lock against a slide: the open tarmac where people come to slide cars (Martin,
// 24 Dec 2026: "In addition to US stuff, what about tuner and performance and drift scene"; tools/hel/README.md, "Where car people meet"). By place
// alone, as Ahvenisto's stadium has it (ahvlock.js): whole on the tarmac, fading into the town's own within a few metres of its edge, so no street
// beside it feels anything. Nobody's time is taken on any of them.
import { zoneShare } from './ahvlock.js';

export const PADS = {
  // Vermo's car park, where the country's first gymkhana grid was driven between cones and tyres in May 2017
  vermo: [[-5806, 4708], [-5712, 4712], [-5616, 4720], [-5628, 4745], [-5642, 4792], [-5672, 4811], [-5706, 4811], [-5737, 4798], [-5764, 4770], [-5784, 4742]],
};
const SHARES = Object.values(PADS).map((ring) => zoneShare(ring, 3, 12));
export function padShare(x, z) {
  let k = 0;
  for (let i = 0; i < SHARES.length; i++) { const q = SHARES[i](x, z); if (q > k) k = q; }
  return k;
}
