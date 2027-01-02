// Lexus LFA (LFA10, 2012): the carbon-fibre coupé with the 4.8 litre V10 that Yamaha helped tune by ear, three
// tailpipes stacked in a triangle in the middle of the tail. Pearl yellow, gunmetal forged 20-inch BBS wheels.
// The body is Martin's scanned model (public/models/lfa.glb, cleaned with glb-tools/generic/build2.py + lfa.json:
// scaled to the real car, paint evened, glass darkened, the model's two tailpipes side by side replaced by the
// real three in a matt black surround, plates). What is built here is the light stand-in that shows until the
// scan has loaded (and stands in for it where scans are not loaded), plus the wheels.
import { Soup, buildBody, cutArches, decals, probe, rpoly, rect, stroke, grow, blob, cyl, canvasTex, drawPlate, plate, assembleCar, frontYaw, tintPaint } from './kit.js';
import { useGlbBody } from './glbbody.js';
import { lathe, forkFace, tyreAndRim } from './parts.js';

// real car: 4505 x 1895 x 1220 mm, wheelbase 2605, track 1580 front / 1570 rear, overhangs 940 / 960,
// 265/35 ZR20 on 9.5J front, 305/30 ZR20 on 11.5J rear. (the scan is 4.48 m long at this wheelbase)
const DIMS = { length: 4.484, width: 1.895, height: 1.22, wheelbase: 2.605, track: 1.57, trackFront: 1.58, wheelRadius: 0.346, wheelRadiusFront: 0.347 };
const HZ = DIMS.wheelbase / 2, ZF = -HZ - 0.903, ZR = HZ + 0.975;
const PAINT = 0xf0c808;                      // pearl yellow

// ---------------------------------------------------------------- wheel
// forged BBS: five spokes, each forking in a Y on its way to the rim, in gunmetal (Martin 2026-12-05: as in his
// photos, "just change the color to a bit more gunmetal"); big dark carbon-ceramic discs, silver calipers.
// Axis on X, outer face +X.
function lfaWheel(R, width, rimR, dish) {
  const C = 'gunmetal';
  const hw = width / 2, rf = rimR - 0.012, x1 = hw * 0.8, x0 = x1 - dish, bow = 1.25;
  const s = tyreAndRim(R, width, rimR, { lip: C, caliper: 'silver', disc: 0.8, discPal: 'darkalloy', hubTo: x0 - 0.008 });
  // five spokes, measured on Martin's side-on photo (the wheel unwrapped, angle against radius): each a broad wedge from
  // the hub between two wheel nuts that opens into a V, the window inside it a straight-sided V of 19 degrees a side from just
  // under halfway out; between neighbouring spokes a slot of even angle, 12 degrees a side, with a nut under its round
  // foot. The blades are 5 or 6 degrees wide at the rim and broaden evenly to where they part.
  s.add(forkFace({ n: 5, rf, r1: rf * 0.355, r2: rf * 0.965, slot: 0.207, apex: rf * 0.43, open: 0.327, curve: 1.6, round: 0.006, depth: 0.028, x0, x1, pal: C, dish: bow }));
  // the hub: nuts in dark pockets under the slots, the black cap with its bright rim and emblem ring
  const xc = x0 + 0.018 + dish * Math.pow(0.355, bow);         // (the face's front at the hub: flat inside the slots' feet)
  s.add(lathe([[rf * 0.125, xc - 0.004], [rf * 0.12, xc + 0.003], [rf * 0.11, xc + 0.004]], 'chrome', 24));
  s.add(lathe([[rf * 0.11, xc + 0.004], [rf * 0.1, xc + 0.0055], [0.001, xc + 0.006]], 'gloss', 22));
  s.add(lathe([[rf * 0.078, xc + 0.0062], [rf * 0.066, xc + 0.007], [rf * 0.054, xc + 0.0062]], 'chrome', 18));
  for (let i = 0; i < 5; i++) {
    const a = (i + 0.5) * Math.PI * 2 / 5 + Math.PI / 2, y = Math.sin(a) * rf * 0.22, z = Math.cos(a) * rf * 0.22, xn = xc;
    s.add(cyl(0.0175, 0.0175, 0.002, 14, { p: [xn + 0.002, y, z], r: [0, 0, Math.PI / 2] }, 'gloss'));
    s.add(cyl(0.0105, 0.0105, 0.009, 6, { p: [xn + 0.0055, y, z], r: [0, 0, Math.PI / 2] }, 'alloy'));
  }
  return s;
}

// ---------------------------------------------------------------- textures (stand-in body only)
const AW = 1024, AH = 256;
const A_PLATE = [0, 1 - 181 / AH, 832 / AW, 1];
function atlasTex() {
  return canvasTex(AW, AH, (g) => { g.clearRect(0, 0, AW, AH); drawPlate(g, 0, 0, 832, 181, '480 LFA'); });
}
function lampTextures() {
  const tail = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#200000' : '#5a070c'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#ffffff' : '#d42a2a'; g.fillRect(w * 0.05, h * 0.25, w * 0.9, h * 0.5);
  };
  const head = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#15181c'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#fff' : '#dfe6ee'; g.beginPath(); g.arc(w * 0.3, h * 0.5, h * 0.36, 0, 7); g.fill();
  };
  return { tailMap: canvasTex(256, 64, tail(false)), tailGlow: canvasTex(256, 64, tail(true)), headMap: canvasTex(256, 64, head(false)), headGlow: canvasTex(256, 64, head(true)) };
}

export function buildLFA({ scan = true } = {}) {
  const D = DIMS;
  const body = buildBody({
    top: [[ZF, 0.45], [ZF + 0.006, 0.55, 0.03], [ZF + 0.08, 0.62, 0.05], [ZF + 0.5, 0.74, 0.2], [-0.95, 0.87, 0.3], [-0.82, 0.9, 0.06],
      [-0.15, 1.19, 0.25], [0.2, 1.22, 0.5], [1.0, 1.1, 0.4], [1.75, 0.93, 0.15], [ZR - 0.03, 0.9, 0.02],
      [ZR - 0.006, 0.6, 0.03], [ZR, 0.45]],
    bottom: [[ZF, 0.45], [ZF + 0.006, 0.25, 0.03], [ZF + 0.1, 0.13, 0.05], [-1.5, 0.12, 0.1], [1.6, 0.13, 0.1], [2.0, 0.24, 0.05], [ZR - 0.008, 0.33, 0.03], [ZR, 0.45]],
    w: [[ZF, 0.78], [ZF + 0.25, 0.9], [-1.3, 0.945], [0, 0.93], [1.3, 0.947], [1.95, 0.92], [ZR, 0.85]],
    yWaist: 0.62, tuck: 0.05, ySill: 0.13,
    yBelt: [[-0.85, 0.89], [0, 0.91], [1.0, 0.95], [1.75, 0.93], [ZR, 0.9]],
    sh: 0.03, ledge: 0.012, th: 0.5, thc: 0.3,
    rr: [[ZF, 0.06], [-0.9, 0.06], [-0.15, 0.09], [1.6, 0.09], [1.9, 0.06], [ZR, 0.05]],
    rs: 0.06,
    crown: [[ZF, 0.03], [-0.9, 0.04], [-0.15, 0.045], [1.6, 0.04], [1.9, 0.02], [ZR, 0.02]],
    bow: [[ZF, 0.26], [-1.8, 0.16], [-1.3, 0.08], [-0.9, 0.16], [0.0, 0.07], [0.35, 0], [1.2, 0], [1.8, 0.08], [2.0, 0.13], [ZR, 0.2]],
    bowN: [[ZF, 2.6], [-1.3, 2.4], [-0.9, 2.2], [1.2, 2.5], [1.8, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: D.wheelRadiusFront, r: 0.4 }, { z: HZ, y: D.wheelRadius, r: 0.385 }], { halfWidth: 0.95 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.7 }, ff = { filter: (v) => v[2] < -1.7 };

  // glazing: one door window each side running to a point behind, windscreen, the long rear window
  const dlo = rpoly([[-0.7, 0.93], [0.35, 0.95], [0.85, 1.0], [0.35, 1.13], [-0.15, 1.15]], 0.025, 3);
  pal.add(dc.side(grow(dlo, 0.014), { offset: 0.003 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  const ws = rpoly([[-0.72, -0.84], [0.72, -0.84], [0.56, -0.2], [-0.56, -0.2]], 0.05);
  pal.add(dc.top(grow(ws, 0.014), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(ws, { offset: 0.005, minFacing: 0.25 }));
  const rw = rpoly([[-0.52, 0.75], [0.52, 0.75], [0.6, 1.7], [-0.6, 1.7]], 0.05);
  pal.add(dc.top(grow(rw, 0.014), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(rw, { offset: 0.005, minFacing: 0.25 }));

  // shut lines of the long door
  const lw = 0.008;
  pal.add(dc.side([...stroke([[-0.78, 0.3], [-0.78, 0.9]], lw), ...stroke([[0.5, 0.3], [0.5, 0.93]], lw), ...stroke([[-0.78, 0.3], [0.5, 0.3]], lw)], { offset: 0.0055 }).pal('line').sym());

  // tail: slim lamps high at the corners over black mesh outlets, the plate between, three pipes in a triangle
  const ty = dc.yaw(24), to = { minFacing: 0.02, origin: [0, 0, 2.05], ...fr };
  tail.add(ty(rpoly([[0.46, 0.8], [0.9, 0.82], [0.9, 0.88], [0.5, 0.88]], 0.015, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  pal.add(dc.rear([rpoly([[0.5, 0.48], [0.88, 0.48], [0.88, 0.78], [0.62, 0.78]], 0.02), rpoly([[-0.5, 0.48], [-0.62, 0.78], [-0.88, 0.78], [-0.88, 0.48]], 0.02)], { offset: 0.004, minFacing: -0.3, ...fr }).pal('line'));
  chmsl.add(dc.rear(rect(-0.2, 0.895, 0.2, 0.905), { offset: 0.006, minFacing: 0.05, ...fr }));
  pal.add(dc.rear([rpoly([[-0.17, 0.44], [0.17, 0.44], [0.06, 0.2], [-0.06, 0.2]], 0.03)], { offset: 0.005, minFacing: -0.3, ...fr }).pal('line'));
  const zp = pr.rearZ(0, 0.36) + 0.02;
  for (const [x, y] of [[-0.078, 0.371], [0.078, 0.371], [0, 0.279]]) pal.add(cyl(0.047, 0.047, 0.06, 14, { p: [x, y, zp], r: [Math.PI / 2, 0, 0] }, 'steel'));
  const pl = plate([0, 0.687, pr.rearZ(0, 0.687) + 0.008], A_PLATE, { tilt: 0.04 });
  atlas.add(pl.face); pal.add(pl.back);

  // front: the wide low intake, the outer intakes, narrow headlamps
  pal.add(dc.front([rpoly([[-0.52, 0.2], [0.52, 0.2], [0.44, 0.36], [-0.44, 0.36]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('line'));
  pal.add(dc.front([rpoly([[-0.86, 0.24], [-0.62, 0.3], [-0.66, 0.5], [-0.86, 0.5]], 0.02), rpoly([[0.86, 0.24], [0.86, 0.5], [0.66, 0.5], [0.62, 0.3]], 0.02)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('line'));
  const hy = frontYaw(26, -1.95);
  head.add(dc.any(hy)(rpoly([[-0.86, 0.66], [-0.5, 0.62], [-0.48, 0.68], [-0.84, 0.76]], 0.02), { offset: 0.005, minFacing: 0.03, box: [-0.48, 0.62, -0.86, 0.76], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.281, pr.frontZ(0, 0.281) - 0.01], A_PLATE, { front: true, tilt: 0.02 });
  atlas.add(fp.face); pal.add(fp.back);

  // mirrors
  const mx = pr.sideX(-0.25, 0.97);
  paint.add(blob(0.2, 0.1, 0.09, { p: [mx + 0.08, 1.0, -0.25] }, null, 3.5).sym());

  const wheel = { soup: lfaWheel(D.wheelRadius, 0.305, 0.254 + 0.012, 0.042) };
  const wheelFront = { soup: lfaWheel(D.wheelRadiusFront, 0.265, 0.254 + 0.012, 0.028) };
  const car = assembleCar({ id: 'lfa', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas }, tex: { ...lampTextures(), atlas: atlasTex() }, wheel, wheelFront });
  tintPaint(car, 'lfa', PAINT, { metalness: 0.25, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.06 });
  if (!scan) return car;
  // the scan has its own closed, dark wheel wells: no liners needed
  return useGlbBody(car, 'lfa.glb', { rear: true, liner: false, wheelOut: { front: 0.01, rear: 0.008 } });
}
