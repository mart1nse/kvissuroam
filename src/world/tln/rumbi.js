// Rumbi tn under Linnahall's promenade (Martin, 1 Dec 2026, chose "Yes, make it drivable": in his street photos of
// Rumbi the street runs under the promenade's concrete deck, between limestone walls full of graffiti, past a row of
// columns and the steel beams under the deck; in the map the LOD2 block (base 185 in '-7_4') stood across the street
// as a solid wall).
// What is done:
//   - the block's two long side walls are drawn by the map as a few fans of big triangles from the foot to the
//     roof's edge: those (only the triangles that reach the ground, along the two walls) are left out (`rumbiCut`, on
//     every entry of the block, see linnahallaround.js) and drawn here again in the limestone, with the street's
//     opening through each;
//   - the opening is a tunnel: a concrete deck overhead 4.7 m up (the roof stays as it is, cars drive on over it),
//     limestone walls with graffiti on both sides, square columns along them, steel beams across under the deck,
//     tarmac with a dashed centre line and the kerbs of the footways;
//   - for a car: the block's footprint freed along the street (3 m out past each mouth), the columns solid, and a
//     ceiling for the camera.
// Everything as one merged mesh, a small graffiti picture and a small limestone picture, built in the work queue.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { paintScale } from '../paintscale.js';
import { LH_BLEND } from './linnahallblend.js';

const GROUND = 3.27;                                   // the street under the promenade (flat to a few cm)
const CEIL = GROUND + 4.7, DECK_TOP = 10.15;           // the deck's underside; its top just under the roof (10.3)
const HW = 5.0;                                        // half the tunnel's width (two lanes and the kerbs)
// Rumbi's line through the block (the map's road): z at x, its direction and the way across it (to the south)
const roadZ = (x) => 2074.6 - (x + 5356.3) * (12.3 / 156.4);
const DL = Math.hypot(1, 12.3 / 156.4), D = [1 / DL, -12.3 / 156.4 / DL], N = [-D[1], D[0]];
const YAW = Math.atan2(-D[1], D[0]);
// the block's long walls: foot A to B, outward normal, and the top of the map's fans along them [z, top]
const WALLS = [
  { A: [-5275.8, 1956.1], B: [-5262.9, 2114.9], n: [-0.997, 0.081],
    top: [[1956.1, 11.2], [1957.5, 10.3], [1981.7, 10.3], [2000.3, 10.3], [2058.8, 10.4], [2083.0, 10.4], [2087.8, 10.4], [2095.6, 10.4], [2107.9, 6.7], [2112.8, 4.8], [2114.9, 3.5]] },
  { A: [-5220.4, 1951.5], B: [-5207.6, 2110.4], n: [0.997, -0.08],
    top: [[1951.5, 11.2], [2000.5, 10.3], [2011.6, 10.3], [2096.1, 10.8], [2105.9, 6.4], [2110.4, 4.4]] },
];
const atZ = (w, z) => { const t = (z - w.A[1]) / (w.B[1] - w.A[1]); return [w.A[0] + (w.B[0] - w.A[0]) * t, z]; };
const distToWall = (w, x, z) => { const [wx] = atZ(w, z); return Math.abs(x - wx); };
// where a line along the street (offset o across it) meets a wall
function meet(w, o) {
  // P(x) = (x, roadZ(x)) + N * o; the wall's x at that z; two rounds of fixing are plenty for walls 4 deg off
  let x = (w.A[0] + w.B[0]) / 2;
  for (let k = 0; k < 4; k++) { const z = roadZ(x) + N[1] * o; x = atZ(w, z)[0] - N[0] * o; }
  return [x + N[0] * o, roadZ(x) + N[1] * o];
}

// The map's fan triangles of the two long walls: those reaching the ground, their middle within 1.5 m of the wall
export function rumbiCut(x, z, top, bottom) {
  if (!(bottom < 2)) return false;
  for (const w of WALLS) if (z > Math.min(w.A[1], w.B[1]) - 1 && z < Math.max(w.A[1], w.B[1]) + 1 && distToWall(w, x, z) < 1.5) return true;
  return false;
}
// every entry of the block cuts them (a triangle takes the entry whose point is nearest)
export function rumbiWalls(walls) {
  const a = walls?.sectors?.['-7_4'];
  if (!a) return;
  const extra = ((walls.extra ||= {})['-7_4'] ||= {});
  for (let i = 0; i < a.length; i += 4) {
    if (a[i] !== 185) continue;
    const e = (extra[i / 4] ||= {}), old = e.cut;
    e.cut = old ? (x, z, t, b) => old(x, z, t, b) || rumbiCut(x, z, t, b) : rumbiCut;
  }
}

// the street's ends at the two walls (west first), on its line
const END = WALLS.map((w) => meet(w, 0));

export function createRumbi(scene, world, group, { shadows = true } = {}) {
  // ---- for a car, at once: the block's footprint freed along the street, the camera's ceiling
  {
    const [wx, wz] = END[0], [ex, ez] = END[1], cx = (wx + ex) / 2, cz = (wz + ez) / 2, L = Math.hypot(ex - wx, ez - wz);
    world.addFree([{ x: cx, z: cz, yaw: YAW, hx: L / 2 + 3, hz: HW - 0.15 }]);
    world.addCeiling({
      x0: wx - 2, x1: ex + 2, z0: Math.min(wz, ez) - HW - 2, z1: Math.max(wz, ez) + HW + 2,
      at(x, z, y) {
        if (x < END[0][0] || x > END[1][0] || Math.abs(z - roadZ(x)) > HW || y > CEIL) return Infinity;
        return CEIL - 0.25;
      },
    });
  }
  const solids = [];
  const along = (u, o) => [END[0][0] + D[0] * u + N[0] * o, END[0][1] + D[1] * u + N[1] * o];
  const LEN = Math.hypot(END[1][0] - END[0][0], END[1][1] - END[0][1]);
  const COLS = [];
  for (let u = 4; u < LEN - 2; u += 6.5) for (const o of [-HW + 0.45, HW - 0.45]) COLS.push([u, o]);
  for (const [u, o] of COLS) { const [x, z] = along(u, o); solids.push({ x, z, yaw: YAW, hx: 0.28, hz: 0.28 }); }
  world.addSolids(solids);

  function* build() {
    const k = paintScale();
    // ---- two small pictures: the limestone courses (repeating, 4 m square) and a strip of graffiti
    const stone = document.createElement('canvas');
    stone.width = stone.height = LH_BLEND ? 4 : Math.round(256 * k);          // (not drawn then)
    {
      const c = stone.getContext('2d'), s = stone.width / 4;          // pixels a metre
      c.fillStyle = '#aaa79f'; c.fillRect(0, 0, stone.width, stone.height);
      let seed = 7; const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      for (let row = 0; row < 8; row++) {
        const y = row * 0.5 * s, off = row % 2 ? 0.6 : 0;
        for (let x = -off; x < 4; x += 1.2) {
          const g = 160 + Math.round(r() * 22);
          c.fillStyle = `rgb(${g + 6},${g + 4},${g - 2})`;
          c.fillRect(x * s + 1, y + 1, 1.2 * s - 2, 0.5 * s - 2);
        }
      }
    }
    yield;
    const graf = document.createElement('canvas');
    graf.width = Math.round(1024 * k); graf.height = Math.round(128 * k);
    {
      const c = graf.getContext('2d');
      c.scale(k, k);
      let seed = 11; const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      const COLS = ['#e8678f', '#5fc7d9', '#f2c14e', '#8c6ee0', '#61d095', '#f08a4b', '#ffffff', '#30343a'];
      const WORDS = ['RUMBI', 'TLN', 'KALA', 'SADAM', 'HEY', 'NORD', 'LINNA', 'ZOO', 'KEK', 'MERI'];
      c.lineJoin = 'round';
      for (let x = 10; x < 1000; x += 90 + r() * 70) {
        const w = WORDS[Math.floor(r() * WORDS.length)], fs = 40 + r() * 34, y = 70 + r() * 40;
        c.save(); c.translate(x, y); c.rotate((r() - 0.5) * 0.25);
        c.font = `900 ${fs}px "Arial Black", Impact, sans-serif`;
        c.lineWidth = 9; c.strokeStyle = COLS[7]; c.strokeText(w, 0, 0);
        c.fillStyle = COLS[Math.floor(r() * 6)]; c.fillText(w, 0, 0);
        c.lineWidth = 2; c.strokeStyle = COLS[6]; c.strokeText(w, 0, 0);
        c.restore();
        if (r() < 0.5) { c.fillStyle = COLS[Math.floor(r() * 6)]; c.beginPath(); c.arc(x + 60 + r() * 40, 30 + r() * 20, 6 + r() * 10, 0, 7); c.fill(); }
      }
    }
    yield 'frame';

    // ---- the block's long walls again, with the street's opening through each, in the limestone
    const P = [], UV = [], NR = [], IDX = [];
    const quad = (a, b, c, d, n) => {          // a, b along the foot, c, d above them; [x, y, z] each; n outward
      const i = P.length / 3;
      for (const v of [a, b, c, d]) { P.push(...v); NR.push(n[0], 0, n[1]); }
      const u = (v) => (v[0] * -n[1] + v[2] * n[0]) / 4;
      UV.push(u(a), a[1] / 4, u(b), b[1] / 4, u(c), c[1] / 4, u(d), d[1] / 4);
      IDX.push(i, i + 1, i + 2, i + 2, i + 1, i + 3);
    };
    const FOOT = GROUND - 1.2;
    WALLS.forEach((w, wi) => {
      const h0 = meet(w, -HW)[1], h1 = meet(w, HW)[1];
      const topAt = (z) => { const t = w.top; for (let i = 1; i < t.length; i++) if (z <= t[i][0]) return t[i - 1][1] + ((t[i][1] - t[i - 1][1]) * (z - t[i - 1][0])) / (t[i][0] - t[i - 1][0]); return t[t.length - 1][1]; };
      const zs = [...new Set([...w.top.map((t) => t[0]), h0, h1])].sort((a, b) => a - b);
      const flip = w.B[1] > w.A[1] && w.n[0] > 0;          // keep the faces turned outward
      for (let i = 1; i < zs.length; i++) {
        const za = zs[i - 1], zb = zs[i], hole = za >= h0 - 1e-6 && zb <= h1 + 1e-6;
        const [xa] = atZ(w, za), [xb] = atZ(w, zb), ya = hole ? CEIL : FOOT, yb = ya;
        const ta = topAt(za), tb = topAt(zb);
        if (ta <= ya + 0.01 && tb <= yb + 0.01) continue;
        const a = [xa, ya, za], b = [xb, yb, zb], c = [xa, ta, za], d = [xb, tb, zb];
        if (flip) quad(b, a, d, c, w.n); else quad(a, b, c, d, w.n);
      }
    });
    const wg = new THREE.BufferGeometry();
    wg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    wg.setAttribute('normal', new THREE.Float32BufferAttribute(NR, 3));
    wg.setAttribute('uv', new THREE.Float32BufferAttribute(UV, 2));
    wg.setIndex(IDX);
    const stoneTex = new THREE.CanvasTexture(stone);
    stoneTex.colorSpace = THREE.SRGBColorSpace; stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping; stoneTex.anisotropy = 4;
    const stoneMat = new THREE.MeshLambertMaterial({ map: stoneTex, side: THREE.DoubleSide });
    const wm = new THREE.Mesh(wg, stoneMat);
    wm.castShadow = shadows; wm.receiveShadow = true; wm.matrixAutoUpdate = false;
    yield;

    // ---- inside: the side walls (limestone, the same picture), the deck, columns, beams, tarmac
    const IP = [], IUV = [], IN = [], II = [];
    const side = (o, sgn) => {            // a wall along the street at offset o, facing the street (sgn: its normal across)
      const a = meet(WALLS[0], o), b = meet(WALLS[1], o), n = [N[0] * sgn, N[1] * sgn], i = IP.length / 3;
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      for (const [x, z, y, u] of [[a[0], a[1], FOOT, 0], [b[0], b[1], FOOT, L], [a[0], a[1], CEIL, 0], [b[0], b[1], CEIL, L]]) { IP.push(x, y, z); IN.push(n[0], 0, n[1]); IUV.push(u / 4, y / 4); }
      if (sgn > 0) II.push(i, i + 2, i + 1, i + 1, i + 2, i + 3); else II.push(i, i + 1, i + 2, i + 2, i + 1, i + 3);
    };
    side(-HW, 1); side(HW, -1);
    const ig = new THREE.BufferGeometry();
    ig.setAttribute('position', new THREE.Float32BufferAttribute(IP, 3));
    ig.setAttribute('normal', new THREE.Float32BufferAttribute(IN, 3));
    ig.setAttribute('uv', new THREE.Float32BufferAttribute(IUV, 2));
    ig.setIndex(II);
    const im = new THREE.Mesh(ig, stoneMat);
    im.receiveShadow = true; im.matrixAutoUpdate = false;

    // graffiti over the lower walls inside and either side of each mouth
    const grafTex = new THREE.CanvasTexture(graf);
    grafTex.colorSpace = THREE.SRGBColorSpace; grafTex.wrapS = THREE.RepeatWrapping; grafTex.anisotropy = 4;
    const grafMat = new THREE.MeshLambertMaterial({ map: grafTex, transparent: true, alphaTest: 0.3, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, side: THREE.DoubleSide });
    const GP = [], GUV = [], GN = [], GI = [];
    const strip = (a, b, n, y0, y1, u0) => {     // a, b: [x, z] along a wall, n: outward
      const i = GP.length / 3, L = Math.hypot(b[0] - a[0], b[1] - a[1]), e = LH_BLEND ? 0.1 : 0.03;
      // (the words read left to right for someone facing the wall: a to b is to their right, or the picture runs back)
      const right = (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0] > 0, ua = right ? u0 : u0 + L / 24, ub = right ? u0 + L / 24 : u0;
      for (const [p, y, u] of [[a, y0, ua], [b, y0, ub], [a, y1, ua], [b, y1, ub]]) { GP.push(p[0] + n[0] * e, y, p[1] + n[1] * e); GN.push(n[0], 0, n[1]); GUV.push(u, (y - y0) / (y1 - y0)); }
      // (front face toward n)
      const cr = (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0];
      if (cr > 0) GI.push(i, i + 2, i + 1, i + 1, i + 2, i + 3); else GI.push(i, i + 1, i + 2, i + 2, i + 1, i + 3);
    };
    strip(meet(WALLS[0], -HW), meet(WALLS[1], -HW), N, GROUND + 0.2, GROUND + 3.0, 0);
    strip(meet(WALLS[0], HW), meet(WALLS[1], HW), [-N[0], -N[1]], GROUND + 0.2, GROUND + 3.0, 0.37);
    WALLS.forEach((w, wi) => {
      const zm = END[wi][1];
      for (const [z0, z1, u] of [[zm - HW - 14, zm - HW - 0.5, 0.11], LH_BLEND ? [zm + HW + 22, zm + HW + 28.5, 0.63] : [zm + HW + 0.5, zm + HW + 12, 0.63]]) strip(atZ(w, z0), atZ(w, z1), w.n, GROUND + 0.1, GROUND + 2.6, u + wi * 0.2);
    });
    const gg = new THREE.BufferGeometry();
    gg.setAttribute('position', new THREE.Float32BufferAttribute(GP, 3));
    gg.setAttribute('normal', new THREE.Float32BufferAttribute(GN, 3));
    gg.setAttribute('uv', new THREE.Float32BufferAttribute(GUV, 2));
    gg.setIndex(GI);
    const gm = new THREE.Mesh(gg, grafMat);
    gm.matrixAutoUpdate = false; gm.renderOrder = 1;
    yield;

    const p = new Parts();
    const mid = (u, o) => along(u, o);
    // the deck: its underside and edge (the roof over it stays the map's)
    {
      const [x, z] = mid(LEN / 2, 0);
      p.box(LEN + 0.2, DECK_TOP - CEIL, HW * 2 + 0.2, 0x9c9a94, x, (CEIL + DECK_TOP) / 2, z, YAW);
    }
    // steel I-beams across under it every 3.25 m, and the beam along each row of columns
    for (let u = 1.6; u < LEN - 0.5; u += 3.25) {
      const [x, z] = mid(u, 0);
      p.box(0.32, 0.5, HW * 2 - 0.1, 0x4b4440, x, CEIL - 0.25, z, YAW);
      p.box(0.06, 0.06, HW * 2 - 0.1, 0x6a625b, x, CEIL - 0.47, z, YAW);
    }
    for (const o of [-HW + 0.45, HW - 0.45]) { const [x, z] = mid(LEN / 2, o); p.box(LEN - 0.4, 0.6, 0.45, 0x8f8d87, x, CEIL - 0.3, z, YAW); }
    // the square columns, and a light on the beam over each pair
    for (const [u, o] of COLS) {
      const [x, z] = mid(u, o);
      p.box(0.55, CEIL - GROUND, 0.55, 0xa3a099, x, (GROUND + CEIL) / 2, z, YAW);
      p.box(0.62, 0.3, 0.62, 0x8f8d87, x, GROUND + 0.15, z, YAW);
    }
    for (let u = 4; u < LEN - 2; u += 6.5) { const [x, z] = mid(u + 3.25, 0); p.box(1.4, 0.1, 0.3, 0xf4f1e6, x, CEIL - 0.56, z, YAW); }
    if (jobs.late()) yield;
    // the tarmac, the dashed centre line, the footways' kerbs
    {
      const [x, z] = mid(LEN / 2, 0);
      p.box(LEN + 6, 0.06, HW * 2 - 2.6, 0x4b4c50, x, GROUND + 0.02, z, YAW);
      for (const o of [-HW + 0.65, HW - 0.65]) { const [kx, kz] = mid(LEN / 2, o); p.box(LEN + 6, 0.14, 1.3, 0x8e8c86, kx, GROUND + 0.07, kz, YAW); }
      for (let u = -2; u < LEN + 2; u += 6) { const [lx, lz] = mid(u + 1.5, 0); p.box(3, 0.02, 0.12, 0xe8e6de, lx, GROUND + 0.06, lz, YAW); }
    }
    yield;
    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    if (LH_BLEND) { group.add(gm); wg.dispose(); ig.dispose(); } else { group.add(wm, im, gm); jobs.upload(stoneTex); }          // (from Blender: its long walls and the tunnel's sides are in that)
    yield 'frame';
    jobs.upload(grafTex);
  }
  return build;
}
