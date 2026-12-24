// Patarei sea fortress (1829-40, a prison until 2002), east of Lennusadam (Martin, 1 Dec 2026: "Detail the pirita
// merekindlus / patarei vangla", with Street View shots from the sea path (June 2017), from Kalaranna (June 2012)
// and from the west yard (November 2021)). Read from those, the Land Board's oblique air photos of April 2023 and
// April 2024 from four sides and its 10 cm air photo (measured only, never pasted). Tallinn only.
//   - the walls: the map's own model of the whole fortress (LOD2 base 215 in '-8_3') keeps its shape and roofs; its
//     walls get one picture that repeats along them: coursed pale limestone, a darker plinth, four rows of tall
//     windows with segmental arches framed in red brick, bars in the dark openings, some bricked up in red brick or
//     boarded, the cornice under the eaves, a drainpipe now and then;
//   - the roofs: tin sheets in grey and rust, their seams running down the slopes, the small chimneys along the
//     ridges (found on the model's roof);
//   - the brick chimney in the west yard (28 m, OpenStreetMap) with MEREKINDLUS down its south face in white
//     letters, graffiti round its foot;
//   - two benches on the sea path, the parking sign in the yard.
// Built in steps through the work queue when the car comes within 450 m; two small pictures go to the graphics card
// a step each (the wall, the roof) and one for the chimney.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { plainColours } from './culture.js';

const KEY = '-8_3', X0 = -5920, Z0 = 1120, BASE = 215, MID = [-5910, 1475], REACH = 140;
const TW = 14.4, TH = 18, PPM = 30;                    // the wall picture: four window bays wide, a storey over the eaves high
const RW = 12, RPX = 512;                             // the roof picture: 12 m a side
const CHIM = { x: -6006.0, z: 1455.9, yaw: Math.atan2(-0.5, 3.7), base: 1.85, top: 1.0, h: 28 };
// the small chimneys on the ridges: x, z, the ridge's height (abs) where they stand
const STACKS = [[-5981.5, 1404.5, 19.3], [-5973.5, 1403.5, 20.3], [-5973.5, 1530.5, 18.6], [-5970.5, 1538.5, 17.6], [-5969.5, 1523.5, 17.6], [-5967.5, 1512.5, 17.6], [-5965.5, 1501.5, 17.6], [-5963.5, 1490.5, 17.7], [-5962.5, 1406.5, 19.2], [-5962.5, 1537.5, 17.7], [-5961.5, 1480.5, 17.7], [-5959.5, 1470.5, 17.6], [-5957.5, 1456.5, 17.6], [-5954.5, 1409.5, 19.3], [-5954.5, 1536.5, 17.7], [-5950.5, 1452.5, 18.8], [-5948.5, 1441.5, 17.6], [-5946.5, 1413.5, 19.3], [-5946.5, 1433.5, 17.7], [-5946.5, 1535.5, 17.6], [-5944.5, 1458.5, 19.0], [-5938.5, 1418.5, 19.3], [-5938.5, 1464.5, 18.8], [-5935.5, 1533.5, 17.6], [-5932.5, 1470.5, 18.7], [-5930.5, 1423.5, 19.4], [-5927.5, 1532.5, 17.7], [-5926.5, 1476.5, 18.5], [-5924.5, 1430.5, 20.0], [-5920.5, 1483.5, 18.7], [-5919.5, 1531.5, 17.6], [-5917.5, 1435.5, 19.8], [-5914.5, 1489.5, 18.8], [-5911.5, 1530.5, 17.6], [-5909.5, 1439.5, 19.2], [-5908.5, 1495.5, 18.9], [-5902.5, 1445.5, 19.2], [-5902.5, 1501.5, 18.8], [-5901.5, 1528.5, 17.6], [-5897.5, 1464.5, 18.6], [-5896.5, 1507.5, 18.7], [-5893.5, 1454.5, 19.3], [-5893.5, 1527.5, 17.7], [-5891.5, 1470.5, 18.7], [-5890.5, 1513.5, 18.6], [-5887.5, 1460.5, 19.3], [-5885.5, 1526.5, 17.7], [-5881.5, 1467.5, 19.2], [-5876.5, 1518.5, 17.7], [-5873.5, 1476.5, 19.1], [-5867.5, 1483.5, 19.2], [-5865.5, 1516.5, 17.7], [-5862.5, 1490.5, 19.1], [-5856.5, 1499.5, 19.2], [-5852.5, 1506.5, 19.2], [-5848.5, 1513.5, 19.2], [-5844.5, 1520.5, 19.1], [-5841.5, 1528.5, 19.1], [-5839.5, 1544.5, 20.1], [-5838.5, 1552.5, 19.0], [-5835.5, 1566.5, 18.2], [-5826.5, 1564.5, 17.8], [-5818.5, 1562.5, 17.8]];
const BENCHES = [[-5877.5, 1436.5], [-5866.0, 1449.0]], SEA_YAW = Math.atan2(-95, 90);   // along the sea wall
const PSIGN = [-5990.0, 1494.0];

export function patareiWalls(walls) {
  plainColours(walls, KEY, X0, Z0, [{ base: BASE, x: MID[0], z: MID[1], wall: 0xbdb6a8, roof: 0x77706b, reach: REACH }]);
}

// the map's props where the chimney, the benches and the sign stand now
export function patareiClear(data) {
  const out = new Set();
  const hit = (x, z) => Math.hypot(x - CHIM.x, z - CHIM.z) < 3.5 || BENCHES.some(([bx, bz]) => Math.hypot(x - bx, z - bz) < 2) || Math.hypot(x - PSIGN[0], z - PSIGN[1]) < 1.2;
  for (const [key, a] of Object.entries(data.sectors)) {
    for (let k = 0; k < a.length; k += data.stride) if (hit(a[k + 1], a[k + 2])) out.add(`${key}:${k / data.stride}`);
  }
  return out;
}

const rand = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);

// ---------------------------------------------------------------- the pictures
// A painter in metres on a canvas of w x h metres (y up from the foot)
function metres(cv, w, h) {
  const g = cv.getContext('2d'), sx = cv.width / w, sy = cv.height / h;
  const X = (s) => s * sx, Y = (y) => (h - y) * sy;
  return {
    g, X, Y,
    r(s0, y0, s1, y1, col) { g.fillStyle = col; g.fillRect(X(s0), Y(y1), (s1 - s0) * sx, (y1 - y0) * sy); },
    ell(s, y, rx, ry, col) { g.fillStyle = col; g.beginPath(); g.ellipse(X(s), Y(y), rx * sx, ry * sy, 0, 0, Math.PI * 2); g.fill(); },
    // an opening with a segmental arch: straight sides up to y1, the arch rising `rise` over them
    arch(s, y0, y1, w, rise, col) {
      g.fillStyle = col; g.beginPath();
      g.moveTo(X(s - w / 2), Y(y0)); g.lineTo(X(s - w / 2), Y(y1));
      g.ellipse(X(s), Y(y1), (w / 2) * sx, rise * sy, 0, Math.PI, 0);
      g.lineTo(X(s + w / 2), Y(y0)); g.closePath(); g.fill();
    },
    grad(s0, y0, s1, y1, stops) {
      const gr = g.createLinearGradient(0, Y(y1), 0, Y(y0));
      for (const [t, c] of stops) gr.addColorStop(t, c);
      g.fillStyle = gr; g.fillRect(X(s0), Y(y1), (s1 - s0) * sx, (y1 - y0) * sy);
    },
  };
}

const BAYS = [1.8, 5.4, 9.0, 12.6];
const FLOORS = [{ sill: 1.0, h: 1.35, w: 1.1 }, { sill: 4.4, h: 1.85, w: 1.25 }, { sill: 8.1, h: 1.85, w: 1.25 }, { sill: 11.7, h: 1.6, w: 1.2 }];
const CORNICE = 15.2;
// The wall: coursed limestone, plinth, the windows in their brick frames, the cornice
function* paintWall(cv) {
  const P = metres(cv, TW, TH), r = rand(11);
  let rows = 0;
  P.r(0, 0, TW, TH, '#bfb7a8');
  // courses of stone: blocks of slightly different tones, the joints a little darker
  for (let y = 0.7; y < TH; y += 0.3 + r() * 0.08) {
    P.r(0, y - 0.012, TW, y + 0.012, 'rgba(92,82,70,0.22)');
    for (let s = -r() * 0.8; s < TW; ) {
      const w = 0.45 + r() * 0.9, t = r();
      P.r(s + 0.015, y + 0.02, s + w - 0.015, y + 0.27, t < 0.35 ? `rgba(255,250,236,${0.06 + r() * 0.08})` : t < 0.7 ? `rgba(110,98,84,${0.05 + r() * 0.08})` : `rgba(176,160,132,${0.08 + r() * 0.1})`);
      P.r(s, y, s + 0.012, y + 0.29, 'rgba(92,82,70,0.18)');
      s += w;
    }
    if (++rows % 12 === 0) yield;
  }
  // patches of old lime wash, paler
  for (let k = 0; k < 9; k++) { const s = r() * TW, y = 1 + r() * 13; P.r(s, y, s + 1 + r() * 2.5, y + 0.8 + r() * 2.2, `rgba(232,228,214,${0.18 + r() * 0.2})`); }
  // the plinth: rougher, darker, damp at its foot
  P.r(0, 0, TW, 0.7, '#968c7e');
  for (let k = 0; k < 40; k++) { const s = r() * TW, y = r() * 0.6; P.r(s, y, s + 0.3 + r() * 0.5, y + 0.12 + r() * 0.15, `rgba(${r() < 0.5 ? '70,62,54' : '190,180,160'},0.25)`); }
  P.grad(0, 0, TW, 1.4, [[0, 'rgba(60,54,48,0)'], [1, 'rgba(60,54,48,0.35)']]);
  P.r(0, 0.7, TW, 0.78, '#a89f90');
  // the drainpipe
  P.r(7.12, 0.2, 7.28, CORNICE, '#8d8d89'); for (let y = 1.5; y < CORNICE; y += 2.2) P.r(7.06, y, 7.34, y + 0.08, '#6f6f6b');
  yield;
  // the windows
  FLOORS.forEach((f, fi) => BAYS.forEach((s, bi) => {
    const t = r(), y1 = f.sill + f.h, rise = 0.32, b = 0.27;
    // streaks of rust and dirt from the sill down
    P.grad(s - f.w / 2, Math.max(0.8, f.sill - 2.2), s + f.w / 2, f.sill, [[0, 'rgba(90,62,48,0.2)'], [1, 'rgba(90,62,48,0)']]);
    // the brick frame and its sill
    P.arch(s, f.sill - 0.12, y1, f.w + b * 2, rise + b, '#a35b43');
    for (let y = f.sill; y < y1 + rise + b; y += 0.15) { P.r(s - f.w / 2 - b, y, s - f.w / 2, y + 0.02, 'rgba(70,40,30,0.35)'); P.r(s + f.w / 2, y, s + f.w / 2 + b, y + 0.02, 'rgba(70,40,30,0.35)'); }
    for (let k = 0; k < 6; k++) P.r(s - f.w / 2 - b + r() * (f.w + b), f.sill + r() * f.h, s - f.w / 2 + r() * f.w, f.sill + r() * f.h + 0.1, `rgba(${r() < 0.5 ? '200,140,110' : '120,60,44'},0.35)`);
    P.r(s - f.w / 2 - b - 0.05, f.sill - 0.2, s + f.w / 2 + b + 0.05, f.sill - 0.06, '#8f8578');
    if (fi === 0 && bi === 2) {                                         // a door on the ground floor, boarded
      P.arch(s, 0.05, 2.3, 1.3 + b * 2, 0.3 + b, '#a35b43');
      P.arch(s, 0.05, 2.3, 1.3, 0.3, '#6b4a36');
      for (let x = s - 0.6; x < s + 0.65; x += 0.16) P.r(x, 0.05, x + 0.025, 2.5, 'rgba(30,20,14,0.5)');
      return;
    }
    if (t < 0.16) {                                                    // bricked up in red brick
      P.arch(s, f.sill, y1, f.w, rise, '#9a5541');
      for (let y = f.sill + 0.08; y < y1 + rise; y += 0.08) P.r(s - f.w / 2, y, s + f.w / 2, y + 0.012, 'rgba(60,30,22,0.45)');
      return;
    }
    if (t < 0.26 || (fi === 0 && t < 0.55)) {                          // boarded
      P.arch(s, f.sill, y1, f.w, rise, '#7a6450');
      for (let x = s - f.w / 2 + 0.14; x < s + f.w / 2; x += 0.14) P.r(x, f.sill, x + 0.022, y1 + rise, 'rgba(40,30,22,0.45)');
      return;
    }
    // the dark opening, a frame of mullions and bars over it
    P.arch(s, f.sill, y1, f.w, rise, '#2c2f33');
    P.grad(s - f.w / 2, f.sill, s + f.w / 2, y1, [[0, 'rgba(120,135,145,0.35)'], [0.5, 'rgba(60,70,78,0.15)'], [1, 'rgba(0,0,0,0)']]);
    const fr = '#77736b';
    P.r(s - 0.035, f.sill, s + 0.035, y1 + rise * 0.8, fr);
    P.r(s - f.w / 2, y1 - f.h * 0.32, s + f.w / 2, y1 - f.h * 0.32 + 0.06, fr);
    if (t > 0.45) for (let k = 1; k < 4; k++) P.r(s - f.w / 2 + (f.w * k) / 4 - 0.015, f.sill, s - f.w / 2 + (f.w * k) / 4 + 0.015, y1 + rise * 0.6, '#1d1e20');
    if (t > 0.45) P.r(s - f.w / 2, f.sill + f.h * 0.5, s + f.w / 2, f.sill + f.h * 0.5 + 0.03, '#1d1e20');
    if (t > 0.85) P.r(s - f.w / 2 + 0.06, f.sill + 0.06, s, y1 - f.h * 0.32, 'rgba(150,170,180,0.5)');   // a pane left, catching the sky
  }));
  yield;
  // the cornice and the shadow under it, the eaves' wall above
  P.r(0, CORNICE - 0.08, TW, CORNICE, 'rgba(60,54,48,0.35)');
  P.r(0, CORNICE, TW, CORNICE + 0.42, '#aaa294');
  P.r(0, CORNICE + 0.3, TW, CORNICE + 0.42, '#c7c0b2');
  // rain from the cornice down
  for (let k = 0; k < 26; k++) { const s = r() * TW, l = 1 + r() * 5; P.grad(s, CORNICE - l, s + 0.15 + r() * 0.4, CORNICE, [[0, 'rgba(70,64,56,0.16)'], [1, 'rgba(70,64,56,0)']]); }
}

// The roof: tin sheets, grey and rusty, their standing seams running down the slope (v), the courses across (u)
function paintRoof(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height, m = W / RW, r = rand(5);
  g.fillStyle = '#7e7f80'; g.fillRect(0, 0, W, H);
  const tones = ['#8a8c8e', '#727476', '#866253', '#7b5446', '#94765f', '#696b6e', '#9a9ea1'];
  for (let x = 0; x < RW; x += 0.55) {
    for (let y = 0; y < RW; ) {
      const l = 1.5 + r() * 4, c = tones[Math.floor(r() * (r() < 0.4 ? 7 : 2))];
      g.fillStyle = c; g.fillRect(x * m, y * m, 0.55 * m + 1, l * m + 1);
      if (r() < 0.3) { g.fillStyle = 'rgba(120,70,40,0.25)'; g.fillRect(x * m, (y + r() * l) * m, 0.55 * m, (0.3 + r()) * m); }
      y += l;
    }
    g.fillStyle = 'rgba(30,30,32,0.45)'; g.fillRect(x * m, 0, Math.max(1, 0.035 * m), H);
    g.fillStyle = 'rgba(230,230,228,0.18)'; g.fillRect(x * m + 0.035 * m, 0, Math.max(1, 0.02 * m), H);
  }
  for (let y = 0; y < RW; y += 2.0) { g.fillStyle = 'rgba(40,40,40,0.2)'; g.fillRect(0, y * m, W, Math.max(1, 0.03 * m)); }
}

// One face of the brick chimney: courses, a darker top, graffiti round the foot; letters: MEREKINDLUS down it
function paintChimney(cv, letters) {
  const W = 3.7, H = CHIM.h, P = metres(cv, W, H), r = rand(letters ? 3 : 4);
  P.r(0, 0, W, H, '#8e4d3a');
  for (let y = 0; y < H; y += 0.15) P.r(0, y, W, y + 0.025, 'rgba(60,34,26,0.35)');
  for (let k = 0; k < 160; k++) { const s = r() * W, y = r() * H; P.r(s, y, s + 0.25 + r() * 0.3, y + 0.15, `rgba(${r() < 0.5 ? '170,100,76' : '96,52,40'},0.4)`); }
  P.grad(0, H - 3, W, H, [[0, 'rgba(30,26,26,0.6)'], [1, 'rgba(30,26,26,0)']]);
  // graffiti round the foot: soft blobs of colour and a few strokes
  const cols = ['#d78fb2', '#86b8d8', '#b6d28a', '#e6c46e', '#a58fd3', '#f0f0ea', '#3b3b44'];
  for (let k = 0; k < 26; k++) { P.ell(r() * W, 0.3 + r() * 2.4, 0.2 + r() * 0.5, 0.12 + r() * 0.35, cols[Math.floor(r() * cols.length)]); }
  for (let k = 0; k < 10; k++) { const s = r() * W, y = 0.4 + r() * 2.2; P.g.strokeStyle = cols[Math.floor(r() * cols.length)]; P.g.lineWidth = 3; P.g.beginPath(); P.g.moveTo(P.X(s), P.Y(y)); P.g.quadraticCurveTo(P.X(s + 0.4), P.Y(y + 0.6), P.X(s + 0.9), P.Y(y - 0.1)); P.g.stroke(); }
  if (!letters) return;
  // (the face narrows upwards: the letters sit in its middle, upright, one under another)
  const g = P.g, word = 'MEREKINDLUS', top = 25.4, step = 1.78;
  g.fillStyle = '#f2efe8'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < word.length; i++) {
    const y = top - i * step;
    g.font = `900 ${Math.round(1.62 * (cv.height / H))}px "Helvetica Neue", Arial, sans-serif`;
    g.save(); g.translate(P.X(W / 2), P.Y(y)); g.scale(0.9, 1); g.fillText(word[i], 0, 0); g.restore();
  }
}

export function createPatarei(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    const s = paintScale();
    const tex = (w, h, paint, wrapS, wrapT) => {
      const cv = document.createElement('canvas');
      cv.width = Math.max(8, Math.round(w * s)); cv.height = Math.max(8, Math.round(h * s));
      if (paint) paint(cv);
      return texOf(cv, wrapS, wrapT);
    };
    const texOf = (cv, wrapS, wrapT) => {
      const t = new THREE.CanvasTexture(cv);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
      t.wrapS = wrapS ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping; t.wrapT = wrapT ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
      return t;
    };

    // ---- the model's triangles (the same lookup arrays houseskin.js keeps on the map square)
    const sec = world.sectors.get((Math.floor((X0 + 800) / 640) + 512) * 4096 + (Math.floor((Z0 + 800) / 640) + 512));
    if (!sec || !sec.buildings || !sec.buildings.nv) return;
    const B = sec.buildings;
    const sk = (B.skin ||= {
      pq: new Int16Array(B.buf.slice(B.offset, B.offset + B.nv * 6)), nq: new Int8Array(B.buf, B.offset + B.nv * 6, B.nv * 3),
      kind: new Uint8Array(B.buf, B.offset + B.nv * 12, B.nv), base: new Int16Array(B.buf.slice(B.offset + B.nv * 13, B.offset + B.nv * 15)),
    });
    const { pq, nq, kind, base } = sk, sx0 = sec.x0, sz0 = sec.z0;
    const corners = (t) => { const a = t * 3; return [0, 1, 2].map((i) => [sx0 + pq[a + i * 3] * 0.05, pq[a + i * 3 + 1] * 0.01, sz0 + pq[a + i * 3 + 2] * 0.05]); };
    yield;
    // (painted a few rows of stone a step: in one go it was 30 ms)
    const wcv = document.createElement('canvas');
    wcv.width = Math.round(TW * PPM * s); wcv.height = Math.round(TH * PPM * s);
    yield 'frame';
    for (const _ of paintWall(wcv)) yield;
    const wtex = texOf(wcv, true, false);
    yield;
    // ---- the walls: each upright triangle of the model, the picture repeating along its wall from the ground at the
    // wall's foot (one ground height a wall, found once: the wall is its direction and its distance from the origin)
    {
      const pos = [], nor = [], uv = [], foot = new Map();
      for (let t = 0; t < kind.length; t += 3) {
        if (base[t] !== BASE || kind[t] === 1 || Math.abs(nq[t * 3 + 1]) > 0.3 * 127) continue;
        let nx = nq[t * 3] / 127, nz = nq[t * 3 + 2] / 127;
        const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
        const P = corners(t);
        const cxm = (P[0][0] + P[1][0] + P[2][0]) / 3, czm = (P[0][2] + P[1][2] + P[2][2]) / 3;
        if (Math.hypot(cxm - MID[0], czm - MID[1]) > REACH) continue;
        const ux = nz, uz = -nx, d = P[0][0] * nx + P[0][2] * nz;
        const key = `${Math.round(Math.atan2(nz, nx) * 30)}:${Math.round(d / 0.6)}`;
        let yref = foot.get(key);
        if (yref === undefined) {
          const ylo = Math.min(P[0][1], P[1][1], P[2][1]);
          yref = Math.max(gy(cxm + nx, czm + nz), ylo - 0.3);
          foot.set(key, yref);
        }
        const off = (Math.abs(Math.round(d * 1.7)) % 4) * 3.6;
        const ex = P[1][0] - P[0][0], ey = P[1][1] - P[0][1], ez = P[1][2] - P[0][2], fx = P[2][0] - P[0][0], fy = P[2][1] - P[0][1], fz = P[2][2] - P[0][2];
        const cx = ey * fz - ez * fy, cz = ex * fy - ey * fx;
        for (const i of cx * nx + cz * nz >= 0 ? [0, 1, 2] : [0, 2, 1]) {
          const p = P[i];
          pos.push(p[0] + nx * 0.06, p[1], p[2] + nz * 0.06);
          nor.push(nx, 0, nz);
          uv.push((p[0] * ux + p[2] * uz + off) / TW, (p[1] - yref) / TH);
        }
        if (jobs.late()) yield;
      }
      if (pos.length) {
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
        geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        geo.computeBoundingSphere();
        const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: wtex }));
        m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      }
    }
    yield 'frame';
    jobs.upload(wtex);
    yield;

    // ---- the roofs: the model's roof triangles, a few centimetres over them, the sheets' seams down each slope
    const rtex = tex(RPX, RPX, paintRoof, true, true);
    yield;
    {
      {
        const pos = [], nor = [], uv = [];
        for (let t = 0; t < kind.length; t += 3) {
          if (kind[t] !== 1 || base[t] !== BASE) continue;
          let nx = nq[t * 3] / 127, ny = nq[t * 3 + 1] / 127, nz = nq[t * 3 + 2] / 127;
          const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
          if (ny < 0) { nx = -nx; ny = -ny; nz = -nz; }
          const hl = Math.hypot(nx, nz);
          const ux = hl > 0.05 ? -nz / hl : 1, uz = hl > 0.05 ? nx / hl : 0;    // across the slope
          const vx = hl > 0.05 ? nx / hl : 0, vz = hl > 0.05 ? nz / hl : 1;     // down it
          const P = corners(t);
          const e1 = [P[1][0] - P[0][0], P[1][1] - P[0][1], P[1][2] - P[0][2]], e2 = [P[2][0] - P[0][0], P[2][1] - P[0][1], P[2][2] - P[0][2]];
          const cy = e1[2] * e2[0] - e1[0] * e2[2];
          for (const i of cy >= 0 ? [0, 1, 2] : [0, 2, 1]) {
            const p = P[i];
            pos.push(p[0] + nx * 0.05, p[1] + ny * 0.05, p[2] + nz * 0.05); nor.push(nx, ny, nz);
            uv.push((p[0] * ux + p[2] * uz) / RW, (p[0] * vx + p[2] * vz) / RW);
          }
          if (jobs.late()) yield;
        }
        if (pos.length) {
          const geo = new THREE.BufferGeometry();
          geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
          geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
          geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
          geo.computeBoundingSphere();
          const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: rtex }));
          m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
        }
      }
    }
    yield 'frame';
    jobs.upload(rtex);
    yield;

    // ---- the small chimneys, the benches, the sign: boxes
    const p = new Parts(), solids = [];
    for (const [x, z, y] of STACKS) {
      if (y < 12) continue;
      const k = Math.abs(Math.round(x * 7 + z * 3)) % 3;
      p.box(0.8, 1.7, 0.8, k === 0 ? 0x9a8f84 : k === 1 ? 0x8c5a47 : 0xa79f94, x, y + 0.45, z, 0);
      p.box(1.0, 0.16, 1.0, 0x6d6862, x, y + 1.35, z, 0);
    }
    for (const [x, z] of BENCHES) {
      const g = gy(x, z);
      p.box(1.9, 0.08, 0.5, 0x8a6a4c, x, g + 0.45, z, SEA_YAW);
      p.box(1.9, 0.4, 0.06, 0x8a6a4c, x - Math.sin(SEA_YAW) * 0.22, g + 0.75, z - Math.cos(SEA_YAW) * 0.22, SEA_YAW);
      for (const d of [-0.8, 0.8]) p.box(0.08, 0.45, 0.5, 0x3d3f42, x + Math.cos(SEA_YAW) * d, g + 0.22, z - Math.sin(SEA_YAW) * d, SEA_YAW);
    }
    {
      const [x, z] = PSIGN, g = gy(x, z);
      p.add(new THREE.CylinderGeometry(0.04, 0.04, 2.6, 6), 0x9a9ea2, x, g + 1.3, z);
      p.box(0.62, 0.62, 0.04, 0x3f78b8, x, g + 2.35, z + 0.05, 0);
      p.box(0.62, 0.3, 0.04, 0x3f78b8, x, g + 1.85, z + 0.05, 0);
      p.box(0.62, 0.12, 0.045, 0xe8e8e4, x, g + 1.55, z + 0.05, 0);
      // the P: three white strokes
      p.box(0.07, 0.42, 0.05, 0xf0f0ec, x - 0.1, g + 2.35, z + 0.08, 0);
      p.box(0.2, 0.06, 0.05, 0xf0f0ec, x + 0.0, g + 2.53, z + 0.08, 0);
      p.box(0.2, 0.06, 0.05, 0xf0f0ec, x + 0.0, g + 2.35, z + 0.08, 0);
      p.box(0.06, 0.2, 0.05, 0xf0f0ec, x + 0.1, g + 2.44, z + 0.08, 0);
    }
    // the chimney's cap: a wider band and its dark top
    const cg = gy(CHIM.x, CHIM.z) - 0.2;
    p.box(2.3, 0.7, 2.3, 0x7b4232, CHIM.x, cg + CHIM.h - 0.4, CHIM.z, CHIM.yaw);
    p.box(1.9, 0.1, 1.9, 0x2a2626, CHIM.x, cg + CHIM.h - 0.02, CHIM.z, CHIM.yaw);
    p.box(4.1, 0.5, 4.1, 0x8a8278, CHIM.x, cg + 0.25, CHIM.z, CHIM.yaw);                        // its concrete foot
    const pm = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (pm) { pm.castShadow = shadows; pm.receiveShadow = true; pm.matrixAutoUpdate = false; group.add(pm); }
    yield;

    // ---- the chimney's shaft: four tapering faces, MEREKINDLUS on the south one
    const plain = tex(96, 640, (cv) => paintChimney(cv, false), false, false);
    const lettered = tex(96, 640, (cv) => paintChimney(cv, true), false, false);
    yield;
    {
      const c = Math.cos(CHIM.yaw), sn = Math.sin(CHIM.yaw);
      const at = (u, v, y) => [CHIM.x + c * u + sn * v, y, CHIM.z - sn * u + c * v];   // u along the yaw, v across (local z)
      const faces = [[], []];
      // the faces' outward local directions: +v is the south face (z grows southwards)
      for (const [du, dv, k] of [[0, 1, 1], [1, 0, 0], [0, -1, 0], [-1, 0, 0]]) {
        const b = CHIM.base, t = CHIM.top, y0 = cg, y1 = cg + CHIM.h;
        // corners seen from outside, left to right
        const L = (h, y) => at(du * h - dv * h, dv * h + du * h, y), R = (h, y) => at(du * h + dv * h, dv * h - du * h, y);
        faces[k].push([L(b, y0), R(b, y0), R(t, y1), L(t, y1), [du, dv]]);
      }
      for (let k = 0; k < 2; k++) {
        if (!faces[k].length) continue;
        const pos = [], uv = [], nor = [], idx = [];
        for (const [A, B, C, D, [du, dv]] of faces[k]) {
          const o = pos.length / 3, nx = c * du + sn * dv, nz = -sn * du + c * dv;
          pos.push(...A, ...B, ...C, ...D); uv.push(0, 0, 1, 0, 1, 1, 0, 1);
          for (let i = 0; i < 4; i++) nor.push(nx, 0.03, nz);
          idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
        }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
        geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
        geo.setIndex(idx); geo.computeBoundingSphere();
        const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: k ? lettered : plain, side: THREE.DoubleSide }));
        m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
      }
    }
    yield 'frame';
    jobs.upload(plain);
    yield 'frame';
    jobs.upload(lettered);
    solids.push({ x: CHIM.x, z: CHIM.z, yaw: CHIM.yaw, hx: 2.05, hz: 2.05 });
    for (const [x, z] of BENCHES) solids.push({ x, z, yaw: SEA_YAW, hx: 0.95, hz: 0.3, tall: 0.9 });
    yield* world.addSolidsSteps(solids);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID) || !world.ready(CHIM.x, CHIM.z) || !world.ready(-5830, 1560) || !world.ready(-5980, 1400)) return;
      built = true;
      jobs.add(build, 'patarei');
    },
  };
}
