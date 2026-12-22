// What Rapla's hand-made places share (Martin, 12 Dec 2026, kaardista "create rapla city"): the list of fronts a place
// paints on the map's own blocks through skinHouses, the place that builds its sites as the car comes within 420 m
// (fronts a wall at a time in the work queue, parts as a queued generator), small helpers for painters and for parts.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { skinHouses, paintWall, paintTexture } from '../houseskin.js';
import { shapes } from '../tln/piritasild.js';

export { shapes, paintWall };
export const GLASS = '#55657a', DGLASS = '#3d4a58', SHOPGLASS = '#7f93a6';
export const n = (len, pitch) => Math.max(1, Math.round(len / pitch));
// a wall that looks the way (dx, dz) points (map: x east, z south)
export const looks = (W, dx, dz, k = 0.8) => { const l = Math.hypot(dx, dz) || 1; return (W.nx * dx + W.nz * dz) / l > k; };

// how far along a wall (from its left end as seen from outside) the map point (x, z) lies: a block's faces that share
// a plane come as one wall, so a part of it is found by where it stands
export const along = (W, x, z) => (x - W.a[0]) * W.ux + (z - W.a[1]) * W.uz;

// a block painted by one painter: only(P, W)
export const F = (name, sec, base, x, z, r, only, pick, skip = () => false) => ({ name, sec, base, at: [x, z], r, pick, spec: {}, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0 || skip(W), only }] });
// a block painted as a standard house wall (houseskin.js paintWall) from a spec; per(W) gives a wall its own doors,
// floors, window places and extras ({ doors, floors, n, xs, draw, noAttic, win })
export const H = (name, sec, base, x, z, r, spec, per = () => ({}), pick) => ({ name, sec, base, at: [x, z], r, pick, spec, walls: [{ near: [0, 0], within: 1e9, skip: (W) => W.len < 1.0, only: (P, W, s) => paintWall(P, W, s, per(W) || {}) }] });

// m windows in a row between a and b at sill y
export function row(P, a, b, y, h, w, opt = {}, m = n(b - a, w * 2.1)) {
  for (let k = 0; k < m; k++) { const x = a + ((k + 0.5) * (b - a)) / m; P.win(x - w / 2, y, x + w / 2, y + h, { frame: '#f2efe8', glass: GLASS, sill: 0.06, ...opt }); }
}
// a shop window: light glass with the sky in its top, a dark frame, mullions
export function shopWin(P, a, y0, b, y1, frame = '#3f454c', m = Math.max(1, Math.round((b - a) / 1.6))) {
  P.r(a - 0.08, y0 - 0.08, b + 0.08, y1 + 0.08, frame);
  P.grad(a, y0, b, y1, '#a9bccb', '#55687a');
  for (let j = 1; j < m; j++) { const x = a + ((b - a) * j) / m; P.r(x - 0.04, y0, x + 0.04, y1, frame); }
}
// profiled sheet: a fill with fine upright lines
export function sheet(P, x0, y0, x1, y1, col, line, pitch = 0.3) { P.r(x0, y0, x1, y1, col); for (let x = x0; x < x1; x += pitch) P.r(x, y0, Math.min(x1, x + 0.03), y1, line); }
// a sectional garage door
export function gate(P, a, b, h, col, line = 'rgba(0,0,0,0.18)') { P.r(a - 0.1, 0, b + 0.1, h + 0.1, '#5a5e64'); P.r(a, 0, b, h, col); for (let y = 0.5; y < h; y += 0.5) P.r(a, y, b, y + 0.03, line); }

export function mesh(K, group, shadows, within = 600) {
  const m = K.mesh(shadows);
  if (m) { m.userData.within = within; group.add(m); }
  return m;
}
// a painted board standing in the world: w wide along yaw, from y0 to y1 at (x, z), seen from both sides (a pylon
// face, a name over a canopy); draw(P) paints it in metres, x 0..w, y 0..y1-y0
export function board(group, x, z, y0, y1, w, yaw, ppm, draw, { alpha = false, within = 500, both = true } = {}) {
  const tex = paintTexture(w, 0, y1 - y0, ppm, draw, { alpha });
  const g = new THREE.PlaneGeometry(w, y1 - y0);
  const m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ map: tex, side: both ? THREE.DoubleSide : THREE.FrontSide, transparent: alpha, alphaTest: alpha ? 0.5 : 0 }));
  m.position.set(x, (y0 + y1) / 2, z); m.rotation.y = yaw; m.updateMatrix(); m.matrixAutoUpdate = false;
  m.userData.within = within;
  group.add(m);
  return m;
}

// The place: sites [{ name, at: [x, z], need: [[x, z]...], ppm, fronts, build(world, group, shadows) }], each built
// once when the car is within 420 m and its squares of the map are in.
export function createSites(scene, world, SITES, label, { shadows = true } = {}) {
  const built = SITES.map(() => false);
  return {
    info: () => ({ built: built.filter(Boolean).length }),
    // (every frame: by index and by the square of the distance, nothing made for a site that is far or built)
    update(car) {
      if (!car) return;
      for (let i = 0; i < SITES.length; i++) {
        if (built[i]) continue;
        const s = SITES[i], dx = car.x - s.at[0], dz = car.z - s.at[1], R = s.near || 420;
        if (dx * dx + dz * dz > R * R || !world.ready(...s.at) || !(s.need || []).every((q) => world.ready(...q))) continue;
        built[i] = true;
        const group = still(new THREE.Group());
        scene.add(group);
        if (s.fronts) skinHouses(world, group, s.fronts, { label: `${label} ${s.name}`, shadows, ppm: s.ppm || 12, far: s.ppm || 12 });
        if (s.build) jobs.add(function* () { yield* s.build(world, group, shadows); }, `${label} ${s.name}`);
      }
    },
  };
}

// dressed limestone: courses of blocks, each its own shade, pale joints (the church, the old walls)
export function ashlar(P, x0, y0, x1, y1, rgb, seed = 1, cw = 0.95, ch = 0.42) {
  let s = (seed * 9301 + 49297) % 233280;
  const r = () => (s = (s * 9301 + 49297) % 233280) / 233280;
  const css = (k) => `rgb(${Math.min(255, rgb[0] * k) | 0},${Math.min(255, rgb[1] * k) | 0},${Math.min(255, rgb[2] * k) | 0})`;
  P.r(x0, y0, x1, y1, css(0.86));
  for (let y = y0, row = 0; y < y1; y += ch, row++) {
    for (let x = x0 - (row % 2) * cw * 0.5 - r() * 0.2; x < x1; ) {
      const w = cw * (0.7 + r() * 0.7), a = Math.max(x0, x + 0.03), b = Math.min(x1, x + w);
      if (b > a) P.r(a, y + 0.03, b, Math.min(y1, y + ch), css(0.93 + r() * 0.14));
      x += w;
    }
  }
}
// a low stone wall along a line of map points: a box per stretch (limestone, a paler coping), solid to cars
export function stoneWall(K, world, pts, h = 1.0, t = 0.55, hex = 0xbdb6a6, cope = 0xd2ccbe, ground = (x, z) => world.heightAt(x, z)) {
  const solids = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], L = Math.hypot(bx - ax, bz - az), yaw = Math.atan2(-(bz - az), bx - ax);
    const n = Math.max(1, Math.round(L / 6));
    for (let k = 0; k < n; k++) {
      const x = ax + ((bx - ax) * (k + 0.5)) / n, z = az + ((bz - az) * (k + 0.5)) / n, g = ground(x, z);
      K.box(x, z, g - 0.3, g + h, L / n + 0.02, t, yaw, hex, hex);
      K.box(x, z, g + h, g + h + 0.1, L / n + 0.02, t + 0.12, yaw, cope, cope);
    }
    solids.push({ x: (ax + bx) / 2, z: (az + bz) / 2, yaw, hx: L / 2, hz: t / 2 });
  }
  world.addSolids(solids);
}
// a gate pillar: a square limestone post under a pointed zinc cap
export function pillar(K, world, x, z, h = 2.3, w = 0.85, hex = 0xc4bdad, cap = 0x9aa3a8) {
  const g = world.heightAt(x, z);
  K.box(x, z, g - 0.2, g + h, w, w, 0, hex, hex);
  K.box(x, z, g + h, g + h + 0.12, w + 0.16, w + 0.16, 0, 0xd2ccbe, 0xd2ccbe);
  const c = [[x - w / 2, z - w / 2], [x + w / 2, z - w / 2], [x + w / 2, z + w / 2], [x - w / 2, z + w / 2]];
  for (let k = 0; k < 4; k++) K.tri([c[k][0], g + h + 0.12, c[k][1]], [c[(k + 1) % 4][0], g + h + 0.12, c[(k + 1) % 4][1]], [x, g + h + 0.12 + w * 1.5, z], cap, k % 2 ? 0.85 : 1);
  world.addSolids([{ x, z, yaw: 0, hx: w / 2, hz: w / 2 }]);
}

// a round bar between two points [x, y, z] (a boiler, an axle, a chimney lying or standing), n sides, closed ends
export function cyl(K, p, q, r, hex, n = 10, r1 = r) {
  const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], l = Math.hypot(...d) || 1, u = d.map((v) => v / l);
  let a = Math.abs(u[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0];
  const s = [u[1] * a[2] - u[2] * a[1], u[2] * a[0] - u[0] * a[2], u[0] * a[1] - u[1] * a[0]], sl = Math.hypot(...s), S = s.map((v) => v / sl);
  const T = [u[1] * S[2] - u[2] * S[1], u[2] * S[0] - u[0] * S[2], u[0] * S[1] - u[1] * S[0]];
  const at = (o, rr, k) => { const c = Math.cos((k / n) * Math.PI * 2) * rr, t = Math.sin((k / n) * Math.PI * 2) * rr; return [o[0] + S[0] * c + T[0] * t, o[1] + S[1] * c + T[1] * t, o[2] + S[2] * c + T[2] * t]; };
  for (let k = 0; k < n; k++) {
    K.quad(at(p, r, k), at(p, r, k + 1), at(q, r1, k + 1), at(q, r1, k), hex, 0.8 + 0.2 * Math.abs(Math.cos((k / n) * Math.PI * 2 + 0.6)));
    K.tri(p, at(p, r, k + 1), at(p, r, k), hex, 0.75); K.tri(q, at(q, r1, k), at(q, r1, k + 1), hex, 0.9);
  }
}
// a spoked wheel: centre c [x, y, z], its axle along (ax, az) on the map, radius r, tread w
export function wheel(K, c, ax, az, r, w, rim, spoke, spokes = 10) {
  const l = Math.hypot(ax, az) || 1, A = [ax / l, 0, az / l], R = [-A[2], 0, A[0]];      // R: across the axle, level
  const pt = (a, rr, o) => [c[0] + R[0] * Math.cos(a) * rr + A[0] * o, c[1] + Math.sin(a) * rr, c[2] + R[2] * Math.cos(a) * rr + A[2] * o];
  const N = 14;
  for (let k = 0; k < N; k++) {
    const a = (k / N) * Math.PI * 2, b = ((k + 1) / N) * Math.PI * 2;
    K.quad(pt(a, r, -w / 2), pt(b, r, -w / 2), pt(b, r, w / 2), pt(a, r, w / 2), rim, 0.85 + 0.15 * Math.abs(Math.sin(a)));
    for (const o of [-w / 2, w / 2]) K.quad(pt(a, r, o), pt(b, r, o), pt(b, r * 0.86, o), pt(a, r * 0.86, o), rim, 0.95);
  }
  for (let k = 0; k < spokes; k++) { const a = (k / spokes) * Math.PI * 2; K.bar(pt(a, r * 0.12, 0), pt(a, r * 0.88, 0), Math.max(0.04, r * 0.07), spoke); }
  cyl(K, pt(0, 0, -w * 0.6), pt(0, 0, w * 0.6), r * 0.16, spoke, 8);
}
