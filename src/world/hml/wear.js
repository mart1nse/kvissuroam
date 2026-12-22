// Wear and tear on Ahvenisto's kerbs, walls and rails (Martin, 22 Dec 2026: "add some wear and tear on the kerbs. then find
// a few places where the barriers might also have some more wear and perhaps some impact stripes"; `?wear=0` without).
// One small picture, wear.webp (tools/fin/wear.py: paint chipped to the concrete or the zinc, rust running down from the
// lifting holes and bolts, tyres' rubber, moss at the foot, and a strip of impacts: long scrapes in other cars' paint, a
// tyre's smear, gouges), read in the furniture's own materials by lines of this file, so nothing more is drawn and the
// coloured panels stay what they are under it. A piece says how worn each of its sections is in `aWear`:
//   a unit laid along a run (furnkit.js):  [how worn, how hard hit (minus: the strip turned round), its start along the
//                                           strip, where the impact's strip starts], a section each
//   the kerbs:                             [how worn, 0, along the strip, across: 1 the track's side], a corner each
// Two programs: one for the walls' and rails' copies, one for the kerbs, made behind the loading bar with the piece.
import * as THREE from 'three';
import { HML } from '../../city.js';

export const WEAR = HML && !(typeof location !== 'undefined' && /[?&]wear=0/.test(location.search));
export const TILE = { wall: 9, rail: 8, kerb: 9 };       // m: how long each strip is along
const ROW = { wall: 0, rail: 1, kerb: 2 };

// the picture (its four channels are figures, not a colour under a cover: decoded with neither touched); half on a phone
export async function wearPicture(url, half) {
  const file = await fetch(url).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(`${url} ${r.status}`))));
  const b = await createImageBitmap(file, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...(half ? { resizeWidth: 512, resizeHeight: 256, resizeQuality: 'medium' } : {}) });
  const t = new THREE.Texture(b);
  t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; t.needsUpdate = true;
  t.userData.keepImage = true;
  t.name = 'ahvenisto wear';
  return t;
}

const FRAG = /* glsl */ `#include <color_fragment>
{
  float wv = clamp(vWm.y, 0.015, 0.98), ws = vWear.x;
  vec4 w = texture2D(tWear, vec2(vWm.x, (3.0 - uRow + wv) * 0.25));
  diffuseColor.rgb = mix(diffuseColor.rgb, uBare, w.r * min(1.0, ws * 1.15));
  diffuseColor.rgb *= mix(vec3(1.0), vec3(0.58, 0.40, 0.27), w.g * ws * 0.85) * (1.0 - 0.84 * w.b * ws);
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.045, 0.05, 0.026), w.a * ws * 0.72);
  #ifdef WORN_HIT
  if (vWear.y != 0.0) {
    vec4 hit = texture2D(tWear, vec2((vWm.x - vWear.w) * sign(vWear.y), wv * 0.25));
    diffuseColor.rgb = mix(diffuseColor.rgb, hit.rgb * hit.rgb, hit.a * abs(vWear.y));
  }
  #endif
}`;
// mat: a plain (Lambert) material; kind: 'wall', 'rail' or 'kerb'
export function worn(mat, kind, tex) {
  if (!WEAR || !tex) return mat;
  const own = { tWear: { value: tex }, uRow: { value: ROW[kind] }, uTile: { value: TILE[kind] }, uBare: { value: kind === 'rail' ? new THREE.Color(0.22, 0.225, 0.235) : new THREE.Color(0.27, 0.255, 0.24) } };
  const kerb = kind === 'kerb';
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, own);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 aWear;\nvarying vec4 vWear;\nvarying vec2 vWm;\nuniform float uTile;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvWear = aWear;\nvWm = ${kerb ? 'aWear.zw' : 'vec2(position.x / uTile + aWear.z, position.y / 1.1)'};`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${kerb ? '' : '#define WORN_HIT'}\nuniform sampler2D tWear;\nuniform float uRow;\nuniform vec3 uBare;\nvarying vec4 vWear;\nvarying vec2 vWm;`)
      .replace('#include <color_fragment>', FRAG);
  };
  mat.customProgramCacheKey = () => `ahvenisto worn ${kerb ? 'kerb' : 'unit'}`;
  return mat;
}

// a unit's shape with a list of its own a section (the shape's own lists shared, so the card holds them once)
export function withWear(geo, list) {
  const g = new THREE.BufferGeometry();
  for (const k of Object.keys(geo.attributes)) g.setAttribute(k, geo.attributes[k]);
  g.setIndex(geo.index); g.boundingSphere = geo.boundingSphere; g.boundingBox = geo.boundingBox;
  g.setAttribute('aWear', new THREE.InstancedBufferAttribute(list, 4));
  return g;
}

// Where cars leave the road: at each sharp bend, a car that never turned in goes straight on from its braking point, and
// one that turned too late runs wide after the apex; the first barrier on either way is where it is hit. P the lap's
// points, turn how sharply the road turns ahead of each (rad), runs the barriers' { pts }. At most `most`, the sharpest
// bends first, no two within 22 m along one barrier: [{ run, at (m along it), hard 0..1, flip }]
export function impactPlaces(P, turn, runs, most = 10) {
  const N = P.length, peaks = [], out = [];
  for (let i = 0; i < N; i++) {
    if (turn[i] < 0.13) continue;
    let top = true;
    for (let k = 1; k <= 14 && top; k++) if (turn[(i + k) % N] > turn[i] || turn[(i + N - k) % N] >= turn[i]) top = false;
    if (top) peaks.push(i);
  }
  peaks.sort((a, b) => turn[b] - turn[a]);
  const ray = (i, j, far) => {
    const o = P[(i + N) % N], q = P[(j + N) % N], l = Math.hypot(q[0] - o[0], q[1] - o[1]) || 1, dx = (q[0] - o[0]) / l, dz = (q[1] - o[1]) / l;
    let best = null, bt = far;
    for (const run of runs) {
      let along = 0;
      for (let k = 0; k + 1 < run.pts.length; k++) {
        const a = run.pts[k], b = run.pts[k + 1], ex = b[0] - a[0], ez = b[1] - a[1], el = Math.hypot(ex, ez), det = dx * -ez + dz * ex;
        if (Math.abs(det) > 1e-6) {
          const rx = a[0] - o[0], rz = a[1] - o[1], t = (rx * -ez + rz * ex) / det, u = (dx * rz - dz * rx) / det;
          if (t > 4 && t < bt && u >= 0 && u <= 1) { bt = t; best = { run, at: along + u * el, flip: dx * ex + dz * ez < 0 }; }
        }
        along += el;
      }
    }
    return best;
  };
  for (const i of peaks) {
    for (const [a, b, far] of [[i - 8, i - 5, 70], [i + 3, i + 5, 60]]) {
      const h = ray(a, b, far);
      if (!h || out.length >= most || out.some((o) => o.run === h.run && Math.abs(o.at - h.at) < 22)) continue;
      out.push({ ...h, hard: Math.min(1, 0.62 + turn[i] * 0.9), s: i });
    }
  }
  return out;
}
