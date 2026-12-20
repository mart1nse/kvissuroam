// The sun's shadow kept for what stands still, drawn again only for what moves (Martin, 17 Dec 2026, his pick of the
// night's ideas: "keep the tree and house shadows still and only redraw what moves").
//
// The sun's shadow pass drew the whole scene again every frame: on a Toomemägi lap with ?rich=1, 36 pieces and 167
// thousand triangles a frame, for a picture whose houses, trees and ground had not moved. Now the still part is drawn
// when the shadow's box moves (it follows the car in steps of some 6 m, `BIG` in main.js's snapSun) or every REFRESH s
// (a house the warmer let in, a pushed tyre stack, a tree piece refilled), and kept in a depth buffer of its own on the
// card. Every other frame that buffer is copied back into the shadow's picture (a blit of its depth, no drawing) and
// only what moves is drawn over it: our own car, the other players' cars, and what a place marks in MOVING (the
// jogger, the lifter).
//
// It works inside three's own shadow pass (renderer.shadowMap.render, wrapped), so three's own depth materials,
// programs and matrices are the ones used: no program more. Only the frame's own drawing (`arm` before drawScene); the
// car's look round and the water's mirror draw with the shadow as it stands, as before. ?shadowcache=0 the old way.
import * as THREE from 'three';

// roots of things that move by themselves and cast the sun's shadow (a place adds its own; gone from the scene, skipped)
export const MOVING = new Set();
// how long the still part may stand unredrawn, s
const REFRESH = 0.5;
// how long a thing that moved is drawn with what moves after it last moved, s
const REST = 2;

export function createShadowCache(renderer, sun, scene) {
  const sm = renderer.shadowMap, gl = renderer.getContext(), state = renderer.state, props = renderer.properties;
  const orig = sm.render;
  let armed = false, dirty = true, since = 0, dt = 0, player = null, did = false;
  let fbo = null, rb = null, w = 0, h = 0, lastMap = null;
  const at = new THREE.Vector3(NaN, 0, 0), way = new THREE.Vector3();
  const roots = [], skip = new Set();
  // what casts in the kept part, and how each stood when it was drawn (a matrix's first and last column, the
  // copies' version and count, shown or not): one that changes is drawn with what moves until it has rested
  let casters = [], snap = new Float64Array(0);
  const movers = new Map();
  const noClear = () => {};
  let statics = 0, moves = 0, learnt = 0;
  const why = { refresh: 0, box: 0, sun: 0, learn: 0, rest: 0, still: 0 };

  function inScene(o) {
    for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q === scene) return true; }
    return false;
  }
  function gather() {
    roots.length = 0;
    if (player && inScene(player)) roots.push(player);
    const ch = scene.children;
    for (let i = 0; i < ch.length; i++) { const c = ch[i]; if (c.visible && c.userData.remoteCar) roots.push(c); }
    for (const g of MOVING) if (inScene(g)) roots.push(g);
  }
  function collect(o) {
    if (skip.has(o)) return;
    if ((o.isMesh || o.isLine || o.isPoints) && o.castShadow) casters.push(o);
    if (!o.visible) return;
    const ch = o.children;
    for (let i = 0; i < ch.length; i++) collect(ch[i]);
  }
  function put(o, k) {
    const e = o.matrixWorld.elements, im = o.isInstancedMesh;
    snap[k] = e[0]; snap[k + 1] = e[2]; snap[k + 2] = e[12]; snap[k + 3] = e[13]; snap[k + 4] = e[14];
    snap[k + 5] = im ? o.instanceMatrix.version : 0; snap[k + 6] = im ? o.count : 0; snap[k + 7] = o.visible ? 1 : 0;
  }
  function moved(o, k) {
    const e = o.matrixWorld.elements, im = o.isInstancedMesh;
    return snap[k] !== e[0] || snap[k + 1] !== e[2] || snap[k + 2] !== e[12] || snap[k + 3] !== e[13] || snap[k + 4] !== e[14]
      || snap[k + 5] !== (im ? o.instanceMatrix.version : 0) || snap[k + 6] !== (im ? o.count : 0) || snap[k + 7] !== (o.visible ? 1 : 0);
  }
  function record() {
    skip.clear();
    for (let i = 0; i < roots.length; i++) skip.add(roots[i]);
    casters.length = 0;
    collect(scene);
    if (snap.length < casters.length * 8) snap = new Float64Array(casters.length * 10);
    for (let i = 0; i < casters.length; i++) put(casters[i], i * 8);
  }
  // what has moved since it was kept: drawn with what moves from now, and the kept part drawn again without it
  function look() {
    for (let i = 0; i < casters.length; i++) {
      const o = casters[i], k = i * 8;
      if (!moved(o, k)) continue;
      put(o, k);
      // (a piece filled again now and then, as the trees' shadow piece as the box moves: the kept part again, once)
      if (o.userData.shadowStill) { dirty = true; why.still++; continue; }
      if (!movers.has(o)) { dirty = true; learnt++; why.learn++; }
      movers.set(o, REST);
    }
    for (const [o, t] of movers) {
      if (t - dt > 0) movers.set(o, t - dt);
      else { movers.delete(o); dirty = true; why.rest++; }                  // (rested: back into the kept part)
    }
  }
  function ensure(map) {
    if (fbo && w === map.width && h === map.height) return;
    if (fbo) { gl.deleteFramebuffer(fbo); gl.deleteRenderbuffer(rb); }
    w = map.width; h = map.height;
    rb = gl.createRenderbuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER, rb);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);      // (three's shadow depth: DepthFormat, UnsignedIntType)
    gl.bindRenderbuffer(gl.RENDERBUFFER, null);
    fbo = gl.createFramebuffer();
    state.bindFramebuffer(gl.FRAMEBUFFER, fbo);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, rb);
    state.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  function blit(src, dst) {
    state.bindFramebuffer(gl.READ_FRAMEBUFFER, src);
    state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, dst);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    state.bindFramebuffer(gl.READ_FRAMEBUFFER, null);
    state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, null);
  }
  function drawOne(lights, o, camera) { sm.needsUpdate = true; orig.call(sm, lights, o, camera); }
  function drawMoving(lights, camera) {
    const clear = renderer.clear;
    renderer.clear = noClear;
    try {
      for (let i = 0; i < roots.length; i++) drawOne(lights, roots[i], camera);
      for (const o of movers.keys()) if (o.castShadow && inScene(o)) drawOne(lights, o, camera);
    } finally { renderer.clear = clear; sm.needsUpdate = false; }
    moves++;
  }
  sm.render = function (lights, sc, camera) {
    if (!armed || sc !== scene) return orig.call(sm, lights, sc, camera);
    armed = false;
    if (lights.length !== 1 || lights[0] !== sun) { sm.needsUpdate = true; return orig.call(sm, lights, sc, camera); }
    const rt = renderer.getRenderTarget(), face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel();
    gather();
    look();
    let map = sun.shadow.map, mp = map && props.get(map).__webglFramebuffer;
    if (dirty || !mp || map !== lastMap) {
      // the still part: what moves out of it, drawn whole, kept
      const hid = [];
      for (let i = 0; i < roots.length; i++) if (roots[i].visible) { hid.push(roots[i]); roots[i].visible = false; }
      for (const o of movers.keys()) if (o.visible) { hid.push(o); o.visible = false; }
      sm.needsUpdate = true;
      try { orig.call(sm, lights, sc, camera); } finally { for (let i = 0; i < hid.length; i++) hid[i].visible = true; }
      map = sun.shadow.map; mp = map && props.get(map).__webglFramebuffer;
      if (!mp) return;
      ensure(map);
      blit(mp, fbo);
      lastMap = map; dirty = false; since = 0; statics++; did = true;
      at.copy(sun.target.position); way.copy(sun.position).sub(sun.target.position);
      record();
    } else blit(fbo, mp);
    if (roots.length || movers.size) drawMoving(lights, camera);
    renderer.setRenderTarget(rt, face, mip);
  };

  return {
    // before the frame's own drawing: its shadow is the kept part with what moves drawn over it
    // busy: the frame sends a picture or a piece of a model to the card. One heavy thing a frame (an outside review,
    // 20 Dec 2026): the half-second redraw of the still part waits for a frame that sends nothing, a second at most;
    // a step of the box, the sun turning and things that moved or rested are drawn at once (the kept part would
    // stand in the wrong place). The look round and the water's mirror give way to a frame that drew it (`did`).
    arm(dtNow, car, busy = false) {
      player = car; did = false;
      if (!sm.enabled || !sun.castShadow) { dirty = true; armed = false; return; }
      sm.autoUpdate = false;
      dt = dtNow; since += dtNow;
      if (since >= REFRESH && (!busy || since >= REFRESH * 2)) { dirty = true; why.refresh++; }
      else if (at.distanceToSquared(sun.target.position) > 1e-4) { dirty = true; why.box++; }
      else { const dx = sun.position.x - sun.target.position.x - way.x, dy = sun.position.y - sun.target.position.y - way.y, dz = sun.position.z - sun.target.position.z - way.z; if (dx * dx + dy * dy + dz * dz > 1e-4) { dirty = true; why.sun++; } }
      armed = true;
    },
    // the frame's drawing is done: every other drawing (stills, the menu's) as three does it
    done() { armed = false; sm.autoUpdate = true; },
    // the still part again at the next frame (a jump, a level's change)
    stir() { dirty = true; },
    // the still part was drawn whole in this frame (after the frame's drawing)
    get did() { return did; },
    // a frame drawn without the cache (the effect weigh's shadow off): nothing drawn whole in it
    idle() { did = false; },
    get statics() { return statics; },
    get moves() { return moves; },
    get movers() { return movers.size; },
    get learnt() { return learnt; },
    get casters() { return casters.length; },
    why,
  };
}
