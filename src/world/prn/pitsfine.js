// The Audru circuit's pit buildings in the Pärnu preview (PRN_PREVIEW): the units of tools/prn/blender/pits.py laid where
// src/world/prn/audrupits.js paints its cells and stands its boxes. The map's own blocks of the garage rows stay behind
// (the roofs a car can stand on, what stops it): a wall of the page lies 15 cm before theirs, with every door and window
// set into it, a flashing over its top. The tower is the page's alone, four columns of squares on a face as Martin's
// paddock photos have it. What stops a car is audrupits.js's list, the same with and without this.
import { jobs } from '../../jobs.js';
import { createLay, cropped } from './blend.js';

const M = 4.6, H = 4.62, OUT = 0.15;                         // (a wall unit's width, its height, how far its front stands out)
const NEAR = 110, NEAR_PHONE = 40;
const WALLS = ['wall1', 'wall0', 'wall2', 'wall3', 'wall0', 'wall3', 'wall1', 'wall2'];

// o: audrupits.js's own places: { W, R, PN, YAW, PIT, PAD, SE0, SE1, TWO0, TWO1, B419, LOW, TOWER, nwPad, nwPit (stretches
// { a, len, u, n }), open (PIT_OPEN), signs(doorKind, key, c, u, n, gy) }
export function* layPits(page, world, o, { phone = false } = {}) {
  const { W, R, PN, PIT, PAD, SE0, SE1, TWO0, TWO1, B419, LOW, TOWER } = o;
  const lay = createLay(page, { cell: 80, near: phone ? NEAR_PHONE : NEAR, name: 'pits' });
  const mR = [-R[0], -R[1]], mPN = [-PN[0], -PN[1]];
  const gAt = (q, n, out = 1.5) => world.heightAt(q[0] + n[0] * out, q[1] + n[1] * out);
  let seq = 0;
  // the end a wall's units start from, so that their front is to n's side
  const start = (a, b, n) => (-(b[1] - a[1]) * n[0] + (b[0] - a[0]) * n[1] > 0 ? [a, b, false] : [b, a, true]);
  // a wall from a to b (ground plan, on the map's own wall), its front to n, from the ground at y0 up to `top`; `gaps`: what
  // lies in it, [middle (m from a), width, height, unit, its foot (or none: y0)]
  function run(a, b, n, y0, top, gaps = [], { cap = true, plain = false } = {}) {
    const [p, q, turned] = start(a, b, n), L = Math.hypot(q[0] - p[0], q[1] - p[1]), u = [(q[0] - p[0]) / L, (q[1] - p[1]) / L], sy = (top - y0) / H;
    const at = (s) => [p[0] + u[0] * s, p[1] + u[1] * s];
    const piece = (name, s0, s1, x0, lo = -1e3) => lay.stretch(cropped(page, name, x0, x0 + s1 - s0, lo), at(s0), at(s1), y0, y0, n, n, 1, { len: s1 - s0, sy });
    const list = gaps.map(([m, w, h, unit, foot = y0, full = false]) => ({ s: turned ? L - m : m, w, h, unit, foot, full })).sort((x, y) => x.s - y.s);
    let s = 0;
    for (const g of [...list, null]) {
      const end = g ? g.s - g.w / 2 : L;
      while (end - s > 0.02) {
        const left = end - s, len = left < M + 0.02 ? left : left < M * 1.35 ? left / 2 : M, w = Math.min(M, len);
        piece(plain ? 'wall3' : WALLS[seq++ % WALLS.length], s, s + w, w > M - 0.1 ? 0 : (M - w) * ((seq * 0.37) % 1));
        s += w;
      }
      if (!g) break;
      if (g.full) lay.stretch(g.unit, at(g.s - g.w / 2), at(g.s + g.w / 2), y0, y0, n, n, 1, { len: g.w, sy });      // (as high as the wall itself)
      else {
        lay.put(g.unit, ...[at(g.s)[0], g.foot, at(g.s)[1]], Math.atan2(n[0], n[1]));
        piece('wall3', g.s - g.w / 2, g.s + g.w / 2, 0.0, (g.foot + g.h - y0) / sy);                               // the strip over it
      }
      s = g.s + g.w / 2;
    }
    if (cap) edge('cap', 2.4, p, q, top, n);
  }
  // a unit of `len` m end to end along a line, stretched to come out even
  function edge(name, len, a, b, y, n, t = 1) {
    const [p, q] = start(a, b, n), L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.max(1, Math.round(L / len));
    for (let i = 0; i < k; i++) lay.stretch(name, [p[0] + (q[0] - p[0]) * i / k, p[1] + (q[1] - p[1]) * i / k], [p[0] + (q[0] - p[0]) * (i + 1) / k, p[1] + (q[1] - p[1]) * (i + 1) / k], y, y, n, n, t, { len });
  }
  const yawOf = (n) => Math.atan2(n[0], n[1]);
  const bay = (SE1 - SE0) / 21, laneTop = 8.83, padTop = 8.63;
  // (a door standing open or half: its frame alone here, the inside and the leaf are audrupaddock.js's)
  const gate = (open) => (open ? 'frame' : 'gate');

  // ---- the south east row, 21 garages: the lane's doors, the paddock's backs; its far end
  {
    const y = 4.23, lane = [], pad = [];
    for (let k = 0; k < 21; k++) {
      const c = W(SE0 + bay * (k + 0.5), PIT), num = 21 - k, gy = gAt(c, mPN) - 0.03;
      lane.push([bay * (k + 0.5), 5.0, 4.0, gate(o.open.se[num]), gy]);
      pad.push([bay * (k + 0.5), 5.0, H, k % 3 === 2 ? 'back1' : 'back0', undefined, true]);
      const cp = W(SE0 + bay * (k + 0.5), PAD), gp = gAt(cp, PN) - 0.03, a = W(SE0 + bay * (k + 0.5) + 0.42, PAD);
      lay.put(`n${num}`, a[0] + PN[0] * OUT, gp + 2.45, a[1] + PN[1] * OUT, yawOf(PN));
      if (jobs.late()) yield;
    }
    run(W(SE0, PIT), W(SE1 + OUT, PIT), mPN, y, laneTop, lane, { cap: false });
    run(W(SE0, PAD), W(SE1 + OUT, PAD), PN, 4.19, padTop, pad, { cap: false });
    for (const [r0, r1] of [[SE0, TWO0 - OUT], [TWO1 + OUT, SE1 + OUT]]) { edge('cap', 2.4, W(r0, PIT), W(r1, PIT), laneTop, mPN); edge('cap', 2.4, W(r0, PAD), W(r1, PAD), padTop, PN); }
    run(W(SE1, PIT - OUT), W(SE1, PAD + OUT), R, 4.21, (laneTop + padTop) / 2, [], { plain: true });
  }
  yield;
  // ---- the two storey block's upper floor: a band of windows under its white fascia, both sides, and its two ends
  {
    const up = (a, b, n, y0, top) => {
      const [p, q] = start(a, b, n), L = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.round(L / 3.05);
      for (let i = 0; i < k; i++) { const f = (t) => [p[0] + (q[0] - p[0]) * t / k, p[1] + (q[1] - p[1]) * t / k]; lay.stretch(i % 4 === 0 ? 'up0' : 'up1', f(i), f(i + 1), y0, y0, n, n, 1, { len: 3.05, sy: (top - y0) / 3.27 }); }
      edge('cap', 2.4, p, q, top, n);
    };
    up(W(TWO0 - OUT, PIT), W(TWO1 + OUT, PIT), mPN, laneTop - 0.02, 11.99); up(W(TWO0 - OUT, PAD), W(TWO1 + OUT, PAD), PN, padTop - 0.02, 11.85);
    for (const [r, n] of [[TWO0, mR], [TWO1, R]]) {
      const [p, q] = start(W(r, PIT - OUT), W(r, PAD + OUT), n), L = Math.hypot(q[0] - p[0], q[1] - p[1]), sy = 3.25 / 4.3, y0 = 8.66 - 0.31 * sy;
      for (let i = 0; i < 2; i++) { const f = (t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; lay.stretch(cropped(page, 'wall3', 0, L / 2, 0.31), f(i / 2), f((i + 1) / 2), y0, y0, n, n, 1, { len: L / 2, sy }); }
      edge('cap', 2.4, p, q, 11.92, n);
    }
  }
  yield;
  // ---- the low block north west of the tower: garage 22 standing open and 23 to the paddock, two doors to the lane
  {
    const [r0, r1] = B419, c = (r) => W(r, PAD), g22 = gAt(c(-3.4), PN) - 0.03, g23 = gAt(c(-11.6), PN) - 0.03, at = (r) => r - (r0 - OUT);
    run(W(r0 - OUT, PAD), W(r1, PAD), PN, 4.21, padTop, [[at(-3.4), 3.2, 3.4, 'mess', g22], [at(-11.6), 4.2, 3.6, 'gaten', g23]]);
    run(W(r0 - OUT, PIT), W(r1, PIT), mPN, 4.23, laneTop, [-13.0, -3.4].map((r) => [at(r), 5.0, 4.0, 'gate', gAt(W(r, PIT), mPN) - 0.03]));
    run(W(r0, PIT - OUT), W(r0, PAD + OUT), mR, 4.24, (laneTop + padTop) / 2, [], { plain: true });
    for (const [r, n] of [[-1.4, 22], [-9.1, 23]]) { const q = c(r); lay.put(`n${n}`, q[0] + PN[0] * OUT, g22 + 3.35, q[1] + PN[1] * OUT, yawOf(PN)); }
    for (const r of [0.2, 1.4]) { const q = c(r - 0.4); lay.put('ac', q[0], g22 + 2.2 + (r > 1 ? 0.05 : 0), q[1], yawOf(PN)); }
  }
  yield;
  // ---- the north west row along the bend: a door on each stretch to the lane, a garage's back on each to the paddock
  {
    let num = 24, door = 0;
    for (const s of o.nwPad) {
      const k = s.len > 13 ? 2 : 1, e = [s.a[0] + s.u[0] * s.len, s.a[1] + s.u[1] * s.len], gaps = [], y = gAt([s.a[0] + s.u[0] * s.len / 2, s.a[1] + s.u[1] * s.len / 2], s.n) - 0.02;
      const flip = start(s.a, e, s.n)[2];
      for (let j = k - 1; j >= 0; j--) {
        const f = (j + 0.5) / k;
        gaps.push([s.len * f, 5.0, H, j ? 'back0' : 'back1', undefined, true]);
        const m = s.len * f + (flip ? -0.42 : 0.42), q = [s.a[0] + s.u[0] * m, s.a[1] + s.u[1] * m];
        lay.put(`n${num++}`, q[0] + s.n[0] * OUT, y + 2.45, q[1] + s.n[1] * OUT, yawOf(s.n));
      }
      run(s.a, e, s.n, y, 8.44, gaps);
      if (jobs.late()) yield;
    }
    for (const s of o.nwPit) {
      const e = [s.a[0] + s.u[0] * s.len, s.a[1] + s.u[1] * s.len], c = [s.a[0] + s.u[0] * s.len / 2, s.a[1] + s.u[1] * s.len / 2], gy = gAt(c, s.n) - 0.03, gaps = [];
      if (s.len >= 4.5) { const small = s.len < 5.8, open = o.open.nw[++door]; gaps.push(small ? [s.len / 2, 4.2, 3.6, 'gaten', gy] : [s.len / 2, 5.0, 4.0, gate(open), gy]); }
      run(s.a, e, s.n, gy - 0.01, 8.66, gaps);
      if (jobs.late()) yield;
    }
    // its two ends
    const p = o.nwPad, q = o.nwPit, end = (a, b, toward) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); let n = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; if (n[0] * toward[0] + n[1] * toward[1] < 0) n = [-n[0], -n[1]]; run(a, b, n, gAt([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], n) - 0.02, 8.55, [], { plain: true }); };
    end(o.ends.near[0], o.ends.near[1], R); end(o.ends.far[0], o.ends.far[1], mR);
  }
  yield;

  // ---- the tower: squares round it, corner ones alike on both their faces; its roof and what stands on it
  {
    const c = W((TOWER.r0 + TOWER.r1) / 2, (TOWER.p0 + TOWER.p1) / 2), g0 = world.heightAt(c[0], c[1]) - 0.02, TOP = g0 + 5.2 + 2 * 4.35;
    const { r0, r1, p0, p1 } = TOWER, faces = [[W(r0, p1), W(r1, p1), PN], [W(r1, p1), W(r1, p0), R], [W(r1, p0), W(r0, p0), mPN], [W(r0, p0), W(r0, p1), mR]];
    // (a face is laid from its left as one stands before it; the squares' colours go on round the corner, which has one colour)
    const LOWROW = [['tb2', 'tw2', 'tb3', 'tw2'], ['tw2', 'tb2', 'tw2', 'tb2'], ['tb2', 'tw2', 'tb2', 'tw2'], ['tw2', 'tb2', 'tw2', 'tb3']];
    faces.forEach(([a, b, n], f) => {
      const [p, q] = start(a, b, n), at = (t) => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
      for (let k = 0; k < 4; k++) {
        const s = at(k / 4), e = at((k + 1) / 4);
        const put = (name, y) => lay.stretch(name, s, e, y, y, n, n, 1, { len: 3.25 });
        put(LOWROW[f][k], g0);
        for (let row = 1; row < 3; row++) put((k + row + f) % 2 ? `tw${(k + row + f) >> 1 & 1}` : `tb${(k + row + f) >> 1 & 1}`, g0 + 5.2 + (row - 1) * 4.35);
      }
      edge('coping', 2.0, a, b, TOP, n);
    });
    // roofs in strips of felt: a unit 4 by 4 m stretched to each strip
    const felt = (ra, rb, pa, pb, y) => {
      const nr = Math.round((rb - ra) / 4), np = Math.round((pb - pa) / 4), dr = (rb - ra) / nr, dp = (pb - pa) / np, k = dp / 4;
      for (let i = 0; i < nr; i++) for (let j = 0; j < np; j++) lay.stretch('felt', W(ra + dr * i, pa + dp * j), W(ra + dr * (i + 1), pa + dp * j), y, y, [PN[0] * -k, PN[1] * -k], [PN[0] * -k, PN[1] * -k], 1, { len: 4 });
    };
    felt(r0 + 0.1, r1 - 0.1, p1 - 0.1, p0 + 0.1, TOP - 0.10); felt(LOW[0], LOW[1], TOWER.p0, PIT + 0.05, laneTop + 0.03);
    const on = (name, r, q, yaw = 0, sy = 1) => { const w = W(r, q); lay.put(name, w[0], TOP - 0.10, w[1], o.YAW + yaw, 1, { sy }); };
    on('cooler', 4.6, -169.3); on('cooler', 4.6, -167.6, Math.PI); on('duct', 8.4, -168.4, 0.0); on('cooler', 11.9, -168.9, Math.PI / 2, 0.8); on('duct', 9.8, -163.6, Math.PI / 2, 0.8); on('mast', 5.6, -164.6); on('mast', 11.4, -165.6, 1); on('dish', 7.2, -160.2, 0.6); on('vent', 9.6, -159.8); on('vent', 4.2, -161.4); on('cooler', 12.0, -161.0, 0.1, 0.7);
    // the low block's front to the lane: glass from the knee up, three times 4 m; its flashing
    for (let i = 0; i < 3; i++) lay.stretch('front', W(LOW[1] - 4 * i, PIT), W(LOW[1] - 4 * (i + 1), PIT), 4.21, 4.21, mPN, mPN, 1, { len: 4 });
    edge('cap', 2.4, W(LOW[0], PIT), W(LOW[1], PIT), laneTop, mPN);
    for (let k = 0; k < 5; k++) { const q = W(r0 + 1.3 + k * 2.3, p1 + 0.65); lay.put('pot', q[0], world.heightAt(q[0], q[1]), q[1], o.YAW); }
  }
  // ---- the red stairs, along x from their foot by the paddock up to the roof terrace; the terrace's railings and band
  {
    const rm = TOWER.r0 - 0.12 - 0.75, a = W(rm, TOWER.p1 - 2.0), b = W(rm, TOWER.p1 - 2.0 - 12.1), g = world.heightAt(a[0], a[1]);
    lay.stretch('stairs', a, b, g, g, mR, mR, 1, { len: 12.1, sy: (padTop + 0.13 - g) / 4.44 });
    const Y = 0.12, rail = (p, q, y, n) => edge('rail', 2.0, p, q, y + Y, n);
    rail(W(B419[0], PAD), W(TOWER.r0 - 1.75, PAD), padTop, PN); rail(W(B419[0], PIT), W(B419[0], PAD), (padTop + laneTop) / 2, mR);
    rail(W(B419[0], PIT), W(TWO0 - 0.1, PIT), laneTop, mPN); rail(W(SE0 + 0.3, PAD), W(TWO0 - 0.1, PAD), padTop, PN);
    const out = (r) => { const q = W(r, PIT - OUT - 0.002); return q; };
    edge('band', 2.4, out(B419[0] - OUT), out(TWO0 - OUT), laneTop - 0.60, mPN);
  }
  yield;
  // ---- along the paddock the lamp posts; on the long roofs a vent here and there
  for (let k = 2; k <= 20; k += 2) { const q = W(SE0 + bay * k, PAD + 2.2); lay.put('lamp', q[0], world.heightAt(q[0], q[1]), q[1], yawOf(mPN)); }
  for (const [r, name] of [[20, 'vent'], [28, 'cooler'], [80, 'vent'], [93, 'vent'], [99, 'cooler'], [118, 'vent'], [131, 'vent'], [147, 'cooler'], [160, 'vent'], [176, 'vent'], [196, 'vent'], [205, 'cooler'], [-10, 'vent']]) { const q = W(r, -174.6); lay.put(name, q[0], 8.7, q[1], o.YAW, 1, { sy: name === 'cooler' ? 0.75 : 1 }); }
  return lay;
}
