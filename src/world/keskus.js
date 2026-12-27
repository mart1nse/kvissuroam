// The Riia / Turu junction, the middle of town, dressed by hand (Martin, 18 Nov, from his street views and
// the Land Board's oblique photos). The map's blocks stay as the masses; in front of them stand painted faces:
//   - Tasku: the TOREPOOD banner at its corner and the glass tower behind it (the shopping centre itself and Kvartal
//     across Turu, which one drives into, are Blender's since 26 Dec 2026: src/world/tartu/malls.js)
//   - the market hall (Turuhoone): brown render, pilasters and tall small-paned windows over the low plinth storey
//   - benches, bins, shrubs in planters and young trees around them
import * as THREE from 'three';
import { Parts, BOX } from '../race/landmarks.js';
import { painter } from './kaubamaja.js';
import { realTreeKit } from './scenery.js';
import { leafyPlants } from './streetkit.js';
import { still, roundAll } from '../still.js';
import { posterPlane } from './adverts.js';
import { jobs } from '../jobs.js';
import { paintScale } from './paintscale.js';
import { TOOME_PREVIEW } from '../city.js';

const CENTRE = [1840, 3080];
const COL = {
  steel: 0x8f93a0, bank: 0x55555f, tasku: 0x7d93b4, turg: 0xb09284, towerCap: 0x8fa3c2,
};

// walls, each left to right as seen from the street: [x, z] points, bottom and top (world y)
const TASKU_BANNER = [[1866.0, 3070.5], [1864.6, 3079.7]];        // where the curve ends at the corner, from its outside
const TOWER = { a: [1915.2, 3008.5], b: [1947.8, 2981.6], sag: 10.5, top: 52.1 };
const TURG = { a: [1759.4, 2992.2], b: [1791.0, 2961.6], c: [1810.6, 2983.0], d: [1779.6, 3013.0], y0: 5.4, top: 13.0 };

// the map's blocks in colours that suit what stands in front of them
export function keskusWalls(walls) {
  if (!walls || !walls.sectors) return;
  const paint = (key, x0, z0, base, hex, box, roof) => {
    const a = walls.sectors[key] || [], extra = ((walls.extra ||= {})[key] ||= {});
    for (let i = 0; i < a.length; i += 4) {
      const x = x0 + a[i + 1] * 0.1, z = z0 + a[i + 2] * 0.1;
      if (a[i] !== base || x < box[0] || x > box[2] || z < box[1] || z > box[3]) continue;
      a[i + 3] = (a[i + 3] & 0x1000000) | hex;
      if (roof !== undefined) extra[i / 4] = { ...extra[i / 4], roof };
    }
  };
  paint('4_6', 1760, 3040, 69, COL.bank, [1740, 3100, 1920, 3270], 0x4b4b58);              // (Swedbank's house on Turu: Kvartal has its number in the survey too)
  paint('4_6', 1760, 3040, -38, COL.tasku, [1850, 3000, 2030, 3150], 0x6d7388);
  paint('4_5', 1760, 2400, 3, COL.tasku, [1880, 2940, 2000, 3040]);
  paint('4_5', 1760, 2400, 23, COL.turg, [1740, 2940, 1840, 3040], 0x8e8f9c);
}

function rnd(seed) {
  let s = seed * 9301 + 49297;
  return () => { s = (s * 9301 + 49297) % 233280; return s / 233280; };
}

// ---------------------------------------------------------------- painters (s along the wall, y world height)
// the market hall: pilasters and tall small-paned windows
function hall(P, len) {
  const y0 = TURG.y0, top = P.top;
  P.rect(0, len, 0, top, '#c7a898');
  P.rect(0, len, top - 0.7, top, '#b39686'); P.rect(0, len, top - 0.85, top - 0.7, '#e3cfc2');
  const n = Math.round(len / 4.3), w = len / n;
  for (let k = 0; k < n; k++) {
    const s = k * w;
    P.rect(s + 0.95, s + w - 0.95, y0 + 0.9, top - 1.9, '#7c3f42');
    P.rect(s + 1.08, s + w - 1.08, y0 + 1.02, top - 2.02, '#9db3a8');
    for (let q = 1; q < 4; q++) P.rect(s + 1.08 + (w - 2.16) * q / 4 - 0.035, s + 1.08 + (w - 2.16) * q / 4 + 0.035, y0 + 1.02, top - 2.02, '#7c3f42');
    for (let y = y0 + 1.9; y < top - 2.1; y += 0.9) P.rect(s + 1.08, s + w - 1.08, y - 0.03, y + 0.03, '#7c3f42');
    P.rect(s + 1.3, s + w - 1.3, top - 1.6, top - 1.05, '#8fa39b');
  }
  for (let k = 0; k <= n; k++) { const s = k * w; P.rect(s - 0.42, s + 0.42, y0, top - 0.85, '#b89a8a'); P.rect(s - 0.42, s - 0.3, y0, top - 0.85, '#d5bcae'); P.rect(s - 0.5, s + 0.5, top - 1.15, top - 0.85, '#d5bcae'); P.rect(s - 0.5, s + 0.5, y0, y0 + 0.5, '#d5bcae'); }
}
function plinth(P, len, gy, { kiosks = false } = {}) {
  const top = P.top;
  P.rect(0, len, 0, top, '#e2d2c6');
  P.rect(0, len, top - 0.35, top, '#8e8f9c');
  for (let s = 2; s < len - 2.5; s += 4.3) { const y = gy(s) + 1.3; P.rect(s, s + 2.2, y, y + 1.3, '#8a3d42'); P.rect(s + 0.1, s + 2.1, y + 0.1, y + 1.2, '#93a8a0'); for (const q of [0.75, 1.45]) P.rect(s + q - 0.03, s + q + 0.03, y, y + 1.3, '#8a3d42'); }
  if (kiosks) {
    P.rect(2, len - 2, gy(len / 2), gy(len / 2) + 2.9, '#2e3550');
    P.rect(2, len - 2, gy(len / 2) + 2.3, gy(len / 2) + 2.9, '#f2c33c');
    P.text('KEBAB', len * 0.3, gy(len / 2) + 2.6, 0.5, '#22232b', '800'); P.text('JÄÄTIS', len * 0.72, gy(len / 2) + 2.6, 0.5, '#22232b', '800');
    for (let s = 3; s < len - 3; s += 2.2) P.rect(s, s + 1.8, gy(len / 2) + 0.9, gy(len / 2) + 2.1, '#6a7694');
  }
}

// white (or coloured) letters on a clear ground, for signs that stand free on a roof or a canopy edge
// (some twenty of them: 11 MB of canvases and 19 of the card on an older iPhone until 24 Dec 2026, a fifth of that at its paintScale)
function letters(word, w, h, colour = '#ffffff', font = '700') {
  const c = document.createElement('canvas');
  c.width = Math.round(1024 * paintScale()); c.height = Math.max(8, Math.round(c.width * h / w));
  const g = c.getContext('2d');
  g.fillStyle = colour; g.textAlign = 'center'; g.textBaseline = 'middle';
  let size = c.height * 0.86;
  g.font = `${font} ${size}px "Helvetica Neue", Arial, sans-serif`;
  const m = g.measureText(word).width;
  if (m > c.width * 0.96) { size *= c.width * 0.96 / m; g.font = `${font} ${size}px "Helvetica Neue", Arial, sans-serif`; }
  g.fillText(word, c.width / 2, c.height / 2);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
export function createKeskus(scene, world, { shadows = true } = {}) {
  const group = still(new THREE.Group());       // nothing here moves once built (src/still.js)
  scene.add(group);
  let built = false;

  function* build() {
    built = true;
    const p = new Parts();
    const h = (x, z) => world.heightAt(x, z);

    // a painted skin over a wall line: quads `out` metres in front of it, from y0 up to top
    const skin = function* (pts, y0, top, paint, out = 0.09, ppm = 20) {
      const cum = [0];
      for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
      const len = cum[cum.length - 1];
      const where = (s, o = 0.6) => {
        let k = 1;
        while (k < pts.length - 1 && cum[k] < s) k++;
        const a = pts[k - 1], b = pts[k], t = (s - cum[k - 1]) / (cum[k] - cum[k - 1]), dx = (b[0] - a[0]) / (cum[k] - cum[k - 1]), dz = (b[1] - a[1]) / (cum[k] - cum[k - 1]);
        return [a[0] + (b[0] - a[0]) * t - dz * o, a[1] + (b[1] - a[1]) * t + dx * o, dx, dz];
      };
      const gy = (s) => { const q = where(Math.min(len, Math.max(0, s))); return h(q[0], q[1]); };
      const P = painter(len, y0, top, Math.min(ppm, 4096 / len));
      P.top = top;
      yield 'frame';
      paint(P, len, gy);
      const map = yield* P.textureSteps();
      const pos = [], uv = [], nor = [];
      for (let k = 1; k < pts.length; k++) {
        const a = pts[k - 1], b = pts[k], l = cum[k] - cum[k - 1], dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l, nx = -dz, nz = dx;
        const ax = a[0] + nx * out, az = a[1] + nz * out, bx = b[0] + nx * out, bz = b[1] + nz * out, u0 = cum[k - 1] / len, u1 = cum[k] / len;
        pos.push(ax, y0, az, bx, y0, bz, bx, top, bz, ax, y0, az, bx, top, bz, ax, top, az);
        uv.push(u0, 0, u1, 0, u1, 1, u0, 0, u1, 1, u0, 1);
        for (let q = 0; q < 6; q++) nor.push(nx, 0, nz);
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      // pulled a little toward the camera in depth as well, so a map wall standing just behind never shows through
      const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }));
      m.receiveShadow = true;
      group.add(m);
      return { len, where, gy };
    };
    // a free-standing sign: letters on a clear ground, lit from within
    const sign = (word, x, y, z, w, hh, yaw, colour, font) => {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(w, hh), new THREE.MeshBasicMaterial({ map: letters(word, w, hh, colour, font), transparent: true, alphaTest: 0.35, side: THREE.DoubleSide, fog: true }));
      m.position.set(x, y, z); m.rotation.y = yaw;
      group.add(m);
    };
    const yawOf = (dx, dz) => Math.atan2(-dz, dx);

    // ================= Tasku (the house itself is Blender's: tartu/malls.js) =================
    {
      // the TOREPOOD banner on the corner over the junction (Martin, 25 Nov), clickable like the bus stops' posters:
      // hung flat across the end of the curve on two steel arms, facing Narva mnt (TASKU_BANNER: its two ends)
      const [[ax, az], [bx, bz]] = TASKU_BANNER, l = Math.hypot(bx - ax, bz - az), tx = (bx - ax) / l, tz = (bz - az) / l;
      // OUT m off the line: the curve's bend stands 0.9 m out of it, and a banner only 0.07 m clear of the glass was
      // cut into strips by the glass on an iPhone 13 (Martin, 25 Nov: too little depth between them on its GPU)
      const OUT = 2.5, nx = -tz, nz = tx, mx = (ax + bx) / 2 + nx * OUT, mz = (az + bz) / 2 + nz * OUT, y = h(mx, mz), W = 9, H = W * 592 / 416;
      const yaw = Math.atan2(nx, nz), m = posterPlane(W, H, 120);
      m.position.set(mx, y + 7 + H / 2, mz); m.rotation.y = yaw;
      m.userData.tasku = true;
      group.add(m);
      for (const yy of [y + 7 - 0.1, y + 7 + H + 0.1]) p.box(W + 0.2, 0.16, OUT + 0.1, COL.steel, mx - nx * OUT / 2, yy, mz - nz * OUT / 2, yaw);
    }
    if (jobs.late()) yield;
    {
      // the glass tower: a curved front on the river side, a flat back
      const { a, b, sag, top } = TOWER, n = 18, arc = [];
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), nx = dz / l, nz = -dx / l;      // bulges to the north-west
      for (let k = 0; k <= n; k++) { const t = k / n, o = sag * 4 * t * (1 - t); arc.push([a[0] + dx * t + nx * o, a[1] + dz * t + nz * o]); }
      const front = arc.slice().reverse(), y0 = 0;
      const tower = (P, len) => {
        const g = P.g, gr = g.createLinearGradient(0, 0, 0, P.Y(0));
        gr.addColorStop(0, '#d6b2ea'); gr.addColorStop(0.3, '#93aede'); gr.addColorStop(1, '#55709e');
        g.fillStyle = gr; g.fillRect(0, 0, P.X(len), P.Y(0));
        for (let y = 4.5; y < top; y += 3.4) { P.rect(0, len, y, y + 0.9, 'rgba(235,240,250,0.55)'); P.rect(0, len, y + 0.9, y + 1.0, 'rgba(40,50,90,0.25)'); }
        for (let s = 0; s <= len; s += 1.35) P.rect(s - 0.03, s + 0.03, 0, top, 'rgba(225,232,245,0.8)');
        P.rect(0, len, top - 1.2, top, '#e8edf5');
      };
      yield* skin(front, y0, top, tower, 0, 12);
      yield* skin([[a[0] + 4.6, a[1] + 3.4], [b[0] + 0.6, b[1] + 8.6]], y0, top, tower, 0.2, 12);
      yield* skin([[a[0] + 4.6, a[1] + 3.4], a], y0, top, tower, 0, 12);
      yield* skin([b, [b[0] + 0.6, b[1] + 8.6]], y0, top, tower, 0, 12);
      const cap = new THREE.Shape([...arc, [b[0] + 0.6, b[1] + 8.6], [a[0] + 4.6, a[1] + 3.4]].map(([x, z]) => new THREE.Vector2(x, -z)));
      p.add(new THREE.ShapeGeometry(cap).rotateX(-Math.PI / 2), COL.towerCap, 0, top + 0.02, 0);
      sign('tasku', (a[0] + b[0]) / 2 + nx * (sag + 0.4), top - 3.2, (a[1] + b[1]) / 2 + nz * (sag + 0.4), 9, 2.6, yawOf(-dx / l, -dz / l), '#ffffff', '500');
    }

    if (jobs.late()) yield;
    // ================= the market hall ================= (one drives into Blender's: src/world/tartu/malls.js)
    if (!TOOME_PREVIEW) {
      const { a, b, c, d, y0, top } = TURG;
      for (const W of [[a, d], [d, c], [c, b], [b, a]]) yield* skin(W, y0, top, (P, len) => hall(P, len), 0.08, 22);
      yield* skin([[1756.8, 2992.4], [1779.3, 3015.8]], 0, 5.45, (P, len, gy) => plinth(P, len, gy), 0.08, 22);
      yield* skin([[1790.5, 2960.0], [1756.8, 2992.4]], 0, 5.45, (P, len, gy) => plinth(P, len, gy), 0.08, 22);
      yield* skin([[1795.4, 3018.1], [1815.4, 2998.8]], 0, 3.65, (P, len, gy) => plinth(P, len, gy, { kiosks: true }), 0.08, 22);
      const [mx, mz] = [(a[0] + d[0]) / 2 - 0.72 * 0.2, (a[1] + d[1]) / 2 + 0.7 * 0.2];
      sign('TURUHOONE', mx, top - 0.42, mz, 9, 0.6, yawOf(0.7, 0.72), '#f3e6da', '700');
    }

    // ================= green things =================
    const r = rnd(23), trees = [];
    if (jobs.late()) yield;
    for (let k = 0; k < 6; k++) trees.push([1872.5 + k * 7.6, 3103.2 + k * 7.9, 5.2 + r() * 1.4, 0]);       // the row along Tasku's Turu side
    for (const [x, z] of [[1838, 3008], [1846, 3001], [1829, 3016], [1857, 2992]]) trees.push([x, z, 8 + r() * 2.5, 0]);    // by the market hall lawn
    for (const [x, z] of [[1858, 3072], [1862, 3062]]) trees.push([x, z, 6 + r() * 1.5, 1]);                // the lawn at Tasku's corner
    const kit = realTreeKit();
    for (const sp of [0, 1]) {
      if (jobs.late()) yield;
      const list = trees.filter((t) => t[3] === sp), S = kit && kit.species && kit.species[sp];
      if (!list.length) continue;
      if (S && S.near) {
        const im = new THREE.InstancedMesh(S.near, S.soloMat, list.length);
        const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
        list.forEach(([x, z, hh], k) => { m.compose(new THREE.Vector3(x, h(x, z) - 0.05, z), q.setFromAxisAngle(up, k * 2.1), new THREE.Vector3(hh * 0.6, hh, hh * 0.6)); im.setMatrixAt(k, m); im.setColorAt(k, col.setRGB(0.95, 0.95, 0.85)); });
        im.castShadow = shadows; im.customDepthMaterial = S.soloDepth; roundAll(im);
        group.add(im);
      } else for (const [x, z, hh] of list) { p.add(new THREE.CylinderGeometry(0.08, 0.12, hh * 0.5, 6), 0x6b5444, x, h(x, z) + hh * 0.25, z); p.add(new THREE.IcosahedronGeometry(hh * 0.3, 1), 0x7fbf6a, x, h(x, z) + hh * 0.68, z); }
    }
    if (jobs.late()) yield;
    // shrubs: the planter beside Kvartal's car park ramp (clear of its door there), the ring of the flower bed by the market hall
    for (let k = 3; k < 7; k++) plants.push([1839 + k * 1.5, h(1839 + k * 1.5, 3119 + k * 3.1) - 0.05, 3119 + k * 3.1, 3.2, 1.5 + (k % 3) * 0.3, k, 3.2]);
    for (let k = 0; k < 14; k++) { const a = k / 14 * 6.283, x = 1814 + Math.cos(a) * 4.6, z = 3033 + Math.sin(a) * 4.6; plants.push([x, h(x, z) - 0.05, z, 2.3, 0.8, a, 2.3]); }
    plants.push([1814, h(1814, 3033) - 0.05, 3033, 3.4, 1.1, 0, 3.4]);
    const leafy = leafyPlants(group, shadows);
    for (const [x, y, z, w, hh, yaw, depth] of plants) {
      if (leafy.ok) leafy.bush(x, y, z, w, hh, yaw, [0.95, 1, 0.92], depth);
      else p.add(new THREE.IcosahedronGeometry(0.5, 1).scale(w, hh * 1.2, depth), 0x5fa565, x, y + hh * 0.5, z, yaw);
    }
    if (jobs.late()) yield;
    leafy.finish();

    const mesh = yield* p.meshSteps(new THREE.MeshLambertMaterial({ vertexColors: true }));
    if (mesh) { mesh.castShadow = shadows; mesh.receiveShadow = true; group.add(mesh); }
  }
  const plants = [];

  return {
    update(car) {
      if (built || !car) return;
      if (Math.hypot(car.x - CENTRE[0], car.z - CENTRE[1]) > 900) return;
      if ([[1750, 3175], [1884, 3184], [1927, 3020], [1947, 2982], [1757, 2992], [1814, 3033], [1920, 3137]].every((q) => world.ready(q[0], q[1]))) { built = true; jobs.add(build, 'keskus'); }
    },
  };
}

// benches, bins and keep-right signs on the island noses: [kind, x, z, compass yaw]. All of them can be knocked over.
export function keskusProps() {
  const BENCH = 3, BIN = 4, MANDATORY = 13;
  return [
    [BENCH, 1822, 3108, 315], [BENCH, 1830, 3112, 315], [BIN, 1826, 3106, 0],
    [BENCH, 1872, 3082, 225], [BIN, 1869, 3085.5, 0], [BENCH, 1884, 3060, 315],
    [BENCH, 1806, 3040, 135], [BENCH, 1822, 3040, 225], [BIN, 1810, 3043, 0],
    [MANDATORY, 1803.5, 3083.5, 45],
  ];
}
