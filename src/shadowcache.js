// The sun's shadow kept for what stands still, drawn again only for what moves (Martin, 17 Dec 2026, his pick of the
// night's ideas: "keep the tree and house shadows still and only redraw what moves").
//
// The sun's shadow pass drew the whole scene again every frame: on a Toomemägi lap with ?rich=1, 36 pieces and 167
// thousand triangles a frame, for a picture whose houses, trees and ground had not moved. Now the still part is drawn
// when the shadow's box moves (it steps some 16 m at a time ahead of the car, src/sunbox.js) or every REFRESH s
// (a house the warmer let in, a pushed tyre stack, a tree piece refilled), and kept in a depth buffer of its own on the
// card. Every other frame that buffer is copied back into the shadow's picture (a blit of its depth, no drawing) and
// only what moves is drawn over it: our own car, the other players' cars, and what a place marks in MOVING (the
// jogger, the lifter).
//
// It works inside three's own shadow pass (renderer.shadowMap.render, wrapped), so three's own depth materials,
// programs and matrices are the ones used: no program more. Only the frame's own drawing (`arm` before drawScene); the
// car's look round and the water's mirror draw with the shadow as it stands, as before. ?shadowcache=0 the old way.
//
// Calmer still (`calm`; Martin, 22 Dec 2026, of the review of Strada Passo Sera: "Do 1 2 5 6 7 8 ... under fin=1"; the
// eighth of its ideas; CALM_SHADOW in src/city.js, `&shadowparts=1` whole again): a page with it draws the still part in
// `parts` frames, not one. A second kept buffer takes it piece by piece, a share of the casters a frame, while the shadow
// on the screen stands as it was, box and all, and the two change places when the last share is in: at 100 km/h the box
// moves four or five times a second, and each time was one frame that drew 60 to 130 pieces more than its neighbours.
// Standing still with nothing being built it is drawn again every two seconds, not twice a second (`quiet`). And phones
// have it: their shadow pass drew every wall, car and pole round the car again in every frame. (Old and new are not faded
// into one another as in that game: its sun moves, ours stands, and the box moves by whole pixels of its picture, so
// what stood in both is the same to the pixel, and what comes in does so at the box's edge, where the shadow fades.)
//
// And seldom at speed (26 Dec 2026, Martin, driving round Helsinki: "perhaps a bit of stutteriness"): at 130 km/h three frames of
// every four drew a share. The box steps a third as often now (src/sunbox.js: `shown` is told which box is read in the
// frame, `ahead` that the kept part is to be drawn again anyway, so the box may step at no cost), and a piece whose copies are only laid
// anew as the car goes (`userData.shadowStill`: the trees' casters, the houses' parts, the street's lamps) no longer has the
// kept part drawn again for it at once, but with the next step, half a second later at most. What has to be seen at once says so:
// `userData.shadowNow = true` for one time (a lamp that was knocked over), `userData.shadowStill = 'now'` always (tyres that are shoved).
import * as THREE from 'three';

// roots of things that move by themselves and cast the sun's shadow (a place adds its own; gone from the scene, skipped)
export const MOVING = new Set();
// how long the still part may stand unredrawn, s
const REFRESH = 0.5;
const REFRESH_QUIET = 2;         // (the same with nothing being built and the box standing, `calm`)
// how long a thing that moved is drawn with what moves after it last moved, s
const REST = 2;
const COLOURED = /[?&]shadowcolour=1/.test(typeof location !== 'undefined' ? location.search : '');

// parts: in how many frames the still part is drawn (1: in one, one kept buffer); calm: seldom while nothing changes
// shown(box): which box's picture this frame reads; ahead(): the still part is about to be drawn again, the box may step (the light's target moved)
export function createShadowCache(renderer, sun, scene, { parts = 1, calm = false, shown = () => {}, ahead = () => {} } = {}) {
  const sm = renderer.shadowMap, gl = renderer.getContext(), state = renderer.state, props = renderer.properties;
  const orig = sm.render;
  let armed = false, dirty = true, whole = true, soft = false, since = 0, dt = 0, player = null, did = false;
  let fbo = null, rb = null, w = 0, h = 0, lastMap = null;
  // (the second buffer the next still part is drawn into, a share a frame: `at` is which share comes next, -1 none; it
  // is given to three.js as a target of our own, a framebuffer of depths with no colours, so its own pass draws into it)
  const next = { fbo: null, rb: null, rt: null, part: -1, at: new THREE.Vector3() }, SHARE = 1 << 28;
  let checked = false, dead = false, partDraws = 0;
  const at = new THREE.Vector3(NaN, 0, 0), way = new THREE.Vector3(), mid = new THREE.Vector3();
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
  // Whether a caster that has moved lies nowhere near the shadow's box, now or a moment ago: nothing of it is in the kept part, so its moving is nobody's
  // business here (30 Dec 2026, Martin, standing in Helsinki's Senate Square: "some hitches in helsinki square": the SkyWheel 400 m off starts and stops, and
  // each time all of the square's still shadow was drawn again, twice in eight seconds). When the box steps near it, all is drawn anyway
  function away(o, k) {
    const b = o.isInstancedMesh ? o.boundingSphere : o.boundingSphere || o.geometry.boundingSphere, e = o.matrixWorld.elements;
    if (!b || Math.abs(e[12] - snap[k + 2]) + Math.abs(e[14] - snap[k + 4]) > 20) return false;
    mid.copy(b.center).applyMatrix4(o.matrixWorld);
    const c = next.part < 0 ? at : next.at, x = mid.x - c.x, z = mid.z - c.z, r = b.radius * o.matrixWorld.getMaxScaleOnAxis() + 200;
    return x * x + z * z > r * r;
  }
  // what has moved since it was kept: drawn with what moves from now, and the kept part drawn again without it
  function look() {
    for (let i = 0; i < casters.length; i++) {
      const o = casters[i], k = i * 8;
      if (!moved(o, k)) continue;
      const off = away(o, k);
      put(o, k);
      if (off) { movers.delete(o); continue; }
      // (a piece laid anew now and then, as the trees' shadow piece as the box moves: in the kept part with its next drawing)
      const still = o.userData.shadowStill;
      if (still) { if (still === 'now' || o.userData.shadowNow) { o.userData.shadowNow = false; dirty = true; why.still++; } else soft = true; continue; }
      if (!movers.has(o)) { dirty = true; learnt++; why.learn++; }
      movers.set(o, REST);
    }
    for (const [o, t] of movers) {
      if (t - dt > 0) movers.set(o, t - dt);
      else { movers.delete(o); dirty = true; why.rest++; }                  // (rested: back into the kept part)
    }
  }
  function depths() {
    const r = gl.createRenderbuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER, r);
    gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, w, h);      // (three's shadow depth: DepthFormat, UnsignedIntType)
    gl.bindRenderbuffer(gl.RENDERBUFFER, null);
    const f = gl.createFramebuffer();
    state.bindFramebuffer(gl.FRAMEBUFFER, f);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r);
    state.bindFramebuffer(gl.FRAMEBUFFER, null);
    return [f, r];
  }
  // The shadow is depths alone, yet three.js gives its picture colours too: 2048 by 2048 of them are 16 MB of the card's memory that nothing reads, and a phone's card (Apple's too), which draws a
  // picture in tiles, wrote them all out every frame. So they are taken off it once it is made (27 Dec 2026; `?shadowcolour=1` with), and the kept part and the shadow itself are one kind
  // of picture: a program made ready for one is ready for the other.
  function bare(map) {
    const f = props.get(map).__webglFramebuffer, t = props.get(map.texture).__webglTexture;
    if (COLOURED || !f || !t || !map.depthTexture) return;
    state.bindFramebuffer(gl.FRAMEBUFFER, f);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, null, 0);
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) { gl.deleteTexture(t); map.depthsAlone = true; }       // (three.js deletes it once more when the shadow goes, which does nothing)
    else gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    state.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  function ensure(map) {
    if (fbo && w === map.width && h === map.height) return;
    if (fbo) { gl.deleteFramebuffer(fbo); gl.deleteRenderbuffer(rb); }
    if (next.fbo) { gl.deleteFramebuffer(next.fbo); gl.deleteRenderbuffer(next.rb); next.fbo = null; }
    w = map.width; h = map.height;
    [fbo, rb] = depths();
    next.part = -1;
    if (parts > 1) {
      [next.fbo, next.rb] = depths();
      next.rt = new THREE.WebGLRenderTarget(w, h);
      renderer.setRenderTargetFramebuffer(next.rt, next.fbo);
    }
  }
  // The casters shared out among the frames: each its own bit in its layers (28 up; the cameras look at none of those),
  // so three's own pass, asked for that layer alone, draws that share. As many triangles near the box in each.
  const load = new Float64Array(8);
  function share() {
    skip.clear();
    for (let i = 0; i < roots.length; i++) skip.add(roots[i]);
    for (const o of movers.keys()) skip.add(o);
    casters.length = 0;
    collect(scene);
    if (snap.length < casters.length * 8) snap = new Float64Array(casters.length * 10);
    load.fill(0);
    const c = next.at, all = ~(((1 << parts) - 1) * SHARE);
    for (let i = 0; i < casters.length; i++) {
      const o = casters[i], g = o.geometry, b = o.boundingSphere || g.boundingSphere;
      put(o, i * 8);
      if (o.layers.mask === 0) continue;                                     // (held by the warmer: not in the picture yet)
      let k = 0;
      for (let j = 1; j < parts; j++) if (load[j] < load[k]) k = j;
      let far = false;
      if (b) { mid.copy(b.center).applyMatrix4(o.matrixWorld); far = Math.hypot(mid.x - c.x, mid.z - c.z) > b.radius + 180; }
      if (!far) load[k] += 300 + ((g.index ? Math.min(g.index.count, g.drawRange.count) : g.attributes.position?.count || 0) / 3) * (o.isInstancedMesh ? Math.max(1, o.count) : 1);
      o.layers.mask = (o.layers.mask & all) | (SHARE << k);
    }
  }
  // the sun and its target stood where a box is, for three's own working out of the shadow's matrix
  function stand(p) {
    const s = sun.matrixWorld.elements, t = sun.target.matrixWorld.elements;
    t[12] = p.x; t[13] = p.y; t[14] = p.z; s[12] = p.x + way.x; s[13] = p.y + way.y; s[14] = p.z + way.z;
  }
  // one share of the next still part, with what moves out of it (the shadow on the screen stands meanwhile)
  function drawShare(lights, sc, camera) {
    if (next.part === 0) { next.at.copy(sun.target.position); soft = false; share(); }
    const hid = [], map = sun.shadow.map, cam = sun.shadow.camera, clear = renderer.clear, bits = cam.layers.mask;
    for (let i = 0; i < roots.length; i++) if (roots[i].visible) { hid.push(roots[i]); roots[i].visible = false; }
    for (const o of movers.keys()) if (o.visible) { hid.push(o); o.visible = false; }
    stand(next.at);
    cam.layers.mask = SHARE << next.part;
    sun.shadow.map = next.rt;
    if (next.part > 0) renderer.clear = noClear;
    sm.needsUpdate = true;
    try { orig.call(sm, lights, sc, camera); } finally { renderer.clear = clear; cam.layers.mask = bits; sun.shadow.map = map; for (let i = 0; i < hid.length; i++) hid[i].visible = true; }
    did = true; partDraws++;
    if (++next.part < parts) return;
    next.part = -1;
    let x = fbo; fbo = next.fbo; next.fbo = x;
    x = rb; rb = next.rb; next.rb = x;
    renderer.setRenderTargetFramebuffer(next.rt, next.fbo);
    at.copy(next.at); since = 0; statics++;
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
    if (!armed || sc !== scene || dead) { if (sc === scene && lights.length && sm.enabled && (sm.autoUpdate || sm.needsUpdate)) shown(sun.target.position); return orig.call(sm, lights, sc, camera); }
    armed = false;
    if (lights.length !== 1 || lights[0] !== sun) { sm.needsUpdate = true; shown(sun.target.position); return orig.call(sm, lights, sc, camera); }
    const rt = renderer.getRenderTarget(), face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel();
    gather();
    look();
    let map = sun.shadow.map, mp = map && props.get(map).__webglFramebuffer;
    // (a share a frame, once there is a kept part to stand meanwhile: not at a jump, `stir`)
    if (parts > 1 && mp && map === lastMap && !whole && next.fbo && w === map.width && h === map.height) {
      if (dirty && next.part < 0) { next.part = 0; dirty = false; }
      if (next.part >= 0) drawShare(lights, sc, camera);
      stand(at);
      if (!roots.length && !movers.size) { sun.shadow.updateMatrices(sun, camera); }
      blit(fbo, mp);
    } else if (dirty || !mp || map !== lastMap) {
      // the still part: what moves out of it, drawn whole, kept
      const hid = [];
      for (let i = 0; i < roots.length; i++) if (roots[i].visible) { hid.push(roots[i]); roots[i].visible = false; }
      for (const o of movers.keys()) if (o.visible) { hid.push(o); o.visible = false; }
      sm.needsUpdate = true;
      try { orig.call(sm, lights, sc, camera); } finally { for (let i = 0; i < hid.length; i++) hid[i].visible = true; }
      map = sun.shadow.map; mp = map && props.get(map).__webglFramebuffer;
      if (!mp) return;
      if (map !== lastMap) bare(map);
      ensure(map);
      blit(mp, fbo);
      lastMap = map; dirty = whole = soft = false; since = 0; statics++; did = true; next.part = -1;
      // (asked of the card once: one that cannot copy its depths so has three's own pass again, every frame whole)
      if (!checked) { checked = true; if (gl.getError() !== gl.NO_ERROR) { dead = true; console.warn('shadow: this card cannot keep its shadow; drawn whole each frame'); sm.needsUpdate = true; return orig.call(sm, lights, sc, camera); } }
      at.copy(sun.target.position); way.copy(sun.position).sub(sun.target.position);
      record();
    } else blit(fbo, mp);
    shown(at);
    if (roots.length || movers.size) drawMoving(lights, camera);
    renderer.setRenderTarget(rt, face, mip);
  };

  return {
    // before the frame's own drawing: its shadow is the kept part with what moves drawn over it
    // busy: the frame sends a picture or a piece of a model to the card. One heavy thing a frame (an outside review,
    // 20 Dec 2026): the half-second redraw of the still part waits for a frame that sends nothing, a second at most;
    // a step of the box, the sun turning and things that moved or rested are drawn at once (the kept part would
    // stand in the wrong place). The look round and the water's mirror give way to a frame that drew it (`did`).
    // quiet: nothing is being built or let into the picture (`calm`: the still part again every two seconds, not twice a second)
    arm(dtNow, car, busy = false, quiet = false) {
      player = car; did = false;
      if (dead) { sm.autoUpdate = true; return; }
      if (!sm.enabled || !sun.castShadow) { dirty = whole = true; armed = false; return; }
      sm.autoUpdate = false;
      dt = dtNow; since += dtNow;
      const every = calm && quiet && !soft ? REFRESH_QUIET : REFRESH;
      if (next.part < 0 && since >= every && (!busy || since >= every * 2)) { dirty = true; why.refresh++; ahead(); }
      else if ((next.part < 0 ? at : next.at).distanceToSquared(sun.target.position) > 1e-4) { dirty = true; why.box++; }
      else { const dx = sun.position.x - sun.target.position.x - way.x, dy = sun.position.y - sun.target.position.y - way.y, dz = sun.position.z - sun.target.position.z - way.z; if (dx * dx + dy * dy + dz * dz > 1e-4) { dirty = whole = true; why.sun++; } }
      armed = true;
    },
    // the frame's drawing is done: every other drawing (stills, the menu's) as three does it
    done() { armed = false; sm.autoUpdate = true; },
    // the still part again at the next frame (a jump, a level's change)
    stir() { dirty = whole = true; },
    // the still part was drawn whole in this frame (after the frame's drawing)
    get did() { return did; },
    // a frame drawn without the cache (the effect weigh's shadow off): nothing drawn whole in it
    idle() { did = false; },
    get statics() { return statics; },
    get shares() { return partDraws; }, get parts() { return parts; }, get dead() { return dead; },
    get moves() { return moves; },
    get movers() { return movers.size; },
    get learnt() { return learnt; },
    get casters() { return casters.length; },
    why,
  };
}
