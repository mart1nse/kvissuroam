// What the ground under a wheel looks like, for the marks a tyre leaves on grass (Martin, 29 Dec 2026, of a mark across a grey, cracked patch at
// Biķernieki: "take also into account the color the ground is at that point. the grey parts are perhaps more dry and do not expose that much fresh
// earth"). The map says grass for all of it; which of it is green is in the air photo alone, and that lies packed on the graphics card. So the first
// time a wheel stands on a tile's grass the card draws that tile's photo once, very small (2.5 m a dot), and the page reads it back without waiting
// (some frames later). No file is fetched, one drawing of 64 to 256 dots a tile, a byte a dot kept for the last tiles. What counts as green is what
// the ground's own program calls lawn (PHOTO_CALM in terrain.js): a change there is a change here.
import * as THREE from 'three';

const DOT = 2.5, KEEP = 10;                   // m a dot; tiles remembered

export function createGroundTone(renderer, terrain, cover) {
  const mat = new THREE.RawShaderMaterial({
    glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: { map: { value: null }, road: { value: null }, uEach: { value: 0 }, uSq: { value: new THREE.Vector3(0, 0, 1) } },
    vertexShader: 'precision highp float; in vec3 position; out vec2 vU; void main() { vU = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }',
    // (uSq: where the tile lies in its map square's own pictures, and how much of them it is)
    fragmentShader: `precision highp float; uniform sampler2D map, road; uniform float uEach; uniform vec3 uSq; in vec2 vU; out vec4 o;
void main() {
  // (four reads of the photo itself, not one of a smaller copy: packed, a photo keeps one colour for 4 by 4 of its dots whatever the copy, and in the
  // small ones that is 10 m of ground)
  vec2 q = vec2(vU.x, 1.0 - vU.y); vec4 e = vec4(1.0, 1.0, -1.0, 1.0) * uEach;
  vec3 p = 0.25 * (textureLod(map, q + e.xy, 0.0).rgb + textureLod(map, q - e.xy, 0.0).rgb + textureLod(map, q + e.zw, 0.0).rgb + textureLod(map, q - e.zw, 0.0).rgb);
  float l = max(dot(p, vec3(0.2126, 0.7152, 0.0722)), 0.012), g = smoothstep(-0.035, 0.13, (p.g - 0.5 * (p.r + p.b)) / l);
${cover ? `// (where the city's own map has green it is lawn whatever the photo's colour, but not on its paths)
  vec4 r = textureLod(road, uSq.xy + uSq.z * vU, 0.0);
  g = max(g, smoothstep(0.015, 0.04, r.g) * (1.0 - smoothstep(0.2, 0.5, max(r.r, r.b))));` : ''}
  o = vec4(g, 0.0, 0.0, 1.0);
}`,
  });
  const tri = new THREE.BufferGeometry();
  tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
  tri.boundingSphere = new THREE.Sphere();
  const mesh = new THREE.Mesh(tri, mat), scene = new THREE.Scene(), eye = new THREE.Camera();
  mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; scene.matrixWorldAutoUpdate = false; scene.add(mesh);
  const small = { value: null };
  const draw = (rt) => {
    const keep = renderer.getRenderTarget(), shadows = renderer.shadowMap.autoUpdate;
    renderer.shadowMap.autoUpdate = false;
    renderer.setRenderTarget(rt); renderer.render(scene, eye); renderer.setRenderTarget(keep);
    renderer.shadowMap.autoUpdate = shadows;
  };
  const target = (n) => new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  { // (its program is made and first used here, while the page starts, never out on the road)
    small.value = new THREE.DataTexture(new Uint8Array([90, 120, 60, 255]), 1, 1); small.value.needsUpdate = true;
    mat.uniforms.map.value = mat.uniforms.road.value = small.value;
    const rt = target(4); draw(rt); rt.dispose();
  }

  const known = new Map();                    // a tile's photo -> { n, g } once it is read
  let busy = false, now = null, nowK = null;
  function read(ch) {
    const map = ch.matHi?.map, m = ch.mask;
    if (busy || ch.state !== 'hi' || !map || !m) return;
    const side = ch.half * 2, n = Math.max(16, Math.min(256, Math.round(side / DOT))), rt = target(n), px = new Uint8Array(n * n * 4), U = mat.uniforms;
    busy = true;
    U.map.value = map; U.road.value = m.cover || small.value; U.uEach.value = 0.25 / n;
    U.uSq.value.set((ch.cx - ch.half - m.x0) / m.size, (ch.cz - ch.half - m.z0) / m.size, side / m.size);
    draw(rt);
    U.map.value = U.road.value = small.value;
    renderer.readRenderTargetPixelsAsync(rt, 0, 0, n, n, px).then(() => {
      const g = new Uint8Array(n * n);
      for (let i = 0; i < g.length; i++) g[i] = px[i * 4];
      known.set(ch.url, { n, g });
      if (known.size > KEEP) known.delete(known.keys().next().value);
    }, () => known.set(ch.url, null)).finally(() => { rt.dispose(); busy = false; });
  }
  const inside = (ch, x, z) => Math.abs(x - ch.cx) <= ch.half && Math.abs(z - ch.cz) <= ch.half;
  // how green the ground is at a place, 0 grey and bare to 1 a lawn; -1: not known (yet)
  function greenAt(x, z) {
    if (!now || now.gone || !inside(now, x, z)) {
      now = nowK = null;
      for (const ch of terrain.tiles()) if (!ch.gone && inside(ch, x, z)) { now = ch; break; }
      if (!now) return -1;
      nowK = known.get(now.url) || null;
    }
    if (!nowK) { nowK = known.get(now.url) || null; if (!nowK) { if (!known.has(now.url)) read(now); return -1; } }
    const { n, g } = nowK, u = Math.max(0, Math.min(n - 1.001, (x - now.cx + now.half) / (2 * now.half) * n - 0.5)), v = Math.max(0, Math.min(n - 1.001, (z - now.cz + now.half) / (2 * now.half) * n - 0.5));
    const i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j, o = j * n + i;
    return ((g[o] * (1 - a) + g[o + 1] * a) * (1 - b) + (g[o + n] * (1 - a) + g[o + n + 1] * a) * b) / 255;
  }
  return { greenAt, get known() { return known.size; } };
}
