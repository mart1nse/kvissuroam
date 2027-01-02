// The Audru rallycross's halo lines (Martin 8 Dec 2026: "add the halo lines to the rallycross track. with a little bit
// specifc behaviour this time as the tracks cross. If I am on the race track and I have an active lap ongoign or
// racing, then show me just the halo of the race track as currently. However if i have an active lap going in
// rallycross show me the halos of th rallycross track. if i spaw, show them both"): the circuit's glowing edge bands
// (src/race/race.js createEdges: pink on the left, cyan on the right, a flat band inside each border and a low
// see-through fence on it) along the rallycross's own borders (audrurx.json L, R).
//
// The course runs on the circuit for some 400 m, where the circuit's own bands already stand. Those stretches are a
// mesh of their own (`shared`), shown only during a rallycross lap, when the circuit's bands are hidden; the rest
// (`own`) shows whenever the rallycross's halo does, faded out where a band would cross the circuit's road.
// mode(m): 'off' (a circuit lap or a race), 'own' (no lap: both tracks' halos, the circuit's on the shared stretches),
// 'all' (a rallycross lap: only the rallycross's, all round). Built a stretch at a time in jobs within 700 m.
//
// Rapla's SUPERMOTO loop has the same bands (Martin 19 Dec 2026: "add left and right track halos to the gravel parts"):
// createRxHalo(scene, world, { course, circuit, keep }) with its own course, the kart track as the circuit, and keep(i)
// (0..1, a course point's share) holding them to the gravel: none on the kart tarmac or on the bridge. Ahvenisto's drift course too, in colours of
// its own (`colours`: left, right), keep(i, k) then for each border by itself (k 0 left, 1 right).
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { edgeLevel, pad } from '../../race/edgelevel.js';
import { fader } from '../../race/fade.js';
import RX from '../../race/audrurx.json';
import LAP from '../../race/audru.json';

const CH = 60, NEAR = 700;
const COLOURS = [new THREE.Color(0xff2bd6), new THREE.Color(0x2ff3ff)];   // (left, right: as the circuit's)
const BAND = 1.1, FENCE = 0.6, LIFT = 0.09, SPREAD = 0.8, BAND_A = 0.42;

// the circuit's road: how far (x, z) is inside its edge (m, + inside), from its lap points on a 20 m grid
function circuitRoad(LAP) {
  const CP = LAP.pts, CHW = LAP.hw, GC = 20, grid = new Map();
  CP.forEach(([x, z], i) => { const k = `${Math.floor(x / GC)},${Math.floor(z / GC)}`; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); });
  return function inCircuit(x, z) {
    let v = -Infinity;
    const cx = Math.floor(x / GC), cz = Math.floor(z / GC);
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) for (const i of grid.get(`${cx + dx},${cz + dz}`) || []) {
      v = Math.max(v, CHW[i] - Math.hypot(CP[i][0] - x, CP[i][1] - z));
    }
    return v;
  };
}
// each course point: how much it is on the circuit (its middle on the circuit's road), eased along the course over 8 m
function onCircuit(P, inCircuit, near) {
  const N = P.length, raw = P.map(([x, z]) => (inCircuit(x, z) > 0 ? 1 : 0)), out = new Float32Array(N), W = 8;
  for (let i = 0; i < N; i++) { let a = 0; for (let k = -W; k <= W; k++) a += raw[near(i + k, N)]; out[i] = a / (2 * W + 1); }
  return out;
}

// the point before the first and after the last: round again on a lap, the end itself on a course that ends elsewhere than it begins
const ROUND = (i, N) => (i + N) % N, ENDS = (i, N) => Math.min(N - 1, Math.max(0, i));
// A border line softened for the band alone: each point the Gaussian mean of its neighbours (sigma `edge` m, the points
// 1 m apart), so a single point's kink in the painted borders does not show as a zigzag in a thin glowing line
function soften(L, edge, near) {
  const N = L.length, R = Math.ceil(edge * 2.5), w = [];
  for (let k = -R; k <= R; k++) w.push(Math.exp(-(k * k) / (2 * edge * edge)));
  return L.map((_, i) => {
    let x = 0, z = 0, t = 0;
    for (let k = -R; k <= R; k++) { const q = L[near(i + k, N)], c = w[k + R]; x += q[0] * c; z += q[1] * c; t += c; }
    return [x / t, z / t];
  });
}

// band, fence, lift, spread, bandA: the band's width (m), the fence's height (0 none), how far over the ground, how far
// round each point the ground's highest is read, the band's alpha at the border, the course points it is smoothed over
// either side (Audru's as they were by default); edge: the borders softened for the band (m, 0 as
// painted; see soften); colours: the left border's and the right's; deck: 1 where the course runs over a bridge's deck, not under it;
// inset: how far inside the border the band begins (m); top(x, z): the ground as it is drawn there, where that is not the map's; may(): false while that is not known yet;
// wide(i): how many times as wide the band is at a point; whole: on a lap of its own it has no gap where it crosses the circuit's road
// open: a course that ends elsewhere than it begins (Martin, 2 Jan 2027, of Biķernieki's drift course: "drift track halos extend to the main track and go over it to the
// grass": taken for a lap, its last metres were drawn out towards its first, 400 m off)
export function createRxHalo(scene, world, { course = RX, circuit = LAP, keep = null, name = 'rallycross halo',
  band = BAND, fence = FENCE, lift = LIFT, spread = SPREAD, bandA = BAND_A, smooth = 6, edge = 0, colours = COLOURS, deck = 0, inset = 0, top = null, may = null, wide = null, whole = false, open = false } = {}) {
  const P = course.pts, N = P.length, near = open ? ENDS : ROUND, inCircuit = circuitRoad(circuit), ON = onCircuit(P, inCircuit, near);
  const KEEP = [0, 1].map((k) => Float32Array.from({ length: N }, (_, i) => (keep ? keep(i, k) : 1)));
  const own = new THREE.Group(), shared = new THREE.Group();
  own.name = name; shared.name = `${name} on the circuit`;
  own.visible = shared.visible = false;
  scene.add(own, shared);
  // (as the circuit's bands: their depth pulled half a metre towards the camera, so the ground never bites notches out)
  const pull = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>
      mvPosition.xyz *= max(0.05, 1.0 - 0.5 / max(length(mvPosition.xyz), 0.6));
      gl_Position = projectionMatrix * mvPosition;`);
  };
  // one material for each of the two meshes, so each fades in and out on its own (src/race/fade.js); the same shader
  const bandMat = () => {
    const m = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: true, forceSinglePass: true });
    m.onBeforeCompile = pull;
    return m;
  };
  const mats = [bandMat(), bandMat()];
  const fades = [fader(), fader()];
  const B = [course.L, course.R].map((L) => edge > 0 ? soften(L, edge, near) : L);
  const chunks = [];
  for (let i0 = 0; i0 < N; i0 += CH) chunks.push({ i0, i1: Math.min(open ? N - 1 : N, i0 + CH), cx: P[i0][0], cz: P[i0][1], queued: false });
  let mode = 'off', built = 0;

  const topNear = (x, z) => {
    let y = -1e9;
    for (const [a, b] of [[0, 0], [spread, 0], [-spread, 0], [0, spread], [0, -spread]]) y = Math.max(y, top ? top(x + a, z + b) : world.topAt ? world.topAt(x + a, z + b, deck) : world.heightAt(x + a, z + b));
    return y + lift;
  };
  // (the course's points are 1 m apart: smoothed over 6 either side, as the circuit's bands over 3 of 2 m; src/race/edgelevel.js)
  const SM = smooth, PAD = pad(SM);
  const level = (raw) => edgeLevel(raw, SM);

  function build(ch) {
    const n = ch.i1 - ch.i0 + 1;           // one past, to close the gap to the next stretch
    const meshes = [{ pos: [], col: [], idx: [], to: own, mat: mats[0] }, { pos: [], col: [], idx: [], to: shared, mat: mats[1] }];
    for (let k = 0; k < 2; k++) {
      const outer = [], inner = [];
      for (let j = -PAD; j < n + PAD; j++) {
        const i = near(ch.i0 + j, N), [x, z] = B[k][i];
        let dx = P[i][0] - x, dz = P[i][1] - z;
        if (edge > 0) {   // (straight across the softened border, towards the course's middle)
          const a = B[k][near(i - 1, N)], b = B[k][near(i + 1, N)], tx = b[0] - a[0], tz = b[1] - a[1];
          const s = tz * dx - tx * dz > 0 ? 1 : -1; dx = tz * s; dz = -tx * s;
        }
        const l = Math.hypot(dx, dz) || 1;
        const q = inset + band * (wide ? wide(i) : 1);
        outer.push([x + (dx / l) * inset, z + (dz / l) * inset, i]); inner.push([x + (dx / l) * q, z + (dz / l) * q]);
      }
      const yo = level(outer.map(([x, z]) => topNear(x, z))), yi = level(inner.map(([x, z]) => topNear(x, z)));
      outer.splice(0, PAD); outer.length = n; inner.splice(0, PAD); inner.length = n;
      // (own: faded where the band would run over the circuit's road, at the mouths where the course leaves it)
      const fade = outer.map(([x, z]) => Math.min(1, Math.max(0, -inCircuit(x, z) + 0.6) / 1.5));
      for (let s = 0; s < 2; s++) {
        const M = meshes[s], c = colours[k];
        for (const [inBand, a0, a1] of fence > 0 ? [[true, bandA, 0], [false, 0.5, 0]] : [[true, bandA, 0]]) {
          const base = M.pos.length / 3;
          for (let j = 0; j < n; j++) {
            const [x, z, i] = outer[j], y = yo[j];
            const o = (1 - ON[i]) * fade[j], w = (s === 0 ? o : whole ? 1 - o : ON[i]) * KEEP[k][i];
            if (inBand) M.pos.push(x, y, z, inner[j][0], yi[j], inner[j][1]);
            else M.pos.push(x, y, z, x, y + fence, z);
            M.col.push(c.r, c.g, c.b, a0 * w, c.r, c.g, c.b, a1 * w);
            if (j) { const a = base + (j - 1) * 2; M.idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); }
          }
        }
      }
    }
    for (const M of meshes) {
      // (a stretch with nothing to show in one of the two: no mesh)
      if (!M.col.some((v, q) => q % 4 === 3 && v > 0.004)) continue;
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(M.pos, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(M.col, 4));
      g.attributes.color.userData = { pastel: true };       // (light, not paint: Tallinn's pages leave it as it is, src/world/pastel.js)
      g.setIndex(M.idx);
      const m = new THREE.Mesh(g, M.mat);
      m.renderOrder = 2; m.matrixAutoUpdate = false; m.name = M.to.name;
      M.to.add(m);
    }
    built++;
  }

  return {
    info: () => ({ mode, built, chunks: chunks.length, own: own.children.length, shared: shared.children.length }),
    // (called once a frame: each mesh fades in or out over a second, src/race/fade.js)
    mode(m) {
      mode = m;
      // (no lists made for it: this runs every frame)
      let a = fades[0](m !== 'off'); mats[0].opacity = a; own.visible = a > 0;
      a = fades[1](m === 'all'); mats[1].opacity = a; shared.visible = a > 0;
    },
    update(x, z) {
      if (may && !may()) return;
      for (const ch of chunks) {
        if (ch.queued || Math.hypot(ch.cx - x, ch.cz - z) > NEAR) continue;
        let ok = true;
        for (let j = ch.i0 - PAD; j <= ch.i1 + PAD && ok; j += 6) { const i = near(j, N); ok = world.ready(...course.L[i]) && world.ready(...course.R[i]); }
        if (ok) { ch.queued = true; jobs.add(() => build(ch), name); }
      }
    },
  };
}
