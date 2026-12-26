// A road's paint, rubbed thin where the wheels pass (Martin, 26 Dec 2026, of eight ideas: "with maybe more focus on 3, 5 and 7", 5 being the lines and crossings that
// wear away in the wheel tracks). The lines are src/world/roads.js's, as they were; here each gets its place in the lane it lies in (how far to the side of the
// lane's middle, how much drives there), and the paint's own program takes the stones' tops out of it where the tyres roll, in chips and then in patches,
// from the same picture the tarmac's wear is read from. No picture and no piece more: a square's lines are one mesh as before, white and yellow in one.
import * as THREE from 'three';
import { STONES_M, WEAR_M } from '../asphalt.js';
import { gravelPile } from '../terrain.js';
import { HALF, chance, readTile } from './shape.js';
import { WEAR } from './look.js';
import { underLeaves } from '../leaftop.js';

const S = 640, FC = 8, N = S / FC, WIDE = 2.7, SEG = 9, LONG = 1.6;
// (the lanes of a whole square as straight pieces, found by cells of 8 m: x0, z0, the way, its length, both ends' tracks and stopping zone)
function lanesOf({ buf, tiles }) {
  const seg = [];
  for (const rec of tiles) {
    const ox = rec.tx * 160, oz = rec.tz * 160;
    for (const L of readTile(buf, rec.at).lanes) for (let i = 0, k = 0; i + 3 < L.p.length; i += 2, k += 3) {
      const dx = L.p[i + 2] - L.p[i], dz = L.p[i + 3] - L.p[i + 1], l = Math.sqrt(dx * dx + dz * dz);
      if (l > 1e-3) seg.push(ox + L.p[i], oz + L.p[i + 1], dx / l, dz / l, l, L.w[k] / 255, L.w[k + 3] / 255, L.w[k + 1] / 255, L.w[k + 4] / 255);
    }
  }
  const n = seg.length / SEG, heads = new Uint32Array(N * N + 1);
  const each = (f) => {
    for (let i = 0; i < n; i++) {
      const o = i * SEG, x0 = seg[o], z0 = seg[o + 1], x1 = x0 + seg[o + 2] * seg[o + 4], z1 = z0 + seg[o + 3] * seg[o + 4];
      const a = Math.max(0, Math.floor((Math.min(x0, x1) - WIDE) / FC)), b = Math.min(N - 1, Math.floor((Math.max(x0, x1) + WIDE) / FC)), c = Math.max(0, Math.floor((Math.min(z0, z1) - WIDE) / FC)), d = Math.min(N - 1, Math.floor((Math.max(z0, z1) + WIDE) / FC));
      for (let j = c; j <= d; j++) for (let k = a; k <= b; k++) f(j * N + k, i);
    }
  };
  each((c) => { heads[c + 1]++; });
  for (let c = 0; c < N * N; c++) heads[c + 1] += heads[c];
  const item = new Uint32Array(heads[N * N]), fill = heads.slice();
  each((c, i) => { item[fill[c]++] = i; });
  return { seg: Float32Array.from(seg), heads, item };
}
// the lane a point lies in: its number, or -1; how much is worn there goes into AT (tracks, stopping zone)
const AT = [0, 0];
function laneAt(F, x, z) {
  if (x < 0 || z < 0 || x >= S || z >= S) return -1;
  const c = Math.floor(z / FC) * N + Math.floor(x / FC), A = F.seg;
  let best = WIDE, at = -1;
  for (let i = F.heads[c]; i < F.heads[c + 1]; i++) {
    const o = F.item[i] * SEG, px = x - A[o], pz = z - A[o + 1], s = px * A[o + 2] + pz * A[o + 3], l = A[o + 4];
    if (s < -0.6 || s > l + 0.6) continue;
    const d = Math.abs(pz * A[o + 2] - px * A[o + 3]);
    if (d < best) { best = d; at = o; const t = Math.min(1, Math.max(0, s / l)); AT[0] = A[o + 5] + (A[o + 6] - A[o + 5]) * t; AT[1] = A[o + 7] + (A[o + 8] - A[o + 7]) * t; }
  }
  return at;
}
// (how long ago a stretch was painted, 0 to 1: streets of some 120 m each their own, going over into one another)
const soft = (t) => t * t * (3 - 2 * t);
function years(x, z) {
  const a = x / 120, b = z / 120, i = Math.floor(a), j = Math.floor(b), s = soft(a - i), t = soft(b - j);
  return (chance(i, j, 5) * (1 - s) + chance(i + 1, j, 5) * s) * (1 - t) + (chance(i, j + 1, 5) * (1 - s) + chance(i + 1, j + 1, 5) * s) * t;
}

const YELLOW = new THREE.Color(0xe6cf78), WHITE = new THREE.Color(0xdedbe6);
let paint = null;
export function paintMaterial() {
  if (paint) return paint;
  paint = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor });
  paint.name = 'worn road paint'; paint.userData.shared = true; paint.userData.pastel = true;
  const swap = (text, a, b) => { if (!text.includes(a)) console.warn('worn paint: no', a); return text.replace(a, b); };
  paint.onBeforeCompile = function (sh, r) {
    Object.getPrototypeOf(this).onBeforeCompile?.call(this, sh, r);
    sh.uniforms.uPile = { value: gravelPile() }; sh.uniforms.uWorn = WEAR.paint;
    sh.vertexShader = swap(swap(sh.vertexShader, '#include <common>', '#include <common>\nattribute vec4 aWear;\nvarying vec4 vWear;\nvarying vec2 vWearAt;'),
      '#include <begin_vertex>', '#include <begin_vertex>\n  vWear = vec4((aWear.x - 0.5) * 6.4, aWear.yzw); vWearAt = (modelMatrix * vec4(position, 1.0)).xz;');
    // (much: 0 fresh paint, 1 none left. Close by it goes stone by stone and patch by patch, further off all of it grows thinner)
    sh.fragmentShader = swap(swap(sh.fragmentShader, '#include <common>', '#include <common>\nprecision highp sampler2DArray;\nuniform sampler2DArray uPile;\nuniform float uWorn;\nvarying vec4 vWear;\nvarying vec2 vWearAt;'),
      '#include <color_fragment>', /* glsl */ `{
      float e = (abs(vWear.x) - ${HALF.toFixed(2)}) / 0.34, tr = exp(-e * e), foot = max(length(dFdx(vWearAt)), length(dFdy(vWearAt)));
      float broad = texture(uPile, vec3(vWearAt / ${(WEAR_M * 1.7).toFixed(2)} + 0.4, 2.0)).a - 0.5;
      float much = clamp((vWear.z + vWear.y * (0.13 + 0.87 * tr)) * uWorn * (1.0 + 0.7 * broad), 0.0, 0.9);
      float left = 1.0 - smoothstep(0.12, 0.88, much), near = 1.0 - smoothstep(0.012, 0.05, foot);
      if (near > 0.0) {
        float c = 0.5 + 0.95 * (texture(uPile, vec3(mat2(0.8, 0.6, -0.6, 0.8) * vWearAt / ${(WEAR_M * 0.3).toFixed(2)}, 2.0)).a - 0.5) + 0.62 * (0.37 - texture(uPile, vec3(vWearAt / ${STONES_M.toFixed(2)}, 1.0)).a) + 0.5 * broad;
        left = mix(left, smoothstep(much - 0.09, much + 0.09, c), near);
      }
      diffuseColor.rgb = mix(${vec(WHITE)}, ${vec(YELLOW)}, step(0.5, vWear.w)) * (1.0 - 0.22 * much);
      diffuseColor.a = left * (1.0 - 0.3 * much);
      if (diffuseColor.a < 0.004) discard;
    }`);
  };
  paint.customProgramCacheKey = () => 'worn road paint';
  return underLeaves(paint);
}
const vec = (c) => `vec3(${c.r.toFixed(4)}, ${c.g.toFixed(4)}, ${c.b.toFixed(4)})`;

/** a: a square's lines as roads.js has them (x1, z1, x2, z2, level, width; a yellow one's under 0); top(x, z, level): the road's height. In steps. */
export function* wornLines(sector, a, top, late) {
  const F = lanesOf(sector.wear), n = a.length / 6, X0 = sector.x0, Z0 = sector.z0;
  yield;
  let room = Math.ceil(n * 1.3) + 16, m = 0, pos = new Float32Array(room * 12), wear = new Uint8Array(room * 16);
  const quad = (x1, z1, x2, z2, lv, w, yellow) => {
    if (m === room) { room = Math.ceil(room * 1.5); const p = new Float32Array(room * 12), q = new Uint8Array(room * 16); p.set(pos); q.set(wear); pos = p; wear = q; }
    const l = Math.sqrt((x2 - x1) * (x2 - x1) + (z2 - z1) * (z2 - z1)) || 1, nx = -(z2 - z1) / l * w / 2, nz = (x2 - x1) / l * w / 2, mx = (x1 + x2) / 2 - X0, mz = (z1 + z2) / 2 - Z0;
    const y1 = top(x1, z1, lv) + 0.06, y2 = top(x2, z2, lv) + 0.06, o = lv === 0 ? laneAt(F, mx, mz) : -1, k = m++ * 12, old = years(mx + X0, mz + Z0);
    const put = (i, x, y, z) => {
      pos[k + i * 3] = x; pos[k + i * 3 + 1] = y; pos[k + i * 3 + 2] = z;
      const q = (k + i * 3) / 3 * 4, d = o < 0 ? 3.2 : (z - Z0 - F.seg[o + 1]) * F.seg[o + 2] - (x - X0 - F.seg[o]) * F.seg[o + 3];
      wear[q] = Math.min(255, Math.max(0, Math.round((d / 6.4 + 0.5) * 255)));
      // (what is rubbed off in the tracks, more where cars brake over it; and everywhere a little, by its age)
      wear[q + 1] = o < 0 ? 0 : 255 * Math.min(0.72, (0.2 + 0.6 * AT[0] + 0.2 * AT[1]) * (0.6 + 0.6 * old));
      wear[q + 2] = 255 * (0.14 + 0.26 * old);
      wear[q + 3] = yellow ? 255 : 0;
    };
    put(0, x1 - nx, y1, z1 - nz); put(1, x1 + nx, y1, z1 + nz); put(2, x2 - nx, y2, z2 - nz); put(3, x2 + nx, y2, z2 + nz);
  };
  for (let i = 0; i < n; i++) {
    const o = i * 6, x1 = a[o], z1 = a[o + 1], x2 = a[o + 2], z2 = a[o + 3], lv = a[o + 4], w = a[o + 5], dx = x2 - x1, dz = z2 - z1, l = Math.sqrt(dx * dx + dz * dz);
    // (a line that runs across the lanes, a stop line, goes in pieces: each has the lane it lies in)
    let parts = 1;
    if (l > LONG * 1.1 && lv === 0) { const k = laneAt(F, (x1 + x2) / 2 - X0, (z1 + z2) / 2 - Z0); if (k >= 0 && Math.abs(F.seg[k + 2] * dx + F.seg[k + 3] * dz) < 0.7 * l) parts = Math.ceil(l / LONG); }
    for (let k = 0; k < parts; k++) quad(x1 + dx * k / parts, z1 + dz * k / parts, x1 + dx * (k + 1) / parts, z1 + dz * (k + 1) / parts, lv, Math.abs(w), w < 0);
    if ((i & 63) === 63 && late()) yield;
  }
  const many = m * 4 > 65535, idx = many ? new Uint32Array(m * 6) : new Uint16Array(m * 6), nor = new Int8Array(m * 16);
  for (let i = 0; i < m; i++) { const q = i * 6, v = i * 4; idx[q] = v; idx[q + 1] = v + 1; idx[q + 2] = v + 2; idx[q + 3] = v + 2; idx[q + 4] = v + 1; idx[q + 5] = v + 3; }
  for (let i = 1; i < nor.length; i += 4) nor[i] = 127;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos.slice(0, m * 12), 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
  geo.setAttribute('aWear', new THREE.BufferAttribute(wear.slice(0, m * 16), 4, true));
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  const mesh = new THREE.Mesh(geo, paintMaterial());
  mesh.name = 'road paint'; mesh.renderOrder = -1; mesh.receiveShadow = true; mesh.matrixAutoUpdate = false;
  return mesh;
}
