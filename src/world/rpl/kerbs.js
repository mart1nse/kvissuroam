// The Rapla kart track's kerbs as they are (Martin, 13 Dec 2026, with eight stills from an onboard video: "the inside
// kerbs are fairly steep, they have some nice oldness to them, check all the character and build it into them. the
// outside wide kerbs have a fairly high frequency ribbing on them it seems. try make them look similarly worn and with
// th eoccasinoal cracks. tilt the inside ones with quite a steep angle, like in the pics").
//
// What the stills show:
//  - the narrow kerbs on the inside of the bends are concrete slabs a metre long laid as a ramp: level with the tarmac
//    at the track's side and a good hand's width up at the grass, where they end in a step. Three slabs painted a
//    faded orange, then two of bare grey concrete. The paint has worn through in patches, the corners are chipped,
//    the joints are dark gaps with grass in them, and grass creeps over the high side;
//  - the wide kerbs on the outside lie flat, in longer orange and white bands, ribbed across every 8 cm or so, the
//    paint rubbed thin along the middle, here and there a crack.
//
// One small picture holds eight slab faces (four kinds, two of each: the second with a crack or a broken corner), one
// mesh draws all the kerbs, and the ramps are in the physics through world.addBump (as the lap's pavement kerbs in
// Tartu, src/race/trackkerbs.js), so the tyres climb what the eye sees.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { RPL_PREVIEW } from '../../city.js';

const NARROW = 1.0;          // a kerb up to this wide is a ramp, a wider one lies flat
const STEEP = 0.2;           // the ramp's rise for each metre across (11 degrees), up to MOST
const MOST = 0.14;
const BACK = 0.3;            // the grass bank behind a ramp's high side, down to the ground over this
const TAPER = 1;             // m along at each end over which a ramp comes up
const SLAB = 1;              // m along a slab

const rndOf = (s) => () => ((s = (s * 1103515245 + 12345) >>> 0) / 4294967296);

// kerbRuns: runs of stations [x, z, nx, nz, begins, ends] (kart.js). -> each run's measures
export function kerbShapes(kerbRuns) {
  return kerbRuns.map((run) => {
    const cum = [0];
    for (let j = 1; j < run.length; j++) cum.push(cum[j - 1] + Math.hypot(run[j][0] - run[j - 1][0], run[j][1] - run[j - 1][1]));
    const wide = Math.max(...run.map((q) => q[5] - q[4]));
    let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    for (const q of run) for (const d of [q[4], q[5] + BACK]) { const x = q[0] + q[2] * d, z = q[1] + q[3] * d; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    return { run, cum, len: cum[cum.length - 1], ramp: wide <= NARROW, x0, z0, x1, z1 };
  });
}
// a ramp's height m along its run, e metres out from its track side, where it is w wide
function rampUp(S, m, e, w) {
  if (e <= 0 || e >= w + BACK) return 0;
  const top = Math.min(MOST, STEEP * w) * Math.max(0, Math.min(1, m / TAPER, (S.len - m) / TAPER));
  return e <= w ? top * e / w : top * (1 - (e - w) / BACK);
}

// the ramps into the physics
export function kerbBumps(world, shapes) {
  for (const S of shapes) {
    if (!S.ramp) continue;
    const { run, cum } = S;
    world.addBump({
      x0: S.x0 - 0.1, z0: S.z0 - 0.1, x1: S.x1 + 0.1, z1: S.z1 + 0.1,
      at(x, z) {
        let best = 0;
        for (let j = 0; j + 1 < run.length; j++) {
          const a = run[j], b = run[j + 1], ax = b[0] - a[0], az = b[1] - a[1], l2 = ax * ax + az * az;
          const t = ((x - a[0]) * ax + (z - a[1]) * az) / l2;
          if (t < -0.02 || t > 1.02) continue;
          const tc = t < 0 ? 0 : t > 1 ? 1 : t, nx = a[2] + (b[2] - a[2]) * tc, nz = a[3] + (b[3] - a[3]) * tc;
          const d = (x - a[0] - ax * tc) * nx + (z - a[1] - az * tc) * nz, beg = a[4] + (b[4] - a[4]) * tc, end = a[5] + (b[5] - a[5]) * tc;
          if (d <= beg || d >= end + BACK) continue;
          const v = rampUp(S, cum[j] + (cum[j + 1] - cum[j]) * tc, d - beg, end - beg);
          if (v > best) best = v;
        }
        return best;
      },
    });
  }
}

// ---- the picture: 4 kinds across (orange slab, grey slab, orange ribbed, white ribbed), 2 of each down. In a face x runs
// across the kerb (0 the track's side) and y along it.
const KINDS = [
  { base: [224, 160, 124], bare: [178, 172, 160], ribs: 0 },
  { base: [186, 182, 172], bare: [158, 154, 145], ribs: 0 },
  { base: [224, 156, 120], bare: [182, 176, 164], ribs: 12 },
  { base: [218, 214, 205], bare: [182, 177, 166], ribs: 12 },
];
// Behind ?fin=1 (RICH; Martin, 23 Dec 2026: "enrichment: do 1, 2, 3, 4, 5 ...", the fifth: chipped paint, joints, rubber streaks, the
// same heights) the picture is finer and has four of each kind: paint broken off in chips with their own small shadows, most along
// the edges; joints with a lip and sand in them; long streaks of rubber where the tyres run over; the ribs' paint gone on their backs.
const RICH = RPL_PREVIEW, KEEP = RICH ? 4 : 2;
function* kerbPicture(T) {
  const cv = document.createElement('canvas');
  cv.width = T * 4; cv.height = T * KEEP;
  const ctx = cv.getContext('2d');
  const rnd = rndOf(77);
  const lattice = (n) => { const g = Float32Array.from({ length: n * n }, () => rnd()); return (u, v) => {
    const x = u * n, y = v * n, i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const at = (p, q) => g[(q % n) * n + (p % n)];
    return (at(i, j) * (1 - sx) + at(i + 1, j) * sx) * (1 - sy) + (at(i, j + 1) * (1 - sx) + at(i + 1, j + 1) * sx) * sy;
  }; };
  const k = T / 128;
  for (let kind = 0; kind < 4; kind++) for (let no = 0; no < KEEP; no++) {
    if (RICH) yield;
    const second = no % 2, K = KINDS[kind], X = kind * T, Y = no * T, img = ctx.createImageData(T, T), d = img.data;
    const patch = lattice(5), blotch = lattice(11), grain = lattice(48);
    for (let y = 0; y < T; y++) for (let x = 0; x < T; x++) {
      const u = x / T, v = y / T;
      // how much of the paint is left: worn through in patches, more where the tyres run (a ramp's low side, the
      // middle of a wide kerb)
      const run = K.ribs ? 1 - Math.abs(u - 0.45) * 2 : 1 - u;
      let paint = (patch(u, v) * 0.7 + blotch(u, v) * 0.3) * 1.7 - 0.25 - run * (K.ribs ? 0.3 : 0.38);
      paint = Math.max(0, Math.min(1, paint * 3 + 0.5));
      let lum = 0.9 + (grain(u, v) - 0.5) * 0.16 + (blotch(v, u) - 0.5) * 0.14;
      if (RICH) lum += (grain(v * 3 % 1, u * 3 % 1) - 0.5) * 0.12 * (1.2 - paint);                       // (the concrete's stones where the paint is off)
      if (K.ribs) { const r = Math.sin(v * K.ribs * 6.2832); if (RICH && r > 0.55) paint *= 1 - (r - 0.55) * 1.5 * (0.35 + 0.65 * run) * blotch(u, v) * 1.6; lum *= 0.93 + r * 0.09; paint = Math.max(0, paint - (r < -0.2 ? 0.12 : 0)); }      // (the ribs' troughs hold dirt)
      lum *= 1 - Math.max(0, run - 0.55) * 0.3;                                                                     // rubber and dust
      const o = (y * T + x) * 4;
      for (let c = 0; c < 3; c++) d[o + c] = Math.max(0, Math.min(255, (K.bare[c] + (K.base[c] - K.bare[c]) * paint) * lum));
      d[o + 3] = 255;
    }
    ctx.putImageData(img, X, Y);
    ctx.save();
    ctx.beginPath(); ctx.rect(X, Y, T, T); ctx.clip();
    ctx.translate(X, Y);
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const crack = (x0, y0, x1, y1, w) => {
      ctx.beginPath(); ctx.moveTo(x0, y0);
      const n = 7;
      for (let i = 1; i <= n; i++) ctx.lineTo(x0 + (x1 - x0) * i / n + (i < n ? (rnd() - 0.5) * 9 * k : 0), y0 + (y1 - y0) * i / n + (i < n ? (rnd() - 0.5) * 9 * k : 0));
      ctx.strokeStyle = 'rgba(52,48,42,0.8)'; ctx.lineWidth = w * k; ctx.stroke();
    };
    const tufts = (x0, y0, x1, y1, n, len) => {
      for (let i = 0; i < n; i++) {
        const t = rnd(), x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t, a = rnd() * 6.283;
        ctx.strokeStyle = `rgba(${70 + rnd() * 40 | 0},${105 + rnd() * 45 | 0},${48 + rnd() * 20 | 0},0.9)`;
        ctx.lineWidth = (1 + rnd()) * k;
        ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * len * k * (0.4 + rnd()), y + Math.sin(a) * len * k * (0.4 + rnd())); ctx.stroke();
      }
    };
    if (RICH) {
      // paint broken off: a bare patch of a few cm with a dark edge on one side and a light one on the other
      for (let i = 0, n = K.ribs ? 16 : 24; i < n; i++) {
        const side = rnd() < 0.55, x = side ? (rnd() < 0.6 ? rnd() * 0.07 : 1 - rnd() * 0.05) * T : rnd() * T, y = !side && rnd() < 0.5 ? (rnd() < 0.5 ? rnd() * 0.06 : 1 - rnd() * 0.06) * T : rnd() * T, r = (1.6 + 5.5 * rnd() * rnd()) * k, m = 6 + (rnd() * 3 | 0), t0 = rnd() * 6.283;
        const pts = Array.from({ length: m }, (_, q) => { const a = t0 + q / m * 6.283, l = r * (0.6 + rnd() * 0.75); return [x + Math.cos(a) * l * 1.25, y + Math.sin(a) * l]; });
        for (const [dx, dy, fill] of [[0.7, 0.8, 'rgba(255,250,240,0.35)'], [-0.6, -0.7, 'rgba(48,42,38,0.6)'], [0, 0, `rgb(${K.bare.map((c) => Math.round(c * (0.8 + rnd() * 0.04))).join(',')})`]]) {
          ctx.fillStyle = fill; ctx.beginPath(); pts.forEach(([px, py], q) => (q ? ctx.lineTo(px + dx * k, py + dy * k) : ctx.moveTo(px + dx * k, py + dy * k))); ctx.fill();
        }
      }
      // rubber: long soft streaks along the kerb, a pair here and there, right across the slab's joints
      for (let i = 0, n = 5 + (rnd() * 4 | 0); i < n; i++) {
        const x = (K.ribs ? 0.12 + rnd() * 0.72 : 0.02 + rnd() * 0.55) * T, lean = (rnd() - 0.5) * 0.22 * T, w = (4 + rnd() * 11) * k, a = 0.035 + rnd() * 0.06;
        for (let q = 0; q < 4; q++) { ctx.strokeStyle = `rgba(30,27,31,${a})`; ctx.lineWidth = w * (1 - q * 0.23); ctx.beginPath(); ctx.moveTo(x - lean, -4 * k); ctx.quadraticCurveTo(x + (rnd() - 0.5) * 5 * k, T / 2, x + lean, T + 4 * k); ctx.stroke(); }
      }
      // the joint: a light lip, a deep dark gap, sand along it
      const J = (K.ribs ? 1.1 : 1.6) * k;
      for (const [y, sg] of [[0, 1], [T, -1]]) {
        ctx.fillStyle = 'rgba(250,244,232,0.3)'; ctx.fillRect(0, y + sg * J - (sg < 0 ? 1.4 * k : 0), T, 1.4 * k);
        ctx.fillStyle = 'rgba(34,29,27,0.92)'; ctx.fillRect(0, sg > 0 ? 0 : T - J, T, J);
        for (let i = 0; i < 46; i++) { ctx.fillStyle = `rgba(${150 + rnd() * 50 | 0},${132 + rnd() * 40 | 0},${110 + rnd() * 34 | 0},0.65)`; ctx.fillRect(rnd() * T, y + sg * (J * 0.4 + rnd() * rnd() * 9 * k), (0.7 + rnd()) * k, (0.7 + rnd()) * k); }
      }
    }
    if (!K.ribs) {
      // a slab: the joints at both ends dark, earth and grass in them; chipped corners; grass over the high side
      ctx.fillStyle = 'rgba(58,52,44,0.9)';
      ctx.fillRect(0, 0, T, 2.2 * k); ctx.fillRect(0, T - 2.2 * k, T, 2.2 * k);
      for (const [cx, cy] of [[T, 0], [T, T], [0, T], [0, 0]]) {
        if (rnd() < (second ? 0.2 : 0.45)) continue;
        const r = (second ? 9 + rnd() * 16 : 4 + rnd() * 7) * k;
        ctx.fillStyle = 'rgba(86,80,66,0.95)';
        ctx.beginPath(); ctx.moveTo(cx, cy);
        const sx = cx ? -1 : 1, sy = cy ? -1 : 1;
        ctx.lineTo(cx + sx * r * (0.7 + rnd() * 0.6), cy); ctx.lineTo(cx + sx * r * 0.6, cy + sy * r * 0.5); ctx.lineTo(cx, cy + sy * r * (0.7 + rnd() * 0.6)); ctx.fill();
      }
      tufts(T * 0.25, 1 * k, T, 1 * k, 16, 5); tufts(T * 0.3, T - 1 * k, T, T - 1 * k, 16, 5);
      tufts(T - 2 * k, 0, T - 2 * k, T, 26, 7);
      if (second) crack(T * (0.2 + rnd() * 0.2), 0, T * (0.55 + rnd() * 0.4), T, 1.3);
      else if (rnd() < 0.5) crack(T * 0.6, T * (0.2 + rnd() * 0.5), T, T * (0.3 + rnd() * 0.5), 1);
    } else {
      // a ribbed band's metre: a fine joint, grass at the outer edge, on the second a crack right across
      ctx.fillStyle = 'rgba(70,64,56,0.55)'; ctx.fillRect(0, 0, T, 1.2 * k);
      tufts(T - 1.5 * k, 0, T - 1.5 * k, T, 14, 5);
      if (second) { crack(0, T * (0.3 + rnd() * 0.4), T, T * (0.3 + rnd() * 0.4), 1.4); crack(T * (0.4 + rnd() * 0.3), T * 0.5, T * (0.5 + rnd() * 0.3), T, 1); }
    }
    ctx.restore();
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = RICH ? 8 : 4;
  return tex;
}

// the mesh, built in the place's queued job: h(x, z) the ground without the ramps
export function* kerbMesh(group, shapes, h, { phone = false } = {}) {
  const T = (phone ? 64 : 128) * (RICH ? 1.75 : 1), inset = 1.5 / T;
  const pos = [], uv = [], col = [], idx = [];
  const rnd = rndOf(5);
  for (const S of shapes) {
    const { run, cum } = S;
    let slabNo = -1, second = 0, flip = 0, tint = 1;
    for (let j = 0; j + 1 < run.length; j++) {
      const a = run[j], b = run[j + 1], seg = cum[j + 1] - cum[j], along = cum[j];
      const cuts = [0];
      for (let m = Math.ceil(along / SLAB + 1e-6) * SLAB; m < along + seg; m += SLAB) cuts.push((m - along) / seg);
      cuts.push(1);
      for (let c = 0; c + 1 < cuts.length; c++) {
        const t0 = cuts[c], t1 = cuts[c + 1], no = Math.floor((along + seg * (t0 + t1) / 2) / SLAB);
        if (no !== slabNo) { slabNo = no; second = RICH ? Math.floor(rnd() * KEEP) : rnd() < 0.3 ? 1 : 0; flip = rnd() < 0.5 ? 1 : 0; tint = 0.9 + rnd() * 0.14; }
        // a ramp: three orange slabs, two grey; a wide kerb: two metres orange, two white
        const kind = S.ramp ? (no % 5 < 3 ? 0 : 1) : (Math.floor(no / 2) % 2 ? 3 : 2);
        const point = (t, w, back) => {
          const nx = a[2] + (b[2] - a[2]) * t, nz = a[3] + (b[3] - a[3]) * t, beg = a[4] + (b[4] - a[4]) * t, wide = a[5] + (b[5] - a[5]) * t - beg;
          const e = wide * w + (back === 2 ? BACK : 0), x = a[0] + (b[0] - a[0]) * t + nx * (beg + e), z = a[1] + (b[1] - a[1]) * t + nz * (beg + e), m = along + seg * t;
          const up = S.ramp ? (back === 2 ? -0.03 : rampUp(S, m, Math.min(e, wide), wide)) : 0;
          pos.push(x, h(x, z) + (S.ramp ? 0.02 : 0.035) + up, z);
          let v = m / SLAB - no; v = flip ? 1 - v : v;
          // (the bank behind: one dot of bare concrete, coloured as the grass)
          if (back) { uv.push(1.5 / 4, 1 - 0.5 / KEEP); col.push(0.4, 0.56, 0.15); }
          else { uv.push((kind + inset + w * (1 - 2 * inset)) / 4, 1 - (second + inset + Math.max(0, Math.min(1, v)) * (1 - 2 * inset)) / KEEP); col.push(tint, tint, tint); }
        };
        // (a wide kerb in two strips across, to lie on the ground; a ramp in one, and its step down behind)
        const strips = S.ramp ? [[0, 1, 0], [1, 1, 1]] : [[0, 0.5, 0], [0.5, 1, 0]];
        for (const [w0, w1, back] of strips) {
          const o = pos.length / 3;
          point(t0, w0, back); point(t0, w1, back * 2); point(t1, w0, back); point(t1, w1, back * 2);
          idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3);
        }
      }
    }
    if (jobs.late()) yield;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  yield 'frame';
  const map = yield* kerbPicture(T);
  yield;
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map, vertexColors: true, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }));
  m.name = 'kerbs'; m.receiveShadow = true; m.matrixAutoUpdate = false; group.add(m);
  return m;
}
