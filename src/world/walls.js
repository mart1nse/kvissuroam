// Walls from the map data (stone walls, retaining and noise walls). Unlike fences, which the game
// neither shows nor makes solid, these are in the obstacle field, so they are drawn.
import * as THREE from 'three';
import { askTiles, tiled, tilesReady, TILES } from './tiles.js';
import { jobs } from '../jobs.js';
import { HEL_PREVIEW, RPL_PREVIEW, TLN_PREVIEW } from '../city.js';

const H = 1.7, T = 0.3;
const mat = new THREE.MeshLambertMaterial({ color: 0x8a8490, side: THREE.DoubleSide });

// Tallinn's and Rapla's in limestone (behind ?fin=1): courses of rough stone under a pale cap of single stones that stands a hand
// proud, dirt at the foot. The picture is fetched with the page's data (stoneWallsReady).
const STONE = TLN_PREVIEW || RPL_PREVIEW || HEL_PREVIEW;
if (STONE) askTiles(['rubble']);
export async function stoneWallsReady() { for (let i = 0; STONE && i < 200 && !tilesReady(['rubble']); i++) await new Promise((ok) => setTimeout(ok, 40)); }
const FOOT = [0.36, 0.335, 0.3], BODY = [0.52, 0.485, 0.43], CAP = [0.66, 0.63, 0.58];
let stoneMat = null;
// (in steps, into lists of the size it needs, each stretch by a plain function: a square of the Old Town's walls took 26 ms at once)
function* stoneWall(world, s, e, S) {
  stoneMat ||= Object.assign(tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), 'rubble'), { userData: { shared: true, pastel: true } });
  const m = TILES.rubble.m, cl = (v, lo) => Math.min(Math.max(v, lo + 0.01), lo + S - 0.01), stretches = (i) => Math.max(1, Math.round((Math.hypot(e[i + 2] - e[i], e[i + 3] - e[i + 1]) || 1) / 4));
  let quads = 0;
  for (let i = 0; i < e.length; i += 4) quads += stretches(i) * 7 + 2;
  const pos = new Float32Array(quads * 12), nor = new Float32Array(quads * 12), uv = new Float32Array(quads * 8), col = new Float32Array(quads * 12), idx = new (quads * 4 > 65535 ? Uint32Array : Uint16Array)(quads * 6);
  let o = 0;
  const put = (q, k, u, v, c) => { pos[q * 3] = k[0]; pos[q * 3 + 1] = k[1]; pos[q * 3 + 2] = k[2]; uv[q * 2] = u / m; uv[q * 2 + 1] = v / m; col[q * 3] = c[0]; col[q * 3 + 1] = c[1]; col[q * 3 + 2] = c[2]; };
  const quad = (a, b, c, d, u0, u1, v0, v1, c0, c1) => {        // a b along the foot, d c over them
    put(o, a, u0, v0, c0); put(o + 1, b, u1, v0, c0); put(o + 2, c, u1, v1, c1); put(o + 3, d, u0, v1, c1);
    const ux = c[0] - a[0], uy = c[1] - a[1], uz = c[2] - a[2], wx = d[0] - b[0], wy = d[1] - b[1], wz = d[2] - b[2], nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, l = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
    for (let k = o * 3; k < o * 3 + 12; k += 3) { nor[k] = nx / l; nor[k + 1] = ny / l; nor[k + 2] = nz / l; }
    const i = o / 4 * 6;
    idx[i] = o; idx[i + 1] = o + 1; idx[i + 2] = o + 2; idx[i + 3] = o; idx[i + 4] = o + 2; idx[i + 5] = o + 3;
    o += 4;
  };
  const one = (i) => {
    const L = Math.hypot(e[i + 2] - e[i], e[i + 3] - e[i + 1]) || 1, n = stretches(i), tx = (e[i + 2] - e[i]) / L, tz = (e[i + 3] - e[i + 1]) / L, nx = -tz * T, nz = tx * T;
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
  };
  for (let i = 0; i < e.length; i += 4) { one(i); if (jobs.late()) yield; }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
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
  // build.steps(sector) -> mesh or null, in a queued job
  return { *steps(s) {
    const e = bySector.get(`${s.sx}_${s.sz}`);
    if (!e) return null;
    if (STONE && !plain?.(s)) return yield* stoneWall(world, s, e, S);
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
  } };
}
