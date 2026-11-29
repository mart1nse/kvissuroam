// Lennusadam, the seaplane hangars of 1916-17 (Martin's landmark list, 28 Nov 2026), from the Maa-amet oblique air
// photos of May 2024 (from the four sides) and the LOD2 model, whose three shell domes (base 282 in '-9_3') stay as they
// are, in their own colours and with no generated windows; drawn here:
//   - the long sides: in each bay a dark green lower wall, a concrete beam and the arched glazing up under the dome's
//     edge, concrete piers between the bays;
//   - the ends: the harbour end's tall hangar door and the glazed lunette over it, the town end's lunette behind its
//     low front and the café's glass along the ground;
//   - the lanterns on the three domes: glazed drums with grey caps;
//   - the icebreaker Suur Tõll (1914) at the quay: black hull on a red boot-top, red-brown deck, white deck houses and
//     bridge, two yellow funnels with black tops, three masts, lifeboats.
// Built in steps through the work queue when the car comes within 450 m.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { addHouseColours } from '../streetkit.js';
import { paintScale } from '../paintscale.js';

const XW = -6141.23, XE = -6088.22, ZN = 1268.47, ZS = 1393.6, ZARCH = 1387.0;   // the hangar's sides, its ends, the town end's arch wall
const XM = -6114.7, HALF = 26.5;                                                  // the ends' arch: middle and half width
const PIERS = [1272.0, 1310.5, 1351.2, 1388.0];                                   // along the sides, between the bays
const LANTERNS = [[-6114.4, 1295.2], [-6114.3, 1331.5], [-6114.7, 1367.5]];
const KEY = '-9_3', BASE = 282, X0 = -6560, Z0 = 1120;
const COL = {
  wall: 0xa9a79f, roof: 0x4a4d53, green: 0x2c4a3d, beam: 0x9b9a94, pier: 0xb3b1a9, door: 0x34403c, seam: 0x56635e,
  cafe: 0x2f4f6a, lantern: 0x5a5e64, lglass: 0x9fc4d4,
  hull: 0x1d1e22, boot: 0x9e3326, deck: 0x7e3f30, white: 0xe6e1d6, white2: 0xd2ccbf, funnel: 0xe3b12f, black: 0x16171a, mast: 0x6b4a2e, win: 0x23303a,
};
// Suur Tõll's hull outline (OpenStreetMap), stern to the west
const SHIP = [[-6088.3, 1174.0], [-6075.6, 1176.8], [-6069.9, 1179.8], [-6066.4, 1183.2], [-6070.1, 1185.7], [-6075.4, 1188.2], [-6085.4, 1189.7], [-6089.7, 1189.9], [-6109.2, 1189.1], [-6126.3, 1187.7], [-6133.9, 1185.7], [-6138.6, 1183.1], [-6140.2, 1180.9], [-6140.2, 1178.9], [-6139.1, 1177.4], [-6134.4, 1174.9], [-6128.2, 1173.7], [-6120.7, 1173.0], [-6101.8, 1173.1]];
const SC = [-6103.3, 1181.6], SU = [0.9996, 0.0299], SV = [-0.0299, 0.9996];      // the ship's middle, along it (to the bow), across
const arch = (x) => 13.0 + 6.1 * Math.sqrt(Math.max(0, 1 - ((x - XM) / HALF) ** 2));

export function lennusadamWalls(walls) {
  addHouseColours(walls, KEY, X0, Z0, [{ base: BASE, x: -6115, z: 1331, wall: COL.wall, roof: COL.roof, reach: 80, plain: true }]);
}

// a pane grid: 2 across, 3 up, pale glass in white frames
function paintGlass(cv) {
  const g = cv.getContext('2d'), W = cv.width, H = cv.height;
  const grad = g.createLinearGradient(0, 0, W, H);
  grad.addColorStop(0, '#93a9b3'); grad.addColorStop(1, '#66808c');
  g.fillStyle = grad; g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(0, 0, W / 2, H / 3); g.fillRect(W / 2, (2 * H) / 3, W / 2, H / 3);
  g.fillStyle = '#c9ccc8';
  const t = Math.max(2, W / 40);
  for (let k = 0; k < 2; k++) g.fillRect((k * W) / 2, 0, t, H);
  for (let k = 0; k < 3; k++) g.fillRect(0, (k * H) / 3, W, t);
}

// a lunette in a plane: the shape from y0 up to top(s) for s in [-hw, hw], turned and put in place
function lunette(hw, y0, top, cx, cz, yaw) {
  const sh = new THREE.Shape(), n = 20;
  sh.moveTo(-hw, y0);
  for (let i = 0; i <= n; i++) { const s = -hw + (2 * hw * i) / n; sh.lineTo(s, Math.max(y0 + 0.3, top(s))); }
  sh.lineTo(hw, y0);
  const g = new THREE.ShapeGeometry(sh, 1);
  g.rotateY(yaw); g.translate(cx, 0, cz);
  return g;
}

export function createLennusadam(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const gy = (x, z) => world.heightAt(x, z);
    // ---- the glazing: one painted pane grid, in metres along each lunette
    const s = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(128 * s); cv.height = Math.round(192 * s);
    paintGlass(cv);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.repeat.set(1 / 3, 1 / 3.6); tex.anisotropy = 4;
    const lun = [];
    for (let b = 0; b < 3; b++) {
      const z0 = PIERS[b], z1 = PIERS[b + 1], zc = (z0 + z1) / 2, hw = (z1 - z0) / 2 - 1.0, half = (z1 - z0) / 2 + 0.6;
      const top = (sd) => 12.9 + 6.0 * Math.sqrt(Math.max(0, 1 - (sd / half) ** 2)) - 0.6;
      lun.push(lunette(hw, 9.2, top, XW - 0.07, zc, -Math.PI / 2));       // (the west side, facing west)
      lun.push(lunette(hw, 9.2, top, XE + 0.07, zc, Math.PI / 2));
    }
    lun.push(lunette(17.5, 12.4, (sd) => arch(XM + sd) - 0.55, XM, ZN - 0.07, Math.PI));          // the harbour end
    lun.push(lunette(17.8, 9.4, (sd) => arch(XM + sd) - 0.5, XM, ZARCH + 0.07, 0));              // the town end
    const lg = mergeGeometries(lun);
    for (const g of lun) g.dispose();
    const lm = new THREE.Mesh(lg, new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide }));
    lm.receiveShadow = true; lm.matrixAutoUpdate = false; group.add(lm);
    yield 'frame';
    jobs.upload(tex);
    yield;

    const p = new Parts(), glow = new Parts(), geos = [];
    const keep = (g) => (geos.push(g), g);
    // ---- the long sides: piers, and in each bay the green wall and the beam over it
    for (const [x, out] of [[XW, -1], [XE, 1]]) {
      const yaw = Math.PI / 2;                                              // (local x along z)
      for (const z of PIERS) {
        const g = gy(x + out * 2, z);
        p.box(1.6, 13.6 - g + 0.5, 0.36, COL.pier, x + out * 0.18, (13.6 + g - 0.5) / 2, z, yaw);
      }
      for (let b = 0; b < 3; b++) {
        const z0 = PIERS[b] + 0.8, z1 = PIERS[b + 1] - 0.8, zc = (z0 + z1) / 2, g = gy(x + out * 2, zc);
        p.box(z1 - z0, 8.5 - g + 0.5, 0.14, COL.green, x + out * 0.09, (8.5 + g - 0.5) / 2, zc, yaw);
        for (let k = 1; k < 8; k++) p.box(0.08, 8.5 - g, 0.06, COL.seam, x + out * 0.18, (8.5 + g) / 2, z0 + ((z1 - z0) * k) / 8, yaw);
        p.box(z1 - z0, 0.8, 0.3, COL.beam, x + out * 0.15, 8.9, zc, yaw);
      }
    }
    yield;
    // ---- the harbour end: the tall door in panels between the corner towers, a beam over it
    {
      const z = ZN - 0.08, g = gy(XM, ZN - 3), x0 = -6132.8, x1 = -6096.6, n = 8;
      p.box(x1 - x0, 11.6 - g + 0.4, 0.14, COL.door, (x0 + x1) / 2, (11.6 + g - 0.4) / 2, z, 0);
      for (let k = 1; k < n; k++) p.box(0.12, 11.6 - g, 0.12, COL.seam, x0 + ((x1 - x0) * k) / n, (11.6 + g) / 2, z - 0.08, 0);
      p.box(x1 - x0 + 1, 0.8, 0.35, COL.beam, (x0 + x1) / 2, 12.0, z - 0.12, 0);
    }
    // ---- the town end: the café's glass along the ground under the low front
    {
      const z = ZS + 0.08, g = gy(XM, ZS + 3);
      p.box(34, 3.0, 0.12, COL.cafe, XM, g + 1.9, z, 0);
      for (let k = 0; k <= 12; k++) p.box(0.12, 3.0, 0.16, COL.white2, XM - 17 + (34 * k) / 12, g + 1.9, z + 0.02, 0);
      p.box(34.6, 0.35, 0.5, COL.white2, XM, g + 3.55, z + 0.15, 0);
    }
    yield;
    // ---- the lanterns: a glazed drum on each dome, a low grey cap and a finial
    for (const [x, z] of LANTERNS) {
      p.add(keep(new THREE.CylinderGeometry(4.4, 4.5, 1.6, 8, 1)), COL.lantern, x, 25.6, z);
      glow.add(keep(new THREE.CylinderGeometry(4.25, 4.25, 1.1, 8, 1, true)), COL.lglass, x, 26.95, z);
      for (let k = 0; k < 8; k++) { const a = (k + 0.5) * (Math.PI / 4); p.box(0.18, 1.1, 0.18, COL.lantern, x + Math.sin(a) * 4.3, 26.95, z + Math.cos(a) * 4.3); }
      p.add(keep(new THREE.ConeGeometry(4.7, 1.5, 8, 1)), COL.lantern, x, 28.25, z);
      p.add(keep(new THREE.CylinderGeometry(0.05, 0.08, 1.4, 6)), COL.black, x, 29.6, z);
    }
    yield;
    // ---- Suur Tõll
    const wl = world.waterLevelAt ? world.waterLevelAt(SC[0], SC[1]) : 0;
    const at = (u, v) => [SC[0] + SU[0] * u + SV[0] * v, SC[1] + SU[1] * u + SV[1] * v];
    const YAW = Math.atan2(-SU[1], SU[0]);
    const FREE = 5.0, DECK = wl + FREE;
    {
      const shape = (k) => { const sh = new THREE.Shape(); SHIP.forEach(([x, z], i) => { const u = (x - SC[0]) * k, w = (z - SC[1]) * k; sh[i ? 'lineTo' : 'moveTo'](u, -w); }); return sh; };
      const hull = (k, y0, h) => keep(new THREE.ExtrudeGeometry(shape(k), { depth: h, bevelEnabled: false, curveSegments: 1 }).rotateX(-Math.PI / 2).translate(0, y0, 0));
      p.add(hull(1.0, wl - 1.0, FREE + 1.0), COL.hull, SC[0], 0, SC[1]);
      p.add(hull(1.012, wl - 1.0, 1.5), COL.boot, SC[0], 0, SC[1]);
      p.add(hull(0.97, DECK, 0.06), COL.deck, SC[0], 0, SC[1]);
      p.add(hull(1.004, DECK - 0.25, 0.25), COL.white2, SC[0], 0, SC[1]);           // (the sheer strake, pale)
    }
    const box = (u0, u1, w, y0, h, hex) => { const [x, z] = at((u0 + u1) / 2, 0); p.box(u1 - u0, h, w, hex, x, y0 + h / 2, z, YAW); };
    box(-19, 15, 12, DECK, 2.6, COL.white);                                  // the deck house
    box(-13, 8, 9.5, DECK + 2.6, 2.4, COL.white);                            // the boat deck's house
    box(6, 12, 14, DECK + 5.0, 2.6, COL.white);                              // the bridge, across the ship
    { const [x, z] = at(12.03, 0); p.box(0.06, 0.9, 13.4, COL.win, x, DECK + 6.5, z, YAW); }
    for (const [u0, u1] of [[-19, 15], [-13, 8]]) for (const v of [-1, 1]) {   // windows along the houses
      const w = u0 === -19 ? 6.02 : 4.77, [x, z] = at((u0 + u1) / 2, v * w);
      p.box(u1 - u0 - 2, 0.7, 0.05, COL.win, x, DECK + (u0 === -19 ? 1.5 : 3.9), z, YAW);
    }
    for (const u of [-7, 1.5]) {                                             // the funnels
      const [x, z] = at(u, 0), base = DECK + 5.0;
      const f = keep(new THREE.CylinderGeometry(1.6, 1.7, 6.2, 14).scale(1.35, 1, 1));
      p.add(f, COL.funnel, x, base + 3.1, z, YAW);
      p.add(keep(new THREE.CylinderGeometry(1.62, 1.62, 1.2, 14).scale(1.35, 1, 1)), COL.black, x, base + 6.8, z, YAW);
    }
    for (const [u, h] of [[-27, 17], [18, 21], [-17.5, 12]]) {               // the masts
      const [x, z] = at(u, 0);
      p.add(keep(new THREE.CylinderGeometry(0.16, 0.28, h, 6)), COL.mast, x, DECK + h / 2, z);
    }
    for (const u of [-15, -3]) for (const v of [-1, 1]) {                    // lifeboats on the boat deck's edge
      const [x, z] = at(u, v * 5.3);
      p.box(6.5, 1.0, 1.9, COL.white, x, DECK + 3.4, z, YAW);
      p.box(6.6, 0.12, 2.0, COL.boot, x, DECK + 3.95, z, YAW);
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    const gm = glow.mesh(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, side: THREE.DoubleSide }));
    if (gm) { gm.matrixAutoUpdate = false; group.add(gm); }
    for (const g of geos) g.dispose();
    yield;
    // the ship is solid: its hull in three parts along it, the deck as its top
    const solids = [-24, 0, 24].map((u) => { const [x, z] = at(u, 0); return { x, z, yaw: YAW, hx: u ? 11 : 13, hz: u ? 6.5 : 8.2, tall: DECK - world.heightAt(x, z) }; });
    world.addSolids(solids);
  }

  let built = false;
  const MID = [-6115, 1300];
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 450 || !world.ready(...MID) || !world.ready(-6115, 1395) || !world.ready(-6105, 1180) || !world.ready(-6150, 1330)) return;
      built = true;
      jobs.add(build, 'lennusadam');
    },
  };
}
