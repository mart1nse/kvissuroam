// What stands wholly behind something is not drawn (Martin, 17 Dec 2026, the night's pass: "do some novel checks to
// make sure things are not loaded or bringing excessive weight if they are behind something"). Drawn again with the
// depth it left, each piece asked whether any of its pixels came through: on the Toomemägi lap with ?rich=1 six views in
// ten of the triangles drawn showed none, the sharp ground's tiles behind the houses and the crests, the wood floor's
// ferns up the bank (92 % of theirs); a box round the piece, drawn last with nothing written, said so for 85 % of them.
// So a piece that is watched (`occlude(mesh)`) has such a box, drawn after everything solid in the frame's own drawing
// and asked of the graphics card (an occlusion query, answered a frame or two later). Three answers of no pixel in a row,
// and the piece is left out of the frame's drawing (src/still.js), not of its shadow, the car's look round or the water's
// mirror. It is drawn again from the first answer that any pixel of its box came through. Kept conservative, because an
// answer comes late: the box is wider by what the camera may go in that time; an answer counts only while the camera is
// within that of where it was asked and for four frames; a box not asked in a frame (out of the view) counts as seen; and
// a piece is always drawn with the camera within 8 m of its box. Only a turn of the camera cannot show what was behind
// something (it shows only what is at the view's edge, and a box off the view is not asked, so counts as seen).
// One program (the boxes', made with the scene's), no picture. `?occlude=0` off, `?occlude=1` on a page without the
// richer look.
import * as THREE from 'three';

const ON = typeof location !== 'undefined' && !/[?&]occlude=0/.test(location.search);
const waiting = [];
const BIG = 5000;               // (triangles: a thing found by itself is watched from this many)
let api = null;

// watch a mesh (a ground tile, a piece of copies): its box is taken now, in the world, so it must be in place.
// of: another watched mesh whose box holds this one too (a tile's raised pavements): left out with it, no box of its own
export function occlude(o, of = null) {
  if (!ON || !o) return o;
  if (of) { o.userData.occOf = of; return o; }
  if (api) api.watch(o); else waiting.push(o);
  return o;
}

export function createOcclusion(renderer, scene, camera, haze, enabled) {
  if (!ON || !enabled) { waiting.length = 0; return null; }
  const gl = renderer.getContext();
  if (!gl.createQuery) return null;
  const ANY = gl.ANY_SAMPLES_PASSED_CONSERVATIVE;
  const geo = new THREE.BoxGeometry(1, 1, 1);
  geo.computeBoundingSphere();
  const mat = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, fog: false, side: THREE.DoubleSide });
  mat.name = 'occlusion box';
  const boxes = new THREE.Group();
  boxes.name = 'occlusion boxes';
  boxes.userData.noGroupCull = true;                 // (its boxes are put where they stand by hand: src/groupcull.js)
  scene.add(boxes);
  const list = [];
  const stats = { trials: 0, shown: 0 };
  const plainHook = THREE.Object3D.prototype.onBeforeRender;
  let seeing = false, asking = null, frame = 0, slack = 2, out = 0, made = 0;
  const cx = { x: 0, y: 0, z: 0 };
  const before = function (r, s, cam) {
    const e = this.userData.occ;
    if (!seeing || cam !== camera || asking || e.pending) return;
    gl.beginQuery(ANY, e.q); asking = e;
    e.askF = frame; e.ax = cx.x; e.ay = cx.y; e.az = cx.z; e.aSlack = slack;
  };
  const after = function () { const e = this.userData.occ; if (asking !== e || e.tAsk) return; gl.endQuery(ANY); e.pending = true; asking = null; };
  // (the piece itself, drawn now and then while its box says hidden, asks for itself: a piece that shows while its box
  // says it does not is drawn where its box does not reach, and is never left out again)
  const tryBefore = function (r, s, cam) {
    const e = this.userData.occ;
    if (!e || !e.trying || !seeing || cam !== camera || asking || e.tPending) return;
    gl.beginQuery(ANY, e.q2); asking = e; e.tAsk = true;
  };
  const tryAfter = function () { const e = this.userData.occ; if (!e || asking !== e || !e.tAsk) return; gl.endQuery(ANY); e.tAsk = false; e.tPending = true; e.trying = false; asking = null; };
  const shown = (o) => { for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q === scene) return true; } return false; };
  // (a shape's box, read straight off its list: three.js's own way makes a vector of each corner, and the houses of a
  // square that came into the picture together took 27 ms of one frame, 22 Dec 2026)
  // (`userData.box`: a piece that draws a part of a list it shares says where that part stands, the cells of a square's houses)
  // (`b`: the box so far, lowest x y z, then highest. A few hundred points a call: gone over in one call, the loop was compiled while it first ran,
  // before the browser had ever come to the lines after it, and that code was thrown out at the end of call after call, up to 93
  // times on a lap of Rapla, 30 Dec 2026)
  const emptyBox = () => Float64Array.of(Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity);
  function boxFew(a, w, from, to, b) {
    let x0 = b[0], y0 = b[1], z0 = b[2], x1 = b[3], y1 = b[4], z1 = b[5];
    for (let i = from * w, n = to * w; i < n; i += w) {
      const x = a[i], y = a[i + 1], z = a[i + 2];
      if (x < x0) x0 = x; if (x > x1) x1 = x;
      if (y < y0) y0 = y; if (y > y1) y1 = y;
      if (z < z0) z0 = z; if (z > z1) z1 = z;
    }
    b[0] = x0; b[1] = y0; b[2] = z0; b[3] = x1; b[4] = y1; b[5] = z1;
  }
  function boxPart(a, w, from, to, b) { for (let i = from; i < to; i += 400) boxFew(a, w, i, Math.min(to, i + 400), b); }
  function boxOf(g) {
    if (g.userData.box) { g.boundingBox = g.userData.box; return; }
    const P = g.attributes.position, a = P.array, w = P.itemSize;
    if (P.isInterleavedBufferAttribute || P.normalized || w < 3 || g.morphAttributes.position) { g.computeBoundingBox(); return; }
    const b = emptyBox();
    boxPart(a, w, 0, P.count, b);
    g.boundingBox ||= new THREE.Box3();
    g.boundingBox.min.fromArray(b); g.boundingBox.max.fromArray(b, 3);
  }
  function watch(o, boxed = false) {
    if (o.userData.occ) return;
    o.updateMatrixWorld();
    const bb = new THREE.Box3();
    if (o.isInstancedMesh) { o.computeBoundingBox(); bb.copy(o.boundingBox); }
    else {
      const g = o.geometry;
      // (taken anew: a box of before may be from before the shape was laid on the ground. A shape a phone's page has let go,
      // cardonly.js, had its box taken as it went)
      // (`userData.boxed`: whoever made it says its box is right as it stands)
      if (boxed || (g?.userData.boxed && g.boundingBox)); else if (g?.attributes?.position?.array) boxOf(g); else if (!g?.attributes?.position || !g.boundingBox) return;
      bb.copy(g.boundingBox);
    }
    if (bb.isEmpty()) return;
    const lb = bb.clone();
    bb.applyMatrix4(o.matrixWorld);
    const box = new THREE.Mesh(geo, mat);
    box.matrixAutoUpdate = false; box.renderOrder = 1e6; box.visible = false; box.name = 'occlusion box';
    box.onBeforeRender = before; box.onAfterRender = after;
    const e = { o, box, bb, lb, mw: o.matrixWorld.clone(), pa: o.isInstancedMesh ? null : o.geometry.attributes.position, pv: o.isInstancedMesh ? -1 : o.geometry.attributes.position.version, q: gl.createQuery(), pending: false, zeros: 0, seen: 0, k: made++, resF: -99, askF: -99, ax: 0, ay: 0, az: 0, aSlack: 0, q2: null, trying: false, tAsk: false, tPending: false, bad: 0, rx: 0, ry: 0, rz: 0, rSlack: 0, sum: undefined, out: false, gone: 0 };
    box.userData.occ = e;
    o.userData.occ = e;
    if (o.onBeforeRender === plainHook && o.onAfterRender === THREE.Object3D.prototype.onAfterRender) { e.q2 = gl.createQuery(); o.onBeforeRender = tryBefore; o.onAfterRender = tryAfter; }
    // (its points' sum from the start: without it each piece had its whole shape gone over a second time, 23 Dec 2026)
    if (!o.isInstancedMesh && o.geometry.attributes.position.array) e.sum = someOf(o.geometry.attributes.position.array);
    boxes.add(box);
    haze.inAside(box, false);
    list.push(e);
  }
  // (the heights and places of 48 points spread over a shape, as one number)
  function someOf(a) {
    const n = (a.length / 3) | 0, step = Math.max(1, n / 48);
    let t = n;
    for (let i = 0; i < n; i += step) { const k = (i | 0) * 3; t = t * 1.0001 + a[k] + a[k + 1] * 3 + a[k + 2] * 7; }
    return t;
  }
  // (its place and its turn are all that tells: six figures of the sixteen)
  const moved = (a, b) => a[12] !== b[12] || a[14] !== b[14] || a[13] !== b[13] || a[0] !== b[0] || a[2] !== b[2] || a[5] !== b[5];
  const gap = (lo, hi, v) => (v < lo ? (lo - v) * (lo - v) : v > hi ? (v - hi) * (v - hi) : 0);
  function drop(i) {
    const e = list[i];
    if (asking === e) { gl.endQuery(ANY); asking = null; }
    gl.deleteQuery(e.q); if (e.q2) { gl.deleteQuery(e.q2); e.o.onBeforeRender = plainHook; e.o.onAfterRender = THREE.Object3D.prototype.onAfterRender; } boxes.remove(e.box); e.o.userData.occ = undefined;
    list[i] = list[list.length - 1]; list.pop();
  }
  // Big solid things that stand still are found by themselves (a map square's houses, a place's merged walls): a few
  // hundred of the scene's things looked at a frame, the whole scene again every few seconds. Things that moved since they were
  // last looked at, see-through ones, copies (their places change), and anything with a drawing hook of its own are left alone.
  const looked = new WeakSet(), seenAt = new WeakMap(), stack = [];
  let restAt = 0;
  const solid = (m) => !!m && !m.transparent && m.depthWrite && m.depthTest && m.colorWrite !== false;
  function fits(o) {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o.frustumCulled === false || o.renderOrder < 0 || o.onBeforeRender !== plainHook || o.morphTargetInfluences) return false;
    const g = o.geometry, n = g?.index ? g.index.count : g?.attributes?.position?.count || 0;
    if (g?.userData.box ? Math.min(n, g.drawRange.count) < BIG : n < 3 * BIG) return false;       // (a cell of a square's houses from a third of that)
    if (!(g.attributes.position.array || g.boundingBox)) return false;
    if (Array.isArray(o.material) ? !o.material.every(solid) : !solid(o.material)) return false;
    // (and stood where it stood when last looked at: a car going by is not taken)
    const was = seenAt.get(o);
    if (!was) { seenAt.set(o, o.matrixWorld.clone()); return false; }
    if (!was.equals(o.matrixWorld)) { was.copy(o.matrixWorld); return false; }
    return true;
  }
  // A big shape's box found a part a frame, then watched as any other.
  const PART = 30000;
  let half = null;
  function measureLater(o) {
    const g = o.geometry, P = g.attributes.position;
    if (g.userData.box || (g.userData.boxed && g.boundingBox) || !P.array || P.isInterleavedBufferAttribute || P.normalized || P.itemSize < 3 || g.morphAttributes.position || P.count <= PART) return false;
    half = { o, g, P, v: P.version, sum: someOf(P.array), i: 0, b: emptyBox() };
    return true;
  }
  function measure() {
    const h = half, a = h.P.array, w = h.P.itemSize;
    if (!h.o.parent || !a || h.g.attributes.position !== h.P || h.P.version !== h.v || h.o.userData.occ) { half = null; return; }      // (gone, let go or changed meanwhile: looked at again in the next round)
    boxPart(a, w, h.i, h.i = Math.min(h.P.count, h.i + PART), h.b);
    if (h.i < h.P.count) return;
    half = null;
    if (someOf(a) !== h.sum) return;      // (moved in place while it was measured)
    h.g.boundingBox ||= new THREE.Box3();
    h.g.boundingBox.min.fromArray(h.b); h.g.boundingBox.max.fromArray(h.b, 3);
    watch(h.o, true);
  }
  function scan() {
    if (half) { measure(); return; }
    if (!stack.length) { const now = performance.now(); if (now - restAt < 2000) return; restAt = now; for (const c of scene.children) if (c !== boxes) stack.push(c); }
    for (let k = 0; k < 300 && stack.length; k++) {
      const o = stack.pop();
      for (const c of o.children) stack.push(c);
      if (looked.has(o) || o.userData.occ || o.userData.occOf || o.userData.noOcc) continue;      // (noOcc: a merged piece seen only from near, its box dearer than what it saves)
      if (!o.isMesh) continue;
      // (one a frame, and a shape of many corners over the next frames, a part a frame: an Old Town place's merged piece took 25 ms at once)
      if (fits(o)) { if (!measureLater(o)) watch(o); return; }
      if (o.isInstancedMesh || o.isSkinnedMesh || o.frustumCulled === false) looked.add(o);
    }
  }
  api = {
    watch,
    // before the frame's drawing: the answers come in, each piece is left out or not, the boxes go where they stand.
    // dt: the frame's time (s)
    frame(dt) {
      frame++;
      camera.updateMatrixWorld();
      const p = camera.matrixWorld.elements, speed = Math.hypot(p[12] - cx.x, p[13] - cx.y, p[14] - cx.z) / Math.max(dt, 1 / 240);
      cx.x = p[12]; cx.y = p[13]; cx.z = p[14];
      // (the camera may go this far before an answer asked now is read: three frames)
      slack = 1.5 + Math.min(10, speed * Math.max(dt, 1 / 60) * 4);
      out = 0;
      scan();
      // (a shape can be changed in place without the card being told, before its first drawing, as a place lays its
      // houses on the ground: one watched piece's box is taken again a frame, in turn)
      // (not one that says its box is right as it stands: a square's props change places as the car goes, and each time their piece's
      // hundred thousand corners were gone over again, 23 Dec 2026)
      // (told by 48 of its points: only a piece whose points moved has its whole shape gone over, 0.2 ms a frame before)
      if (list.length) {
        const e = list[frame % list.length], g = e.o.geometry, sum = e.o.isInstancedMesh || g?.userData.boxed || !g?.attributes?.position?.array ? e.sum : someOf(g.attributes.position.array);
        if (sum !== e.sum) {
          e.sum = sum;
          const a = e.lb.min.x, b = e.lb.min.y, c0 = e.lb.min.z, d0 = e.lb.max.x, f0 = e.lb.max.y, h0 = e.lb.max.z;
          boxOf(g); e.lb.copy(g.boundingBox);
          if (a !== e.lb.min.x || b !== e.lb.min.y || c0 !== e.lb.min.z || d0 !== e.lb.max.x || f0 !== e.lb.max.y || h0 !== e.lb.max.z) { e.bb.copy(e.lb).applyMatrix4(e.mw); e.zeros = 0; }
        }
      }
      // (and one a frame whether it still hangs in the scene: a piece goes with the group it stands in, too, and was kept for good then)
      if (list.length) { const i = frame % list.length, e = list[i]; let q = e.o; while (q.parent) q = q.parent; if (q === scene) e.off = 0; else if ((e.off = (e.off || 0) + 1) > 2) drop(i); }
      for (let i = list.length - 1; i >= 0; i--) {
        const e = list[i];
        if (!e.o.parent) { if (++e.gone > 120) drop(i); else { e.box.visible = false; e.out = false; } continue; }
        e.gone = 0;
        // (one never left out, or one waiting for its answer or seen the last times it asked: no box to draw and nothing to
        // work out this frame. Seen six times on end, it asks one frame in eight; from the first answer of no pixel, every
        // frame it can. 22 Dec 2026: a frame on the Toomemägi lap went over a few hundred pieces and drew a box for each in
        // view, 0.45 ms of the page's work and as many drawings again as there were pieces)
        const turn = e.zeros > 0 || (e.zeros === 0 && (e.seen < 6 || ((frame + e.k) & 7) === 0));
        if (!turn && !e.pending && !e.tPending) { e.box.visible = false; e.out = false; continue; }
        // (moved since its box was taken: stir in still.js; the box again, and no answer of before counts)
        // (or its shape changed: the box taken from it again where it can be)
        if (moved(e.o.matrixWorld.elements, e.mw.elements)) { e.mw.copy(e.o.matrixWorld); e.bb.copy(e.lb).applyMatrix4(e.mw); e.zeros = 0; }
        if (e.pv >= 0) {
          const pa = e.o.geometry.attributes.position;
          if (pa !== e.pa || pa.version !== e.pv) {
            e.pa = pa; e.pv = pa.version;
            if (e.o.geometry.userData.boxed);           // (its box holds whatever moves in it: a square's street furniture, written every few metres driven)
            else if (pa.array) { boxOf(e.o.geometry); e.lb.copy(e.o.geometry.boundingBox); e.bb.copy(e.lb).applyMatrix4(e.mw); e.zeros = 0; }
            else e.zeros = -1e9;           // (no shape on the page to take a box from: never left out)
          }
        }
        if (e.pending && gl.getQueryParameter(e.q, gl.QUERY_RESULT_AVAILABLE)) {
          e.pending = false;
          if (gl.getQueryParameter(e.q, gl.QUERY_RESULT)) { if (e.zeros > 0) e.zeros = 0; e.seen++; } else { e.zeros++; e.seen = 0; }
          e.resF = e.askF; e.rx = e.ax; e.ry = e.ay; e.rz = e.az; e.rSlack = e.aSlack;
        }
        if (e.tPending && gl.getQueryParameter(e.q2, gl.QUERY_RESULT_AVAILABLE)) {
          e.tPending = false;
          stats.trials++;
          if (gl.getQueryParameter(e.q2, gl.QUERY_RESULT) && e.zeros >= 3) { stats.shown++; if (++e.bad >= 2) e.zeros = -1e9; }
        }
        const lo = e.bb.min, hi = e.bb.max, far = gap(lo.x, hi.x, cx.x) + gap(lo.y, hi.y, cx.y) + gap(lo.z, hi.z, cx.z);      // (metres squared)
        // (a piece drawn only near, past its distance: no box either)
        const w = e.o.userData.within, vis = shown(e.o) && !(w > 0 && far > w * w);
        // (nor a box wholly behind the camera, which three.js would be asked about for nothing: its corner furthest along the view)
        const ask = vis && turn && !e.pending && far > 64
          && ((p[8] < 0 ? hi.x + slack : lo.x - slack) - cx.x) * p[8] + ((p[9] < 0 ? hi.y + slack : lo.y - slack) - cx.y) * p[9] + ((p[10] < 0 ? hi.z + slack : lo.z - slack) - cx.z) * p[10] < 0;
        e.box.visible = ask;
        e.out = vis && far > 64 && e.zeros >= 3 && frame - e.resF <= 4 && (cx.x - e.rx) ** 2 + (cx.y - e.ry) ** 2 + (cx.z - e.rz) ** 2 < e.rSlack * e.rSlack;
        // (one frame in 90 a piece left out is drawn and asks for itself)
        if (e.out && e.q2 && !e.tPending && (frame + e.k) % 90 === 0) { e.out = false; e.trying = true; }
        if (e.out) out++;
        if (ask) {
          const m = e.box.matrix.elements;
          m[0] = hi.x - lo.x + 2 * slack; m[5] = hi.y - lo.y + 2 * slack; m[10] = hi.z - lo.z + 2 * slack;
          m[12] = (lo.x + hi.x) / 2; m[13] = (lo.y + hi.y) / 2; m[14] = (lo.z + hi.z) / 2;
          e.box.matrixWorld.copy(e.box.matrix);
        }
      }
    },
    // around the frame's own drawing (not a look or a mirror)
    set seeing(v) { seeing = !!v; if (!seeing && asking) { gl.endQuery(ANY); asking.pending = true; asking = null; } },
    get watched() { return list.length; },
    get pieces() { return list; },
    get at() { return frame; },
    stats,
    get out() { return out; },
  };
  for (const o of waiting) watch(o);
  waiting.length = 0;
  return api;
}
