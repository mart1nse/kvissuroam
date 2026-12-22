// BMW 530d Touring (E61, 2004 on): the estate with the M package, in dark navy, on ten-spoke 19 inch wheels, two
// round pipes on the left. Shown only on a page with ?fin=1 for now (Martin, 22 Dec 2026: "add the bmw only under our
// latest fin=1"; FIN_CARS in specs.js).
// The body is a Blender model built from Martin's own photos (4860 mm bumper to bumper where BMW gives 4843, wheelbase
// 2887 for 2886), made light for the game: public/models/e61.glb, 18.3 thousand triangles, its shut lines, badges and
// soft shade baked into one 2048 picture and its lamps drawn from the model's own headlights and tail lamps
// (/mnt/project-files/e61/src: gskin.py, gbody.py, gbake.py, glamp.py, gpack.py). What is built here is the light
// stand-in that shows until the body has loaded (and stands in for it where bodies are not loaded), plus the wheels.
import { Soup, buildBody, cutArches, decals, probe, rpoly, rect, stroke, grow, blob, box, cyl, canvasTex, drawPlate, plate, assembleCar, frontYaw, rearWiper, tintPaint, roofRail } from './kit.js';
import { useGlbBody } from './glbbody.js';
import { lathe, tyreAndRim } from './parts.js';

// real car: 4843 x 1846 x 1491 mm (with the fin), wheelbase 2886, track 1558 / 1581 (BMW); 245/35 R19 in front and
// 275/30 R19 behind on the M wheels
const DIMS = { length: 4.86, width: 1.856, height: 1.468, wheelbase: 2.887, track: 1.581, trackFront: 1.558, wheelRadius: 0.329 };
const HZ = DIMS.wheelbase / 2, ZF = -HZ - 0.864, ZR = HZ + 1.124;
const PAINT = 0x0f182e;                      // the navy of the photos

// ---------------------------------------------------------------- wheel
// Ten spokes, each two slim ribs with a deep groove between them that widens towards the rim (measured off the
// straight-on photo of the wheel): a rib's outer edge as an angle from its spoke's middle, by the share of the rim's
// radius, and the groove's half-width in metres. The face is dished in to the hub, the rear wheel's deeper. Axis on X,
// outer face +X.
const EDGE = [[0.328, 17.6], [0.35, 14.2], [0.385, 11.7], [0.44, 9.3], [0.52, 7.2], [0.64, 6.0], [0.8, 5.65], [0.91, 6.2], [0.965, 7.5]];
const GROOVE = [[0.2, 0.001], [0.3, 0.0024], [0.4, 0.0042], [0.6, 0.006], [0.8, 0.0086], [0.9, 0.0116], [1, 0.0142]];
const at = (T, r) => { let i = 1; while (i < T.length - 1 && T[i][0] < r) i++; const [a, b] = [T[i - 1], T[i]], t = Math.min(1, Math.max(0, (r - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * t; };
function ribbedSpokes(R, x1, dish, bend, pal) {
  const s = new Soup(), P = [], N = [];
  const base = (f) => x1 - dish * (1 - Math.pow(Math.min(1, f / 0.958), bend));
  // one spoke's section at a radius, side wall to side wall: [across, out, normal across, normal out] at both ends of
  // each strip, so a rib reads as rounded over and the groove as cut in
  const strips = (f) => {
    const r = f * R, H = r * Math.sin(at(EDGE, f) * Math.PI / 180), g = Math.min(at(GROOVE, f), H * 0.55), w = base(f), deep = 0.003 + 0.0125 * Math.min(1, Math.max(0, (f - 0.3) / 0.45)), wall = 0.026;
    const m = (g + H) / 2, half = [[g * 0.45, w - deep, 0.25, 0.97, g, w - 0.0012, 0.95, 0.3], [g, w - 0.0012, -0.42, 0.9, m, w, 0, 1], [m, w, 0, 1, H - 0.0015, w - 0.0022, 0.55, 0.83], [H - 0.0015, w - 0.0022, 0.8, 0.6, H, w - wall, 1, 0]];
    half[0][2] = -half[0][2]; half[0][6] = -half[0][6];                          // (the groove's side looks to the middle)
    return [[-g * 0.45, w - deep, 0, 1, g * 0.45, w - deep, 0, 1], ...half, ...half.map((q) => [-q[4], q[5], -q[6], q[7], -q[0], q[1], -q[2], q[3]])];
  };
  const F = EDGE.map((e) => e[0]), S = F.map(strips);
  for (let n = 0; n < 10; n++) {
    const a = n * Math.PI / 5 + Math.PI / 2, c = Math.cos(a), d = Math.sin(a);
    // (across t, along r on the wheel's plane: y up, z towards the back)
    const put = (t, w, nt, nw, r) => { const rr = Math.sqrt(Math.max(0, r * r - t * t)); P.push(w, rr * d + t * c, rr * c - t * d); N.push(nw, nt * c, -nt * d); };
    for (let k = 0; k < F.length - 1; k++) {
      for (let j = 0; j < S[k].length; j++) {
        const A = S[k][j], B = S[k + 1][j], r0 = F[k] * R, r1 = F[k + 1] * R;
        put(A[0], A[1], A[2], A[3], r0); put(A[4], A[5], A[6], A[7], r0); put(B[4], B[5], B[6], B[7], r1);
        put(A[0], A[1], A[2], A[3], r0); put(B[4], B[5], B[6], B[7], r1); put(B[0], B[1], B[2], B[3], r1);
      }
    }
  }
  s.p = P; s.n = N;
  return [s.pal(pal), base];
}
function m166(R, width, dish, bend) {
  const C = 'gunmetal', hw = width / 2, rimR = 0.2485, RF = 0.2535, x1 = hw * 0.86;
  const s = tyreAndRim(R, width, rimR, { lip: C, caliper: 'clad', disc: 0.7, hubTo: x1 - dish - 0.012 });
  const [spokes, base] = ribbedSpokes(RF, x1, dish, bend, C);
  s.add(spokes);
  // the ring the ribs run out into, and the hub they grow from
  s.add(lathe([[RF * 0.945, x1 - 0.022], [RF * 0.945, x1 - 0.006], [RF * 0.962, x1 + 0.001], [RF * 0.985, x1 + 0.0035], [rimR + 0.002, x1 + 0.002]], C, 60));
  const f0 = 0.345, xh = base(f0), xc = base(0);
  s.add(lathe([[RF * f0, xh - 0.024], [RF * f0 * 0.985, xh - 0.001], [RF * 0.31, base(0.31)], [0.05, base(0.2)], [0.0362, xc + 0.0005]], C, 40));
  // five black bolts in their holes, the cap with its roundel
  for (let i = 0; i < 5; i++) {
    const a = Math.PI / 2 + i * Math.PI * 2 / 5, y = Math.sin(a) * 0.06, z = Math.cos(a) * 0.06, r = [0, 0, -Math.PI / 2];
    s.add(cyl(0.0132, 0.0132, 0.001, 12, { p: [base(0.236) + 0.001, y, z], r }, 'well'));
    s.add(cyl(0.0095, 0.0098, 0.005, 6, { p: [base(0.236) + 0.003, y, z], r }, 'satinblack'));
  }
  s.add(lathe([[0.0362, xc - 0.004], [0.035, xc + 0.003], [0.0318, xc + 0.0028]], 'chrome', 28));
  s.add(lathe([[0.032, xc + 0.0026], [0.0195, xc + 0.0032]], 'gloss', 28));
  s.add(lathe([[0.0195, xc + 0.0034], [0.0178, xc + 0.0036], [0.001, xc + 0.0036]], 'whitealloy', 20));
  for (const q of [0, 1]) {                                                      // (the roundel's two dark quarters)
    const Q = new Soup(), a0 = q * Math.PI, X = xc + 0.0042, r = 0.0176, pt = (a) => [X, Math.sin(a) * r, Math.cos(a) * r];
    for (let k = 0; k < 4; k++) { const a = pt(a0 + k * Math.PI / 8), b = pt(a0 + (k + 1) * Math.PI / 8); Q.p.push(X, 0, 0, ...b, ...a); Q.n.push(1, 0, 0, 1, 0, 0, 1, 0, 0); }
    s.add(Q.pal('darkalloy'));
  }
  return s;
}

// ---------------------------------------------------------------- textures (stand-in body only)
const AW = 1024, AH = 256;
const A_PLATE = [0, 1 - 181 / AH, 832 / AW, 1];
function atlasTex() {
  return canvasTex(AW, AH, (g) => { g.clearRect(0, 0, AW, AH); drawPlate(g, 0, 0, 832, 181, '530 BMW'); });
}
function lampTextures() {
  // the tail lamp: clear along the top, red below with its light bars; u 0 is the end on the tailgate
  const tail = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#200000' : '#93979d'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#300000' : '#8c0a10'; g.fillRect(0, h * 0.42, w, h * 0.58);
    g.fillStyle = glow ? '#ffffff' : '#a8141a'; for (const y of [0.5, 0.64, 0.78]) g.fillRect(w * 0.06, h * y, w * 0.86, h * 0.06);
  };
  // the headlamp: two rings, the reflector running up to the outer corner
  const head = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#4a4844'; g.fillRect(0, 0, w, h);
    if (!glow) { g.fillStyle = '#c9ccd2'; g.fillRect(0, 0, w, h * 0.16); }
    g.strokeStyle = glow ? '#ffd890' : '#e6e2d6'; g.lineWidth = h * 0.09;
    for (const x of [0.28, 0.6]) { g.beginPath(); g.arc(w * x, h * 0.56, h * 0.27, 0, 7); g.stroke(); }
    g.fillStyle = glow ? '#fff4dd' : '#23262b'; g.beginPath(); g.arc(w * 0.6, h * 0.56, h * 0.17, 0, 7); g.fill();
  };
  return { tailMap: canvasTex(256, 64, tail(false)), tailGlow: canvasTex(256, 64, tail(true)), headMap: canvasTex(256, 64, head(false)), headGlow: canvasTex(256, 64, head(true)) };
}

export function buildE61({ scan = true } = {}) {
  const D = DIMS;
  // the outline read off the full model every 12 cm: long nose, the roof's top over the rear doors, the tailgate
  // leaning, a short upright tail under it
  const body = buildBody({
    top: [[ZF, 0.45], [ZF + 0.006, 0.6, 0.03], [ZF + 0.05, 0.69, 0.05], [ZF + 0.2, 0.785, 0.1], [-1.6, 0.918, 0.3], [-1.0, 0.99, 0.08], [-0.28, 1.375, 0.25],
      [0.2, 1.444, 0.4], [0.86, 1.468, 0.6], [1.64, 1.444, 0.4], [1.98, 1.4, 0.05], [2.03, 1.36, 0.02], [2.36, 1.05, 0.04], [2.44, 0.97, 0.03], [2.47, 0.66, 0.02], [ZR - 0.006, 0.6, 0.02], [ZR, 0.45]],
    bottom: [[ZF, 0.45], [ZF + 0.006, 0.34, 0.03], [ZF + 0.12, 0.19, 0.05], [-1.75, 0.17, 0.1], [1.9, 0.18, 0.1], [2.3, 0.23, 0.05], [ZR - 0.008, 0.32, 0.03], [ZR, 0.45]],
    w: [[ZF, 0.72], [ZF + 0.25, 0.83], [ZF + 0.5, 0.9], [-1.44, 0.926], [0, 0.918], [1.44, 0.924], [2.0, 0.9], [2.36, 0.83], [ZR, 0.74]],
    yWaist: 0.66, tuck: 0.05, ySill: 0.18,
    yBelt: [[-0.95, 0.97], [-0.3, 0.975], [1.0, 1.0], [2.1, 1.04], [ZR, 1.0]],
    sh: 0.03, ledge: 0.012, th: 0.44, thc: 0.3,
    rr: [[ZF, 0.07], [-0.95, 0.07], [-0.2, 0.1], [1.9, 0.1], [2.1, 0.08], [2.4, 0.07], [ZR, 0.05]],
    rs: 0.06,
    crown: [[ZF, 0.035], [-0.95, 0.045], [-0.2, 0.05], [1.9, 0.045], [2.1, 0.03], [ZR, 0.02]],
    bow: [[ZF, 0.34], [-1.95, 0.2], [-1.45, 0.1], [-0.95, 0.22], [-0.1, 0.08], [0.35, 0], [1.4, 0], [1.95, 0.08], [2.15, 0.17], [ZR, 0.24]],
    bowN: [[ZF, 2.5], [-1.45, 2.4], [-0.95, 2.2], [1.2, 2.5], [1.95, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const AR = 0.365;
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ + 0.01, y: 0.33, r: AR }, { z: HZ, y: 0.33, r: AR }], { halfWidth: 0.95 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.7 }, ff = { filter: (v) => v[2] < -1.7 };

  // glazing: the side windows in black frames, the last one running to a point over the tail lamp
  const dlo = rpoly([[-0.72, 0.985], [0.3, 0.995], [1.4, 1.02], [2.02, 1.07], [2.2, 1.18], [1.98, 1.29], [1.2, 1.35], [0.4, 1.365], [-0.05, 1.33]], 0.03, 3);
  pal.add(dc.side(grow(dlo, 0.016), { offset: 0.003 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  pal.add(dc.side([rect(0.18, 0.99, 0.27, 1.37), rect(1.1, 1.01, 1.2, 1.35)], { offset: 0.0065 }).pal('gloss').sym());
  const ws = rpoly([[-0.76, 1.0], [0.76, 1.0], [0.56, 1.35], [-0.56, 1.35]], 0.05);
  pal.add(dc.front(grow(ws, 0.014), { offset: 0.003 }).pal('gloss'));
  glass.add(dc.front(ws, { offset: 0.005 }));
  const rw = rpoly([[-0.62, 1.05], [0.62, 1.05], [0.53, 1.33], [-0.53, 1.33]], 0.05);
  pal.add(dc.rear(grow(rw, 0.014), { offset: 0.003, minFacing: 0.08, ...fr }).pal('gloss'));
  glass.add(dc.rear(rw, { offset: 0.007, minFacing: 0.08, ...fr }));

  // shut lines
  const lw = 0.008;
  pal.add(dc.side([
    ...stroke([[-0.98, 0.27], [-0.94, 0.6], [-0.9, 0.95]], lw), ...stroke([[0.22, 0.27], [0.24, 0.98]], lw),
    ...stroke([[1.16, 1.0], [1.13, 0.85], [1.0, 0.66], [0.86, 0.4], [0.76, 0.27]], lw), ...stroke([[-0.98, 0.27], [0.76, 0.27]], lw),
  ], { offset: 0.0055 }).pal('line').sym());
  pal.add(dc.rear([...stroke([[0.66, 1.0], [0.5, 0.9], [0.47, 0.72], [0.52, 0.62]], lw), ...stroke([[-0.52, 0.62], [0.52, 0.62]], lw)], { offset: 0.0055, ...fr }).pal('line').sym());

  // tail lamps round the corner, plate, wiper, the two pipes on the left
  const ty = dc.yaw(38), to = { minFacing: 0.02, origin: [0, 0, 2.3], ...fr };
  tail.add(ty(rpoly([[0.36, 0.75], [0.98, 0.73], [0.96, 0.82], [0.76, 0.9], [0.4, 0.9]], 0.02, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  chmsl.add(dc.rear(rect(-0.17, 1.345, 0.17, 1.358, 0.004), { offset: 0.006, minFacing: 0.05, ...fr }));
  const pl = plate([0, 0.766, pr.rearZ(0, 0.766) + 0.008], A_PLATE, { tilt: 0.04 });
  atlas.add(pl.face); pal.add(pl.back);
  pal.add(rearWiper(pr, 0.0, 1.05, 0.36, 1.09));
  pal.add(dc.rear(rpoly([[-0.62, 0.2], [0.62, 0.2], [0.5, 0.36], [-0.5, 0.36]], 0.03), { offset: 0.003, minFacing: -0.3, filter: (v) => v[2] > 2.2 && v[1] < 0.42 }).pal('plastic'));
  for (const x of [-0.482, -0.396]) pal.add(cyl(0.035, 0.035, 0.12, 14, { p: [x, 0.292, 2.45], r: [Math.PI / 2, 0, 0] }, 'chrome', true));

  // front: the two kidneys with black slats, the wide mesh intake, headlamps drawn out along the wings
  for (const s of [-1, 1]) {
    const k = rpoly([[s * 0.03, 0.535], [s * 0.24, 0.55], [s * 0.27, 0.62], [s * 0.2, 0.7], [s * 0.05, 0.705]], 0.035);
    pal.add(dc.front(grow(k, 0.01), { offset: 0.004, minFacing: -0.1, ...ff }).pal('gloss'));
    pal.add(dc.front(k, { offset: 0.0055, minFacing: -0.1, ...ff }).pal('line'));
  }
  pal.add(dc.front([rpoly([[-0.54, 0.24], [0.54, 0.24], [0.46, 0.4], [-0.46, 0.4]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('line'));
  const hy = frontYaw(26, -2.1);
  head.add(dc.any(hy)(rpoly([[-0.84, 0.7], [-0.62, 0.59], [-0.4, 0.58], [-0.42, 0.66], [-0.86, 0.77]], 0.014), { offset: 0.005, minFacing: 0.03, box: [-0.4, 0.58, -0.86, 0.77], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.4435, pr.frontZ(0, 0.4435) - 0.01], A_PLATE, { front: true, tilt: 0.03 });
  atlas.add(fp.face); pal.add(fp.back);

  // mirrors, handles, black roof rails, the fin
  const mx = pr.sideX(-0.5, 1.02);
  paint.add(blob(0.2, 0.1, 0.13, { p: [mx + 0.09, 1.03, -0.47] }, null, 3.5).sym());
  pal.add(box(0.07, 0.03, 0.06, { p: [mx + 0.01, 1.0, -0.47] }, 'gloss').sym());
  for (const [z, y] of [[0.135, 0.818], [1.064, 0.852]]) paint.add(blob(0.026, 0.03, 0.22, { p: [pr.sideX(z, y) + 0.005, y, z] }, null, 5, 8).sym());
  pal.add(roofRail(pr, 0.6, 0.0, 1.95, 0.02, 'gloss', 0.01).sym());
  paint.add(blob(0.05, 0.065, 0.17, { p: [0, pr.topY(0, 1.65) + 0.02, 1.65] }, null, 2.5, 8));

  const wheel = { soup: m166(D.wheelRadius, 0.265, 0.052, 2.6) };
  const wheelFront = { soup: m166(D.wheelRadius, 0.245, 0.03, 2.3) };
  const car = assembleCar({ id: 'e61', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas }, tex: { ...lampTextures(), atlas: atlasTex() }, wheel, wheelFront });
  tintPaint(car, 'e61', PAINT, { metalness: 0.45, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.05 });
  if (!scan) return car;
  // (the body has dark wells and a floor of its own: no liners; its headlamps are lit on their own, `head`)
  return useGlbBody(car, 'e61.glb', { liner: false, tail: 0.45, brake: 2.2, head: 1.15 });
}
