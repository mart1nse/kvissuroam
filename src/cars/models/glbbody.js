// Swaps a procedural car body for a scanned GLB body once the file has loaded.
// The procedural car is shown until then (and stays if loading fails), and its wheels are kept:
// the GLB has its wheels cut out and is already in game axes (metres, front -z, ground y = 0).
// The GLB's emissive texture holds the tail lamps; they follow setLights like the procedural lamps.
// A scan may carry its tail lamps as a mesh of their own with a finer picture (material 'lamps', the
// Impreza), its headlamps too (material 'headlamps', the 530d: lit whenever the lights are on, brakes or not), and bare metal parts with their colour in the vertices (material 'pipe', its tailpipe).
import { countryPlates } from '../plate.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { sharedKtx2 } from '../../ktx2.js';
import { jobs } from '../../jobs.js';
import { warm } from '../../warm.js';
import { CAR_BACK } from '../carback.js';
import { shinePaint } from '../paintshine.js';
import { bakeCarAOSteps, aoFill, carAOBox } from '../carao.js';
import { scanKind, solidKind, darkPicture } from '../carkinds.js';

// The body's picture packed (KTX2 beside the GLB, tools/bake/car-ktx2.mjs; Martin, 17 Dec 2026, of the night's ideas:
// "smaller car body pictures"): its 2048 JPG was 22 MB on the graphics card with its mipmaps for every kind of car on the
// page, packed it is 2.8 to 5.6. main.js tells the loader the renderer (what the card reads packed); a car loaded before
// that, a card or a file that cannot, and ?carktx=0 keep the GLB's own JPG.
// small: keep a small unpacked copy of the JPG as well, for the parked cars' far versions, which are coloured a triangle at a
// time off the picture (sampler in src/world/parkedbake.js; a packed picture cannot be read on the page, and from 17 to
// 22 Dec 2026 no scanned car was parked anywhere on a computer).
let ktx = null, keepSmall = false;
export function carKtx2(renderer, small = false) {
  keepSmall = small;
  if (ktx !== null || typeof location === 'undefined' || /[?&]carktx=0/.test(location.search)) return;
  try {
    ktx = sharedKtx2(renderer, 1);
  } catch (err) { console.warn('car bodies: no KTX2', err); ktx = false; }
}
const packedBody = (url) => (ktx ? ktx.loadAsync(url.replace(/\.glb(\?.*)?$/, '.body.ktx2$1')).catch((err) => { console.warn('car body: no KTX2', err); return null; }) : Promise.resolve(null));

const cache = new Map();
function load(url) {
  if (!cache.has(url)) {
    cache.set(url, Promise.all([new GLTFLoader().loadAsync(url), packedBody(url)]).then(async ([g, packed]) => {
      const meshes = [];
      g.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
      countryPlates(url.split('/').pop().replace(/\.glb.*$/, ''), meshes);     // (the city's country's: cars/plate.js)
      // the textured body gets a clear coat like the procedural paint; the glass keeps its own material
      for (const m of meshes) {
        if (!m.material.map) continue;
        // (the body's picture packed in place of the JPG: same placing on the shape, the JPG's bitmap let go)
        if (packed && /body$/.test(m.material.name) && m.material.map !== packed) {
          const old = m.material.map;
          packed.colorSpace = old.colorSpace; packed.anisotropy = old.anisotropy; packed.wrapS = old.wrapS; packed.wrapT = old.wrapT;
          packed.channel = old.channel; packed.flipY = false; packed.name = old.name;
          // (the page's copy, 5.6 MB a kind of car on a computer and 2.8 on a phone, goes once the card has the picture, and
          // the card keeps it from then on, also when the last car of the kind goes: freeModel in main.js)
          packed.onUpdate = () => { packed.onUpdate = null; for (const l of packed.mipmaps) l.data = null; packed.userData.onCard = true; };
          m.material.map = packed;
          if (keepSmall && old.image && typeof createImageBitmap === 'function') packed.userData.small = await createImageBitmap(old.image, { resizeWidth: 512, resizeHeight: 512 }).catch(() => null);
          old.image?.close?.(); old.dispose();
        }
        const s = m.material, matt = s.name.startsWith('ov_') || s.name === 'bay' || s.name === 'matt';   // (bay: the Focus WRC's engine bay, seen with its bonnet up; matt: the F40's black mesh and grilles on its lamp picture)
        m.material = new THREE.MeshPhysicalMaterial({
          map: s.map, metalnessMap: s.metalnessMap, roughnessMap: s.roughnessMap, normalMap: s.normalMap,
          emissiveMap: s.emissiveMap, emissive: 0xffffff, emissiveIntensity: 0,
          metalness: s.metalness, roughness: s.roughness, clearcoat: matt ? 0 : 0.5, clearcoatRoughness: 0.08, side: s.side,
          alphaTest: s.alphaTest, name: s.name, specularIntensity: matt ? 0.15 : 1,   // matt plates: sky glare greys the lettering
          // plates and badges are flat quads a few mm proud of the body: keep them from z-fighting at a distance
          polygonOffset: s.name.startsWith('ov_'), polygonOffsetFactor: -2, polygonOffsetUnits: -2,
        });
        if (/(body|bonnet)$/.test(s.name)) shinePaint(m.material);
        m.material.userData.lit = !!s.emissiveMap;     // (tail lamps on its picture: they follow setLights)
        s.dispose();
        const back = CAR_BACK[url.split('/').pop().replace(/\.glb.*$/, '')];
        if (back !== undefined) m.material.userData.carBack = back;   // (src/cars/carback.js)
      }
      for (const m of meshes) scanKind(m);              // (few kinds for all the scans: src/cars/carkinds.js)
      // These pictures belong to every car of this kind (the player's, parked ones, other players') and stay
      // in this cache: when the player changes car they are freed from the graphics card (freeModel in
      // main.js) and sent again from their image when this car is next drawn. So on phones and in light
      // mode the picture shrinker (phonetex.js) must not swap their image for its small stand-in, or the
      // body comes back as a smear of the scan's 256 px pieces (Martin, 2026-11-21).
      for (const m of meshes) for (const v of Object.values(m.material)) if (v?.isTexture) v.userData.keepImage = true;
      // (and they are worn by other players' cars of this kind as well: a car change frees them only when no other
      // car of the kind is on the page, see freeModel in main.js)
      for (const m of meshes) {
        m.geometry.userData.glb = m.material.userData.glb = true;
        for (const v of Object.values(m.material)) if (v?.isTexture) v.userData.glb = true;
      }
      return meshes;
    }));
  }
  return cache.get(url);
}

// Only the scan's triangles near this arch can stop a ray (rays start on the hub axis and reach r + 0.02),
// so the rays are tested against those alone, double sided like the old THREE.Raycaster probe: the same
// liner as before in a few milliseconds instead of a second or more (it froze the game when another
// player in one of these cars came online).
// (four thousand of the scan's triangles a go, in a plain function: a phone's step for one liner was 21 ms, 23 Dec 2026)
function archSome(out, P, I, t0, t1, lo, hi) {
  for (let t = t0; t < t1; t += 3) {
    const a = (I ? I[t] : t) * 3, b = (I ? I[t + 1] : t + 1) * 3, c = (I ? I[t + 2] : t + 2) * 3;
    let skip = false;
    for (let k = 0; k < 3 && !skip; k++) {
      const va = P[a + k], vb = P[b + k], vc = P[c + k];
      if ((va < lo[k] && vb < lo[k] && vc < lo[k]) || (va > hi[k] && vb > hi[k] && vc > hi[k])) skip = true;
    }
    if (!skip) out.push(P[a], P[a + 1], P[a + 2], P[b], P[b + 1], P[b + 2], P[c], P[c + 1], P[c + 2]);
  }
}
function* archTris(meshes, p, x0, x1, reach) {
  const lo = [Math.min(x0, x1), p.y - reach, p.z - reach], hi = [Math.max(x0, x1), p.y + reach, p.z + reach];
  const out = [];
  for (const m of meshes) {
    const P = m.geometry.attributes.position.array, I = m.geometry.index?.array;
    const n = I ? I.length : P.length / 3;
    for (let t = 0; t < n; t += 12000) { archSome(out, P, I, t, Math.min(n, t + 12000), lo, hi); if (jobs.late()) yield; }
  }
  return out;
}
// nearest hit distance along d from o within far (either face), or Infinity
function nearestHit(T, ox, oy, oz, dx, dy, dz, far) {
  let best = Infinity;
  for (let i = 0; i < T.length; i += 9) {
    const e1x = T[i + 3] - T[i], e1y = T[i + 4] - T[i + 1], e1z = T[i + 5] - T[i + 2];
    const e2x = T[i + 6] - T[i], e2y = T[i + 7] - T[i + 1], e2z = T[i + 8] - T[i + 2];
    const px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x;
    const det = e1x * px + e1y * py + e1z * pz;
    if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, tx = ox - T[i], ty = oy - T[i + 1], tz = oz - T[i + 2];
    const u = (tx * px + ty * py + tz * pz) * inv;
    if (u < 0 || u > 1) continue;
    const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x;
    const v = (dx * qx + dy * qy + dz * qz) * inv;
    if (v < 0 || u + v > 1) continue;
    const t = (e2x * qx + e2y * qy + e2z * qz) * inv;
    if (t >= 0 && t <= far && t < best) best = t;
  }
  return best;
}
// a liner's shape depends only on the scan, the hub and the options: worked out once per car type
const liners = new Map();
function* archLiner(meshes, p, opts, rMin) {
  const key = `${meshes[0]?.geometry.uuid}|${p.x.toFixed(4)},${p.y.toFixed(4)},${p.z.toFixed(4)}|${JSON.stringify(opts)}|${rMin.toFixed(4)}`;
  let geo = liners.get(key);
  if (!geo) { liners.set(key, (geo = yield* archLinerGeometry(meshes, p, opts, rMin))); geo.userData.shared = true; }
  return new THREE.Mesh(geo, solidKind(linerMat));
}
function* archLinerGeometry(meshes, p, { r, len, inset, steps = 28 }, rMin) {
  const sx = Math.sign(p.x), x0 = p.x - sx * inset, x1 = x0 - sx * len;
  const a0 = -0.35, a1 = Math.PI + 0.35, rad = [];
  const far = r + 0.02, T = yield* archTris(meshes, p, x0, x1, far);
  for (let i = 0; i <= steps; i++) {
    const a = a0 + (a1 - a0) * i / steps;
    const dy = Math.sin(a), dz = -Math.cos(a);
    let best = r;
    for (let k = 0; k <= 4; k++) { const x = x0 + (x1 - x0) * k / 4;
      const hit = nearestHit(T, x, p.y, p.z, 0, dy, dz, far);
      if (hit < Infinity) best = Math.min(best, hit - 0.012);
    }
    if (jobs.late()) yield;
    rad.push(Math.max(best, rMin));   // hits inside that are scan bits in the arch, not bodywork
  }
  // a ray that slipped through a vent or gap in the scan must not push the liner out through the panel
  const raw = rad.slice();
  for (let i = 0; i <= steps; i++) rad[i] = Math.min(...raw.slice(Math.max(0, i - 2), i + 3));
  // tube strip (x0..x1) plus an end wall at x1, both following rad[]
  const pos = [], idx = [];
  for (let i = 0; i <= steps; i++) {
    const a = a0 + (a1 - a0) * i / steps, y = Math.sin(a) * rad[i], z = -Math.cos(a) * rad[i];
    pos.push(x0, p.y + y, p.z + z, x1, p.y + y, p.z + z);
  }
  for (let i = 0; i < steps; i++) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  const c = pos.length / 3; pos.push(x1, p.y, p.z);
  for (let i = 0; i < steps; i++) idx.push(c, i * 2 + 1, i * 2 + 3);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  g.setAttribute('color', new THREE.Float32BufferAttribute(new Float32Array(pos.length).fill(1), 3));     // (a kind of the scans' bare parts: carkinds.js)
  return g;
}
const linerMat = new THREE.MeshStandardMaterial({ color: 0x0b0b0c, roughness: 1, metalness: 0, side: THREE.DoubleSide, vertexColors: true });
linerMat.userData.shared = true;
// tail: emissive intensity with { brake, tail (headlights on) }
// wheelOut: { front, rear } metres to push the visible wheels outward to sit flush with the scanned arches
// lower: metres to drop the scanned body (and its arch liners) relative to the wheels
// onLoad(meshes, car): called once the scanned body is on the car (for extras shaped to it); a name in
// glbHooks, so that a car built in the worker (worker.js) can have its scan put on in the page
export const glbHooks = {};
function scanMesh(geometry, material) {
  const m = new THREE.Mesh(geometry, material);
  m.castShadow = material.name !== 'lensglass'; m.receiveShadow = true;   // (lensglass: the F40's see-through headlamp covers, no shadow on the lamps under them)
  return m;
}
// the programs of these pieces asked for ahead, on meshes of their own that are never drawn; `done` once each has had its first use
function askFor(pieces) {
  const g = new THREE.Group(), asked = { done: false }, end = () => { asked.done = true; };
  for (const p of pieces) g.add(scanMesh(p.geometry, p.material));
  try { warm.ready(g).then(end, end); } catch (e) { end(); }
  return asked;
}
// The back of the player's own car by a finer picture (Martin, 2 Jan 2027: "any options for fully sharp car from the near chase visible parts"; `opts.rear`,
// computers; `?rearfine=0`): the scan's has some 170 dots a metre there where the near chase view shows 450. tools/cars/gt3rs/rear.py draws one of 1024 a
// metre and a list of the triangles that wear it, tools/cars/rear the other scans' (he, the same day: "looks good, add to other cars too"); where the scan
// has lamps that glow in its own picture, those are a second, smaller one (`plan.glow`). Those are drawn as a piece of their own over the same corners, where each stands in the picture worked
// out here; so a picture (3 to 6 MB on the card, let go with the car), a drawing and a list of places more, no corner, program or pixel.
const REAR_FINE = typeof location === 'undefined' || !/[?&]rearfine=0/.test(location.search);
function rearOf(file) {
  const got = { done: false, tex: null, glow: null, plan: null }, base = `${import.meta.env.BASE_URL}models/${file.replace(/\.glb$/, '.rear')}`;
  Promise.all([ktx.loadAsync(`${base}.ktx2`), fetch(`${base}.json`).then((a) => (a.ok ? a.json() : Promise.reject(new Error(a.status))))])
    .then(async ([tex, plan]) => { got.glow = plan.glow ? await ktx.loadAsync(`${base}glow.ktx2`) : null; got.tex = tex; got.plan = plan; }).catch((e) => console.warn('car rear: no picture', e)).finally(() => { got.done = true; });
  return got;
}
const halves = new Map();                // (a scan's shape in two, [the rest, the back]: made once, kept as the scan is)
function halvesOf(g, { box: [x0, x1, v0, v1], tilt, n, tris }) {
  if (halves.has(g)) return halves.get(g);
  const I = g.index?.array, P = g.attributes.position;
  if (!I || I.length !== n * 3) return null;                   // (another scan than the one the picture was made for)
  const bits = Uint8Array.from(atob(tris), (c) => c.charCodeAt(0)), a = [], b = [], uv = new Float32Array(P.count * 2), s = Math.sin(tilt * Math.PI / 180), c = Math.cos(tilt * Math.PI / 180);
  for (let t = 0; t < n; t++) { const to = bits[t >> 3] >> (t & 7) & 1 ? b : a; to.push(I[t * 3], I[t * 3 + 1], I[t * 3 + 2]); }
  for (let i = 0; i < P.count; i++) { uv[i * 2] = (P.getX(i) - x0) / (x1 - x0); uv[i * 2 + 1] = (v1 - P.getY(i) * c + P.getZ(i) * s) / (v1 - v0); }
  if (!g.boundingSphere) g.computeBoundingSphere();
  if (!g.boundingBox) g.computeBoundingBox();
  const two = [a, b].map((list) => {
    const h = new THREE.BufferGeometry();
    for (const k of Object.keys(g.attributes)) h.setAttribute(k, g.attributes[k]);
    h.setIndex(new THREE.BufferAttribute(new I.constructor(list), 1)); h.boundingSphere = g.boundingSphere; h.boundingBox = g.boundingBox; h.userData.glb = true;
    return h;
  });
  two[1].setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  halves.set(g, two);
  return two;
}
// the body's piece gives its back to one with the finer picture, handed back
function giveRear(body, { tex, glow, plan }) {
  const two = halvesOf(body.geometry, plan), old = body.material.map;
  if (!two) return null;
  for (const t of glow ? [tex, glow] : [tex]) {
    t.colorSpace = old.colorSpace; t.anisotropy = old.anisotropy; t.flipY = false; t.name = 'car rear'; t.userData.keepImage = true;
    t.onUpdate = () => { t.onUpdate = null; for (const l of t.mipmaps) l.data = null; };          // (the page's copy goes once the card has it)
  }
  const m = body.material.clone(), back = scanMesh(two[1], m);
  m.map = tex; m.emissiveMap = glow || darkPicture(); m.userData.lit = !!glow;                   // (none: the lamps are pieces of their own)
  body.geometry = two[0];
  back.name = body.name; back.position.copy(body.position);
  return back;
}
const LIT_AS = { lamps: 'glbLamps', headlamps: 'glbHead' };   // (which of car.lit a lit material of the body is; any other: glb)
export function useGlbBody(car, file, opts = {}) {
  // (no page here, in the worker or in node: the page puts the scan on, see deserializeCar)
  if (typeof window === 'undefined') { car.glbArgs = { file, opts }; return car; }
  const { tail = 0.3, brake = 2, head = 1, liner = { r: 0.5, len: 0.42, inset: 0.12, gap: 0.035 }, wheelOut = null, lower = 0 } = opts;
  const onLoad = typeof opts.onLoad === 'string' ? glbHooks[opts.onLoad] : opts.onLoad;
  // (setLights is applyLights in kit.js: it lights car.lit.glb, .glbLamps and .glbHead, set below, with these intensities)
  car.glbGlow = { tail, brake, head };
  // the stand-in's own parts, hidden once the scan is on (not what the game puts on the car meanwhile: the thumbs up
  // board in the back window, src/kudos.js, was hidden with them when the scan came after it, Martin 30 Nov)
  const standIn = [...car.group.children];
  // resolves once the scanned body is on (or failed to load): instanceCarModel copies the car again then
  // (Martin 2026-11-25, stutters with 90 online: putting the scan on, its extras and the four arch liners were one
  // piece of 25 to 105 ms on the page whenever the first car of a scanned kind arrived, another player's too. Now
  // steps in the work queue: while somebody drives each liner and the extras get a frame of their own, and behind
  // the menu or in the garage it all runs at once as before. onLoad may be a generator and stop on the way itself.)
  const put = function* (meshes) {
    // the pieces as they are worn: the lamps' materials each car's own (car.lit), and all of them the player's own car's, which alone takes the
    // contact shading (car.ownAO, set by setCar in main.js; src/cars/carao.js), so other cars' materials never read the shapes' corners for it.
    // Marked for it from the start, over corners that say none until they are baked below: one program each, not one now and another then
    const steers = new Set(Object.values(car.wheels).map((w) => w.steer)), own = !!car.ownAO, name = `${car.group.name}_glb`;
    const pieces = meshes.map((src) => {
      const mine = own || !!src.material.userData.lit, m = scanMesh(src.geometry, mine ? src.material.clone() : src.material), g = src.geometry;
      if (mine) delete m.material.userData.glb;                  // (freed with the car)
      if (own && m.material.isMeshStandardMaterial) {
        m.material.userData.carAO = true;
        if (!g.attributes.carAO) g.setAttribute('carAO', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count), 1, true));
      }
      m.name = name; m.position.y = -lower;
      return m;
    });
    // (the player's own car stands in the picture already: on a computer its scan's programs are built before the stand-in goes, or the drawing
    // that first shows the scan waits for them, 3 s and more for each on Windows; 26 Dec 2026, /stats. A minute at most. And while somebody
    // drives the stand-in stays until the warmer lets the scan in, so no moment is without a body)
    const asked = own ? askFor(pieces) : null, wells = {};
    const out = (k, w) => (wheelOut ? Math.sign(w.steer.position.x) * (k[0] === 'f' ? wheelOut.front : wheelOut.rear) : 0);
    const well = (w, dx) => { const p = w.steer.position.clone(); p.x += dx; p.y += lower - (w.steer.userData.susY || 0); return archLiner(meshes, p, liner, p.y + (liner.gap ?? 0.035)); };   // (where the wheel stands at rest: src/cars/suspension.js)
    // The own car's contact shading (once a kind: the scan's own picture has some, so less of it) and its wheel wells are worked out while its
    // programs are being built, before the scan is shown: after them an old laptop had it all on the road, 133 ms at once in Toomemägi's
    // first corner (Martin, 30 Dec 2026). For the first step, which looks at the car, the scan stands in it and the stand-in does not.
    // Computers alone: a phone does not wait for the scan's programs, so there it is shown at once and shaded after, as before. Waiting for the
    // shading put the stand-in on the screen for some frames, and its picture on the card, a megapixel inside a drawing (31 Dec 2026)
    const before = own && warm.swapsAhead, rear = before && ktx && REAR_FINE && opts.rear ? rearOf(file) : null;
    if (before) {
      yield 'wait';                                              // (into the queue, a step a frame, in the garage too)
      if (!meshes[0].geometry.userData.aoBaked) {
        const hid = standIn.filter((o) => !steers.has(o) && o.visible), ws = Object.entries(car.wheels), at = ws.map(([, w]) => w.steer.position.x);
        const steps = bakeCarAOSteps(car.group, { wheels: car.wheels, receive: (o) => o.name === name, gain: 0.6, late: () => jobs.late() });
        for (const o of hid) o.visible = false;
        ws.forEach(([k, w]) => { w.steer.position.x += out(k, w); });
        car.group.add(...pieces);
        steps.next();
        car.group.remove(...pieces);
        ws.forEach(([, w], i) => { w.steer.position.x = at[i]; });
        for (const o of hid) o.visible = true;
        yield;
        yield* steps;
        meshes[0].geometry.userData.aoBaked = true;
      }
      if (liner) for (const [k, w] of Object.entries(car.wheels)) { yield; wells[k] = yield* well(w, out(k, w)); }
    }
    if (rear) {
      for (const t0 = performance.now(); !rear.done && performance.now() - t0 < 10000;) yield 'wait';
      const body = rear.plan && pieces.find((m) => /body$/.test(m.material.name)), back = body && giveRear(body, rear);
      if (back) { pieces.push(back); jobs.upload(rear.tex); if (rear.glow) jobs.upload(rear.glow); }    // (while driving, ahead of its first drawing)
      yield;
    }
    if (asked && warm.swaps(car.group)) for (const t0 = performance.now(); !asked.done && performance.now() - t0 < 60000;) yield 'wait';
    car.group.add(...pieces);
    // (by the clock, a minute at most, not by a count of steps: 240 of them were over in 4 s on a phone whose shaders took longer, and the
    // stand-in went while the scan was still held back: a car of wheels alone; Martin, 30 Dec 2026, Helsinki on his Xiaomi)
    for (const t0 = performance.now(); pieces.some((m) => warm.holding(m)) && performance.now() - t0 < 60000;) yield 'wait';
    for (const [k, w] of Object.entries(car.wheels)) w.steer.position.x += out(k, w);
    for (const o of standIn) if (!steers.has(o)) { o.visible = false; o.userData.under = true; }     // (never drawn again: no programs made for it, src/warm.js)
    car.glbLoaded = true;
    meshes.forEach((src, i) => {
      if (src.material.userData.lit) car.lit[LIT_AS[src.material.name] || 'glb'] = pieces[i].material;
      car.triangles = (car.triangles || 0) + src.geometry.index.count / 3;
    });
    if (rear?.glow && car.lit.glb) car.lit.glbBack = pieces.find((m) => m.material.map === rear.tex)?.material;
    car.setLights();
    if (own && !before && !meshes[0].geometry.userData.aoBaked) {
      yield* bakeCarAOSteps(car.group, { wheels: car.wheels, receive: (o) => o.name === name, gain: 0.6, late: () => jobs.late() });
      meshes[0].geometry.userData.aoBaked = true;
    }
    if (onLoad) {
      yield 'frame';
      const more = onLoad(meshes, car);
      if (more && typeof more.next === 'function') yield* more;
    }
    // dark wheel wells: the scan has no arch liners, so without these you would see through the car.
    // Each liner is shaped to the arch: rays from the hub find the bodywork, so it never pokes through.
    if (liner) for (const [k, w] of Object.entries(car.wheels)) {
      if (!wells[k]) yield 'frame';
      const l = wells[k] || (yield* well(w, 0)); l.position.y = -lower;
      car.group.add(l);
    }
    if (car.ownAO) { aoFill(car.group); carAOBox(car.group); }
  };
  car.ready = load(`${import.meta.env.BASE_URL}models/${file}`).then((meshes) => {
    if (!meshes.length) return undefined;
    return new Promise((done) => {
      jobs.add(function* scanOn() { try { yield* put(meshes); } catch (e) { console.warn('glb body', file, e); } finally { done(); } }, 'scanned car body');
    });
  }).catch((e) => console.warn('glb body', file, e));
  return car;
}
