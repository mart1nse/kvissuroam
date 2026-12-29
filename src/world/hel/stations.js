// Helsinki's railway platforms, what stands on them, and the trains and trams that stand still (tools/hel/platforms.py -> public/data/hel/platforms.json, the
// models tools/hel/blender/rolling.py); Riga's, and Tallinn's (tools/tln/platforms.py), where nothing stands still. A platform is drawn as what a car stands on: the same triangles, paved with a pale edge along the rails; its ends come down
// in a ramp, and from the tracks its edge stops a car. In squares of CELL m as the rails beside them (rails.js).
import { wetPaving } from '../wettop.js';
import * as THREE from 'three';
import { CITY, DATA, RIGA, TALLINN } from '../../city.js';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { askTiles, tiled, tilesReady, tileToSend, TILES } from '../tiles.js';
import { bakedCopies, bakedModels, bakeMat } from '../tln/bake.js';
import { lin, shape, squares, strip } from '../railkit.js';

const CELL = 160, GRID = 16;
const HIGH = 2.6, BODY = 1;               // m: a platform this far over the ground is a bridge over a street or a path, BODY thick, and what is on it stops nobody who passes under it
const PAVED = lin(0x9d989c), SLABS = lin(0xcfc9c4), FACE = lin(0xb3aca8), FACE_FOOT = lin(0x857e7d);
// (half of each car's length and width; the kinds of the file)
const STOCK = RIGA ? [['vend', 14.1, 1.42], ['vmid', 13, 1.42], ['eend', 9.8, 1.72], ['emid', 9.8, 1.72], ['tram', 15.7, 1.24], ['tatra', 7, 1.25], ['trolley', 9, 1.27], ['bus', 6, 1.27], ['cistern', 6, 1.5], ['hopper', 7.3, 1.58], ['gondola', 7, 1.5]]
  : [['endcar', 10.1, 1.6], ['middlecar', 8.6, 1.6], ['tram', 13.8, 1.22]];
// The trams and trains that stand still, [x, y, z, yaw, how much it climbs, kind]: src/world/lines.js draws them with the ones that drive (`&lines=0`: they are drawn here, as
// they were, from Helsinki's rolling.py or Riga's lines.py). A car meets them as ever, by STOCK's sizes
export const PARKED = [];
const DRAWN = typeof location !== 'undefined' && /[?&]lines=0/.test(location.search) ? [] : RIGA ? ['tram', 'tatra', 'vend', 'vmid', 'eend', 'emid'] : ['tram', 'endcar', 'middlecar'];
const COATS = RIGA ? [0x8a5a4a, 0x6f7a68, 0x9a9690, 0x5d6b7c, 0xb0a48c].map((c) => new THREE.Color(...lin(c))) : null;      // (Riga's goods wagons, each in one of these)
const THINGS = [['bench', 1.05, 0.42, 130], ['timetable', 1.4, 0.1, 160], ['clock', 0.1, 0.1, 190], ['lamp', 0.1, 0.1, 240]];

export function createStations(scene, world, { phone = false, shadows = true, when = null } = {}) {
  const NEAR = phone ? 200 : 330;
  let models = null, asked = false, there = false, top = null, edge = null;
  const cells = squares(scene, world, `${CITY} stations`, { size: CELL, near: NEAR, far: NEAR + 120, build, make: () => ({ paved: [], slabs: [], faces: [], stops: [], stock: STOCK.map(() => []), things: THINGS.map(() => []), ends: [], solid: false }) });

  // the platforms' triangles in one list, nine figures each, and which of them lie over a square of GRID m
  let T = null;
  const over = new Map();
  function* load() {
    let d;
    fetch(`${DATA}platforms.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { d = j; }, () => { d = null; });
    askTiles(['tarmac', 'slabs']);
    while (d === undefined || !tilesReady(['tarmac', 'slabs'])) yield 'wait';
    if (!d) return;
    for (const k of ['tarmac', 'slabs']) { const map = tileToSend(k); if (map) { jobs.sendNow(map); yield; } }
    let n = 0;
    for (const p of d.p) n += (p[3].length + p[4].length) / 3;
    T = new Float32Array(n * 9); n = 0;
    for (const p of d.p) { n = platform(p, n); if (jobs.late()) yield; }
    for (const [x, z, y, w, k, rise, coat = -1] of d.w) cells.at(x / 10, z / 10).stock[k].push([x / 10, y / 100, z / 10, -w / 1000, coat < 0 ? null : COATS[coat], 1, rise / 1000]);
    for (const [x, z, y, w, k] of d.o) cells.at(x / 10, z / 10).things[k].push([x / 10, y / 100, z / 10, -w / 1000]);
    for (const [x, z, y, w] of d.e) cells.at(x / 10, z / 10).ends.push([x / 10, y / 100, z / 10, -w / 1000]);
    for (const [x, z, y, w, k, rise] of DRAWN.length ? d.w : []) if (DRAWN.includes(STOCK[k][0])) PARKED.push([x / 10, y / 100, z / 10, -w / 1000, rise / 1000, STOCK[k][0]]);
    d = null;
    const box = [Infinity, -Infinity, Infinity, -Infinity];
    for (let i = 0; i < T.length; i += 3) { box[0] = Math.min(box[0], T[i]); box[1] = Math.max(box[1], T[i]); box[2] = Math.min(box[2], T[i + 2]); box[3] = Math.max(box[3], T[i + 2]); }
    world.addSlab({ x0: box[0], x1: box[1], z0: box[2], z1: box[3], at: height });
    models = yield* bakedModels(TALLINN ? '../hel/bake/rolling' : 'rolling');
    const mat = (kind) => { const m = tiled(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), kind); m.userData.shared = m.userData.pastel = true; return wetPaving(m); };
    top = mat('tarmac'); edge = mat('slabs');
    there = true;
    cells.again();
  }
  function platform([ox, oz, v, paved, slabs, faces, stops], n) {
    const X = (i) => ox / 10 + v[3 * i] / 100, Z = (i) => oz / 10 + v[3 * i + 1] / 100, Y = (i) => v[3 * i + 2] / 100;
    for (const [list, to] of [[paved, 'paved'], [slabs, 'slabs']]) for (let q = 0; q < list.length; q += 3, n++) {
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (let e = 0; e < 3; e++) { const i = list[q + e], x = X(i), z = Z(i); T[9 * n + 3 * e] = x; T[9 * n + 3 * e + 1] = Y(i); T[9 * n + 3 * e + 2] = z; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      for (let a = Math.floor(x0 / GRID); a <= Math.floor(x1 / GRID); a++) for (let b = Math.floor(z0 / GRID); b <= Math.floor(z1 / GRID); b++) { const k = a * 4096 + b, l = over.get(k); if (l) l.push(n); else over.set(k, [n]); }
      cells.at((x0 + x1) / 2, (z0 + z1) / 2)[to].push(n);
    }
    for (let q = 0; q < faces.length; q += 2) { const i = faces[q], j = faces[q + 1]; cells.at((X(i) + X(j)) / 2, (Z(i) + Z(j)) / 2).faces.push([X(i), Y(i), Z(i), X(j), Y(j), Z(j)]); }
    for (const [x, z, w, h, y] of stops) cells.at(x / 10, z / 10).stops.push({ x: x / 10, z: z / 10, yaw: Math.PI - w / 1000, hx: h / 10 + 0.05, hz: 0.2, top: y / 100, low: y / 100 - HIGH });          // (its -z side to the track)
    return n;
  }
  function height(x, z) {
    const l = over.get(Math.floor(x / GRID) * 4096 + Math.floor(z / GRID));
    if (l === undefined) return -Infinity;
    for (let k = 0; k < l.length; k++) {
      const q = 9 * l[k], ax = T[q], az = T[q + 2], bx = T[q + 3] - ax, bz = T[q + 5] - az, cx = T[q + 6] - ax, cz = T[q + 8] - az, D = bx * cz - cx * bz, px = x - ax, pz = z - az, u = (px * cz - cx * pz) / D, v = (bx * pz - px * bz) / D;
      if (u >= -0.002 && v >= -0.002 && u + v <= 1.002) return T[q + 1] + u * (T[q + 4] - T[q + 1]) + v * (T[q + 7] - T[q + 1]);
    }
    return -Infinity;
  }

  // (a slow noise of the place, for the paving's shade)
  const blot = (x, z) => 0.93 + 0.05 * Math.sin(x * 0.31 + 1.7 * Math.sin(z * 0.13)) + 0.045 * Math.sin(z * 0.47 + 1.3 * Math.sin(x * 0.21));
  function flat(list, S, col, m) {
    const at = new Map();
    for (const n of list) for (let e = 0; e < 3; e++) {
      const q = 9 * n + 3 * e, x = T[q], y = T[q + 1], z = T[q + 2], k = `${x},${z}`;
      let i = at.get(k);
      if (i === undefined) { const b = blot(x, z); at.set(k, i = S.add(x, y, z, 0, 1, 0, col[0] * b, col[1] * b, col[2] * b, x / m, z / m)); }
      S.i.push(i);
    }
  }
  function face([x0, y0, z0, x1, y1, z1], S) {
    // (the track lies to the right of the way from the first to the second; over a street its wall ends where the platform's underside is)
    const foot = (x, y, z) => { const g = world.heightAt(x, z); return y - g > HIGH ? y - BODY : g - 0.3; };
    const L = Math.sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2) || 1, nx = -(z1 - z0) / L, nz = (x1 - x0) / L, g0 = foot(x0 + nx * 0.4, y0, z0 + nz * 0.4), g1 = foot(x1 + nx * 0.4, y1, z1 + nz * 0.4), k = S.n;
    if (y0 - g0 < 0.32 && y1 - g1 < 0.32) return;
    // (its lip, a hand high and standing 6 cm out, then the wall in its shade)
    const P = (x, y, z, o, n, c) => S.add(x + nx * o, y, z + nz * o, nx * n, 1 - Math.abs(n), nz * n, ...c);
    P(x0, y0, z0, 0, 0, SLABS); P(x1, y1, z1, 0, 0, SLABS); P(x1, y1, z1, 0.06, 0, SLABS); P(x0, y0, z0, 0.06, 0, SLABS);
    P(x0, y0, z0, 0.06, 1, SLABS); P(x1, y1, z1, 0.06, 1, SLABS); P(x1, y1 - 0.14, z1, 0.06, 1, FACE); P(x0, y0 - 0.14, z0, 0.06, 1, FACE);
    P(x0, y0 - 0.13, z0, 0, 1, FACE_FOOT); P(x1, y1 - 0.13, z1, 0, 1, FACE_FOOT); P(x1, g1, z1, 0, 1, FACE_FOOT); P(x0, g0, z0, 0, 1, FACE_FOOT);
    for (const o of [0, 4, 8]) S.i.push(k + o, k + o + 1, k + o + 2, k + o, k + o + 2, k + o + 3);
  }
  // the underside of the triangles that lie high over the ground, and a side for each edge of theirs that is the platform's own (counted by its ends' places)
  function under(list, S) {
    const open = new Map(), key = (q) => `${T[q]},${T[q + 2]}`;
    for (const n of list) {
      const q = 9 * n;
      for (let e = 0; e < 3; e++) { const a = q + 3 * e, b = q + 3 * ((e + 1) % 3), ab = key(a), cd = key(b), k = ab < cd ? ab + cd : cd + ab; open.set(k, (open.get(k) || 0) + 1); }
    }
    for (const n of list) {
      const q = 9 * n, x = (T[q] + T[q + 3] + T[q + 6]) / 3, y = (T[q + 1] + T[q + 4] + T[q + 7]) / 3, z = (T[q + 2] + T[q + 5] + T[q + 8]) / 3;
      let k = S.n, high = false;
      for (let e = 0; e < 4 && !high; e++) high = e === 3 ? y - world.heightAt(x, z) > HIGH : T[q + 3 * e + 1] - world.heightAt(T[q + 3 * e], T[q + 3 * e + 2]) > HIGH;
      if (!high) continue;
      for (let e = 0; e < 3; e++) S.add(T[q + 3 * e], T[q + 3 * e + 1] - BODY, T[q + 3 * e + 2], 0, -1, 0, ...FACE_FOOT);
      S.i.push(k, k + 2, k + 1);
      for (let e = 0; e < 3; e++) {
        const a = q + 3 * e, b = q + 3 * ((e + 1) % 3), ab = key(a), cd = key(b);
        if (open.get(ab < cd ? ab + cd : cd + ab) !== 1) continue;
        const dx = T[b] - T[a], dz = T[b + 2] - T[a + 2], L = Math.sqrt(dx * dx + dz * dz) || 1, w = (x - T[a]) * -dz + (z - T[a + 2]) * dx > 0 ? -1 : 1, nx = -dz / L * w, nz = dx / L * w;
        k = S.n;
        for (const [p, down] of [[a, 0], [b, 0], [b, BODY], [a, BODY]]) S.add(T[p] - nx * 0.01, T[p + 1] - down, T[p + 2] - nz * 0.01, nx, 0, nz, ...FACE_FOOT);
        if (w < 0) S.i.push(k, k + 1, k + 2, k, k + 2, k + 3); else S.i.push(k, k + 2, k + 1, k, k + 3, k + 2);
      }
    }
  }
  // is what stands there, `along` m to both sides along its yaw, over such a street
  const above = ([x, y, z, yaw], along) => { for (const o of [0, -along, along, -along / 2, along / 2]) if (y - world.heightAt(x + Math.cos(yaw) * o, z - Math.sin(yaw) * o) > HIGH) return true; return false; };

  function* build(c) {
    const group = still(new THREE.Group()), { x0, z0 } = c;
    group.name = `${CITY} stations`;
    const paved = strip(), slabs = strip(), faces = strip();
    flat(c.paved, paved, PAVED, TILES.tarmac.m); if (jobs.late()) yield;
    flat(c.slabs, slabs, SLABS, TILES.slabs.m); if (jobs.late()) yield;
    for (const f of c.faces) { face(f, faces); if (jobs.late()) yield; }
    under(c.paved.concat(c.slabs), faces); if (jobs.late()) yield;
    yield;
    for (const [S, mat, within] of [[paved, top, NEAR + 60], [slabs, edge, NEAR + 60], [faces, bakeMat('concrete'), phone ? 110 : 200]]) {
      if (!S.i.length) continue;
      const m = new THREE.Mesh(shape(S, x0, z0, S !== faces), mat);
      m.position.set(x0, 0, z0); m.receiveShadow = shadows; m.userData.within = within; m.userData.ahead = true; m.name = `${CITY} platforms`;
      group.add(m); yield;
    }
    if (models) {
      STOCK.forEach(([name], k) => {
        if (!c.stock[k].length || DRAWN.includes(name)) return;
        const near = phone ? 32 : 65, fine = bakedCopies(models[name], c.stock[k], { shadows, within: near, name }), far = bakedCopies(models[`${name}far`], c.stock[k], { shadows, beyond: near, within: NEAR + 40, name });
        for (const im of far) im.boundingSphere = fine[0].boundingSphere.clone();              // (one ball for both, so one of the two is always drawn)
        for (const im of [...fine, ...far]) group.add(im);
      });
      yield;
      THINGS.forEach(([name, , , within], k) => { if (c.things[k].length) for (const im of bakedCopies(models[name], c.things[k], { shadows, within: phone ? within * 0.5 : within, name })) group.add(im); });
      if (c.ends.length) for (const im of bakedCopies(models.buffer, c.ends, { shadows, within: phone ? 80 : 170, name: 'buffer' })) group.add(im);
    }
    if (!c.solid) {
      c.solid = true;
      if (c.stops.length) world.addLedges(c.stops);
      const list = [];
      for (const [all, kinds] of [[c.stock, STOCK], [c.things, THINGS]]) all.forEach((l, k) => { for (const q of l) { if (RIGA && lies(q[0], q[1], q[2], q[3], kinds[k])) continue; const b = { x: q[0], z: q[2], yaw: q[3], hx: kinds[k][1], hz: kinds[k][2] }; if (above(q, b.hx)) b.low = q[1] - BODY; list.push(b); } });
      for (const [x, , z, yaw] of c.ends) list.push({ x: x + Math.cos(yaw) * 0.5, z: z - Math.sin(yaw) * 0.5, yaw, hx: 1.1, hz: 1.25 });
      yield;
      if (list.length) yield* world.addSolidsSteps(list);      // (27 ms in one go by Helsinki's station)
    }
    return group;
  }

  // What stands under a street's bridge stops a car down there alone (a box has no height of its own: it would stand on the bridge too)
  function lies(x, y, z, yaw, [, hx, hz]) {
    const c = Math.cos(yaw), s = -Math.sin(yaw);
    let up = false;
    for (let a = -1; a <= 1; a += 0.5) up ||= world.topAt(x + c * hx * a, z + s * hx * a, 1) > y + 2.5;
    if (up) world.addPiers([[x, z, -s, c, hx, y + 2.6, hz, 0]]);        // (a pier's wide way is along it, its top holds a car on the ground alone)
    return up;
  }

  return {
    update(car) {
      if (!car) return;
      if (!asked && (!when || when(car.x, car.z))) { asked = true; jobs.add(function* () { yield* load(); }, `${CITY} stations`); }
      if (there) cells.update(car);
    },
    info: () => cells.info(),
  };
}
