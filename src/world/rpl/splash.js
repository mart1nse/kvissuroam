// Water thrown up by the wheels where it stands at Rapla's kart track (Martin, 14 Dec 2026: "when going through
// puddles, make sophisticated and real looking however cheap splashing. depending on the amount of water standing
// (most likely more splash on grass especially when cutting a corner"). The damp picture the ground is drawn with
// (DAMP in src/world/terrain.js) says how much water is under each wheel: a puddle in the grass or a hollow of the
// gravel loop throws sheets of drops to the side and a mist behind, a pool on the tarmac less, damp tarmac only a
// fine spray at speed. A wheel that enters water throws a burst.
// And a misty spray that chases the car (he, 16 Dec 2026: "a chasing misty spray that grows with speed? liek somethign
// that chases the rear boot and below a bit? when going sideways then followng the side (perhas more focus on tires
// then). and when on gravel, add some slight dirt"): soft billows of spray from every wet wheel, the rear ones most,
// that leave at most of the car's own speed and are let go by the air, so they hang at the boot and below it, then
// fall behind and swell; sliding, they go the way the car goes and stand along its trailing side at the tyres. Off
// the gravel's water they are brown with the earth in it. And on gravel, wet or dry, the tyres throw sand and a few
// stones ("in geenral when on gravel, perhaps throw a few stones and sand"), more as a wheel spins or the car slides.
// The spray is the car's wake more than the wheels' (he, 17 Dec 2026: "general mist following the cars back and sides
// and not specifically coming from the wheels. as any mist will stay in the wake of the car"): the tyres lift the water,
// but the low pressure behind the boot and the air off the sides gather it, so most billows start across the whole
// back and along the rear quarters, carried at nearly the car's speed at first and let go into one broad trail; a
// little stays at the tyres. It hangs low and tracks the car (he, 19 Dec 2026: "very much upward - could be more
// tracking in the rear and side wake?"): a billow leaves at bumper height with hardly any lift, the air lets it go
// slowly, and its middle stays under some 0.6 m as it swells, half of it along the sides from the rear doors back.
// And it has the light of the place (`mist`; he, 31 Dec 2026, of a long zoomed drone shot: "the rear mist that kicks up is
// awfully white", then of five ways "1 and a bit of 2"): it was one pale colour whatever the evening. It takes the low
// mists' own colour now and the sun and shade they take (src/world/mistlight.js), and seen from far off along the car's
// way, where all of the trail lies in one line and adds up, each billow is a little thinner. `?spraylight=0` as before.
//
// One piece of points, always in the scene, and the graphics card flies them: a drop is written once, where it
// left the tyre and how fast, and its arc, its fading and its size come from the clock in the points' program.
// Nothing is worked out for a drop after that, and with no water or gravel under the wheels nothing is written or
// drawn. Every kind is the one program (made with the page), so nothing new is linked while somebody drives.
import * as THREE from 'three';
import { haze } from '../../still.js';
import { DAMP, detailAt, WAKE_N } from '../terrain.js';
import { dried } from '../../wetalpha.js';
import { MIST_LIGHT, MIST_LIGHT_VERT, MIST_LIGHT_FRAG, mistLightAt } from '../mistlight.js';
import { LAP_M, dampAt, lapDamp, lapOff, lapPool, lapWet, poolLess } from '../wetground.js';

const G = 9.8;
const DROP_LIFE = 0.75, MIST_LIFE = 1.3, TRAIL_LIFE = 1.6, GRIT_LIFE = 1.1;
const V0 = 3;                      // m/s: slower than this a wheel only parts the water
const DROPS = 70, SHEETS = 22, MIST = 34;      // a second from one wheel in a full puddle at speed
const TAIL = 90;                  // a second thrown back by a driven wheel spinning hard in a full puddle
const BURST = 10;                  // drops at once from a wheel entering a full puddle
const TRAIL = 34;                  // billows of chasing spray a second from a rear wheel in water at 100 km/h (a front one half)
const WHEEL_SHARE = 1;             // of those still thrown from the tyre itself (0.3 for an afternoon; he: "add back the tire mist")
const WAKE = 140;                  // billows a second of the car's wake from ~45 km/h with all four tyres wet (Rapla is slow: full early)
const WK = WAKE_N / 4, WAKE_LIFE = 2, WAKE_STEP = 0.3;   // (a wheel's places kept for its wake: the one now and one every 0.3 s; how long a wake lasts)
const GRIT_ROLL = 7, GRIT_SLIP = 34;      // handfuls of sand and stones a second from a wheel on gravel: rolling at speed, and sliding or spinning hard

// (what aInfo.z says: the kind in its whole part, 0 a drop, 1 a sheet of water, 2 mist, 3 chasing spray, 4 sand or
// stones; 0.5 more where it carries earth; the chasing spray's strength in the rest, 0 to 0.45, and for a drop, a sheet
// or mist how much longer it flies)
const SHEET_LIFE = 0.42;
const FAR_THIN = 0.4;              // how much thinner a billow is from far off along the trail (from 10 m on, whole at 32; the chase view is nearer)
const VERT = /* glsl */ `
#ifdef SPRAY_LIT
${MIST_LIGHT_VERT}
uniform vec3 uSun;
varying float vSun;                // how much the camera looks along the sun's way past it
#endif
attribute vec3 aVel;
attribute vec3 aInfo;              // when it left the tyre, its size (m), its kind (above)
uniform float uTime, uHalfH;
varying float vAlpha, vMist, vSheet, vSeed, vMud;
varying vec2 vAge;                 // how far through its life, and how many pixels wide it is drawn
varying vec3 vDir;                 // the way it flies on the screen, and how far it is drawn out along it
varying vec2 vKind;                // chasing spray; sand (1) or stones (2)
void main() {
  float kind = floor(aInfo.z + 0.001), fr = aInfo.z - kind;
  float sheet = step(0.5, kind) * step(kind, 1.5), mist = step(1.5, kind) * step(kind, 2.5);
  float trail = step(2.5, kind) * step(kind, 3.5), grit = step(3.5, kind);
  float mud = step(0.495, fr), strength = (fr - 0.5 * mud) / 0.45;
  vMud = mud * (1.0 - grit);
  float t = uTime - aInfo.x;
  // (a drop, a sheet or mist thrown up by a car going into deep water flies longer: the rest in its fraction, 0 to
  // 0.45, takes its life to three times; the wheels' own leave it 0)
  float longer = 1.0 + 2.0 * strength * (1.0 - trail) * (1.0 - grit);
  float life = mix(mix(mix(mix(${DROP_LIFE.toFixed(2)}, ${SHEET_LIFE.toFixed(2)}, sheet), ${MIST_LIFE.toFixed(2)}, mist), ${TRAIL_LIFE.toFixed(2)}, trail), ${GRIT_LIFE.toFixed(2)}, grit) * longer;
  // (fine drops are slowed by the air as they fly: a spray hangs back from the wheel's speed, it does not sail on;
  // mist is stopped within a metre or two and hangs, sinking slowly; the chasing spray leaves with the car's speed and
  // is let go over a second, rising a little; sand and stones are heavy and keep theirs)
  // (the chasing spray is carried in the low pressure behind the car and along its sides, so the air lets it go
  // slowly and it neither rises nor falls: it hangs low and spreads out, he, 19 Dec 2026: "very much upward - could be
  // more tracking in the rear and side wake?")
  float drag = mix(mix(mix(1.1, 3.2, mist), 0.6, trail), 0.45, grit);
  float fall = mix(mix(${(G / 2).toFixed(2)}, 0.25, mist), 0.02, trail);
  vec3 p = position + aVel * (1.0 - exp(-drag * t)) / drag - vec3(0.0, fall * t * t, 0.0);
  vec3 v = aVel * exp(-drag * t) - vec3(0.0, 2.0 * fall * t, 0.0);
  // (a billow is held up by a fifth of its own swelling, so what the road cuts of it is the part already thinned out:
  // a point is drawn at its middle's depth, and the ground before that middle hides all of it under there)
  p.y += trail * 0.2 * aInfo.y * 2.4 * sqrt(clamp(t / ${TRAIL_LIFE.toFixed(2)}, 0.0, 1.0));
  vec4 mv = viewMatrix * vec4(p, 1.0);
  gl_Position = projectionMatrix * mv;
  // (a billow's or the mist's depth taken from its near side, half its swelling nearer the camera: the road under a billow, and a crown
  // or a hump of the gravel before it, then cut it lower and softer)
  float kk = clamp(t / life, 0.0, 1.0), wide = trail * aInfo.y * (1.0 + 2.4 * sqrt(kk)) + mist * aInfo.y * (1.0 + 4.5 * kk);
  vec4 nearer = projectionMatrix * vec4(mv.xy, mv.z + min(0.45 * wide, max(0.0, -mv.z - 1.0)), 1.0);
  gl_Position.z = nearer.z / nearer.w * gl_Position.w;
  float k = clamp(t / life, 0.0, 1.0), scale = uHalfH * projectionMatrix[1][1] / max(0.1, -mv.z);
  // (a point of the drops' kind is no one drop but a handful of fine ones flying together, which part as they go:
  // its size is the handful's, see the fragment's part; so is a point of sand or stones; a billow of spray swells as
  // it is left behind)
  float px = mix(mix(mix(mix((0.07 + aInfo.y * 3.5) * (1.0 + 1.4 * k), aInfo.y * (1.0 + 1.6 * k), sheet), aInfo.y * (1.0 + 4.5 * k), mist),
    aInfo.y * (1.0 + 2.4 * sqrt(k)), trail), (0.04 + aInfo.y * 3.0) * (1.0 + 0.9 * k), grit) * scale;
  // (a drop is seen as the streak of its last fortieth of a second: drawn out along its way across the screen; a
  // billow of spray a little, as a camera's shutter draws it)
  vec4 ahead = projectionMatrix * viewMatrix * vec4(p + v * 0.03, 1.0);
  vec2 way = (ahead.xy / ahead.w - gl_Position.xy / gl_Position.w) * vec2(projectionMatrix[1][1] / projectionMatrix[0][0], 1.0) * uHalfH;
  float len = length(way), drawn = (1.0 - mist) * clamp(len / max(px, 1.0), 0.0, mix(mix(1.6, 1.2, sheet), 0.5, trail));
  vDir = vec3(len > 0.001 ? way / len : vec2(1.0, 0.0), drawn);
  gl_PointSize = clamp(px * (1.0 + drawn), 1.5, 260.0);
  float a = mix(mix(0.85 * (1.0 - k * k), 0.5 * smoothstep(0.0, 0.12, k) * (1.0 - k), sheet), 0.2 * smoothstep(0.0, 0.1, k) * (1.0 - k) * (1.0 - k), mist);
  // (the spray thickest by the wheel, thinning as it swells; gone from a camera inside it; one pressed smaller by the
  // size a point may have is no thicker)
  a = mix(a, (0.2 + 0.36 * strength) * smoothstep(0.0, 0.07, k) * pow(1.0 - k, 1.8) * smoothstep(1.5, 4.5, -mv.z) * min(1.0, 260.0 / max(1.0, px)), trail);
#ifdef SPRAY_LIT
  vec3 look = p - cameraPosition;
  float off = length(look);
  look /= max(off, 0.01);
  vSun = max(dot(look, uSun), 0.0);
  ${mistLightAt('p')}
  float along = abs(dot(look, aVel)) / max(length(aVel), 1.0);
  a *= 1.0 - ${FAR_THIN.toFixed(2)} * trail * along * along * smoothstep(10.0, 32.0, off);
#endif
  a = mix(a, 0.95 * (1.0 - k * k * k * k), grit);
  vAlpha = a * min(1.0, px / 1.5);
  vAge = vec2(k, px);
  vMist = mist; vSheet = sheet; vSeed = fract(aInfo.x * 7.31 + aInfo.y * 91.7);
  vKind = vec2(trail, grit * (1.0 + step(0.016, aInfo.y)));
  // (not yet thrown, spent, or back under the ground it came from)
  if (t < 0.0 || t > life || aInfo.y <= 0.0 || (mist + trail < 0.5 && p.y < position.y - 0.05)) gl_Position = vec4(2.0, 2.0, 2.0, 1.0);
}`;
const FRAG = /* glsl */ `
uniform vec3 uTint;
#ifdef SPRAY_LIT
${MIST_LIGHT_FRAG}
uniform vec3 uMist;
varying float vSun;
#endif
varying float vAlpha, vMist, vSheet, vSeed, vMud;
varying vec2 vAge;
varying vec3 vDir;
varying vec2 vKind;
void main() {
  vec2 c = gl_PointCoord * 2.0 - 1.0; c.y = -c.y;
  // (along its way the point is its whole width, across it only the drop's own)
  vec2 p = vec2(dot(c, vDir.xy), dot(c, vec2(-vDir.y, vDir.x)) * (1.0 + vDir.z));
  float r2 = dot(p, p);
  float grit = step(0.5, vKind.y), stone = step(1.5, vKind.y);
  // (a drop: a bright bead; a sheet: a torn film of water, thick in ropes and open between them; mist: a soft ball)
  float torn = 0.5 + 0.5 * sin(p.x * 5.0 + vSeed * 40.0 + 3.0 * sin(p.y * 4.0 + vSeed * 17.0)) * sin(p.y * 7.0 - vSeed * 23.0 + 2.0 * p.x);
  // (the drops: the point cut into cells along its way, most of them holding one fine drop of its own size and
  // brightness, drawn out as its flight draws it; fewer of them as the handful thins, and the far ones one soft spot;
  // sand and stones the same way, a stone bigger, darker and of no glint)
  vec2 g = p * vec2(1.7, 3.2) + vSeed * vec2(13.0, 7.0), id = floor(g), f = fract(g) - 0.5;
  vec3 h = fract(sin(vec3(dot(id, vec2(12.9898, 78.233)), dot(id, vec2(39.346, 11.135)), dot(id, vec2(73.156, 52.235))) + vSeed * 31.0) * 43758.5453);
  vec2 d = (f - (h.xy - 0.5) * 0.45) * vec2(mix(0.9, 0.38, min(1.0, vDir.z * (1.0 - 0.6 * stone))), 1.0);
  float rad = (0.07 + 0.26 * h.z * h.z) * mix(1.0, 1.6, max(vMud, stone));
  float dd = length(d) / rad, body = 1.0 - smoothstep(0.45, 1.0, dd);
  float one = body * step(0.22 + 0.6 * vAge.x + 0.25 * grit, h.y);
  float fine = smoothstep(5.0, 12.0, vAge.y);
  // (a drop near enough to show its shape is a little lens, Martin 17 Dec 2026, "can these be perhaps a bit more
  // sophisticated aswell": the light behind it bent dimmer through its middle, its rim bright, and a point of the sky's
  // light near its top; the far ones a soft spot as before)
  float rim = smoothstep(0.25, 0.8, dd), spec = 1.0 - smoothstep(0.0, 0.32, length(d / rad - vec2(-0.2, 0.32)));
  float bead = mix(0.3 * (1.0 - smoothstep(0.2, 1.0, r2)), one * (1.0 - smoothstep(0.55, 1.0, r2)) * (0.6 + 0.4 * rim + 0.6 * spec), fine);
  float glint = mix(1.0, (0.5 + 0.55 * rim + 1.5 * spec) * (0.75 + 0.6 * h.z * h.x), fine);
  // (a sheet tears open as it flies, and its rim breaks up into a string of drops)
  float film = (1.0 - smoothstep(0.35, 1.0, r2)) * smoothstep(0.25 + 0.3 * vAge.x, 0.7 + 0.15 * vAge.x, torn + 0.35 * (1.0 - r2));
  film = max(film * (1.0 - 0.5 * vAge.x), body * step(0.45, h.y) * smoothstep(0.3, 0.75, r2) * (1.0 - smoothstep(0.85, 1.0, r2)) * smoothstep(0.1, 0.5, vAge.x) * fine);
  // (the chasing spray: a soft billow, lumpy inside and rolling as it goes, thinner at its foot where it meets the road)
  float bil = 0.5 + 0.2 * sin(c.x * 2.6 + vSeed * 31.0 + vAge.x * 2.0) * sin(c.y * 2.3 - vSeed * 17.0 - vAge.x * 1.5)
    + 0.12 * sin((c.x + c.y) * 5.3 + vSeed * 9.0 - vAge.x * 4.0) * sin((c.x - c.y) * 4.7 + vSeed * 13.0);
  float soft = max(0.0, 1.0 - r2);
  float cloud = soft * (0.5 + 0.5 * soft) * (0.5 + 0.8 * bil) * smoothstep(-0.7, 0.15, c.y);
  float a = mix(mix(mix(bead, film, vSheet), (1.0 - r2) * (1.0 - r2) * step(r2, 1.0) * smoothstep(-0.95, -0.2, c.y), vMist), cloud, vKind.x) * vAlpha;
  if (a < 0.01) discard;
  vec3 col = uTint * mix(mix(mix(1.15 * glint, 0.85 + 0.5 * torn, vSheet), 0.9, vMist), 0.68 + 0.1 * c.y + 0.1 * bil, vKind.x);
#ifdef SPRAY_LIT
  // (the spray and the mist behind a wheel in the air's own colour and light, thick parts and tops lighter)
  float air = max(vKind.x, vMist);
  // (water is greyer than the haze behind it, and still a little paler)
  vec3 own = mix(mix(vec3(dot(uMist, vec3(0.2126, 0.7152, 0.0722))), uMist, 0.45), uTint * 0.7, 0.22);
  if (air > 0.5) col = mistRays(own * (0.78 + 0.3 * bil + 0.12 * c.y) * (1.0 + 0.45 * vSun * vSun * vSun), vSun, bil);
#endif
  // (earth: dark mud in the drops, a brown haze in the spray)
  col = mix(col, mix(vec3(0.13, 0.1, 0.085) * (0.8 + 0.4 * vSeed), vec3(0.34, 0.28, 0.22) * (0.9 + 0.15 * bil), vKind.x), mix(0.9, 0.75, vKind.x) * vMud);
  a *= 1.0 + 0.5 * vMud * (1.0 - vKind.x);
  // (sand pale and fine, stones grey-brown, each its own shade)
  col = mix(col, mix(vec3(0.56, 0.49, 0.4) * (0.85 + 0.3 * h.x), vec3(0.34, 0.31, 0.28) * (0.6 + 0.7 * h.x), stone), grit);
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

// `plain`: a page with no standing water of the track's (every other city): only the plunges below, fewer points, and
// the water's own cold tint. `mist`: the colour of the low mists there, for the spray's light (none: one pale tint),
// `sun` the way to the sun.
export function createRaplaSplash(scene, { phone = false, plain = false, rain = false, mist = null, sun = null } = {}) {
  const N = plain && !rain ? (phone ? 140 : 320) : phone ? 300 : 900;
  const pos = new Float32Array(N * 3), vel = new Float32Array(N * 3), info = new Float32Array(N * 3).fill(-100);
  for (let i = 0; i < N; i++) info[i * 3 + 1] = 0;
  const geo = new THREE.BufferGeometry();
  const aPos = new THREE.BufferAttribute(pos, 3), aVel = new THREE.BufferAttribute(vel, 3), aInfo = new THREE.BufferAttribute(info, 3);
  for (const a of [aPos, aVel, aInfo]) a.setUsage(THREE.DynamicDrawUsage);
  geo.setAttribute('position', aPos); geo.setAttribute('aVel', aVel); geo.setAttribute('aInfo', aInfo);
  const U = { uTime: { value: 0 }, uHalfH: { value: 400 }, uTint: { value: plain ? new THREE.Color(0.74, 0.78, 0.84) : new THREE.Color(0.7, 0.64, 0.78) } };
  const DAY = U.uTint.value.clone(), DUSK = new THREE.Color(0.46, 0.43, 0.54);       // (water in the air under Riga's dark sky after rain)
  if (mist) Object.assign(U, MIST_LIGHT, { uMist: { value: mist }, uSun: { value: sun } });
  const mat = new THREE.ShaderMaterial({ name: 'splash', uniforms: U, defines: mist ? { SPRAY_LIT: 1 } : {}, vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, fog: false });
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
  let dusty = null;
  function depth(x, z, surf) {
    out[0] = out[1] = 0;
    if (surf === 2 && dusty && dusty(x, z) > 0) return out;       // (a dusty bed is dry: Biķernieki's rallycross)
    // (Riga's streets after rain: where the ground's program has its puddles, src/world/wetground.js; all else of them wet)
    if (rain && DAMP.rain.value > 0) {
      const k = Math.min(1, DAMP.rain.value), n = 0.45 * (detailAt(x * 0.0035 + 0.4, z * 0.0035 + 0.4) * 2 - 1) + 0.55 * (detailAt(z * 0.017 + 0.2, x * 0.017 + 0.2) * 2 - 1);
      // (and where it has dried a little, by the same rule as the road is drawn: src/world/riga/dry.js)
      const dry = dried.at(x, z), way = dry > 0 ? dried.off(x, z) : 99, off = dry > 0 ? lapOff(way, n) : 1, line = dry * (1 - off), lap = dry * (1 - step(LAP_M[0], LAP_M[1], way)), wet = dry > 0 ? dampAt(dry, n, line) * (1 - lap) : 1;
      out[0] = surf === 1 ? 0.75 * k * wet * step(0.615, 0.70, n - poolLess(dry, line)) : 0; out[1] = surf === 1 ? 0.12 * k * wet * wet : 0.06 * k;       // (a film, no more: a fine veil behind the car)
      // (the dried lap's own patches and pools, as Rapla's: a pool on the tarmac six tenths of a puddle)
      if (lap > 0 && surf === 1) { const w = k * lapWet(detailAt, x, z, off, n); out[0] = Math.max(out[0], 0.6 * lap * lapPool(w, n)); out[1] = Math.max(out[1], 0.12 * lap * lapDamp(w, n)); }
      return out;
    }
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

  let head = 0, clock = 0, last = -10, detail = 1, lo = N, hi = -1, thrown = 0, sprayed = 0, gritted = 0;
  function put(x, y, z, vx, vy, vz, sz, kind) {
    const i = head; head = (head + 1) % N;
    pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    vel[i * 3] = vx; vel[i * 3 + 1] = vy; vel[i * 3 + 2] = vz;
    info[i * 3] = clock; info[i * 3 + 1] = sz; info[i * 3 + 2] = kind;
    if (i < lo) lo = i; if (i > hi) hi = i;
    thrown++;
  }
  const owed = new Float32Array(32), was = new Float32Array(4), tyreWet = new Float32Array(4);
  // (each wheel's wake through the water: its last places, newest first, when it was there, whether it is joined to the
  // one before; and when it was last in water)
  const wkx = new Float32Array(WAKE_N), wkz = new Float32Array(WAKE_N), wkt = new Float32Array(WAKE_N).fill(-100), wkj = new Uint8Array(WAKE_N), wetAt = new Float32Array(4).fill(-100);
  let wakeOn = false;
  let wakeWet = 0, wakeMud = false, owedWake = 0;      // (the car's wake of spray: how wet its tyres are together, earth in it)
  const rnd = Math.random;
  // (the wheel being worked on, for the throwers below: kept here, so nothing is made for them a frame)
  let wx = 0, wy = 0, wz = 0, wv = 0, wdeep = 0, wox = 0, woz = 0, cvx = 0, cvz = 0, cfx = 0, cfz = 0, csx = 0, csz = 0;
  function drop(burst) {
    // (a third of them come off the tread: the tyre lifts water from its contact patch and lets it go from its back,
    // up and back in a fan as a real wheel's spray is, much of it stopped by the arch, the rest thrown up behind)
    if (!burst && rnd() < 0.35) {
      const up = wv * (0.16 + 0.2 * rnd()), back = wv * (0.05 + 0.12 * rnd()), out = (rnd() - 0.3) * (0.4 + 0.06 * wv);
      put(wx - cfx * 0.32 + (rnd() - 0.5) * 0.2, wy + 0.08, wz - cfz * 0.32 + (rnd() - 0.5) * 0.2,
        cvx * 0.6 - cfx * back + wox * out, up, cvz * 0.6 - cfz * back + woz * out,
        0.01 + rnd() * rnd() * 0.03 * (0.5 + wdeep), 0);
      return;
    }
    const a = 0.45 + rnd() * 1.0, lift = 0.2 + rnd() * rnd() * 0.75;        // (how far outwards against upwards)
    const sp = (1.6 + wv * (0.16 + 0.14 * rnd())) * (burst ? 1.25 : 1) * (0.6 + 0.4 * wdeep);
    const back = (rnd() - 0.75) * wv * 0.22;
    put(wx + (rnd() - 0.5) * 0.25, wy, wz + (rnd() - 0.5) * 0.25,
      cvx * 0.32 + wox * sp * a + cfx * back + (rnd() - 0.5) * 0.8, sp * lift, cvz * 0.32 + woz * sp * a + cfz * back + (rnd() - 0.5) * 0.8,
      0.012 + rnd() * rnd() * 0.04 * (0.5 + wdeep), 0);
  }
  // (the water the tyre pushes aside: a low fan of torn sheets out from the wheel)
  // (`crown`: as a wheel hits the water, a wall of it thrown up round the tyre's front and sides, steeper and higher)
  function sheet(crown) {
    const sp = (1.2 + wv * (0.1 + 0.1 * rnd())) * (0.6 + 0.4 * wdeep), ahead = crown ? (rnd() - 0.2) * 0.5 : 0;
    put(wx + (rnd() - 0.5) * 0.3 + cfx * ahead, wy + 0.05, wz + (rnd() - 0.5) * 0.3 + cfz * ahead,
      cvx * (crown ? 0.55 : 0.4) + wox * sp * (crown ? 0.55 : 1) + (rnd() - 0.5), sp * (crown ? 0.8 + 0.5 * rnd() : 0.35 + 0.45 * rnd()), cvz * (crown ? 0.55 : 0.4) + woz * sp * (crown ? 0.55 : 1) + (rnd() - 0.5),
      (0.3 + rnd() * 0.4) * (0.5 + 0.5 * wdeep), 1);
  }
  // (a billow of the chasing spray: from behind the tyre, at most of the car's own speed, a little outwards and up;
  // `wet` 0 to 1 how thick, `dirty` off the gravel's water)
  function billow(wet, dirty, rear) {
    const keep = 0.86 + 0.1 * rnd(), out = 0.3 + rnd() * 0.9;
    put(wx - cfx * (rear ? 0.38 : 0.3) + (rnd() - 0.5) * 0.35, wy + 0.18 + rnd() * 0.1, wz - cfz * (rear ? 0.38 : 0.3) + (rnd() - 0.5) * 0.35,
      cvx * keep + wox * out + (rnd() - 0.5) * 0.9, 0.08 + rnd() * 0.22 + wv * 0.004, cvz * keep + woz * out + (rnd() - 0.5) * 0.9,
      (0.26 + rnd() * 0.18) * (0.75 + 0.5 * Math.min(1, wv / 30)), 3 + (dirty ? 0.5 : 0) + 0.45 * Math.min(1, wet));
    sprayed++;
  }
  // (a handful of sand or stones off a wheel on gravel: left behind on the ground by a rolling tyre and tossed up from
  // the back of it, thrown back by a spinning one, pushed out ahead of the slide by a sliding one)
  function grit(spin, slide) {
    const stone = rnd() < 0.3, up = (1.2 + rnd() * 2.2) * (0.6 + 0.4 * Math.min(1, (spin + Math.abs(slide)) / 5));
    const back = 0.6 + rnd() * 1.4 + spin * (0.5 + 0.4 * rnd()), push = slide * (0.35 + 0.35 * rnd());
    put(wx - cfx * 0.3 + (rnd() - 0.5) * 0.25, wy + 0.02, wz - cfz * 0.3 + (rnd() - 0.5) * 0.25,
      cvx * 0.22 - cfx * back + csx * push + (rnd() - 0.5) * 0.9, up, cvz * 0.22 - cfz * back + csz * push + (rnd() - 0.5) * 0.9,
      stone ? 0.02 + rnd() * 0.02 : 0.006 + rnd() * 0.007, 4);
    gritted++;
  }

  // A car going into a river, a lake or a pond (Martin, 17 Dec 2026: "fallin into a river or lake or pond, should result
  // in splash"): a crown of torn sheets thrown up round the body, a burst of drops flying out and up, the spray off the
  // front where it was moving, and a mist hanging over the water after. (x, y, z) the car's middle at the water's
  // surface, (vx, vz) its speed over the ground, `down` how fast it came down (m/s), `half` its half length and width
  // (m), (fx, fz) its heading. Every kind is one this program already draws: nothing new is linked. All in one
  // frame's writing, a few hundred points at most. Returns how hard it went in (0 to 1.5; 0: too gently for a splash).
  let plunged = 0;
  function plunge(x, y, z, vx, vz, down, halfL, halfW, fx, fz) {
    const v = Math.hypot(vx, vz), hard = Math.min(1.5, (down * 0.9 + v * 0.35) / 9), k = Math.max(0.35, detail) * (phone ? 0.5 : 1);
    if (hard < 0.08) return 0;
    plunged++;
    const sx = -fz, sz = fx;
    cvx = vx; cvz = vz; cfx = fx; cfz = fz; csx = sx; csz = sz; wv = v; wdeep = 1; wy = y;
    // (a point round the body's outline, on its rim, with the way out from the middle)
    const rim = () => {
      const a = rnd() * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const ex = ca * (halfL + 0.15), ez = sa * (halfW + 0.15);
      wx = x + fx * ex + sx * ez; wz = z + fz * ex + sz * ez;
      const ox = fx * ca * halfW + sx * sa * halfL, oz = fz * ca * halfW + sz * sa * halfL, ol = Math.hypot(ox, oz) || 1;
      wox = ox / ol; woz = oz / ol;
    };
    // the crown: torn sheets straight up and out round the body, higher the harder it went in
    const up = 4 + 6 * Math.min(1, hard);
    for (let n = Math.round(40 * hard * k); n > 0; n--) {
      rim();
      const sp = 1 + rnd() * 2.2 * hard, lift = up * (0.55 + 0.5 * rnd());
      put(wx, y + 0.05, wz, vx * 0.35 + wox * sp + (rnd() - 0.5) * 0.6, lift, vz * 0.35 + woz * sp + (rnd() - 0.5) * 0.6, (0.5 + rnd() * 0.6) * (0.7 + 0.4 * hard), 1.34);
    }
    // the burst: handfuls of drops flying up and out, the most ahead of a car that was moving
    for (let n = Math.round(110 * hard * k); n > 0; n--) {
      rim();
      const ahead = rnd() < Math.min(0.6, v / 25) ? 1 : 0;
      const sp = (1.5 + rnd() * 3.5 * hard) * (1 + 0.6 * ahead), lift = up * (0.5 + 0.7 * rnd() * rnd()) + 1;
      put(wx, y + 0.1, wz, vx * (0.4 + 0.4 * ahead) + wox * sp + (rnd() - 0.5) * 1.2, lift, vz * (0.4 + 0.4 * ahead) + woz * sp + (rnd() - 0.5) * 1.2, 0.015 + rnd() * rnd() * 0.06, 0.27);
    }
    // the mist that hangs over the water after, over the body and round it
    for (let n = Math.round(26 * Math.min(1, hard) * k); n > 0; n--) {
      rim();
      put(wx - wox * rnd() * halfW, y + 0.2 + rnd() * 0.6, wz - woz * rnd() * halfW, vx * 0.3 + wox * (0.4 + rnd()) + (rnd() - 0.5) * 0.6, 0.6 + rnd() * 1.4 * hard, vz * 0.3 + woz * (0.4 + rnd()) + (rnd() - 0.5) * 0.6, 0.35 + rnd() * 0.5, 2.11);
    }
    if (hi >= lo) points.visible = true;
    return hard;
  }

  return {
    points, water, depth,
    get detail() { return detail; }, set detail(k) { detail = Math.min(1, Math.max(0, k)); },
    info: () => ({ thrown, sprayed, gritted, plunged, ready: !!px }),
    plunge,
    update(car, world, dt) {
      dusty = world.dustAt || null;
      clock += dt;
      // (the clock is kept small for the card's sums: every hour it starts again, and what flies then is dropped)
      if (clock > 3600) { clock = 0; last = -10; wkt.fill(-100); wetAt.fill(-100); info.fill(-100); for (let i = 0; i < N; i++) info[i * 3 + 1] = 0; aInfo.clearUpdateRanges?.(); aInfo.needsUpdate = true; }
      U.uTime.value = clock;
      if (rain) U.uTint.value.copy(DAMP.rain.value > 0 ? DUSK : DAY);
      if (car && (px || (rain && DAMP.rain.value > 0)) && detail > 0 && !car.airborne && !car.onHigh) wheels(car, world, dt);
      if (hi >= lo) {
        // (only the drops written this frame go to the card)
        aPos.addUpdateRange(lo * 3, (hi - lo + 1) * 3); aPos.needsUpdate = true;      // (three.js empties the ranges once sent)
        aVel.addUpdateRange(lo * 3, (hi - lo + 1) * 3); aVel.needsUpdate = true;
        aInfo.addUpdateRange(lo * 3, (hi - lo + 1) * 3); aInfo.needsUpdate = true;
        lo = N; hi = -1; last = clock;
      }
      points.visible = clock - last < TRAIL_LIFE + 0.1;
      if (px) wakeOut();
    },
  };

  // a wheel's place for its wake (in water now: `wet`); a new kept place every WAKE_STEP, or after a jump of the car
  function track(w, x, z, wet) {
    const o = w * WK;
    if (wet) wetAt[w] = clock;
    if (clock - wetAt[w] > WAKE_LIFE) { wkt[o] = -100; return; }
    const none = wkt[o] < -50, jump = !none && Math.abs(x - wkx[o]) + Math.abs(z - wkz[o]) > 6;
    if (none || jump || clock - wkt[o + 1] >= WAKE_STEP) {
      for (let j = WK - 1; j > 1; j--) { wkx[o + j] = wkx[o + j - 1]; wkz[o + j] = wkz[o + j - 1]; wkt[o + j] = wkt[o + j - 1]; wkj[o + j] = wkj[o + j - 1]; }
      if (none || jump) { wkx[o + 1] = x; wkz[o + 1] = z; wkt[o + 1] = clock; wkj[o + 1] = 0; }
      else { wkx[o + 1] = wkx[o]; wkz[o + 1] = wkz[o]; wkt[o + 1] = wkt[o]; wkj[o + 1] = wkj[o]; }
    }
    wkx[o] = x; wkz[o] = z; wkt[o] = clock; wkj[o] = 1;
  }
  // the wakes to the ground's program: each wheel's places oldest first, each with its age, and the box round them
  function wakeOut() {
    const U4 = DAMP.wake.value, box = DAMP.wbox.value;
    let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9;
    for (let w = 0; w < 4; w++) {
      const o = w * WK;
      for (let j = 0; j < WK; j++) {
        const i = (o + WK - 1 - j) * 4, age = clock - wkt[o + j];
        const alive = wkt[o + j] > -50 && age < WAKE_LIFE;
        if (!alive) { U4[i + 2] = 99; U4[i + 3] = 0; continue; }
        const x = wkx[o + j], z = wkz[o + j];
        U4[i] = x; U4[i + 1] = z; U4[i + 2] = age;
        // (joined to the older place only when that one is kept too, and never across from another wheel's)
        U4[i + 3] = j < WK - 1 && wkj[o + j] && wkt[o + j + 1] > -50 && clock - wkt[o + j + 1] < WAKE_LIFE ? 1 : 0;
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z;
      }
    }
    if (x1 >= x0) { box.set(x0 - 1.2, z0 - 1.2, x1 + 1.2, z1 + 1.2); wakeOn = true; }
    else if (wakeOn) { box.set(1, 1, -1, -1); wakeOn = false; }
  }

  function wheels(car, world, dt) {
    const fx = Math.sin(car.yaw), fz = -Math.cos(car.yaw), sx = Math.cos(car.yaw), sz = Math.sin(car.yaw);
    const wvx = fx * car.vx + sx * car.vy, wvz = fz * car.vx + sz * car.vy, v = Math.hypot(wvx, wvz);
    const ht = car.spec.track / 2, b = car.b ?? car.spec.wheelbase / 2;
    cvx = wvx; cvz = wvz; cfx = fx; cfz = fz; csx = sx; csz = sz; wv = v;
    const k = detail * (phone ? 0.45 : 1), fast = Math.min(1, Math.max(0, (v - V0) / 18));
    wakeWet = 0; wakeMud = false;
    for (let w = 0; w < 4; w++) {
      const along = w < 2 ? car.a : -b, side = w & 1 ? 1 : -1;
      const x = car.x + fx * along + sx * side * ht, z = car.z + fz * along + sz * side * ht;
      const surf = groundOf(world, x, z), d = depth(x, z, surf), deep = d[0], fine = d[1];
      const spin = Math.min(9, Math.abs((w < 2 ? car.slipVF : car.slipVR) || 0)), wetness = Math.max(deep, 0.45 * fine);
      wx = x; wz = z; wdeep = deep; wox = sx * side; woz = sz * side;
      track(w, x, z, deep > 0.04);
      let yy = NaN;
      // a driven wheel that spins in water throws it back from under itself in a tail, standing still too (he:
      // "if wheelspin, something needs to be thrown out under the wheels as well? so rwd cars from rear")
      if (spin > 1.2 && wetness > 0.03) {
        yy = world.groundAt(x, z, car.y + 0.4) + 0.03;
        owed[w * 8 + 3] += TAIL * wetness * Math.min(1, (spin - 1.2) / 4) * k * dt;
        let most = 8;
        while (owed[w * 8 + 3] >= 1 && most-- > 0) {
          owed[w * 8 + 3] -= 1;
          const sp = 1.5 + spin * (0.35 + 0.3 * rnd()), up = 0.3 + rnd() * 0.4, wide = (rnd() - 0.5) * 0.5, kind = rnd(), mist = kind < 0.2, film = kind > 0.86, mud = !mist && surf !== 1 && rnd() < 0.6;
          put(x + (rnd() - 0.5) * 0.22 - fx * 0.3, yy, z + (rnd() - 0.5) * 0.22 - fz * 0.3,
            wvx - (fx + sx * wide) * sp, sp * up, wvz - (fz + sz * wide) * sp,
            mist ? 0.2 + rnd() * 0.25 : film ? 0.25 + rnd() * 0.3 : (mud ? 0.02 : 0.014) + rnd() * rnd() * 0.045 * (0.5 + wetness), (mist ? 2 : film ? 1 : 0) + (mud ? 0.5 : 0));
        }
        if (owed[w * 8 + 3] > 10) owed[w * 8 + 3] = 0;
      } else owed[w * 8 + 3] = 0;
      // sand and stones off gravel, wet or dry: a few rolling at speed, many sliding or spinning
      const slide = car.vy || 0;
      if (surf === 2 && (v > 4 || spin > 1.5)) {
        if (yy !== yy) yy = world.groundAt(x, z, car.y + 0.4) + 0.03;
        wy = yy;
        const hard = Math.min(1, Math.max(0, Math.max(spin - 1.5, Math.abs(slide) - 1.5) / 6));
        owed[w * 8 + 5] += (GRIT_ROLL * Math.min(1, v / 20) * (w < 2 ? 0.5 : 1) + GRIT_SLIP * hard) * k * dt;
        let most = 6;
        while (owed[w * 8 + 5] >= 1 && most-- > 0) { owed[w * 8 + 5] -= 1; grit(spin, slide); }
        if (owed[w * 8 + 5] > 6) owed[w * 8 + 5] = 0;
      } else owed[w * 8 + 5] = 0;
      // the chasing spray: from any wet ground at speed, the thicker the wetter and the faster, the rear wheels most;
      // a sliding car's from every wheel alike, which is where it goes
      // (a tyre carries the water it went through and throws it for a moment after, so a short puddle still sprays)
      const tw = Math.max(Math.sqrt(Math.max(deep, 0.6 * fine)), tyreWet[w] - 1.4 * dt), quick = Math.min(1, Math.max(0, (v - 4) / 16));
      tyreWet[w] = tw;
      const wetSpray = tw;
      if (wetSpray > 0.08 && quick > 0) {
        if (yy !== yy) yy = world.groundAt(x, z, car.y + 0.4) + 0.03;
        wy = yy;
        const sideways = Math.min(1, Math.abs(slide) / 6);
        owed[w * 8 + 4] += WHEEL_SHARE * TRAIL * wetSpray * (0.35 + 0.65 * quick) * quick * (w < 2 ? 0.5 + 0.5 * sideways : 1) * k * dt;
        wakeWet += wetSpray * (w < 2 ? 0.5 + 0.5 * sideways : 1);
        if (surf === 2 || (surf === 0 && deep > 0.3)) wakeMud = true;
        let most = 4;
        while (owed[w * 8 + 4] >= 1 && most-- > 0) { owed[w * 8 + 4] -= 1; billow(wetSpray * (0.5 + 0.5 * quick), surf === 2 || (surf === 0 && deep > 0.3), w >= 2); }
        if (owed[w * 8 + 4] > 4) owed[w * 8 + 4] = 0;
      } else owed[w * 8 + 4] = 0;
      if (!(deep > 0.02 || (fine > 0.05 && v > 11)) || fast <= 0) { was[w] = deep; owed[w * 8] = owed[w * 8 + 1] = owed[w * 8 + 2] = 0; continue; }
      if (yy !== yy) yy = world.groundAt(x, z, car.y + 0.4) + 0.03;
      wy = yy;
      // (the wheel's own way out: away from the car, and a rear wheel's a little more behind it)
      if (deep > 0.15 && was[w] <= 0.15) for (let n = Math.round(BURST * deep * fast * k); n > 0; n--) drop(true);
      if (deep > 0.15 && was[w] <= 0.15) for (let n = Math.round(6 * deep * fast * k); n > 0; n--) sheet(true);
      was[w] = deep;
      owed[w * 8 + 2] += SHEETS * deep * fast * k * dt;
      while (owed[w * 8 + 2] >= 1) { owed[w * 8 + 2] -= 1; sheet(false); }
      owed[w * 8] += DROPS * deep * fast * k * dt;
      owed[w * 8 + 1] += MIST * Math.max(deep, 0.35 * fine * Math.min(1, v / 25)) * fast * k * dt;
      let most = 10;
      while (owed[w * 8] >= 1 && most-- > 0) { owed[w * 8] -= 1; drop(false); }
      while (owed[w * 8 + 1] >= 1) {
        owed[w * 8 + 1] -= 1;
        put(x + (rnd() - 0.5) * 0.3 - fx * 0.2, yy + 0.1, z + (rnd() - 0.5) * 0.3 - fz * 0.2,
          wvx * 0.7 + wox * (0.5 + rnd() * 1.5) + (rnd() - 0.5), 0.45 + rnd() * 0.9 + v * 0.015, wvz * 0.7 + woz * (0.5 + rnd() * 1.5) + (rnd() - 0.5),
          0.16 + rnd() * 0.2, 2);
      }
      if (owed[w * 8] > 12) owed[w * 8] = 0;
    }
    bodyWake(car, world, dt, k, v);
  }

  // the car's own wake of spray: from across the back and along the rear quarters, the trailing side most in a slide
  function bodyWake(car, world, dt, k, v) {
    const quick = Math.min(1, Math.max(0, (v - 2) / 10.5));
    if (wakeWet < 0.1 || quick <= 0) { owedWake = 0; return; }
    const wet = Math.min(1, wakeWet / 2);
    owedWake += WAKE * wet * (0.5 + 0.5 * quick) * quick * k * dt;
    if (owedWake < 1) return;
    const ht = car.spec.track / 2, b = car.b ?? car.spec.wheelbase / 2, tail = b + 0.85, slide = car.vy || 0;
    const trailing = slide > 0 ? -1 : 1, sideways = Math.min(1, Math.abs(slide) / 6);
    const gy = world.groundAt(car.x - cfx * b, car.z - cfz * b, car.y + 0.4) + 0.03;
    const grow = 0.9 + 0.4 * Math.min(1, v / 22);
    let most = 8;
    while (owedWake >= 1 && most-- > 0) {
      owedWake -= 1;
      let along, across, ox = 0, oz = 0;
      if (rnd() < 0.55) {                 // (across the back, a little wider than the car)
        const u = rnd() * 2 - 1;
        along = -tail - rnd() * 0.4; across = u * (ht + 0.15);
        ox = csx * u * 0.35; oz = csz * u * 0.35;
      } else {                            // (along a rear quarter, from the rear arch back; the trailing side in a slide)
        const side = rnd() < 0.5 + 0.4 * sideways ? trailing : -trailing, out = 0.25 + rnd() * 0.55;
        along = -b + (rnd() - 0.45) * 1.8; across = side * (ht + 0.2 + rnd() * 0.15);
        ox = csx * side * out; oz = csz * side * out;
      }
      const keep = 0.9 + 0.08 * rnd();
      put(car.x + cfx * along + csx * across, gy + 0.12 + rnd() * rnd() * 0.45, car.z + cfz * along + csz * across,
        cvx * keep + ox + (rnd() - 0.5) * 0.6, 0.04 + rnd() * 0.18 + v * 0.003, cvz * keep + oz + (rnd() - 0.5) * 0.6,
        (0.36 + rnd() * 0.3) * grow, 3 + (wakeMud ? 0.5 : 0) + 0.45 * Math.min(1, 0.2 + wet) * (0.7 + 0.3 * quick));
      sprayed++;
    }
    if (owedWake > 8) owedWake = 0;
  }
}
