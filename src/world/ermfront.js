// The entrance of the ERM as it is (Martin, 26 Dec 2026: "remodel the erm entrance. it actual is not flat from the frotn ... also maek it
// possible to go in the main doors. do everything in blender, make sure that the erm jump though works and looks as beofre"): under the
// roof's west end the glass walls run together in a deep funnel to the low front with the doors, one dark ceiling of steel mesh falling
// from the roof's edge to them; the doors stand open, and behind them is the museum's hall to drive through: round the tickets' cube, past
// the cloakroom, down to the crossing hall and back. Its shapes and its light are Blender's (tools/tartu/blender/erm.py), and the numbers
// here are that recipe's own (tartu/ermplan.json), in the house's frame (src/world/erm.js): s along it, v across.
// - The roof, its height and its edges are not touched (src/world/ermroof.js): what jumps off it is measured by them.
// - The forecourt and the hall's floor are slabs, the walls ledges (over the doors with a foot, so a car passes under), the columns, leaves
//   and seats piers; a ceiling keeps the chase camera under the canopy and in the hall.
// - From afar the lit windows and the doors are sheets in the hall's warm tones; near they are clear glass with the lit rooms behind them.
// - The glass's print, the mesh and the concrete are three pictures painted once at the size of the device's paint.
import * as THREE from 'three';
import PLAN from './tartu/ermplan.json';
import { paintTexture } from './houseskin.js';
import { haze } from '../still.js';
import { jobs } from '../jobs.js';
import { flying } from '../flying.js';
import { TOOME_PREVIEW } from '../city.js';
import { askBake, bakedMesh, bakedModels, bakeMat, ownPicture } from './tln/bake.js';
import { askHallLight, hallLight } from './halllight.js';
import { SURFACE, surfaceArea } from './data.js';
import { ermAt } from './ermroof.js';

const { fore: FORE, hall: HALL, low: [LOBBY, LOBBY_Y, CLOAK, CLOAK_Y], floor: FLOOR, high: HIGH, ceil: [C0, CS, CK], s: MID } = PLAN;
export const KNIFE = PLAN.knife, SN = PLAN.sn;                       // (where the roof's edge has its whole thickness; where the north wall begins)
export const canopy = (s) => C0 - CK * (s - CS);                     // the canopy's ceiling, one plane
const inside = (p, u, v) => {
  let c = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
    const a = p[i], b = p[j];
    if ((a[1] > v) !== (b[1] > v) && u < ((b[0] - a[0]) * (v - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
};
// (its floors are hard ground, whatever the map has there)
if (TOOME_PREVIEW) for (const p of [FORE.p, HALL]) surfaceArea(p.map(([s, v]) => ermAt(s, v)), SURFACE.PAVED);

// the forecourt's height: the plan's own grid of 3 m, as it is drawn
function foreY(s, v) {
  const a = (s - FORE.s0) / FORE.step, b = (v - FORE.v0) / FORE.step, i = Math.min(Math.max(a | 0, 0), FORE.ns - 2), j = Math.min(Math.max(b | 0, 0), FORE.nv - 2);
  const f = a - i, g = b - j, p = FORE.h[i], q = FORE.h[i + 1];
  return (p[j] * (1 - g) + p[j + 1] * g) * (1 - f) + (q[j] * (1 - g) + q[j + 1] * g) * f;
}
const S1 = Math.max(...HALL.map((p) => p[0])) + 0.5, S_ = Math.min(...FORE.p.map((p) => p[0])) - 0.5;
const V_ = Math.min(...HALL.map((p) => p[1]), ...FORE.p.map((p) => p[1])) - 0.5, V1 = Math.max(...HALL.map((p) => p[1]), ...FORE.p.map((p) => p[1])) + 0.5;
const floorY = (s, v) => (s < S_ || s > S1 || v < V_ || v > V1 ? -Infinity : inside(HALL, s, v) ? FLOOR : s < -117 && inside(FORE.p, s, v) ? foreY(s, v) : -Infinity);

// ---------------------------------------------------------------- the pictures
function rolls(seed) { return () => ((seed = (seed * 16807) % 2147483647) / 2147483647); }
// the print on the glass, rows y0 to y1 of a picture's points D, w wide: fine squares, thick in some places and thin in others
function printed(D, w, y0, y1, q, ppm) {
  for (let y = y0; y < y1; y += q) {
    let n = Math.imul(y + 29, 0x9e3779b1) | 1;
    const Y = y / ppm, a = Math.sin(Y * 0.7757) * 1.6, b = Math.sin(Y * 0.7757 + 1);
    for (let x = 0; x < w; x += q) {
      n ^= n << 13; n ^= n >>> 17; n ^= n << 5;                       // (three draws out of one number)
      const k = (n & 1023) / 1024, m = ((n >>> 10) & 1023) / 1024, l = ((n >>> 20) & 1023) / 1024;
      if (k > 0.34 + 0.18 * Math.sin((x / ppm) * 1.1636 + a) * b) continue;
      const pale = m < 0.6, to = pale ? 226 : 78, f = pale ? 0.34 + 0.3 * l : 0.2 + 0.22 * l;
      for (let j = y; j < y1 && j < y + q; j++) for (let i = x; i < w && i < x + q; i++) {
        const o = (j * w + i) * 4;
        D[o] += (to - D[o]) * f; D[o + 1] += (to + 5 - D[o + 1]) * f; D[o + 2] += (to + 10 - D[o + 2]) * f;
      }
    }
  }
}
let PIC = null;
export function* pictures() {
  if (PIC) return PIC;
  yield 'frame';
  let G;
  // the glass: grey-green, printed all over with small pale and dark squares, denser in bands and patches, in panes of 2.7 m; 21.6 by 16.2 m, from y 18
  const glass = paintTexture(21.6, 0, 16.2, 44, (P) => {
    const r = rolls(29), W = 2.7, H = 2.025;
    for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
      const k = r(), tone = ['#9caead', '#a2b3b1', '#97a9a9', '#a6b6b3'][(k * 4) | 0], foot = ['#8b9e9e', '#92a4a3', '#869a9d', '#96a8a7'][(k * 4) | 0];
      P.grad(i * W, j * H, (i + 1) * W, (j + 1) * H, tone, foot);
    }
    for (let i = 0; i < 26; i++) {                                    // (what stands behind it: paler and darker sheets)
      const x = r() * 21.6, w = 0.6 + r() * 2.2, y = r() * 12, h = 2 + r() * 5;
      P.r(x, y, Math.min(21.6, x + w), Math.min(16.2, y + h), r() < 0.5 ? 'rgba(212,224,222,0.08)' : 'rgba(70,88,94,0.08)');
    }
    G = P;
  });
  {
    yield 'frame';
    const P = G, c = P.c, w = c.canvas.width, h = c.canvas.height, d = c.getImageData(0, 0, w, h), q = Math.max(1, Math.round(P.ppm / 34)), W = 2.7, H = 2.025;
    for (let y = 0; y < h; y += 32 * q) { yield; printed(d.data, w, y, Math.min(h, y + 32 * q), q, P.ppm); }
    yield 'frame';
    c.putImageData(d, 0, 0);
    for (let i = 0; i <= 8; i++) { P.r(i * W - 0.02, 0, i * W + 0.025, 16.2, '#5f7071'); P.r(i * W + 0.025, 0, i * W + 0.05, 16.2, 'rgba(228,236,234,0.7)'); }
    for (let j = 0; j <= 8; j++) { P.r(0, j * H - 0.02, 21.6, j * H + 0.02, '#677879'); P.r(0, j * H + 0.02, 21.6, j * H + 0.045, 'rgba(228,236,234,0.45)'); }
  }
  yield 'frame';
  // the mesh: near black, fine wires, paler frames in a long grid, the girders over it as dim shadows; 5.12 m
  const mesh = paintTexture(5.12, 0, 5.12, 100, (P) => {
    const r = rolls(7), N = 5.12;
    P.r(0, 0, N, N, '#4a403c');
    for (let i = 0; i < 9; i++) { const x = r() * N, w = 0.15 + r() * 0.5; P.r(x, 0, Math.min(N, x + w), N, i % 2 ? 'rgba(12,10,12,0.28)' : 'rgba(110,98,94,0.13)'); }
    for (const [a, b] of [[0.3, 2.5], [2.9, 0.9], [3.1, 5.0]]) P.line(a, 0, b, N, 'rgba(140,128,124,0.16)', 0.1);
    for (let q = 0; q < N; q += 0.08) P.r(0, q, N, q + 0.02, 'rgba(150,134,124,0.22)');
    for (let q = 0; q < N; q += 0.16) P.r(q, 0, q + 0.02, N, 'rgba(14,11,11,0.32)');
    for (let q = 0; q < N - 0.01; q += 0.64) { P.r(0, q, N, q + 0.045, '#94857a'); P.r(0, q + 0.045, N, q + 0.08, '#221b19'); }
    for (let q = 0; q < N - 0.01; q += 1.28) { P.r(q, 0, q + 0.05, N, '#a89789'); P.r(q + 0.05, 0, q + 0.1, N, '#1f1816'); }
    P.r(2.56, 0, 2.62, N, '#bba99b'); P.r(0, 2.56, N, 2.61, '#b19e90');
  });
  yield 'frame';
  // the floors: pale concrete, cloudy, with a saw's cuts every 5.4 m
  const floor = paintTexture(5.4, 0, 5.4, 95, (P) => {
    const r = rolls(13), N = 5.4, c = P.c;
    P.r(0, 0, N, N, '#c6c1b8');
    for (let i = 0; i < 90; i++) {
      const x = r() * N, y = r() * N, q = 0.25 + r() * 1.1, k = r();
      for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) {
        if (x + dx < -q || x + dx > N + q || y + dy < -q || y + dy > N + q) continue;
        const X = P.X(x + dx), Y = P.Y(y + dy), R = q * P.ppm, g = c.createRadialGradient(X, Y, 0, X, Y, R), t = k < 0.5 ? '146,141,134' : '222,218,211';
        g.addColorStop(0, `rgba(${t},0.2)`); g.addColorStop(1, `rgba(${t},0)`);
        c.fillStyle = g; c.fillRect(X - R, Y - R, R * 2, R * 2);
      }
    }
    for (let i = 0; i < 900; i++) { const x = r() * N, y = r() * N; P.r(x, y, x + 0.02, y + 0.02, r() < 0.6 ? 'rgba(112,106,98,0.2)' : 'rgba(238,235,229,0.25)'); }
    P.r(0, 0, N, 0.022, '#8d8479'); P.r(0, 0, 0.022, N, '#8d8479');
  });
  for (const t of [glass, mesh, floor]) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  ownPicture('ermglass', glass); ownPicture('lit ermmesh', mesh); ownPicture('ermmesh', mesh); ownPicture('ermfloor', floor);
  // (the panes mirror the evening, a little more than half as much as a window; the mesh and the floor in the hall are lit as its walls are: ../halllight.js)
  bakeMat('ermglass').userData.glassWin = 1.4;
  bakeMat('lit ermmesh').toneMapped = true;                          // (the funnel's own ceiling, out of doors)
  return (PIC = { glass, mesh, floor });
}

// F: the house's frame (erm.js)
export function createErmFront(group, world, { F, shadows = true, touch = !shadows }) {
  const C = Math.cos(F.YAW), S = Math.sin(F.YAW), [OX, OZ] = F.at(MID, 0);
  let halls = false, up = false;
  const NEAR = touch ? 30 : 75, FAR = [], BALL = new THREE.Sphere(new THREE.Vector3(39, 26.5, 8), 58);
  // (the lit rooms, the clear glass before them and the sheets that stand for them from afar come and go together: one ball for all)
  const LOOK = { shell: { shadows }, out: { within: touch ? 45 : 100 }, glow: { within: touch ? 45 : 120 }, far: { ball: 1 }, near: { within: NEAR, ball: 1 }, in: { within: NEAR, ball: 1 } };
  const over = (f) => (x, z) => { const a = x - OX, b = z - OZ; return f(a * C - b * S + MID, a * S + b * C); };

  function solid() {
    const cs = [[S_, V_], [S_, V1], [S1, V_], [S1, V1]].map(([s, v]) => F.at(s, v)), x = cs.map((c) => c[0]), z = cs.map((c) => c[1]);
    const box = { x0: Math.min(...x), x1: Math.max(...x), z0: Math.min(...z), z1: Math.max(...z) };
    world.addSlab({ ...box, at: over(floorY) });
    const low = over((s, v) => (s < S_ || s > S1 || v < V_ || v > V1 ? Infinity : inside(LOBBY, s, v) ? LOBBY_Y : inside(CLOAK, s, v) ? CLOAK_Y : inside(HALL, s, v) ? HIGH : s < -117 && inside(FORE.p, s, v) ? canopy(s) : Infinity));
    world.addCeiling({ ...box, close: 0.1, indoor: true, at: (px, pz, y) => (y < C0 ? low(px, pz) : Infinity) });
    world.addClearing({ ...box, test: (px, pz) => over(floorY)(px, pz) > -Infinity, bushes: true });
    world.addLedges(PLAN.walls.map(([s0, v0, s1, v1, top, foot]) => {
      const l = Math.hypot(s1 - s0, v1 - v0), ns = (v1 - v0) / l, nv = -(s1 - s0) / l, nx = ns * C + nv * S, nz = -ns * S + nv * C, [px, pz] = F.at((s0 + s1) / 2, (v0 + v1) / 2);       // (n: out of the wall, to the car)
      return { x: px - nx * 0.1, z: pz - nz * 0.1, yaw: Math.atan2(-nx, -nz), hx: l / 2, hz: 0.1, top, low: foot };
    }));
    world.addPiers(PLAN.posts.map(([s, v, hs, hv, top, a, b]) => { const [px, pz] = F.at(s, v); return [px, pz, a * C + b * S, -a * S + b * C, hv, top, hs]; }));       // (a, b: its long way)
  }
  function* set(M, light = null) {
    for (const [id, parts] of Object.entries(M)) for (const { part, geo } of parts) {
      const { ball, ...o } = LOOK[id];
      if (ball) geo.boundingSphere = BALL.clone();
      const m = bakedMesh(part, geo, { x: OX, z: OZ, yaw: F.YAW, name: `erm ${id}`, mat: light && geo.attributes.uv1 ? light.mat(part) : null, ...o });
      if (id !== 'shell' && id !== 'far') haze.inAside(m, false);
      if (id === 'far') FAR.push(m);
      group.add(m);
      yield;
    }
  }
  return {
    // the entrance itself, a part of the hall's own job: its models are M; gives the glass's picture for the long walls
    *build(M) { solid(); yield; const { glass } = yield* pictures(); yield* set(M); up = true; return glass; },
    // the rooms behind the glass, once a car comes to them: not for one up on the roof or on its way through the air off it
    update(car) {
      if (!up || halls) return;
      const dx = car.x - OX, dz = car.z - OZ, r = touch ? 150 : 260;
      if (car.y > 31 || dx * dx + dz * dz > r * r || flying(car)) return;
      halls = true; askBake('tartu/bake/ermin'); askHallLight('tartu/bake/ermin', touch);
      jobs.add(function* () {
        const M = yield* bakedModels('tartu/bake/ermin');
        if (!M) return;
        yield* set(M, yield* hallLight('tartu/bake/ermin', PLAN.light, touch));
        for (const m of FAR) m.userData.beyond = NEAR;               // (the sheets give way to the rooms once they are there)
      }, 'erm inside');
    },
    info: () => ({ up, halls }),
  };
}
