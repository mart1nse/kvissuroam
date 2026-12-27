// The water as a true mirror (Martin, 15 Dec 2026, of the clear water at a Tartu bridge: "any structures in the water
// (like the bridge and the parts it is sitting on) should also be mirrored"; then "lets do it and add all the tweaks
// directly under rich=1"). The car's look round (src/reflect.js) is a picture taken from the car: a bridge over the
// river, a pier standing in it, are seen from there, not from under the water, so they never come out where they
// stand in it. Here the scene is drawn once more as seen from under the water's plane, the camera mirrored in it.
//
// What keeps it light and free of hitches:
//  - Computers only, on the graphics levels where the car's mirror runs, and given up first by the hold (src/hold.js)
//    when the card is late. A phone keeps the look round and the sky.
//  - Drawn only while water is in the frame and within 600 m, from the plane of the nearest such water (the river,
//    the sea, a pond: each has its own level; water at another level reads the look round as before).
//  - Six pictures a second, not one a frame (Martin, 16 Dec 2026: "optimize the true mirror as much as possible ... can
//    be with as low rate as possible with fades between"), two a second while the hold gives it up, drawn in a frame
//    where the car's look round draws nothing if one comes within three frames: the water reads the picture before and
//    the new one, each through the matrix it was drawn by, and fades from one to the other over the time between them.
//    Three pictures taken in turn, so the one written was last read a while ago (never write into a picture the frame
//    reads: CLAUDE.md, the mirror's sixth frame).
//  - Two fifths of the frame's width and height (a sixth of its pixels), cleared to nothing: where nothing is drawn (the sky)
//    the environment shows through, as in the look round. The picture is marked as the frame's own (look.js:
//    isXRRenderTarget), so three.js draws into it with the programs made for the screen, and it is thinned as a look is
//    (`haze.aside`: only what the frame itself has drawn, every tree its flat picture, nothing small): no first
//    drawing of anything here. Our own car stays in it; the sky's dome and the water itself are out.
//  - After the frame, as the look round is; the water reads it in the next frame through the very matrix it was drawn
//    by, so what stands still stands where it is, however the camera has moved since. A frame that sent a picture or
//    a piece of a model to the card gives way (two frames at most).
//  - About 8 MB on the card at 1920 x 1080 for the three (each picture and its depths), 14 at 2560 x 1440.
import * as THREE from 'three';
import { createTurn } from '../buildroom.js';
import { noDepths } from '../nodepths.js';

// renderer; lookAside(camera, draw): the scene thinned for a look (main.js); returns null on a phone
export function createWaterMirror(renderer, { thin } = {}) {
  const targets = [0, 1, 2].map((i) => {
    const t = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: true, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    t.isXRRenderTarget = true;
    t.texture.colorSpace = renderer.outputColorSpace;
    t.texture.internalFormat = 'RGBA8';
    t.texture.name = 'water mirror ' + i;
    return t;
  });
  let cur = 0, next = 1;
  const cam = new THREE.PerspectiveCamera();
  cam.matrixAutoUpdate = true;
  const U = {
    tex: { value: targets[0].texture },
    mat: { value: new THREE.Matrix4() },
    // x: on, y: how far the ripples bend it, z: the plane's height, w: light for one of the screen's curve undone
    on: { value: new THREE.Vector4(0, 0.6, 0, 0.6 / renderer.toneMappingExposure) },
    // the picture before, faded from: its picture, its matrix, and x: how far the fade has gone (1 the new alone),
    // y: it is there (0: the new one fades in over the cube instead), z: its plane
    tex2: { value: targets[2].texture },
    mat2: { value: new THREE.Matrix4() },
    fade: { value: new THREE.Vector4(1, 0, 0, 0) },
    // the part of each picture that was drawn (u0, v0, u1, v1): past it the water reads the look round
    rect: { value: new THREE.Vector4(0, 0, 1, 1) },
    rect2: { value: new THREE.Vector4(0, 0, 1, 1) },
  };
  const EVERY = 1 / 6, EVERY_HELD = 1 / 2;
  const size = new THREE.Vector2(), pos = new THREE.Vector3(), look = new THREE.Vector3(), tgt = new THREE.Vector3();
  const up = new THREE.Vector3(), clip = new THREE.Vector4(), q = new THREE.Vector4(), plane = new THREE.Plane(), N = new THREE.Vector3(0, 1, 0);
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(), sph = new THREE.Sphere(), clearWas = new THREE.Color();
  const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  let on = false, held = false, waited = 0, drawn = 0, drew = false, since = 1e9, gap = EVERY, reach = 600, skipped = 0;
  const turn = createTurn(8);

  // Which water the frame itself showed (16 Dec 2026, the night's optimizations; Martin: "make sure they are not loaded
  // or bringing excessive weight if they are behind something. same for water under bridges ... where water itself is
  // not that much even visible"). Each piece of water asks the graphics card, while the frame draws it, whether any of
  // its pixels came through the depth test (an occlusion query, WebGL2's own, answered a frame or two later), so water
  // behind houses, under a bridge's deck or past a hill counts as not seen, and the mirror is not drawn for it. The
  // frame still draws the water with the look round, and the mirror comes back as the water does (faded in).
  const gl = renderer.getContext();
  const ANY = gl.ANY_SAMPLES_PASSED_CONSERVATIVE;
  let seeing = false, asking = null;
  const SEEN_FOR = 400;            // (ms a piece counts as seen after its last answer that it was)
  const before = function () { const o = this.userData.oq; if (!seeing || asking || !o || o.pending) return; gl.beginQuery(ANY, o.q); asking = o; };
  // (those with an answer on its way, and those seen of late: a city's water is several hundred pieces, and only these few
  // are gone through a frame, 22 Dec 2026)
  const waiting = [], lately = [];
  const wait = (o) => { gl.endQuery(ANY); o.pending = true; asking = null; waiting.push(o); };
  const after = function () { const o = this.userData.oq; if (!o || asking !== o) return; wait(o); };
  function ask() {
    const now = performance.now();
    for (let i = waiting.length - 1; i >= 0; i--) {
      const o = waiting[i];
      if (!gl.getQueryParameter(o.q, gl.QUERY_RESULT_AVAILABLE)) continue;
      o.pending = false; waiting[i] = waiting[waiting.length - 1]; waiting.pop();
      if (gl.getQueryParameter(o.q, gl.QUERY_RESULT)) { o.seen = now; if (!o.late) { o.late = true; lately.push(o); } }
    }
    for (let i = lately.length - 1; i >= 0; i--) if (now - lately[i].seen > SEEN_FOR) { lately[i].late = false; lately[i] = lately[lately.length - 1]; lately.pop(); }
  }

  // the level of the nearest water the frame showed within reach, or NaN; and the part of the mirrored camera's
  // picture where those pieces of it can stand (box: NDC x0, y0, x1, y1; none: the whole picture)
  const box = new THREE.Vector4(), corner = new THREE.Vector4(), QUAD = new Float32Array(16), CUT = new Float32Array(16), NEAR_W = 0.05;
  let boxed = false;
  function levelInView(camera) {
    if (!lately.length) return NaN;
    pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    frustum.setFromProjectionMatrix(pv);
    let best = Infinity, level = NaN;
    for (let i = 0; i < lately.length; i++) {
      const m = lately[i].m, g = m.geometry;
      if (!g.boundingSphere) g.computeBoundingSphere();
      sph.copy(g.boundingSphere).applyMatrix4(m.matrixWorld);
      const d = Math.max(0, sph.center.distanceTo(camera.position) - sph.radius);
      if (d > reach || d >= best || !frustum.intersectsSphere(sph)) continue;
      const y = m.userData.level;
      if (!Number.isFinite(y) || camera.position.y < y + 0.2) continue;
      best = d; level = y;
    }
    return level;
  }
  // (the box round the seen pieces at the plane y, through the mirrored camera's view and projection; false: the whole picture)
  function boxOf(camera, y, vp) {
    let x0 = 1, y0 = 1, x1 = -1, y1 = -1, any = false;
    for (let i = 0; i < lately.length; i++) {
      const m = lately[i].m;
      if (m.userData.level !== y) continue;
      sph.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
      if (!frustum.intersectsSphere(sph)) continue;
      any = true;
      // (the piece's square at the plane, in the camera's clip space, cut at a plane just before the camera: a square
      // that reaches behind the camera, as the river beside the road does, still gives the part of the picture it
      // stands in, not the whole of it)
      let n = 0;
      // (the piece's own box of x and z, not its round bounds: a stretch of river in a square is a narrow strip of it)
      const g = m.geometry;
      if (!g.boundingBox) g.computeBoundingBox();
      const bb = g.boundingBox;
      for (let k = 0; k < 4; k++) {
        const hx = k === 1 || k === 2, hz = k >= 2;
        corner.set(hx ? bb.max.x : bb.min.x, y, hz ? bb.max.z : bb.min.z, 1).applyMatrix4(m.matrixWorld).applyMatrix4(vp);
        QUAD[k * 4] = corner.x; QUAD[k * 4 + 1] = corner.y; QUAD[k * 4 + 2] = corner.z; QUAD[k * 4 + 3] = corner.w;
      }
      for (let k = 0; k < 4; k++) {
        const a = k * 4, b = ((k + 1) % 4) * 4, wa = QUAD[a + 3] - NEAR_W, wb = QUAD[b + 3] - NEAR_W;
        if (wa >= 0) { CUT[n * 2] = QUAD[a] / QUAD[a + 3]; CUT[n * 2 + 1] = QUAD[a + 1] / QUAD[a + 3]; n++; }
        if ((wa >= 0) !== (wb >= 0)) {
          const t = wa / (wa - wb), w = NEAR_W;
          CUT[n * 2] = (QUAD[a] + (QUAD[b] - QUAD[a]) * t) / w; CUT[n * 2 + 1] = (QUAD[a + 1] + (QUAD[b + 1] - QUAD[a + 1]) * t) / w; n++;
        }
      }
      for (let k = 0; k < n; k++) { const cx = CUT[k * 2], cy = CUT[k * 2 + 1]; x0 = Math.min(x0, cx); x1 = Math.max(x1, cx); y0 = Math.min(y0, cy); y1 = Math.max(y1, cy); }
    }
    if (!any) return false;
    // (a margin for the ripples' bend and the read's soft edge)
    box.set(Math.max(-1, x0 - 0.08), Math.max(-1, y0 - 0.08), Math.min(1, x1 + 0.08), Math.min(1, y1 + 0.08));
    return box.z > box.x && box.w > box.y && (box.z - box.x) * (box.w - box.y) < 3.4;
  }

  return {
    U,
    get on() { return on; }, set on(v) { on = !!v; if (!on) { U.on.value.x = 0; U.fade.value.set(1, 0, 0, 0); } },
    // the hold's step: two pictures a second
    get held() { return held; }, set held(v) { held = !!v; },
    get drawn() { return drawn; }, get turn() { return turn; },
    // frames the water was in reach but the frame showed none of it (behind something), for the tests
    get skipped() { return skipped; },
    // metres to the farthest water the mirror is drawn for (the haze's end, 600 at most)
    set reach(v) { reach = Math.min(600, v); },
    // the water's pieces, each given its question to the card (once, when the city's water is made)
    watch(meshes) {
      for (const m of meshes) {
        if (m.userData.oq) continue;
        m.userData.oq = { m, q: gl.createQuery(), pending: false, seen: -1e9, late: false };
        m.onBeforeRender = before; m.onAfterRender = after;
      }
    },
    // around the frame's own drawing: the water's questions are asked there only (not in a look or the mirror itself)
    // the mirror was drawn in this frame (src/cardframes.js names such frames)
    get drew() { return drew; },
    set seeing(v) { seeing = !!v; if (!seeing && asking) wait(asking); },
    // After the frame is drawn. scene, camera: the frame's (the water's pieces are those given to `watch`); hide(fn):
    // fn run with the sky's dome and the water out of the scene; aside(camera, thin, draw): haze.aside; busy: the frame
    // sent something to the card; quiet: the car's look round drew nothing in this frame; dt: the frame's time (s); left: the ms this
    // frame still has before the next picture is asked for (createTurn in src/buildroom.js: a second drawing waits for a frame with room for it).
    frame(scene, camera, hide, aside, busy, quiet = true, dt = 1 / 60, left = Infinity) {
      drew = false;
      ask();
      if (!on) return;
      since += dt;
      U.fade.value.x = Math.min(1, since / gap);
      const y = levelInView(camera);
      if (!Number.isFinite(y)) {
        if (U.on.value.x > 0 || since < 1e8) skipped++;
        U.on.value.x = 0; U.fade.value.set(1, 0, 0, 0); since = 1e9; return;
      }
      const shown = U.on.value.x > 0 && Math.abs(U.on.value.z - y) < 0.05;
      if (shown && since < (held ? EVERY_HELD : EVERY)) return;
      // (a frame that sent something gives way, and one where the look round drew, three frames at most)
      if (shown && (busy || !quiet) && waited < 3) { waited++; return; }
      if (shown && turn.waits(left)) return;
      waited = 0;
      const t0 = performance.now();
      const target = targets[next];
      // two fifths of the frame's size
      renderer.getDrawingBufferSize(size);
      const w = Math.max(2, Math.round(size.x * 0.4)), h = Math.max(2, Math.round(size.y * 0.4));
      if (target.width !== w || target.height !== h) target.setSize(w, h);
      // the picture shown so far becomes the one faded from
      U.mat2.value.copy(U.mat.value); U.tex2.value = targets[cur].texture; U.rect2.value.copy(U.rect.value);
      U.fade.value.set(0, shown ? 1 : 0, U.on.value.z, 0);
      gap = Math.max(1 / 30, Math.min(0.6, since)); since = 0;
      // the camera mirrored in the plane y (three.js's Reflector, for a level plane)
      camera.updateMatrixWorld();
      pos.setFromMatrixPosition(camera.matrixWorld);
      look.set(0, 0, -1).transformDirection(camera.matrixWorld).add(pos);
      cam.position.set(pos.x, 2 * y - pos.y, pos.z);
      tgt.set(look.x, 2 * y - look.y, look.z);
      up.set(0, 1, 0).transformDirection(camera.matrixWorld); up.y = -up.y;
      cam.up.copy(up);
      cam.lookAt(tgt);
      cam.near = camera.near; cam.far = camera.far;
      cam.updateMatrixWorld();
      cam.projectionMatrix.copy(camera.projectionMatrix);
      cam.projectionMatrix.elements[8] *= -1; cam.projectionMatrix.elements[12] *= -1;
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      // where the water reads it: the matrix it is drawn by, before the clip plane goes in
      U.mat.value.copy(bias).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse);
      // Only the part of the picture where the seen water stands is drawn (16 Dec 2026): a river seen in a gap between
      // houses is a strip of the frame, and the mirror drew the whole of it. The camera's projection is cut to that box
      // (so three.js also leaves out what stands outside it), drawn into that part of the picture at the same
      // sharpness; the water reads it through the whole picture's matrix as before, and past the box the look round.
      pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
      boxed = boxOf(camera, y, pv);
      let px0 = 0, py0 = 0, px1 = w, py1 = h;
      if (boxed) {
        px0 = Math.max(0, Math.floor((box.x + 1) / 2 * w)); px1 = Math.min(w, Math.ceil((box.z + 1) / 2 * w));
        py0 = Math.max(0, Math.floor((box.y + 1) / 2 * h)); py1 = Math.min(h, Math.ceil((box.w + 1) / 2 * h));
        if (px1 - px0 < 2 || py1 - py0 < 2) { px0 = 0; py0 = 0; px1 = w; py1 = h; boxed = false; }
      }
      if (boxed) {
        const a = px0 / w * 2 - 1, b = px1 / w * 2 - 1, c = py0 / h * 2 - 1, d = py1 / h * 2 - 1;
        const sx = 2 / (b - a), tx = -(a + b) / (b - a), sy = 2 / (d - c), ty = -(c + d) / (d - c);
        const m = cam.projectionMatrix.elements;
        for (const k of [0, 4, 8, 12]) m[k] = sx * m[k] + tx * m[k + 3];
        for (const k of [1, 5, 9, 13]) m[k] = sy * m[k] + ty * m[k + 2];
      }
      target.viewport.set(px0, py0, px1 - px0, py1 - py0); target.scissor.copy(target.viewport); target.scissorTest = boxed;
      U.rect.value.set(px0 / w, py0 / h, px1 / w, py1 / h);
      // the near plane laid along the water, so nothing under it is drawn (an oblique projection)
      plane.setFromNormalAndCoplanarPoint(N, tgt.set(0, y, 0)).applyMatrix4(cam.matrixWorldInverse);
      clip.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant);
      const e = cam.projectionMatrix.elements;
      q.set((Math.sign(clip.x) + e[8]) / e[0], (Math.sign(clip.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
      clip.multiplyScalar(2 / clip.dot(q));
      e[2] = clip.x; e[6] = clip.y; e[10] = clip.z + 1; e[14] = clip.w;
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      // draw
      const was = renderer.getRenderTarget(), info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate, clear = renderer.autoClear;
      const alphaWas = renderer.getClearAlpha(), walk = scene.matrixWorldAutoUpdate;
      renderer.getClearColor(clearWas);
      info.autoReset = false; renderer.shadowMap.autoUpdate = false; renderer.autoClear = true; scene.matrixWorldAutoUpdate = false;
      renderer.setClearColor(0x000000, 0);
      try {
        renderer.setRenderTarget(target);
        hide(() => aside(cam, thin, () => renderer.render(scene, cam)));
        noDepths(renderer);
      } finally {
        info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.autoClear = clear; scene.matrixWorldAutoUpdate = walk;
        renderer.setClearColor(clearWas, alphaWas);
        renderer.setRenderTarget(was);
      }
      U.on.value.set(1, U.on.value.y, y, 0.6 / renderer.toneMappingExposure);
      U.tex.value = target.texture;
      // (three in turn: the next written is the one faded from until now, read last in this frame, written a sixth of
      // a second on at the soonest)
      const old = cur; cur = next; next = 3 - cur - old;
      turn.took(performance.now() - t0);
      drawn++; drew = true;
    },
    // Behind the loading bar (main.js drawRound; Martin, 17 Dec 2026: "to load before the car spawns is always ok behind
    // the loading screen"): the three pictures given their size and the scene round the spot drawn into one of them by
    // each camera of `cams`, as the mirror draws it, so a graphics card that readies its drawing for each kind of
    // picture drawn into (Metal under Chrome on a Mac) has done so before the first water comes into view. Nothing the
    // water reads changes.
    warm(scene, cams, hide, aside) {
      renderer.getDrawingBufferSize(size);
      const w = Math.max(2, Math.round(size.x * 0.4)), h = Math.max(2, Math.round(size.y * 0.4));
      for (const t of targets) if (t.width !== w || t.height !== h) t.setSize(w, h);
      const target = targets[next];
      const was = renderer.getRenderTarget(), info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate, clear = renderer.autoClear;
      const alphaWas = renderer.getClearAlpha();
      renderer.getClearColor(clearWas);
      info.autoReset = false; renderer.shadowMap.autoUpdate = false; renderer.autoClear = true;
      renderer.setClearColor(0x000000, 0);
      try {
        for (const t of targets) { renderer.setRenderTarget(t); renderer.clear(); }
        target.viewport.set(0, 0, w, h); target.scissor.copy(target.viewport); target.scissorTest = false;
        renderer.setRenderTarget(target);
        for (const c of cams) hide(() => aside(c, thin, () => renderer.render(scene, c)));
      } finally {
        info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.autoClear = clear;
        renderer.setClearColor(clearWas, alphaWas);
        renderer.setRenderTarget(was);
      }
    },
    dispose() { for (const t of targets) t.dispose(); },
  };
}
