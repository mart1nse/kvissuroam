// What stands between the sun and the ground, as the sun sees it: the crowns with the gaps the light comes through, how high they stand, and
// the houses (NEW_RAYS in src/city.js; Martin, 24 Dec 2026, of the sun's rays: "when I drive under trees or near them I would like to see
// beautiful rays everywhere with nice shades too if possible on the ground ... in more or less logical places when i see them, start not
// from thin air"). One picture, laid across the sun's way and going along with the car: whatever stands on one line of the sun
// stands on one point of it. The ground, the cars and the grass read their shade there (src/world/treeshade.js), the air its rays (light.js),
// so a ray begins at the crown it comes through and ends on its own patch of sun.
//
// Its metres are a, across the sun's way, and b, up it. Red: how much of the sun the crowns take, green: that times how high the
// highest of them stands, blue: how high the houses do (0: none), cover: that times which leaves they have (1, 3/4, 1/2 and 1/4, in the order of src/world/leafedge.js). It is made of cells of 32 m, each with one place in the picture wherever the
// car goes (the picture wraps round), so on a drive only the cells that come into reach are drawn, four at most a frame. There are two such
// pictures: the one nobody reads is brought up to date, what the other has copied over on the card, then the two change places and it
// rests some frames, because a card works behind the page and waits where a picture it still reads is written.
//
// Nothing of it goes through the work queue: a step is a few hundred trees looked up in lists (`listTrees`) and one small drawing, and behind a
// long row of houses to build the shade would come too late.
import * as THREE from 'three';
import { LEAF_EDGE } from '../city.js';
import { sentAhead } from '../cardfree.js';
import { clearFill } from '../world/impostor.js';
import { LOW, HIGH } from '../trees/shade.js';
import { TREE_SHADE } from '../world/treeshade.js';
import { GAP_TILE, GAPS, gapsReady } from './gaps.js';

const CELL = 32;                       // m a cell
const SPAN = 96, UNDER = 24, STEP = 16; // the heights it can tell: from 24 m under `base` to 72 over it; base goes with the ground under the car in steps of 16
const STRENGTH = 0.94;                 // as dark as the sun's own shadow (the leaves let a little through)
const REST = 4;                        // frames a picture is left alone after it was read
const MOST = 4;                        // cells drawn in one frame while somebody drives
const NONE = 1e9;
const mod = (a, n) => ((a % n) + n) % n;

// what reads the picture asks this (light.js): S the way to the sun, U and V the picture's two ways over the map, all of length 1
export const CANOPY = { tex: null, S: new THREE.Vector3(0, 1, 0), U: new THREE.Vector3(1, 0, 0), V: new THREE.Vector3(0, 0, 1), wide: 1, high: 1, base: 0, offU: 0, offV: 0, box: new THREE.Vector4(0, 0, 1, 1), strength: 0, ground: 0, SPAN, UNDER, texel: 0.25 };

const VERT = /* glsl */ `
precision highp float;
uniform vec2 uRect;               // 2 / the cells' size drawn now (m)
`;
const treeMat = () => new THREE.RawShaderMaterial({
  glslVersion: THREE.GLSL3, uniforms: { map: { value: null }, uRect: { value: null }, uRise: { value: 1 }, uLeaves: { value: 1 }, uFull: { value: 0.6 } },
  vertexShader: VERT + /* glsl */ `
in vec2 position;                 // the sheet: -1 to 1 across, 0 to 1 up
in vec4 iAt;                      // its foot in the cells (a, b), half its width and the tree's height as b has it (m)
in vec2 iMore;                    // which of the tree's eight sides, and its foot's height in the picture's figures
uniform float uRise;
out vec2 vU; out float vH;
void main() {
  float b = mix(${LOW.toFixed(3)}, ${HIGH.toFixed(3)}, position.y) * iAt.w, k = floor(iMore.x + 0.5);
  vU = vec2((position.x * 0.5 + 0.5 + mod(k, 4.0)) * 0.25, (position.y + floor(k * 0.25)) * 0.5);
  vH = iMore.y + b * uRise;
  gl_Position = vec4((iAt.xy + vec2(position.x * iAt.z, b)) * uRect - 1.0, 0.0, 1.0);
}`,
  // (the sheet's cover, a step sharper than its size asks: it is much finer across than up)
  fragmentShader: `precision highp float; uniform sampler2D map; uniform float uLeaves, uFull; in vec2 vU; in float vH; out vec4 o;
void main() { float c = smoothstep(0.2, uFull, texture(map, vU, -1.0).r); o = vec4(c, c * clamp(vH, 0.0, 1.0), 0.0, c * uLeaves); }`,
  side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
});
const gapMat = () => new THREE.RawShaderMaterial({
  glslVersion: THREE.GLSL3, uniforms: { map: GAPS.tex, uGap: { value: new THREE.Vector4() } },
  vertexShader: 'precision highp float; in vec2 position; uniform vec4 uGap; out vec2 vU; void main() { vU = uGap.xy + uGap.zw * vec2(position.x * 0.5 + 0.5, position.y); gl_Position = vec4(position.x, position.y * 2.0 - 1.0, 0.0, 1.0); }',
  fragmentShader: 'precision highp float; uniform sampler2D map; in vec2 vU; out vec4 o; void main() { float g = texture(map, vU).r; o = vec4(g, g, 1.0, g); }',
  side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.ZeroFactor, blendDst: THREE.SrcColorFactor,
});
const houseMat = () => new THREE.RawShaderMaterial({
  glslVersion: THREE.GLSL3, uniforms: { uRect: { value: null }, uA: { value: new THREE.Vector4() }, uB: { value: new THREE.Vector4() }, uY: { value: new THREE.Vector4() } },
  vertexShader: VERT + `in vec3 position; uniform vec4 uA, uB, uY; out float vH;
void main() { vec4 q = vec4(position, 1.0); vH = dot(uY, q); gl_Position = vec4(vec2(dot(uA, q), dot(uB, q)) * uRect - 1.0, 0.0, 1.0); }`,
  fragmentShader: 'precision highp float; in float vH; out vec4 o; void main() { o = vec4(0.0, 0.0, clamp(vH, 0.0, 1.0), 0.0); }',
  side: THREE.DoubleSide, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
});

// kit(): the trees as they stand on the map (realTreeKit; its `casts` are the sheets their kinds throw their shade with, src/trees/shade.js); houses: the squares whose houses stand (HOUSES in src/world/housecells.js); sunOffset: the
// way to the light, the vector the page keeps; cast: whether the trees throw their shade into the sun's own shadow too
export function createCanopy(renderer, world, { phone = false, tight = false, sunOffset, kit, houses = null, cast = true } = {}) {
  const NU = phone ? 8 : 12, NV = phone ? 5 : 8, PX = tight ? 96 : 128, N = NU * NV;
  TREE_SHADE.cast.value = cast ? 1 : 0;
  gapsReady();
  const { S, U, V } = CANOPY, SQUARE = world.meta.sector.size;
  CANOPY.wide = NU * CELL; CANOPY.high = NV * CELL; CANOPY.texel = CELL / PX;
  const pics = [0, 1].map((k) => {
    const rt = new THREE.WebGLRenderTarget(NU * PX, NV * PX, { depthBuffer: false, stencilBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: phone ? 2 : 4 });
    rt.texture.name = `the crowns as the sun sees them ${k + 1}`; rt.texture.mipmapsAutoUpdate = false;      // (its smaller copies are made once, when all of it is drawn)
    renderer.initRenderTarget(rt);
    return { rt, cu: new Int32Array(N).fill(NONE), cv: new Int32Array(N).fill(NONE), fresh: new Uint8Array(N), wu: 0, wv: 0, base: NONE, full: false };
  });
  let at = 0, rest = 0, turn = -1;                  // the picture that is read; frames until the other may be written; which cells the one being written wants, `turn` >= 0 while it is
  const need = new Uint8Array(N);                   // (a cell of the window it is brought to: 1 copied over, 2 drawn, 0 done)
  let pu = 0, pv = 0, wu = NONE, wv = NONE, base = NONE, sunWas = 0, ramp = 0, last = 0, looked = -1e9, begun = -1e9;

  // ---- what is drawn: a sheet a tree, the gaps, the houses
  const scene = new THREE.Scene(), eye = new THREE.Camera(), empty = new THREE.Scene(), rect = new THREE.Vector2(1, 1);
  scene.matrixWorldAutoUpdate = empty.matrixWorldAutoUpdate = false;
  const quad = new THREE.BufferAttribute(new Float32Array([-1, 0, 1, 0, -1, 1, 1, 1]), 2), order = new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 1, 3, 2]), 1);
  const add = (g, m, o) => { g.boundingSphere = new THREE.Sphere(); const mesh = new THREE.Mesh(g, m);      // (three.js sorts by it: never worked out from lists of two figures a corner, or of a phone's houses, which are gone from the page)
    mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = o; scene.add(mesh); return mesh; };
  const oneTree = treeMat(), oneHouse = houseMat(), pool = [];         // (pool: by a kind's number, what draws its trees)
  function sheets(k, sp, room) {
    let p = pool[k];
    if (p && p.room >= room) return p;
    if (p) { p.g.deleteAttribute('position'); p.g.index = null; p.g.dispose(); p.mesh.removeFromParent(); }
    const g = new THREE.InstancedBufferGeometry(), where = new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4), more = new THREE.InstancedBufferAttribute(new Float32Array(room * 2), 2);
    where.setUsage(THREE.DynamicDrawUsage); more.setUsage(THREE.DynamicDrawUsage);
    g.setIndex(order); g.setAttribute('position', quad); g.setAttribute('iAt', where); g.setAttribute('iMore', more); g.instanceCount = 0;
    const m = p ? p.mesh.material : oneTree.clone();                   // (a picture each, the one program)
    // (a phone has no other shade of the trees than this picture: its crowns keep more of their thin places, or there is no edge to cut leaves out of, src/world/leafedge.js)
    m.uniforms.map.value = sp.farMat.map; m.uniforms.uRect.value = rect; m.uniforms.uLeaves.value = 1 - 0.25 * sp.leaves; if (LEAF_EDGE && phone) m.uniforms.uFull.value = 0.95;
    return (pool[k] = { g, where, more, room, n: 0, half: sp.far.userData.half, mesh: add(g, m, 0) });
  }
  const flat = new THREE.BufferGeometry(); flat.setIndex(order); flat.setAttribute('position', quad);
  const gaps = add(flat, gapMat(), 1);

  // ---- the map squares' trees, each square's in lists by the cell their foot stands in
  const squares = new Map();
  function listTrees(s, species) {
    const r = s.trees, kind = s.treeKind, n = (r.length / 6) | 0;
    let u0 = NONE, u1 = -NONE, v0 = NONE, v1 = -NONE, all = 0;
    for (let i = 0; i < n; i++) {
      if (!species[kind[i]]?.sides) continue;
      const x = r[i * 6], z = r[i * 6 + 2], u = Math.floor((x * U.x + z * U.z) / CELL), v = Math.floor((x * V.x + r[i * 6 + 1] * V.y + z * V.z) / CELL);
      if (u < u0) u0 = u; if (u > u1) u1 = u; if (v < v0) v0 = v; if (v > v1) v1 = v;
      all++;
    }
    const lists = { rec: r, kind, turns: s.treeLook };
    if (!all) return { ...lists, all, u0: 0, v0: 0, nu: 0, nv: 0, from: null, list: null };
    const nu = u1 - u0 + 1, nv = v1 - v0 + 1, from = new Uint32Array(nu * nv + 1), list = new Uint16Array(all), cellOf = (i) => (Math.floor((r[i * 6] * V.x + r[i * 6 + 1] * V.y + r[i * 6 + 2] * V.z) / CELL) - v0) * nu + Math.floor((r[i * 6] * U.x + r[i * 6 + 2] * U.z) / CELL) - u0;
    for (let i = 0; i < n; i++) if (species[kind[i]]?.sides) from[cellOf(i) + 1]++;
    for (let c = 1; c <= nu * nv; c++) from[c] += from[c - 1];
    const to = from.slice(0, nu * nv);
    for (let i = 0; i < n; i++) if (species[kind[i]]?.sides) list[to[cellOf(i)]++] = i;
    return { ...lists, all, u0, v0, nu, nv, from, list };
  }
  // (is there a tree of this square whose sheet may reach a cell: a sheet goes a cell to each side of its foot, one down and two up)
  function reaches(q, cu, cv) {
    for (let v = Math.max(cv - 2, q.v0); v <= Math.min(cv + 1, q.v0 + q.nv - 1); v++) for (let u = Math.max(cu - 1, q.u0); u <= Math.min(cu + 1, q.u0 + q.nu - 1); u++) {
      const c = (v - q.v0) * q.nu + u - q.u0;
      if (q.from[c + 1] > q.from[c]) return true;
    }
    return false;
  }
  function stale(hits, what) { for (const p of pics) for (let i = 0; i < N; i++) if (p.fresh[i] && p.cu[i] !== NONE && hits(what, p.cu[i], p.cv[i])) p.fresh[i] = 0; }

  // ---- the squares' houses: the very buffers the card draws them from, each 160 m of them only where its box lies over the cells
  const blocks = new Map();
  function listHouses(sq) {
    const m = sq.mesh, cells = m.geometry.userData.cells, box = new Float64Array(cells.length * 4), p = new THREE.Vector3();
    m.updateWorldMatrix(true, false);
    let a0 = NONE, a1 = -NONE, b0 = NONE, b1 = -NONE;
    for (let c = 0; c < cells.length; c++) {
      const { min, max } = cells[c][2];
      let l = NONE, r = -NONE, d = NONE, t = -NONE;
      for (let k = 0; k < 8; k++) {
        p.set(k & 1 ? max.x : min.x, k & 2 ? max.y : min.y, k & 4 ? max.z : min.z).applyMatrix4(m.matrixWorld);
        const a = p.dot(U), b = p.dot(V);
        if (a < l) l = a; if (a > r) r = a; if (b < d) d = b; if (b > t) t = b;
      }
      box[c * 4] = l; box[c * 4 + 1] = r; box[c * 4 + 2] = d; box[c * 4 + 3] = t;
      a0 = Math.min(a0, l); a1 = Math.max(a1, r); b0 = Math.min(b0, d); b1 = Math.max(b1, t);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', m.geometry.attributes.position); g.setIndex(m.geometry.index);
    sentAhead(m.geometry);      // (sent by this drawing when it is the first)
    const mat = oneHouse.clone(); mat.uniforms.uRect.value = rect;
    const mesh = add(g, [mat], 2); mesh.visible = false;
    return { sq, cells, box, a0, a1, b0, b1, g, mat, mesh, spare: [] };
  }
  const over = (q, cu, cv) => q.a1 > cu * CELL && q.a0 < (cu + 1) * CELL && q.b1 > cv * CELL && q.b0 < (cv + 1) * CELL;
  function dropHouses(q) { q.g.deleteAttribute('position'); q.g.index = null; q.g.dispose(); q.mat.dispose(); q.mesh.removeFromParent(); }      // (the buffers are the houses' own)

  // the squares that came and went since the last look; true when something is new
  function look(species, live, now) {
    let news = false;
    for (const s of world.sectors.values()) {
      const was = squares.get(s);
      if (!s.treeKind || !s.trees) { if (was) squares.delete(s); continue; }      // (its trees are gone from the map; what they threw stays in the picture)
      if ((was && was.kind === s.treeKind) || (live && news)) continue;      // (one a look: the next is a tenth of a second off)
      const q = listTrees(s, species);
      squares.set(s, q); news = true;
      if (q.all) stale(reaches, q);
    }
    if (!houses) return news;
    for (const sq of houses) {
      // (not before the warmer has let them in: their buffers would go to the card in this drawing)
      if (blocks.has(sq) || !sq.mesh.parent || sq.mesh.layers.mask === 0 || !sq.mesh.geometry.userData.cells) { continue; }
      if (live && now - (sq.seenAt ||= now) < 600) continue;
      const q = listHouses(sq);
      blocks.set(sq, q); news = true;
      stale(over, q);
      if (live) break;
    }
    for (const [sq, q] of blocks) if (!houses.has(sq)) { dropHouses(q); blocks.delete(sq); }
    return news;
  }

  // ---- nu x nv cells from cu, cv on, drawn into their places of a picture
  let toSun = 0, cosEl = 1;
  function takeTrees(q, species, cu, cv, nu, nv) {
    const A0 = cu * CELL, B0 = cv * CELL, A1 = nu * CELL, B1 = nv * CELL, r = q.rec, kind = q.kind, foot = UNDER - pics[1 - at].base;
    for (let v = Math.max(cv - 2, q.v0); v <= Math.min(cv + nv, q.v0 + q.nv - 1); v++) for (let u = Math.max(cu - 1, q.u0); u <= Math.min(cu + nu, q.u0 + q.nu - 1); u++) {
      const c = (v - q.v0) * q.nu + u - q.u0;
      for (let j = q.from[c]; j < q.from[c + 1]; j++) {
        const i = q.list[j], o = i * 6, k = kind[i], sp = species[k];
        let p = pool[k] || sheets(k, sp, 128);
        const y = r[o + 1] - 0.15, a = r[o] * U.x + r[o + 2] * U.z - A0, b = r[o] * V.x + y * V.y + r[o + 2] * V.z - B0, half = p.half * r[o + 4], high = r[o + 3] * cosEl;
        if (a + half < 0 || a - half > A1 || b + high * HIGH < 0 || b + high * LOW > B1) continue;
        if (p.n >= p.room) { const was = p, n = p.n; p = sheets(k, sp, p.room * 2); p.where.array.set(was.where.array); p.more.array.set(was.more.array); p.n = n; }
        const w = p.where.array, m = p.more.array, n = p.n++;
        w[n * 4] = a; w[n * 4 + 1] = b; w[n * 4 + 2] = half; w[n * 4 + 3] = high;
        m[n * 2] = mod(Math.round((q.turns[i * 4] - toSun) * sp.sides / (Math.PI * 2)), sp.sides); m[n * 2 + 1] = (y + foot) / SPAN;
      }
    }
  }
  function takeHouses(q, cu, cv, nu, nv) {
    const A0 = cu * CELL, B0 = cv * CELL, A1 = A0 + nu * CELL, B1 = B0 + nv * CELL, groups = q.g.groups;
    let n = 0;
    if (q.a1 > A0 && q.a0 < A1 && q.b1 > B0 && q.b0 < B1) for (let c = 0; c < q.cells.length; c++) {
      const o = c * 4;
      if (q.box[o + 1] <= A0 || q.box[o] >= A1 || q.box[o + 3] <= B0 || q.box[o + 2] >= B1) continue;
      const g = q.spare[n] ||= { start: 0, count: 0, materialIndex: 0 };
      g.start = q.cells[c][0]; g.count = q.cells[c][1]; groups[n++] = g;
    }
    groups.length = n; q.mesh.visible = n > 0;
    if (!n) return;
    const e = q.sq.mesh.matrixWorld.elements, un = q.mat.uniforms, off = UNDER - pics[1 - at].base;
    un.uA.value.set(U.x * e[0] + U.z * e[2], U.x * e[4] + U.z * e[6], U.x * e[8] + U.z * e[10], U.x * e[12] + U.z * e[14] - A0);
    un.uB.value.set(V.x * e[0] + V.y * e[1] + V.z * e[2], V.x * e[4] + V.y * e[5] + V.z * e[6], V.x * e[8] + V.y * e[9] + V.z * e[10], V.x * e[12] + V.y * e[13] + V.z * e[14] - B0);
    un.uY.value.set(e[1] / SPAN, e[5] / SPAN, e[9] / SPAN, (e[13] + off) / SPAN);
  }
  function drawCells(species, cu, cv, nu, nv) {
    const rt = pics[1 - at].rt, x = mod(cu, NU) * PX, y = mod(cv, NV) * PX;
    rect.set(2 / (nu * CELL), 2 / (nv * CELL));
    for (const p of pool) if (p) p.n = 0;
    for (const q of squares.values()) if (q.all) takeTrees(q, species, cu, cv, nu, nv);
    let trees = 0;
    for (const p of pool) {
      if (!p) continue;
      trees += p.n; p.g.instanceCount = p.n; p.mesh.visible = p.n > 0;
      if (!p.n) continue;
      p.mesh.material.uniforms.uRise.value = 1 / (cosEl * SPAN);
      p.where.clearUpdateRanges(); p.more.clearUpdateRanges(); p.where.addUpdateRange(0, p.n * 4); p.more.addUpdateRange(0, p.n * 2);
      p.where.needsUpdate = p.more.needsUpdate = true;
    }
    gaps.visible = trees > 0;
    gaps.material.uniforms.uGap.value.set(mod(cu * CELL / GAP_TILE, 1), mod(cv * CELL / GAP_TILE, 1), nu * CELL / GAP_TILE, nv * CELL / GAP_TILE);
    for (const q of blocks.values()) if (houses.has(q.sq)) takeHouses(q, cu, cv, nu, nv); else q.mesh.visible = false;      // (gone since the last look: so are its lists)
    rt.viewport.set(x, y, nu * PX, nv * PX); rt.scissor.set(x, y, nu * PX, nv * PX); rt.scissorTest = true;
    renderer.setRenderTarget(rt);
    clearFill(renderer, BLACK);
    renderer.render(scene, eye);
    drawn += nu * nv;
  }
  const BLACK = new THREE.Color(0, 0, 0), from = new THREE.Box2(), to = new THREE.Vector2();
  let drawn = 0;
  // (the three programs are made here, by sheets of no size, while the page builds no other: small as they are, the first drawing that wanted one
  // waited for all that was being built before it, on a slow Windows computer 19 s behind Tartu's bar for the trees' and 0.8 s out on the road
  // for the houses', where none stands near the start; `node tools/first-use-test.mjs`, 26 Dec 2026)
  {
    // (the houses' of their own sort of list, whole numbers four a corner: a Mac's driver builds a program once more for another sort, and did so out on Biķernieki's lap, 29 Dec 2026)
    const none = new THREE.BufferGeometry(), house = new THREE.BufferGeometry(), keep = renderer.getRenderTarget(); none.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
    house.setAttribute('position', new THREE.BufferAttribute(new Int16Array(12), 4)); house.setIndex(new THREE.BufferAttribute(new Uint16Array(3), 1));
    oneTree.uniforms.uRect.value = oneHouse.uniforms.uRect.value = rect;
    const three = [oneTree, gaps.material, oneHouse].map((m) => add(m === oneHouse ? house : none, m, 0));
    gaps.visible = false;
    renderer.setRenderTarget(pics[1].rt); renderer.render(scene, eye); renderer.setRenderTarget(keep);
    for (const m of three) m.removeFromParent();
    none.dispose(); house.dispose();
  }

  // ---- the other picture brought to the window
  // the next cells of a kind (1 to copy, 2 to draw) that lie together, `most` at most: their first, how many each way, into `run`
  const run = { u: 0, v: 0, nu: 0, nv: 0 };
  function next(what, most) {
    for (let v = 0; v < NV; v++) for (let u = 0; u < NU; u++) {
      if (need[v * NU + u] !== what) continue;
      const su = mod(pu + u, NU), sv = mod(pv + v, NV);
      let nu = 1, nv = 1;
      while (nu < most && u + nu < NU && su + nu < NU && need[v * NU + u + nu] === what) nu++;
      grow: while (nu * (nv + 1) <= most && v + nv < NV && sv + nv < NV) { for (let k = 0; k < nu; k++) if (need[(v + nv) * NU + u + k] !== what) break grow; nv++; }
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) need[(v + j) * NU + u + i] = 0;
      run.u = pu + u; run.v = pv + v; run.nu = nu; run.nv = nv;
      return true;
    }
    return false;
  }
  // what the other picture lacks of the window; false: nothing, both the window and all in it are what is read already
  function plan() {
    const P = pics[1 - at], R = pics[at];
    let lacks = 0;
    for (let v = 0; v < NV; v++) for (let u = 0; u < NU; u++) {
      const cu = wu + u, cv = wv + v, s = mod(cv, NV) * NU + mod(cu, NU), good = R.base === base && R.fresh[s] && R.cu[s] === cu && R.cv[s] === cv;
      if (!good) lacks++;
      need[v * NU + u] = P.base === base && P.fresh[s] && P.cu[s] === cu && P.cv[s] === cv ? 0 : good ? 1 : 2;
    }
    if (!lacks) return false;
    pu = wu; pv = wv; P.base = base; P.full = false;
    return true;
  }
  function noted(P, on) { for (let j = 0; j < run.nv; j++) for (let i = 0; i < run.nu; i++) { const cu = run.u + i, cv = run.v + j, s = mod(cv, NV) * NU + mod(cu, NU); P.cu[s] = cu; P.cv[s] = cv; P.fresh[s] = on; } }
  function work(species, all) {
    const P = pics[1 - at], keep = renderer.getRenderTarget(), auto = renderer.autoClear;
    renderer.autoClear = false;
    for (;;) {
      if (turn === 0) {
        while (next(1, N)) {
          from.min.set(mod(run.u, NU) * PX, mod(run.v, NV) * PX); from.max.set(from.min.x + run.nu * PX, from.min.y + run.nv * PX); to.copy(from.min);
          renderer.copyTextureToTexture(pics[at].rt.texture, P.rt.texture, from, to);
          noted(P, 1);
        }
        turn = 1;
      } else if (next(2, all ? N : MOST)) { noted(P, 1); drawCells(species, run.u, run.v, run.nu, run.nv); }      // (noted before it is drawn: what comes meanwhile makes it stale again)
      else {
        P.rt.scissorTest = false; P.rt.viewport.set(0, 0, NU * PX, NV * PX);
        P.rt.texture.mipmapsAutoUpdate = true;
        renderer.setRenderTarget(P.rt); renderer.render(empty, eye);     // (nothing drawn: three.js makes the smaller copies as it ends)
        P.rt.texture.mipmapsAutoUpdate = false;
        P.wu = pu; P.wv = pv; P.full = true;
        at = 1 - at; rest = REST; turn = -1;
        break;
      }
      if (!all) break;
    }
    renderer.setRenderTarget(keep); renderer.autoClear = auto;
  }

  // the sun moved (SUN HEIGHT): everything lies elsewhere
  function sunNow() {
    S.copy(sunOffset).normalize();
    cosEl = Math.hypot(S.x, S.z);
    const hx = S.x / cosEl, hz = S.z / cosEl;
    U.set(hz, 0, -hx); V.set(-hx * S.y, cosEl, -hz * S.y);
    toSun = Math.atan2(hx, hz);
    GAPS.u.value.set(U.x, 0, U.z, 0).divideScalar(GAP_TILE); GAPS.v.value.set(V.x, V.y, V.z, 0).divideScalar(GAP_TILE);
    squares.clear(); for (const q of blocks.values()) dropHouses(q); blocks.clear();
    for (const p of pics) { p.fresh.fill(0); p.full = false; }
    wu = wv = base = NONE; turn = -1; rest = 0;
  }

  return {
    pictures: () => pics.map((p) => p.rt.texture), get drawn() { return drawn; }, get trees() { return squares; }, get blocks() { return blocks; },
    // x, z: the car's place, y the ground's height there; live: somebody drives and sees the road
    update(x, y, z, live, now) {
      const species = kit()?.casts;
      if (!species) return;
      if (rest > 0) rest--;
      const stood = sunOffset.x * 7.3 + sunOffset.y * 3.1 + sunOffset.z;
      if (stood !== sunWas) { sunWas = stood; sunNow(); }
      const a = x * U.x + z * U.z, b = x * V.x + y * V.y + z * V.z + 12;          // (12 m up: under the crowns, where the light is looked for)
      if (Math.abs(a / CELL - wu - NU / 2) > 0.6) wu = Math.round(a / CELL - NU / 2);
      if (Math.abs(b / CELL - wv - NV / 2) > 0.6) wv = Math.round(b / CELL - NV / 2);
      if (Math.abs(y - base) > STEP - 2) base = Math.round(y / STEP) * STEP;
      if (now - looked > (live ? 100 : 250)) { looked = now; look(species, live, now); }
      // (while nobody looks at the road all of it is drawn at once, but at most two or three times a second: the squares come in one after another)
      if (turn < 0 && (live ? !rest : now - begun > 400) && plan()) { turn = 0; begun = now; }
      if (turn >= 0) work(species, !live);
      put(a, b, y, now);
    },
  };
  function covers(a, b) { const p = pics[at]; return p.full && a > (p.wu + 1) * CELL && a < (p.wu + NU - 1) * CELL && b > (p.wv + 1) * CELL && b < (p.wv + NV - 1) * CELL; }
  // what is read of the picture: as far round the car as it reaches on its way through a cell, inside what is drawn; it comes in over a second
  function put(a, b, y, now) {
    const p = pics[at], hu = (NU / 2 - 1) * CELL, hv = (NV / 2 - 1) * CELL, on = covers(a, b);
    ramp = on ? Math.min(1, ramp + Math.min(100, now - last) / 900) : 0; last = now;
    CANOPY.strength = ramp * STRENGTH; CANOPY.tex = p.rt.texture; CANOPY.base = p.base; CANOPY.ground = y;
    if (!on) { TREE_SHADE.h.value.z = 0; return; }
    const a0 = Math.max(a - hu, p.wu * CELL), a1 = Math.min(a + hu, (p.wu + NU) * CELL), b0 = Math.max(b - hv, p.wv * CELL), b1 = Math.min(b + hv, (p.wv + NV) * CELL);
    const ou = CANOPY.offU = -Math.floor(p.wu / NU), ov = CANOPY.offV = -Math.floor(p.wv / NV), W = NU * CELL, H = NV * CELL;
    CANOPY.box.set((a0 + a1) / 2 / W + ou, (b0 + b1) / 2 / H + ov, 2 * W / (a1 - a0), 2 * H / (b1 - b0));
    TREE_SHADE.tex.value = p.rt.texture;
    TREE_SHADE.u.value.set(U.x / W, 0, U.z / W, ou); TREE_SHADE.v.value.set(V.x / H, V.y / H, V.z / H, ov);
    TREE_SHADE.h.value.set(1 / SPAN, (UNDER - p.base) / SPAN, CANOPY.strength, Math.log2(1 / CANOPY.texel));
    TREE_SHADE.box.value.copy(CANOPY.box);
  }
}
