// The landmarks' own lamps on the finished frame, for a city that has no wet air to lay it on with (Estonia's four, EE_MORE; Riga's src/streetair.js does it in its last pass). The light
// itself is src/floodlight.js's: what of the picture lies inside a landmark's bounds is lit by what it is, from below. One program and one picture of the frame's size, and nothing at all
// while no landmark of the list stands in view. src/look.js asks it what it asks the street's air: `active`, `draw`, `warming`.
import { sizeTo } from './sized.js';
import * as THREE from 'three';
import { FLOOD_GLSL, FLOOD_LAY_GLSL, floodUniforms } from './floodlight.js';

const VERT = /* glsl */ `
in vec3 position;
void main() { gl_Position = vec4(position.xy, 0.0, 1.0); }`;
const FRAG = /* glsl */ `
precision highp float;
precision highp int;
uniform sampler2D tNow;
uniform highp sampler2D tDepth;
uniform mat4 uInv, uEye;
uniform vec2 uHaze, uPix;
out vec4 outColor;
${FLOOD_GLSL}
${FLOOD_LAY_GLSL}
void main() {
  ivec2 at = ivec2(gl_FragCoord.xy);
  outColor = texelFetch(tNow, at, 0);
  if (!floodSeen(gl_FragCoord.xy * uPix * 2.0 - 1.0)) return;
  vec4 c = outColor;
  float z = texelFetch(tDepth, at, 0).r;
  if (z < 0.99998) { vec4 e = uInv * vec4(0.0, 0.0, z * 2.0 - 1.0, 1.0); c.rgb = flood(c.rgb, -e.z / e.w); }
  outColor = c;
}`;

export function createFloodPass() {
  const U = { tNow: { value: null }, tDepth: { value: null }, uInv: { value: new THREE.Matrix4() }, uEye: { value: new THREE.Matrix4() }, uHaze: { value: new THREE.Vector2(80, 400) }, uPix: { value: new THREE.Vector2() }, ...floodUniforms };
  const mat = new THREE.RawShaderMaterial({ name: 'floodlit landmarks', glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, uniforms: U, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  const out = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  const seen = { texture: out.texture, depthTexture: null, width: 4, height: 4 };
  return {
    warming: false,                       // (its program is made with the finish's: look.warm, src/look.js)
    on: true, floods: null, out, some: false,
    get active() { return this.warming || (this.on && !!this.floods?.lit); },
    haze(from, to) { U.uHaze.value.set(from, to); },
    draw(frame, camera, pass, w, h) {
      if (out.width !== w || out.height !== h) sizeTo(out, w, h);
      U.tNow.value = frame.texture; U.tDepth.value = frame.depthTexture;
      U.uInv.value.copy(camera.projectionMatrixInverse); U.uEye.value.copy(camera.matrixWorld); U.uPix.value.set(1 / w, 1 / h);
      pass(mat, out);
      seen.depthTexture = frame.depthTexture; seen.width = w; seen.height = h;
      return seen;
    },
  };
}
