// Walls from the map data (stone walls, retaining and noise walls). Unlike fences, which the game
// neither shows nor makes solid, these are in the obstacle field, so they are drawn.
import * as THREE from 'three';
import { askTiles, tiled, tilesReady, TILES } from './tiles.js';
import { RPL_PREVIEW, TLN_PREVIEW } from '../city.js';

const H = 1.7, T = 0.3;
const mat = new THREE.MeshLambertMaterial({ color: 0x8a8490, side: THREE.DoubleSide });

// Tallinn's and Rapla's in limestone (behind ?fin=1): courses of rough stone under a pale cap of single stones that stands a hand
// proud, dirt at the foot. The picture is fetched with the page's data (stoneWallsReady).
const STONE = TLN_PREVIEW || RPL_PREVIEW;
if (STONE) askTiles(['rubble']);
export async function stoneWallsReady() { for (let i = 0; STONE && i < 200 && !tilesReady(['rubble']); i++) await new Promise((ok) => setTimeout(ok, 40)); }
let stoneMat = null;
function stoneWall(world, s, e, S) {
  stoneMat ||= Object.assign(tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), 'rubble'), { userData: { shared: true, pastel: true } });
  const m = TILES.rubble.m, pos = [], uv = [], col = [], idx = [], cl = (v, lo) => Math.min(Math.max(v, lo + 0.01), lo + S - 0.01);
  const FOOT = [0.36, 0.335, 0.3], BODY = [0.52, 0.485, 0.43], CAP = [0.66, 0.63, 0.58];
  const quad = (a, b, c, d, u0, u1, v0, v1, c0, c1) => {        // a b along the foot, d c over them
    const o = pos.length / 3;
    pos.push(...a, ...b, ...c, ...d); uv.push(u0 / m, v0 / m, u1 / m, v0 / m, u1 / m, v1 / m, u0 / m, v1 / m); col.push(...c0, ...c0, ...c1, ...c1); idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  for (let i = 0; i < e.length; i += 4) {
    const L = Math.hypot(e[i + 2] - e[i], e[i + 3] - e[i + 1]) || 1, n = Math.max(1, Math.round(L / 4)), tx = (e[i + 2] - e[i]) / L, tz = (e[i + 3] - e[i + 1]) / L, nx = -tz * T, nz = tx * T;
    const Y = Array.from({ length: n + 1 }, (_, k) => world.heightAt(cl(e[i] + tx * L * k / n, s.x0), cl(e[i + 1] + tz * L * k / n, s.z0)));
    const P = (k, w, y) => [e[i] + tx * L * k / n + nx * w, Y[k] + y, e[i + 1] + tz * L * k / n + nz * w];
    for (let k = 0; k < n; k++) {
      const a = L * k / n, b = L * (k + 1) / n, t = H - 0.1;
      for (const w of [1, -1]) {
        const [p, q, ua, ub] = w > 0 ? [k, k + 1, a, b] : [k + 1, k, b, a];
        quad(P(p, w, -0.4), P(q, w, -0.4), P(q, w, 0.45), P(p, w, 0.45), ua, ub, -0.4, 0.45, FOOT, BODY);
        quad(P(p, w, 0.45), P(q, w, 0.45), P(q, w, t), P(p, w, t), ua, ub, 0.45, t, BODY, BODY);
        quad(P(p, w * 1.2, t - 0.02), P(q, w * 1.2, t - 0.02), P(q, w * 1.2, H), P(p, w * 1.2, H), ua, ub, 1.0, 1.12, CAP, CAP);
      }
      quad(P(k, 1.2, H), P(k + 1, 1.2, H), P(k + 1, -1.2, H), P(k, -1.2, H), a, b, 1.95, 2.15, CAP, CAP);
    }
    for (const [k, w] of [[0, -1], [n, 1]]) quad(P(k, w, -0.4), P(k, -w, -0.4), P(k, -w, H), P(k, w, H), 0, 2 * T, -0.4, H, FOOT, BODY);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(uv), 2));
  g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(col), 3)); g.setIndex(idx); g.computeVertexNormals();
  const mesh = new THREE.Mesh(g, stoneMat);
  mesh.castShadow = mesh.receiveShadow = true; mesh.matrixAutoUpdate = false; mesh.name = 'stone walls';
  return mesh;
}

// (hide: walls another place draws itself, `(a) => true` for a wall's first point; plain: map squares whose walls keep the plain look;
// list: what is drawn, where that is not the list a car meets)
export function createWalls(world, hide = null, plain = null, list = world.vectors.walls || []) {
  const S = world.meta.sector.size, G0 = world.meta.sector.grid0;
  const bySector = new Map();
  for (const w of list) {
    if (hide?.(w[0])) continue;
    for (let i = 0; i < w.length - 1; i++) {
      const a = w[i], b = w[i + 1];
      const k = `${Math.floor(((a[0] + b[0]) / 2 - G0) / S)}_${Math.floor(((a[1] + b[1]) / 2 - G0) / S)}`;
      let e = bySector.get(k);
      if (!e) bySector.set(k, (e = []));
      e.push(a[0], a[1], b[0], b[1]);
    }
  }
  // build(sector) -> mesh or null
  return (s) => {
    const e = bySector.get(`${s.sx}_${s.sz}`);
    if (!e) return null;
    if (STONE && !plain?.(s)) return stoneWall(world, s, e, S);
    const pos = [];
    const quad = (p, q, r, t) => pos.push(...p, ...q, ...r, ...r, ...q, ...t);
    const cl = (v, lo) => Math.min(Math.max(v, lo + 0.01), lo + S - 0.01);
    for (let i = 0; i < e.length; i += 4) {
      const x1 = e[i], z1 = e[i + 1], x2 = e[i + 2], z2 = e[i + 3];
      const l = Math.hypot(x2 - x1, z2 - z1) || 1, nx = (-(z2 - z1) / l) * T, nz = ((x2 - x1) / l) * T;
      const y1 = world.heightAt(cl(x1, s.x0), cl(z1, s.z0)), y2 = world.heightAt(cl(x2, s.x0), cl(z2, s.z0));
      const c = (x, z, y, k, up) => [x + nx * k, y + (up ? H : -0.4), z + nz * k];
      quad(c(x1, z1, y1, 1, 0), c(x2, z2, y2, 1, 0), c(x1, z1, y1, 1, 1), c(x2, z2, y2, 1, 1));
      quad(c(x1, z1, y1, -1, 0), c(x2, z2, y2, -1, 0), c(x1, z1, y1, -1, 1), c(x2, z2, y2, -1, 1));
      quad(c(x1, z1, y1, -1, 1), c(x2, z2, y2, -1, 1), c(x1, z1, y1, 1, 1), c(x2, z2, y2, 1, 1));
      quad(c(x1, z1, y1, -1, 0), c(x1, z1, y1, 1, 0), c(x1, z1, y1, -1, 1), c(x1, z1, y1, 1, 1));
      quad(c(x2, z2, y2, -1, 0), c(x2, z2, y2, 1, 0), c(x2, z2, y2, -1, 1), c(x2, z2, y2, 1, 1));
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    return mesh;
  };
}
