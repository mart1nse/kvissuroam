// Bridge spans and tunnel lids: the "decks" that lie above the height field (see tools/bake/terrain.py).
// The top is drawn with the ground material of the tile it is in, because the aerial photo shows the
// topmost surface. The slab under it, the portal beams and the railings are plain concrete.
import * as THREE from 'three';
import { BORN_NEW, NEW_PREVIEW, RIGA, TOOME_PREVIEW } from '../city.js';
import { laid, metres } from '../race/kerblook.js';
import { askTiles, tiled, tilesReady } from './tiles.js';
import { slim } from './slim.js';
import { parts } from '../cities/parts.js';

const LIFT = 0.03, SLAB = 0.7, RAIL = 1.05;
const mat = (color, extra) => new THREE.MeshLambertMaterial({ color, side: THREE.DoubleSide, ...extra });
const MATS = {
  concrete: mat(0x6f6a78), rail: mat(0x8d8799), white: mat(0xd9d4dc), steel: mat(0xb9c2d6), dark: mat(0x3a3846),
  lamp: mat(0xfff2c4, { emissive: 0xffd9a0, emissiveIntensity: 1.6 }),
  arch: mat(0x9c97a6),          // Vabadussild's arch, a touch darker than white so its coloured LEDs stand out (Martin, 20 Nov)
  red: mat(0xc8323c),
  stone: mat(0x8e8986),         // Võidu sild's grey granite obelisks
};

// left and right edge of station i: [xl, zl, xr, zr]
function edges(d, i, out, inset = 0) {
  const P = d.pts, a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, P.length - 1)];
  const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
  const hw = (d.ws ? d.ws[i] : d.hw) - inset;                 // a deck can change width along its length
  const nx = -dz / l * hw, nz = dx / l * hw;
  out[0] = P[i][0] + nx; out[1] = P[i][1] + nz; out[2] = P[i][0] - nx; out[3] = P[i][1] - nz;
  return out;
}

const inRect = (d, i, x0, z0, size) => {
  const P = d.pts, mx = (P[i][0] + P[i + 1][0]) / 2, mz = (P[i][1] + P[i + 1][1]) / 2;
  return mx >= x0 && mx < x0 + size && mz >= z0 && mz < z0 + size;
};

// Where a span comes ashore (Martin, 23 Dec 2026, of Vabadussild at the end of Lai: "bridge has some gaps when going onto it"): its end
// is a straight edge 5 to 17 cm over a street that is not straight, so the slab's front showed as a dark strip right across, and
// at the corners, where the bank falls away, the slab stood open. Drawn here, and only drawn (the wheels go by the deck and the ground
// as they did): the street eased up to the deck over `out` metres, walls down into the bank at its sides and under the
// span's first `in` metres, and one across under it there.
const ASHORE = TOOME_PREVIEW ? { Vabadussild: { out: 3.2, in: 4.5 } } : {};
// Helsinki's: a slab is as wide as the whole bridge, the street before it is not, and past the street's bank its corners hung in the air.
// Where an end lies on the ground, walls down from it under its first `IN` metres and one across: the bridge's own foot.
const IN = 3;
function footing(world, d, last, body) {
  if (!landed(world, d, last)) return;
  const P = d.pts, i = last ? P.length - 1 : 0, j = last ? i - 1 : 1, e = edges(d, i, [0, 0, 0, 0]), g = edges(d, j, [0, 0, 0, 0]), r = P[i].length - 1;
  const f = Math.min(1, IN / (Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]) || 1)), h = depth(d, i) - 0.05;
  const a = [e[0], P[i][2] - h, e[1]], b = [e[2], P[i][r] - h, e[3]], mix = (p, q, k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k, p[2] + (q[2] - p[2]) * k];
  const c = mix(a, [g[0], P[j][2] - h, g[1]], f), k = mix(b, [g[2], P[j][r] - h, g[3]], f);
  const wall = (p, q, n) => {
    for (let m = 0; m < n; m++) {
      const u = mix(p, q, m / n), v = mix(p, q, (m + 1) / n), y0 = world.heightAt(u[0], u[2]), y1 = world.heightAt(v[0], v[2]);
      if (y0 < u[1] || y1 < v[1]) quad(body, u, v, [u[0], Math.min(u[1], y0) - 0.6, u[2]], [v[0], Math.min(v[1], y1) - 0.6, v[2]]);
    }
  };
  wall(a, b, 8); wall(a, c, 2); wall(b, k, 2); wall(c, k, 8);
}
function landed(world, d, last) {
  const P = d.pts, q = P[last ? P.length - 1 : 0], n = P[last ? P.length - 2 : 1], l = Math.hypot(q[0] - n[0], q[1] - n[1]) || 1;
  return Math.abs(world.heightAt(q[0] + (q[0] - n[0]) / l, q[1] + (q[1] - n[1]) / l) - (q[2] + q[q.length - 1]) / 2) < 0.7;
}
const OUTS = [-0.03, 0, 0.08, 0.2, 0.36, 0.55, 0.77, 0.95, 1], ACROSS = 14;     // (its first row lies under the deck's edge, its last just in the street)
// the end's own way out from the deck: at(t, u) is the point t metres out from its edge, u of the way across it from the left
function ashore(world, d, last) {
  const P = d.pts, i = last ? P.length - 1 : 0, q = P[i], n = P[last ? i - 1 : 1], l = Math.hypot(q[0] - n[0], q[1] - n[1]) || 1;
  const ox = (q[0] - n[0]) / l, oz = (q[1] - n[1]) / l, e = edges(d, i, [0, 0, 0, 0]), m = q.length - 3, reach = ASHORE[d.name].out;
  return (t, u) => {
    const x = e[0] + (e[2] - e[0]) * u + ox * t, z = e[1] + (e[3] - e[1]) * u + oz * t, j = Math.min(m - 1, Math.floor(u * m));
    const y = q[2 + j] + (q[3 + j] - q[2 + j]) * (u * m - j), k = t / reach, g = world.heightAt(x, z);
    return [x, k < 0 ? y + LIFT - 0.008 : k === 1 ? g - 0.02 : Math.max(g, y + (g - y) * k * k * (3 - 2 * k)) + LIFT, z];
  };
}

// The river bridges' footways, metres wide on each side: a deck's top takes the air photo and the road picture under it, and those are the
// river's along the railings, two metres of black behind a ragged white edge. Pavers with a pale kerb line, 2 cm over the deck.
// (`fw`: its own two widths, left and right: Helsinki's, tools/hel/slabs.py)
const FOOTWAY = TOOME_PREVIEW ? { Vabadussild: 2.8, 'Kroonuaia sild': 2.5, 'Võidu sild': 2.4, 'Sõpruse sild': 1.9 } : {};
// (Helsinki's: concrete slabs behind a granite kerb, as its pavements ashore)
const FOOT = NEW_PREVIEW ? { kind: 'slabs', stone: 0xaaa6a2, kerb: 0xc4c2c2 } : { kind: 'pavers', stone: 0xb3a9bd, kerb: 0xddd6e2 };
if (NEW_PREVIEW) askTiles([FOOT.kind]);
let footMat = null;
function footways(d, inside) {
  const ways = d.fw || [FOOTWAY[d.name], FOOTWAY[d.name]], P = d.pts, pos = [], uv = [], col = [], idx = [], k = 1 / metres(FOOT.kind), e = [0, 0, 0, 0], c = new THREE.Color();
  for (const side of [0, 1]) for (let i = 0, open = false, wide = ways[side]; wide && i < P.length - 1; i++) {
    if (!inside(i)) { open = false; continue; }
    for (let j = open ? i + 1 : i; j <= i + 1; j++) {
      const q = P[j], w = d.ws ? d.ws[j] : d.hw, y = side ? q[q.length - 1] : q[2], mid = q.length > 4 ? q[(q.length + 1) >> 1] : (q[2] + q[q.length - 1]) / 2;
      edges(d, j, e);
      const x = e[side * 2], z = e[side * 2 + 1], n = pos.length / 3;
      for (const [lat, hex] of [[0.02, FOOT.stone], [wide - 0.2, FOOT.stone], [wide - 0.2, FOOT.kerb], [wide, FOOT.kerb]]) {
        const t = lat / w;
        pos.push(x + (q[0] - x) * t, y + (mid - y) * t + LIFT + 0.02, z + (q[1] - z) * t);
        uv.push(lat * k, d.cum[j] * k); c.setHex(hex); col.push(c.r, c.g, c.b);
      }
      if (j > i) for (const a of [n - 4, n - 2]) side ? idx.push(a, a + 1, a + 4, a + 1, a + 5, a + 4) : idx.push(a, a + 4, a + 1, a + 1, a + 4, a + 5);
    }
    open = true;
  }
  if (!idx.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  let m = footMat;
  if (!m) {
    m = (NEW_PREVIEW ? tiled : laid)(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), FOOT.kind);
    m.userData.shared = true;
    if (!NEW_PREVIEW || tilesReady([FOOT.kind])) footMat = m;
  }
  return new THREE.Mesh(slim(g), m);
}

// Top surfaces of the deck segments inside one ground tile, with the tile's texture coordinates.
export function deckTopGeometry(world, x0, z0, size, top = null) {
  const pos = [], uv = [], e0 = [0, 0, 0, 0], e1 = [0, 0, 0, 0];
  for (const d of world.decks) {
    if (d.own) continue;                                 // drawn by whoever added it (the Äksi piers)
    if (d.x1 < x0 || d.x0 > x0 + size || d.z1 < z0 || d.z0 > z0 + size) continue;
    const P = d.pts;
    for (let i = 0; i < P.length - 1; i++) {
      if (!inRect(d, i, x0, z0, size)) continue;
      edges(d, i, e0); edges(d, i + 1, e1);
      const a = P[i], b = P[i + 1], m = a.length - 3;
      // (a span over land, tools/bake/under_decks.py: the tile's photo under it is the ground, and its top's own photo
      // is a picture of its own, top: [x0, z0, x1, z1] in the tile's deckTops; its u comes two over, so the ground
      // shader samples that picture for it, src/world/terrain.js)
      const lt = d.land && top;
      for (let j = 0; j < m; j++) {                      // strips from the left edge to the right edge
        const u0 = j / m, u1 = (j + 1) / m;
        const at = (e, p, u, k) => [e[0] + (e[2] - e[0]) * u, p[2 + k], e[1] + (e[3] - e[1]) * u];
        const v = [at(e0, a, u0, j), at(e0, a, u1, j + 1), at(e1, b, u0, j), at(e1, b, u1, j + 1)];
        for (const k of [0, 2, 1, 1, 2, 3]) {
          pos.push(v[k][0], v[k][1] + LIFT, v[k][2]);
          // (every top's u four more again, so the ground shader knows a span from the ground under it: the river's
          // banks, terrain.js SHORE, are the ground's, not a bridge's)
          if (lt) uv.push((v[k][0] - top[0]) / (top[2] - top[0]) + 6, 1 - (v[k][2] - top[1]) / (top[3] - top[1]));
          else uv.push((v[k][0] - x0) / size + (BORN_NEW ? 6 : 4), 1 - (v[k][2] - z0) / size);        // (Helsinki's tops are tarmac by themselves: terrain.js)
        }
      }
    }
    if (ASHORE[d.name]) for (const last of [false, true]) {                 // (the street's own look: no four more on its u)
      const at = ashore(world, d, last), { out } = ASHORE[d.name];
      for (let i = 0; i < OUTS.length - 1; i++) for (let j = 0; j < ACROSS; j++) {
        const [cx, , cz] = at((OUTS[i] + OUTS[i + 1]) / 2 * out, (j + 0.5) / ACROSS);
        if (cx < x0 || cx >= x0 + size || cz < z0 || cz >= z0 + size) continue;
        const v = [at(OUTS[i + 1] * out, j / ACROSS), at(OUTS[i + 1] * out, (j + 1) / ACROSS), at(OUTS[i] * out, j / ACROSS), at(OUTS[i] * out, (j + 1) / ACROSS)];
        for (const k of last ? [0, 1, 2, 1, 3, 2] : [0, 2, 1, 1, 2, 3]) { pos.push(...v[k]); uv.push((v[k][0] - x0) / size, 1 - (v[k][2] - z0) / size); }
      }
    }
  }
  if (pos.length === 0) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  geo.computeVertexNormals();
  return geo;
}

// ---- how each kind of bridge is built (the "b" of a deck over water, set by tools/bake/terrain.py)
//   girder     piers under a beam that is deeper over the piers (Kroonuaia sild, Sõpruse sild)
//   victory    the same on two river piers, a granite obelisk with four lamp globes at each corner and dark
//              iron railings with crossed bars (Võidu sild)
//   arch       a white concrete arch high over a narrow footbridge (Kaarsild)
//   steelarch  steel arches through the deck of a road bridge (Vabadussild)
//   cable      a footbridge hung by seven pairs of cables from one pylon (Turusild)
//   small      a short country bridge over a brook or a main ditch: a thin slab, guard rails, a red and white
//              post at each corner (tools/bake/stream_crossings.py; the Vasula peakraav under road 210)
const SPAN = { girder: 34, victory: 24 }, CLEAR = [0, 0, 0, 0, 0];

function measure(d) {
  if (d.len) return d;
  const P = d.pts, cum = [0];
  for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
  d.cum = cum; d.len = cum[cum.length - 1];
  // main span: the middle of the deck for the hung and arched bridges
  const main = d.b === 'cable' ? Math.min(96, d.len) : d.b === 'steelarch' ? d.len * 0.82 : d.len;
  d.main = [(d.len - main) / 2, (d.len + main) / 2];
  d.piers = [];
  if (RIGA) return d;                                  // (tools/riga/ends.py says where each of its piers stands: d.pr)
  // (a bridge with sides of its own keeps the piers it had: none on the Lükati bridge, which was lengthened over its banks)
  if (d.w && !d.os) {
    if (d.b === 'arch' || d.b === 'small') d.piers = [];
    else if (d.b === 'steelarch') d.piers = [d.main[0], d.main[1]];
    else {
      const step = d.b === 'cable' ? 26 : SPAN[d.b] || 34;
      const n = Math.max(1, Math.round(d.len / step));
      for (let k = 1; k < n; k++) {
        const t = (d.len * k) / n;
        if (d.b === 'cable' && t > d.main[0] + 4 && t < d.main[1] - 4) continue;
        d.piers.push(t);
      }
      if (d.b === 'cable') d.piers.push(d.main[0], d.main[1]);
      // (clear: [x, z, r], where whoever models what stands under it wants no pier of ours: Itäväylä at Kalasatama, hel/thunder.js)
      if (d.clear) d.piers = d.piers.filter((t) => { at(d, t, 0, CLEAR); return Math.hypot(CLEAR[0] - d.clear[0], CLEAR[2] - d.clear[1]) > d.clear[2]; });
    }
  }
  return d;
}

// depth of the beam under station i
function depth(d, i) {
  if (!d.w) return SLAB;
  if (d.b === 'small') return 0.55;
  if (d.b === 'arch' || d.b === 'cable') return 0.55;
  if (RIGA) return d.hw > 6 ? 1.5 : 0.9;
  if (d.b === 'steelarch') return 1.0;
  let near = Infinity;
  for (const t of d.piers) near = Math.min(near, Math.abs(d.cum[i] - t));
  const half = (SPAN[d.b] || 34) / 2;
  const u = Math.min(1, near / half);
  return 0.95 + 1.25 * (1 - u) * (1 - u);
}

// point on the deck at distance t along it and lat metres to the left of the centre line: [x, y, z]
function at(d, t, lat, out) {
  const P = d.pts, cum = d.cum;
  let i = 0;
  while (i < P.length - 2 && cum[i + 1] < t) i++;
  const a = P[i], b = P[i + 1], l = cum[i + 1] - cum[i] || 1, u = Math.max(0, Math.min(1, (t - cum[i]) / l));
  const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
  out[0] = a[0] + (b[0] - a[0]) * u - dz * lat;
  out[1] = a[2] + (b[2] - a[2]) * u;
  out[2] = a[1] + (b[1] - a[1]) * u + dx * lat;
  out[3] = dx; out[4] = dz;
  return out;
}

const quad = (out, p, q, r, t) => out.push(...p, ...q, ...r, ...r, ...q, ...t);

// a square bar from p to q, w wide and h deep
function bar(out, p, q, w, h) {
  const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], l = Math.hypot(dx, dy, dz) || 1;
  let sx = -dz, sz = dx;                                   // sideways, level
  const sl = Math.hypot(sx, sz);
  if (sl < 1e-4) { sx = 1; sz = 0; } else { sx /= sl; sz /= sl; }
  // "up" of the bar: across both its axis and its side
  const ux = (dy * sz) / l, uy = (dz * sx - dx * sz) / l, uz = (-dy * sx) / l;
  const c = (e, k, m) => [e[0] + sx * k * w / 2 + ux * m * h / 2, e[1] + uy * m * h / 2, e[2] + sz * k * w / 2 + uz * m * h / 2];
  for (const [k1, m1, k2, m2] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) quad(out, c(p, k1, m1), c(p, k2, m2), c(q, k1, m1), c(q, k2, m2));
}

// an upright box: centre of its foot, half sizes along (dx, dz) and across, height
function block(out, x, y0, z, dx, dz, along, across, y1) {
  const c = (a, b, y) => [x + dx * a * along - dz * b * across, y, z + dz * a * along + dx * b * across];
  for (const [a1, b1, a2, b2] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) quad(out, c(a1, b1, y0), c(a2, b2, y0), c(a1, b1, y1), c(a2, b2, y1));
  quad(out, c(-1, -1, y1), c(1, -1, y1), c(-1, 1, y1), c(1, 1, y1));
}

// Vabadussild as it is (Martin, 18 Nov, street views of Aug 2024 and the orthophoto): one white box arch
// that springs from beside the deck on the Lai side, crosses over the road at a slant and comes down on the
// far side by the Delta building, with dark hangers fanning down to both edges of the deck.
const VABADUS = { a: [1458.0, 2303.0], b: [1507.0, 2266.0], rise: 19, w: 1.3, h: 0.95 };
// the arch's centre line once built, for the LED lights along its sides (vabaduslights.js)
export const VABADUS_ARCH = { pts: null, w: VABADUS.w, h: VABADUS.h };
function vabadusArch(d, out) {
  const { a, b, rise, w, h } = VABADUS;
  const P = d.pts, dir = [P[P.length - 1][0] - P[0][0], P[P.length - 1][1] - P[0][1]], dl = Math.hypot(dir[0], dir[1]);
  const ux = dir[0] / dl, uz = dir[1] / dl;
  const o = [0, 0, 0, 0, 0], q = [0, 0, 0, 0, 0];
  const station = (x, z) => (x - P[0][0]) * ux + (z - P[0][1]) * uz;
  const lateral = (x, z) => -(x - P[0][0]) * uz + (z - P[0][1]) * ux;        // to the left, as at() counts it
  const deckY = (x, z) => { at(d, Math.max(0, Math.min(d.len, station(x, z))), 0, o); return o[1]; };
  const ya = deckY(...a) - 0.6, yb = deckY(...b) - 0.6;
  const n = 36, pts = [];
  for (let k = 0; k <= n; k++) {
    const u = k / n, x = a[0] + (b[0] - a[0]) * u, z = a[1] + (b[1] - a[1]) * u;
    // a little fuller than a parabola, so the legs rise steeply as on the real bridge
    const s = Math.sin(Math.PI * u), y = ya + (yb - ya) * u + (rise + 0.6) * Math.pow(s, 0.8);
    pts.push([x, y, z]);
  }
  for (let k = 0; k < n; k++) bar(out.arch, pts[k], pts[k + 1], w, h);
  VABADUS_ARCH.pts = pts;
  // concrete feet
  for (const [x, z, y] of [[a[0], a[1], ya], [b[0], b[1], yb]]) block(out.concrete, x, y - 3, z, ux, uz, 1.4, 1.4, y + 0.6);
  // hangers: from the arch down to the edge of the deck at the same station on both sides
  for (let k = 4; k <= n - 4; k += 2) {
    const [x, y, z] = pts[k], t = station(x, z), lat = lateral(x, z);
    if (t < 1 || t > d.len - 1) continue;
    for (const side of [-1, 1]) {
      const el = side * (d.hw - 0.3);
      if (Math.abs(el - lat) > 16) continue;
      at(d, t, el, q);
      if (y - q[1] < 2) continue;
      bar(out.dark, [x, y - h / 2, z], [q[0], q[1] + 0.3, q[2]], 0.06, 0.06);
    }
  }
}

// an upright square frustum: half size a at y0 narrowing to b at y1 (b = 0: a pyramid)
function taper(out, x, y0, z, dx, dz, a, b, y1) {
  const c = (u, v, h, y) => [x + dx * u * h - dz * v * h, y, z + dz * u * h + dx * v * h];
  for (const [u1, v1, u2, v2] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) quad(out, c(u1, v1, a, y0), c(u2, v2, a, y0), c(u1, v1, b, y1), c(u2, v2, b, y1));
  if (b > 0) quad(out, c(-1, -1, b, y1), c(1, -1, b, y1), c(-1, 1, b, y1), c(1, 1, b, y1));
}
// Võidu sild's obelisks (Martin, 22 Nov, street views of Jul 2024 and the orthophoto): one at each corner of
// the bridge, in line with the railing, on a plain pedestal beside the pavement. Grey granite, a stepped
// plinth, the tapering shaft with its little pyramid, and up on the shaft four glass globes on iron arms: a
// pair along the bridge and a pair a little lower across it. They give the bridge its light (there are no
// lamp posts on the span).
function obelisks(d, out) {
  const o = [0, 0, 0, 0, 0];
  for (const t of [0.8, d.len - 0.8]) {
    for (const side of [-1, 1]) {
      at(d, t, side * (d.hw - 0.5), o);
      const [x, y, z, ux, uz] = o, S = out.stone;
      block(S, x, y - 1.2, z, ux, uz, 0.95, 0.95, y + 2.1);              // the pedestal, down past the bank
      block(S, x, y + 2.1, z, ux, uz, 1.05, 1.05, y + 2.3);
      block(S, x, y + 2.3, z, ux, uz, 0.8, 0.8, y + 3.1);                 // the plinth and its cap
      taper(S, x, y + 3.1, z, ux, uz, 0.88, 0.8, y + 3.35);
      taper(S, x, y + 3.35, z, ux, uz, 0.6, 0.38, y + 12.3);             // the shaft
      taper(S, x, y + 12.3, z, ux, uz, 0.41, 0, y + 13.2);
      for (const [ax, az, h] of [[ux, uz, 9.4], [-ux, -uz, 9.4], [-uz, ux, 8.75], [uz, -ux, 8.75]]) {
        const r = 0.44 + 0.95;                                            // from the shaft's middle to the globe
        bar(out.dark, [x + ax * 0.4, y + h, z + az * 0.4], [x + ax * r, y + h, z + az * r], 0.08, 0.08);
        bar(out.dark, [x + ax * 0.4, y + h - 0.45, z + az * 0.4], [x + ax * (r - 0.1), y + h - 0.02, z + az * (r - 0.1)], 0.05, 0.05);
        const gx = x + ax * r, gz = z + az * r;
        block(out.dark, gx, y + h, gz, ux, uz, 0.09, 0.09, y + h + 0.1);
        taper(out.lamp, gx, y + h + 0.1, gz, ux, uz, 0.12, 0.2, y + h + 0.3);
        taper(out.lamp, gx, y + h + 0.3, gz, ux, uz, 0.2, 0.05, y + h + 0.55);
      }
    }
  }
}

// half a deck's width t metres along it
function wideAt(d, t) {
  let i = 0;
  while (i < d.pts.length - 2 && d.cum[i + 1] < t) i++;
  return d.ws[i] + (d.ws[i + 1] - d.ws[i]) * Math.min(1, (t - d.cum[i]) / (d.cum[i + 1] - d.cum[i] || 1));
}

// whether a side of a deck has its railing at a distance along it (1 its left, 2 its right)
function railedAt(d, t, bit) {
  let i = 0;
  while (i < d.cum.length - 2 && d.cum[i + 1] < t) i++;
  return (d.rs[i] & d.rs[i + 1] & bit) !== 0;
}

// Everything of a bridge that is not its deck: piers, arches, pylon and cables, lamp posts.
function structure(world, d, out) {
  const o = [0, 0, 0, 0, 0], q = [0, 0, 0, 0, 0];
  const foot = world.meta.riverLevel - 4.5;
  for (const t of d.piers) {
    at(d, t, 0, o);
    const slim = d.b === 'cable' || d.b === 'steelarch';
    block(out.concrete, o[0], foot, o[2], o[3], o[4], slim ? 0.5 : 0.75, d.hw * (slim ? 0.45 : 0.82), o[1] - 0.5);
  }
  if (d.b === 'small') {
    // a striped marker post a little beyond each corner, facing the traffic (bands of red and white)
    for (const [t, dir] of [[-0.9, 1], [d.len + 0.9, -1]]) {
      for (const side of [-1, 1]) {
        at(d, Math.max(0, Math.min(d.len, t)), side * (d.hw + 0.35), o);
        const x = o[0] - o[3] * (t < 0 ? 0.9 : -0.9), z = o[2] - o[4] * (t < 0 ? 0.9 : -0.9);
        const y = world.heightAt(x, z);
        block(out.dark, x, y - 0.3, z, o[3], o[4], 0.04, 0.04, y + 0.35);
        for (let k = 0; k < 5; k++) block(k % 2 ? out.white : out.red, x, y + 0.35 + k * 0.2, z, o[3] * dir, o[4] * dir, 0.03, 0.13, y + 0.55 + k * 0.2);
      }
    }
    return;
  }
  if (d.name === 'Vabadussild') vabadusArch(d, out);
  else if (d.b === 'arch' || d.b === 'steelarch') {
    // two ribs, one along each edge, with hangers down to the deck
    const [t0, t1] = d.main, span = t1 - t0, rise = d.b === 'arch' ? span * 0.16 : span * 0.14;
    const m = d.b === 'arch' ? out.white : out.steel, sec = d.b === 'arch' ? [0.75, 0.9] : [0.6, 0.8];
    const sink = d.b === 'arch' ? 0.3 : 1.6;               // the steel arches spring from below the deck
    const n = 28;
    for (const side of [-1, 1]) {
      const lat = side * (d.hw + (d.b === 'arch' ? 0.1 : -0.45));
      let prev = null;
      for (let k = 0; k <= n; k++) {
        const u = k / n, t = t0 + span * u;
        at(d, t, lat, o);
        const p = [o[0], o[1] - sink + (rise + sink) * 4 * u * (1 - u), o[2]];
        if (prev) bar(m, prev, p, sec[0], sec[1]);
        if (k > 1 && k < n - 1 && k % 2 === 0 && p[1] - o[1] > 1.3) bar(m, [o[0], o[1] + 0.05, o[2]], [p[0], p[1] - 0.3, p[2]], 0.09, 0.09);
        prev = p;
      }
    }
    if (d.b === 'steelarch') {                             // braces between the two ribs over the road
      for (const u of [0.38, 0.5, 0.62]) {
        at(d, t0 + span * u, d.hw - 0.45, o); at(d, t0 + span * u, -(d.hw - 0.45), q);
        const y = rise * 4 * u * (1 - u) - sink * (1 - 4 * u * (1 - u));
        bar(m, [o[0], o[1] + y, o[2]], [q[0], q[1] + y, q[2]], 0.35, 0.35);
      }
    }
  }
  if (d.b === 'cable') {
    // one pylon at the end of the hung span, cables fanning out to both edges of the deck
    const [t0, t1] = d.main, H = 30;
    at(d, t0, 0, o);
    const top = [o[0], o[1] + H, o[2]];
    for (const side of [-1, 1]) {
      at(d, t0, side * (d.hw + 1.6), q);
      bar(out.white, [q[0], foot, q[2]], [q[0], q[1] + 1, q[2]], 1.1, 1.1);
      bar(out.white, [q[0], q[1] + 1, q[2]], top, 0.9, 0.9);
      for (let k = 1; k <= 7; k++) {
        at(d, t0 + ((t1 - t0) * k) / 7.6, side * d.hw, q);
        bar(out.dark, [top[0], top[1] - 1 - k * 0.5, top[2]], [q[0], q[1] + 0.2, q[2]], 0.07, 0.07);
      }
      for (let k = 1; k <= 3; k++) {                       // back stays
        at(d, Math.max(0, t0 - k * 14), side * d.hw, q);
        bar(out.dark, [top[0], top[1] - 1 - k * 0.5, top[2]], [q[0], q[1] + 0.2, q[2]], 0.07, 0.07);
      }
    }
    bar(out.white, top, [top[0], top[1] + 3.5, top[2]], 0.12, 0.12);        // the wind vane mast
  }
  if (d.b === 'victory') obelisks(d, out);
  if (!d.os && !d.nr && (d.b === 'steelarch' || (d.b === 'girder' && d.hw > 4))) {   // (nr: lamps and railings drawn by hand, piers kept)
    const step = 28, h = 9;
    for (let t = step / 2; t < d.len; t += step) {
      const hw = BORN_NEW && d.ws ? wideAt(d, t) : d.hw;        // (Pasilansilta is twice as wide at one end as at the other)
      for (const side of [-1, 1]) {
        if (RIGA && d.rs && !railedAt(d, t, side > 0 ? 1 : 2)) continue;           // (none between two halves of one bridge)
        at(d, t, side * (hw - 0.25), o);
        bar(out.dark, [o[0], o[1], o[2]], [o[0], o[1] + h, o[2]], 0.16, 0.16);
        at(d, t, side * (hw - 1.6), q);
        bar(out.dark, [o[0], o[1] + h, o[2]], [q[0], o[1] + h + 0.15, q[2]], 0.12, 0.12);
        block(out.lamp, q[0], o[1] + h - 0.02, q[2], 1, 0, 0.3, 0.14, o[1] + h + 0.1);
      }
    }
  }
}

// Slab, portal beams, railings and structure of the decks inside one sector: a group, or null.
export function buildDeckBodies(world, s) {
  const S = world.meta.sector.size;
  const out = { concrete: [], rail: [], white: [], steel: [], dark: [], lamp: [], arch: [], red: [], stone: [] };
  const group = new THREE.Group(), dam = RIGA ? { pos: [], col: [] } : null;
  const body = out.concrete, e0 = [0, 0, 0, 0], e1 = [0, 0, 0, 0];
  for (const d of world.decks) {
    if (d.own || d.bare || (TOOME_PREVIEW && d.name === 'Kaarsild')) continue;       // (bare: only its top is drawn here, the rest is a model's, src/world/hml/life.js; Kaarsild: tools/tartu/blender/kaarsild.py)
    if (d.x1 < s.x0 || d.x0 > s.x0 + S || d.z1 < s.z0 || d.z0 > s.z0 + S) continue;
    measure(d);
    const P = d.pts, last = P.length - 1;
    const rail = d.b === 'arch' || d.b === 'cable' ? out.white : d.b === 'victory' ? out.dark : out.rail;
    const beam = (i) => {                                // across the end of a deck
      edges(d, i, e0);
      const q = P[i], r = q.length - 1, h = depth(d, i);
      if (TOOME_PREVIEW) {                               // (its top along the deck's own dip: straight across it stood 12 cm over the middle of Vabadussild's road)
        const n = r - 2, p = (k, y) => [e0[0] + (e0[2] - e0[0]) * k / n, y, e0[1] + (e0[3] - e0[1]) * k / n];
        for (let k = 0; k < n; k++) quad(body, p(k, q[2 + k]), p(k + 1, q[3 + k]), p(k, q[2 + k] - h), p(k + 1, q[3 + k] - h));
        return;
      }
      quad(body, [e0[0], q[2], e0[1]], [e0[2], q[r], e0[3]], [e0[0], q[2] - h, e0[1]], [e0[2], q[r] - h, e0[3]]);
    };
    const railOn = (i, bit) => (d.rs ? (d.rs[i] & d.rs[i + 1] & bit) !== 0 : d.rail && i >= d.rail[0] && i < d.rail[1]);
    // piers of a long span over dry land: a wall across under the deck, where no road runs below
    // (prOwn: its piers are drawn by whoever set it, the Nõmme footbridge's V legs; their push for a car below stays)
    for (const [px, pz, n] of d.prOwn ? [] : d.pr || []) {
      if (px < s.x0 || px >= s.x0 + S || pz < s.z0 || pz >= s.z0 + S) continue;
      let k = 0, best = Infinity;
      for (let i = 0; i < P.length; i++) { const q = Math.hypot(P[i][0] - px, P[i][1] - pz); if (q < best) { best = q; k = i; } }
      const a = P[Math.max(k - 1, 0)], b = P[Math.min(k + 1, last)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const top = Math.min(P[k][2], P[k][P[k].length - 1]) - SLAB + 0.05;
      if (RIGA && !d.wall) { parts.riga.pier(dam, world, px, pz, (b[0] - a[0]) / l, (b[1] - a[1]) / l, (d.ws ? d.ws[k] : d.hw) * 0.8, top, n || 0); continue; }      // (src/world/riga/bridgelook.js)
      block(body, px, world.heightAt(px, pz) - 0.6, pz, (b[0] - a[0]) / l, (b[1] - a[1]) / l, 0.45, (d.ws ? d.ws[k] : d.hw) * (RIGA && d.wall ? 0.99 : 0.8), top);
    }
    for (const end of ASHORE[d.name] ? [false, true] : []) {
      const i0 = end ? last : 0, { out: reach, in: under } = ASHORE[d.name];
      if (P[i0][0] < s.x0 || P[i0][0] >= s.x0 + S || P[i0][1] < s.z0 || P[i0][1] >= s.z0 + S) continue;
      const at = ashore(world, d, end), foot = (p, y) => [p[0], Math.min(y - 0.3, world.heightAt(p[0], p[2]) - 0.7), p[2]];
      for (const u of [0, 1]) for (let i = 0; i < OUTS.length - 1; i++) {
        const p = at(OUTS[i] * reach, u), q = at(OUTS[i + 1] * reach, u);
        quad(body, p, q, foot(p, p[1]), foot(q, q[1]));
      }
      let i = i0, on = 0;
      for (const way = end ? -1 : 1; on < under; i += way) {
        edges(d, i, e0); edges(d, i + way, e1); on += Math.hypot(P[i + way][0] - P[i][0], P[i + way][1] - P[i][1]);
        const h0 = depth(d, i) - 0.05, h1 = depth(d, i + way) - 0.05;
        for (const [k, c] of [[0, 2], [2, P[i].length - 1]]) {
          const p = [e0[k], P[i][c] - h0, e0[k + 1]], q = [e1[k], P[i + way][c] - h1, e1[k + 1]];
          quad(body, p, q, foot(p, p[1]), foot(q, q[1]));
        }
      }
      edges(d, i, e0);
      const h = depth(d, i) - 0.05, ya = P[i][2] - h, yb = P[i][P[i].length - 1] - h, on8 = (k) => [e0[0] + (e0[2] - e0[0]) * k / 8, ya + (yb - ya) * k / 8, e0[1] + (e0[3] - e0[1]) * k / 8];
      for (let k = 0; k < 8; k++) { const p = on8(k), q = on8(k + 1); quad(body, p, q, foot(p, p[1]), foot(q, q[1])); }
    }
    if (d.fw || FOOTWAY[d.name]) {
      const f = footways(d, (i) => inRect(d, i, s.x0, s.z0, S));
      if (f) { f.receiveShadow = true; f.matrixAutoUpdate = false; group.add(f); }
    }
    const mid = Math.floor(last / 2);
    if (d.w && inRect(d, Math.min(mid, last - 1), s.x0, s.z0, S)) structure(world, d, out);
    for (let i = 0; i < last; i++) {
      if (!inRect(d, i, s.x0, s.z0, S)) continue;
      edges(d, i, e0); edges(d, i + 1, e1);
      const a = P[i], b = P[i + 1], r = a.length - 1, ha = depth(d, i), hb = depth(d, i + 1);
      const la = [e0[0], a[2], e0[1]], ra = [e0[2], a[r], e0[3]], lb = [e1[0], b[2], e1[1]], rb = [e1[2], b[r], e1[3]];
      const dn = (p, h) => [p[0], p[1] - h, p[2]];
      if (d.wall) {
        // a ramp between retaining walls: solid sides down into the ground, and a parapet on top
        const foot = (p) => Math.min(p[1] - 0.2, world.heightAt(p[0], p[2])) - 0.5;
        if (RIGA) { edges(d, i, e0, 0.28); edges(d, i + 1, e1, 0.28); }        // (its walls as they are beside a highway: src/world/riga/damwall.js)
        for (const [pa, pb, bit] of [[la, lb, 1], [ra, rb, 2]]) {
          if (RIGA) { const k = bit === 1 ? 0 : 2; parts.riga.damSide(dam, pa, pb, [e0[k], pa[1], e0[k + 1]], [e1[k], pb[1], e1[k + 1]], foot(pa), foot(pb), railOn(i, bit)); continue; }
          const up = railOn(i, bit) ? 0.85 : 0;
          quad(body, [pa[0], pa[1] + up, pa[2]], [pb[0], pb[1] + up, pb[2]], [pa[0], foot(pa), pa[2]], [pb[0], foot(pb), pb[2]]);
        }
        continue;
      }
      if (RIGA) parts.riga.slab(dam, la, ra, lb, rb, ha, hb);
      else {
        quad(body, dn(la, ha), dn(ra, ha), dn(lb, hb), dn(rb, hb));        // underside
        quad(body, la, lb, dn(la, ha), dn(lb, hb));                        // sides
        quad(body, ra, rb, dn(ra, ha), dn(rb, hb));
      }
      if (RIGA && d.tube) { parts.riga.tube(dam, out.lamp, world, d, i, ha, hb); continue; }        // (a street tunnel: its walls, mouths and lamps, src/world/riga/damwall.js)
      if (i === 0) beam(0);
      if (i === last - 1) beam(last);
      if (NEW_PREVIEW && i === 0) footing(world, d, false, body);
      if (NEW_PREVIEW && i === last - 1) footing(world, d, true, body);
      if (!d.os && !d.nr && (railOn(i, 1) || railOn(i, 2))) {
        edges(d, i, e0, 0.15); edges(d, i + 1, e1, 0.15);
        const sides = [];
        if (railOn(i, 1)) sides.push([e0[0], e0[1], a[2], e1[0], e1[1], b[2]]);
        if (railOn(i, 2)) sides.push([e0[2], e0[3], a[r], e1[2], e1[3], b[r]]);
        for (const [xa, za, ya, xb, zb, yb] of sides) {
          // a low kerb, two bars and a post, instead of a solid wall
          for (const [lo, hi] of [[0, 0.22], [0.5, 0.58], [RAIL - 0.1, RAIL]]) quad(rail, [xa, ya + lo, za], [xb, yb + lo, zb], [xa, ya + hi, za], [xb, yb + hi, zb]);
          const k = 0.1 / (Math.hypot(xb - xa, zb - za) || 1);
          quad(rail, [xa, ya, za], [xa + (xb - xa) * k, ya, za + (zb - za) * k], [xa, ya + RAIL, za], [xa + (xb - xa) * k, ya + RAIL, za + (zb - za) * k]);
          if (d.b === 'victory') {                         // Võidu sild: crossed iron bars between the rails
            const n = Math.max(1, Math.round(Math.hypot(xb - xa, zb - za) / 1.1));
            for (let j = 0; j < n; j++) {
              const p = (u, lo) => [xa + (xb - xa) * u, ya + (yb - ya) * u + lo, za + (zb - za) * u];
              bar(rail, p(j / n, 0.22), p((j + 1) / n, RAIL - 0.1), 0.035, 0.035);
              bar(rail, p((j + 1) / n, 0.22), p(j / n, RAIL - 0.1), 0.035, 0.035);
            }
          }
        }
      }
    }
  }
  if (RIGA) parts.riga.cast(dam, out.concrete);
  for (const [name, arr] of Object.entries(out)) {
    if (arr.length === 0) continue;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(arr), 3));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, MATS[name]);
    mesh.castShadow = name !== 'lamp';
    mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    group.add(mesh);
  }
  if (dam && dam.pos.length) { const m = parts.riga.damMesh(dam); m.matrixAutoUpdate = false; group.add(m); }
  if (group.children.length === 0) return null;
  group.userData.dispose = () => { for (const m of group.children) m.geometry.dispose(); };
  return group;
}
