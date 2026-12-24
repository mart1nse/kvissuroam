// Flat ground meshes from polygons: shapes are [outer, ...holes] rings of [x, z] map points. The triangles are
// split down to `maxEdge` metres so they follow the terrain, draped `lift` metres above it, wound to face
// up, with world-space UVs of `tile` metres. A corner is kept once however many triangles meet there (an index): a quarter of
// what the loose triangles weighed, and it is these that a Toomemägi lap has most of on the ground.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { upNormals } from './slim.js';

// drapeSteps: the same as a job's steps (`yield*` it inside a queued build): it stops when the step has grown long
// (jobs.late), in the middle of a big triangle too (Lai's island is two of them, 40 ms each on an old laptop, 24 Dec
// 2026: they are cut from a stack of their own, in the order the calls had).
export function drapeGeometry(world, shapes, lift, tile = 1, maxEdge = 1.5) { return jobs.run(drapeSteps(world, shapes, lift, tile, maxEdge)); }
export function* drapeSteps(world, shapes, lift, tile = 1, maxEdge = 1.5) {
  const pos = [], uv = [], idx = [];
  // (a corner belongs to six triangles or so: its ground height is looked up once. Near the track's kerbs a
  // height costs a search along the track, and Lai's island and the Emajõe bank took 0.1 s each to lay)
  const seen = new Map();
  const v = (p) => {
    let row = seen.get(p[0]);
    if (!row) seen.set(p[0], (row = new Map()));
    let i = row.get(p[1]);
    if (i === undefined) {
      row.set(p[1], (i = pos.length / 3));
      pos.push(p[0], world.heightAt(p[0], p[1]) + lift, p[1]); uv.push(p[0] / tile, p[1] / tile);
    }
    idx.push(i);
  };
  const left = [], mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  // the last triangle of the stack laid, or cut in two along its longest side (the half to come first on top)
  const tri = () => {
    const c = left.pop(), b = left.pop(), a = left.pop();
    const ab = Math.hypot(a[0] - b[0], a[1] - b[1]), bc = Math.hypot(b[0] - c[0], b[1] - c[1]), ca = Math.hypot(c[0] - a[0], c[1] - a[1]);
    const m = Math.max(ab, bc, ca);
    if (m <= maxEdge) {
      // wound to face up: a double-sided material lights the back of a face as if it looked down
      if ((b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]) >= 0) { v(a); v(b); v(c); } else { v(a); v(c); v(b); }
      return;
    }
    if (m === ab) { const d = mid(a, b); left.push(d, b, c, a, d, c); }
    else if (m === bc) { const d = mid(b, c); left.push(a, d, c, a, b, d); }
    else { const d = mid(c, a); left.push(d, b, c, a, b, d); }
  };
  const some = () => { for (let k = 0; k < 48 && left.length > 0; k++) tri(); return left.length > 0; };
  const open = (r) => (r.length > 3 && r[0][0] === r[r.length - 1][0] && r[0][1] === r[r.length - 1][1] ? r.slice(0, -1) : r);
  for (const s of shapes) {
    const rings = s.map(open).filter((r) => r.length >= 3);
    if (!rings.length) continue;
    const V2 = (r) => r.map(([x, z]) => new THREE.Vector2(x, z));
    const outer = V2(rings[0]), holes = rings.slice(1).map(V2);
    const all = [rings[0], ...rings.slice(1)].flat();
    for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(outer, holes)) { left.push(all[a], all[b], all[c]); while (some()) if (jobs.late()) yield; if (jobs.late()) yield; }
  }
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('normal', upNormals(pos.length / 3));            // lit from above whichever way it winds
  g.setIndex(new THREE.BufferAttribute(new (pos.length / 3 > 65535 ? Uint32Array : Uint16Array)(idx), 1));
  return g;
}
