// The offices along Rumbi and Sadama, east of Linnahall's promenade (Martin, 1 Dec 2026, on a shot from the Rumbi
// underpass's east mouth: "Detail this building to the left of linnahall ... Try to cover all buildings which are
// visible from the linnahall"), from his street photos (Rumbi 46, Sadama 5, Poordi; 2024) and the LOD2 blocks:
//   - Rumbi's corner with Poordi (base 243 in '-7_4', 25 x 42 m, 19.4 m): the blue glass office with the zigzag
//     crown, a band of tall triangles round its top, light and blue in turn; glass floors and mullions below;
//   - south of it across Poordi (base 230): dark glass in floors with mullions, a blue-green glass tower at its
//     north-west corner;
//   - the white offices east along Rumbi (base 195, -115 keeps the survey's white and grey), the pale offices and flats
//     between Sadama and Kai (bases -91 and 116).
// The colour survey's own points on these blocks take the same looks (they would win the triangles nearer to them).
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { addHouseColours } from '../streetkit.js';

const KEY = '-7_4', X0 = -5280, Z0 = 1760;
const COL = {
  zig: 0x2a4470, zigLight: 0xf2f0f4, zigBlue: 0x2f4f86, mull: 0x4a5560, roof: 0x7d8186,
  dark: 0x2e3a42, darkMull: 0x1c2328, teal: 0x4f8f97,
  white: 0xebeae7, pale: 0xd6dbe0, flats: 0xe8e6e1,
};
// [base, x0, x1, z0, z1 (its part in this square), look]
const LOOKS = [
  [243, -5190, -5160, 2090, 2135, { wall: COL.zig, roof: COL.roof, plain: true }],
  [230, -5186, -5139, 2148, 2193, { wall: COL.dark, roof: COL.roof, plain: true }],
  [195, -5154, -5110, 2090, 2179, { wall: COL.white, roof: COL.roof }],
  [-91, -5194, -5082, 2203, 2251, { wall: COL.pale, roof: COL.roof }],
  [116, -5168, -5018, 2186, 2262, { wall: COL.flats, roof: COL.roof }],
];
// walls [ax, az, bx, bz, foot, top, outward x, outward z] (from the LOD2 blocks)
const ZIG = [
  [-5164.4, 2090.8, -5189.2, 2092.7, 0.4, 19.4, -0.07, -1.0],
  [-5189.2, 2092.7, -5186.2, 2134.1, 0.4, 19.4, -1.0, 0.07],
  [-5186.2, 2134.1, -5161.4, 2132.3, 0.4, 19.4, 0.07, 1.0],
  [-5161.4, 2132.3, -5164.4, 2090.8, 0.4, 19.4, 1.0, -0.07],
];
const DARK = [
  [-5149.6, 2149.5, -5184.8, 2150.8, 2.6, 19.2, -0.04, -1.0],
  [-5184.8, 2150.8, -5178.8, 2191.8, 2.6, 19.3, -0.99, 0.14],
  [-5178.8, 2191.8, -5140.4, 2180.6, 2.6, 19.3, 0.28, 0.96],
  [-5140.4, 2180.6, -5149.6, 2149.5, 2.6, 19.3, 0.96, -0.28],
];
const CROWN = 4.2;                // the zigzag band's height

export function officeWalls(walls) {
  const a = walls?.sectors?.[KEY];
  if (!a) return;
  const ex = ((walls.extra ||= {})[KEY] ||= {});
  const add = [];
  for (const [base, x0, x1, z0, z1, look] of LOOKS) {
    const e = { roof: look.roof, reach: 40, plain: look.plain };
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] !== base) continue;
      const x = a[i + 1] / 10 + X0, z = a[i + 2] / 10 + Z0;
      if (x < x0 - 5 || x > x1 + 5 || z < z0 - 5 || z > z1 + 5) continue;
      a[i + 3] = (a[i + 3] & 0x1000000) | look.wall;
      ex[i / 4] = { ...ex[i / 4], ...e };
    }
    // its middle and the four corners' insides
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, ix = Math.min(6, (x1 - x0) / 4), iz = Math.min(6, (z1 - z0) / 4);
    for (const [x, z] of [[cx, cz], [x0 + ix, z0 + iz], [x1 - ix, z0 + iz], [x0 + ix, z1 - iz], [x1 - ix, z1 - iz]]) add.push({ base, x, z, wall: look.wall, ...e });
  }
  addHouseColours(walls, KEY, X0, Z0, add);
}

export function* officeSteps(world, group, shadows) {
  const p = new Parts(), geos = [];
  const along = (w, t) => [w[0] + (w[2] - w[0]) * t, w[1] + (w[3] - w[1]) * t];
  // glass in floors: a slim band at every floor and a mullion every 3 m, just proud of the wall
  const floors = (w, y0, y1, step, col) => {
    const [ax, az, bx, bz, , , nx, nz] = w, L = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(-(bz - az), bx - ax);
    const [mx, mz] = along(w, 0.5);
    for (let y = y0; y <= y1 + 0.01; y += step) p.box(L, 0.18, 0.2, col, mx + nx * 0.1, y, mz + nz * 0.1, yaw);
    const n = Math.max(1, Math.round(L / 3));
    for (let i = 1; i < n; i++) { const [x, z] = along(w, i / n); p.box(0.12, y1 - y0, 0.18, col, x + nx * 0.09, (y0 + y1) / 2, z + nz * 0.09, yaw); }
  };

  // ---- the zigzag office: floors below the crown, then its band of tall triangles
  for (const w of ZIG) {
    const [mx, mz] = along(w, 0.5), g = world.heightAt(mx, mz), top = w[5];
    floors(w, g + 3.9, top - CROWN - 0.1, 3.6, COL.mull);
    if (jobs.late()) yield;
  }
  {
    const tris = [[], []];            // light ones pointing down from the top, blue ones up from the band's foot
    for (const [ax, az, bx, bz, , top, nx, nz] of ZIG) {
      const L = Math.hypot(bx - ax, bz - az), n = Math.max(2, Math.round(L / 2.8)), y1 = top + 0.2, y0 = top - CROWN;
      const P = (t, y, o) => [ax + (bx - ax) * t + nx * o, y, az + (bz - az) * t + nz * o];
      for (let i = 0; i < n; i++) {
        const t0 = i / n, t1 = (i + 1) / n, tm = (t0 + t1) / 2;
        tris[0].push(...P(t0, y1, 0.16), ...P(t1, y1, 0.16), ...P(tm, y0, 0.16));
        tris[1].push(...P(t0, y0, 0.12), ...P(tm, y0, 0.12), ...P(t0, y1, 0.12));
        tris[1].push(...P(tm, y0, 0.12), ...P(t1, y0, 0.12), ...P(t1, y1, 0.12));
      }
    }
    tris.forEach((v, k) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
      g.computeVertexNormals();
      geos.push(g);
      p.add(g, k ? COL.zigBlue : COL.zigLight, 0, 0, 0, 0);
    });
  }
  yield;

  // ---- the dark office south of it: floors and mullions, and its blue-green glass corner tower
  for (const w of DARK) {
    const [mx, mz] = along(w, 0.5), g = world.heightAt(mx, mz);
    floors(w, g + 4.0, w[5] - 0.6, 3.5, COL.darkMull);
    if (jobs.late()) yield;
  }
  {
    const x = -5182.6, z = 2153.0, g = world.heightAt(x, z);
    p.box(5.2, 19.9 - g, 5.2, COL.teal, x, (g + 19.9) / 2, z, 0.04);
    for (let y = g + 4; y < 19.5; y += 3.5) p.box(5.3, 0.14, 5.3, COL.darkMull, x, y, z, 0.04);
  }

  const m = p.mesh(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
  for (const g of geos) g.dispose();
  if (m) { m.castShadow = shadows; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m); }
  yield;
}
