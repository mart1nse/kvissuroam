// Water thrown up by the wheels where it stands at Rapla's kart track (Martin, 14 Dec 2026: "when going through
// puddles, make sophisticated and real looking however cheap splashing. depending on the amount of water standing
// (most likely more splash on grass especially when cutting a corner"). The damp picture the ground is drawn with
// (DAMP in src/world/terrain.js) says how much water is under each wheel: a puddle in the grass or a hollow of the
// gravel loop throws sheets of drops to the side and a mist behind, a pool on the tarmac less, damp tarmac only a
// fine spray at speed. A wheel that enters water throws a burst.
//
// One piece of points, always in the scene, and the graphics card flies them: a drop is written once, where it
// left the tyre and how fast, and its arc, its fading and its size come from the clock in the points' program.
// Nothing is worked out for a drop after that, and with no water under the wheels nothing is written or drawn.
import * as THREE from 'three';
import { haze } from '../../still.js';
import { DAMP, detailAt } from '../terrain.js';

const G = 9.8;
const DROP_LIFE = 0.75, MIST_LIFE = 1.3;
const V0 = 3;                      // m/s: slower than this a wheel only parts the water
const DROPS = 70, SHEETS = 22, MIST = 34;      // a second from one wheel in a full puddle at speed
const TAIL = 90;                  // a second thrown back by a driven wheel spinning hard in a full puddle
const BURST = 10;                  // drops at once from a wheel entering a full puddle

const SHEET_LIFE = 0.42;
const VERT = /* glsl */ `
attribute vec3 aVel;
attribute vec3 aInfo;              // when it left the tyre, its size (m), 0 a drop / 0.5 a sheet of water / 1 mist (+0.2 mud)
uniform float uTime, uHalfH;
varying float vAlpha, vMist, vSheet, vSeed, vMud;
varying vec2 vAge;                 // how far through its life, and how many pixels wide it is drawn
varying vec3 vDir;                 // the way it flies on the screen, and how far it is drawn out along it
void main() {
  float t = uTime - aInfo.x, mist = step(0.9, aInfo.z), sheet = step(0.4, aInfo.z) * (1.0 - mist);
  vMud = step(0.1, aInfo.z - 0.5 * sheet - mist);      // (0.2 more: earth and muddy water off a spinning wheel)
  float life = mix(mix(${DROP_LIFE.toFixed(2)}, ${SHEET_LIFE.toFixed(2)}, sheet), ${MIST_LIFE.toFixed(2)}, mist);
  vec3 p = position, v = aVel * exp(-1.1 * t) + vec3(0.0, -${G.toFixed(1)} * t, 0.0);
  // (fine drops are slowed by the air as they fly: a spray hangs back from the wheel's speed, it does not sail on)
  if (mist < 0.5) p += aVel * (1.0 - exp(-1.1 * t)) / 1.1 + vec3(0.0, -${(G / 2).toFixed(2)} * t * t, 0.0);
  // (mist is stopped by the air within a metre or two and hangs, sinking slowly)
  else p += aVel * (1.0 - exp(-3.2 * t)) / 3.2 + vec3(0.0, -0.25 * t * t, 0.0);
  vec4 mv = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  float k = clamp(t / life, 0.0, 1.0), scale = uHalfH * projectionMatrix[1][1] / max(0.1, -mv.z);
  // (a point of the drops' kind is no one drop but a handful of fine ones flying together, which part as they go:
  // its size is the handful's, see the fragment's part)
  float px = mix(mix((0.07 + aInfo.y * 3.5) * (1.0 + 1.4 * k), aInfo.y * (1.0 + 1.6 * k), sheet), aInfo.y * (1.0 + 4.5 * k), mist) * scale;
  // (a drop is seen as the streak of its last fortieth of a second: drawn out along its way across the screen)
  vec4 ahead = projectionMatrix * viewMatrix * vec4(p + v * 0.03, 1.0);
  vec2 way = (ahead.xy / ahead.w - gl_Position.xy / gl_Position.w) * vec2(projectionMatrix[1][1] / projectionMatrix[0][0], 1.0) * uHalfH;
  float len = length(way), drawn = (1.0 - mist) * clamp(len / max(px, 1.0), 0.0, mix(1.6, 1.2, sheet));
  vDir = vec3(len > 0.001 ? way / len : vec2(1.0, 0.0), drawn);
  gl_PointSize = clamp(px * (1.0 + drawn), 1.5, 260.0);
  vAlpha = mix(mix(0.85 * (1.0 - k * k), 0.5 * smoothstep(0.0, 0.12, k) * (1.0 - k), sheet), 0.2 * smoothstep(0.0, 0.1, k) * (1.0 - k) * (1.0 - k), mist) * min(1.0, px / 1.5);
  vAge = vec2(k, px);
  vMist = mist; vSheet = sheet; vSeed = fract(aInfo.x * 7.31 + aInfo.y * 91.7);
  // (not yet thrown, spent, or back under the ground it came from)
  if (t < 0.0 || t > life || aInfo.y <= 0.0 || (mist < 0.5 && p.y < position.y - 0.05)) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const FRAG = /* glsl */ `
uniform vec3 uTint;
varying float vAlpha, vMist, vSheet, vSeed, vMud;
varying vec2 vAge;
varying vec3 vDir;
void main() {
  vec2 c = gl_PointCoord * 2.0 - 1.0; c.y = -c.y;
  // (along its way the point is its whole width, across it only the drop's own)
  vec2 p = vec2(dot(c, vDir.xy), dot(c, vec2(-vDir.y, vDir.x)) * (1.0 + vDir.z));
  float r2 = dot(p, p);
  // (a drop: a bright bead; a sheet: a torn film of water, thick in ropes and open between them; mist: a soft ball)
  float torn = 0.5 + 0.5 * sin(p.x * 5.0 + vSeed * 40.0 + 3.0 * sin(p.y * 4.0 + vSeed * 17.0)) * sin(p.y * 7.0 - vSeed * 23.0 + 2.0 * p.x);
  // (the drops: the point cut into cells along its way, most of them holding one fine drop of its own size and
  // brightness, drawn out as its flight draws it; fewer of them as the handful thins, and the far ones one soft spot)
  vec2 g = p * vec2(1.7, 3.2) + vSeed * vec2(13.0, 7.0), id = floor(g), f = fract(g) - 0.5;
  vec3 h = fract(sin(vec3(dot(id, vec2(12.9898, 78.233)), dot(id, vec2(39.346, 11.135)), dot(id, vec2(73.156, 52.235))) + vSeed * 31.0) * 43758.5453);
  vec2 d = (f - (h.xy - 0.5) * 0.45) * vec2(mix(0.9, 0.38, min(1.0, vDir.z)), 1.0);
  float rad = (0.07 + 0.26 * h.z * h.z) * mix(1.0, 1.6, vMud);
  float one = (1.0 - smoothstep(rad * 0.45, rad, length(d))) * step(0.22 + 0.6 * vAge.x, h.y);
  float fine = smoothstep(5.0, 12.0, vAge.y);
  float bead = mix(0.3 * (1.0 - smoothstep(0.2, 1.0, r2)), one * (1.0 - smoothstep(0.55, 1.0, r2)), fine);
  float glint = mix(1.0, 0.75 + 1.3 * h.z * h.x, fine);
  float film = (1.0 - smoothstep(0.35, 1.0, r2)) * smoothstep(0.25, 0.7, torn + 0.35 * (1.0 - r2));
  float a = mix(mix(bead, film, vSheet), (1.0 - r2) * (1.0 - r2) * step(r2, 1.0), vMist) * vAlpha;
  if (a < 0.01) discard;
  vec3 col = uTint * mix(mix(1.15 * glint, 0.85 + 0.5 * torn, vSheet), 0.9, vMist);
  col = mix(col, vec3(0.13, 0.1, 0.085) * (0.8 + 0.4 * vSeed), 0.9 * vMud);
  a *= 1.0 + 0.5 * vMud;
  gl_FragColor = vec4(col, min(a, 1.0));
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

// scene; phone: fewer drops and a coarser copy of the water's picture. Returns { water(image) (the damp picture, once
// it has come), update(car, world, dt), detail (0 to 1, the graphics level's), info() }.
// The ground under a wheel as the water and the dirt know it (0 grass, 1 paving, 2 gravel): where the world lays
// gravel of its own over the map's grass (the Audru rallycross: world.gravelAt), gravel there, as the tyre marks and
// the physics have it (src/skidmarks.js, src/cars/physics.js).
export function groundOf(world, x, z) {
  const s = world.surfaceAt(x, z);
  return world.gravelAt && (s !== 1 || world.gravelOverPaved) && s !== 4 && world.gravelAt(x, z) > 0.5 ? 2 : s;
}

export function createRaplaSplash(scene, { phone = false } = {}) {
  const N = phone ? 300 : 900;
  const pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), info = new Float32Array(N * 3).fill(-100);
  for (let i = 0; i < N; i++) info[i * 3 + 1] = 0;
  const geo = new THREE.BufferGeometry();
  const aPos = new THREE.BufferAttribute(pos, 3), aVel = new THREE.BufferAttribute(vel, 3), aInfo = new THREE.BufferAttribute(info, 3);
  for (const a of [aPos, aVel, aInfo]) a.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', aPos); geo.setAttribute('aVel', aVel); geo.setAttribute('aInfo', aInfo);
  const U = { uTime: { value: 0 }, uHalfH: { value: 400 }, uTint: { value: new THREE.Color(0.7, 0.64, 0.78) } };
  const mat = new THREE.ShaderMaterial({ name: 'splash', uniforms: U, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, fog: false });
  const points = new THREE.Points(geo, mat);
  points.name = 'puddle splashes';
  points.frustumCulled = false;
  points.renderOrder = 3;
  points.visible = false;
  const size = new THREE.Vector2();
  points.onBeforeRender = (renderer) => { const rt = renderer.getRenderTarget(); U.uHalfH.value = (rt ? rt.height : renderer.getDrawingBufferSize(size).y) / 2; };
  haze.inAside(points, false);       // (not in the looks round the car that its paint mirrors)
  scene.add(points);

  // the water's picture, kept on the page for the wheels to ask (red: damp tarmac, green: the grass's puddles, blue:
  // the gravel's)
  let W = 0, px = null;
  function water(image) {
    W = phone ? 256 : 512;
    const cv = document.createElement('canvas');
    cv.width = cv.height = W;
    const g = cv.getContext('2d', { willReadFrequently: true });
    g.drawImage(image, 0, 0, W, W);
    px = g.getImageData(0, 0, W, W).data;
  }
  const step = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  // how much water stands at (x, z) on ground `surf` (0 grass, 1 paving, 2 gravel): 0 dry .. 1 a full puddle; `fine`
  // (out[1]): damp without standing water, for the fine spray
  const out = [0, 0];
  function depth(x, z, surf) {
    out[0] = out[1] = 0;
    const r = DAMP.rect.value;
    if (!px || !(r.z > 0)) return out;
    const u = (x - r.x) * r.z, v = (z - r.y) * r.z;
    if (u <= 0 || u >= 1 || v <= 0 || v >= 1) return out;
    const i = ((v * W | 0) * W + (u * W | 0)) * 4;
    if (surf === 0) {
      const cut = (1 - (DAMP.pudn ? DAMP.pudn.value : 1)) * 0.75;
      out[0] = step(0.35 + cut, 0.6 + cut, px[i + 1] / 255) * Math.min(1, DAMP.pud.value);
      // (the lawn's wet patches, the look's dew, where the ground's program draws them: he, 16 Dec 2026, "the damp grass
      // looks like puddles in many cases, possible to bring the splash effect up there too?"; half a puddle's throw)
      const dew = DAMP.dew.value;
      if (dew > 0) {
        const lo = 0.42 + 0.45 * (1 - (DAMP.dewn ? DAMP.dewn.value : 1));
        const m = Math.min(1, dew * step(lo, lo + 0.28, 0.6 * (detailAt(x * 0.0041 + 0.2, z * 0.0041 + 0.2) * 2 - 1) + 0.4 * (detailAt(x * 0.019, z * 0.019) * 2 - 1)));
        out[0] = Math.max(out[0], 0.5 * m);
        out[1] = Math.max(out[1], 0.6 * m);
      }
    } else if (surf === 1) {
      const wet = px[i] / 255 * r.w;
      out[0] = 0.6 * step(0.5, 0.62, wet);
      out[1] = step(0.1, 0.5, wet);
    } else if (surf === 2) {
      const gd = px[i + 2] / 255 * DAMP.grav.value;
      out[0] = 0.9 * step(0.5, 0.58, gd);
      out[1] = 0.5 * step(0.08, 0.45, gd);
    }
    return out;
  }

  let head = 0, clock = 0, last = -10, detail = 1, lo = N, hi = -1, thrown = 0;
  function put(x, y, z, vx, vy, vz, sz, mist) {
    const i = head; head = (head + 1) % N;
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    vel[i * 3] = vx; vel[i * 3 + 1] = vy; vel[i * 3 + 2] = vz;
    info[i * 3] = clock; info[i * 3 + 1] = sz; info[i * 3 + 2] = mist;
    if (i < lo) lo = i; if (i > hi) hi = i;
    thrown++;
  }
  const owed = new Float32Array(16), was = new Float32Array(4);
  const rnd = Math.random;

  return {
    points, water, depth,
    get detail() { return detail; }, set detail(k) { detail = Math.min(1, Math.max(0, k)); },
    info: () => ({ thrown, ready: !!px }),
    update(car, world, dt) {
      clock += dt;
      // (the clock is kept small for the card's sums: every hour it starts again, and what flies then is dropped)
      if (clock > 3600) { clock = 0; last = -10; info.fill(-100); for (let i = 0; i < N; i++) info[i * 3 + 1] = 0; aInfo.clearUpdateRanges?.(); aInfo.needsUpdate = true; }
      U.uTime.value = clock;
      if (car && px && detail > 0 && !car.airborne && !car.onHigh) {
        const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), sx = Math.cos(car.yaw), sz = Math.sin(car.yaw);
        const wvx = fx * car.vx + sx * car.vy, wvz = fz * car.vx + sz * car.vy, v = Math.hypot(wvx, wvz);
        const ht = car.spec.track / 2, b = car.b ?? car.spec.wheelbase / 2;
        for (let w = 0; w < 4; w++) {
          const along = w < 2 ? car.a : -b, side = w & 1 ? 1 : -1;
          const x = car.x + fx * along + sx * side * ht, z = car.z + fz * along + sz * side * ht;
          const surf = groundOf(world, x, z), d = depth(x, z, surf), deep = d[0], fine = d[1];
          const fast = Math.min(1, Math.max(0, (v - V0) / 18));
          // a driven wheel that spins in water throws it back from under itself in a tail, standing still too (he:
          // "if wheelspin, something needs to be thrown out under the wheels as well? so rwd cars from rear")
          const spin = Math.min(9, Math.abs((w < 2 ? car.slipVF : car.slipVR) || 0)), wetness = Math.max(deep, 0.45 * fine);
          if (spin > 1.2 && wetness > 0.03) {
            const kk = detail * (phone ? 0.45 : 1), yy = world.groundAt(x, z, car.y + 0.4) + 0.03;
            owed[w * 4 + 3] += TAIL * wetness * Math.min(1, (spin - 1.2) / 4) * kk * dt;
            let most = 8;
            while (owed[w * 4 + 3] >= 1 && most-- > 0) {
              owed[w * 4 + 3] -= 1;
              const sp = 1.5 + spin * (0.35 + 0.3 * rnd()), up = 0.3 + rnd() * 0.4, wide = (rnd() - 0.5) * 0.5, kind = rnd(), mist = kind < 0.2, film = kind > 0.86, mud = !mist && surf !== 1 && rnd() < 0.6 ? 0.2 : 0;
              put(x + (rnd() - 0.5) * 0.22 - fx * 0.3, yy, z + (rnd() - 0.5) * 0.22 - fz * 0.3,
                wvx - (fx + sx * wide) * sp, sp * up, wvz - (fz + sz * wide) * sp,
                mist ? 0.2 + rnd() * 0.25 : film ? 0.25 + rnd() * 0.3 : (mud ? 0.02 : 0.014) + rnd() * rnd() * 0.045 * (0.5 + wetness), (mist ? 1 : film ? 0.5 : 0) + mud);
            }
            if (owed[w * 4 + 3] > 10) owed[w * 4 + 3] = 0;
          } else owed[w * 4 + 3] = 0;
          if (!(deep > 0.02 || (fine > 0.05 && v > 11)) || fast <= 0) { was[w] = deep; owed[w * 4] = owed[w * 4 + 1] = owed[w * 4 + 2] = 0; continue; }
          const y = world.groundAt(x, z, car.y + 0.4) + 0.03, k = detail * (phone ? 0.45 : 1);
          // (the wheel's own way out: away from the car, and a rear wheel's a little more behind it)
          const ox = sx * side, oz = sz * side;
          const drop = (burst) => {
            const a = 0.45 + rnd() * 1.0, lift = 0.2 + rnd() * rnd() * 0.75;        // (how far outwards against upwards)
            const sp = (1.6 + v * (0.16 + 0.14 * rnd())) * (burst ? 1.25 : 1) * (0.6 + 0.4 * deep);
            const back = (rnd() - 0.75) * v * 0.22;
            put(x + (rnd() - 0.5) * 0.25, y, z + (rnd() - 0.5) * 0.25,
              wvx * 0.32 + ox * sp * a + fx * back + (rnd() - 0.5) * 0.8, sp * lift, wvz * 0.32 + oz * sp * a + fz * back + (rnd() - 0.5) * 0.8,
              0.012 + rnd() * rnd() * 0.04 * (0.5 + deep), 0);
          };
          // (the water the tyre pushes aside: a low fan of torn sheets out from the wheel)
          const sheet = () => {
            const sp = (1.2 + v * (0.1 + 0.1 * rnd())) * (0.6 + 0.4 * deep);
            put(x + (rnd() - 0.5) * 0.3, y + 0.05, z + (rnd() - 0.5) * 0.3,
              wvx * 0.4 + ox * sp + (rnd() - 0.5), sp * (0.35 + 0.45 * rnd()), wvz * 0.4 + oz * sp + (rnd() - 0.5),
              (0.3 + rnd() * 0.4) * (0.5 + 0.5 * deep), 0.5);
          };
          if (deep > 0.15 && was[w] <= 0.15) for (let n = Math.round(BURST * deep * fast * k); n > 0; n--) drop(true);
          if (deep > 0.15 && was[w] <= 0.15) for (let n = Math.round(4 * deep * fast * k); n > 0; n--) sheet();
          was[w] = deep;
          owed[w * 4 + 2] += SHEETS * deep * fast * k * dt;
          while (owed[w * 4 + 2] >= 1) { owed[w * 4 + 2] -= 1; sheet(); }
          owed[w * 4] += DROPS * deep * fast * k * dt;
          owed[w * 4 + 1] += MIST * Math.max(deep, 0.35 * fine * Math.min(1, v / 25)) * fast * k * dt;
          let most = 10;
          while (owed[w * 4] >= 1 && most-- > 0) { owed[w * 4] -= 1; drop(false); }
          while (owed[w * 4 + 1] >= 1) {
            owed[w * 4 + 1] -= 1;
            put(x + (rnd() - 0.5) * 0.3 - fx * 0.2, y + 0.1, z + (rnd() - 0.5) * 0.3 - fz * 0.2,
              wvx * 0.55 + ox * (0.5 + rnd() * 1.5) + (rnd() - 0.5), 0.8 + rnd() * 1.6 + v * 0.03, wvz * 0.55 + oz * (0.5 + rnd() * 1.5) + (rnd() - 0.5),
              0.16 + rnd() * 0.2, 1);
          }
          if (owed[w * 4] > 12) owed[w * 4] = 0;
        }
      }
      if (hi >= lo) {
        // (only the drops written this frame go to the card)
        for (const a of [aPos, aVel, aInfo]) { a.addUpdateRange(lo * 3, (hi - lo + 1) * 3); a.needsUpdate = true; }      // (three.js empties the ranges once sent)
        lo = N; hi = -1; last = clock;
      }
      points.visible = clock - last < MIST_LIFE + 0.1;
    },
  };
}
