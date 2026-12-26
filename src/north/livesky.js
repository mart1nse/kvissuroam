// The live sky (shared.js says what it is): the sky's own program drawn once more into a square picture, a quarter of it a frame, then its
// smaller copies, then it is shown and the one before rests; three pictures in turn, so nothing is ever written into what a frame reads
// (src/reflect.js learnt that on Martin's Mac). At 512 pixels a side it is an eighth of a full screen of sky, a third of a second old at most;
// a phone's 256, half as often. 5 MB on a computer's card, 1.2 on a phone's. One program more, made behind the first loading bar.
import * as THREE from 'three';
import { LIVE_SKY, SKY_AT } from './shared.js';

const VERT = /* glsl */ `
varying vec3 vDir;
varying vec2 vAt;
void main() { vAt = position.xy; vDir = vec3(0.0, 1.0, 0.0); gl_Position = vec4(position.xy, 0.0, 1.0); }`;

export function createLiveSky(renderer, sky, { phone = false } = {}) {
  const size = phone ? 256 : 512, PARTS = phone ? 2 : 4, REST = phone ? 26 : 12;      // (frames between two of them)
  const make = () => {
    const t = new THREE.WebGLRenderTarget(size, size, { type: THREE.HalfFloatType, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, depthBuffer: false });
    t.texture.mipmapsAutoUpdate = false; t.texture.name = 'live sky';
    return t;
  };
  const pics = [make(), make(), make()];
  const own = sky.material, uniforms = { ...own.uniforms, uEnv: { value: 1 }, uDof: { value: new THREE.Vector2() } };
  const mat = new THREE.ShaderMaterial({
    name: 'live sky', uniforms, vertexShader: VERT, depthTest: false, depthWrite: false, toneMapped: false, fog: false,
    // (the way of a pixel worked out in it: from corner to corner it would bend. Under the horizon the horizon itself, so that what is
    // blurred there takes no dark in)
    fragmentShader: own.fragmentShader.replace('varying vec3 vDir;', 'varying vec3 vDir;\nvarying vec2 vAt;')
      .replace('vec3 d = normalize(vDir);', `vec2 q = vAt * ${(0.5 / SKY_AT).toFixed(5)}; float qq = min(dot(q, q), 0.9999);\n  vec3 d = normalize(vec3(2.0 * q.x, 1.0 - qq, 2.0 * q.y));`),
  });
  const tri = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)), mat);
  tri.frustumCulled = false;
  const cam = new THREE.Camera();
  let at = 0, part = 0, rest = 0, first = true;
  function draw(target, k, of) {
    const was = renderer.getRenderTarget(), face = renderer.getActiveCubeFace(), mip = renderer.getActiveMipmapLevel(), clear = renderer.autoClear, shadows = renderer.shadowMap.autoUpdate, reset = renderer.info.autoReset;
    renderer.autoClear = false; renderer.shadowMap.autoUpdate = false; renderer.info.autoReset = false;
    const y = Math.floor(size * k / of), h = Math.floor(size * (k + 1) / of) - y;
    target.scissorTest = true; target.scissor.set(0, y, size, h); target.viewport.set(0, 0, size, size);
    target.texture.mipmapsAutoUpdate = k === of - 1;
    try { renderer.setRenderTarget(target); renderer.render(tri, cam); } finally {
      target.texture.mipmapsAutoUpdate = false;
      renderer.autoClear = clear; renderer.shadowMap.autoUpdate = shadows; renderer.info.autoReset = reset;
      renderer.setRenderTarget(was, face, mip);
    }
  }
  const whole = () => { for (const p of pics) draw(p, 0, 1); LIVE_SKY.value = pics[at].texture; };
  return {
    pics,
    // once a frame; busy: this frame has sent something to the card already
    frame(busy) {
      if (first) { first = false; whole(); return; }
      if (rest > 0) { rest--; return; }
      if (busy) return;
      const next = (at + 1) % 3;
      if (part < PARTS) { draw(pics[next], part, PARTS); part++; return; }
      at = next; part = 0; rest = REST; LIVE_SKY.value = pics[at].texture;
    },
    whole,
  };
}
