// A square's houses in pieces, for the cities whose houses are recipes: Tartu's, Tallinn's, Pärnu's and Rapla's
// (tartu/houses.js) and Hämeenlinna's (hml/houses.js).
// A square's houses are one mesh, 20 to 70 thousand triangles over 640 m, and every drawing that saw a corner of it drew
// all of them: the sun's shadow box, 140 m wide, up to 123 thousand, one look of the car's mirror up to 300 (Pärnu, 22 Dec
// 2026). So the list of triangles is written by cells of 160 m, four cells that lie together after one another, and a square
// near the car is drawn as those cells, each with its own bounds, on the same buffers (`nearer`, below); one further off
// stays the one piece it was. A quarter with few houses stays whole. A square's posts, lamps and signs go the same way (props.js).
import * as THREE from 'three';
import { warm } from '../warm.js';
import { WHOLE_FX } from './rpl/grassfx.js';

export const SC = 80, MID = 320;                 // a corner's figures: 1.25 cm from the square's middle
const CUT = !/[?&]housecells=0/.test(typeof location === 'undefined' ? '' : location.search);      // (?housecells=0: whole, to compare)
const CELLS = 4, CELL = (MID * 2 * SC) / CELLS, FEW = 3000;      // cells a side, a cell in a corner's figures, triangles under which a quarter is not cut
const Z_OF = [0, 1, 4, 5];                       // (a cell's place in the order: 2 x 2 of 2 x 2)

export const cellPlaces = () => new Uint32Array(CELLS * CELLS + 1);
// G: { idx, pos (4 a corner), k: how many indices }; out: the list sorted, of: a byte a triangle, at0: cellPlaces()
export function sortCells(G, out, of, at0) {
  const { idx, pos, k: n } = G, half = MID * SC, last = CELLS - 1;
  for (let t = 0, i = 0; i < n; t++, i += 3) {
    const v = idx[i] * 4, cx = Math.min(last, Math.max(0, Math.floor((pos[v] + half) / CELL))), cz = Math.min(last, Math.max(0, Math.floor((pos[v + 2] + half) / CELL)));
    at0[(of[t] = Z_OF[cx] + 2 * Z_OF[cz]) + 1]++;
  }
  for (let c = 1; c < at0.length; c++) at0[c] += at0[c - 1];
  const to = at0.slice();
  for (let t = 0, i = 0; i < n; t++, i += 3) {
    const o = to[of[t]]++ * 3;
    out[o] = idx[i]; out[o + 1] = idx[i + 1]; out[o + 2] = idx[i + 2];
  }
}
// [first index, how many, its box] for each piece (few: triangles under which a quarter is not cut)
export function cellBounds(G, idx, at0, few = FEW) {
  const out = [], pos = G.pos;
  for (let q = 0; q < at0.length - 1; q += 4) {
    const whole = at0[q + 4] - at0[q] < few;
    for (let c = q; c < q + 4; c += whole ? 4 : 1) {
      const i0 = at0[c] * 3, i1 = at0[c + (whole ? 4 : 1)] * 3;
      if (i1 === i0) continue;
      let x0 = 32767, y0 = 32767, z0 = 32767, x1 = -32768, y1 = -32768, z1 = -32768;
      for (let i = i0; i < i1; i++) {
        const v = idx[i] * 4, x = pos[v], y = pos[v + 1], z = pos[v + 2];
        if (x < x0) x0 = x; if (x > x1) x1 = x;
        if (y < y0) y0 = y; if (y > y1) y1 = y;
        if (z < z0) z0 = z; if (z > z1) z1 = z;
      }
      out.push([i0, i1 - i0, new THREE.Box3(new THREE.Vector3(x0, y0, z0), new THREE.Vector3(x1, y1, z1))]);
    }
  }
  return out;
}

// the squares near the car as their cells, the others whole (asked every frame; made once a square, on its buffers):
// kept(o, mesh, sector) for each square's houses (o: what they are added to the scene as and taken out of it, `mesh` or
// what carries it), nearer(x, z) with the car's place
// HOUSES: the squares whose houses stand now, for who draws their shade (src/rays/canopy.js); posts and lamps, which go through the same
// cells, are not told there
export const HOUSES = new Set();
export function createHouseCells({ houses = false } = {}) {
  const squares = [], IN = 170, OUT = 260;       // (m from a square's edge: cells from here, whole again from there)
  function cut(sq) {
    const m = sq.mesh, g = m.geometry;
    sq.cells = [];
    for (const [start, count, box] of g.userData.cells) {
      const q = new THREE.BufferGeometry();
      for (const k in g.attributes) q.setAttribute(k, g.attributes[k]);
      q.setIndex(g.index);
      q.setDrawRange(start, count);
      q.boundingBox = q.userData.box = box; q.boundingSphere = box.getBoundingSphere(new THREE.Sphere());
      const c = new THREE.Mesh(q, m.material);
      c.matrixAutoUpdate = false; c.matrix.copy(m.matrix); c.matrixWorld.copy(m.matrixWorld); c.matrixWorldNeedsUpdate = true;
      c.castShadow = m.castShadow; c.receiveShadow = m.receiveShadow;
      c.name = m.name;
      c.userData.seen = m.userData.seen;        // (its buffers and its program are on the card: a look aside may show it, src/still.js)
      sq.cells.push(c);
      warm.outside(() => m.parent.add(c));      // (in the picture in the same frame: nothing of it is new to the card)
    }
  }
  function show(sq, near) {
    sq.near = near;
    if (near && !sq.cells) cut(sq);
    sq.mesh.visible = !near;
    for (const c of sq.cells) c.visible = near;
  }
  function nearer(x, z) {
    for (let i = 0; i < squares.length; i++) {
      const sq = squares[i], dx = Math.max(sq.x0 - x, 0, x - sq.x0 - MID * 2), dz = Math.max(sq.z0 - z, 0, z - sq.z0 - MID * 2);
      const near = !WHOLE_FX.value && Math.max(dx, dz) < (sq.near ? OUT : IN);
      if (near !== sq.near && sq.mesh.layers.mask !== 0) show(sq, near);        // (no layers: the warmer still holds it, src/warm.js)
    }
  }
  function kept(o, mesh, sector) {
    const sq = { mesh, x0: sector.x0, z0: sector.z0, near: false, cells: null };
    o.addEventListener('added', () => { squares.push(sq); if (houses) HOUSES.add(sq); });
    o.addEventListener('removed', () => {
      squares.splice(squares.indexOf(sq), 1); HOUSES.delete(sq);
      if (sq.cells) for (const c of sq.cells) { c.removeFromParent(); c.geometry.dispose(); }
      sq.cells = null;
    });
    return o;
  }
  return { kept, nearer: CUT ? nearer : () => {} };
}
