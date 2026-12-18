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
let api = null;

// watch a mesh (a ground tile, a piece of copies): its box is taken now, in the world, so it must be in place
export function occlude(o) {
  if (!ON || !o) return o;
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
  scene.add(boxes);
  const list = [];
  let seeing = false, asking = null, frame = 0, slack = 2, out = 0;
  const cx = { x: 0, y: 0, z: 0 };
  const before = function (r, s, cam) {
    const e = this.userData.occ;
    if (!seeing || cam !== camera || asking || e.pending) return;
    gl.beginQuery(ANY, e.q); asking = e;
    e.askF = frame; e.ax = cx.x; e.ay = cx.y; e.az = cx.z; e.aSlack = slack;
  };
  const after = function () { const e = this.userData.occ; if (asking !== e) return; gl.endQuery(ANY); e.pending = true; asking = null; };
  const shown = (o) => { for (let q = o; q; q = q.parent) { if (!q.visible) return false; if (q === scene) return true; } return false; };
  function watch(o) {
    if (o.userData.occ) return;
    o.updateMatrixWorld();
    const bb = new THREE.Box3();
    if (o.isInstancedMesh) { o.computeBoundingBox(); bb.copy(o.boundingBox); }
    else { const g = o.geometry; if (!g?.attributes?.position?.array) return; if (!g.boundingBox) g.computeBoundingBox(); bb.copy(g.boundingBox); }
    if (bb.isEmpty()) return;
    bb.applyMatrix4(o.matrixWorld);
    const box = new THREE.Mesh(geo, mat);
    box.matrixAutoUpdate = false; box.renderOrder = 1e6; box.visible = false; box.name = 'occlusion box';
    box.onBeforeRender = before; box.onAfterRender = after;
    const e = { o, box, bb, q: gl.createQuery(), pending: false, zeros: 0, resF: -99, askF: -99, ax: 0, ay: 0, az: 0, aSlack: 0, rx: 0, ry: 0, rz: 0, rSlack: 0, out: false, gone: 0 };
    box.userData.occ = e;
    o.userData.occ = e;
    boxes.add(box);
    haze.inAside(box, false);
    list.push(e);
  }
  const c = new THREE.Vector3(), sz = new THREE.Vector3();
  function drop(i) {
    const e = list[i];
    if (asking === e) { gl.endQuery(ANY); asking = null; }
    gl.deleteQuery(e.q); boxes.remove(e.box); e.o.userData.occ = undefined;
    list[i] = list[list.length - 1]; list.pop();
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
      for (let i = list.length - 1; i >= 0; i--) {
        const e = list[i];
        if (!e.o.parent) { if (++e.gone > 120) drop(i); else { e.box.visible = false; e.out = false; } continue; }
        e.gone = 0;
        if (e.pending && gl.getQueryParameter(e.q, gl.QUERY_RESULT_AVAILABLE)) {
          e.pending = false;
          if (gl.getQueryParameter(e.q, gl.QUERY_RESULT)) e.zeros = 0; else e.zeros++;
          e.resF = e.askF; e.rx = e.ax; e.ry = e.ay; e.rz = e.az; e.rSlack = e.aSlack;
        }
        const bb = e.bb, d = Math.hypot(Math.max(bb.min.x - cx.x, 0, cx.x - bb.max.x), Math.max(bb.min.y - cx.y, 0, cx.y - bb.max.y), Math.max(bb.min.z - cx.z, 0, cx.z - bb.max.z));
        // (a piece drawn only near, past its distance: no box either)
        const vis = shown(e.o) && !(e.o.userData.within > 0 && d > e.o.userData.within);
        e.box.visible = vis;
        e.out = vis && d > 8 && e.zeros >= 3 && frame - e.resF <= 4 && Math.hypot(cx.x - e.rx, cx.y - e.ry, cx.z - e.rz) < e.rSlack;
        if (e.out) out++;
        if (vis) {
          bb.getCenter(c); bb.getSize(sz);
          const m = e.box.matrix.elements;
          m[0] = sz.x + 2 * slack; m[5] = sz.y + 2 * slack; m[10] = sz.z + 2 * slack;
          m[12] = c.x; m[13] = c.y; m[14] = c.z;
          e.box.matrixWorld.copy(e.box.matrix);
        }
      }
    },
    // around the frame's own drawing (not a look or a mirror)
    set seeing(v) { seeing = !!v; if (!seeing && asking) { gl.endQuery(ANY); asking.pending = true; asking = null; } },
    get watched() { return list.length; },
    get pieces() { return list; },
    get out() { return out; },
  };
  for (const o of waiting) watch(o);
  waiting.length = 0;
  return api;
}
