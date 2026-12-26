// The gravel Ahvenisto's rallycross cars drag out onto the tarmac (Martin, 26 Dec 2026: "in the end of the gravel when going over the track. let there
// be quite afew meters trailing gravel, like in thge vids"; in the recordings of 1995 and 1999 pale dust and stones run on for some 15 to 25 m from
// both gravels' ends, in streaks along the cars' way, and the gravel ends in tongues, not in a line). One strip at each end, a net of 1 m squares
// from 9 m before the end on, where it comes in,, each corner with its metres from the gravel: how much lies there is worked out in the pixel, no picture. It is
// there for a car on the rallycross alone, as the shared gravel is (RX_THERE), and only for the eye: the tarmac under it grips as ever.
import * as THREE from 'three';
import COURSE from '../../race/ahvrx.json';
import { cardOnly } from '../cardonly.js';
import { drivenLine, onGravel, RX_THERE } from './rallycross.js';

const LONG = 42, BEFORE = 9, WIDE = 7;                    // m past the gravel's end, before it, to each side of the driven line
const ENDS = COURSE.gravel.map(([, b]) => b);
const THERE = { value: 0 };
let strips = [];

function trailMaterial() {
  const m = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 });
  const prev = m.onBeforeCompile, key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, r) {
    prev.call(this, s, r);
    s.uniforms.uThere = THERE;
    s.vertexShader = 'attribute vec4 aTrail;\nvarying vec4 vTrail;\nvarying vec3 vTrAt;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vTrail = aTrail; vTrAt = vec3(position.xz, length(mvPosition.xyz));');
    s.fragmentShader = `uniform float uThere;
varying vec4 vTrail;
varying vec3 vTrAt;
float trh(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float trn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(trh(i), trh(i + vec2(1.0, 0.0)), f.x), mix(trh(i + vec2(0.0, 1.0)), trh(i + 1.0), f.x), f.y); }
` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  {
    // vTrail: metres from the gravel's end, metres along the way, metres to the side of the driven line, 0 at the strip's sides
    float d = vTrail.x, o = vTrail.z, px = vTrAt.z * 0.0015;
    float broad = trn(vec2(o * 1.1, vTrail.y * 0.09)), fine = trn(vec2(o * 4.7, vTrail.y * 0.22 + 7.0)), lump = trn(vTrAt.xy * 1.7);
    // the tongues: whole at the end, torn out along the way; and the two wheel tracks, which carry it furthest
    float on = exp(-o * o / 9.0), run = 3.5 + 15.0 * on * (0.3 + broad) + 12.0 * smoothstep(0.5, 0.85, fine) * on;
    float lies = exp(-max(d, 0.0) / run) * (0.35 + 1.25 * (0.4 * broad + 0.6 * fine)) + (1.0 - smoothstep(-0.6, 1.8, d - 2.2 * lump));
    lies *= (1.0 - smoothstep(26.0, 41.0, d)) * vTrail.w * smoothstep(0.15, 0.85, vTrail.w + 0.7 * (0.5 * lump + 0.5 * fine - 0.5));
    // stones: one or none in each cell, two sizes; where one is under a pixel, their mean
    vec2 a = vTrAt.xy * 21.0, b = mat2(0.8, 0.6, -0.6, 0.8) * vTrAt.xy * 9.0;
    float ha = trh(floor(a)), hb = trh(floor(b) + 3.7), na = smoothstep(0.5, 1.5, px * 21.0), nb = smoothstep(0.5, 1.5, px * 9.0);
    float sa = step(ha, lies * 0.8) * (1.0 - smoothstep(0.26, 0.42, length(fract(a) - 0.5 - 0.2 * (vec2(trh(floor(a) + 1.3), trh(floor(a) + 5.1)) - 0.5))));
    float sb = step(hb, lies * 0.3) * (1.0 - smoothstep(0.2, 0.4, length(fract(b) - 0.5 - 0.3 * (vec2(trh(floor(b) + 2.3), trh(floor(b) + 6.1)) - 0.5))));
    float stones = max(mix(sa, lies * 0.28, na), mix(sb, lies * 0.08, nb)), dust = smoothstep(0.05, 0.85, lies) * (0.75 + 0.4 * lump);
    vec3 grit = vec3(0.40, 0.335, 0.285) * (0.8 + 0.4 * lump);
    diffuseColor.rgb = mix(grit, vec3(0.55, 0.47, 0.40) * (0.55 + 0.8 * mix(ha, 0.5, na)), stones * 0.8);
    diffuseColor.a = uThere * clamp(max(0.92 * stones, dust), 0.0, 1.0);
    if (diffuseColor.a < 0.01) discard;
  }`);
  };
  m.customProgramCacheKey = function () { return key.call(this) + '|rxtrail'; };
  return m;
}

export function* rallycrossTrail(group, world, haze) {
  const line = drivenLine(), mat = trailMaterial(), cols = WIDE * 2, rows = LONG + BEFORE;
  for (const end of ENDS) {
    const n = (rows + 1) * (cols + 1), pos = new Float32Array(n * 3), nor = new Float32Array(n * 3), tr = new Float32Array(n * 4), idx = [];
    for (let j = 0; j <= cols; j++) {
      // (its side's own metres from the gravel: the end lies aslant)
      const o = WIDE - j, at = [];
      let last = -99;
      for (let q = -16; q <= LONG; q++) { const p = line.at(end + q, o); if (onGravel(p[0], p[1])) last = q; if (q >= -BEFORE) at.push(p); }
      for (let q = 0; q <= rows; q++) {
        const k = q * (cols + 1) + j, [x, z] = at[q];
        pos[k * 3] = x; pos[k * 3 + 1] = world.heightAt(x, z) + 0.025; pos[k * 3 + 2] = z; nor[k * 3 + 1] = 1;
        tr[k * 4] = last > -99 ? q - BEFORE - last : 0; tr[k * 4 + 1] = q; tr[k * 4 + 2] = o; tr[k * 4 + 3] = j && j < cols && last > -99 ? Math.min(1, q / 8) : 0;       // (nothing where a side never was on gravel)
        if (q < rows && j < cols) idx.push(k, k + 1, k + cols + 1, k + 1, k + cols + 2, k + cols + 1);
      }
      yield;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('aTrail', new THREE.BufferAttribute(tr, 4)); g.setIndex(idx);
    g.computeBoundingSphere(); g.setDrawRange(0, 0);
    const m = new THREE.Mesh(cardOnly(g), mat);
    m.name = 'ahvenisto rallycross trail'; m.renderOrder = 1; m.matrixAutoUpdate = false; m.receiveShadow = true; m.userData.within = 200;
    haze.inAside(m, false);
    strips.push(m); group.add(m);
    yield;
  }
  rallycrossTrailPut();
}
// (whenever RX_THERE.up may have changed: rallycross.js)
export function rallycrossTrailPut() {
  if (THERE.value === RX_THERE.up && THERE.value) return;
  THERE.value = RX_THERE.up;
  for (const m of strips) m.geometry.setDrawRange(0, RX_THERE.up ? Infinity : 0);
}
