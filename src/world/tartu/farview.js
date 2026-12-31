// The rough look into a hall from afar (Martin, 30 Dec 2026: "the open doors are one colour and show the insides only when coming near. Perhaps it would be more inviting from
// far to have the rough inside look painted into the far view blank colour?"): the lit sheet that stands in each open door and behind each pane until the hall itself is
// drawn (`far` of a hall's bake) wears a small picture of that very inside, seen from the street (tools/tartu/farviews.mjs: 1 to 20 KB a hall, 512 by 256 dots at most). No
// drawing and no shape more; until the picture is in, or without it, the sheet has its one colour. ?farviews=0 without.
import * as THREE from 'three';
import { DATA } from '../../city.js';
import { jobs } from '../../jobs.js';
import { packedPhoto } from '../packfront.js';

export const FAR_VIEWS = new URLSearchParams(location.search).get('farviews') !== '0';

// a hall's picture on its way: { tex } once it is in (null: it did not come)
export function askFarView(file) {
  const got = { img: undefined };
  fetch(`${DATA}${file}far.webp`).then((r) => { if (!r.ok) throw new Error(`${r.status}`); return r.blob(); }).then((b) => createImageBitmap(b, { imageOrientation: 'flipY' })).then((i) => { got.img = i; }, () => { got.img = null; });
  return got;
}
// its paint, in a job
export function* farPaint(got) {
  while (got.img === undefined) yield 'wait';
  if (!got.img) return null;
  let tex = new THREE.Texture(got.img); tex.flipY = false; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; tex.needsUpdate = true;
  tex = yield* packedPhoto(tex); tex.anisotropy = 4;                // (a phone's card holds an eighth of it: 18 of them were some 10 MB through Tartu's centre, 31 Dec 2026)
  yield 'frame';
  jobs.upload(tex); yield;
  return new THREE.MeshBasicMaterial({ map: tex });
}
// where a point of a sheet lies in the picture: V what farviews.json has of the hall, u and v in its own frame
function place(V, u, y, v, nu, nv, out, k) {
  let best = null, by = 1e9;
  for (const q of V.sheets) {
    if (nu * q.n[0] + nv * q.n[1] < 0.7) continue;
    const s = u * q.n[1] - v * q.n[0], o = u * q.n[0] + v * q.n[1], off = Math.max(q.s[0] - s, s - q.s[1], 0) + Math.max(q.y[0] - y, y - q.y[1], 0) + Math.max(q.o[0] - o, o - q.o[1], 0);
    if (off < by) { by = off; best = [q, s]; }
  }
  if (!best) { out[k] = 0; out[k + 1] = 0; return; }
  const [q, s] = best, [x, t, w, h] = q.r;
  out[k] = (x + w * Math.min(1, Math.max(0, (s - q.s[0]) / (q.s[1] - q.s[0])))) / V.w;
  out[k + 1] = 1 - (t + h * (1 - Math.min(1, Math.max(0, (y - q.y[0]) / (q.y[1] - q.y[0]))))) / V.h;
}
// a baked sheet's own places in the picture (mu, mv: where its shape is set out from)
export function farPlaces(V, geo, mu, mv) {
  const P = geo.attributes.position, I = geo.index.array, uv = new Float32Array(P.count * 2);
  for (let i = 0; i < I.length; i += 3) {
    const a = I[i], b = I[i + 1], c = I[i + 2], y0 = P.getY(a), bx = P.getX(b) - P.getX(a), by = P.getY(b) - y0, bz = P.getZ(b) - P.getZ(a), cx = P.getX(c) - P.getX(a), cy = P.getY(c) - y0, cz = P.getZ(c) - P.getZ(a);
    const nu = by * cz - bz * cy, nv = bx * cy - by * cx, l = Math.sqrt(nu * nu + nv * nv) || 1;
    for (const j of [a, b, c]) place(V, P.getX(j) + mu, P.getY(j), P.getZ(j) + mv, nu / l, nv / l, uv, j * 2);
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}
// the sheets behind open doorways that no baked sheet covers (a hall whose outside is another file's has only these), as one shape in the plan's frame
export function ownSheets(V) {
  const P = [], N = [], U = [], I = [];
  for (const q of V.sheets) if (q.own) {
    const k = P.length / 3, o = (q.o[0] + q.o[1]) / 2;
    for (const [s, y] of [[q.s[0], q.y[0]], [q.s[1], q.y[0]], [q.s[1], q.y[1]], [q.s[0], q.y[1]]]) { P.push(s * q.n[1] + o * q.n[0], y, -s * q.n[0] + o * q.n[1]); N.push(q.n[0], 0, q.n[1]); const t = []; place(V, P[P.length - 3], y, P[P.length - 1], q.n[0], q.n[1], t, 0); U.push(...t); }
    I.push(k, k + 1, k + 2, k, k + 2, k + 3);
  }
  if (!I.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(U), 2));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(I), 1));
  return g;
}
