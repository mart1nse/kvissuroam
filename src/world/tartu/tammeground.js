// What Tamme staadion lies on, one text of a program for all of it (Martin, 31 Dec 2026: "Implement in pristine quality and realism the tamme staadion in Tartu ... to the football pitch
// and everything around it"): mown grass, the red running track, the artificial pitch, painted courts. Which of them a corner is says its uv (KIND in tools/tartu/blender/tammekit.py), its
// colour the shape's own. The long lines, the track's lanes and both pitches' marking, are worked out where they lie on the map, so they are as sharp as the screen at any distance and go
// over into their mean far off: no picture of them. The grain (blades, rubber crumbs, the artificial turf's tufts) is one picture made in Blender (tools/tartu/blender/tammeturf.py).
//
//   askTamme(phone)  in a queued build, before the area's shapes are set down: the picture is waited for and sent, the paints 'sport', 'mark' and 'bars' are there after it
//
// A mown band is lighter or darker by which way its blades lean from the eye, so the bands change places as one drives round the pitch, as they do in life.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { DATA } from '../../city.js';
import { ownPicture } from '../tln/bake.js';
import { underLeaves } from '../leaftop.js';
import { thinFade } from '../thinfade.js';
import { oneGo } from '../../still.js';
import { WIRE } from '../partkit.js';

// the field frame (tammekit.py): the pitch's middle, its way along; the artificial pitch's middle in it and its turn
const A = 50.28 * Math.PI / 180, F = [975.5, 4385.5, Math.cos(A), Math.sin(A)].map((v) => v.toFixed(5));
const f = (v) => v.toFixed(3), T2 = 14.0 * Math.PI / 180;

const LINES = /* glsl */`
uniform sampler2D uTurf;
varying vec4 vField; varying vec3 vWay;
// how much of a pixel a line covers: s how far off its middle (with its sign, or the step from pixel to pixel is lost in the middle and the line comes out in dashes), fd that step
float line(float s, float hw, float fd) { fd = max(fd, 1e-4); float w = max(hw, fd * 0.5); return clamp((w - abs(s)) / fd + 0.5, 0.0, 1.0) * hw / w; }
float edge(float s, float hw) { return line(s, hw, fwidth(s)); }
float box2(vec2 p, vec2 b) { vec2 q = abs(p) - b; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0); }
// a football pitch of half size h, its lines 12 cm wide
float pitch(vec2 p, vec2 h) {
  const float W = 0.06;
  vec2 q = abs(p); float r = length(q), f = fwidth(p.x) + fwidth(p.y), a = length(vec2(q.x - h.x + 11.0, q.y));
  float out_ = box2(q, h), c = max(edge(out_, W), edge(r - 9.15, W));
  c = max(c, edge(p.x, W) * step(q.y, h.y));
  c = max(c, max(edge(box2(vec2(q.x - h.x + 8.25, q.y), vec2(8.25, 20.16)), W), edge(box2(vec2(q.x - h.x + 2.75, q.y), vec2(2.75, 9.16)), W)));
  c = max(c, max(edge(a - 9.15, W) * step(q.x, h.x - 16.5), edge(length(q - h) - 1.0, W) * step(out_, 0.0)));
  return max(c, max(1.0 - smoothstep(0.1, 0.1 + f, r), 1.0 - smoothstep(0.1, 0.1 + f, a)));
}`;

const PAINT = /* glsl */`
{
  vec2 p = vField.xy; int kind = int(vField.z * 10.0);
  vec3 far = texture2D(uTurf, p / 23.0).rgb, mid = texture2D(uTurf, p.yx / 5.3).rgb;
  float white = 0.0, wear = 0.0;
  if (kind == 0) {
    // grass: blades, tufts, paler and greener stretches, worn before the goals; mown across in bands of 5.25 m, once along
    vec4 g = texture2D(uTurf, p / 1.9);
    vec2 e = normalize(vWay.xz + 1e-4); float low = clamp(length(vWay.xz) / max(length(vWay), 0.1), 0.0, 1.0);
    vec2 eye = vec2(dot(e, vec2(${F[2]}, ${F[3]})), dot(e, vec2(-${F[3]}, ${F[2]})));
    float b = p.x / 5.25, bw = max(fwidth(b), 0.06), band = clamp((abs(fract(b * 0.5) - 0.5) - 0.25) * 2.0 / bw, -1.0, 1.0);
    float l = p.y / 2.1, lw = max(fwidth(l), 0.12), along = clamp((abs(fract(l * 0.5) - 0.5) - 0.25) * 2.0 / lw, -1.0, 1.0) * smoothstep(1.4, 0.5, lw);
    float lean = 1.0 + low * (0.115 * band * (eye.y * 0.8 + 0.35) + 0.035 * along * eye.x);
    wear = 0.75 * smoothstep(7.5, 1.0, length((abs(p) - vec2(49.5, 0.0)) * vec2(1.0, 0.8))) + 0.35 * smoothstep(5.0, 0.0, length(p));
    wear = smoothstep(0.35, 0.95, wear + 0.9 * (mid.g - 0.5) + 0.5 * (far.g - 0.5));
    diffuseColor.rgb *= (0.50 + 1.0 * g.r) * lean * (0.86 + 0.28 * far.g);
    diffuseColor.rgb *= mix(vec3(0.94, 1.0, 0.86), vec3(1.14, 1.03, 0.92), clamp(0.5 + 1.3 * (g.g - 0.5) + 1.2 * (mid.g - 0.5), 0.0, 1.0));
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.30, 0.235, 0.135) * (0.55 + 0.9 * g.r), wear * 0.55);
    white = pitch(p, vec2(52.5, 34.0)) * (0.52 + 0.55 * g.r) * (1.0 - 0.45 * wear);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.81, 0.76), clamp(white, 0.0, 0.92));
  } else if (kind == 1) {
    // the track: red rubber crumbs, bleached and scuffed in stretches, the inner lanes darker with use; eight lanes of 1.22 m round, the sprint straights running on
    vec4 g = texture2D(uTurf, p / 0.62), h = texture2D(uTurf, p / 0.21);
    float fine = smoothstep(0.02, 0.004, fwidth(p.x) + fwidth(p.y));
    float d = length(vec2(max(abs(p.x) - 42.195, 0.0), p.y)), n = (d - 36.5) / 1.22;
    float in_ = clamp(1.0 - abs(n - 1.0) / 2.6, 0.0, 1.0) * step(-0.2, n);
    diffuseColor.rgb *= (0.70 + 0.60 * mix(g.b, h.b, 0.5 * fine)) * (0.88 + 0.24 * far.g) * (0.93 + 0.14 * mid.g) * (1.0 - 0.13 * in_ * (0.6 + 0.8 * far.b));
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(dot(diffuseColor.rgb, vec3(0.45, 0.4, 0.15))) * vec3(1.35, 1.0, 0.95), 0.16 + 0.18 * smoothstep(0.45, 0.8, far.g));
    float s = (abs(p.y) - 36.5) / 1.22;
    if (n > -0.3 && n < 8.3) white = line((n - clamp(floor(n + 0.5), 0.0, 8.0)) * 1.22, 0.025, fwidth(d));
    if (abs(p.x) > 41.0 && abs(p.x) < 71.0 && p.x * p.y < 0.0 && s > -0.3 && s < 8.3) white = max(white, line((s - clamp(floor(s + 0.5), 0.0, 8.0)) * 1.22, 0.025, fwidth(p.y)));
    white *= 0.78 + 0.3 * g.b;
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.80, 0.76, 0.73), clamp(white, 0.0, 0.95));
  } else if (kind == 2) {
    // the artificial pitch: rolled lanes of 4 m, each laid the other way, black crumbs between the tufts
    vec2 r = p - vec2(145.5, 2.0); r = vec2(dot(r, vec2(${f(-Math.sin(T2))}, ${f(Math.cos(T2))})), dot(r, vec2(${f(Math.cos(T2))}, ${f(Math.sin(T2))})));
    vec4 g = texture2D(uTurf, r / 1.1);
    float b = r.x / 4.0, bw = max(fwidth(b), 0.02), band = clamp((abs(fract(b * 0.5) - 0.5) - 0.25) * 2.0 / bw, -1.0, 1.0);
    diffuseColor.rgb *= (0.55 + 0.9 * g.a) * (1.0 + 0.045 * band) * (0.92 + 0.16 * far.g);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.85, 0.86, 0.83), clamp(pitch(r, vec2(47.8, 27.1)) * (0.7 + 0.35 * g.a), 0.0, 0.95));
  } else {
    // a painted court, a pad of rubber
    vec4 g = texture2D(uTurf, p / 0.5);
    diffuseColor.rgb *= (0.86 + 0.26 * g.b) * (0.90 + 0.20 * far.g) * (0.95 + 0.10 * mid.b);
  }
}`;

function ground(tex) {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  m.name = 'tamme ground';
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uTurf = { value: tex };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec4 vField; varying vec3 vWay;').replace('#include <project_vertex>', `#include <project_vertex>
  { vec3 q = (modelMatrix * vec4(transformed, 1.0)).xyz; vWay = cameraPosition - q; vec2 o = q.xz - vec2(${F[0]}, ${F[1]}); vField = vec4(dot(o, vec2(${F[2]}, ${F[3]})), dot(o, vec2(-${F[3]}, ${F[2]})), uv); }`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n${LINES}`).replace('#include <color_fragment>', `#include <color_fragment>\n${PAINT}`);
  };
  m.customProgramCacheKey = () => 'tamme ground';
  return underLeaves(m);
}

// painted marks on the ground that are shapes of their own (hurdle marks, lane numbers, the courts' lines)
const marks = () => thinFade(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 }));

// a fence of upright bars as one sheet (uv in metres): 11.5 cm from bar to bar, thinner spikes over the upper rail
const bars = () => {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying vec3 vWire;').replace('#include <project_vertex>', '#include <project_vertex>\n  vWire = vec3(uv, -mvPosition.z);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n  varying vec3 vWire;${WIRE}`).replace('#include <color_fragment>', `#include <color_fragment>
      { float w = wire(vWire.x, 0.115, 0.02);
        if (w * (1.0 - smoothstep(60.0, 130.0, vWire.z)) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 0.94 + 0.04) discard; }`);
  };
  m.customProgramCacheKey = () => 'tamme bars';
  return m;
};
ownPicture('bars', bars);
// knotted ball netting (round the artificial pitch, the hammer cage), uv in metres: squares of 12 cm; far off it is an even thin veil
ownPicture('netting', () => {
  const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n  varying vec3 vWire;').replace('#include <project_vertex>', '#include <project_vertex>\n  vWire = vec3(uv, -mvPosition.z);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>\n  varying vec3 vWire;${WIRE}`).replace('#include <color_fragment>', `#include <color_fragment>
      { float w = max(wire(vWire.x, 0.12, 0.012), wire(vWire.y, 0.12, 0.012));
        if (w * (1.0 - 0.45 * smoothstep(40.0, 160.0, vWire.z)) < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) * 0.94 + 0.04) discard; }`);
  };
  m.customProgramCacheKey = () => 'tamme netting';
  return m;
});
ownPicture('mark', marks);
// the ribbed plastic of the trainers' long shelters: milky, one sees the seats through it
ownPicture('poly', () => { const m = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.52, side: THREE.DoubleSide, depthWrite: false }); oneGo(m); return m; });

let asked = null;
export function* askTamme(phone) {
  if (!asked) {
    asked = { tex: null, done: false };
    fetch(`${DATA}tartu/tamme-turf${phone ? '-s' : ''}.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(r.status)))).then((b) => createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
      .then((img) => {
        const t = new THREE.Texture(img);
        t.name = 'tamme turf'; t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.premultiplyAlpha = false; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = phone ? 4 : 8; t.needsUpdate = true;
        asked.tex = t;
      }).catch((e) => console.warn('tamme turf', e.message || e)).finally(() => { asked.done = true; });
  }
  while (!asked.done) yield 'wait';
  if (asked.sent) return;
  asked.sent = true;
  const t = asked.tex;
  ownPicture('sport', t ? () => ground(t) : () => new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
  if (t) { yield 'frame'; jobs.upload(t); yield; }
}
