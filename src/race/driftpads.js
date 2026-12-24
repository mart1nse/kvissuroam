// Where in Helsinki, beside Vantaa's kart track, the wheels have Rapla's lock against a slide: the open tarmac where people come to slide cars (Martin,
// 24 Dec 2026: "In addition to US stuff, what about tuner and performance and drift scene"; tools/hel/README.md, "Where car people meet"). By place
// alone, as Ahvenisto's stadium has it (ahvlock.js): whole on the tarmac, fading into the town's own within a few metres of its edge, so no street
// beside it feels anything. Nobody's time is taken on any of them.
import { zoneShare } from './ahvlock.js';

export const PADS = {
  // Vermo's car park inside its barriers, where the country's first gymkhana grid was driven between cones and tyres in May 2017
  vermo: [[-5750.5, 4730.3], [-5661.8, 4733.4], [-5660.1, 4736.6], [-5661.2, 4768.4], [-5679.7, 4795], [-5682, 4797.1], [-5700.5, 4800.2], [-5716.5, 4799.7], [-5734.8, 4795.2], [-5736.9, 4793], [-5753.5, 4765.2], [-5752.4, 4733.4]],
  // Malmi's old runway past the street drags' gate: the tandem course of the summer of 2018
  malmi: [[5660, 692], [5688, 692], [5688.5, 722], [5690.5, 728.5], [5697, 730.5], [5703.5, 730.5], [5711, 739], [5720, 751.5], [5741, 778], [5729, 787], [5713, 766], [5702, 752.5], [5694, 749], [5685, 754.5], [5677, 757.3], [5668.6, 757.2], [5662, 754], [5656.2, 749], [5658.2, 736], [5659.4, 724.5], [5660.3, 713]],
};
const SHARES = Object.values(PADS).map((ring) => zoneShare(ring, 3, 12));
export function padShare(x, z) {
  let k = 0;
  for (let i = 0; i < SHARES.length; i++) { const q = SHARES[i](x, z); if (q > k) k = q; }
  return k;
}
