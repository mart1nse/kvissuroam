// The fine bits that lie on a track's tarmac off the line (src/race/litter.js has the coarse ones a wheel throws): crumbs of rubber,
// grit, pine needles, soil, the powder swept over an oil spill, and a film of dust. They are pictures of real bits: hundreds of
// each modelled in Blender and lit there by the evening's sun as it stands over the track, each with its own shadow
// (tools/race/blender/litter.py -> public/data/litter/tiles.webp, 1.2 m of ground a picture, joining on to itself).
//
// Beside a bit's colour the picture says the bit's rank among all of its kind there: where little lies the few of high rank
// show, where much lies all of them, so it thins out bit by bit and never fades like paint. How much of each kind lies
// where is the place's own word (`weigh`), at some fourteen points across the road every two metres; between those a slow noise breaks
// it up. Past the distance where a bit is smaller than a pixel its mean stands there, and a little further on nothing.
//
// Drawn as strips on the road, a mesh every 24 lap points, only where something lies, only near the camera. Nothing of it is asked by the
// physics, and the ground's own program is not touched. The dust is no brighter than the road it lies on: it takes the shine off it.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze } from '../still.js';
import { cardOnlyData, letGo } from '../world/cardonly.js';
import { createShelf } from '../world/shelf.js';
import { slopeLift } from '../world/tln/multiply.js';

const DRAWN = 6;                            // rubber, grit, needles, soil, powder, dust: the order everywhere here
export const KINDS = 7;                     // and, never drawn, how readily dust flies up under a wheel there (1, unless the place says less)
const LAYERS = 5, TILE = 1.5, SRC = 512;           // (a picture is 1.2 m of bits, laid a quarter larger: seen from the car they are to be told apart)
const STRETCH = 24;                         // lap points a mesh
// a picture's bits and their shadows: the share of the ground they cover when all of them show, and their mean colour (linear)
const COVER = [0.080, 0.094, 0.125, 0.108, 0.109];
const MEAN = [[0.020, 0.020, 0.020], [0.081, 0.077, 0.070], [0.080, 0.054, 0.030], [0.040, 0.038, 0.022], [0.115, 0.107, 0.090]];
const GAIN = [2.4, 1.7, 1.6, 1.8, 1.3];  // (rubber that has lain there is grey with dust: as black as it is made it reads as holes in the road)
const f3 = (a) => `vec3(${a.map((v) => v.toFixed(3)).join(', ')})`;

let picture = null;                         // { tex, done }
// the five pictures as one pile: colour, and in the alpha each bit's rank
function* pile(phone) {
  if (picture) { while (!picture.done) yield 'wait'; return picture.tex; }
  picture = { tex: null, done: false };
  let img = null, over = false;
  fetch(`${import.meta.env.BASE_URL}data/litter/tiles.webp`).then((r) => { if (!r.ok) throw new Error(r.status); return r.blob(); }).then((b) => createImageBitmap(b)).then((b) => { img = b; }).catch((e) => { console.warn(`the track's fine litter could not be loaded (${e.message})`); }).finally(() => { over = true; });
  while (!over) yield 'wait';
  if (!img) { picture.done = true; return null; }
  const px = phone ? 256 : SRC, data = new Uint8Array(px * px * 4 * LAYERS), cv = document.createElement('canvas');
  cv.width = cv.height = px;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const read = (k, row) => { cx.drawImage(img, k * SRC, row * SRC, SRC, SRC, 0, 0, px, px); return cx.getImageData(0, 0, px, px).data; };
  const put = (from, k, what) => { for (let i = 0, o = k * px * px * 4, n = px * px * 4; i < n; i += 4) { if (what) data[o + i + 3] = from[i]; else { data[o + i] = from[i]; data[o + i + 1] = from[i + 1]; data[o + i + 2] = from[i + 2]; } } };
  for (let k = 0; k < LAYERS; k++) for (let row = 0; row < 2; row++) { yield 'frame'; put(read(k, row), k, row); }
  img.close?.(); cv.width = cv.height = 0;
  const tex = new THREE.DataArrayTexture(data, px, px, LAYERS);
  tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.magFilter = THREE.LinearFilter; tex.minFilter = THREE.LinearMipmapLinearFilter;
  tex.generateMipmaps = true; tex.anisotropy = phone ? 2 : 8; tex.name = 'track litter'; tex.needsUpdate = true;
  cardOnlyData(tex);
  yield 'frame'; jobs.sendNow(tex); yield;
  picture.tex = tex; picture.done = true;
  return tex;
}

const REACH = { value: 40 };
// pale: how much lighter than black the dustiest of the rubber is (1: none of it)
function material(tex, phone, pale) {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  m.name = 'track litter, fine'; m.userData.shared = true;
  m.onBeforeCompile = (s) => {
    s.uniforms.uLitPics = { value: tex }; s.uniforms.uLitReach = REACH;
    s.vertexShader = 'attribute vec4 aLit;\nattribute vec4 aLit2;\nvarying vec4 vLit;\nvarying vec2 vLit2;\nvarying vec3 vLitP;\n' + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
  vLit = aLit; vLit2 = aLit2.xy; vLitP = vec3(position.xz, length(mvPosition.xyz));
  { ${slopeLift(0.05)}  gl_Position = projectionMatrix * mvPosition; }`);
    const lay = (k, w) => `  if (${w} > 0.004) litOver(litAt(vec3(uv, ${k.toFixed(1)}), lod, tiny) * vec4(vec3(${GAIN[k].toFixed(2)}${k ? '' : ' * grey'}), 1.0), ${w} * drift, ${COVER[k].toFixed(3)}, ${f3(MEAN[k])}${k ? '' : ' * greys'}, tiny);\n`;
    s.fragmentShader = `uniform highp sampler2DArray uLitPics;
uniform float uLitReach;
varying vec4 vLit;
varying vec2 vLit2;
varying vec3 vLitP;
vec4 litSum;
float lith(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float litn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(lith(i), lith(i + vec2(1.0, 0.0)), f.x), mix(lith(i + vec2(0.0, 1.0)), lith(i + 1.0), f.x), f.y); }
// (a picture at a size worked out once for all of them, the mean of the two ways a pixel lies: read plainly each took up to 8 along the slant, and Windows' compiler
// takes a plain read out of its branch; and none where a bit is under a pixel, as their mean stands there)
vec4 litAt(vec3 at, float lod, float tiny) { return tiny < 1.0 ? textureLod(uLitPics, at, max(0.0, lod - 0.4)) : vec4(0.0); }
// (t: a bit's colour and rank; w: how much lies here; share, mean: what stands for them all where one is under a pixel)
void litOver(vec4 t, float w, float share, vec3 mean, float tiny) {
  w = min(w, 1.0);
  float cut = 1.0 - 0.66 * w, a = smoothstep(cut - 0.08, cut + 0.08, t.a) * smoothstep(0.0, 0.05, w);
  a *= mix(0.62, 1.0, smoothstep(0.004, 0.03, t.g));      // (a bit's shadow is not black: the sky still lights the road in it)
  a = mix(a, share * w, tiny);
  vec3 c = mix(t.rgb, mean, tiny);
  litSum.rgb = mix(litSum.rgb, c, a); litSum.a += a * (1.0 - litSum.a);
}
` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  {
    if (vLit.x + vLit.y + vLit.z + vLit.w + vLit2.x + vLit2.y < 0.004 || vLitP.z > uLitReach) discard;       // (nothing lies here: nothing is worked out)
    vec2 uv = vLitP.xy / ${TILE.toFixed(1)};
    vec2 ax = dFdx(uv) * ${(phone ? 256 : SRC).toFixed(1)}, ay = dFdy(uv) * ${(phone ? 256 : SRC).toFixed(1)};
    float lod = 0.25 * log2(max(dot(ax, ax) * dot(ay, ay), 1e-12)), tiny = smoothstep(0.7, 2.7, lod);
    float n1 = litn(vLitP.xy * 0.43), n2 = litn(vLitP.xy * 1.9), drift = 0.25 + 1.0 * n1 * n1 + 0.75 * n2;
    // the film of dust first, in soft blotches, the bits lying over it
    float film = vLit2.y * (0.35 + 0.9 * n1) * (0.7 + 0.6 * n2);
    litSum = vec4(0.112, 0.102, 0.088, 0.30 * min(film, 1.0));
    litSum.rgb *= 0.85 + 0.3 * n2;
    float grey = ${pale > 1 ? `mix(1.0, ${pale.toFixed(1)}, smoothstep(0.3, 0.75, litn(vLitP.xy * 23.0)))` : '1.0'}, greys = ${pale > 1 ? (1 + 0.45 * (pale - 1)).toFixed(2) : '1.0'};
    // (where much rubber lies it lies all over, with bits twice as large among it: the ridge beside a racing line, seen on as a dark streak where each is too small)
    if (vLit.x > 0.3) {
      float much = min(1.0, (vLit.x - 0.3) * 1.6) * (0.55 + 0.45 * min(drift, 1.2));
      litOver(vec4(${f3(MEAN[0])}, 1.0), much, 0.14, ${f3(MEAN[0])} * greys, 1.0);
      float far = smoothstep(0.7, 2.7, lod - 0.9);
      litOver(litAt(vec3(uv.yx * 0.53 + 0.37, 0.0), lod - 0.9, far) * vec4(vec3(${GAIN[0].toFixed(2)} * grey), 1.0), much, 0.34, ${f3(MEAN[0])} * greys, far);
    }
${lay(0, 'vLit.x * mix(1.0, max(1.0, drift) / max(drift, 0.01), vLit.x * vLit.x)')}${lay(3, 'vLit.w')}${lay(1, 'vLit.y')}${lay(4, 'vLit2.x')}${lay(2, 'vLit.z')}    litSum.a *= 1.0 - smoothstep(uLitReach * 0.6, uLitReach, vLitP.z);
    if (litSum.a < 0.004) discard;
    diffuseColor = litSum;
  }`);
  };
  m.customProgramCacheKey = () => `track-litter-fine${phone ? 'p' : ''}${pale}`;
  return m;
}

// group: where the strips go; P: the lap's points ([x, z]); NORM: each point's way across the road (unit, to its + side);
// left, right: Float32Array, how far the tarmac reaches to the - and the + side of each point, in metres (both positive);
// y(x, z, i): the road's top; weigh(i, o, W): writes how much of each of the six kinds lies at lap point i, o metres to its + side,
// 0 to 1, into W, and W[6], how readily dust flies up there (left alone: 1); cols: where it is asked and drawn, if the place knows better than even shares of each half (a
// narrow ridge on a wide road would fall between those): a Float32Array of as many metres to the + side for each lap point, in order; pale: `material`. Returns { under(x, z, y, i, W): the same as laid, read back for a wheel at (x, z), and the lap point it is by, or -1;
// reach(m) }.
export function* layFine(group, { P, NORM, left, right, Y, y, weigh, phone, cols = null, pale = 1 }) {
  const N = P.length, F = phone ? [-1, -0.94, -0.84, -0.68, -0.42, 0, 0.42, 0.68, 0.84, 0.94, 1] : [-1, -0.955, -0.89, -0.8, -0.68, -0.52, -0.32, -0.1, 0.1, 0.32, 0.52, 0.68, 0.8, 0.89, 0.955, 1];
  const C = cols ? cols.length / N : F.length, W = new Float32Array(KINDS), w8 = new Uint8Array(N * C * KINDS);
  const off = (i, c) => (cols ? cols[i * C + c] : F[c] < 0 ? F[c] * left[i] : F[c] * right[i]);
  for (let i = 0; i < N; i++) {
    for (let c = 0; c < C; c++) { W.fill(0); W[6] = 1; weigh(i, off(i, c), W); for (let k = 0, o = (i * C + c) * KINDS; k < KINDS; k++) w8[o + k] = Math.round(255 * Math.max(0, Math.min(1, W[k]))); }
    if (jobs.late()) yield;
  }
  const tex = yield* pile(phone), mat = tex ? material(tex, phone, pale) : null, meshes = [], on = createShelf(group, phone);
  REACH.value = phone ? 22 : 42;
  const some = (i, c) => { for (let k = 0, o = (i * C + c) * KINDS; k < DRAWN; k++) if (w8[o + k] > 1) return true; return false; };
  for (let s = 0; mat && s < N; s += STRETCH) {
    const n = Math.min(STRETCH, N - s), vid = new Int16Array((n + 1) * C).fill(-1), pos = [], nor = [], a = [], b = [], idx = [];
    const vert = (r, c) => {
      const q = r * C + c;
      if (vid[q] >= 0) return vid[q];
      const i = (s + r) % N, o = off(i, c), x = P[i][0] + NORM[i][0] * o, z = P[i][1] + NORM[i][1] * o, h = y(x, z, i), e = 0.6;
      const gx = (y(x + e, z, i) - y(x - e, z, i)) / (2 * e), gz = (y(x, z + e, i) - y(x, z - e, i)) / (2 * e), l = 127 / Math.sqrt(1 + gx * gx + gz * gz), k = (i * C + c) * KINDS;
      pos.push(x, h + 0.006, z); nor.push(-gx * l, l, -gz * l, 0); a.push(w8[k], w8[k + 1], w8[k + 2], w8[k + 3]); b.push(w8[k + 4], w8[k + 5], 0, 0);
      return (vid[q] = pos.length / 3 - 1);
    };
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < C - 1; c++) {
        const i = (s + r) % N, j = (i + 1) % N;
        if (!(some(i, c) || some(i, c + 1) || some(j, c) || some(j, c + 1))) continue;
        const v0 = vert(r, c), v1 = vert(r, c + 1), v2 = vert(r + 1, c), v3 = vert(r + 1, c + 1);
        idx.push(v0, v1, v2, v1, v3, v2);
      }
      if (jobs.late()) yield;
    }
    if (!idx.length) continue;
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nor), 4, true));
    g.setAttribute('aLit', new THREE.BufferAttribute(new Uint8Array(a), 4, true)); g.setAttribute('aLit2', new THREE.BufferAttribute(new Uint8Array(b), 4, true));
    // (which way round the road's + side is: the strips are to be seen from above)
    const up = (pos[idx[1] * 3 + 2] - pos[idx[0] * 3 + 2]) * (pos[idx[2] * 3] - pos[idx[0] * 3]) - (pos[idx[1] * 3] - pos[idx[0] * 3]) * (pos[idx[2] * 3 + 2] - pos[idx[0] * 3 + 2]);
    if (up < 0) for (let k = 0; k < idx.length; k += 3) { const t = idx[k + 1]; idx[k + 1] = idx[k + 2]; idx[k + 2] = t; }
    g.setIndex(new THREE.BufferAttribute(new Uint16Array(idx), 1)); g.computeBoundingSphere();
    for (const q of [...Object.values(g.attributes), g.index]) q.onUpload(letGo);
    const m = new THREE.Mesh(g, mat);
    m.name = 'track litter, fine'; m.matrixAutoUpdate = false; m.receiveShadow = true; m.renderOrder = 2.2; m.userData.within = REACH.value; haze.inAside(m, false);
    meshes.push(m); on.add(m);
    yield;
  }
  yield* on.flush();
  // the lap point nearest to (x, z, y): near `i` if one is given, else anywhere (the lap may cross itself: a bridge)
  const nearest = (x, z, y0, i) => {
    let b = -1, bd = 1e9;
    if (i >= 0) { for (let k = -9; k <= 9; k++) { const j = (i + k + N) % N, dx = P[j][0] - x, dz = P[j][1] - z, d = dx * dx + dz * dz; if (d < bd) { bd = d; b = j; } } if (bd < 170 && Math.abs(Y[b] - y0) < 2.5) return b; }
    b = -1; bd = 260;
    for (let j = 0; j < N; j++) { const dx = P[j][0] - x, dz = P[j][1] - z, d = dx * dx + dz * dz; if (d < bd && Math.abs(Y[j] - y0) < 2.5) { bd = d; b = j; } }
    return b;
  };
  return {
    nearest, meshes, count: meshes.length,
    get reach() { return REACH.value; }, set reach(m) { if (m === REACH.value) return; REACH.value = m; for (const q of meshes) q.userData.within = m; },
    // (between two of the points across, the nearest one along: a wheel does not feel the difference)
    under(x, z, i, out) {
      const o = (x - P[i][0]) * NORM[i][0] + (z - P[i][1]) * NORM[i][1], f = o < 0 ? o / left[i] : o / right[i];
      if (f < -1.02 || f > 1.02) { for (let k = 0; k < KINDS; k++) out[k] = 0; return o; }
      let c = 0;
      if (cols) while (c < C - 2 && cols[i * C + c + 1] < o) c++; else while (c < C - 2 && F[c + 1] < f) c++;
      const t = Math.max(0, Math.min(1, cols ? (o - cols[i * C + c]) / (cols[i * C + c + 1] - cols[i * C + c] || 1) : (f - F[c]) / (F[c + 1] - F[c]))), a = (i * C + c) * KINDS;
      for (let k = 0; k < KINDS; k++) out[k] = (w8[a + k] * (1 - t) + w8[a + k + KINDS] * t) / 255;
      return o;
    },
  };
}
