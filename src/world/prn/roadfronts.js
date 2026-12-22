// House fronts along Pärnu's main roads and the centre's streets (Martin, 5-6 Dec 2026: "work on the facades of the houses
// on the main bigger roads", "drive more of the main city center roads and add even more facades where missing").
// public/data/prn/fronts.json (tools/prn/roadfronts.py) lists every map block with walls facing such a road; only those
// walls are painted, in the block's surveyed colour: plinth, framed windows fitted to the storeys, a door, a shop
// street's glass ground floor, board houses' boards, brick where the survey saw brick. Blocks a hand-made place paints
// are not in the list. The town is cut in 192 m cells; a cell's fronts are painted (through skinHouses, a wall at a time
// in the work queue, 9 px a metre) when the car comes within 300 m of it. Rapla's town uses the same with its own list
// (tools/rpl/roadfronts.py, 12 Dec 2026).
import * as THREE from 'three';
import { still } from '../../still.js';
import { skinHouses, paintWall, skinned } from '../houseskin.js';
import { softHex } from '../pastel.js';
import { DATA } from '../../city.js';

const CELL = 192, NEAR = 300, PPM = 9;
const rgb = (hex) => [(hex >> 16) & 255, (hex >> 8) & 255, hex & 255];
const lift = (c, k) => c.map((v) => Math.round(v + (255 - v) * k));
const css = (c) => `rgb(${c[0]},${c[1]},${c[2]})`;

// the storeys between the plinth (or the shop floor) and the eaves
function storeys(W, from, st = 3.0, wh = 1.5) {
  const room = W.eaves - from - 0.3;
  const nf = Math.max(0, Math.min(9, Math.round(room / st)));
  if (!nf) return [];
  const sh = room / nf, h = Math.min(wh, sh - 1.1);
  return h < 0.5 ? [] : Array.from({ length: nf }, (_, k) => ({ sill: from + k * sh + Math.max(0.6, (sh - h) * 0.5), h }));
}

function front(P, W, spec) {
  const len = W.len, raised = W.foot > 1.6, sd = spec.seed;
  if (spec.style === 1 && !raised && W.eaves > 5.5) {          // a shop street: glass ground floor, a fascia, rooms above
    paintWall(P, W, spec, {
      floors: storeys(W, 3.8), noAttic: false,
      draw(Q) {
        const m = Math.max(1, Math.round(len / 4.2));
        Q.r(0, 0.35, len, 3.5, spec.fascia);
        for (let k = 0; k < m; k++) {
          const a = (k * len) / m + 0.35, b = ((k + 1) * len) / m - 0.35;
          if (b - a < 1.2) continue;
          if ((k + sd) % 4 === 1) Q.door(a + (b - a) / 2 - 0.6, a + (b - a) / 2 + 0.6, 2.4, '#3b4650', { frame: '#d9d7d0', panels: 1, light: 2.0 });
          else {                            // a shop window: light glass with the sky in its top, a dark frame, a mullion or two
            Q.r(a - 0.08, 0.47, b + 0.08, 2.83, '#3f454c');
            Q.grad(a, 0.55, b, 2.75, '#a9bccb', '#55687a');
            Q.r(a, 0.55, b, 0.95, '#6b6257');
            Q.relief?.shops.push({ x0: a, x1: b, y0: 0.55, y1: 2.75, bars: Math.max(1, Math.round((b - a) / 1.6)) - 1, awning: sd % 4 === 2 ? sd % 3 : undefined });
            for (let j = 1, q = Math.max(1, Math.round((b - a) / 1.6)); j < q; j++) { const x = a + ((b - a) * j) / q; Q.r(x - 0.04, 0.55, x + 0.04, 2.75, '#3f454c'); }
          }
        }
        Q.r(0, 2.95, len, 3.5, '#4c5157');
      },
    });
    return;
  }
  const doors = [];
  if (!raised && len > 5.5) doors.push(spec.style === 2 ? { x: (sd % 2 ? len - 1.7 : 1.7), w: 0.95, h: 2.1, col: spec.door } : { x: len * (0.42 + (sd % 3) * 0.08), w: 1.3, h: 2.3, col: spec.door, panels: 2, light: 0.5 });
  paintWall(P, W, spec, { doors, floors: storeys(W, raised ? W.foot : spec.plinth.h, spec.style === 2 ? 2.8 : 3.0, spec.style === 2 ? 1.35 : 1.5) });
}

function specOf(h, i) {
  const [, , , , , col, eaves, style] = h;
  const c = rgb(softHex(col)), trim = lift(c, 0.55);
  const spec = { generic: true, style, seed: i % 97, wall: c, trim: css(trim), door: ['#5d4a3f', '#3f4a55', '#6a5a4a', '#4a5a50'][i % 4], lit: 0.12,
    plinth: { h: 0.55, type: 'plaster', col: '#9a989b' }, attic: { w: 0.8, h: 1.0 }, weather: 0.06 };
  if (style === 2) Object.assign(spec, { kind: 'wood', pitch: 0.14, upright: i % 3 === 0, corners: 0.15, win: { w: 0.9, pitch: 2.3, T: true, surround: 0.1, sc: css(trim), frame: '#f4f1ea', glass: '#56647c', sill: 0.06 } });
  else if (style === 3) Object.assign(spec, { kind: 'brick', win: { w: 1.1, pitch: 2.6, T: true, frame: '#ece8e0', glass: '#55657a', sill: 0.08 } });
  else Object.assign(spec, { kind: 'smooth', corners: eaves > 10 ? false : 0.18, belts: eaves > 7 ? [3.2] : [], win: { w: eaves > 12 ? 1.4 : 1.1, pitch: eaves > 12 ? 3.0 : 2.6, T: eaves <= 12, bars: 1, surround: eaves > 12 ? 0 : 0.1, sc: css(trim), frame: '#f2efe8', glass: '#55657a', sill: 0.07 } });
  if (style === 1) spec.fascia = css(lift(c, 0.2));
  return spec;
}

export function createRoadFronts(scene, world, { shadows = true, label = 'prn road fronts' } = {}) {
  let cells = null, painted = 0;
  fetch(`${DATA}fronts.json`).then((r) => (r.ok ? r.json() : null)).catch(() => null).then((d) => {
    const m = new Map();
    (d?.h || []).forEach((h, i) => {
      const [sec, base, x, z, r, , , , fr] = h, key = Math.floor(x / CELL) * 4096 + Math.floor(z / CELL);
      const ws = fr.map(([mx, mz, nx, nz]) => [mx, mz, nx / 100, nz / 100]);
      const H = { name: `${sec} ${base}`, sec, base, at: [x, z], r, spec: specOf(h, i),
        walls: [{ near: [0, 0], within: 1e9, skip: (W) => !ws.some((f) => Math.abs(f[0] - W.mid[0]) < 2.5 && Math.abs(f[1] - W.mid[1]) < 2.5 && f[2] * W.nx + f[3] * W.nz > 0.95), only: front }] };
      let c = m.get(key);
      if (!c) m.set(key, (c = { x: (Math.floor(x / CELL) + 0.5) * CELL, z: (Math.floor(z / CELL) + 0.5) * CELL, houses: [], built: false }));
      c.houses.push(H);
    });
    cells = [...m.values()];
  });
  return {
    info: () => ({ cells: cells?.length || 0, painted }),
    update(car) {
      if (!car || !cells) return;
      for (const c of cells) {
        if (c.built || Math.hypot(car.x - c.x, car.z - c.z) > NEAR || !c.houses.every((H) => world.ready(...H.at))) continue;
        c.built = true; painted++;
        const group = still(new THREE.Group());
        scene.add(group);
        const n0 = skinned.length;
        skinHouses(world, group, c.houses, { label, shadows, ppm: PPM, far: PPM });
        skinned.length = n0;              // (a store keeps its brand kit: these fronts never cover a store, see roadfronts.py)
      }
    },
  };
}
