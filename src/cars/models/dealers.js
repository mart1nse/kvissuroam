// Three new cars for the parked fleet (Martin, 30 Nov 2026: "add mercs to the merc center and teslas to the tesla one",
// the Veho Mercedes centre and the Tesla showroom at Läike tee in Peetri, src/world/tln/laike.js): a Tesla Model Y
// (2025 "Juniper": light bars across the nose and the tail), a Mercedes E-Class saloon (W214) and a Mercedes GLC (X254).
// Not drivable, only shells for src/world/parked.js, built like the Model 3 and the bZ4X.
import { Soup, buildBody, cutArches, decals, probe, rpoly, rect, stroke, grow, box, blob, buildWheel, canvasTex, drawPlate, plate, assembleCar, frontYaw, rearWiper, tintPaint, tintGlass } from './kit.js';

const AW = 1024, AH = 512;
const uvr = (x, y, w, h) => [x / AW, 1 - (y + h) / AH, (x + w) / AW, 1 - y / AH];
const A_PLATE = uvr(0, 0, 832, 181), A_LOGO = uvr(0, 200, 180, 180), A_NAME = uvr(200, 210, 420, 90), A_STAR = uvr(640, 200, 180, 180);
const flat = (s, [u, v]) => { s.uv.length = 0; for (let i = 0; i < s.p.length / 3; i++) s.uv.push(u, v); return s; };

// the three-pointed star in its ring, centred at (cx, cy), radius r
export function mercStar(g, cx, cy, r, col = '#dfe3e8', ring = true) {
  g.save();
  g.fillStyle = col; g.strokeStyle = col;
  if (ring) { g.lineWidth = r * 0.1; g.beginPath(); g.arc(cx, cy, r * 0.94, 0, 7); g.stroke(); }
  const R = ring ? r * 0.9 : r, w = R * 0.16;
  for (let k = 0; k < 3; k++) {
    const a = -Math.PI / 2 + (k * 2 * Math.PI) / 3, l = a - (2 * Math.PI) / 6, rr = a + (2 * Math.PI) / 6;
    g.beginPath();
    g.moveTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R);
    g.lineTo(cx + Math.cos(rr) * w, cy + Math.sin(rr) * w);
    g.lineTo(cx, cy);
    g.lineTo(cx + Math.cos(l) * w, cy + Math.sin(l) * w);
    g.closePath(); g.fill();
  }
  g.restore();
}

function lamps({ tail, head }) {
  return { tailMap: canvasTex(512, 128, tail(false)), tailGlow: canvasTex(512, 128, tail(true)), headMap: canvasTex(256, 64, head(false)), headGlow: canvasTex(256, 64, head(true)) };
}

// ======================================================================== Tesla Model Y (2025)
// real car: 4797 x 1920 x 1624 mm, wheelbase 2890, track 1636, 255/45 R19. The Model 3's face on a taller body with
// a hatch; since 2025 a thin light bar across the nose over slim lamps low down, and one across the tail.
const MYD = { length: 4.797, width: 1.92, height: 1.624, wheelbase: 2.89, track: 1.636, wheelRadius: 0.356 };
const Y_BAR = [0.5, 0.2];

function teslaAtlas() {
  return canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    drawPlate(g, 0, 0, 832, 181, '512 TSY');
    g.fillStyle = '#d9dde2';
    g.beginPath(); g.moveTo(10, 228); g.quadraticCurveTo(90, 206, 170, 228); g.lineTo(166, 246); g.quadraticCurveTo(90, 228, 14, 246); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(76, 252); g.lineTo(104, 252); g.lineTo(96, 372); g.lineTo(84, 372); g.closePath(); g.fill();
    g.font = '600 64px "Helvetica Neue", Arial, sans-serif'; g.textBaseline = 'middle'; g.fillStyle = '#e8eaee';
    g.fillText('T E S L A', 214, 256);
  });
}

export function buildModelY() {
  const D = MYD, HZ = D.wheelbase / 2, ZF = -HZ - 0.86, ZR = HZ + 1.05;
  const body = buildBody({
    top: [[ZF, 0.53], [ZF + 0.008, 0.63, 0.04], [ZF + 0.07, 0.73, 0.06], [ZF + 0.3, 0.82, 0.18], [-1.2, 0.96, 0.25], [-1.04, 0.985, 0.06],
      [-0.25, 1.56, 0.35], [0.35, 1.624, 0.7], [1.15, 1.57, 0.45], [1.85, 1.38, 0.2], [2.3, 1.13, 0.08], [2.38, 1.1, 0.01],
      [ZR - 0.03, 1.04, 0.03], [ZR - 0.006, 0.7, 0.03], [ZR, 0.53]],
    bottom: [[ZF, 0.53], [ZF + 0.006, 0.38, 0.04], [ZF + 0.14, 0.22, 0.06], [-1.8, 0.19, 0.1], [1.95, 0.2, 0.1], [2.25, 0.31, 0.05], [ZR - 0.008, 0.41, 0.03], [ZR, 0.53]],
    w: [[ZF, 0.8], [ZF + 0.3, 0.91], [-1.4, 0.955], [0, 0.96], [1.4, 0.96], [2.15, 0.935], [ZR, 0.87]],
    yWaist: 0.78, tuck: 0.07, ySill: 0.22,
    yBelt: [[-1.04, 0.98], [-0.3, 1.02], [1.0, 1.06], [1.85, 1.1], [ZR, 1.1]],
    sh: 0.035, ledge: 0.008, th: 0.48, thc: 0.36,
    rr: [[ZF, 0.1], [-1.04, 0.09], [-0.25, 0.12], [1.85, 0.12], [2.3, 0.08], [ZR, 0.06]],
    rs: 0.07,
    crown: [[ZF, 0.05], [-1.04, 0.05], [-0.25, 0.06], [1.85, 0.05], [2.3, 0.03], [ZR, 0.02]],
    bow: [[ZF, 0.34], [-1.9, 0.2], [-1.45, 0.1], [-1.04, 0.18], [0.0, 0.08], [0.35, 0], [1.2, 0], [1.95, 0.1], [2.25, 0.2], [ZR, 0.3]],
    bowN: [[ZF, 2.4], [-1.45, 2.4], [-1.04, 2.2], [1.2, 2.5], [1.95, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: D.wheelRadius, r: 0.42 }, { z: HZ, y: D.wheelRadius, r: 0.42 }], { halfWidth: 0.96 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.9 }, ff = { filter: (v) => v[2] < -1.75 };

  // --- glass: side windows in black frames running back to a small quarter light, a glass roof, the hatch glass
  const dlo = rpoly([[-0.95, 1.0], [0.3, 1.04], [1.2, 1.075], [1.85, 1.12], [1.62, 1.27], [1.1, 1.44], [0.3, 1.52], [-0.3, 1.5]], 0.03, 3);
  pal.add(dc.side(grow(dlo, 0.018), { offset: 0.003 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  pal.add(dc.side([rect(0.27, 1.02, 0.36, 1.53), rect(1.3, 1.07, 1.37, 1.4)], { offset: 0.0065 }).pal('gloss').sym());
  const roof = rpoly([[-0.68, -1.02], [0.68, -1.02], [0.64, -0.3], [0.62, 0.6], [0.6, 1.2], [-0.6, 1.2], [-0.62, 0.6], [-0.64, -0.3]], 0.06, 3);
  pal.add(dc.top(grow(roof, 0.016), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(roof, { offset: 0.005, minFacing: 0.25 }));
  const rw = rpoly([[-0.62, 1.16], [0.62, 1.16], [0.55, 1.36], [-0.55, 1.36]], 0.05);
  pal.add(dc.rear(grow(rw, 0.014), { offset: 0.003, ...fr }).pal('gloss'));
  glass.add(dc.rear(rw, { offset: 0.007, ...fr }));

  // --- black lower trim, arch edges, shut lines, flush handles
  pal.add(dc.rear(rpoly([[-0.76, 0.24], [0.76, 0.24], [0.7, 0.4], [-0.7, 0.4]], 0.03), { offset: 0.003, minFacing: -0.3, filter: (v) => v[2] > 2.2 && v[1] < 0.45 }).pal('plastic'));
  pal.add(dc.side(rect(-HZ + 0.4, 0.2, HZ - 0.4, 0.3), { offset: 0.003, minFacing: 0.12 }).pal('plastic').sym());
  const lw = 0.007;
  pal.add(dc.side([
    ...stroke([[-1.02, 0.3], [-1.02, 0.98]], lw), ...stroke([[0.32, 0.3], [0.32, 1.03]], lw),
    ...stroke([[1.45, 1.08], [1.36, 0.9], [1.3, 0.65], [1.28, 0.3]], lw), ...stroke([[-1.02, 0.3], [1.28, 0.3]], lw),
    ...stroke([[-0.32, 0.95], [-0.1, 0.95]], 0.02), ...stroke([[0.84, 0.98], [1.04, 0.98]], 0.02),
  ], { offset: 0.0055 }).pal('line').sym());
  pal.add(dc.top(stroke([[0.64, -2.1], [0.72, -1.1]], lw), { offset: 0.0055, minFacing: 0.4 }).pal('line').sym());
  pal.add(dc.rear([...stroke([[0.68, 1.12], [0.72, 0.62]], lw), ...stroke([[-0.72, 0.62], [0.72, 0.62]], lw)], { offset: 0.0055, ...fr }).pal('line').sym());

  // --- tail: lamps in the corners joined by a thin red bar across the hatch, T badge, lettering, plate
  const ty = dc.yaw(30), to = { minFacing: 0.02, origin: [0, 0, 2.4], ...fr };
  tail.add(ty(rpoly([[0.5, 0.96], [0.76, 0.95], [0.97, 0.94], [1.0, 0.98], [0.96, 1.05], [0.74, 1.06], [0.5, 1.03]], 0.02, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  tail.add(flat(dc.rear(rect(-0.52, 1.02, 0.52, 1.04), { offset: 0.0045, ...fr }), Y_BAR));
  reverse.add(ty(rect(0.54, 0.97, 0.68, 0.985, 0.004), { offset: 0.0065, ...to }).sym());
  atlas.add(dc.rear(rect(-0.04, 0.9, 0.04, 0.98), { offset: 0.007, minFacing: 0.05, ...fr }).uvRect(A_LOGO));
  atlas.add(dc.rear(rect(-0.2, 0.82, 0.2, 0.85), { offset: 0.007, minFacing: 0.05, ...fr }).uvRect(A_NAME));
  const pl = plate([0, 0.7, pr.rearZ(0, 0.7) + 0.008], A_PLATE, { tilt: 0.08 });
  atlas.add(pl.face); pal.add(pl.back);
  pal.add(rearWiper(pr, 0.0, 1.34, 0.3, 1.3));

  // --- front: smooth nose, the light bar across it, slim lamps low in the corners, black intake, T badge
  pal.add(dc.front([rpoly([[-0.58, 0.24], [0.58, 0.24], [0.52, 0.37], [-0.52, 0.37]], 0.04)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('gloss'));
  atlas.add(dc.front(rect(-0.04, 0.6, 0.04, 0.68), { offset: 0.008, minFacing: 0.05, ...ff }).uvRect(A_LOGO));
  head.add(flat(dc.front(rect(-0.72, 0.735, 0.72, 0.748), { offset: 0.0045, minFacing: 0.02, ...ff }), [0.5, 0.15]));
  const hy = frontYaw(34, -2.05);
  head.add(dc.any(hy)(rpoly([[-0.92, 0.55], [-0.5, 0.53], [-0.42, 0.56], [-0.52, 0.6], [-0.88, 0.61]], 0.012), { offset: 0.005, minFacing: 0.03, box: [-0.42, 0.53, -0.92, 0.61], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.42, pr.frontZ(0, 0.42) - 0.01], A_PLATE, { front: true, tilt: 0.04 });
  atlas.add(fp.face); pal.add(fp.back);

  const mx = pr.sideX(-0.8, 1.08);
  paint.add(blob(0.21, 0.12, 0.09, { p: [mx + 0.1, 1.1, -0.8] }, null, 3.5).sym());
  pal.add(box(0.06, 0.03, 0.05, { p: [mx + 0.01, 1.05, -0.8] }, 'gloss').sym());

  const wheel = { soup: buildWheel({ R: D.wheelRadius, width: 0.255, rimR: 0.241, style: 'aero' }) };
  const car = assembleCar({ id: 'modely', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas },
    tex: { ...lamps({
      tail: (glow) => (g, w, h) => {
        g.fillStyle = glow ? '#200000' : '#3a0406'; g.fillRect(0, 0, w, h);
        g.fillStyle = glow ? '#ffffff' : '#ff3434';
        g.fillRect(w * 0.06, h * 0.32, w * 0.88, h * 0.14);
        if (!glow) { g.fillStyle = '#ff3434'; g.fillRect(0, h * 0.1, w, h * 0.06); g.strokeStyle = '#0c0000'; g.lineWidth = 5; g.strokeRect(0, 0, w, h); }
      },
      head: (glow) => (g, w, h) => {
        g.fillStyle = glow ? '#000' : '#101317'; g.fillRect(0, 0, w, h);
        g.fillStyle = glow ? '#fff' : '#e4edf5'; g.fillRect(0, h * 0.1, w, h * 0.22);
        g.fillRect(w * 0.1, h * 0.5, w * 0.8, h * 0.18);
      },
    }), atlas: teslaAtlas() }, wheel });
  return tintPaint(car, 'modely', 0xe8e9e8, { metalness: 0.05, roughness: 0.38 });
}

// ======================================================================== Mercedes-Benz E-Class (W214, 2023-)
// real car: 4949 x 1880 x 1468 mm, wheelbase 2961, track 1610, 245/45 R19. A long bonnet, a big grille with the star
// in its middle, the cabin set back, a short boot; tail lamps with the star shapes, joined by a dark band.
const ED = { length: 4.949, width: 1.88, height: 1.468, wheelbase: 2.961, track: 1.61, wheelRadius: 0.345 };

function mercAtlas(name, plateText) {
  return canvasTex(AW, AH, (g) => {
    g.clearRect(0, 0, AW, AH);
    drawPlate(g, 0, 0, 832, 181, plateText);
    mercStar(g, 90, 290, 86, '#dfe3e8', true);            // the badge
    mercStar(g, 730, 290, 86, '#e9edf1', false);          // the grille's big star (no ring, on the black grille)
    g.font = '600 64px "Helvetica Neue", Arial, sans-serif'; g.textBaseline = 'middle'; g.fillStyle = '#dfe2e6';
    g.fillText(name, 214, 256);
  });
}

function mercLamps() {
  return lamps({
    tail: (glow) => (g, w, h) => {
      g.fillStyle = glow ? '#200000' : '#2a0204'; g.fillRect(0, 0, w, h);
      g.fillStyle = glow ? '#ffffff' : '#e81e22';
      g.fillRect(w * 0.04, h * 0.18, w * 0.9, h * 0.1);
      g.fillRect(w * 0.04, h * 0.72, w * 0.9, h * 0.1);
      mercStar(g, w * 0.4, h * 0.5, h * 0.2, glow ? '#ffffff' : '#ff3a3a', false);
      mercStar(g, w * 0.7, h * 0.5, h * 0.2, glow ? '#ffffff' : '#ff3a3a', false);
      if (!glow) { g.strokeStyle = '#0c0000'; g.lineWidth = 5; g.strokeRect(0, 0, w, h); }
    },
    head: (glow) => (g, w, h) => {
      g.fillStyle = glow ? '#000' : '#14171b'; g.fillRect(0, 0, w, h);
      g.strokeStyle = glow ? '#fff' : '#e6eef6'; g.lineWidth = h * 0.12;
      g.beginPath(); g.moveTo(w * 0.05, h * 0.25); g.lineTo(w * 0.85, h * 0.18); g.lineTo(w * 0.9, h * 0.7); g.stroke();
      g.fillStyle = glow ? '#fff' : '#cfd8e0';
      g.beginPath(); g.arc(w * 0.35, h * 0.58, h * 0.2, 0, 7); g.fill();
      g.beginPath(); g.arc(w * 0.6, h * 0.58, h * 0.2, 0, 7); g.fill();
    },
  });
}

// the grille: a black panel with chrome rim, slats, the big star in its middle
function mercGrille(dc, pal, atlas, ff, y0, y1, hw, hwTop) {
  const gr = rpoly([[-hw, y0], [hw, y0], [hwTop, y1], [-hwTop, y1]], 0.04);
  pal.add(dc.front(grow(gr, 0.016), { offset: 0.004, minFacing: -0.1, ...ff }).pal('chrome'));
  pal.add(dc.front(gr, { offset: 0.0055, minFacing: -0.1, ...ff }).pal('gloss'));
  const slats = [];
  for (let y = y0 + 0.04; y < y1 - 0.02; y += 0.045) slats.push(...stroke([[-hw + 0.04, y], [hw - 0.04, y]], 0.006));
  pal.add(dc.front(slats, { offset: 0.0065, minFacing: -0.1, ...ff }).pal('chrome'));
  const c = (y0 + y1) / 2, r = (y1 - y0) * 0.36;
  atlas.add(dc.front(rect(-r, c - r, r, c + r), { offset: 0.008, minFacing: -0.1, ...ff }).uvRect(A_STAR));
}

export function buildMercE() {
  const D = ED, HZ = D.wheelbase / 2, ZF = -HZ - 0.95, ZR = HZ + 1.04;
  const body = buildBody({
    top: [[ZF, 0.52], [ZF + 0.006, 0.64, 0.03], [ZF + 0.05, 0.73, 0.04], [ZF + 0.22, 0.79, 0.12], [-1.15, 0.9, 0.25], [-0.86, 0.935, 0.06],
      [-0.1, 1.43, 0.3], [0.5, 1.468, 0.65], [1.1, 1.41, 0.25], [1.75, 1.08, 0.08], [2.3, 1.05, 0.15], [ZR - 0.03, 1.035, 0.02],
      [ZR - 0.006, 0.68, 0.03], [ZR, 0.52]],
    bottom: [[ZF, 0.52], [ZF + 0.006, 0.37, 0.03], [ZF + 0.12, 0.2, 0.05], [-1.7, 0.16, 0.1], [1.9, 0.17, 0.1], [2.3, 0.29, 0.05], [ZR - 0.008, 0.4, 0.03], [ZR, 0.52]],
    w: [[ZF, 0.8], [ZF + 0.3, 0.9], [-1.4, 0.935], [0, 0.94], [1.4, 0.94], [2.2, 0.915], [ZR, 0.86]],
    yWaist: 0.76, tuck: 0.06, ySill: 0.18,
    yBelt: [[-0.86, 0.93], [-0.2, 0.95], [1.0, 0.99], [1.8, 1.03], [ZR, 1.03]],
    sh: 0.03, ledge: 0.012, th: 0.44, thc: 0.3,
    rr: [[ZF, 0.07], [-0.86, 0.07], [-0.1, 0.1], [1.75, 0.1], [2.2, 0.07], [ZR, 0.05]],
    rs: 0.06,
    crown: [[ZF, 0.035], [-0.86, 0.045], [-0.1, 0.05], [1.75, 0.045], [2.2, 0.025], [ZR, 0.02]],
    bow: [[ZF, 0.28], [-2.0, 0.18], [-1.48, 0.1], [-0.86, 0.2], [0.1, 0.08], [0.45, 0], [1.3, 0], [2.0, 0.1], [2.3, 0.17], [ZR, 0.24]],
    bowN: [[ZF, 2.6], [-1.48, 2.4], [-0.86, 2.2], [1.3, 2.5], [2.0, 3], [ZR, 3.0]],
  });
  const raw = body.soup, pr = probe(raw);
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: D.wheelRadius, r: 0.4 }, { z: HZ, y: D.wheelRadius, r: 0.4 }], { halfWidth: 0.94 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.9 }, ff = { filter: (v) => v[2] < -1.85 };

  // --- glazing with a chrome surround, a small third window in the C-pillar
  const dlo = rpoly([[-0.8, 0.95], [0.4, 0.975], [1.25, 1.0], [1.7, 1.045], [1.45, 1.18], [1.0, 1.36], [0.4, 1.405], [-0.12, 1.39]], 0.025, 3);
  pal.add(dc.side(grow(dlo, 0.02), { offset: 0.003 }).pal('chrome').sym());
  pal.add(dc.side(grow(dlo, 0.008), { offset: 0.004 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  pal.add(dc.side([rect(0.38, 0.96, 0.45, 1.41), rect(1.32, 1.0, 1.36, 1.26)], { offset: 0.0065 }).pal('gloss').sym());
  const ws = rpoly([[-0.7, -0.84], [0.7, -0.84], [0.6, -0.14], [-0.6, -0.14]], 0.05);
  pal.add(dc.top(grow(ws, 0.016), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(ws, { offset: 0.005, minFacing: 0.25 }));
  const rw = rpoly([[-0.6, 1.12], [0.6, 1.12], [0.66, 1.7], [-0.66, 1.7]], 0.05);
  pal.add(dc.top(grow(rw, 0.016), { offset: 0.003, minFacing: 0.25 }).pal('gloss'));
  glass.add(dc.top(rw, { offset: 0.005, minFacing: 0.25 }));

  // --- lower trim, shut lines, handles
  pal.add(dc.rear(rpoly([[-0.74, 0.22], [0.74, 0.22], [0.68, 0.36], [-0.68, 0.36]], 0.03), { offset: 0.003, minFacing: -0.3, filter: (v) => v[2] > 2.3 && v[1] < 0.42 }).pal('gloss'));
  const lw = 0.008;
  pal.add(dc.side([
    ...stroke([[-0.86, 0.26], [-0.86, 0.93]], lw), ...stroke([[0.42, 0.26], [0.42, 0.97]], lw),
    ...stroke([[1.4, 1.0], [1.36, 0.85], [1.3, 0.72], [1.28, 0.5], [1.28, 0.26]], lw), ...stroke([[-0.86, 0.26], [1.28, 0.26]], lw),
  ], { offset: 0.0055 }).pal('line').sym());
  pal.add(dc.side(stroke([[-2.1, 0.82], [0, 0.84], [2.4, 0.88]], 0.004), { offset: 0.005 }).pal('line').sym());
  pal.add(dc.side(stroke([[-HZ + 0.42, 0.24], [HZ - 0.42, 0.24]], 0.012), { offset: 0.006 }).pal('chrome').sym());
  for (const z of [-0.02, 1.12]) paint.add(blob(0.026, 0.03, 0.17, { p: [pr.sideX(z, 0.88) + 0.005, 0.88, z] }, null, 5, 8).sym());
  pal.add(dc.top(stroke([[0.68, -2.25], [0.76, -0.9]], lw), { offset: 0.0055, minFacing: 0.4 }).pal('line').sym());
  pal.add(dc.top(stroke([[0.68, 1.76], [0.66, 2.45]], lw), { offset: 0.0055, minFacing: 0.4 }).pal('line').sym());

  // --- tail lamps joined by a dark band, the star on the boot lid, plate, chrome strip
  const ty = dc.yaw(28), to = { minFacing: 0.02, origin: [0, 0, 2.45], ...fr };
  tail.add(ty(rpoly([[0.34, 0.86], [0.7, 0.85], [0.95, 0.86], [1.0, 0.92], [0.96, 1.0], [0.7, 1.0], [0.34, 0.97]], 0.02, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  pal.add(dc.rear(rect(-0.36, 0.88, 0.36, 0.96, 0.01), { offset: 0.005, minFacing: 0.05, ...fr }).pal('gloss'));
  reverse.add(ty(rect(0.4, 0.875, 0.56, 0.895, 0.006), { offset: 0.0065, ...to }).sym());
  chmsl.add(dc.top(rect(-0.18, 1.74, 0.18, 1.76), { offset: 0.006, minFacing: 0.25 }));
  atlas.add(dc.rear(rect(-0.06, 0.99, 0.06, 1.11), { offset: 0.007, minFacing: 0.05, ...fr }).uvRect(A_LOGO));
  atlas.add(dc.rear(rect(0.44, 0.7, 0.66, 0.73), { offset: 0.007, ...fr }).uvRect(A_NAME));
  pal.add(dc.rear(rect(-0.5, 0.42, 0.5, 0.435, 0.004), { offset: 0.006, minFacing: 0.05, ...fr }).pal('chrome'));
  const pl = plate([0, 0.73, pr.rearZ(0, 0.73) + 0.008], A_PLATE, { tilt: 0.08 });
  atlas.add(pl.face); pal.add(pl.back);

  // --- front: the grille with the big star, swept lamps, the lower intake
  mercGrille(dc, pal, atlas, ff, 0.46, 0.7, 0.4, 0.37);
  pal.add(dc.front([rpoly([[-0.6, 0.22], [0.6, 0.22], [0.52, 0.36], [-0.52, 0.36]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('gloss'));
  pal.add(dc.front([rect(-0.8, 0.26, -0.64, 0.4, 0.02), rect(0.64, 0.26, 0.8, 0.4, 0.02)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('gloss'));
  const hy = frontYaw(32, -2.2);
  head.add(dc.any(hy)(rpoly([[-0.9, 0.62], [-0.46, 0.6], [-0.42, 0.66], [-0.5, 0.73], [-0.86, 0.74]], 0.02), { offset: 0.005, minFacing: 0.03, box: [-0.42, 0.6, -0.9, 0.74], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.34, pr.frontZ(0, 0.34) - 0.01], A_PLATE, { front: true, tilt: 0.04 });
  atlas.add(fp.face); pal.add(fp.back);

  const mx = pr.sideX(-0.6, 1.0);
  paint.add(blob(0.21, 0.12, 0.09, { p: [mx + 0.1, 1.03, -0.6] }, null, 3.5).sym());
  pal.add(box(0.07, 0.03, 0.06, { p: [mx + 0.01, 0.99, -0.6] }, 'gloss').sym());
  paint.add(blob(0.04, 0.05, 0.13, { p: [0, pr.topY(0, 1.05) + 0.015, 1.05] }, null, 2.5, 8));

  const wheel = { soup: buildWheel({ R: D.wheelRadius, width: 0.245, rimR: 0.241, style: 'spoke5' }) };
  const car = assembleCar({ id: 'merce', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas },
    tex: { ...mercLamps(), atlas: mercAtlas('E 300 e', '714 MBE') }, wheel });
  tintGlass(car, 'merce', { color: 0x1a2026, metalness: 0.85, roughness: 0.04 });
  return tintPaint(car, 'merce', 0x16171a, { metalness: 0.7, roughness: 0.3 });
}

// ======================================================================== Mercedes-Benz GLC (X254, 2022-)
// real car: 4716 x 1890 x 1640 mm, wheelbase 2888, track 1630, 235/55 R19. A rounded SUV: the grille with the star
// standing upright, black arch edges, a roof sloping into a raked tailgate, slim tail lamps.
const GD = { length: 4.716, width: 1.89, height: 1.64, wheelbase: 2.888, track: 1.63, wheelRadius: 0.369 };

export function buildMercGLC() {
  const D = GD, HZ = D.wheelbase / 2, ZF = -HZ - 0.88, ZR = HZ + 0.95;
  const body = buildBody({
    top: [[ZF, 0.56], [ZF + 0.006, 0.7, 0.03], [ZF + 0.04, 0.82, 0.04], [ZF + 0.14, 0.92, 0.06], [-1.95, 0.98, 0.1], [-1.15, 1.07, 0.08], [-0.1, 1.57, 0.25],
      [0.5, 1.64, 0.8], [1.7, 1.56, 0.1], [1.92, 1.52, 0.02], [2.2, 1.2, 0.05], [2.34, 1.05, 0.05], [2.37, 0.82, 0.02], [ZR - 0.006, 0.74, 0.02], [ZR, 0.58]],
    bottom: [[ZF, 0.56], [ZF + 0.006, 0.42, 0.03], [ZF + 0.12, 0.28, 0.05], [-1.85, 0.21, 0.1], [1.9, 0.22, 0.1], [2.2, 0.34, 0.05], [ZR - 0.008, 0.44, 0.03], [ZR, 0.58]],
    w: [[ZF, 0.86], [-1.95, 0.92], [-1.44, 0.943], [0, 0.945], [1.44, 0.944], [2.05, 0.925], [ZR, 0.88]],
    yWaist: 0.82, tuck: 0.07, ySill: 0.22,
    yBelt: [[-1.15, 1.05], [-0.4, 1.07], [1.0, 1.1], [1.9, 1.15], [ZR, 1.15]],
    sh: 0.03, ledge: 0.013, th: 0.42, thc: 0.28,
    rr: [[ZF, 0.06], [-1.15, 0.07], [-0.1, 0.11], [1.7, 0.1], [2.1, 0.08], [ZR, 0.05]],
    rs: 0.07,
    crown: [[ZF, 0.03], [-1.15, 0.035], [-0.1, 0.05], [1.7, 0.045], [2.1, 0.03], [ZR, 0.02]],
    bow: [[ZF, 0.26], [-1.95, 0.17], [-1.6, 0.1], [-1.15, 0.2], [-0.1, 0.1], [0.1, 0], [1.3, 0], [1.9, 0.1], [2.1, 0.17], [ZR, 0.21]],
    bowN: [[ZF, 3.0], [-1.6, 2.5], [-1.15, 2.2], [1.3, 2.5], [1.9, 3], [ZR, 3.4]],
  });
  const raw = body.soup, pr = probe(raw);
  const AY = D.wheelRadius, AR = 0.445;
  const { soup: shell, liner } = cutArches(raw, [{ z: -HZ, y: AY, r: AR }, { z: HZ, y: AY, r: AR }], { halfWidth: 0.945 });
  const dc = decals(shell);
  const paint = new Soup().add(shell), glass = new Soup(), pal = new Soup().add(liner);
  const tail = new Soup(), reverse = new Soup(), head = new Soup(), atlas = new Soup(), chmsl = new Soup();
  const fr = { filter: (v) => v[2] > 1.8 }, ff = { filter: (v) => v[2] < -1.75 };

  // --- glazing in a chrome line, black pillars, the raked tailgate glass
  const dlo = rpoly([[-1.0, 1.08], [0.3, 1.1], [1.3, 1.13], [1.85, 1.18], [1.72, 1.32], [1.2, 1.47], [0.5, 1.51], [-0.1, 1.48]], 0.03, 3);
  pal.add(dc.side(grow(dlo, 0.02), { offset: 0.003 }).pal('chrome').sym());
  pal.add(dc.side(grow(dlo, 0.008), { offset: 0.004 }).pal('gloss').sym());
  glass.add(dc.side(dlo, { offset: 0.005 }).sym());
  pal.add(dc.side([rect(0.26, 1.09, 0.33, 1.515), rect(1.3, 1.13, 1.37, 1.48)], { offset: 0.0065 }).pal('gloss').sym());
  const ws = rpoly([[-0.78, 1.09], [0.78, 1.09], [0.58, 1.52], [-0.58, 1.52]], 0.05);
  pal.add(dc.front(grow(ws, 0.014), { offset: 0.003 }).pal('gloss'));
  glass.add(dc.front(ws, { offset: 0.005 }));
  const rw = rpoly([[-0.62, 1.2], [0.62, 1.2], [0.52, 1.47], [-0.52, 1.47]], 0.05);
  pal.add(dc.rear(grow(rw, 0.014), { offset: 0.003, ...fr }).pal('gloss'));
  glass.add(dc.rear(rw, { offset: 0.007, ...fr }));

  // --- black sills, a chrome skid plate at each end
  pal.add(dc.side([rect(-HZ + 0.42, 0.2, HZ - 0.42, 0.34)], { offset: 0.003, minFacing: 0.12 }).pal('plastic').sym());
  pal.add(dc.rear(rect(-1, 0.3, 1, 0.56), { offset: 0.003, minFacing: -0.3, filter: (v) => v[2] > 2.1 && v[1] < 0.58 }).pal('gloss'));
  pal.add(dc.rear(rect(-0.5, 0.34, 0.5, 0.39, 0.01), { offset: 0.005, minFacing: -0.3, filter: (v) => v[2] > 2.1 }).pal('chrome'));
  pal.add(dc.front(rect(-0.5, 0.3, 0.5, 0.35, 0.01), { offset: 0.005, minFacing: -0.3, ...ff }).pal('chrome'));
  const lw = 0.008;
  pal.add(dc.side([
    ...stroke([[-0.98, 0.4], [-0.98, 1.07]], lw), ...stroke([[0.29, 0.4], [0.29, 1.1]], lw),
    ...stroke([[1.35, 1.14], [1.33, 1.0], [1.24, 0.9], [1.08, 0.86], [0.9, 0.6], [0.9, 0.4]], lw), ...stroke([[-0.98, 0.4], [0.9, 0.4]], lw),
  ], { offset: 0.0055 }).pal('line').sym());
  for (const z of [0.05, 1.18]) paint.add(blob(0.026, 0.032, 0.17, { p: [pr.sideX(z, 1.0) + 0.005, 1.0, z] }, null, 5, 8).sym());
  pal.add(dc.top(stroke([[0.74, -2.2], [0.82, -1.18]], lw), { offset: 0.0055, minFacing: 0.4 }).pal('line').sym());
  pal.add(dc.rear([...stroke([[0.7, 1.15], [0.72, 0.7]], lw), ...stroke([[-0.72, 0.7], [0.72, 0.7]], lw)], { offset: 0.0055, ...fr }).pal('line').sym());

  // --- slim tail lamps reaching into the tailgate, the star, the GLC name, plate
  const ty = dc.yaw(30), to = { minFacing: 0.02, origin: [0, 0, 2.3], ...fr };
  tail.add(ty(rpoly([[0.42, 0.98], [0.78, 0.97], [0.93, 0.96], [0.95, 1.0], [0.92, 1.07], [0.72, 1.08], [0.42, 1.06]], 0.02, 3), { offset: 0.005, ...to }));
  tail.add(tail.mirrored());
  reverse.add(ty(rect(0.46, 0.985, 0.6, 1.0, 0.004), { offset: 0.0065, ...to }).sym());
  chmsl.add(dc.rear(rect(-0.25, 1.48, 0.25, 1.495, 0.004), { offset: 0.004, minFacing: 0.2, ...fr }));
  atlas.add(dc.rear(rect(-0.07, 0.95, 0.07, 1.09), { offset: 0.007, minFacing: 0.05, ...fr }).uvRect(A_LOGO));
  atlas.add(dc.rear(rect(0.44, 0.78, 0.68, 0.81), { offset: 0.007, ...fr }).uvRect(A_NAME));
  const pl = plate([0, 0.8, pr.rearZ(0, 0.8) + 0.008], A_PLATE, { tilt: 0.05 });
  atlas.add(pl.face); pal.add(pl.back);
  pal.add(rearWiper(pr, 0.0, 1.45, 0.32, 1.41));

  // --- front: the upright grille with the big star, lamps with the light strips, the lower intake
  mercGrille(dc, pal, atlas, ff, 0.56, 0.86, 0.42, 0.4);
  pal.add(dc.front([rpoly([[-0.56, 0.36], [0.56, 0.36], [0.5, 0.5], [-0.5, 0.5]], 0.03)], { offset: 0.004, minFacing: -0.3, ...ff }).pal('gloss'));
  const hy = frontYaw(30, -2.15);
  head.add(dc.any(hy)(rpoly([[-0.92, 0.79], [-0.47, 0.77], [-0.44, 0.83], [-0.5, 0.88], [-0.9, 0.89]], 0.015), { offset: 0.005, minFacing: 0.03, box: [-0.44, 0.77, -0.92, 0.89], ...ff }));
  head.add(head.mirrored());
  const fp = plate([0, 0.44, pr.frontZ(0, 0.44) - 0.01], A_PLATE, { front: true, tilt: 0.06 });
  atlas.add(fp.face); pal.add(fp.back);

  const mx = pr.sideX(-0.86, 1.12);
  paint.add(blob(0.23, 0.13, 0.1, { p: [mx + 0.1, 1.15, -0.86] }, null, 3.5).sym());
  pal.add(box(0.07, 0.03, 0.06, { p: [mx + 0.01, 1.105, -0.86] }, 'gloss').sym());
  pal.add(blob(0.05, 0.07, 0.17, { p: [0, pr.topY(0, 1.6) + 0.022, 1.6] }, 'gloss', 2.5, 8));

  const wheel = { soup: buildWheel({ R: D.wheelRadius, width: 0.235, rimR: 0.241, style: 'spoke5' }) };
  const car = assembleCar({ id: 'mercglc', dims: D, parts: { paint, glass, pal, tail, chmsl, reverse, head, atlas },
    tex: { ...mercLamps(), atlas: mercAtlas('GLC', '377 GLC') }, wheel });
  tintGlass(car, 'mercglc', { color: 0x1a2026, metalness: 0.85, roughness: 0.04 });
  return tintPaint(car, 'mercglc', 0xb3b7bc, { metalness: 0.7, roughness: 0.3 });
}
