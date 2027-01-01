// Parked cars and standing buses (Martin, 18 Nov): every parked car in the city is one of the game's own
// car models, and all of them can be shoved. Drive into one and it slides away as a flat rigid body with
// its handbrake on, scrubbing to a stop; it knocks on into its neighbours, stops against walls and trees,
// and stays where it ended up for the browser session (like the BMW on Jänese tänav, janese.js).
//
// To keep a car park of fifty from costing fifty full models, each model is built once and shared:
//  - near the camera a parked car is drawn with the model's own geometry and materials (one merged mesh),
//  - further away with a simplified copy of it (a few thousand triangles, one material, one draw call)
//    whose paint colour is a uniform, so every colour shares the same geometry.
import * as THREE from 'three';
import { fadeInto } from '../reflect.js';
import { buildCarModel, legendReady, buildParkedInWorker, buildCarInWorker, unpackPicture, thinInWorker, carWorkerWorks } from '../cars/models/index.js';
import { takeParts, takePartsSteps, mergeNearSteps, bakeLodFront, bakeLodBack, thin, lowLod, unpackParked, simplifierReady } from './parkedbake.js';
import { LEGENDS } from '../cars/models/legends.js';
import { PARKED_OPTS as OPTS, PHONE_TRIS, PHONE_LOW, farName, unpackFar } from './parkedfar.js';
import { jobs } from '../jobs.js';
import { warm } from '../warm.js';
import { flying } from '../flying.js';
import { asSeen, lensOn } from '../longlens.js';
import { CEED_GREEN } from '../cars/models/ceed.js';
import { CARS } from '../cars/specs.js';
import { createTrack } from '../race/race.js';
import { PARKING, rnd } from '../race/landmarks.js';
import { still, stir, haze } from '../still.js';
import { gone } from './cardonly.js';
import { CITY, TALLINN, PARNU, RAPLA, HML, HEL, RIGA } from '../city.js';
import { parts } from '../cities/parts.js';
import { onTopOf } from '../cars/tops.js';
import { piece } from '../cars/carshadow.js';

// ---------------------------------------------------------------- what stands where
// paint: colour, and solid (not metallic) for the plain whites
const PAINT = {
  white: [0xe8e9e8, true], black: [0x0b0b0d], silver: [0xb3b7bc], grey: [0x3a3d42], bronze: [0x86704f],
  blue: [0x1d3c6e], red: [0x5a0f15], cyan: [0x1fa9cf], lilac: [0x50294e],
  bmwred: [0xa60f18], beige: [0xcbb88f, true],  // the bright BMW red and the old Mercedes taxi beige (the Kaluri car park)
  sage: [CEED_GREEN],                          // Kia's Experience Green, a muted grey-green
  shark: [0x1f4f9e], python: [0x5f9a3c], guards: [0xb0141c],   // GT3 RS colours under the Audru paddock's tents (9 Dec 2026)
};
// a colour by its name above, or an old car's own: '#c98a2b' plain enamel, '~8a9aa0' metallic
const paintOf = (name) => PAINT[name] || [new THREE.Color(`#${name.slice(1)}`), name[0] === '#'];
// the mix Martin asked for: mostly Passat, Mazda and RAV4, a few bZ4X and BMW, and (19 Nov) Tesla Model 3 and
// 2010 Honda Accord saloons
const MODELS = [['passat', 22], ['mazda6', 21], ['rav4', 21], ['bz4x', 7], ['f31', 7], ['model3', 9], ['accord', 9]];
// ordinary colours first, a few bronze and blue, fewer dark red
const COLOURS = [['white', 20], ['black', 16], ['silver', 20], ['grey', 18], ['bronze', 6], ['blue', 6], ['red', 3]];
// models that come only in some colours (taken in turn)
const ONLY = { f31: ['cyan', 'white', 'black'], model3: ['white', 'black', 'blue'], accord: ['white', 'silver', 'black', 'blue'] };
// the two or three Audis: which car of the list (in order) becomes one, and its colour
const AUDIS = [[9, 'lilac'], [37, 'silver'], [61, 'black']];
// Kia Ceed Sportswagons in Experience Green (Martin, 20 Nov), one in each of several car parks: by the columns
// at Kaubamaja, the cross street north of the spawn, two in the river car park, Vallikraavi. (More stand
// outside Elva 35b and at the Coop in Kvissentali, see elva.js and coop.js.)
const KIAS = [14, 46, 70, 104, 117];
// (their options, OPTS: parkedfar.js. The 190E's and the GT3 RS's scanned bodies: players' cars only, parked ones keep the modelled body, which takes any colour)
// models with a scanned body (a GLB): a parked one wears it on a desktop and the lighter drawn body on a phone;
// TINT: the scan's paint is plain white in its picture, so it can be given any colour
const SCANNED = { m3: true, cgt: true, rocket: true }, TINT = { m3: true, rocket: true };
const MASS = { f31: 1580, model3: 1850, accord: 1530, ceedsw: 1390, modely: 1990, merce: 1950, mercglc: 2000,
  datsun100a: 680, volvo240: 1350, amazon: 1090, escort2: 900, ae86: 950, saab96: 890, saab900: 1200, evo6: 1360, delta: 1200, belair: 1500, mustang: 1300,
  e30: 1150, w123: 1390, r32: 1480, kupla: 820, lada: 1030, hiace: 1350, raf977: 1675, raf2203: 1670, raf2203a: 1750, volga: 1420, p356: 935,
  s14: 1240, s14d: 1220, e36: 1320, e36d: 1210, golf2: 960, supra: 1540, civic: 1020, rx7: 1280, rx7d: 1200, s2: 1420, v940: 1460, v940d: 1360, sierra: 1240 };
// how wide the front and the rear tyres are where they are far from a car's of today (the shade at their feet: src/cars/carshade.js)
const TYRES = { p356: [0.163, 0.163] };
// buses at stops (bus stop places from OpenStreetMap, moved to the kerb seen in the orthophoto):
// x, z, heading. Ten in the centre and one at Klaose in Kvissentali.
const BUS_STOPS = [
  [1681.4, 3189.8, -2.357], [1736.2, 3132.3, -2.338], [1698.9, 3205.7, 0.784], [1761.7, 3149.8, 0.795],   // Kesklinn VI, V, I, II
  [1712.0, 2951.9, -0.761], [1621.6, 2880.0, 2.406],                                                       // Vabaduse puiestee, Raeplats
  [1875.7, 3149.8, 2.387], [1979.1, 3044.7, -2.32], [2002.7, 3033.1, 0.821],                               // Soola I, Tartu bussijaam (2)
  [1418.2, 3549.0, -2.303],                                                                                // Riiamäe
  [167.9, -35.7, -1.698],                                                                                  // Klaose
];

// n items in the proportions of list ([name, weight] pairs), shuffled the same way every time
function deck(list, n, seed) {
  const total = list.reduce((s, e) => s + e[1], 0), out = [];
  list.forEach(([name, w]) => { for (let i = Math.round(n * w / total); i > 0; i--) out.push(name); });
  while (out.length < n) out.push(list[out.length % list.length][0]);
  const r = rnd(seed);
  for (let i = out.length - 1; i > 0; i--) { const k = Math.floor(r() * (i + 1)); [out[i], out[k]] = [out[k], out[i]]; }
  return out;
}

// Tallinn's mix (30 Nov 2026): Tartu's, with the Model Y and the two Mercedes of the Läike tee dealers among them
const TLN_MODELS = [['passat', 18], ['mazda6', 14], ['rav4', 18], ['bz4x', 6], ['model3', 9], ['modely', 11], ['merce', 8], ['mercglc', 9], ['accord', 7]];

// the cars of rows of bays (PARKING in Tartu, TLN_ROWS in Tallinn), their models and paints dealt from decks
function rowSpots(rows, models) {
  const out = [];
  for (const row of rows) {
    const dx = row.b[0] - row.a[0], dz = row.b[1] - row.a[1];
    const along = Math.atan2(-dz, dx);
    const r = rnd(row.seed);
    for (let i = 0; i < row.n; i++) {
      if (r() < (row.perp ? 0.22 : 0.15)) continue;              // an empty bay
      const t = (i + 0.5) / row.n, x = row.a[0] + dx * t, z = row.a[1] + dz * t;
      const cy = row.head ? Math.atan2(-row.head[1], row.head[0]) + (r() - 0.5) * 0.06
        : along + (row.perp ? Math.PI / 2 : 0) + (r() < 0.5 ? Math.PI : 0) + (r() - 0.5) * 0.08;
      out.push({ key: `r${row.seed}.${i}`, x, z, yaw: Math.PI / 2 - cy, row: true, drop: row.drop?.includes(i) });
    }
  }
  return dealt(out, models);
}

// their models and paints
function dealt(out, models) {
  const ids = deck(models, out.length, 5), paints = deck(COLOURS, out.length, 9);
  const turn = {};
  out.forEach((s, i) => {
    s.id = ids[i];
    const only = ONLY[s.id];
    s.paint = only ? only[(turn[s.id] = (turn[s.id] ?? -1) + 1) % only.length] : paints[i];
  });
  return out;
}

// The old and the quick ones among Finland's street cars (Martin, 24 Dec 2026: "Add some performance and local legend cars parking here and there"): what the
// country's car people drive and tell of (the legends: src/cars/models/legends), one street car in so many, each street another. And its tuners' cars among them (the same day:
// "what about tuner and performance and drift scene").
const HERE_AND_THERE = [
  'volvo240 #14233f', 'datsun100a #d8a13a', 'golf2 #0f4d38', 'e30 ~b9bdc1', 'saab96 #4f6b3a', 'm3 white', 'v940 #16382c', 'kupla #7fa6c2', 'w123 #d8c59c', 'evo6 ~b9bcc0',
  'civic #c21a20', 'lada #a8201a', 'amazon #9fb6c4', 'w201 black', 'e36 #b01217', 'hiace #2f5f95', 'saab900 #0b0c0e', 'escort2 #eeeeea', 's2 ~c4c8cc', 'volvo240 #6b1a1c',
  'ae86 #f0f0ec', 'gt3rs shark', 's14 ~5a3f86', 'lada #6f93ad', 'delta #b80f14', 'audi200 silver', 'supra #efeeea', 'e30 #1a1b1e', 'mustang #16243f', 'datsun100a #7f9a6a',
  'sierra #16264f', 'r32 ~3a3e44', 'w123 #23392c', 'saab96 #b52d0c', 'rx7 #5c0815', 'kupla #e4dfcf', 'impreza blue', 'amazon #650f13', 'golf2 #b01217', 'volvo240 ~9aa2aa',
  'hiace #9a6a3c', 'saab900 ~4a4d50', 'v940 #f1f1ec', 'belair #2f9c9a', 'm3 blue', 'e36 #5a2f94', 'civic #eeeeea'];
function andLegends(out, every, first, those = HERE_AND_THERE) {
  for (let i = first, k = 0; i < out.length; i += every, k++) { const [id, paint] = those[k % those.length].split(' '); out[i].id = id; out[i].paint = paint; }
  return out;
}

// (each city's own lists come with its code: src/cities/tartu-cars.js, tallinn-cars.js)
// every place something stands: { key, x, z, yaw (forward = sin yaw, -cos yaw), id, paint, lift, row }
function allSpots() {
  // (Pärnu was getting Tartu's 566, at Tartu's places on Pärnu's map: three cars and a bus stood on the Audru circuit,
  // two of them at its line. Martin 5 Dec 2026: "remove parked cars from the track". Since 9 Dec its own few, in
  // town: src/world/prn/parkedprn.js, and on the Audru circuit's paddock and in its garages: src/world/prn/audrupaddock.js)
  // (Rapla, ?rapla=1: none of Tartu's; the kart track's paddock cars come with it, src/world/rpl/kart.js)
  if (RAPLA) return [];
  if (RIGA) {                // (in the bays and along the centre's kerbs, and where car people meet: src/cities/riga-cars.js)
    const { STREET_CARS, CAR_LISTS, LEGENDS } = parts.riga, out = andLegends(dealt(STREET_CARS, TLN_MODELS), 11, 4, LEGENDS);
    for (const [k, list] of CAR_LISTS) list.forEach(([x, z, yaw, id, paint, lift], i) => out.push({ key: `${k}${i}`, x, z, yaw, id, paint, lift }));
    return out;
  }
  if (HEL) {                 // (in the kerbside bays the map has, and where car people meet: src/cities/helsinki-cars.js)
    const out = andLegends(dealt(parts.helsinki.STREET_CARS, TLN_MODELS), 11, 4);
    for (const [k, list, taxi] of parts.helsinki.CAR_LISTS) list.forEach(([x, z, yaw, id, paint, lift], i) => out.push({ key: `${k}${i}`, x, z, yaw, id, paint, lift, taxi }));
    return out;
  }
  // (none along Ahvenisto's straight: Martin, 20 Dec 2026, "remove parking cars on straight". Since 24 Dec those in the town's own car parks and of the places
  // where car people meet, off the circuit: src/cities/hameenlinna-cars.js)
  if (HML) {
    const out = andLegends(dealt(parts.hameenlinna.STREET_CARS, MODELS), 6, 2);
    for (const [k, list, shy] of parts.hameenlinna.CAR_LISTS) list.forEach(([x, z, yaw, id, paint, lift], i) => out.push({ key: `${k}${i}`, x, z, yaw, id, paint, lift, shy }));
    return out;
  }
  if (PARNU) {
    const { PRN_ROWS, PRN_BUSES, AUDRU_ROWS, AUDRU_CARS } = parts.parnu;
    const out = rowSpots(PRN_ROWS, MODELS);
    PRN_BUSES.forEach(([x, z, yaw], i) => out.push({ key: `pb${i}`, x, z, yaw, id: 'bus', paint: null, bus: true }));
    out.push(...rowSpots(AUDRU_ROWS, MODELS));
    AUDRU_CARS.forEach(([x, z, yaw, id, paint, lift, order], i) => out.push({ key: `au${i}`, x, z, yaw, id, paint, lift, order }));
    return out;
  }
  if (TALLINN) {
    const out = rowSpots(parts.tallinn.CAR_ROWS, TLN_MODELS).filter((s) => !s.drop);
    for (const [k, list] of parts.tallinn.CAR_LISTS) list.forEach(([x, z, yaw, id, paint], i) => out.push({ key: `${k}${i}`, x, z, yaw, id, paint }));
    return out;
  }
  const out = rowSpots(PARKING, MODELS);
  for (const [k, paint] of AUDIS) if (out[k]) Object.assign(out[k], { id: 'audi200', paint });
  for (const k of KIAS) if (out[k]) Object.assign(out[k], { id: 'ceedsw', paint: 'sage' });
  for (let i = out.length - 1; i >= 0; i--) if (out[i].drop) out.splice(i, 1);   // after the decks: nothing else changes
  parts.tartu.uueturuParked().forEach((c, i) => out.push({ key: `u${i}`, ...c }));
  for (const [k, list] of parts.tartu.CAR_LISTS) list.forEach(([x, z, yaw, id, paint, lift], i) => out.push({ key: `${k}${i}`, x, z, yaw, id, paint, lift }));
  BUS_STOPS.forEach(([x, z, yaw], i) => out.push({ key: `b${i}`, x, z, yaw, id: 'bus', paint: null, bus: true }));
  return out;
}

// a paint's colour and finish as the far forms wear it (own: the model's own paint, a bus's livery)
const worn = new Map();
function wornPaint(name, own = null) {
  let w = worn.get(name);
  if (w) return w;
  w = { paint: new THREE.Color(), finish: new THREE.Vector2(0.34, 0.55) };
  if (own) { w.paint.copy(own.color); w.finish.set(own.roughness, own.metalness); }
  else { const [c, solid] = paintOf(name); w.paint.set(c); if (solid) w.finish.set(0.38, 0.05); }
  worn.set(name, w);
  return w;
}
// far material: vertex colours, with the paint colour and its finish as uniforms (w), or each copy's own where a kind's far
// cars are one piece (w null)
function wear(m, w) {
  m.onBeforeCompile = (s) => {
    fadeInto(s, 2);     // (a hook of its own: the mirror's fade between rounds as every car has it, src/reflect.js)
    if (w) { s.uniforms.uPaint = { value: w.paint }; s.uniforms.uFinish = { value: w.finish }; }
    const from = w ? 'uniform' : 'attribute';
    s.vertexShader = `attribute vec3 aMat;\n${from} vec3 uPaint;\n${from} vec2 uFinish;\nvarying vec2 vFinish;\n${s.vertexShader}`
      .replace('#include <color_vertex>', '#include <color_vertex>\nvColor.rgb = mix( vColor.rgb, uPaint, aMat.x );\nvFinish = mix( aMat.yz, uFinish, aMat.x );');
    s.fragmentShader = `varying vec2 vFinish;\n${s.fragmentShader}`
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = vFinish.x;')
      .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor = vFinish.y;');
  };
  m.customProgramCacheKey = () => (w ? 'parked-lod' : 'parked-copies');
  return m;
}
const lodMats = new Map();
function lodMaterial(name, own = null) {
  let m = lodMats.get(name);
  if (!m) lodMats.set(name, m = wear(new THREE.MeshStandardMaterial({ vertexColors: true }), wornPaint(name, own)));
  return m;
}
let copyMat = null;
const copyMaterial = () => (copyMat ||= wear(new THREE.MeshStandardMaterial({ vertexColors: true }), null));

const LIGHT_SHADE = typeof location === 'undefined' || !/[?&]parkedshade=0/.test(location.search);
const FAR_FILES = typeof location === 'undefined' || !/[?&]parkedfiles=0/.test(location.search);
const templates = new Map();
// scan: wear the scanned body where the model has one (then the answer is a promise: the body has to load)
function buildTemplate(id, scan = false) {
  const scanned = !!SCANNED[id] && scan;
  const model = buildCarModel(id, SCANNED[id] ? { ...OPTS[id], scan: scanned } : OPTS[id]);
  model.setLights?.({ headlights: false });
  model.setSoot?.(0);
  return scanned && model.ready ? model.ready.then(() => takeTemplate(id, model)) : takeTemplate(id, model);
}
// A scanned body's pictures are 2048 px, and sending one to the graphics card as the first parked car of
// its kind came near took 50 to 150 ms in one go (the last stop over 0.1 s on the test drive, 21 Nov 2026).
// A parked car wears a half-size copy: a quarter of the pixels, a few ms to send, 16 MB less on the card.
// Not when the picture is on the card already (the player drives that car: sharing it costs nothing).
// Making a copy takes about 20 ms on the page, so these are steps for the work queue, one picture each;
// gives a promise that the parts wear the copies.
const halves = new WeakMap();   // a big picture -> a promise of its half-size twin
function halfOf(t) {
  let p = halves.get(t);
  if (!p) {
    const im = t.image;
    p = createImageBitmap(im, { resizeWidth: im.width >> 1, resizeHeight: im.height >> 1, resizeQuality: 'medium', premultiplyAlpha: 'none', colorSpaceConversion: 'none' })
      .then((small) => { const c = t.clone(); c.source = new THREE.Source(small); c.needsUpdate = true; return c; });
    halves.set(t, p);
  }
  return p;
}
const MAPS = ['map', 'normalMap', 'metalnessMap', 'roughnessMap', 'emissiveMap'];
function* lighterScan(parts) {
  const mats = new Map(), waits = [];
  if (typeof createImageBitmap !== 'function') return Promise.resolve();
  for (const p of parts) {
    const m = p.mat;
    if (!m || mats.has(m)) continue;
    const big = MAPS.filter((k) => { const t = m[k], im = t?.image; return im && im.width * im.height > 1.1e6 && !im.data && !im.getContext && !warm.onCard(t); });
    if (!big.length) continue;
    const c = m.clone();
    mats.set(m, c);
    for (const k of big) {
      const fresh = !halves.has(m[k]);
      try { waits.push(halfOf(m[k]).then((t) => { c[k] = t; }, () => {})); } catch { /* the full picture stays */ }
      if (fresh) yield;
    }
  }
  for (const p of parts) if (mats.has(p.mat)) p.mat = mats.get(p.mat);
  return Promise.all(waits);
}
function takeTemplate(id, model, parts = takeParts(id, model, !!TINT[id])) {
  const paintPart = parts.find((p) => p.paint || p.tint);
  const T = {
    id, lod: null, parts, near: null, nearMats: null, paints: new Map(),
    hl: model.size.length / 2, hw: model.size.width / 2, ht: model.size.height || 1.45, wb: model.wheelbase, tr: model.track,
    mass: MASS[id] || CARS[id]?.mass || 1500, tyres: TYRES[id] || null,
    ownPaint: parts.find((p) => p.paint)?.mat || { color: new THREE.Color(0xffffff), roughness: 0.4, metalness: 0.3 },
    paintMat: paintPart?.mat, tinted: !!paintPart?.tint,
  };
  // the near version, put together in the queue once the far ones stand (24 Dec 2026: it was in the frame in which the first car of the model came near, 8 ms, 20 on
  // an office laptop). Until it is there the plain one is shown
  T.nearSteps = function* () {
    const { near, mats } = yield* mergeNearSteps(T.parts);
    T.nearMats = mats;
    T.paintAt = mats.indexOf(T.paintMat);
    T.near = near;
    T.parts = null;
  };
  T.awake = () => !!T.near;
  return withMaterials(T);
}
function letArrayGo() { gone(this); }
// how high a car's roof is where a taxi's lamp stands, off the triangles there (its highest point is an aerial or a rail): read as the model is
// made, whose points go once they are on the graphics card
function roofOf(geo) {
  const p = geo.attributes.position, I = geo.index, n = I ? I.count : p.count;
  let y = 0;
  for (let k = 0; k < n; k += 3) {
    const a = I ? I.getX(k) : k, b = I ? I.getX(k + 1) : k + 1, c = I ? I.getX(k + 2) : k + 2;
    const ax = p.getX(a), az = p.getZ(a) - LAMP_Z, bx = p.getX(b), bz = p.getZ(b) - LAMP_Z, cx = p.getX(c), cz = p.getZ(c) - LAMP_Z;
    const u = bx * cz - cx * bz, v = cx * az - ax * cz, w = ax * bz - bx * az, d = u + v + w;
    if (d === 0 || u / d < 0 || v / d < 0 || w / d < 0) continue;
    y = Math.max(y, (p.getY(a) * u + p.getY(b) * v + p.getY(c) * w) / d);
  }
  return y;
}
const LAMP_Z = 0.1;
// (the models' arrays are let go once the graphics card has them: nothing reads them after that)
const onceSent = (...geos) => { for (const g of new Set(geos)) for (const a of [...Object.values(g.attributes), g.index]) a?.onUpload(letArrayGo); };
// A kind by its far forms alone: a phone's come as a file (src/world/parkedfar.js), the near one is asked for when one of its cars is near
function farTemplate(id, u) {
  const T = {
    id, lod: u.lod, low: u.low, parts: null, near: null, nearMats: null, paintAt: -1, paints: new Map(),
    hl: u.size.length / 2, hw: u.size.width / 2, ht: u.size.height || 1.45, wb: u.wheelbase, tr: u.track,
    mass: MASS[id] || CARS[id]?.mass || 1500, tyres: TYRES[id] || null,
    ownPaint: u.own ? { color: new THREE.Color().fromArray(u.own.color), roughness: u.own.roughness, metalness: u.own.metalness } : { color: new THREE.Color(0xffffff), roughness: 0.4, metalness: 0.3 },
    paintMat: undefined, tinted: false,
  };
  if (parts.helsinki) T.roof = roofOf(u.lod);
  onceSent(u.lod, u.low);
  return withMaterials(T);
}
function fillNear(T, u) {
  Object.assign(T, { near: u.near, nearMats: u.nearMats, paintAt: u.paintAt, paintMat: u.paintAt >= 0 ? u.nearMats[u.paintAt] : undefined, tinted: u.tinted });
  onceSent(u.near);
  keepPacked(T);
  return T;
}
// A model that came from the worker (src/world/parkedbake.js): everything is made already
function workerTemplate(id, d) {
  const u = unpackParked(d);
  return fillNear(farTemplate(id, u), u);
}
// A model from the worker brings its bigger pictures packed, as PNG files of a few dozen kB. Sent as pixels
// they are 2 to 3 MB a model (the bus 8), and every model's pixels stayed in memory for good, on the card
// or not: 50 MB after 2 km through the centre, where a phone shows three cars close up at a time (21 Nov
// 2026). Now the pixels are unpacked when a car of the model is first wanted close up (the plain version
// stays for those few frames) and let go again once the graphics card has them.
function keepPacked(T) {
  const texs = new Set();
  for (const m of T.nearMats) for (const v of Object.values(m)) if (v?.isTexture && v.userData.packed) texs.add(v);
  let busy = false, retry = 0;
  const fill = (t) => unpackPicture(t.userData.packed).then((px) => {
    if (!px || px.length !== t.image.width * t.image.height * 4) throw new Error('picture did not unpack');
    t.image.data = px;
    t.needsUpdate = true;
  });
  const lacks = (t) => !t.userData.sent && !t.image.data;
  for (const t of texs) {
    // (sent to the card: the pixels can go. Sent without its pixels, it is not there and is unpacked again)
    t.onUpdate = () => { t.userData.sent = !!t.image.data; t.image.data = null; };
    // (taken off the card by somebody: the pixels are needed again)
    t.addEventListener('dispose', () => { t.userData.sent = false; if (T.showing && !t.image.data) fill(t).catch((e) => console.warn('parked picture', T.id, e)); });
  }
  // The car drove on before the pictures were sent (they go to the card when a car wearing them is first
  // drawn): nothing will send them now, so the pixels go again. showNear calls this as the last car of the
  // model stops being shown close up.
  T.letGo = () => { if (!T.showing && !busy) for (const t of texs) if (!t.userData.sent) t.image.data = null; };
  // are the pictures ready to be shown? If not they are on their way (asked again a few times a second)
  T.awake = () => {
    const need = [...texs].filter(lacks);
    if (need.length && !busy && performance.now() >= retry) {
      busy = true;
      Promise.all(need.map(fill)).then(() => { busy = false; setTimeout(T.letGo, 15000); },
        (e) => { console.warn('parked pictures', T.id, e); busy = false; retry = performance.now() + 5000; });
    }
    return !need.length;
  };
}
function withMaterials(T) {
  // the model's materials, with the body in this colour
  T.materials = (name) => {
    if (!name || T.paintAt < 0) return T.nearMats;
    let l = T.paints.get(name);
    if (!l) {
      const [hex, solid] = paintOf(name);
      let m = T.nearMats[T.paintAt];
      if (!T.tinted) {
        m = m.clone();
        m.color.set(hex);
        if (solid) Object.assign(m, { metalness: 0.05, roughness: 0.38 });
      } else if (name !== 'white') {
        // a scanned body: its picture holds the paint as white, which is multiplied by the colour (the
        // glass, lamps, grilles and trim in the same picture are dark or coloured and stay as they are)
        m = m.clone();
        const uPaint = { value: new THREE.Color(hex) };
        m.onBeforeCompile = (s) => {
          fadeInto(s, 2);
          s.uniforms.uPaint = uPaint;
          s.fragmentShader = `uniform vec3 uPaint;\n${s.fragmentShader}`.replace('#include <map_fragment>',
            '#include <map_fragment>\n{ float pm = smoothstep( 0.22, 0.5, min( diffuseColor.r, min( diffuseColor.g, diffuseColor.b ) ) );\ndiffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * uPaint, pm ); }');
        };
        m.customProgramCacheKey = () => 'parked-scan-tint';
      }
      l = T.nearMats.slice(); l[T.paintAt] = m;
      T.paints.set(name, l);
    }
    return l;
  };
  return T;
}

// ---------------------------------------------------------------- boxes that bump
const axes = (yaw) => [Math.sin(yaw), -Math.cos(yaw), Math.cos(yaw), Math.sin(yaw)];
// separating-axis test of two boxes {x, z, yaw, hl, hw}: overlap and the normal pushing a out of b
function overlap(a, b) {
  const [fx, fz, rx, rz] = axes(a.yaw), [gx, gz, sx, sz] = axes(b.yaw);
  const dx = a.x - b.x, dz = a.z - b.z;
  let best = Infinity, nx = 0, nz = 0;
  for (const [ax, az] of [[fx, fz], [rx, rz], [gx, gz], [sx, sz]]) {
    const ra = a.hl * Math.abs(fx * ax + fz * az) + a.hw * Math.abs(rx * ax + rz * az);
    const rb = b.hl * Math.abs(gx * ax + gz * az) + b.hw * Math.abs(sx * ax + sz * az);
    const d = dx * ax + dz * az, pen = ra + rb - Math.abs(d);
    if (pen <= 0) return null;
    if (pen < best) { best = pen; const sg = d >= 0 ? 1 : -1; nx = ax * sg; nz = az * sg; }
  }
  return { pen: best, nx, nz };
}
// roughly where two overlapping boxes touch: the average of the corners of each inside the other
function contact(a, b) {
  let cx = 0, cz = 0, n = 0;
  const inside = (p, o) => {
    const [fx, fz, rx, rz] = axes(o.yaw), dx = p[0] - o.x, dz = p[1] - o.z;
    return Math.abs(dx * fx + dz * fz) <= o.hl && Math.abs(dx * rx + dz * rz) <= o.hw;
  };
  for (const [o, other] of [[a, b], [b, a]]) {
    const [fx, fz, rx, rz] = axes(o.yaw);
    for (const [l, t] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) {
      const p = [o.x + fx * o.hl * l + rx * o.hw * t, o.z + fz * o.hl * l + rz * o.hw * t];
      if (inside(p, other)) { cx += p[0]; cz += p[1]; n++; }
    }
  }
  return n ? [cx / n, cz / n] : [(a.x + b.x) / 2, (a.z + b.z) / 2];
}

const KEY = TALLINN ? 'streetlap.parked.tallinn' : PARNU ? 'streetlap.parked.parnu' : RAPLA ? 'streetlap.parked.rapla' : 'streetlap.parked';     // (where they were pushed to, per city)
const MU_G = 4.2;                 // handbrake on, in gear: scrubs to a stop at about 0.43 g
const SPIN_DECEL = 3.0;           // rad/s^2 of scrub when it is twisted round
const E = 0.15;                   // bounce

export function createParked(scene, world, opts = {}) {
  const track = createTrack();
  const touch = !!opts.touch;
  const VIEW = touch ? 240 : 520;                      // drawn within this distance of the camera
  const tris = touch ? PHONE_TRIS : 6000;              // triangles of the far version
  const tune = { near: touch ? 26 : 45, nearMax: opts.plain ? 0 : touch ? 3 : 10 };   // full models: how close, and how many at once (plain: none, src/early.js)
  const LOW = touch ? 55 : 110, lowTris = touch ? PHONE_LOW : 700;  // beyond this the very far version, of so many triangles
  const spots = allSpots(), bodies = [];
  let saved = {};
  try { saved = JSON.parse(sessionStorage.getItem(KEY)) || {}; } catch { /* none */ }
  const group = new THREE.Group();
  group.name = 'parked';
  still(group);                     // a parked car stands until it is hit: setPose says when one has moved (src/still.js)
  scene.add(group);

  // models are built one at a time, with a pause between, so that no frame waits long (on a phone a
  // longer pause, so the memory each build churns through is given back before the next one)
  // On a phone no model is built before DRIVE nor in the seconds after it or after a map jump (hold): a
  // build throws away 100-250 MB, and builds running into DRIVE and its first frames behind the car are
  // what made an iPhone 13 reload the page 1-2 s after DRIVE (20 Nov). The cars stand there from then on.
  // (since 24 Dec 2026 a phone's far forms are files and stand there at once: what waits is the whole car, for a kind near the player)
  const queue = [];
  let building = false, holdUntil = touch ? Infinity : 0, quick = false;   // (quick: DRIVE's bar is up, see release)
  const gap = touch ? 1200 : 150;
  const tries = {};
  // (a legend of Finland's comes as a file on a computer too: 17 kinds more, each built whole only once the player is near one)
  function want(id) {
    if (templates.has(id)) return templates.get(id);
    templates.set(id, null);
    const file = (touch || LEGENDS[id]) && FAR_FILES && farName(id, CITY), build = () => { queue.push(id); pump(); };
    if (!file) { build(); return null; }
    fetch(`${import.meta.env.BASE_URL}data/parked/${file}.bin`).then((r) => (r.ok ? r.arrayBuffer() : Promise.reject(new Error(`${file}: ${r.status}`))))
      .then((buf) => jobs.add(() => {
        try {
          const T = farTemplate(id, unpackFar(buf));
          // (asked each time one of its cars is within reach and its near form is not there: showNear)
          T.awake = () => { if (!T.asked && !past) { T.asked = true; build(); } return false; };
          templates.set(id, T);
        } catch (e) { console.warn('parked file', id, e); build(); }
      }, 'parked')).catch((e) => { console.warn('parked file', id, e); build(); });
    return null;
  }
  // is one of this kind's cars still near enough to be drawn whole? (at speed the row is long past when its turn comes)
  const someNear = (T) => bodies.some((b) => b.T === T && b.e < tune.near * 1.6);
  // (an older iPhone, `calm`: no kind is built whole while the player drives past faster than that, m/s: at speed nobody tells them apart, and
  // each build is some 100 MB for a second or two)
  const CALM = opts.calm || Infinity;
  let past = false;
  function pump() {
    if (building || !queue.length) return;
    building = true;
    const run = () => {
      const wait = holdUntil - performance.now();
      if (wait > 0) { setTimeout(run, Math.min(wait, 500)); return; }
      const id = queue.shift();
      const next = () => { building = false; pump(); };
      const fail = (e) => { console.warn('parked', id, e); templates.set(id, false); next(); };
      const far = templates.get(id);                 // (its far forms came as a file)
      if (far && (past || !someNear(far))) { far.asked = false; next(); return; }
      // the far versions, a step a frame (src/jobs.js)
      const bake = (T) => setTimeout(() => jobs.add(function* () {
        let st;
        try { st = yield* bakeLodFront(T.parts, id, tris); } catch (e) { fail(e); return; }
        const finish = (idx) => jobs.add(function* () {
          try {
            if (!idx) { yield 'frame'; idx = thin(st.index, st.vp, st.target); yield; }
            T.lod = bakeLodBack(st, idx); if (parts.helsinki) T.roof = roofOf(T.lod); yield; T.low = lowLod(T.lod, lowTris); templates.set(id, T);
            if (tune.nearMax) { yield 'frame'; yield* T.nearSteps(); }
          } catch (e) { fail(e); return; }
          next();
        }, 'parked');
        // (a long triangle list, a scanned body's, is thinned in the car worker while somebody drives: on the
        // page it was one step of 30 to 70 ms, the longest pause at the start of a first lap, 22 Nov 2026)
        if (st.vp && st.index.length > 30000 && jobs.live) thinInWorker(id, st.index, st.vp, st.target).then(finish, () => finish(null));
        else finish(null);
      }, 'parked'), touch ? 300 : 120);
      // all of it on the page, where there is no worker
      const here = () => {
        legendReady(id).then(() => buildTemplate(id, !touch)).then(bake).catch(fail);
      };
      const scanned = !!SCANNED[id] && !touch;
      if (scanned) {
        // a scanned body is put on here on the page: the car under it comes from the worker
        buildCarInWorker(id, { ...OPTS[id], scan: true }).then((model) => {
          if (!model) { here(); return; }
          model.setLights?.({ headlights: false });
          model.setSoot?.(0);
          Promise.resolve(model.ready).then(() => jobs.add(function* () {
            try {
              const parts = yield* takePartsSteps(id, model, !!TINT[id]);
              yield;
              const small = yield* lighterScan(parts);
              small.then(() => jobs.add(() => { try { bake(takeTemplate(id, model, parts)); } catch (e) { fail(e); } }, 'parked'), fail);
            } catch (e) { fail(e); }
          }, 'parked'), fail);
        });
        return;
      }
      // everything else is built in the worker and arrives finished (src/world/parkedbake.js)
      buildParkedInWorker(id, SCANNED[id] ? { ...OPTS[id], scan: false } : OPTS[id], { tint: false, tris: far ? 0 : tris, lowTris, pack: true }).then((d) => {
        if (far) {
          // (none came: asked for again when one of them is near, three times in all, and never built on a phone's page)
          if (d) { try { fillNear(far, unpackParked(d)); } catch (e) { console.warn('parked near', id, e); } }
          else if ((tries[id] = (tries[id] || 0) + 1) < 3) { far.asked = false; hold(7); }
          next(); return;
        }
        // (a phone whose worker has worked builds none on the page, which has no room for it: asked for again when that one is, three
        // times in all)
        if (!d && touch && carWorkerWorks()) {
          tries[id] = (tries[id] || 0) + 1;
          if (tries[id] < 3) templates.delete(id); else templates.set(id, false);
          hold(7); next(); return;
        }
        if (!d) { here(); return; }
        try { templates.set(id, workerTemplate(id, d)); } catch (e) { console.warn('parked from worker', id, e); here(); return; }
        next();
      });
    };
    simplifierReady().then(() => setTimeout(run, quick ? Math.min(gap, 300) : gap));
  }

  const up = new THREE.Vector3(0, 1, 0), nrm = new THREE.Vector3(), v1 = new THREE.Vector3(), qYaw = new THREE.Quaternion(), qTilt = new THREE.Quaternion();
  // sit it on the ground under its four wheels
  function setPose(b) {
    const [fx, fz, rx, rz] = axes(b.yaw);
    const h = (l, t) => world.heightAt(b.x + fx * l + rx * t, b.z + fz * l + rz * t);
    const fl = h(b.wb / 2, -b.tr / 2), fr = h(b.wb / 2, b.tr / 2), rl = h(-b.wb / 2, -b.tr / 2), rr = h(-b.wb / 2, b.tr / 2);
    if (![fl, fr, rl, rr].every(Number.isFinite)) return;
    nrm.set(0, 1, 0)
      .addScaledVector(v1.set(fx, 0, fz), -(fl + fr - rl - rr) / 2 / b.wb)
      .addScaledVector(v1.set(rx, 0, rz), -(fr + rr - fl - rl) / 2 / b.tr).normalize();
    qYaw.setFromAxisAngle(up, -b.yaw);
    qTilt.setFromUnitVectors(up, nrm);
    b.g.quaternion.copy(qTilt).multiply(qYaw);
    b.y = (fl + fr + rl + rr) / 4;
    b.g.position.set(b.x, b.y + b.lift, b.z);
    b.g.updateMatrix(); b.posed++;
    stir(b.g);
  }

  // a taxi's yellow lamp on its roof: one shape and one small picture for all of them, seen near only; it goes with the car when that is shoved
  let lamp = null;
  function taxiSign(T) {
    if (!lamp) {
      const cv = document.createElement('canvas'), g = cv.getContext('2d');
      cv.width = 128; cv.height = 32;
      g.fillStyle = '#ffd24a'; g.fillRect(0, 0, 128, 32);
      g.fillStyle = '#2b2622'; g.font = '700 27px Arial, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('TAXI', 64, 18);
      const map = new THREE.CanvasTexture(cv), shape = new THREE.BoxGeometry(0.56, 0.17, 0.2), uv = shape.attributes.uv;
      map.colorSpace = THREE.SRGBColorSpace;
      for (let i = 0; i < 16; i++) uv.setXY(i, 0.02, 0.5);            // (the letters are on its front and its back alone)
      lamp = { shape, skin: new THREE.MeshBasicMaterial({ map }) };
    }
    const m = new THREE.Mesh(lamp.shape, lamp.skin);
    m.position.set(0, T.roof + 0.07, LAMP_Z);
    m.userData.within = 90;
    return m;
  }

  function spawn(s, T) {
    s.done = true;
    if (s.row) {
      // never on the race line or inside a building
      const n = track.nearest(s.x, s.z, -1);
      if (n.d < (track.HW[n.i] ?? 6) + 2 || world.sdfAt(s.x, s.z) < 1.6) return;
    } else if (s.bus && world.sdfAt(s.x, s.z) < 0.6) return;
    const b = {
      s, T, x: s.x, z: s.z, yaw: s.yaw, hl: T.hl, hw: T.hw, wb: T.wb, tr: T.tr, mass: T.mass,
      inertia: T.mass * ((2 * T.hl) ** 2 + (2 * T.hw) ** 2) / 12,
      vx: 0, vz: 0, w: 0, moving: false, y: 0, lift: s.lift || 0, moved: false,
      g: new THREE.Group(), far: null, near: null, isNear: false, isLow: false, d: Infinity, e: Infinity, copy: false, posed: 0, worn: s.paint ? wornPaint(s.paint) : wornPaint(`own.${T.id}`, T.ownPaint),
    };
    const at = saved[s.key];
    if (at && Number.isFinite(at[0])) { b.x = at[0]; b.z = at[1]; b.yaw = at[2]; b.moved = true; }
    b.far = new THREE.Mesh(T.lod, s.paint ? lodMaterial(s.paint) : lodMaterial(`own.${T.id}`, T.ownPaint));
    b.far.castShadow = !!opts.shadows; b.far.receiveShadow = true;
    b.far.renderOrder = s.order || 0;               // (a car in an Audru pit garage is drawn before the hole in its wall: audrupaddock.js)
    b.g.add(b.far);
    if (s.taxi) b.g.add(taxiSign(T));
    setPose(b);
    group.add(b.g);
    bodies.push(b);
  }
  function showNear(b, on) {
    if (b.isNear === on) return;
    if (on && b.T.awake && !b.T.awake()) return;     // (its pictures are being unpacked: the plain version stays)
    b.isNear = on;
    b.T.showing = (b.T.showing || 0) + (on ? 1 : -1);
    if (!on && !b.T.showing) b.T.letGo?.();
    if (on && !b.near) {
      b.near = new THREE.Mesh(b.T.near, b.T.materials(b.s.paint));
      b.near.receiveShadow = true;
      // (its shadow from its far form, some 6,000 triangles for up to 48 thousand, as another player's car's: seven such cars by Helsinki's Senate Square
      // were a third of all that a redraw of the kept shadow drew, 30 Dec 2026; `?parkedshade=0` the whole car)
      if (opts.shadows && LIGHT_SHADE && b.T.lod) { b.cast = piece(b.T.lod, b.far.material.side, 'parked shadow'); b.g.add(b.cast); } else b.near.castShadow = !!opts.shadows;
      b.near.renderOrder = b.s.order || 0;
      b.g.add(b.near);
    }
    if (b.near) b.near.visible = on;
    if (b.cast) b.cast.visible = on;
    // (a detailed body just made is still on its way to the graphics card, unseen (warm.js): the plain one stays till then)
    if (on && warm.holding(b.near)) { b.far.visible = true; if (!swapping.includes(b)) swapping.push(b); } else b.far.visible = !on;
  }
  // A kind's cars past LOW are one piece of copies, not a thing each (24 Dec 2026, office laptops: at Tartu's start 64 of the
  // 600 pieces a frame drew were parked cars a hundred metres and more off, 40 pixels long, and what such a laptop's frame
  // goes on is the number of pieces, not their triangles). The same shape, place, paint and finish. Filled five times a second,
  // and as the camera turns, with those it may see: its own view and some 20 degrees to each side, up to the haze's end.
  // Those pushed and sliding, and those drawn in an order of their own, stay a thing each. (?parkedcopies=0: all do)
  let COPIES = !(typeof location !== 'undefined' && new URLSearchParams(location.search).get('parkedcopies') === '0');
  const kinds = [];                 // the models with a piece of copies
  { const s = spots.find((q) => q.paint); if (s) warm.soon(lodMaterial(s.paint)); if (s && COPIES) warm.soon(copyMaterial(), { copies: true }); }      // (their programs as the city starts)
  function copiesOf(T) {
    const n = spots.reduce((k, s) => k + (s.id === T.id ? 1 : 0), 0), g = new THREE.BufferGeometry(), low = T.low;
    for (const k in low.attributes) g.setAttribute(k, low.attributes[k]);
    if (low.index) g.setIndex(low.index);
    const list = (size) => new THREE.InstancedBufferAttribute(new Float32Array(n * size), size).setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('uPaint', list(3)); g.setAttribute('uFinish', list(2));
    const im = new THREE.InstancedMesh(g, copyMaterial(), n);
    im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    im.name = `parked ${T.id}`; im.count = 0; im.receiveShadow = true;
    g.boundingSphere = im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), VIEW + 20);      // (round the camera: `fill` picks what is in view)
    haze.inAside(im, false);          // (small things that far are in no mirror)
    T.copies = im; T.held = new Int32Array(n).fill(-1);
    group.add(im);
    kinds.push(T);
  }
  let seenFrom = 0, seenLow = false;
  function fill(ex, ez) {
    const cam = opts.camera, e = cam?.matrixWorld.elements, l = e ? Math.sqrt(e[8] * e[8] + e[10] * e[10]) : 0;
    const fx = l > 0 ? -e[8] / l : 0, fz = l > 0 ? -e[10] / l : 0, ahead = l > 0.8;        // (looking down on the town: all round)
    const wide = ahead ? Math.cos(Math.min(3, Math.atan(Math.tan(cam.fov * Math.PI / 360) * cam.aspect) + 0.4)) : -2, far = scene.fog?.far ?? Infinity;
    seenFrom = Math.atan2(fx, fz); seenLow = !ahead;
    for (let k = 0; k < kinds.length; k++) {
      const T = kinds[k], im = T.copies, held = T.held, M = im.instanceMatrix.array, P = im.geometry.attributes.uPaint.array, F = im.geometry.attributes.uFinish.array;
      let n = 0, fresh = false;
      for (let i = 0; i < bodies.length; i++) {
        const b = bodies[i];
        if (!b.copy || b.T !== T) continue;
        const dx = b.x - ex, dz = b.z - ez, along = dx * fx + dz * fz;
        if (ahead && (along < wide * b.d || along > far + 15)) continue;
        const as = i * 1024 + (b.posed & 1023);        // (this car, where it was last put)
        if (held[n] !== as) {
          held[n] = as; fresh = true;
          b.g.matrix.toArray(M, n * 16);
          b.worn.paint.toArray(P, n * 3); b.worn.finish.toArray(F, n * 2);
        }
        n++;
      }
      im.count = n; im.visible = n > 0;
      im.boundingSphere.center.set(ex, cam?.position.y ?? 0, ez);
      if (fresh) { im.instanceMatrix.needsUpdate = im.geometry.attributes.uPaint.needsUpdate = im.geometry.attributes.uFinish.needsUpdate = true; }
    }
  }
  // (the camera has turned some 10 degrees since they were picked, or tipped to look down)
  function turned() {
    const e = opts.camera?.matrixWorld.elements;
    if (!e || !kinds.length) return false;
    const l = Math.sqrt(e[8] * e[8] + e[10] * e[10]);
    if ((l <= 0.8) !== seenLow) return true;
    if (seenLow) return false;
    const d = Math.abs(Math.atan2(-e[8], -e[10]) - seenFrom);
    return Math.min(d, 2 * Math.PI - d) > 0.18;
  }
  const swapping = [];
  function swaps() {
    for (let k = swapping.length - 1; k >= 0; k--) {
      const b = swapping[k];
      if (b.near && warm.holding(b.near)) continue;
      b.far.visible = !b.isNear;
      swapping.splice(k, 1);
    }
  }

  // ---- the player's car (as a box) against a parked one: share the overlap by mass and swap momentum
  function hitByCar(car, cb, b) {
    const o = overlap(cb, b);
    if (!o) return;
    const M = car.spec.mass || 1500, m = b.mass;
    const [fx, fz, rx, rz] = axes(car.yaw);
    car.x += o.nx * o.pen * m / (M + m); car.z += o.nz * o.pen * m / (M + m);
    b.x -= o.nx * o.pen * M / (M + m); b.z -= o.nz * o.pen * M / (M + m);
    cb.x = car.x; cb.z = car.z;
    const [px, pz] = contact(cb, b);
    const rbx = px - b.x, rbz = pz - b.z;
    const cvx = car.vx * fx + car.vy * rx, cvz = car.vx * fz + car.vy * rz;
    const bvx = b.vx - b.w * rbz, bvz = b.vz + b.w * rbx;             // its velocity at the contact
    const vrel = (cvx - bvx) * o.nx + (cvz - bvz) * o.nz;
    b.moving = true; b.moved = true;
    if (vrel >= 0) return;
    const lever = -rbz * o.nx + rbx * o.nz;                           // perp(r) . n
    const j = -(1 + E) * vrel / (1 / M + 1 / m + lever * lever / b.inertia);
    const nvx = cvx + j * o.nx / M, nvz = cvz + j * o.nz / M;
    car.vx = nvx * fx + nvz * fz; car.vy = nvx * rx + nvz * rz;
    b.vx -= j * o.nx / m; b.vz -= j * o.nz / m;
    b.w -= lever * j / b.inertia;
    // a glancing knock turns the player's car a little, as against another player
    const dx = car.x - b.x, dz = car.z - b.z;
    car.yawRate += Math.max(-1.2, Math.min(1.2, -(o.nx * rx + o.nz * rz) * (dx * fx + dz * fz) * j / M * 0.25));
    car.hit = Math.max(car.hit, j / M);
  }
  // ---- a sliding parked car against another one
  function knock(a, b) {
    const o = overlap(a, b);
    if (!o) return;
    const s = a.mass + b.mass;
    a.x += o.nx * o.pen * b.mass / s; a.z += o.nz * o.pen * b.mass / s;
    b.x -= o.nx * o.pen * a.mass / s; b.z -= o.nz * o.pen * a.mass / s;
    const [px, pz] = contact(a, b);
    const rax = px - a.x, raz = pz - a.z, rbx = px - b.x, rbz = pz - b.z;
    const vrel = (a.vx - a.w * raz - b.vx + b.w * rbz) * o.nx + (a.vz + a.w * rax - b.vz - b.w * rbx) * o.nz;
    if (!b.moving) { b.moving = true; b.moved = true; b.vx = b.vz = b.w = 0; }
    if (vrel >= 0) return;
    const la = rax * o.nz - raz * o.nx, lb = rbx * o.nz - rbz * o.nx;
    const j = -(1 + E) * vrel / (1 / a.mass + 1 / b.mass + la * la / a.inertia + lb * lb / b.inertia);
    a.vx += j * o.nx / a.mass; a.vz += j * o.nz / a.mass; a.w += la * j / a.inertia;
    b.vx -= j * o.nx / b.mass; b.vz -= j * o.nz / b.mass; b.w -= lb * j / b.inertia;
  }
  const grad = [0, 0], trunks = [];
  // a parked car's top as src/cars/tops.js has it, with how far it moved since the last frame (one knocked sliding)
  const near = [];
  function topOf(b) {
    const y = b.y + (b.lift || 0), v = b.top;
    if (!v) return (b.top = { x: b.x, z: b.z, y, yaw: b.yaw, hl: b.hl, hw: b.hw, h: b.T.ht, bus: !!b.s.bus, dx: 0, dz: 0, dyaw: 0, vx: 0, vz: 0 });
    v.dx = b.x - v.x; v.dz = b.z - v.z; v.dyaw = b.yaw - v.yaw; v.vx = b.moving ? b.vx : 0; v.vz = b.moving ? b.vz : 0;
    v.x = b.x; v.z = b.z; v.y = y; v.yaw = b.yaw;
    return v;
  }
  let saveIn = 0;
  function step(b, dt) {
    b.x += b.vx * dt; b.z += b.vz * dt; b.yaw += b.w * dt;
    // tyres scrubbing: a steady friction deceleration of the slide and of the spin
    const sp = Math.hypot(b.vx, b.vz);
    const k = sp > 1e-6 ? Math.max(0, sp - MU_G * dt) / sp : 0;
    b.vx *= k; b.vz *= k;
    b.w = Math.sign(b.w) * Math.max(0, Math.abs(b.w) - SPIN_DECEL * dt);
    // buildings, walls and the map edge: keep its edges out, stop the motion into them
    const [fx, fz, rx, rz] = axes(b.yaw);
    const n = Math.max(1, Math.ceil(b.hl / 1.5));
    for (let i = -n; i <= n; i++) for (const t of [1, -1]) {
      const px = b.x + fx * b.hl * i / n + rx * b.hw * t, pz = b.z + fz * b.hl * i / n + rz * b.hw * t;
      const d = world.sdfAt(px, pz);
      if (!(d < 0)) continue;
      world.sdfGrad(px, pz, grad);
      b.x -= grad[0] * d; b.z -= grad[1] * d;
      const vn = b.vx * grad[0] + b.vz * grad[1];
      if (vn < 0) { b.vx -= 1.2 * vn * grad[0]; b.vz -= 1.2 * vn * grad[1]; b.w *= 0.5; }
    }
    // tree trunks: round posts against the box
    world.trunksNear(b.x, b.z, b.hl + 1.5, trunks);
    for (let i = 0; i < trunks.length; i += 3) {
      const dx = trunks[i] - b.x, dz = trunks[i + 1] - b.z, r = trunks[i + 2];
      const l = dx * fx + dz * fz, t = dx * rx + dz * rz;
      const ql = Math.max(-b.hl, Math.min(b.hl, l)), qt = Math.max(-b.hw, Math.min(b.hw, t));
      let ex = l - ql, ez = t - qt, d = Math.hypot(ex, ez);
      if (d >= r) continue;
      if (d < 1e-4) {                                                 // trunk centre inside the box: out through the nearest side
        if (b.hl - Math.abs(l) < b.hw - Math.abs(t)) { ex = Math.sign(l) || 1; ez = 0; d = -(b.hl - Math.abs(l)); }
        else { ex = 0; ez = Math.sign(t) || 1; d = -(b.hw - Math.abs(t)); }
      } else { ex /= d; ez /= d; }
      const nx = -(ex * fx + ez * rx), nz = -(ex * fz + ez * rz), pen = r - d;   // pushes the box off the trunk
      b.x += nx * pen; b.z += nz * pen;
      const vn = b.vx * nx + b.vz * nz;
      if (vn < 0) { b.vx -= 1.2 * vn * nx; b.vz -= 1.2 * vn * nz; b.w *= 0.5; }
    }
    for (const o of bodies) {
      if (o === b) continue;
      const reach = b.hl + o.hl + 1;
      if (Math.abs(o.x - b.x) < reach && Math.abs(o.z - b.z) < reach && Math.abs(o.y - b.y) < 2.5) knock(b, o);
    }
    if (Math.hypot(b.vx, b.vz) < 0.02 && Math.abs(b.w) < 0.02) {
      b.vx = b.vz = b.w = 0; b.moving = false;
      saveIn = 0.3;
    }
  }
  function save() {
    for (const b of bodies) if (b.moved) saved[b.s.key] = [+b.x.toFixed(2), +b.z.toFixed(2), +b.yaw.toFixed(4)];
    try { sessionStorage.setItem(KEY, JSON.stringify(saved)); } catch { /* private mode */ }
  }

  let scanIn = 0, lodIn = 0;
  const order = [], bySeen = (a, b) => a.e - b.e;
  // car: the player's car; eye: the camera position (the drone intro looks at places far from the car)
  function update(car, dt, eye = car) {
    const ex = eye.x, ez = eye.z;
    // (nor on a flight: a jump off the ERM's roof goes over half the city at 100 m/s, every kind of car along its way was built
    // under it, and each build is some 100 MB for a second)
    if (touch && flying(car)) hold(1);
    past = car.vx * car.vx + car.vy * car.vy > CALM * CALM;
    // ---- stand cars where the ground has loaded, nearest models first
    if ((scanIn -= dt) <= 0) {
      scanIn = 0.4;
      for (const s of spots) {
        if (s.done) continue;
        const ax = s.x - ex, az = s.z - ez, bx = s.x - car.x, bz = s.z - car.z;
        if (Math.min(ax * ax + az * az, bx * bx + bz * bz) > (VIEW + 60) ** 2 || !world.ready(s.x, s.z)) continue;
        const T = want(s.id);
        if (T) spawn(s, T); else if (T === false) s.done = true;
      }
    }
    // ---- bumps; and their tops for a car that comes down on one (src/cars/tops.js): those near the car
    const cb = { x: car.x, z: car.z, yaw: car.yaw, hl: car.halfLen, hw: car.halfWid };
    near.length = 0;
    for (const b of bodies) {
      const reach = b.hl + cb.hl + 1;
      if (Math.abs(b.x - car.x) > reach + 4 || Math.abs(b.z - car.z) > reach + 4) { b.top = null; continue; }
      const v = topOf(b);
      near.push(v);
      // (a car up on it, or coming down on it, is not bumped sideways: it stands on its top)
      if (Math.abs(b.x - car.x) < reach && Math.abs(b.z - car.z) < reach && Math.abs(car.y - b.y) < 2.5 && !onTopOf(car.y, v, car.x, car.z)) hitByCar(car, cb, b);
    }
    world.setTops?.('parked', near);
    for (const b of bodies) {
      if (!b.moving) continue;
      for (let i = 0; i < 2; i++) if (b.moving) step(b, dt / 2);
      setPose(b);
    }
    if (saveIn > 0 && (saveIn -= dt) <= 0) save();
    // ---- which are drawn, and which of them in full
    if (swapping.length) swaps();
    if ((lodIn -= dt) <= 0) {
      lodIn = 0.2;
      order.length = 0;
      for (const b of bodies) {
        const ax = b.x - ex, az = b.z - ez, d = Math.sqrt(ax * ax + az * az);
        const e = asSeen(b.x, b.y + 0.7, b.z, d);      // (as near as the drone's long lens brings it)
        b.d = d; b.e = e;
        const low = e > LOW * (b.isLow ? 0.9 : 1), T = b.T;
        if (low !== b.isLow) { b.isLow = low; b.far.geometry = low ? T.low : T.lod; }
        if (low && COPIES && !T.copies) copiesOf(T);
        // (a thing of its own till the warmer has let its kind's copies in)
        b.copy = low && COPIES && d < VIEW && !b.moving && !b.s.order && !warm.holding(T.copies);
        b.g.visible = d < VIEW && !b.copy;
        if (e < tune.near * (b.isNear ? 1.15 : 1) * (b.s.bus ? 1.6 : b.s.taxi || b.s.shy ? 0.45 : 1)) order.push(b);       // (a rank of taxis: whole models only right beside you)
        else showNear(b, false);
      }
      order.sort(bySeen);
      // (half as many again through that lens: a row of them may fill the picture, and little else is in it)
      const most = lensOn() ? Math.ceil(tune.nearMax * 1.5) : tune.nearMax;
      order.forEach((b, i) => showNear(b, i < most));
      fill(ex, ez);
    } else if (turned()) fill(ex, ez);
  }
  // no new models for s seconds from now (phones only; the first call, at DRIVE, lets them start)
  const hold = (s) => {
    const t = performance.now() + s * 1000;
    if (touch) holdUntil = holdUntil === Infinity ? t : Math.max(holdUntil, t);
  };
  // DRIVE's loading bar is up (main.js driveBar): nobody drives yet, so the models may be built now, one after
  // another with a short pause, and the bar waits for them (`busy`). `fast` false: the usual pause again.
  const release = (fast = true) => { quick = fast; if (touch && fast) holdUntil = performance.now(); };
  return { update, bodies, spots, group, templates, tune, hold, release,
    // (for the test that holds both ways alike: tools/fewer-pieces-test.mjs)
    get copies() { return COPIES; }, set copies(v) { COPIES = !!v; lodIn = 0; },
    // how many stand there whole, and how near, by the graphics level (k: a rung's `fx`; a whole one is ten pieces of the frame and
    // more, its plain form is one): a computer's, whose light setup and phones have few from the start
    set detail(k) { if (!touch && !opts.plain) { tune.near = k === 1 ? 45 : k >= 0.6 ? 36 : 28; tune.nearMax = k === 1 ? 10 : k >= 0.6 ? 6 : 3; } },
    // (models still to be built, not held back: the garage waits for them behind the loading bar, main.js settleBehindBar)
    get busy() { return (building || queue.length > 0) && holdUntil <= performance.now(); } };
}
