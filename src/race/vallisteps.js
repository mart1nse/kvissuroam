// The flight of steps and its stone wall on the right of Vallikraavi's first bend, drawn anew for the Toomemägi remaster
// (a page with TOOME_PREVIEW alone: ?city=tartu&fin=1; Martin, 22 Dec 2026, "yep go ahead" to the pass on the banks and the
// plain wall by them). Until then it was a row of plain boxes with a handrail in pieces, each at its own box's height, so
// wall, coping and rail went up in a saw's teeth. Now: a wall laid in courses of granite, each stone its own tone and
// darker at the foot; a coping along the line of the steps' edges; a pale edge on every tread; and a handrail of two
// tubes that climbs in one line and runs level along the top.
// The drawing alone: where the wall stands, how high the treads are and what the car meets come from valli.js as they
// were (`segs`: its boxes), and nothing here reaches further into the road than the car may come (the wall's solid begins
// 12 cm before its face; the coping overhangs it by 4). One merged piece, one material of a kind the page has.
import * as THREE from 'three';
import { grainy, metreUV } from '../world/grain.js';

const STONES = [0x9b8f8c, 0x8f8278, 0xa3968e, 0x8a7f86, 0x978779, 0x857a78].map((h) => new THREE.Color(h));
const JOINT = new THREE.Color(0x6f6562), TREAD = new THREE.Color(0x9d918d), EDGE = new THREE.Color(0xc2b6ae), COPING = new THREE.Color(0xaa9e95), STEEL = new THREE.Color(0x5d5963);
const COURSE = 0.27, GAP = 0.009, LEAN = 0.03;

// front: valli.js's points along the wall's face ({ x, z, i, nx, nz }, the normal away from the road); segs: what it builds
// between each two ({ h, y, depth }); flight: the lap points the steps climb between, top: how high
export function stoneSteps(front, segs, { flight: [f0, f1], top, rise }) {
  const O = front[0], n = segs.length, pos = [], col = [], c = new THREE.Color();
  let turned = false;                 // (the wall runs to the left as seen from the road: its faces are written the other way round)
  const quad = (p, q, r, s, ca, cb = ca) => {        // two triangles, seen from the side p q r s turns left on; ca along p q, cb along r s
    if (turned) { pos.push(...p, ...r, ...q, ...p, ...s, ...r); for (const k of [ca, cb, ca, ca, cb, cb]) col.push(k.r, k.g, k.b); return; }
    pos.push(...p, ...q, ...r, ...p, ...r, ...s);
    for (const k of [ca, ca, cb, ca, cb, cb]) col.push(k.r, k.g, k.b);
  };
  // the wall's face as a line: metres along it, the ground's height there (evened over a metre or two), the coping's line
  const len = [0];
  for (let k = 0; k < n; k++) len.push(len[k] + Math.hypot(front[k + 1].x - front[k].x, front[k + 1].z - front[k].z));
  const L = len[n], ux = (front[n].x - O.x) / L, uz = (front[n].z - O.z) / L, nx = O.nx, nz = O.nz;
  turned = nz * ux - nx * uz > 0;
  const foot = segs.map((_, k) => { let s = 0, m = 0; for (let j = Math.max(0, k - 2); j <= Math.min(n - 1, k + 2); j++) { s += segs[j].y; m++; } return s / m; });
  const line = [];
  for (let k = 0; k <= n; k++) {
    const j = Math.min(k, n - 1), t = Math.max(0, Math.min(1, (front[k].i - f0) / (f1 - f0)));
    line.push(foot[j] + Math.min(top, t * top + rise) + 0.02);
  }
  const at = (list, s) => {
    let k = 0;
    while (k < n - 1 && len[k + 1] < s) k++;
    const f = Math.max(0, Math.min(1, (s - len[k]) / (len[k + 1] - len[k]))), a = list[Math.min(k, list.length - 1)], b = list[Math.min(k + 1, list.length - 1)];
    return a + (b - a) * f;
  };
  // a point s metres along, d metres in from the face, at height y
  const P = (s, d, y) => [ux * s + nx * d, y, uz * s + nz * d];
  const box = (s0, s1, d0, d1, lo0, lo1, hi0, hi1, tone, over = tone) => {       // lo and hi at either end
    quad(P(s0, d0, lo0), P(s1, d0, lo1), P(s1, d0, hi1), P(s0, d0, hi0), tone);
    quad(P(s1, d1, lo1), P(s0, d1, lo0), P(s0, d1, hi0), P(s1, d1, hi1), tone);
    quad(P(s0, d1, lo0), P(s0, d0, lo0), P(s0, d0, hi0), P(s0, d1, hi0), tone);
    quad(P(s1, d0, lo1), P(s1, d1, lo1), P(s1, d1, hi1), P(s1, d0, hi1), tone);
    quad(P(s0, d0, hi0), P(s1, d0, hi1), P(s1, d1, hi1), P(s0, d1, hi0), over);
  };
  // the treads and the wall's body, as high and as deep as they were
  let from = 0;
  for (let k = 0; k < n; k++) {
    if (k < n - 1 && Math.abs(segs[k + 1].h - segs[k].h) < 1e-6 && Math.abs(segs[k + 1].depth - segs[k].depth) < 0.05 && Math.abs(segs[k + 1].y - segs[from].y) < 0.03) continue;
    const S = segs[from], hi = S.y + S.h;
    box(len[from], len[k + 1] + 0.02, LEAN, S.depth, S.y - 0.3, S.y - 0.3, hi, hi, JOINT, TREAD);
    if (from && S.h > segs[from - 1].h + 0.05) box(len[from] - 0.03, len[from] + 0.07, 0.3, S.depth, hi - 0.05, hi - 0.05, hi + 0.004, hi + 0.004, EDGE);
    from = k + 1;
  }
  // the face: stones in courses, cut off under the coping
  let seed = 7;
  const rnd = () => ((seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 4294967296);
  const low = Math.min(...foot) - 0.3, high = Math.max(...line);
  for (let y = low, row = 0; y < high; y += COURSE, row++) {
    for (let s = -rnd() * 0.5; s < L; ) {
      const w = 0.42 + 0.45 * rnd(), a = Math.max(0, s) + GAP, b = Math.min(L, s + w) - GAP, tone = STONES[Math.floor(rnd() * STONES.length)], k = 0.9 + 0.2 * rnd();
      s += w;
      if (b - a < 0.08) continue;
      const ya = Math.min(y + COURSE - GAP, at(line, a) - 0.07), yb = Math.min(y + COURSE - GAP, at(line, b) - 0.07), ga = at(foot, (a + b) / 2);
      if (Math.min(ya, yb) < y + 0.05 || y + COURSE < ga - 0.05) continue;
      // (dirt splashed up from the setts: darker at the foot)
      const dirt = (h) => k * (0.68 + 0.32 * Math.max(0, Math.min(1, (h - ga) / 0.55)));
      quad(P(a, 0, y), P(b, 0, y), P(b, 0, yb), P(a, 0, ya), c.copy(tone).multiplyScalar(dirt(y)), tone.clone().multiplyScalar(dirt(y + COURSE)));
    }
  }
  // the coping, in stones of some 1.1 m, and the handrail over it on its posts
  const m = Math.max(1, Math.round(L / 1.1));
  for (let k = 0; k < m; k++) {
    const a = (L * k) / m + 0.006, b = (L * (k + 1)) / m - 0.006, ha = at(line, a), hb = at(line, b);
    box(a, b, -0.04, 0.3, ha - 0.08, hb - 0.08, ha, hb, c.copy(COPING).multiplyScalar(0.82 + 0.1 * rnd()), COPING.clone().multiplyScalar(0.94 + 0.12 * rnd()));
  }
  const tube = (s0, s1, up, r) => {
    const h0 = at(line, s0) + up, h1 = at(line, s1) + up;
    for (let k = 0; k < 6; k++) {
      const a = (k * Math.PI) / 3, b = ((k + 1) * Math.PI) / 3;
      const da = 0.13 + r * Math.sin(a), ya = r * Math.cos(a), db = 0.13 + r * Math.sin(b), yb = r * Math.cos(b);
      quad(P(s1, da, h1 + ya), P(s0, da, h0 + ya), P(s0, db, h0 + yb), P(s1, db, h1 + yb), STEEL);
    }
  };
  // (the rail begins a point before the first step, as it did, and bends only where the line does)
  let s0 = 0;
  for (let k = 0; k < n; k++) if (front[k].i < f0 - 1) s0 = len[k + 1];
  const posts = Math.max(1, Math.round((L - s0) / 1.7));
  for (let k = 0; k < posts; k++) {
    const a = s0 + ((L - s0) * k) / posts, b = s0 + ((L - s0) * (k + 1)) / posts;
    tube(a, b, 0.9, 0.026);
    tube(a, b, 0.48, 0.017);
  }
  for (let k = 0; k <= posts; k++) {
    const s = Math.min(L - 0.03, s0 + 0.03 + ((L - s0) * k) / posts), h = at(line, s);
    box(s - 0.02, s + 0.02, 0.11, 0.15, h - 0.02, h - 0.02, h + 0.9, h + 0.9, STEEL);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.computeVertexNormals();
  metreUV(g, 'stone');
  const mesh = new THREE.Mesh(g, grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'stone'));
  mesh.position.set(O.x, 0, O.z);
  return mesh;
}
