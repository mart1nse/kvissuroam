// New things on their way into the picture while somebody is driving.
//
// A place that builds itself as the car comes near (a street, a map square's houses and trees, a car park)
// used to show up whole in the next frame: every new kind of surface had its shader compiled then and there,
// every picture and every model went to the graphics card in that one frame. Nothing of that is game code,
// so the game's own time stayed low, and the frame still took 0.2 to 1 s on a phone (Martin, 20 Nov: "the
// game freezing at one frame, moving on smoothly and then freezing again").
//
// Here such things are held back for a moment, unseen: their shaders are compiled in the background (where
// the browser can: KHR_parallel_shader_compile), their pictures sent a few a frame, and then they are let
// into the picture a few megabytes of model a frame. From 400 m away that half second is not seen.
//
// Only what is added to the scene inside a `warm.scope` is held: the places' own update, the work queue
// (jobs.js). Smoke, skid marks, broken glass and whatever else must be there at once are not touched.
import { EVEN_DEPTH } from './evendepth.js';
import * as THREE from 'three';
import { jobs } from './jobs.js';
import { onePassOf } from './still.js';

let renderer = null, scene = null, camera = null, depth = 0, off = false, send = null, sendBuf = null, modelMB = 3;

// ---- A short fade as a thing comes into the picture (Martin, 16 Dec 2026: "if i drive and the elements are brought in -
// would it be possible that they appear with a very short fade? ... but only if it does not cost anything").
// A see-through fade would cost: a material made see-through is another program (three.js's OPAQUE), and a dithered
// cut (`discard`) in every program takes the graphics card's early depth test away from every opaque pixel, on an
// iPhone its hidden-surface removal. So a thing comes out of the haze instead: for its first FADE_MS it is drawn in the
// haze's colour, then in its own, as if it had stood further back in the haze and come forward. One line in three.js's
// own fog lines (every material with fog has them, made before any program is: no program more), reading a uniform
// that no material knows of, so three.js never writes it and the graphics card keeps it at 0 (nothing happens). While a
// thing fades, its own drawing sets that uniform in its programs just before it and puts 0 back just after
// (`fadeBefore`, `fadeAfter`): a uniform each and the program bound for it and back, for the things fading, for FADE_MS. Only
// opaque things with fog and no drawing hooks of their own fade; a near form swapped in for a far one (`holding`) never
// does, or the far one would flash haze. `?fadein=0` off.
const FADE_MS = 350, FADE_MAX = 40;     // (more at once than that come in as before)
const FADE_ON = !/[?&]fadein=0/.test(typeof location !== 'undefined' ? location.search : '');
THREE.ShaderChunk.fog_pars_fragment = THREE.ShaderChunk.fog_pars_fragment.replace('uniform vec3 fogColor;', 'uniform vec3 fogColor;\n\tuniform float fadeOut;');
{
  const f = THREE.ShaderChunk.fog_fragment, at = f.lastIndexOf('#endif');
  THREE.ShaderChunk.fog_fragment = f.slice(0, at) + '\tif ( fadeOut > 0.0 ) gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fadeOut );\n' + f.slice(at);
}
const fading = [];             // things fading in, with userData.fadeT0 and userData.fadeOut
const swaps = new WeakSet();   // near forms swapped in for a far one: shown at once
const fadeAddr = new WeakMap();  // program -> its fadeOut uniform's place (null: none)
const PROTO_BEFORE = THREE.Object3D.prototype.onBeforeRender, PROTO_AFTER = THREE.Object3D.prototype.onAfterRender;
let boundProg = null;           // the program three.js has bound now (its state's useProgram, followed in init)
function setFade(material, v) {
  const ps = renderer.properties.get(material).programs;
  if (!ps) return;
  const gl = renderer.getContext();
  for (const p of ps.values()) {
    let a = fadeAddr.get(p);
    if (a === undefined) { a = p.getUniforms().map.fadeOut?.addr ?? null; fadeAddr.set(p, a); }
    if (a === null) continue;
    // (bound for the one call and the program three.js had put back, so its state still holds and nothing is set again)
    if (p.program === boundProg) gl.uniform1f(a, v);
    else { gl.useProgram(p.program); gl.uniform1f(a, v); gl.useProgram(boundProg); }
  }
}
function fadeBefore(r, s, c, g, material) { setFade(material, this.userData.fadeOut); }
function fadeAfter(r, s, c, g, material) { setFade(material, 0); }
function fades(o) {
  if (!FADE_ON || fading.length >= FADE_MAX || swaps.has(o) || o.onBeforeRender !== PROTO_BEFORE || o.onAfterRender !== PROTO_AFTER) return false;
  const ms = o.material;
  if (!ms) return false;
  if (Array.isArray(ms)) { for (const m of ms) if (!opaqueFog(m)) return false; return ms.length > 0; }
  return opaqueFog(ms);
}
const opaqueFog = (m) => !!m && m.fog === true && m.transparent !== true && m.blending === THREE.NormalBlending && m.visible !== false;
function fadeIn(o) {
  o.userData.fadeT0 = now();
  o.userData.fadeOut = 1;
  o.onBeforeRender = fadeBefore;
  o.onAfterRender = fadeAfter;
  fading.push(o);
}
function fadeTick() {
  const t = now();
  for (let i = fading.length - 1; i >= 0; i--) {
    const o = fading[i], u = Math.max(0, (t - o.userData.fadeT0) / FADE_MS);
    if (u < 1) { o.userData.fadeOut = (1 - u) * (1 - u); continue; }
    o.onBeforeRender = PROTO_BEFORE; o.onAfterRender = PROTO_AFTER;
    o.userData.fadeOut = 0;
    fading[i] = fading[fading.length - 1]; fading.pop();
  }
}
const held = new Map();        // object -> the layers it is drawn in (0 while held)
const since = new WeakMap();   // object -> when it was held
const fresh = [];              // held objects in the order they came
let stage = null;              // the batch being made ready: { list, mats, tex, k, t0, shown }
// what the last tick did, for a hitch named "building (warmer)" (Martin, 18 Dec 2026, his Xiaomi up Jakobi tõus: "the
// longest: 250 ms building (warmer), 242 ms building (warmer)" said nothing of which of its steps): main.js reads it
let did = '';
const nameOf = (o) => { const names = []; for (let q = o; q && names.length < 3; q = q.parent) if (q.name) names.push(q.name); return names.join(' < '); };
const now = () => performance.now();
const DRAWN = (o) => o.isMesh || o.isPoints || o.isLine || o.isSprite;
const attached = (o) => { for (let p = o; p; p = p.parent) if (p === scene) return true; return false; };
const seen = (o) => { for (let p = o; p && p !== scene; p = p.parent) if (!p.visible) return false; return true; };

function hold(root) {
  root.traverse((o) => {
    if (!DRAWN(o) || held.has(o) || o.layers.mask === 0) return;
    held.set(o, o.layers.mask);
    since.set(o, now());
    o.layers.mask = 0;
    fresh.push(o);
  });
}
function show(o, fade = false) {
  const mask = held.get(o);
  if (mask === undefined) return;
  held.delete(o);
  o.layers.mask |= mask;
  if (fade && fades(o)) fadeIn(o);
}
// megabytes of model an object sends to the graphics card when first drawn (0 when its geometry is there already)
const sent = new WeakSet();
function weight(o) {
  const g = o.geometry;
  if (!g || sent.has(g)) return 0;
  sent.add(g);
  let n = g.index?.array?.byteLength || 0;       // (no array: let go once the card had it, src/world/parked.js)
  for (const k in g.attributes) n += g.attributes[k].array?.byteLength || 0;
  return n / 1048576;
}
// a model of over 3 MB not yet on the card, and its buffers one by one: [position, name, attribute, index]
const bytesOf = (g) => { let n = g.index?.array?.byteLength || 0; for (const k in g.attributes) n += g.attributes[k].array?.byteLength || 0; return n; };
const big = (o) => { const g = o.geometry; return !!g && !sent.has(g) && !!g.attributes?.position?.array && !g.attributes.position.isInterleavedBufferAttribute && bytesOf(g) > 3 * 1048576; };
// A model drawn only near the camera (`userData.within`, src/still.js) or a piece of copies: let in, it is not drawn
// until the car comes near, so its buffers went to the card in the drawing that first showed it, out on the lap (16 Dec
// 2026, the night's optimizations: Rapla's tall grass sent 3.9 MB inside the lap's drawings, 0.9 MB in one frame; the
// wood floors, the undergrowth and the tyre piles go the same way). Its buffers not yet sent, the copies' places and
// colours too, go ahead with it, about 1.5 MB a frame with the rest.
const sentAttr = new WeakSet();
// (a stretch of a shelf, src/world/shelf.js: the shelf goes whole, once)
const arrOf = (a) => (a && (!a.isInterleavedBufferAttribute || a.data.shelf) ? a.array : null), keyOf = (a) => (a?.data?.shelf ? a.data : a);
// (and a list that shares its numbers with others, only of a piece that says `ahead`: the roadside props' packed colours)
const listOf = (a) => (a ? (a.isInterleavedBufferAttribute ? a.data.array : a.array) : null);
// (and anything else of some size since 27 Dec 2026, now that a list sent ahead costs no drawing: a square's ground is a megabyte, and what stood out of view as it was let in went to the
// card all together in the frame that turned towards it, 4.8 MB in one on Tartu's lap)
function aheadOf(o) {
  if (!o.userData?.within && !o.userData?.ahead && !o.isInstancedMesh && !(o.geometry && bytesOf(o.geometry) > 6e4)) return null;   // (`ahead`: a big piece seen from far that says so, Hämeenlinna's houses)
  const g = o.geometry, pos = g?.attributes?.position;
  if (!arrOf(pos)) return null;
  const out = [];
  const list = o.userData.ahead ? listOf : arrOf;
  for (const k in g.attributes) { const a = g.attributes[k]; if (list(a) && !sentAttr.has(keyOf(a))) out.push([pos, k, a, null]); }
  if (g.index?.array && !sentAttr.has(g.index)) out.push([pos, '', null, g.index]);
  if (o.isInstancedMesh) for (const [k, a] of [['instanceMatrix', o.instanceMatrix], ['instanceColor', o.instanceColor]]) if (arrOf(a) && !sentAttr.has(keyOf(a))) out.push([pos, k, a, null]);
  return out;
}
function buffersOf(o) {
  const g = o.geometry, pos = g.attributes.position, out = [];
  for (const k in g.attributes) if (g.attributes[k].array && !g.attributes[k].isInterleavedBufferAttribute) out.push([pos, k, g.attributes[k], null]);
  if (g.index?.array) out.push([pos, '', null, g.index]);
  return out;
}
const whose = new WeakMap();   // picture -> [the first object that wears it, as which map], for the slow list
function where(t) {
  const w = whose.get(t);
  if (!w) return '';
  const names = [];
  for (let q = w[0]; q && names.length < 4; q = q.parent) if (q.name) names.push(q.name);
  const e = w[0].matrixWorld.elements;
  return ` ${w[1]} at ${Math.round(e[12])}, ${Math.round(e[14])}${names.length ? ' ' + names.join(' < ') : ''}`;
}
function texturesOf(list) {
  const out = new Set();
  for (const o of list) {
    if (!seen(o)) continue;           // (a hidden far or near version: its pictures go when it is first shown)
    for (const m of [o.material].flat()) {
      if (!m) continue;
      const look = (t, k) => {
        if (!t || !t.isTexture || t.isRenderTargetTexture || t.isVideoTexture) return;
        const im = t.image;
        if (!im || im.complete === false || !(im.width > 0)) return;
        const p = renderer.properties.get(t);
        if (p.__webglTexture !== undefined && p.__version === t.version) return;
        out.add(t);
        if (!whose.has(t)) whose.set(t, [o, k]);
      };
      for (const k in m) look(m[k], k);
      // (a shader of its own keeps its pictures in its uniforms: the hologram on Küüni sent its 2 megapixels in the
      // drawing that first showed it, a few metres into every Toomemägi lap; 23 Dec 2026)
      if (m.isShaderMaterial) for (const k in m.uniforms) look(m.uniforms[k]?.value, k);
    }
  }
  return [...out];
}

// ---- A shader program's first use, one program at a time.
// Compiling a material's shaders (renderer.compile) only asks the browser to build its program. The wait for
// it comes at the program's first use: three.js then checks the build and reads the program's uniforms,
// and the page stands still until the graphics driver has finished. Where the browser can say when a program
// is done (KHR_parallel_shader_compile) that wait is short; iPhones could not say, and every new kind of
// car, and the shaders of a new shadow setting, came into the picture in one frame that waited for all of
// its programs: 24 Nov 2026, 172 of 235 phone freezes of 1 s or more drew new shaders, 80% on iPhones, most
// at the busy start with 30 and more others online (/stats, src/stats.js freeze()). Here that first use is
// made ahead, a program a step in the work queue (each step a frame of its own while somebody drives, all
// at once behind the menu), so a new car or a new shadow setting is let into the picture only after it.
const firstUsed = new WeakSet();
// What is built while nobody drives (behind the menu, the loading bar, a jump across the map) is shown at once, not
// held, and its shaders were built when it was first drawn: for what stood out of the camera's view, out on the road
// (the drawn drive of 18 Dec 2026 from the Toomemägi start as a phone: the far parked cars, a kind of tree and its
// shadow, 100 ms and more each on a phone). So it is listed as it comes and its programs are made and first used
// then, the shadow pass's too: by main.js while somebody is in DRIVE and nobody watches the road (a jump, the loading
// bar, GETTING READY), not in the garage, which is to stay usable at once (#1912); what the garage built waits for DRIVE.
const unready = [];
// A surface a place will want once the car comes near something (the raised walks, the trams' track, creeper): `warm.soon(material, how)` as the place is
// made, and its program is made with those of the list above, by one small corner that is never drawn (Martin, 30 Dec 2026, his Xiaomi's first half minute
// at Ahvenisto and in Helsinki: 192, 375 and 491 ms of "first use of 1 shader (lambert)"). `how`: { shadows: the thing takes them, bare: no normals, copies }
const soon = [];
function sampleOf(material, { shadows = true, bare = false, copies = false }) {
  const g = new THREE.BufferGeometry(), put = (k, n) => g.setAttribute(k, new THREE.Float32BufferAttribute(new Float32Array(3 * n), n));
  put('position', 3); if (!bare) put('normal', 3); if (material.map) put('uv', 2); if (material.vertexColors) put('color', 3);
  const m = copies ? new THREE.InstancedMesh(g, material, 1) : new THREE.Mesh(g, material);
  m.receiveShadow = shadows; m.frustumCulled = false;
  return m;
}
function readyUnseen() {
  if (!(unready.length || soon.length) || !renderer) return;
  const list = [...unready.splice(0).filter(attached), ...soon.splice(0)];
  if (!list.length) return;
  let mats = [], shade = [];
  try { mats = [...renderer.compile({ traverseVisible() {}, traverse: (f) => { for (const o of list) o.traverse(f); } }, camera, scene)]; } catch (err) { console.warn(err); }
  try { shade = shadowPrograms(list); mats.push(...shade); } catch (err) { console.warn(err); }
  // (what the computer is still building stays out of the picture until it is built: see `built`)
  if (!mats.every(built)) { const all = new Set(); for (const o of list) o.traverse((q) => { if (DRAWN(q)) all.add(q); }); setAside([...all], shade, unmade); }
  firstUse(mats);
  if (warm.firsts) for (const o of list) eachDrawn(o, (q) => warm.firsts.see(q));
}

// ---- Nothing is asked of a program that is still being built (26 Dec 2026, /stats, two days after Rapla's new look went live: ten of the
// fifteen freezes of its players on computers were "building: warmer: first use of shader physical", 3 to 10 s each, all on Windows, in the
// first half minute after DRIVE with the car still on the line). Windows builds a program through its own compiler, seconds for one of a car's
// or the look's longest, some at a time beside the page; the marker below is passed there at once, since the building is not the graphics
// process's. The warmer waited 4 s for a program (1 s in a hurry), then asked it for its uniforms all the same, and the page stood still for
// the rest. A browser that can say so (KHR_parallel_shader_compile) is asked now, and a program's first use waits until it is done; the pieces
// that wear it wait to the side meanwhile (`late`, unseen as all the warmer holds), so nothing else waits behind them. A minute at most: a
// program that never says it is done must not keep a thing out of the picture for good. Without the extension every program says it is done.
const BUILD_MOST = 60000, askedT = new WeakMap();
function isBuilt(p) {
  if (firstUsed.has(p) || !p.isReady || p.isReady()) return true;
  const t = askedT.get(p);
  if (t === undefined) { askedT.set(p, now()); return false; }
  return now() - t > BUILD_MOST;
}
const built = (m) => programsOf([m]).every(isBuilt);
// (of what stands in the scene already: none of its programs built. A surface that was drawn before stays, whatever other kind of it is being
// built beside: the ground, the player's own car, a new shadow setting)
function unmade(m) {
  const ps = renderer.properties.get(m).programs;
  if (!ps || !ps.size) return false;
  for (const p of ps.values()) if (isBuilt(p)) return false;
  return true;
}
let late = [], lateT = 0;       // held things whose programs are being built: [object, those materials]
let mine = null;                // the player's own car: always in the picture
const ofMine = (o) => { for (let p = o; mine && p; p = p.parent) if (p === mine) return true; return false; };
// of these things, the ones that wear a material (or cast a shadow by one of `shade`) whose program is not built yet: to the side. Returns the rest
function setAside(list, shade, test = (m) => !built(m)) {
  const slow = new Map(), rest = [], dark = shade.filter(test);
  const isSlow = (m) => { if (!slow.has(m)) slow.set(m, test(m)); return slow.get(m); };
  for (const o of list) {
    const mats = [o.material].flat().filter((m) => m && isSlow(m));
    if (dark.length && o.castShadow) mats.push(...dark);
    if (!mats.length || (!held.has(o) && o.layers.mask === 0) || ofMine(o)) { rest.push(o); continue; }
    if (!held.has(o)) { held.set(o, o.layers.mask); since.set(o, now()); o.layers.mask = 0; }
    late.push([o, mats]);
  }
  return rest;
}
// (looked at five times a second: built, or gone from the scene, they go the way of all the rest, their pictures and buffers next)
function lateTick() {
  if (!late.length || now() - lateT < 200) return;
  lateT = now();
  const still = new Set(), done = new Set();
  late = late.filter((l) => {
    if (!held.has(l[0])) return false;
    for (const m of l[1]) { if (!done.has(m) && !still.has(m)) (built(m) ? done : still).add(m); if (still.has(m) && attached(l[0])) return true; }
    since.set(l[0], now());
    fresh.push(l[0]);
    return false;
  });
}
// everything in the scene that wears such a program, as the road opens with some still being built (a bar's cap): it would be waited for in the
// drawing that first shows it. It comes in when it is built
function asideUnbuilt() {
  if (off || !renderer) return 0;
  const all = [], n = late.length;
  scene.traverse((o) => { if (DRAWN(o) && o.material && o.layers.mask !== 0) all.push(o); });
  setAside(all, [], unmade);
  return late.length - n;
}
// A marker in the graphics commands after the new programs' building (a WebGL2 fence), and whether the browser has got
// past it. Martin, 18 Dec 2026, his Xiaomi up Jakobi tõus after a start: "the longest: 250 ms building (warmer), 242 ms
// building (warmer), 191 ms building (warmer)", and on Baeri the same morning 216, 208, 192, with the warmer's steps
// already kept small (#2097). A test drive here shows no such step, because this machine builds a program in a few ms.
// On a phone the browser's graphics process builds each new program in turn, 100 ms and more for one of the richer
// look's; and every question to it about a program (is it done? where are its uniforms?) waits until that process has
// worked through everything asked of it before, all the programs of the stage included. So the warmer asked "is it
// done?" right after asking for three programs and stood still until all three were built: one stop of 200 to 250 ms.
// Whether the browser is past a fence it answers without that wait (WebGL2 says its state changes only between two of
// the page's tasks, so the browser keeps it at hand), so the warmer waits for the marker frame by frame, and asks about
// the programs only once the building is behind it, which is then a quick answer. The 4 s limit as for the shaders.
const SIGNALED = 0x9119;
function marker() {
  try { const gl = renderer.getContext(); if (!gl.fenceSync) return null; const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); return f; } catch { return null; }
}
function passed(f) {
  try { return renderer.getContext().getSyncParameter(f, 0x9114 /* SYNC_STATUS */) === SIGNALED; } catch { return true; }
}
function dropMarker(f) { try { renderer.getContext().deleteSync(f); } catch { /* gone with the context */ } }
function programsOf(mats) {
  const out = [];
  for (const m of mats) {
    const ps = m && renderer.properties.get(m).programs;
    if (ps) for (const p of ps.values()) if (!firstUsed.has(p)) out.push(p);
  }
  return out;
}
// everything under an object but what is never drawn (`userData.under`: the drawn body under a scanned one, glbbody.js)
function eachDrawn(o, f) {
  if (o.userData.under) return;
  f(o);
  for (const c of o.children) eachDrawn(c, f);
}
function materialsOf(root) {
  const mats = new Set();
  eachDrawn(root, (o) => { if (o.material) for (const m of [o.material].flat()) if (m) mats.add(m); });
  return mats;
}
// first use of the programs of these materials (or of everything under an object): a promise for when done
// pace: a program a frame in the garage too, where the rest is done in one go (a new shadow setting's 80 programs
// were otherwise one stop of seconds there, with the buttons dead meanwhile: src/quality.js setShadows)
const firsts = [];               // [program, group] waiting for their first use; group: { n, done, pace }
let paced = 0;                   // groups waiting that asked for that pace
function firstUse(what, pace = false) {
  if (!renderer) return Promise.resolve();
  const mats = what && what.isObject3D ? materialsOf(what) : what;
  const list = programsOf(mats || []);
  if (!list.length) return Promise.resolve();
  return new Promise((done) => {
    const g = { n: list.length, done, pace };
    if (pace) paced++;
    for (const p of list) firsts.push([p, g]);
    if ((!jobs.live && !paced) || off) useFirsts(Infinity);
  });
}
// Is the browser through the building of every program made so far? Asked before any first use while somebody drives
// (Martin, 22 Dec 2026, his Xiaomi in a race at Ahvenisto: "933 ms building (warmer: first use of 1 shader (physical))",
// "725 ms ... (body)", "641 ms ... (physical)"): a question about one program waits for all that was asked of the
// graphics process before it, and another player's car asks for its programs a piece at a time, so the first piece's
// first use stood still for the next ones' building. The marker as above, put after the newest program made; 8 s at most.
let mark = null, marked = -1, markT = 0;
function builtSoFar() {
  const n = renderer.info.programs?.length ?? 0;
  if (n !== marked) {
    if (mark) dropMarker(mark); else markT = now();
    mark = marker(); marked = n;
    if (mark) return false;
  }
  if (!mark) return true;
  if (!passed(mark) && now() - markT < 8000) return false;
  dropMarker(mark); mark = null;
  return true;
}
// first uses until `budget` ms have gone (at least one: each a frame of its own on a phone that waits for it)
// (those still being built are passed over: see `isBuilt`). Returns the last one used, null when none was
let stopped = false;             // (the last call ended for its budget, with more to use)
function useFirsts(budget) {
  const t0 = now();
  let last = null;
  stopped = false;
  for (let i = 0; i < firsts.length;) {
    const [p, g] = firsts[i];
    if (last && now() - t0 >= budget) { stopped = true; break; }
    if (!off && !isBuilt(p)) { i++; continue; }
    firsts.splice(i, 1);
    last = p;
    if (!firstUsed.has(p)) {
      firstUsed.add(p);
      const s0 = now();
      try { p.getUniforms(); p.getAttributes(); } catch (err) { console.warn(err); }
      if (now() - s0 > 20) jobs.note(`shader ${p.name || String(p.cacheKey).split(',')[0]} first use`, Math.round(now() - s0));
    }
    if (--g.n === 0) { if (g.pace) paced--; g.done(); }
  }
  return last;
}

// ---- The shadow pass's programs ahead as well (14 Dec 2026, Rapla, Martin's desktop at the top level: "3 hitches in the
// last 2 min of driving, longest 116 ms (3 graphics card or browser)"; a lap drawn in a test, tools/drawn-lap.cjs, had
// three shader programs built inside a drawing, all three the shadow pass's).
// three.js draws a thing into the sun's shadow with a depth material of its own, and `renderer.compile` knows nothing
// of that one: its program is built in the drawing in which a new KIND of thing first casts a shadow (a kind: drawn in
// copies or not, with a picture or without, which sides it shows, with a second set of picture places...). The car's
// scanned wheels were one such kind, the wrapped tyre bundles' near form another: a wait for the graphics driver each,
// mid-lap. Here the same program is asked for ahead: a depth material set up as three.js sets its own for that thing
// (WebGLShadowMap getDepthMaterial), compiled as the shadow pass would have it compiled (drawn into a plain picture, not
// the screen: no tone curve, light as it is; and by a scene without haze, as the shadow pass has none). three.js keeps
// programs by what they are made of, so its own depth material then finds this one built. One material is kept for
// each kind met (it is what holds the program), with a one-pixel picture of our own in place of the thing's. A shape without normals is a kind too.
const SHADOW_SIDE = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide };
const shadeKinds = new Map();    // kind -> its depth material
const shadeDone = new WeakSet(); // custom depth materials compiled already
let shadeInto = null, shadePx = null;
const attrsOf = (g) => { let k = g.attributes.normal ? '' : 'bare'; for (const n of ['uv', 'uv1', 'uv2', 'uv3', 'color']) if (g.attributes[n]) k += n; return k + (g.morphAttributes && Object.keys(g.morphAttributes).length ? 'morph' : ''); };
function shadowPrograms(roots, most = 0) {      // (most: these things themselves, that many kinds at a time: `calmStart` below)
  const mats = [];
  if (!renderer || !renderer.shadowMap.enabled) return mats;
  const vsm = renderer.shadowMap.type === THREE.VSMShadowMap, probes = [];
  const visit = (o) => {
    if (o.castShadow !== true || !(o.isMesh || o.isLine || o.isPoints) || !o.geometry?.attributes || (most && probes.length >= most)) return;
    if (o.customDepthMaterial !== undefined) {
      const c = o.customDepthMaterial;
      if (c && !shadeDone.has(c)) { shadeDone.add(c); probes.push(Object.create(o, { material: { value: c } })); mats.push(c); }
      return;
    }
    for (const m of [o.material].flat()) {
      if (!m || m.visible === false) continue;
      const cut = m.alphaToCoverage === true ? 0.5 : m.alphaTest || 0;
      // (what has no cut-out is drawn by one program, its picture and side left out: src/evendepth.js; three.js's own rule for which those are)
      const even = EVEN_DEPTH && m.alphaToCoverage !== true && !(cut > 0 && (m.map || m.alphaMap)), map = even ? null : m.map, alphaMap = even ? null : m.alphaMap;
      const side = even ? THREE.FrontSide : m.shadowSide !== null && m.shadowSide !== undefined ? m.shadowSide : vsm ? m.side : SHADOW_SIDE[m.side];
      const kind = [o.isInstancedMesh ? (o.instanceColor ? 'ic' : 'i') : '', o.isSkinnedMesh ? 's' : '', o.isBatchedMesh ? 'b' : '', o.isPoints ? 'p' : o.isLine ? 'l' : '', o.morphTexture ? 'mt' : '', attrsOf(o.geometry),
        side, map ? 'm' + (map.channel || 0) : '', alphaMap ? 'a' + (alphaMap.channel || 0) : '', cut > 0 && !even ? 'cut' : '', m.wireframe ? 'w' : '', m.displacementMap && m.displacementScale !== 0 ? 'd' : ''].join('|');
      if (shadeKinds.has(kind) || (m.displacementMap && m.displacementScale !== 0)) continue;     // (a displaced one: left to its first shadow, none in the game)
      const d = new THREE.MeshDepthMaterial();
      d.name = 'shadow ahead';
      d.side = side; d.alphaTest = even ? 0 : cut; d.wireframe = m.wireframe === true;
      if (map || alphaMap) {
        if (!shadePx) { shadePx = new THREE.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1); shadePx.needsUpdate = true; }
        const px = (t) => { if (!t) return null; if (!t.channel) return shadePx; const c = shadePx.clone(); c.channel = t.channel; return c; };
        d.map = px(map); d.alphaMap = px(alphaMap);
      }
      shadeKinds.set(kind, d);
      probes.push(Object.create(o, { material: { value: d } }));
      mats.push(d);
    }
  };
  for (const r of roots) if (r) { if (r.traverse && !most) eachDrawn(r, visit); else visit(r); }
  if (!probes.length) return mats;
  if (!shadeInto) shadeInto = new THREE.WebGLRenderTarget(1, 1, { depthBuffer: false, generateMipmaps: false });
  const was = renderer.getRenderTarget(), face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel(), fog = scene.fog;
  try {
    renderer.setRenderTarget(shadeInto);
    scene.fog = null;
    renderer.compile({ traverseVisible() {}, traverse: (f) => { for (const q of probes) f(q); } }, camera, scene);
  } catch (err) { console.warn(err); } finally { scene.fog = fog; renderer.setRenderTarget(was, face, mip); }
  return mats;
}

// ---- A phone's start, its programs a few at a time (25 Dec 2026, Martin's Android phone opening Riga: "The browser has turned 3D graphics
// off for this page", stopped "visually roughly at 80%", which is where the programs are made).
// A phone's browser has one graphics process for all its tabs and for its own screen, and that one works through what is asked in turn. The start
// asked for some 25 programs inside one drawing (the first of the warm-up frames) and for 50 more in one go after it: a row of several
// seconds, 100 to 180 KB of source each, in which the browser could not draw even its own bar. A process that gives no sign for some 10 to 15 s,
// or needs more memory than the phone has free, is ended by the browser, every tab's 3D graphics with it, and after the second time
// the browser refuses the site 3D graphics for a while. So a phone asks for `each` new programs, puts a marker behind them, waits until the
// browser is past it (without asking it anything meanwhile), makes their first use, and only then asks for the next ones.
// roots(): what to go through, asked again each round; step(): once a frame; clear, and what it returns: nothing under them is without its programs
function calmStart(roots, { each = 2, most = 8000 } = {}) {
  const went = new WeakSet(), progs = () => renderer.info.programs?.length ?? 0;
  const compile = (f) => renderer.compile({ traverseVisible() {}, traverse: f }, camera, scene);
  const built = (m) => { const p = renderer.properties.get(m).currentProgram; return !p || p.isReady(); };
  // (a map square may go while its things wait here: a piece whose lists are gone would get a program for a shape without normals, which some
  // kinds do not build; 26 Dec 2026, a phone driving off through Helsinki)
  const there = (o) => !o.geometry || !!o.geometry.attributes.position;
  let fence = marker(), t0 = now(), mats = null, list = null, at = 0, clear = false, doing = 'what was asked before', made = 0;
  return {
    get clear() { return clear; }, get made() { return made; }, get doing() { return doing; },
    step() {
      if (fence) {
        if (!passed(fence) && now() - t0 < most) return false;
        dropMarker(fence); fence = null;
      }
      if (mats) {                                          // (past the building: their first use, in a frame of its own)
        if (now() - t0 < most && !mats.every(built)) return false;
        firstUse(mats); mats = null;
        return false;
      }
      const n0 = progs(), s0 = now(), names = [];
      if (!list) {
        list = []; at = 0;
        for (const r of roots()) eachDrawn(r, (o) => { if (DRAWN(o) && o.material && !went.has(o)) { onePassOf(o); list.push(o); } });
        clear = !list.length;
        if (clear) { list = null; return true; }
      }
      let set = [];
      try {
        if (at < list.length) set = [...compile((f) => {
          for (let n = n0; at < list.length && n - n0 < each && now() - s0 < 8;) {
            const o = list[at++]; went.add(o); if (there(o)) f(o);
            if (progs() > n) { n = progs(); names.push(nameOf(o) || [o.material].flat()[0].name || [o.material].flat()[0].type); }
          }
        })];
        else { set = shadowPrograms(list.filter(there), each); if (set.length) names.push('shadows'); }
      } catch (err) { console.warn(err); at = list.length; }
      if (progs() > n0) { made += progs() - n0; doing = names.join(', '); mats = set; fence = marker(); t0 = now(); return false; }
      if (at >= list.length && !set.length) { list = null; doing = ''; }      // (and round again: what came meanwhile)
      return false;
    },
  };
}

export const warm = {
  calm: calmStart,
  // the first drawings made ahead (src/firstdraw.js; main.js sets it)
  firsts: null,
  // send(texture): puts a picture on the graphics card
  // sendBuffer(position, name, attribute, index, whose): puts one buffer of a model on the graphics card (main.js sendBuffer)
  // modelMB: megabytes of model let into the picture in a frame of 16.7 ms (a phone 1.5: held at 30 a second it let in
  // 6 MB a frame, inside the drawing that first showed them; the night of 17 Dec 2026. A computer 1.5 too since 26 Dec, 3 before: Martin,
  // driving round Helsinki, "perhaps a bit of stutteriness", and a ground square there went over in one frame)
  // swaps: a computer, where what takes another thing's place in the picture has its programs built first (glbbody.js); a phone makes its
  // programs a few at a time (calmStart)
  init(r, s, c, { on = true, send: f = null, sendBuffer = null, modelMB: mm = 3, swaps = false } = {}) {
    renderer = r; scene = s; camera = c; off = !on; this.swapsAhead = swaps && on; send = f || ((t) => renderer.initTexture(t)); sendBuf = sendBuffer; modelMB = mm;
    if (off) return;
    const st = r.state, use = st.useProgram;
    st.useProgram = (prog) => { boundProg = prog; return use(prog); };
    const reset = st.reset;
    st.reset = () => { boundProg = null; return reset(); };
    const add = THREE.Object3D.prototype.add;
    // (and whatever is added anywhere has its see-through two-sided sheets turned to one go at once, src/still.js: what was
    // built behind the menu or the loading bar is not held, and onePass's round of the scene came to some of it only after
    // its first drawing, out on the road, which then built the two goes' programs there and then. Martin, 18 Dec 2026, up
    // Jakobi tõus; a drawn drive from the Toomemägi start as a phone: the tennis court's netting, the lawns' soft edges
    // and their glass, a sign, ten programs built in drawings in the first 400 m, each 100 ms and more on a phone)
    THREE.Object3D.prototype.add = function (...objs) {
      add.apply(this, objs);
      for (const o of objs) if (o && o.isObject3D) onePassOf(o);
      // (the braces matter: without them the `else` was the inner `if`'s, nothing was ever listed, and what came in while nobody drove made its
      // programs out on the road; Martin's Xiaomi, 30 Dec 2026, Tallinn 167 ms for a kerb at Rummu, Ahvenisto 200 ms for the wood floor's scrub)
      if (jobs.live ? !depth : unready.length >= 20000) return this;
      if (attached(this)) for (const o of objs) { if (o && o.isObject3D) { if (jobs.live) hold(o); else unready.push(o); } }
      return this;
    };
  },
  firstUse,
  // compile the shaders of everything under `obj` (in the background where the browser can) and make their
  // first use ahead (see firstUse): a promise for when it can be drawn without waiting for them
  // (see-through sheets turned to one go first, src/still.js, so that the program compiled is the one drawn)
  // (and the shadow pass's programs for what casts a shadow under it: shadowPrograms above)
  ready(obj) {
    onePassOf(obj);
    const shade = shadowPrograms([obj]);
    return Promise.resolve(renderer.compileAsync({ traverseVisible() {}, traverse: (f) => eachDrawn(obj, f) }, camera, scene)).then(() => firstUse(obj)).then(() => (shade.length ? firstUse(new Set(shade)) : undefined))
      .then(() => { if (this.firsts) eachDrawn(obj, (o) => this.firsts.see(o)); });
  },
  // Once, before the first frame. three.js counts the scene's lights after the shadow pass of a frame, and a depth program is named by that count too, so
  // the first frame's shadow pass asked for its programs as if there were none, and every one of them was made a second time later on, the kinds
  // drawn ahead with the first ones once more out on the road (src/firstdraw.js; a flown lap of Ahvenisto, 29 Dec 2026)
  countLights() { renderer.compile(new THREE.Group(), camera, scene); },
  // the shadow pass's programs for these things, asked for now: their depth materials, for firstUse
  shadows(roots) { return shadowPrograms(roots); },
  // the programs of what was built while nobody drove, made now (see readyUnseen): only where nobody watches the road
  readyUnseen() { if (!off) readyUnseen(); },
  soon(material, how = {}) { if (!off && material) soon.push(sampleOf(material, how)); },
  get soonLeft() { return soon.length; },
  asideUnbuilt,
  swapsAhead: false,
  swaps(o) { return this.swapsAhead && attached(o); },
  // the player's own car: never set aside, whatever is being built
  keep(group) { mine = group; },
  // what `fn` adds to the scene is held back until it is ready to be drawn
  scope(fn) { depth++; try { return fn(); } finally { depth--; } },
  // (the other way round: what fn adds is not held back. For a piece whose buffers, pictures and program are all on the card already)
  outside(fn) { const d = depth; depth = 0; try { return fn(); } finally { depth = d; } },
  // the buffers of what is under `root` are off the card (src/world/farplace.js): sent ahead again when it comes back
  forget(root) {
    root.traverse((o) => {
      if (!o.geometry) return;
      sent.delete(o.geometry);
      for (const a of [...Object.values(o.geometry.attributes), o.geometry.index, o.instanceMatrix, o.instanceColor]) if (a) sentAttr.delete(a);
    });
  },
  get waiting() { return held.size; },
  // how many programs wait for their first use (some still being built: see `isBuilt`)
  get unbuilt() { return firsts.length; },
  // what the last tick did, in words ('' when nothing much): for the hitch line
  get did() { return did; },
  // how long the oldest thing still held back has been waiting, in ms (0 with nothing held)
  get waited() { const o = stage ? stage.list[stage.shown] : fresh[0]; return o ? now() - (since.get(o) || now()) : 0; },
  get state() { return { held: held.size, fresh: fresh.length, stage: stage && { n: stage.list.length, mats: stage.mats.length, tex: stage.tex ? stage.tex.length : -1, k: stage.k, shown: stage.shown, ms: Math.round(now() - stage.t0) } }; },
  // is this object still held back?
  // (asked of a near form that is to take a far one's place: it comes in at once when shown, no fade)
  holding(o) { swaps.add(o); return held.has(o); },
  // how many things are fading in now
  get fading() { return fading.length; },
  // fade this thing in from the haze now, if it can (see FADE_MS); true when it does
  fade(o) { if (off || !renderer || !fades(o) || fading.includes(o)) return false; fadeIn(o); return true; },
  // is this picture on the graphics card already?
  onCard(t) { return !!renderer && renderer.properties.get(t).__webglTexture !== undefined; },
  // everything into the picture at once (nobody is watching the road: the menu, a jump across the map)
  flush() {
    if (!paced) useFirsts(Infinity);
    if (stage?.fence) { dropMarker(stage.fence); stage.fence = null; }
    if (!held.size) return;
    const wait = new Set(late.map((l) => l[0]));        // (but what is being built: see `late`)
    for (const o of [...held.keys()]) if (!wait.has(o)) show(o);
    fresh.length = 0; stage = null;
  },
  // each frame while driving. `k`: how much bigger the steps are than at 60 frames a second (main.js passes
  // the frame time over a sixtieth, and four times that when things have waited long): the amounts below
  // are per frame, and an old computer at 10 frames a second would otherwise need six times as long by the
  // clock, with the street empty meanwhile.
  tick(k = 1) {
    did = '';
    if (off) return;
    if (fading.length) fadeTick();
    k = Math.max(1, Math.min(32, k));
    if (!jobs.live) { lateTick(); if (paced) useFirsts(2 * k); this.flush(); return; }
    if (firsts.length && !builtSoFar()) { did = 'waiting for shaders to be built'; return; }
    if (firsts.length) {
      const n = firsts.length, p = useFirsts(2 * k);
      did = p ? `first use of ${n - firsts.length} ${n - firsts.length === 1 ? 'shader' : 'shaders'} (${p.name || String(p.cacheKey).split(',')[0]})` : 'waiting for shaders to be built';
      if (stopped) return;                                 // (what is left is being built: the rest of the warmer's work goes on meanwhile)
    }
    lateTick();
    if (!stage) {
      if (!fresh.length) return;
      const list = fresh.splice(0, Math.round(40 * k)).filter((o) => { if (attached(o)) return true; show(o); return false; });
      if (!list.length) return;
      let mats = [];
      const progs0 = renderer.info.programs?.length ?? 0;
      for (const o of list) onePassOf(o);
      try { mats = [...renderer.compile({ traverseVisible() {}, traverse: (f) => { for (const o of list) f(o); } }, camera, scene)]; } catch (err) { console.warn(err); }
      let shade = [];
      try { shade = shadowPrograms(list); mats.push(...shade); } catch (err) { console.warn(err); }      // (and their shadows' programs)
      const made = (renderer.info.programs?.length ?? 0) - progs0;
      stage = { list, mats, shade, tex: null, k: 0, t0: now(), shown: 0, fence: made > 0 ? marker() : null };
      did = `${list.length} things made ready, ${made} new ${made === 1 ? 'shader' : 'shaders'}`;
      return;
    }
    const S = stage;
    if (S.fence) {                                         // the browser not through the new shaders' building yet: wait (see marker)
      if (!passed(S.fence) && now() - S.t0 < (k > 8 ? 1000 : 4000)) return;
      dropMarker(S.fence); S.fence = null;
    }
    if (S.mats.length) {                                   // shaders still compiling: wait (4 s at most, 1 s when in a hurry)
      if (!S.all) S.all = S.mats;
      S.mats = S.mats.filter((m) => !built(m));
      if (S.mats.length && now() - S.t0 < (k > 8 ? 1000 : 4000)) return;
      // (longer than that: what wears them waits to the side, and the rest of the batch goes on; see `late`)
      if (S.mats.length) { S.all = S.all.filter(built); S.list = setAside(S.list, S.shade); S.mats = []; }
      if (!S.list.length) { stage = null; return; }
    }
    if (S.all) {                                           // then their first use, a program a frame (see firstUse)
      const all = S.all;
      S.all = null;
      if (programsOf(all).length) { S.firsts = true; firstUse(all).then(() => { S.firsts = false; }); }
    }
    if (S.firsts) return;
    if (!S.tex) S.tex = texturesOf(S.list);
    if (S.k < S.tex.length) {                              // pictures: about 1.5 megapixels a frame
      // (and no further picture once this frame's sending has taken 4 ms, times k: on a slow computer one
      // 1024 px picture takes 40 ms, and six in a frame, as the pixel count alone allowed, were a 0.2 s stop)
      // (nor on top of a picture the work queue has sent in this frame: a house-front page and a warmed
      // picture together were 1.5 to 2.5 megapixels in one frame)
      if (jobs.sentPx > 3e5 && k < 4) return;
      const f0 = now();
      let n = 0, most = null, mostMs = 0;
      for (let px = 0; S.k < S.tex.length && px < 1.5e6 * k && (px === 0 || now() - f0 < 4 * k); S.k++) {
        const t = S.tex[S.k], next = (t.image.width || 0) * (t.image.height || 0);
        // (and what a picture would bring over 1.7 megapixels, with what the queue sent in this frame, waits for the next one
        // as long as frames come at 30 a second and more: hurried under DRIVE's bar the step is four times as big, and one
        // frame of the Toomemägi lap had 2.9 megapixels, 24 Dec 2026)
        if (px > 0 && k < 8 && jobs.sentPx + px + next > 1.7e6) break;
        px += next;
        const s0 = now();
        try { send(t); } catch (err) { console.warn(err); }
        n++; if (now() - s0 >= mostMs) { mostMs = now() - s0; most = t; }
        // (a picture that took long to send is noted with the queue's slow steps, for tools/freeze-profile.cjs)
        if (now() - s0 > 20) jobs.note(`picture ${t.image.width}x${t.image.height}${t.name ? ' ' + t.name : ''}${t.isCanvasTexture ? ' (painted)' : ` (${t.image.constructor?.name})`}${where(t)}`, Math.round(now() - s0));
      }
      if (most) did = `${n} ${n === 1 ? 'picture' : 'pictures'}, the longest ${most.image.width}x${most.image.height}${most.name ? ' ' + most.name : ''}${where(most)}`;
      return;
    }
    // (their first drawings, by stand-ins that cover no pixel: src/firstdraw.js. The batch waits for them, 3 s at the longest)
    if (this.firsts) {
      if (!S.seen) { S.seen = now(); for (const o of S.list) this.firsts.see(o); }
      if (this.firsts.left > 0 && now() - S.seen < 3000) { did = 'a first drawing ahead'; return; }
    }
    let shownNow = 0, heavy = null, heavyMB = 0, mbNow = 0;
    // (and little of it on top of a picture the queue has sent in this frame: what is over that waits for the next, 3 s at the longest. A map
    // square of Helsinki is one piece of ground with 2.7 MB of lists and pictures of up to 4 MB, 26 Dec 2026)
    const full = jobs.sentPx > 3e5 && k < 4 && now() - S.t0 < 3000, room = modelMB * k * (full ? 0.25 : 1);
    for (let mb = 0; S.shown < S.list.length && mb < room; S.shown++) {      // into the picture: about 1.5 MB of model a frame (modelMB)
      const o = S.list[S.shown];
      if (full && !sent.has(o.geometry) && (big(o) || (!aheadOf(o) && o.geometry && mb + bytesOf(o.geometry) / 1048576 > room))) break;
      // (a model bigger than that by itself, a map square's houses in one piece of 8 to 10 MB: its buffers go ahead a
      // frame each, and it is let in after them; it came into the picture whole, 11 MB in one frame, Tallinn 29 Nov 2026)
      if (sendBuf && big(o) && mb === 0) {
        if (!S.bufs) S.bufs = buffersOf(o);
        if (S.bufs.length) { const [pos, name, a, idx] = S.bufs.shift(); try { sendBuf(pos, name, a, idx, o.geometry); } catch (err) { console.warn(err); } did = `a buffer of ${(arrOf(a || idx)?.byteLength / 1048576 || 0).toFixed(1)} MB of ${nameOf(o) || 'a big model'}`; return; }
        S.bufs = null;
      } else if (sendBuf && big(o)) break;
      const ahead = sendBuf ? aheadOf(o) : null;
      if (ahead) {
        let all = true;
        for (const [pos, name, a, idx] of ahead) {
          // (gone already: an earlier buffer of the list sent it with itself, the corners go with every one, and a model
          // whose own copy is let go once on the card has none left to read; cardonly.js, parked.js, lapline.js. Read
          // as it stood, its null threw out of the frame: "reading 'byteLength'", 18 Dec 2026)
          const arr = listOf(a || idx);
          if (!arr || sentAttr.has(keyOf(a || idx))) { sentAttr.add(keyOf(a || idx)); continue; }
          const n = arr.byteLength / 1048576;
          if ((mb > 0 || full) && mb + n > room) { all = false; break; }
          try { sendBuf(pos, name, a, idx, a && (a === o.instanceMatrix || a === o.instanceColor) ? o : o.geometry); } catch (err) { console.warn(err); }
          sentAttr.add(keyOf(a || idx)); mb += n;
        }
        if (!all) break;                 // (the rest of its buffers in the next frame, then it is let in)
        sent.add(o.geometry);
      } else mb += weight(o);
      show(o, true);
      shownNow++; if (mb - mbNow >= heavyMB) { heavyMB = mb - mbNow; heavy = o; } mbNow = mb;
    }
    if (shownNow) did = `${shownNow} into the picture, ${mbNow.toFixed(1)} MB, the most ${heavyMB.toFixed(1)} MB ${nameOf(heavy) || heavy.type}`;
    if (S.shown >= S.list.length) stage = null;
  },
};
