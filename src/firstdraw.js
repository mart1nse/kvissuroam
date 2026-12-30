// A thing's first drawing, made ahead by a stand-in that covers no pixel.
//
// A shader program that is linked is not yet all a graphics card needs. Three kinds of machine finish it in the first
// drawing that uses it, and the page cannot see that: the frame comes late with nothing new in it.
//  - A Mac, an iPhone (Metal): the driver turns a program into the card's own code once for each set of what it is drawn with: the
//    lists of the shape (floats, bytes, how far apart), the picture's kind, the blending. All of the heavy building is there.
//  - Windows (Direct3D): a list of whole numbers read as plain ones needs another corner program, built there and then.
//  - Many Android phones: the same as a Mac, by the blending and the lists.
// The players' own account said so (/stats, 26 Dec 2026): seven to nine in ten of all short hitches, on computers and phones
// alike, were "graphics card or browser" with nothing new, most in the first two minutes of driving. A flown lap (tools/drawn-lap.cjs,
// tools/gl-states.cjs) counted them: some 30 such first times in 750 m of Tartu or Helsinki, up to 4 in one frame.
//
// So whatever is about to come into the picture is looked at: its program, its lists and its blending together are a kind.
// A kind met for the first time is drawn once by a stand-in: one corner taken three times, of lists of the same sorts, in the
// frame's own drawing (and in the shadow pass where the thing casts one). Behind the loading bars all kinds that stand in the scene
// go so, hidden and far ones too, with the probes of the kinds that come later (src/warmkinds.js); on the road one at a time, the next when the
// card is through with the last, before the thing itself is let in (src/warm.js). `?firstdraw=0` without.
import * as THREE from 'three';
import { MOVING } from './shadowcache.js';
import { EVEN_DEPTH } from './evendepth.js';
import { levelsGone } from './world/cardonly.js';

const ON = !/[?&]firstdraw=0/.test(typeof location !== 'undefined' ? location.search : '');
const none = () => {};
// A see-through thing goes to the card in two ways: the frame keeps its own alpha under it (src/look.js), the pictures of the car's look round and the
// water's mirror do not, and to a Mac's driver those are two kinds. So where such pictures are drawn a second stand-in goes as they
// draw it, and says so here while it is drawn (29 Dec 2026: on Toomemägi all four first drawings left out on the lap were these).
export const ALPHA = { own: false };
const asIs = () => { ALPHA.own = true; }, asWas = () => { ALPHA.own = false; };
const inLooks = (o) => { if (o.userData.within > 0 && o.frustumCulled) return false; for (let q = o; q; q = q.parent) if (q.userData.noLook) return false; return true; };

// (a list whose numbers the page has let go once they were on the card, src/world/cardonly.js: it says what they were, `madeOf`)
const makerOf = (d) => (d.array ? d.array.constructor : d.madeOf);
// (where in one step of its list; a stretch of a shelf, src/world/shelf.js, is an ordinary list that begins further on: no kind of its own)
const inside = (a) => (a.data.shelf ? a.offset % a.data.stride : a.offset);
// the sort of one list, as the card is told of it
function sortOf(a) {
  const d = a.isInterleavedBufferAttribute ? a.data : null, each = d ? (d.isInstancedInterleavedBuffer ? d.meshPerAttribute : 0) : (a.isInstancedBufferAttribute ? a.meshPerAttribute : 0);
  return `${makerOf(d || a)?.name || '?'}${a.isFloat16BufferAttribute ? 'h' : ''}${a.itemSize}${a.normalized ? 'n' : ''}${a.gpuType === THREE.IntType ? 'w' : ''}${d && !(d.shelf && d.stride === a.itemSize) ? `s${d.stride}o${inside(a)}` : ''}${each ? `i${each}` : ''}`;
}
const whole = (g) => { for (const k in g.attributes) { const a = g.attributes[k]; if (!makerOf(a.isInterleavedBufferAttribute ? a.data : a)) return false; } return true; };

// send(texture): puts a picture on the card (main.js sendTex)
export function createFirstDraws(renderer, scene, send = null) {
  const known = new Set(), shapes = new Map(), group = new THREE.Group();
  let waiting = [], unbuilt = [], drawn = 0, fence = null, fenceT = 0;
  group.name = 'first drawings'; group.matrixAutoUpdate = false;
  group.updateMatrixWorld = none;                      // (the stand-ins have the places of the things they stand for)
  if (ON) scene.add(group);

  // one corner of the same sorts of lists
  const listLike = (d, n) => new (makerOf(d))(n);
  function shapeOf(g, key) {
    let s = shapes.get(key);
    if (s) return s;
    s = new THREE.BufferGeometry();
    const datas = new Map();
    for (const k in g.attributes) {
      const a = g.attributes[k], d = a.isInterleavedBufferAttribute ? a.data : null;
      if (d) {
        let q = datas.get(d);
        if (!q) { const list = listLike(d, d.stride); q = d.isInstancedInterleavedBuffer ? new THREE.InstancedInterleavedBuffer(list, d.stride, d.meshPerAttribute) : new THREE.InterleavedBuffer(list, d.stride); datas.set(d, q); }
        const one = new THREE.InterleavedBufferAttribute(q, a.itemSize, inside(a), a.normalized);
        if (a.gpuType !== undefined) one.gpuType = a.gpuType;
        if (a.isFloat16BufferAttribute) one.isFloat16BufferAttribute = q.isFloat16BufferAttribute = true;
        s.setAttribute(k, one);
        continue;
      }
      const list = listLike(a, a.itemSize), one = a.isInstancedBufferAttribute ? new THREE.InstancedBufferAttribute(list, a.itemSize, a.normalized, a.meshPerAttribute) : new THREE.BufferAttribute(list, a.itemSize, a.normalized);
      if (a.gpuType !== undefined) one.gpuType = a.gpuType;
      if (a.isFloat16BufferAttribute) one.isFloat16BufferAttribute = true;      // (half floats: three.js tells them from whole numbers by that alone)
      s.setAttribute(k, one);
    }
    s.setIndex([0, 0, 0]);
    s.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1); s.boundingBox = new THREE.Box3();
    shapes.set(key, s);
    return s;
  }
  const allOf = (g) => { let key = ''; for (const k in g.attributes) key += `${k}:${sortOf(g.attributes[k])};`; return key; };

  // the lists of `g` that a program reads, in one line
  const reads = new WeakMap();                         // (program -> the names of its lists)
  function listsOf(g, program, o) {
    let names = reads.get(program);
    if (!names) { names = Object.keys(program.getAttributes()).filter((n) => !n.startsWith('gl_') && !n.startsWith('instanceM') && n !== 'instanceColor'); reads.set(program, names); }
    let s = '';
    for (const n of names) { const a = g.attributes[n]; s += `${n}:${a ? sortOf(a) : '-'};`; }
    return s + (o.isInstancedMesh ? (o.instanceColor ? `I${sortOf(o.instanceColor)}` : 'I') : '') + (o.isSkinnedMesh ? 'S' : '');
  }

  // is this thing of a kind never drawn yet? Then a stand-in waits for its turn. Returns how many do
  function look(o, m) {
    const g = o.geometry, p = renderer.properties.get(m).currentProgram;
    if (!p) return 0;
    if (p.isReady && !p.isReady()) { unbuilt.push([o, m]); return 0; }
    const key = `${p.id}|${o.isMesh ? '' : o.isPoints ? 'P' : 'L'}|${listsOf(g, p, o)}|${m.transparent || m.blending !== THREE.NormalBlending ? `${m.blending},${m.blendSrc},${m.blendDst},${m.blendEquation},${m.premultipliedAlpha}` : ''}|${m.colorWrite}|${m.alphaToCoverage}`;
    // (its shadow: three.js draws it with a program of its own kind, by its corners and, with a picture, their places in it)
    let dark = '';
    if (o.castShadow === true && renderer.shadowMap.enabled) {
      const a = g.attributes;
      const even = EVEN_DEPTH && m.alphaToCoverage !== true && !(m.alphaTest > 0 && (m.map || m.alphaMap)) && !(m.displacementMap && m.displacementScale !== 0);     // (src/evendepth.js)
      dark = `S|${o.customDepthMaterial?.id || (even ? 'even' : `${m.map || m.alphaMap ? (a.uv ? sortOf(a.uv) : '-') : ''}${m.alphaTest > 0}|${m.side}|${a.normal ? '' : 'bare'}`)}|${sortOf(a.position)}|${o.isInstancedMesh ? (o.instanceColor ? 'IC' : 'I') : ''}${o.isSkinnedMesh ? 'S' : ''}`;
      if (o.customDepthMaterial) dark += allOf(g);
    }
    const lit = !known.has(key), cast = dark !== '' && !known.has(dark);
    const see2 = api.looks() && ((m.transparent && m.blending === THREE.NormalBlending) || m.blending === THREE.AdditiveBlending) && !known.has(`${key}|look`) && inLooks(o);
    if (see2) { known.add(`${key}|look`); waiting.push([o, m, false, `${key}|look`, '', true]); }
    if (!lit && !cast) return see2 ? 1 : 0;
    if (lit) known.add(key);
    if (cast) known.add(dark);
    waiting.push([o, m, cast, key, dark]);
    return 1;
  }
  function see(o) {
    if (!ON || !(o.isMesh || o.isLine || o.isPoints) || o.isBatchedMesh || o.morphTexture || !o.material || o.userData.under) return 0;
    const g = o.geometry;
    if (!g?.attributes?.position || !whole(g) || Object.keys(g.morphAttributes || {}).length) return 0;
    if (!Array.isArray(o.material)) return o.material.visible === false || o.material.wireframe === true ? 0 : look(o, o.material);
    let n = 0;
    for (const m of o.material) if (m && m.visible !== false && m.wireframe !== true) n += look(o, m);
    return n;
  }

  // a thing's stand-in: the thing itself but for its shape, how many copies, and what it would do of its own
  const PLACE = new THREE.InstancedBufferAttribute(new Float32Array(16), 16), tints = new Map(), LAYERS = new THREE.Layers();
  const own = (value) => ({ value, writable: true, configurable: true, enumerable: true });
  function tintLike(a) {
    const key = sortOf(a);
    let t = tints.get(key);
    if (!t) tints.set(key, t = new THREE.InstancedBufferAttribute(new (makerOf(a) || Float32Array)(a.itemSize), a.itemSize, a.normalized));
    return t;
  }
  // (a picture that is off the card again and whose numbers the page has let go: a packed one's levels, its map square went while it waited; or an
  // unpacked one closed, a hall's baked light as the car jumped away from it, 28 Dec 2026)
  const lost = (t) => !!t && (levelsGone(t) || t.image?.width === 0) && !renderer.properties.get(t).__webglTexture;
  function standIn([o, m, cast, , , own2]) {
    const g = o.geometry;
    if (!g?.attributes?.position || !whole(g) || lost(m.map) || lost(m.lightMap)) return null;        // (let go while it waited)
    const props = {
      geometry: own(shapeOf(g, allOf(g))), material: own(m), children: own([]), parent: own(group), layers: own(LAYERS), visible: own(true), frustumCulled: own(false), userData: own({ seen: true }),
      castShadow: own(cast), onBeforeRender: own(own2 ? asIs : none), onAfterRender: own(own2 ? asWas : none), onBeforeShadow: own(none), onAfterShadow: own(none),
      modelViewMatrix: own(new THREE.Matrix4()), normalMatrix: own(new THREE.Matrix3()), updateMatrixWorld: own(none),
    };
    if (o.isInstancedMesh) { props.count = own(1); props.instanceMatrix = own(PLACE); if (o.instanceColor) props.instanceColor = own(tintLike(o.instanceColor)); }
    return Object.create(o, props);
  }

  // a picture of this material that is not on the card yet, null when none is (one that would not go is not asked for again)
  const tried = new WeakSet();
  function toSend(m) {
    for (const k in m) {
      const t = m[k];
      if (!t || !t.isTexture || t.isRenderTargetTexture || t.isVideoTexture || tried.has(t) || levelsGone(t) || !(t.version > 0)) continue;
      if (!t.image || t.image.complete === false || !(t.image.width > 0) || renderer.properties.get(t).__version === t.version) continue;
      return t;
    }
    return null;
  }

  // (the card through with the last ones? The marker of src/warm.js: asking for its state does not wait. 2 s at most)
  const gl = renderer.getContext();
  function through() {
    if (!fence) return true;
    let ok = true;
    try { ok = gl.getSyncParameter(fence, gl.SYNC_STATUS) === gl.SIGNALED; } catch { /* gone with the context */ }
    if (!ok && performance.now() - fenceT < 2000) return false;
    try { gl.deleteSync(fence); } catch { /* the same */ }
    fence = null;
    return true;
  }

  const api = {
    on: ON,
    looks: () => false,                                // is the scene drawn into such pictures now? (main.js)
    see,
    // everything under `root`, hidden or not. Returns how many kinds wait
    seeAll(root) { if (ON && root) root.traverse((o) => { if (o !== group) see(o); }); return waiting.length; },
    get left() { return waiting.length + (fence ? 1 : 0); },
    // is one of these kinds still to be drawn?
    get waiting() { return waiting.length; },
    get drawn() { return drawn; },
    get unbuilt() { return unbuilt.length; },
    // before the frame's drawing: `n` stand-ins at most in the picture, none while the card is at the last ones; after it, `done`
    put(n = 1) {
      if (!ON || (!waiting.length && !unbuilt.length && !fence) || !through()) return 0;
      if (unbuilt.length) { const again = unbuilt; unbuilt = []; for (const [o, m] of again) if (o.geometry?.attributes?.position && whole(o.geometry)) look(o, m); }
      let k = 0, dark = false;
      while (waiting.length && k < n) {
        // (its pictures go to the card before it, on the road one a frame and nothing else in that frame: a scanned car's stand-in came ahead of
        // the warmer's pictures and sent a megapixel inside the drawing, 28 Dec 2026)
        const t = send && toSend(waiting[0][1]);
        if (t) { tried.add(t); send(t); if (n > 1) continue; break; }
        const w = waiting.shift(), s = standIn(w);
        if (!s) { known.delete(w[3]); known.delete(w[4]); continue; }      // (the next of its kind gets one)
        group.children.push(s); k++; dark ||= s.castShadow;
      }
      if (dark) MOVING.add(group);                      // (into the shadow with what moves: never into its kept part)
      drawn += k;
      return k;
    },
    done() {
      if (!group.children.length) return;
      group.children.length = 0;
      MOVING.delete(group);
      try { fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); fenceT = performance.now(); } catch { fence = null; }
    },
  };
  return api;
}
