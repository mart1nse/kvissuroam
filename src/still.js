// Less work for the browser each frame before anything is drawn.
//
// Drawing a frame starts on the page's own thread: three.js walks every object of the scene, works out
// where each one is, looks up its shader, and only then hands the calls to the graphics card. On an old
// computer or a phone that walk is the biggest single part of a frame (Martin's readouts of 21 Nov 2026: a
// 2019 MacBook Air 15 to 27 ms of "drawing" in frames of 46 to 72 ms, with its graphics chip only 13 to
// 21 ms busy; a Xiaomi phone 6 to 18 ms). Three things in it were wasted:
//
// - A see-through surface with both sides showing (a bus shelter's glass, a sign on a post, the glass of
//   the hand-built houses) is drawn by three.js in two goes, back then front, and each go changes the
//   material and has its shader looked up again. Two dozen such materials in view were a quarter of the
//   whole walk. They are all flat sheets, where one go gives the same picture: `onePass`.
// - Each object's place in the world was worked out again every frame from its position, turn and size,
//   moved or not. A parked car, a kerb, a sign never moves: `still`.
// - A place that is hidden (far from the car) was walked like the rest: `skipHidden`.
import * as THREE from 'three';

// (the frame's walk over the scene notes here whether anything stands elsewhere than a frame ago: src/groupcull.js)
const walked = { moved: false };

// What stands outside a `still` group was put together from its place, turn and size every frame all the same, and all
// that hangs on it with it: 470 things a frame in Tartu (24 Dec 2026, an office laptop's frame looked at piece by piece),
// nearly all of them parts of hand-built places that never move. So a thing remembers what it was last put together from
// (ten numbers, and what it hangs on), and while those are the same nothing is worked out for it or under it. Nothing to
// say for it in new code: what does move is worked out as ever, in the frame it moves. (?samespot=0: each of them every frame.)
if (!(typeof location !== 'undefined' && new URLSearchParams(location.search).get('samespot') === '0')) {
  THREE.Object3D.prototype.updateMatrixWorld = function (force) {
    if (this.matrixAutoUpdate) {
      const p = this.position, q = this.quaternion, s = this.scale, k = this.stood;
      if (k === undefined) { this.stood = new Float64Array(10); this.stoodOn = this.parent; keep(this.stood, p, q, s); this.updateMatrix(); }
      else if (k[0] !== p.x || k[1] !== p.y || k[2] !== p.z || k[3] !== q._x || k[4] !== q._y || k[5] !== q._z || k[6] !== q._w
        || k[7] !== s.x || k[8] !== s.y || k[9] !== s.z || this.stoodOn !== this.parent) { keep(k, p, q, s); this.stoodOn = this.parent; this.updateMatrix(); }
    }
    if (this.matrixWorldNeedsUpdate || force) {
      walked.moved = true;
      if (this.matrixWorldAutoUpdate === true) {
        if (this.parent === null) this.matrixWorld.copy(this.matrix);
        else this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix);
      }
      this.matrixWorldNeedsUpdate = false;
      force = true;
    }
    const kids = this.children;
    for (let i = 0, n = kids.length; i < n; i++) kids[i].updateMatrixWorld(force);
  };
}
function keep(k, p, q, s) { k[0] = p.x; k[1] = p.y; k[2] = p.z; k[3] = q._x; k[4] = q._y; k[5] = q._z; k[6] = q._w; k[7] = s.x; k[8] = s.y; k[9] = s.z; }

const plain = THREE.Object3D.prototype.updateMatrixWorld;

function settle(o, force) {
  if (o.matrixAutoUpdate) { o.updateMatrix(); o.matrixAutoUpdate = false; }      // (updateMatrix marks the world matrix as needing its update)
  if (o.matrixWorldNeedsUpdate || force) {
    walked.moved = true;
    if (o.matrixWorldAutoUpdate === true) {
      if (o.parent === null) o.matrixWorld.copy(o.matrix);
      else o.matrixWorld.multiplyMatrices(o.parent.matrixWorld, o.matrix);
    }
    o.matrixWorldNeedsUpdate = false;
    force = true;
  }
  const kids = o.children;
  for (let i = 0, n = kids.length; i < n; i++) {
    const c = kids[i];
    if (c.updateMatrixWorld === plain) settle(c, force); else c.updateMatrixWorld(force);       // (a camera, a light, a group with its own rule)
  }
}

// A group whose things stand where they were put: each one's place is worked out in the first frame it
// is in the scene and kept. To move one later, set its position and call `stir` on it (the things
// under it follow).
export function still(group) {
  group.updateMatrixWorld = function (force) { settle(this, force); };
  return group;
}
export function stir(o) { o.matrixAutoUpdate = true; }

// A still group of hundreds of pieces of which only the near ones are ever drawn (a wood's floor in 64 m squares, a
// verge's plants, a circuit's rails: each piece with its `userData.within`). three.js asked every one of them, wherever
// the car was, whether it is in the picture, and again for the shadow, the car's mirror and the water's: at Ahvenisto
// 2,080 of the 2,470 things asked a frame were such pieces, 2 km off in the town as much as beside them, a fifth of
// the page's whole work (Martin, 22 Dec 2026: "smooth playing on a variaety of devices"). So while the frame is drawn
// (haze.begin to haze.end below) the group holds only the pieces the camera could see from where it is, and they are
// picked again when it has gone STEP metres or a piece came or went. The picture is the same: a piece left out is one
// that `within` leaves out anyway, with STEP metres to spare.
// For pieces that stay where they were laid and as big as they were (their bounding sphere is kept); a few are looked at
// again each frame in turn, so one that did change is put right within some seconds. A piece without `within` is always
// in the list.
//
// But in a group that is `hazed`, where such a piece is there only while the haze's own rule below could draw it from here,
// whichever way the camera looks (25 Dec 2026, Martin's round of every city: "stutters, phone memory, fps smoothnes in
// all worlds"). A city's water and its far ground are some hundred pieces each, kilometres of them behind the haze, and
// three.js asked after every one of them each frame, on phones too: 1,002 of the 1,862 things it went over in Tallinn,
// 860 of 2,568 in Tartu, 694 of 1,808 in Helsinki. What is left out is what that rule leaves out: the same picture. Not
// for copies: those near the car are laid again as it goes.
const STEP = 6, TURN = 24, FEW = 24;
const sparse = [];
// (?nearby=0: every piece asked, as before 22 Dec; ?nearby=1: the `hazed` groups whole, as before 25 Dec)
let nearbyOn = 2;
if (typeof location !== 'undefined') { const v = new URLSearchParams(location.search).get('nearby'); if (v === '0' || v === '1') nearbyOn = +v; }
export function nearby(group, hazed = false) {
  if (sparse.some((s) => s.g === group)) return group;
  const s = { g: group, hazed, far: 0, wide: 0, all: null, near: [], sph: new Float64Array(0), n: 0, x: 0, y: 0, z: 0, stale: true, turn: 0 };
  still(group);
  const again = () => { s.stale = true; };
  group.addEventListener('childadded', again); group.addEventListener('childremoved', again);
  // (its walk: whole when a piece came, else the near ones, the rest in turn)
  group.updateMatrixWorld = function (force) {
    const kids = s.all || this.children;
    if (force || s.stale || this.matrixAutoUpdate || this.matrixWorldNeedsUpdate || kids.length < FEW) { settle(this, force); return; }
    for (let i = 0; i < s.near.length; i++) settle(s.near[i], false);
    for (let k = 0; k < TURN; k++) settle(kids[(s.turn + k) % kids.length], false);
  };
  sparse.push(s);
  return group;
}
export const isNearby = (g) => sparse.some((s) => s.g === g);
const ls = new THREE.Sphere();
// (a piece's middle and how far off it counts as near; one that goes by the haze: its radius r as -1 - r)
function sphereAt(s, i, o) {
  const g = o.geometry, u = o.userData.within, by = !(u > 0);
  if (!g || o.frustumCulled === false || o.children.length || (by && !(s.hazed && o.isInstancedMesh !== true && inHaze(o.material)))) { s.sph[i * 4 + 3] = Infinity; return; }
  if (o.boundingSphere !== undefined) { if (o.boundingSphere === null) o.computeBoundingSphere(); ls.copy(o.boundingSphere); }
  else { if (g.boundingSphere === null) g.computeBoundingSphere(); ls.copy(g.boundingSphere); }
  ls.applyMatrix4(o.matrixWorld);
  s.sph[i * 4] = ls.center.x; s.sph[i * 4 + 1] = ls.center.y; s.sph[i * 4 + 2] = ls.center.z;
  s.sph[i * 4 + 3] = ls.radius >= 0 ? (by ? -1 - ls.radius : ls.radius + u) : Infinity;
}
function pick(s, x, y, z) {
  const kids = s.g.children, n = kids.length;
  if (s.stale) {
    s.g.updateWorldMatrix(true, false); settle(s.g, false);
    if (s.sph.length < n * 4) s.sph = new Float64Array(n * 5 + 64);
    for (let i = 0; i < n; i++) sphereAt(s, i, kids[i]);
    s.n = n; s.stale = false;
  }
  s.x = x; s.y = y; s.z = z; s.near.length = 0;
  // (room for the haze to thin and the view to widen a little before they are picked again)
  const far = s.far = s.hazed ? hz.far * 1.15 + 20 : 0, wide = s.wide = s.hazed ? hz.wide * 1.03 : 0, sin = Math.sqrt(1 - 1 / (wide * wide));
  const sph = s.sph;
  for (let i = 0, k = 0; i < n; i++, k += 4) {
    const q = sph[k + 3], dx = sph[k] - x, dy = sph[k + 1] - y, dz = sph[k + 2] - z;
    // (the haze is counted along the view, so a piece of radius b in the picture's corner is least deep: at a distance d its
    // middle lies sqrt(d * d - b * b) / wide - b * sin deep there, and the rule draws it to far + b)
    let r = q;
    if (q < 0) { const b = -1 - q, m = (far + b * (1 + sin)) * wide; r = Math.sqrt(b * b + m * m); }
    r += STEP + 0.5;
    if (dx * dx + dy * dy + dz * dz <= r * r) s.near.push(kids[i]);
  }
}
function nearOnly(x, y, z) {
  if (!nearbyOn) return;
  for (let q = 0; q < sparse.length; q++) {
    const s = sparse[q], g = s.g;
    if (s.all !== null) { g.children = s.all; s.all = null; }       // (begun for another camera without an end)
    const n = g.children.length;
    if (g.parent === null || !g.visible || n < FEW || (s.hazed && nearbyOn < 2)) continue;
    if (!s.stale) for (let k = 0; k < 4; k++) {       // (in turn: is a piece still where it was when its sphere was kept?)
      const i = s.turn = (s.turn + 1) % n, a = s.sph[i * 4], b = s.sph[i * 4 + 2], c = s.sph[i * 4 + 3];
      sphereAt(s, i, g.children[i]);
      if (a !== s.sph[i * 4] || b !== s.sph[i * 4 + 2] || c !== s.sph[i * 4 + 3]) s.x = Infinity;
    }
    const dx = x - s.x, dy = y - s.y, dz = z - s.z;
    if (s.stale || !(dx * dx + dy * dy + dz * dz <= STEP * STEP) || (s.hazed && (hz.far > s.far || hz.wide > s.wide || hz.far < s.far * 0.6))) pick(s, x, y, z);
    s.all = g.children; g.children = s.near;
  }
}
function allAgain() { for (let q = 0; q < sparse.length; q++) { const s = sparse[q]; if (s.all !== null) { s.g.children = s.all; s.all = null; } } }

// The scene's walk leaves out the groups directly under it that are hidden, once they have been walked
// since they were last shown (so what was built in them while hidden is in place when they appear, and
// anything asking a hidden thing where it is gets the place it had).
export function skipHidden(scene) {
  const rested = new Set();
  scene.matrixAutoUpdate = false;
  scene.updateMatrixWorld = function (force) {
    const kids = this.children;
    if (rested.size > 200) rested.clear();          // (groups taken out of the scene while hidden)
    for (let i = 0, n = kids.length; i < n; i++) {
      const c = kids[i];
      if (c.visible) { walked.moved = false; c.updateMatrixWorld(force); if (walked.moved) c.userData.walked = (c.userData.walked || 0) + 1; if (rested.size) rested.delete(c); }
      else if (!rested.has(c)) { c.updateMatrixWorld(force); rested.add(c); }
    }
  };
}

// See-through, two-sided surfaces of the scene in one go. Called every frame, it looks at `n` of the groups
// directly under the scene and so gets round them all in a second or two (the whole scene at once was 3 ms
// on a slow processor): what was just built is drawn in two goes until its turn comes, which only costs time.
// Points and lines are left alone (three.js draws them whole in both goes, twice as bright, and the look
// was made with that), and so is a material marked `userData.twoPass` (a closed see-through shape whose
// far side must be drawn before its near side).
let at = 0;
export function onePass(scene, n = 2) {
  const kids = scene.children;
  for (let k = 0; k < n && kids.length; k++) { at = (at + 1) % kids.length; kids[at].traverse(visit); }
}
// The same at once for everything under `root`, before its shaders are compiled (src/warm.js, the scene-wide
// compiles): three.js builds a see-through two-sided material's program for each of its two goes, and the turn to
// one go needs a third, which onePass's turn then brought into the next drawing, built there and then (3 Dec 2026,
// Martin's Xiaomi at the velodrome after a car change: the rocket jets' and a sign's programs built inside the first
// frame after DRIVE, 40 ms and more each on a phone).
export function onePassOf(root) { root?.traverse?.(visit); }
function visit(o) {
  if (!o.isMesh) return;
  const m = o.material;
  if (Array.isArray(m)) { for (const q of m) one(q); } else if (m) one(m);
}
// one material, as soon as it is made see-through (a ghost car fading near ours, src/net/multiplayer.js), so that the
// shader made ready for it ahead is the one it is drawn with
export function oneGo(m) { one(m); }
function one(m) {
  if (m.transparent === true && m.side === THREE.DoubleSide && m.forceSinglePass !== true && !m.userData.twoPass) m.forceSinglePass = true;
}

// Nothing the haze hides wholly is drawn (30 Nov 2026: a player's "lag spike" on two corners of the Majoraadi stage,
// every lap, "like PowerPoint", where the camera turns to face the town: the draw calls went from about 220 to 700
// and more, 200 of them things lying wholly beyond the end of the haze). The camera sees 5.2 km on a desktop and
// the haze (linear, scene.fog) ends at 2.8 km: past that a thing is drawn in the haze's own colour all over, and
// three.js draws it all the same, a draw call or more each. While `haze.on` (round the frame's drawing: haze.begin,
// haze.end) an object whose bounding sphere lies wholly beyond the haze's end, counted along the camera's view as
// the haze is, is left out with the ones outside the picture. Only the haze's own materials (fog on): the sky, glow
// and other materials without it are kept wherever they are. The shadow pass inside the same drawing goes by the
// same camera, so a thing it leaves out casts no shadow either (it is kilometres outside the sun's shadow box).
//
// A second, small look at the scene inside the same frame (the car's reflections, src/reflect.js: what is round the
// car, a picture of a few hundred pixels a side, one way a frame): `haze.aside(camera, o, draw)`, called between the
// frame's drawing and haze.end(), has the rules go by that camera while draw() runs, with rules of its own that
// leave out what such a picture has no use for: whatever says it is only worth drawing from near (userData.within),
// the sharp ground (userData.sharpGround: the square a tile covers, [x0, z0, x1, z1]) further than o.ground metres
// from the camera over the map, where the coarse ground under it does, things smaller than o.small of their
// distance past 30 m, and whatever lies further off than the haze's end (by its distance here, any way the picture
// looks). What it leaves out is not counted: haze.left is the frame's.
// Such a look sees all round, behind the car too, and may never be the first to draw a thing: a first drawing is when
// a surface's program is built and its pictures and model go to the graphics card, a hitch each while somebody
// drives. So with `haze.marks` on, the frame's own drawing marks what it draws (userData.seen), and a look leaves out
// what has no mark yet: it shows the place as the player has seen it. (What three.js is told never to leave out,
// frustumCulled false, is in every frame's drawing from the start and is not asked about here.)
// A thing can also say what it is in such a look: haze.inAside(o, false) leaves `o` out of them all (fine detail of
// many triangles that is not asked about here), haze.inAside(o, true) shows it in them only (a simple stand-in for
// that detail, invisible otherwise).
const plainHit = THREE.Frustum.prototype.intersectsObject;
export const hz = { on: false, x: 0, y: 0, z: 0, fx: 0, fy: 0, fz: -1, far: Infinity, wide: 1, left: 0, small: 0, leftSmall: 0, side: false, ground: 0, groundFar: 0, sideSmall: 0, marks: false, main: null };
// (held weakly: the list kept every pavement, fence and fine model a place had ever put in it, long after the place had taken them out of
// the scene. 80 MB of a phone's page after 26 km through Riga, 25 Dec 2026)
const weakly = typeof WeakRef === 'function' ? (o) => new WeakRef(o) : (o) => ({ deref: () => o });
const asides = [];             // [the object, weakly; shown in a look aside?; as it was]
let asidesNew = false, asidesMost = 256;
function trimAsides() {
  let n = 0;
  for (const a of asides) { const o = a[0].deref(); if (o && (a[1] || !(o.userData.within > 0) || o.frustumCulled === false || o.children.length)) asides[n++] = a; }
  asides.length = n; asidesNew = false;
}
// (where no look is ever drawn, a phone's lower levels: the gone ones out now and then)
function sweepAsides() {
  let n = 0;
  for (const a of asides) if (a[0].deref()) asides[n++] = a;
  asides.length = n; asidesMost = Math.max(256, 2 * n);
}
const hs = new THREE.Sphere();
const EMPTY_OUT = !(typeof location !== 'undefined' && new URLSearchParams(location.search).get('empties') === '1');       // (?empties=1: drawn, as before)
export const inHaze = (m) => (Array.isArray(m) ? m.length > 0 && m.every((q) => q && q.fog === true) : !!m && m.fog === true);
// (how far a square of ground, [x0, z0, x1, z1], lies from the camera over the map)
function offBox(q) {
  const x = q[0] > hz.x ? q[0] - hz.x : hz.x > q[2] ? hz.x - q[2] : 0, z = q[1] > hz.z ? q[1] - hz.z : hz.z > q[3] ? hz.z - q[3] : 0;
  return Math.sqrt(x * x + z * z);
}
// (a thing whose shape is made the first time it is about to be drawn, userData.fill: the far ground's tiles, terrain.js.
// Its bounds must be there from the start)
function filled(o) {
  const f = o.userData.fill;
  if (f !== undefined) { o.userData.fill = undefined; f(); }
  return true;
}
THREE.Frustum.prototype.intersectsObject = function (o) {
  if (!hz.on) return plainHit.call(this, o) && filled(o);
  // (what casts a shadow for something else and is never seen itself: src/cars/carshadow.js)
  if (o.userData.shadowOnly === true && (hz.side || hz.main === null || this === hz.main)) return false;
  // (as three.js's own: the object's bounding sphere, or its geometry's, in the world)
  if (o.boundingSphere !== undefined) { if (o.boundingSphere === null) o.computeBoundingSphere(); hs.copy(o.boundingSphere); }
  else { const g = o.geometry; if (g.boundingSphere === null) g.computeBoundingSphere(); hs.copy(g.boundingSphere); }
  hs.applyMatrix4(o.matrixWorld);
  if (!this.intersectsSphere(hs)) return false;
  // (a thing that says how near it must be to be worth drawing, userData.within in metres from the camera to its
  // bounding sphere: past that it is left out, its shadow too. The Pirita lap's tyre walls, hundreds of stacks of
  // tyres in one mesh each, a metre high: a phone drew all 89k triangles of one 1.1 km off, through the
  // Kloostrimetsa woods, 2 Dec 2026)
  const within = o.userData.within;
  if (hz.side) {
    if (within > 0 || (hz.marks && o.userData.seen !== true) || (o.count === 0 && o.isInstancedMesh === true && EMPTY_OUT)) return false;
    const sq = o.userData.sharpGround;
    if (sq !== undefined) return offBox(sq) <= hz.ground;
    const fq = o.userData.farGround;
    if (fq !== undefined) return offBox(fq) <= hz.groundFar && filled(o);
    if (!inHaze(o.material)) return true;
    const ex = hs.center.x - hz.x, ey = hs.center.y - hz.y, ez = hs.center.z - hz.z, d = Math.sqrt(ex * ex + ey * ey + ez * ez);
    return d - hs.radius <= hz.far && !(d > 30 && hs.radius < hz.sideSmall * d);
  }
  if (hz.main === null) hz.main = this;       // (the frame's own drawing asks first, its shadow pass after it)
  // (a piece of copies that holds none just now: three.js set its material and its lists up all the same, for nothing;
  // 25 to 55 of them a frame in the towns, the house parts and plants near the car. Drawn empty once, so that what it needs
  // is on the card as before. Its shadow stays: a piece may hold its things in the shadow pass alone)
  if (this === hz.main && o.count === 0 && o.isInstancedMesh === true && EMPTY_OUT) { if (o.userData.bare === true) return false; o.userData.bare = true; }
  // (wholly behind something in the frame's own drawing, by its box's last answers: src/occlude.js; its shadow stays)
  if (this === hz.main && (o.userData.occ || o.userData.occOf?.userData.occ)?.out) { hz.left++; return false; }
  const dx = hs.center.x - hz.x, dy = hs.center.y - hz.y, dz = hs.center.z - hz.z;
  if (within > 0 && dx * dx + dy * dy + dz * dz > (within + hs.radius) * (within + hs.radius)) { hz.left++; return false; }
  // (and a far form that gives way to a finer one near: userData.beyond in metres, the same measure, so with the finer
  // one's `within` at that figure and the same bounding sphere exactly one of the two is drawn; Ahvenisto's rails.
  // `casts`: the far form throws the finer one's shadow too, tartu/rows.js)
  const beyond = o.userData.beyond;
  if (beyond > 0 && !(o.userData.casts === true && this !== hz.main) && dx * dx + dy * dy + dz * dz <= (beyond + hs.radius) * (beyond + hs.radius)) { hz.left++; return false; }
  const depth = dx * hz.fx + dy * hz.fy + dz * hz.fz;
  if (depth - hs.radius > hz.far && inHaze(o.material)) { hz.left++; return false; }
  // (at speed, things small on the screen far off: see haze.small)
  if (hz.small > 0 && depth > 50 && hs.radius < hz.small * depth && inHaze(o.material)) { hz.left++; hz.leftSmall++; return false; }
  if (hz.marks && this === hz.main && o.userData.seen !== true) o.userData.seen = true;
  return filled(o);
};
// a piece of copies that is never to be culled (its things stand all over the map) and holds none just now: from here on it is
// asked after like the others, with bounds round the whole world, so it is left out while it is empty (drawOrder.note, src/draworder.js)
const WORLD = new THREE.Sphere(new THREE.Vector3(), 1e7);
export function askAfter(o) { if (EMPTY_OUT && o.userData.bare === undefined) { o.boundingSphere = WORLD; o.frustumCulled = true; o.userData.bare = true; } }
// a ball round all the copies of a piece and `room` metres more (what they sway, lean or are pushed by), so that it is asked after like anything else. With `frustumCulled = false` a piece is drawn from
// anywhere in the city, its shadow with it: the limes of Toomemägi's start straight were 20 thousand triangles of every frame in Tartu, and again in the shadow pass (27 Dec 2026)
export function roundAll(im, room = 2) { im.computeBoundingSphere(); im.boundingSphere.radius += room; im.frustumCulled = true; return im; }
// the same for a shape or a piece of copies whose list is written again as the car goes (light on the ground, steam, mist, the parts and lamps near it): a ball round the first n places of the list `a`, `step` figures apart, and `room` metres more. None
// yet: a ball under the whole world, so it is not drawn at all. Four such empty or out-of-view things were in every frame of the lowest level along Majoraadi (27 Dec 2026)
export function roundPlaces(o, a, step, n, room = 2) {
  const s = o.boundingSphere || (o.boundingSphere = new THREE.Sphere());
  if (n < 1) { s.center.set(0, -1e6, 0); s.radius = 0; return; }
  let x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
  for (let i = 0, k = 0; i < n; i++, k += step) {
    const x = a[k], y = a[k + 1], z = a[k + 2];
    if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; if (z < z0) z0 = z; if (z > z1) z1 = z;
  }
  s.center.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
  s.radius = Math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2 + (z1 - z0) ** 2) / 2 + room;
}
const from = (camera) => {
  const e = camera.matrixWorld.elements, l = Math.hypot(e[8], e[9], e[10]) || 1;
  hz.x = e[12]; hz.y = e[13]; hz.z = e[14];
  hz.fx = -e[8] / l; hz.fy = -e[9] / l; hz.fz = -e[10] / l;
};
const kept = [0, 0, 0, 0, 0, 0];
export const haze = {
  // camera: the one the frame is drawn with; fog: scene.fog (only a linear haze hides all)
  begin(camera, fog) {
    if (!fog || !fog.isFog) return;
    camera.updateMatrixWorld();
    from(camera);
    hz.far = fog.far; hz.left = hz.leftSmall = 0; hz.on = true; hz.side = false; hz.main = null;
    const p = camera.projectionMatrix.elements;     // (how much longer the way to the picture's corners is than straight ahead)
    hz.wide = p[11] === -1 ? Math.sqrt(1 + 1 / (p[0] * p[0]) + 1 / (p[5] * p[5])) : Infinity;
    nearOnly(hz.x, hz.y, hz.z);
  },
  end() { hz.on = hz.side = false; allAgain(); },
  // the frame's drawing marks what it draws, for the looks aside (see the top)
  get marks() { return hz.marks; },
  set marks(v) { hz.marks = !!v; },
  // `o` in every look aside: left out (shown false), or shown in them alone (true: it is made invisible here)
  // (a piece with a `within` is in none of them by that alone, so it needs no place in the list that every look goes over)
  inAside(o, shown) { if (shown) o.visible = false; else o.userData.noLook = true; asides.push([weakly(o), !!shown, false]); asidesNew = true; if (asides.length > asidesMost) sweepAsides(); },
  // draw() as a small look from `camera` (its place in the world worked out already), by the rules at the top;
  // ground: how far the sharp ground is drawn (m), far: how far a 2 km square of the coarse ground (from its nearest
  // edge), small: the share of its distance a thing must be to be drawn.
  // Without a haze begun (no linear fog) draw() runs by three.js's own rules.
  aside(camera, { ground = 70, far = 200, small = 0.03 }, draw) {
    if (!hz.on || hz.side) { draw(); return; }
    kept[0] = hz.x; kept[1] = hz.y; kept[2] = hz.z; kept[3] = hz.fx; kept[4] = hz.fy; kept[5] = hz.fz;
    from(camera);
    hz.side = true; hz.ground = ground; hz.groundFar = far; hz.sideSmall = small;
    if (asidesNew) trimAsides();
    for (const a of asides) { const o = a[0].deref(); if (o) { a[2] = o.visible; o.visible = a[1]; } }
    try { draw(); } finally {
      for (const a of asides) { const o = a[0].deref(); if (o) o.visible = a[2]; }
      hz.side = false;
      hz.x = kept[0]; hz.y = kept[1]; hz.z = kept[2]; hz.fx = kept[3]; hz.fy = kept[4]; hz.fz = kept[5];
    }
  },
  // how many objects the last drawing left out (for tests), and how many of them for being small (see below)
  get left() { return hz.left; },
  // the groups that hold only their near pieces while the frame is drawn (nearby, above): [pieces, near ones]
  set nearbyOn(v) { nearbyOn = v === true ? 2 : +v; },
  get nearby() { return sparse.map((s) => [s.g.name, (s.all || s.g.children).length, s.near.length]); },
  get leftSmall() { return hz.leftSmall; },
  // At speed (src/speedcut.js) a thing whose bounding sphere is under this share of its distance along the view, and
  // over 50 m off, is left out too (0: none). Only fogged materials, as above; the shadow pass goes by the same rule.
  get small() { return hz.small; },
  set small(k) { hz.small = k; },
};
