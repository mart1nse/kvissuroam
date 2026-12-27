// Kumu, the art museum on the limestone bank (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (from the four sides) and the ortho (measured only, never pasted). The LOD2 model has its main
// block, the long wedge (base 2119 in '-4_5'), which the facade survey had painted as red brick with windows; here:
//   - the wedge in its own colours, no generated windows: green glass in tall bays on the straight face over the
//     courtyard, a band of the same glass along the top of its curved back where it rises out of the bank, the
//     glazed strip along that curve on its roof;
//   - the arc wing the model lacks: on the same circle, from the wedge's end round to the street, white concrete
//     with ribbon windows over the courtyard, its roof at the level of the bank top behind (drivable from there);
//   - the three long skylight bars on the slope north of the wedge and the long low walls of the courtyard's ramps.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';
import { DRIVE_IN } from '../../city.js';

const C = { x: -2782.8, z: 2978.0, R: 79.7 };              // the circle of the wedge's curved back and of the arc wing
const P0 = [-2855.6, 2984.9], P1 = [-2770.3, 3050.1];       // the wedge's straight face over the courtyard
const ROOF = 49.2, BANK = 42.6;                             // the wedge's roof; the wing's roof, just over the bank top
const RI = 70.0;                                            // the wing's courtyard face
const KEY = '-4_5', BASE = 2119, X0 = -3360, Z0 = 2400;
const COL = { wall: 0x4f8f86, roof: 0x8f9290, conc: 0xdcdad3, conc2: 0xc9c7c0, band: 0x24323a, roofW: 0x9a9c9a, strip: 0x3d6f8c };
const deg = Math.PI / 180;
const onC = (r, a) => [C.x + Math.cos(a) * r, C.z + Math.sin(a) * r];
// the courtyard's ramp walls and the skylight bars (from the ortho)
const RAMPS = [[[-2756.7, 2964.2], [-2726.7, 2988.3]], [[-2768.3, 2983.3], [-2719.2, 2998.3]], [[-2785.0, 2999.2], [-2743.3, 3008.3]]];
const BARS = [[[-2817.8, 2977.5], [-2793.8, 2995.0]], [[-2822.5, 2984.0], [-2798.5, 3000.5]], [[-2826.8, 2990.5], [-2803.0, 3007.0]]];

export function kumuWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -2815, z: 3025, wall: COL.wall, roof: COL.roof, reach: 70, plain: true }]);
}

// one bay of the green glass, 6 m wide and 6 m high: four panes up, a dark frame round it
function paintGlass(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  const grad = g.createLinearGradient(0, 0, 0, H);
  grad.addColorStop(0, '#78b2a8'); grad.addColorStop(1, '#3f7c73');
  g.fillStyle = grad; g.fillRect(0, 0, W, H);
  for (let k = 0; k < 4; k++) {                               // each pane its own shade, a soft reflection across
    g.fillStyle = `rgba(${k % 2 ? '20,50,48' : '200,235,228'},${0.06 + 0.04 * ((k * 7) % 3)})`;
    g.fillRect(0, (k * H) / 4, W, H / 4);
  }
  const ref = g.createLinearGradient(0, H, W, 0);
  ref.addColorStop(0.35, 'rgba(255,255,255,0)'); ref.addColorStop(0.5, 'rgba(225,245,240,0.16)'); ref.addColorStop(0.62, 'rgba(255,255,255,0)');
  g.fillStyle = ref; g.fillRect(0, 0, W, H);
  g.fillStyle = '#26443f';
  for (let k = 0; k < 4; k++) g.fillRect(0, (k * H) / 4, W, Math.max(1, H / 128));
  g.fillRect(0, 0, Math.max(2, W / 64), H);
  g.fillRect(W / 2, 0, Math.max(1, W / 160), H);
}

// a strip of quads standing on a line of points, from y0 to y1 (each point's own y0), pushed out by `out` along
// the given outward normals; uv in bays of `bay` metres
function strip(pts, normals, y0s, y1, out, bay) {
  const pos = [], uv = [], nor = [], idx = [];
  let u = 0;
  for (let i = 0; i < pts.length; i++) {
    if (i) u += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]) / bay;
    const [x, z] = pts[i], [nx, nz] = normals[i];
    pos.push(x + nx * out, y0s[i], z + nz * out, x + nx * out, y1, z + nz * out);
    uv.push(u, y0s[i] / bay, u, y1 / bay);
    nor.push(nx, 0, nz, nx, 0, nz);
    if (i) { const a = (i - 1) * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setIndex(idx);
  geo.computeBoundingSphere();
  return geo;
}

export function createKumu(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    // ---- the green glass: one bay painted, repeated along the straight face and the curved band
    const s = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(256 * s); cv.height = Math.round(256 * s);
    paintGlass(cv);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 4;
    const glassMat = new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide });
    yield;
    if (!DRIVE_IN) {                                          // (the straight face with its doors is Blender's: tools/tln/blender/kumu.py)
      const n = 12, pts = [], nrm = [], y0 = [];
      const U = [P1[0] - P0[0], P1[1] - P0[1]], len = Math.hypot(U[0], U[1]), N = [U[1] / len, -U[0] / len];
      for (let i = 0; i <= n; i++) {
        const p = [P0[0] + (U[0] * i) / n, P0[1] + (U[1] * i) / n];
        pts.push(p); nrm.push(N);
        y0.push(Math.min(world.heightAt(p[0] + N[0] * 1.5, p[1] + N[1] * 1.5), world.heightAt(p[0] + N[0] * 4, p[1] + N[1] * 4)) - 0.6);
      }
      const m = new THREE.Mesh(strip(pts, nrm, y0, ROOF - 0.05, 0.07, 6), glassMat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    {
      const pts = [], nrm = [], y0 = [];
      for (let a = 91.2; a <= 158.8; a += 2.6) { pts.push(onC(C.R, a * deg)); nrm.push([Math.cos(a * deg), Math.sin(a * deg)]); y0.push(BANK - 1.4); }
      const m = new THREE.Mesh(strip(pts, nrm, y0, ROOF - 0.05, 0.08, 4), glassMat);
      m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
    }
    yield 'frame';
    jobs.upload(tex);
    yield;

    const p = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // the glazed strip along the curve on the wedge's roof
    p.add(keep(new THREE.RingGeometry(C.R - 6.2, C.R - 0.5, 28, 1, -150 * deg, 56 * deg).rotateX(-Math.PI / 2)), COL.strip, C.x, ROOF + 0.12, C.z);
    p.add(keep(new THREE.RingGeometry(C.R - 0.5, C.R + 0.1, 28, 1, -150 * deg, 56 * deg).rotateX(-Math.PI / 2)), COL.roofW, C.x, ROOF + 0.18, C.z);
    yield;
    // ---- the arc wing: from the wedge's end round to the street, a box a segment
    const solids = [];
    const A0 = 91.2, A1 = -5, STEP = 3.2, n = Math.round((A0 - A1) / STEP);
    for (let k = 0; k < n; k++) {
      const a = (A0 - (k + 0.5) * STEP) * deg, da = STEP * deg;
      const rm = (C.R + RI) / 2, [x, z] = onC(rm, a), [xi, zi] = onC(RI - 1.5, a);
      const yaw = Math.atan2(-Math.cos(a), -Math.sin(a));       // (local x along the arc)
      const gi = world.heightAt(xi, zi), go = world.heightAt(...onC(C.R + 1, a));
      const foot = Math.min(gi, go) - 0.6, w = 2 * C.R * Math.sin(da / 2) + 0.12, wi = 2 * RI * Math.sin(da / 2) + 0.05;
      p.box(w, BANK - foot, C.R - RI, COL.conc, x, (BANK + foot) / 2, z, yaw);
      p.box(w, 0.12, C.R - RI - 0.7, COL.roofW, x, BANK + 0.06, z, yaw);
      // ribbon windows over the courtyard, one a floor of 3.6 m, down from the top
      for (let y = BANK - 2.4; y - 0.7 > gi + 0.5; y -= 3.6) {
        const [bx, bz] = onC(RI - 0.04, a);
        p.box(wi, 1.4, 0.1, COL.band, bx, y, bz, yaw);
      }
      solids.push({ x, z, yaw, hx: w / 2, hz: (C.R - RI) / 2, tall: BANK - world.heightAt(x, z) });
      if (jobs.late()) yield;
    }
    yield;
    // ---- the skylight bars on the slope north of the wedge: concrete, their glass side to the south-west (with the halls in they are the great
    // hall's own skylights, which the same recipe sets on its terrace)
    if (!DRIVE_IN) for (const [q0, q1] of BARS) {
      const len = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]), U = [(q1[0] - q0[0]) / len, (q1[1] - q0[1]) / len];
      const yaw = Math.atan2(-U[1], U[0]), pieces = Math.ceil(len / 6);
      for (let i = 0; i < pieces; i++) {
        const f = (i + 0.5) / pieces, x = q0[0] + (q1[0] - q0[0]) * f, z = q0[1] + (q1[1] - q0[1]) * f, gy = world.heightAt(x, z), l = len / pieces + 0.02;
        p.box(l, 1.9, 3.2, COL.conc2, x, gy + 0.45, z, yaw);
        p.box(l, 0.12, 3.4, COL.conc, x, gy + 1.46, z, yaw);
        p.box(l, 0.8, 0.08, COL.strip, x - U[1] * 1.62, gy + 0.95, z + U[0] * 1.62, yaw);
        solids.push({ x, z, yaw, hx: l / 2, hz: 1.7, tall: 1.5 });
      }
    }
    // ---- the long low walls of the courtyard's ramps
    for (const [q0, q1] of RAMPS) {
      const len = Math.hypot(q1[0] - q0[0], q1[1] - q0[1]), U = [(q1[0] - q0[0]) / len, (q1[1] - q0[1]) / len];
      const yaw = Math.atan2(-U[1], U[0]), pieces = Math.ceil(len / 5);
      for (let i = 0; i < pieces; i++) {
        const f = (i + 0.5) / pieces, x = q0[0] + (q1[0] - q0[0]) * f, z = q0[1] + (q1[1] - q0[1]) * f, gy = world.heightAt(x, z), l = len / pieces + 0.02;
        p.box(l, 1.6, 0.4, COL.conc, x, gy + 0.25, z, yaw);
        solids.push({ x, z, yaw, hx: l / 2, hz: 0.2 });
      }
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    for (let i = 0; i < solids.length; i += 40) { world.addSolids(solids.slice(i, i + 40)); yield; }
  }

  let built = false;
  const MID = [-2790, 3010];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID) || !world.ready(-2850, 3000) || !world.ready(-2710, 2980) || !world.ready(-2790, 3062)) return;
      built = true;
      jobs.add(build, 'kumu');
    },
  };
}
