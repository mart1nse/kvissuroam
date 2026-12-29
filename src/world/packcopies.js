// The places of many copies in a quarter of the bytes (Martin, 23 Dec 2026, "Do 1 2 3 5 6 7 8 9 10": "store each plant's
// place in fewer bytes").
//
// three.js keeps a copy's place as a matrix of sixteen floats and its tint as three: 76 bytes, on the page and again on the
// card. A plant stands on one point, turned, leant a little and sized: 16 bytes. The trees of the map squares, the wood
// floors' ferns and bilberry and Ahvenisto's grasses were 11 to 13 MB of such lists each way.
//
//   const list = copies(n);                                 // room for n
//   list.put(x, y, z, turn, wide, high, r, g, b, leanX, leanZ, deep);    // (leanX, leanZ: x and z of the copy's own up; deep:
//                                                           //  its other width, `wide` if none; r may carry a tree's tier as
//                                                           //  realtrees.js has it: + 4 a tier)
//   group.add(list.mesh(geometry, material, { shadows, own }));   // an InstancedMesh to everything else on the page
//
// How a copy is kept: `pkA`, four 16 bit figures: its place in steps of a power of two of a metre round the piece's middle (the
// object's own matrix has the middle and the step), and its height as a power of two (steps of 1 %) with its two widths' one
// against the other; `pkB`, four bytes: the lean's x and z, the turn, the width against the height; `pkC`, four bytes: the tint as square roots, and the tier with the piece's brightest tint.
// A material drawn this way is a twin of the one given, with the same uniforms and lines: the twin's program works the matrix
// and the tint out first, and `instanceMatrix`, `instanceColor` and the object's own matrices mean what they did to every
// line that follows, world places as well (a tree's own shade is a figure of its place). So a kind of material whose copies all
// go this way costs no program more; a piece that casts shadows brings its own to the shadow pass. Not for copies that move.
// `?packcopies=0`: the matrices.
//
// A material that says PK_KINDS in its defines draws copies of many kinds (the far trees of a map square, src/trees/views.js): they stand
// upright, and the first figure of the lean is which kind a copy is, 0 to 255, `pkKind` in its program.
import * as THREE from 'three';
import { cardOnlyAttrs } from './cardonly.js';
import { pastel, softList } from './pastel.js';

export const PACK = typeof location === 'undefined' || !/[?&]packcopies=0/.test(location.search);
const FIG = 12;                             // figures a copy while it is written: x y z turn wide high r g b leanX leanZ deep
const HI = 64, WI = 24;                     // steps to a doubling of the height (ten bits, from 1/64 m; the two widths have the other six) and of the width against it (a byte)

// (whole numbers to the program too, ivec4 and uvec4, `ints` below. As floats of un-normalised shorts and bytes every such program was made
// ONCE MORE on Windows, at the first drawing of a copy, while the page waited: tools/gl-states.cjs says why. 27 Dec 2026)
const HEAD = `attribute ivec4 pkIA; attribute uvec4 pkIB; attribute uvec4 pkIC;
mat4 pkMat; vec3 pkTint; const mat4 pkOne = mat4(1.0);
void pkPut() {
  vec4 pkA = vec4(pkIA), pkB = vec4(pkIB), pkC = vec4(pkIC);
  float h = floor((pkA.w + 32768.0) / 64.0), high = exp2(h / ${HI.toFixed(1)} - 6.0), wide = high * exp2((pkB.w - 128.0) / ${WI.toFixed(1)}), deep = wide * exp2((pkA.w + 32768.0 - 64.0 * h - 32.0) / 64.0), turn = pkB.z * ${(Math.PI * 2 / 256).toFixed(8)};
  vec2 u = (pkB.xy - 127.0) / 127.0; float c = cos(turn), s = sin(turn), uy = sqrt(max(0.0, 1.0 - dot(u, u))), k = 1.0 / (1.0 + uy);
  vec3 X = vec3(uy + u.y * u.y * k, -u.x, -u.x * u.y * k), Z = vec3(X.z, -u.y, uy + u.x * u.x * k);
  pkMat = mat4(vec4((c * X - s * Z) * wide, 0.0), vec4(vec3(u.x, uy, u.y) * high, 0.0), vec4((s * X + c * Z) * deep, 0.0), vec4(modelMatrix[3].xyz + modelMatrix[0].x * pkA.xyz, 1.0));
  float t = floor(pkC.w / 16.0); vec3 q = pkC.rgb / 255.0;
  pkTint = q * q * exp2(t - 5.0) + vec3((pkC.w - 16.0 * t) * 4.0, 0.0, 0.0);
}
#define instanceMatrix pkMat
#define instanceColor pkTint
#define modelMatrix pkOne
#define modelViewMatrix viewMatrix
`;
const HEAD_KINDS = HEAD.replace('void pkPut', 'float pkKind;\nvoid pkPut').replace('vec2 u = (pkB.xy - 127.0) / 127.0;', 'pkKind = pkB.x; const vec2 u = vec2(0.0);');
const ints = (a) => { const at = new THREE.InstancedBufferAttribute(a, 4); at.gpuType = THREE.IntType; return at; };
const twins = new WeakMap();
// the material's twin that reads such copies: the same uniforms, pictures and lines
export function packedMaterial(mat) {
  let m = twins.get(mat);
  if (m) return m;
  m = mat.clone();
  m.defines = mat.defines ? { ...mat.defines } : m.defines;
  m.name = mat.name;
  m.onBeforeCompile = function (sh, r) {
    mat.onBeforeCompile.call(this, sh, r);
    sh.vertexShader = (mat.defines?.PK_KINDS ? HEAD_KINDS : HEAD) + sh.vertexShader.replace(/void\s+main\s*\(\s*\)\s*\{/, 'void main() {\n  pkPut();');
  };
  const key = mat.customProgramCacheKey;
  m.customProgramCacheKey = function () { return 'pk|' + key.call(mat); };
  m.onBeforeRender = mat.onBeforeRender;
  twins.set(mat, m);
  return m;
}

// and what such a piece draws in the sun's shadow pass (three.js gives it the picture and the cut of the piece's own material;
// one whose leaves are cut by lines of its own says so: `userData.depth`)
const depths = new WeakMap(), SHADE_SIDE = { [THREE.FrontSide]: THREE.BackSide, [THREE.BackSide]: THREE.FrontSide, [THREE.DoubleSide]: THREE.DoubleSide };
function packedDepth(mat) {
  let d = depths.get(mat);
  if (!d) {
    d = packedMaterial(mat.userData.depth || new THREE.MeshDepthMaterial({ map: mat.map, alphaMap: mat.alphaMap, alphaTest: mat.alphaTest, side: mat.shadowSide ?? SHADE_SIDE[mat.side] }));
    depths.set(mat, d);
  }
  return d;
}

const v = new THREE.Vector3(), q = new THREE.Quaternion(), qy = new THREE.Quaternion(), sc = new THREE.Vector3(), nv = new THREE.Vector3(), m4 = new THREE.Matrix4(), col = new THREE.Color(), UP = new THREE.Vector3(0, 1, 0);
const byte = (a) => (a < 0 ? 0 : a > 255 ? 255 : Math.round(a));
let NO_MATRIX = null, NO_TINT = null;       // (what three.js asks every piece of copies for: one of each, for all of them)

class Copies {
  constructor(room) { this.a = new Float64Array(room * FIG); this.n = 0; }
  put(x, y, z, turn, wide, high, r = 1, g = 1, b = 1, leanX = 0, leanZ = 0, deep = wide) {
    if ((this.n + 1) * FIG > this.a.length) { const a = new Float64Array(Math.max(FIG * 16, this.a.length * 2)); a.set(this.a); this.a = a; }
    const a = this.a, o = this.n++ * FIG;
    a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = turn; a[o + 4] = wide; a[o + 5] = high; a[o + 6] = r; a[o + 7] = g; a[o + 8] = b; a[o + 9] = leanX; a[o + 10] = leanZ; a[o + 11] = deep;
  }
  // the piece: drawn, culled and thinned (`count`) as an InstancedMesh, `userData.copies` of them in all, `userData.sphere`
  // where it stands on the map
  // kept: a phone's page keeps the places too, as they are put in another order while one drives (src/trees/hull.js)
  // shadows: it casts them; own: its tints stay as they are where a place's paint goes pastel (src/world/pastel.js)
  mesh(geometry, material, { shadows = false, own = false, kept = false } = {}) {
    if (pastel.on && !own) softList(this.a, this.n * FIG, FIG, 6);
    const im = PACK || material.defines?.PK_KINDS ? this.packed(geometry, material, kept) : this.plain(geometry, material);
    im.castShadow = shadows;
    if (shadows && PACK) im.customDepthMaterial = packedDepth(material);
    im.userData.copies = this.n;
    im.instanceColor.userData = { pastel: true };
    im.matrixAutoUpdate = false;
    this.a = null;
    return im;
  }
  plain(geometry, material) {
    const n = this.n, a = this.a, im = new THREE.InstancedMesh(geometry, material, n);
    for (let i = 0; i < n; i++) {
      const o = i * FIG;
      qy.setFromAxisAngle(UP, a[o + 3]);
      if (a[o + 9] || a[o + 10]) q.setFromUnitVectors(UP, nv.set(a[o + 9], Math.sqrt(Math.max(0, 1 - a[o + 9] ** 2 - a[o + 10] ** 2)), a[o + 10])).multiply(qy); else q.copy(qy);
      im.setMatrixAt(i, m4.compose(v.set(a[o], a[o + 1], a[o + 2]), q, sc.set(a[o + 4], a[o + 5], a[o + 11])));
      im.setColorAt(i, col.setRGB(a[o + 6], a[o + 7], a[o + 8]));
    }
    im.computeBoundingSphere();
    im.userData.sphere = im.boundingSphere;
    return im;
  }
  packed(geometry, material, kept) {
    const n = this.n, a = this.a, kinds = !!material.defines?.PK_KINDS;
    if (!geometry.boundingSphere) geometry.computeBoundingSphere();
    const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    let top = 0.0625, wide = 0;
    for (let i = 0; i < n; i++) {
      const o = i * FIG;
      for (let k = 0; k < 3; k++) { const e = a[o + k]; if (e < lo[k]) lo[k] = e; if (e > hi[k]) hi[k] = e; }
      const tier = Math.floor(a[o + 6] * 0.25), r = a[o + 6] - tier * 4;
      if (r > top) top = r; if (a[o + 7] > top) top = a[o + 7]; if (a[o + 8] > top) top = a[o + 8];
      for (const e of [a[o + 4], a[o + 5], a[o + 11]]) if (e > wide) wide = e;
    }
    // (the middle on whole quarter metres and the place rounded down in steps of a power of two: a tree's own shade is a
    // figure of the quarter metre it stands in, and its leafy form, whose place is kept whole, must come out the same)
    const mid = lo.map((e, k) => Math.round((e + hi[k]) * 2) / 4), far = Math.max(...lo.map((e, k) => Math.max(mid[k] - e, hi[k] - mid[k])), 1);
    const step = 2 ** -Math.min(10, Math.floor(Math.log2(32700 / far))), range = Math.min(15, Math.max(0, Math.ceil(Math.log2(top)) + 5)), most = 2 ** (range - 5);
    const A = new Int16Array(n * 4), B = new Uint8Array(n * 4), C = new Uint8Array(n * 4), c = geometry.boundingSphere.center, turn = 256 / (Math.PI * 2);
    const cr = Math.sqrt(c.x * c.x + c.y * c.y + c.z * c.z) + geometry.boundingSphere.radius;
    let rad = 0;
    for (let i = 0; i < n; i++) {
      const o = i * FIG, p = i * 4, h = Math.min(1023, Math.max(0, Math.round((Math.log2(a[o + 5]) + 6) * HI))), high = h / HI - 6;
      A[p] = Math.floor((a[o] - mid[0]) / step); A[p + 1] = Math.round((a[o + 1] - mid[1]) / step); A[p + 2] = Math.floor((a[o + 2] - mid[2]) / step); A[p + 3] = h * 64 + Math.min(63, Math.max(0, Math.round(Math.log2(a[o + 11] / a[o + 4]) * 64) + 32)) - 32768;
      B[p] = kinds ? a[o + 9] : byte(127 + 127 * a[o + 9]); B[p + 1] = byte(127 + 127 * a[o + 10]); B[p + 2] = Math.round(a[o + 3] * turn) & 255; B[p + 3] = byte(128 + (Math.log2(a[o + 4]) - high) * WI);
      const tier = Math.floor(a[o + 6] * 0.25);
      C[p] = byte(255 * Math.sqrt(Math.max(0, a[o + 6] - tier * 4) / most)); C[p + 1] = byte(255 * Math.sqrt(Math.max(0, a[o + 7]) / most)); C[p + 2] = byte(255 * Math.sqrt(Math.max(0, a[o + 8]) / most)); C[p + 3] = range * 16 + tier;
      const dx = a[o] - mid[0], dy = a[o + 1] - mid[1], dz = a[o + 2] - mid[2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) + cr * Math.max(a[o + 4], a[o + 5], a[o + 11]);
      if (d > rad) rad = d;
    }
    // (the shape's own lists, shared by all its pieces, and this piece's three)
    const g = new THREE.BufferGeometry();
    for (const k in geometry.attributes) g.setAttribute(k, geometry.attributes[k]);
    if (geometry.index) g.setIndex(geometry.index);
    g.setAttribute('pkIA', ints(A)); g.setAttribute('pkIB', ints(B)); g.setAttribute('pkIC', ints(C));
    for (const [s0, c0, m0] of geometry.groups.map((e) => [e.start, e.count, e.materialIndex])) g.addGroup(s0, c0, m0);
    g.boundingSphere = geometry.boundingSphere; g.boundingBox = geometry.boundingBox;
    const im = new THREE.InstancedMesh(g, Array.isArray(material) ? material.map(packedMaterial) : packedMaterial(material), 0);
    im.instanceMatrix = NO_MATRIX ||= new THREE.InstancedBufferAttribute(new Float32Array(16), 16);
    im.instanceColor = NO_TINT ||= new THREE.InstancedBufferAttribute(new Float32Array(3), 3);
    im.count = n;
    im.position.set(mid[0], mid[1], mid[2]); im.scale.setScalar(step); im.updateMatrix();
    im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), rad / step);
    const e = cr * wide / step;
    im.boundingBox = new THREE.Box3(new THREE.Vector3((lo[0] - mid[0]) / step - e, (lo[1] - mid[1]) / step - e, (lo[2] - mid[2]) / step - e), new THREE.Vector3((hi[0] - mid[0]) / step + e, (hi[1] - mid[1]) / step + e, (hi[2] - mid[2]) / step + e));
    im.computeBoundingSphere = im.computeBoundingBox = () => {};
    im.userData.sphere = new THREE.Sphere(new THREE.Vector3(mid[0], mid[1], mid[2]), rad);
    im.raycast = () => {};
    // (gone: this piece's lists alone, the shape and the two that all pieces show three.js stay)
    im.dispose = () => { for (const k in geometry.attributes) g.deleteAttribute(k); g.setIndex(null); g.dispose(); };
    if (!kept) cardOnlyAttrs(g, ['pkIA', 'pkIB', 'pkIC']);
    return im;
  }
}
export const copies = (room = 16) => new Copies(room);
