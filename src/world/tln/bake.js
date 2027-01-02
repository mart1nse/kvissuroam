// Tallinn's hand-built places made in Blender (Martin, 22 Dec 2026: "start blender revamp also in tallinn"): models with
// real depth, written by tools/tln/blender/ into one gzipped file a place (public/data/tln/bake/<name>.bin), read here.
// A model comes in parts, each one grain and one material that every such model shares ('plaster', 'concrete', 'metal',
// 'wood', 'stone': the shared grain pictures of src/world/grain.js; 'rubble', 'cobbles', 'brick', 'pantiles' ...: the
// pictures of real stones of src/world/tiles.js; 'glass': windows, which src/glass.js mirrors; 'paint': lacquer and cloth; 'net',
// 'sheet': strings and thin shells seen from both sides; 'milk': milky glass; 'lawn': grass; 'lamp': lit of its own). The shade where shapes meet is in the corners' colours, so there
// is no picture to load and a phone has it too. A corner is 24 bytes on the card.
// (another city's folder: the name with its way from that city's data, 'tartu/bake/laululava')
//
//   askBake('velodrome');                                   // the file, asked for before it is needed
//   const M = yield* bakedModels('velodrome');              // in a job: { grandstand: [{ part, geo }...], ... } or null
//   for (const { part, geo } of M.grandstand) group.add(bakedMesh(part, geo, { shadows }));
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { grainy } from '../grain.js';
import { TILES, askTiles, tileToSend, tiled, tilesReady } from '../tiles.js';
import { grassTex } from '../streetkit.js';
import { cardOnlyAttrs, cardOnlyIndex } from '../cardonly.js';
import { curtain } from '../curtain.js';
import { WIRE } from '../partkit.js';
import { thinFade } from '../thinfade.js';
import { oneGo } from '../../still.js';
import { BORN_NEW, CITY, DATA, RIGA } from '../../city.js';
import { fogBlack } from '../../fogblack.js';
import { multiplyMaterial } from './multiply.js';
import { TOUCH } from '../../touch.js';
import { RAIN, rainDark } from '../terrain.js';
import { wetPaving } from '../wettop.js';
import { underLeaves } from '../leaftop.js';
import { hasRooms, placeRooms, roomGlass, roomSteps } from '../landrooms.js';
import { ROOMS } from '../rooms.js';
import { BLOWN, blown, blowSheets } from '../blown.js';
import { poolWater } from '../tartu/poolwater.js';
import { drop, openSize, unzipped } from '../../unzip.js';

// A file stays as it came, packed, until its build is near (2 Jan 2027, Martin: "iphone 13 chroem refresh when going to old town in riga"): every place in reach asks for its
// own at once when the car is put into a town, and all of them were opened the moment they came, 42 MB for a queue that builds one place after another over some seconds. Now
// ROOM bytes are open at once, and a file's bytes are let go as soon as its models are made.
const ROOM = 6e6, HELD = 3000;                     // (ms: a build set aside or called off does not hold up the others for longer)
const asked = new Map(), open = new Set();         // (open: [bytes, since when] of each file that is open and not built yet)
const full = (n) => { let sum = 0; for (const s of open) if (performance.now() - s[1] < HELD) sum += s[0]; return sum > 0 && sum + n > ROOM; };
// (raw: the file as it came; buf: its bytes; undefined while they are not there yet, null when they cannot be had. users: how many builds are at it)
export function askBake(name) {
  let got = asked.get(name);
  if (got) return got;
  asked.set(name, (got = { raw: undefined, buf: undefined, users: 0 }));
  fetch(`${DATA}${name.includes('/') ? name : `bake/${name}`}.bin`).then((r) => {
    if (!r.ok) throw new Error(`${r.status}`);
    // (a server that says the file is gzipped has it unpacked already)
    return r.arrayBuffer();
  }).then((b) => { got.raw = b; }, (e) => lostBake(got, name, e));
  return got;
}
function lostBake(got, name, e) { got.raw = got.buf = null; console.warn(`${name}: its models could not be loaded (${e.message})`); }

// a file asked for ahead that nobody has taken by now (the car turned away before the place): let go, asked for again when it is wanted
// (true: gone; false: still on its way)
export function dropBake(name) { if (asked.has(name) && asked.get(name).raw === undefined) return false; asked.delete(name); return true; }

// (how long a place waits for its file, in ms: a slow line or a page busy with its start took over the 15 s this was, and the
// place then stood without its stones' pictures, or not at all. A file that cannot be had says so at once.)
const WAIT = 60000;
const UNIT = 1 / 200;
const floats = (src) => { const out = new Float32Array(src.length); for (let i = 0; i < src.length; i++) out[i] = src[i] * UNIT; return out; };

// in a job: a file's bytes, its turn waited for. Gives { buf: bytes or null }; whoever is done with them says `closeBake(got)`
function* openBake(name) {
  const got = askBake(name), t0 = performance.now();
  got.users++;
  while (got.raw === undefined && performance.now() - t0 < WAIT) yield 'wait';
  while (got.raw && !got.room) {
    const n = openSize(got.raw);
    if (full(n)) { yield 'wait'; continue; }
    open.add(got.room = [n, performance.now()]);
    unzipped(got.raw).then((b) => { got.buf = b; }, (e) => lostBake(got, name, e));
  }
  while (got.room && got.buf === undefined) yield 'wait';
  return got;
}
function closeBake(got, whole = true) {
  if (--got.users > 0) return;
  open.delete(got.room);
  if (whole) drop(got.buf);
}

// a file's plain bytes, for what is no model (a course's heights); null when it cannot be had
export function* bakedBytes(name) {
  const got = yield* openBake(name);
  if (asked.get(name) === got) asked.delete(name);
  closeBake(got, false);                           // (the bytes are its caller's)
  return got.buf || null;
}

// a file's models, their lists laid over it (the corners' places alone are made anew). null when it cannot be had.
export function* bakedModels(name) {
  const got = yield* openBake(name), t0 = performance.now();
  if (!got.buf) { closeBake(got); return null; }
  if (asked.get(name) === got) asked.delete(name);
  const buf = got.buf, n0 = new DataView(buf).getUint32(0, true), out = {};
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n0)));
  const kinds = [...new Set(head.map((q) => (q.part.startsWith('curtain ') ? 'panes' : q.part.startsWith('lit ') ? litKind(q.part) : q.part)))].filter((k) => TILES[k]);          // (stones, tiles, boards: their pictures first)
  askTiles(kinds);
  while (!tilesReady(kinds) && performance.now() - t0 < WAIT) yield 'wait';
  for (const k of kinds) { const map = tileToSend(k); if (map) { jobs.sendNow(map); yield; } }
  for (const k of new Set(head.map((q) => (q.part.startsWith('lit art ') ? litKind(q.part).slice(4) : '')))) {
    const pic = k && askArt(k);
    while (pic && pic.map === undefined && performance.now() - t0 < WAIT) yield 'wait';
    if (pic?.map && !pic.sent) { pic.sent = true; yield 'frame'; jobs.upload(pic.map); yield; }
  }
  for (const q of head) {
    let o = 4 + n0 + q.off;
    // (a list of its own, and a look at the file's own bytes for what is made into another list at once)
    const past = (T, k) => { const at = o; o += (k * T.BYTES_PER_ELEMENT + 3) & ~3; return at; };
    const take = (T, k) => { const at = past(T, k); return new T(buf.slice(at, at + k * T.BYTES_PER_ELEMENT)); };
    const look = (T, k) => { const at = past(T, k); return at % T.BYTES_PER_ELEMENT ? new T(buf.slice(at, at + k * T.BYTES_PER_ELEMENT)) : new T(buf, at, k); };
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(floats(look(Int16Array, q.n * 3)), 3));
    geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(take(Int8Array, q.n * 4), 4), 3, 0, true));
    geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(take(Uint8Array, q.n * 4), 4), 3, 0, true));
    geo.setAttribute('uv', new THREE.Float16BufferAttribute(look(Uint16Array, q.n * 2), 2));
    if (q.lm) geo.setAttribute('uv1', new THREE.BufferAttribute(take(Uint16Array, q.n * 2), 2, true));        // (its place in the hall's picture of light: src/world/halllight.js)
    geo.setIndex(new THREE.BufferAttribute(take(q.n < 65536 ? Uint16Array : Uint32Array, q.t * 3), 1));
    // (a tyre mark's colour is what it turns the ground's by, and each of its corners says it is one: multiply.js)
    if (q.part === 'skid') { geo.setAttribute('f', geo.getAttribute('color')); geo.setAttribute('k', new THREE.BufferAttribute(new Float32Array(q.n).fill(2), 1)); }
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(...q.at), q.r);
    if (hasRooms(q.part, name)) yield* roomSteps(geo, name);        // (Helsinki and Hämeenlinna: what is behind its windows)
    (out[q.model] ||= []).push({ part: q.part, geo });
    if (jobs.late()) yield;
  }
  closeBake(got);
  if (BLOWN) yield* blowSheets(out, name);      // (its flags, awnings and leaves move with the wind: src/world/blown.js)
  return out;
}

// the materials, one a part, shared by every model of every file (never disposed with one); copies have their own, with and
// without colours of their own (three.js works a material's program out again each time it goes between such things)
const mats = new Map();
// (a hall's surface: 'lit slabs', or 'lit slabs~2' where it mirrors the hall's third room)
const litKind = (part) => part.slice(4).split('~')[0];
// (what a square is laid of: wet after rain with the street round it, Riga's AFTER RAIN)
const UNDERFOOT = new Set(['setts', 'cobbles', 'flags', 'slabs', 'pavers', 'tarmac', 'grit']);
// (in Helsinki and Riga a square made by hand lies on the city's own pavement (pave.js), some 2 cm over it, and that one is drawn nearer to the eye than it is: from
// some way off it stood in front of the square's stones in patches. The square's go a little before it)
const OVER_PAVING = BORN_NEW;
// (and what a square, its steps and its edges are made of as well as walls: the National Library's chequered terrace is `panels`, the plain skin under it `floor`, and
// both stood dry in the wet streets (Martin, 29 Dec 2026: "I think the checkers tiles should have their own mirror? Check other places too around city"). What faces up
// of them is wet, their walls as they were)
const TOPS = new Set(['panels', 'floor', 'stone', 'granite', 'ashlar', 'concrete', 'brick', 'boards']);
// a place's own picture (its boards and banners): the faces of `part` lie in it, said before its models are set down; a part
// whose name ends in 'lit' shines by itself (a screen)
const own = new Map();
export function ownPicture(part, map) { own.set(part, map); }
export const ownOf = (part) => own.get(part) || null;
// A hall's own painted picture (part 'lit art nevski' lies in bake/halls/nevskiart.webp: icons, painted pillars, a carpet; tools/tln/blender/artkit.py),
// asked for by its models and there before them; a phone's is half as fine. Lit as the rest of the hall is, in its corners' colours.
const arts = new Map();
export const artOf = (kind) => arts.get(kind.slice(4))?.map || null;              // (kind: 'art nevski')
function askArt(name) {
  const got = arts.get(name) || { map: undefined, sent: false };
  if (arts.has(name)) return got;
  arts.set(name, got);
  fetch(`${DATA}${CITY === 'tartu' ? 'tartu/' : ''}bake/halls/${name}art.webp`).then((r) => { if (!r.ok) throw new Error(`${r.status}`); return r.blob(); }).then((b) => (TOUCH ? createImageBitmap(b, { resizeWidth: 512, resizeHeight: 512, resizeQuality: 'high' }) : createImageBitmap(b))).then((im) => {
    const map = new THREE.Texture(im);
    map.colorSpace = THREE.SRGBColorSpace; map.flipY = false; map.anisotropy = 4; map.name = `${name} art`; map.needsUpdate = true;
    got.map = map;
  }).catch((e) => { got.map = null; console.warn(`${name}: its painted picture could not be loaded (${e.message})`); });
  return got;
}
export function bakeMat(part, kind = '') {
  const key = part + kind;
  let m = mats.get(key);
  if (m) return m;
  if (typeof own.get(part) === 'function') m = own.get(part)();     // (a paint of its own, made anew for each kind: riga/bikturf.js)
  else if (own.has(part)) m = part.startsWith('lit ') ? new THREE.MeshBasicMaterial({ vertexColors: true, map: own.get(part), toneMapped: false }) : new THREE.MeshLambertMaterial({ vertexColors: true, map: own.get(part) });
  else if (part === 'glass') { m = new THREE.MeshLambertMaterial({ vertexColors: true }); m.userData.glassWin = true; }
  // (lacquer, cloth, rubber: no grain, their shade and dirt are in the corners' colours)
  else if (part === 'paint') m = new THREE.MeshLambertMaterial({ vertexColors: true });
  else if (part === 'sheet' && BLOWN) m = blown(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));
  else if (part === 'net' || part === 'sheet') m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  // (milky glass with a little light behind it, as the Victory Column stands at dusk; and grass)
  else if (part === 'milk') m = new THREE.MeshLambertMaterial({ vertexColors: true, emissive: 0x33453c });
  // (thin plates of rusty steel, seen from both sides)
  else if (part === 'rust') m = grainy(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), 'concrete');
  // (a thin floor laid over paving: in front of it at any angle)
  else if (part === 'floor') m = grainy(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }), 'concrete');
  else if (part === 'lawn') m = new THREE.MeshLambertMaterial({ vertexColors: true, map: grassTex() });
  // (thin painted lines on the ground: gone with distance, thinfade.js; welded mesh and goal nets: a sheet whose wires the program leaves)
  else if (part === 'line') m = thinFade(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  else if (part === 'mesh' || part === 'twine') m = woven(new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), part);
  // (a hall's own surfaces, 'lit slabs', 'lit plaster': the light of its lamps, its windows and the walls round it is worked out in Blender and stands
  // in the corners' colours, or in one picture a hall (halllight.js), so nothing outside lights them; and glass to see a lit hall through)
  else if (part.startsWith('lit art ')) m = new THREE.MeshBasicMaterial({ vertexColors: true, map: artOf(litKind(part)) });
  else if (part.startsWith('lit ')) { const k = litKind(part); m = new THREE.MeshBasicMaterial({ vertexColors: true }); m = TILES[k] ? tiled(m, k) : k === 'paint' ? m : grainy(m, k); }
  // (its colour is a hair bluer than grey: src/glass.js then gives it a third of a window's mirror, plain along the pane and next to none straight through it)
  else if (part === 'clear') { m = new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.1, side: THREE.DoubleSide, depthWrite: false }); m.color.setRGB(0.062, 0.062, 0.0664); m.userData.glassWin = true; oneGo(m); }
  else if (part === 'lamp') m = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });
  else if (part === 'pool') m = poolWater();                      // (a pool's shallow water, in a lit hall)
  // (light lying on the ground and round a neon sign: added, its corners' colours going to nothing at its edge; tyre marks: the ground under them darker)
  else if (part === 'glow') m = fogBlack(new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
  else if (part === 'skid') m = multiplyMaterial();
  // (a glass tower's wall: windows with rooms behind them, a picture in its own colours, all of it mirroring)
  else if (part === 'panes') { m = tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), part); m.userData.glassWin = true; }
  // (coated glass that mirrors the sky and the street, src/world/curtain.js: 'curtain novira', the rooms' picture behind it)
  else if (part.startsWith('curtain ')) m = curtain(tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), 'panes'), part.slice(8));
  else if (TILES[part]) m = tiled(new THREE.MeshLambertMaterial({ vertexColors: true }), part);
  else m = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), RIGA && part === 'plaster' ? 'render' : part);      // (Riga's plaster clean: src/world/tartu/houses.js, RIGA_CLEAN)
  if (ROOMS && (part === 'glass' || part === 'panes')) roomGlass(m, part);
  if (UNDERFOOT.has(part)) {
    if (OVER_PAVING) { m.polygonOffset = true; m.polygonOffsetFactor = -1.5; m.polygonOffsetUnits = -2; }
    wetPaving(m);
  } else if (RAIN && !kind && TOPS.has(part)) wetPaving(m, true);
  else if (part === 'lawn') rainDark(m);                         // (as dark as the wet grass round it)
  if (UNDERFOOT.has(part)) underLeaves(m);                         // (the trees' shade as on the road: leaftop.js)
  m.userData.shared = true; m.userData.pastel = true;            // (softened where they were made)
  mats.set(key, m);
  return m;
}

const NO_SHADOW = new Set(['glass', 'clear', 'net', 'lamp', 'line', 'mesh', 'twine', 'glow', 'skid', 'pool', 'netting', 'bars', 'poly', 'mark', 'sport', 'bikwire', 'bikrope']);          // (the five before the last two: tartu/tammeground.js; those: riga/bikturf.js)
// a sheet of wires, its uv in metres (the garden fences' own way: partkit.js WEAVE): panels of upright wires every 5 cm and a level one every
// 20 ('mesh'), or a net of 10 cm squares ('twine'); each wire a pixel wide at least and as much fainter, the sheet gone by 70 m
const woven = (m, part) => {
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying vec3 vWire;').replace('#include <project_vertex>', '#include <project_vertex>\n  vWire = vec3(uv, -mvPosition.z);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n  varying vec3 vWire;${WIRE}`).replace('#include <color_fragment>', `#include <color_fragment>
      { float w = ${part === 'mesh' ? 'max(wire(vWire.x, 0.05, 0.005), wire(vWire.y, 0.2, 0.009))' : 'max(wire(vWire.x, 0.1, 0.006), wire(vWire.y, 0.1, 0.006))'};
        if (w * (1.0 - smoothstep(34.0, 70.0, vWire.z)) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 0.94 + 0.04) discard; }`);
  };
  m.customProgramCacheKey = () => `woven ${part}`;
  return m;
};

export const settle = (m, { shadows = false, within = 0, beyond = 0, name = '', cut = false }, part) => {
  m.castShadow = shadows && !NO_SHADOW.has(part) && !part.startsWith('lit '); m.receiveShadow = part !== 'lamp' && part !== 'glow' && part !== 'skid' && part !== 'pool';
  if (part === 'skid') m.renderOrder = 2;
  if (within) m.userData.within = within;
  if (beyond) m.userData.beyond = beyond;
  m.userData.ahead = true;                                       // (its buffers go to the card before it is first drawn: warm.js)
  m.name = `${name} ${part}`.trim();
  if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();         // (a shape made in the game: a phone has no corners to ask later)
  cardOnlyAttrs(m.geometry, ['position', 'normal', 'color', 'uv', ...(m.geometry.attributes.aPane ? ['aPane', 'aRoom'] : []), ...(m.geometry.attributes.uv1 ? ['uv1'] : [])]);
  if (cut) m.userData.cut = true; else cardOnlyIndex(m.geometry);                          // (cut: a car may knock things out of it, src/world/loosecut.js)
  m.updateMatrix(); m.matrixAutoUpdate = false;
  return m;
};

// a part standing once: at x, y, z, turned by yaw (its u along (cos yaw, -sin yaw), as every box of a Parts)
export function bakedMesh(part, geo, { x = 0, y = 0, z = 0, yaw = 0, mat = null, ...o } = {}) {
  const m = new THREE.Mesh(geo, mat || bakeMat(part));        // (mat: a hall's, with its own light)
  m.position.set(x, y, z); m.rotation.y = yaw;
  if (ROOMS) placeRooms(geo, x, y, z, yaw);
  return settle(m, o, part);
}

// copies of a model: list of [x, y, z, yaw, colour or none, size or none (one figure, or one each way), how much it climbs a metre along its u (a wall's bay
// on a slope)]; the colour goes to the faces the recipe left to it (PAINT), or tints all of it where it left none
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), WHITE = new THREE.Color(1, 1, 1);
export function bakedCopies(parts, list, o = {}) {
  const out = [], ball = new THREE.Sphere();
  for (const { part, geo } of parts) {
    const im = new THREE.InstancedMesh(geo, bakeMat(part, list[0][4] ? ' copies coloured' : ' copies'), list.length);
    list.forEach(([x, y, z, yaw, c, k = 1, climb = 0], i) => {
      _m.compose(_p.set(x, y, z), _q.setFromAxisAngle(UP, yaw), Array.isArray(k) ? _s.set(...k) : _s.setScalar(k));
      if (climb) _m.elements[1] += climb * (Array.isArray(k) ? k[0] : k);
      im.setMatrixAt(i, _m);
      if (list[0][4]) im.setColorAt(i, c || WHITE);
    });
    im.computeBoundingSphere();
    if (out.length) ball.union(im.boundingSphere); else ball.copy(im.boundingSphere);
    out.push(settle(im, o, part));
  }
  for (const im of out) im.boundingSphere = ball.clone();        // (one ball for all its parts: `within` and `beyond` take them together)
  return out;
}

// many models standing once each, as one piece a part (a circuit's boards, tents and lorries: a drawing or two a stretch for some
// tens of them). list of [a model's parts, x, y, z, yaw, size or none (one figure, or one each way)]; read before anything of the
// models has gone to the card. A generator, for a queued job. `o.loose`: a Map of lines of the list a car may knock over -> what is told of each here: its
// `pieces` ([mesh, [first, how many]] for src/world/loosecut.js) and the `box` round it
export function* bakedLot(list, o = {}) {
  const by = new Map(), out = [];
  for (const e of list) { const [parts, ...at] = e; for (const { part, geo } of parts) { let l = by.get(part); if (!l) by.set(part, (l = [])); l.push([geo, at, o.loose?.get(e)]); } }
  for (const [part, l] of by) {
    const told = [];
    let n = 0, t = 0;
    for (const [g] of l) { n += g.attributes.position.count; t += g.index.count; }
    const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), col = new Uint8Array(n * 4), uv = new Uint16Array(n * 2), idx = n < 65536 ? new Uint16Array(t) : new Uint32Array(t);
    n = t = 0;
    for (const [g, [x, y, z, yaw, k = 1], own] of l) { lay(g, x, y, z, Math.cos(yaw), Math.sin(yaw), Array.isArray(k) ? k : [k, k, k], pos, nor, col, uv, idx, n, t); if (own) { told.push([own, [t, g.index.count]]); round(own.box, pos, n, g.attributes.position.count, x, y, z); } n += g.attributes.position.count; t += g.index.count; if (jobs.late()) yield; }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(nor, 4), 3, 0, true));
    geo.setAttribute('color', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(col, 4), 3, 0, true));
    geo.setAttribute('uv', new THREE.Float16BufferAttribute(uv, 2));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.computeBoundingBox(); geo.computeBoundingSphere(); geo.userData.boxed = true;
    const m = new THREE.Mesh(geo, bakeMat(part));
    for (const [own, runs] of told) own.pieces.push([m, runs, !!o.beyond]);
    out.push(settle(m, told.length ? { ...o, cut: true } : o, part));
    if (jobs.late()) yield;
  }
  return out;
}
function round(b, pos, n, m, x, y, z) {
  for (let i = n * 3, e = (n + m) * 3; i < e; i += 3) {
    const u = pos[i] - x, v = pos[i + 1] - y, w = pos[i + 2] - z;
    if (u < b[0]) b[0] = u; if (v < b[1]) b[1] = v; if (w < b[2]) b[2] = w; if (u > b[3]) b[3] = u; if (v > b[4]) b[4] = v; if (w > b[5]) b[5] = w;
  }
}
// (one model's lists into the piece's, turned and moved)
function lay(g, x, y, z, c, s, k, pos, nor, col, uv, idx, n, t) {
  const P = g.attributes.position.array, A = g.attributes.normal.data.array, C = g.attributes.color.data.array, U = g.attributes.uv.array, I = g.index.array, m = P.length / 3;
  for (let i = 0; i < m; i++) {
    const u = P[i * 3] * k[0], v = P[i * 3 + 2] * k[2], a = A[i * 4], b = A[i * 4 + 2], p = (n + i) * 3, q = (n + i) * 4;
    pos[p] = x + u * c + v * s; pos[p + 1] = y + P[i * 3 + 1] * k[1]; pos[p + 2] = z - u * s + v * c;
    nor[q] = a * c + b * s; nor[q + 1] = A[i * 4 + 1]; nor[q + 2] = b * c - a * s;
    col[q] = C[i * 4]; col[q + 1] = C[i * 4 + 1]; col[q + 2] = C[i * 4 + 2]; col[q + 3] = C[i * 4 + 3];
    uv[(n + i) * 2] = U[i * 2]; uv[(n + i) * 2 + 1] = U[i * 2 + 1];
  }
  for (let i = 0; i < I.length; i++) idx[t + i] = n + I[i];
}
