// Porsche 911 GT3 RS (992, 2023): the 4.0 litre flat six that revs to 9000, the swan-neck wing over the tail, the
// cooling slots in the front lid. Arctic Grey (a glossy, non-metallic slate grey), satin bronze forged wheels with
// a centre lock, yellow calipers (Martin's photos, 6 Dec 2026).
// The body is Martin's scanned model (public/models/gt3rs.glb, cleaned with glb-tools/generic/build2.py + gt3rs.json
// and its hook gt3rs_hooks/gt3rs_tex.py: scaled to the real wheelbase, paint evened, glass put in the open side
// windows and over the rear window the model had painted grey, the wing's main plane carried across the middle and
// all of the wing dark carbon, tail lamps unlit, no crest). What is built here is the light stand-in that shows
// until the scan has loaded (and stands in for it where scans are not loaded), plus the wheels.
import { Soup, buildBody, cutArches, decals, probe, rpoly, rect, stroke, grow, blob, box, cyl, canvasTex, drawPlate, plate, assembleCar, frontYaw, tintPaint } from './kit.js';
import { useGlbBody } from './glbbody.js';
import { lathe, ySpokeFace, tyreAndRim } from './parts.js';

// real car: 4572 x 1900 x 1322 mm (2027 with the mirrors), wheelbase 2457; 275/35 ZR20 front on 10J, 335/30 ZR21
// rear on 13J (Porsche data). The scan is 4.49 m long at this wheelbase (its overhangs 1.0 / 1.03 m).
const DIMS = { length: 4.49, width: 1.9, height: 1.322, wheelbase: 2.457, track: 1.61, trackFront: 1.62, wheelRadius: 0.367, wheelRadiusFront: 0.35 };
const HZ = DIMS.wheelbase / 2, ZF = -HZ - 0.997, ZR = HZ + 1.034;
const PAINT = 0x686e76;                      // Arctic Grey

// ---------------------------------------------------------------- wheel
// forged, satin bronze, as on Martin's close-up of the car (6 Dec 2026): seven slim spokes from a small hub, each
// splitting about halfway out into two thin prongs to the rim, the face dished in deep to the hub; a black centre-lock
// nut with a knurled ring and a grey cap; yellow calipers over big dark discs. Axis on X, outer face +X.
function rsWheel(R, width, rimR, dish) {
  const C = 'bronze';
  const hw = width / 2, rf = rimR - 0.012, x1 = hw * 0.8, x0 = x1 - dish, bow = 1.05;
  const s = tyreAndRim(R, width, rimR, { lip: C, caliper: 'caliperyellow', disc: 0.84, discPal: 'darkalloy', hubTo: x0 - 0.012 });
  s.add(ySpokeFace({ n: 7, rf, rh: rf * 0.19, rfk: rf * 0.43, r2: rf * 0.955, spread: 0.255, ws: [0.021, 0.015], wp: 0.0085, bend: 0.9, round: 0.012, depth: 0.03, x0, x1, pal: C, dish: bow }));
  // the wide flat flange round the face
  s.add(lathe([[rf * 0.95, x1 + 0.008], [rf * 0.99, x1 + 0.014], [rimR - 0.003, x1 + 0.014]], C, 48));
  // the hub: a low bronze boss, the black nut with its knurled ring, the grey cap
  const xc = x0 + 0.015 + dish * Math.pow(0.19, bow);
  s.add(lathe([[rf * 0.2, xc - 0.008], [rf * 0.2, xc + 0.001], [rf * 0.18, xc + 0.004]], C, 28));
  s.add(lathe([[rf * 0.18, xc + 0.004], [rf * 0.178, xc + 0.009], [rf * 0.165, xc + 0.011]], 'satinblack', 28));
  s.add(cyl(rf * 0.158, rf * 0.158, 0.022, 16, { p: [xc + 0.019, 0, 0], r: [0, 0, Math.PI / 2] }, 'satinblack'));
  s.add(lathe([[rf * 0.158, xc + 0.03], [rf * 0.118, xc + 0.032]], 'satinblack', 16));
  s.add(lathe([[rf * 0.112, xc + 0.0322], [rf * 0.1, xc + 0.0345], [0.001, xc + 0.035]], 'darkalloy', 20));
  return s;
}

// ---------------------------------------------------------------- textures (stand-in body only)
const AW = 1024, AH = 256;
const A_PLATE = [0, 1 - 181 / AH, 832 / AW, 1];
function atlasTex() {
  return canvasTex(AW, AH, (g) => { g.clearRect(0, 0, AW, AH); drawPlate(g, 0, 0, 832, 181, '911 GTR'); });
}
function lampTextures() {
  const tail = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#200000' : '#3a0408'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#ffffff' : '#a01e22'; g.fillRect(0, h * 0.35, w, h * 0.3);
  };
  const head = (glow) => (g, w, h) => {
    g.fillStyle = glow ? '#000' : '#15181c'; g.fillRect(0, 0, w, h);
    g.fillStyle = glow ? '#fff' : '#dfe6ee'; g.beginPath(); g.arc(w * 0.5, h * 0.5, h * 0.42, 0, 7); g.fill();
  };
  return { tailMap: canvasTex(256, 64, tail(false)), tailGlow: canvasTex(256, 64, tail(true)), headMap: canvasTex(256, 64, head(false)), headGlow: canvasTex(256, 64, head(true)) };
}

export function buildGT3RS({ scan = true } = {}) {
  const D = DIMS;
  // the 911 line: low nose, long front lid rising to the screen, the roof's arc falling all the way to the tail
  const body = buildBody({
    top: [[ZF, 0.5], [ZF + 0.01, 0.58, 0.03], [ZF + 0.12, 0.66, 0.06], [ZF + 0.5, 0.74, 0.25], [-0.95, 0.88, 0.3], [-0.85, 0.92, 0.06],
      [-0.3, 1.25, 0.25], [0.2, 1.322, 0.5], [0.9, 1.2, 0.4], [1.6, 1.0, 0.3], [ZR - 0.05, 0.95, 0.04],
      [ZR - 0.01, 0.7, 0.03], [ZR, 0.5]],
    bottom: [[ZF, 0.5], [ZF + 0.01, 0.2, 0.03], [ZF + 0.12, 0.11, 0.05], [-1.5, 0.12, 0.1], [1.6, 0.13, 0.1], [2.0, 0.22, 0.05], [ZR - 0.01, 0.3, 0.03], [ZR, 0.5]],
    w: [[ZF, 0.8], [ZF + 0.25, 0.92], [-1.25, 0.95], [-0.3, 0.9], [0.6, 0.92], [1.25, 0.95], [1.9, 0.9], [ZR, 0.8]],
    yWaist: 0.66, tuck: 0.05, ySill: 0.13,
    yBelt: [[-0.85, 0.93], [0, 0.95], [0.9, 0.97], [1.6, 1.0], [ZR, 0.95]],
    sh: 0.03, ledge: 0.012, th: 0.5, thc: 0.3,
    rr: [[ZF, 0.06], [-0.9, 0.06], [-0.3, 0.09], [1.4, 0.09], [1.9, 0.06], [ZR, 0.05]],
    rs: 0.06,
    crown: [[ZF, 0.03], [-0.9, 0.04], [-0.3, 0.045], [1.4, 0.04], [1.9, 0.02], [ZR, 0.02]],
    bow: [[ZF, 0.26], [-1.8, 0.16], [-1.25, 0.06], [-0.9, 0.16], [0.0, 0.08], [0.6, 0.02], [1.25, 0], [1.8, 0.08], [2.0, 0.13], [ZR, 0.2]],
    bowN: [[ZF, 2.6], [-1.25, 2.4], [-0.9, 2.2], [1.25, 2.5], [1.8, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: D.wheelRadiusFront, r: 0.4 }, { z: HZ, y: D.wheelRadius, r: 0.41 }], { halfWidth: 0.97 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.7 }, ff = { filter: (v) => v[2] < -1.7 };

  // glazing: door window and rear quarter window each side, windscreen, the small rear window
  const dlo = rpoly([[-0.72, 0.97], [0.1, 0.99], [0.75, 1.03], [0.35, 1.2], [-0.25, 1.22]], 0.025, 3);
  pal.add(dc.side(grow(dlo, 0.014), { offset: 0.003 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  const ws = rpoly([[-0.7, -0.88], [0.7, -0.88], [0.56, -0.3], [-0.56, -0.3]], 0.05);
  pal.add(dc.top(grow(ws, 0.014), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(ws, { offset: 0.005, minFacing: 0.25 }));
  const rw = rpoly([[-0.43, 0.9], [0.43, 0.9], [0.43, 1.5], [-0.43, 1.5]], 0.06);
  pal.add(dc.top(grow(rw, 0.014), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(rw, { offset: 0.005, minFacing: 0.25 }));

  // shut lines of the door
  const lw = 0.008;
  pal.add(dc.side([...stroke([[-0.8, 0.3], [-0.8, 0.93]], lw), ...stroke([[0.4, 0.3], [0.4, 0.97]], lw), ...stroke([[-0.8, 0.3], [0.4, 0.3]], lw)], { offset: 0.0055 }).pal('line').sym());

  // tail: the light bar right across, black lower bumper and diffuser, plate between, two pipes in the middle
  const to = { minFacing: 0.02, ...fr };
  tail.add(dc.rear(rect(-0.82, 0.9, 0.82, 0.925), { offset: 0.005, ...to }));
  chmsl.add(dc.rear(rect(-0.04, 1.05, 0.04, 1.12), { offset: 0.006, minFacing: 0.05, ...fr }));
  pal.add(dc.rear([rpoly([[-0.85, 0.2], [0.85, 0.2], [0.85, 0.42], [-0.85, 0.42]], 0.03)], { offset: 0.004, minFacing: -0.3, ...fr }).pal('bumper'));
  const zp = pr.rearZ(0, 0.3) + 0.02;
  for (const x of [-0.07, 0.07]) pal.add(cyl(0.05, 0.05, 0.06, 14, { p: [x, 0.3, zp], r: [Math.PI / 2, 0, 0] }, 'steel'));
  const pl = plate([0, 0.56, pr.rearZ(0, 0.56) + 0.008], A_PLATE, { tilt: 0.04 });
  atlas.add(pl.face); pal.add(pl.back);

  // the wing: two black uprights from the engine lid and the blade across over the tail
  for (const x of [-0.37, 0.37]) pal.add(box(0.03, 0.34, 0.2, { p: [x, 1.15, 1.75] }, 'plastic'));
  pal.add(box(1.85, 0.05, 0.36, { p: [0, 1.33, 1.85], r: [0.08, 0, 0] }, 'plastic'));
  for (const x of [-0.93, 0.93]) pal.add(box(0.02, 0.16, 0.5, { p: [x, 1.3, 1.85] }, 'plastic'));

  // front: the wide intake under the bumper, the round headlamps on the wings
  pal.add(dc.front([rpoly([[-0.8, 0.12], [0.8, 0.12], [0.75, 0.38], [-0.75, 0.38]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('bumper'));
  const hy = frontYaw(22, -1.95);
  head.add(dc.any(hy)(rpoly([[-0.8, 0.62], [-0.58, 0.62], [-0.58, 0.82], [-0.8, 0.82]], 0.09), { offset: 0.005, minFacing: 0.03, box: [-0.58, 0.62, -0.8, 0.82], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.29, pr.frontZ(0, 0.29) - 0.01], A_PLATE, { front: true, tilt: 0.02 });
  atlas.add(fp.face); pal.add(fp.back);

  // mirrors
  const mx = pr.sideX(-0.6, 1.0);
  paint.add(blob(0.2, 0.1, 0.12, { p: [mx + 0.08, 1.02, -0.6] }, null, 3.5).sym());

  const wheel = { soup: rsWheel(D.wheelRadius, 0.335, 0.2667 + 0.012, 0.082) };
  const wheelFront = { soup: rsWheel(D.wheelRadiusFront, 0.275, 0.254 + 0.012, 0.05) };
  const car = assembleCar({ id: 'gt3rs', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas }, tex: { ...lampTextures(), atlas: atlasTex() }, wheel, wheelFront });
  tintPaint(car, 'gt3rs', PAINT, { metalness: 0.05, roughness: 0.24, clearcoat: 1, clearcoatRoughness: 0.05 });
  if (!scan) return car;
  // the scan has its own closed, dark wheel wells: no liners needed
  return useGlbBody(car, 'gt3rs.glb', { liner: false, wheelOut: { front: 0.005, rear: 0.012 }, rear: true });
}
