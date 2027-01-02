// Lamborghini Murciélago (2001): the first Lamborghini of the Audi years, Luc Donckerwolke's wedge on a 6.2 litre V12
// in the middle and permanent four-wheel drive. Verde Ithaca green, black five-spoke 18-inch wheels over green calipers,
// the two square tailpipes in the middle of the tail, the air intakes on the shoulders that open as it goes faster.
// The body is Martin's scanned model (public/models/murcielago.glb, cleaned with glb-tools/generic/build2.py and
// murcielago.json: wipers and the model's wheels out, the wheelbase stretched to the real one, paint evened, glass
// darkened, the tail lamps redrawn, two polished pipes in place of the model's). What is built here is the light
// stand-in that shows until the scan has loaded, plus the wheels.
import { Soup, buildBody, cutArches, decals, probe, rpoly, stroke, grow, blob, cyl, canvasTex, drawPlate, plate, assembleCar, frontYaw, tintPaint } from './kit.js';
import { useGlbBody } from './glbbody.js';
import { lathe, spokeFace, tyreAndRim, caliperSoup } from './parts.js';

// real car: 4580 x 2045 x 1135 mm, wheelbase 2665, track 1635 front / 1695 rear, 245/35 ZR18 on 8.5J front,
// 335/30 ZR18 on 13J rear. Overhangs as the scan has them at the real length: about 940 front, 970 rear.
const DIMS = { length: 4.58, width: 2.045, height: 1.135, wheelbase: 2.665, track: 1.695, trackFront: 1.635, wheelRadius: 0.329, wheelRadiusFront: 0.315 };
const HZ = DIMS.wheelbase / 2, ZF = -2.274, ZR = 2.306;
const PAINT = 0x76cc22;                      // Verde Ithaca

// ---------------------------------------------------------------- wheel
// The 2001 car's 18-inch five-spoke wheels, here in satin black as on Martin's photos: five broad spokes with the
// Lamborghini centre cap, the bolts between the spokes' roots, green calipers on big cross-drilled discs.
// Axis on X, outer face +X.
function fiveSpoke(R, width, rimR) {
  const s = tyreAndRim(R, width, rimR, { lip: 'satinblack', disc: 0.8 });   // (the green calipers stand still: `fixed` below)
  const hw = width / 2, rf = rimR - 0.012, x1 = hw * 0.82, x0 = x1 - 0.03;
  s.add(spokeFace({ n: 5, rf, r1: rf * 0.34, r2: rf * 0.93, big: 0.42, round: 0.03, depth: 0.026, x0, x1, pal: 'satinblack' }));
  s.add(lathe([[rf * 0.3, x0 - 0.012], [rf * 0.3, x0 + 0.012], [rf * 0.22, x0 + 0.02], [rf * 0.16, x0 + 0.018]], 'satinblack', 24));
  s.add(lathe([[rf * 0.15, x0 + 0.014], [rf * 0.15, x0 + 0.022], [rf * 0.1, x0 + 0.026], [0.001, x0 + 0.027]], 'darkalloy', 20));
  for (let i = 0; i < 5; i++) {
    const a = (i + 0.5) * Math.PI * 2 / 5 + Math.PI / 2;
    s.add(cyl(0.008, 0.008, 0.012, 6, { p: [x0 + 0.012, Math.sin(a) * rf * 0.24, Math.cos(a) * rf * 0.24], r: [0, 0, Math.PI / 2] }, 'darkalloy'));
  }
  return s;
}

// ---------------------------------------------------------------- textures (stand-in body only)
const AW = 1024, AH = 256;
const A_PLATE = [0, 1 - 181 / AH, 832 / AW, 1];
function atlasTex() {
  return canvasTex(AW, AH, (g) => { g.clearRect(0, 0, AW, AH); drawPlate(g, 0, 0, 832, 181, '666 LMB'); });
}
function lampTextures() {
  const tail = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#200000' : '#5a060c'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#ffffff' : '#e0262e'; g.fillRect(w * 0.42, h * 0.12, w * 0.54, h * 0.76);
    if (!glow) { g.fillStyle = '#d8d4d6'; g.fillRect(w * 0.04, h * 0.12, w * 0.34, h * 0.76); }
  };
  const head = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#1a1d22'; g.fillRect(0, 0, w, h);
    for (const cx of [0.3, 0.62]) { g.fillStyle = glow ? '#fff' : '#cfd6de'; g.beginPath(); g.arc(w * cx, h * 0.5, h * 0.32, 0, 7); g.fill(); }
    if (!glow) { g.fillStyle = '#d07000'; g.fillRect(w * 0.82, h * 0.3, w * 0.12, h * 0.4); }
  };
  return { tailMap: canvasTex(256, 64, tail(false)), tailGlow: canvasTex(256, 64, tail(true)), headMap: canvasTex(256, 64, head(false)), headGlow: canvasTex(256, 64, head(true)) };
}

export function buildMurcielago({ scan = true } = {}) {
  const D = DIMS;
  const body = buildBody({
    top: [[ZF, 0.42], [ZF + 0.006, 0.5, 0.03], [ZF + 0.08, 0.58, 0.04], [ZF + 0.3, 0.66, 0.15], [-1.3, 0.74, 0.3], [-0.75, 0.83, 0.08],
      [-0.1, 1.12, 0.3], [0.45, 1.135, 0.5], [1.0, 1.06, 0.3], [1.8, 0.98, 0.15], [ZR - 0.03, 0.93, 0.03],
      [ZR - 0.006, 0.6, 0.03], [ZR, 0.42]],
    bottom: [[ZF, 0.42], [ZF + 0.006, 0.22, 0.03], [ZF + 0.12, 0.12, 0.05], [-1.6, 0.11, 0.1], [1.7, 0.12, 0.1], [2.05, 0.2, 0.05], [ZR - 0.008, 0.3, 0.03], [ZR, 0.42]],
    w: [[ZF, 0.8], [ZF + 0.3, 0.95], [-HZ, 1.0], [0, 0.98], [HZ, 1.02], [2.0, 1.0], [ZR, 0.92]],
    yWaist: 0.62, tuck: 0.06, ySill: 0.13,
    yBelt: [[-0.75, 0.83], [-0.2, 0.86], [0.6, 0.9], [1.2, 0.93], [ZR, 0.93]],
    sh: 0.03, ledge: 0.012, th: 0.5, thc: 0.3,
    rr: [[ZF, 0.06], [-0.75, 0.06], [-0.1, 0.1], [1.0, 0.1], [1.8, 0.06], [ZR, 0.05]],
    rs: 0.06,
    crown: [[ZF, 0.02], [-0.75, 0.03], [-0.1, 0.04], [1.0, 0.04], [1.8, 0.02], [ZR, 0.02]],
    bow: [[ZF, 0.3], [-1.8, 0.2], [-1.3, 0.1], [-0.75, 0.2], [0.0, 0.1], [0.45, 0.02], [1.2, 0.02], [1.8, 0.1], [2.1, 0.15], [ZR, 0.22]],
    bowN: [[ZF, 2.6], [-1.3, 2.4], [-0.75, 2.2], [1.2, 2.5], [1.8, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: D.wheelRadiusFront, r: 0.37 }, { z: HZ, y: D.wheelRadius, r: 0.385 }], { halfWidth: 1.0 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.8 }, ff = { filter: (v) => v[2] < -1.8 };

  // glazing: the door window, the small rear quarter window, windscreen, the little rear window under the louvres
  const dlo = rpoly([[-0.72, 0.85], [0.2, 0.87], [0.62, 0.9], [0.42, 1.04], [0.0, 1.1], [-0.3, 1.08]], 0.025, 3);
  pal.add(dc.side(grow(dlo, 0.014), { offset: 0.003 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  const ws = rpoly([[-0.7, -0.72], [0.7, -0.72], [0.56, -0.12], [-0.56, -0.12]], 0.05);
  pal.add(dc.top(grow(ws, 0.014), { offset: 0.003, minFacing: 0.2 }).pal('gloss'));
  glass.add(dc.top(ws, { offset: 0.005, minFacing: 0.2 }));
  const rw = rpoly([[-0.42, 0.62], [0.42, 0.62], [0.5, 1.0], [-0.5, 1.0]], 0.04);
  pal.add(dc.top(grow(rw, 0.014), { offset: 0.003, minFacing: 0.2 }).pal('gloss'));
  glass.add(dc.top(rw, { offset: 0.005, minFacing: 0.2 }));
  // the engine cover's louvres and the black mesh tail panel
  pal.add(dc.top(rpoly([[-0.46, 1.3], [0.46, 1.3], [0.48, 2.0], [-0.48, 2.0]], 0.03), { offset: 0.004, minFacing: 0.3 }).pal('plastic'));
  pal.add(dc.rear(rpoly([[-0.82, 0.38], [0.82, 0.38], [0.82, 0.72], [-0.82, 0.72]], 0.03), { offset: 0.004, minFacing: 0.05, ...fr }).pal('plastic'));

  // shut lines, the scissor door's
  const lw = 0.008;
  pal.add(dc.side([...stroke([[-0.78, 0.2], [-0.78, 0.83]], lw), ...stroke([[0.66, 0.2], [0.66, 0.9]], lw), ...stroke([[-0.78, 0.2], [0.66, 0.2]], lw)], { offset: 0.0055 }).pal('line').sym());
  // the black scoop low on the side behind the door
  pal.add(dc.side(rpoly([[0.7, 0.16], [0.98, 0.16], [0.86, 0.46], [0.66, 0.46]], 0.02), { offset: 0.005 }).pal('plastic').sym());

  // tail lamps either side of the mesh panel, plate between them
  const ty = dc.yaw(20), to = { minFacing: 0.02, origin: [0, 0, 2.2], ...fr };
  tail.add(ty(rpoly([[0.42, 0.74], [0.9, 0.74], [0.94, 0.78], [0.92, 0.88], [0.42, 0.88]], 0.02, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  const pl = plate([0, 0.6, pr.rearZ(0, 0.6) + 0.008], A_PLATE, { tilt: 0.04 });
  atlas.add(pl.face); pal.add(pl.back);
  // the two tailpipes in the middle under the plate
  for (const x of [-0.11, 0.11]) pal.add(cyl(0.062, 0.062, 0.2, 18, { p: [x, 0.28, ZR - 0.09], r: [Math.PI / 2, 0, 0] }, 'steel'));

  // front: the big intakes either side of the plate, the headlamps' wedges
  pal.add(dc.front([rpoly([[-0.86, 0.18], [-0.32, 0.18], [-0.3, 0.38], [-0.82, 0.4]], 0.03), rpoly([[0.32, 0.18], [0.86, 0.18], [0.82, 0.4], [0.3, 0.38]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('plastic'));
  const hy = frontYaw(22, -2.05);
  head.add(dc.any(hy)(rpoly([[-0.92, 0.6], [-0.5, 0.56], [-0.58, 0.66], [-0.88, 0.7]], 0.02), { offset: 0.005, minFacing: 0.03, box: [-0.5, 0.56, -0.92, 0.7], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.26, pr.frontZ(0, 0.26) - 0.01], A_PLATE, { front: true, tilt: 0.02 });
  atlas.add(fp.face); pal.add(fp.back);

  // mirrors on stalks ahead of the door
  const mx = pr.sideX(-0.62, 0.88);
  paint.add(blob(0.2, 0.08, 0.1, { p: [mx + 0.12, 0.92, -0.62] }, null, 3.5).sym());

  const wheel = { soup: fiveSpoke(D.wheelRadius, 0.335, 0.2286 + 0.012), fixed: caliperSoup(0.335, 0.2286 + 0.012, 'limegreen') };
  const wheelFront = { soup: fiveSpoke(D.wheelRadiusFront, 0.245, 0.2286 + 0.012), fixed: caliperSoup(0.245, 0.2286 + 0.012, 'limegreen') };
  const car = assembleCar({ id: 'murcielago', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas }, tex: { ...lampTextures(), atlas: atlasTex() }, wheel, wheelFront });
  tintPaint(car, 'murcielago', PAINT, { metalness: 0.4, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.06 });
  if (!scan) return car;
  return useGlbBody(car, 'murcielago.glb', { rear: true, liner: false, wheelOut: { front: 0.10, rear: 0.03 }, tail: 0.16, brake: 2.2 });
}
