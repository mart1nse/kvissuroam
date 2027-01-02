// The gardens of the two estates east of the river (Ringraja, Ratsu, Kaariku, Vankri, Hobunurme and Toonekure tee; 2 Jan 2027): the hedges and netting
// that the air photo of 2026 shows and the laser flight of 2024 had not yet, or saw as bushes. Lists alone, game metres; what the flight did measure
// stands by itself (tools/prn/yards.py). Heights are by the length of the shade on the photo, what a hedge is of by its colour there.
import { handGreen } from '../tln/greenfile.js';

const MESH = 3, HEDGE = 9, FINE = 15, CONIFER = 18, S = 640;          // (kinds of tools/prn/yards.py, cells of src/world/prn/greens.js)
const LINES = [], PLANTS = [];
const line = (kind, x, h, pts, cell) => LINES.push({ kind, x, cell, p: pts.flatMap(([a, b]) => [a, b, h]) });
const hedge = (half, h, ...pts) => line(HEDGE, half, h, pts, FINE);
const mesh = (h, ...pts) => line(MESH, 2, h, pts);
// (young thujas and spruces, one by one)
const row = (h, step, ...pts) => {
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], n = Math.round(Math.hypot(bx - ax, bz - az) / step);
    for (let k = 0; k <= n; k++) PLANTS.push([CONIFER, ax + (bx - ax) * k / n, az + (bz - az) * k / n, h * 0.5, h * (0.84 + 0.3 * ((k * 0.618) % 1)), 0, 0]);
  }
};

// Ringraja 17: a clipped hedge three metres thick round the plot; the one behind Vankri tee's last gardens
hedge(120, 2.6, [8782, 3623.5], [8764, 3640], [8747.5, 3655.5]);
hedge(110, 2.4, [8748, 3658], [8762, 3676], [8774, 3690]);
hedge(120, 2.6, [8785, 3624], [8803, 3641], [8820, 3657]);
hedge(90, 2.3, [8863.5, 3785], [8886, 3808], [8908.5, 3832.5]);
// Vankri tee: netting between the new plots, young hedges along some of it
mesh(1.2, [8655, 3755], [8689, 3724]); mesh(1.2, [8682.5, 3777], [8711, 3748.5]); mesh(1.2, [8774.5, 3779], [8813.5, 3734]);
mesh(1.2, [8799, 3719], [8830, 3752], [8863, 3785]); mesh(1.2, [8832, 3806], [8863, 3786]); mesh(1.2, [8689, 3600], [8718, 3630], [8746, 3656]);
row(1.1, 1.2, [8775.6, 3780], [8813.5, 3736]); row(1.3, 1.1, [8690, 3602.5], [8716, 3630.5]);
hedge(30, 0.9, [8646, 3880], [8660, 3861]);
// Ratsu and Kaariku tee: rows of thujas between the gardens
hedge(70, 2.8, [8682, 4018], [8667, 4034], [8655, 4047]);
hedge(55, 2.2, [8794.5, 4042.5], [8803, 4032], [8811, 4022.5]);
hedge(70, 2.4, [8792.5, 4120], [8783, 4131], [8775.5, 4140.5]);
mesh(1.3, [8799, 3988], [8824.5, 3962.5]); mesh(1.3, [8848, 3938], [8880, 3907]); mesh(1.3, [8820, 3921], [8848, 3896]);
// Hobunurme tee: low dark clipped hedges round the block within the loop and along the street's fronts, netting to the field
hedge(38, 0.95, [7946, 3783.5], [7952, 3784.5], [7974.3, 3804.7], [7984, 3817.5], [7984, 3829.5], [7970, 3846.5]);
hedge(38, 1.1, [7963, 3861.5], [7950, 3877], [7937.5, 3891.5]);
hedge(38, 1.1, [7935.5, 3891.5], [7918, 3875], [7900, 3857.5]);
hedge(38, 1.3, [7941, 3833.5], [7929, 3846], [7916.5, 3858.5]);
hedge(38, 1.3, [7942, 3834.5], [7953, 3846], [7962.5, 3858.5]);
hedge(38, 1, [7769.5, 3944], [7778, 3964], [7789, 3984]);
hedge(38, 1, [7763.5, 3951.5], [7770, 3969], [7777, 3990]);
hedge(38, 1, [7713.5, 4035.5], [7727, 4030.5], [7743, 4024.5]);
hedge(38, 1, [7757.5, 4016.5], [7773, 4010.5], [7789, 4004]);
hedge(38, 1.2, [7757.5, 4018], [7764, 4032], [7771, 4044.5]);
hedge(38, 1.2, [7710.5, 4041], [7716, 4052], [7722, 4064]);
mesh(1.2, [7738, 4065], [7771, 4047], [7800, 4032]); mesh(1.2, [7817, 4023], [7855, 4006], [7892, 3983], [7905, 3979]);
mesh(1.2, [7892.5, 3961], [7905, 3979]); mesh(1.3, [7980.5, 3867.5], [8002, 3888.5], [8029, 3856]);
mesh(1.2, [8028.5, 3776], [8000, 3751], [7984, 3735]); row(1.5, 1.6, [7728, 3918], [7743, 3900]);
// the farm at the gravel road's end: its rows of young thujas, the hedges round the orchard
for (const a of [0, 4.4, 8.6]) row(1.2, 1.1, [7742 + a, 3827 - a * 0.55], [7774 + a, 3865 - a * 0.55]);
hedge(60, 1.7, [7778, 3711], [7822, 3746], [7865, 3779]);
hedge(50, 1.5, [7744.5, 3811], [7765, 3834], [7784, 3855.5]);
hedge(60, 1.9, [7745.5, 3764], [7743.5, 3770], [7742, 3805]);
// Toonekure tee: columns of thuja along number 5 and 7, netting round 13 and the tennis court behind the rows
row(2.1, 0.95, [8630, 4219], [8638.5, 4204], [8647, 4188.5]);
row(1.6, 1, [8604, 4221], [8600.5, 4259]);
mesh(1.5, [8651.5, 4311.5], [8674, 4293], [8696.5, 4274.5]);
mesh(2.9, [8655, 4346.5], [8672.5, 4338], [8686.5, 4368.5], [8674.5, 4377], [8669, 4374.5], [8655, 4346.5]);

// (a tall hedge the laser flight saw as a row of trees: none in it)
const BANKS = LINES.filter((l) => l.kind === HEDGE && l.x >= 90).flatMap(({ p }) => Array.from({ length: p.length / 3 - 1 }, (_, i) => [p[i * 3], p[i * 3 + 1], p[i * 3 + 3], p[i * 3 + 4]]));
const inBank = (x, z) => {
  for (const s of BANKS) {
    const ux = s[2] - s[0], uz = s[3] - s[1], t = Math.max(0, Math.min(1, ((x - s[0]) * ux + (z - s[1]) * uz) / (ux * ux + uz * uz))), dx = s[0] + ux * t - x, dz = s[1] + uz * t - z;
    if (dx * dx + dz * dz < 6.25) return true;
  }
  return false;
};

export function eastGardens(world) {
  world.addClearing({ x0: 8740, z0: 3618, x1: 8912, z1: 3836, test: inBank });
  handGreen((G, s) => {
    if (s.x0 < 7000 || s.z0 < 3000 || s.z0 > 4900) return;
    const mine = (x, z) => x >= s.x0 && x < s.x0 + S && z >= s.z0 && z < s.z0 + S;
    for (const l of LINES) if (mine(l.p[0], l.p[1])) G.lines.push({ ...l, p: Float32Array.from(l.p) });
    G.plants = [...(G.plants || []), ...PLANTS.filter((p) => mine(p[1], p[2]))];
  });
}
