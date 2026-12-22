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

const plain = THREE.Object3D.prototype.updateMatrixWorld;

function settle(o, force) {
  if (o.matrixAutoUpdate) { o.updateMatrix(); o.matrixAutoUpdate = false; }      // (updateMatrix marks the world matrix as needing its update)
  if (o.matrixWorldNeedsUpdate || force) {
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
      if (c.visible) { c.updateMatrixWorld(force); if (rested.size) rested.delete(c); }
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
const hz = { on: false, x: 0, y: 0, z: 0, fx: 0, fy: 0, fz: -1, far: Infinity, left: 0, small: 0, leftSmall: 0, side: false, ground: 0, groundFar: 0, sideSmall: 0, marks: false, main: null };
const asides = [];             // [object, shown in a look aside?, as it was]
const hs = new THREE.Sphere();
const inHaze = (m) => (Array.isArray(m) ? m.length > 0 && m.every((q) => q && q.fog === true) : !!m && m.fog === true);
THREE.Frustum.prototype.intersectsObject = function (o) {
  if (!hz.on) return plainHit.call(this, o);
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
    if (within > 0 || (hz.marks && o.userData.seen !== true)) return false;
    const sq = o.userData.sharpGround;
    if (sq !== undefined) return Math.hypot(Math.max(sq[0] - hz.x, 0, hz.x - sq[2]), Math.max(sq[1] - hz.z, 0, hz.z - sq[3])) <= hz.ground;
    const fq = o.userData.farGround;
    if (fq !== undefined) return Math.hypot(Math.max(fq[0] - hz.x, 0, hz.x - fq[2]), Math.max(fq[1] - hz.z, 0, hz.z - fq[3])) <= hz.groundFar;
    if (!inHaze(o.material)) return true;
    const d = Math.hypot(hs.center.x - hz.x, hs.center.y - hz.y, hs.center.z - hz.z);
    return d - hs.radius <= hz.far && !(d > 30 && hs.radius < hz.sideSmall * d);
  }
  if (hz.main === null) hz.main = this;       // (the frame's own drawing asks first, its shadow pass after it)
  // (wholly behind something in the frame's own drawing, by its box's last answers: src/occlude.js; its shadow stays)
  if (this === hz.main && (o.userData.occ || o.userData.occOf?.userData.occ)?.out) { hz.left++; return false; }
  if (within > 0 && Math.hypot(hs.center.x - hz.x, hs.center.y - hz.y, hs.center.z - hz.z) - hs.radius > within) { hz.left++; return false; }
  // (and a far form that gives way to a finer one near: userData.beyond in metres, the same measure, so with the finer
  // one's `within` at that figure and the same bounding sphere exactly one of the two is drawn; Ahvenisto's rails.
  // `casts`: the far form throws the finer one's shadow too, tartu/rows.js)
  const beyond = o.userData.beyond;
  if (beyond > 0 && !(o.userData.casts === true && this !== hz.main) && Math.hypot(hs.center.x - hz.x, hs.center.y - hz.y, hs.center.z - hz.z) - hs.radius <= beyond) { hz.left++; return false; }
  const depth = (hs.center.x - hz.x) * hz.fx + (hs.center.y - hz.y) * hz.fy + (hs.center.z - hz.z) * hz.fz;
  if (depth - hs.radius > hz.far && inHaze(o.material)) { hz.left++; return false; }
  // (at speed, things small on the screen far off: see haze.small)
  if (hz.small > 0 && depth > 50 && hs.radius < hz.small * depth && inHaze(o.material)) { hz.left++; hz.leftSmall++; return false; }
  if (hz.marks && this === hz.main && o.userData.seen !== true) o.userData.seen = true;
  return true;
};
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
  },
  end() { hz.on = hz.side = false; },
  // the frame's drawing marks what it draws, for the looks aside (see the top)
  get marks() { return hz.marks; },
  set marks(v) { hz.marks = !!v; },
  // `o` in every look aside: left out (shown false), or shown in them alone (true: it is made invisible here)
  inAside(o, shown) { if (shown) o.visible = false; asides.push([o, !!shown, false]); },
  // draw() as a small look from `camera` (its place in the world worked out already), by the rules at the top;
  // ground: how far the sharp ground is drawn (m), far: how far a 2 km square of the coarse ground (from its nearest
  // edge), small: the share of its distance a thing must be to be drawn.
  // Without a haze begun (no linear fog) draw() runs by three.js's own rules.
  aside(camera, { ground = 70, far = 200, small = 0.03 }, draw) {
    if (!hz.on || hz.side) { draw(); return; }
    kept[0] = hz.x; kept[1] = hz.y; kept[2] = hz.z; kept[3] = hz.fx; kept[4] = hz.fy; kept[5] = hz.fz;
    from(camera);
    hz.side = true; hz.ground = ground; hz.groundFar = far; hz.sideSmall = small;
    for (const a of asides) { a[2] = a[0].visible; a[0].visible = a[1]; }
    try { draw(); } finally {
      for (const a of asides) a[0].visible = a[2];
      hz.side = false;
      hz.x = kept[0]; hz.y = kept[1]; hz.z = kept[2]; hz.fx = kept[3]; hz.fy = kept[4]; hz.fz = kept[5];
    }
  },
  // how many objects the last drawing left out (for tests), and how many of them for being small (see below)
  get left() { return hz.left; },
  get leftSmall() { return hz.leftSmall; },
  // At speed (src/speedcut.js) a thing whose bounding sphere is under this share of its distance along the view, and
  // over 50 m off, is left out too (0: none). Only fogged materials, as above; the shadow pass goes by the same rule.
  get small() { return hz.small; },
  set small(k) { hz.small = k; },
};
