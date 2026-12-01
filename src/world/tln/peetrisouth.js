// Olerex Peetri on Tartu maantee (Tartu mnt 167, Martin, 1 Dec 2026, the Peetri Selver area, his Street View of October
// 2025; batch 4 of the area). Tallinn only.
//   - the dark grey shop with the yellow band, the AUTOPESU end towards town (its sign, the white wash door), the glass
//     shop front under the canopy;
//   - the canopy: yellow band all round with OLEREX on the three open sides, white under, yellow columns, two pump
//     islands; the gas tank and the blue Propaan cabinet, the yellow-roofed vacuum stands at the north end;
//   - the yellow price pylon at the south corner, the yellow flags, the guard rail along the carriageway's edge.
// Measured on the Land Board's 10 cm air photo (never pasted), the map's own blocks (hidden: built here) and the
// oblique air photo of April 2023. Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { areaKit, frame } from '../handbuilt.js';
import { paintScale } from '../paintscale.js';
import { setHouseColours } from '../streetkit.js';
import { rowAtlas, rowStrips, lid, canvasTex } from './culture.js';

const KEY = '-2_12', X0 = -2080, Z0 = 6880;
const CENTRE = [-1672, 6925];
// s along the shop's road side from its north west corner (south east), v out towards the road (south west); the shop is
// at v < 0, the canopy at v > 0
const OL = frame([-1676.7, 6901.8], [14.3, 23.1]);
const SHOP = { s: 27.1, v: 11.7, h: 7.0 };
const CAN = { s0: 6.6, s1: 23.8, v0: 0.3, v1: 17.2, lo: 5.6, hi: 7.0 };
const ISLES = [[15.2, 6.2], [15.2, 12.0]];
const COLS = [[10.6, 6.2], [19.8, 6.2], [10.6, 12.0], [19.8, 12.0]];
const PYL = [-1644.0, 6980.0];
const TANK = [-1679.5, 6889.5], TANK_U = [0.874, -0.486];
const VACS = [[-1697.5, 6899.5], [-1694.5, 6896.0], [-1691.5, 6892.5]];
const PROPAAN = [-1694.0, 6904.0];
const FLAGS = [[-1655.5, 6930.0], [-1653.8, 6931.0], [-1652.1, 6932.0], [-1650.4, 6933.0]];
// the guard rail along the east carriageway's edge (9.2 m from its middle), from the north end of the station to the ramp
const RAIL = [0, 14, 28, 42, 56, 70].map((t) => [-1717.8 + 0.512 * t + 9.2 * 0.859, 6897.8 + 0.859 * t - 9.2 * 0.512]);
const COL = { dark: '#3e4247', yellow: '#e9c94f', ink: '#2c2f33' };

export function peetriSouthWalls(walls) {
  setHouseColours(walls, KEY, X0, Z0, [{ base: 3907, x: -1664.6, z: 6910.2, wall: 0x3e4247, roof: 0x55585c, reach: 18, hide: true }]);
  for (const sh of [false, true]) setHouseColours(walls, KEY, X0, Z0, [{ base: 4413, x: -1675.9, z: 6919.2, wall: 0xeeeeee, roof: 0xeeeeee, reach: 14, hide: true, ...(sh ? { shelter: true } : {}) }]);
}

// ---------------------------------------------------------------- pictures
function word(P, t, s, y, size, col, font = '900', wmax = 0) {
  const g = P.g;
  g.save(); g.font = `${font} ${size * P.px}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  g.textAlign = 'center'; g.textBaseline = 'middle';
  const mw = g.measureText(t).width, sx = wmax ? Math.min(1, (wmax * P.px) / mw) : 1;
  g.translate(P.X(s), P.Y(y)); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
}
function clad(P, w, h) {
  P.r(0, 0, w, h, COL.dark);
  for (let s = 0.5; s < w; s += 0.5) P.r(s - 0.01, 0, s + 0.01, h, 'rgba(255,255,255,0.05)');
  P.r(0, 0, w, 0.3, '#2f3236'); P.r(0, h - 0.75, w, h, COL.yellow); P.r(0, h - 0.8, w, h - 0.75, '#b89a33');
}
function paintRows(R) {
  {
    // the shop's side under the canopy (m from its north west end): the glass front and its door
    const P = R.SHOPF.P, w = R.SHOPF.m, h = R.SHOPF.h;
    clad(P, w, h);
    P.r(8.8, 0.3, 21.2, 3.5, '#2a2d31');
    P.grad(9.0, 0.35, 21.0, 3.4, [[0, '#a7b9c4'], [0.5, '#64788a'], [1, '#2e3843']]);
    for (let s = 10.5; s < 21; s += 1.5) P.r(s - 0.04, 0.35, s + 0.04, 3.4, '#2a2d31');
    P.r(14.2, 0.3, 16.2, 2.6, '#2a2d31'); P.grad(14.3, 0.35, 16.1, 2.5, [[0, '#9db0bb'], [1, '#3a4652']]);
    P.r(3.0, 0.3, 4.1, 2.3, '#55595f');
  }
  {
    const P = R.SHOPS.P, w = R.SHOPS.m, h = R.SHOPS.h;
    clad(P, w, h);
    P.r(4.0, 0.3, 5.1, 2.3, '#55595f');
  }
  {
    // the end towards town: AUTOPESU on its yellow board, the white wash door, a dark door
    const P = R.WASHE.P, w = R.WASHE.m, h = R.WASHE.h;
    clad(P, w, h);
    P.r(0.7, 0.3, 4.7, 4.3, '#8e9297');
    P.r(0.85, 0.3, 4.55, 4.2, '#eef0f0');
    for (let y = 0.3 + 0.65; y < 4.2; y += 0.65) P.r(0.85, y - 0.02, 4.55, y + 0.02, 'rgba(0,0,0,0.1)');
    P.r(0.6, 4.9, 5.4, 5.9, COL.yellow); word(P, 'AUTOPESU', 3.0, 5.4, 0.62, COL.ink, '900', 4.4);
    P.r(8.0, 0.3, 9.1, 2.3, '#55595f');
  }
  {
    const P = R.BAND.P, w = R.BAND.m, h = R.BAND.h;
    P.r(0, 0, w, h, COL.yellow); P.r(0, 0, w, 0.1, '#b89a33'); P.r(0, h - 0.06, w, h, '#f3dc80');
  }
  {
    const P = R.BANDT.P, w = R.BANDT.m, h = R.BANDT.h;
    P.r(0, 0, w, h, COL.yellow); P.r(0, 0, w, 0.1, '#b89a33'); P.r(0, h - 0.06, w, h, '#f3dc80');
    word(P, 'OLEREX', w / 2, h * 0.52, 0.95, COL.ink, '900', 6.5);
  }
}
const DW = 256, DH = 512;
const DEC = { pyl: { x: 0, y: 0, w: 110, h: 400 }, prop: { x: 120, y: 0, w: 136, h: 80 }, flag: { x: 120, y: 90, w: 136, h: 90 } };
function paintDecals(g, k) {
  const R = (r) => [r.x * k, r.y * k, r.w * k, r.h * k];
  const fit = (t, x, y, w, size, font, col) => {
    g.font = `${font} ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
    const mw = g.measureText(t).width, sx = Math.min(1, w / mw);
    g.save(); g.translate(x, y); g.scale(sx, 1); g.fillStyle = col; g.fillText(t, 0, 0); g.restore();
  };
  g.textAlign = 'center'; g.textBaseline = 'middle';
  {
    const [x, y, w, h] = R(DEC.pyl);
    g.fillStyle = COL.yellow; g.fillRect(x, y, w, h);
    g.fillStyle = COL.ink; g.fillRect(x + w * 0.08, y + h * 0.03, w * 0.84, h * 0.12);
    fit('OLEREX', x + w / 2, y + h * 0.09, w * 0.76, h * 0.07, '900', COL.yellow);
    ['95  1.62', '98  1.72', 'D   1.58', 'CNG 1.29'].forEach((t, i) => {
      g.fillStyle = COL.ink; g.fillRect(x + w * 0.08, y + h * (0.2 + i * 0.085), w * 0.84, h * 0.07);
      fit(t, x + w / 2, y + h * (0.237 + i * 0.085), w * 0.74, h * 0.05, '700', '#ffd36a');
    });
  }
  {
    const [x, y, w, h] = R(DEC.prop);
    fit('Propaan', x + w / 2, y + h * 0.5, w * 0.84, h * 0.42, '800', '#f4f6f8');
  }
  {
    const [x, y, w, h] = R(DEC.flag);
    g.fillStyle = COL.yellow; g.fillRect(x, y, w, h);
    fit('OLEREX', x + w / 2, y + h * 0.52, w * 0.8, h * 0.34, '900', COL.ink);
  }
}

// ---------------------------------------------------------------- the place
export function createPeetriSouth(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const TF = frame(TANK, TANK_U), PF = frame(PYL, [0.512, 0.859]), PRF = frame(PROPAAN, [0.512, 0.859]);
  world.addClearing({ test: (x, z) => {
    if (x < -1712 || x > -1636 || z < 6882 || z > 6990) return false;           // (the whole place's box first: cheap)
    const [s, v] = OL.sv(x, z);
    if (s > -1 && s < SHOP.s + 1 && v > -SHOP.v - 1 && v < CAN.v1 + 1) return true;
    const [a, b] = TF.sv(x, z);
    if (Math.abs(a) < 5 && Math.abs(b) < 2) return true;
    if (Math.hypot(x - PYL[0], z - PYL[1]) < 2.5) return true;
    return VACS.some(([vx, vz]) => Math.hypot(x - vx, z - vz) < 2) || Math.hypot(x - PROPAAN[0], z - PROPAAN[1]) < 2;
  } });
  const solid = (Fr, s, v, ls, lv) => { const [x, z] = Fr.at(s, v); return { x, z, yaw: Fr.YAW, hx: ls / 2, hz: lv / 2 }; };
  const railSolids = [];
  for (let i = 0; i < RAIL.length - 1; i++) {
    const a = RAIL[i], b = RAIL[i + 1], F = frame(a, [b[0] - a[0], b[1] - a[1]]), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
    railSolids.push(solid(F, l / 2, 0, l, 0.3));
  }
  world.addSolids([
    ...ISLES.map(([s, v]) => solid(OL, s, v, 6.0, 1.3)),
    ...COLS.map(([s, v]) => solid(OL, s, v, 0.7, 0.7)),
    solid(TF, 0, 0, 7.6, 2.2), solid(PF, 0, 0, 1.8, 0.8), solid(PRF, 0, 0, 1.4, 0.9),
    ...VACS.map(([x, z]) => ({ x, z, yaw: 0, hx: 0.5, hz: 0.5 })),
    ...railSolids,
  ]);
  { const prev = world.signSkip; world.signSkip = (x, z) => { const [s, v] = OL.sv(x, z); return (s > -6 && s < SHOP.s + 6 && v > -SHOP.v - 4 && v < CAN.v1 + 3) || (prev ? prev(x, z) : false); }; }

  let built = false, done = false;
  const decalPos = [], decalUv = [], decalNor = [], decalIdx = [];
  function decal(a, b, y0, y1, R, out = 0.06) {
    const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l, nz = dx / l;
    const A2 = [a[0] + nx * out, a[1] + nz * out], B2 = [b[0] + nx * out, b[1] + nz * out], o = decalPos.length / 3;
    decalPos.push(A2[0], y0, A2[1], B2[0], y0, B2[1], B2[0], y1, B2[1], A2[0], y1, A2[1]);
    const u0 = R.x / DW, u1 = (R.x + R.w) / DW, v0 = 1 - (R.y + R.h) / DH, v1 = 1 - R.y / DH;
    decalUv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    for (let q = 0; q < 4; q++) decalNor.push(nx, 0, nz);
    decalIdx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }

  function* build() {
    const h = (x, z) => world.heightAt(x, z);
    const A = areaKit(world, group, { shadows });
    const p = A.p;
    const G = h(...OL.at(14, 2));
    const k = paintScale();
    const RA = rowAtlas({ SHOPF: [SHOP.s, SHOP.h], SHOPS: [12, SHOP.h], WASHE: [SHOP.v, SHOP.h], BAND: [6, 1.4], BANDT: [CAN.s1 - CAN.s0, 1.4] }, 512, k);
    paintRows(RA.rows);
    yield;
    const dcv = document.createElement('canvas');
    dcv.width = Math.round(DW * k); dcv.height = Math.round(DH * k);
    paintDecals(dcv.getContext('2d'), k);
    yield;
    const wallTex = canvasTex(RA.cv), decTex = canvasTex(dcv, false);
    const decMat = new THREE.MeshLambertMaterial({ map: decTex, transparent: true, alphaTest: 0.2, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide });
    const ws = rowStrips(RA.rows);

    // ---- the shop
    {
      const pts = [OL.at(0, 0), OL.at(SHOP.s, 0), OL.at(SHOP.s, -SHOP.v), OL.at(0, -SHOP.v)];
      const low = Math.min(...pts.map((q) => h(q[0], q[1]))) - 0.35, top = G + SHOP.h;
      ws.prism(pts, low, top, (i) => (i === 0 ? 'SHOPF' : i === 3 ? 'WASHE' : 'SHOPS'), 0.02, low - G);
      const g = lid(pts, top - 0.02); p.add(g, 0x55585c, 0, 0, 0); g.dispose();
      for (let i = 0; i < 4; i++) A.bar(pts[i], pts[(i + 1) % 4], 0.22, SHOP.h - 0.1, SHOP.h + 0.2, 0x2f3236, G);
      A.box(OL, 18, -6, 3.0, 2.0, SHOP.h, SHOP.h + 1.0, 0xc9ccd0, G); A.box(OL, 7, -7, 1.8, 1.4, SHOP.h, SHOP.h + 0.8, 0xc9ccd0, G);
    }
    yield;

    // ---- the canopy, its columns and the pump islands
    {
      const { s0, s1, v0, v1, lo, hi } = CAN;
      A.box(OL, (s0 + s1) / 2, (v0 + v1) / 2, s1 - s0 - 0.1, v1 - v0 - 0.1, lo + 0.06, hi - 0.06, 0xf2f2ef, G);
      const c = [OL.at(s0, v0), OL.at(s1, v0), OL.at(s1, v1), OL.at(s0, v1)];
      // the band: OLEREX on the road side and both ends, plain against the shop
      [[c[1], c[2], 'BANDT'], [c[2], c[3], 'BANDT'], [c[3], c[0], 'BANDT'], [c[0], c[1], 'BAND']].forEach(([a, b, row]) => {
        ws.face(a, b, G + lo, G + hi, row); ws.face(b, a, G + lo, G + hi, row);
      });
      for (const [s, v] of COLS) A.box(OL, s, v, 0.55, 0.55, 0, lo, 0xe9c94f, G);
      for (const [s, v] of ISLES) {
        A.box(OL, s, v, 6.0, 1.15, -0.2, 0.18, 0xc4c6c7, G);
        for (const ds of [-1.6, 1.6]) {
          A.box(OL, s + ds, v, 0.95, 0.55, 0.18, 1.95, 0xeeeeec, G);
          A.box(OL, s + ds, v, 0.97, 0.57, 1.6, 1.95, 0xe9c94f, G);
          A.box(OL, s + ds, v, 0.5, 0.6, 1.0, 1.42, 0x2a2f36, G);
        }
        for (const ds of [-2.8, 2.8]) A.box(OL, s + ds, v, 0.4, 0.6, 0.18, 0.95, 0xe9c94f, G);
      }
    }
    yield;

    // ---- the tank, the Propaan cabinet, the vacuum stands, the pylon, the flags, the rail
    {
      const ty = h(...TANK);
      for (const s of [-2.4, 2.4]) A.box(TF, s, 0, 0.6, 1.6, -0.2, 0.7, 0xb8b6b0, ty);
      const cyl = new THREE.CylinderGeometry(0.95, 0.95, 7.2, 14).rotateZ(Math.PI / 2);
      p.add(cyl, 0xeedc8a, TANK[0], ty + 1.55, TANK[1], TF.YAW); cyl.dispose();
      for (const sgn of [-1, 1]) { const g = new THREE.SphereGeometry(0.95, 12, 6).scale(0.4, 1, 1); const [x, z] = TF.at(sgn * 3.6, 0); p.add(g, 0xeedc8a, x, ty + 1.55, z, TF.YAW); g.dispose(); }
      const py0 = h(...PROPAAN);
      A.box(PRF, 0, 0, 1.2, 0.7, -0.2, 2.0, 0x2a63b5, py0);
      decal(PRF.at(-0.5, 0.36), PRF.at(0.5, 0.36), py0 + 1.3, py0 + 1.3 + (1.0 * DEC.prop.h) / DEC.prop.w, DEC.prop, 0.01);
      decal(PRF.at(-0.5, -0.36), PRF.at(0.5, -0.36), py0 + 1.3, py0 + 1.3 + (1.0 * DEC.prop.h) / DEC.prop.w, DEC.prop, 0.01);
      for (const [x, z] of VACS) {
        const y = h(x, z), VF = frame([x, z], [0.512, 0.859]);
        A.box(VF, 0, 0, 0.5, 0.5, -0.1, 1.5, 0xd5d7d9, y);
        A.box(VF, 0, 0, 1.2, 1.0, 2.2, 2.4, 0xe9c94f, y);
        A.box(VF, 0, 0, 0.12, 0.12, 1.5, 2.2, 0x9a9c9e, y);
      }
      const yy = h(...PYL);
      A.box(PF, 0, 0, 1.6, 0.5, -0.3, 8.2, 0xe9c94f, yy);
      A.box(PF, 0, 0, 1.8, 0.7, -0.3, 0.3, 0x9a9c9e, yy);
      decal(PF.at(-0.75, 0.26), PF.at(0.75, 0.26), yy + 0.6, yy + 8.0, DEC.pyl, 0.01);
      decal(PF.at(0.75, -0.26), PF.at(-0.75, -0.26), yy + 0.6, yy + 8.0, DEC.pyl, 0.01);
      for (const [x, z] of FLAGS) {
        const y = h(x, z);
        p.add(new THREE.CylinderGeometry(0.05, 0.07, 8, 6), 0xe8eaec, x, y + 4, z);
        const FF = frame([x, z], [0.512, 0.859]);
        decal(FF.at(0.06, 0), FF.at(1.36, 0), y + 6.6, y + 7.46, DEC.flag, 0.0);
      }
      A.guardrail(RAIL);
    }
    yield;
    {
      const wm = ws.mesh(new THREE.MeshLambertMaterial({ map: wallTex, side: THREE.FrontSide })); wm.castShadow = shadows; group.add(wm);
      const dg = new THREE.BufferGeometry();
      dg.setAttribute('position', new THREE.Float32BufferAttribute(decalPos, 3)); dg.setAttribute('uv', new THREE.Float32BufferAttribute(decalUv, 2));
      dg.setAttribute('normal', new THREE.Float32BufferAttribute(decalNor, 3)); dg.setIndex(decalIdx); dg.computeBoundingSphere();
      const dm = new THREE.Mesh(dg, decMat);
      dm.matrixAutoUpdate = false; dm.renderOrder = 2;
      group.add(dm);
    }
    yield 'frame';
    jobs.upload(wallTex);
    yield 'frame';
    jobs.upload(decTex);
    yield;
    yield* A.K.finishSteps();
    done = true;
  }

  return {
    info: () => ({ built, done }),
    update(car) {
      if (built || !car || Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 450) return;
      if (![OL.at(0, 0), OL.at(SHOP.s, CAN.v1), PYL, RAIL[0], TANK].every((q) => world.ready(q[0], q[1]))) return;
      built = true;
      jobs.add(build, 'peetri south');
    },
  };
}
