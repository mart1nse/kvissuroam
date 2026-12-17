// Low clouds as bodies of cloud (Martin, 16 Dec 2026: "the low clouds could they be 3 dimensional - so they would have
// cloudy features like blowing out from each other etc - in this case it could be possible to nicely bring them lower.
// like really high photorealism with as low cost as possible, really varied shapes of clouds you actually see in real
// life"). The clouds of src/lowcloud.js were a slab of 2D noise worked out in every surface's own drawing and given one
// flat colour, so they read as a sheet. Here they are a volume: marched through once a frame in a pass of their own at
// a quarter of the frame's width and height (a sixteenth of its pixels), shaped from a small 3D picture of cloud noise
// (billows of Perlin-Worley noise eaten at their edges by finer Worley noise, as film and game clouds are made) and lit
// by the sun through themselves: dark bellies, bright tops, a silver edge towards the sun, the light that comes
// through a thin edge. The picture is laid into the scene as one sheet that writes each cloud's own distance as its
// depth (see LAY), so a cloud stands behind whatever is nearer and see-through things are drawn over it.
//
// Kinds of cloud from one field: torn low banks in the treetops, heaps that rise from a flat base with their tops
// rounding over (cumulus), shreds between them, and the higher heaps of HIGH CLOUDS over all of it. The values are the
// look's as before (LOW in lowcloud.js: LOW CLOUDS, CLOUD HEIGHT, CLOUD SEE-THROUGH; LOW_AT.w HIGH CLOUDS; the colour
// from LOW_COL and CLOUD COLOUR).
//
// Cost: three programs (made with the finish's, at the start), the noise picture (64 x 64 x 64, two bytes a point: 0.5 MB
// on the card, made in the work queue, a slice a step) and the clouds' small pictures (six of a sixteenth of the
// frame). The march is 40 steps at most and stops in
// clear air early, where the cloud field is empty or the cloud already hides what is behind it. Computers only
// (`look.clouds`); a phone keeps the sky's clouds. ?cloud3d=0 the old layer.
import * as THREE from 'three';
import { jobs } from './jobs.js';
import { LOW, LOW_AT, LOW_COL, LOW_SAT } from './lowcloud.js';

const N = 64;                  // the noise picture's side, in points (it repeats seamlessly)

// ---- the noise picture: red the billows (Perlin-Worley), green the fine Worley that eats their edges -----------------
function hash3(i, j, k, s) {
  let h = Math.imul(i ^ 0x27d4eb2d, 0x165667b1) ^ Math.imul(j + 0x3c6ef372, 0x27d4eb2f) ^ Math.imul(k + 0x61c88647, 0x9e3779b1) ^ Math.imul(s + 0x1b873593, 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d); h = Math.imul(h ^ (h >>> 12), 0x297a2d39); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
// a Worley field of `f` cells a side that repeats over the picture: for each cell its one point, kept for the cells
// round the picture's edge too (f + 2 a side, in the field's own units), so a lookup needs no wrapping
function worleyPoints(f, seed) {
  const n = f + 2, pts = new Float32Array(n * n * n * 3);
  for (let k = 0; k < n; k++) for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const a = (i + f - 1) % f, b = (j + f - 1) % f, c = (k + f - 1) % f, o = ((k * n + j) * n + i) * 3;
    pts[o] = i - 1 + hash3(a, b, c, seed); pts[o + 1] = j - 1 + hash3(a, b, c, seed + 7); pts[o + 2] = k - 1 + hash3(a, b, c, seed + 13);
  }
  return pts;
}
function worley(pts, f, x, y, z) {
  const n = f + 2, px = x * f, py = y * f, pz = z * f, cx = Math.floor(px), cy = Math.floor(py), cz = Math.floor(pz);
  let best = 9;
  for (let dz = 0; dz < 3; dz++) for (let dy = 0; dy < 3; dy++) {
    let o = (((cz + dz) * n + cy + dy) * n + cx) * 3;
    for (let dx = 0; dx < 3; dx++, o += 3) {
      const ex = pts[o] - px, ey = pts[o + 1] - py, ez = pts[o + 2] - pz, d = ex * ex + ey * ey + ez * ez;
      if (d < best) best = d;
    }
  }
  return 1 - Math.min(1, Math.sqrt(best));      // (1 at a point, falling away: billows)
}
// gradient noise that repeats every `p` cells
const GRAD = [[1, 1, 0], [-1, 1, 0], [1, -1, 0], [-1, -1, 0], [1, 0, 1], [-1, 0, 1], [1, 0, -1], [-1, 0, -1], [0, 1, 1], [0, -1, 1], [0, 1, -1], [0, -1, -1]];
const fade = (t) => t * t * t * (t * (t * 6 - 15) + 10);
const wrap = (v, p) => ((v % p) + p) % p;
function grad(i, j, k, p, seed, dx, dy, dz) {
  const G = GRAD[(hash3(wrap(i, p), wrap(j, p), wrap(k, p), seed) * 12) | 0];
  return G[0] * dx + G[1] * dy + G[2] * dz;
}
const lerp = (a, b, t) => a + (b - a) * t;
function perlin(x, y, z, p, seed) {
  const X = x * p, Y = y * p, Z = z * p, xi = Math.floor(X), yi = Math.floor(Y), zi = Math.floor(Z);
  const xf = X - xi, yf = Y - yi, zf = Z - zi, u = fade(xf), v = fade(yf), w = fade(zf);
  return lerp(lerp(lerp(grad(xi, yi, zi, p, seed, xf, yf, zf), grad(xi + 1, yi, zi, p, seed, xf - 1, yf, zf), u), lerp(grad(xi, yi + 1, zi, p, seed, xf, yf - 1, zf), grad(xi + 1, yi + 1, zi, p, seed, xf - 1, yf - 1, zf), u), v),
    lerp(lerp(grad(xi, yi, zi + 1, p, seed, xf, yf, zf - 1), grad(xi + 1, yi, zi + 1, p, seed, xf - 1, yf, zf - 1), u), lerp(grad(xi, yi + 1, zi + 1, p, seed, xf, yf - 1, zf - 1), grad(xi + 1, yi + 1, zi + 1, p, seed, xf - 1, yf - 1, zf - 1), u), v), w);
}
const remap = (v, a, b, c, d) => c + ((v - a) / (b - a)) * (d - c);
// The picture, made a slice a step in the work queue (about 260 thousand points; some 0.3 s in all on a computer, never
// over a step's 5 ms at a time). Returns the texture once it is whole, or null if the job was cancelled.
function* bakeNoise(out) {
  const raw = new Float32Array(N * N * N * 2);
  const w1 = worleyPoints(4, 11), w2 = worleyPoints(8, 23), w3 = worleyPoints(16, 37);
  const d1 = worleyPoints(6, 51), d2 = worleyPoints(12, 67), d3 = worleyPoints(24, 83);
  for (let k = 0; k < N; k++) {
    const z = (k + 0.5) / N;
    for (let j = 0; j < N; j++) {
      const y = (j + 0.5) / N;
      for (let i = 0; i < N; i++) {
        const x = (i + 0.5) / N;
        const pf = 0.5 + 0.5 * (perlin(x, y, z, 4, 3) * 0.62 + perlin(x, y, z, 8, 5) * 0.26 + perlin(x, y, z, 16, 9) * 0.12);
        const wf = worley(w1, 4, x, y, z) * 0.625 + worley(w2, 8, x, y, z) * 0.25 + worley(w3, 16, x, y, z) * 0.125;
        const o = ((k * N + j) * N + i) * 2;
        // (the billows: Worley's round cells, their sizes and the gaps between them stirred by the Perlin noise)
        raw[o] = wf * (0.55 + 0.9 * pf) - 0.2 * pf;
        raw[o + 1] = worley(d1, 6, x, y, z) * 0.625 + worley(d2, 12, x, y, z) * 0.25 + worley(d3, 24, x, y, z) * 0.125;
      }
      if (jobs.late()) yield;
    }
  }
  // each channel stretched to the whole range between its 1st and 99th hundredth, so a threshold on it reads the same
  // share of the volume whatever the mix
  const data = new Uint8Array(N * N * N * 2);
  for (let c = 0; c < 2; c++) {
    const v = new Float32Array(N * N * N);
    for (let i = 0; i < v.length; i++) v[i] = raw[i * 2 + c];
    const sorted = Float32Array.from(v).sort(), lo = sorted[(v.length * 0.01) | 0], hi = sorted[(v.length * 0.99) | 0];
    for (let i = 0; i < v.length; i++) data[i * 2 + c] = Math.round(Math.min(1, Math.max(0, (v[i] - lo) / (hi - lo))) * 255);
    yield;
  }
  const tex = new THREE.Data3DTexture(data, N, N, N);
  tex.format = THREE.RGFormat; tex.type = THREE.UnsignedByteType;
  tex.wrapS = tex.wrapT = tex.wrapR = THREE.RepeatWrapping;
  tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = true; tex.unpackAlignment = 1;
  tex.needsUpdate = true;
  out.tex = tex;
}

const VERT = /* glsl */ `
precision highp float;
in vec3 position;
in vec2 uv;
out vec2 vUv;
void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;

const FRAG = /* glsl */ `
precision highp float;
precision highp sampler3D;
uniform sampler3D tNoise;
uniform mat4 uInvProj, uCamWorld;
uniform vec3 uCam;
uniform vec2 uNearFar;      // the camera's near and far (m)
uniform vec2 uFog;          // the scene's fog near and far as three.js has them (see hz below)
uniform vec4 uLow;          // LOW: amount, CLOUD HEIGHT (m), thickness (m), see-through
uniform vec4 uAt;           // LOW_AT: the wind's clock (s), the eased ground under the camera, -, HIGH CLOUDS
uniform vec3 uSunL;         // the way to the light that lights things (its height: the look's sunh)
uniform vec3 uSunV;         // the way to the sky's own evening sun (the silver edge, the light through a thin edge)
uniform vec3 uLowCol;       // the clouds' colour (linear), LOW_COL
uniform float uSat;         // the look's lowsat, CLOUD COLOUR (LOW_SAT): 0 grey, 1 as lit
uniform vec3 uFogCol;       // the haze's colour (linear)
uniform vec3 uSunCol;       // the sun's light on them (linear), as the scene's sun lights a white surface
uniform vec3 uAmb;          // the sky's light on them (linear), as the scene's sky light does
uniform float uExpo;        // three.js's toneMappingExposure
uniform float uDebug;
uniform float uSteps;       // steps along the way (40 at the top rungs, fewer under: detail)
uniform float uPxAng;       // one pixel of the clouds' picture, as an angle (radians)
uniform float uFrame;       // the frame's count (the march's pattern moves on each frame; the smoothing keeps the frames before)
uniform float uCheck;       // 1: half the pixels marched this frame, the rest taken from the last frame's march (0 after a jump)
uniform sampler2D tPrev, tPrevFar;    // the last frame's march, and how far its clouds stood
uniform mat4 uPrevVP;       // the last frame's camera
in vec2 vUv;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outDist;     // how far the cloud stands, sqrt(m / 3000) (1 where there is none)

vec3 RRTAndODTFit(vec3 v) { vec3 a = v * (v + 0.0245786) - 0.000090537; vec3 b = v * (0.983729 * v + 0.4329510) + 0.238081; return a / b; }
vec3 aces(vec3 c) {
  const mat3 I = mat3(vec3(0.59719, 0.07600, 0.02840), vec3(0.35458, 0.90834, 0.13383), vec3(0.04823, 0.01566, 0.83777));
  const mat3 O = mat3(vec3(1.60475, -0.10208, -0.00327), vec3(-0.53108, 1.10813, -0.07276), vec3(-0.07367, -0.00605, 1.07602));
  c *= uExpo / 0.6; c = O * RRTAndODTFit(I * c); return clamp(c, 0.0, 1.0);
}
vec3 toScreen(vec3 c) { c = aces(c); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
float remap(float v, float a, float b, float c, float d) { return c + (v - a) / (b - a) * (d - c); }

// The kind of cloud and where it stands, from two broad reads of the noise picture (a weather map, as such clouds are
// steered): cov how much cloud there is here (0 none), kind 0 a torn low bank, 1 a heap, base its floor over the
// eased ground (m), top its top.
vec4 weather(vec2 xz) {
  vec2 wind = uAt.x * vec2(1.6, 0.6);
  float a = texture(tNoise, vec3((xz - wind) * 0.0011, 0.31)).r;
  float b = texture(tNoise, vec3((xz - wind * 0.8) * 0.0037 + vec2(0.37, 0.71), 0.67)).r;
  float c = texture(tNoise, vec3((xz - wind * 0.5) * 0.0009 + vec2(0.13, 0.52), 0.83)).g;
  float th = 0.6 - 0.1 * min(uLow.x, 2.0);
  float cov = smoothstep(th, th + 0.2, 0.55 * a + 0.45 * b);
  // (no crumbs: where there is a cloud at all, it is a cloud of some size)
  cov = cov > 0.0 ? 0.3 + 0.7 * cov : 0.0;
  float kind = smoothstep(0.35, 0.75, c);
  float H = uLow.y;
  // (no floor under CLOUD HEIGHT less 26 m: up to some 30 m the lowest banks reach into the treetops, higher the whole
  // layer stands over them; Martin, 17 Dec 2026: "cloud height 60 still seems to be before the trees", the banks' floor
  // was an eighth of it, 7 m)
  float base = max(mix(H * 0.12, H * mix(0.5, 1.25, b), kind), H - 26.0);
  float top = base + uLow.z * mix(0.45 + 0.5 * a, 1.0 + 1.6 * a, kind);
  return vec4(cov, kind, base, top);
}
// How dense the cloud is at p (y over the eased ground), from its weather w. lod 1: the fine eating too.
float density(vec3 p, vec4 w, bool fine, float lod) {
  float y = p.y - uAt.y;
  float h = (y - w.z) / max(w.w - w.z, 1.0);
  if (h <= 0.0 || h >= 1.0 || w.x <= 0.0) return 0.0;
  // (a heap: a flat floor, sides that draw in towards a rounded top; a low bank: soft above and below, torn)
  float prof = mix(smoothstep(0.0, 0.25, h) * smoothstep(1.0, 0.55, h), smoothstep(0.0, 0.07, h) * smoothstep(1.0, 0.7, h), w.y);
  float cov = w.x * mix(1.0, 1.0 - 0.55 * h, w.y);
  // billows that rise and roll as they drift: the shape scrolls with the wind and slowly upward
  vec3 q = p - vec3(uAt.x * 1.6, -uAt.x * 0.35, uAt.x * 0.6);
  // (read as coarsely as the step is long, from the picture's own smaller copies: no sparkle far off)
  float shape = textureLod(tNoise, q * vec3(1.0 / 110.0, 1.0 / 80.0, 1.0 / 110.0), max(0.0, log2(lod / 1.7))).r;
  float d = remap(shape * prof, 1.0 - cov, 1.0, 0.0, 1.0) * 3.0;
  if (d <= 0.0) return 0.0;
  if (fine && lod < 6.0) {
    // (the edges eaten by finer noise that turns over faster: wisps at the bottom, cauliflower at the top)
    vec3 r = p - vec3(uAt.x * 2.4, -uAt.x * 0.9, uAt.x * 1.1);
    float det = textureLod(tNoise, r * (1.0 / 38.0), max(0.0, log2(lod / 0.6))).g;
    det = mix(det, 1.0 - det, clamp(h * 4.0, 0.0, 1.0));
    d = remap(d, det * 0.55, 3.0, 0.0, 3.0);      // (0.9 at first: he, 16 Dec, "they could be more milky")
  }
  return max(d, 0.0);
}
// the higher heaps over it all (HIGH CLOUDS): 3 to 6 times CLOUD HEIGHT up
float highDensity(vec3 p) {
  if (uAt.w <= 0.0) return 0.0;      // (HIGH CLOUDS went on 16 Dec: no reads for them, five a lit step)
  float y = p.y - uAt.y, H = uLow.y, lo = H * 3.0, hi = H * 6.2;
  float h = (y - lo) / (hi - lo);
  if (h <= 0.0 || h >= 1.0) return 0.0;
  vec2 wind = uAt.x * vec2(2.2, 1.0);
  float c = texture(tNoise, vec3((p.xz - wind) * 0.0012 + vec2(0.61, 0.27), 0.47)).r;
  float cov = clamp(remap(c, 0.68 - 0.12 * uAt.w, 0.95, 0.0, 1.0), 0.0, 1.0) * (1.0 - 0.6 * h);
  if (cov <= 0.0) return 0.0;
  float shape = texture(tNoise, (p - vec3(wind.x, 0.0, wind.y)) * vec3(1.0 / 300.0, 1.0 / 200.0, 1.0 / 300.0)).r;
  float prof = smoothstep(0.0, 0.2, h) * smoothstep(1.0, 0.5, h);
  return max(remap(shape * prof, 1.0 - cov, 1.0, 0.0, 1.0), 0.0) * min(uAt.w, 1.5);
}
float hg(float c, float g) { float g2 = g * g; return (1.0 - g2) / (12.566 * pow(1.0 + g2 - 2.0 * g * c, 1.5)); }

void main() {
  // (every way is marched as if nothing stood before the clouds: what does is settled by the card's own depth test
  // when the picture is laid into the scene, by how far each cloud stands)
  vec4 v = uInvProj * vec4(vUv * 2.0 - 1.0, 1.0, 1.0);
  vec3 vp = v.xyz / v.w;
  vec3 rd = normalize(mat3(uCamWorld) * vp);
  // Half the pixels a frame, in a checkerboard that changes sides each frame (Martin, 17 Dec 2026, of the night's ideas:
  // "clouds checkerboard"), its squares 2 x 2 pixels, the card's own blocks (a block half left out leaves the march's
  // noise reads in the other half without their differences, and the clouds came out another shape): the other half
  // reads the last frame's march where its cloud stood then (that frame's matrices and the cloud's distance), as the
  // smoothing reads its history. Past the last frame's picture, marched.
  if (uCheck > 0.0 && mod(floor(gl_FragCoord.x * 0.5) + floor(gl_FragCoord.y * 0.5) + uFrame, 2.0) > 0.5) {
    float pf = texture(tPrevFar, vUv).r;
    vec4 pc = uPrevVP * vec4(uCam + rd * clamp(pf * pf * 3000.0, 60.0, 2600.0), 1.0);
    vec2 puv = pc.xy / pc.w * 0.5 + 0.5;
    if (pc.w > 0.0 && all(greaterThan(puv, vec2(0.0))) && all(lessThan(puv, vec2(1.0)))) {
      outColor = texture(tPrev, puv); outDist = texture(tPrevFar, puv); return;
    }
  }
  outDist = vec4(1.0);
  // the layer's bounds over the eased ground
  float H = uLow.y;
  float y0 = uAt.y + max(H * 0.1, H - 27.0), y1 = uAt.y + (uAt.w > 0.0 ? H * 6.3 : H * 1.3 + uLow.z * 2.7);
  float t0 = 0.0, t1 = 1e6;
  if (abs(rd.y) > 1e-4) {
    float a = (y0 - uCam.y) / rd.y, b = (y1 - uCam.y) / rd.y;
    t0 = max(min(a, b), 0.0); t1 = max(a, b);
  } else if (uCam.y < y0 || uCam.y > y1) { outColor = vec4(0.0); return; }
  float fogEnd = floor(uFog.y);
  t1 = min(t1, 2600.0);
  t0 = max(t0, 30.0);
  if (t1 <= t0) { outColor = vec4(0.0); return; }
  // 40 steps at most, closer near the camera; set off by an even pattern from pixel to pixel that moves on by the golden
  // ratio each frame, so the frames the smoothing keeps average it away (Martin, 16 Dec: "large coarse grain")
  float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uFrame * 0.6180339);
  const int STEPS = 40;
  float steps = uSteps;
  float span = t1 - t0;
  float cosT = dot(rd, uSunV);
  float phase = mix(hg(cosT, 0.62), hg(cosT, -0.2), 0.35) * 12.566;
  float silver = hg(cosT, 0.85) * 12.566;
  vec3 scat = vec3(0.0);
  float T = 1.0, tPrev = t0, far = 0.0;
  // the sky's light on a cloud's top and its underside, leaning to the clouds' own colour
  float la = dot(uAmb, vec3(0.3, 0.55, 0.15)), ll = max(dot(uLowCol, vec3(0.3, 0.55, 0.15)), 1e-3);
  vec3 amb1 = mix(uAmb, uLowCol * (la / ll), 0.4) * 1.15, amb0 = amb1 * 0.4;
  for (int i = 0; i < STEPS; i++) {
    if (float(i) >= steps) break;
    float f = (float(i) + j) / steps;
    float t = t0 + span * f * f;
    float dt = t - tPrev; tPrev = t;
    if (i == 0) dt = span / (steps * steps);
    vec3 p = uCam + rd * t;
    vec4 w = weather(p.xz);
    // (the size of this pixel of the clouds' picture at that distance: the noise is read no finer)
    float foot = max(t * uPxAng, dt * 0.3);
    // (CLOUD SEE-THROUGH: some clouds thin all through, by a broad read of their own)
    float thin = uLow.w > 0.0 ? mix(1.0, 0.3 + 0.7 * smoothstep(0.3, 0.6, texture(tNoise, vec3((p.xz - uAt.x * vec2(1.6, 0.6)) * 0.0031, 0.11)).g), uLow.w) : 1.0;
    float d = density(p, w, true, foot) * uLow.x * thin + highDensity(p);
    // (none near the camera: a cloud begins some 60 m off, so what stands by the road is never in one; he, 16 Dec: "the
    // start finish should remain fully visible as the clouds are not that low")
    d *= smoothstep(30.0, 90.0, t);
    if (d > 0.004) {
      // the light through the cloud towards the sun: four reads, further each, in this place's weather
      float od = 0.0;
      for (int k = 0; k < 4; k++) {
        float s = 3.0 * exp2(float(k) * 1.2);
        vec3 q = p + uSunL * s;
        od += (density(q, w, false, max(foot, s * 0.5)) * uLow.x * thin + highDensity(q)) * s * 0.6;
      }
      float sigma = 0.16;
      // (Beer's law, as it lights with the sun's forward glow and the silver edge, and a share of the light scattered
      // many times, which goes every way and keeps a deep cloud's inside from black)
      float T1 = exp(-od * sigma), Tm = 0.14 * exp(-od * sigma * 0.22);
      // (the dark rim of a cloud's lit side seen with the sun behind the camera: "powder")
      float powder = mix(1.0, 1.0 - exp(-d * sigma * 22.0), 0.5 * (1.0 - max(cosT, 0.0)));
      float hy = clamp((p.y - uAt.y - w.z) / max(w.w - w.z, 1.0), 0.0, 1.0);
      vec3 lum = uSunCol * (T1 * powder * (phase + silver * 0.4 * (1.0 - smoothstep(0.0, 0.4, d))) + Tm) + mix(amb0, amb1, hy) * (0.6 + 0.4 * T1);
      // (CLOUD COLOUR: the light on the cloud drawn towards its own brightness or away from it; Martin, 17 Dec 2026: "the
      // cloud color seems to be impacting something else on the sliders? does not change the color of the clouds")
      float lg = dot(lum, vec3(0.2126, 0.7152, 0.0722));
      lum = max(vec3(0.0), lg + (lum - lg) * uSat);
      if (uDebug > 0.5) lum = vec3(T1 * 0.5); if (uDebug > 1.5) lum = vec3(d * 0.2);
      // (the haze between the camera and this part of the cloud: as three.js's fog has it, and towards the sky less)
      float hz = smoothstep(uFog.x, fogEnd, t);
      hz *= mix(1.0, 0.35, smoothstep(0.03, 0.35, rd.y));
      lum = mix(lum, uFogCol, hz);
      float ext = max(d * 0.18, 1e-5);
      float tr = exp(-ext * dt);
      scat += T * lum * (1.0 - tr);
      far += T * (1.0 - tr) * t;
      T *= tr;
      if (T < 0.02) break;
    } else if (w.x <= 0.0 && i > 3) {
      // (clear air under this part of the weather map: a longer step)
      i += 1;
    }
  }
  float a = 1.0 - T;
  if (a < 0.002) { outColor = vec4(0.0); return; }
  outColor = vec4(toScreen(scat / a) * a, a);
  // (the mean of what shows; the sheet lays it in further back still, see LAY)
  outDist = vec4(vec3(sqrt(clamp(far / a / 3000.0, 0.0, 1.0))), 1.0);
}`;

// The march's own pattern is smoothed away in the clouds' small picture before it is laid into the scene: the nine
// reads round each pixel, a pixel and a half apart (each a blend of four: some five pixels across, a milky cloud), and
// then the pictures of the frames before, read where this pixel's cloud stood in them (the camera's last matrices and
// the cloud's own distance) and held inside what the nine show now, so turning leaves no trail. Each frame's pattern is
// another, so a few frames average the grain out (Martin, 16 Dec 2026, of the first version: "clouds seem fairly grainy
// ... large coarse grain": one pattern, stretched four times, stood still on the screen).
const SMOOTH = /* glsl */ `
precision highp float;
uniform sampler2D tMap, tFar, tHist, tHistFar;
uniform vec2 uPx;
uniform mat4 uInvProj, uCamWorld, uPrevVP;
uniform float uHist;        // how much of the frames before is kept (0 at the first frame and after a jump, more standing still)
in vec2 vUv;
layout(location = 0) out vec4 outColor;
layout(location = 1) out vec4 outDist;
void main() {
  vec4 acc = vec4(0.0), mn = vec4(1e5), mx = vec4(0.0); float fa = 0.0, fmn = 1.0, fmx = 0.0;
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
    vec2 uv = vUv + vec2(float(x), float(y)) * uPx * 1.5;
    float w = (x == 0 ? 2.0 : 1.0) * (y == 0 ? 2.0 : 1.0) / 16.0;
    vec4 k = texture(tMap, uv); float f = texture(tFar, uv).r;
    acc += k * w; fa += f * w;
    mn = min(mn, k); mx = max(mx, k); fmn = min(fmn, f); fmx = max(fmx, f);
  }
  outColor = acc; outDist = vec4(vec3(fa), 1.0);
  if (uHist <= 0.0) return;
  vec4 v = uInvProj * vec4(vUv * 2.0 - 1.0, 1.0, 1.0);
  vec3 wp = (uCamWorld * vec4(normalize(v.xyz / v.w) * clamp(fa * fa * 3000.0, 60.0, 1500.0), 1.0)).xyz;
  vec4 pc = uPrevVP * vec4(wp, 1.0);
  vec2 puv = pc.xy / pc.w * 0.5 + 0.5;
  if (pc.w <= 0.0 || any(lessThan(puv, vec2(0.0))) || any(greaterThan(puv, vec2(1.0)))) return;
  // (the box the frames before are held in is a fifth wider than what the nine show: held to its very edge, a pixel
  // whose nine reads change with the pattern took the new frame's grain each time, a flicker standing still)
  vec4 wd = (mx - mn) * 0.2; float fw = (fmx - fmn) * 0.2;
  outColor = mix(acc, clamp(texture(tHist, puv), mn - wd, mx + wd), uHist);
  // (the distance kept longer than the colour, 0.93 at least: it decides which sheet stands before a crown, and a
  // distance that wandered with the march's pattern moved that line about)
  outDist = vec4(vec3(mix(fa, clamp(texture(tHistFar, puv).r, fmn - fw, fmx + fw), max(uHist, 0.93))), 1.0);
}`;

// Laid into the scene: one sheet over the whole frame, drawn after everything solid and before everything see-through,
// which writes each pixel's depth as its cloud's own distance, so the card's depth test keeps the cloud behind whatever
// stands nearer, at the frame's own sharpness, edge smoothing and all (Martin, 16 Dec 2026, of the clouds laid over the
// finished frame by its depths: "the start finish should remain fully visible ... the pirita pills are cropped by the
// clouds ... the edges of trees are very problematic": a see-through thing writes no depth, and a crown's edge is
// finer than a pixel of the clouds). What is see-through is drawn over the clouds as over the sky.
const LAY_VERT = /* glsl */ `
precision highp float;
in vec3 position;
out vec2 vUv;
void main() { vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
// (five sheets of the one program, a fifth of the cover each, from a fifth nearer than the mean to half again and 60 m
// behind it: Martin, 17 Dec 2026, of three, "potentially more layers would add smoother transitions aswell?")
const LAYERS = [[0.8, 0], [1.0, 12], [1.2, 25], [1.35, 42], [1.5, 60]];
const LAY = /* glsl */ `
precision highp float;
uniform sampler2D tMap, tFar;
uniform mat4 uInvProj, uProj;
uniform vec2 uAt;           // this sheet's distance: the cloud's mean distance times x, plus y (m)
in vec2 vUv;
out vec4 outColor;
// (the quarter picture stretched to the frame by a cubic B-spline, four of the card's own blended reads: read plainly, each
// of its pixels showed as a square of four by four in a soft sky, and a crown about as far as its cloud was cut along
// those squares; Martin, 17 Dec 2026: "clouds sometimes a touch squaery")
vec4 bspline(sampler2D t, vec2 uv, out float far) {
  vec2 size = vec2(textureSize(t, 0)), p = uv * size - 0.5, i = floor(p), f = p - i, f2 = f * f, f3 = f2 * f;
  vec2 w0 = (1.0 - 3.0 * f + 3.0 * f2 - f3) / 6.0, w1 = (4.0 - 6.0 * f2 + 3.0 * f3) / 6.0;
  vec2 w2 = (1.0 + 3.0 * f + 3.0 * f2 - 3.0 * f3) / 6.0, w3 = f3 / 6.0;
  vec2 g0 = w0 + w1, g1 = w2 + w3;
  vec2 a = (i - 0.5 + w1 / g0) / size, b = (i + 1.5 + w3 / g1) / size;
  far = g0.y * (g0.x * texture(tFar, a).r + g1.x * texture(tFar, vec2(b.x, a.y)).r)
      + g1.y * (g0.x * texture(tFar, vec2(a.x, b.y)).r + g1.x * texture(tFar, b).r);
  return g0.y * (g0.x * texture(t, a) + g1.x * texture(t, vec2(b.x, a.y)))
       + g1.y * (g0.x * texture(t, vec2(a.x, b.y)) + g1.x * texture(t, b));
}
void main() {
  float f;
  vec4 k = bspline(tMap, vUv, f);
  if (k.a < 0.004) discard;
  // (one of five sheets, each a fifth of the cloud's cover, laid in at five distances round the mean of what shows
  // (see LAYERS): a crown inside a bank is veiled by the share of it before the crown, in steps, where one
  // sheet cut it whole or not at all, and that cut flipped from frame to frame wherever a crown stood about as far as
  // its cloud (Martin, 17 Dec 2026: "the tree tops are cut more off by the clouds", then "still flickering around trees.
  // check the drone angle in pirita lap")
  float b = 1.0 - pow(1.0 - min(k.a, 0.999), ${(1 / LAYERS.length).toFixed(6)});
  k *= b / k.a;
  float dist = f * f * 3000.0 * uAt.x + uAt.y;
  vec4 v = uInvProj * vec4(vUv * 2.0 - 1.0, 1.0, 1.0);
  vec3 dir = normalize(v.xyz / v.w);
  vec4 c = uProj * vec4(0.0, 0.0, dist * dir.z, 1.0);
  gl_FragDepth = clamp(c.z / c.w * 0.5 + 0.5, 0.0, 0.9999999);
  outColor = k;
}`;

// The pass: made once; `draw` is called by the finish (src/look.js) between the scene's drawing and its own passes.
export function createCloudPass(renderer) {
  const baked = { tex: null };
  let job = null;
  const mat = new THREE.RawShaderMaterial({
    glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, depthTest: false, depthWrite: false, toneMapped: false, fog: false,
    uniforms: {
      tNoise: { value: null },
      uInvProj: { value: new THREE.Matrix4() }, uCamWorld: { value: new THREE.Matrix4() }, uCam: { value: new THREE.Vector3() },
      uNearFar: { value: new THREE.Vector2() }, uFog: { value: new THREE.Vector2(0, 1000) },
      uLow: { value: new THREE.Vector4() }, uAt: { value: new THREE.Vector4() },
      uSunL: { value: new THREE.Vector3(0, 1, 0) }, uSunV: { value: new THREE.Vector3(0, 0.1, 1) },
      uLowCol: { value: new THREE.Vector3(0.9, 0.6, 0.75) }, uFogCol: { value: new THREE.Color() }, uSunCol: { value: new THREE.Vector3(0.8, 0.6, 0.45) }, uAmb: { value: new THREE.Vector3(0.36, 0.3, 0.45) },
      uExpo: { value: 1 }, uSat: LOW_SAT, uDebug: { value: 0 }, uPxAng: { value: 0.004 }, uSteps: { value: 40 }, uFrame: { value: 0 },
      uCheck: { value: 0 }, tPrev: { value: null }, tPrevFar: { value: null }, uPrevVP: { value: null },
    },
  });
  // (the clouds' picture and, beside it, how far each pixel's cloud stands: two pictures a target; two targets for the
  // smoothed ones, taken in turn: one is written while the scene reads the other's last frame)
  // (in half floats where the card can draw into them: kept over many frames at 8 bits a value, a slow change stuck on
  // a step and the cloud's soft shading stood in rings that moved; 0.4 MB more at 1080p)
  const half = renderer.extensions.has('EXT_color_buffer_float') || renderer.extensions.has('EXT_color_buffer_half_float');
  const opts = { count: 2, depthBuffer: false, stencilBuffer: false, generateMipmaps: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, type: half ? THREE.HalfFloatType : THREE.UnsignedByteType };
  // (two of the march's own, taken in turn: one is written while the half not marched reads the other; ?cloudcheck=0 all
  // marched each frame)
  const CHECK = typeof location === 'undefined' || new URLSearchParams(location.search).get('cloudcheck') !== '0';
  const raws = [new THREE.WebGLRenderTarget(2, 2, opts), new THREE.WebGLRenderTarget(2, 2, opts)];
  let raw = raws[0];
  const pics = [new THREE.WebGLRenderTarget(2, 2, opts), new THREE.WebGLRenderTarget(2, 2, opts)];
  let cur = 0, frames = 0, hist = false, keep = 0.85;
  const vp = new THREE.Matrix4(), prevVP = new THREE.Matrix4(), lastCam = new THREE.Vector3(), camAt = new THREE.Vector3();
  const lastLook = new THREE.Quaternion(), look = new THREE.Quaternion();
  mat.uniforms.uPrevVP.value = prevVP;
  const rawOpts = { glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, toneMapped: false, fog: false };
  const smooth = new THREE.RawShaderMaterial({ ...rawOpts, vertexShader: VERT, fragmentShader: SMOOTH,
    uniforms: { tMap: { value: raw.textures[0] }, tFar: { value: raw.textures[1] }, tHist: { value: null }, tHistFar: { value: null }, uPx: { value: new THREE.Vector2() },
      uInvProj: { value: mat.uniforms.uInvProj.value }, uCamWorld: { value: mat.uniforms.uCamWorld.value }, uPrevVP: { value: prevVP }, uHist: { value: 0 } } });
  // (the sheet: its own colours over the frame's, the frame's alpha left as it is: the lens blur's distances)
  const lay = new THREE.RawShaderMaterial({ ...rawOpts, vertexShader: LAY_VERT, fragmentShader: LAY, depthTest: true, transparent: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    uniforms: { tMap: { value: null }, tFar: { value: null }, uInvProj: { value: mat.uniforms.uInvProj.value }, uProj: { value: new THREE.Matrix4() } } });
  const sheet = new THREE.Group(), plane = new THREE.PlaneGeometry(2, 2);
  sheet.visible = false; sheet.name = 'clouds';
  for (const [x, y] of LAYERS) {
    const m = lay.clone();
    m.uniforms = { ...lay.uniforms, uAt: { value: new THREE.Vector2(x, y) } };
    const it = new THREE.Mesh(plane, m);
    it.frustumCulled = false; it.renderOrder = -1e6;
    sheet.add(it);
  }
  const api = {
    // whether the pass draws (the page's switch: the look's lowc over 0, a computer's rungs with the effects)
    on: false,
    // half the pixels marched a frame (below)
    check: CHECK,
    // the march's steps by the graphics level's effects (applyFx in main.js: 1 all, under it fewer)
    set detail(k) { mat.uniforms.uSteps.value = k >= 1 ? 40 : 28; },
    get target() { return pics[cur]; }, material: mat,
    // the sheet the page puts into its scene; shown only while the finish draws the frame (never in a mirror's look)
    sheet,
    get noise() { return baked.tex; },
    // how a picture goes to the card (sendTex in main.js)
    send: null,
    // The noise is made in the work queue the first time the clouds are wanted (the page asks at its start, behind the
    // loading bar, where the queue runs a job at once) and sent to the card from there.
    warming: false,      // (the finish making its programs ready: drawn once with no noise yet, for the program)
    get ready() {
      if (baked.tex || api.warming) return true;
      if (!job) job = jobs.add(function* () { yield* bakeNoise(baked); if (api.send) api.send(baked.tex); else jobs.upload(baked.tex); }, 'cloud noise');
      return false;
    },
    // this frame's values (the camera, the fog; the sun's two ways set by the page in sunL and sunV), from the finish
    // once the scene is drawn and the camera's matrices are this frame's
    sunL: new THREE.Vector3(0, 1, 0), sunV: new THREE.Vector3(0, 0.1, 1), lights: null,
    frame(camera, fog) {
      const u = mat.uniforms;
      u.uInvProj.value.copy(camera.projectionMatrixInverse); u.uCamWorld.value.copy(camera.matrixWorld);
      u.uCam.value.setFromMatrixPosition(camera.matrixWorld); u.uNearFar.value.set(camera.near, camera.far);
      // (the frames before are kept unless the camera jumped: over 40 m since the last frame, a map jump or a reset)
      prevVP.copy(vp); vp.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
      camAt.copy(u.uCam.value); const moved = camAt.distanceTo(lastCam); hist = frames > 0 && moved < 40; lastCam.copy(camAt);
      // (standing still, the frames before are kept longer, up to 0.95, so the march's pattern averages out over twenty
      // frames rather than seven; moving or turning, back to 0.85 at once, so nothing trails)
      camera.getWorldQuaternion(look); const turned = 1 - Math.abs(look.dot(lastLook)); lastLook.copy(look);
      keep = moved < 0.05 && turned < 2e-6 ? Math.min(0.95, keep + 0.01) : 0.85;
      u.uFrame.value = frames++ % 64;
      if (fog) u.uFog.value.set(Math.max(0, fog.near), fog.far);
      u.uLow.value.set(LOW.x, LOW.y, LOW.z, LOW.w); u.uAt.value.set(LOW_AT.x, LOW_AT.y, LOW_AT.z, LOW_AT.w);
      lay.uniforms.uProj.value.copy(camera.projectionMatrix);
      u.uSunL.value.copy(api.sunL).normalize(); u.uSunV.value.copy(api.sunV).normalize();
      u.uLowCol.value.set(LOW_COL.x, LOW_COL.y, LOW_COL.z);
      if (fog) u.uFogCol.value.copy(fog.color);
      // (the scene's own lights, as they light a white surface: a cloud is as bright as a white wall in the same light)
      if (api.lights) {
        const { sun, hemi } = api.lights, k = 1 / Math.PI;
        u.uSunCol.value.set(sun.color.r, sun.color.g, sun.color.b).multiplyScalar(sun.intensity * k * 1.3);
        u.uAmb.value.set(hemi.color.r, hemi.color.g, hemi.color.b).multiplyScalar(hemi.intensity * k);
      }
      u.uExpo.value = renderer.toneMappingExposure;
    },
    // into its picture, a quarter of the frame's width and height, before the scene is drawn
    draw(w, h, pass) {
      const tw = Math.max(2, Math.ceil(w / 4)), th = Math.max(2, Math.ceil(h / 4));
      if (raw.width !== tw || raw.height !== th) { for (const t of [...pics, ...raws]) t.setSize(tw, th); hist = false; }
      mat.uniforms.tNoise.value = baked.tex;
      // (the last frame's march is read by the half not marched; the new one goes into the other picture)
      const last = raw;
      raw = raws[raws[0] === raw ? 1 : 0];
      mat.uniforms.uCheck.value = api.check && hist ? 1 : 0;
      mat.uniforms.tPrev.value = last.textures[0]; mat.uniforms.tPrevFar.value = last.textures[1];
      mat.uniforms.uPxAng.value = 2 * Math.atan(Math.abs(mat.uniforms.uInvProj.value.elements[5]) || 0.55) / th;      // (the view's height as an angle, over the picture's)
      pass(mat, raw);
      const su = smooth.uniforms;
      su.tMap.value = raw.textures[0]; su.tFar.value = raw.textures[1];
      su.uPx.value.set(1 / tw, 1 / th);
      su.tHist.value = pics[cur].textures[0]; su.tHistFar.value = pics[cur].textures[1]; su.uHist.value = hist ? keep : 0;
      cur = 1 - cur;
      pass(smooth, pics[cur]);
      lay.uniforms.tMap.value = pics[cur].textures[0]; lay.uniforms.tFar.value = pics[cur].textures[1];
    },
  };
  return api;
}
