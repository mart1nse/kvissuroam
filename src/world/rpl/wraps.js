// The red and white barriers of Rapla's kart track (Martin, 13 Dec 2026, with his evening shot of the grid: "the red
// white barriers seems to be tire stacks wrapped in plastic wrap ... quite a lot of folds and wrinkles. detail them
// very finely and make the impactable").
//
// Each is a stack of four car tyres in stretch film: the film pulled tight over the tyres' shoulders (a shallow groove
// between two tyres, the tyres not quite one above the other), long creases running up and aslant, the top gathered to
// a knot over the top tyre's hole with pleats running out from it. Seen close, that is all in the shape (NEAR_N of
// them at most, those within NEAR_D of the car, of 2 to 3 thousand triangles each; fewer and simpler on a phone); the rest
// are a plain drum of some sixty. Both wear one small picture of the film's fine streaks and glints.
//
// They give (src/cars/tyrewall.js, as the Pirita lap's walls: each a body of its own that a car's outline shoves, that
// slides to a stop and passes the shove on to the next of the row). Nothing holds one (no wall behind them), nothing
// flies off it (it is wrapped), and one shoved fast falls over and rolls. Only the own car moves them; the garage
// stands them up again.
//
// The red and white wall behind the lorry tyres outside the first bend (Martin, 13 Dec 2026: "then the wall, which the
// color is white-red"; his kart's-eye frame shows long flat-faced blocks) is of the same make: two stacks side by side
// in one film (wrapBlocks). A block is two of the physics' round bodies kept BLOCK_HALF either side of its middle.
import * as THREE from 'three';
import { addTyreWall } from '../../cars/tyrewall.js';
import { haze, roundAll } from '../../still.js';
import { PIECE_FX } from './grassfx.js';
import { RPL_PREVIEW } from '../../city.js';

export const WRAP_R = 0.42, WRAP_H = 0.8;
// the track's things mirroring the place (the film here, the black tyres and the lamp posts in kart.js and lamps.js)
export const SHINE = typeof location === 'undefined' || !/[?&](shine|rich)=0/.test(location.search);
const TYRES = 4;
const MASS = 108;                       // kg: four car tyres and the film, three times as heavy as they weigh (Martin 17 Dec 2026: "make the wrapped tire stacks everywhere 3x heavier"; 36 before)
// how they keep to the ground (Martin, 20 Dec 2026: "the rapla wrapped tire stacks do drift around a lot, make them stick
// more to the ground"): a shove hands one 0.4 of the speed it did (the rest the grass and the film's knot hold at once),
// it slides to a stop at 24 m/s² where it took 9, and goes no further than STRAY m. The car's own bump is as before.
// A car grazing a row at 10 degrees and 15 m/s moved 20 bundles a mean 3.9 m (the furthest 10.9) before, 11 a mean
// 0.7 m (1.6) now.
const TAKE = 0.4, SLIDE = 24, STRAY = 12;
const FALL_V = 3.2;                     // m/s: one shoved faster than this falls over
const NEAR_D = 38;                      // m: nearer than this to the car a bundle is drawn in its fine shape
const RED = new THREE.Color(0xd23a30), WHITE = new THREE.Color(0xf2f0ea);

const rndOf = (seed) => () => ((seed = (seed * 1103515245 + 12345) >>> 0) / 4294967296);
const ridge = (x) => 1 - Math.abs(Math.sin(x));         // a sharp fold's profile, 0..1

// the fine shape: S round, the body RB rings high, the top RT rings in to the knot. P: the pleats of the gathered top.
// oval: two stacks side by side in one film, their middles `oval` m either side of the block's (along x)
// Behind ?fin=1 (RICH; Martin, 23 Dec 2026, of the ideas for the track: "enrichment: do 1, 2, 3, 4 ...") the film ends a hand over
// the ground in a rolled, wavy edge with the lowest tyre's tread under it, hangs in deeper folds, and two black straps are drawn
// tight round it, each with its buckle; the same places, sizes and triangles, or a few more.
const RICH = RPL_PREVIEW, STRAPS = [0.25, 0.56], STRAP_W = 0.017;
function fineShape(S, RB, RT, P, oval = 0, seed = 7) {
  const rnd = rndOf(seed), rich = RICH && RB >= 12, dy = WRAP_H / RB;
  // (where the rows run: as evenly as before, but for four at each strap's edges; kinds: which strap a row is of)
  const ys = Array.from({ length: RB + 1 }, (_, j) => j * dy), strapOf = new Int8Array(RB + 1).fill(-1);
  if (rich) STRAPS.forEach((y0, k) => { const j0 = Math.round(y0 / dy - 1.5); [-1, -0.8, 0.8, 1].forEach((q, i) => { ys[j0 + i] = y0 + q * STRAP_W; if (i === 1 || i === 2) strapOf[j0 + i] = k; }); });
  const hem = [rnd() * 6.283, rnd() * 6.283], edge = (th) => 0.078 + 0.016 * Math.sin(th * 3 + hem[0]) + 0.011 * Math.sin(th * 7 + hem[1]);
  // (how much further out than a round bundle's the skin is, looking the way th)
  const out = (th) => { if (!oval) return 1; const c = Math.abs(Math.cos(th)), sn = Math.abs(Math.sin(th)), t = sn > 1e-6 ? WRAP_R / sn : Infinity; return (t * c <= oval ? t : oval * c + Math.sqrt(WRAP_R * WRAP_R - oval * oval * sn * sn)) / WRAP_R; };
  // the tyres a little off each other, and each a touch wider or narrower
  const off = Array.from({ length: TYRES + 1 }, () => [(rnd() - 0.5) * 0.07, (rnd() - 0.5) * 0.07, 0.96 + rnd() * 0.07]);
  // the long creases: [where round, lean, where up, how long, how wide (rad), how high (m)]
  const folds = Array.from({ length: 26 }, () => [rnd() * 6.283, (rnd() - 0.5) * 2.6, 0.1 + rnd() * 0.65, 0.1 + rnd() * 0.3, 0.06 + rnd() * 0.09, (rnd() < 0.3 ? -1 : 1) * (0.012 + rnd() * 0.02)]);
  // the film bunched in pleats round it, sagging: [how high up, where round, how far round (rad), sag (m), how thick (m), how high (m)]
  const pleats = Array.from({ length: 14 }, () => [0.08 + rnd() * 0.66, rnd() * 6.283, 0.5 + rnd() * 1.3, (rich ? 0.03 : 0.01) + rnd() * (rich ? 0.08 : 0.05), 0.014 + rnd() * 0.012, 0.008 + rnd() * 0.012]);
  const ph = [rnd() * 6.283, rnd() * 6.283, rnd() * 6.283];
  const rows = [];                      // each row: S points [x, y, z, shade]
  // (kind: 0 film, 1 the bare tyre under its edge, 2 the edge itself rolled up, 3 and up a strap)
  const body = (th, y, kind = 0) => {
    const t = Math.min(TYRES - 1e-6, y / (WRAP_H / TYRES)), k = Math.floor(t), f = t - k;
    // a tyre's shoulder under the film (the film bridges the groove between two tyres)
    const bulge = Math.pow(Math.sin(Math.PI * f), 0.5), prof = 0.935 + 0.065 * bulge;
    const a = off[k], b = off[Math.min(TYRES, k + 1)], w = f * f * (3 - 2 * f);
    let d = 0;
    for (const [t0, lean, y0, len, wid, amp] of folds) {
      let dt = th - t0 - lean * (y - y0); dt -= Math.round(dt / 6.283185) * 6.283185;
      const e = (y - y0) / len;
      if (Math.abs(dt) > wid * 3 || Math.abs(e) > 1.6) continue;
      d += amp * Math.exp(-(dt * dt) / (wid * wid)) * Math.exp(-e * e);
    }
    for (const [y0, t0, span, sag, thick, amp] of pleats) {
      let dt = th - t0; dt -= Math.round(dt / 6.283185) * 6.283185;
      const q = dt / span;
      if (Math.abs(q) > 1) continue;
      const e = (y - y0 + sag * (1 - q * q)) / thick;       // (hanging lowest at its middle)
      if (Math.abs(e) < 3) d += amp * Math.exp(-e * e) * (1 - q * q);
    }
    // the film's small ripples, and its slack at the foot
    d += 0.004 * ridge(th * 9 + 6 * Math.sin(y * 7 + ph[0]) + ph[1]) * (0.4 + 0.6 * Math.sin(y * 5 + th * 2 + ph[2]) ** 2);
    const foot = Math.max(0, 1 - y / 0.09);
    d += foot * foot * (0.012 + 0.014 * ridge(th * 6 + ph[0]));
    let shade = Math.max(0.55, Math.min(1.1, 0.9 + d * 11 - (1 - bulge) * 0.22 - foot * 0.2));
    if (kind === 1) { const block = Math.round(th / 6.283185 * S) % 2; d = -0.02 + 0.007 * block; shade = 0.05 + 0.05 * block; }
    else if (kind === 2) { d += 0.013; shade = Math.min(1.12, shade + 0.12); }
    else if (kind > 2) {
      let q = th - hem[kind - 3] * 0.7; q -= Math.round(q / 6.283185) * 6.283185;
      const buckle = Math.abs(q) < 4 / S;
      d = d * 0.35 - 0.006 + (buckle ? 0.018 : 0); shade = buckle ? 0.42 : 0.07;
    } else if (rich) for (const y0 of STRAPS) { const e = Math.abs(y - y0) - STRAP_W; if (e < 0.05) { const f = 1 - Math.max(0, e) / 0.05; d -= 0.009 * f * f; shade -= 0.16 * f * f; } }       // (the film drawn in at a strap)
    const r = WRAP_R * out(th) * prof * (a[2] + (b[2] - a[2]) * w) + d;
    return [Math.cos(th) * r + a[0] + (b[0] - a[0]) * w, y, Math.sin(th) * r + a[1] + (b[1] - a[1]) * w, shade, th / 6.283185, y / WRAP_H * 0.9];
  };
  // (under the film's edge: one row of the tyre on the ground, one half way where there is a row for it, one right under the edge)
  const lip = rich ? Math.max(2, Math.round(0.078 / dy)) : -1;
  for (let j = 0; j <= RB; j++) rows.push(Array.from({ length: S }, (_, i) => {
    const th = i / S * 6.283185;
    if (j < lip) return body(th, j === lip - 1 ? edge(th) - 0.004 : ys[j] * 0.7, 1);
    return j === lip ? body(th, edge(th), 2) : body(th, ys[j], strapOf[j] < 0 ? 0 : 3 + strapOf[j]);
  }));
  // the bottom (Martin 14 Dec 2026, of one knocked over: "the wrapped tire stacks are bottomless"): the film turned in
  // under the lowest tyre, the tyre's black side and its hole inside that
  {
    const foot = rows[0], c0 = off[0];
    const under = (q, y, shade) => Array.from({ length: S }, (_, i) => [c0[0] + (foot[i][0] - c0[0]) * q, y, c0[1] + (foot[i][2] - c0[1]) * q, shade, foot[i][4], 0]);
    rows.unshift(under(0.01, 0.05, 0.08), under(0.5, 0.05, 0.1), under(0.52, 0.0, rich ? 0.16 : 0.26), under(0.8, 0.0, rich ? 0.12 : 0.3), under(0.83, 0.0, rich ? 0.1 : 0.7));
  }
  // the top: over the top tyre's rounded shoulder, flat across its side, down a little into its hole, up to the knot
  const top = off[TYRES], rim = rows[rows.length - 1];
  for (let k = 1; k <= RT; k++) {
    const q = k / RT;
    rows.push(Object.assign(Array.from({ length: S }, (_, i) => {
      const th = i / S * 6.283185, r0 = Math.hypot(rim[i][0] - top[0], rim[i][2] - top[1]);
      const r = r0 * (1 - Math.pow(q, 0.8)) + 0.004;
      const c = 1 - r / r0;             // 0 at the rim, 1 at the middle
      const pleat = ridge(th * P / 2 + ph[1] + 0.8 * Math.sin(th * 3 + ph[2]));
      const lift = c < 0.1 ? 0.03 * Math.sin(c / 0.1 * Math.PI / 2) : 0.03;
      // (the film's end is not a knot standing on top: it is tucked down into the top tyre's hole, Martin 14 Dec 2026 on a
      // still of the row by the line: "the tie is not upright, but it is tucked inside"; a funnel of pleats going down)
      const kq = Math.max(0, Math.min(1, (c - 0.42) / 0.4)), hole = -0.16 * kq * kq * (3 - 2 * kq), knot = 0;
      const y = WRAP_H + lift + hole + knot + (pleat - 0.45) * 0.022 * Math.min(1, c * 2.2) * (1 + c);
      const rr = r * (1 + (c > 0.78 ? 0.3 * (pleat - 0.5) : 0));
      const shade = Math.max(0.42, Math.min(1.1, 0.86 + (pleat - 0.5) * 0.34 * Math.min(1, c * 3) + hole * 2.4));
      return [top[0] + Math.cos(th) * rr, y, top[1] + Math.sin(th) * rr, shade, 0.5 + c * 0.9, th / 6.283185 * 3];
    }), { top: true }));
  }
  return mesh(rows, S);
}

// A fine shape with fewer points, for the blocks further off: every `step`-th point round and the rows `keep` of the
// fine shape's own (`C` points a row), each point with the fine shape's own place, shade and NORMAL. A shape made anew
// from few points has smooth sides and a flat top, and with the low sun before the camera a flat shiny top is all
// highlight (the first far blocks stood pale beside the near ones); a creased skin's own normals break the light up
// as the fine shape does.
function thinned(g, C, keep, step) {
  const cols = []; for (let i = 0; i < C; i += step) cols.push(i);
  if (cols[cols.length - 1] !== C - 1) cols.push(C - 1);
  const n = keep.length, K = cols.length, out = new THREE.BufferGeometry();
  for (const [name, size] of [['position', 3], ['normal', 3], ['color', 3], ['uv', 2]]) {
    const from = g.attributes[name].array, to = new Float32Array(n * K * size);
    keep.forEach((j, a) => cols.forEach((i, b) => { for (let q = 0; q < size; q++) to[(a * K + b) * size + q] = from[(j * C + i) * size + q]; }));
    out.setAttribute(name, new THREE.BufferAttribute(to, size));
  }
  const idx = [];
  for (let a = 0; a + 1 < n; a++) for (let b = 0; b + 1 < K; b++) { const p = a * K + b, q = p + K; idx.push(p, q, p + 1, p + 1, q, q + 1); }
  out.setIndex(new THREE.Uint16BufferAttribute(idx, 1));
  return out;
}

// the plain shape: a drum with a shoulder, the film's end tucked down its middle, and a dark bottom
function plainShape(S) {
  const ring = (r, y, shade, v) => Array.from({ length: S }, (_, i) => { const th = i / S * 6.283185; return [Math.cos(th) * r, y, Math.sin(th) * r, shade, th / 6.283185, v]; });
  return mesh([ring(0.004, 0.03, 0.08, 0), ring(WRAP_R * 0.5, 0, 0.26, 0), ring(WRAP_R * 0.82, 0, RICH ? 0.12 : 0.3, 0), ...(RICH ? [ring(WRAP_R - 0.02, 0, 0.09, 0), ring(WRAP_R - 0.02, 0.072, 0.07, 0.08), ring(WRAP_R + 0.01, 0.076, 0.95, 0.09)] : [ring(WRAP_R + 0.012, 0, 0.66, 0)]), ring(WRAP_R, 0.1, 0.88, 0.11), ring(WRAP_R, WRAP_H - 0.03, 0.92, 0.87), ring(WRAP_R - 0.05, WRAP_H + 0.025, 0.95, 0.95),
    ring(0.22, WRAP_H + 0.02, 0.84, 1.1), ring(0.1, WRAP_H - 0.1, 0.55, 1.2), ring(0.004, WRAP_H - 0.14, 0.45, 1.3)], S);
}

// rows of S points round (each [x, y, z, shade, u, v]) into a closed skin: one more point a row where the picture's
// edges meet, smooth across it
function mesh(rows, S) {
  const n = rows.length, C = S + 1, pos = new Float32Array(n * C * 3), col = new Float32Array(n * C * 3), uv = new Float32Array(n * C * 2), acc = new Float32Array(n * S * 3), idx = [];
  for (let j = 0; j < n; j++) for (let i = 0; i <= S; i++) {
    const p = rows[j][i % S], o = j * C + i;
    pos[o * 3] = p[0]; pos[o * 3 + 1] = p[1]; pos[o * 3 + 2] = p[2];
    col[o * 3] = col[o * 3 + 1] = col[o * 3 + 2] = p[3];
    // (the top's picture is laid the other way: round it is the picture's height, three times)
    uv[o * 2] = i === S && !rows[j].top ? p[4] + 1 : p[4]; uv[o * 2 + 1] = i === S && rows[j].top ? p[5] + 3 : p[5];
  }
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const tri = (p, q, r) => {
    a.fromArray(pos, p * 3); b.fromArray(pos, q * 3).sub(a); c.fromArray(pos, r * 3).sub(a); b.cross(c);
    for (const v of [p, q, r]) { const k = (Math.floor(v / C) * S + (v % C) % S) * 3; acc[k] += b.x; acc[k + 1] += b.y; acc[k + 2] += b.z; }
    idx.push(p, q, r);
  };
  for (let j = 0; j + 1 < n; j++) for (let i = 0; i < S; i++) {
    const p = j * C + i, q = p + C;
    tri(p, q, p + 1); tri(p + 1, q, q + 1);
  }
  const nor = new Float32Array(n * C * 3);
  for (let j = 0; j < n; j++) for (let i = 0; i <= S; i++) {
    const k = (j * S + i % S) * 3, o = (j * C + i) * 3, l = Math.hypot(acc[k], acc[k + 1], acc[k + 2]) || 1;
    nor[o] = acc[k] / l; nor[o + 1] = acc[k + 1] / l; nor[o + 2] = acc[k + 2] / l;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setIndex(n * C > 65535 ? new THREE.Uint32BufferAttribute(idx, 1) : new THREE.Uint16BufferAttribute(idx, 1));
  return g;
}

// The same things in a simple shape for the small looks round the car that its paint mirrors (src/reflect.js; haze.inAside
// in src/still.js): drawn there in place of `im`, never in the frame itself. Its places and colours are im's own (the
// same two lists, nothing kept twice or moved twice), its material im's (no program of its own).
function standIn(im, shape, group) {
  const s = new THREE.InstancedMesh(shape, im.material, im.instanceMatrix.count);
  s.instanceMatrix = im.instanceMatrix; s.instanceColor = im.instanceColor; s.count = im.count;
  s.frustumCulled = false; s.castShadow = false; s.receiveShadow = false; s.matrixAutoUpdate = false;
  s.name = `${im.name}, in a look`;
  group.add(s);
  haze.inAside(im, false); haze.inAside(s, true);
  return s;
}

// The fine ones' shadows from a simple shape (14 Dec 2026, a frame's parts timed: the 18 fine bundles were 72 thousand
// triangles in the sun's shadow pass, as many as in the frame itself, for shadows a plain drum throws the same). `im`
// casts none itself; a twin of its places in the simple shape casts for it. The twin holds nothing in the frame
// itself (count 0: three.js draws no copies) and its copies in the shadow pass alone (`userData.shade` of them).
// One material for all such twins.
let TWIN = null;
function twinShown() { this.count = this.userData.shade; }
function twinHidden() { this.count = 0; }
function shadowTwin(im, shape, group) {
  if (!TWIN) { TWIN = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false }); TWIN.name = 'shadow twin'; }
  const s = new THREE.InstancedMesh(shape, TWIN, im.instanceMatrix.count);
  s.instanceMatrix = im.instanceMatrix; s.count = 0; s.userData.shade = im.count;
  s.onBeforeShadow = twinShown; s.onAfterShadow = twinHidden;
  s.frustumCulled = false; s.castShadow = true; s.receiveShadow = false; s.matrixAutoUpdate = false;
  s.name = `${im.name}, shadow`;
  im.castShadow = false;
  group.add(s);
  haze.inAside(s, false);
  return s;
}

// the film's picture, grey (the colour comes from each bundle): the fine streaks of film wound round and round, soft
// creases across them, a few bright glints along the folds. It repeats both ways.
function filmPicture(size) {
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  const ctx = cv.getContext('2d'), img = ctx.createImageData(size, size), d = img.data, rnd = rndOf(23);
  const lat = (nx, ny) => { const g = Float32Array.from({ length: nx * ny }, () => rnd()); return (u, v) => {
    const x = u * nx, y = v * ny, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const at = (i, j) => g[((j % ny) + ny) % ny * nx + ((i % nx) + nx) % nx];
    return (at(x0, y0) * (1 - sx) + at(x0 + 1, y0) * sx) * (1 - sy) + (at(x0, y0 + 1) * (1 - sx) + at(x0 + 1, y0 + 1) * sx) * sy;
  }; };
  const streak = lat(3, 150), band = lat(2, 9), fine = lat(64, 64);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const u = x / size, v = y / size, st = streak(u, v);
    let val = 0.86 + (st - 0.5) * 0.1 + (band(u, v) - 0.5) * 0.1 + (fine(u, v) - 0.5) * 0.03;
    if (st > 0.82) val += (st - 0.82) * 0.5;                    // a streak catching the light
    const o = (y * size + x) * 4;
    d[o] = d[o + 1] = d[o + 2] = Math.max(0, Math.min(255, val * 255));
    d[o + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  // the small wrinkles: short curved strokes mostly along the winding, each a shadow with a glint beside it
  const k = size / 256;
  ctx.lineCap = 'round';
  for (let w = 0; w < 150; w++) {
    const x = rnd() * size, y = rnd() * size, len = (14 + rnd() * 60) * k, a = (rnd() - 0.5) * (rnd() < 0.2 ? 2.4 : 0.7), bend = (rnd() - 0.5) * len * 0.5;
    const dx = Math.cos(a) * len, dy = Math.sin(a) * len, nx = -Math.sin(a), ny = Math.cos(a), dark = 0.1 + rnd() * 0.2, wide = (0.7 + rnd() * 1.3) * k;
    for (const ox of [-size, 0, size]) for (const oy of [-size, 0, size]) {
      if (x + ox + Math.abs(dx) < -len || x + ox - Math.abs(dx) > size + len || y + oy + Math.abs(dy) < -len || y + oy - Math.abs(dy) > size + len) continue;
      for (const [off, style, lw] of [[0, `rgba(40,36,40,${dark})`, wide * 1.6], [wide * 1.3, `rgba(255,255,255,${dark * 1.5})`, wide]]) {
        ctx.strokeStyle = style; ctx.lineWidth = lw;
        ctx.beginPath();
        ctx.moveTo(x + ox + nx * off, y + oy + ny * off);
        ctx.quadraticCurveTo(x + ox + dx / 2 + nx * (bend + off), y + oy + dy / 2 + ny * (bend + off), x + ox + dx + nx * off, y + oy + dy + ny * off);
        ctx.stroke();
      }
    }
  }
  const t = new THREE.CanvasTexture(cv);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

// one material for all of them (a phone's and the extra low setup's is the plainer kind)
let MAT = null;
function* filmMaterial(phone) {
  if (MAT) return MAT;
  // (stretch film is glossy: on a computer it mirrors what the cars' paint mirrors, the sky and the wood round the
  // track, strongest seen along its skin; Martin, 14 Dec 2026: "the wrapped and non wrapped tires, the barriers ...
  // could be enhanced and have some mirror reflections". SHINE off, ?shine=0: the plain gloss it had)
  MAT = phone ? new THREE.MeshLambertMaterial({ vertexColors: true })
    : SHINE ? new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.3, metalness: 0, envMapIntensity: 1.6 })
      : new THREE.MeshPhongMaterial({ vertexColors: true, shininess: 48, specular: 0x30302e });
  yield 'frame';
  MAT.map = filmPicture(phone ? 128 : 256);
  yield;
  return MAT;
}

// list: [x, z, colour 1 red / 2 white]. The bundles are in the physics at once; build(group, h) (in the place's queued
// job, h(x, z) the ground) draws them.
export function wrapBundles(world, list, { phone = false, shadows = true } = {}) {
  const n = list.length, NEAR_N = phone ? 10 : 18;      // (at most: a lower graphics level draws fewer of them fine, PIECE_FX)
  const W = addTyreWall(world, list.map(([x, z]) => ({ x, z, bx: 1, bz: 0, room: 1e3, tyres: 1 })),
    { name: 'rapla wrapped bundles', r: WRAP_R, h: WRAP_H, mass: MASS, slide: SLIDE, most: STRAY, take: TAKE, fly: Infinity, pop: Infinity, rock: 0.7 });
  const rnd = rndOf(41);
  // (of various heights, Martin 14 Dec 2026: "also they have various height": three tyres' worth to nearly five)
  const base = list.map(([x, z]) => ({ x, z, y: 0, yaw: rnd() * 6.283, sy: [0.76, 0.88, 0.97, 1.0, 1.06, 1.16][Math.floor(rnd() * 6)] + (rnd() - 0.5) * 0.05 }));
  // each one's fall: how far over (0 upright .. 1 lying), which way, its speed, how far it has rolled
  const fall = new Float32Array(n), fallV = new Float32Array(n), fx = new Float32Array(n), fz = new Float32Array(n), roll = new Float32Array(n), down = new Uint8Array(n);
  let fine = null, plain = null, simple = null, twin = null, nearOf = new Int16Array(n).fill(-1), nearList = [], clock = 0, tNear = -1, falling = 0, redraw = true;
  const _m = new THREE.Matrix4(), _a = new THREE.Matrix4(), _ax = new THREE.Vector3(), _zero = new THREE.Matrix4().makeScale(0, 0, 0);

  function matrix(i) {
    const b = base[i];
    _m.makeRotationY(b.yaw + roll[i]);
    _m.scale(_ax.set(1, b.sy, 1));
    const H = WRAP_H * b.sy;
    let cy = H / 2;
    // (turned about its middle: fallen over, or leaning the way it was shoved)
    _m.premultiply(_a.makeTranslation(0, -H / 2, 0));
    if (fall[i] > 0) {
      const phi = fall[i] * Math.PI / 2;
      _m.premultiply(_a.makeRotationAxis(_ax.set(fz[i], 0, -fx[i]), phi));
      cy = (H / 2) * Math.cos(phi) + WRAP_R * Math.sin(phi);
    } else {
      const lx = W.lx[i], lz = W.lz[i], la = Math.hypot(lx, lz);
      if (la > 1e-4) { _m.premultiply(_a.makeRotationAxis(_ax.set(lz / la, 0, -lx / la), la)); cy += WRAP_R * Math.sin(la) * 0.9; }
    }
    const x = b.x + W.dx[i], z = b.z + W.dz[i];
    _m.premultiply(_a.makeTranslation(x, (W.dx[i] || W.dz[i] ? world.heightAt(x, z) - 0.02 : b.y) + cy, z));
    return _m;
  }
  function draw(i) {
    const k = nearOf[i];
    plain.setMatrixAt(i, k < 0 ? matrix(i) : _zero);
    if (k >= 0) fine.setMatrixAt(k, matrix(i));
  }
  // which are drawn fine: the NEAR_N nearest the car within NEAR_D
  function pickNear(car) {
    const d = [];
    for (let i = 0; i < n; i++) { const q = Math.hypot(base[i].x + W.dx[i] - car.x, base[i].z + W.dz[i] - car.z); if (q < NEAR_D) d.push([q, i]); }
    d.sort((p, q) => p[0] - q[0]);
    const want = d.slice(0, Math.ceil(NEAR_N * PIECE_FX.value)).map((q) => q[1]).sort((p, q) => p - q);
    if (want.length === nearList.length && want.every((v, k) => v === nearList[k])) return;
    nearList = want;
    nearOf.fill(-1);
    // (a near bundle's colour is the far one's as it stands in `plain`, softened once when the bundles were added,
    // src/world/pastel.js: the plain RED written here made a bundle turn from salmon to strong red as the car came up)
    const from = plain.instanceColor.array, to = fine.instanceColor.array;
    want.forEach((i, k) => { nearOf[i] = k; to[k * 3] = from[i * 3]; to[k * 3 + 1] = from[i * 3 + 1]; to[k * 3 + 2] = from[i * 3 + 2]; });
    fine.count = simple.count = want.length;
    if (twin) twin.userData.shade = want.length;
    if (fine.instanceColor) fine.instanceColor.needsUpdate = true;
    redraw = true;
  }

  return {
    W,
    *build(group, h) {
      const mat = yield* filmMaterial(phone);
      const fg = phone ? fineShape(28, 16, 5, 14) : fineShape(48, 30, 7, 22);
      yield;
      fine = new THREE.InstancedMesh(fg, mat, NEAR_N);
      plain = new THREE.InstancedMesh(plainShape(phone ? 8 : 12), mat, n);
      for (let i = 0; i < n; i++) { base[i].y = h(base[i].x, base[i].z) - 0.02; plain.setColorAt(i, list[i][2] === 1 ? RED : WHITE); }
      for (let k = 0; k < NEAR_N; k++) { fine.setColorAt(k, RED); fine.setMatrixAt(k, _zero); }
      fine.count = 0;
      for (const im of [fine, plain]) { im.frustumCulled = false; im.castShadow = shadows; im.receiveShadow = false; im.matrixAutoUpdate = false; group.add(im); }
      fine.name = 'wrapped bundles, near'; plain.name = 'wrapped bundles';
      // (in the small looks round the car that its paint mirrors, src/reflect.js, the near ones are plain drums too:
      // the fine ones' places and colours, the plain shape; 18 fine ones are 64 thousand triangles a look)
      simple = standIn(fine, plain.geometry, group);
      if (shadows) twin = shadowTwin(fine, plain.geometry, group);
      for (let i = 0; i < n; i++) draw(i);
      // (asked after like anything else, not drawn from the town 3 km off; 30 m for where a car shoves one)
      fine.boundingSphere = roundAll(plain, 30).boundingSphere; fine.frustumCulled = true;
      if (twin) { twin.boundingSphere = plain.boundingSphere; twin.frustumCulled = true; }
      plain.instanceMatrix.needsUpdate = true; plain.instanceColor.needsUpdate = true;
    },
    // every frame after the stacks have moved (kart.js tick; r: what tickTyreWalls said): the bundles sliding, falling
    // and rolling
    draw(car, dt, sound, r) {
      clock += dt;
      if (!plain) return;
      if (clock - tNear > 0.25) { tNear = clock; pickNear(car); }
      if (!W.anyDirty && !falling && !redraw) return;
      W.anyDirty = false;
      falling = 0;
      for (let i = 0; i < n; i++) {
        const sp = Math.hypot(W.vx[i], W.vz[i]);
        if (!down[i] && sp > FALL_V) { down[i] = 1; fx[i] = W.vx[i] / sp; fz[i] = W.vz[i] / sp; fallV[i] = 1.5 + sp * 0.25; }
        let moved = W.dirty[i] || redraw;
        if (down[i] && fall[i] < 1) {
          // (over its edge, faster as it goes, a small bounce as it lands)
          fallV[i] += (2 + 9 * fall[i]) * dt;
          fall[i] += fallV[i] * dt;
          if (fall[i] >= 1) { fall[i] = 1; if (fallV[i] > 2.5) { fallV[i] *= -0.25; fall[i] = 0.999; if (sound?.rubber && r.shoved < 1) sound.rubber('bounce', 0.3); } }
          falling++; moved = true;
        }
        // lying, it rolls as it goes across its length
        if (down[i] && sp > 0.02) { roll[i] += (W.vx[i] * fz[i] - W.vz[i] * fx[i]) * dt / WRAP_R * fall[i]; moved = true; }
        if (!moved) continue;
        W.dirty[i] = 0;
        draw(i);
      }
      redraw = false;
      plain.instanceMatrix.needsUpdate = true; fine.instanceMatrix.needsUpdate = true;
    },
    // the garage: every bundle stood where it was
    mend() {
      fall.fill(0); fallV.fill(0); roll.fill(0); down.fill(0);
      falling = 0; redraw = true; W.anyDirty = true;
    },
    info: () => ({ n, near: nearList.length, down: down.reduce((s, v) => s + v, 0), moved: Array.from(W.dx).filter((v, i) => Math.hypot(v, W.dz[i]) > 0.02).length }),
  };
}

// The wall's blocks: list [x, z, yaw (its length's way: (cos, sin) on the map), colour 1 red / 2 white]
export const BLOCK_HALF = 0.36, BLOCK_R = 0.36;
const BLOCK_UP = 1.2;                   // (five tyres high: they stand well over the two lorry tyres in front of them)
// A moulded plastic road barrier, red or white (Martin, 14 Dec 2026, on the long two-part barrier of the infield: "the other
// half which in the game is a lower black barrier, should actually be a plastic pyramidal a bit higher than the tires
// white-red barrier"): a foot, and over it a body that narrows to a ridge on all four sides. Its length lies along x.
const PLASTIC = { half: 0.46, r: 0.27, h: 0.86 };
function plasticShape() {
  const L = PLASTIC.half + PLASTIC.r - 0.02, Wd = PLASTIC.r, H = PLASTIC.h, pos = [], col = [];
  // rings of [half length, half width, height, shade], joined by flat faces; a groove's shadow under the body
  // (shades well under 1: in full sun the lit side of a plain coloured face went pale, the red to salmon)
  const rings = [[L, Wd, 0, 0.5], [L, Wd, 0.13, 0.58], [L - 0.03, Wd - 0.04, 0.16, 0.42], [L - 0.06, Wd - 0.05, 0.2, 0.62], [L - 0.16, 0.085, H - 0.05, 0.66], [L - 0.2, 0.05, H, 0.7]];
  const corner = (r, k) => [r[0] * (k === 0 || k === 3 ? -1 : 1), r[2], r[1] * (k < 2 ? -1 : 1)];
  // (wound so that each face looks outwards: wound the other way the near sides were left out and the far sides' insides
  // showed, Martin 14 Dec 2026: "the pyramids appear to be see through at some angles")
  const quad = (a, b, c, d, sa, sb) => { for (const [p, sh] of [[a, sa], [c, sb], [b, sa], [a, sa], [d, sb], [c, sb]]) { pos.push(...p); col.push(sh, sh, sh); } };
  for (let i = 0; i + 1 < rings.length; i++) for (let k = 0; k < 4; k++) quad(corner(rings[i], k), corner(rings[i], (k + 1) % 4), corner(rings[i + 1], (k + 1) % 4), corner(rings[i + 1], k), rings[i][3], rings[i + 1][3]);
  const top = rings[rings.length - 1];
  quad(corner(top, 0), corner(top, 1), corner(top, 2), corner(top, 3), top[3], top[3]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2));
  g.computeVertexNormals();
  return g;
}
export function wrapBlocks(world, list, { phone = false, shadows = true, plastic = false } = {}) {
  // (plastic: the moulded road barriers instead, PLASTIC below: narrower, their own shape and no film)
  const HALF = plastic ? PLASTIC.half : BLOCK_HALF, R = plastic ? PLASTIC.r : BLOCK_R, UP = plastic ? 1 : BLOCK_UP;
  const n = list.length, sc = plastic ? 1 : R / WRAP_R;
  const stacks = [];
  for (const [x, z, yaw] of list) for (const sg of [-1, 1]) stacks.push({ x: x + Math.cos(yaw) * HALF * sg, z: z + Math.sin(yaw) * HALF * sg, bx: 1, bz: 0, room: 1e3, tyres: 1 });
  const W = addTyreWall(world, stacks, { name: plastic ? 'rapla plastic barriers' : 'rapla wrapped wall', r: R, h: plastic ? PLASTIC.h : WRAP_H * BLOCK_UP, mass: plastic ? 90 : 126, slide: plastic ? 10 : SLIDE, most: plastic ? 40 : STRAY, take: plastic ? 1 : TAKE, fly: Infinity, pop: Infinity, rock: 0.8 });
  const base = list.map(([x, z, yaw]) => ({ x, z, y: 0, yaw }));
  // The film's blocks on a computer: the fine shape (2080 triangles) for the NEAR_B nearest the car within NEAR_D, the
  // rest in that shape thinned to 480 (`thinned`; 14 Dec 2026, a frame's parts timed: every block was drawn fine wherever it stood, 148
  // thousand triangles in each frame and as many again in the sun's shadow pass, a fifth of all a frame drew; past
  // 38 m a block is under thirty pixels wide and the film's creases are not seen). The fine ones' shadows are the
  // simple shape's (shadowTwin). The plastic barriers are one piece of a light shape as before; a phone's blocks go by
  // the same rule since 22 Dec 2026 (504 triangles near, 126 further off: 36 thousand a frame before, 15 now).
  const LOD = !plastic, NEAR_B = phone ? 12 : 22, AHEAD = 7;
  let im = null, fine = null, twin = null, looks = [], redraw = true, tNear = -1, clock = 0, nearList = [];
  const nearOf = new Int16Array(n).fill(-1);
  const _m = new THREE.Matrix4(), _a = new THREE.Matrix4(), _ax = new THREE.Vector3(), _zero = new THREE.Matrix4().makeScale(0, 0, 0);
  function draw(k) {
    const i = 2 * k, j = i + 1, b = base[k];
    const ax = W.rx[i] + W.dx[i], az = W.rz[i] + W.dz[i], bx = W.rx[j] + W.dx[j], bz = W.rz[j] + W.dz[j];
    const moved = W.dx[i] || W.dz[i] || W.dx[j] || W.dz[j], x = (ax + bx) / 2, z = (az + bz) / 2;
    // (the shape's length lies along its x: turned by -yaw about y, x goes to (cos, sin) on the map)
    _m.makeRotationY(-(moved ? Math.atan2(bz - az, bx - ax) : b.yaw));
    _m.scale(_ax.set(sc, UP, sc));
    const lx = (W.lx[i] + W.lx[j]) / 2, lz = (W.lz[i] + W.lz[j]) / 2, la = Math.hypot(lx, lz);
    if (la > 1e-4) _m.premultiply(_a.makeRotationAxis(_ax.set(lz / la, 0, -lx / la), la * 0.7));
    _m.setPosition(x, moved ? world.heightAt(x, z) - 0.02 : b.y, z);
    const q = nearOf[k];
    im.setMatrixAt(k, q < 0 ? _m : _zero);
    if (q >= 0) fine.setMatrixAt(q, _m);
  }
  // the ball round all the blocks where they stand now (a block's own size and a metre to spare)
  function bound() {
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (let i = 0; i < 2 * n; i++) {
      const x = W.rx[i] + W.dx[i], z = W.rz[i] + W.dz[i], y = base[i >> 1].y;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; if (y < y0) y0 = y; if (y > y1) y1 = y;
    }
    im.boundingSphere.center.set((x0 + x1) / 2, (y0 + y1) / 2 + 0.6, (z0 + z1) / 2);
    im.boundingSphere.radius = Math.hypot(x1 - x0, y1 - y0, z1 - z0) / 2 + 2.5;
  }
  // which blocks are drawn fine: the NEAR_B nearest the car within NEAR_D
  function pickNear(car) {
    const d = [];
    // (counted from AHEAD m before the car: the camera looks that way, and the blocks behind it are not seen)
    const yaw = car.yaw || 0, cx = car.x + Math.sin(yaw) * AHEAD, cz = car.z - Math.cos(yaw) * AHEAD;
    for (let k = 0; k < n; k++) { const i = 2 * k, q = Math.hypot(W.rx[i] + W.dx[i] - cx, W.rz[i] + W.dz[i] - cz); if (q < NEAR_D) d.push([q, k]); }
    d.sort((p, q) => p[0] - q[0]);
    const want = d.slice(0, Math.ceil(NEAR_B * PIECE_FX.value)).map((q) => q[1]).sort((p, q) => p - q);
    if (want.length === nearList.length && want.every((v, k) => v === nearList[k])) return;
    const was = nearList;
    nearList = want;
    nearOf.fill(-1);
    // (a fine block's colour is the far one's as it stands in `im`: softened once when the wall was added,
    // src/world/pastel.js; the plain RED here stood out strong beside the rest of the wall)
    const from = im.instanceColor.array, to = fine.instanceColor.array;
    want.forEach((k, q) => { nearOf[k] = q; to[q * 3] = from[k * 3]; to[q * 3 + 1] = from[k * 3 + 1]; to[q * 3 + 2] = from[k * 3 + 2]; });
    fine.count = want.length;
    for (const o of looks) o.count = want.length;
    if (twin) twin.userData.shade = want.length;
    if (fine.instanceColor) fine.instanceColor.needsUpdate = true;
    for (const k of was) draw(k);
    for (const k of want) draw(k);
    im.instanceMatrix.needsUpdate = true; fine.instanceMatrix.needsUpdate = true;
  }
  return {
    W,
    *build(group, h) {
      const mat = plastic ? new THREE.MeshLambertMaterial({ vertexColors: true }) : yield* filmMaterial(phone);
      const g = plastic ? plasticShape() : phone ? fineShape(18, 6, 3, 10, BLOCK_HALF / sc, 19) : fineShape(40, RICH ? 22 : 16, 5, 18, BLOCK_HALF / sc, 19);
      yield;
      // (the fine shape's rows: 5 under it, 17 up its side, 5 over its top; 480 triangles of its 2080)
      const far = !LOD ? g : phone ? thinned(g, 19, [0, 4, 5, 7, 9, 11, 13, 14], 2) : thinned(g, 41, RICH ? [0, 5, 6, 7, 9, 10, 15, 18, 24, 27, 28, 30, 32] : [0, 4, 5, 8, 11, 14, 17, 19, 21, 22, 23, 24, 26], 2);      // (RICH: the tyre under the film's edge kept, the straps' rows left out)
      if (LOD) yield;
      im = new THREE.InstancedMesh(far, mat, n);
      if (LOD) {
        fine = new THREE.InstancedMesh(g, mat, NEAR_B);
        for (let q = 0; q < NEAR_B; q++) { fine.setColorAt(q, WHITE); fine.setMatrixAt(q, _zero); }
        (fine.instanceColor.userData ||= {}).pastel = true;     // (its colours are copies of im's, already softened)
        fine.count = 0;
        fine.frustumCulled = false; fine.castShadow = shadows; fine.matrixAutoUpdate = false;
        fine.userData.within = 260;
        fine.name = 'wrapped wall, near';
      }
      for (let k = 0; k < n; k++) { base[k].y = h(base[k].x, base[k].z) - 0.02; im.setColorAt(k, list[k][3] === 1 ? RED : WHITE); draw(k); }
      im.castShadow = shadows; im.matrixAutoUpdate = false;
      // (drawn only when any of it may be in the picture, and within its metres: it was in every frame wherever the car was,
      // the town too, 34 thousand triangles, and in the shadow pass beside it)
      im.boundingSphere = new THREE.Sphere(); bound();
      im.userData.within = 260;
      im.name = plastic ? 'plastic barriers' : 'wrapped wall';
      im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
      group.add(im);
      if (fine) { fine.boundingSphere = im.boundingSphere; fine.frustumCulled = true; group.add(fine); }      // (its 260 m are asked after now too)
      // (the wall's blocks as blocks of 60 triangles in the looks round the car, see standIn; the fine ones' shadows
      // from the far shape, see shadowTwin)
      if (!plastic && !phone) {
        const least = fineShape(10, 2, 1, 4, BLOCK_HALF / sc, 19);
        standIn(im, least, group);
        if (fine) { looks = [standIn(fine, least, group)]; if (shadows) { twin = shadowTwin(fine, far, group); twin.boundingSphere = im.boundingSphere; twin.frustumCulled = true; } }
      }
    },
    // every frame after the stacks have moved: a block's two bodies kept as far apart as they were, the block drawn
    // (car, dt: for which blocks are the near ones, looked at four times a second)
    draw(car = null, dt = 0) {
      clock += dt;
      if (fine && car && clock - tNear > 0.25) { tNear = clock; pickNear(car); }
      if (!W.anyDirty && !redraw) return;
      W.anyDirty = false;
      for (let k = 0; k < n; k++) {
        const i = 2 * k, j = i + 1;
        if (!W.dirty[i] && !W.dirty[j] && !redraw) continue;
        W.dirty[i] = W.dirty[j] = 0;
        let ex = W.rx[j] + W.dx[j] - W.rx[i] - W.dx[i], ez = W.rz[j] + W.dz[j] - W.rz[i] - W.dz[i];
        const d = Math.hypot(ex, ez) || 1, c = (d - 2 * HALF) / 2;
        ex /= d; ez /= d;
        if (Math.abs(c) > 1e-4) {
          W.dx[i] += ex * c; W.dz[i] += ez * c; W.dx[j] -= ex * c; W.dz[j] -= ez * c;
          // (and neither leaves the other along the block)
          const v = ((W.vx[j] - W.vx[i]) * ex + (W.vz[j] - W.vz[i]) * ez) / 2;
          W.vx[i] += ex * v; W.vz[i] += ez * v; W.vx[j] -= ex * v; W.vz[j] -= ez * v;
        }
        if (im) draw(k);
      }
      redraw = false;
      if (im) { im.instanceMatrix.needsUpdate = true; bound(); }
      if (fine) fine.instanceMatrix.needsUpdate = true;
    },
    mend() { redraw = true; W.anyDirty = true; },
  };
}
