// The plants of the Ahvenisto circuit's banks and woods, shaped in Blender (Martin, 22 Dec 2026: "can blender be als used
// here to shapre the grass and other shrubbery?"; `?finPlants=0` the painted ones and none on the banks). Two small
// pictures made by tools/fin/blender/plants.py, every blade and leaf modelled there: `ferns.webp`, the wood floor's fronds
// in place of the painted ones, and `plants.webp`, twelve plants from the side in cells of 256 dots. A phone holds the second
// at half its size; an iPhone or a phone under 6 GB has no plants, as it has none on the floor.
// What stands where goes by stretches of some 100 m (Martin, the same day: "if driving from 100m to the next one, then
// perhaps the shrubbery, the color and frequency etc changes"): each place takes one of six mixes (MIXES), a tint between
// straw, green and rust, and a thickness of its own, from three broad noises whose edges run into one another; within a
// stretch the plants stand in closed drifts, lower towards their edges, never one by one. Thick on the banks nobody mows
// and in a belt right behind the woods' rails (his photos: "tall tawny grass along the rail, the dark wood behind it"),
// short between the track and the rail, reeds in the wet hollows, birch saplings and willows at the wood's edge. All of it is drawn as the bilberry is: crossed upright sheets, copies of one
// shape in pieces of 40 m, the bilberry's own material (so no program more), in the garage's work queue with the floor.
// A piece thins out with distance by its copies' chance order, so nothing comes or goes as a square. Soft: a car drives
// through, as through the tall grass, and none stands within 2.5 m of the tarmac.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { haze } from '../../still.js';
import { HML, RICH_LOOK } from '../../city.js';
import RAILS from './ahvenisto-rails.json';
import { trodden } from './bank.js';
import { weedSpots } from './weeds.js';

export const FIN_PLANTS = HML && RICH_LOOK && !(typeof location !== 'undefined' && /[?&]finPlants=0/.test(location.search));

const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
function vnoise(x, z) {
  const xi = Math.floor(x), zi = Math.floor(z), xf = x - xi, zf = z - zi;
  const u = xf * xf * (3 - 2 * xf), v = zf * zf * (3 - 2 * zf);
  const a = hash(xi, zi), b = hash(xi + 1, zi), c = hash(xi, zi + 1), d = hash(xi + 1, zi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, z) => 0.6 * vnoise(x, z) + 0.4 * vnoise(x * 2.3 + 7.1, z * 2.3 - 3.3);
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// a cell of plants.webp as [u0, v0, u1, v1] (rows from the top, a dot and a half in from its sides)
const IN = 1.5 / 1024;
export const cellUv = (k) => [(k % 4) / 4 + IN, 1 - (Math.floor(k / 4) + 1) / 3 + IN * 1.34, (k % 4 + 1) / 4 - IN, 1 - Math.floor(k / 4) / 3 - IN * 1.34];
export const BERRY_UV = [cellUv(0), cellUv(1)];

// the two pictures, fetched with the woods' masks behind the loading bar, each with its smaller copies under it in the
// file (plants.py `save`: a copy keeps as much of each leaf as the first, where the card's own would lose thin blades), cut
// out as they are stored, the colour under a see-through dot kept; half: a phone leaves the first copy of the plants out.
// And the ground's colours as the tall grass takes them (tools/fin/ahvenisto-grass.py), so a tuft is of its bank.
async function picture(url, w, h, from) {
  const file = await fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${url} ${r.status}`)))), jobsOf = [];
  for (let k = 0, y = 0; k < 7; y += h >> k, k++) if (k >= from) jobsOf.push(createImageBitmap(file, 0, y, w >> k, h >> k, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  const levels = await Promise.all(jobsOf), t = new THREE.Texture(levels[0]);
  t.mipmaps = levels; t.generateMipmaps = false; t.flipY = false; t.premultiplyAlpha = false;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true;
  t.userData.keepImage = true;             // (phonetex.js: its copies are its own)
  return t;
}
export function loadPlantPictures(DATA, half) {
  if (!FIN_PLANTS || typeof createImageBitmap !== 'function') return Promise.resolve(null);
  const ground = new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = `${DATA}ahvenisto-grass.jpg`; }).then((img) => {
    const cv = document.createElement('canvas'), g = cv.getContext('2d', { willReadFrequently: true }); cv.width = img.width; cv.height = img.height;
    g.drawImage(img, 0, 0);
    return { w: img.width, h: img.height, px: g.getImageData(0, 0, img.width, img.height).data };
  });
  return Promise.all([picture(`${DATA}ferns.webp`, 512, 512, 0), picture(`${DATA}plants.webp`, 1024, 768, half ? 1 : 0), ground])
    .then(([fern, sheet, under]) => ({ fern, sheet, under })).catch((err) => { console.warn('plant pictures', err); return null; });
}
const G_X0 = -500, G_Z0 = -110, G_RES = 2, BRIGHT = 0.2;       // (the ground picture's frame; a plant's mean brightness in plants.webp)

// where the ground lies by the rails: 1 between the track and a rail (4.5 m), 2 the first 4 m behind it, 3 under it;
// toLap(x, z): metres from the lap's middle
function behindRails(runs, toLap) {
  const C = 1, at = new Map(), key = (x, z) => Math.floor(x / C) * 8192 + Math.floor(z / C);
  for (const run of runs) {
    const q = run.pts;
    for (let k = 0; k + 1 < q.length; k++) {
      const [ax, az] = q[k], [bx, bz] = q[k + 1], l = Math.hypot(bx - ax, bz - az) || 1;
      let nx = -(bz - az) / l, nz = (bx - ax) / l;
      if (toLap(ax + nx * 7, az + nz * 7) < toLap(ax - nx * 7, az - nz * 7)) { nx = -nx; nz = -nz; }      // (away from the track)
      for (let u = 0; u < l; u += 0.5) for (let o = -4.5; o <= 4; o += 0.5) {
        const x = ax + (bx - ax) * u / l + nx * o, z = az + (bz - az) * u / l + nz * o, i = key(x, z);
        if (o > 0.4) at.set(i, 2); else if (!at.has(i)) at.set(i, o < -0.4 ? 1 : 3);
      }
    }
  }
  return (x, z) => at.get(key(x, z)) || 0;
}

// a plant: upright sheets crossed, a metre wide and high, each with its cell's picture
function sheets(cells) {
  const pos = [], uv = [], nor = [], col = [], idx = [], n = cells.length;
  for (let k = 0; k < n; k++) {
    const a = k * Math.PI / n, c = Math.cos(a) * 0.5, s = Math.sin(a) * 0.5, [u0, v0, u1, v1] = cellUv(cells[k]), o = pos.length / 3;
    pos.push(-c, 0, -s, c, 0, s, c, 1, s, -c, 1, -s); uv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    for (let i = 0; i < 4; i++) { nor.push(0, 1, 0); col.push(1, 1, 1); }
    idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx);
  g.attributes.color.userData = { pastel: true };
  return g;
}
// name: its sheets' cells, metres wide and high, seen within (m), how much of the ground's hue it takes, metres of a piece
const KINDS = [
  { name: 'sward', cells: [4, 5], w: 1.4, h: 0.6, within: 85, hue: 0.55 },
  { name: 'hair-grass', cells: [6, 6], w: 1.25, h: 0.92, within: 100, hue: 0.4 },
  { name: 'willowherb', cells: [7, 7], w: 0.8, h: 1.15, within: 120, hue: 0.12 },
  { name: 'tansy', cells: [8, 8], w: 0.95, h: 0.85, within: 100, hue: 0.12 },
  { name: 'umbels', cells: [9, 9], w: 0.9, h: 1.15, within: 100, hue: 0.12 },
  { name: 'heather', cells: [2, 2], w: 0.8, h: 0.36, within: 70, hue: 0.15 },
  { name: 'reeds', cells: [10, 10], w: 1.3, h: 1.85, within: 130, hue: 0.12 },
  { name: 'willows', cells: [3, 3, 3], w: 1.7, h: 1.45, within: 170, hue: 0.12, sq: 160 },
  { name: 'birch saplings', cells: [11, 11, 11], w: 1.7, h: 2.5, within: 190, hue: 0.08, sq: 160 },
  // (in the joints of slabs and at the foot of walls: small, their own green, src/world/hml/weeds.js)
  { name: 'weeds', cells: [4, 5], w: 0.62, h: 0.4, within: 60, hue: 0, own: [0.2, 0.225, 0.085] },
];
const SWARD = 0, HAIR = 1, HERB = 2, TANSY = 3, UMBEL = 4, HEATH = 5, REED = 6, WILLOW = 7, BIRCH = 8, WEED = 9;
// a stretch's mix: how thick its drifts lie (added to where a drift begins), its plants by share, its tint (r, g, b)
const MIXES = [
  { full: 0.10, share: [[HAIR, 0.9], [SWARD, 1]], tint: [1.12, 0.98, 0.72] },                                    // tawny hair-grass, close and tall
  { full: 0.02, share: [[SWARD, 0.8], [TANSY, 0.93], [UMBEL, 1]], tint: [0.88, 1.06, 0.74] },                    // green, with yellow heads
  { full: -0.07, share: [[SWARD, 0.94], [HAIR, 1]], tint: [1.0, 1.02, 0.86] },                                    // short and thin
  { full: 0.04, share: [[HERB, 0.4], [SWARD, 0.76], [HAIR, 0.94], [UMBEL, 1]], tint: [0.98, 1.0, 0.8] },          // willowherb stands
  { full: 0.05, share: [[UMBEL, 0.24], [HAIR, 0.62], [SWARD, 1]], tint: [1.14, 0.92, 0.72] },                     // rust and seed heads
  { full: 0.0, share: [[TANSY, 0.12], [HAIR, 0.42], [HERB, 0.48], [SWARD, 1]], tint: [1.04, 1.06, 0.7] },         // a bit of all
];
const SQ = 40;
const camAt = new THREE.Vector3();
function thinning(im, n, within) {
  im.onBeforeRender = (r, scene, cam) => {
    const s = im.boundingSphere, d = Math.max(0, camAt.setFromMatrixPosition(cam.matrixWorld).distanceTo(s.center) - s.radius * 0.6);
    im.count = Math.max(1, Math.ceil(n * (1 - 0.92 * smooth(within * 0.35, within, d))));
  };
}

// data: the area's grid (trackwoods.js: NC cells of C m from x0, z0, `wood` a byte a cell); dist: metres from each cell to
// the lap's middle; world: heightAt, surfaceAt, roofAt; mat: the bilberry's material
export function* finPlants(group, world, { data, dist, heightAt, phone, mat }) {
  const { NC, C, x0, z0, wood } = data, under = data.pictures.under, STEP = phone ? 1.8 : 1.0, REACH = phone ? 45 : 72, lists = KINDS.map(() => []);
  const grass = (x, z) => world.surfaceAt(x, z) === 0;
  const rails = behindRails(RAILS.runs.filter((r) => r.kind !== 'wall'), (x, z) => { const a = Math.floor((x - x0) / C), b = Math.floor((z - z0) / C); return a < 0 || b < 0 || a >= NC || b >= NC ? 1e9 : dist[b * NC + a]; });
  yield;
  const X1 = x0 + NC * C, Z1 = z0 + NC * C;
  for (let z = z0; z < Z1; z += STEP) {
    const row = Math.floor((z - z0) / C) * NC;
    for (let x = x0; x < X1; x += STEP) {
      if (dist[row + Math.floor((x - x0) / C)] > REACH) continue;
      const px = x + (hash(x, z) - 0.5) * STEP * 1.6, pz = z + (hash(z, x) - 0.5) * STEP * 1.6;
      const cx = Math.floor((px - x0) / C), cz = Math.floor((pz - z0) / C);
      if (cx < 0 || cz < 0 || cx >= NC || cz >= NC) continue;
      const ci = cz * NC + cx, d = dist[ci];
      // (none within some 3 m of the tarmac, but right behind a rail that stands nearer)
      if (d < 6.5 || d > REACH) continue;
      const by = rails(px, pz);
      if (d < 8.5 && by !== 2) continue;
      const roll = hash(px * 1.37, pz * 0.71), h = hash(px * 0.43, pz * 2.1), broad = fbm(px / 38 + 4.4, pz / 38 - 2.7), near = fbm(px / 8 - 1.9, pz / 8 + 6.3);
      // (the stretch: read a few metres off its place, so one mix's edge is ragged in the next)
      const jx = px + (h - 0.5) * 16, jz = pz + (roll - 0.5) * 16, MX = MIXES[Math.min(5, Math.floor(smooth(0.2, 0.8, vnoise(jx / 58 + 31.7, jz / 58 - 12.3)) * 6))];
      let k = -1, wild = 1, full = 1;
      if (wood[ci] && by !== 2) {
        if (broad > 0.52 && near > 0.46 && roll < 0.42) k = HEATH;
        else if (broad < 0.36 && near > 0.52 && roll < 0.16) k = HAIR;
        else if (d > 11 && near > 0.6 && roll < 0.03) k = BIRCH;
      } else {
        // (a bank nobody mows is thick with it, a flat has small drifts; short by the track, whole 6 m further)
        const sx = heightAt(px + 1.5, pz) - heightAt(px - 1.5, pz), sz = heightAt(px, pz + 1.5) - heightAt(px, pz - 1.5);
        wild = by === 2 ? 1 : (0.4 + 0.6 * smooth(0.05, 0.2, Math.hypot(sx, sz) / 3)) * (0.3 + 0.7 * smooth(8.5, 14, d)) * (by === 1 ? 0.45 : 1);
        // (drifts wide on a wild bank and small on a flat, each lower towards its edge)
        full = smooth(0, 0.1, near - 0.66 + 0.25 * wild + MX.full + (by === 2 ? 0.16 : 0));
        // a wet hollow: the ground 0.35 m under what lies 7 m round it
        const wet = d > 13 && heightAt(px + 7, pz) + heightAt(px - 7, pz) + heightAt(px, pz + 7) + heightAt(px, pz - 7) - 4 * heightAt(px, pz) > 1.6;
        if (wet && near > 0.42 && roll < 0.7) k = REED;
        else if (d > 14 && broad < 0.42 && roll < 0.014) k = roll < 0.006 ? WILLOW : BIRCH;
        else if (full > 0.02 && roll < 0.55 + 0.45 * full) {
          for (const [kind, to] of MX.share) if (h <= to) { k = kind; break; }
          if (by === 2 && k === SWARD && near > 0.4) k = HAIR;
          if (by === 1 || d < 10) k = SWARD;                 // (nothing tall in the driver's way of seeing the bend)
        }
      }
      if (k < 0 || by === 3 || !grass(px, pz) || !grass(px + 0.7, pz) || !grass(px - 0.7, pz) || !grass(px, pz + 0.7) || !grass(px, pz - 0.7)) continue;
      if (world.roofAt(px, pz) > heightAt(px, pz) + 0.5 || trodden(px, pz)) continue;
      lists[k].push(px, pz, hash(pz * 3.3, px * 1.7) * (0.35 + 0.65 * full) - 0.45 * (1 - full) + (by === 2 ? 0.25 : by === 1 ? -0.3 : 0), hash(pz * 1.9, px * 0.6), MIXES.indexOf(MX));
    }
    if (jobs.late()) yield;
  }
  for (const [x, z, h] of weedSpots(phone)) lists[WEED].push(x, z, h, hash(z * 1.9, x * 0.6), 5);
  yield;
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), qy = new THREE.Quaternion(), p = new THREE.Vector3(), sc = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), nv = new THREE.Vector3(), col = new THREE.Color();
  let total = 0;
  for (let k = 0; k < KINDS.length; k++) {
    const K = KINDS[k], list = lists[k], geo = sheets(K.cells), cells = new Map(), side = K.sq || SQ;
    for (let i = 0; i < list.length; i += 5) {
      const key = Math.floor(list[i] / side) * 4096 + Math.floor(list[i + 1] / side);
      let c = cells.get(key); if (!c) cells.set(key, (c = [])); c.push(i);
    }
    for (const at of cells.values()) {
      // (in the order of a chance of their own, so a piece further off is its first ones)
      at.sort((a, b) => list[a + 3] - list[b + 3]);
      const n = at.length, im = new THREE.InstancedMesh(geo, mat, n);
      for (let j = 0; j < n; j++) {
        const x = list[at[j]], z = list[at[j] + 1], h = list[at[j] + 2], g = list[at[j] + 3], s = 0.72 + 0.55 * h;
        const y = heightAt(x, z);
        // (leaning half way out from the bank it grows on, as grass on a slope does)
        nv.set(-(heightAt(x + 0.6, z) - heightAt(x - 0.6, z)) / 1.2, 2, -(heightAt(x, z + 0.6) - heightAt(x, z - 0.6)) / 1.2).normalize();
        q.setFromUnitVectors(up, nv).multiply(qy.setFromAxisAngle(up, (h * 7.3 + g * 3.1) % 6.283));
        p.set(x, y - 0.05, z);
        const T = MIXES[list[at[j] + 4]].tint;
        im.setMatrixAt(j, m.compose(p, q, sc.set(K.w * s, K.h * s * (0.85 + 0.3 * g), K.w * s)));
        // (a grass the colour of the ground it grows on, half its hue and all its brightness; the others its brightness alone)
        const o = (Math.min(under.h - 1, Math.max(0, Math.floor((z - G_Z0) / G_RES))) * under.w + Math.min(under.w - 1, Math.max(0, Math.floor((x - G_X0) / G_RES)))) * 4;
        col.setRGB(under.px[o] / 255, under.px[o + 1] / 255, under.px[o + 2] / 255, THREE.SRGBColorSpace);
        const l = 0.2126 * col.r + 0.7152 * col.g + 0.0722 * col.b, hue = K.hue, t = Math.min(1, hue * 2.2), b = (1.5 + 0.6 * hash(x, z)) / BRIGHT * Math.min(1, Math.max(0.07, l) / l);
        if (K.own) { const f = (0.7 + 0.7 * hash(x * 1.3, z)) / BRIGHT * 0.5, dry = hash(z, x * 2.1) ** 2; im.setColorAt(j, col.setRGB(K.own[0] * f * (1 + 0.6 * dry), K.own[1] * f, K.own[2] * f)); continue; }
        im.setColorAt(j, col.setRGB((l + (col.r - l) * hue) * b * (1 + (T[0] - 1) * t), (l + (col.g - l) * hue) * b * (1 + (T[1] - 1) * t), (l + (col.b - l) * hue) * b * (1 + (T[2] - 1) * t)));
      }
      im.instanceColor.userData = { pastel: true };
      im.name = `ahvenisto ${K.name}`; im.matrixAutoUpdate = false; im.castShadow = false; im.receiveShadow = true;
      im.computeBoundingSphere(); im.userData.within = K.within * (phone ? 0.65 : 1);
      if (n > 6) thinning(im, n, im.userData.within);
      haze.inAside(im, false);
      total += n;
      yield; group.add(im);
    }
  }
  return total;
}
