// Contact shading baked into every car body, and the paint's sky light and mirror dimmed in shade (Martin, 20 Dec 2026:
// of "baked contact darkness on each car ... arches, under the bumpers, door gaps and around the glass" and "shade from
// trees and bridges", "lets do this ... could this be on a slider?", then of the shade "give it a separate slider and
// default should be that nothing is changed").
//
// The bake: once when a car is built (in the car worker for the modelled cars, buildCarModel in models/index.js; in the
// work queue on the page for a scanned body, once a kind, glbbody.js). The car's shapes, its wheels and the ground under
// it are marked in a grid of 3.5 cm cells, and from each corner 24 short rays (50 cm) look out over its side: what they
// meet is how shut in that corner is. Kept as one byte a corner (`carAO`, 0 open, 1 shut in): about 0.1 to 0.2 MB a kind
// of car, nothing a frame. A spinning wheel takes none (its dark side would turn with it).
//
// The look: lines in the car's own materials' programs (a mark on them set by the bake, so no other
// material's program changes; `userData.carAO`, with a word more in its program's key), after three.js's own ambient occlusion: the sky's light and the mirror less in a shut-in
// corner, the sun a little (CAR_AO.value.x, the look's `carao` CAR SHADING, 0.7; the car's low parts, the bumpers, sills and arches' foot up to some 0.6 m, by the
// look's `carlow` CAR SHADING LOW PARTS, a multiplier of it, 2; the Focus takes 0.3 of that). And where the sun's shadow picture says
// something stands over 2 m above that point towards the sun (a tree, a bridge, a tunnel's roof: the car's own body is
// left out, as the CAR SUN DAPPLE's reads do), the sky's light and the mirror on the paint less (CAR_AO.value.y, the
// look's `carshade` CAR SHADE DIM, 0.35; 0 nothing changes), four reads of the shadow picture only while it is over 0.
// `?carao=0` draws the cars without either.
import { shadowRead } from '../shadowread.js';
import * as THREE from 'three';

// x CAR SHADING, y CAR SHADE DIM, z the shade's reads apart in the shadow picture, w 2 m of the shadow's depth
export const CAR_AO = { value: new THREE.Vector4(0.7, 0.35, 0, 0) };
// The player's own car alone (Martin, 20 Dec 2026, his sliders at 1.2 and 0.35: "set these settings as default. and
// disable them perhaps on other cars seen at all? just to make sure not much cost"): only the own car is baked
// (`bakeCarAO` from setCar in main.js, a scanned body by `car.ownAO`), and the lines work only inside its box (its frame
// `inv` and half size `half`, set each drawing by `carAOFrame`), so a kit material another car shares does nothing there.
export const CAR_AO_BOX = { inv: { value: new THREE.Matrix4() }, mid: { value: new THREE.Vector3() }, half: { value: new THREE.Vector3() }, low: { value: 2 } };
// CAR SHADING LOW PARTS: the slider's value, times the own car's kind's share (Martin, 20 Dec 2026: "lets make it 2.00
// everywhere. howeever 1 exception. for the focus, make it 0.3x whatever is the value")
const LOW_KIND = { focus: 0.3 };
let lowSlider = 2, lowKind = 1;
export const carAOLow = (v) => { if (v !== undefined) { lowSlider = v; CAR_AO_BOX.low.value = lowSlider * lowKind; } return lowSlider; };
export const carAOKind = (id) => { lowKind = LOW_KIND[id] ?? 1; CAR_AO_BOX.low.value = lowSlider * lowKind; };
const boxOf = new THREE.Box3(), inv0 = new THREE.Matrix4();
// the own car's box in its own frame, once a model (and again when its scanned body is on)
export function carAOBox(group) {
  if (!group) { CAR_AO_BOX.half.value.set(0, 0, 0); return; }
  group.updateMatrixWorld(true);
  inv0.copy(group.matrixWorld).invert();
  boxOf.makeEmpty();
  group.traverse((o) => { if (o.isMesh && o.geometry?.attributes?.carAO) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); boxOf.union(new THREE.Box3().copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld).applyMatrix4(inv0)); } });
  if (boxOf.isEmpty()) { CAR_AO_BOX.half.value.set(0, 0, 0); return; }
  boxOf.expandByScalar(0.2);
  boxOf.getCenter(CAR_AO_BOX.mid.value); boxOf.getSize(CAR_AO_BOX.half.value).multiplyScalar(0.5);
}
// (where the own car stands, each drawing: scene.onBeforeRender, after the matrices are worked out)
export function carAOFrame(group) { if (group) CAR_AO_BOX.inv.value.copy(group.matrixWorld).invert(); }

const FRAG = /* glsl */ `
	if ( vCarAO.y > 0.5 ) {
		float cAO = 1.0 - min( 0.9, carAOk.x * mix( 1.0, carAOLow, vCarAO.z ) * vCarAO.x );
		float cSh = 1.0;
		#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
		if ( carAOk.y > 0.0 ) {
			vec4 caSc = vDirectionalShadowCoord[ 0 ];
			caSc.xyz /= caSc.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				caSc.z += carAOk.w;
			#else
				caSc.z -= carAOk.w;
			#endif
			if ( caSc.x > 0.02 && caSc.x < 0.98 && caSc.y > 0.02 && caSc.y < 0.98 ) {
				float caR = carAOk.z, caLit = 0.0;
				caLit += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( caSc.xy + vec2( caR, 0.3 * caR ), caSc.z )')};
				caLit += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( caSc.xy - vec2( caR, 0.3 * caR ), caSc.z )')};
				caLit += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( caSc.xy + vec2( -0.3 * caR, caR ), caSc.z )')};
				caLit += ${shadowRead('directionalShadowMap[ 0 ]', 'vec3( caSc.xy - vec2( -0.3 * caR, caR ), caSc.z )')};
				float caEd = min( min( caSc.x, 1.0 - caSc.x ), min( caSc.y, 1.0 - caSc.y ) );
				float caShade = ( 1.0 - 0.25 * caLit ) * smoothstep( 0.03, 0.22, caEd );
				cSh = 1.0 - min( 0.85, 0.5 * carAOk.y * caShade );
			}
		}
		#endif
		reflectedLight.indirectDiffuse *= cAO * cSh;
		reflectedLight.indirectSpecular *= mix( 1.0, cAO, 0.75 ) * cSh;
		reflectedLight.directDiffuse *= mix( 1.0, cAO, 0.35 );
		reflectedLight.directSpecular *= mix( 1.0, cAO, 0.35 );
		#ifdef USE_CLEARCOAT
			clearcoatSpecularIndirect *= mix( 1.0, cAO, 0.75 ) * cSh;
		#endif
	}
`;

let shaderOn = false;
// The hook every standard and physical material shares (src/reflect.js, src/cars/carwet.js) wrapped once more, after
// those: a car's material (userData.carAO) gets the lines, every other one is as it was. Before any program is made.
export function carAOShader() {
  if (shaderOn || (typeof location !== 'undefined' && /[?&]carao=0/.test(location.search))) return;
  shaderOn = true;
  for (const proto of [THREE.MeshPhysicalMaterial.prototype, THREE.MeshStandardMaterial.prototype]) {
    const before = proto.onBeforeCompile, key = proto.customProgramCacheKey;
    // (the mark is in userData, which a copy keeps: three.js's standard materials' copy() sets their defines anew)
    proto.customProgramCacheKey = function () { return this.userData.carAO ? key.call(this) + '|carAO' : key.call(this); };
    proto.onBeforeCompile = function (shader, renderer) {
      before.call(this, shader, renderer);
      if (!this.userData.carAO || shader.vertexShader.includes('vCarAO')) return;
      shader.uniforms.carAOk = CAR_AO;
      shader.uniforms.carAOInv = CAR_AO_BOX.inv; shader.uniforms.carAOMid = CAR_AO_BOX.mid; shader.uniforms.carAOHalf = CAR_AO_BOX.half; shader.uniforms.carAOLow = CAR_AO_BOX.low;
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nattribute float carAO;\nvarying vec3 vCarAO;\nuniform mat4 carAOInv;\nuniform vec3 carAOMid, carAOHalf;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\n\t{ vec3 caL = ( carAOInv * ( modelMatrix * vec4( transformed, 1.0 ) ) ).xyz - carAOMid; vCarAO = vec3( carAO, all( lessThan( abs( caL ), carAOHalf ) ) ? 1.0 : 0.0, 1.0 - smoothstep( 0.55, 0.85, caL.y + carAOHalf.y ) ); }');
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying vec3 vCarAO;\nuniform vec4 carAOk;\nuniform float carAOLow;')
        .replace('#include <aomap_fragment>', '#include <aomap_fragment>\n' + FRAG);
    };
  }
}

// ---------------------------------------------------------------- the bake
const RAYS = 24, REACH = 0.5;
// directions over a half sphere round +z, more of them towards its top (as the light from a sky falls), none grazing
const DIRS = (() => {
  const d = new Float32Array(RAYS * 3), ga = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < RAYS; i++) {
    const u = (i + 0.5) / RAYS, z = Math.sqrt(0.06 + 0.94 * (1 - u)), r = Math.sqrt(1 - z * z), a = i * ga;
    d[i * 3] = r * Math.cos(a); d[i * 3 + 1] = r * Math.sin(a); d[i * 3 + 2] = z;
  }
  return d;
})();

const isCarMat = (m) => m && (m.isMeshStandardMaterial || m.isMeshPhysicalMaterial);
const matsOf = (o) => (Array.isArray(o.material) ? o.material : [o.material]);
const shown = (o, top) => { for (let q = o; q && q !== top; q = q.parent) if (!q.visible) return false; return true; };

// The pieces of a car in its own frame: occluders (all shown pieces) and which take the shading.
// receive(o): the pieces to bake (default every mesh of a car material that does not spin with a wheel)
function gather(group, wheels, receive) {
  group.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(group.matrixWorld).invert();
  // (what hangs on a wheel takes none: the spinning wheel, whose dark side would turn with it, and the coloured brake
  // calipers on the steering node; Martin, 20 Dec 2026: "exclude the colory break calipers")
  const spinning = new Set(Object.values(wheels || {}).flatMap((w) => [w.spin, w.steer]).filter(Boolean));
  const underSpin = (o) => { for (let q = o; q && q !== group; q = q.parent) if (spinning.has(q)) return true; return false; };
  const occ = [], rec = [];
  group.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    const m = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld);
    if (shown(o, group)) occ.push({ o, m });
    if (receive ? receive(o) : (!underSpin(o) && matsOf(o).some(isCarMat))) rec.push({ o, m });
  });
  return { occ, rec };
}

// the grid: every triangle's surface marked in cells of `cell` metres
function* grid(occ, cell, late) {
  const box = new THREE.Box3(), v = new THREE.Vector3(), tb = new THREE.Box3();
  for (const { o, m } of occ) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); tb.copy(o.geometry.boundingBox).applyMatrix4(m); box.union(tb); }
  box.expandByScalar(REACH + 0.1);
  box.min.y = Math.max(box.min.y, -0.05);
  const size = box.getSize(v);
  // (a bus is 12 m: cells kept under some 3 million)
  cell = Math.max(cell, Math.cbrt((size.x * size.y * size.z) / 3e6));
  const nx = Math.ceil(size.x / cell), ny = Math.ceil(size.y / cell), nz = Math.ceil(size.z / cell);
  const G = { cell, inv: 1 / cell, x0: box.min.x, y0: box.min.y, z0: box.min.z, nx, ny, nz, bits: new Uint8Array(nx * ny * nz) };
  const B = G.bits, e = new Float32Array(9);
  for (const { o, m } of occ) {
    const P = o.geometry.attributes.position.array, I = o.geometry.index?.array, me = m.elements;
    const n = I ? I.length : P.length / 3;
    for (let t = 0; t < n; t += 600) { markSome(G, B, e, P, I, me, t, Math.min(n, t + 600)); if (late()) yield; }
  }
  return G;
}
function markSome(G, B, e, P, I, me, t0, t1) {
    for (let t = t0; t < t1; t += 3) {
      for (let k = 0; k < 3; k++) {
        const a = (I ? I[t + k] : t + k) * 3, x = P[a], y = P[a + 1], z = P[a + 2];
        e[k * 3] = me[0] * x + me[4] * y + me[8] * z + me[12];
        e[k * 3 + 1] = me[1] * x + me[5] * y + me[9] * z + me[13];
        e[k * 3 + 2] = me[2] * x + me[6] * y + me[10] * z + me[14];
      }
      markTri(G, B, e);
    }
}
function markTri(G, B, e) {
  const l = Math.max(Math.hypot(e[3] - e[0], e[4] - e[1], e[5] - e[2]), Math.hypot(e[6] - e[0], e[7] - e[1], e[8] - e[2]), Math.hypot(e[6] - e[3], e[7] - e[4], e[8] - e[5]));
  const s = Math.min(400, Math.ceil(l * G.inv * 1.4));
  for (let i = 0; i <= s; i++) for (let j = 0; i + j <= s; j++) {
    const a = s ? i / s : 0, b = s ? j / s : 0, c = 1 - a - b;
    const cx = Math.floor((e[0] * c + e[3] * a + e[6] * b - G.x0) * G.inv);
    const cy = Math.floor((e[1] * c + e[4] * a + e[7] * b - G.y0) * G.inv);
    const cz = Math.floor((e[2] * c + e[5] * a + e[8] * b - G.z0) * G.inv);
    if (cx >= 0 && cy >= 0 && cz >= 0 && cx < G.nx && cy < G.ny && cz < G.nz) B[(cz * G.ny + cy) * G.nx + cx] = 1;
  }
}

// how shut in a point is, looking out along n (0 open .. 1)
function shut(G, px, py, pz, nx, ny, nz) {
  const l = Math.hypot(nx, ny, nz);
  if (l < 1e-6) return 0;
  nx /= l; ny /= l; nz /= l;
  // a frame round n
  const tx0 = Math.abs(nx) < 0.9 ? 1 : 0, ty0 = tx0 ? 0 : 1;
  let ux = ny * 0 - nz * ty0, uy = nz * tx0 - nx * 0, uz = nx * ty0 - ny * tx0;
  const ul = Math.hypot(ux, uy, uz); ux /= ul; uy /= ul; uz /= ul;
  const wx = ny * uz - nz * uy, wy = nz * ux - nx * uz, wz = nx * uy - ny * ux;
  const c = G.cell, off = 1.8 * c, ox = px + nx * off, oy = py + ny * off, oz = pz + nz * off;
  const B = G.bits, inv = G.inv, steps = Math.ceil(REACH / c);
  let hit = 0;
  for (let r = 0; r < RAYS; r++) {
    const a = DIRS[r * 3], b = DIRS[r * 3 + 1], h = DIRS[r * 3 + 2];
    const dx = ux * a + wx * b + nx * h, dy = uy * a + wy * b + ny * h, dz = uz * a + wz * b + nz * h;
    for (let s = 1; s <= steps; s++) {
      const t = s * c, y = oy + dy * t;
      if (y < 0) { hit += 1 - 0.6 * t / REACH; break; }                 // (the ground)
      const cx = Math.floor((ox + dx * t - G.x0) * inv), cy = Math.floor((y - G.y0) * inv), cz = Math.floor((oz + dz * t - G.z0) * inv);
      if (cx < 0 || cy < 0 || cz < 0 || cx >= G.nx || cy >= G.ny || cz >= G.nz) break;
      if (B[(cz * G.ny + cy) * G.nx + cx]) { hit += 1 - 0.6 * t / REACH; break; }
    }
  }
  const k = hit / RAYS;
  return k < 0.05 ? 0 : Math.min(1, (k - 0.05) * 1.9);
}

// The corners of one shape from i on, until `RAYS_GO` points were looked round from or 4,000 corners gone over; gives the corner it came to.
// (a plain function, called by the steps below: 1,250 points a step and the whole grid in one were 20 to 90 ms each on an old laptop, and
// 133 ms on Martin's T440s out on the road, 30 Dec 2026: "Toomemägi first corner a few very long hitches")
const RAYS_GO = 60;
function bakeSome(G, cache, P, N, out, i, m, nm, gain, v, nv) {
  const n = Math.min(out.length, i + 4000);
  for (let since = 0; i < n && since < RAYS_GO; i++) {
    v.set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]).applyMatrix4(m);
    nv.set(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]).applyMatrix3(nm);
    // (a soup's corners where triangles meet: worked out once for each cell and way it faces)
    const key = ((Math.floor((v.z - G.z0) * G.inv) * G.ny + Math.floor((v.y - G.y0) * G.inv)) * G.nx + Math.floor((v.x - G.x0) * G.inv)) * 512
      + (Math.round(nv.x * 3.5 + 3.5) * 64 + Math.round(nv.y * 3.5 + 3.5) * 8 + Math.round(nv.z * 3.5 + 3.5));
    let a = cache.get(key);
    if (a === undefined) { a = Math.min(255, Math.round(255 * gain * shut(G, v.x, v.y, v.z, nv.x, nv.y, nv.z))); cache.set(key, a); since++; }
    out[i] = a;
  }
  return i;
}
// The bake as steps, stopping where `late()` says the frame's share is used (jobs.late; never: run through). What it reads of the car's
// pieces and where they stand is taken in the first step, so the caller may put on a scan for that step alone (glbbody.js). gain: a scanned body's picture has the scan's own shading in it, so it takes less.
export function* bakeCarAOSteps(group, { wheels = null, receive = null, gain = 1, cell = 0.035, late = () => false } = {}) {
  const { occ, rec } = gather(group, wheels, receive);
  if (!rec.length) return;
  yield;
  const G = yield* grid(occ, cell, late);
  yield;
  const done = new Map();                      // a geometry baked once, whoever else wears it
  const cache = new Map(), v = new THREE.Vector3(), nv = new THREE.Vector3(), nm = new THREE.Matrix3();
  for (const { o, m } of rec) {
    const g = o.geometry;
    if (done.has(g)) continue;
    const P = g.attributes.position.array, N = g.attributes.normal?.array, n = P.length / 3;
    const out = new Uint8Array(n);
    done.set(g, out);
    if (N) {
      nm.getNormalMatrix(m);
      cache.clear();
      for (let i = 0; i < n;) { i = bakeSome(G, cache, P, N, out, i, m, nm, gain, v, nv); if (late()) yield; }
    }
    const had = g.attributes.carAO;             // (the same list written again, where there is one: a new one would leave the old on the card)
    if (had?.array?.length === n) { had.array.set(out); had.needsUpdate = true; } else g.setAttribute('carAO', new THREE.BufferAttribute(out, 1, true));
  }
  for (const { o } of rec) for (const mt of matsOf(o)) if (isCarMat(mt)) mt.userData.carAO = true;
  aoFill(group);
}
export function bakeCarAO(group, opts) { const s = bakeCarAOSteps(group, opts); while (!s.next().done); }

// Every piece of a car drawn with a car's material carries the shading's corners (none, 0, where it was not baked):
// what a car puts on after its bake (a scanned body's extras) and the wheels.
export function aoFill(group) {
  group.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position || o.geometry.attributes.carAO) return;
    if (matsOf(o).some((m) => m?.userData?.carAO)) o.geometry.setAttribute('carAO', new THREE.BufferAttribute(new Uint8Array(o.geometry.attributes.position.count), 1, true));
  });
}
