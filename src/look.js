// The picture's finish: a soft bloom and a colour grade laid over the drawn frame (Martin, 14 Dec 2026, after a browser
// demo of a foggy mountain road that ran smoothly on his iPhone 13: "some parts perhaps worth trying in rapla": colour
// grading and soft bloom as one screen pass). A trial in Rapla only (`place` in main.js; ?look=0 off, ?look=1 on in
// any city).
//
// How: the frame is drawn as it always was, but into a picture of its own instead of the screen, and one pass over the
// whole screen puts it there with the glow added and the colours graded. The glow is that picture's bright parts
// shrunk to a quarter, an eighth and a sixteenth of its size and blurred on the way back up: five passes over pictures
// of a sixteenth of the screen's pixels and less. So a frame costs one more pass over the screen's pixels and about a
// tenth of one beside it, whatever is in the scene; nothing in the scene changes, no material gets a new shader.
//
// The frame's own picture is marked as three.js marks a headset's (isXRRenderTarget), which makes three.js draw into
// it exactly what it draws to the screen: tone mapped, in the screen's colours, with the very programs made ready for
// the screen. Without the mark every material would be given a second program for it (no tone mapping, linear
// colours) at its first drawing, a hitch for each while somebody drives, and the materials that write their colours
// straight (the sky, the glows) would come out wrong.
//
// Phones (Martin the same day: "The phone probably renders at lower resolution and upscales. Grading and bloom hide the
// softness ... perhaps to try this out also in rapla?"). The game does draw phones small already: the graphics level's
// sharpness is 0.5 to 1.5 of the page's pixels where an iPhone 13's screen has 3, and the browser stretches the picture.
// With `up` over 1 the canvas is that much sharper than the frame drawn into the picture, and this pass does the
// stretching itself: each screen pixel from the frame's four nearest with a little sharpening, the glow smooth by
// its nature, and the fine grain at the screen's own sharpness, which is what hides the softness.
import * as THREE from 'three';

const VERT = /* glsl */ `
precision highp float;
attribute vec3 position;
attribute vec2 uv;
varying vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

// the bright parts, a quarter of the size: each pixel the mean of the 4 x 4 under it (four taps between pixels), so a
// thin bright line does not flicker as it moves. Kept as square roots: 8 bits hold the dim end of a glow that way.
const BRIGHT = /* glsl */ `
precision highp float;
uniform sampler2D tMap;
uniform vec2 uPx;          // one pixel of the frame
uniform float uKnee;       // brightness (0..1, as shown) where the glow begins
varying vec2 vUv;
vec3 lit(vec2 uv) {
  vec3 c = texture2D(tMap, uv).rgb;
  c *= c;                                       // (about linear light)
  float l = max(c.r, max(c.g, c.b)), k = uKnee * uKnee;
  return c * smoothstep(k, k + 0.35, l);
}
void main() {
  vec3 s = lit(vUv + uPx * vec2(-1.0, -1.0)) + lit(vUv + uPx * vec2(1.0, -1.0)) + lit(vUv + uPx * vec2(-1.0, 1.0)) + lit(vUv + uPx * vec2(1.0, 1.0));
  gl_FragColor = vec4(sqrt(s * 0.25), 1.0);
}`;
// half the size again, 13 taps' worth in 5 (the middle and four between pixels)
const DOWN = /* glsl */ `
precision highp float;
uniform sampler2D tMap;
uniform vec2 uPx;
varying vec2 vUv;
vec3 at(vec2 uv) { vec3 c = texture2D(tMap, uv).rgb; return c * c; }
void main() {
  vec3 s = at(vUv) * 4.0 + at(vUv + uPx * vec2(-1.0, -1.0)) + at(vUv + uPx * vec2(1.0, -1.0)) + at(vUv + uPx * vec2(-1.0, 1.0)) + at(vUv + uPx * vec2(1.0, 1.0));
  gl_FragColor = vec4(sqrt(s * 0.125), 1.0);
}`;
// back up: the smaller picture spread wide (a tent of 9, in 4 taps at half pixels) laid over the bigger one
const UP = /* glsl */ `
precision highp float;
uniform sampler2D tMap;    // the smaller, blurred
uniform sampler2D tBase;   // this size's own
uniform vec2 uPx;          // one pixel of the smaller
uniform float uSpread;     // how much of the wide glow joins the tight one
varying vec2 vUv;
vec3 at(sampler2D t, vec2 uv) { vec3 c = texture2D(t, uv).rgb; return c * c; }
void main() {
  vec3 s = at(tMap, vUv + uPx * vec2(-0.5, -0.5)) + at(tMap, vUv + uPx * vec2(0.5, -0.5)) + at(tMap, vUv + uPx * vec2(-0.5, 0.5)) + at(tMap, vUv + uPx * vec2(0.5, 0.5));
  gl_FragColor = vec4(sqrt(mix(at(tBase, vUv), s * 0.25, uSpread)), 1.0);
}`;
// The frame onto the screen: glow, then the grade. The grade keeps the game's pastel evening: a gentle curve for depth,
// shadows leaning to violet and lights to peach, the leaves' raw green calmed, the corners a little darker, a fine grain.
const FINISH = /* glsl */ `
precision highp float;
uniform sampler2D tMap;    // the frame, as it would have gone to the screen
uniform sampler2D tGlow;
uniform vec2 uPx;          // one pixel of the frame
uniform float uSharp;      // sharpening of a frame stretched to a sharper screen (0: none)
uniform float uGlow, uCurve, uSat, uGreen, uVig, uGrain, uTime;
uniform vec3 uDark, uLight;
varying vec2 vUv;
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main() {
  vec3 c = texture2D(tMap, vUv).rgb;
  #ifdef SHARP
  vec3 n = texture2D(tMap, vUv + vec2(0.0, uPx.y)).rgb + texture2D(tMap, vUv - vec2(0.0, uPx.y)).rgb + texture2D(tMap, vUv + vec2(uPx.x, 0.0)).rgb + texture2D(tMap, vUv - vec2(uPx.x, 0.0)).rgb;
  c = clamp(c + (c - n * 0.25) * uSharp, 0.0, 1.0);
  #endif
  vec3 g = texture2D(tGlow, vUv).rgb;
  // (the glow is light added: in about linear light, so it does not grey what it lies over)
  c = sqrt(c * c + g * g * uGlow);
  c = c / (1.0 + max(max(c.r, max(c.g, c.b)) - 1.0, 0.0));               // (over white: down, colour kept)
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(c, c * c * (3.0 - 2.0 * c), uCurve);
  // the leaves' green: what green has over red and blue, part of it taken off and a little given to blue
  float over = max(c.g - max(c.r, c.b), 0.0);
  c.g -= over * uGreen; c.b += over * uGreen * 0.3;
  c = mix(vec3(dot(c, vec3(0.299, 0.587, 0.114))), c, uSat);
  c += uDark * (1.0 - l) * (1.0 - l);
  c *= mix(vec3(1.0), uLight, l * l);
  vec2 p = vUv - 0.5;
  c *= 1.0 - uVig * dot(p, p);
  c += (hash(gl_FragCoord.xy + fract(uTime) * 61.0) - 0.5) * uGrain;
  gl_FragColor = vec4(c, 1.0);
}`;

// The looks: a place's own grade. (Rapla's: the kart track in the woods on a low sun.)
export const LOOKS = {
  rapla: { knee: 0.82, glow: 0.55, spread: 0.6, curve: 0.3, sat: 1.04, green: 0.34, vig: 0.42, grain: 0.022, dark: [0.018, 0.006, 0.04], light: [1.03, 0.995, 0.955], sharp: 0.5 },
};

// renderer; samples: the picture's edge smoothing (the screen's own, 0 on phones); stretch: the canvas may be sharper
// than the frame drawn (phones; by how much is `up`, set as the graphics level changes, 1: the same)
export function createLook(renderer, { samples = 0, stretch = false, look: given = LOOKS.rapla } = {}) {
  const look = { ...given };
  let up = 1;
  const tri = new THREE.BufferGeometry();
  tri.setAttribute('position', new THREE.Float32BufferAttribute([-1, 3, 0, -1, -1, 0, 3, -1, 0], 3));
  tri.setAttribute('uv', new THREE.Float32BufferAttribute([0, 2, 0, 0, 2, 0], 2));
  const cam = new THREE.Camera();
  const mat = (frag, uniforms, defines = {}) => new THREE.RawShaderMaterial({ vertexShader: VERT, fragmentShader: frag, uniforms, defines, depthTest: false, depthWrite: false, toneMapped: false, fog: false });
  const mesh = new THREE.Mesh(tri, null);
  mesh.frustumCulled = false;
  const v2 = () => ({ value: new THREE.Vector2() });
  const bright = mat(BRIGHT, { tMap: { value: null }, uPx: v2(), uKnee: { value: look.knee } });
  const down = mat(DOWN, { tMap: { value: null }, uPx: v2() });
  const upM = mat(UP, { tMap: { value: null }, tBase: { value: null }, uPx: v2(), uSpread: { value: look.spread } });
  const fin = mat(FINISH, {
    tMap: { value: null }, tGlow: { value: null }, uPx: v2(), uSharp: { value: look.sharp }, uTime: { value: 0 },
    uGlow: { value: look.glow }, uCurve: { value: look.curve }, uSat: { value: look.sat }, uGreen: { value: look.green }, uVig: { value: look.vig }, uGrain: { value: look.grain },
    uDark: { value: new THREE.Vector3(...look.dark) }, uLight: { value: new THREE.Vector3(...look.light) },
  }, stretch ? { SHARP: '' } : {});

  // the frame's own picture (see the top: marked so that three.js draws into it as to the screen)
  // (its depths are of no use once the frame is drawn: not kept, see `spent` below)
  const frame = new THREE.WebGLRenderTarget(4, 4, { samples, depthBuffer: true, stencilBuffer: false, resolveDepthBuffer: false, storeMultisampledDepthBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
  frame.isXRRenderTarget = true;
  frame.texture.colorSpace = renderer.outputColorSpace;
  // (its bytes are the screen's own values, kept as they are. Said outright, because three.js would otherwise make the
  // picture an sRGB one and its smoothed buffer a plain one, and the graphics card refuses to resolve the one into the
  // other: with edge smoothing on, which every desktop with a graphics card has, the frame stayed black. Martin, 14 Dec
  // 2026: "whoopsie, black screen". The test machine draws in software and has no edge smoothing: ?aatest gives it some.)
  frame.texture.internalFormat = 'RGBA8';
  const small = (n) => Array.from({ length: n }, () => new THREE.WebGLRenderTarget(2, 2, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  const dn = small(3), upT = small(2);          // a quarter, an eighth, a sixteenth; and the way back to a quarter
  const buf = new THREE.Vector2();
  let w = 0, h = 0;
  function fit() {
    renderer.getDrawingBufferSize(buf);
    const fw = Math.max(4, Math.round(buf.x / up)), fh = Math.max(4, Math.round(buf.y / up));
    if (fw === w && fh === h) return;
    w = fw; h = fh;
    frame.setSize(w, h);
    dn.forEach((t, i) => t.setSize(Math.max(2, w >> (i + 2)), Math.max(2, h >> (i + 2))));
    upT.forEach((t, i) => t.setSize(dn[i].width, dn[i].height));
  }
  function pass(m, target) {
    mesh.material = m;
    renderer.setRenderTarget(target);
    renderer.render(mesh, cam);
  }
  // The frame's depths are thrown away when the frame is drawn. A phone's card draws a picture in tiles and writes each
  // tile's colours and depths back to memory when another picture is drawn into next: said so, the depths are not
  // written. (Without edge smoothing only: with it three.js says the same as it brings the samples together.)
  const gl = renderer.getContext(), DEPTH = [gl.DEPTH_ATTACHMENT];
  const spent = () => { if (!samples && gl.invalidateFramebuffer) try { gl.invalidateFramebuffer(gl.FRAMEBUFFER, DEPTH); } catch { /* the depths are kept: no harm */ } };
  let on = true, glow = true, t = 0;
  const api = {
    get on() { return on; }, set on(v) { on = !!v; },
    // the glow follows the graphics level (applyFx in main.js): without it the finish is its one pass over the screen
    get glow() { return glow; }, set glow(v) { glow = !!v; },
    get up() { return up; }, set up(v) { up = stretch && v > 1 ? v : 1; },
    frame,
    // what the scene's own drawing is drawn into this frame (the smoke's point sizes go by its height)
    get height() { return h; },
    // the uniforms by name, for trying a grade in the console: __game.look.set({ glow: 0.8 })
    set(o) {
      for (const [k, v] of Object.entries(o)) {
        if (k in look) look[k] = v;
        const u = k === 'knee' ? bright.uniforms.uKnee : k === 'spread' ? upM.uniforms.uSpread : fin.uniforms['u' + k[0].toUpperCase() + k.slice(1)];
        if (!u) continue;
        if (Array.isArray(v)) u.value.fromArray(v); else u.value = v;
      }
    },
    // one frame: the scene into the picture, the picture onto the screen
    render(scene, camera) {
      if (!on) { renderer.render(scene, camera); return; }
      fit();
      const was = renderer.getRenderTarget(), info = renderer.info, reset = info.autoReset, shadows = renderer.shadowMap.autoUpdate;
      renderer.setRenderTarget(frame);
      renderer.render(scene, camera);
      spent();
      // (the passes: counted with the frame's own pieces, and no shadow pass of their own)
      info.autoReset = false; renderer.shadowMap.autoUpdate = false;
      try {
        let from = dn[dn.length - 1];
        if (glow) {
          bright.uniforms.tMap.value = frame.texture; bright.uniforms.uPx.value.set(1 / w, 1 / h);
          pass(bright, dn[0]);
          for (let i = 1; i < dn.length; i++) { down.uniforms.tMap.value = dn[i - 1].texture; down.uniforms.uPx.value.set(1 / dn[i - 1].width, 1 / dn[i - 1].height); pass(down, dn[i]); }
          for (let i = upT.length - 1; i >= 0; i--) {
            upM.uniforms.tMap.value = from.texture; upM.uniforms.tBase.value = dn[i].texture; upM.uniforms.uPx.value.set(1 / from.width, 1 / from.height);
            pass(upM, upT[i]); from = upT[i];
          }
        }
        fin.uniforms.tMap.value = frame.texture; fin.uniforms.tGlow.value = from.texture; fin.uniforms.uPx.value.set(1 / w, 1 / h);
        fin.uniforms.uGlow.value = glow ? look.glow : 0;
        if (stretch) fin.uniforms.uSharp.value = up > 1 ? look.sharp : 0;
        fin.uniforms.uTime.value = (t = (t + 0.618) % 64);
        pass(fin, was);
      } finally { info.autoReset = reset; renderer.shadowMap.autoUpdate = shadows; renderer.setRenderTarget(was); }
    },
    // the passes' programs made ready ahead (at start-up, nobody driving): a frame of nothing through all of them
    warm() {
      const s = new THREE.Scene(), was = on, glowed = glow;
      on = glow = true;
      try { api.render(s, cam); } catch (err) { console.warn(err); on = false; return false; }
      on = was; glow = glowed;
      return true;
    },
  };
  return api;
}
