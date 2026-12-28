// What a tree throws on the ground: its own picture as the sun sees it, twigs, leaves and the small gaps between them, taken once from
// eight sides of the tree and drawn into the sun's shadow by one upright sheet (two triangles) that faces the sun. The picture is
// taken along the sun's own way onto that sheet, so what falls on the ground is what the whole crown would throw there, light through
// its holes with it. (Before, the flat side view of a tree that knows nothing of the sun's height: src/world/realtrees.js snapshot.)
import * as THREE from 'three';
import { clearFill } from '../world/impostor.js';
import { CUT } from './skin.js';
import { SUN } from './light.js';
import { NEW_RAYS, LEAF_EDGE } from '../city.js';
import { GAP_TILE, GAPS, gapsReady } from '../rays/gaps.js';
import { LEAF_M, LEAF_LAYER, LEAF_PILE, LEAF_DOTS, LEAF_FLAT } from '../world/leafedge.js';

export const SIDES = 8;
export const LOW = -0.35, HIGH = 1.40;        // the sheet's foot and top over the ground, in the tree's heights
const cell = (k) => [(k % 4) / 4, (k >> 2) / 2];

// The sheet cut to the crown (28 Dec 2026, Martin, of ten ideas for smoothness; `?sheetcut=0` the whole oblong): over half of an oblong was air above, below and at the
// corners of the tree, asked dot by dot in the heaviest part of the sun's shadow, four fifths of a redraw in a town with trees. It is the outline round all eight
// sides now, worked out from the tree's own corners: twelve straight cuts, a little outside every one of them, so no dot of the shade is lost.
const SHEET_CUT = !/[?&]sheetcut=0/.test(typeof location === 'undefined' ? '' : location.search);
const WAYS = 12, ROOM = 0.02;          // (the cuts; and how far outside the outermost corner each lies, in shares of the sheet: the picture's coarse copies reach that far over)
// pos: the tree's corners; big, half, slope: as `make` below reads them. The outline in the sheet's own shares, 0 to 1 each way: [x, y, x, y, ...]
export function outline(pos, big, half, slope) {
  const far = new Float64Array(WAYS).fill(-Infinity), cx = [], cy = [];
  for (let w = 0; w < WAYS; w++) { cx.push(Math.cos(w / WAYS * Math.PI * 2)); cy.push(Math.sin(w / WAYS * Math.PI * 2)); }
  for (let k = 0; k < SIDES; k++) {
    const s = Math.sin(k / SIDES * Math.PI * 2), c = Math.cos(k / SIDES * Math.PI * 2);
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) * big, y = pos.getY(i) * big, z = pos.getZ(i) * big;
      const u = (x * c + z * s) / half * 0.5, v = (y - (z * c - x * s) * slope - LOW) / (HIGH - LOW) - 0.5;
      for (let w = 0; w < WAYS; w++) { const d = u * cx[w] + v * cy[w]; if (d > far[w]) far[w] = d; }
    }
  }
  // (the whole sheet, cut by each of them in turn)
  let ring = [-0.5, -0.5, 0.5, -0.5, 0.5, 0.5, -0.5, 0.5];
  for (let w = 0; w < WAYS; w++) {
    const out = [], n = ring.length / 2, reach = far[w] + ROOM;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, ax = ring[i * 2], ay = ring[i * 2 + 1], bx = ring[j * 2], by = ring[j * 2 + 1];
      const a = reach - ax * cx[w] - ay * cy[w], b = reach - bx * cx[w] - by * cy[w];
      if (a >= 0) out.push(ax, ay);
      if ((a >= 0) !== (b >= 0)) { const t = a / (a - b); out.push(ax + (bx - ax) * t, ay + (by - ay) * t); }
    }
    ring = out;
  }
  return ring.map((v) => v + 0.5);
}

const WHOLE = [0, 0, 1, 0, 1, 1, 0, 1];
export function shadeGeometry(half, ring = WHOLE, into = new THREE.BufferGeometry()) {
  const n = ring.length / 2, at = [], up = [], uv = [], order = [];
  for (let i = 0; i < n; i++) {
    const u = ring[i * 2], v = ring[i * 2 + 1];
    at.push((u * 2 - 1) * half, LOW + (HIGH - LOW) * v, 0); up.push(0, 0, 1);
    uv.push(u * 0.25, v * 0.5);                                       // (the first side's; the rest by the copy: depth below)
    if (i > 1) order.push(0, i - 1, i);
  }
  into.setAttribute('position', new THREE.Float32BufferAttribute(at, 3));
  into.setAttribute('normal', new THREE.Float32BufferAttribute(up, 3));
  into.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  into.setIndex(order);
  into.userData.half = half;
  return into;
}

const slopeOf = (wide) => SUN.value.y / Math.max(0.05, Math.hypot(SUN.value.x, SUN.value.z)) * wide;
export function shadeMaker(renderer, px) {
  const W = px * 4, H = px * 2, work = new THREE.WebGLRenderTarget(W * 2, H * 2, { depthBuffer: false, format: THREE.RedFormat, generateMipmaps: false });
  // (painted: a tree of src/world/realtrees.js, whose corners say less. The left half of its one picture is leaves, cut out by their cover)
  const reader = (painted) => new THREE.ShaderMaterial({
    uniforms: { tA: { value: null }, uBig: { value: 1 }, uTurn: { value: new THREE.Vector2(0, 1) }, uSlope: { value: 0.5 }, uHalf: { value: 0.6 }, uSize: { value: new THREE.Vector2(10, 20) }, uThin: { value: 1 } }, side: THREE.DoubleSide, depthTest: false, depthWrite: false,
    vertexShader: `${painted ? '' : 'attribute vec4 lb; '}uniform float uBig, uSlope, uHalf; uniform vec2 uTurn; uniform vec2 uSize; varying vec2 vPic; varying float vLeaf; varying vec2 vOn;
      void main() {
        vec3 p = position * uBig; p.xz = vec2(p.x * uTurn.y + p.z * uTurn.x, p.z * uTurn.y - p.x * uTurn.x);
        ${painted ? 'vPic = uv; vLeaf = 1.0 - step(0.5, uv.x);' : 'vPic = vec2(uv.x, 1.0 - uv.y * 8.0); vLeaf = lb.z;'}
        // (along the sun's way onto the sheet z = 0: what stands towards the sun falls lower on it)
        vOn = vec2(p.x + uTurn.x * 0.37, p.y - p.z * uSlope) * uSize;
        gl_Position = vec4(p.x / uHalf, (p.y - p.z * uSlope - ${LOW.toFixed(3)}) / ${(HIGH - LOW).toFixed(3)} * 2.0 - 1.0, 0.0, 1.0);
      }`,
    // (and the flecks of sun: a crown has pinholes no picture of a spray holds, and each throws the sun's own round image,
    // which a low sun's way of 20 to 30 m through the air makes two hands wide.
    // They stand in groups, fewer where the crown is thick, at one place through all its leaves; never in the wood)
    fragmentShader: `uniform sampler2D tA; uniform float uThin; varying vec2 vPic; varying float vLeaf; varying vec2 vOn;
      float h1(vec2 p) { p = fract(p * vec2(0.1031, 0.1137)); p += dot(p, p.yx + 19.19); return fract(p.x * p.y * 43.7); }
      float wide(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1.0, 0.0)), f.x), mix(h1(i + vec2(0.0, 1.0)), h1(i + vec2(1.0)), f.x), f.y); }
      void main() {
        if (vLeaf > 0.5) {
          if (texture2D(tA, vPic).${painted ? 'a < 0.4' : `r < ${CUT.toFixed(4)}`}) discard;
          float thin = uThin * (1.5 * wide(vOn / 2.6 + 9.0) * wide(vOn / 1.1 + 31.0) + 0.12);
          for (int k = 0; k < 3; k++) {                          // (three sizes, each on a net turned its own way, or they stood in rows)
            float K = float(k), a = 0.4 + K * 1.13; vec2 g = mat2(cos(a), -sin(a), sin(a), cos(a)) * vOn / (0.58 + 0.30 * K) + K * 5.3, c = floor(g);
            vec2 m = vec2(h1(c + 3.7), h1(c + 41.3)) * 0.8 + 0.1; float r = thin - h1(c + 17.9) * (1.0 + 0.5 * K);
            if (r > 0.0 && length(g - c - m) < 0.10 + 0.24 * h1(c + 71.0)) discard;
          }
        }
        gl_FragColor = vec4(1.0);
      }`,
  });
  const down = new THREE.ShaderMaterial({ uniforms: { t: { value: work.texture } }, depthTest: false, depthWrite: false, vertexShader: 'void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'uniform sampler2D t; void main() { ivec2 o = ivec2(gl_FragCoord.xy) * 2; gl_FragColor = vec4((texelFetch(t, o, 0) + texelFetch(t, o + ivec2(1, 0), 0) + texelFetch(t, o + ivec2(0, 1), 0) + texelFetch(t, o + ivec2(1, 1), 0)).r * 0.25, 0.0, 0.0, 1.0); }' });
  const mats = [], scene = new THREE.Scene(), mesh = new THREE.Mesh(), eye = new THREE.Camera(), flat = new THREE.Scene(), quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), down);
  mesh.frustumCulled = quad.frustumCulled = false; scene.add(mesh); flat.add(quad);
  return {
    // geo, pic: the tree and the picture its leaves are cut by; big: its corners' measure; half: half the sheet's width, in the tree's own; wide: a tree of
    // this kind's crown against its height, as it mostly is (the sun's slope in the unit tree goes by it); tall: how high such a tree stands (m); thin: how
    // much of the sun its crown lets through in flecks; painted: see `reader`. into: the picture to draw again
    make({ geo, pic, big = 1, half, wide, name, tall = 18, thin = 1, painted = false }, into) {
      const rt = into || new THREE.WebGLRenderTarget(W, H, { depthBuffer: false, format: THREE.RedFormat, type: THREE.UnsignedByteType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 2 });
      rt.texture.name = `${name}, as the sun sees it`;
      const keep = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear };
      const mat = (mats[+painted] ||= reader(painted)), U = mat.uniforms;
      U.tA.value = pic; U.uBig.value = big; U.uHalf.value = half; U.uSize.value.set(tall * wide, tall); U.uThin.value = thin; U.uSlope.value = slopeOf(wide);
      mesh.geometry = geo; mesh.material = mat; renderer.autoClear = false;
      renderer.setRenderTarget(work); work.scissorTest = false; renderer.state.setScissorTest(false); clearFill(renderer, new THREE.Color(0, 0, 0));
      work.scissorTest = true;
      for (let k = 0; k < SIDES; k++) {
        const [u, v] = cell(k), t = k / SIDES * Math.PI * 2; U.uTurn.value.set(Math.sin(t), Math.cos(t));
        work.viewport.set(u * W * 2, v * H * 2, px * 2, px * 2); work.scissor.set(u * W * 2 + 2, v * H * 2 + 2, px * 2 - 4, px * 2 - 4);
        renderer.setRenderTarget(work); renderer.render(scene, eye);
      }
      work.scissorTest = false; work.viewport.set(0, 0, W * 2, H * 2);
      renderer.setRenderTarget(rt); renderer.render(flat, eye);
      renderer.setRenderTarget(keep.target); renderer.setClearColor(keep.color, keep.alpha); renderer.autoClear = keep.auto;
      return rt;
    },
    dispose() { work.dispose(); for (const m of mats) m?.dispose(); down.dispose(); quad.geometry.dispose(); },
  };
}

// The shades of a page's trees: each kind's sheet with its picture, taken now and again whenever the sun is moved (SUN HEIGHT, a slider).
export function shadeSet(renderer, phone) {
  const px = phone ? 128 : 256, all = [], stood = SUN.value.clone();
  let maker = shadeMaker(renderer, px);
  return {
    // what: what `make` above is given, and `leaves`, which of the four kinds of leaf its shade ends in (src/world/leafedge.js). What throws the kind's shade, as src/world/scenery.js and src/rays/canopy.js ask for it
    add(what) {
      const rt = maker.make(what), map = rt.texture;
      const ring = () => (SHEET_CUT ? outline(what.geo.attributes.position, what.big || 1, what.half, slopeOf(what.wide)) : WHOLE), far = shadeGeometry(what.half, ring());
      all.push([what, rt, far, ring]);
      return { far, farMat: new THREE.MeshBasicMaterial({ map, alphaTest: 0.42, side: THREE.DoubleSide }), farDepth: shadeDepth(map, what.leaves), sides: SIDES, leaves: what.leaves || 0 };
    },
    done() { maker.dispose(); maker = null; },
    look() {
      if (SUN.value.distanceToSquared(stood) <= 1e-4) return;
      stood.copy(SUN.value);
      const m = shadeMaker(renderer, px);
      for (const [what, rt, far, ring] of all) { m.make(what, rt); if (SHEET_CUT) { far.dispose(); shadeGeometry(what.half, ring(), far); } }
      m.dispose();
    },
  };
}

// In the sun's shadow pass: which of the eight sides rides in the copy's own matrix (the figure under its first column, 0 in any other
// matrix: src/world/scenery.js puts it there). One program for all kinds.
// (and where the rays come through the crowns, NEW_RAYS: the gaps all crowns on one line of the sun have in common, src/rays/gaps.js, so the patch of
// sun a ray ends on is there in the sun's own shadow too)
// (and what the crown takes of the sun there, more or less, is leaves: LEAF_EDGE, src/world/leafedge.js. How much is half the sheet itself, which keeps the stem and the
// limbs, and half its own mean over some 30 cm across and twice that up, times what the gaps leave over an arm's length. What a dot of the shadow's picture then says is half the
// leaf that lies there and half a pattern of 4 x 4 dots, so the ground can tell how much there was: src/world/treeshade.js)
// (light, 26 Dec 2026, Martin: "any optimization can be done to decrease the cost on graphics card?". Most of a sheet is empty air, and all four pictures were read for each of its
// dots: the pass was 3.6 times what it was before there were leaves, 1.5 now. The sheet's own mean, one read, says first whether there is a crown at all, and the leaf is read only
// where it decides. Each read says its mipmap level itself: inside a branch no other is sure, and Windows takes one that does not out of the branch and does it for every dot. The
// gaps' picture is always drawn larger than it is there, so that one's is 0; 1.4 and 0.8 are what the sheets' slanted reads came to, within 0.3 of 255 on the ground)
const LEAFY = /* glsl */ `
  float lm = log2(float(textureSize(map, 0).x) * max(length(dFdx(vMapUv)), length(dFdy(vMapUv))));
  float lz = log2(fwidth(vGap.x) * ${(GAP_TILE / LEAF_M).toFixed(1)} * float(textureSize(tLeaves, 0).x));
  float lb = textureLod(map, vMapUv, lm + 1.4).r;
  diffuseColor.a = 0.0;
  if (lb > 0.02) {
    vec2 lp = floor(gl_FragCoord.xy), lq = floor(lp * 0.5);
    float ld = fract(lp.x * 0.5 + lp.y * lp.y * 0.75) + 0.25 * fract(lq.x * 0.5 + lq.y * lq.y * 0.75) + 0.03125;
    float lc = (0.45 * textureLod(map, vMapUv, lm - 0.8).r + 0.55 * lb) * textureLod(tGaps, vGap, 0.0).g - ${LEAF_DOTS.toFixed(2)} * ld;
    if (lc > 0.0 && lc > ${(1 - LEAF_DOTS).toFixed(2)} * dot(textureLod(tLeaves, vec3(vGap * vec2(${(GAP_TILE / LEAF_M).toFixed(1)}, ${(GAP_TILE / LEAF_M * LEAF_FLAT).toFixed(1)}), ${LEAF_LAYER}.0), lz), uLeaves)) diffuseColor.a = 1.0;
  }`;
export function shadeDepth(texture, leaves = 0) {
  const mat = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: texture, alphaTest: 0.42, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    if (NEW_RAYS) {
      gapsReady();
      Object.assign(sh.uniforms, { tGaps: GAPS.tex, uGapU: GAPS.u, uGapV: GAPS.v });
      sh.vertexShader = `uniform vec4 uGapU, uGapV; varying vec2 vGap;\n${sh.vertexShader}`;
      sh.fragmentShader = `uniform sampler2D tGaps; varying vec2 vGap;\n${LEAF_EDGE ? 'uniform mediump sampler2DArray tLeaves; uniform vec4 uLeaves;\n' : ''}${sh.fragmentShader}`;
      // (a Vector4 begins at 0, 0, 0, 1: the fourth kind's leaves lie over every other's. Seen on 26 Dec 2026, after the look was picked with it, so it stays)
      if (LEAF_EDGE) Object.assign(sh.uniforms, { tLeaves: LEAF_PILE, uLeaves: { value: new THREE.Vector4(0, 0, 0, 1).setComponent(leaves, 1) } });
    }
    sh.vertexShader = sh.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      #ifdef USE_INSTANCING
        { float k = floor(instanceMatrix[0].w + 0.5); vMapUv += vec2(mod(k, 4.0) * 0.25, floor(k * 0.25) * 0.5); }
      #endif`)
      .replace('#include <project_vertex>', `vec4 mvPosition = vec4(transformed, 1.0);
      #ifdef USE_INSTANCING
        mvPosition = vec4((instanceMatrix * mvPosition).xyz, 1.0);
      #endif${NEW_RAYS ? `
      { vec4 gp = modelMatrix * mvPosition; vGap = vec2(dot(uGapU, gp), dot(uGapV, gp)); }` : ''}
      mvPosition = modelViewMatrix * mvPosition; gl_Position = projectionMatrix * mvPosition;`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', LEAF_EDGE ? LEAFY : NEW_RAYS ? 'diffuseColor.a = texture2D(tGaps, vGap).r < 0.5 ? 0.0 : texture2D(map, vMapUv).r;' : 'diffuseColor.a = texture2D(map, vMapUv).r;');
  };
  mat.customProgramCacheKey = () => (NEW_RAYS ? 'leaftree-shade-gaps' : 'leaftree-shade');
  return mat;
}
