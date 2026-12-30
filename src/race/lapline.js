// A lap's racing line, worn darker where the cars really drive, and their tyre marks: Pirita-Kose (Martin 28 Nov 2026:
// "implement the ideal trajectory darker part and then some tire tracks that fit in nicely and are not too aggressive",
// src/world/tln/piritaline.js) and Toomemägi (Martin 28 Nov 2026: "the darker ideal trajectory slight darkening ...
// add also a bit of skid marks", src/race/toomeline.js).
//
// Made from the laps driven there (src/race/laplines.js sends a lap's drive): tools/race/lap-line-bake.py sums the
// wheel paths of all of them and writes a JSON beside the map's data, fetched when the car first comes by:
//  band: how worn the road is, 0..255, on a grid laid along the lap: a row a metre, a column every half metre from E
//        metres left of the lap's line to E right (the line's way smoothed over TURN_M metres either side, so the grid
//        does not fold inside the tight corners; the tool reads the drives in the same frame);
//  marks: where a wheel slid, a ribbon each: [lap point, then x, z, width, strength per point] (cm from the lap's
//        first point, strength 0..100).
// Both are multiplied over the road as Tallinn's patches and seals are (src/world/tln/multiply.js), so the road keeps
// its own light, colour and texture. Built a stretch at a time as the car comes near, through the work queue; a
// stretch is two meshes, the band's quads only where there is any wear, and none of it is a picture.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { TOUCH } from '../touch.js';
import { letGo } from '../world/cardonly.js';
import { multiplySlopeMaterial, slopeLift } from '../world/tln/multiply.js';

const TURN_M = 8;                    // (as tools/race/lap-line-bake.py TURN_M)
const STRETCH = 200;                 // metres of the lap a mesh covers
const NEAR = 340, FAR = 520;         // built when the car is this near a stretch's middle; shown within FAR
// worn grass where the line runs over it (a cut corner): the turf pressed and rubbed through to soil, a factor on the ground
const SOIL = [0.8, 0.72, 0.6], SOIL_W = 0.7;
const DROP = 900;                    // let go beyond this (built again when the car comes back: it holds little either way),
                                     // unless `keep()` (a hotlap: the whole Pirita-Kose lap's is 6 MB, and built again every lap it was 31 jobs a lap)
// (the arrays are let go once on the graphics card: nothing reads them back, src/world/parked.js does the same)
const onCard = (geo) => { for (const a of [...Object.values(geo.attributes), geo.index]) a?.onUpload(letGo); return geo; };

const vert = (lift) => /* glsl */ `
#include <common>
#include <fog_pars_vertex>
attribute float w;
attribute float s;
varying float vW;
varying float vS;
varying vec2 vP;
void main() {
  vW = w; vS = s; vP = position.xz;
  vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
  #include <fog_vertex>
  // (drawn where it lies but depth-tested 0.1 m higher, however low the camera looks: over a pavement's laid paving too)
${slopeLift(lift)}  gl_Position = projectionMatrix * mvPosition;
}`;
const FRAG = /* glsl */ `
#include <common>
#include <fog_pars_fragment>
varying float vW;
varying float vS;
varying vec2 vP;
uniform vec3 rubberLog;
uniform vec3 soilLog;
uniform float core;
uniform float blot;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + 1.0), f.x), f.y);
}
void main() {
  // rubber does not lie evenly: blotchy over metres, grainy close by (not on phones: an even band, see GRAIN)
  #ifdef GRAIN
    float g = mix(0.92, 0.7 + 0.45 * vn(vP * 0.55) + 0.25 * (vn(vP * 3.7) - 0.5), blot);
  #else
    float g = 0.92;
  #endif
  vec3 f = exp(clamp(pow(vW, core) * g, 0.0, 1.3) * mix(rubberLog, soilLog, vS));     // (rubber on hard ground, worn soil on grass)
  #ifdef USE_FOG
    f = mix(f, vec3(1.0), smoothstep(fogNear, fogFar, vFogDepth));
  #endif
  float al = clamp(max(max(1.0 - f.r, 1.0 - f.g), 1.0 - f.b), 0.0, 1.0);
  gl_FragColor = vec4(max(f - 1.0 + al, 0.0), al);
}`;
// On a phone the band is drawn even, without the blotches and grain worked out for every pixel: on the velodrome it lies
// over a quarter to a half of the picture (Martin 6 Dec 2026, his Xiaomi there: the frame rate uneven 69% of the time)
const GRAIN = !TOUCH;
const bandMats = new Map();
const bandMaterial = (rubber, core, lift, off = -3, soil = SOIL, blot = 1) => bandMats.get(rubber.join() + core + '/' + lift + '/' + off + '/' + soil.join() + '/' + blot) || bandMats.set(rubber.join() + core + '/' + lift + '/' + off + '/' + soil.join() + '/' + blot, new THREE.ShaderMaterial({
  uniforms: { ...THREE.UniformsUtils.merge([THREE.UniformsLib.fog]), rubberLog: { value: new THREE.Vector3(...rubber.map(Math.log)) }, soilLog: { value: new THREE.Vector3(...soil.map(Math.log)) }, core: { value: core }, blot: { value: blot } }, vertexShader: vert(lift), fragmentShader: FRAG, side: THREE.DoubleSide, defines: GRAIN ? { GRAIN: 1 } : {},
  fog: true, transparent: true, depthWrite: false, toneMapped: false,
  blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
  blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, polygonOffset: true, polygonOffsetFactor: off, polygonOffsetUnits: off,
})).get(rubber.join() + core + '/' + lift + '/' + off + '/' + soil.join() + '/' + blot);

// lap: the lap's points ({ pts }); url: the baked JSON; y(x, z, i): the road's top at (x, z) near lap point i;
// onRoad(x, z, margin): on a carriageway, or share(x, z): how much of the wear the ground there takes, 0..1 (in its
// place: hard ground wherever it is, Toomemägi); soil(x, z): how much is grass, gravel or dirt, worn to soil there
// rather than rubbered (Toomemägi); rubber: the road's colour where the wear is whole, tyre: where a mark is
// (both multiply it); label: the work queue's name for it; ready(x, z): the ground there is in (a stretch waits for
// its ends and middle, so it lies on the road's own heights)
// (core: how the band's darkness grows towards its middle, w to that power: higher keeps the edges lighter; blot: how unevenly the
// rubber lies on a computer, 1 in blotches, 0 all alike)
// (near, far, drop: in place of NEAR, FAR and DROP: the drag strip builds all of its line as the car comes, before a run;
// withBand false: the tyre marks only, the drag strip since 3 Dec 2026)
// (depthLift: how much higher, in metres, the band and marks are depth-tested than they lie (0.1: over a pavement's laid
// paving); a car's tyres sink into the picture by about that, so the drag strip, where cars stand on them, takes little)
// (offset: the band's and marks' polygon offset in place of -3 and -4: more wins over a laid surface they lie close to)
// (soilTint, soilW: in place of SOIL and SOIL_W, the worn soil's colour and how much of the wear it takes: the Audru
// rallycross's line lies on gravel only, src/world/prn/rxline.js)
// every line there is on this page: { lap, label, metres along to each of its points, loaded(), worn(s, d) }, for what keeps clear of where the cars go (src/world/ee/lapbits.js)
export const LINES = [];
export function createLapLine(group, { lap, url, y, onRoad, share = null, soil = null, rubber = [0.68, 0.68, 0.7], tyre = [0.62, 0.62, 0.64], core = 1.4, blot = 1, label = 'lap line', ready = null, keep = null, near = NEAR, far = FAR, drop = DROP, withBand = true, depthLift = 0.1, offset = null, soilTint = SOIL, soilW = SOIL_W }) {
  const P = lap.pts, N = P.length;
  const SS = new Float64Array(N + 1);
  for (let i = 0; i < N; i++) { const a = P[i], b = P[(i + 1) % N]; SS[i + 1] = SS[i] + Math.hypot(b[0] - a[0], b[1] - a[1]); }
  const LEN = SS[N];
  const TYRE = tyre;
  function centre(s) {
    s = ((s % LEN) + LEN) % LEN;
    let lo = 0, hi = N - 1;
    while (lo < hi) { const m = (lo + hi + 1) >> 1; if (SS[m] <= s) lo = m; else hi = m - 1; }
    const a = P[lo], b = P[(lo + 1) % N], t = (s - SS[lo]) / ((SS[lo + 1] - SS[lo]) || 1);
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, lo];
  }
  function frame(s) {
    const a = centre(s - TURN_M), b = centre(s + TURN_M), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
  }
  let data = null, band = null, asked = false;
  const stretches = [];
  for (let s = 0; s < LEN; s += STRETCH) stretches.push({ s0: s, s1: Math.min(LEN, s + STRETCH), a: centre(s), mid: centre(s + STRETCH / 2), b: centre(Math.min(LEN, s + STRETCH)), built: false, band: null, marks: null });

  function load() {
    asked = true;
    if (new URLSearchParams(location.search).get('pline') === '0') return;     // (?pline=0: the road as before, for pictures)
    fetch(url).then((r) => (r.ok ? r.json() : null)).then((j) => {
      if (!j || j.v !== 1) return;
      const raw = atob(j.band);
      band = new Uint8Array(raw.length);
      for (let k = 0; k < raw.length; k++) band[k] = raw.charCodeAt(k);
      // the marks by the stretch they start in
      j.byStretch = stretches.map(() => []);
      for (const m of j.marks) j.byStretch[Math.min(stretches.length - 1, Math.floor(SS[m[0]] / STRETCH))].push(m);
      data = j;
    }).catch(() => {});
  }

  // a road's softened edge: 1 well on it, 0 off it
  const roadShare = share || ((x, z) => (onRoad(x, z, -0.7) ? 0.4 : 0) + (onRoad(x, z, -0.35) ? 0.3 : 0) + (onRoad(x, z, 0) ? 0.3 : 0));

  // how much more worn than baked the line is drawn s metres along (data.more: [from, to, how much], eased over 25 m at both ends; Toomemägi's
  // braking zones, Martin 30 Dec 2026, tools/race/lap-line-bake.py ZONES). worn() knows nothing of it: the loose rubber stays where it lies
  const eased = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
  function moreAt(s) {
    let g = 0;
    if (data.more) for (const [a, b, k] of data.more) { const q = s < a ? s + LEN : s; if (q < b) g = Math.max(g, k * eased((q - a) / 25) * eased((b - q) / 25)); }
    return g;
  }

  function* buildBand(st) {
    const { rows, cols, os, od, e } = data;
    const r0 = Math.floor(st.s0 / os), r1 = Math.min(rows - 1, Math.ceil(st.s1 / os));
    const nr = r1 - r0 + 1;
    // (the last stretch reaches round to the first row, so the band closes over the line)
    const row = (r) => ((r % rows) + rows) % rows;
    const vid = new Int32Array((nr + 1) * cols).fill(-1);
    // (each grid point's wear as drawn, the ground's share taken: worked out once)
    const wq = new Float32Array((nr + 1) * cols).fill(-1), sq = new Float32Array((nr + 1) * cols);
    const pos = [], wa = [], sa = [], idx = [];
    let n = 0;
    // (a row's place on the lap and its way, once for all its points: they were looked up anew for each, some 25 a row)
    const at = new Float64Array((nr + 1) * 5), up = new Float32Array(nr + 1);
    for (let q = 0; q <= nr; q++) {
      const c = centre((r0 + q) * os), t = frame((r0 + q) * os), k = q * 5;
      at[k] = c[0]; at[k + 1] = c[1]; at[k + 2] = c[2]; at[k + 3] = t[0]; at[k + 4] = t[1]; up[q] = moreAt(row(r0 + q) * os);
    }
    const wOf = (q, c) => {
      const k = q * cols + c;
      if (wq[k] >= 0) return wq[k];
      const bv = band[row(r0 + q) * cols + c];
      if (bv < 4) return (wq[k] = 0);
      const v = bv / 255, b = up[q] > 0 ? 1 - Math.pow(1 - v, 1 + up[q] * eased((v - 0.3) / 0.5)) : v;     // (the line's middle, not its faint edges: else the whole road goes dark)
      const a = q * 5, d = -e + c * od, x = at[a] - at[a + 4] * d, z = at[a + 1] + at[a + 3] * d;
      const hs = roadShare(x, z), ss = soil ? soil(x, z) : 0;
      sq[k] = hs + ss > 0 ? ss / (hs + ss) : 0;
      return (wq[k] = b * Math.min(1, hs + soilW * ss));
    };
    const vert = (q, c) => {
      const k = q * cols + c;
      if (vid[k] >= 0) return vid[k];
      const a = q * 5, d = -e + c * od, x = at[a] - at[a + 4] * d, z = at[a + 1] + at[a + 3] * d;
      pos.push(x, y(x, z, at[a + 2]) + 0.025, z);
      wa.push(wq[k]); sa.push(sq[k]);
      return (vid[k] = n++);
    };
    // (a quad is drawn only where its wear shows: none where the ground there takes none, off the velodrome's track or
    // the drag strip's runway, Martin 6 Dec 2026 "a few hitches on the new skid mark baked velodrome" on his Xiaomi: every
    // quad is a see-through layer the graphics card fills, and a third of them were over the turf and past the top)
    // (and none whose darkening is under half of one of the screen's 255 steps: that is w to the power `core`, so more of a faint edge goes)
    const SHOW = Math.max(0.015, Math.pow(0.004, 1 / core));
    // (rows r0 to r1: the next stretch starts at r1, so its first row of quads is not drawn here too, twice as dark; the
    // last stretch's reach round to the first row, so the band closes over the line)
    const nq = st.s1 >= LEN ? nr : nr - 1;
    for (let q = 0; q < nq; q++) {
      for (let c = 0; c < cols - 1; c++) {
        const w0 = wOf(q, c), w1 = wOf(q, c + 1), w2 = wOf(q + 1, c), w3 = wOf(q + 1, c + 1);     // (all four: vert() reads them)
        if (w0 < SHOW && w1 < SHOW && w2 < SHOW && w3 < SHOW) continue;
        const v0 = vert(q, c), v1 = vert(q, c + 1), v2 = vert(q + 1, c), v3 = vert(q + 1, c + 1);
        idx.push(v0, v2, v1, v1, v2, v3);
      }
      if (jobs.late()) yield;
    }
    if (!idx.length) return null;
    yield;
    // (in steps: since 1 Dec 2026 the band reaches 12 m either side, a stretch can hold 10 000 quads)
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    if (jobs.late()) yield;
    geo.setAttribute('w', new THREE.Float32BufferAttribute(wa, 1));
    geo.setAttribute('s', new THREE.Float32BufferAttribute(sa, 1));
    if (jobs.late()) yield;
    geo.setIndex(idx);
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(onCard(geo), bandMaterial(rubber, core, depthLift, offset ?? -3, soilTint, blot));
    let wt = 0, wh = 0;
    for (let k = 0; k < wa.length; k++) { wt += wa[k]; if (wa[k] > wh) wh = wa[k]; }
    mesh.userData.w = [wt, wa.length, wh];       // (for info())
    mesh.renderOrder = 1.5;                // (after the road's see-through paint, order 1: rubber darkens paint too; before the kerb glow, 2)
    mesh.matrixAutoUpdate = false;
    return mesh;
  }

  function* buildMarks(st) {
    const list = data.byStretch[stretches.indexOf(st)];
    if (!list.length) return null;
    const ox = P[0][0], oz = P[0][1];
    const pos = [], uv = [], fa = [], ka = [], idx = [];
    let n = 0;
    for (const m of list) {
      const c = (m.length - 1) / 4, i = m[0];
      let along = 0;
      for (let k = 0; k < c; k++) {
        const o = 1 + k * 4, x = ox + m[o] / 100, z = oz + m[o + 1] / 100, hw = m[o + 2] / 200, a = m[o + 3] / 100;
        const pa = 1 + Math.max(0, k - 1) * 4, pb = 1 + Math.min(c - 1, k + 1) * 4;
        const dx = m[pb] - m[pa], dz = m[pb + 1] - m[pa + 1], l = Math.hypot(dx, dz) || 1;
        if (k) along += Math.hypot(m[o] - m[o - 4], m[o + 1] - m[o - 3]) / 100;
        // (on hard ground rubber; where the slide ran over grass, gravel or dirt (a cut, a verge) worn soil, lighter: Martin
        // 1 Dec 2026, the marks too go on "sidewalks, any painted other structures / parts of the tracks and small cutting areas")
        const sh = roadShare(x, z), so = soil ? soil(x, z) : 0, sf = sh + so > 0 ? so / (sh + so) : 0;
        const t = a * Math.min(1, sh + soilW * so), t0 = 1 + (TYRE[0] + (soilTint[0] - TYRE[0]) * sf - 1) * t, t1 = 1 + (TYRE[1] + (soilTint[1] - TYRE[1]) * sf - 1) * t, t2 = 1 + (TYRE[2] + (soilTint[2] - TYRE[2]) * sf - 1) * t;
        for (let sd = -1; sd < 2; sd += 2) {
          const vx = x - (dz / l) * hw * sd, vz = z + (dx / l) * hw * sd;
          pos.push(vx, y(vx, vz, i) + 0.03, vz);
          uv.push(sd < 0 ? 0 : 1, along + 3);              // (+3: no fade-in of its own, the strength does that)
          fa.push(t0, t1, t2); ka.push(2);
        }
        if (k) idx.push(n - 2, n - 1, n, n, n - 1, n + 1);
        n += 2;
        if ((k & 15) === 15 && jobs.late()) yield;
      }
      if (jobs.late()) yield;
    }
    yield;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    if (jobs.late()) yield;
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    geo.setAttribute('f', new THREE.Float32BufferAttribute(fa, 3));
    geo.setAttribute('k', new THREE.Float32BufferAttribute(ka, 1));
    geo.setIndex(idx);
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(onCard(geo), multiplySlopeMaterial(depthLift, offset ?? -4));
    mesh.renderOrder = 1.6;
    mesh.matrixAutoUpdate = false;
    return mesh;
  }

  const line = {
    // how worn the road is (0 to 1) s metres along the lap, d metres to the right of its line as driven; and whether that is known yet
    loaded: () => !!band,
    worn(s, d) {
      if (!band) return 0;
      const { rows, cols, os, od, e } = data, r = ((Math.round(s / os) % rows) + rows) % rows, c = Math.round((d + e) / od);
      return c < 0 || c >= cols ? 0 : band[r * cols + c] / 255;
    },
    // (for the tests and the pictures: show(false, true) leaves only the tyre marks in, for what is built now)
    show(band = true, marks = true) { for (const s of stretches) { if (s.band) s.band.visible = band; if (s.marks) s.marks.visible = marks; } },
    info: () => ({ loaded: !!data, runs: data?.runs || 0, built: stretches.filter((s) => s.band || s.marks).length,
      quads: stretches.reduce((t, s) => t + (s.band ? s.band.geometry.index.count / 6 : 0), 0), marks: stretches.reduce((t, s) => t + (s.marks ? s.marks.geometry.index.count / 6 : 0), 0),
      w: (() => { let t = 0, n = 0, hi = 0; for (const s of stretches) if (s.band) { const [a, b, c] = s.band.userData.w; t += a; n += b; hi = Math.max(hi, c); } return [n ? +(t / n).toFixed(3) : 0, +hi.toFixed(3)]; })() }),
    update(car) {
      if (!car) return;
      if (!asked) load();
      if (!data) return;
      for (const st of stretches) {
        const d = Math.hypot(st.mid[0] - car.x, st.mid[1] - car.z);
        if (!st.built && d < near && (!ready || (ready(...st.a) && ready(...st.mid) && ready(...st.b)))) {
          st.built = true;
          jobs.add(function* lapLine() {
            const b = withBand ? yield* buildBand(st) : null;
            yield;
            const m = yield* buildMarks(st);
            if (b) group.add(st.band = b);
            if (m) group.add(st.marks = m);
          }, label);
        }
        if ((st.band || st.marks) && d > drop && !keep?.()) {
          for (const m of [st.band, st.marks]) if (m) { group.remove(m); m.geometry.dispose(); }
          st.band = st.marks = null; st.built = false;
          continue;
        }
        const show = d < far;
        if (st.band) st.band.visible = show;
        if (st.marks) st.marks.visible = show;
      }
    },
  };
  LINES.push({ lap, label, SS, loaded: line.loaded, worn: line.worn });
  return line;
}
