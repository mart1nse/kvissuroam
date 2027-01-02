// Procedural car models. See kit.js for the shared toolkit.
import * as THREE from 'three';
import { applyLights, forgetPlates } from './kit.js';
import { setCarPlate } from '../plate.js';
import { deserializeCar, deserializeSteps } from './serial.js';
import { useGlbBody } from './glbbody.js';
import { markBack } from '../carback.js';
import { shinePaint } from '../paintshine.js';
import { solidKind } from '../carkinds.js';
import { jobs } from '../../jobs.js';
import { outside } from '../../hitches.js';
import { CITY, countryOf } from '../../city.js';
import { setPlateCountry } from '../drawplate.js';
import { PLATE_OF } from '../../net/plates.js';
import { IOS } from '../../iphone.js';
import { buildW201 } from './w201.js';
import { buildCRV } from './crv.js';
import { buildEnyaq } from './enyaq.js';
import { buildRAV4 } from './rav4.js';
import { buildMazda6 } from './mazda6.js';
import { buildBZ4X } from './bz4x.js';
import { buildF40 } from './f40.js';
import { setOffScan } from './offscan.js';
import { STEALTH } from '../../net/stealth.js';
import { buildAudi200 } from './audi200.js';
import { buildM3 } from './m3.js';
import { buildImpreza } from './impreza.js';
import { buildFocus } from './focus.js';
import { buildLFA } from './lfa.js';
import { buildGT3RS } from './gt3rs.js';
import { buildMurcielago } from './murcielago.js';
import { buildCGT } from './cgt.js';
import { buildBus } from './bus.js';
import { buildRocket } from './rocket.js';
import { buildPassat, setSoot as setPassatSoot, sootKind } from './passat.js';
import { buildE61 } from './e61.js';
import { buildModel3, buildAccord } from './saloons.js';
import { buildCeedSW } from './ceed.js';
import { buildModelY, buildMercE, buildMercGLC } from './dealers.js';
import { LEGENDS } from './legends.js';

export const CAR_IDS = ['w201', 'audi200', 'passat', 'crv', 'enyaq', 'rav4', 'mazda6', 'bz4x', 'm3', 'impreza', 'focus', 'f40', 'cgt', 'lfa', 'murcielago', 'gt3rs', 'e61', 'rocket', 'bus'];
const BUILDERS = { w201: buildW201, crv: buildCRV, enyaq: buildEnyaq, rav4: buildRAV4, mazda6: buildMazda6, bz4x: buildBZ4X, f40: buildF40, audi200: buildAudi200, m3: buildM3, impreza: buildImpreza, focus: buildFocus, cgt: buildCGT, lfa: buildLFA, gt3rs: buildGT3RS, e61: buildE61, murcielago: buildMurcielago, bus: buildBus, rocket: buildRocket, passat: buildPassat,
  // not drivable: parked saloons (src/world/parked.js)
  model3: buildModel3, accord: buildAccord,
  // not drivable: parked Kia Ceed Sportswagon in Experience Green
  ceedsw: buildCeedSW,
  // not drivable: Tesla Model Y and two Mercedes for the dealers at Läike tee in Peetri, Tallinn (src/world/tln/laike.js)
  modely: buildModelY, merce: buildMercE, mercglc: buildMercGLC };

// Returns a fresh model each call:
// { group, wheels: { fl, fr, rl, rr: { steer, spin } }, wheelRadius, wheelbase, track,
//   size: { length, width, height }, setLights({ brake, reverse, headlights }) }
// opts are for the builder (the Enyaq takes { rack: false } and { paint: hex } for a parked one).
// The bus wears its city's livery (Tartu's red, Tallinn's teal, Martin 3 Dec 2026). The page knows its city; the car
// worker is told it when it starts (it cannot read the page's address or storage).
let city = typeof window !== 'undefined' ? CITY : 'tartu';
export function setCarCity(c) { city = c; setPlateCountry(PLATE_OF[countryOf(c)]); }
setCarCity(city);          // (and every plate is that country's: cars/drawplate.js)
// (scanned bodies shown only in stealth mode for now, offscan.js: the worker is told as it is told the city)
export { setOffScan };
// (a parked legend's builder is a file of its own: asked for before `buildCarModel` is, in the car worker and in a test's page)
export async function legendReady(id) { if (LEGENDS[id] && !BUILDERS[id]) BUILDERS[id] = await LEGENDS[id](); }
export function buildCarModel(id, opts) {
  const build = BUILDERS[id];
  if (!build) throw new Error(`Unknown car model "${id}"`);
  forgetPlates();                                    // (any left by a build that failed)
  const car = build(id === 'bus' ? { city, ...opts } : opts);
  if (CAR_IDS.includes(id)) { const p = car?.group.getObjectByName(`${id}_paint`); if (p) shinePaint(p.material); }      // (the coded cars' own paint, a scan's in glbbody.js)
  markBack(car?.group, id);                          // (the kinds whose back end mirrors less: carback.js)
  car?.group.traverse((o) => { if (o.isMesh) for (const m of [o.material].flat()) solidKind(m); });     // (a see-through copy by the same programs on a phone: carkinds.js)
  // (its contact shading: the player's own car alone, baked by setCar in main.js, src/cars/carao.js)
  return car;
}

// materials of a car's with lines of their own, for the probes made ready at the start (src/cars/carkinds.js)
export const oddKinds = () => [sootKind()];

// ---------------------------------------------------------------- copies of a built car
// Building a car takes a few hundred milliseconds in one piece (the body is cut and the badges are
// projected onto it), long enough to freeze the picture: it did every time another player came online
// or changed cars (Martin, 2026-11-19). Other players' cars are copies of one car of each kind built
// once (the template, never shown): a copy shares the template's geometry, textures and most materials
// and takes about a millisecond. It gets its own wheel pivots, lamp materials (car.lit) and soot (car.soot),
// so each copy's brake lights and soot follow its own car.
const templates = new Map();
// warm(object) -> promise: compiles the shaders of a car before it is first drawn (main.js sets it to the
// renderer's compileAsync), so that the first frame with a new car in it doesn't wait for them
let warm = () => Promise.resolve();
export function setCarWarmer(fn) { warm = fn; }
const warmed = (T, p) => { T.warmed = false; T.warming = Promise.resolve(p).catch(() => {}).then(() => { T.warmed = true; thinKind(T); }); };

// A lighter form of each big piece of another player's car, for when it is past some 25 m (Martin 17 Dec 2026, of ten
// cars at Tartu's start line: the ten whole cars nearly doubled what the graphics card drew, "do all"): the piece's own
// corners, pictures and material, and a second triangle list thinned by the simplifier in the car worker (no corner
// moved more than 3 cm, about a pixel at 25 m on a 1080p screen), so nothing but the list is new: the same program, the same
// picture. Made once a kind, after its template is ready, and sent to the graphics card the way the car was (warm).
const LODS = new WeakMap();                         // a piece's geometry -> its thinned twin
export const carLod = (g) => LODS.get(g) || null;
const LOD_MIN = 6000;                               // corners in a list worth thinning (2000 triangles)
function thinKind(T) {
  if (T.thinned) return;
  T.thinned = true;
  const id = T.id, pieces = [];
  const shown = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
  T.group.traverse((o) => {
    const g = o.geometry, pos = g?.attributes?.position;
    if (!shown(o)) return;                          // (the drawn body under a scanned one is never drawn)
    // (a scanned body's pieces, and since 23 Dec 2026 the drawn ones: separate flat triangles, which the simplifier alone cannot
    // join, are thinned over their own corners by src/cars/lighten.js: a drawn car 45 to 6 thousand triangles)
    if (!o.isMesh || LODS.has(g) || (g.index ? g.index.count : pos?.count ?? 0) < LOD_MIN || g.groups.length > 1 || pieces.some((q) => q.geometry === g)) return;
    if (!pos || pos.isInterleavedBufferAttribute || !(pos.array instanceof Float32Array) || pos.itemSize !== 3) return;
    pieces.push(o);
  });
  for (const o of pieces) {
    const g = o.geometry, n = g.index ? g.index.count : g.attributes.position.count, a = g.attributes;
    if (!g.index && !(a.normal?.array instanceof Float32Array && (!o.material.map || a.uv?.array instanceof Float32Array))) continue;
    (g.index ? thinInWorker(id, Uint32Array.from(g.index.array), a.position.array, Math.floor(n / 12) * 3)
      : lightenInWorker(id, { pos: a.position.array, nrm: a.normal.array, uv: o.material.map ? a.uv.array : null, list: null, err: 0.015 })).then((idx) => {
      if (!idx || idx.length > n * 0.75 || LODS.has(g)) return;
      const l = new THREE.BufferGeometry();
      for (const k of Object.keys(g.attributes)) l.setAttribute(k, g.attributes[k]);
      l.setIndex(new THREE.BufferAttribute(idx, 1));
      if (!g.boundingSphere) g.computeBoundingSphere();
      l.boundingSphere = g.boundingSphere; l.boundingBox = g.boundingBox;
      // (its list to the graphics card ahead, as the car went: never in the drawing that first shows it)
      Promise.resolve(warm(new THREE.Mesh(l, o.material))).catch(() => {}).then(() => LODS.set(g, l));
    }, () => {});
  }
}

// The template for this car, built here and now if it hasn't been (the slow part: see requestCarModel).
function template(id) {
  let T = templates.get(id);
  if (T === false) throw new Error(`Car model "${id}" failed to build`);
  if (!T) {
    try { T = buildCarModel(id); } catch (e) { templates.set(id, false); throw e; }
    adopt(id, T);
  }
  return T;
}
function adopt(id, T) {
  T.id = id;
  T.setLights({ brake: false, reverse: false, headlights: false });
  templates.set(id, T);
  // A scanned body still to come hides the modelled one: the car is made ready once, with the scan on (or after it
  // failed to load), and the copies take it then (see instanceCarModel). Until then another player's car of this
  // kind is its far stand-in. (Before 25 Nov 2026 the modelled body was made ready first and shown meanwhile: its
  // shaders, pictures and model went to the graphics card for the second or two until the scan replaced it.)
  if (T.ready) { T.warmed = false; T.ready = T.warming = T.ready.then(() => { warmed(T, warm(T.group)); return T.warming; }); }
  else warmed(T, warm(T.group));
}

// Templates are built in a worker (worker.js) where the browser can: the car comes back as data and is
// put together here in a few milliseconds. Without a worker (or if it fails) they are built here.
let worker = null, workerOk = typeof Worker !== 'undefined' && typeof OffscreenCanvas !== 'undefined' && typeof window !== 'undefined';
const pending = new Map();                          // id -> when it was asked for
const unwanted = new Set();                         // dropped while the worker was still building it
// It ends when it has nothing left to do, and the next job starts a new one (Martin, 24 Dec 2026: an iPhone 13's page gone in the
// air on an ERM jump, "see what you can find in terms of optimizations in memory"). A car's build throws away tens of MB, and Safari's
// engine, which every browser on an iPhone is, clears a worker's memory away only when it has about doubled or has stood idle for a
// quarter of a minute: with a parked car's model every second or two from 8 s after DRIVE on, the worker held 240 MB all through the
// jump, a third of what the whole page had. Ended, all of it goes at once. A new one starts on its own thread, out of the browser's own
// store (public/_headers). An iPhone's or iPad's goes after each parked car (they come 1.2 s apart, src/world/parked.js), everybody
// else's after 20 s of nothing: Chrome's engine clears its garbage by itself, and a worker that starts anew for every car, its code cold
// each time, took from the frames there (a phone's first 80 s uneven for 16 to 29 % of the time, 6 to 14 with one kept; in Safari's
// engine no difference). `?carrest=ms` another wait, 0 never.
const REST = typeof window === 'undefined' ? 0 : +(new URLSearchParams(location.search).get('carrest') ?? (IOS ? 600 : 20000));
let out = 0, resting = 0, began = false, failed = 0;   // (jobs it has not answered yet; the wait before it ends; has one ever answered; how often it did not start)
let asking = '';                                    // (what it was asked last, for the note a page leaves of itself: src/main.js deathClue)
const give = (msg) => { out++; clearTimeout(resting); asking = `${msg.parked ? 'parked' : msg.thin || msg.light ? 'thin' : 'car'} ${msg.id}`; worker.postMessage(msg); };
export const carWork = () => (out > 0 ? asking : '');
function endWorker() {
  if (!worker || out > 0) return;
  worker.onmessage = worker.onerror = null;
  worker.terminate();
  worker = null;
}
// Has it ever done a job here? Then what it does not do is asked for again or left out on a phone, never done on the page (parked.js)
export const carWorkerWorks = () => began;
function startWorker() {
  if (!workerOk) return null;
  if (worker) return worker;
  try {
    worker = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' });
  } catch (e) { console.warn('car worker unavailable', e); workerOk = false; return null; }
  out = 0;
  worker.postMessage({ city, offScan: STEALTH });
  worker.onmessage = (e) => {
    const t0 = performance.now();
    if (!e.data.error) began = true;
    if (--out <= 0 && REST) { clearTimeout(resting); resting = setTimeout(endWorker, REST); }
    try { carMessage(e); } finally { outside.note('car', t0); }      // (time outside the game's frame: src/hitches.js)
  };
  const carMessage = (e) => {
    const { id, key, data, error } = e.data;
    if (key != null) {                                 // an answer for the parked cars
      const done = asked.get(key);
      asked.delete(key);
      if (error) console.warn('car worker', id, error);
      done?.(error ? null : data);
      return;
    }
    if (error) {
      pending.delete(id);
      if (unwanted.delete(id) || templates.has(id)) return;
      console.warn('car worker', id, error); workerOk = false; return;
    }
    // (put together in the work queue, a part a step: until then it is still being waited for)
    jobs.add(function* carFromWorker() {
      const left = () => { const t = unwanted.has(id) || templates.has(id); if (t) { pending.delete(id); unwanted.delete(id); } return t; };
      if (left()) return;
      try {
        const T = yield* deserializeSteps(data);
        T.setLights = (o = {}) => applyLights(T, o);
        if (T.soot) { T.sootFor = SOOT[id]; T.setSoot = (k) => T.sootFor(T, k); }
        yield;
        if (left()) return;                          // (let go of, or built here, meanwhile)
        if (T.glbArgs) useGlbBody(T, T.glbArgs.file, T.glbArgs.opts);
        pending.delete(id);
        adopt(id, T);
      } catch (err) { console.warn('car from worker', id, err); pending.delete(id); workerOk = false; }
    }, 'a car from the worker');
  };
  worker.onerror = (e) => {
    console.warn('car worker failed', e.message);
    workerOk = false;
    // (one that has worked here before was only not to be had this time, the line gone for a moment: tried again in 6 s, twice in all)
    if (began && ++failed < 3) {
      worker.onmessage = worker.onerror = null; worker.terminate(); worker = null;
      setTimeout(() => { workerOk = true; }, 6000);
    }
    pending.clear(); for (const done of asked.values()) done(null); asked.clear();
  };
  return worker;
}
const SOOT = { passat: setPassatSoot };

// Other work for the worker than a player's car. Each resolves with null where there is no worker or it
// failed: then the page does the work itself.
const asked = new Map();
let askKey = 0;
function ask(msg) {
  return new Promise((resolve) => {
    if (!(BUILDERS[msg.id] || LEGENDS[msg.id]) || !startWorker()) { resolve(null); return; }
    const key = ++askKey;
    // (no answer in 20 s: done on the page after all)
    const timer = setTimeout(() => { if (asked.delete(key)) resolve(null); }, 20000);
    asked.set(key, (data) => { clearTimeout(timer); resolve(data); });
    give({ ...msg, key });
  });
}
// a parked car's model, near and far versions and all, as data (src/world/parkedbake.js)
export const buildParkedInWorker = (id, opts, parked) => ask({ id, opts, parked });
// a triangle list thinned in the worker (src/world/parkedbake.js: thin); null where the page has to do it
export const thinInWorker = (id, index, vp, target) => ask({ id, thin: { index, vp, target } });
// a lighter list of triangles over a piece's own corners (src/cars/lighten.js: { pos, nrm, uv, list, err }), null without a worker
export const lightenInWorker = (id, light) => ask({ id, light });

// The pixels of a picture that the worker sent as a file (serial.js: userData.packed), as a Uint8Array.
// In a small worker of its own where the browser can, else here on the page.
let unpacker = null, unpackerOk = typeof Worker !== 'undefined' && typeof OffscreenCanvas !== 'undefined' && typeof window !== 'undefined';
const unpacking = new Map();
let unpackKey = 0;
async function unpackHere(blob) {
  const bm = await createImageBitmap(blob);
  const c = document.createElement('canvas');
  c.width = bm.width; c.height = bm.height;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(bm, 0, 0);
  bm.close?.();
  const d = g.getImageData(0, 0, c.width, c.height).data;
  c.width = c.height = 0;
  return new Uint8Array(d.buffer);
}
export function unpackPicture(blob) {
  if (unpackerOk && !unpacker) {
    try {
      unpacker = new Worker(new URL('./unpack-worker.js', import.meta.url), { type: 'module' });
      unpacker.onmessage = (e) => { const done = unpacking.get(e.data.key); unpacking.delete(e.data.key); done?.(e.data.error ? null : e.data.data); };
      unpacker.onerror = () => { unpackerOk = false; for (const done of unpacking.values()) done(null); unpacking.clear(); };
    } catch { unpackerOk = false; }
  }
  if (!unpackerOk) return unpackHere(blob);
  return new Promise((resolve) => {
    const key = ++unpackKey;
    const timer = setTimeout(() => { if (unpacking.delete(key)) resolve(null); }, 10000);
    unpacking.set(key, (data) => { clearTimeout(timer); resolve(data); });
    unpacker.postMessage({ key, blob });
  }).then((data) => data || unpackHere(blob));
}
// a car built with the builder's options (a parked one with a scanned body: the body is put on here)
export function buildCarInWorker(id, opts) {
  return ask({ id, opts }).then((data) => {
    if (!data) return null;
    try {
      const T = deserializeCar(data);
      T.setLights = (o = {}) => applyLights(T, o);
      if (T.soot) { T.sootFor = SOOT[id]; T.setSoot = (k) => T.sootFor(T, k); }
      if (T.glbArgs) useGlbBody(T, T.glbArgs.file, T.glbArgs.opts);
      return T;
    } catch (err) { console.warn('car from worker', id, err); return null; }
  });
}

// Is this car's template ready for instanceCarModel? If not, it is built in the worker (true once it
// is back). now: the car is needed straight away and may be built here if there is no worker.
export function requestCarModel(id, now = false) {
  if (!BUILDERS[id]) return true;                     // (instanceCarModel throws: a placeholder is used)
  unwanted.delete(id);
  if (templates.has(id)) return true;
  // (a worker that hasn't answered in 15 s is given up on)
  if (now && pending.has(id) && performance.now() - pending.get(id) > 15000) { console.warn('car worker too slow', id); workerOk = false; }
  if (startWorker()) {
    if (!pending.has(id)) { pending.set(id, performance.now()); give({ id }); }
    return false;
  }
  if (!now) return false;
  try { template(id); } catch { /* instanceCarModel throws again: a placeholder is used */ }
  return true;
}

// A phone lets go of a kind of car no other player near it drives any more (multiplayer.js, LEAN_KINDS), once
// every copy of it is gone: free(group) frees its geometry, materials and pictures (freeModel in main.js).
// is a car of this kind kept for other players' copies? (our own car change leaves its shared scanned body alone then)
export const hasCarModel = (id) => !!templates.get(id);
export function dropCarModel(id, free) {
  if (pending.has(id)) unwanted.add(id);
  const T = templates.get(id);
  if (!T) return;
  templates.delete(id);
  T.group.userData.dropped = true;     // (toCard in main.js stops sending it to the graphics card)
  // (its lighter forms' own triangle lists: their corners are the pieces', freed with them)
  T.group.traverse((o) => { const l = o.isMesh && LODS.get(o.geometry); if (l) { LODS.delete(o.geometry); for (const k of Object.keys(l.attributes)) l.deleteAttribute(k); l.dispose(); } });
  free(T.group);
}

export function instanceCarModel(id) {
  const T = template(id);
  const car = {
    group: new THREE.Group(),
    wheelRadius: T.wheelRadius, wheelbase: T.wheelbase, track: T.track, size: T.size,
    lights: { brake: false, reverse: false, headlights: false },
  };
  car.group.name = T.group.name;
  car.setLights = (o = {}) => { if (car.lit) applyLights(car, o); else Object.assign(car.lights, o); };
  if (T.sootFor) car.setSoot = (k) => { if (car.soot) T.sootFor(car, k); };
  fill(car, T);
  // a scanned body still loading: copy the car again once it is on the template
  if (T.ready && !T.glbLoaded) T.ready.then(() => { if (T.glbLoaded) fill(car, T); });
  // false while the template is being made ready (shaders compiled, pictures and model on the graphics card), or
  // this copy is not yet of the template as it now is (its scanned body just came): multiplayer.js waits with
  // showing the car
  Object.defineProperty(car, 'warmed', { get: () => T.warmed !== false && car.glbLoaded === !!T.glbLoaded });
  return car;
}

function fill(car, T) {
  const g = car.group;
  for (const c of [...g.children]) g.remove(c);
  const objs = new Map(), mats = new Map();
  const own = (m) => {
    if (!mats.has(m)) {
      const c = m.clone();
      delete c.userData.shared; delete c.userData.glb;   // (this copy's own: freed with it, see freeModel in main.js)
      // (onBeforeCompile is not copied by clone(); those used here read their uniforms from this.userData)
      if (Object.hasOwn(m, 'onBeforeCompile')) c.onBeforeCompile = m.onBeforeCompile;
      if (Object.hasOwn(m, 'customProgramCacheKey')) c.customProgramCacheKey = m.customProgramCacheKey;
      mats.set(m, c);
    }
    return mats.get(m);
  };
  for (const src of T.group.children) {
    const dst = src.clone(true);
    const a = [], b = [];
    src.traverse((o) => a.push(o)); dst.traverse((o) => b.push(o));
    a.forEach((o, i) => objs.set(o, b[i]));
    g.add(dst);
  }
  // lamp and soot materials are the copy's own; every other material stays shared with the template
  const swap = (m) => { const c = own(m); for (const [o, d] of objs) if (o.material === m) d.material = c; return c; };
  car.lit = T.lit ? Object.fromEntries(Object.entries(T.lit).map(([k, m]) => [k, m && swap(m)])) : null;
  car.glbGlow = T.glbGlow;
  car.glbLoaded = !!T.glbLoaded;
  car.triangles = T.triangles;
  car.plates = T.group.userData.plates;
  car.wheels = T.wheels && Object.fromEntries(Object.entries(T.wheels).map(([k, w]) => [k, { steer: objs.get(w.steer), spin: objs.get(w.spin) }]));
  if (T.soot) {
    const s = T.soot, mesh = objs.get(s.mesh), shell = s.shell && objs.get(s.shell);
    if (mesh) mesh.material = swap(s.mesh.material);
    if (shell) shell.material = swap(s.shell.material);
    car.soot = { k: car.soot?.k ?? 0, mesh, shell };
    car.setSoot(car.soot.k);
  }
  applyLights(car, {});
  // (a scanned body came: its own plate sheets carry the player's plate now)
  if (car.plateText) setCarPlate(car, car.plateText);
}
