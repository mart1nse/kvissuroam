// What is out of the picture is asked about place by place, not piece by piece (27 Dec 2026).
//
// three.js goes over every piece of the scene in each drawing, works out where its ball stands and asks whether that is in the picture; again for the sun's shadow, and for each look round
// for the car's paint and the water's mirror. Counted on Tartu's lap that was 1,500 pieces a frame, nearly 900 of them in some 120 groups of hand-made places, landmarks and map squares, of
// which one in five had anything in the picture: St John's church alone 122 asks, seven streets away. On the page's side of a frame that walk is the largest part there is.
//
// So each group that stands directly in the scene keeps one ball round everything in it, and one for each thing directly under it, in plain numbers. Where the group's is out of the picture,
// behind the haze, or further off than the furthest of its pieces is ever drawn, it is not gone over at all; where it is not, the same is asked of each thing in it, a twentieth of the work three.js's own
// asking is. What is left out is what would have been left out piece by piece: the same picture. A ball has MORE metres to spare, for what is knocked over or breaks; a group in which something stands
// elsewhere than a frame ago, by the scene's own walk (src/still.js), or to which something came, is gone over whole until its balls are made again.
// Nothing to say for it in new code. What a ball cannot tell (lights, sprites, pieces that are never to be left out) stays as it was. `?groupcull=0` without.
import * as THREE from 'three';
import { hz, inHaze, isNearby } from './still.js';

const ON = !/[?&]groupcull=0/.test(typeof location !== 'undefined' ? location.search : '');
const MORE = 20, LEAST = 3, A_FRAME = 3;
const Q = 6;                          // (figures a ball: x, y, z, r, how near its pieces must be, does the haze hide them all)

export function createGroupCull(renderer, scene, sun) {
  const recs = new WeakMap(), hid = [], s = new THREE.Sphere(), m = new THREE.Matrix4(), fr = new THREE.Frustum(), planes = new Float64Array(24), dir = new THREE.Vector3();
  let turn = 0, off = false, left = 0, last = 0, frames = 0, nh = 0;            // (nh: how many of `hid` are; the list itself is kept as long as it has been, or it was made anew eight times a frame)

  // everything in `o` into the box `B`; false: a ball cannot tell of it
  const B = new Float64Array(6), W = new Float64Array(6);
  let near = 0, hazy = true, count = 0;
  function visit(o, R) {
    if (o.isLight || o.isSprite || o.isLOD || o.isBatchedMesh || o.isSkinnedMesh || o.isCamera) return false;
    if (o.isMesh || o.isLine || o.isPoints) {
      if (o.frustumCulled === false) return false;
      const b = o.boundingSphere !== undefined ? o.boundingSphere : o.geometry.boundingSphere;
      if (!b || !(b.radius < 1e5)) return false;                       // (not asked about yet, or not to be told)
      if (b.radius >= 0) {
        s.copy(b).applyMatrix4(o.matrixWorld);
        const c = s.center, r = s.radius;
        if (!(r >= 0) || c.x !== c.x) return false;
        if (c.x - r < B[0]) B[0] = c.x - r; if (c.y - r < B[1]) B[1] = c.y - r; if (c.z - r < B[2]) B[2] = c.z - r;
        if (c.x + r > B[3]) B[3] = c.x + r; if (c.y + r > B[4]) B[4] = c.y + r; if (c.z + r > B[5]) B[5] = c.z + r;
      }
      const w = o.userData.within;
      if (!(w > 0)) near = Infinity; else if (w > near) near = w;
      if (hazy && !inHaze(o.material)) hazy = false;
      (o.isInstancedMesh ? R.copies : R.rest).push(o, b, b.center.x, b.center.y, b.center.z, b.radius);
      count++;
    }
    const kids = o.children;
    for (let i = 0; i < kids.length; i++) if (!visit(kids[i], R)) return false;
    return true;
  }
  const empty = (b) => { b[0] = b[1] = b[2] = Infinity; b[3] = b[4] = b[5] = -Infinity; };
  function ball(to, at, b, w, h) {
    const x = (b[0] + b[3]) / 2, y = (b[1] + b[4]) / 2, z = (b[2] + b[5]) / 2, dx = b[3] - x, dy = b[4] - y, dz = b[5] - z;
    to[at] = x; to[at + 1] = y; to[at + 2] = z; to[at + 3] = Math.sqrt(dx * dx + dy * dy + dz * dz) + MORE; to[at + 4] = w; to[at + 5] = h ? 1 : 0;
  }
  function measure(g, R) {
    const kids = g.children, n = kids.length;
    R.walked = g.userData.walked || 0; R.n = n; R.copies.length = 0; R.rest.length = 0; R.ok = false; R.whole[3] = Infinity;
    if (g.userData.noGroupCull || isNearby(g)) return;
    if (R.each.length < n * Q) R.each = new Float64Array(n * Q + 12);
    let all = true, wide = 0, haze = true, told = 0; const E = R.each;
    empty(W);
    for (let i = 0; i < n; i++) {
      empty(B); near = 0; hazy = true; count = 0;
      const a = R.copies.length, b = R.rest.length;
      if (!visit(kids[i], R) || !(B[3] >= B[0])) { E[i * Q + 3] = Infinity; R.copies.length = a; R.rest.length = b; all = false; continue; }
      ball(E, i * Q, B, near, hazy);
      told += count;
      if (near > wide) wide = near; haze &&= hazy;
      for (let k = 0; k < 3; k++) { if (B[k] < W[k]) W[k] = B[k]; if (B[k + 3] > W[k + 3]) W[k + 3] = B[k + 3]; }
    }
    if (told < LEAST) { R.copies.length = R.rest.length = 0; return; }
    R.ok = true;
    if (all) ball(R.whole, 0, W, wide, haze);
  }
  // (a pool of copies laid anew has another ball, and so has a shape written again or given for another)
  function same(c, copies) {
    for (let i = 0; i < c.length; i += 6) {
      const b = copies ? c[i].boundingSphere : c[i].geometry.boundingSphere;
      if (b !== c[i + 1] || !b || b.radius !== c[i + 5] || b.center.x !== c[i + 2] || b.center.y !== c[i + 3] || b.center.z !== c[i + 4]) return false;
    }
    return true;
  }
  const good = (g, R) => R.ok && R.walked === (g.userData.walked || 0) && R.n === g.children.length;      // (the pools: `keep`, just before the frame's first drawing)

  // once a frame, before its drawings: the balls of what is new or changed made again, a few a frame, and the rest in turn
  function keep() {
    const kids = scene.children;
    let n = A_FRAME;
    for (let i = 0; i < kids.length; i++) {
      const g = kids[i];
      if (g.isMesh || g.children.length === 0 || !g.visible) continue;
      let R = recs.get(g);
      if (!R) recs.set(g, R = { whole: new Float64Array([0, 0, 0, Infinity, 0, 0]), each: new Float64Array(0), copies: [], rest: [], ok: false, n: -1, walked: -1, wait: 0, moves: 0 });
      if (R.wait > 0) { R.wait--; if (R.walked !== (g.userData.walked || 0)) R.ok = false; continue; }
      if (R.walked !== (g.userData.walked || 0) || R.n !== g.children.length || (R.ok && !same(R.copies, true))) {
        R.ok = false;
        // (what moves in every frame is asked again after longer and longer)
        if (n > 0) { n--; R.moves = Math.min(120, R.moves + 2); R.wait = R.moves >> 1; measure(g, R); }
      } else if (R.moves > 0) R.moves--;
    }
    // (the pools are looked at in every frame, the other shapes some places a frame in turn: round in about a second; and one place whole now and then)
    frames++;
    for (let i = 0; i < 6 && i < kids.length; i++) {
      const g = kids[turn = (turn + 1) % kids.length], R = recs.get(g);
      if (R && R.ok && g.visible && ((i === 0 && (frames & 3) === 0) || !same(R.rest, false))) measure(g, R);
    }
  }

  function restore() { for (let i = 0; i < nh; i++) { hid[i].visible = true; hid[i] = null; } nh = 0; }
  let shadow = false, on = false, side = false, tx = 0, ty = 0, tz = 0, half = 0;
  // is this ball out of the drawing that is about to begin?
  function out(E, k) {
    const r = E[k + 3];
    if (r === Infinity) return false;
    const x = E[k], y = E[k + 1], z = E[k + 2];
    if (shadow) {
      const px = x - tx, py = y - ty, pz = z - tz, along = px * dir.x + py * dir.y + pz * dir.z;
      if (px * px + py * py + pz * pz - along * along > (half + r) * (half + r)) return true;
    } else for (let p = 0; p < 24; p += 4) if (planes[p] * x + planes[p + 1] * y + planes[p + 2] * z + planes[p + 3] < -r) return true;
    if (!on) return false;
    const w = E[k + 4];
    if (side) return w < Infinity;
    const dx = x - hz.x, dy = y - hz.y, dz = z - hz.z;
    if (w < Infinity && dx * dx + dy * dy + dz * dz > (r + w) * (r + w)) return true;
    return E[k + 5] === 1 && dx * hz.fx + dy * hz.fy + dz * hz.fz - r > hz.far;
  }
  // by the camera's six sides or the pillar of the shadow's box along the sun's way; the haze and the pieces' own nearness as src/still.js has them
  function hideFor(cam) {
    const kids = scene.children;
    shadow = cam === null; on = hz.on; side = hz.side;
    if (shadow) {
      const c = sun.shadow.camera, a = sun.matrixWorld.elements, b = sun.target.matrixWorld.elements;
      tx = b[12]; ty = b[13]; tz = b[14]; dir.set(a[12] - tx, a[13] - ty, a[14] - tz).normalize();
      half = Math.sqrt(Math.max(c.right, -c.left) ** 2 + Math.max(c.top, -c.bottom) ** 2) / (c.zoom || 1);
    } else {
      fr.setFromProjectionMatrix(m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth);
      for (let i = 0; i < 6; i++) { const p = fr.planes[i]; planes[i * 4] = p.normal.x; planes[i * 4 + 1] = p.normal.y; planes[i * 4 + 2] = p.normal.z; planes[i * 4 + 3] = p.constant; }
    }
    for (let i = 0; i < kids.length; i++) {
      const g = kids[i];
      if (g.isMesh || g.visible !== true) continue;
      const R = recs.get(g);
      if (R === undefined || !good(g, R)) continue;
      if (out(R.whole, 0)) { g.visible = false; hid[nh++] = g; left += R.n; continue; }
      const each = g.children, E = R.each;
      for (let j = 0, k = 0; j < each.length; j++, k += Q) if (out(E, k)) { const o = each[j]; if (o.visible === true) { o.visible = false; hid[nh++] = o; left++; } }
    }
  }

  return {
    // called before the shadow's own keeper is made (src/shadowcache.js), and after it: this one goes round both
    inner() {
      if (!ON) return;
      const sm = renderer.shadowMap, was = sm.render;
      sm.render = function (lights, sc, camera) {
        if (sc !== scene || off || !lights.length || !sm.enabled || (sm.autoUpdate === false && sm.needsUpdate === false) || lights[0] !== sun) return was.call(sm, lights, sc, camera);
        hideFor(null);
        try { return was.call(sm, lights, sc, camera); } finally { restore(); }
      };
    },
    outer() {
      if (!ON) return;
      const sm = renderer.shadowMap, was = sm.render, before = scene.onBeforeRender;
      // (three.js calls it in each drawing of the scene once it has gone over the pieces, shadows or none)
      sm.render = function (lights, sc, camera) { if (sc === scene && nh) restore(); return was.call(sm, lights, sc, camera); };
      scene.onBeforeRender = function (r, sc, camera, target) { before.call(this, r, sc, camera, target); if (nh) restore(); if (!off && sc === scene) hideFor(camera); };
    },
    frame() { if (!ON) return; if (nh) restore(); last = left; left = 0; keep(); },
    get on() { return ON && !off; },
    set on(v) { off = !v; restore(); },
    // things that nobody went over in the last frame's drawings, and the groups
    get left() { return last; },
    get groups() { return scene.children.map((g) => [g.name || g.id, recs.get(g)]).filter((q) => q[1]); },
  };
}
