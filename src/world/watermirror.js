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
  };
  const EVERY = 1 / 6, EVERY_HELD = 1 / 2;
  const size = new THREE.Vector2(), pos = new THREE.Vector3(), look = new THREE.Vector3(), tgt = new THREE.Vector3();
  const up = new THREE.Vector3(), clip = new THREE.Vector4(), q = new THREE.Vector4(), plane = new THREE.Plane(), N = new THREE.Vector3(0, 1, 0);
  const frustum = new THREE.Frustum(), pv = new THREE.Matrix4(), sph = new THREE.Sphere(), clearWas = new THREE.Color();
  const bias = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  let on = false, held = false, waited = 0, drawn = 0, since = 1e9, gap = EVERY;

  // the level of the nearest water in the frame within 600 m, or NaN
  function levelInView(camera, meshes) {
    pv.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    frustum.setFromProjectionMatrix(pv);
    let best = Infinity, level = NaN;
    for (const m of meshes) {
      const g = m.geometry;
      if (!g.boundingSphere) g.computeBoundingSphere();
      sph.copy(g.boundingSphere).applyMatrix4(m.matrixWorld);
      const d = Math.max(0, sph.center.distanceTo(camera.position) - sph.radius);
      if (d > 600 || d >= best || !frustum.intersectsSphere(sph)) continue;
      const y = m.userData.level;
      if (!Number.isFinite(y) || camera.position.y < y + 0.2) continue;
      best = d; level = y;
    }
    return level;
  }

  return {
    U,
    get on() { return on; }, set on(v) { on = !!v; if (!on) { U.on.value.x = 0; U.fade.value.set(1, 0, 0, 0); } },
    // the hold's step: two pictures a second
    get held() { return held; }, set held(v) { held = !!v; },
    get drawn() { return drawn; },
    // After the frame is drawn. scene, camera: the frame's; meshes: the water's pieces (userData.level); hide(fn):
    // fn run with the sky's dome and the water out of the scene; aside(camera, thin, draw): haze.aside; busy: the frame
    // sent something to the card; quiet: the car's look round drew nothing in this frame; dt: the frame's time (s).
    frame(scene, camera, meshes, hide, aside, busy, quiet = true, dt = 1 / 60) {
      if (!on) return;
      since += dt;
      U.fade.value.x = Math.min(1, since / gap);
      const y = levelInView(camera, meshes);
      if (!Number.isFinite(y)) { U.on.value.x = 0; U.fade.value.set(1, 0, 0, 0); since = 1e9; return; }
      const shown = U.on.value.x > 0 && Math.abs(U.on.value.z - y) < 0.05;
      if (shown && since < (held ? EVERY_HELD : EVERY)) return;
      // (a frame that sent something gives way, and one where the look round drew, three frames at most)
      if (shown && (busy || !quiet) && waited < 3) { waited++; return; }
      waited = 0;
      const target = targets[next];
      // two fifths of the frame's size
      renderer.getDrawingBufferSize(size);
      const w = Math.max(2, Math.round(size.x * 0.4)), h = Math.max(2, Math.round(size.y * 0.4));
      if (target.width !== w || target.height !== h) target.setSize(w, h);
      // the picture shown so far becomes the one faded from
      U.mat2.value.copy(U.mat.value); U.tex2.value = targets[cur].texture;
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
      drawn++;
    },
    dispose() { for (const t of targets) t.dispose(); },
  };
}
