// The Tartu maantee / Pronksi / Rävala / Liivalaia junction by Stockmann (src/world/tln/tartupronksi.js), in map metres.
// From OpenStreetMap (its traffic islands, crossings, kerb nodes and signal gantries; © OpenStreetMap contributors,
// ODbL) checked against the Land Board's 2025 air photo at 10 cm, which also gave the corner kerbs, the Pronksi
// separator (OpenStreetMap has it 3 m too far east) and the planter by the tram street. Nothing of the photo is pasted.

// the kerbs round the corners, each with its footway on the LEFT (as seen on a map with north up); broken where a
// crossing comes down to the road. `band`: the footway's width to paint behind it, `walk`: how much of that is raised
export const CORNERS = [
  // Rävala's north side to the corner by the tram street (the crossing over the slip lane at -4707)
  { band: 5.5, walk: 3, p: [[-4762, 3378.2], [-4750, 3385.6], [-4740, 3391.2], [-4728, 3398.4], [-4720, 3402.3], [-4713, 3404.4], [-4709.5, 3405.3]] },
  { band: 6, walk: 3, p: [[-4705.1, 3404.3], [-4702.3, 3402], [-4699.8, 3398.8], [-4698.4, 3396.3]] },
  // Pronksi's east side to the Bigbank corner
  { band: 8, walk: 3.5, p: [[-4660.3, 3365], [-4660.6, 3375], [-4661.6, 3386], [-4663.4, 3394], [-4665.2, 3400], [-4665.6, 3401.8]] },
  // Tartu mnt's south side, round to the slip lane's crossing, then Liivalaia's east side
  { band: 4.5, walk: 2.5, p: [[-4640, 3466.3], [-4655, 3461.3], [-4668, 3457.6], [-4678, 3456.5], [-4684.7, 3457.3]] },
  { band: 4.5, walk: 2.5, p: [[-4689.7, 3459.6], [-4693, 3461.1], [-4696.5, 3464], [-4699.6, 3468.2], [-4704.2, 3476.2], [-4713, 3491.5], [-4722, 3507.3]] },
  // Liivalaia's west side up to the slip lane's crossing, then round the Strateegiakeskus corner along Rävala
  { band: 9, walk: 3.5, p: [[-4747, 3500.5], [-4735, 3480], [-4730, 3469.5], [-4726.3, 3459.5], [-4724.2, 3451], [-4723.3, 3445.4]] },
  { band: 9, walk: 3.5, p: [[-4722.9, 3440.3], [-4723.5, 3435], [-4725.3, 3430], [-4728.7, 3425.8], [-4735, 3421.6], [-4745, 3417], [-4762, 3409.6]] },
];

// the traffic islands (paved, kerbed all round): OpenStreetMap's area:highway=traffic_island, the Pronksi separator from
// the photo, the small one by the slip lane at the south-east corner from OSM's footway over it
export const ISLES = [
  // by the slip lane from Pronksi into Rävala
  [[-4709.6, 3411.4], [-4709.2, 3410.9], [-4705.6, 3410.1], [-4703.1, 3409.5], [-4700.1, 3408.1], [-4698.2, 3406.9], [-4697.3, 3407], [-4696.9, 3407.6], [-4696.8, 3409], [-4698.2, 3412.1], [-4700.1, 3416.2], [-4704.3, 3414.3], [-4709.4, 3411.9]],
  // by the slip lane from Rävala into Liivalaia
  [[-4714.9, 3445.9], [-4716.4, 3445.8], [-4716.6, 3443], [-4716.9, 3440.9], [-4717.7, 3438.4], [-4718.9, 3435.1], [-4719.5, 3433.7], [-4719.4, 3433], [-4718.8, 3432.4], [-4718, 3432.4], [-4714.8, 3434.5], [-4710.6, 3437.2], [-4710.4, 3437.9], [-4712.3, 3441.2]],
  // Liivalaia's narrow median
  [[-4717.4, 3466.6], [-4703.7, 3442.9], [-4702.8, 3442.7], [-4701.6, 3443.3], [-4701.4, 3444.2], [-4715.6, 3467.6]],
  // Tartu mnt's island between the lane into Pronksi and the through lanes (grass on most of it)
  [[-4678.6, 3426.1], [-4675.4, 3420.8], [-4674.6, 3421], [-4672.2, 3422.6], [-4669.3, 3424.6], [-4655.1, 3434], [-4651.6, 3436.4], [-4650.5, 3437.5], [-4650.5, 3438.3], [-4651.1, 3438.6], [-4656, 3436.3], [-4671.8, 3429.2], [-4675.1, 3427.7]],
  // the refuge in the middle, by the tram tracks
  [[-4682.1, 3408.8], [-4679.5, 3411.3], [-4684.6, 3421.4], [-4685.2, 3421.6], [-4686.2, 3421.7], [-4687.2, 3421.2], [-4687.4, 3420.4], [-4687.3, 3419.1]],
  // Pronksi's separator between its two ways (a metre wide)
  [[-4664.9, 3366.8], [-4665.8, 3366.6], [-4676.1, 3394.3], [-4675.7, 3395.9], [-4675, 3395.1]],
  // the small one at the south-east corner
  [[-4687.4, 3447.4], [-4693.8, 3450.3], [-4692.4, 3451.4], [-4689.9, 3452.7]],
];
// grass on the Tartu mnt island (OpenStreetMap)
export const GRASS = [[[-4671.8, 3429.2], [-4669.3, 3424.6], [-4655.1, 3434], [-4656, 3436.3]]];
// planted beds: the strip between Pronksi and the tram street, the round one and the long one on the Bigbank plaza
export const BEDS = [
  [[-4682, 3365], [-4684.5, 3365], [-4689.8, 3381.5], [-4689.4, 3384], [-4688.3, 3383.6], [-4687.4, 3382]],
  [[-4649.1, 3404.9], [-4649.9, 3403.1], [-4651.6, 3402.6], [-4653.4, 3403], [-4654.6, 3405.4], [-4654, 3407.1], [-4652.4, 3408.1], [-4650.6, 3407.8]],
  [[-4663.2, 3409.8], [-4658, 3408.2], [-4651.5, 3411], [-4646.5, 3416.2], [-4649.6, 3418.6], [-4657.6, 3414.9]],
];

// the tram tracks along Tartu mnt into the junction (OpenStreetMap: the northern track runs west, the southern east)
export const TRACK_N = [[-4636.8, 3433.5], [-4655.5, 3423.2], [-4667.3, 3413.9], [-4670.5, 3411]];
export const TRACK_S = [[-4639.6, 3436.5], [-4652.6, 3429], [-4664.5, 3421], [-4669.3, 3417.2], [-4672.3, 3414.6]];

// the tarmac of the junction: from kerb to kerb, out along each street to where the map's own road takes over
export const HULL = [
  [-4762, 3378.2], [-4750, 3385.6], [-4740, 3391.2], [-4728, 3398.4], [-4720, 3402.3], [-4713, 3404.4], [-4707.3, 3405.1], [-4702.3, 3402],
  [-4699.8, 3398.8], [-4698.4, 3396.3], [-4692.6, 3387], [-4689.4, 3384], [-4684.5, 3365], [-4660.3, 3365], [-4660.6, 3375], [-4661.6, 3386],
  [-4663.4, 3394], [-4665.2, 3400], [-4666, 3404.2], [-4666.6, 3410], [-4664.4, 3412.9], [-4640, 3427.5], [-4640, 3466.3], [-4655, 3461.3],
  [-4668, 3457.6], [-4678, 3456.5], [-4687.2, 3458.4], [-4693, 3461.1], [-4696.5, 3464], [-4699.6, 3468.2], [-4704.2, 3476.2], [-4713, 3491.5],
  [-4722, 3507.3], [-4747, 3500.5], [-4735, 3480], [-4730, 3469.5], [-4726.3, 3459.5], [-4724.2, 3451], [-4722.5, 3442.8], [-4723.5, 3435],
  [-4725.3, 3430], [-4728.7, 3425.8], [-4735, 3421.6], [-4745, 3417], [-4762, 3409.6],
];

// the zebra crossings, each over one stretch of carriageway (from kerb or island to kerb or island). `sig`: lights at
// [this end, that end]; `t`: the way the traffic goes over a one-way stretch (a two-way one keeps to the right)
export const CROSS = [
  { a: [-4692.5, 3385.5], b: [-4675.6, 3397.7], sig: [1, 0], t: [-0.35, 0.94] },     // Pronksi, the way into town
  { a: [-4675.6, 3397.7], b: [-4666, 3404.2], sig: [0, 1], t: [0.35, -0.94] },       // Pronksi, the way out
  { a: [-4707.3, 3405.1], b: [-4705.6, 3410.1], sig: [0, 0], t: [-0.98, 0.2] },      // the slip lane into Rävala
  { a: [-4704.3, 3414.3], b: [-4714.8, 3434.5], sig: [1, 1] },                        // Rävala
  { a: [-4698.2, 3412.1], b: [-4687, 3417.1], sig: [1, 1], t: [-0.4, 0.92] },        // the middle, west of the refuge
  { a: [-4682.2, 3419.3], b: [-4675.9, 3422.1], sig: [0, 1], t: [0.4, -0.92] },      // the middle, east of it
  { a: [-4670.2, 3418.8], b: [-4672.2, 3422.6], sig: [1, 1], t: [-0.79, -0.62] },    // the lane into Pronksi
  { a: [-4675.1, 3427.7], b: [-4688.4, 3448.4], sig: [1, 1] },                        // Tartu maantee
  { a: [-4690.1, 3451.6], b: [-4687.2, 3458.4], sig: [0, 0], t: [0.93, -0.37] },     // the slip lane into Tartu mnt
  { a: [-4692.5, 3450.9], b: [-4702.6, 3446], sig: [1, 0], t: [0.5, -0.87] },        // Liivalaia, the way in
  { a: [-4704.4, 3445.1], b: [-4712.3, 3441.2], sig: [0, 1], t: [-0.5, 0.87] },      // Liivalaia, the way out
  { a: [-4717.7, 3438.4], b: [-4722.5, 3442.8], sig: [1, 1], t: [0.2, 0.98] },       // the slip lane into Liivalaia
];

// the ways in: the stop line's two ends (at the crossing's edge), upstream, and the lanes behind it
export const APPROACH = [
  { a: [-4692.5, 3385.5], b: [-4675.6, 3397.7], u: [0.35, -0.94], lanes: 4, len: 18 },   // Pronksi
  { a: [-4708.9, 3423.2], b: [-4714.8, 3434.5], u: [-0.85, -0.53], lanes: 3, len: 34 },  // Rävala (from the middle to the island)
  { a: [-4675.1, 3427.7], b: [-4682.4, 3441.2], u: [0.91, 0.41], lanes: 4, len: 36 },    // Tartu maantee
  { a: [-4670.2, 3418.8], b: [-4672.2, 3422.6], u: [0.79, 0.62], lanes: 1, len: 28 },    // the lane into Pronksi
  { a: [-4692.5, 3450.9], b: [-4702.6, 3446], u: [-0.5, 0.87], lanes: 3, len: 16 },     // Liivalaia
  { a: [-4717.7, 3438.4], b: [-4722.5, 3442.8], u: [-0.3, -0.95], lanes: 1, len: 0 },    // the slip lane into Liivalaia
];
// the lines between the two ways of a street, from the junction out (solid)
export const MIDDLE = [
  [[-4708.9, 3423.2], [-4738, 3406.5], [-4762, 3394]],          // Rävala
  [[-4682.4, 3441.2], [-4660, 3451.6], [-4640, 3461.4]],        // Tartu maantee
];

// the signal gantries over the ways in (OpenStreetMap's man_made=gantry): their ends, the lanes they light
export const GANTRIES = [
  { p: [[-4672.7, 3427.7], [-4679.3, 3442.1]], heads: 4, face: [0.91, 0.41], boards: true },   // Tartu maantee, Martin's spawn view
  { p: [[-4724.1, 3441.2], [-4717.6, 3433.9], [-4711.2, 3422.9]], heads: 3, face: [-0.85, -0.53] },   // Rävala
  { p: [[-4689.7, 3384.1], [-4674.2, 3396.4]], heads: 4, face: [0.35, -0.94] },                  // Pronksi
  { p: [[-4693.3, 3452], [-4705.1, 3447.4]], heads: 3, face: [-0.5, 0.87] },                     // Liivalaia
];
