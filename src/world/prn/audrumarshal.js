// The Audru circuit's marshal posts and their LED flag panels (Martin 9 Dec 2026: "if possible research the locations and
// look of marshal posts including flag led screens").
//
// Where they stand: read off the Land Board's air photo (0.125 m a pixel) and its 2023 and 2024 oblique photos, and
// Martin's onboard lap of 19 Oct 2025. Every post stands just behind the outer barrier where a barrier run ends or two
// runs overlap (the marshals' way out to the track), ten round the lap: on the pit wall's end, by the pit exit before the
// hairpin, at the gap after the hairpin, outside the left-hander after the cones (a red hut), outside the bottom bend,
// outside the fast right-hander before the back straight (a red hut with the marshals' car beside it), at the end of the
// back straight, at the old service road before the twisty part (the onboard shows its panel: a black square on a pole
// over a little flat-roofed shelter), at the end of the tyre wall before the second to last corner, and at the barrier's
// end by the last corner.
// How they look: a small hut on a concrete pad, walls red as on the photos (kept past the pastel rule) to shoulder height towards
// the track and a window band over that, a flat dark roof; or (posts 1 and 8, as the onboard shows them) an open shelter
// of grey steel, a flat roof with a red edge on four posts over a low red back panel. Beside each a steel pole with the flag panel facing the
// cars as they come (a black housing, a face of LEDs).
// The panels (FIA standard 3504, light panels: a matrix of LEDs showing the flag colours, dark when nothing is shown) are
// green all the time (Martin 9 Dec 2026: "green all the time, except when there is hazard an dit is yellow"): a car
// stopped on the circuit makes the post before it flash yellow. Checked four times a second from the cars' positions; a panel's
// colour is written only when it changes.
//
// Light: the huts and poles go into the circuit's one mesh of plain colours (audru.js), the panels' faces are one
// instanced mesh of ten with one 128 px picture. Built with the circuit as the car comes; nothing else loads.
import * as THREE from 'three';
import { keepColour } from '../pastel.js';
import { createLay, pageMaterial } from './blend.js';

// [x, z] in the game's frame (x = E - 526300, z = 6473800 - N), where the photos show each post
export const POSTS = [
  [-216.7, -8.5, 'open'],   // 1: the pit wall's end, where the steel rail begins (the onboard: an open shelter there)
  [-213.8, -58.2],     // 2: by the pit exit before the hairpin
  [-323.7, 81.1],      // 3: the gap in the barrier on the straight after the hairpin
  [-89.0, 399.8],      // 4: outside the left-hander after the cones: a red hut
  [148.3, 565.4],      // 5: outside the bottom bend
  [310.7, 300.2],      // 6: outside the fast right-hander: a red hut, the marshals' car beside it
  [288.5, -40.0],      // 7: the end of the back straight, at the barrier's end
  [-25.1, -40.9, 'open'],   // 8: at the old service road before the twisty part (the onboard: an open shelter, the panel on its pole)
  [184.8, 214.0],      // 9: the tyre wall's end before the second to last corner
  [117.5, 301.5],      // 10: the barrier's end by the last corner
];

const HUT_L = 1.9, HUT_D = 1.4, HUT_H = 2.25, SILL = 1.05, LINTEL = 1.95;   // m: along the track, deep, tall; the window band
const POLE_H = 3.55, PANEL_W = 0.98, PANEL_H = 0.9, PANEL_T = 0.14, PANEL_Y = 3.0;  // m: the pole, the panel's housing and its middle
const CLEAR = 1.9;                   // m from a barrier's line to the hut's middle, when the photo has it standing on the line
// (the huts' red kept as the photos show it, past src/world/pastel.js: Martin 9 Dec 2026, "perhaps indeed add a bit more
// color to the huts")
export const HUT = 0x9a6065, ROOF = 0x3d3f46, PAD = 0xa9a69f, FRAME = 0xe9e6df, POLE = 0x8d929b, HOUSING = 0x1f2025;
// the huts are board walls (Martin 9 Dec 2026: "somethign in the middle, a bit less red ... liek they are done from wood
// planks"): a few tones of it plank by plank, darker gaps between. Then: "add a bit off brownish purpleish hue to the red ...
// general hue can be taken down by a notch, but also darken the walls just a tad", then "mute the color more and add a
// bit more brown/purple": a muted brown-mauve
const shade = (hex, k) => { const c = (v) => Math.max(0, Math.min(255, Math.round(v * k))); return (c(hex >> 16) << 16) | (c((hex >> 8) & 255) << 8) | c(hex & 255); };
const PLANK_TONES = [0.9, 0.95, 1.0, 1.0, 1.05, 0.97].map((k) => shade(HUT, k)), GAP = shade(HUT, 0.55);
const PLANK = 0.15, PLANK_GAP = 0.016, PLANK_OUT = 0.008;    // m: a board's height with its gap, the gap, how far a board stands off the wall
keepColour(HUT, GAP, ...PLANK_TONES);
const OFF = new THREE.Color(0x3a3d45), YELLOW = new THREE.Color(0xffe066), YELLOW_DIM = new THREE.Color(0xa08a3c), GREEN = new THREE.Color(0x63e398);
const STILL_V = 2.0, STILL_T = 2.0, NEAR_LAP = 16;     // m/s under which a car counts as stopped, s it must stay so, m off the lap's middle past its half width

// where each post goes and how it turns. P, HW: the lap's points and half widths; walls: the barriers' lines ({pts})
export function placePosts(P, HW, walls) {
  const N = P.length;
  const nearestLap = (x, z) => { let bi = 0, bd = 1e18; for (let i = 0; i < N; i++) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } } return bi; };
  return POSTS.map(([x0, z0, kind = 'hut'], n) => {
    let x = x0, z = z0;
    const li = nearestLap(x, z), tp = P[li];
    // a barrier through the spot: the hut behind it, away from the track
    let best = 1e9, foot = null;
    for (const w of walls) for (let j = 0; j + 1 < w.pts.length; j++) {
      const a = w.pts[j], b = w.pts[j + 1], dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz;
      if (l2 < 1e-4 || l2 > 64) continue;
      const t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / l2)), qx = a[0] + dx * t, qz = a[1] + dz * t, d = Math.hypot(x - qx, z - qz);
      if (d < best) { best = d; foot = [qx, qz, dx, dz]; }
    }
    if (foot && best < CLEAR) {
      const l = Math.hypot(foot[2], foot[3]);
      let nx = -foot[3] / l, nz = foot[2] / l;
      if ((tp[0] - foot[0]) * nx + (tp[1] - foot[1]) * nz > 0) { nx = -nx; nz = -nz; }
      x = foot[0] + nx * CLEAR; z = foot[1] + nz * CLEAR;
    }
    // the hut's open side to the track, its long side along it
    const tx = tp[0] - x, tz = tp[1] - z, yaw = Math.atan2(-tz, tx);          // (the box's +x towards the track: across)
    // the panel faces the cars as they come: towards the lap 80 m back, turned a little off its pole side
    const up = P[(li - 40 + N) % N], ux = up[0] - x, uz = up[1] - z, ul = Math.hypot(ux, uz) || 1;
    const along = [ux / ul, uz / ul];
    // the pole on the side the cars come from, beside the hut
    const sx = -Math.sin(yaw), sz = -Math.cos(yaw);                            // (across the box: along the track)
    const s = sx * along[0] + sz * along[1] > 0 ? 1 : -1;
    const pole = [x + sx * s * (HUT_L / 2 + 0.35), z + sz * s * (HUT_L / 2 + 0.35)];
    const face = Math.atan2(along[0], along[1]);                               // (a plane's +z to the cars)
    return { n: n + 1, kind, x, z, li, yaw, pole, face };
  });
}

// what stops a car: the hut and the pole (world.addSolids boxes)
export function postSolids(posts) {
  const out = [];
  for (const p of posts) {
    p.solids = [{ x: p.x, z: p.z, yaw: p.yaw, hx: HUT_D / 2 + 0.05, hz: HUT_L / 2 + 0.05, removable: true }, { x: p.pole[0], z: p.pole[1], yaw: 0, hx: 0.08, hz: 0.08, removable: true }];
    out.push(...p.solids);      // (the same objects: world.removeSolids takes them away when a car breaks the post)
  }
  return out;
}

// the pads into the circuit's mesh of plain colours: box(x, y0, z, hx, hy, hz, yaw, colour); the huts, roofs, poles and
// housings into the breakable posts' own mesh (kit: hutKit(), each post's stretch of it kept, and its loose parts)
export function postBoxes(posts, box, h, kit = null) {
  const C = (c) => new THREE.Color(c);
  const hut = C(HUT), roof = C(ROOF), pad = C(PAD), frame = C(FRAME), pole = C(POLE), housing = C(HOUSING), dark = C(0x26272c);
  const tones = PLANK_TONES.map(C), gap = C(GAP);
  let seed = 7, box0 = box;
  // a board wall: a dark core, then horizontal boards a little off it both sides, each its own tone (thin side = the wall's thickness)
  const boards = (x, y, z, hx, hy, hz, yaw) => {
    box(x, y, z, hx, hy, hz, yaw, gap, false);      // (the core does not fly: the boards do)
    const thinX = hx < hz;
    for (let b = 0; b < hy - 0.02; b += PLANK) {
      seed = (seed * 1103515245 + 12345) & 0x7fffffff;
      const ph = Math.min(PLANK, hy - b) - PLANK_GAP;
      box(x, y + b + PLANK_GAP / 2, z, thinX ? hx + PLANK_OUT : hx, ph, thinX ? hz : hz + PLANK_OUT, yaw, tones[(seed >> 8) % tones.length]);
    }
  };
  for (const p of posts) {
    box = box0;
    const y0 = Math.min(h(p.x, p.z), h(p.pole[0], p.pole[1])) - 0.05, cs = Math.cos(p.yaw), sn = Math.sin(p.yaw);
    // (a point a across, b along from the hut's middle: +a towards the track)
    const pt = (a, b) => [p.x + a * cs + b * sn, p.z - a * sn + b * cs];
    box(p.x, y0, p.z, HUT_D / 2 + 0.3, kit?.hidden ? 0.15 : 0.17, HUT_L / 2 + 0.45, p.yaw, pad);   // (under the preview's own pad: seen when its post is broken)
    if (kit) { p.y0 = y0 + 0.17; box = (x, y, z, hx, hy, hz, yaw, c, fly = true) => kit.box(p, x, y, z, hx, hy, hz, yaw, c, fly); }
    const f = y0 + 0.17, T = 0.06;
    if (p.kind === 'open') {
      // four steel posts, a flat roof a little over them, a low back panel and a rail along the front
      for (const a of [-1, 1]) for (const e of [-1, 1]) { const c = pt(a * (HUT_D / 2 - 0.05), e * (HUT_L / 2 - 0.05)); box(c[0], f, c[1], 0.04, HUT_H, 0.04, p.yaw, pole); }
      let q = pt(-HUT_D / 2 + 0.05, 0); boards(q[0], f, q[1], 0.025, 1.05, HUT_L / 2 - 0.05, p.yaw);
      q = pt(HUT_D / 2 - 0.05, 0); box(q[0], f + 1.0, q[1], 0.03, 0.05, HUT_L / 2 - 0.05, p.yaw, pole);
      q = pt(0.12, 0); box(q[0], f + HUT_H, q[1], HUT_D / 2 + 0.3, 0.08, HUT_L / 2 + 0.2, p.yaw, frame);
      q = pt(0.12, 0); box(q[0], f + HUT_H - 0.02, q[1], HUT_D / 2 + 0.31, 0.06, HUT_L / 2 + 0.21, p.yaw, hut);     // (a red edge round the roof)
      q = pt(0.12, 0); box(q[0], f + HUT_H - 0.12, q[1], HUT_D / 2 + 0.28, 0.12, HUT_L / 2 + 0.18, p.yaw, pole);
    } else {
      // the back and the two ends, full height; the front to the sill, posts at its corners, the lintel over the window
      let q = pt(-HUT_D / 2 + T, 0); boards(q[0], f, q[1], T, HUT_H, HUT_L / 2 - 2 * T, p.yaw);
      for (const e of [-1, 1]) { q = pt(0, e * (HUT_L / 2 - T)); boards(q[0], f, q[1], HUT_D / 2 - 2 * T, HUT_H, T, p.yaw); }
      q = pt(HUT_D / 2 - T, 0); boards(q[0], f, q[1], T, SILL, HUT_L / 2 - 2 * T, p.yaw);
      boards(q[0], f + LINTEL - 0.03, q[1], T, HUT_H - LINTEL + 0.03, HUT_L / 2 - 2 * T, p.yaw);
      // white corner boards up each corner (a board shed's trim)
      for (const a of [-1, 1]) for (const e of [-1, 1]) { const c = pt(a * (HUT_D / 2 - T), e * (HUT_L / 2 - T)); box(c[0], f, c[1], T + 0.025, HUT_H, T + 0.025, p.yaw, frame); }
      for (const e of [-1, 1]) { const c = pt(HUT_D / 2 - T, e * (HUT_L / 2 - 0.08)); box(c[0], f + SILL, c[1], T + 0.01, LINTEL - SILL, 0.07, p.yaw, frame); }
      q = pt(HUT_D / 2 - T + 0.02, 0); box(q[0], f + SILL - 0.04, q[1], T + 0.06, 0.05, HUT_L / 2, p.yaw, frame);   // (the sill)
      q = pt(-HUT_D / 2 + 2 * T + 0.02, 0); box(q[0], f, q[1], 0.005, HUT_H - 0.05, HUT_L / 2 - 2 * T, p.yaw, dark, false); // (inside, seen through the window)
      q = pt(0.1, 0); box(q[0], f + HUT_H, q[1], HUT_D / 2 + 0.28, 0.1, HUT_L / 2 + 0.18, p.yaw, roof);
    }
    // the pole and the panel's housing (its face: the instanced LEDs)
    box(p.pole[0], y0, p.pole[1], 0.045, POLE_H, 0.045, 0, pole);
    const fx = Math.sin(p.face), fz = Math.cos(p.face);
    box(p.pole[0] + fx * 0.09, y0 + 0.17 + PANEL_Y - PANEL_H / 2 - 0.04, p.pole[1] + fz * 0.09, PANEL_W / 2 + 0.04, PANEL_H + 0.08, PANEL_T / 2, p.face, housing);
  }
}

// a face of LEDs: a 128 px picture of 8 by 8 round lamps in modules, repeated 3 times across a panel (24 lamps across, 22 down)
let dots = null;
function dotsTex() {
  if (dots) return dots;
  // (Martin 9 Dec 2026: "a bit more granularity and texture to the green leds"): 8 x 8 round LEDs a tile, big enough to
  // still read as dots from 15-20 m, in modules of 4 x 4 with a dark seam between, each LED and each module a little
  // brighter or dimmer than its neighbours; repeat 3 = 24 across. Mipmapped, so from afar it averages out (no shimmer).
  const S = 128, n = 8, c = S / n, M = 4 * c, px = new Uint8Array(S * S * 4);
  let seed = 1234567;
  const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return ((seed >> 9) % 1000) / 999; };
  const lvl = Float32Array.from({ length: n * n }, () => 0.8 + 0.2 * rnd()), mod = Float32Array.from({ length: 4 }, () => 0.9 + 0.1 * rnd());
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const cx = Math.floor(x / c), cy = Math.floor(y / c), dx = (x % c) + 0.5 - c / 2, dy = (y % c) + 0.5 - c / 2, r = Math.hypot(dx, dy) / (c / 2);
    const seam = (x % M) < 2 || (y % M) < 2, m = mod[Math.floor(y / M) * 2 + Math.floor(x / M)];
    const lit = r < 0.55 ? 1 - r * 0.25 : r < 0.78 ? (1 - 0.55 * 0.25) * (1 - (r - 0.55) / 0.23 * 0.8) : 0.12;
    const v = seam ? 6 : Math.round(255 * lit * m * (r < 0.78 ? lvl[cy * n + cx] : 1)), k = (y * S + x) * 4;
    px[k] = px[k + 1] = px[k + 2] = v; px[k + 3] = 255;
  }
  dots = new THREE.DataTexture(px, S, S, THREE.RGBAFormat);
  dots.wrapS = dots.wrapT = THREE.RepeatWrapping;
  dots.repeat.set(3, 2.75);
  dots.magFilter = THREE.LinearFilter; dots.minFilter = THREE.LinearMipmapLinearFilter; dots.generateMipmaps = true;
  dots.anisotropy = 4;
  dots.needsUpdate = true;
  return dots;
}

// the panels' faces, and what they show. h: the ground's height; P: the lap's points; HW: its half widths
export function createPanels(group, posts, h, P, HW) {
  const N = P.length;
  const geo = new THREE.PlaneGeometry(PANEL_W - 0.06, PANEL_H - 0.06);
  const mat = new THREE.MeshBasicMaterial({ map: dotsTex(), color: 0xffffff, toneMapped: false });      // (lamps: as bright as they are)
  const im = new THREE.InstancedMesh(geo, mat, posts.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  posts.forEach((p, k) => {
    const y0 = Math.min(h(p.x, p.z), h(p.pole[0], p.pole[1])) - 0.05, fx = Math.sin(p.face), fz = Math.cos(p.face);
    q.setFromAxisAngle(up, p.face);
    im.setMatrixAt(k, m.compose(new THREE.Vector3(p.pole[0] + fx * (0.09 + PANEL_T / 2 + 0.006), y0 + 0.17 + PANEL_Y, p.pole[1] + fz * (0.09 + PANEL_T / 2 + 0.006)), q, one));
    im.setColorAt(k, GREEN);
  });
  im.instanceMatrix.needsUpdate = true;
  (im.instanceColor.userData ||= {}).pastel = true;     // (lamps, not paint: src/world/pastel.js leaves them)
  im.instanceColor.needsUpdate = true;
  im.computeBoundingSphere();
  im.matrixAutoUpdate = false;
  im.name = 'marshal panels';
  group.add(im);

  // ---- what the panels show
  const order = posts.map((p, k) => ({ k, li: p.li })).sort((a, b) => a.li - b.li);
  const before = (j) => { let o = order[order.length - 1]; for (const e of order) if (e.li <= j) o = e; return o; };   // (the post a car passes last before lap point j)
  const cars = new Map();          // id -> { x, z, still: s, seen: t }
  const shown = new Int8Array(posts.length).fill(2);      // 1 yellow, 2 green (0 dark: not used now)
  const want = new Int8Array(posts.length);
  let tick = 0, t = 0, blinkOn = true, blinkT = 0;
  const lapAt = (x, z) => {
    let bi = 0, bd = 1e18;
    for (let i = 0; i < N; i += 4) { const d = (P[i][0] - x) ** 2 + (P[i][1] - z) ** 2; if (d < bd) { bd = d; bi = i; } }
    for (let i = bi - 4; i <= bi + 4; i++) { const k = (i + N) % N, d = (P[k][0] - x) ** 2 + (P[k][1] - z) ** 2; if (d <= bd) { bd = d; bi = k; } }
    return { i: bi, off: Math.sqrt(bd) };
  };
  const paint = (k, s) => { im.setColorAt(k, s === 1 ? (blinkOn ? YELLOW : YELLOW_DIM) : s === 2 ? GREEN : OFF); };
  const api = {
    mesh: im,
    test: [],                // (a test's own cars, {id, x, z}: tools/audru-marshal-shots.mjs)
    // every frame near the circuit: our car ({x, z}, or null) and the others ({id, x, z}) as a function, read 4 times a second
    update(car, dt, others) {
      t += dt; tick += dt; blinkT += dt;
      let dirty = false;
      if (tick >= 0.25) {
        const step = tick; tick = 0;
        const list = others ? others() : [];
        for (const o of api.test) list.push(o);
        if (car) list.push({ id: '\u0000me', x: car.x, z: car.z });
        want.fill(2);
        for (const o of list) {
          let c = cars.get(o.id);
          if (!c) { c = { x: o.x, z: o.z, still: 0, seen: t }; cars.set(o.id, c); }
          const v = Math.hypot(o.x - c.x, o.z - c.z) / Math.max(0.05, t - c.seen);
          c.still = v < STILL_V ? c.still + step : 0;
          c.x = o.x; c.z = o.z; c.seen = t;
          if (c.still < STILL_T) continue;
          const at = lapAt(o.x, o.z);
          if (at.off > HW[at.i] + NEAR_LAP) continue;
          want[before(at.i).k] = 1;
        }
        // (cars gone from the list: forgotten)
        if (cars.size > list.length + 8) for (const [id, c] of cars) if (t - c.seen > 5) cars.delete(id);
        for (let k = 0; k < posts.length; k++) if (want[k] !== shown[k]) { shown[k] = want[k]; paint(k, shown[k]); dirty = true; }
      }
      // (yellow flashes, as the panels' yellow does)
      if (blinkT >= (blinkOn ? 0.55 : 0.3)) {
        blinkT = 0; blinkOn = !blinkOn;
        for (let k = 0; k < posts.length; k++) if (shown[k] === 1) { paint(k, 1); dirty = true; }
      }
      if (dirty) im.instanceColor.needsUpdate = true;
    },
    shown: () => [...shown],
    // (a broken post's panel: gone with its pole)
    hide(k) { im.setMatrixAt(k, m.makeScale(0, 0, 0)); im.instanceMatrix.needsUpdate = true; },
  };
  return api;
}

// ---- breakable posts (Martin 9 Dec 2026: "make the marhsla huts break if i run into them")
// Each post's hut (or open shelter), pole and housing are a stretch of one mesh of plain colours; a car that runs into one
// faster than BREAK_V takes the post apart: the stretch is folded away, its boards, posts, roof, pole and the panel's housing
// fly from one InstancedMesh of boxes (made with the circuit, drawn from the start, so the first crash compiles nothing),
// tumbling the way the car went, and lie flat where they land; the post's solids go, the car goes on a little slower with
// a knock, and wood snaps. Costs nothing while the car is not near a post and nothing flies; lasts until the page reloads.
const BREAK_V = 3.0;      // m/s: closing on the post faster than this breaks it (slower: a bump against it)
const KEEP_V = 0.78;      // the share of its speed the car keeps going through

// the posts' own mesh: box() as audru.js's, each post's first and last vertex and its parts that fly kept on the post
export function hutKit() {
  const pos = [], col = [], idx = [];
  const box = (p, x, y0, z, hx, hy, hz, yaw, c, fly) => {
    const cs = Math.cos(yaw), sn = Math.sin(yaw), o = pos.length / 3;
    if (p.v0 === undefined) { p.v0 = o; p.parts = []; }
    for (const [a, b, e] of [[-1, 0, -1], [1, 0, -1], [1, 0, 1], [-1, 0, 1], [-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]]) { pos.push(x + a * hx * cs + e * hz * sn, y0 + b * hy, z - a * hx * sn + e * hz * cs); col.push(c.r, c.g, c.b); }
    for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) idx.push(o + f[0], o + f[1], o + f[2], o + f[0], o + f[2], o + f[3]);
    p.v1 = pos.length / 3;
    if (fly) p.parts.push({ x, y: y0 + hy / 2, z, hx, hy: hy / 2, hz, yaw, v: o });
  };
  return { pos, col, idx, box };
}

// The preview's posts (?city=parnu&fin=1): the units of tools/prn/blender/yard.py, a piece a post, where the plain ones
// stand; the kit's own shapes are not drawn, only its parts that fly when a car breaks one, so it breaks as before.
export function* finePosts(page, posts, h, { shine = false, shadows = false, phone = false } = {}) {
  const mat = pageMaterial(page, { shine }), out = [];
  for (const p of posts) {
    const lay = createLay(page, { cell: 1e5, near: phone ? 50 : 110, name: 'marshal post' }), y0 = Math.min(h(p.x, p.z), h(p.pole[0], p.pole[1])) - 0.05;
    lay.put(p.kind === 'open' ? 'mopen' : 'mhut', p.x, y0, p.z, p.yaw + Math.PI / 2);
    lay.put('mpole', p.pole[0], y0, p.pole[1], p.face);
    p.fine = yield* lay.meshes(mat, { shadows, moves: true });         // (its near and its far form)
    out.push(...p.fine);
  }
  return out;
}

export function createHuts(group, world, posts, mesh, panels) {
  const total = posts.reduce((t, p) => t + (p.parts?.length || 0), 0);
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const im = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), Math.max(1, total));
  const m4 = new THREE.Matrix4(), qq = new THREE.Quaternion(), q2 = new THREE.Quaternion(), vv = new THREE.Vector3(), ss = new THREE.Vector3(), ax = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  // (one box drawn from the start, unseen, so its shader is made with the circuit's)
  im.setMatrixAt(0, m4.makeScale(0, 0, 0)); im.setColorAt(0, new THREE.Color(0xffffff));
  (im.instanceColor.userData ||= {}).pastel = true;        // (its colours are the posts' mesh's own, already softened)
  im.count = 1; im.frustumCulled = false; im.matrixAutoUpdate = false; im.receiveShadow = true;
  im.name = 'marshal post pieces';
  group.add(im);
  const col = mesh.geometry.attributes.color, pa = mesh.geometry.attributes.position;
  const flyers = [];
  let used = 0, flying = 0, prev = null, t = 0, snapT = -1, landT = -1;
  const broken = new Array(posts.length).fill(false);

  function place(f, k) {
    if (f.rest) {
      // (lying flat: its thinnest side down)
      const d = [f.s.x, f.s.y, f.s.z].sort((a, b) => b - a);
      qq.setFromAxisAngle(up, f.yaw);
      im.setMatrixAt(k, m4.compose(vv.set(f.p[0], f.p[1], f.p[2]), qq, ss.set(d[0], d[2], d[1])));
    } else im.setMatrixAt(k, m4.compose(vv.set(f.p[0], f.p[1], f.p[2]), f.q, f.s));
  }

  function breakPost(k, cx, cz, dirX, dirZ, speed, car, sound) {
    const p = posts[k];
    broken[k] = true;
    world.removeSolids?.(p.solids || []);
    panels?.hide(k);
    // the stretch folded away (every vertex onto its first)
    const A = pa.array, o = p.v0 * 3;
    for (let i = p.v0 * 3; i < p.v1 * 3; i += 3) { A[i] = A[o]; A[i + 1] = A[o + 1]; A[i + 2] = A[o + 2]; }
    pa.needsUpdate = true;
    for (const m of p.fine || []) m.removeFromParent();
    // its parts fly: the way the car went, more for those nearer the hit, less for the heavy ones
    for (const c of p.parts) {
      const j = used++;
      if (j >= im.instanceMatrix.count) break;
      const dx = c.x - cx, dz = c.z - cz, dl = Math.hypot(dx, dz) || 1, near = 1 / (1 + dl * 0.6);
      const vol = c.hx * c.hy * c.hz * 8, heavy = 1 / (1 + vol * 6);
      const push = speed * (0.45 + 0.4 * Math.random()) * (0.4 + 0.6 * near) * (0.5 + 0.5 * heavy);
      const out = 0.6 + 1.4 * Math.random() * heavy;
      const f = {
        p: [c.x, c.y, c.z], s: new THREE.Vector3(2 * c.hx, 2 * c.hy, 2 * c.hz), yaw: c.yaw + (Math.random() - 0.5) * 1.2,
        v: [dirX * push + (dx / dl) * out + (Math.random() - 0.5), (1 + Math.random() * 2.5 + Math.min(speed, 25) * 0.1) * (0.5 + 0.5 * heavy), dirZ * push + (dz / dl) * out + (Math.random() - 0.5)],
        q: new THREE.Quaternion().setFromAxisAngle(up, c.yaw),
        w: new THREE.Vector3(Math.random() - 0.5, Math.random() - 0.5, Math.random() - 0.5).normalize().multiplyScalar((2 + Math.random() * 7) * (0.3 + 0.7 * heavy)),
        half: Math.min(c.hx, c.hy, c.hz), rest: false, k: j,
      };
      im.setColorAt(j, new THREE.Color(col.getX(c.v), col.getY(c.v), col.getZ(c.v)));
      place(f, j);
      flyers.push(f); flying++;
    }
    im.count = Math.max(1, used);
    im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
    im.frustumCulled = false;
    // the car goes through, slower, with a knock
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    const wvx = prev[0] * KEEP_V, wvz = prev[1] * KEEP_V;
    car.vx = wvx * fx + wvz * fz; car.vy = wvx * rx + wvz * rz;
    car.hit = Math.max(car.hit || 0, Math.min(3, speed * 0.2));
    if (sound?.wood) { sound.wood('snap', Math.min(1.4, 0.6 + speed / 14)); snapT = t; }
  }

  function fly(dt, sound) {
    let landed = 0;
    for (const f of flyers) {
      if (f.rest) continue;
      f.v[1] -= 9.81 * dt;
      f.p[0] += f.v[0] * dt; f.p[1] += f.v[1] * dt; f.p[2] += f.v[2] * dt;
      const wl = f.w.length();
      if (wl > 1e-3) { q2.setFromAxisAngle(ax.copy(f.w).divideScalar(wl), wl * dt); f.q.premultiply(q2); }
      const g = world.heightAt(f.p[0], f.p[2]);
      if (f.p[1] < g + f.half + 0.02) {
        if (f.v[1] < -2.5) landed = Math.max(landed, -f.v[1]);
        f.p[1] = g + f.half + 0.02;
        f.v[1] = Math.abs(f.v[1]) * 0.25; f.v[0] *= 0.5; f.v[2] *= 0.5; f.w.multiplyScalar(0.5);
        if (f.v[1] < 0.6 && Math.hypot(f.v[0], f.v[2]) < 0.4) { f.rest = true; f.p[1] = g + f.half + 0.005; flying--; f.yaw = Math.atan2(2 * (f.q.w * f.q.y + f.q.x * f.q.z), 1 - 2 * (f.q.y * f.q.y + f.q.z * f.q.z)); }
      }
      place(f, f.k);
    }
    im.instanceMatrix.needsUpdate = true;
    if (!flying) { im.computeBoundingSphere(); im.frustumCulled = true; }
    if (landed && sound?.wood && t - landT > 0.06) { landT = t; sound.wood('land', Math.min(1, landed / 7)); }
  }

  // every frame after the car has moved (our own car; sound: the game's audio)
  function update(car, dt, sound) {
    if (!car) { prev = null; return; }
    dt = Math.min(dt || 0.016, 0.05);
    t += dt;
    if (flying) fly(dt, sound);
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), rx = Math.cos(car.yaw), rz = Math.sin(car.yaw);
    const vx = car.vx * fx + car.vy * rx, vz = car.vx * fz + car.vy * rz;
    let any = false;
    for (let k = 0; k < posts.length; k++) {
      const p = posts[k];
      if (broken[k]) continue;
      const ddx = car.x - p.x, ddz = car.z - p.z;
      if (ddx * ddx + ddz * ddz > 100) continue;
      any = true;
      if (!prev || Math.abs((car.y ?? p.y0) - p.y0) > 2.5) continue;
      // the car's outline against the hut's box and the pole's: the nearest point and how fast it was closing on it
      const cs = Math.cos(p.yaw), sn = Math.sin(p.yaw);
      let best = Infinity, bx = 0, bz = 0, px0 = 0, pz0 = 0;
      for (const [l, s] of [[1, 1], [1, -1], [-1, 1], [-1, -1], [1, 0], [-1, 0], [0, 1], [0, -1], [0.5, 1], [0.5, -1], [-0.5, 1], [-0.5, -1]]) {
        const qx = car.x + fx * l * (car.halfLen || 2.2) + rx * s * (car.halfWid || 0.9), qz = car.z + fz * l * (car.halfLen || 2.2) + rz * s * (car.halfWid || 0.9);
        const dx = qx - p.x, dz = qz - p.z, a = dx * cs - dz * sn, b = dx * sn + dz * cs;
        const ca = Math.max(-HUT_D / 2 - 0.05, Math.min(HUT_D / 2 + 0.05, a)), cb = Math.max(-HUT_L / 2 - 0.05, Math.min(HUT_L / 2 + 0.05, b));
        let d = Math.hypot(a - ca, b - cb);
        if (d < best) { best = d; bx = p.x + ca * cs + cb * sn; bz = p.z - ca * sn + cb * cs; px0 = qx; pz0 = qz; }
        const ex = qx - p.pole[0], ez = qz - p.pole[1], ea = Math.max(-0.08, Math.min(0.08, ex)), eb = Math.max(-0.08, Math.min(0.08, ez));
        d = Math.hypot(ex - ea, ez - eb);
        if (d < best) { best = d; bx = p.pole[0] + ea; bz = p.pole[1] + eb; px0 = qx; pz0 = qz; }
      }
      if (best > 0.35) continue;
      let nx = bx - px0, nz = bz - pz0, nl = Math.hypot(nx, nz);
      if (nl < 1e-3) { nx = p.x - car.x; nz = p.z - car.z; nl = Math.hypot(nx, nz) || 1; }
      const closing = (prev[0] * nx + prev[1] * nz) / nl;
      if (closing < BREAK_V) continue;
      const pv = Math.hypot(prev[0], prev[1]) || 1;
      breakPost(k, bx, bz, prev[0] / pv, prev[1] / pv, pv, car, sound);
    }
    prev = any || flying ? [vx, vz] : null;
  }

  return {
    mesh: im, update,
    broken: () => [...broken],
    info: () => ({ broken: broken.filter(Boolean).length, pieces: used, flying }),
  };
}
