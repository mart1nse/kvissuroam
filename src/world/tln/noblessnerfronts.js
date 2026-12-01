// Noblessner's new blocks round the marina (Martin, 1 Dec 2026: "a few more facades please. for instance the puente
// side facing the port and expand the area of buildings that get better facades"), from his Street View shots of the
// promenade and the square (May 2024) and the Land Board's oblique air photos of 2023 and 2024. Tallinn only.
//   - the promenade's four terraced blocks (Puente's among them): salmon brick between white floor slabs, tall windows,
//     glass balconies with pale glass rails, the ground floor glazed with dark frames;
//   - the block at the square's west corner: dark brown brick with white-framed windows, the red and the blue stripes
//     running up it with round portholes in the red one, a white ground floor;
//   - the courtyard block behind it: dark red-brown brick with bands of glass balconies.
// The map's models keep their shapes: their walls get one of three small pictures that repeat along them, each
// storey at the same height round the whole block. Built in steps through the work queue within 450 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { plainColours } from './culture.js';

const PPM = 20;
const STYLES = {
  slab: { TW: 6.4, TH: 31 },
  stripe: { TW: 28.8, TH: 27 },
  dark: { TW: 7.2, TH: 27 },
};
// the blocks: map square, its corner, the model's base id, a point inside, how far its walls reach, the style
const BLOCKS = [
  { key: '-9_3', x0: -6560, z0: 1120, base: 159, mid: [-6491, 1216], reach: 34, style: 'slab', wall: 0xc39282 },
  { key: '-9_3', x0: -6560, z0: 1120, base: 164, mid: [-6461, 1235], reach: 34, style: 'slab', wall: 0xc39282 },
  { key: '-9_3', x0: -6560, z0: 1120, base: 173, mid: [-6423, 1259], reach: 34, style: 'slab', wall: 0xc39282 },
  { key: '-9_3', x0: -6560, z0: 1120, base: 166, mid: [-6395, 1278], reach: 34, style: 'slab', wall: 0xc39282 },
  { key: '-10_3', x0: -7200, z0: 1120, base: 282, mid: [-6673, 1279], reach: 48, style: 'stripe', wall: 0x4f403c },
  { key: '-10_3', x0: -7200, z0: 1120, base: 283, mid: [-6710, 1323], reach: 52, style: 'dark', wall: 0x6a4a42 },
];
const MID = [-6560, 1260];

export function noblessnerFrontWalls(walls) {
  for (const B of BLOCKS) plainColours(walls, B.key, B.x0, B.z0, [{ base: B.base, x: B.mid[0], z: B.mid[1], wall: B.wall, roof: 0x8d8c88, reach: B.reach }]);
}

const rand = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
function metres(cv, w, h) {
  const g = cv.getContext('2d'), sx = cv.width / w, sy = cv.height / h;
  const X = (s) => s * sx, Y = (y) => (h - y) * sy;
  return {
    g, X, Y, sx, sy,
    r(s0, y0, s1, y1, col) { g.fillStyle = col; g.fillRect(X(s0), Y(y1), (s1 - s0) * sx, (y1 - y0) * sy); },
    ell(s, y, rx, ry, col) { g.fillStyle = col; g.beginPath(); g.ellipse(X(s), Y(y), rx * sx, ry * sy, 0, 0, Math.PI * 2); g.fill(); },
  };
}
// a brick ground: courses as faint lines, a few lighter and darker bricks
function brick(P, w, h, base, seed) {
  const r = rand(seed), g = P.g;
  P.r(0, 0, w, h, base);
  for (let y = 0; y < h; y += 0.15) { g.fillStyle = 'rgba(255,245,235,0.10)'; g.fillRect(0, P.Y(y), P.X(w), 1); }
  for (let i = 0; i < w * h * 1.5; i++) { const t = r() - 0.5; g.fillStyle = t > 0 ? `rgba(255,240,230,${t * 0.2})` : `rgba(30,15,10,${-t * 0.25})`; g.fillRect(P.X(r() * w), P.Y(r() * h), 0.3 * P.sx, 0.08 * P.sy); }
}
// a window: frame, dark glass with a little sky, a glazing bar
function win(P, s0, y0, s1, y1, frame = '#3a3d42', bar = true) {
  P.r(s0 - 0.08, y0 - 0.08, s1 + 0.08, y1 + 0.08, frame);
  P.r(s0, y0, s1, y1, '#39434e');
  P.g.fillStyle = 'rgba(200,220,235,0.22)'; P.g.fillRect(P.X(s0), P.Y(y1), (s1 - s0) * 0.45 * P.sx, (y1 - y0) * 0.55 * P.sy);
  if (bar) P.r((s0 + s1) / 2 - 0.03, y0, (s0 + s1) / 2 + 0.03, y1, frame);
}

// the terraced blocks: a 6.4 m bay; white slab edges at every floor, salmon brick, a window and a glazed balcony
function* paintSlab(cv) {
  const W = 6.4, H = 31, P = metres(cv, W, H), FH = 3.15, G = 4.4;
  brick(P, W, H, '#c4917f', 3);
  yield;
  // the ground floor: shop glazing in dark frames
  P.r(0, 0, W, G, '#4a4d52');
  for (let s = 0.2; s < W - 0.3; s += 2.1) { P.r(s, 0.15, s + 1.9, G - 0.35, '#3a4652'); P.g.fillStyle = 'rgba(200,220,235,0.2)'; P.g.fillRect(P.X(s), P.Y(G - 0.35), 0.8 * P.sx, 2 * P.sy); }
  for (let y = G, k = 0; y < H - 1; y += FH, k++) {
    P.r(0, y - 0.05, W, y + 0.38, '#eeebe5');                       // the slab's white edge
    P.r(0, y + 0.38, W, y + 0.45, 'rgba(0,0,0,0.18)');
    win(P, 0.55, y + 0.95, 1.85, y + 2.85);
    // the balcony: a deep glazed recess, its glass rail pale over the lower part
    P.r(2.6, y + 0.45, 6.0, y + FH - 0.05, '#3c4550');
    P.r(2.75, y + 0.6, 5.85, y + FH - 0.25, '#45525e');
    P.g.fillStyle = 'rgba(205,225,235,0.42)'; P.g.fillRect(P.X(2.6), P.Y(y + 1.55), 3.4 * P.sx, 1.1 * P.sy);
    P.r(2.6, y + 1.5, 6.0, y + 1.58, '#d9dcdc');
    if (k % 2) P.r(4.2, y + 0.6, 4.27, y + FH - 0.25, '#2f3338');
    if (k % 3 === 0) yield;
  }
}

// the block at the square's corner: dark brick, white-framed windows; three 9.6 m bays, the first with the red stripe and
// its portholes, the third with the blue one, the middle plain
function* paintStripe(cv) {
  const W = 28.8, H = 27, P = metres(cv, W, H), FH = 3.0, G = 4.0;
  brick(P, W, H, '#4c3d39', 7);
  yield;
  P.r(0, G, 1.6, H, '#c04a3e');                                     // the red stripe
  P.r(19.2 + 6.4, G, 19.2 + 8.0, H, '#7fa6cf');                     // the blue one
  P.r(0, 0, W, G, '#eeece6');                                      // the white ground floor
  for (let b = 0; b < 3; b++) for (const s of [2.2, 4.4, 8.4]) win(P, b * 9.6 + s - 0.05, 0.4, b * 9.6 + s + 1.4, G - 0.5, '#3b3e43', false);
  P.r(0.3, 0.2, 1.4, 3.0, '#2f3236'); P.r(10.0, 0.2, 11.1, 3.0, '#2f3236');   // doors
  for (let y = G, k = 0; y < H - 1.2; y += FH, k++) {
    P.ell(0.8, y + 1.5, 0.45, 0.6, '#e6e2da'); P.ell(0.8, y + 1.5, 0.36, 0.5, '#3a4450');
    for (let b = 0; b < 3; b++) {
      const o = b * 9.6;
      for (const s of [2.2, 4.4]) win(P, o + s, y + 0.7, o + s + 1.25, y + 2.5, '#f0eee9');
      if (b !== 0) win(P, o + 0.3, y + 0.7, o + 1.3, y + 2.5, '#f0eee9', false);
      win(P, o + 6.75, y + 0.7, o + 7.65, y + 2.5, '#f0eee9', false);
      win(P, o + 8.35, y + 0.7, o + 9.4, y + 2.5, '#f0eee9');
    }
    yield;
  }
  P.r(0, H - 0.6, W, H, '#3a302d');
}

// the courtyard block: dark red-brown brick, a window and a glass balcony each bay
function* paintDark(cv) {
  const W = 7.2, H = 27, P = metres(cv, W, H), FH = 3.0, G = 3.8;
  brick(P, W, H, '#6b4b43', 13);
  yield;
  P.r(0, 0, W, 0.5, '#4a3a35');
  for (const s of [0.6, 3.9]) win(P, s, 0.8, s + 2.4, G - 0.4, '#2f3236');
  for (let y = G, k = 0; y < H - 1; y += FH, k++) {
    win(P, 0.7, y + 0.7, 2.1, y + 2.5, '#d8d4cc');
    P.r(3.2, y + 0.3, 6.8, y + 2.7, '#3a434d');
    P.g.fillStyle = 'rgba(205,225,235,0.38)'; P.g.fillRect(P.X(3.1), P.Y(y + 1.3), 3.8 * P.sx, 1.0 * P.sy);
    P.r(3.1, y + 0.2, 6.9, y + 0.32, '#cfcac2');
    if (k % 3 === 0) yield;
  }
}
const PAINT = { slab: paintSlab, stripe: paintStripe, dark: paintDark };

export function createNoblessnerFronts(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  void shadows;

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    const s = paintScale();
    const tex = {};
    for (const [name, st] of Object.entries(STYLES)) {
      const cv = document.createElement('canvas');
      cv.width = Math.max(8, Math.round(st.TW * PPM * s)); cv.height = Math.max(8, Math.round(st.TH * PPM * s));
      yield 'frame';
      for (const _ of PAINT[name](cv)) yield;
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping;
      tex[name] = t;
    }
    const geo = { slab: [[], [], []], stripe: [[], [], []], dark: [[], [], []] };
    for (const B of BLOCKS) {
      const sec = world.sectors.get((Math.floor((B.x0 + 800) / 640) + 512) * 4096 + (Math.floor((B.z0 + 800) / 640) + 512));
      if (!sec || !sec.buildings || !sec.buildings.nv) continue;
      const Bd = sec.buildings;
      const sk = (Bd.skin ||= {
        pq: new Int16Array(Bd.buf.slice(Bd.offset, Bd.offset + Bd.nv * 6)), nq: new Int8Array(Bd.buf, Bd.offset + Bd.nv * 6, Bd.nv * 3),
        kind: new Uint8Array(Bd.buf, Bd.offset + Bd.nv * 12, Bd.nv), base: new Int16Array(Bd.buf.slice(Bd.offset + Bd.nv * 13, Bd.offset + Bd.nv * 15)),
      });
      const { pq, nq, kind, base } = sk, sx0 = sec.x0, sz0 = sec.z0, st = STYLES[B.style], [pos, nor, uv] = geo[B.style];
      // one ground for the whole block, so each storey runs round it at one height
      let g0 = Infinity;
      for (let a = 0; a < 8; a++) g0 = Math.min(g0, gy(B.mid[0] + Math.cos(a) * B.reach * 0.75, B.mid[1] + Math.sin(a) * B.reach * 0.75));
      for (let t = 0; t < kind.length; t += 3) {
        if (base[t] !== B.base || kind[t] === 1 || Math.abs(nq[t * 3 + 1]) > 0.3 * 127) continue;
        const a0 = t * 3, P = [0, 1, 2].map((i) => [sx0 + pq[a0 + i * 3] * 0.05, pq[a0 + i * 3 + 1] * 0.01, sz0 + pq[a0 + i * 3 + 2] * 0.05]);
        if (Math.hypot((P[0][0] + P[1][0] + P[2][0]) / 3 - B.mid[0], (P[0][2] + P[1][2] + P[2][2]) / 3 - B.mid[1]) > B.reach) continue;
        let nx = nq[t * 3] / 127, nz = nq[t * 3 + 2] / 127;
        const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
        const ux = nz, uz = -nx;
        const ex = P[1][0] - P[0][0], ey = P[1][1] - P[0][1], ez = P[1][2] - P[0][2], fx = P[2][0] - P[0][0], fy = P[2][1] - P[0][1], fz = P[2][2] - P[0][2];
        const cx = ey * fz - ez * fy, cz = ex * fy - ey * fx;
        for (const i of cx * nx + cz * nz >= 0 ? [0, 1, 2] : [0, 2, 1]) {
          const p = P[i];
          pos.push(p[0] + nx * 0.06, p[1], p[2] + nz * 0.06); nor.push(nx, 0, nz);
          uv.push((p[0] * ux + p[2] * uz) / st.TW, Math.max(0.001, Math.min(0.999, (p[1] - g0) / st.TH)));
        }
        if (jobs.late()) yield;
      }
      yield;
    }
    for (const name of Object.keys(STYLES)) {
      const [pos, nor, uv] = geo[name];
      if (!pos.length) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.computeBoundingSphere();
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: tex[name] }));
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      yield 'frame';
      jobs.upload(tex[name]);
      yield;
    }
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !BLOCKS.every((B) => world.ready(...B.mid))) return;
      built = true;
      jobs.add(build, 'noblessner fronts');
    },
  };
}
