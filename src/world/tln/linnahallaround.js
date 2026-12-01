// Around Linnahall, what is seen from its top and from the Mere puiestee spawn (Martin, 1 Dec 2026: "add a lot of detail
// to the buildings and roads around linnahall ... the kultuurikatel, the tallink buildings, everything you can see from
// on top of the linnahall. also detail the new spawning place view"), from his street photos of Sadama, Kai, Poordi and
// Rumbi (2018 to 2024), the Land Board's air photo and the LOD2 blocks (their walls read from the sector files):
//   - Tallink's head office (Sadama 5, LOD2 base 352 in '-7_4', beside the spawn): dark blue glass behind the white
//     X frames that run up its whole height on every side, a white band round its top, TALLINK on its north-west
//     corner;
//   - the Circle K station on Põhja puiestee (canopy base 868, shop 382 in '-8_4'): the canopy's red fascia, the pumps
//     on their islands, the price pylon at the corner; the shop white with its red band;
//   - Kultuurikatel (base 142 in '-8_4'): its grey limestone hall with the tall windows, and the brick chimney.
// All of it as one mesh of boxes and one small sign picture, built through the work queue when the car is within 600 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { addHouseColours } from '../streetkit.js';

const COL = {
  frame: 0xf2f2ee, band: 0xe9e9e4, glass: 0x2b3e5f, roof: 0x6f747b,
  ckRed: 0xd2534a, ckWhite: 0xf1efea, ckGrey: 0x8d9096, pump: 0xe6e4df, pumpRed: 0xc8504a, island: 0xb9b6ae,
  stone: 0xb5b0a3, brick: 0x8c5a47,
};

// Tallink's walls: [ax, az, bx, bz, foot, top, outward x, outward z] (from the LOD2 block)
const TALLINK = [
  [-5254.4, 2256.8, -5259.4, 2295.2, 1.5, 27.1, -0.99, -0.13],     // west, to Mere puiestee
  [-5241.0, 2244.4, -5254.4, 2256.8, 1.5, 26.5, -0.68, -0.73],     // north-west, to Sadama and Linnahall
  [-5235.6, 2249.2, -5241.0, 2244.4, 1.5, 27.4, 0.67, -0.74],      // the north-east corner
  [-5222.6, 2287.0, -5235.6, 2249.2, 1.5, 27.4, 0.94, -0.33],      // east
  [-5259.4, 2295.2, -5246.7, 2292.6, 1.5, 23.0, 0.2, 0.98],        // south, its two wings either side of the court
  [-5238.0, 2290.7, -5222.6, 2287.0, 1.5, 23.2, 0.23, 0.98],
];
const CK = { x0: -5319.3, x1: -5308.3, z0: 2159.0, z1: 2178.0, top: 10.6 };   // the station's canopy
const MID = [-5300, 2200];

export function aroundWalls(walls) {
  addHouseColours(walls, '-7_4', -5280, 1760, [{ base: 352, x: -5241, z: 2270, wall: COL.glass, roof: COL.roof, reach: 40, plain: true }]);
  addHouseColours(walls, '-8_4', -5920, 1760, [
    { base: 868, x: -5313.8, z: 2168.5, wall: COL.ckWhite, roof: COL.ckWhite, reach: 14, plain: true },
    { base: 382, x: -5315.5, z: 2154.5, wall: COL.ckWhite, roof: COL.ckGrey, reach: 14, plain: true },
    { base: 142, x: -5398.9, z: 2108.4, wall: COL.brick, roof: COL.brick, reach: 7, plain: true, style: 1.3 },
    // (the hall in several points: the colour survey's own points on it are nearer to parts of it than one would be)
    { base: 142, x: -5410, z: 2145, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5440, z: 2115, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5440, z: 2172, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5378, z: 2122, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5378, z: 2172, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5410, z: 2110, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
    { base: 142, x: -5410, z: 2178, wall: COL.stone, roof: 0x7a7c7e, reach: 70, style: 3.25 },
  ]);
}

export function createLinnahallAround(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const p = new Parts(), solids = [], geos = [];
    const keep = (g) => (geos.push(g), g);
    // a bar from (ax, ay, az) to (bx, by, bz), w wide across the wall and d deep, the wall's outward normal (nx, nz)
    const bar = (a, b, w, d, nx, nz, col) => {
      const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz), h = Math.hypot(dx, dz);
      const g = new THREE.BoxGeometry(L, w, d).rotateZ(Math.atan2(dy, h)).rotateY(Math.atan2(-dz, dx));
      p.add(keep(g.translate((a[0] + b[0]) / 2 + nx * 0.25, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + nz * 0.25)), col, 0, 0, 0, 0);
    };

    // ---- Tallink: the X frames, a bay of about 5.3 m each, and the white band round the top
    for (const [ax, az, bx, bz, foot, top, nx, nz] of TALLINK) {
      const L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(L / 5.3));
      const at = (t, y) => [ax + ((bx - ax) * t) / n, y, az + ((bz - az) * t) / n];
      const y0 = foot + 0.3, y1 = top - 0.9;
      for (let i = 0; i < n; i++) {
        bar(at(i, y0), at(i + 1, y1), 0.55, 0.4, nx, nz, COL.frame);
        bar(at(i + 1, y0), at(i, y1), 0.55, 0.4, nx, nz, COL.frame);
      }
      bar(at(0, top - 0.45), at(n, top - 0.45), 0.9, 0.5, nx, nz, COL.band);
      if (jobs.late()) yield;
    }
    yield;

    // ---- Circle K: the canopy's red fascia with a white line, the pumps on three islands, the pylon at the corner
    {
      const { x0, x1, z0, z1, top } = CK, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
      const g = world.heightAt(cx, cz);
      for (const [w, d, x, z] of [[x1 - x0 + 0.4, 0.3, cx, z0 - 0.15], [x1 - x0 + 0.4, 0.3, cx, z1 + 0.15], [0.3, z1 - z0, x0 - 0.15, cz], [0.3, z1 - z0, x1 + 0.15, cz]]) {
        p.box(w, 1.0, d, COL.ckRed, x, top - 0.55, z);
        p.box(w + 0.02, 0.12, d + 0.02, COL.ckWhite, x, top - 0.18, z);
      }
      for (const z of [cz - 5.5, cz, cz + 5.5]) {
        p.box(1.3, 0.18, 4.2, COL.island, cx, g + 0.09, z);
        for (const dz of [-1, 1]) {
          p.box(0.55, 1.75, 0.8, COL.pump, cx, g + 0.18 + 0.875, z + dz * 1.0);
          p.box(0.57, 0.3, 0.82, COL.pumpRed, cx, g + 1.75, z + dz * 1.0);
        }
        // the canopy's posts on the islands
        p.box(0.35, top - 1.0 - g, 0.35, COL.ckGrey, cx, (g + top - 1.0) / 2, z + 1.85);
        solids.push({ x: cx, z, yaw: 0, hx: 0.7, hz: 2.1, tall: 1.9 });
        if (jobs.late()) yield;
      }
      // the pylon on the corner by Põhja puiestee
      const px = -5303.5, pz = 2183.5, pg = world.heightAt(px, pz);
      p.box(1.5, 6.5, 0.45, COL.ckWhite, px, pg + 3.25, pz);
      p.box(1.4, 1.4, 0.5, COL.ckRed, px, pg + 5.6, pz);
      p.box(1.3, 1.6, 0.5, COL.ckGrey, px, pg + 3.6, pz);
      solids.push({ x: px, z: pz, yaw: 0, hx: 0.8, hz: 0.3, tall: 6.5 });
    }
    yield 'frame';

    const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
    for (const g of geos) g.dispose();
    yield;
    world.addSolids(solids);
    yield 'frame';

    // ---- the TALLINK sign on the north-west corner, and the K on the pylon: one small picture
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(512 * k); cv.height = Math.round(256 * k);
    const c = cv.getContext('2d');
    c.scale(k, k);
    c.font = '900 92px "Arial Black", "Helvetica Neue", Arial, sans-serif'; c.textBaseline = 'middle'; c.fillStyle = '#f7f7f4';
    c.fillText('TALLINK', 70, 64);
    c.save(); c.translate(22, 64); c.rotate(-0.35); c.fillRect(-10, -34, 20, 68); c.restore();
    c.fillStyle = '#d2534a'; c.fillRect(0, 128, 128, 128);
    c.fillStyle = '#ffffff'; c.font = '900 110px Arial, sans-serif'; c.textAlign = 'center'; c.fillText('K', 64, 196);
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshLambertMaterial({ map: tex, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide });
    const plane = (w, h, u0, v0, u1, v1, x, y, z, yaw) => {
      const geo = new THREE.PlaneGeometry(w, h), uv = geo.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setXY(i, u0 + uv.getX(i) * (u1 - u0), v0 + uv.getY(i) * (v1 - v0));
      const q = new THREE.Mesh(geo, mat);
      q.position.set(x, y, z); q.rotation.y = yaw; q.updateMatrix(); q.matrixAutoUpdate = false;
      group.add(q);
    };
    {
      const [ax, az, bx, bz, , top, nx, nz] = TALLINK[1];
      plane(13, 3.25, 0, 0.5, 1, 1, (ax + bx) / 2 + nx * 0.6, top + 1.75, (az + bz) / 2 + nz * 0.6, Math.atan2(nx, nz));
    }
    {
      const px = -5303.5, pz = 2183.5, pg = world.heightAt(px, pz);
      for (const s of [-1, 1]) plane(1.2, 1.2, 0, 0, 0.25, 0.5, px, pg + 5.6, pz + s * 0.27, s > 0 ? 0 : Math.PI);
    }
    jobs.upload(tex);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - MID[0], car.z - MID[1]) > 600 || !world.ready(...MID) || !world.ready(-5240, 2270)) return;
      built = true;
      jobs.add(build, 'linnahall around');
    },
  };
}
