// DRAFT (greenlab only): a tree's picture from every side, lit. The close tree is photographed from N x N directions over
// the upper half of a sphere (hemi-octahedral layout) into one picture of its colour and one of its crown's normals; far
// off, a tree is one quad turned to the camera that shows the frame taken nearest the way the camera looks, lit by the
// sun from the stored normals. Two pictures a species, 4 triangles... 2 triangles a tree.
import * as THREE from 'three';

const CY = 0.52;
const M_IN = 5;                     // px kept clear round each frame, so smaller copies of the picture do not mix frames                     // the unit tree's middle (height 1.04 in the flat picture's frame)

function frameDir(i, j, N) {
  const u = (i / (N - 1)) * 2 - 1, v = (j / (N - 1)) * 2 - 1;
  const x = (u + v) / 2, z = (u - v) / 2, y = 1 - Math.abs(x) - Math.abs(z);
  return new THREE.Vector3(x, Math.max(0, y), z).normalize();
}

export function bakeImpostor(renderer, geo, map, { N = 8, px = 128, halfW = 0.56, fill = [30, 58, 36] } = {}) {
  const S = N * px;
  const mk = () => {
    const rt = new THREE.WebGLRenderTarget(S, S, { depthBuffer: true });
    rt.texture.minFilter = THREE.LinearMipmapLinearFilter; rt.texture.generateMipmaps = true;
    return rt;
  };
  const alb = mk(), nor = mk();
  const albMat = new THREE.MeshBasicMaterial({ map, vertexColors: true, alphaTest: 0.4, side: THREE.DoubleSide });
  albMat.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\n diffuseColor.a = 1.0;'); };
  albMat.customProgramCacheKey = () => 'imp-alb';
  const norMat = new THREE.ShaderMaterial({
    uniforms: { map: { value: map } }, side: THREE.DoubleSide,
    vertexShader: `varying vec2 vUv; varying vec3 vN; void main() { vUv = uv; vN = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying vec3 vN; void main() { if (texture2D(map, vUv).a < 0.4) discard; gl_FragColor = vec4(normalize(vN) * 0.5 + 0.5, 1.0); }`,
  });
  const scene = new THREE.Scene(), mesh = new THREE.Mesh(geo, albMat); scene.add(mesh);
  const keep = { target: renderer.getRenderTarget(), color: renderer.getClearColor(new THREE.Color()), alpha: renderer.getClearAlpha(), auto: renderer.autoClear };
  renderer.autoClear = false;
  const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10), C = new THREE.Vector3(0, CY, 0);
  for (const [rt, mat, clear] of [[alb, albMat, new THREE.Color(fill[0] / 255, fill[1] / 255, fill[2] / 255).convertSRGBToLinear()], [nor, norMat, new THREE.Color(0.5, 1, 0.5)]]) {
    mesh.material = mat;
    renderer.setRenderTarget(rt); renderer.setClearColor(clear, 0); rt.scissorTest = false; renderer.clear();
    rt.scissorTest = true;
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const d = frameDir(i, j, N);
      const e = Math.asin(Math.min(1, d.y));
      const rh = (CY * Math.cos(e) + halfW * Math.sin(e)) * 1.05, rw = halfW * 1.05;
      const right = Math.abs(d.y) > 0.999 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(d).normalize();
      const up = d.clone().cross(right);
      cam.left = -rw; cam.right = rw; cam.top = rh; cam.bottom = -rh; cam.updateProjectionMatrix();
      cam.position.copy(C).addScaledVector(d, 5); cam.up.copy(up); cam.lookAt(C); cam.updateMatrixWorld();
      const m = M_IN; rt.viewport.set(i * px + m, j * px + m, px - 2 * m, px - 2 * m); rt.scissor.set(i * px, j * px, px, px);
      renderer.setRenderTarget(rt); renderer.render(scene, cam);
    }
    rt.scissorTest = false; rt.viewport.set(0, 0, S, S);
  }
  renderer.setRenderTarget(keep.target); renderer.setClearColor(keep.color, keep.alpha); renderer.autoClear = keep.auto;
  albMat.dispose(); norMat.dispose();
  return { alb: alb.texture, nor: nor.texture, N, halfW, px };
}

// the far trees of one species: one quad each, drawn only past uLod from the camera
export function impostorMesh(imp, matrices, uLod, { through = 0.14 } = {}) {
  const mat = new THREE.MeshLambertMaterial({ alphaTest: 0.45, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.tAlb = { value: imp.alb }; sh.uniforms.tNor = { value: imp.nor }; sh.uniforms.uLod = uLod;
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      uniform float uLod; varying vec2 vImpUv; varying vec3 vN0; varying vec3 vN1; varying vec3 vN2;`)
      .replace('#include <project_vertex>', `
      mat4 M = modelMatrix * instanceMatrix;
      mat3 Ai = inverse(mat3(M));
      const vec3 C = vec3(0.0, ${CY.toFixed(3)}, 0.0);
      const float N = ${imp.N.toFixed(1)};
      vec3 d = normalize(Ai * (cameraPosition - M[3].xyz) - C);
      d.y = max(d.y, 0.0); d = normalize(d);
      vec3 a = d / (abs(d.x) + abs(d.y) + abs(d.z));
      vec2 ouv = vec2(a.x + a.z, a.x - a.z);
      vec2 cell = clamp(floor((ouv * 0.5 + 0.5) * (N - 1.0) + 0.5), 0.0, N - 1.0);
      vec2 fuv = cell / (N - 1.0) * 2.0 - 1.0;
      vec3 f = vec3((fuv.x + fuv.y) * 0.5, 0.0, (fuv.x - fuv.y) * 0.5);
      f.y = max(0.0, 1.0 - abs(f.x) - abs(f.z)); f = normalize(f);
      vec3 rgt = abs(f.y) > 0.999 ? vec3(1.0, 0.0, 0.0) : normalize(cross(vec3(0.0, 1.0, 0.0), f));
      vec3 upv = cross(f, rgt);
      float e = asin(clamp(f.y, 0.0, 1.0));
      float rh = (C.y * cos(e) + ${imp.halfW.toFixed(3)} * sin(e)) * 1.05, rw = ${imp.halfW.toFixed(3)} * 1.05;
      vec3 p = C + rgt * position.x * rw + upv * position.y * rh;
      vImpUv = (cell * ${imp.px.toFixed(1)} + ${M_IN.toFixed(1)} + (position.xy * 0.5 + 0.5) * ${(imp.px - 2 * M_IN).toFixed(1)}) / (N * ${imp.px.toFixed(1)});
      vec4 wp = M * vec4(p, 1.0);
      vec4 mvPosition = viewMatrix * wp;
      gl_Position = projectionMatrix * mvPosition;
      if (distance(M[3].xz, cameraPosition.xz) < uLod) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
      mat3 nm = mat3(viewMatrix) * transpose(Ai);
      vN0 = nm[0]; vN1 = nm[1]; vN2 = nm[2];`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D tAlb; uniform sampler2D tNor; varying vec2 vImpUv; varying vec3 vN0; varying vec3 vN1; varying vec3 vN2;`)
      .replace('#include <map_fragment>', `
      vec2 tcI = vImpUv * vec2(textureSize(tAlb, 0));
      vec2 gx = dFdx(tcI), gy = dFdy(tcI);
      float mipI = min(2.0, max(0.0, 0.5 * log2(max(dot(gx, gx), dot(gy, gy)))));
      vec4 albI = textureLod(tAlb, vImpUv, mipI);
      albI.a *= 1.0 + 0.5 * mipI;
      diffuseColor *= albI;`)
      .replace('#include <normal_fragment_begin>', `#include <normal_fragment_begin>
      normal = normalize(mat3(vN0, vN1, vN2) * (textureLod(tNor, vImpUv, mipI).xyz * 2.0 - 1.0));`)
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      #if NUM_DIR_LIGHTS > 0
        float thr = max(0.0, dot(-normal, directionalLights[0].direction)) * 0.5 + 0.12;
        reflectedLight.directDiffuse += thr * ${through.toFixed(2)} * directionalLights[0].color * diffuseColor.rgb * vec3(1.0, 0.8, 0.36);
      #endif`);
  };
  mat.customProgramCacheKey = () => 'imp:' + imp.N + ':' + imp.halfW;
  const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(2, 2), mat, matrices.length);
  matrices.forEach((m, k) => im.setMatrixAt(k, m));
  im.frustumCulled = false;
  return im;
}
