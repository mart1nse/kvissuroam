// Sun rays through the woods as placed sheets of light (Martin, 16 Dec 2026, after three rounds of the fog shadows' rays
// read from the sun's shadow picture came out as soft blobs on the ground beside the car: "fog shadows, seems that no
// improvement ... think of a novel way", then of the two ways offered, rays from the shadow picture in a pass over the
// screen or rays placed as sheets: "lets start with option 2 indeed", the fog shadows' darker shade kept).
// A ray is a beam along the sun's light from a gap at a crown's edge down to the ground: a sheet that turns about the
// beam to face the camera (as the lamps' rays turn about their upright, src/world/lightrays.js), soft across, a strand
// or two in it, faded in under the crowns. Where: at the crowns' edges of trees that stand in a wood (two or more
// others within 10 m), where no other crown's middle covers the gap, picked by the tree's own place so the same trees
// carry rays each time; the nearest MAX within REACH m of the camera, gathered again in the work queue when the camera
// has gone 15 m or the sun's height changed (new beams come in where the far fade has them at none). Brightest looking
// towards the sun and in thicker haze, gone where the haze hides them, out of the way within a few metres (no sheet
// across the screen as the car drives through one). Added light that keeps the frame's alpha (the lens blur,
// `keepAlpha`). One program, one piece of quads, no picture; phones too (fewer). Not in the looks round the car that
// its paint mirrors.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { haze } from '../still.js';
import { keepAlpha } from '../fogblack.js';
import { CITY } from '../city.js';

const REACH = 130, REGATHER = 15, UP = 16;      // (UP: metres a beam in a wood may go on past the crowns, as far as other crowns stand that way)

// Places whose trees carry no ray of their own (their crowns still shade the others' beams): [x, z, radius] circles on
// the ground, by city. Martin, 19 Dec 2026, after four general fixes of the floating ray over the botanical garden's
// wall on Emajõe tänav: "it is on the hotlap path ... can we hardcode this tree to not have rays", then, of the whole
// garden left without rays: "make the selection narrower", with the tree marked on the air photo. Tartu: the trees
// inside the garden's corner at Kroonuaia (Toomemägi lap points 1020 to 1030).
const NO_RAYS = {
  tartu: [[1342, 2205, 12]],
}[CITY] || [];
const noRay = (x, z) => { for (const [cx, cz, r] of NO_RAYS) if ((x - cx) ** 2 + (z - cz) ** 2 < r * r) return true; return false; };

// A tree's beam comes in over LIFE_IN s when a gathering first has it, and one a gathering no longer has goes over
// LIFE_OUT s in a slot of its own (Martin, 17 Dec 2026, with a recording of the Toomemägi lap: "the tree shades etc and
// trees changing is failry quick and I would say a bit too sudden steps": a ray came or went in one frame as a gathering
// changed which trees carry rays). Two numbers a beam, written with the gathering; the program fades them by the clock.
const LIFE_IN = 1.2, LIFE_OUT = 1.0;
const VERT = /* glsl */ `
  attribute vec2 corner;            // across (-1..1), along the beam (0 its top, 1 the ground)
  attribute vec4 ray;               // length (m), half width (m), strength, seed
  attribute vec2 life;              // when the beam came (s, the page's clock) and when it was let go (LIFE)
  uniform float uNow;
  uniform vec3 uSunTo;              // towards the sun (the light that casts the shadows)
  uniform float uReach;
  varying vec2 vC;
  varying vec4 vR;
  varying vec3 vW;
  varying float vFade, vCl, vMi;
  varying float vFogDepth;
  void main() {
    vec3 dir = -uSunTo, top = position;
    vec3 p = top + dir * (corner.y * ray.x);
    vec3 to = cameraPosition - p;
    vec3 side = cross(dir, to);
    side = side / max(length(side), 1e-4);
    // (a touch wider towards the ground, as light through a gap spreads)
    p += side * corner.x * ray.y * (0.8 + 0.4 * corner.y);
    // (how far the camera is from the beam's line: none within a few metres, none past the reach)
    vec3 c = cameraPosition - top;
    float dAx = length(c - dir * dot(c, dir));
    // (a cloud's beam, its seed's whole part 100 and over, is far by its nature: none of the trees' reach)
    vCl = step(99.5, floor(ray.w));
    // (a medium mist patch's beam, its seed's whole part 50 to 99: its own slider)
    vMi = step(49.5, floor(ray.w)) * (1.0 - vCl);
    vFade = smoothstep(2.0, 9.0, dAx) * (vCl > 0.5 ? 1.0 : 1.0 - smoothstep(uReach * 0.35, uReach * 0.8, length(c)));
    vFade *= smoothstep(life.x, life.x + ${LIFE_IN.toFixed(2)}, uNow) * (1.0 - smoothstep(life.y, life.y + ${LIFE_OUT.toFixed(2)}, uNow));
    // (a beam faded out whole, too near the camera's line or past the reach, is put outside the picture: its four
    // corners alike, so nothing of its sheet is filled for no light)
    if (vFade <= 0.0 || ray.z <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
    vC = corner; vR = ray; vW = p;
    vec4 mv = viewMatrix * vec4(p, 1.0);
    vFogDepth = -mv.z;
    gl_Position = projectionMatrix * mv;
  }`;

const FRAG = /* glsl */ `
  uniform vec3 uSunTo;
  uniform vec3 uCol;
  uniform float uAmt, uCAmt, uMAmt;  // (the trees' rays, the clouds' beams and the medium mist's, each its own slider: srays, crays, mrays)
  uniform float fogNear, fogFar;
  varying vec2 vC;
  varying vec4 vR;
  varying vec3 vW;
  varying float vFade, vCl, vMi;
  varying float vFogDepth;
  void main() {
    float x = vC.x, y = vC.y;
    float across = (1.0 - x * x); across *= across;
    // (a strand or two inside the beam, its own for each ray)
    float seed = fract(vR.w);
    across *= 0.65 + 0.35 * sin(x * 5.0 + seed * 6.283) * sin(x * 2.3 + seed * 17.0);
    // (in over the beam's first metres: 14 where it starts up in a canopy past its crown, 4 where it starts at the crown's
    // edge, a cloud's from inside its body to just past its underside; the metres ride in the seed's whole part, a
    // cloud's over 100)
    float along = smoothstep(0.0, max(1.0, floor(vR.w) - 100.0 * vCl - 50.0 * vMi), y * vR.x) * (1.0 - smoothstep(0.9, 1.0, y));
    along *= 1.0 - 0.85 * vCl * smoothstep(0.3, 1.0, y);      // (a cloud's beam thins out towards the ground near the camera)
    // (towards the sun most, as light scattered forwards by the air)
    float mu = dot(normalize(vW - cameraPosition), uSunTo);
    float ph = 0.12 + 0.88 * pow(0.5 + 0.5 * mu, 4.0);
    // (more of it where the haze is thicker, none where the haze hides it)
    float f = smoothstep(fogNear, floor(fogFar), vFogDepth);
    float k = (0.7 + 0.3 * smoothstep(0.02, 0.3, f)) * (1.0 - (1.0 - 0.55 * vCl) * smoothstep(0.6, 0.92, f));
    float a = across * along * ph * k * vFade * vR.z * mix(mix(uAmt, uMAmt, vMi), uCAmt, vCl);
    gl_FragColor = vec4(uCol * a, 1.0);
  }`;

// scene; sunOffset: the lights' offset towards the sun (main.js; the shadows' sun); phone: fewer
export function createSunRays(scene, { sunOffset, color, phone = false, tight = false } = {}) {
  const MAX = tight ? 90 : phone ? 120 : 240;
  // (a phone's woods have no shade of the trees, so a ray stands against lit ground and wants more light to show)
  const GAIN = phone ? 2.2 : 1;
  // (the clouds' beams in the first CM slots, the medium mist's in the MM after them, the trees' after those: see
  // cloudBeams and mistBeams)
  const CM = phone ? 10 : 24, MM = phone ? 6 : 12, HEAD = CM + MM, ALL = MAX + HEAD;
  const corner = new Float32Array(ALL * 8), idx = new Uint16Array(ALL * 6);
  for (let i = 0; i < ALL; i++) {
    corner.set([-1, 0, 1, 0, 1, 1, -1, 1], i * 8);
    idx.set([0, 1, 2, 0, 2, 3].map((v) => v + i * 4), i * 6);
  }
  const pos = new Float32Array(ALL * 12), ray = new Float32Array(ALL * 16), life = new Float32Array(ALL * 8);
  for (let i = 0; i < ALL * 4; i++) { life[i * 2] = -1e6; life[i * 2 + 1] = 1e9; }
  const g = new THREE.BufferGeometry();
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  const P = new THREE.BufferAttribute(pos, 3), R = new THREE.BufferAttribute(ray, 4);
  g.setAttribute('position', P);
  g.setAttribute('corner', new THREE.BufferAttribute(corner, 2));
  g.setAttribute('ray', R);
  const L = new THREE.BufferAttribute(life, 2);
  g.setAttribute('life', L);
  // (one beam of no strength to begin with, so the program is made with the rest at the start, not at a first drawing)
  for (let v = 0; v < 4; v++) ray.set([10, 1, 0, 4], v * 4);
  g.setDrawRange(0, 6);
  const U = {
    uSunTo: { value: new THREE.Vector3(0, 1, 0) },
    uCol: { value: new THREE.Color(0.55, 0.45, 0.32) },
    uAmt: { value: phone ? 2.2 : 1 },
    uCAmt: { value: phone ? 2.2 : 1 },
    uMAmt: { value: phone ? 2.2 : 1 },
    uReach: { value: REACH },
    uNow: { value: 0 },
  };
  const mat = keepAlpha(new THREE.ShaderMaterial({
    uniforms: THREE.UniformsUtils.merge([THREE.UniformsLib.fog, U]),
    vertexShader: VERT, fragmentShader: FRAG,
    fog: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  }));
  // (merge copied the values: the material's own are the ones to set)
  const u = mat.uniforms;
  const mesh = new THREE.Mesh(g, mat);
  mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; mesh.renderOrder = 3; mesh.name = 'sun rays';
  haze.inAside(mesh, false);
  scene.add(mesh);

  const clock = () => performance.now() / 1000;
  // (the beams of the last gathering by their place: when each came, and the eight numbers it was written with)
  let shownBeams = new Map();
  let at = null, elev = -1, busy = false, amount = 1, cAmount = 1, mAmount = 1, reachTo = REACH, treeN = 1, cloudN = 0, whole = false;
  // What a gathering found is kept by the 15 m cell of the map it was gathered for (the beams' places and looks,
  // 7 figures a beam), so a lap driven again shows the same beams and queues no work (the perf check's hotlaps: 70
  // gatherings on Rapla's second lap, 399 on Pirita-Kose's once Tallinn had the look for everyone). A cell whose trees
  // came or went since is gathered again; a new sun height forgets them all. The oldest go past CELLS: enough for the
  // Pirita-Kose lap's cells (about 4.5 MB on a computer, 2.3 on a phone, 1.7 on a tight one, all of it full).
  const CELLS = 400, kept = new Map();
  let keptElev = -1, treeCount = 0;
  const countTree = () => { treeCount++; };
  const cellOf = (v) => (Math.floor(v / REGATHER) + 0.5) * REGATHER;
  const sunTo = new THREE.Vector3();
  const smoothstep01 = (v) => { const t = Math.min(1, Math.max(0, v)); return t * t * (3 - 2 * t); };
  // (where a line from p along d leaves a crown, an upright ellipsoid round c: 0 if it is not inside or never was)
  const crownExit = (px, py, pz, dx, dy, dz, cx, cy, cz, rh, rv) => {
    const ox = (px - cx) / rh, oy = (py - cy) / rv, oz = (pz - cz) / rh, ex = dx / rh, ey = dy / rv, ez = dz / rh;
    const A = ex * ex + ey * ey + ez * ez, B = 2 * (ox * ex + oy * ey + oz * ez), C = ox * ox + oy * oy + oz * oz - 1;
    const D = B * B - 4 * A * C;
    if (D <= 0) return 0;
    return Math.max(0, (-B + Math.sqrt(D)) / (2 * A));
  };
  const hash = (x, z, k) => { const s = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return s - Math.floor(s); };

  // (a tree's record has its crown's WIDTH, the scale of a model about 1.1 to 1.8 of it wide tip to tip: its leafy body's
  // radius is some 0.6 of the width. Taken as the radius until 18 Dec 2026, every crown was half as wide again as
  // drawn, so a gap "at the crown's edge" stood up to two crown radii out in the open air: Martin's ray on Emajõe
  // tänav "from thin air", a garden tree's beam over the street)
  const CROWN_R = 0.6;
  // The trees round a gathering's middle, by cells of 8 m that lie one after another in plain lists of numbers, so a look
  // round a point goes along three short stretches of them. (Until 23 Dec 2026 they stood in a Map of small lists, and every
  // tree within the reach was worked through though only the nearest MAX beams are kept: on an old computer a gathering
  // every 15 m was the page's heaviest work round Ahvenisto's woods, a fifth of all its busy time. The openings between the
  // crowns are looked at the nearest first now and the look stops at MAX: the same beams)
  const CW = 2 * Math.ceil((REACH + 12) / 8) + 3;       // cells a side
  const T = { n: 0, c0: 0, r0: 0, x: null, y: null, z: null, h: null, r: null, from: new Int32Array(CW * CW + 1) };
  let found = [];
  const findTree = (s, i) => { const o = i * 6, r = s.trees; found.push(r[o], r[o + 1], r[o + 2], r[o + 3], Math.max(1.2, r[o + 4] * CROWN_R)); };
  function sortTrees(cx, cz) {
    const n = found.length / 5, c0 = Math.floor(cx / 8) - ((CW - 1) >> 1), r0 = Math.floor(cz / 8) - ((CW - 1) >> 1), from = T.from, cellIn = new Int32Array(n);
    if (!T.x || T.x.length < n) for (const k of ['x', 'y', 'z', 'h', 'r']) T[k] = new Float64Array(n + 500);
    T.n = n; T.c0 = c0; T.r0 = r0;
    from.fill(0);
    for (let i = 0; i < n; i++) from[(cellIn[i] = (Math.floor(found[i * 5 + 2] / 8) - r0) * CW + Math.floor(found[i * 5] / 8) - c0) + 1]++;
    for (let c = 1; c < from.length; c++) from[c] += from[c - 1];
    const to = from.slice();
    for (let i = 0, o = 0; i < n; i++, o += 5) {
      const q = to[cellIn[i]]++;
      T.x[q] = found[o]; T.y[q] = found[o + 1]; T.z[q] = found[o + 2]; T.h[q] = found[o + 3]; T.r[q] = found[o + 4];
    }
    found = [];
  }
  // (the stretch of trees in row rr of the cells, k cells to each side of column c: its first and its end in CUT)
  const CUT = new Int32Array(2);
  const cut = (c, rr, k) => {
    const r = rr - T.r0, a = Math.max(0, c - T.c0 - k), b = Math.min(CW - 1, c - T.c0 + k);
    if (r < 0 || r >= CW || a > b) { CUT[0] = CUT[1] = 0; return; }
    CUT[0] = T.from[r * CW + a]; CUT[1] = T.from[r * CW + b + 1];
  };
  // (trees within 12 m of a tree)
  function woodN(x, z, self) {
    const c0 = Math.floor(x / 8), r0 = Math.floor(z / 8), X = T.x, Z = T.z;
    let n = 0;
    for (let rr = r0 - 2; rr <= r0 + 2; rr++) {
      cut(c0, rr, 2);
      for (let j = CUT[0], e = CUT[1]; j < e; j++) if (j !== self && (X[j] - x) * (X[j] - x) + (Z[j] - z) * (Z[j] - z) < 144) n++;
    }
    return n;
  }
  // (some tree's crown at a point: `low` the share of its height its crown starts at, `up` how much over its top counts)
  function crownAt(px, py, pz, low, up, self) {
    const c0 = Math.floor(px / 8), r0 = Math.floor(pz / 8), X = T.x, Y = T.y, Z = T.z, H = T.h, R = T.r;
    for (let rr = r0 - 1; rr <= r0 + 1; rr++) {
      cut(c0, rr, 1);
      for (let j = CUT[0], e = CUT[1]; j < e; j++) {
        const dx = X[j] - px, dz = Z[j] - pz;
        if (dx * dx + dz * dz < R[j] * R[j] && j !== self && py <= Y[j] + H[j] + up && py >= Y[j] + H[j] * low) return true;
      }
    }
    return false;
  }
  // (how far up towards the sun from the gap the way still runs through another tree's crown, 0 if it does not; only
  // as far as it runs through crowns with no more than one 2 m step of air between them: Martin, 18 Dec 2026, on
  // Emajõe tänav, a ray "from thin air" over a row of trees, "it appears to be a tree shadow". A beam went up to the
  // last crown found within 26 m along the sun's way, across the open air between, which stood in the sky as a column)
  function canopyUp(x, y, z, ux, uy, uz, self) {
    let last = 0;
    for (let t = 2; t <= UP * 1.6 && t - last <= 4; t += 2) if (crownAt(x + ux * t, y + uy * t, z + uz * t, 0.35, 1, self)) last = t;
    return last ? Math.min(UP * 1.6, last + 2) : 0;
  }
  // (how far down along the light from a beam's top it still runs over the wood: a tree's stem within its crown's
  // radius and 2 m, with no more than one 2 m step of open ground between. Martin, 18 Dec 2026, the third look at the
  // ray on Emajõe tänav, with SUN RAYS on and off: a garden tree's beam went on 30 m over the wall and the street
  // towards the camera, lit air with nothing shaded beside it, and stood against the sky at the street's end)
  // And only where some crown round that step reaches up to the beam's height there (the same day, the fourth look,
  // the low sun behind the trees on the wall: "tree shadows still there in the air": a tall tree's beam ran on over
  // lower crowns and stood against the sky over them, lit air with no shade either side of it)
  // And only where, seen from the camera, crowns stand behind it (the same look: a beam in a wood of tall thin trees
  // crossed the view with the open sky behind it, a bar of light in the air): from the step on along the camera's line
  // of sight, 3 to 27 m past it, some crown in that line's way, or the line at the horizon or under it (far woods,
  // the ground). The camera as it was at the gathering, its eye 1.6 m over the ground.
  function backed(px, py, pz, cx, cz, eye) {
    const hx = px - cx, hz = pz - cz, d = Math.hypot(hx, hz);
    if (d < 3) return true;
    const ux = hx / d, uz = hz / d, up = (py - eye) / d;
    if (up < 0.05) return true;
    for (let h = 3; h <= 27; h += 3) if (crownAt(px + ux * h, py + up * h, pz + uz * h, 0.3, 0, -1)) return true;
    return false;
  }
  function wooded(px, py, pz) {
    const c0 = Math.floor(px / 8), r0 = Math.floor(pz / 8), X = T.x, Y = T.y, Z = T.z, H = T.h, R = T.r;
    for (let rr = r0 - 1; rr <= r0 + 1; rr++) {
      cut(c0, rr, 1);
      for (let j = CUT[0], e = CUT[1]; j < e; j++) {
        const dx = X[j] - px, dz = Z[j] - pz, w = R[j] + 2;
        if (dx * dx + dz * dz < w * w && Y[j] + H[j] >= py) return true;
      }
    }
    return false;
  }
  function overWood(x, y, z, dx, dy, dz, full, cx, cz, eye) {
    let last = 0;
    for (let t = 2; t < full && t - last <= 4; t += 2) {
      const px = x + dx * t, py = y + dy * t - 1, pz = z + dz * t;
      if (wooded(px, py, pz) && backed(px, py + 1, pz, cx, cz, eye)) last = t;
    }
    return last;
  }
  // the openings by the crowns within the reach, three tries a tree: [a place in the order of distance, ...]
  function openings(cx, cz) {
    const at = [], X = T.x, Z = T.z, H = T.h, R = T.r;
    for (let i = 0; i < T.n; i++) {
      if (H[i] < 7 || (NO_RAYS.length && noRay(X[i], Z[i]))) continue;
      for (let e = 0; e < 3; e++) {
        const h0 = e * 10;
        if (hash(X[i], Z[i], 1 + h0) > 0.7) continue;
        const a = hash(X[i], Z[i], 2 + h0) * 6.2832, d = R[i] * (0.8 + 0.5 * hash(X[i], Z[i], 3 + h0));
        const gx = X[i] + Math.cos(a) * d - cx, gz = Z[i] + Math.sin(a) * d - cz, dc = gx * gx + gz * gz;
        if (dc <= REACH * REACH) at.push(Math.floor(dc * 1048576) * 65536 + i * 3 + e);
      }
    }
    return Float64Array.from(at).sort();
  }
  // one opening's beam into c8 at place n: true if there is one
  function beam(i, e, cx, cz, sx, sy, sz, eye, c8, n) {
    const X = T.x, Z = T.z, R = T.r, h0 = e * 10, x = X[i], z = Z[i], y = T.y[i], h = T.h[i];
    const a = hash(x, z, 2 + h0) * 6.2832, d = R[i] * (0.8 + 0.5 * hash(x, z, 3 + h0));
    const gx = x + Math.cos(a) * d, gz = z + Math.sin(a) * d, c0 = Math.floor(gx / 8), r0 = Math.floor(gz / 8);
    let near = 0;
    for (let rr = r0 - 1; rr <= r0 + 1; rr++) {
      cut(c0, rr, 1);
      for (let j = CUT[0], q = CUT[1]; j < q; j++) {
        if (j === i) continue;
        const dd = (X[j] - gx) * (X[j] - gx) + (Z[j] - gz) * (Z[j] - gz);
        if (dd < R[j] * R[j] * 0.25) return false;                  // (under a crown)
        if (dd < 100) near++;
      }
    }
    if (near < 2) return false;
    // (Martin, 16 Dec 2026, of a ray drawn from over its tree down across the tree's face and of rays standing in the
    // open air beside a row of trees: "let the ray start from the left edge of the tree", "perhaps remove the upper
    // ray", "if there are lone trees then tone the effect down a bit ... if there are more trees, then it looks nice")
    // How thick the wood is round the tree: a row's or a lone tree's ray a third, a wood's whole.
    const dense = 0.3 + 0.7 * smoothstep01((woodN(x, z, i) - 2) / 5);
    const gy = y + h * (0.55 + 0.3 * hash(x, z, 4 + h0)) + 1.5;
    // The light is seen only where shade lies on both sides of it: past the crowns towards the sun only where another
    // crown stands that way along the beam in a wood, and else from where it leaves its own crown on the side away
    // from the sun (the crown taken as a body round the upper two thirds of the tree).
    const up = dense > 0.8 ? canopyUp(gx, gy, gz, sx, sy, sz, i) : 0;
    let x0, y0, z0, fadeM;
    if (up > 0) {
      x0 = gx + sx * up; y0 = gy + sy * up; z0 = gz + sz * up; fadeM = 14;
    } else {
      const t = crownExit(gx, gy, gz, -sx, -sy, -sz, x, y + h * 0.67, z, R[i], h * 0.33);
      x0 = gx - sx * t; y0 = gy - sy * t; z0 = gz - sz * t; fadeM = 4;
      if (y0 < y + 3) return false;
    }
    // (and only as far as it runs over the wood, the end coming in over its last tenth)
    const full = (y0 - y) / Math.max(0.15, sy) + 1, len = Math.min(full, overWood(x0, y0, z0, -sx, -sy, -sz, full, cx, cz, eye) + 4);
    if (len < 8) return false;
    const o = n * 8;
    c8[o] = (gx - cx) * (gx - cx) + (gz - cz) * (gz - cz); c8[o + 1] = x0; c8[o + 2] = y0; c8[o + 3] = z0; c8[o + 4] = len;
    c8[o + 5] = 0.7 + 1.5 * hash(x, z, 5 + h0); c8[o + 6] = (0.55 + 0.45 * hash(x, z, 6 + h0)) * dense; c8[o + 7] = fadeM + Math.min(0.999, hash(x, z, 7 + h0));
    return true;
  }
  function* gather(world, cx, cz, sx, sy, sz, cellKey) {
    found = [];
    world.treesNear(cx, cz, REACH + 12, findTree);
    yield;
    sortTrees(cx, cz);
    const eye = (world.heightAt?.(cx, cz) ?? 0) + 1.6, at = openings(cx, cz), all = new Float32Array(MAX * 8);
    yield;
    let n = 0;
    for (let k = 0; k < at.length && n < MAX; k++) {
      const q = at[k] % 65536;
      if (beam((q / 3) | 0, q % 3, cx, cz, sx, sy, sz, eye, all, n)) n++;
      if ((k & 15) === 15 && jobs.late()) yield;
    }
    const c8 = all.slice(0, n * 8);
    present(c8, n);
    // (the fade's far end at the farthest beam kept: a dense wood fills the beams nearer than the reach)
    reachTo = n === MAX ? Math.sqrt(c8[(n - 1) * 8]) : REACH;
    keep(cellKey, cx, cz, c8, n, T.n, sy);
    busy = false;
  }

  // A set of beams put in the piece (c: eight numbers a beam, nearest first), as a gathering or a kept cell has it: a
  // beam already shown keeps when it came, a new one fades in, and those of the set before that are not in this one
  // fade out in the slots left (17 Dec 2026, Martin: "rays and clouds have gaps": a kept cell's beams were put back
  // without their fade's times, into slots whose times said a beam gone long ago)
  function present(c, n) {
    const now = clock(), next = new Map();
    const put = (b, cc, o, born, gone) => {
      for (let v = 0; v < 4; v++) {
        const s0 = (HEAD + b) * 4 + v;
        pos[s0 * 3] = cc[o + 1]; pos[s0 * 3 + 1] = cc[o + 2]; pos[s0 * 3 + 2] = cc[o + 3];
        ray[s0 * 4] = cc[o + 4]; ray[s0 * 4 + 1] = cc[o + 5]; ray[s0 * 4 + 2] = cc[o + 6]; ray[s0 * 4 + 3] = cc[o + 7];
        life[s0 * 2] = born; life[s0 * 2 + 1] = gone;
      }
    };
    for (let b = 0; b < n; b++) {
      const o = b * 8, key = Math.round(c[o + 1] * 4) + ',' + Math.round(c[o + 3] * 4);
      const was = shownBeams.get(key), born = was && !(was.gone < 1e9) ? was.born : now;
      next.set(key, { born, gone: 1e9, c: c.slice(o, o + 8) });
      put(b, c, o, born, 1e9);
    }
    // (those no longer in the set go on in the slots left, fading out; those already gone are dropped)
    let m = n;
    for (const [key, w] of shownBeams) {
      if (m >= MAX) break;
      if (next.has(key) || w.gone + LIFE_OUT < now) continue;
      const gone = w.gone < 1e9 ? w.gone : now;
      next.set(key, { born: w.born, gone, c: w.c });
      put(m++, w.c, 0, w.born, gone);
    }
    shownBeams = next;
    // (all of it sent: and the clouds' part, put this frame, keeps it so; see `whole`)
    P.clearUpdateRanges(); R.clearUpdateRanges(); L.clearUpdateRanges();
    P.needsUpdate = true; R.needsUpdate = true; L.needsUpdate = true; whole = true;
    treeN = Math.max(1, m);
    g.setDrawRange(0, (HEAD + treeN) * 6);
  }

  // (a gathering's set kept for its cell)
  function keep(cellKey, cx, cz, c8, n, trees, sy) {
    if (Math.abs(sy - keptElev) > 1e-3) { kept.clear(); keptElev = sy; }
    kept.delete(cellKey);
    kept.set(cellKey, { x: cx, z: cz, n, trees, reachTo, c8 });
    if (kept.size > CELLS) kept.delete(kept.keys().next().value);
  }

  // (a kept cell's beams put back into the piece: false if its trees are not those it was gathered with)
  function showKept(world, cellKey, e) {
    treeCount = 0;
    world.treesNear(e.x, e.z, REACH + 12, countTree);
    if (treeCount !== e.trees) { kept.delete(cellKey); return false; }
    present(e.c8, e.n);
    reachTo = e.reachTo;
    kept.delete(cellKey); kept.set(cellKey, e);
    return true;
  }

  // a new set of beams for a camera at (x, z): a kept cell's whose middle is within 12 m (the nearest), else
  // gathered in the work queue for the camera's own cell
  function regather(world, x, z) {
    if (Math.abs(sunTo.y - keptElev) > 1e-3) { kept.clear(); keptElev = sunTo.y; }
    elev = sunTo.y;
    const c0 = Math.floor(x / REGATHER), r0 = Math.floor(z / REGATHER);
    let best = null, bestKey = 0, bestD = 144;
    for (let c = c0 - 1; c <= c0 + 1; c++) for (let r = r0 - 1; r <= r0 + 1; r++) {
      const k = c * 100003 + r, e = kept.get(k);
      if (!e) continue;
      const d = (e.x - x) ** 2 + (e.z - z) ** 2;
      if (d < bestD) { best = e; bestKey = k; bestD = d; }
    }
    if (best && showKept(world, bestKey, best)) { at = { x: best.x, z: best.z }; return; }
    const cx = cellOf(x), cz = cellOf(z), key = c0 * 100003 + r0;
    busy = true; at = { x: cx, z: cz };
    const sx = sunTo.x, sy = sunTo.y, sz = sunTo.z;
    jobs.add(function* () { yield* gather(world, cx, cz, sx, sy, sz, key); }, 'sun rays');
  }

  // Beams under the low clouds (Martin, 17 Dec 2026, a Rapla still with the sun behind clouds: "i think there is
  // opportunity for the sun rays to work on clouds in the same way as it works on trees? ... clouds in the way the sun
  // comes, but no rays"): the light through the gaps between clouds, as beams from a cloud's underside down
  // along the light to the ground (three across each, narrow), the same sheet and program as the trees' and in the same piece (slots of
  // their own before theirs). Only the clouds whose way from the camera lies nearest the sun's, so seen towards the sun they fan out from
  // it as a sky's rays do; strongest where the cloud is thickest. A cloud drifts, so its beams are put again each frame
  // (CM beams, 1 KB, only that part sent). sc: the sky clouds (src/world/skyclouds.js) as they were placed this frame.
  // Each cloud's beams ease in over some 2 s and out over 1.5 (Martin, the same evening, with a recording: "currently
  // they pop up very fast ... a small effect when they fade in and also fade from the cloud towards the surface"): a
  // cloud wanted (among the K nearest the sun's way) climbs its own `glow`, one no longer wanted sinks it, and a beam is
  // as strong as its glow and reaches from the cloud a quarter of its way down and on to the ground as it grows.
  // No flicker (Martin, the same evening, with a recording: "there is some flicker every now and then"): the clouds' beams
  // are in slots of their own before the trees' (a new gathering of the trees moved them, and for a frame they could be
  // drawn from what stood there before), a gathering's whole upload is not cut down to the clouds' part, and a cloud's
  // beams never stop at once: a cloud whose beams are coming or going keeps its place until its glow is gone, a new one
  // comes in only while there is room for all of them, and one still near the top of the list stays wanted.
  // Fewer beams under a lone cloud (Martin, the same evening: "if i see some more lonesome cloud, which does not have
  // anything in the background, the rays start from the cloud down ... as there is no ray upwards to the sun, then it is a
  // bit artificial ... perhaps the clouds which are more lonely or ... that you can see the above side of, reduce it
  // there"): how much cloud stands round it and behind it as the camera sees it (`backOf`), and a cloud seen from above
  // (the camera over its middle) gives less again.
  const KD = Math.floor(CM / 3), K = Math.max(2, KD - 2);
  const pick = new Float32Array(KD), pickI = new Int32Array(KD);
  let behind = null, turn = 0, glow = null, score = null, want = null, held = null, lone = null, tBeam = 0;
  const ease = (v) => v * v * (3 - 2 * v);
  // (cloud cover round the shown cloud i and behind it, seen from c: the others' strength where they overlap it on the
  // screen, more for a nearer middle; 0 alone in open sky, 1 and more in a bank)
  function backOf(inst, shape, shown, i, c) {
    const o = i * 4, dx = inst[o] - c.x, dy = inst[o + 1] - c.y, dz = inst[o + 2] - c.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
    const ux = dx / d, uy = dy / d, uz = dz / d, ri = (shape[o] * 0.5) / d;
    let back = 0;
    for (let j = 0; j < shown; j++) {
      if (j === i) continue;
      const q = j * 4, ex = inst[q] - c.x, ey = inst[q + 1] - c.y, ez = inst[q + 2] - c.z, dj = Math.sqrt(ex * ex + ey * ey + ez * ez) || 1;
      if (dj < d * 0.8) continue;      // (one well before it is no background)
      const cs = (ux * ex + uy * ey + uz * ez) / dj, rad = (ri + (shape[q] * 0.5) / dj) * 1.4, s2 = 2 * (1 - cs);
      if (s2 >= rad * rad) continue;
      back += Math.min(1, inst[q + 3]) * (1 - Math.sqrt(s2) / rad);
    }
    return back;
  }
  function cloudBeams(sc, camera, mm) {
    let m = 0;
    const now = performance.now(), dt = tBeam ? Math.min(0.1, Math.max(0, (now - tBeam) / 1000)) : 0;
    tBeam = now;
    if (sc && !glow) { const N = sc.count; glow = new Float32Array(N); score = new Float32Array(N); want = new Uint8Array(N); held = new Uint8Array(N); lone = new Float32Array(N); behind = new Float32Array(N).fill(-1); }
    turn++;
    if (mesh.visible && sc && sc.mesh.visible) {
      const inst = sc.inst, shape = sc.shape, ids = sc.ids, c = camera.position, sx = sunTo.x, sy = sunTo.y, sz = sunTo.z, gy = sc.ground;
      const sinE = Math.max(0.15, sy), shown = sc.shown, far = sc.far || 600;
      // (the K clouds nearest the sun's way, by how much they would show: a small sorted list, no array made)
      let k = 0;
      score.fill(0);
      for (let i = 0; i < shown; i++) {
        const o = i * 4, dx = inst[o] - c.x, dy = inst[o + 1] - c.y, dz = inst[o + 2] - c.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
        const mu = (dx * sx + dy * sy + dz * sz) / d;
        if (mu < 0.55) continue;
        const id = ids[i], H = shape[o + 1];
        // (alone in the sky a third, in a bank whole; seen from over its middle a fifth)
        // (each cloud set against all the others: a quarter of them a frame, in turn)
        if (behind[id] < 0 || ((turn + id) & 3) === 0) behind[id] = backOf(inst, shape, shown, i, c);
        const ln = 0.3 + 0.7 * smoothstep01((behind[id] - 0.1) / 0.6);
        const above = smoothstep01((c.y - inst[o + 1] + H * 0.2) / (H * 0.7));
        // (none from a cloud the camera cannot see: Martin, 18 Dec 2026, on Emajõe tänav, "One ray coming from thin air".
        // A cloud low over the horizon stands behind the houses and trees at a street's end, or in the haze, which paints
        // it pale into the bright sky by the sun, while its beam comes towards the camera and down in front of all of it.
        // So a cloud's underside must stand some 3 to 8 degrees over the camera's level, and one deep in the haze gives less)
        const hz = Math.hypot(dx, dz) || 1, rise = (inst[o + 1] - H * 0.2 - c.y) / hz;
        const seen = smoothstep01((rise - 0.05) / 0.09) * (1 - 0.7 * smoothstep01((d / far - 0.6) / 0.5));
        lone[id] = ln * (1 - 0.8 * above) * seen;
        const sc0 = mu * Math.min(1, inst[o + 3]) * lone[id];
        score[id] = sc0;
        if (sc0 <= 0.02) continue;
        let j = Math.min(k, K - 1);
        if (k >= K && sc0 <= pick[j]) continue;
        while (j > 0 && pick[j - 1] < sc0) { pick[j] = pick[j - 1]; pickI[j] = pickI[j - 1]; j--; }
        pick[j] = sc0; pickI[j] = id;
        if (k < K) k++;
      }
      // (who is wanted: those wanted before while still near the top, then new ones best first while there is room)
      const cut = k >= K ? pick[K - 1] * 0.7 : 0.02;
      let active = 0;
      for (let id = 0; id < glow.length; id++) {
        want[id] = held[id] && score[id] > 0.02 && score[id] >= cut ? 1 : 0;
        if (glow[id] > 0 || want[id]) active++;
      }
      for (let b = 0; b < k; b++) {
        const id = pickI[b];
        if (want[id]) continue;
        if (glow[id] > 0 || active < KD) { if (glow[id] <= 0) active++; want[id] = 1; }
      }
      // (every cloud's glow towards its aim; one not shown this frame sinks too)
      for (let id = 0; id < glow.length; id++) { glow[id] = want[id] ? Math.min(1, glow[id] + dt / 2) : Math.max(0, glow[id] - dt / 1.5); held[id] = want[id]; }
      // (the clouds with any glow get the beams: never more than KD of them, see above)
      for (let i = 0; i < shown && m < CM; i++) {
        const id = ids[i], gl0 = glow[id];
        if (gl0 <= 0) continue;
        const o = i * 4, W = shape[o], H = shape[o + 1], seed = shape[o + 2], gl = ease(gl0);
        // (across the cloud as the camera sees it: its flanks and middle, where the light comes past it)
        const dx = inst[o] - c.x, dz = inst[o + 2] - c.z, l = Math.hypot(dx, dz) || 1, rx = -dz / l, rz = dx / l;
        const strength = 0.5 * Math.min(1, inst[o + 3]) * Math.max(score[id], 0.55 * lone[id]) * gl;      // (lone carries `seen`: an unseen cloud's beams go out with its glow)
        for (let e = 0; e < 3 && m < CM; e++) {
          const side = (e - 1) * W * (0.1 + 0.07 * ((seed * (7 + e * 5)) % 1)) + W * 0.05 * (((seed * 31) % 1) - 0.5);
          // (out of the cloud's own underside, no gap of sky between them: Martin, 17 Dec 2026, "there is the cloud, then a
          // gap and then the ray ... in wide open places seen best". A beam began a quarter of the cloud's height under its
          // middle, which is under the sheet's drawn body (a heap's underside is a fifth of its height down at the middle and
          // rises to the middle's height a third of its width out), and came in over 20 to 60 m more. Now it starts inside
          // the body where it stands across the cloud and comes in by the underside, a little past it)
          const u = side / W, bot = Math.sqrt(Math.max(0, 0.36 - 4 * u * u)) / 2.9 * H;
          const x = inst[o] + rx * side, y = inst[o + 1] - bot * 0.3, z = inst[o + 2] + rz * side;
          const fadeM = Math.max(2, Math.min(40, (bot * 0.85) / sinE));
          const full = Math.min(420, Math.max(20, ((Number.isFinite(gy) ? y - gy : H)) / sinE)), len = full * (0.25 + 0.75 * gl);
          const v0 = m * 4;
          for (let v = 0; v < 4; v++) {
            const p = (v0 + v) * 3, r = (v0 + v) * 4;
            pos[p] = x; pos[p + 1] = y; pos[p + 2] = z;
            ray[r] = len; ray[r + 1] = Math.min(8, Math.max(2.5, W * 0.035)); ray[r + 2] = strength; ray[r + 3] = 100 + Math.round(fadeM) + ((seed * 13 + e * 0.37) % 1) * 0.999;
          }
          m++;
        }
      }
    } else if (glow) { glow.fill(0); held.fill(0); }
    const mm0 = mistN, mn = mistBeams(mm, camera, dt);
    if (m || cloudN || mn || mm0) {
      // (beams no longer wanted keep strength 0: the program puts them off screen)
      for (let b = m; b < cloudN; b++) for (let v = 0; v < 4; v++) ray[(b * 4 + v) * 4 + 2] = 0;
      for (let b = CM + mn; b < CM + mm0; b++) for (let v = 0; v < 4; v++) ray[(b * 4 + v) * 4 + 2] = 0;
      // (only the clouds' and the mist's part, unless a gathering sent all this frame: then all of it, as it asked)
      const n = mn || mm0 ? CM + Math.max(mn, mm0) : Math.max(m, cloudN);
      if (!whole) { P.clearUpdateRanges(); R.clearUpdateRanges(); P.addUpdateRange(0, n * 12); R.addUpdateRange(0, n * 16); }
      P.needsUpdate = true; R.needsUpdate = true;
      cloudN = m; mistN = mn;
      g.setDrawRange(0, (HEAD + treeN) * 6);
    }
    whole = false;
  }

  // Beams under the medium mist (Martin, 18 Dec 2026: "is it possible if cheap to add sun rays also to medium mist?
  // optimized fro such medium mist settings as in pic": MEDIUM MIST 0.2, FLOOR 20, HEIGHT MIX 1.2, SIZE 3, patches of
  // some 12 to 28 m floating 4 to 45 m up round the camera): as the clouds' beams, two from the underside of each of the
  // patches whose way from the camera lies nearest the sun's, down along the light to the ground, each patch's easing in
  // over 1.5 s and out over 1. Trees' near fade, their own slider (MIST SUN RAYS, mrays), put again each frame as the
  // patches drift: MM beams, a few hundred bytes. mm: the medium mist (src/world/groundmist.js) as placed this frame.
  let mGlow = null, mistN = 0;
  const mPick = new Int32Array(Math.max(1, MM >> 1)), mScore = new Float32Array(Math.max(1, MM >> 1));
  function mistBeams(mm, camera, dt) {
    if (!mm || !mm.mesh.visible || !mesh.visible || mAmount <= 0 || mm.lift < 3) { if (mGlow) mGlow.fill(0); return 0; }
    const inst = mm.inst, shape = mm.shape, low = mm.low, n = mm.count, c = camera.position;
    if (!mGlow || mGlow.length < inst.length / 4) mGlow = new Float32Array(inst.length / 4);
    const sx = sunTo.x, sy = sunTo.y, sz = sunTo.z, sinE = Math.max(0.15, sy), KM = mPick.length;
    // (the KM patches nearest the sun's way that show, by how much: a small sorted list)
    let k = 0;
    for (let i = 0; i < n; i++) {
      const o = i * 4, a = inst[o + 3];
      if (a <= 0.05) continue;
      const H = shape[o + 1], dx = inst[o] - c.x, dy = inst[o + 1] + H * 0.4 - c.y, dz = inst[o + 2] - c.z;
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1, mu = (dx * sx + dy * sy + dz * sz) / d;
      // (over the camera only: a patch at its level or under it has its beam below the eye, on the ground before it)
      if (mu < 0.6 || inst[o + 1] - low[i] < 3 || dy < 2) continue;
      const s0 = (mu - 0.6) * a;
      let j = Math.min(k, KM - 1);
      if (k >= KM && s0 <= mScore[j]) continue;
      while (j > 0 && mScore[j - 1] < s0) { mScore[j] = mScore[j - 1]; mPick[j] = mPick[j - 1]; j--; }
      mScore[j] = s0; mPick[j] = i;
      if (k < KM) k++;
    }
    // (each patch's glow towards its aim: in over 1.5 s, out over 1)
    for (let i = 0; i < n; i++) {
      let w = false;
      for (let b = 0; b < k; b++) if (mPick[b] === i) { w = true; break; }
      mGlow[i] = w ? Math.min(1, mGlow[i] + dt / 1.5) : Math.max(0, mGlow[i] - dt);
    }
    let m = 0;
    for (let i = 0; i < n && m < MM; i++) {
      const gl0 = mGlow[i], o = i * 4;
      if (gl0 <= 0 || inst[o + 3] <= 0.01) continue;
      const W = shape[o], H = shape[o + 1], seed = shape[o + 2], gl = ease(gl0);
      const dx = inst[o] - c.x, dz = inst[o + 2] - c.z, l = Math.hypot(dx, dz) || 1, rx = -dz / l, rz = dx / l;
      // (out of the patch's thick lower part, a third of its height up, coming in by its underside)
      const y = inst[o + 1] + H * 0.3, fadeM = Math.max(2, Math.min(12, (H * 0.3) / sinE));
      const len = ((y - low[i]) / sinE) * (0.3 + 0.7 * gl), strength = 0.3 * Math.min(1, mm.amount * 2.5) * Math.min(1, inst[o + 3] * 1.5) * gl;      // (never brighter than its patch shows: a faint mist's beam stood in the air under a sheet hardly seen, 18 Dec)
      for (let e = 0; e < 2 && m < MM; e++) {
        const side = (e - 0.5) * W * (0.3 + 0.15 * ((seed * (7 + e * 5)) % 1));
        const v0 = (CM + m) * 4;
        for (let v = 0; v < 4; v++) {
          const p = (v0 + v) * 3, r = (v0 + v) * 4;
          pos[p] = inst[o] + rx * side; pos[p + 1] = y; pos[p + 2] = inst[o + 2] + rz * side;
          ray[r] = len; ray[r + 1] = Math.min(3, Math.max(1, W * 0.06)); ray[r + 2] = strength; ray[r + 3] = 50 + Math.round(fadeM) + ((seed * 13 + e * 0.37) % 1) * 0.999;
        }
        m++;
      }
    }
    return m;
  }

  return {
    mesh,
    cloudBeams,
    get amount() { return amount; },
    set amount(v) { amount = v; u.uAmt.value = v * GAIN; mesh.visible = amount > 0 || cAmount > 0 || mAmount > 0; },
    // (the light's colour, as shares of the evening's: a style of the new sky, src/sky/styles.js)
    set air(v) { u.uCol.value.setRGB(0.55 * v[0], 0.45 * v[1], 0.32 * v[2]); },
    // (the clouds' beams by a slider of their own, the look's crays CLOUD SUN RAYS; Martin, 18 Dec 2026: "separate sun rays
    // for clouds and then everything else (trees etc)"; the same piece and program, a uniform picks by the beam's kind)
    get cloudAmount() { return cAmount; },
    set cloudAmount(v) { cAmount = v; u.uCAmt.value = v * GAIN; mesh.visible = amount > 0 || cAmount > 0 || mAmount > 0; },
    // (the medium mist's beams by a slider of their own, the look's mrays MIST SUN RAYS; Martin, 18 Dec 2026: "the medium
    // mist rays, coudl this get a spearate slider?")
    get mistAmount() { return mAmount; },
    set mistAmount(v) { mAmount = v; u.uMAmt.value = v * GAIN; mesh.visible = amount > 0 || cAmount > 0 || mAmount > 0; },
    // once a frame: the sun's way, the colour, and a new gathering when the camera has gone far enough
    update(camera, world) {
      if (!mesh.visible || !world) return;
      sunTo.copy(sunOffset).normalize();
      u.uSunTo.value.copy(sunTo);
      if (color) u.uCol.value.copy(color).multiplyScalar(0.22);
      u.uReach.value += (reachTo - u.uReach.value) * 0.05;
      u.uNow.value = clock();
      const p = camera.position;
      if (busy || amount <= 0 || (at && Math.abs(sunTo.y - elev) < 1e-3 && (p.x - at.x) ** 2 + (p.z - at.z) ** 2 < REGATHER * REGATHER)) return;
      regather(world, p.x, p.z);
    },
  };
}
