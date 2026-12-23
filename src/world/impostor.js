// Far trees lit from every side (Martin, 15 Dec 2026, the greenery proposal's option 4: "extra light, but extra
// realistic"; ?imp=0 the flat pictures as before). A species' leafy tree is photographed once at the page's start from
// 8 x 8 ways over the upper half of a sphere (a hemi-octahedral sheet of views) into a picture of its colour and a
// smaller one of its crown's normals. A far tree is then one quad turned to the camera that shows the three views
// nearest the way the camera looks at it, blended, and lit by the sun from the stored normals: it turns as the camera
// goes round it, keeps its shade on the side away from the sun and its body against the sky, where the flat picture
// was the same two crossed sheets from every side. Two triangles a tree, where the flat one had six.
// What it holds: per species a colour picture of 768 pixels and normals of 384 (about 4 MB on the card with their
// smaller copies), computers only. The shading the leafy tree gets in its own program by its height in the tree and
// the dark inside of a crown is baked into the colour.
import * as THREE from 'three';
import { DIS_VERT, DIS_FRAG_FAR, dis3, FAR3_M } from './treefade.js';

// Clear a render target to a colour with no cover. three.js's setClearColor(c, 0) premultiplies the colour by its alpha
// on a page drawn with premultiplied alpha, so the "fill" came out black, and every picture baked this way mixed black
// into its edges when it was read between texels or from a smaller copy: a dark outline round every flat tree (Martin,
// 17 Dec 2026: "some trees have fairly contrasty edges"). So the context's own clear, and three's cached clear forgotten.
export function clearFill(renderer, color) {
  const gl = renderer.getContext();
  renderer.state.buffers.depth.setMask(true); renderer.state.buffers.color.setMask(true);
  gl.clearColor(color.r, color.g, color.b, 0);
  gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT | gl.STENCIL_BUFFER_BIT);
  renderer.state.buffers.color.reset();
}

const N = 8;                         // views a side
const PX = 96;                       // pixels a view in the colour picture (the normals half of it)
const M_IN = 4;                      // px kept clear round each view (colour), so smaller copies do not mix views
const CY = 0.52;                     // the unit tree's middle, where the views look

function frameDir(i, j) {
  const u = (i / (N - 1)) * 2 - 1, v = (j / (N - 1)) * 2 - 1;
  const x = (u + v) / 2, z = (u - v) / 2, y = 1 - Math.abs(x) - Math.abs(z);
  return new THREE.Vector3(x, Math.max(0, y), z).normalize();
}

// the copy pass: what was drawn with a depth buffer into a picture that keeps none
let copyMat = null;
function copyInto(renderer, src, dst) {
  copyMat ||= new THREE.ShaderMaterial({
    uniforms: { t: { value: null } }, depthTest: false, depthWrite: false,
    vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    fragmentShader: 'uniform sampler2D t; varying vec2 vUv; void main() { gl_FragColor = texture2D(t, vUv); }',
  });
  copyMat.uniforms.t.value = src;
  const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), copyMat), sc = new THREE.Scene();
  q.frustumCulled = false; sc.add(q);
  renderer.setRenderTarget(dst);
  renderer.render(sc, new THREE.Camera());
  q.geometry.dispose();
}

// rich: the shading by height and the dark inside, as the leafy tree's program gives it (realtrees.js RICH)
export function bakeImpostor(renderer, geo, map, { halfW, fill, rich }) {
  const S = N * PX;
  const work = new THREE.WebGLRenderTarget(S, S, { depthBuffer: true });
  const mk = (s) => {
    const rt = new THREE.WebGLRenderTarget(s, s, { depthBuffer: false });
    rt.texture.minFilter = THREE.LinearMipmapLinearFilter; rt.texture.generateMipmaps = true;
    return rt;
  };
  const alb = mk(S), nor = mk(S / 2);
  const albMat = new THREE.MeshBasicMaterial({ map, vertexColors: true, alphaTest: 0.4, side: THREE.DoubleSide });
  // (rich: and the cover keeps how near each bough stood to the eye that took it, 0.5 the far side and 1 the near side,
  // as the flat picture's does: the far tree is shaded by it, so the hollows between boughs lie in shade)
  albMat.onBeforeCompile = (sh) => {
    if (rich) sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying float vNearness;')
      .replace('#include <color_vertex>', `#include <color_vertex>
      vColor.rgb *= mix(0.46, 1.0, smoothstep(0.1, 0.95, position.y)) * mix(1.0, mix(0.6, 1.0, smoothstep(0.06, 0.4, length(position.xz))), step(uv.x, 0.51));`)
      .replace('#include <project_vertex>', '#include <project_vertex>\n  vNearness = clamp(0.5 + (mvPosition.z + 5.0) / 1.3, 0.0, 1.0);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', rich ? '#include <common>\n  varying float vNearness;' : '#include <common>')
      .replace('#include <alphatest_fragment>', `#include <alphatest_fragment>\n diffuseColor.a = ${rich ? '0.5 + 0.5 * vNearness' : '1.0'};`);
  };
  albMat.customProgramCacheKey = () => `imp-alb:${rich}`;
  const norMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: map } }, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vUv; varying vec3 vN; void main() { vUv = uv; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'uniform sampler2D map; varying vec2 vUv; varying vec3 vN; void main() { if (texture2D(map, vUv).a < 0.4) discard; gl_FragColor = vec4(normalize(vN) * 0.5 + 0.5, 1.0); }',
  });
  const scene = new THREE.Scene(), mesh = new THREE.Mesh(geo, albMat);
  mesh.frustumCulled = false; scene.add(mesh);
  const keep = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear };
  renderer.autoClear = false;
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10), C = new THREE.Vector3(0, CY, 0);
  const fillC = new THREE.Color(fill[0] / 255, fill[1] / 255, fill[2] / 255).convertSRGBToLinear();
  for (const [dst, mat, clear] of [[alb, albMat, fillC], [nor, norMat, new THREE.Color(0.5, 1, 0.5)]]) {
    mesh.material = mat;
    renderer.setRenderTarget(work); work.scissorTest = false; renderer.state.setScissorTest(false); clearFill(renderer, clear);
    work.scissorTest = true;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const d = frameDir(i, j), e = Math.asin(Math.min(1, d.y));
      const rh = (CY * Math.cos(e) + halfW * Math.sin(e)) * 1.05, rw = halfW * 1.05;
      const right = Math.abs(d.y) > 0.999 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(d).normalize();
      cam.left = -rw; cam.right = rw; cam.top = rh; cam.bottom = -rh; cam.updateProjectionMatrix();
      cam.position.copy(C).addScaledVector(d, 5); cam.up.copy(d.clone().cross(right)); cam.lookAt(C); cam.updateMatrixWorld();
      work.viewport.set(i * PX + M_IN, j * PX + M_IN, PX - 2 * M_IN, PX - 2 * M_IN); work.scissor.set(i * PX, j * PX, PX, PX);
      renderer.setRenderTarget(work); renderer.render(scene, cam);
    }
    work.scissorTest = false; work.viewport.set(0, 0, S, S);
    copyInto(renderer, work.texture, dst);
  }
  renderer.setRenderTarget(keep.target); renderer.setClearColor(keep.color, keep.alpha); renderer.autoClear = keep.auto;
  albMat.dispose(); norMat.dispose(); work.dispose();
  return { alb: alb.texture, nor: nor.texture, halfW, rts: [alb, nor] };
}

// one quad, its corners at -1..1: the vertex program stands it up facing the camera
export const impostorGeometry = () => {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, -1, 1, 0, 1, 1, 0], 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 1, 1], 2));
  g.setIndex([0, 1, 2, 2, 1, 3]);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0.5, 0), 1.2);
  return g;
};

// The far trees' material, in place of the flat picture's: drawn only past the leafy distance (uLod, by the tree's
// depth in the wood as the flat one: TIER_NEAR), the deepest trees left out while the camera is low, as there.
export function impostorMaterial(imp, uniforms, { through, rich, lift = 1, tierNear: TIER_NEAR, tier3, tone = 1 }) {
  const mat = new THREE.MeshLambertMaterial({ alphaTest: 0.45, side: THREE.DoubleSide });   // (no colours of its own: the copies' tint is the instance colour)
  const f = (x) => x.toFixed(3);
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uImpTone = { value: tone }; sh.uniforms.tAlb = { value: imp.alb }; sh.uniforms.tNor = { value: imp.nor }; sh.uniforms.uLod = uniforms.uLod;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      uniform float uLod;
      varying vec2 vDis;
      varying vec3 vA; varying vec3 vB; varying vec3 vC;    // each view: its place in the sheet (xy, the cell) and weight
      varying vec2 vLa; varying vec2 vLb; varying vec2 vLc; // and where this point lies in it (-1..1)
      varying vec3 vN0; varying vec3 vN1; varying vec3 vN2;
      const float IN_ = ${f(N)};
      vec3 octDir(vec2 cell) {
        vec2 fuv = cell / (IN_ - 1.0) * 2.0 - 1.0;
        vec3 d = vec3((fuv.x + fuv.y) * 0.5, 0.0, (fuv.x - fuv.y) * 0.5);
        d.y = max(0.0, 1.0 - abs(d.x) - abs(d.z));
        return normalize(d);
      }
      vec2 inView(vec2 cell, vec3 p) {
        vec3 d = octDir(cell);
        vec3 rg = abs(d.y) > 0.999 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), d));
        vec3 uv = cross(d, rg);
        float e = asin(clamp(d.y, 0.0, 1.0));
        float rh = (${f(CY)} * cos(e) + ${f(imp.halfW)} * sin(e)) * 1.05, rw = ${f(imp.halfW)} * 1.05;
        return vec2(dot(p, rg) / rw, dot(p, uv) / rh);
      }`)
      .replace('#include <color_vertex>', `#include <color_vertex>
        float tier = 0.0;
        #ifdef USE_INSTANCING_COLOR
          tier = floor(instanceColor.r * 0.25);
          vColor.r *= (instanceColor.r - tier * 4.0) / max(instanceColor.r, 0.001);
        #endif`)
      .replace('#include <project_vertex>', `
        mat4 M = modelMatrix * instanceMatrix;
        mat3 Ai = inverse(mat3(M));
        vec3 root = M[3].xyz;
        const vec3 C = vec3(0.0, ${f(CY)}, 0.0);
        // the way to the camera in the tree's own frame (a unit tree, turned as it stands)
        vec3 d = normalize(Ai * (cameraPosition - root) - C);
        d.y = max(d.y, 0.0); d = normalize(d);
        vec3 a = d / (abs(d.x) + abs(d.y) + abs(d.z));
        vec2 g = clamp((vec2(a.x + a.z, a.x - a.z) * 0.5 + 0.5) * (IN_ - 1.0), 0.0, IN_ - 1.0);
        vec2 b0 = min(floor(g), IN_ - 2.0), fr = g - b0;
        // the three views round that way, by their share of it
        vec2 c0, c1 = b0 + vec2(1.0, 0.0), c2 = b0 + vec2(0.0, 1.0); vec3 w;
        if (fr.x + fr.y < 1.0) { c0 = b0; w = vec3(1.0 - fr.x - fr.y, fr.x, fr.y); }
        else { c0 = b0 + vec2(1.0); w = vec3(fr.x + fr.y - 1.0, 1.0 - fr.y, 1.0 - fr.x); }
        // the quad turned to the camera, big enough for any of them
        vec3 rgt = abs(d.y) > 0.999 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), d));
        vec3 upv = cross(d, rgt);
        float e = asin(clamp(d.y, 0.0, 1.0));
        float rh = (C.y * cos(e) + ${f(imp.halfW)} * sin(e)) * 1.1, rw = ${f(imp.halfW)} * 1.1;
        vec3 q = rgt * position.x * rw + upv * position.y * rh;
        // (the nearest view leads: an even blend of three views of the leaves is a blur of them)
        w = w * w * w; w /= w.x + w.y + w.z;
        // (a view of under a twentieth is left out, the others taking its share smoothly: mostly one or two are read, not three.
        // A far tree's reads were most of its cost, and the far trees 12 % of a frame at Rapla, on the software card 174 to 110 ms
        // of 1,350, 23 Dec 2026)
        w = max(w - 0.05, 0.0); w /= w.x + w.y + w.z;
        vA = vec3(c0, w.x); vB = vec3(c1, w.y); vC = vec3(c2, w.z);
        vLa = inView(c0, q); vLb = inView(c1, q); vLc = inView(c2, q);
        vec4 wp = M * vec4(C + q, 1.0);
        vec4 mvPosition = viewMatrix * wp;
        gl_Position = projectionMatrix * mvPosition;
        float dCam = distance(root.xz, cameraPosition.xz);
        float tierNear = tier < 0.5 ? 1.0 : tier < 1.5 ? ${f(TIER_NEAR[1])} : tier < 2.5 ? ${f(TIER_NEAR[2])} : ${f(TIER_NEAR[3])};
        ${DIS_VERT}
        // (only past the tree's own switch, less the band where both forms are drawn: treefade.js)
        if (dCam < tL - tB) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
        if (tier > 2.5 && cameraPosition.y - root.y < 25.0 + 35.0 * fract(root.x * 0.371 + root.z * 0.713)) {
          float t3 = max(uLod * ${f(tier3[0])}, ${f(tier3[1])});
          if (dCam > t3 + ${f(FAR3_M)}) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
          ${dis3('t3')}
        }
        ${rich ? `{
          // each tree its own strength and cast of green, as the leafy one (realtrees.js)
          float own = fract(sin(dot(floor(root.xz * 4.0), vec2(127.1, 311.7))) * 43758.5453), hue = fract(own * 7.31);
          vColor.rgb *= (0.74 + 0.3 * own) * mix(vec3(1.02, 0.97, 0.74), vec3(0.8, 0.95, 1.02), hue);
        }` : ''}
        mat3 nm = mat3(viewMatrix) * transpose(Ai);
        vN0 = nm[0]; vN1 = nm[1]; vN2 = nm[2];`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', DIS_FRAG_FAR + '#include <alphatest_fragment>').replace('#include <common>', `#include <common>
      varying vec2 vDis;
      uniform float uImpTone;
      uniform sampler2D tAlb; uniform sampler2D tNor;
      varying vec3 vA; varying vec3 vB; varying vec3 vC; varying vec2 vLa; varying vec2 vLb; varying vec2 vLc;
      varying vec3 vN0; varying vec3 vN1; varying vec3 vN2;
      vec2 sheetUv(vec2 cell, vec2 l) {
        return (cell * ${f(PX)} + ${f(M_IN)} + (clamp(l, -1.0, 1.0) * 0.5 + 0.5) * ${f(PX - 2 * M_IN)}) / ${f(N * PX)};
      }`)
      .replace('#include <map_fragment>', `
        vec2 ua = sheetUv(vA.xy, vLa), ub = sheetUv(vB.xy, vLb), uc = sheetUv(vC.xy, vLc);
        // (the smaller copies are read no further than the third: past it they would mix the views)
        vec2 tcI = ua * vec2(textureSize(tAlb, 0));
        vec2 gx = dFdx(tcI), gy = dFdy(tcI);
        float mipI = min(2.0, max(0.0, 0.5 * log2(max(dot(gx, gx), dot(gy, gy)))));
        // a view's point outside its frame has nothing there
        vec3 inside = vec3(step(max(abs(vLa.x), abs(vLa.y)), 1.0), step(max(abs(vLb.x), abs(vLb.y)), 1.0), step(max(abs(vLc.x), abs(vLc.y)), 1.0));
        vec4 sa = vec4(0.0), sb = vec4(0.0), sc = vec4(0.0);
        if (vA.z > 0.0) sa = textureLod(tAlb, ua, mipI);
        if (vB.z > 0.0) sb = textureLod(tAlb, ub, mipI);
        if (vC.z > 0.0) sc = textureLod(tAlb, uc, mipI);
        vec3 ww = vec3(vA.z, vB.z, vC.z) * inside * vec3(sa.a, sb.a, sc.a);
        float cover = vA.z * inside.x * sa.a + vB.z * inside.y * sb.a + vC.z * inside.z * sc.a;
        vec3 albI = (sa.rgb * ww.x + sb.rgb * ww.y + sc.rgb * ww.z) / max(ww.x + ww.y + ww.z, 1e-4);
        diffuseColor.rgb *= albI * uImpTone;
        ${rich ? `// the boughs that reach out take the light, the hollows lie in shade (the cover's nearness), and lit leaves
        // stand out from shaded ones, as on the leafy tree
        // (EDGES, as the flat picture's (realtrees.js): a texel at a bough's rim is the cover mixed with the clear air, so
        // it read as the crown's far side and every outline was drawn in the hollows' shade, and darker again by the
        // lights' lift; and a bough tip at the silhouette stood at the crown's middle depth. Martin, 17 Dec 2026, of the
        // far trees along Majoraadi: "some trees still have a bit of the dark rim". Under 0.5 no texel is covered, and
        // where the cover changes fast across the pixel it is a rim: both take the lit boughs' tone; the sides fade to it)
        float aI = cover / max(vA.z * inside.x + vB.z * inside.y + vC.z * inside.z, 1e-4);
        float nearI = clamp(aI * 2.0 - 1.0, 0.0, 1.0);
        float rimI = max(1.0 - smoothstep(0.32, 0.56, aI), smoothstep(0.2, 0.5, fwidth(aI)));
        float sideI = smoothstep(0.1, 0.4, abs(vLa.x) * ${f(imp.halfW * 1.05)});
        diffuseColor.rgb *= mix(mix(mix(0.55, 1.18, smoothstep(0.15, 0.85, nearI)), 1.05, 0.75 * sideI), 1.1, rimI);
        float lumI = dot(diffuseColor.rgb, vec3(0.3, 0.55, 0.15));
        diffuseColor.rgb *= mix(0.86 + 0.75 * smoothstep(0.05, 0.3, lumI), 1.45, rimI) * ${f(lift)};
        cover = min(1.0, cover * 2.0);` : ''}
        diffuseColor.a *= cover * (1.0 + 0.5 * mipI);
        // (which way the leaves face, only where there are any: the rest of the quad, half of it and more, is thrown away below)
        vec3 nI = vec3(0.0);
        if (diffuseColor.a > 0.4) {
          if (ww.x > 0.0) nI += textureLod(tNor, ua, mipI).xyz * ww.x;
          if (ww.y > 0.0) nI += textureLod(tNor, ub, mipI).xyz * ww.y;
          if (ww.z > 0.0) nI += textureLod(tNor, uc, mipI).xyz * ww.z;
        }
        nI = nI / max(ww.x + ww.y + ww.z, 1e-4) * 2.0 - 1.0;
        // (lit as the flat tree's sheets are, nearly level: a crown's own normals look up into the bright sky)
        nI.y = nI.y * 0.4 + 0.15;`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
        normal = normalize(mat3(vN0, vN1, vN2) * nI);`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        #if NUM_DIR_LIGHTS > 0
          // the sun through the leaves on the far side of the crown, as on the leafy tree
          float thr = max(0.0, dot(-normal, directionalLights[0].direction)) * 0.5 + 0.12;
          reflectedLight.directDiffuse += thr * ${f(through)} * directionalLights[0].color * diffuseColor.rgb * ${rich ? 'vec3(1.0, 0.8, 0.36)' : 'vec3(0.95, 1.0, 0.45)'};
        #endif`);
  };
  mat.customProgramCacheKey = () => `imp:${imp.halfW}:${through}:${rich}:${lift}`;
  return mat;
}
