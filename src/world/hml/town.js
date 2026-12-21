// Hämeenlinna's first façades by hand (21 Dec 2026, Martin: the city's façades should "closely resemble their real-world
// counterparts"): the town hall on the market square (Raatihuoneenkatu 15) and the railway station, painted onto the
// bake's own walls (src/world/houseskin.js skinHouses) from the source pack's annotations of its photographs
// (Hameenlinna/facade-seeds.json; the photographs themselves never in the build):
//  - the town hall's square face: seven principal bays at 0.08 .. 0.916 of the face, the outer two rectangular windows
//    with a round opening above, five arches between them, the middle one the tallest; a rusticated ground floor with
//    a central arched entrance and smaller openings either side; paired columns and a balcony at the middle bay, a deep
//    cornice; warm pale ochre with light trim and a grey base; its roof dark metal.
//  - the station: red brick with pale trim at the window arches, small round-headed windows, a much larger central
//    fanlight and a clock on the forecourt (south-west) face.
// Each house's walls are found by its base in its map square (looked up here, not written in by hand: a new bake moves
// it). Built when the car comes within 450 m.
import * as THREE from 'three';
import { skinHouses } from '../houseskin.js';
import { still } from '../../still.js';

const SITES = [
  { name: 'hml town hall', at: [2568.5, 949.6], r: 26, face: [[2577.3, 934.0], [2551.6, 943.7]], draw: 'hall' },
  // mid: the projecting middle on the forecourt side, a rounded front of short walls (read off the bake's walls)
  { name: 'hml station', at: [3278.0, 284.1], r: 60, draw: 'station', mid: [3278.4, 295.8] },
];
const keyOf = (x, z) => `${Math.floor((x + 800) / 640)}_${Math.floor((z + 800) / 640)}`;

// the base (the bake's key of a house in its square) of the upright walls nearest a point
function baseNear(world, secKey, x, z) {
  const [sx, sz] = secKey.split('_').map(Number);
  const s = world.sectors.get((sx + 512) * 4096 + (sz + 512));
  if (!s || !s.buildings || !s.buildings.nv) return null;
  const { nv, buf, offset } = s.buildings;
  const pq = new Int16Array(buf.slice(offset, offset + nv * 6)), kind = new Uint8Array(buf, offset + nv * 12, nv);
  const base = new Int16Array(buf.slice(offset + nv * 13, offset + nv * 15));
  let best = null, bd = 1e18;
  for (let t = 0; t < nv; t += 3) {
    if (kind[t] === 1) continue;
    const a = t * 3, tx = s.x0 + (pq[a] + pq[a + 3] + pq[a + 6]) * 0.05 / 3, tz = s.z0 + (pq[a + 2] + pq[a + 5] + pq[a + 8]) * 0.05 / 3;
    const d = (tx - x) ** 2 + (tz - z) ** 2;
    if (d < bd) { bd = d; best = base[t]; }
  }
  return bd < 30 * 30 ? best : null;
}

const OCHRE = [226, 196, 140], TRIM = '#f2ebdc', BASE = '#9c9890', GLASS = '#4f5d74';
// the town hall's square face, its bays where the annotations put them
function hallFace(P, W) {
  const L = W.len, top = W.eaves, g = Math.min(4.2, top * 0.3);
  P.r(0, P.y0, L, P.y1, `rgb(${OCHRE})`);
  P.weather(0, P.y0, L, top, 0.5, 7);
  // rusticated ground floor: grey base, ochre courses with deep joints
  P.r(0, P.y0, L, 0.7, BASE);
  for (let y = 0.7; y < g; y += 0.42) P.r(0, y, L, y + 0.05, 'rgba(110,86,52,0.55)');
  P.r(0, g, L, g + 0.28, TRIM);                                      // the belt over it
  const bays = [0.08, 0.216, 0.34, 0.5, 0.655, 0.78, 0.916].map((f) => f * L);
  const mid = bays[3];
  // the middle bay stands forward: lighter, paired columns either side, a balcony
  P.r(mid - 2.3, g, mid + 2.3, top, 'rgba(255,248,230,0.22)');
  for (const s of [-1, 1]) for (const o of [1.75, 2.15]) P.r(mid + s * o - 0.16, g + 0.3, mid + s * o + 0.16, top - 0.5, TRIM);
  // ground floor: the arched entrance in the middle, smaller openings at the other bays
  P.r(mid - 1.25, P.y0, mid + 1.25, g - 1.0, TRIM);
  P.arc(mid, g - 1.0, 1.25, TRIM, Math.PI, Math.PI * 2);
  P.r(mid - 1.0, P.y0, mid + 1.0, g - 1.0, '#4b3a30');
  P.arc(mid, g - 1.0, 1.0, '#4b3a30', Math.PI, Math.PI * 2);
  for (const x of bays) if (x !== mid) P.win(x - 0.55, 1.2, x + 0.55, g - 0.6, { glass: GLASS, frame: TRIM, surround: 0.12, sc: TRIM, bars: 1, rails: 1 });
  // the floors over it: the first with rectangles and round openings at the ends and arches between (the middle one the
  // tallest), any floor over that with plain rectangles under a little cornice each, a belt between floors
  const room = top - 0.9 - g, floors = Math.max(1, Math.round(room / 4.2)), fh = room / floors;
  const ya = g + 1.0, yb = Math.min(g + fh - 0.5, ya + 3.4);
  bays.forEach((x, k) => {
    if (k === 0 || k === 6) {
      P.win(x - 0.6, ya, x + 0.6, yb - 0.6, { glass: GLASS, frame: TRIM, surround: 0.14, sc: TRIM, bars: 1, rails: 1 });
      P.arc(x, yb + 0.25, 0.42, TRIM); P.arc(x, yb + 0.25, 0.3, GLASS);
    } else {
      const w = k === 3 ? 0.85 : 0.65, hi = k === 3 ? yb + 0.5 : yb;
      P.r(x - w - 0.14, ya - 0.1, x + w + 0.14, hi - w, TRIM); P.arc(x, hi - w, w + 0.14, TRIM, Math.PI, Math.PI * 2);
      P.r(x - w, ya, x + w, hi - w, GLASS); P.arc(x, hi - w, w, GLASS, Math.PI, Math.PI * 2);
      P.r(x - 0.04, ya, x + 0.04, hi - w * 0.4, TRIM);
    }
  });
  for (let f = 1; f < floors; f++) {
    const y0 = g + f * fh;
    P.r(0, y0 - 0.1, L, y0 + 0.12, TRIM);
    const y1 = y0 + 0.9, y2 = Math.min(y0 + fh - 0.9, y1 + 2.2);
    for (const x of bays) {
      const w = x === mid ? 0.7 : 0.55;
      P.win(x - w, y1, x + w, y2, { glass: GLASS, frame: TRIM, surround: 0.12, sc: TRIM, bars: 1, rails: 1 });
      P.r(x - w - 0.25, y2 + 0.12, x + w + 0.25, y2 + 0.3, TRIM);
    }
  }
  P.r(mid - 2.0, ya - 0.25, mid + 2.0, ya - 0.05, '#3a3a40');                  // the balcony's railing
  for (let x = mid - 1.9; x < mid + 1.9; x += 0.22) P.r(x, ya - 0.95, x + 0.05, ya - 0.25, '#3a3a40');
  P.r(mid - 2.1, ya - 1.05, mid + 2.1, ya - 0.95, TRIM);
  P.r(0, top - 0.75, L, top, TRIM); P.r(0, top - 0.85, L, top - 0.75, 'rgba(90,70,40,0.4)');      // the deep cornice
}
// the station's brick, its round-headed windows; the forecourt face's big fanlight and clock
function stationWall(P, W, forecourt) {
  const L = W.len, top = W.eaves;
  P.brick(0, P.y0, L, P.y1, [150, 62, 44], Math.round(W.mid[0]));
  P.weather(0, P.y0, L, top, 0.4, 3);
  P.r(0, P.y0, L, 0.55, '#8d8580');
  const n = Math.max(1, Math.round(L / 2.6)), mid = L / 2;
  for (let k = 0; k < n && !forecourt; k++) {
    const x = (k + 0.5) * L / n;
    for (const [ya, h] of [[1.0, 1.8], ...(top > 6 ? [[top - 2.4, 1.3]] : [])]) {
      if (ya + h + 0.6 > top) continue;
      const w = 0.5;
      P.r(x - w - 0.1, ya - 0.08, x + w + 0.1, ya + h, '#efe6d6'); P.arc(x, ya + h, w + 0.1, '#efe6d6', Math.PI, Math.PI * 2);
      P.r(x - w, ya, x + w, ya + h, GLASS); P.arc(x, ya + h, w, GLASS, Math.PI, Math.PI * 2);
      P.r(x - 0.03, ya, x + 0.03, ya + h + w * 0.8, '#efe6d6');
    }
  }
  if (forecourt) {
    // a short wall of the rounded middle: pale trim, one tall arched opening, the clock over the one facing the forecourt
    P.r(0, P.y0, L, P.y1, 'rgba(239,230,214,0.35)');
    const r = Math.min(L * 0.36, 1.6), yc = Math.min(top - r - 1.4, 4.0);
    P.r(mid - r - 0.15, 0, mid + r + 0.15, yc, '#efe6d6'); P.arc(mid, yc, r + 0.15, '#efe6d6', Math.PI, Math.PI * 2);
    P.r(mid - r, 0.0, mid + r, yc, GLASS); P.arc(mid, yc, r, GLASS, Math.PI, Math.PI * 2);
    for (let a = 1; a < 4; a++) { const t = Math.PI + a * Math.PI / 4; P.line(mid, yc, mid + Math.cos(t) * r, yc - Math.sin(t) * r, '#efe6d6', 0.06); }
    if (W.nx < -0.35 && W.nz > 0.35) {
      P.r(mid - r - 0.6, 2.3, mid + r + 0.6, 2.55, '#3d3a38');                       // the entrance canopy
      const yk = Math.min(top - 0.8, yc + r + 1.0); P.arc(mid, yk, 0.6, '#efe6d6'); P.arc(mid, yk, 0.5, '#f8f4ea');
      P.line(mid, yk, mid, yk + 0.36, '#222', 0.06); P.line(mid, yk, mid + 0.26, yk - 0.1, '#222', 0.06);
    }
  }
  P.r(0, top - 0.3, L, top, '#efe6d6');
}

export function createHmlTown(scene, world, { shadows = true } = {}) {
  const done = new Set();
  return {
    info: () => ({ built: [...done] }),
    update(car) {
      if (!car) return;
      for (const S of SITES) {
        if (done.has(S.name) || Math.hypot(car.x - S.at[0], car.z - S.at[1]) > 450 || !world.ready(...S.at)) continue;
        const sec = keyOf(...S.at), base = baseNear(world, sec, ...S.at);
        done.add(S.name);
        if (base === null) continue;
        const group = still(new THREE.Group());
        group.name = S.name;
        scene.add(group);
        let walls;
        if (S.draw === 'hall') {
          const [a, b] = S.face, fm = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
          walls = [{ near: fm, within: 8, only: (P, W) => hallFace(P, W) },
            { near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2 }];
        } else {
          // the short walls of the rounded middle on the forecourt (south-west) side, then all the rest
          walls = [{ near: S.mid, within: 3.2, only: (P, W) => stationWall(P, W, true) },
            { near: [0, 0], within: 1e9, skip: (W) => W.len < 1.2, only: (P, W) => stationWall(P, W, false) }];
        }
        const spec = S.draw === 'hall' ? { kind: 'plaster', wall: OCHRE, trim: TRIM, plinth: { h: 0.7, type: 'plaster', col: BASE }, win: { glass: GLASS, frame: TRIM, surround: 0.12, sc: TRIM }, storey: 3.6, weather: 0.5 } : {};
        skinHouses(world, group, [{ name: S.name, sec, base, at: S.at, r: S.r, spec, walls }], { label: S.name, shadows, ppm: 18, far: 12 });
      }
    },
  };
}
