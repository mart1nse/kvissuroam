// The clipping zones of a drift course (Ahvenisto's nine, Biķernieki's six), lit on the road (Martin, 26 Dec 2026: "also soem highligths for the clipping zones? minimal but
// still nice UX, some animation small and quick once hit etc"). One piece, one program, no picture:
//  - a thin line of light round each zone, so faint while nobody drifts that it only says where they are, clearer once a run is on; the next one
//    clearer still, with a soft sheen going along it the way it is driven;
//  - a wheel in it: a flash and one ring of light that runs outwards, gone in half a second (POP), and an outside zone fills along its length
//    behind the wheel that goes through it;
//  - behind the car it keeps the colour of what it was worth: magenta for PERFECT, cyan for a part of it, a dim violet for a miss.
// Added light on the road, nothing solid; what a run is worth is driftrun.js's alone.
import * as THREE from 'three';
import { keepAlpha } from '../fogblack.js';
import { fader } from './fade.js';
import { PERFECT } from './driftrun.js';

const DEEP = -500;                          // where a zone lies until its own ground is in
const EDGE = 1.7, POP = 0.5;                // m round a zone that the ring has to run out over, s it takes

// a zone as a strip: rows of [left, right] corners along the way it is driven
function strip(ring, onCourse) {
  const h = ring.length / 2, d = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const r = ring.length === 4 && d(ring[0], ring[1]) < d(ring[1], ring[2]) ? [ring[1], ring[2], ring[3], ring[0]] : ring;
  const rows = []; for (let i = 0; i < h; i++) rows.push([r[i], r[2 * h - 1 - i]]);
  const at = {}, s = (row) => onCourse((row[0][0] + row[1][0]) / 2, (row[0][1] + row[1][1]) / 2, at).s;
  return s(rows[0]) > s(rows[h - 1]) ? rows.reverse() : rows;
}

const VERT = (N) => /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute vec4 aBox;       // (m along it and across, its length and width)
attribute float aZ;
uniform vec4 uZone[${N}];
varying vec4 vBox;
varying vec4 vZ;
void main() {
  vBox = aBox; vZ = uZone[int(aZ + 0.5)];
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  #include <fog_vertex>
  mvPosition.xyz *= max(0.05, 1.0 - 0.35 / max(length(mvPosition.xyz), 0.6));
  gl_Position = projectionMatrix * mvPosition;
}`;
// The course's two lines (Martin, 2 Jan 2027, of Biķernieki's: "show drift finish line aswell"): where the scoring begins a plain bar of light across the road, where it ends a
// chequered one, brighter once a run is on. Pieces of the same mesh after the zones (`lines`), w over 1.5: 2 the first, 3 the finish. A course without them has the program it had.
const START_W = 0.3, CHECK = 0.45, FINISH_W = 3 * CHECK;      // m along the road
const BARS = /* glsl */ `
  if (vZ.w > 1.5) {
    float lit = mix(0.42, 1.0, smoothstep(0.0, 1.0, vZ.x)) + 0.35 * smoothstep(1.0, 2.0, vZ.x), body = inn;
    vec3 tint = vec3(1.0, 0.93, 0.86);
    if (vZ.w > 2.5) {
      vec2 e = vBox.xy / ${CHECK.toFixed(2)}, f = max(fwidth(e), 1e-4), t = abs(fract(e * 0.5) - 0.5) * 2.0 - 0.5, k = clamp(t / f + 0.5, 0.0, 1.0);
      k = mix(k, vec2(0.5), smoothstep(0.5, 1.5, f));          // (squares under a pixel: their mean)
      body *= k.x * (1.0 - k.y) + k.y * (1.0 - k.x);
      tint = vec3(1.0, 0.96, 0.94);
    }
    c = tint * (body * 0.85 + line * 0.35 * step(2.5, vZ.w)) * lit + vec3(1.0, 0.45, 0.75) * halo * 0.22 * lit;
  }`;
const FRAG = (R, lines) => /* glsl */ `
#include <common>
#include <fog_pars_fragment>
varying vec4 vBox;
varying vec4 vZ;           // (x: 0 only there, 1 to come, 2 the next one, 3 done, eased between; y: how far along it a wheel has filled it, or what it was worth once done; z: s since a wheel came into it; w: 1 where a miss)
uniform float uOn, uT;
void main() {
  vec2 h = vBox.zw * 0.5, q = abs(vBox.xy - h) - h + ${R};
  float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - ${R};
  // (the line never under a pixel wide, fainter for what it is drawn wider)
  float px = max(length(vec2(dFdx(d), dFdy(d))), 1e-4), w = max(0.055, px * 0.75), line = (1.0 - smoothstep(w * 0.5, w * 1.5, abs(d))) * min(1.0, 0.11 / w + 0.25);
  float inn = 1.0 - smoothstep(-0.02, px + 0.02, d), halo = exp(-max(d, 0.0) * 4.5) * (1.0 - inn), to = smoothstep(0.0, 1.0, vZ.x), next = clamp(vZ.x - 1.0, 0.0, 1.0) * (1.0 - clamp(vZ.x - 2.0, 0.0, 1.0)), done = clamp(vZ.x - 2.0, 0.0, 1.0);
  vec3 cyan = vec3(0.18, 0.85, 1.0), hot = vec3(1.0, 0.22, 0.78), miss = vec3(0.42, 0.22, 0.62), warm = vec3(1.0, 0.93, 0.82);
  // to come, and the next one with its sheen
  float u = vBox.x / vBox.z, run = fract(uT * 0.55) * 1.7 - 0.35, sheen = exp(-pow((u - run) * vBox.z / 0.9, 2.0));
  vec3 c = cyan * (line * mix(0.30, 0.62, to) + halo * 0.10 * to + inn * 0.035 * to);
  c += cyan * next * (line * (0.7 + 1.2 * sheen) + halo * 0.26 + inn * (0.10 + 0.22 * sheen));
  // filled behind the wheel
  float full = inn * step(0.001, vZ.y) * (1.0 - smoothstep(vZ.y - 0.02, vZ.y + 0.02, u)) * (1.0 - done);
  c += hot * full * 0.5;
  // done: the colour of what it was worth
  vec3 worth = vZ.w > 0.5 ? miss : mix(cyan, hot, smoothstep(${(PERFECT - 0.35).toFixed(2)}, ${PERFECT.toFixed(2)}, vZ.y));
  c = mix(c, worth * (line * (vZ.w > 0.5 ? 0.45 : 1.0) + inn * (vZ.w > 0.5 ? 0.05 : 0.12 + 0.30 * vZ.y) + halo * 0.12), done);
  // the wheel came in: a flash, a ring running out
  float a = vZ.z / ${POP.toFixed(2)};
  if (a < 1.0) {
    float r = ${EDGE.toFixed(1)} * (1.0 - (1.0 - a) * (1.0 - a)) * 0.92, k = (1.0 - a) * (1.0 - a);
    c += warm * k * (inn * 0.55 + line * 0.8) + mix(hot, warm, k) * (1.0 - smoothstep(0.02, 0.10 + px, abs(d - r))) * k * 1.3;
  }
${lines ? BARS : ''}
  #ifdef USE_FOG
    c *= 1.0 - smoothstep(fogNear, fogFar, vFogDepth);
  #endif
  gl_FragColor = vec4(c, uOn);
}`;

// a line across the road, [[x, z], [x, z]], as a zone's outline: a point a metre, `deep` m on along the course
function bar([a, b], deep, onCourse) {
  const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(2, Math.round(l)), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2, at = {};
  let nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
  const s0 = onCourse(mx - nx, mz - nz, at).s; if (onCourse(mx + nx, mz + nz, at).s < s0) { nx = -nx; nz = -nz; }
  const row = (o) => Array.from({ length: n + 1 }, (_, i) => [a[0] + (b[0] - a[0]) * i / n + nx * o, a[1] + (b[1] - a[1]) * i / n + nz * o]);
  return [...row(0), ...row(deep).reverse()];
}

// lines: [where the scoring begins, where it ends], each from one side of the road to the other; none at Ahvenisto
// C: the course (driftCourse in driftrun.js); round: m, how far its corners are rounded (none at Ahvenisto)
export function createZoneLights(scene, world, { onCourse, ZONES, round = 0, lines = null }) {
  const ALL = lines ? [...ZONES, ...lines.map((l, i) => ({ ring: bar(l, i ? FINISH_W : START_W, onCourse) }))] : ZONES, NZ = ZONES.length, N = ALL.length;
  const pos = [], box = [], zi = [], idx = [], from = [], roof = (x, z) => (world.topAt ? world.topAt(x, z, 1) : world.heightAt(x, z));      // (the first zone lies on the tunnel's deck)
  ALL.forEach((Z, k) => {
    const rows = strip(Z.ring, onCourse), us = [0], mid = (r) => [(r[0][0] + r[1][0]) / 2, (r[0][1] + r[1][1]) / 2];
    for (let i = 1; i < rows.length; i++) { const a = mid(rows[i - 1]), b = mid(rows[i]); us.push(us[i - 1] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
    const long = us[us.length - 1], wide = rows.reduce((t, r) => t + Math.hypot(r[1][0] - r[0][0], r[1][1] - r[0][1]), 0) / rows.length, all = [];
    // (a row a margin before it and one after, straight on)
    const on = (a, b, m) => { const l = Math.hypot(mid(b)[0] - mid(a)[0], mid(b)[1] - mid(a)[1]) || 1; return [0, 1].map((j) => [b[j][0] + (mid(b)[0] - mid(a)[0]) / l * m, b[j][1] + (mid(b)[1] - mid(a)[1]) / l * m]); };
    all.push([on(rows[1], rows[0], EDGE), -EDGE]); rows.forEach((r, i) => all.push([r, us[i]])); all.push([on(rows[rows.length - 2], rows[rows.length - 1], EDGE), long + EDGE]);
    const o = pos.length / 3; from.push(o);
    all.forEach(([[a, b], u], i) => {
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, ex = (b[0] - a[0]) / l, ez = (b[1] - a[1]) / l;
      for (const [x, z, v] of [[a[0] - ex * EDGE, a[1] - ez * EDGE, -EDGE], [a[0], a[1], 0], [b[0], b[1], wide], [b[0] + ex * EDGE, b[1] + ez * EDGE, wide + EDGE]]) { pos.push(x, DEEP, z); box.push(u, v, long, wide); zi.push(k); }
      if (i) for (let j = 0; j < 3; j++) { const p = o + i * 4 + j; idx.push(p - 4, p, p - 3, p - 3, p, p + 1); }
    });
  });
  const g = new THREE.BufferGeometry();
  const P = new THREE.Float32BufferAttribute(pos, 3); from.push(pos.length / 3);
  g.setAttribute('position', P); g.setAttribute('aBox', new THREE.Float32BufferAttribute(box, 4)); g.setAttribute('aZ', new THREE.Float32BufferAttribute(zi, 1)); g.setIndex(idx);
  const state = ALL.map((_, k) => new THREE.Vector4(0, 0, 9, k < NZ ? 0 : 2 + k - NZ)), on = { value: 0 }, time = { value: 0 };
  const mat = keepAlpha(new THREE.ShaderMaterial({ uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), uZone: { value: state }, uOn: on, uT: time }, vertexShader: VERT(N), fragmentShader: FRAG(round.toFixed(2), lines), fog: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, toneMapped: false }));
  const m = new THREE.Mesh(g, mat);
  m.name = 'drift zones'; m.visible = false; m.renderOrder = 2; m.matrixAutoUpdate = false;
  scene.add(m);
  const fade = fader(0.6), want = new Float32Array(N), hit = new Uint8Array(N);
  let was = 0, left = N;
  const laid = new Uint8Array(N);
  // Each zone is laid once the map's own squares under it are in. Laid as the page started, on the coarse far ground, they hung up to 2 m over the road
  // for the whole visit (Martin, 30 Dec 2026, of the long one by the wall: "the halo seems to be around 2m high up").
  function lay() {
    for (let k = 0; k < N; k++) {
      if (laid[k]) continue;
      let ok = true;
      for (let i = from[k]; i < from[k + 1] && ok; i++) ok = world.ready(P.array[i * 3], P.array[i * 3 + 2]);
      if (!ok) continue;
      for (let i = from[k]; i < from[k + 1]; i++) P.array[i * 3 + 1] = roof(P.array[i * 3], P.array[i * 3 + 2]) + 0.05;
      laid[k] = 1; left--; P.needsUpdate = true; g.computeBoundingSphere();
    }
  }
  return {
    // nothing driven yet: all of them to come
    fresh() { for (let k = 0; k < NZ; k++) { want[k] = 1; hit[k] = 0; state[k].y = 0; state[k].z = 9; state[k].w = 0; } },
    // zone k is behind the car, worth v (0 to 1)
    done(k, v) { want[k] = 3; state[k].y = v; state[k].w = v > 0.02 ? 0 : 1; },
    // a wheel has filled zone k as far as `far` of its length
    fill(k, far) { if (want[k] === 3 || !(far > 0)) return; if (!hit[k]) { hit[k] = 1; state[k].z = 0; } if (far > state[k].y) state[k].y = far; },
    hit: (k) => !!hit[k],
    // every frame: `run` a run is on or waited for, `idle` only to be seen where they are; next: the zone that comes now (-1 none)
    show(run, idle, next, t) {
      const f = fade(run || idle), dt = Math.min(0.1, Math.max(0, t - was)); was = t;
      m.visible = f > 0; on.value = f; time.value = t % 1000;
      if (!(f > 0)) return;
      if (left) lay();
      for (let k = 0; k < N; k++) {
        const s = state[k], to = want[k] === 3 ? 3 : !run ? 0 : k === next || (k > NZ && next === NZ - 1) ? 2 : 1;      // (the finish with the last zone)
        s.x += (to - s.x) * Math.min(1, dt * 9); if (s.z < 9) s.z += dt;
      }
    },
  };
}
