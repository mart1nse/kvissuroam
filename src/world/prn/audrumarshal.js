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
    out.push({ x: p.x, z: p.z, yaw: p.yaw, hx: HUT_D / 2 + 0.05, hz: HUT_L / 2 + 0.05 });
    out.push({ x: p.pole[0], z: p.pole[1], yaw: 0, hx: 0.08, hz: 0.08 });
  }
  return out;
}

// the huts, pads, roofs and poles into the circuit's mesh of plain colours: box(x, y0, z, hx, hy, hz, yaw, colour)
export function postBoxes(posts, box, h) {
  const C = (c) => new THREE.Color(c);
  const hut = C(HUT), roof = C(ROOF), pad = C(PAD), frame = C(FRAME), pole = C(POLE), housing = C(HOUSING), dark = C(0x26272c);
  const tones = PLANK_TONES.map(C), gap = C(GAP);
  let seed = 7;
  // a board wall: a dark core, then horizontal boards a little off it both sides, each its own tone (thin side = the wall's thickness)
  const boards = (x, y, z, hx, hy, hz, yaw) => {
    box(x, y, z, hx, hy, hz, yaw, gap);
    const thinX = hx < hz;
    for (let b = 0; b < hy - 0.02; b += PLANK) {
      seed = (seed * 1103515245 + 12345) & 0x7fffffff;
      const ph = Math.min(PLANK, hy - b) - PLANK_GAP;
      box(x, y + b + PLANK_GAP / 2, z, thinX ? hx + PLANK_OUT : hx, ph, thinX ? hz : hz + PLANK_OUT, yaw, tones[(seed >> 8) % tones.length]);
    }
  };
  for (const p of posts) {
    const y0 = Math.min(h(p.x, p.z), h(p.pole[0], p.pole[1])) - 0.05, cs = Math.cos(p.yaw), sn = Math.sin(p.yaw);
    // (a point a across, b along from the hut's middle: +a towards the track)
    const pt = (a, b) => [p.x + a * cs + b * sn, p.z - a * sn + b * cs];
    box(p.x, y0, p.z, HUT_D / 2 + 0.3, 0.17, HUT_L / 2 + 0.45, p.yaw, pad);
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
      q = pt(-HUT_D / 2 + 2 * T + 0.02, 0); box(q[0], f, q[1], 0.005, HUT_H - 0.05, HUT_L / 2 - 2 * T, p.yaw, dark); // (inside, seen through the window)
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
  };
  return api;
}
