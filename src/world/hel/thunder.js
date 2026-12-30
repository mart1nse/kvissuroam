// The Helsinki Thunder street circuit of 1997 round Sörnäinen (?fin=1&city=helsinki; Martin, 23 Dec 2026: "use the same streets and
// barriers and logos etc and buidl them on the current houses/facades ... go frame by frame and pick up again as many details as
// possible ... use blender"): its concrete wall slab by slab, the fences and hoardings behind it, tyres with their belts, boards, the
// footbridges in white cloth, stands, tents, lorries, the big screen. Where each stands is thunderplan.js, what each looks like is
// Blender's (tools/hel/thunder/blender/things.py), the road under it is the city's own map. Nobody stands anywhere: "no people".
//
// Light by its making: every kind is copies of one shape in squares of ground, fine near the car and a tenth of its triangles past
// that; the wall's boxes are slabs in line brought together (some 1,100 for 2,400 slabs) in the world's own grid.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { createShelf } from '../shelf.js';
import { DATA } from '../../city.js';
import { SURFACE } from '../data.js';
import { addSnags } from '../../cars/snag.js';
import { snagBlocks } from '../snagblocks.js';
import { ktx2Ready } from '../../ktx2.js';
import { gridOf, GRID_LINE, RAPLA_BOX } from '../../race/grid.js';
import THUNDER from '../../race/thunder.json';
import { AD_TAP, tapMarks, tapPaint, tapTick } from './thundertap.js';
import { askBake, bakedBytes, bakedCopies, bakedLot, bakedModels, ownPicture } from '../tln/bake.js';
import { createThunderLine } from './thunderline.js';
import { flatPaint } from '../tln/culture.js';
import { FACE, boardSeen } from './thunderads.js';
import { thunderGround } from './thunderground.js';
import { thunderWear } from './thundermarks.js';
import { createThunderLitter } from './thunderlitter.js';
import { createThunderTyres, thunderRows } from './thundertyres.js';
import { thunderGantry } from './thundergantry.js';
import { ACROSS, ARROWS, BOARDS, BRIDGES, CLOTHS, EDGE, ESCAPE, GANTRY, HATCHED, HEIGHTS, LANES, MARQUEES, N, P, PARKING, ROUND, SCRUB, STANDS, TARMAC, THICK, THINGS, ZEBRAS, behind, edgeAt, facing, find, wall, wallBoxes, wallOut, wallSnags } from './thunderplan.js';

const X0 = 800, X1 = 1840, Z0 = 7790, Z1 = 8730, NEAR = 420;          // (the course's box; built as the car comes this near to it)
const WIDE = 4.8;                                                        // m: a bay of a stand
const TOP = 1.12;                                                       // m: the wall
// (where a car is put for a lap: the boards one sees from there keep their corners open)
const OPEN = 60, byStart = (x, z) => { const [a, b] = THUNDER.pts[THUNDER.spawn]; return (x - a) * (x - a) + (z - b) * (z - b) < OPEN * OPEN; };
const gap = (x, z) => Math.max(X0 - x, x - X1, Z0 - z, z - Z1, 0);

// ---- how much ground each lone thing takes, as a car meets it: [u0, u1, v0, v1]
const ROOM = {
  sanders: [-3, 3, 0, 0.12], sd2: [-1.8, 1.8, 0, 0.12], spartek: [-1.5, 1.5, 0, 0.12], vision: [-3.85, 3.85, 0, 2.6], lampboard: [-0.6, 1.75, 0, 0.7], startlights: [-0.5, 0.5, 0.15, 1.05],
  bottle: [-1.1, 1.1, -1.1, 1.1], cart: [-1.25, 1.25, -0.55, 0.55], lorrya: [-8, 7.9, -1.4, 1.4], lorryb: [-8, 7.9, -1.4, 1.4], lorryc: [-8, 7.9, -1.4, 1.4], crane: [-5.2, 5.2, -2.6, 2.6],
};
ROOM.sandersG = ROOM.sanders;
const box = (x, z, yaw, [u0, u1, v0, v1]) => { const c = Math.cos(yaw), s = Math.sin(yaw), u = (u0 + u1) / 2, v = (v0 + v1) / 2; return { x: x + u * c + v * s, z: z - u * s + v * c, yaw, hx: (u1 - u0) / 2, hz: (v1 - v0) / 2 }; };
const placed = ([model, side, st, out, turn]) => { const [x, z, ax, az] = edgeAt(side, st, out); return [model, x, z, facing(ax, az) + turn]; };
// a bridge: the middle of the course at its station, how far each tower's middle stands from it, the way its name is read from
function bridgeOf(st) {
  const l = edgeAt(1, st, THICK + 0.45 + 1.2 + wallOut(1, st)), r = edgeAt(-1, st, THICK + 0.45 + 1.2 + wallOut(-1, st)), dx = l[0] - r[0], dz = l[1] - r[1], w = Math.sqrt(dx * dx + dz * dz);
  return { x: (l[0] + r[0]) / 2, z: (l[1] + r[1]) / 2, l, r, w, yaw: Math.atan2(-dz, dx) };                     // (u across the course, to the driver's left)
}

// before the map's squares load (src/world/hel/world.js): nothing of the map's grows or stands on the course, the walls and what
// stands behind them are solid
export function thunderWorld(world) {
  world.noSteps = (x, z) => !clearOfThunder(x, z, 1.1);                     // (no house's front steps down onto the wall or the course: houseparts.js)
  world.addClearing({ bushes: true, test: (x, z) => {
    if (x < X0 - 5 || x > X1 + 5 || z < Z0 - 5 || z > Z1 + 5) return false;
    if (find(x, z).out < 1.9) return true;
    for (const b of keepOff()) { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.yaw), s = Math.sin(b.yaw); if (Math.abs(dx * c - dz * s) < b.hx + 1.2 && Math.abs(dx * s + dz * c) < b.hz + 1.2) return true; }
    return false;
  } });
  // (a slab under a deck is a pier with a top of its own: a box stands on whatever floor the car asking is on, so up on the viaduct
  // it would be a wall across the road)
  const under = (b) => decksOver(world, b.x, b.z, b.hx), solids = [], piers = [];
  for (const b of [...wallBoxes(), ...keepOff()]) {
    if (!under(b)) { solids.push({ x: b.x, z: b.z, yaw: b.yaw, hx: b.hx, hz: b.hz, high: b.ax === undefined ? 0 : TOP, scrub: b.scrub ?? SCRUB }); continue; }
    const c = Math.cos(b.yaw), s = Math.sin(b.yaw), y = HEIGHTS[Math.round(b.st ?? find(b.x, b.z).i) % N] ?? 3;
    piers.push([b.x, b.z, -s, -c, b.hx, y + TOP + 1.5, b.hz, 0, (b.scrub ?? SCRUB) + 0.35]);           // (1.5: a pier holds a car whose wheels are a metre and more under its top; 0.35: a box's own rub, which a pier has none of)
  }
  world.addSolids(solids); world.addPiers(piers);
  // (a hard hit on any of it bounces and swings the car round: physics.js; the tyres before it are bodies of their own)
  world.wallSwing = true;
  // (and the blocks that catch whoever rides a wall round a turn: src/cars/snag.js)
  addSnags(world, wallSnags());
  thunderRows(world);
  thunderGround(world.vectors);
  // (under Itäväylä the bridge stands on the round pillars of tools/hel/blender/thunder_underpass.py, not on a wall of ours)
  for (const d of world.decks) if (d.name === 'Itäväylä' && d.w) d.clear = [1823, 8018, 12];
  roadOf(world.vectors);
  // between the walls it is all race track: tarmac to a wheel, whatever strip of a street's middle the map has there
  const mapAt = world.surfaceAt;
  world.surfaceAt = function (x, z, y) {
    const s = mapAt.call(this, x, z, y);
    if (s === SURFACE.PAVED || s > SURFACE.GRAVEL || x < X0 || x > X1 || z < Z0 || z > Z1) return s;
    return find(x, z).out < 0.4 && (y === undefined || y - this.heightAt(x, z) < 0.9) ? SURFACE.PAVED : s;
  };
}
// The road of it: one sheet of old street tarmac from wall to wall over whatever the map has there today (lanes, a median, tram
// beds, a kerb line), its tone one all over, and none of today's lines on it (a viaduct's over it keeps its own)
function roadOf(vectors) {
  const grown = (side) => EDGE[side].map((q, i) => { const [ox, oz] = EDGE[-side][i], dx = q[0] - ox, dz = q[1] - oz, l = Math.sqrt(dx * dx + dz * dz); return [q[0] + dx / l * 0.7, q[1] + dz / l * 0.7]; });
  const outer = grown(1), hole = grown(-1).reverse();                       // (the other way round: a hole to either way of filling)
  (vectors.overPaint ||= []).push({ outer, holes: [hole], cover: '#f00' });
  const tones = (vectors.toneOver ||= []);
  tones.push({ outer, holes: [hole], tone: 'rgb(170,133,44)' });
  for (const [a, b, k0, k1, r, g, fine] of TARMAC) {
    const l = [], w = [];
    for (let s = a; s < b + 2; s += 2) { const q = Math.min(s, b); l.push(cross(q, k0)); w.push(cross(q, k1)); }
    tones.push({ outer: [...l, ...w.reverse()], tone: `rgb(${r},${g},${fine})` });
  }
  for (const [st, k, m, r] of ROUND) { const [x, z] = cross(st, k); tones.push({ outer: Array.from({ length: 14 }, (_, i) => [x + m * Math.cos(i * 0.4488), z + m * Math.sin(i * 0.4488)]), tone: `rgb(${r},128,68)` }); }
  const was = vectors.markSkip;
  vectors.markSkip = (x, z, level) => (level !== 1 && x > X0 && x < X1 && z > Z0 && z < Z1 && find(x, z).out < 0.7) || (was ? was(x, z, level) : false);
  vectors.markSkip.baked = true;                                              // (the squares' own lines too: roads.js)
}
// (is there a deck of the map's over the place: its middle line within its half width and what the box reaches)
let boxes = null;
function decksOver(world, x, z, r) {
  boxes ||= world.decks.map((d) => { let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (const p of d.pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); } const w = (d.ws ? Math.max(...d.ws) : d.hw) + 1; return { d, w, b: [x0 - w, z0 - w, x1 + w, z1 + w] }; }).filter((q) => q.b[0] < X1 && q.b[2] > X0 && q.b[1] < Z1 && q.b[3] > Z0);
  for (const { d, w, b } of boxes) {
    if (x + r < b[0] || x - r > b[2] || z + r < b[1] || z - r > b[3]) continue;
    for (let i = 0; i + 1 < d.pts.length; i++) {
      const p = d.pts[i], q = d.pts[i + 1], ex = q[0] - p[0], ez = q[1] - p[1], l = ex * ex + ez * ez || 1, t = Math.max(0, Math.min(1, ((x - p[0]) * ex + (z - p[1]) * ez) / l)), gx = x - p[0] - ex * t, gz = z - p[1] - ez * t;
      if (gx * gx + gz * gz < (w + r) * (w + r)) return true;
    }
  }
  return false;
}
let OFF = null;
function keepOff() {
  if (OFF) return OFF;
  OFF = [];
  for (const q of THINGS) if (ROOM[q[0]]) { const [m, x, z, yaw] = placed(q); OFF.push(box(x, z, yaw, ROOM[m])); }
  for (const [side, st, n, back] of STANDS) { const [x, z, ax, az] = edgeAt(side, st, back + wallOut(side, st)); OFF.push(box(x, z, facing(ax, az), [-WIDE * n / 2, WIDE * n / 2, 0.5, 9.4])); }
  for (const [, st, sl, sr] of BRIDGES) {
    const b = bridgeOf(st);
    for (const [q, way] of [[b.l, sl], [b.r, sr]]) { const yaw = facing(q[2], q[3]); OFF.push(box(q[0], q[1], yaw, [-1.1, 1.1, -1.2, 1.2]), box(q[0], q[1], yaw, way > 0 ? [1.1, 9.4, -1, 1] : [-9.4, -1.1, -1, 1])); }
  }
  for (const side of [1, -1]) { const [x, z, ax, az] = edgeAt(side, GANTRY.at, 1.3); OFF.push(box(x, z, facing(ax, az), [-0.7, 0.7, -0.7, 0.7])); }
  return OFF;
}
export const thunderSolids = () => keepOff();
// (whether a round thing of r metres stands clear of the course and its walls: the metro's pillars ask)
export const clearOfThunder = (x, z, r) => x < X0 - 9 || x > X1 + 9 || z < Z0 - 9 || z > Z1 + 9 || find(x, z).out > r;

// ---- the streets' own paint of 1997 (thunderplan.js: LANES and the rest), worn; a step a thing
const WHITE = 0xb9b7b5, WORN = 0xa3a1a1, KIND = { lane: [3, 6, 0.13, WHITE], short: [1, 3, 0.14, WHITE], line: [0, 0, 0.12, WHITE], red: [0, 0, 0.07, 0x7d655f], yellow: [0, 0, 0.12, 0xb49a58] };
// across the course at a station: the place at a share from the left wall to the right
const cross = (st, k) => { const a = edgeAt(1, st), b = edgeAt(-1, st); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; };
const wide = (st) => { const a = edgeAt(1, st), b = edgeAt(-1, st), x = b[0] - a[0], z = b[1] - a[1]; return Math.sqrt(x * x + z * z); };
function* painted(paint) {
  // a strip from station a to b at a share, w wide, cut at every station so it bends with the road
  // (the share a figure, or a function of the station)
  const strip = (a, b, k, w, hex) => {
    const at = typeof k === 'function' ? k : () => k;
    for (let s = a; s < b - 0.01;) { const e = Math.min(b, Math.floor(s + 1.001)), h0 = w / 2 / wide(s), h1 = w / 2 / wide(e), k0 = at(s), k1 = at(e); paint.quad(cross(s, k0 - h0), cross(s, k0 + h0), cross(e, k1 + h1), cross(e, k1 - h1), hex); s = e; }
  };
  for (const [a, b, k, kind] of LANES) {
    const [on, off, w, hex] = KIND[kind];
    if (!on) strip(a, b, k, w, hex); else for (let s = a, i = 0; s + on / 2 <= b; s += (on + off) / 2, i++) strip(s, s + on / 2, k, w, i % 5 === 3 ? WORN : hex);
    yield 0;
  }
  // zebras: bars half a metre wide along the road and half a metre of air
  for (const [st, k0, k1, long, back] of ZEBRAS) {
    const w = wide(st), n = Math.floor(((k1 - k0) * w - 1.2) / 1.0), at = (u, v) => cross(st + v / 2, k0 + (u + 0.6) / w);
    for (let i = 0; i < n; i++) {
      paint.quad(at(i + 0.2, -long / 2), at(i + 0.7, -long / 2), at(i + 0.7, long / 2), at(i + 0.2, long / 2), i % 4 === 2 ? WORN : WHITE, 2);
      if (back) paint.quad(at(i + 0.2, -long / 2 - 2.2), at(i + 0.62, -long / 2 - 2.2), at(i + 0.62, -long / 2 - 1.8), at(i + 0.2, -long / 2 - 1.8), WORN);
    }
    yield 0;
  }
  for (const [st, k0, k1, w] of ACROSS) { const n = Math.ceil((k1 - k0) * wide(st) / 3); for (let i = 0; i < n; i++) { const a = k0 + (k1 - k0) * i / n + 0.012, b = k0 + (k1 - k0) * (i + 1) / n - (i === n - 1 ? 0.012 : -0.012); paint.quad(cross(st - w / 4, a), cross(st - w / 4, b), cross(st + w / 4, b), cross(st + w / 4, a), w > 0.3 ? WHITE : WORN); } }
  // arrows, 5 m long: a shaft and a head, a turning one bent over at its end
  for (const [st, k, turn] of ARROWS) {
    const w = wide(st), e = (u, v) => cross(st + v / 2, k + u / w), shaft = (u0, v0, u1, v1, t) => { const x = u1 - u0, y = v1 - v0, l = Math.sqrt(x * x + y * y), a = -y / l * t, b = x / l * t; paint.quad(e(u0 - a, v0 - b), e(u0 + a, v0 + b), e(u1 + a, v1 + b), e(u1 - a, v1 - b), WHITE); };
    if (!turn) { shaft(0, 0, 0, 3.4, 0.09); paint.quad(e(-0.34, 3.4), e(0.34, 3.4), e(0.01, 5), e(-0.01, 5), WHITE); continue; }
    shaft(0, 0, 0, 2.9, 0.09); shaft(0, 2.8, -turn * 0.55, 3.7, 0.09);
    paint.quad(e(-turn * 0.45, 3.0), e(-turn * 0.6, 4.35), e(-turn * 1.45, 3.92), e(-turn * 1.43, 3.88), WHITE);
  }
  yield 0;
  for (const [side, a, b, deep, w] of PARKING) {
    const k = (st, d) => (side === 1 ? d / wide(st) : 1 - d / wide(st));
    for (let s = a; s <= b; s += w / 2) paint.quad(cross(s - 0.025, k(s, 0.3)), cross(s + 0.025, k(s, 0.3)), cross(s + 0.025, k(s, deep)), cross(s - 0.025, k(s, deep)), WORN);
    strip(a, b, (s) => k(s, deep), 0.11, WHITE);
  }
  {
    const bars = (p, q, long) => { const x = q[0] - p[0], z = q[1] - p[1], l = Math.sqrt(x * x + z * z), ux = x / l, uz = z / l, e = (u, v) => [p[0] + ux * u - uz * v, p[1] + uz * u + ux * v]; for (let i = 0; i + 0.5 < l; i++) paint.quad(e(i, -long / 2), e(i + 0.5, -long / 2), e(i + 0.5, long / 2), e(i, long / 2), i % 3 ? WHITE : WORN); };
    bars(...ESCAPE.zebra, 2.6);
    const [p, q] = ESCAPE.line, x = q[0] - p[0], z = q[1] - p[1], l = Math.sqrt(x * x + z * z), nx = -z / l, nz = x / l;
    for (const o of [-0.13, 0.13]) for (let i = 0; i < 20; i++) { const e = (t, d) => [p[0] + x * t + nx * (o + d), p[1] + z * t + nz * (o + d)]; paint.quad(e(i / 20, -0.05), e(i / 20, 0.05), e((i + 1) / 20, 0.05), e((i + 1) / 20, -0.05), 0xb49a58); }
  }
  for (const [side, a, b, deep] of HATCHED) {
    const k = (st, d) => (side === 1 ? d / wide(st) : 1 - d / wide(st)), top = (s) => deep * Math.sin(Math.PI * (s - a) / (b - a));
    for (let s = a; s < b; s += 0.5) strip(s, s + 0.5, (q) => k(q, top(q)), 0.14, WHITE);
    for (let s = a + 0.8; s < b - 0.8; s += 0.8) paint.quad(cross(s, k(s, 0.2)), cross(s + 0.12, k(s, 0.2)), cross(s + 0.62, k(s + 0.6, top(s + 0.6) - 0.1)), cross(s + 0.5, k(s + 0.5, top(s + 0.5) - 0.1)), WORN);
  }
}

async function picture() {
  const k = ktx2Ready();
  if (k && !/[?&]ktx2=0/.test(location.search)) try { return await k.loadAsync(`${DATA}bake/thunder-ads.ktx2`); } catch (e) { console.warn('thunder-ads.ktx2', e?.message || e); }
  const t = await new THREE.TextureLoader().loadAsync(`${DATA}bake/thunder-ads.jpg`);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// (the slab of a side nearest a station that has no board yet, within 12 m)
function slabAt(W, side, st, taken) {
  let best = null, far = 6;
  for (let i = 0; i < W.length; i++) {
    const s = W[i];
    if (s.side !== side || s.end || taken.has(s)) continue;
    const d = Math.abs(((s.st - st + N * 1.5) % N) - N / 2);
    if (d < far) { far = d; best = s; }
  }
  return best;
}
// how far a board `half` metres to each side of its slab's middle must stand out for the slabs beside it not to cover its ends: in a bend the wall
// comes round in front of it (up to 8 cm: the name's last letters were in the concrete). A board stands 2.8 cm out by itself (`onwall` in things.py)
const HALF = { wanders: 2.35, wsmall: 1.1, wd2: 1.58, wpartek: 1.55, werics: 3.3 };
HALF.wandersG = HALF.wanders; HALF.wsmallG = HALF.wsmall;
function outOf(W, slab, half) {
  const c = Math.cos(slab.yaw), s = Math.sin(slab.yaw), i = W.indexOf(slab);
  let most = 0;
  for (let j = Math.max(0, i - 2); j <= i + 2 && j < W.length; j++) {
    if (W[j].run !== slab.run) continue;
    const { a, b } = W[j], ax = a[0] - slab.x, az = a[1] - slab.z, bx = b[0] - slab.x, bz = b[1] - slab.z;
    const u0 = ax * c - az * s, v0 = ax * s + az * c, du = bx * c - bz * s - u0, dv = bx * s + bz * c - v0;
    for (const u of [u0, u0 + du, -half, half]) { const t = (u - u0) / (du || 1); if (Math.abs(u) <= half && t > -1e-6 && t < 1 + 1e-6) most = Math.max(most, -(v0 + dv * t)); }
  }
  return Math.max(0, most - 0.018);
}

export function createThunder(scene, world, { shadows = true, phone = false, sun = null, clunk = null } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'helsinki thunder';
  scene.add(group);
  // (the course's far squares are not in the page yet as it is built: their heights beside it are a small file of its own, read here and let
  // go again: tools/hel/thunder/heights.py)
  let land = null;
  const h = (x, z) => {
    if (world.ready(x, z)) return world.heightAt(x, z);
    if (land !== null) {
      const { H, x0, z0, nx, nz, res } = land, c = Math.floor((x - x0) / res), r = Math.floor((z - z0) / res), i = r * nx + c;
      if (c >= 0 && r >= 0 && c < nx - 1 && r < nz - 1 && H[i] && H[i + 1] && H[i + nx] && H[i + nx + 1]) {
        const u = (x - x0) / res - c, v = (z - z0) / res - r;
        return ((H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + nx] * (1 - u) + H[i + nx + 1] * u) * v) * land.step + land.off;
      }
    }
    const { i } = find(x, z);
    return i < 0 ? world.heightAt(x, z) : HEIGHTS[i % N];                  // (never without a height)
  };
  let built = false, done = false, wear = null;
  const loose = createThunderLitter({ world, phone, sun, clunk });
  const tyres = createThunderTyres(world, { shadows, phone });
  const adBoards = [];                                                       // (the Anderson's boards as they stand: thunderads.js)
  const worn = /[?&]pline=0/.test(location.search) ? null : createThunderLine(group, world);
  function* build() {
    let map = null, failed = false;
    askBake('thunder');
    askBake('thunder-ground');
    picture().then((t) => { map = t; }, (e) => { failed = true; console.warn('thunder-ads', e?.message || e); });
    const M = yield* bakedModels('thunder');
    if (!M) { done = true; return; }
    while (!map && !failed) yield 'wait';
    const buf = yield* bakedBytes('thunder-ground');
    if (buf) { const [x0, z0, nx, nz, res, step, off] = new Float32Array(buf, 0, 8); land = { H: new Uint16Array(buf, 32), x0, z0, nx, nz, res, step, off }; }
    if (map) { map.name = 'thunder boards'; map.anisotropy = phone ? 2 : 8; ownPicture('ads', AD_TAP ? () => tapPaint(map) : map); ownPicture('adslit', map); jobs.upload(map); yield; }
    // ---- everything as copies: a list a model, then a piece a square of ground
    const lists = new Map(), put = (name, x, y, z, yaw, c, k = 1, climb = 0) => { if (FACE[name]) adBoards.push([name, x, y, z, yaw]); let l = lists.get(name); if (!l) lists.set(name, (l = [])); l.push([x, y, z, yaw, c, k, climb]); };
    // a thing `half` metres to each side of its middle along its u, leaning along the ground with it
    const laid = (name, x, z, yaw, half, c, k = 1, sink = 0.02) => { const cu = Math.cos(yaw) * half, su = -Math.sin(yaw) * half, a = h(x - cu, z - su), b = h(x + cu, z + su); put(name, x, (a + b) / 2 - sink, z, yaw, c, k, (b - a) / (2 * half)); };
    const W = wall(), YELLOW = new THREE.Color(1.18, 0.86, 0.28);
    for (let i = 0; i < W.length; i++) {
      // (each slab cast and weathered on its own: grey, a few browner, a few near white; the ends at a gap painted yellow)
      const s = W[i], n = Math.sin(i * 12.9898) * 43758.5453, r = n - Math.floor(n), g = 0.84 + 0.26 * r, c = s.end ? YELLOW : i % 23 === 7 ? new THREE.Color(1.2, 1.18, 1.12) : new THREE.Color(g * (r > 0.8 ? 1.06 : 1), g, g * (r > 0.8 ? 0.9 : 1.01));
      laid(i % 3 === 1 ? 'slabb' : 'slab', s.x, s.z, s.yaw, 1.2 * s.k, c, [s.k, 1, 1]);
      if (jobs.late()) yield;
    }
    lists.set('slabfar', [...(lists.get('slab') || []), ...(lists.get('slabb') || [])]);
    for (const f of behind()) { laid(f.model, f.x, f.z, f.yaw, 1.2 * f.k, undefined, [f.k, 1, 1]); if (jobs.late()) yield; }
    // (a board on the wall lies on the slab nearest its place, one a slab; one on the fence behind follows the wall's way)
    const taken = new Set(), boarded = [];
    for (const [model, side, st] of BOARDS) {
      if (jobs.late()) yield;
      if (model[0] !== 'w') { const [x, z, ax, az] = edgeAt(side, st, wallOut(side, st)); laid(model, x, z, facing(ax, az), 1.2, undefined, 1, 0); continue; }
      const best = slabAt(W, side, st, taken);
      if (best) { taken.add(best); boarded.push([best, HALF[model] || 1.2]); const out = outOf(W, best, HALF[model] || 1.2); laid(model, best.x - Math.sin(best.yaw) * out, best.z - Math.cos(best.yaw) * out, best.yaw, 1.2 * best.k, undefined, [Math.min(1, best.k), 1, 1], 0); }
    }
    for (const q of THINGS) { const [m, x, z, yaw] = placed(q); put(m, x, h(x, z) - 0.03, z, yaw); if (jobs.late()) yield; }
    yield;
    for (const [side, st, n, back] of STANDS) {
      if (jobs.late()) yield;
      const [x, z, ax, az] = edgeAt(side, st, back + wallOut(side, st)), yaw = facing(ax, az), c = Math.cos(yaw), s = -Math.sin(yaw);
      let y = Infinity;
      for (const u of [-n * WIDE / 2, 0, n * WIDE / 2]) for (const v of [0.8, 5, 9]) y = Math.min(y, h(x + c * u + ax * v, z + s * u + az * v));
      for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * WIDE; for (const k of ['stand', 'standfar', 'standunder']) put(k, x + c * u, y, z + s * u, yaw); }
    }
    yield;
    for (const [name, x, z, yaw, y] of CLOTHS) put(name, x, y, z, yaw);
    for (const [name, st, sl, sr] of BRIDGES) {
      const b = bridgeOf(st), y = Math.max(h(b.x, b.z), h(b.l[0], b.l[1]), h(b.r[0], b.r[1])) - 0.02, n = Math.max(1, Math.round((b.w - 2.4) / 4)), k = (b.w - 2.4) / (n * 4), c = Math.cos(b.yaw), s = -Math.sin(b.yaw);
      for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * 4 * k; put('deck', b.x + c * u, y, b.z + s * u, b.yaw, undefined, [k, 1, 1]); put('deckin', b.x + c * u, y, b.z + s * u, b.yaw, undefined, [k, 1, 1]); }
      put(name, b.x, y, b.z, b.yaw);
      for (const [q, side, way] of [[b.l, 1, sl], [b.r, -1, sr]]) {
        put('tower', q[0], y, q[1], b.yaw);
        // (its stairs down along the wall's back, `way` the wall's own way: with the lap on the right, against it on the left)
        const on = way * -side, ox = Math.sin(b.yaw) * on * 1.1, oz = Math.cos(b.yaw) * on * 1.1;
        put('stairs', q[0] + ox, y, q[1] + oz, b.yaw - on * Math.PI / 2);
      }
    }
    yield;
    for (const [side, a, b, back] of MARQUEES) {
      const p = edgeAt(side, a, back), q = edgeAt(side, b, back), dx = q[0] - p[0], dz = q[1] - p[1], l = Math.sqrt(dx * dx + dz * dz), n = Math.round(l / 5), yaw = facing(p[2] + q[2], p[3] + q[3]), c = Math.cos(yaw), s = -Math.sin(yaw), mx = (p[0] + q[0]) / 2, mz = (p[1] + q[1]) / 2;
      let y = Infinity;
      for (const u of [-l / 2, 0, l / 2]) y = Math.min(y, h(mx + c * u, mz + s * u));
      for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * 5; put('marquee', mx + c * u, y, mz + s * u, yaw); }
      for (const e of [-1, 1]) put('gable', mx + c * e * n * 2.5, y, mz + s * e * n * 2.5, yaw);
    }
    {
      const l = edgeAt(1, GANTRY.at, 1.3), r = edgeAt(-1, GANTRY.at, 1.3), dx = l[0] - r[0], dz = l[1] - r[1], w = Math.sqrt(dx * dx + dz * dz), yaw = Math.atan2(-dz, dx), x = (l[0] + r[0]) / 2, z = (l[1] + r[1]) / 2, y = h(x, z), n = Math.round((w + 1) / 4), k = (w + 1) / (n * 4), c = Math.cos(yaw), s = -Math.sin(yaw);
      for (let i = 0; i < n; i++) { const u = (i - (n - 1) / 2) * 4 * k; put('lattice', x + c * u, y, z + s * u, yaw, undefined, [k, 1, 1]); }
      put(GANTRY.name, x, y, z, yaw, undefined, [Math.min(1, (w - 0.6) / 15.6), 1, 1]);
      for (const q of [l, r]) put('leg', q[0], h(q[0], q[1]) - 0.05, q[1], yaw);
    }
    yield;
    const on = createShelf(group, phone);          // (a phone's many small lists on shared ones: src/world/shelf.js)
    // ---- the pieces: what is seen how far (m, a computer's; a phone's near half of it), in squares of ground `cut` wide. A kind with a far
    // form gives way to it at `near`, both of a square in one ball, so one of the two is drawn (still.js)
    const f = phone ? 0.5 : 1;
    const KINDS = [
      { fine: ['slab', 'slabb'], far: 'slabfar', near: 50, reach: 700, cut: 60 }, { fine: ['stand'], far: 'standfar', near: 60, reach: 900, cut: 60 },
    ];
    const SEEN = { fence: [240, 80], hoard: [420, 80], planks: [240, 60], standunder: [200, 60], deck: [700, 90], deckin: [110, 90], marquee: [600, 90], lattice: [420, 90] };
    const PLAIN = new Set(['deckin', 'standunder', 'fence']);                               // (casts no shadow worth drawing)
    const cells = (l, cut) => { const m = new Map(); for (const e of l) { const k = `${Math.floor(e[0] / cut)} ${Math.floor(e[2] / cut)}`; let c = m.get(k); if (!c) m.set(k, (c = [])); c.push(e); } return m; };
    const told = (name) => M[name] || (console.warn(`thunder: no model ${name}`), null);
    for (const K of KINDS) {
      yield;
      const far = cells(lists.get(K.far) || [], K.cut), fine = [], near = K.near * f;
      for (const n of K.fine) { yield; fine.push([n, cells(lists.get(n) || [], K.cut)]); }
      yield;
      for (const [k, l] of far) {
        const F = bakedCopies(told(K.far), l, { shadows, within: K.reach, beyond: near, name: `thunder ${K.far}` });
        for (const m of F) m.userData.casts = true;
        for (const [n, c] of fine) if (c.has(k)) F.push(...bakedCopies(told(n), c.get(k), { within: near, name: `thunder ${n}` }));
        const ball = F[0].boundingSphere.clone();
        for (const m of F) ball.union(m.boundingSphere);
        for (const m of F) { m.boundingSphere = ball; on.add(m); }
        if (jobs.late()) yield;
      }
      for (const n of [K.far, ...K.fine]) lists.delete(n);
    }
    for (const [name, l] of lists) {
      if (!SEEN[name] || !told(name)) continue;
      const [within, cut] = SEEN[name];
      for (const c of cells(l, cut).values()) {
        for (const m of bakedCopies(M[name], c, { shadows: shadows && !PLAIN.has(name), within: within > 400 ? within : within * f, name: `thunder ${name}` })) on.add(m);
        if (jobs.late()) yield;
      }
      lists.delete(name);
      if (jobs.late()) yield;
    }
    // (the rest stands a few times at most: boards, tents, lorries, towers. One piece a part for each 120 m, the boards on the wall apart)
    for (const [flat, within] of [[true, 260 * (phone ? 0.7 : 1)], [false, 600]]) {
      yield;
      const all = [];
      for (const [name, l] of lists) if ((name[0] === 'w') === flat && told(name)) for (const [x, y, z, yaw, , k] of l) all.push([x, y, z, M[name], yaw, k, FACE[name] ? adBoards.findIndex((b) => b[0] === name && b[1] === x && b[3] === z) : -1]);
      for (const c of cells(all, 120).values()) for (const m of yield* bakedLot(c.map(([x, y, z, parts, yaw, k]) => [parts, x, y, z, yaw, k]), { shadows: shadows && !flat, within, name: flat ? 'thunder boards' : 'thunder things' })) {
        if (AD_TAP) tapMarks(m, c.map((q) => [q[3], q[6], q[6] >= 0 && byStart(q[0], q[2])]));      // (its drop and its loose corner: thundertap.js)
        on.add(m);
      }
    }
    yield* on.flush();
    on.add(snagBlocks('concrete', wallSnags(), h, { within: 260 * f, name: 'thunder blocks' }));
    // ---- the tyres and the cones, which move (thundertyres.js)
    yield* tyres.build(group, M, h);
    yield;
    // ---- the black gantry over the line (thundergantry.js)
    yield* thunderGantry(group, world);
    // ---- what the race painted: the start line, the grid's places
    const paint = flatPaint(h, 0.02);
    { const a = edgeAt(1, 0, -0.35), b = edgeAt(-1, 0, -0.35), l = Math.hypot(b[0] - a[0], b[1] - a[1]), tx = ((b[1] - a[1]) / l) * 0.3, tz = (-(b[0] - a[0]) / l) * 0.3; paint.quad([a[0] - tx, a[1] - tz], [b[0] - tx, b[1] - tz], [b[0] + tx, b[1] + tz], [a[0] + tx, a[1] + tz], 0xe8e6e0, 6); }
    {
      const G = gridOf(THUNDER), B = RAPLA_BOX;                             // (three abreast on the course: src/race/grid.js)
      for (let row = 0; row < 10; row++) for (let q = 0; q < B.row; q++) {
        const at = G.at(GRID_LINE - B.first - row * 5.4, (q - (B.row - 1) / 2) * B.col);
        const c = Math.cos(at.yaw), s = Math.sin(at.yaw), e = (u, v) => [at.x + c * u + s * v, at.z + s * u - c * v];             // (u to the car's right, v ahead)
        paint.quad(e(-1, 0), e(1, 0), e(1, -0.12), e(-1, -0.12), 0xdedcd6);
        for (const u of [-1, 0.88]) paint.quad(e(u, 0), e(u + 0.12, 0), e(u + 0.12, -0.9), e(u, -0.9), 0xdedcd6);
      }
    }
    for (const j of painted(paint)) if (j || jobs.late()) yield;
    const lines = paint.mesh();
    lines.name = 'thunder paint'; lines.userData.within = 200;
    on.add(lines);
    yield;
    // ---- the wear: iron in the road, leaves, what cars left on the wall, old markings (a slab with a board on it, or beside a long one, has none)
    const hidden = new Set();
    for (const [s, half] of boarded) { const i = W.indexOf(s), n = Math.max(0, Math.ceil((half - 1.2) / 2.4)); for (let j = i - n; j <= i + n; j++) hidden.add(j); }
    wear = yield* thunderWear({ group: on, h, boards: hidden, phone });
    yield* on.flush();
    // (and what lies loose, which a car's wind and wheels stir)
    yield* loose.build(group, h, wear?.bits ?? [], worn);
    land = null;
    done = true;
  }
  return {
    group, adBoards, adSeen: (camera) => group.visible && boardSeen(adBoards, camera),
    info: () => ({ built, done, pieces: group.children.length, line: worn?.info(), boards: adBoards.length, marks: wear?.marks ?? 0, bits: wear?.bits.length ?? 0, loose: loose.info(), tyres: tyres.info() }), loose,
    // every frame, driving: the tyres and cones that a car set going; the garage puts them back
    tick(at, dt, sound, own, others) { if (at && gap(at.x, at.z) < 60) tyres.tick(at, dt, sound, own, others); },
    mend: tyres.mend,
    // once a frame: round whom, our own car or null, the time, the other cars (what lies loose, and the iron under our wheels)
    drive(at, car, dt, others) { if (AD_TAP) tapTick(dt); if (done && at && gap(at.x, at.z) < 200) loose.update(at, car, dt, others); },
    update(car) {
      if (!car || gap(car.x, car.z) > NEAR) return;
      worn?.update(car);
      if (built) return;
      if (!world.ready(car.x, car.z) || !world.ready(P[0][0], P[0][1]) || !world.ready(P[880][0], P[880][1]) || !world.ready(P[212][0], P[212][1])) return;
      built = true;
      jobs.add(build, 'helsinki thunder');
    },
  };
}
