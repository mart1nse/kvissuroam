// DRAFT (?woodfloor=1, Rapla's rich look; Martin, 15 Dec 2026, the greenery proposal: "give some more examples of the
// wood floor", "put on the orto pic?", "it also should not be an even look over 100m. some plants come and go, some
// longer parts with only a handful of them ... real life randomness and variety"). The floor of the woods round the
// tracks, in place of the undergrowth's even shrubs:
// - plants in communities that come and go: a broad noise picks what grows where (bilberry carpets, fern stands,
//   scrub with its first yellows, bare needle floor), a second one at a few tens of metres where it grows at all, and
//   a third, long one makes stretches of a hundred metres with only a handful;
// - the floor itself over the air photo: needles, fallen leaves, moss and twigs as a detail that multiplies the
//   photo's own colour under the trees near the camera (WOOD in terrain.js reads a mask made here).
// One piece a kind: ferns (one painted frond picture, 42 triangles a plant), bilberry (the map's 12-triangle leafy
// lump kept knee-high), scrub (the leafy bush, tinted). Built through the work queue with the undergrowth.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { WOOD } from '../terrain.js';

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash(xi, zi), b = hash(xi + 1, zi), c = hash(xi, zi + 1), d = hash(xi + 1, zi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, z) => 0.55 * vnoise(x, z) + 0.3 * vnoise(x * 2.03 + 7.1, z * 2.03 - 3.3) + 0.15 * vnoise(x * 4.1 - 1.7, z * 4.1 + 9.2);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

function fernTexture() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d'), r = rng(7);
  for (let f = 0; f < 2; f++) {
    const ox = f * 256 + 128;
    const leaf = (x, y, ang, len, w, col) => {
      g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = col;
      g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(len * 0.5, -w, len, 0); g.quadraticCurveTo(len * 0.5, w, 0, 0); g.fill(); g.restore();
    };
    for (let k = 0; k < 34; k++) {
      const t = k / 34, y = 500 - t * 480, span = 112 * Math.sin(Math.PI * Math.min(1, 0.15 + t * 0.95)) * (1 - t * 0.55);
      for (const side of [-1, 1]) {
        const base = side * (0.35 + 0.25 * t), n = Math.max(3, Math.round(span / 7));
        for (let p = 0; p < n; p++) {
          const s = p / n, px = ox + side * s * span * Math.cos(base * 0.6), py = y - s * span * 0.32;
          const col = `hsl(${84 + 16 * r() - 8 * t},${46 + 12 * r()}%,${36 + 14 * r() + 8 * (1 - t)}%)`;
          leaf(px, py, side > 0 ? -0.9 - 0.4 * s : Math.PI + 0.9 + 0.4 * s, 17 * (1 - s * 0.6), 5.5 * (1 - s * 0.5), col);
          leaf(px, py, side > 0 ? 0.5 + 0.3 * s : Math.PI - 0.5 - 0.3 * s, 15 * (1 - s * 0.6), 5 * (1 - s * 0.5), col);
        }
      }
    }
    g.strokeStyle = '#4b5a22'; g.lineWidth = 3; g.beginPath(); g.moveTo(ox, 510); g.lineTo(ox, 18); g.stroke();
  }
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}
function fernGeometry() {
  const pos = [], uv = [], nor = [], col = [], idx = [], r = rng(3);
  for (let f = 0; f < 7; f++) {
    const yaw = (f / 7) * Math.PI * 2 + r() * 0.5, L = 0.75 + 0.45 * r(), W = 0.34 * L, rise = 0.9 + 0.5 * r();
    const ca = Math.cos(yaw), sa = Math.sin(yaw), u0 = (f % 2) * 0.5, o = pos.length / 3;
    for (let s = 0; s <= 3; s++) {
      const t = s / 3, out = L * (0.15 + 0.85 * t), up = L * (rise * t - 1.15 * t * t) * 0.9 + 0.02;
      for (const e of [-1, 1]) {
        const w = W * e * 0.5;
        pos.push(ca * out - sa * w, up, sa * out + ca * w); uv.push(u0 + (e > 0 ? 0.5 : 0), t); nor.push(ca * 0.3, 1, sa * 0.3);
        const c = 0.55 + 0.45 * t; col.push(c, c, c);
      }
    }
    for (let s = 0; s < 3; s++) { const a = o + s * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.setIndex(idx);
  return geo;
}

// the floor's detail, 512 px over 4 m: needles, fallen leaves, moss cushions, twigs, cones; read as a multiplier of
// the photo's colour (its mean is handed over, so the photo's own shade stays on average)
function floorTexture() {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 512;
  const g = cv.getContext('2d'), r = rng(11);
  g.fillStyle = '#3a3122'; g.fillRect(0, 0, 512, 512);
  const wrap = (fn) => { for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) fn(dx, dy); };
  for (let k = 0; k < 70; k++) { const x = r() * 512, y = r() * 512, R = 20 + r() * 50, ry = 0.6 + 0.4 * r(), a = r() * 3, c = `hsla(${78 + r() * 22},${35 + r() * 20}%,${20 + r() * 12}%,0.6)`; wrap((dx, dy) => { g.fillStyle = c; g.beginPath(); g.ellipse(x + dx, y + dy, R, R * ry, a, 0, 7); g.fill(); }); }
  for (let k = 0; k < 2600; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 5 + r() * 7; g.strokeStyle = `hsl(${22 + r() * 16},${40 + r() * 25}%,${18 + r() * 24}%)`; g.lineWidth = 1; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  for (let k = 0; k < 420; k++) { const x = r() * 512, y = r() * 512, s = 3 + r() * 5; g.fillStyle = r() < 0.6 ? `hsl(${40 + r() * 14},${60 + r() * 25}%,${38 + r() * 18}%)` : `hsl(${16 + r() * 14},${55 + r() * 20}%,${30 + r() * 12}%)`; g.beginPath(); g.ellipse(x, y, s, s * 0.6, r() * 3, 0, 7); g.fill(); }
  for (let k = 0; k < 900; k++) { g.fillStyle = `hsla(${85 + r() * 25},${40 + r() * 20}%,${26 + r() * 16}%,0.8)`; g.fillRect(r() * 512, r() * 512, 2, 2); }
  for (let k = 0; k < 30; k++) { const x = r() * 512, y = r() * 512, a = r() * 7, l = 20 + r() * 40; g.strokeStyle = '#2a2018'; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
  const d = g.getImageData(0, 0, 512, 512).data; let mr = 0, mg = 0, mb = 0;
  for (let i = 0; i < d.length; i += 64) { mr += d[i]; mg += d[i + 1]; mb += d[i + 2]; }
  const n = d.length / 64, lin = (c) => Math.pow(c / n / 255, 2.2);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.anisotropy = 8;
  return { tex, mean: new THREE.Vector3(lin(mr), lin(mg), lin(mb)) };
}

// trees: flat [x, z, ...] of the woods' stems; distTo(x, z): metres to the nearer lap; ok(x, z): ground free for plants
export function* buildWoodFloor(group, world, { trees, kit, distTo, ok, reach = 75, phone = false, centre, size = 900 }) {
  // where the wood is: a 4 m grid of cells within 7 m of a stem
  const C = 4, half = size / 2, NC = Math.ceil(size / C), cellOf = (x, z) => Math.floor((x - centre[0] + half) / C) + Math.floor((z - centre[1] + half) / C) * NC;
  const wood = new Uint8Array(NC * NC);
  for (let t = 0; t < trees.length; t += 2) {
    const cx = Math.floor((trees[t] - centre[0] + half) / C), cz = Math.floor((trees[t + 1] - centre[1] + half) / C);
    for (let dz = -2; dz <= 2; dz++) for (let dx = -2; dx <= 2; dx++) {
      const x = cx + dx, z = cz + dz;
      if (x >= 0 && z >= 0 && x < NC && z < NC && dx * dx + dz * dz <= 4) wood[x + z * NC] = 1;
    }
  }
  // the floor's mask over the air photo (red: wood floor), 1 px a cell
  const cv = document.createElement('canvas'); cv.width = NC; cv.height = NC;
  const g2 = cv.getContext('2d'), img = g2.createImageData(NC, NC);
  for (let i = 0; i < NC * NC; i++) { img.data[i * 4] = wood[i] * 255; img.data[i * 4 + 3] = 255; }
  g2.putImageData(img, 0, 0);
  yield;
  // plants: a jittered 1.3 m grid inside the wood and within reach of the laps
  const STEP = phone ? 2.2 : 1.3, fern = [], berry = [], scrub = [];
  for (let z = centre[1] - half; z < centre[1] + half; z += STEP) {
    for (let x = centre[0] - half; x < centre[0] + half; x += STEP) {
      const px = x + (hash(x, z) - 0.5) * STEP, pz = z + (hash(z, x) - 0.5) * STEP;
      const ci = cellOf(px, pz);
      if (ci < 0 || ci >= wood.length || !wood[ci]) continue;
      const d = distTo(px, pz);
      if (d > reach || !ok(px, pz)) continue;
      // what grows here: the broad community, whether it grows at all, and the long stretches nearly bare
      const kind = fbm(px / 55 + 3.1, pz / 55 - 8.4);
      const grows = fbm(px / 16 - 5.5, pz / 16 + 1.9);
      const sparse = fbm(px / 160 + 0.7, pz / 160 + 4.2);
      const thr = 0.42 + 0.3 * smooth(0.45, 0.62, sparse) - 0.08 * (1 - d / reach);
      let p = smooth(thr, thr + 0.12, grows);
      const lone = hash(px * 3.1, pz * 1.7) < 0.012;            // a handful anywhere, where nothing else grows
      if (p <= 0 && !lone) continue;
      const roll = hash(px * 1.31, pz * 0.77);
      if (!lone && roll > p) continue;
      const h = hash(px * 0.41, pz * 2.3);
      if (kind < 0.4) berry.push(px, pz, h, kind);
      else if (kind < 0.62) { if (roll < p * 0.55) fern.push(px, pz, h, kind); else if (roll < p * 0.8) berry.push(px, pz, h, kind); }
      else if (kind < 0.72) { if (roll < p * 0.3) scrub.push(px, pz, h, kind); }
      else if (roll < p * 0.18) scrub.push(px, pz, h, kind);
    }
    if (jobs.late()) yield;
  }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), pv = new THREE.Vector3(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), col = new THREE.Color();
  // each kind in pieces of 64 m squares, each drawn only within `within` of the camera (src/still.js): a wood's floor
  // is only seen from near, and the far ones are left out of the frame and the shadow pass
  const SQ = 64;
  const pieces = (geo, mat, list, place, name, within) => {
    const cells = new Map();
    for (let i = 0; i < list.length; i += 4) {
      const key = Math.floor(list[i] / SQ) + ',' + Math.floor(list[i + 1] / SQ);
      let c = cells.get(key); if (!c) cells.set(key, (c = [])); c.push(i);
    }
    const out = [];
    for (const idx of cells.values()) {
      const im = new THREE.InstancedMesh(geo, mat, idx.length);
      idx.forEach((i, n) => {
        const x = list[i], z = list[i + 1], h = list[i + 2], k = list[i + 3];
        const [w, hi, c] = place(x, z, h, k);
        pv.set(x, world.heightAt(x, z) - 0.05, z); q.setFromAxisAngle(up, h * 6.283);
        im.setMatrixAt(n, m.compose(pv, q, sc.set(w, hi, w))); im.setColorAt(n, c);
      });
      im.instanceMatrix.needsUpdate = true; im.name = name; im.matrixAutoUpdate = false; im.receiveShadow = true;
      im.computeBoundingSphere(); im.userData.within = within;
      haze.inAside(im, false);
      out.push(im);
    }
    return out;
  };
  const fmat = new THREE.MeshLambertMaterial({ map: fernTexture(), alphaTest: 0.5, side: THREE.DoubleSide, vertexColors: true });
  const lump = kit?.lump(), bush = kit?.bush();
  const made = [
    ...pieces(fernGeometry(), fmat, fern, (x, z, h) => { const s = 0.8 + 0.9 * h; return [s, s * (0.8 + 0.4 * hash(z, x)), col.setRGB(0.72 + 0.3 * h, 0.8 + 0.18 * hash(x, z), 0.58 + 0.12 * h)]; }, 'wood floor ferns', 70),
    ...(lump ? pieces(lump.geometry, lump.material, berry, (x, z, h) => { const w = 0.5 + 0.8 * h; const red = hash(x * 2.7, z) < 0.12; return [w, 0.25 + 0.3 * hash(z, x * 1.9), red ? col.setRGB(1.25, 0.72, 0.42) : col.setRGB(0.58 + 0.22 * h, 0.84 + 0.2 * h, 0.52)]; }, 'wood floor bilberry', 60) : []),
    ...(bush ? pieces(bush.geometry, bush.material, scrub, (x, z, h, k) => {
      const s = 0.55 + 0.9 * h, turn = fbm(x / 30 + 11, z / 30) * (k > 0.72 ? 1.4 : 0.8);
      return [s * 1.15, s, turn > 0.62 ? col.setRGB(1.85, 1.45, 0.38) : turn > 0.5 ? col.setRGB(1.3, 1.2, 0.5) : col.setRGB(0.72, 0.88, 0.66)];
    }, 'wood floor scrub', 120) : []),
  ];
  for (const im of made) { yield; group.add(im); }
  // the floor over the photo
  const fl = floorTexture();
  const mask = new THREE.CanvasTexture(cv); mask.flipY = false; mask.minFilter = THREE.LinearFilter; mask.generateMipmaps = false;
  WOOD.tex.value = mask; WOOD.floor.value = fl.tex; WOOD.mean.value.copy(fl.mean);
  WOOD.rect.value.set(centre[0] - half, centre[1] - half, 1 / (NC * C), 1);
  return { ferns: fern.length / 4, berry: berry.length / 4, scrub: scrub.length / 4 };
}
