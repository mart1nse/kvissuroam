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

const REACH = 130, REGATHER = 15, UP = 16;      // (UP: metres a beam in a wood may go on past the crowns, as far as other crowns stand that way)

const VERT = /* glsl */ `
  attribute vec2 corner;            // across (-1..1), along the beam (0 its top, 1 the ground)
  attribute vec4 ray;               // length (m), half width (m), strength, seed
  uniform vec3 uSunTo;              // towards the sun (the light that casts the shadows)
  uniform float uReach;
  varying vec2 vC;
  varying vec4 vR;
  varying vec3 vW;
  varying float vFade, vCl;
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
    // (a cloud's beam, one that comes in over 20 m and more, is far by its nature: none of the trees' reach)
    vCl = step(19.5, floor(ray.w));
    vFade = smoothstep(2.0, 9.0, dAx) * (vCl > 0.5 ? 1.0 : 1.0 - smoothstep(uReach * 0.35, uReach * 0.8, length(c)));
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
  uniform float uAmt;
  uniform float fogNear, fogFar;
  varying vec2 vC;
  varying vec4 vR;
  varying vec3 vW;
  varying float vFade, vCl;
  varying float vFogDepth;
  void main() {
    float x = vC.x, y = vC.y;
    float across = (1.0 - x * x); across *= across;
    // (a strand or two inside the beam, its own for each ray)
    float seed = fract(vR.w);
    across *= 0.65 + 0.35 * sin(x * 5.0 + seed * 6.283) * sin(x * 2.3 + seed * 17.0);
    // (in over the beam's first metres: 14 where it starts up in a canopy past its crown, 4 where it starts at the crown's
    // edge; the metres ride in the seed's whole part)
    float along = smoothstep(0.0, floor(vR.w), y * vR.x) * (1.0 - smoothstep(0.9, 1.0, y));
    along *= 1.0 - 0.85 * vCl * smoothstep(0.3, 1.0, y);      // (a cloud's beam thins out towards the ground near the camera)
    // (towards the sun most, as light scattered forwards by the air)
    float mu = dot(normalize(vW - cameraPosition), uSunTo);
    float ph = 0.12 + 0.88 * pow(0.5 + 0.5 * mu, 4.0);
    // (more of it where the haze is thicker, none where the haze hides it)
    float f = smoothstep(fogNear, floor(fogFar), vFogDepth);
    float k = (0.7 + 0.3 * smoothstep(0.02, 0.3, f)) * (1.0 - (1.0 - 0.55 * vCl) * smoothstep(0.6, 0.92, f));
    float a = across * along * ph * k * vFade * vR.z * uAmt;
    gl_FragColor = vec4(uCol * a, 1.0);
  }`;

// scene; sunOffset: the lights' offset towards the sun (main.js; the shadows' sun); phone: fewer
export function createSunRays(scene, { sunOffset, color, phone = false, tight = false } = {}) {
  const MAX = tight ? 90 : phone ? 120 : 240;
  // (a phone's woods have no shade of the trees, so a ray stands against lit ground and wants more light to show)
  const GAIN = phone ? 2.2 : 1;
  // (and after the trees' beams, the clouds': CM slots, see cloudBeams)
  const CM = phone ? 10 : 24, ALL = MAX + CM;
  const corner = new Float32Array(ALL * 8), idx = new Uint16Array(ALL * 6);
  for (let i = 0; i < ALL; i++) {
    corner.set([-1, 0, 1, 0, 1, 1, -1, 1], i * 8);
    idx.set([0, 1, 2, 0, 2, 3].map((v) => v + i * 4), i * 6);
  }
  const pos = new Float32Array(ALL * 12), ray = new Float32Array(ALL * 16);
  const g = new THREE.BufferGeometry();
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  const P = new THREE.BufferAttribute(pos, 3), R = new THREE.BufferAttribute(ray, 4);
  g.setAttribute('position', P);
  g.setAttribute('corner', new THREE.BufferAttribute(corner, 2));
  g.setAttribute('ray', R);
  // (one beam of no strength to begin with, so the program is made with the rest at the start, not at a first drawing)
  for (let v = 0; v < 4; v++) ray.set([10, 1, 0, 4], v * 4);
  g.setDrawRange(0, 6);
  const U = {
    uSunTo: { value: new THREE.Vector3(0, 1, 0) },
    uCol: { value: new THREE.Color(0.55, 0.45, 0.32) },
    uAmt: { value: phone ? 2.2 : 1 },
    uReach: { value: REACH },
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

  let at = null, elev = -1, busy = false, amount = 1, reachTo = REACH, treeN = 1, cloudN = 0;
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

  function* gather(world, cx, cz, sx, sy, sz) {
    const tx = [], ty = [], tz = [], th = [], tr = [];
    world.treesNear(cx, cz, REACH + 12, (s, i) => {
      const o = i * 6, r = s.trees;
      tx.push(r[o]); ty.push(r[o + 1]); tz.push(r[o + 2]); th.push(r[o + 3]); tr.push(Math.max(1.2, r[o + 4]));
    });
    yield;
    // (a grid of 8 m cells of the trees, for their neighbours)
    const cell = new Map(), key = (a, b) => a * 100003 + b;
    for (let i = 0; i < tx.length; i++) {
      const k = key(Math.floor(tx[i] / 8), Math.floor(tz[i] / 8));
      let l = cell.get(k); if (!l) cell.set(k, (l = [])); l.push(i);
    }
    // (trees within 12 m of a tree)
    const woodN = (x, z, self) => {
      let n = 0;
      const c0 = Math.floor(x / 8), r0 = Math.floor(z / 8);
      for (let c = c0 - 2; c <= c0 + 2; c++) for (let rr = r0 - 2; rr <= r0 + 2; rr++) {
        const l = cell.get(key(c, rr)); if (!l) continue;
        for (const j of l) if (j !== self && (tx[j] - x) ** 2 + (tz[j] - z) ** 2 < 144) n++;
      }
      return n;
    };
    // (how far up towards the sun from the gap the way still runs through another tree's crown, 0 if it does not)
    const canopyUp = (x, y, z, ux, uy, uz, self) => {
      let last = 0;
      for (let t = 2; t <= UP * 1.6; t += 2) {
        const px = x + ux * t, py = y + uy * t, pz = z + uz * t;
        const c0 = Math.floor(px / 8), r0 = Math.floor(pz / 8);
        let hit = false;
        for (let c = c0 - 1; c <= c0 + 1 && !hit; c++) for (let rr = r0 - 1; rr <= r0 + 1 && !hit; rr++) {
          const l = cell.get(key(c, rr)); if (!l) continue;
          for (const j of l) {
            if (j === self || py > ty[j] + th[j] + 1 || py < ty[j] + th[j] * 0.35) continue;
            if ((tx[j] - px) ** 2 + (tz[j] - pz) ** 2 < tr[j] * tr[j]) { hit = true; break; }
          }
        }
        if (hit) last = t;
      }
      return last ? Math.min(UP * 1.6, last + 2) : 0;
    };
    const sinE = Math.max(0.15, sy), cand = [];
    for (let i = 0; i < tx.length; i++) {
      if (jobs.late()) yield;
      if (th[i] < 7) continue;
      for (let e = 0; e < 3; e++) {
      const h0 = e * 10;
      if (hash(tx[i], tz[i], 1 + h0) > 0.7) continue;
      const a = hash(tx[i], tz[i], 2 + h0) * 6.2832, d = tr[i] * (0.8 + 0.5 * hash(tx[i], tz[i], 3 + h0));
      const gx = tx[i] + Math.cos(a) * d, gz = tz[i] + Math.sin(a) * d;
      let near = 0, covered = false;
      const c0 = Math.floor(gx / 8), r0 = Math.floor(gz / 8);
      for (let c = c0 - 1; c <= c0 + 1 && !covered; c++) for (let rr = r0 - 1; rr <= r0 + 1 && !covered; rr++) {
        const l = cell.get(key(c, rr)); if (!l) continue;
        for (const j of l) {
          if (j === i) continue;
          const dd = (tx[j] - gx) ** 2 + (tz[j] - gz) ** 2;
          if (dd < (tr[j] * 0.5) ** 2) { covered = true; break; }
          if (dd < 100) near++;
        }
      }
      if (covered || near < 2) continue;
      const dc = (gx - cx) ** 2 + (gz - cz) ** 2;
      if (dc > REACH * REACH) continue;
      // (Martin, 16 Dec 2026, of a ray drawn from over its tree down across the tree's face and of rays standing in the
      // open air beside a row of trees: "let the ray start from the left edge of the tree", "perhaps remove the upper
      // ray", "if there are lone trees then tone the effect down a bit ... if there are more trees, then it looks nice")
      // How thick the wood is round the tree: a row's or a lone tree's ray a third, a wood's whole.
      const dense = 0.3 + 0.7 * smoothstep01((woodN(tx[i], tz[i], i) - 2) / 5);
      const gy = ty[i] + th[i] * (0.55 + 0.3 * hash(tx[i], tz[i], 4 + h0)) + 1.5;
      // The light is seen only where shade lies on both sides of it: past the crowns towards the sun only where another
      // crown stands that way along the beam in a wood, and else from where it leaves its own crown on the side away
      // from the sun (the crown taken as a body round the upper two thirds of the tree).
      const up = dense > 0.8 ? canopyUp(gx, gy, gz, sx, sy, sz, i) : 0;
      let x0, y0, z0, fadeM;
      if (up > 0) {
        x0 = gx + sx * up; y0 = gy + sy * up; z0 = gz + sz * up; fadeM = 14;
      } else {
        const t = crownExit(gx, gy, gz, -sx, -sy, -sz, tx[i], ty[i] + th[i] * 0.67, tz[i], tr[i], th[i] * 0.33);
        x0 = gx - sx * t; y0 = gy - sy * t; z0 = gz - sz * t; fadeM = 4;
        if (y0 < ty[i] + 3) continue;
      }
      const len = (y0 - ty[i]) / sinE + 1;
      cand.push(dc, x0, y0, z0, len, 0.7 + 1.5 * hash(tx[i], tz[i], 5 + h0), (0.55 + 0.45 * hash(tx[i], tz[i], 6 + h0)) * dense, fadeM + Math.min(0.999, hash(tx[i], tz[i], 7 + h0)));
      }
    }
    yield;
    const n0 = cand.length / 8, order = new Array(n0);
    for (let i = 0; i < n0; i++) order[i] = i;
    order.sort((p, q) => cand[p * 8] - cand[q * 8]);
    const n = Math.min(MAX, n0);
    for (let b = 0; b < n; b++) {
      const o = order[b] * 8;
      for (let v = 0; v < 4; v++) {
        pos.set([cand[o + 1], cand[o + 2], cand[o + 3]], (b * 4 + v) * 3);
        ray.set([cand[o + 4], cand[o + 5], cand[o + 6], cand[o + 7]], (b * 4 + v) * 4);
      }
    }
    P.clearUpdateRanges(); R.clearUpdateRanges();
    P.needsUpdate = true; R.needsUpdate = true;
    treeN = Math.max(1, n);
    g.setDrawRange(0, (treeN + cloudN) * 6);
    // (the fade's far end at the farthest beam kept: a dense wood fills the beams nearer than the reach)
    reachTo = n === MAX ? Math.sqrt(cand[order[n - 1] * 8]) : REACH;
    busy = false;
  }

  // Beams under the low clouds (Martin, 17 Dec 2026, a Rapla still with the sun behind clouds: "i think there is
  // opportunity for the sun rays to work on clouds in the same way as it works on trees? ... clouds in the way the sun
  // comes, but no rays"): the light through the gaps between clouds, as beams from a cloud's underside down
  // along the light to the ground (three across each, narrow), the same sheet and program as the trees' and in the same piece (the slots after
  // theirs). Only the clouds whose way from the camera lies nearest the sun's, so seen towards the sun they fan out from
  // it as a sky's rays do; strongest where the cloud is thickest. A cloud drifts, so its beams are put again each frame
  // (CM beams, 1 KB, only that part sent). sc: the sky clouds (src/world/skyclouds.js) as they were placed this frame.
  // Each cloud's beams ease in over some 2 s and out over 1.5 (Martin, the same evening, with a recording: "currently
  // they pop up very fast ... a small effect when they fade in and also fade from the cloud towards the surface"): a
  // cloud wanted (among the K nearest the sun's way) climbs its own `glow`, one no longer wanted sinks it, and a beam is
  // as strong as its glow and reaches from the cloud a quarter of its way down and on to the ground as it grows.
  const KD = Math.floor(CM / 3), K = Math.max(2, KD - 2);
  const pick = new Float32Array(KD), pickI = new Int32Array(KD);
  let glow = null, score = null, want = null, tBeam = 0;
  const ease = (v) => v * v * (3 - 2 * v);
  function cloudBeams(sc, camera) {
    let m = 0;
    const now = performance.now(), dt = tBeam ? Math.min(0.1, Math.max(0, (now - tBeam) / 1000)) : 0;
    tBeam = now;
    if (sc && !glow) { glow = new Float32Array(sc.count); score = new Float32Array(sc.count); want = new Uint8Array(sc.count); }
    if (mesh.visible && sc && sc.mesh.visible) {
      const inst = sc.inst, shape = sc.shape, ids = sc.ids, c = camera.position, sx = sunTo.x, sy = sunTo.y, sz = sunTo.z, gy = sc.ground;
      const sinE = Math.max(0.15, sy), shown = sc.shown;
      // (the K clouds nearest the sun's way: a small sorted list, no array made)
      let k = 0;
      want.fill(0);
      for (let i = 0; i < shown; i++) {
        const o = i * 4, dx = inst[o] - c.x, dy = inst[o + 1] - c.y, dz = inst[o + 2] - c.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1;
        const mu = (dx * sx + dy * sy + dz * sz) / d, sc0 = mu < 0.55 ? 0 : mu * Math.min(1, inst[o + 3]);
        score[ids[i]] = sc0;
        if (sc0 <= 0) continue;
        let j = Math.min(k, K - 1);
        if (k >= K && sc0 <= pick[j]) continue;
        while (j > 0 && pick[j - 1] < sc0) { pick[j] = pick[j - 1]; pickI[j] = pickI[j - 1]; j--; }
        pick[j] = sc0; pickI[j] = ids[i];
        if (k < K) k++;
      }
      for (let b = 0; b < k; b++) want[pickI[b]] = 1;
      // (every cloud's glow towards its aim; one not shown this frame sinks too)
      for (let id = 0; id < glow.length; id++) glow[id] = want[id] ? Math.min(1, glow[id] + dt / 2) : Math.max(0, glow[id] - dt / 1.5);
      // (the KD clouds with the most glow get the beams: those coming in and those going out)
      k = 0;
      for (let i = 0; i < shown; i++) {
        const gl = glow[ids[i]];
        if (gl <= 0.01) continue;
        let j = Math.min(k, KD - 1);
        if (k >= KD && gl <= pick[j]) continue;
        while (j > 0 && pick[j - 1] < gl) { pick[j] = pick[j - 1]; pickI[j] = pickI[j - 1]; j--; }
        pick[j] = gl; pickI[j] = i;
        if (k < KD) k++;
      }
      for (let b = 0; b < k; b++) {
        const i = pickI[b], o = i * 4, W = shape[o], H = shape[o + 1], seed = shape[o + 2], gl = ease(pick[b]);
        // (across the cloud as the camera sees it: its flanks and middle, where the light comes past it)
        const dx = inst[o] - c.x, dz = inst[o + 2] - c.z, l = Math.hypot(dx, dz) || 1, rx = -dz / l, rz = dx / l;
        const strength = 0.5 * Math.min(1, inst[o + 3]) * Math.max(score[ids[i]], 0.55) * gl;
        for (let e = 0; e < 3 && m < CM; e++) {
          const side = (e - 1) * W * (0.2 + 0.14 * ((seed * (7 + e * 5)) % 1)) + W * 0.08 * (((seed * 31) % 1) - 0.5);
          const x = inst[o] + rx * side, y = inst[o + 1] - H * 0.25, z = inst[o + 2] + rz * side;
          const full = Math.min(420, Math.max(20, (y - gy) / sinE)), len = full * (0.25 + 0.75 * gl);
          const v0 = (treeN + m) * 4;
          for (let v = 0; v < 4; v++) {
            const p = (v0 + v) * 3, r = (v0 + v) * 4;
            pos[p] = x; pos[p + 1] = y; pos[p + 2] = z;
            ray[r] = len; ray[r + 1] = Math.min(8, Math.max(2.5, W * 0.035)); ray[r + 2] = strength; ray[r + 3] = Math.max(20, Math.min(60, full * 0.3)) + ((seed * 13 + e * 0.37) % 1) * 0.999;
          }
          m++;
        }
      }
    } else if (glow) glow.fill(0);
    if (m || cloudN) {
      const n = Math.max(m, cloudN);
      P.clearUpdateRanges(); R.clearUpdateRanges();
      // (beams no longer wanted keep strength 0: the program puts them off screen)
      for (let b = m; b < cloudN; b++) for (let v = 0; v < 4; v++) ray[((treeN + b) * 4 + v) * 4 + 2] = 0;
      P.addUpdateRange(treeN * 12, n * 12); R.addUpdateRange(treeN * 16, n * 16);
      P.needsUpdate = true; R.needsUpdate = true;
      cloudN = m;
      g.setDrawRange(0, (treeN + cloudN) * 6);
    }
  }

  return {
    mesh,
    cloudBeams,
    get amount() { return amount; },
    set amount(v) { amount = v; u.uAmt.value = v * GAIN; mesh.visible = v > 0; },
    // once a frame: the sun's way, the colour, and a new gathering when the camera has gone far enough
    update(camera, world) {
      if (!mesh.visible || !world) return;
      sunTo.copy(sunOffset).normalize();
      u.uSunTo.value.copy(sunTo);
      if (color) u.uCol.value.copy(color).multiplyScalar(0.22);
      u.uReach.value += (reachTo - u.uReach.value) * 0.05;
      const p = camera.position;
      if (busy || (at && Math.abs(sunTo.y - elev) < 1e-3 && (p.x - at.x) ** 2 + (p.z - at.z) ** 2 < REGATHER * REGATHER)) return;
      busy = true; at = { x: p.x, z: p.z }; elev = sunTo.y;
      const sx = sunTo.x, sy = sunTo.y, sz = sunTo.z, cx = p.x, cz = p.z;
      jobs.add(function* () { yield* gather(world, cx, cz, sx, sy, sz); }, 'sun rays');
    },
  };
}
