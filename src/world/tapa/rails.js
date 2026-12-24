// Tapa's railway (tools/tapa/rails.py -> public/data/tapa/rails.json, OpenStreetMap's tracks; Martin, 23 Dec 2026: the station and its yard on the
// list of what the town is to have): the beds with their sleepers, the rails, the masts and portals of the wire of 2024, the goods wagons on the sidings
// and the half barriers where a street goes over (tools/tapa/blender/rails.py). In squares of CELL m that come as the car comes near and go
// when it has left, a piece a kind each: the beds one see-through strip with one painted picture for the whole town (concrete sleepers on
// the main lines, old wooden ones with grass between on the sidings; the rails painted in it too, for afar), the rails themselves only near.
// A car meets the masts' feet, the wagons and the barriers' posts; rails and beds are for the eye, and flat where a road or a path goes over.
import * as THREE from 'three';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { bakedCopies, bakedModels, bakeMat } from '../tln/bake.js';
import { cardOnly } from '../cardonly.js';
import { bedPicture, CLAY, FOOT, RUBBER, RUST, shape, STEEL, strip, ZINC, ZINC_DARK } from '../railkit.js';
import { createYards, YARDS } from './yards.js';

const CELL = 160, STEP = 4, GAUGE = 0.76, HALF = 1.8;         // (a rail's middle and a bed's edge from the track's middle)
const HEAD = 0.17, WIRE = 5.6, HUNG = 7.05;                   // (a rail's top, the contact wire and the one that carries it over the ground)
const PAINTS = [[0x77706c, 0x5d6a70, 0x8a5a4a], [0xc9c5be, 0x9fb0a6, 0xb9a98c], [0x7f6257, 0x5f6b74, 0x8a7a5c]];       // (a tank's, a hopper's, an open wagon's)
const WAGONS = ['cistern', 'hopper', 'gondola', 'endcar', 'middlecar'], LONG = [6.1, 7.4, 7.05, 10.2, 8.9];      // (the last two: the electric train at the platform)
const TRAIN = 3, NUMBERS = ['n1401', 'n1404'];               // (its cars are drawn one by one: tools/tapa/blender/elron.py)

export function createRails(scene, world, { phone = false, shadows = true } = {}) {
  const NEAR = phone ? 210 : 340, FAR = NEAR + 120;
  let R = null, asked = false, tex = null, models = null, train = null, last = '', _bed = null, _wire = null;
  const yards = YARDS ? createYards(scene, world, { phone, shadows }) : null;          // (what is parked on the big yards south of the town)
  const cells = new Map();                                       // 'i_j' -> { runs, masts, wires, wagons, bars, group, built }
  const cell = (x, z) => {
    const k = `${Math.floor(x / CELL)}_${Math.floor(z / CELL)}`;
    let c = cells.get(k);
    if (!c) cells.set(k, c = { i: Math.floor(x / CELL), j: Math.floor(z / CELL), runs: [], masts: [], wires: [], wagons: WAGONS.map(() => []), bars: [], built: false, group: null });
    return c;
  };

  // which square has what: a track's steps of 4 m by their middles, the rest by its place; and what stops a car, all of it at once
  function* sort(d) {
    const solids = [];
    R = { tracks: [], over: d.x.map(([x, z, w, road]) => ({ x: x / 10, z: z / 10, w: w / 10, road })) };
    for (const t of d.t) {
      const n = (t.length - 1) / 2, x = new Float64Array(n), z = new Float64Array(n), s = new Float64Array(n);
      let a = 0, b = 0;
      for (let i = 0; i < n; i++) { a += t[1 + 2 * i]; b += t[2 + 2 * i]; x[i] = a / 10; z[i] = b / 10; s[i] = i ? s[i - 1] + Math.sqrt((x[i] - x[i - 1]) ** 2 + (z[i] - z[i - 1]) ** 2) : 0; }
      const T = { kind: t[0], x, z, s, long: s[n - 1], flat: [] }, m = Math.max(1, Math.ceil(T.long / STEP));
      // (where a road or a path goes over it)
      for (const o of R.over) for (let i = 0; i + 1 < n; i++) {
        const ux = x[i + 1] - x[i], uz = z[i + 1] - z[i], L = s[i + 1] - s[i], q = Math.max(0, Math.min(1, ((o.x - x[i]) * ux + (o.z - z[i]) * uz) / (L * L || 1)));
        if ((x[i] + ux * q - o.x) ** 2 + (z[i] + uz * q - o.z) ** 2 < 2.2) { T.flat.push({ at: s[i] + L * q, w: o.w, road: o.road }); break; }
      }
      R.tracks.push(T);
      let run = null, i = 0;
      for (let k = 0; k < m; k++) {
        const q = Math.min(T.long, (k + 0.5) * STEP);
        while (i + 2 < n && s[i + 1] < q) i++;
        const f = (q - s[i]) / (s[i + 1] - s[i] || 1), c = cell(x[i] + (x[i + 1] - x[i]) * f, z[i] + (z[i + 1] - z[i]) * f);
        if (!run || run.c !== c) c.runs.push(run = { c, T, a: k * STEP, b: 0 });
        run.b = Math.min(T.long, (k + 1) * STEP);
      }
      if (jobs.late()) yield;
    }
    for (const [x, z, w, lo, hi, own] of d.m) {
      const M = { x: x / 10, z: z / 10, w: w / 1000, lo: lo / 10, hi: hi === null ? null : hi / 10, own: own.map((o) => o / 10) }, nx = -Math.sin(M.w), nz = Math.cos(M.w);
      cell(M.x, M.z).masts.push(M);
      for (const o of M.hi === null ? [M.lo] : [M.lo, M.hi]) solids.push({ x: M.x + nx * o, z: M.z + nz * o, yaw: -M.w, hx: 0.22, hz: 0.22 });
    }
    for (const [x, z, a, b] of d.c) cell((x + a / 2) / 10, (z + b / 2) / 10).wires.push([x / 10, z / 10, (x + a) / 10, (z + b) / 10]);
    let cars = 0;                                                // (a train is four cars, one after another in the list)
    for (const [x, z, w, k] of d.w) { cell(x / 10, z / 10).wagons[k].push([x / 10, z / 10, w / 1000, k >= TRAIN ? cars++ >> 2 : 0]); solids.push({ x: x / 10, z: z / 10, yaw: -w / 1000, hx: LONG[k], hz: 1.55 }); }
    for (const [x, z, w] of d.b) { cell(x / 10, z / 10).bars.push([x / 10, z / 10, w / 1000]); solids.push({ x: x / 10, z: z / 10, yaw: -w / 1000, hx: 0.3, hz: 0.45 }); }
    yield* world.addSolidsSteps(solids);
  }

  function* load() {
    let d;
    fetch('/data/tapa/rails.json').then((r) => (r.ok ? r.json() : null)).then((j) => { d = j; }, () => { d = null; });
    while (d === undefined) yield 'wait';
    if (!d) return;
    models = yield* bakedModels('tapa-wagons');
    yield* sort(d);
    tex = yield* bedPicture(phone ? 256 : 512);
    last = '';
  }

  const drop = (c) => {
    scene.remove(c.group);
    c.group.traverse((o) => { if (o.isInstancedMesh) o.dispose(); else if (o.geometry) o.geometry.dispose(); });
    c.group = null; c.built = false;
  };

  return {
    // (every frame: a car somewhere else costs one comparison, one here a look at its square's neighbours when it goes into another 20 m)
    update(car) {
      if (!car || car.x < 10900) { if (last && R) { if (yards && car) yards.update(car); for (const c of cells.values()) if (c.group) drop(c); last = ''; } return; }
      if (yards) yards.update(car);
      if (!asked) { asked = true; jobs.add(function* () { yield* load(); }, 'tapa rails'); }
      if (!tex) return;
      const here = Math.floor(car.x / 20) * 4096 + Math.floor(car.z / 20);
      if (here === last && !this.missing) return;
      last = here; this.missing = false;
      const r = Math.ceil(FAR / CELL) + 1, ci = Math.floor(car.x / CELL), cj = Math.floor(car.z / CELL);
      for (let i = ci - r; i <= ci + r; i++) for (let j = cj - r; j <= cj + r; j++) {
        const c = cells.get(`${i}_${j}`);
        if (!c) continue;
        const dx = Math.max(0, i * CELL - car.x, car.x - (i + 1) * CELL), dz = Math.max(0, j * CELL - car.z, car.z - (j + 1) * CELL), far = dx * dx + dz * dz;
        if (c.group && far > FAR * FAR) drop(c);
        else if (!c.built && far < NEAR * NEAR) {
          // (its ground must be the real one, at its four corners)
          const x = i * CELL, z = j * CELL;
          if (!(world.ready(x, z) && world.ready(x + CELL, z) && world.ready(x, z + CELL) && world.ready(x + CELL, z + CELL))) { this.missing = true; continue; }
          c.built = true;
          jobs.add(function* () { yield* build(c); }, 'tapa rails');
        }
      }
    },
    missing: false,
    info: () => ({ cells: cells.size, built: [...cells.values()].filter((c) => c.group).length, yards: yards && yards.info() }),
  };

  function* build(c) {
    const group = still(new THREE.Group());
    group.name = 'tapa rails';
    const bed = strip(), iron = strip(), poles = strip(), wire = [];
    for (const run of c.runs) { lay(run, bed, iron); if (jobs.late()) yield; }
    for (const m of c.masts) { support(m, poles); if (jobs.late()) yield; }
    for (const w of c.wires) hang(w, wire);
    yield;
    const x0 = (c.i + 0.5) * CELL, z0 = (c.j + 0.5) * CELL;
    if (bed.i.length) {
      const m = new THREE.Mesh(shape(bed, x0, z0, true), bedMat());
      m.receiveShadow = shadows; group.add(put(m, x0, z0, phone ? 200 : 320)); yield;
    }
    if (iron.i.length) { const m = new THREE.Mesh(shape(iron, x0, z0), bakeMat('paint')); m.receiveShadow = shadows; group.add(put(m, x0, z0, phone ? 45 : 100)); yield; }
    if (poles.i.length) { const m = new THREE.Mesh(shape(poles, x0, z0), bakeMat('paint')); m.castShadow = shadows; group.add(put(m, x0, z0, phone ? 200 : 330)); yield; }
    if (wire.length) {
      const g = new THREE.BufferGeometry(), p = new Float32Array(wire.length);
      for (let i = 0; i < p.length; i += 3) { p[i] = wire[i] - x0; p[i + 1] = wire[i + 1]; p[i + 2] = wire[i + 2] - z0; }
      g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.computeBoundingSphere(); cardOnly(g);
      group.add(put(new THREE.LineSegments(g, wireMat()), x0, z0, phone ? 120 : 200));
    }
    if (models) {
      WAGONS.forEach((name, k) => {
        if (!c.wagons[k].length || k >= TRAIN) return;
        const list = c.wagons[k].map(([x, z, w], i) => [x, world.heightAt(x, z) + HEAD, z, -w, new THREE.Color(PAINTS[k] ? PAINTS[k][(Math.abs(Math.round(x * 0.37 + z)) + (i % 5 === 3)) % 3] : 0xffffff)]);
        const near = phone ? 30 : 60, fine = bakedCopies(models[name], list, { shadows, within: near, name }), far = bakedCopies(models[`${name}far`], list, { shadows, beyond: near, within: NEAR, name });
        for (const im of far) im.boundingSphere = fine[0].boundingSphere.clone();              // (one ball for both, so one of the two is always drawn)
        for (const im of [...fine, ...far]) group.add(im);
      });
      if (c.bars.length) for (const im of bakedCopies(models.barrier, c.bars.map(([x, z, w]) => [x, world.heightAt(x, z), z, -w]), { shadows, within: 220, name: 'half barrier' })) group.add(im);
    }
    if (c.wagons[TRAIN].length || c.wagons[TRAIN + 1].length) yield* platform(c, group);
    scene.add(group);
    c.group = group;
  }

  // the orange train (Martin, 24 Dec 2026: "perhaps some more detail on the elron tapa train"): each car by itself, so that only the one or two the
  // camera stands by are the fine ones; the simple form is what casts the shadow, near too
  function* platform(c, group) {
    if (!train) train = yield* bakedModels('tapa-train');
    if (!train) return;
    const near = phone ? 18 : 42;
    for (const k of [TRAIN, TRAIN + 1]) for (const [x, z, w, n] of c.wagons[k]) {
      const at = [[x, world.heightAt(x, z) + HEAD, z, -w]], name = WAGONS[k];
      const fine = [...bakedCopies(train[name], at, { within: near, name }), ...(k === TRAIN ? bakedCopies(train[NUMBERS[n % 2]], at, { within: near, name }) : [])];
      const far = bakedCopies(train[`${name}far`], at, { shadows, beyond: near, within: NEAR, name });
      for (const im of far) im.userData.casts = true;
      for (const im of [...fine, ...far]) { im.boundingSphere = fine[0].boundingSphere.clone(); group.add(im); }
      yield;
    }
  }

  function put(m, x, z, within) { m.position.set(x, 0, z); m.userData.within = within; m.userData.ahead = true; m.name = 'tapa rails'; return m; }

  function bedMat() {
    if (!_bed) { _bed = new THREE.MeshLambertMaterial({ map: tex, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); _bed.userData.shared = true; }
    return _bed;
  }
  function wireMat() { if (!_wire) { _wire = new THREE.LineBasicMaterial({ color: 0x4c4a58, transparent: true, opacity: 0.7 }); _wire.userData.shared = true; } return _wire; }

  // one length of a track: its bed (the picture's left half a main line's, its right half a siding's), its two rails, slabs where a road goes over
  function lay({ T, a, b }, bed, iron) {
    const at = [];                                               // (where along it a cross-section stands: every step, and a crossing's two edges)
    for (let s = a; s < b - 0.01; s += STEP) at.push(s);
    at.push(b);
    for (const f of T.flat) for (const s of [f.at - f.w - 1.5, f.at - f.w, f.at + f.w, f.at + f.w + 1.5]) if (s > a + 0.05 && s < b - 0.05) at.push(s);
    at.sort((p, q) => p - q);
    const u0 = (T.kind & 3) === 1 ? 0.004 : 0.504, uw = 0.492;
    let i = 0, had = null;
    for (let k = 0; k < at.length; k++) {
      const s = at[k];
      while (i + 2 < T.s.length && T.s[i + 1] < s) i++;
      const L = T.s[i + 1] - T.s[i] || 1, f = (s - T.s[i]) / L, x = T.x[i] + (T.x[i + 1] - T.x[i]) * f, z = T.z[i] + (T.z[i + 1] - T.z[i]) * f, tx = (T.x[i + 1] - T.x[i]) / L, tz = (T.z[i + 1] - T.z[i]) / L, nx = -tz, nz = tx;
      // (the ground under each rail, evened along the track: it has the map's 2 m grid in it)
      let l = 0, r = 0;
      for (let q = -1; q <= 1; q++) { l += world.heightAt(x + tx * 2 * q - nx * GAUGE, z + tz * 2 * q - nz * GAUGE) / 3; r += world.heightAt(x + tx * 2 * q + nx * GAUGE, z + tz * 2 * q + nz * GAUGE) / 3; }
      let over = 0;                                              // (1 on a crossing, 0 from 1.5 m off it)
      for (const c of T.flat) over = Math.max(over, Math.min(1, Math.max(0, 1 - (Math.abs(s - c.at) - c.w) / 1.5)));
      const h = (l + r) / 2, slope = (r - l) / (2 * GAUGE), y = (o, up) => h + slope * o + up;
      const now = { over, bed: bed.n, iron: iron.n };
      const lift = 0.07 * (1 - over), v = s / 4.8, shade = 1;
      for (const [o, up] of [[-HALF, -0.05], [-1.35, lift], [1.35, lift], [HALF, -0.05]]) bed.add(x + nx * o, y(o, up), z + nz * o, 0, 1, 0, shade, shade, shade, u0 + uw * (o + HALF) / (2 * HALF), v);
      for (const o of [-GAUGE, GAUGE]) {
        const top = over * 0.018 + (1 - over) * HEAD, foot = -0.04;
        for (const [d, up, n, c] of [[-0.036, foot, -1, RUST], [-0.036, top, -1, RUST], [-0.036, top, 0, STEEL], [0.036, top, 0, STEEL], [0.036, top, 1, RUST], [0.036, foot, 1, RUST]]) iron.add(x + nx * (o + d), y(o, up), z + nz * (o + d), n ? nx * n : 0, n ? 0 : 1, n ? nz * n : 0, ...c);
      }
      if (had) {
        const p = had.bed, q = now.bed;
        if (!(had.over === 1 && over === 1)) for (let e = 0; e < 3; e++) bed.i.push(p + e, p + e + 1, q + e, p + e + 1, q + e + 1, q + e);
        for (let e = 0; e < 2; e++) for (const g of [0, 2, 4]) { const m = had.iron + e * 6 + g, w = now.iron + e * 6 + g; iron.i.push(m, m + 1, w, m + 1, w + 1, w); }
      }
      had = now;
    }
    // the slabs of a road's crossing: rubber between the rails and beside them, each 1.2 m long, laid flush
    for (const c of T.flat) {
      if (!c.road || c.at < a || c.at >= b) continue;
      let j = 0;
      while (j + 2 < T.s.length && T.s[j + 1] < c.at) j++;
      const L = T.s[j + 1] - T.s[j] || 1, tx = (T.x[j + 1] - T.x[j]) / L, tz = (T.z[j + 1] - T.z[j]) / L, x = T.x[j] + tx * (c.at - T.s[j]), z = T.z[j] + tz * (c.at - T.s[j]), n = Math.round(2 * c.w / 1.2);
      for (let k = 0; k < n; k++) for (const [o0, o1] of [[-1.34, -0.82], [-0.69, -0.01], [0.01, 0.69], [0.82, 1.34]]) {
        const s0 = -c.w + 2 * c.w * k / n + 0.015, s1 = -c.w + 2 * c.w * (k + 1) / n - 0.015, g = iron.n, q = 0.9 + 0.16 * (((k * 7 + Math.round(o0 * 9)) % 5 + 5) % 5) / 4;
        for (const [s, o] of [[s0, o0], [s1, o0], [s1, o1], [s0, o1]]) { const px = x + tx * s - tz * o, pz = z + tz * s + tx * o; iron.add(px, world.heightAt(px, pz) + 0.022, pz, 0, 1, 0, RUBBER[0] * q, RUBBER[1] * q, RUBBER[2] * q); }
        iron.i.push(g, g + 2, g + 1, g, g + 3, g + 2);
      }
    }
  }

  // a mast with its arm, or a portal over some tracks with a post at each
  function support({ x, z, w, lo, hi, own }, S) {
    const tx = Math.cos(w), tz = Math.sin(w), nx = -tz, nz = tx, P = (o, y, along = 0) => [x + nx * o + tx * along, y, z + nz * o + tz * along], G = (o) => world.heightAt(x + nx * o, z + nz * o);
    const y0 = own.reduce((s, o) => s + G(o), 0) / own.length + HEAD, bar = (a, b, t, c) => S.bar(a, b, t, c);
    const mast = (o, top) => { const g = G(o); bar(P(o, g - 0.6), P(o, g + 0.28), 0.36, FOOT); bar(P(o, g + 0.2, -0.09), P(o, top, -0.09), 0.035, ZINC); bar(P(o, g + 0.2, 0.09), P(o, top, 0.09), 0.035, ZINC); bar(P(o, g + 0.2), P(o, top), 0.075, ZINC_DARK); };
    // (an arm from the post at o to the track at q: the level pipe that carries the hung wire, the slanted one under it, the short one that holds the wire over the rails)
    const arm = (o, q) => {
      const s = Math.sign(q - o) || 1, e = q + s * 0.1, u = (y) => y0 + y;
      bar(P(o + s * 0.1, u(HUNG - 0.05)), P(o + s * 0.45, u(HUNG - 0.05)), 0.055, CLAY); bar(P(o + s * 0.45, u(HUNG - 0.05)), P(e, u(HUNG)), 0.024, ZINC);
      bar(P(o + s * 0.1, u(5.95)), P(o + s * 0.45, u(6.05)), 0.055, CLAY); bar(P(o + s * 0.45, u(6.05)), P(q - s * 0.25, u(HUNG - 0.06)), 0.024, ZINC);
      const m = o + (q - o) * 0.5; bar(P(m, u(6.05 + (HUNG - 6.1) * 0.42)), P(q + s * 0.55, u(6.0)), 0.018, ZINC); bar(P(q + s * 0.55, u(6.0)), P(q, u(WIRE + 0.03)), 0.013, ZINC_DARK);
    };
    if (hi === null) { mast(lo, y0 + 7.9); arm(lo, own[0]); return; }
    const top = y0 + 8.7, low = top - 0.62, n = Math.max(4, Math.round((hi - lo) / 1.3));
    mast(lo, top + 0.1); mast(hi, top + 0.1);
    for (const e of [-0.2, 0.2]) { bar(P(lo, top, e), P(hi, top, e), 0.03, ZINC); bar(P(lo, low, e), P(hi, low, e), 0.03, ZINC); }
    for (let i = 0; i < n; i++) { const a = lo + (hi - lo) * i / n, b = lo + (hi - lo) * (i + 1) / n, e = i % 2 ? 0.2 : -0.2; bar(P(a, i % 2 ? top : low, e), P(b, i % 2 ? low : top, -e), 0.018, ZINC_DARK); }
    for (const q of own) { const o = q + (q - lo > hi - q ? -1 : 1) * 1.9; bar(P(o, low), P(o, y0 + 5.7), 0.05, ZINC); arm(o, q); }
  }

  // the wire between two supports: the one over the rails, the one it hangs from, five thin ones between them
  function hang([x0, z0, x1, z1], out) {
    const a = world.heightAt(x0, z0) + HEAD, b = world.heightAt(x1, z1) + HEAD, L = Math.sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2), sag = Math.min(1.15, L * L / 3000), at = (f, y) => [x0 + (x1 - x0) * f, a + (b - a) * f + y, z0 + (z1 - z0) * f], up = (f) => HUNG - sag * 4 * f * (1 - f);
    out.push(...at(0, WIRE), ...at(1, WIRE));
    for (let i = 0; i < 6; i++) out.push(...at(i / 6, up(i / 6)), ...at((i + 1) / 6, up((i + 1) / 6)));
    for (let i = 1; i < 6; i++) out.push(...at(i / 6, up(i / 6)), ...at(i / 6, WIRE));
  }
}
