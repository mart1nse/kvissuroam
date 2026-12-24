// Ford Escort Mk2 RS as a historic rally car (1975 to 1980, Group 4), the car Finland's rally heroes of the 1970s drove: 3.98 m long, 1.60 wide
// (1.72 over its bubble arches), 1.38 high, wheelbase 2.40, two doors, round lamps in a flat black grille with four big ones on a bar before it.
import { classic, flare, slab, box, cyl, blob, tube, lathe, fromGeo, planLine, sweep, Soup, CELL, THREE } from './classic.js';
import { decals } from '../kit.js';

// Eight straight spokes round a flat hub, the rally and street wheel of the day (the Escort's, the AE86's): a tyre, a rim and one drawn face.
// (the kit's own spoke face rounds each window with 48 points, 4,500 triangles a wheel; this one is 1,900 and is put on with rewheel)
export function eightSpoke({ R, width, rimR, pal, lip = pal, hub = 'plastic', nuts = 4, dish = 0.3, spoke = 0.017, r1 = 0.4, r2 = 0.87 }) {
  const s = new Soup(), hw = width / 2, sh = R - rimR, f = rimR - 0.012, sp = new THREE.Shape();
  s.add(lathe([[rimR - 0.006, -hw * 0.8], [rimR + sh * 0.4, -hw], [R - 0.016, -hw * 0.93], [R, -hw * 0.7], [R, hw * 0.7],
    [R - 0.016, hw * 0.93], [rimR + sh * 0.4, hw], [rimR - 0.004, hw * 0.84]], 'rubber', 34));
  s.add(lathe([[rimR - 0.012, hw * 0.7], [rimR - 0.012, -hw * 0.6]], 'darkalloy', 20));
  s.add(fromGeo(new THREE.CircleGeometry(rimR - 0.01, 20), { p: [-hw * 0.4, 0, 0], r: [0, Math.PI / 2, 0] }, 'well'));
  s.add(lathe([[rimR + 0.006, hw * 0.84], [rimR + 0.002, hw * 0.93], [rimR - 0.012, hw * 0.9], [f - 0.006, hw * 0.6]], lip, 34));
  s.add(cyl(rimR * 0.66, rimR * 0.66, 0.02, 20, { r: [0, 0, Math.PI / 2] }, 'disc'));
  sp.absarc(0, 0, f, 0, Math.PI * 2, false);
  for (let i = 0; i < 8; i++) {
    const m = (i + 0.5) * Math.PI / 4, h = (r, w) => Math.PI / 8 - Math.asin(w / r), at = (r, a) => [r * f * Math.cos(m + a), r * f * Math.sin(m + a)];
    const a1 = h(r1 * f, spoke * 1.05), a2 = h(r2 * f, spoke), k0 = r1 + 0.06, k1 = r2 - 0.09, b0 = h(k0 * f, spoke), b1 = h(k1 * f, spoke);
    const p = [at(r1, -a1 * 0.5), at(r1, a1 * 0.5), at(k0, b0), at(k1, b1), at(r2, a2 * 0.62), at(r2 + 0.01, 0), at(r2, -a2 * 0.62), at(k1, -b1), at(k0, -b0)];
    sp.holes.push(new THREE.Path(p.map((q) => new THREE.Vector2(...q))));
  }
  const g = new THREE.ExtrudeGeometry(sp, { depth: 0.026, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 1, curveSegments: 16 }); g.rotateY(Math.PI / 2);
  const face = fromGeo(g, null, pal), q = new Soup(), x0 = hw * dish, x1 = hw * 0.6;
  for (let i = 0; i < face.p.length; i += 9) {      // (its back is never seen)
    if (face.n[i] < -0.9 && face.n[i + 3] < -0.9) continue;
    for (let j = i; j < i + 9; j += 3) {
      const y = face.p[j + 1], z = face.p[j + 2], t = Math.min(1, Math.hypot(y, z) / f);
      q.p.push(face.p[j] - 0.013 + x0 + (x1 - x0) * t ** 1.6, y, z); q.n.push(face.n[j], face.n[j + 1], face.n[j + 2]);
    }
  }
  s.add(q.pal(pal), lathe([[f * 0.2, x0], [f * 0.18, x0 + 0.03], [f * 0.13, x0 + 0.038], [0.001, x0 + 0.04]], hub, 14));
  for (let i = 0; i < nuts; i++) {
    const a = (i + 0.5) * Math.PI * 2 / nuts;
    s.add(cyl(0.01, 0.01, 0.02, 6, { p: [x0 + 0.02, Math.sin(a) * f * 0.3, Math.cos(a) * f * 0.3], r: [0, 0, -Math.PI / 2] }, 'steel'));
  }
  return s;
}
// other wheels for a car that classic() has built
export function rewheel(car, soup, soupF = soup) {
  const rear = soup.toGeometry(), front = soupF === soup ? rear : soupF.toGeometry();
  for (const [k, { spin }] of Object.entries(car.wheels)) {
    const m = spin.children[0], f = k[0] === 'f';
    car.triangles += (f ? soupF : soup).tris - m.geometry.attributes.position.count / 3; m.geometry = f ? front : rear;
  }
  return car;
}

// a colour of the car's own: painted into the picture's place for tail lamps, which this car has plain
const BLUE = (() => { const [a, b, c, d] = CELL.tail.uv, u = (c - a) * 0.3, v = (d - b) * 0.3; return [a + u, b + v, c - u, d - v]; })();
const AF = 0.335, AY = 0.31, R0 = 0.3;

// one of the four big lamps on the bar: a black shell, a bright rim, ribbed glass
function bigLamp(x, y, z, r) {
  const move = new THREE.Matrix4().makeTranslation(x, y, z), turn = new THREE.Matrix4().makeRotationY(Math.PI / 2), pal = new Soup();
  pal.add(lathe([[r * 0.93, 0.012], [r, 0.016], [r * 1.05, 0.004], [r * 1.05, -0.014]], 'chrome', 22));
  pal.add(lathe([[r * 1.04, -0.012], [r * 0.98, -0.045], [r * 0.7, -0.08], [0.001, -0.095]], 'plastic', 18));
  return { pal: pal.xform(turn).xform(move), glass: fromGeo(new THREE.CircleGeometry(r * 0.95, 20), { p: [x, y, z - 0.011], r: [0, Math.PI, 0] }).uvRect(CELL.round.uv) };
}

export const buildEscort2 = () => rewheel(classic({
  id: 'escort2',
  dims: { length: 3.98, width: 1.72, height: 1.38, wheelbase: 2.4, track: 1.42, wheelRadius: R0 }, fo: 0.71,
  body: (F, R) => ({
    ds: 0.075, dzMax: 0.17,
    top: [[F, 0.58], [F + 0.012, 0.7], [F + 0.03, 0.795, 0.03], [F + 0.3, 0.835, 0.2], [-0.76, 0.915, 0.1], [-0.7, 0.93, 0.02], [-0.2, 1.33, 0.12], [0.2, 1.38, 0.4], [0.88, 1.34, 0.14],
      [1.36, 0.985, 0.05], [1.45, 0.965, 0.05], [R - 0.06, 0.93, 0.03], [R - 0.012, 0.8, 0.03], [R, 0.62]],
    bottom: [[F, 0.58], [F + 0.02, 0.32, 0.03], [F + 0.1, 0.24, 0.04], [-1.2, 0.2, 0.1], [1.2, 0.2, 0.1], [R - 0.12, 0.3, 0.05], [R - 0.012, 0.36, 0.03], [R, 0.62]],
    w: [[F, 0.735], [F + 0.25, 0.765], [-0.9, 0.785], [0, 0.79], [1.0, 0.785], [R - 0.25, 0.76], [R, 0.735]],
    yWaist: 0.72, tuck: 0.05, ySill: 0.2, yBelt: [[F, 0.8], [-0.7, 0.9], [0.4, 0.915], [1.3, 0.93], [R, 0.9]], sh: 0.022, th: 0.36, thc: 0.1, rs: 0.04,
    rr: [[F, 0.03], [-0.7, 0.035], [-0.2, 0.06], [0.8, 0.065], [1.4, 0.04], [R, 0.03]], crown: [[F, 0.015], [-0.7, 0.03], [0, 0.03], [1.3, 0.025], [R, 0.015]],
    bow: [[F, 0.05], [F + 0.3, 0.04], [-0.7, 0.1], [-0.2, 0.05], [0, 0], [0.6, 0], [1.1, 0.04], [R - 0.3, 0.04], [R, 0.05]], bowN: [[F, 4], [-0.6, 2.4], [1, 2.4], [R, 4]],
  }),
  arch: { f: AF, y: AY },
  side: [[[-0.52, 0.945], [0.36, 0.955], [0.36, 1.295], [-0.06, 1.283]], [[0.43, 0.955], [1.06, 0.97], [0.81, 1.27], [0.43, 1.3]]],
  ws: [0.65, -0.665, 0.545, -0.2], rw: [0.5, 0.92, 0.575, 1.3], frame: 'gloss',
  lines: [[[-0.72, 0.26], [-0.72, 0.7], [-0.62, 0.93]], [[0.395, 0.26], [0.395, 0.95]], [[-0.72, 0.26], [0.395, 0.26]]],
  linesTop: [[[0.68, -1.83], [0.69, -0.76]], [[0, -0.76], [0.69, -0.76]], [[0.64, 1.44], [0.66, 2.04]], [[0, 1.44], [0.64, 1.44]]],
  linesRear: [[[0.66, 0.9], [0.62, 0.62]], [[0, 0.62], [0.62, 0.62]]],
  handles: [[0.26, 0.855]], handlePal: 'plastic', gutter: null,
  grille: { poly: [[-0.67, 0.585], [0.67, 0.585], [0.67, 0.765], [-0.67, 0.765]], art: true },
  heads: [{ x: 0.565, y: 0.675, r: 0.082 }],
  frontBits: [['amber', [[0.5, 0.37], [0.64, 0.37], [0.64, 0.415], [0.5, 0.415]]], ['gloss', [[0, 0.3], [0.42, 0.3], [0.42, 0.365], [0, 0.365]]]],
  tails: [['gloss', [[0.36, 0.63], [0.72, 0.63], [0.72, 0.775], [0.36, 0.775]]],
    ['amber', [[0.615, 0.642], [0.71, 0.642], [0.71, 0.763], [0.615, 0.763]]], ['reflector', [[0.46, 0.642], [0.61, 0.642], [0.61, 0.763], [0.46, 0.763]]],
    ['lens', [[0.372, 0.642], [0.455, 0.642], [0.455, 0.763], [0.372, 0.763]]]],
  plate: { f: 0.45, fo: 0.02, r: 0.69, text: 'ESC-010', black: true, w: 0.4 }, mirror: { y: 0.93, z: -0.5, w: 0.13, h: 0.085, out: 0.08, c: 'plastic' }, pipes: [[0.42, 0.275, 0.028]],
  name: { at: [0.34, 0.8, 0.64, 0.856] },
  art: {
    grille: (g, w, h) => { g.fillStyle = '#0c0d0e'; g.fillRect(0, 0, w, h); g.fillStyle = '#232527'; for (let i = 0; i < 9; i++) g.fillRect(0, h * (i + 0.35) / 9, w, h * 0.035); },
    tail: (g, w, h) => { g.fillStyle = '#123c93'; g.fillRect(0, 0, w, h); },
    name: (g, w, h) => {
      g.fillStyle = '#101114'; g.font = `bold ${h * 0.74}px Arial, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ESCORT RS', w / 2, h / 2, w * 0.96);
    },
  },
  wheel: { style: 'steel', holes: 0, cap: null },
  paint: 0xeeeeea,
  extra({ paint, pal, atlas, pr, raw, shell, F, R, HZ }) {
    // the bubble arches, and two stripes along the flank that go over them
    const fl = new Soup();
    for (const z of [-HZ, HZ]) fl.add(flare(pr, z, AY, AF - 0.004, { r1: AF + 0.12, out: 0.075, a0: -14, a1: 194, n: 24 }));
    paint.add(fl);
    // (dark inside each arch's lip: the liner begins at the flank, 5 cm further in)
    for (const z of [-HZ, HZ]) {
      const g = new THREE.LatheGeometry([new THREE.Vector2(AF - 0.003, 0.84), new THREE.Vector2(AF - 0.003, 0.74)], 26, Math.PI * 0.945, Math.PI * 1.11);
      g.rotateZ(-Math.PI / 2); pal.add(fromGeo(g, { p: [0, AY, z] }, 'well').sym());
    }
    const dc = decals(new Soup().add(shell, fl));
    const run = (a, b) => [[F + 0.07, 0.655 + b], [F + 0.07, 0.655 + a], [-0.6, 0.735 + a], [R - 0.07, 0.755 + a], [R - 0.07, 0.755 + b], [-0.6, 0.735 + b]];
    for (const p of [run(0, 0.075), run(-0.034, -0.016)]) atlas.add(dc.side(p, { offset: 0.004 }).uvRect(BLUE).sym());
    // the drip rail, from one screen over the doors to the other
    const rail = [[-0.575, 0.95], [-0.5, 1.01], [-0.17, 1.285], [0, 1.315], [0.4, 1.33], [0.8, 1.305], [0.9, 1.25], [1.17, 0.99]];
    pal.add(tube(rail.map(([z, y]) => [pr.sideX(z, y) + 0.002, y, z]), 0.007, null, 'plastic', 5).sym());
    // a quarter bumper at each corner
    for (const [dir, y, zc] of [[-1, 0.515, -1], [1, 0.52, 1]]) {
      const ln = planLine(raw, y, zc, dir, 28, 86, 70), end = dir < 0 ? F : R, s0 = ln.where((p) => p.x - 0.47);
      const s1 = ln.where((p) => dir * (end - dir * 0.3 - p.z));
      pal.add(sweep(ln, y, [[-0.01, -0.04], [0.03, -0.036], [0.048, -0.02], [0.052, 0], [0.048, 0.02], [0.03, 0.036], [-0.01, 0.04]], {
        s0, s1, n: 14, taper: (u) => Math.min(1, u / 0.06 + 0.2, (1 - u) / 0.06 + 0.2) }).pal('chrome').sym());
    }
    // the bar and its four lamps, the plate that guards the sump
    const zl = pr.frontZ(0, 0.6) - 0.115;
    pal.add(cyl(0.012, 0.012, 0.9, 8, { p: [0, 0.53, zl + 0.045], r: [0, 0, Math.PI / 2] }, 'plastic'));
    pal.add(box(0.7, 0.012, 0.34, { p: [0, 0.225, F + 0.22], r: [0.25, 0, 0] }, 'steel'));
    for (const x of [-0.345, -0.115, 0.115, 0.345]) { const l = bigLamp(x, 0.635, zl, 0.1); pal.add(l.pal); atlas.add(l.glass); }
    pal.add(box(0.02, 0.03, 0.14, { p: [0.23, 0.53, zl + 0.1] }, 'plastic').sym());
    // the black lip on the boot, the bonnet's pins, the roof's air scoop, mud flaps in all four arches
    pal.add(slab([[R - 0.2, 0.932], [R - 0.045, 0.966], [R - 0.026, 0.96], [R - 0.045, 0.912]], 0, 1.26, 'plastic', 0.008));
    pal.add(cyl(0.018, 0.018, 0.02, 10, { p: [0.5, pr.topY(0.5, F + 0.14) + 0.006, F + 0.14] }, 'plastic').sym());
    pal.add(blob(0.28, 0.04, 0.16, { p: [0, pr.topY(0, 0.0) + 0.006, 0.0], r: [0.06, 0, 0] }, 'plastic', 4, 5));
    for (const z of [-HZ, HZ]) pal.add(box(0.2, 0.24, 0.008, { p: [0.71, 0.2, z + AF - 0.012], r: [0.05, 0, 0] }, 'rubber').sym());
  },
}), eightSpoke({ R: R0, width: 0.2, rimR: 0.178, pal: 'gold' }));
