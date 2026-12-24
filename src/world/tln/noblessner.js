// Noblessner, the old submarine yard west of Lennusadam (Martin, 1 Dec 2026: "on the other side there is the iglupark
// and also the noblessneri sadam buildings, the valukoda etc."), from his Street View shots of the quays and the
// square (May 2024, May 2020, July 2024), the Land Board's 10 cm air photo (measured only, never pasted) and
// OpenStreetMap's names. Tallinn only.
//   - Noblessneri valukoda (the foundry, now PROTO and the theatre): the map's model keeps its shape; its walls get
//     pink-red brick with tall many-paned windows, a stone band between the floors, a corbelled cornice; NOBLESSNERI
//     VALUKODA under the gable over the square, the grey door with PROTO;
//   - Kai (the art centre and cinema in the old boiler hall): darker red-brown brick, arched windows, "Kai" on its
//     gable over the square;
//   - the quays: the big painted numbers 1 to 10 along the south quay and NOBLESSNER along the east one, as on the
//     air photo, in a soft off-white;
//   - the red crane lamps (lattice masts leaning out with a jib and red shades) on the square and along the
//     promenade to Iglupark; leaf-shaped planters with wooden rims, round café tables with red chairs by Kai;
//   - Lessner's ship propeller on the promenade by the sauna pods.
// Built in steps through the work queue when the car comes within 420 m; the pictures (two walls, a roof, the letters,
// the signs) are small and go to the graphics card a step each.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { plainColours } from './culture.js';
import { TALLINN } from '../../city.js';
import * as plant from '../plantings.js';

const KEY = '-9_3', X0 = -6560, Z0 = 1120, MID = [-6590, 1290];
const VALU = { base: 253, mid: [-6563, 1364], reach: 72, TW: 6, TH: 16 };
const KAI = { base: 282, mid: [-6560, 1266], reach: 50, TW: 5, TH: 14 };
const PPM = 24, RW = 10;
// the gables over the square (from the model: the wall's middle and its outward direction, degrees)
const VALU_GABLE = { x: -6604.0, z: 1338.8, ang: -147, top: 20.3 };
const KAI_GABLE = { x: -6580.8, z: 1299.6, ang: 123, top: 8.2 };

// the painted figures on the quays (middles, measured on the air photo), their tops towards the water
const SOUTH_UP = [0.502, -0.865], EAST_UP = [-0.849, -0.528];
const NUMBERS = [[-6697, 1235.6], [-6689, 1241.6], [-6677, 1248], [-6667, 1254.4], [-6657.6, 1259], [-6647, 1264], [-6637.6, 1269.4], [-6628, 1276], [-6618.4, 1281], [-6609, 1287]];
const WORD = { from: [-6590.5, 1281.6], to: [-6539.5, 1199.6], text: 'NOBLESSNER' };
// the red crane lamps: x, z, the way the jib points (degrees, 0 = +x), how far the mast leans
const CRANES = [
  [-6627.0, 1290.0, 60], [-6617.3, 1336.5, -30], [-6602.8, 1320.2, 150],          // the square
  [-6662.0, 1259.0, 60], [-6690.0, 1241.0, 60],                                      // the south quay (guessed between the numbers)
  [-6560.0, 1226.0, 150], [-6548.0, 1206.0, 150],                                    // the east quay by Kai (guessed)
  [-6507.3, 1190.5, 200], [-6497.2, 1175.0, 200], [-6485.0, 1157.0, 200], [-6472.0, 1141.0, 200], [-6463.0, 1128.4, 200],   // the promenade
];
// leaf-shaped planters: x, z, length, which way (degrees)
const PLANTERS = [[-6636, 1304, 5, 30], [-6634, 1310.5, 4.4, 30], [-6641, 1312.4, 4, 120], [-6606, 1308, 5, 60], [-6600, 1312, 4.2, 60],
  [-6496, 1188, 7, -55], [-6484, 1170, 6, -55], [-6472, 1152, 7, -55]];
const TABLES = [[-6610, 1321], [-6604, 1326], [-6608, 1328.5], [-6619, 1334], [-6611, 1333], [-6598, 1318], [-6614, 1316]];
const PROPELLER = [-6460.5, 1111.0];                    // at the quay's corner past the last sauna pods (Martin, 1 Dec)

export function noblessnerWalls(walls) {
  plainColours(walls, KEY, X0, Z0, [
    { base: VALU.base, x: VALU.mid[0], z: VALU.mid[1], wall: 0xb98376, roof: 0x5d5e61, reach: VALU.reach },
    { base: KAI.base, x: KAI.mid[0], z: KAI.mid[1], wall: 0xa47463, roof: 0x5a5b5e, reach: KAI.reach },
  ]);
}

// the planters' shrubs: leafy lumps like the map's own, laid with the map squares (src/world/plantings.js)
if (TALLINN) for (const [x, z, l, deg] of PLANTERS) { const a = (deg * Math.PI) / 180, c = Math.cos(a) * l * 0.3, s = Math.sin(a) * l * 0.3; plant.hedge([[x - c, z - s], [x + c, z + s]], 1.05, 1); }
// the map's props where the lamps, planters, tables and the propeller stand now
export function noblessnerClear(data) {
  const out = new Set();
  const hit = (x, z) => CRANES.some(([cx, cz]) => Math.hypot(x - cx, z - cz) < 2) || PLANTERS.some(([px, pz, l]) => Math.hypot(x - px, z - pz) < l / 2 + 1)
    || TABLES.some(([tx, tz]) => Math.hypot(x - tx, z - tz) < 1.8) || Math.hypot(x - PROPELLER[0], z - PROPELLER[1]) < 3;
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) if (hit(a[k + 1], a[k + 2])) out.add(`${key}:${k / data.stride}`);
  }
  return out;
}

const rand = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

// A painter in metres on a canvas of w x h metres (y up from the foot)
function metres(cv, w, h) {
  const g = cv.getContext('2d'), sx = cv.width / w, sy = cv.height / h;
  const X = (s) => s * sx, Y = (y) => (h - y) * sy;
  return {
    g, X, Y, sx, sy,
    r(s0, y0, s1, y1, col) { g.fillStyle = col; g.fillRect(X(s0), Y(y1), (s1 - s0) * sx, (y1 - y0) * sy); },
    arch(s, y0, y1, w, rise, col) {
      g.fillStyle = col; g.beginPath();
      g.moveTo(X(s - w / 2), Y(y0)); g.lineTo(X(s - w / 2), Y(y1));
      g.ellipse(X(s), Y(y1), (w / 2) * sx, rise * sy, 0, Math.PI, 0);
      g.lineTo(X(s + w / 2), Y(y0)); g.closePath(); g.fill();
    },
  };
}

// brick in courses, a little uneven
function* bricks(P, w, h, base, seed) {
  const r = rand(seed), ch = 0.075, bw = 0.25;
  P.r(0, 0, w, h, base);
  const g = P.g;
  for (let y = 0, row = 0; y < h; y += ch, row++) {
    for (let s = (row % 2) * bw * 0.5 - bw; s < w; s += bw) {
      const t = (r() - 0.5) * 0.16;
      g.fillStyle = t > 0 ? `rgba(255,240,230,${t})` : `rgba(40,20,15,${-t})`;
      g.fillRect(P.X(s), P.Y(y + ch), bw * P.sx - 1, ch * P.sy - 1);
    }
    g.fillStyle = 'rgba(230,220,210,0.22)'; g.fillRect(0, P.Y(y + ch), P.X(w), Math.max(1, 0.012 * P.sy));
    if (row % 40 === 39) yield;
  }
}

// a window of small panes: dark glass, light glazing bars
function paned(P, s, y0, y1, w, { arch = 0, bars = '#d9d6cf', frame = '#4a4643', cols = 4, rows = 5 } = {}) {
  if (arch) P.arch(s, y0 - 0.12, y1, w + 0.24, arch + 0.12, frame); else P.r(s - w / 2 - 0.12, y0 - 0.12, s + w / 2 + 0.12, y1 + 0.12, frame);
  if (arch) P.arch(s, y0, y1, w, arch, '#3c4450'); else P.r(s - w / 2, y0, s + w / 2, y1, '#3c4450');
  const g = P.g;
  g.fillStyle = 'rgba(190,210,225,0.25)'; g.fillRect(P.X(s - w / 2), P.Y(y1 + arch * 0.6), w * 0.35 * P.sx, (y1 - y0) * 0.5 * P.sy);
  for (let i = 1; i < cols; i++) P.r(s - w / 2 + (w * i) / cols - 0.03, y0, s - w / 2 + (w * i) / cols + 0.03, y1 + arch * 0.8, bars);
  for (let j = 1; j < rows; j++) P.r(s - w / 2, y0 + ((y1 - y0) * j) / rows - 0.03, s + w / 2, y0 + ((y1 - y0) * j) / rows + 0.03, bars);
}

// Valukoda: a 6 m bay, plinth, a tall window under a stone band, a second window over it, a corbelled cornice
function* paintValukoda(cv) {
  const W = 6, H = 16, P = metres(cv, W, H);
  yield* bricks(P, W, H, '#b67c6e', 5);
  yield;
  P.r(0, 0, W, 0.7, '#8d6e64');
  P.r(0, 0.68, W, 0.76, '#cfc6b9');
  P.r(0, 0, 0.45, H, 'rgba(120,60,50,0.18)'); P.r(W - 0.45, 0, W, H, 'rgba(120,60,50,0.18)');   // the pilasters
  paned(P, 3, 1.3, 5.4, 2.7, { arch: 0.35, cols: 5, rows: 6 });
  P.r(0, 6.2, W, 6.45, '#d6cdbf');
  paned(P, 3, 7.0, 10.2, 2.5, { arch: 0.3, cols: 4, rows: 4 });
  P.r(0, 11.4, W, 11.6, '#9a6558');
  for (let s = 0.1; s < W; s += 0.5) P.r(s, 11.6, s + 0.25, 11.85, '#a86f62');   // corbels
  P.r(0, 11.85, W, 12.1, '#d6cdbf');
  yield;
  const g = P.g, r = rand(17);
  for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(60,40,35,${0.05 + r() * 0.06})`; g.fillRect(P.X(r() * W), P.Y(r() * 6 + 0.8), 2 + r() * 6, 20 + r() * 50); }
}

// Kai: a 5 m bay, darker red-brown brick, a big arched window
function* paintKai(cv) {
  const W = 5, H = 14, P = metres(cv, W, H);
  yield* bricks(P, W, H, '#9f6e5d', 23);
  yield;
  P.r(0, 0, W, 0.6, '#77675f');
  paned(P, 2.5, 1.1, 6.4, 2.6, { arch: 0.9, cols: 4, rows: 6, frame: '#3e3a38', bars: '#e3dfd6' });
  P.r(0, 8.1, W, 8.35, '#c9beb0');
  paned(P, 2.5, 9.0, 11.2, 2.0, { arch: 0.5, cols: 3, rows: 3, frame: '#3e3a38', bars: '#e3dfd6' });
  P.r(0, 12.4, W, 12.7, '#87584b');
}

function paintRoof(cv) {
  const g = cv.getContext('2d'), W = cv.width, r = rand(31);
  g.fillStyle = '#66676a'; g.fillRect(0, 0, W, W);
  for (let i = 0; i < 400; i++) { const t = 90 + r() * 30; g.fillStyle = `rgba(${t},${t},${t + 3},0.25)`; g.fillRect(r() * W, r() * W, 2 + r() * 8, 2 + r() * 8); }
  for (let x = 0; x < W; x += W / 8) { g.fillStyle = 'rgba(40,40,45,0.35)'; g.fillRect(x, 0, 2, W); g.fillStyle = 'rgba(160,160,165,0.25)'; g.fillRect(x + 2, 0, 1, W); }
}

// the glyphs for the quays, one cell each: soft slate letters (the quay reads pale in the game), worn a little
const GLYPHS = 'NOBLESR0123456789';
function paintGlyphs(cv) {
  const g = cv.getContext('2d'), cw = cv.width / 9, chh = cv.height / 2, r = rand(41);
  g.clearRect(0, 0, cv.width, cv.height);
  g.fillStyle = '#6f6a82'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.font = `800 ${Math.round(chh * 0.95)}px Arial, Helvetica, sans-serif`;
  [...GLYPHS].forEach((c, i) => g.fillText(c, (i % 9 + 0.5) * cw, (Math.floor(i / 9) + 0.53) * chh));
  g.globalCompositeOperation = 'destination-out';
  for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(0,0,0,${0.2 + r() * 0.5})`; g.fillRect(r() * cv.width, r() * cv.height, 1 + r() * 3, 1 + r() * 3); }
  g.globalCompositeOperation = 'source-over';
}

// the signs: NOBLESSNERI VALUKODA over the top, Kai under it, the PROTO door below
function paintSigns(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.clearRect(0, 0, W, H);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  g.fillStyle = '#efe6da';
  g.font = `600 ${Math.round(H * 0.085)}px Georgia, 'Times New Roman', serif`;
  g.fillText('NOBLESSNERI', W / 2, H * 0.09);
  g.font = `700 ${Math.round(H * 0.105)}px Georgia, 'Times New Roman', serif`;
  g.fillText('VALUKODA', W / 2, H * 0.21);
  g.font = `700 ${Math.round(H * 0.2)}px Arial, Helvetica, sans-serif`;
  g.fillStyle = '#f4f1ea'; g.textAlign = 'left';
  g.fillText('Kai', W * 0.04, H * 0.44);
  // the door: grey panels, the round PROTO mark
  const y0 = H * 0.56;
  g.fillStyle = '#8e9295'; g.fillRect(0, y0, W, H - y0);
  g.fillStyle = 'rgba(40,40,45,0.25)';
  for (let x = 0; x < W; x += W / 8) g.fillRect(x, y0, 2, H - y0);
  g.strokeStyle = '#2f3134'; g.lineWidth = H * 0.012;
  g.beginPath(); g.arc(W / 2, y0 + (H - y0) * 0.45, (H - y0) * 0.22, 0, Math.PI * 2); g.stroke();
  g.fillStyle = '#2f3134'; g.textAlign = 'center';
  g.font = `800 ${Math.round(H * 0.11)}px Arial, Helvetica, sans-serif`;
  g.fillText('PR  TO', W / 2, y0 + (H - y0) * 0.45);
}

export function createNoblessner(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    const s = paintScale();
    const texOf = (cv, rep, repT = rep) => {
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
      t.wrapS = rep ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = repT ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
      return t;
    };
    const canvas = (w, h) => { const cv = document.createElement('canvas'); cv.width = Math.max(8, Math.round(w * s)); cv.height = Math.max(8, Math.round(h * s)); return cv; };

    // ---- the model's triangles (the lookup arrays houseskin.js keeps on the map square)
    const sec = world.sectors.get((Math.floor((X0 + 800) / 640) + 512) * 4096 + (Math.floor((Z0 + 800) / 640) + 512));
    if (!sec || !sec.buildings || !sec.buildings.nv) return;
    const Bd = sec.buildings;
    const sk = (Bd.skin ||= {
      pq: new Int16Array(Bd.buf.slice(Bd.offset, Bd.offset + Bd.nv * 6)), nq: new Int8Array(Bd.buf, Bd.offset + Bd.nv * 6, Bd.nv * 3),
      kind: new Uint8Array(Bd.buf, Bd.offset + Bd.nv * 12, Bd.nv), base: new Int16Array(Bd.buf.slice(Bd.offset + Bd.nv * 13, Bd.offset + Bd.nv * 15)),
    });
    const { pq, nq, kind, base } = sk, sx0 = sec.x0, sz0 = sec.z0;
    const corners = (t) => { const a = t * 3; return [0, 1, 2].map((i) => [sx0 + pq[a + i * 3] * 0.05, pq[a + i * 3 + 1] * 0.01, sz0 + pq[a + i * 3 + 2] * 0.05]); };
    const meshOf = (pos, nor, uv, mat) => {
      if (!pos.length) return;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeBoundingSphere();
      const m = new THREE.Mesh(geo, mat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    };
    // the walls of one building: each upright triangle, the picture repeating along its wall from the wall's foot
    function* walls(B, wtex) {
      const pos = [], nor = [], uv = [], foot = new Map(), low = new Map();
      const wallKey = (nx, nz, P) => `${Math.round(Math.atan2(nz, nx) * 30)}:${Math.round((P[0][0] * nx + P[0][2] * nz) / 0.6)}`;
      const mine = (t) => base[t] === B.base && kind[t] !== 1 && Math.abs(nq[t * 3 + 1]) <= 0.3 * 127;
      // first the lowest point of each wall, so a wall's picture starts at its foot whichever triangle comes first
      for (let t = 0; t < kind.length; t += 3) {
        if (!mine(t)) continue;
        let nx = nq[t * 3] / 127, nz = nq[t * 3 + 2] / 127;
        const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
        const P = corners(t);
        if (Math.hypot((P[0][0] + P[1][0] + P[2][0]) / 3 - B.mid[0], (P[0][2] + P[1][2] + P[2][2]) / 3 - B.mid[1]) > B.reach) continue;
        const k = wallKey(nx, nz, P), y = Math.min(P[0][1], P[1][1], P[2][1]);
        if (!(low.get(k) <= y)) low.set(k, y);
        if (jobs.late()) yield;
      }
      for (let t = 0; t < kind.length; t += 3) {
        if (!mine(t)) continue;
        let nx = nq[t * 3] / 127, nz = nq[t * 3 + 2] / 127;
        const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
        const P = corners(t);
        const cxm = (P[0][0] + P[1][0] + P[2][0]) / 3, czm = (P[0][2] + P[1][2] + P[2][2]) / 3;
        if (Math.hypot(cxm - B.mid[0], czm - B.mid[1]) > B.reach) continue;
        const ux = nz, uz = -nx, key = wallKey(nx, nz, P);
        let yref = foot.get(key);
        if (yref === undefined) {
          yref = Math.max(gy(cxm + nx, czm + nz), low.get(key) - 0.3);
          foot.set(key, yref);
        }
        const ex = P[1][0] - P[0][0], ey = P[1][1] - P[0][1], ez = P[1][2] - P[0][2], fx = P[2][0] - P[0][0], fy = P[2][1] - P[0][1], fz = P[2][2] - P[0][2];
        const cx = ey * fz - ez * fy, cz = ex * fy - ey * fx;
        for (const i of cx * nx + cz * nz >= 0 ? [0, 1, 2] : [0, 2, 1]) {
          const p = P[i];
          pos.push(p[0] + nx * 0.06, p[1], p[2] + nz * 0.06); nor.push(nx, 0, nz);
          uv.push((p[0] * ux + p[2] * uz) / B.TW, Math.min(0.999, (p[1] - yref) / B.TH));
        }
        if (jobs.late()) yield;
      }
      meshOf(pos, nor, uv, new THREE.MeshLambertMaterial({ map: wtex }));
    }
    // the roofs of one building, a few centimetres over the model's
    function* roofs(B, rtex) {
      const pos = [], nor = [], uv = [];
      for (let t = 0; t < kind.length; t += 3) {
        if (kind[t] !== 1 || base[t] !== B.base) continue;
        const P = corners(t);
        if (Math.hypot((P[0][0] + P[1][0] + P[2][0]) / 3 - B.mid[0], (P[0][2] + P[1][2] + P[2][2]) / 3 - B.mid[1]) > B.reach) continue;
        let nx = nq[t * 3] / 127, ny = nq[t * 3 + 1] / 127, nz = nq[t * 3 + 2] / 127;
        const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
        if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; }
        const hl = Math.hypot(nx, nz);
        const ux = hl > 0.05 ? -nz / hl : 1, uz = hl > 0.05 ? nx / hl : 0, vx = hl > 0.05 ? nx / hl : 0, vz = hl > 0.05 ? nz / hl : 1;
        const e1 = [P[1][0] - P[0][0], P[1][2] - P[0][2]], e2 = [P[2][0] - P[0][0], P[2][2] - P[0][2]];
        const cy = e1[1] * e2[0] - e1[0] * e2[1];
        for (const i of cy >= 0 ? [0, 1, 2] : [0, 2, 1]) {
          const p = P[i];
          pos.push(p[0] + nx * 0.05, p[1] + ny * 0.05, p[2] + nz * 0.05); nor.push(nx, ny, nz);
          uv.push((p[0] * ux + p[2] * uz) / RW, (p[0] * vx + p[2] * vz) / RW);
        }
        if (jobs.late()) yield;
      }
      meshOf(pos, nor, uv, new THREE.MeshLambertMaterial({ map: rtex }));
    }

    yield;
    // ---- Valukoda
    const vcv = canvas(VALU.TW * PPM, VALU.TH * PPM);
    yield 'frame';
    for (const _ of paintValukoda(vcv)) yield;
    const vtex = texOf(vcv, true, false);
    yield* walls(VALU, vtex);
    yield 'frame';
    jobs.upload(vtex);
    yield;
    // ---- Kai
    const kcv = canvas(KAI.TW * PPM, KAI.TH * PPM);
    for (const _ of paintKai(kcv)) yield;
    const ktex = texOf(kcv, true, false);
    yield* walls(KAI, ktex);
    yield 'frame';
    jobs.upload(ktex);
    yield;
    // ---- the roofs, one picture for both
    const rcv = canvas(256, 256); paintRoof(rcv);
    const rtex = texOf(rcv, true);
    yield;
    yield* roofs(VALU, rtex);
    yield* roofs(KAI, rtex);
    yield 'frame';
    jobs.upload(rtex);
    yield;

    // ---- the signs on the gables (one small picture, cut into three)
    {
      const scv = canvas(512, 512); paintSigns(scv);
      const stex = texOf(scv, false);
      const pos = [], nor = [], uv = [];
      // a rectangle on a wall: middle (x, z), outward angle, along-wall offset, foot and size, and its part of the picture
      const plate = (G, off, y0, w, h, u0, v0, u1, v1) => {
        const a = (G.ang * Math.PI) / 180, nx = Math.cos(a), nz = Math.sin(a), ux = nz, uz = -nx;
        const cx = G.x + nx * 0.14 + ux * off, cz = G.z + nz * 0.14 + uz * off, g0 = gy(G.x + nx * 2, G.z + nz * 2) + y0;
        const L = [cx - ux * w / 2, cz - uz * w / 2], R = [cx + ux * w / 2, cz + uz * w / 2];
        const q = [[L[0], g0, L[1], u0, v0], [R[0], g0, R[1], u1, v0], [R[0], g0 + h, R[1], u1, v1], [L[0], g0, L[1], u0, v0], [R[0], g0 + h, R[1], u1, v1], [L[0], g0 + h, L[1], u0, v1]];
        for (const [x, y, z, u, v] of q) { pos.push(x, y, z); nor.push(nx, 0, nz); uv.push(u, v); }
      };
      plate(VALU_GABLE, 0, 13.6, 9.0, 3.4, 0, 1 - 0.27, 1, 1);              // NOBLESSNERI VALUKODA
      plate(VALU_GABLE, 0, 0.0, 5.0, 4.6, 0, 0, 1, 0.44);                   // the PROTO door
      plate(KAI_GABLE, 4.5, 5.6, 4.4, 2.2, 0, 1 - 0.54, 0.4, 1 - 0.34);     // Kai
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeBoundingSphere();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: stex, transparent: true, alphaTest: 0.3 }));
      m.matrixAutoUpdate = false; group.add(m);
      yield 'frame';
      jobs.upload(stex);
      yield;
    }

    // ---- the painted figures on the quays
    {
      const gcv = document.createElement('canvas'); gcv.width = 576; gcv.height = 160; paintGlyphs(gcv);
      const gtex = texOf(gcv, false);
      const pos = [], nor = [], uv = [], cw = 1 / 9;
      const glyph = (c, x, z, up, w, h) => {
        const i = GLYPHS.indexOf(c); if (i < 0) return;
        const u0 = (i % 9) * cw, u1 = u0 + cw, v1 = 1 - Math.floor(i / 9) * 0.5, v0 = v1 - 0.5;
        const R = [-up[1], up[0]];
        const P = (a, b) => { const px = x + R[0] * a + up[0] * b, pz = z + R[1] * a + up[1] * b; return [px, gy(px, pz) + 0.05, pz]; };
        const q = [[P(-w / 2, -h / 2), u0, v0], [P(w / 2, -h / 2), u1, v0], [P(w / 2, h / 2), u1, v1], [P(-w / 2, -h / 2), u0, v0], [P(w / 2, h / 2), u1, v1], [P(-w / 2, h / 2), u0, v1]];
        for (const [p, u, v] of q) { pos.push(...p); nor.push(0, 1, 0); uv.push(u, v); }
      };
      NUMBERS.forEach(([x, z], i) => {
        const t = String(i + 1);
        if (t.length === 1) glyph(t, x, z, SOUTH_UP, 4.4, 6.2);
        else { const R = [-SOUTH_UP[1], SOUTH_UP[0]]; glyph('1', x - R[0] * 1.9, z - R[1] * 1.9, SOUTH_UP, 3.6, 6.2); glyph('0', x + R[0] * 1.9, z + R[1] * 1.9, SOUTH_UP, 4.0, 6.2); }
      });
      const n = WORD.text.length;
      for (let i = 0; i < n; i++) {
        const t = i / (n - 1);
        glyph(WORD.text[i], WORD.from[0] + (WORD.to[0] - WORD.from[0]) * t, WORD.from[1] + (WORD.to[1] - WORD.from[1]) * t, EAST_UP, 6.4, 7.6);
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      geo.computeBoundingSphere();
      const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: gtex, transparent: true, opacity: 0.85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      yield 'frame';
      jobs.upload(gtex);
      yield;
    }

    // ---- the crane lamps, planters, tables, the propeller: boxes in one mesh
    const p = new Parts(), shades = new Parts(), solids = [];
    const RED = 0xc8463f;
    const at = (x, z, a, d) => [x + Math.cos(a) * d, z + Math.sin(a) * d];
    for (const [x, z, deg] of CRANES) {
      const a = (deg * Math.PI) / 180, yaw = -a, g = gy(x, z);
      p.box(1.0, 0.25, 1.0, 0x9c9a95, x, g + 0.12, z, yaw);                          // its foot
      const H = 9.5, lean = 0.12;                                                     // leaning out a little towards the jib
      for (const [dx, dz] of [[-0.22, -0.22], [0.22, -0.22], [0.22, 0.22], [-0.22, 0.22]]) {
        const geo = new THREE.BoxGeometry(0.07, H, 0.07).rotateZ(-lean).translate(H / 2 * Math.sin(lean), H / 2, 0);
        p.add(geo, RED, x + Math.cos(a) * dx - Math.sin(a) * dz, g, z + Math.sin(a) * dx + Math.cos(a) * dz, yaw);
        geo.dispose();
      }
      for (let k = 0; k < 9; k++) {                                                   // the lattice
        const y = 0.6 + k * 1.0, off = Math.sin(lean) * y;
        const [lx, lz] = at(x, z, a, off);
        p.add(new THREE.BoxGeometry(0.05, 1.1, 0.05).rotateZ(k % 2 ? 0.4 : -0.4), RED, lx, g + y + 0.5, lz, yaw);
        p.add(new THREE.BoxGeometry(0.05, 1.1, 0.05).rotateX(k % 2 ? 0.4 : -0.4), RED, lx, g + y + 0.5, lz, yaw);
      }
      const top = Math.sin(lean) * H, [tx, tz] = at(x, z, a, top);
      p.box(4.2, 0.18, 0.18, RED, ...[at(tx, tz, a, 1.6)].map(([u, v]) => [u, g + H - 0.2, v]).flat(), yaw);   // the jib
      p.box(0.12, 1.6, 0.12, RED, tx, g + H + 0.6, tz, yaw);                           // the king post and the stay to the jib's end
      p.add(new THREE.BoxGeometry(3.6, 0.05, 0.05).rotateZ(-0.36), RED, ...[at(tx, tz, a, 1.7)].map(([u, v]) => [u, g + H + 0.7, v]).flat(), yaw);
      p.box(0.05, 2.6, 0.05, 0x3b3b3b, ...[at(tx, tz, a, 3.4)].map(([u, v]) => [u, g + H - 1.5, v]).flat(), yaw);   // the hanging cable
      const [sx, sz] = at(tx, tz, a, 3.4);
      shades.add(new THREE.CylinderGeometry(0.22, 0.62, 0.5, 12, 1, true), RED, sx, g + H - 3.0, sz);   // the big shade
      shades.add(new THREE.CircleGeometry(0.2, 10).rotateX(Math.PI / 2), 0xfff3d0, sx, g + H - 3.24, sz);
      const [mx, mz] = at(x, z, a, Math.sin(lean) * 5.5 + 0.5);
      shades.add(new THREE.CylinderGeometry(0.14, 0.4, 0.34, 10, 1, true), RED, mx, g + 5.2, mz);         // a small one off the mast
      solids.push({ x, z, yaw, hx: 0.55, hz: 0.55, tall: 9 });
      if (jobs.late()) yield;
    }
    yield;
    for (const [x, z, l, deg] of PLANTERS) {                                           // leaf-shaped: rows of boxes tapering to the ends
      const a = (deg * Math.PI) / 180, g = gy(x, z), n = 7;
      for (let k = 0; k < n; k++) {
        const t = (k + 0.5) / n - 0.5, w = 1.7 * Math.sqrt(Math.max(0.05, 1 - (2 * t) ** 2));
        const [cx, cz] = at(x, z, a, t * l);
        p.box(l / n + 0.02, 0.48, w + 0.24, 0xa8875f, cx, g + 0.24, cz, -a);           // the wooden rim
        p.box(l / n + 0.02, 0.1, w, 0x5a5044, cx, g + 0.52, cz, -a);                   // the bed (its shrubs: plantings.js)
      }
      solids.push({ x, z, yaw: -a, hx: l / 2, hz: 0.9, tall: 0.5 });
    }
    yield;
    for (const [x, z] of TABLES) {
      const g = gy(x, z);
      p.add(new THREE.CylinderGeometry(0.45, 0.45, 0.04, 14), 0xd9d6cf, x, g + 0.74, z);
      p.box(0.06, 0.72, 0.06, 0x3a3a3a, x, g + 0.36, z);
      for (let k = 0; k < 4; k++) {
        const a = (k * Math.PI) / 2 + 0.4, cx = x + Math.cos(a) * 0.75, cz = z + Math.sin(a) * 0.75;
        p.box(0.44, 0.05, 0.42, 0xc0453b, cx, g + 0.46, cz, -a);
        p.box(0.05, 0.42, 0.42, 0xc0453b, cx + Math.cos(a) * 0.2, g + 0.69, cz + Math.sin(a) * 0.2, -a);
        for (const [ox, oz] of [[-0.18, -0.18], [0.18, 0.18], [-0.18, 0.18], [0.18, -0.18]]) p.box(0.03, 0.44, 0.03, 0x3a3a3a, cx + ox, g + 0.22, cz + oz);
      }
    }
    yield;
    {                                                                                   // the propeller: a hub and four bronze blades on a plinth
      const [x, z] = PROPELLER, g = gy(x, z), BR = 0xb59a5e, yaw = 0.7 + Math.PI / 2;   // (turned a quarter round, Martin 1 Dec)
      p.box(1.4, 0.7, 1.4, 0x9a968f, x, g + 0.35, z, yaw);
      p.add(new THREE.CylinderGeometry(0.45, 0.6, 1.4, 12).rotateX(Math.PI / 2), BR, x, g + 2.6, z, yaw);
      for (let k = 0; k < 4; k++) {
        const a = (k * Math.PI) / 2 + 0.5;
        const blade = new THREE.SphereGeometry(1, 10, 6).scale(0.75, 1.9, 0.12).rotateY(0.45).translate(0, 1.8, 0).rotateZ(a);
        p.add(blade, BR, x, g + 2.6, z, yaw);
        blade.dispose();
      }
      solids.push({ x, z, yaw, hx: 0.8, hz: 0.8, tall: 4 });
    }
    yield;
    const pm = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (pm) { pm.castShadow = shadows; pm.receiveShadow = true; pm.matrixAutoUpdate = false; group.add(pm); }
    const sm = shades.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (sm) { sm.castShadow = shadows; sm.matrixAutoUpdate = false; group.add(sm); }
    yield;
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 420 || !world.ready(...MID) || !world.ready(...VALU.mid) || !world.ready(-6690, 1240) || !world.ready(-6465, 1130)) return;
      built = true;
      jobs.add(build, 'noblessner');
    },
  };
}
