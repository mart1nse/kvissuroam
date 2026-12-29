// A kind's far form: its near one looked at from 8 x 8 ways over the upper half of a sphere, taken once behind the first bar, and a far
// tree one quad that shows the views nearest the way the camera sees it, blended (src/world/impostor.js has the way of it). What is
// kept is not the tree's colour in a light but what the light needs: a picture of two channels (cover; what is there, wood or a leaf,
// and how light) and one of half the size with how much of the sun reaches each spot from four sides. So a far crown is coloured and
// lit by the same lines as the near one (light.js), on the right side for wherever the sun and the camera are, and a view is sharper
// than before in the same memory: 128 px of a tree for 96, some 4 MB a kind on a computer's card, 1 on a phone's. A narrow kind's views
// are tall ones, 64 by 256: in square ones a far spruce was smeared up and down into a pole, sharp where nobody could see it.
//
// All kinds are drawn in one go: each kind's views are a layer of the same two pictures, its figures a row of two lists, and a far
// tree says which kind it is (PK_KINDS in src/world/packcopies.js). So a map square's far trees are one piece; a piece a kind was up
// to 15 a square and some 40 of a frame's 200 to 400, each a drawing for the page to prepare (24 Dec 2026).
import * as THREE from 'three';
import { clearFill } from '../world/impostor.js';
import { DIS_VERT, DIS_FRAG_FAR, dis3, FAR3_M } from '../world/treefade.js';
import { LIGHT_VERT, CAST, lightFrag, LIGHT_FN, LIGHT_END, LIGHT_FOG, lookOf, figuresOf } from './light.js';
import { leafGrain } from './grain.js';
import { sheetHull } from './hull.js';
import { TIER_GLSL, TIER_VERT, CUT, EDGE_ON, BOW } from './skin.js';
import { WINDY, WIND, WIND_GLSL } from '../world/wind.js';

const N = 8, CY = 0.52, TIER3 = [1.0, 45], f = (x) => x.toFixed(4);
function frameDir(i, j) {
  const u = (i / (N - 1)) * 2 - 1, v = (j / (N - 1)) * 2 - 1, x = (u + v) / 2, z = (u - v) / 2;
  return new THREE.Vector3(x, Math.max(0, 1 - Math.abs(x) - Math.abs(z)), z).normalize();
}
// (a leaf's place on the one scale the far picture keeps: 0 to 0.15 wood, 0.2 to 1 leaves, how young it is and how much light it
// stands in told together; `apart` below reads it back)
const KEEP = `float keepOf(float tone, float l) {
    float t = clamp((tone - 0.2) / 0.6, 0.0, 1.0), leaf = smoothstep(0.12, 0.20, tone);
    return mix(tone / 0.12 * 0.13, 0.2 + 0.8 * clamp(0.42 * t + 0.62 * l - 0.08, 0.0, 1.0), leaf);
  }`;
const APART = `void apart(float k, out float tone, out float l) {
    float s = clamp((k - 0.2) / 0.8, 0.0, 1.0), leaf = smoothstep(0.13, 0.22, k);
    tone = mix(clamp(k / 0.13, 0.0, 1.0) * 0.12, 0.2 + 0.6 * clamp(0.22 + 0.62 * s, 0.0, 1.0), leaf);
    l = mix(0.85, 0.22 + 1.18 * s, leaf);
  }`;
// (a kind in bloom, kinds.js: its leaves keep to 0.76 of that scale and its flowers have the top of it, or a far chestnut's candles were young leaves. Lines a page has only with such a kind)
const KEEP_BLOOM = `float keepBloom(float tone, float l) { float k = keepOf(tone, l); return mix(k < 0.2 ? k : 0.2 + (k - 0.2) * 0.7, 1.0, smoothstep(0.86, 0.92, tone)); }`;
const APART_BLOOM = `void apartBloom(float k, out float tone, out float l) {
    float fl = smoothstep(0.78, 0.88, k); apart(k < 0.2 ? k : min(1.0, 0.2 + (k - 0.2) / 0.7), tone, l); tone = mix(tone, 0.96, fl); l = mix(l, 1.25, fl);
  }`;
const LOOKS = `
  attribute vec4 la; attribute vec4 lb; uniform float uBig; varying vec2 vPic; varying float vLeaf; varying vec4 vLa; varying float vSky; varying vec3 vSee;
  void main() { vPic = vec2(uv.x, 1.0 - uv.y * 8.0); vLeaf = lb.z; vLa = la; vSky = lb.y; vec4 m = modelViewMatrix * vec4(position * uBig, 1.0); vSee = m.xyz; gl_Position = projectionMatrix * m; }`;
const HEAD = `${EDGE_ON}
  uniform sampler2D tA; uniform sampler2D tB; varying vec2 vPic; varying float vLeaf; varying vec4 vLa; varying float vSky; varying vec3 vSee;
  float coverAt() { return vLeaf > 0.5 ? texture2D(tA, vPic).r * edgeOn(cross(dFdx(vSee), dFdy(vSee)), vec3(0.0, 0.0, 1.0)) : 1.0; }`;
const target = (side, layers, format, name) => {
  const rt = new THREE.WebGLArrayRenderTarget(side, side, layers, { depthBuffer: false, format, type: THREE.UnsignedByteType, generateMipmaps: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter });
  rt.texture.name = name; return rt;
};

// A view is a square's worth of pixels, tall for a kind under half as wide as it is high; a layer holds 8 by 8 square ones, or the
// tall ones 16 across and 4 up. What a tree's program is told of its kind in one number: its layer, 32 times its row among the figures,
// TALL, and BLOOM for a kind in flower
const TALL = 1024, BLOOM = 2048, slim = (half) => half < 0.27, cellOf = (i, j, tall) => (tall ? [i + N * (j & 1), j >> 1] : [i, j]);
// the drawing of the views of `many` kinds: a big working picture, shared, twice as fine as what is kept
export function viewMaker(renderer, px, many) {
  const S = N * px, a = target(S, many, THREE.RGFormat, 'far trees: views'), b = target(S / 2, many, THREE.RGBAFormat, "far trees: views' light");
  const work = new THREE.WebGLRenderTarget(S * 2, S * 2, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), kinds = [], forms = [], hulls = []; let flowers = false;
  // (a kept pixel is the mean of the drawn ones a leaf or wood stands in, and clear air takes the nearest ones' figures: whatever mixes
  // at a crown's rim later is leaf with leaf, or every crown had a dark or a pale line round it. `solo`: the first figure is the cover)
  const down = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, n: { value: 2 }, solo: { value: 1 } }, depthTest: false, depthWrite: false,
    vertexShader: 'void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: `uniform sampler2D t; uniform int n, solo;
      vec4 at(ivec2 o, out float c) { vec4 s = vec4(0.0); c = 0.0; for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { vec4 q = texelFetch(t, o + ivec2(i, j), 0); if (dot(q, vec4(1.0)) > 0.002) { s += q; c += 1.0; } } return s / max(c, 1.0); }
      void main() {
        ivec2 o = ivec2(gl_FragCoord.xy) * n; float c, w = 0.0; vec4 s = at(o, c); float cover = c / float(n * n);
        if (c == 0.0) { s = vec4(0.0); for (int r = 1; r < 4 && w == 0.0; r++) for (int j = -r; j <= r; j++) for (int i = -r; i <= r; i++) { float k; vec4 q = at(o + ivec2(i, j) * n, k); s += q * k; w += k; } s = w > 0.0 ? s / w : vec4(0.6); }
        gl_FragColor = solo > 0 ? vec4(cover, s.g, 0.0, 1.0) : s;
      }` });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), down), flat = new THREE.Scene(), eye = new THREE.Camera(); quad.frustumCulled = false; flat.add(quad);
  const uni = () => ({ tA: { value: null }, tB: { value: null }, uBig: { value: 1 }, uEdge: { value: 0.34 }, uBloom: { value: 0 } });
  const what = new THREE.ShaderMaterial({ uniforms: uni(), side: THREE.DoubleSide, vertexShader: LOOKS,
    fragmentShader: `${HEAD} ${KEEP} ${KEEP_BLOOM} uniform float uBloom; void main() { if (coverAt() < ${f(CUT)}) discard; float l = texture2D(tA, vPic).g; l = min(1.0, l * l * 1.42) * mix(0.62, 1.0, vSky); float t = vLeaf > 0.5 ? texture2D(tB, vPic).r : min(texture2D(tB, vPic).r, 0.12); gl_FragColor = vec4(1.0, uBloom > 0.5 ? keepBloom(t, l) : keepOf(t, l), 0.0, 1.0); }` });
  const shade = new THREE.ShaderMaterial({ uniforms: uni(), side: THREE.DoubleSide, vertexShader: LOOKS,
    fragmentShader: `${HEAD} void main() { if (coverAt() < ${f(CUT)}) discard; gl_FragColor = vLa; }` });
  const scene = new THREE.Scene(), mesh = new THREE.Mesh(new THREE.BufferGeometry(), what), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10), C = new THREE.Vector3(0, CY, 0), none = new THREE.Color(0, 0, 0);
  mesh.frustumCulled = false; scene.add(mesh);
  return {
    // geo, pics: the kind's near form; half: how far its crown reaches from the stem (its unit tree). -> its layer
    make(kind, geo, pics, big, half) {
      const no = forms.length, tall = slim(half), pw = tall ? px / 2 : px, ph = tall ? px * 2 : px;
      let row = kinds.findIndex((k) => k.leaf === kind.leaf); if (row < 0) row = kinds.push(kind) - 1;      // (an open form has its kind's figures)
      forms.push([half, ...kind.grain, no + 32 * row + (tall ? TALL : 0) + (kind.bloom ? BLOOM : 0)]); flowers ||= !!kind.bloom;
      hulls.push(sheetHull(geo, big, half));
      a.texture.generateMipmaps = b.texture.generateMipmaps = no === many - 1;      // (the smaller copies of all layers, once the last is drawn)
      const keep = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear };
      renderer.autoClear = false; mesh.geometry = geo;
      for (const [mat, dst, n] of [[what, a, 2], [shade, b, 4]]) {
        mesh.material = mat; mat.uniforms.tA.value = pics.a.value; mat.uniforms.tB.value = pics.b.value; mat.uniforms.uBig.value = big; mat.uniforms.uEdge.value = kind.edge; mat.uniforms.uBloom.value = kind.bloom ? 1 : 0;
        renderer.setRenderTarget(work); work.scissorTest = false; renderer.state.setScissorTest(false); clearFill(renderer, none);
        work.scissorTest = true;
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
          const d = frameDir(i, j), e = Math.asin(Math.min(1, d.y)), rh = (CY * Math.cos(e) + half * Math.sin(e)) * 1.05, rw = half * 1.05, [cx, cy] = cellOf(i, j, tall);
          const right = Math.abs(d.y) > 0.999 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(d).normalize(), p = pw * 2, t = ph * 2, m = 8;
          cam.left = -rw; cam.right = rw; cam.top = rh; cam.bottom = -rh; cam.updateProjectionMatrix();
          cam.position.copy(C).addScaledVector(d, 5); cam.up.copy(d.clone().cross(right)); cam.lookAt(C); cam.updateMatrixWorld();
          work.viewport.set(cx * p + m, cy * t + m, p - 2 * m, t - 2 * m); work.scissor.set(cx * p, cy * t, p, t);
          renderer.setRenderTarget(work); renderer.render(scene, cam);
        }
        work.scissorTest = false; work.viewport.set(0, 0, S * 2, S * 2);
        down.uniforms.t.value = work.texture; down.uniforms.n.value = n; down.uniforms.solo.value = mat === what ? 1 : 0;
        renderer.setRenderTarget(dst, no); renderer.render(flat, eye);
      }
      renderer.setRenderTarget(keep.target); renderer.setClearColor(keep.color, keep.alpha); renderer.autoClear = keep.auto;
      return no;
    },
    // what the far trees are drawn from, once all are made; the working picture goes
    done() {
      work.dispose(); down.dispose(); what.dispose(); shade.dispose(); quad.geometry.dispose();
      return { a: a.texture, b: b.texture, px, forms: new Float32Array(forms.flat()), hulls: new Float32Array(hulls.flat()), many, figures: figuresOf(kinds), rows: kinds.length, flowers };
    },
  };
}

// What a far tree hands from its corners to its pixels is packed: a phone's card may have room for 15 such values and no more, three.js takes six of
// them, and the eleven these once were would have been the most of any program in the game (25 Dec 2026). vIn: where this point lies in the first
// and the second view, vIn2: in the third, and the shares of the first two (the third has the rest); vAt: its place in the leaves' grain, and which
// cells of the sheet the first two views are (16 a row); vOwn2: the tree's own number and the point in the tree; vSide: the sun's way
// along the tree's two level axes (its part from above is the rest), the third view's cell, and what the tree is told of its kind.
const HANDED = 'varying vec4 vIn; varying vec4 vIn2; varying vec4 vAt; varying vec4 vOwn2; varying vec4 vSide; varying vec2 vDis;';
// v: what `done` gave. The far trees of the map, each there past its near form's distance, of the kind it says; or, one: the layer of the
// only kind such a piece holds, at every distance (young trees in a wood)
export function viewsMaterial(v, shared, one = -1) {
  const lod = one < 0, side = f(N * v.px), mat = new THREE.MeshLambertMaterial({ alphaTest: 0.42, side: THREE.DoubleSide });
  if (lod) mat.defines = { PK_KINDS: 1 };
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, lookOf(), { tA: { value: v.a }, tB: { value: v.b }, uLod: shared.uLod, uForms: { value: v.forms }, uHulls: { value: v.hulls }, uKinds: { value: v.figures }, uOne: { value: one }, tGrain: { value: leafGrain() } });
    if (WINDY) sh.uniforms.uWind = WIND;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
  uniform float uLod, uOne; uniform vec4 uForms[${v.many}], uHulls[${v.many}]; float crown;
  ${HANDED}
  const float IN_ = ${f(N)};
  ${LIGHT_VERT}${WINDY ? WIND_GLSL + BOW : ''}
  vec3 octDir(vec2 cell) { vec2 q = cell / (IN_ - 1.0) * 2.0 - 1.0; vec3 d = vec3((q.x + q.y) * 0.5, 0.0, (q.x - q.y) * 0.5); d.y = max(0.0, 1.0 - abs(d.x) - abs(d.z)); return normalize(d); }
  float cellAt(vec2 c, float word) { return ${v.flowers ? `mod(word, ${f(BLOOM)})` : 'word'} < ${f(TALL)} ? c.x + 16.0 * c.y : c.x + IN_ * mod(c.y, 2.0) + 16.0 * floor(c.y * 0.5); }
  vec2 inView(vec2 cell, vec3 p) {
    vec3 d = octDir(cell), rg = abs(d.y) > 0.999 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), d)), uv = cross(d, rg);
    float e = asin(clamp(d.y, 0.0, 1.0));
    return vec2(dot(p, rg) / (crown * 1.05), dot(p, uv) / ((${f(CY)} * cos(e) + crown * sin(e)) * 1.05));
  }`)
      .replace('#include <color_vertex>', TIER_VERT)
      .replace('#include <project_vertex>', `
  mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = M * instanceMatrix;
  #endif
  int no = int(${lod ? 'pkKind' : 'uOne'} + 0.5); vec4 form = uForms[no], hull = uHulls[no]; crown = form.x;
  mat3 Ai = inverse(mat3(M));
  vec3 root = M[3].xyz;
  const vec3 C = vec3(0.0, ${f(CY)}, 0.0);
  vec3 d = normalize(Ai * (cameraPosition - root) - C);                 // the way to the camera in the tree's own frame
  d.y = max(d.y, 0.0); d = normalize(d);
  vec3 a = d / (abs(d.x) + abs(d.y) + abs(d.z));
  vec2 g = clamp((vec2(a.x + a.z, a.x - a.z) * 0.5 + 0.5) * (IN_ - 1.0), 0.0, IN_ - 1.0), b0 = min(floor(g), IN_ - 2.0), fr = g - b0;
  vec2 c0, c1 = b0 + vec2(1.0, 0.0), c2 = b0 + vec2(0.0, 1.0); vec3 w;  // the three views round it, by their share
  if (fr.x + fr.y < 1.0) { c0 = b0; w = vec3(1.0 - fr.x - fr.y, fr.x, fr.y); } else { c0 = b0 + vec2(1.0); w = vec3(fr.x + fr.y - 1.0, 1.0 - fr.y, 1.0 - fr.x); }
  vec3 rgt = abs(d.y) > 0.999 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), d)), upv = cross(d, rgt);
  float e = asin(clamp(d.y, 0.0, 1.0)), rh = (C.y * cos(e) + crown * sin(e)) * 1.1, rw = crown * 1.1;
  // (the sheet cut close round the tree: foot, knee, top, hull.js; the whole of it for an eye above)
  vec2 at = vec2(position.x * mix(position.y < -0.5 ? hull.x : position.y > 0.5 ? hull.w : hull.y, 1.0, min(1.0, d.y * 8.0)), abs(position.y) > 0.5 ? position.y : hull.z);
  vec3 q = rgt * at.x * rw + upv * at.y * rh;
  // (the nearest leads, and one of under a twentieth is left out: an even blend of three is a blur, and each is two reads)
  w = w * w * w; w /= w.x + w.y + w.z; w = max(w - 0.05, 0.0); w /= w.x + w.y + w.z;
  vIn = vec4(inView(c0, q), inView(c1, q)); vIn2 = vec4(inView(c2, q), w.xy);
  vAt = vec4((vec2(at.x * rw * length(M[0].xyz), at.y * rh * length(M[1].xyz)) + root.xz * 0.37) * form.yz, cellAt(c0, form.w), cellAt(c1, form.w));
  vec4 wp = M * vec4(C + q, 1.0);${WINDY ? '\n  wp.xz += bowAt(root.xz, max(0.0, C.y + q.y), 0.11);      // (as its near form does: skin.js)' : ''}
  vec4 mvPosition = viewMatrix * wp;
  gl_Position = projectionMatrix * mvPosition;
  float own = ownOf(root), dCam = distance(root.xz, cameraPosition.xz); vOwn2 = vec4(own, C + q);
  vec3 sn = sunIn(M), sw = sn * sn; vSide = vec4(sn.x > 0.0 ? sw.x : -sw.x, sn.z > 0.0 ? sw.z : -sw.z, cellAt(c2, form.w), form.w);
  vNormal = normalize((viewMatrix * vec4(normalize(M * vec4(C + q, 0.0)).xyz + vec3(0.0, 0.25, 0.0), 0.0)).xyz);
  ${lod ? `${TIER_GLSL}${DIS_VERT}
  if (dCam < tL - tB) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
  if (tier > 2.5 && cameraPosition.y - root.y < 25.0 + 35.0 * fract(root.x * 0.371 + root.z * 0.713)) {
    float t3 = max(uLod * ${f(TIER3[0])}, ${f(TIER3[1])});
    if (dCam > t3 + ${f(FAR3_M)}) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
    ${dis3('t3')}
  }` : 'vDis = vec2(2.0, -1.0);'}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
  uniform highp sampler2DArray tA; uniform highp sampler2DArray tB; uniform sampler2D tGrain;
  ${HANDED}
  ${lightFrag(v.rows)} ${CAST} ${APART}${v.flowers ? ` ${APART_BLOOM}` : ''}
  vec2 viewPx; float viewLayer;
  vec3 sheet(float cell, vec2 l) {
    float no = floor(cell + 0.5), row = floor(no / 16.0);
    return vec3((vec2(no - 16.0 * row, row) * viewPx + 4.0 + (clamp(l, -1.0, 1.0) * 0.5 + 0.5) * (viewPx - 8.0)) / ${side}, viewLayer);
  }
  float inside(vec2 l) { return step(max(abs(l.x), abs(l.y)), 1.0); }`)
      .replace('#include <map_fragment>', `
  int tellsOf = int(vSide.w + 0.5), kindRow = (tellsOf >> 5) & 31; viewLayer = float(tellsOf & 31); viewPx = ${v.flowers ? `(tellsOf & ${TALL}) == 0` : `tellsOf < ${TALL}`} ? vec2(${f(v.px)}) : vec2(${f(v.px / 2)}, ${f(v.px * 2)});
  vec3 ua = sheet(vAt.z, vIn.xy), ub = sheet(vAt.w, vIn.zw), uc = sheet(vSide.z, vIn2.xy); vec2 tx = ua.xy * ${side}, gx = dFdx(tx), gy = dFdy(tx);
  float mip = min(2.0, max(0.0, 0.5 * log2(max(dot(gx, gx), dot(gy, gy)))));      // (no smaller copy than the third: past it the views mix)
  float third = 1.0 - vIn2.z - vIn2.w; if (third < 0.001) third = 0.0;      // (under a thousandth: the sum's rounding, no share)
  vec3 ww = vec3(vIn2.zw, third) * vec3(inside(vIn.xy), inside(vIn.zw), inside(vIn2.xy));
  vec2 k = vec2(0.0);
  if (ww.x > 0.0) k += ww.x * textureLod(tA, ua, mip).rg; if (ww.y > 0.0) k += ww.y * textureLod(tA, ub, mip).rg; if (ww.z > 0.0) k += ww.z * textureLod(tA, uc, mip).rg;
  vec2 leaf = texture2D(tGrain, vAt.xy).rg - 0.5;
  diffuseColor.a = k.x * (1.0 + fullOf(kindRow) * (0.2 + mip) + leaf.x * 1.1);      // (a thin top is under half of a small copy's pixel: more so on a needle tree)`)
      .replace('#include <color_fragment>', '')
      .replace('#include <alphatest_fragment>', `${lod ? DIS_FRAG_FAR : ''}#include <alphatest_fragment>
  {
    vec4 s = vec4(0.0); float wn = max(ww.x + ww.y + ww.z, 1e-4);
    if (ww.x > 0.0) s += ww.x * textureLod(tB, ua, max(0.0, mip - 1.0)); if (ww.y > 0.0) s += ww.y * textureLod(tB, ub, max(0.0, mip - 1.0)); if (ww.z > 0.0) s += ww.z * textureLod(tB, uc, max(0.0, mip - 1.0));
    s /= wn; vec4 q = s * s;
    // (a pixel at a crown's rim is a leaf and the clear air mixed: what is there reads as half a leaf's, not as a dark one's)
    float kk = k.y / wn, tone, l; ${v.flowers ? `if ((tellsOf & ${BLOOM}) != 0) apartBloom(kk, tone, l); else ` : ''}apart(kk, tone, l); kindIs(kindRow);
    float n = sin(vOwn2.y * 9.0 + vOwn2.x * 40.0) * sin(vOwn2.z * 11.0 + vOwn2.x * 17.0) + 0.5 * sin(vOwn2.w * 14.0 + vOwn2.z * 6.0);
    vec3 c = treeColour(tone, vOwn2.z, vOwn2.x, n * 0.67);
    #if defined(USE_COLOR_ALPHA) || defined(USE_COLOR) || defined(USE_INSTANCING_COLOR)
      c *= vColor.rgb;
    #endif
    diffuseColor.rgb = c * mix(vec3(1.0), castOf(vOwn2.x), tLeaf) * mix(l, 1.0, 0.18);
    diffuseColor.rgb *= mix(0.55, 0.76, tLeaf);      // (measured beside the near form: its small dark gaps are not in a view)
    float mean = dot(q, vec4(0.25)), sun = abs(vSide.x) * (vSide.x > 0.0 ? q.x : q.y) + abs(vSide.y) * (vSide.y > 0.0 ? q.z : q.w) + (1.0 - abs(vSide.x) - abs(vSide.y)) * mean;
    diffuseColor.rgb *= 1.0 + tLeaf * (0.9 * leaf.x + 0.6 * leaf.y);
    treeLit(sun, 0.16 + 0.9 * mean, clamp(kk * 0.9 + 0.02, 0.0, 1.0), 0.55 + 0.2 * mip);
  }`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n  normal = normalize(vNormal);')
      .replace('#include <lights_lambert_pars_fragment>', LIGHT_FN).replace('#include <lights_fragment_end>', LIGHT_END).replace('#include <fog_fragment>', LIGHT_FOG);
  };
  mat.customProgramCacheKey = () => `leafviews:${lod ? 'map' : 'young'}:${v.many}${v.flowers ? ':bloom' : ''}`;
  return mat;
}
export const viewsGeometry = () => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 0, 0, 1, 0, 0, -1, 1, 0, 1, 1, 0], 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0], 3));
  g.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4, 4, 3, 5]);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.5, 0), 1.2);
  return g;
};
