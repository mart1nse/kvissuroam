// Raised sidewalks in Hämeenlinna, the pilot block (Martin, 21 Dec 2026: "Do you have info on kerbs and sidewalks? All
// the area between houses is flat"; ChatGPT's plan of 22 Dec, agents/from-chatgpt.md: real visible height between the
// street and the walk, look only, a Palokunnankatu block with a zebra, a driveway and a corner first, then compare).
// One block of Palokunnankatu (house numbers 7 to 14, between the two cross streets): on each side a granite kerb some
// 9 cm over the carriageway's edge and the walk behind it at that height, falling 1.5 % towards the gutter, its back
// edge going down into the ground (no floating slab). It comes down to the street's own level at the corner's crossings
// (the zebras across the cross streets) and to a 3 cm lip at a courtyard's driveway, each over a smooth run.
// Since 22 Dec 2026 the car rides up on it (Martin: "city kerbs also should actually impact car so that it drives actually
// over them"): its rise is a bump of the world's ground (`walkRise`), so the wheels, the knock of a kerb and what stands
// on the walk all go by it (`?kerbwalk=0` without).
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { grainy, metreUV } from '../grain.js';
import { still } from '../../still.js';

export const KERBWALK = !(typeof location !== 'undefined' && /[?&]kerbwalk=0/.test(location.search));

const H = 0.12;          // the kerb's exposed granite (12 cm: Martin's street pictures of 22 Dec 2026 show it about so)
const CAP = 0.15;        // the kerb stone's top, then the walk
const BEVEL = 0.012;
// the carriageway's middle line (Digiroad's link, as the bake drew the street, 6 m wide) and the walks along it
const BLOCKS = [{
  name: 'Palokunnankatu 7-14',
  line: [[2662.9, 1004.4], [2732.9, 977.1], [2785.9, 957.9]],
  hw: 3.0,
  // [side (+1 to the line's right in the map's x and z: south here, -1 north), from, to (m along the line), walk width]
  walks: [[1, 9.5, 124.0, 6.0], [-1, 9.5, 124.0, 3.4]],
  // a parking bay: the kerb set back by `depth` between the bulges at the crossings, an S over `run` m each end (Martin's
  // street pictures of 22 Dec 2026: cars along the south side, the kerb swinging out round them at each end); its setts
  // are an area of the map (tools/fin/bake.py `_bay`, the same figures): [side, from, to, depth, run]
  bays: [[1, 20, 112, 2.2, 3.5]],
  // lamps hung on a wire across the street (the same pictures): metres along the line, and the wire's two ends (m from
  // the line, north negative) on the house fronts
  lamps: { at: [16, 44, 72, 100], ends: [-7.0, 12.5], up: 8.4, hang: 7.0, mid: 1.0 },
  // where the walk comes down: [side, from, to, lip (m over the street), run (m of the smooth fall each side)]
  cuts: [
    [1, -50, 9.5, 0, 1.8], [-1, -50, 9.5, 0, 1.8],            // the corner by the zebras (west)
    [1, 124.0, 200, 0, 1.8], [-1, 124.0, 200, 0, 1.8],        // the corner at the east end
    [-1, 75.0, 79.0, 0.03, 1.5],                              // the courtyard's driveway on the north side
  ],
}];

function bayAt(s, side, bays) {
  let d = 0;
  for (const [bs, a, b, depth, run] of bays || []) {
    if (bs !== side) continue;
    const t = Math.min(1, Math.max(0, Math.min(s - a, b - s) / run));
    d = Math.max(d, depth * t * t * (3 - 2 * t));
  }
  return d;
}

function lipAt(s, side, cuts) {
  let h = H;
  for (const [cs, a, b, lip, run] of cuts) {
    if (cs !== side) continue;
    const d = Math.max(a - s, s - b, 0), t = Math.min(1, d / Math.max(run, 0.01));
    h = Math.min(h, lip + (H - lip) * t * t * (3 - 2 * t));
  }
  return h;
}

// points along a polyline every `step` m (and at its corners): [x, z, tx, tz, s]
function along(line, from, to, step, extra = []) {
  const out = [], segs = [];
  let L = 0;
  for (let i = 1; i < line.length; i++) {
    const [ax, az] = line[i - 1], [bx, bz] = line[i], l = Math.hypot(bx - ax, bz - az);
    segs.push([ax, az, (bx - ax) / l, (bz - az) / l, L, l]); L += l;
  }
  const at = (s) => {
    let g = segs[segs.length - 1];
    for (const q of segs) if (s <= q[4] + q[5]) { g = q; break; }
    const u = s - g[4];
    return [g[0] + g[2] * u, g[1] + g[3] * u, g[2], g[3], s];
  };
  const ss = new Set();
  for (let s = from; s < to; s += step) ss.add(+s.toFixed(3));
  ss.add(to);
  for (const q of segs) if (q[4] > from && q[4] < to) ss.add(q[4]);
  for (const s of extra) if (s > from && s < to) ss.add(+s.toFixed(3));
  for (const s of [...ss].sort((a, b) => a - b)) out.push(at(s));
  return out;
}

function walkGeometry(world, B, [side, from, to, W]) {
  // the cut points each get rows of their own so the falls are smooth
  const pos = [], col = [], idx = [];
  const stone = [0.66, 0.66, 0.69], walk = [0.44, 0.435, 0.44], dark = [0.3, 0.3, 0.31], pale = [0.6, 0.595, 0.58];
  // (rows of their own at each cut's ends and where its falls end, so a lip is reached and flat where it should be)
  const keys = B.cuts.filter((c) => c[0] === side).flatMap(([, a, b, , run]) => [a - run, a, b, b + run]);
  // (the bay's S curves get rows of their own every 0.35 m, so the kerb's swing is round)
  for (const [bs, a, b, , run] of B.bays || []) {
    if (bs !== side) continue;
    for (const [s0, s1] of [[a, a + run], [b - run, b]]) for (let s = s0; s <= s1; s += 0.35) keys.push(s);
  }
  const rows = along(B.line, from, to, 0.75, keys);
  // a cross-section: [offset from the line, height over the kerb's datum or 'g' for under the ground there, colour]
  // (and in front of the kerb a pale band of flat stones a third of a metre wide, the gutter the pictures show between
  // the setts and the granite)
  const NC = 9, JOIN = 5;
  for (const [x, z, tx, tz, s] of rows) {
    const nx = -tz * side, nz = tx * side;            // out from the carriageway
    const o = B.hw + bayAt(s, side, B.bays), w = B.hw + W - o;
    const ground = (px, pz) => world.heightAt(px, pz) - (B.rise ? B.rise.at(px, pz) : 0);   // (under the walk, not its top)
    const h = lipAt(s, side, B.cuts), y0 = ground(x + nx * o, z + nz * o);
    const top = h, back = h + 0.015 * w;
    const yb = ground(x + nx * (o + w), z + nz * (o + w));
    const sec = [
      [o - 0.34, 0.012, pale],
      [o - 0.01, 0.012, pale],
      [o, -0.06, dark],
      [o, Math.max(0, top - BEVEL), stone],
      [o + Math.min(BEVEL, top), top, stone],
      [o + CAP, top + 0.0015 * CAP, stone],
      [o + CAP, top + 0.0015 * CAP, walk],
      [o + w, back, walk],
      [o + w + 0.35, Math.min(back - 0.25, yb - y0 - 0.12), walk],
    ];
    for (const [o, dy, c] of sec) {
      pos.push(x + nx * o, y0 + dy, z + nz * o);
      col.push(...c);
    }
  }
  for (let r = 0; r + 1 < rows.length; r++) {
    for (let k = 0; k + 1 < NC; k++) {
      if (k === JOIN) continue;                        // (the stone's and the walk's colours meet at one place)
      const a = r * NC + k, b = a + 1, c = a + NC, d = c + 1;
      // (wound so the tops face up and the kerb's face looks at the street, on both sides: ChatGPT's replay of #2285, 22 Dec
      // 2026, found every top facing down, so the walk was drawn from below only)
      if (side < 0) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
    }
  }
  let g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g = g.toNonIndexed();                                // hard edges: the kerb's face, its bevel and the top apart
  g.computeVertexNormals();
  return g;
}

// The lamps hung on wires across the street: each wire two straight runs from the house fronts down to the lamp, a
// shade of dark metal and under it the lit glass. One piece for the wires and shades, one for the glass.
function lampGeometry(world, B) {
  const L = B.lamps, wires = [], glass = [];
  const grey = new THREE.Color(0x2c2e31);
  const paint = (g, c) => { g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.toArray(a, i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); if (g.attributes.uv) g.deleteAttribute('uv'); return g; };
  for (const s of L.at) {
    const [[x, z, tx, tz]] = along(B.line, s, s + 0.01, 1);
    const nx = -tz, nz = tx, at = (o) => [x + nx * o, z + nz * o];
    const [lx, lz] = at(L.mid), ly = world.heightAt(lx, lz) + L.hang;
    for (const e of L.ends) {
      const [ex, ez] = at(e), ey = world.heightAt(ex, ez) + L.up;
      const a = new THREE.Vector3(ex, ey, ez), b = new THREE.Vector3(lx, ly + 0.55, lz), len = a.distanceTo(b);
      const g = new THREE.CylinderGeometry(0.012, 0.012, len, 4, 1, true);
      g.applyMatrix4(new THREE.Matrix4().lookAt(a, b, new THREE.Vector3(0, 1, 0)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2)));
      g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2);
      wires.push(paint(g, grey));
    }
    wires.push(paint(new THREE.CylinderGeometry(0.02, 0.02, 0.4, 5, 1, true).translate(lx, ly + 0.35, lz), grey));
    wires.push(paint(new THREE.CylinderGeometry(0.08, 0.34, 0.24, 14, 1, false).translate(lx, ly + 0.08, lz), grey));
    glass.push(paint(new THREE.CylinderGeometry(0.3, 0.18, 0.08, 14, 1, false).translate(lx, ly - 0.08, lz), new THREE.Color(0xfff1d2)));
  }
  const strip = (gs) => { for (const g of gs) g.deleteAttribute('normal'); const m = mergeGeometries(gs); m.computeVertexNormals(); return m; };
  return [strip(wires), strip(glass)];
}

// What the walks raise the ground by, for the car and everything that stands on the ground (Martin, 22 Dec 2026: "city
// kerbs also should actually impact car so that it drives actually over them"): the gutter band, the kerb's face over 3 cm,
// the walk's top falling to the gutter and its back edge going down. 0 off the walks.
function walkRise(B) {
  const segs = [];
  let L = 0;
  for (let i = 1; i < B.line.length; i++) {
    const [ax, az] = B.line[i - 1], [bx, bz] = B.line[i], l = Math.hypot(bx - ax, bz - az);
    segs.push([ax, az, (bx - ax) / l, (bz - az) / l, L, l]); L += l;
  }
  const xs = B.line.map((p) => p[0]), zs = B.line.map((p) => p[1]), far = B.hw + Math.max(...B.walks.map((w) => w[3])) + 1;
  const at = (x, z) => {
    // (the nearest piece of the line: its place along and across)
    let s = 0, lat = 0, best = Infinity;
    for (let k = 0; k < segs.length; k++) {
      const [ax, az, tx, tz, s0, l] = segs[k], dx = x - ax, dz = z - az;
      const u = Math.max(0, Math.min(l, dx * tx + dz * tz)), px = dx - tx * u, pz = dz - tz * u, d = px * px + pz * pz;
      if (d < best) { best = d; s = s0 + u; lat = -dx * tz + dz * tx; }
    }
    const side = lat >= 0 ? 1 : -1, a = Math.abs(lat);
    if (a < B.hw - 0.5 || a > far) return 0;
    let walk = null;
    for (let k = 0; k < B.walks.length; k++) { const w = B.walks[k]; if (w[0] === side && s >= w[1] && s <= w[2]) { walk = w; break; } }
    if (!walk) return 0;
    const o = B.hw + bayAt(s, side, B.bays), end = B.hw + walk[3], h = lipAt(s, side, B.cuts);
    if (a < o - 0.34) return 0;
    if (a < o) return 0.012;
    if (a < o + 0.03) return 0.012 + (h - 0.012) * (a - o) / 0.03;
    if (a < end) return h + 0.015 * (a - o);
    if (a < end + 0.35) return (h + 0.015 * (end - o)) * (1 - (a - end) / 0.35);
    return 0;
  };
  return { x0: Math.min(...xs) - far, z0: Math.min(...zs) - far, x1: Math.max(...xs) + far, z1: Math.max(...zs) + far, at };
}

// The pilot's walks, built once when the car comes within 450 m of the block and its ground is in.
export function createKerbWalks(scene, world, { shadows = true } = {}) {
  const done = new Set();
  // (the rise goes into the world's ground at once, so the car meets the kerb wherever it comes from; the walks'
  // drawing is made later, near, on the ground under them)
  if (KERBWALK) for (const B of BLOCKS) { B.rise = walkRise(B); world.addBump(B.rise); }
  let mat = null, lampMat = null, glassMat = null;
  return {
    update(car) {
      if (!KERBWALK || !car) return;
      for (const B of BLOCKS) {
        const [x, z] = B.line[1];
        if (done.has(B.name) || Math.hypot(car.x - x, car.z - z) > 450 || !B.line.every(([px, pz]) => world.ready(px, pz))) continue;
        done.add(B.name);
        mat ||= grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete');
        const group = still(new THREE.Group());
        group.name = `hml kerb walks ${B.name}`;
        for (const w of B.walks) {
          const geo = metreUV(walkGeometry(world, B, w), 'concrete');
          const m = new THREE.Mesh(geo, mat);
          m.name = 'hml raised walk';
          m.castShadow = shadows; m.receiveShadow = shadows;
          group.add(m);
        }
        if (B.lamps) {
          const [wg, gg] = lampGeometry(world, B);
          lampMat ||= new THREE.MeshLambertMaterial({ vertexColors: true });
          glassMat ||= new THREE.MeshBasicMaterial({ vertexColors: true });
          const w = new THREE.Mesh(wg, lampMat), g = new THREE.Mesh(gg, glassMat);
          w.name = 'hml hung lamps'; g.name = 'hml hung lamps glass';
          w.castShadow = shadows;
          group.add(w, g);
        }
        scene.add(group);
      }
    },
  };
}
