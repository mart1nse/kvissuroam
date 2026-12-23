// How the lap's kerbs, islands and red lanes look under the Toomemägi remaster (22 Dec 2026, Martin: "cover the visual side of
// the hand built stuff also in toomemägi lap ... if the shape stays the same then just remake them in blender to look good"):
// the same points at the same heights as before, only as granite stones of a metre with their joints, laid setts, pavers and
// tarmac instead of one flat colour. The pictures are the ones made in Blender for all the cities (src/world/tiles.js), asked for with
// the page. A plain page, and a page whose pictures did not come, keeps the flat colours.
import * as THREE from 'three';
import { TOOME_PREVIEW } from '../city.js';
import { slim } from '../world/slim.js';
import { askTiles, tilesReady, tilesThere, tiled, TILES } from '../world/tiles.js';

const KINDS = ['kerb', 'setts', 'pavers', 'tarmac'];
if (TOOME_PREVIEW) askTiles(KINDS);
export const kerbsReady = () => TOOME_PREVIEW && tilesReady(KINDS);
export const kerbPictures = () => TOOME_PREVIEW && tilesThere(KINDS);

// a flat thing's material with the stones' picture on it, its colour kept: UVs in metres / TILES[kind].m
export const laid = (material, kind) => (kerbsReady() ? tiled(material, kind) : material);
export const metres = (kind) => TILES[kind].m;
// UVs by the place on the map, for a shape that has none (kind: a picture of tiles.js, or how many metres one covers)
export function mapUV(g, kind) {
  const p = g.attributes.position, uv = new Float32Array(p.count * 2), k = 1 / (TILES[kind]?.m ?? kind);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) * k; uv[i * 2 + 1] = p.getZ(i) * k; }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return g;
}

// A kerb as one skin: rows of points across it (from the road up over its edge to the stone's back), each joined to the row
// before unless it begins anew. The rows share their corners, so it is a quarter of what the loose triangles weighed.
//   const s = kerbSkin(colours); s.row(points, along, fresh); ... s.geometry()
// colours: one for each point of a row; along: metres along the kerb; the picture holds four rows of stones, `course` picks one
const kerbMat = new Map();
export function kerbSkin(colours, course = 0) {
  const n = colours.length, pos = [], uv = [], idx = [];
  let rows = 0;
  const v0 = (course & 3) / 4;
  return {
    row(points, along, fresh) {
      for (let q = 0; q < n; q++) { const p = points[q]; pos.push(p[0], p[1], p[2]); uv.push(along / TILES.kerb.m, v0 + 0.012 + 0.226 * q / (n - 1)); }
      if (rows && !fresh) { const b = rows * n, a = b - n; for (let q = 0; q < n - 1; q++) idx.push(a + q, b + q, a + q + 1, a + q + 1, b + q, b + q + 1); }
      rows++;
    },
    get rows() { return rows; },
    geometry() {
      const g = new THREE.BufferGeometry(), col = new Float32Array(rows * n * 3);
      for (let i = 0; i < rows * n; i++) { const c = colours[i % n]; col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b; }
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
      g.setAttribute('color', new THREE.BufferAttribute(col, 3));
      g.setIndex(idx);
      g.computeVertexNormals();
      return slim(g);
    },
  };
}
// the kerbs' one material (off: how far before the ground it is drawn)
export function kerbStone(off) {
  if (!kerbMat.has(off)) {
    const m = laid(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: off, polygonOffsetUnits: off }), 'kerb');
    m.userData.shared = true;
    kerbMat.set(off, m);
  }
  return kerbMat.get(off);
}
