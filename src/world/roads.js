// Painted road markings, generated from the road centrelines: a dashed centre line on wider streets,
// and on four-lane roads a solid centre line with dashed lane lines either side; edge lines where an area asks for them.
import * as THREE from 'three';
import { jobs } from '../jobs.js';

const DASH = 3, GAP = 6, WIDTH = 0.13;
const MAIN = new Set(['Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee']);

export function createRoadMarkings(world) {
  const S = world.meta.sector.size, G0 = world.meta.sector.grid0;
  const bySector = new Map();           // "sx_sz" -> [x1, z1, x2, z2, ...]
  const skip = world.vectors.markSkip;   // stretches that paint their own lines (src/race/emajoe.js)
  let keep = null;                      // a road's own filter while its lines are walked (noCentre)
  let ink = 1;                          // -1 while a yellow line is walked (a road's `yc`: Finland's centre lines), kept as a negative width
  const put = (x1, z1, x2, z2, w = WIDTH) => {
    w *= ink;
    if (skip && skip((x1 + x2) / 2, (z1 + z2) / 2, level)) return;
    if (keep && !keep((x1 + x2) / 2, (z1 + z2) / 2)) return;
    const k = `${Math.floor(((x1 + x2) / 2 - G0) / S)}_${Math.floor(((z1 + z2) / 2 - G0) / S)}`;
    if (sink) { if (k === sink.key) sink.a.push(x1, z1, x2, z2, level, w); return; }
    let a = bySector.get(k);
    if (!a) bySector.set(k, (a = []));
    a.push(x1, z1, x2, z2, level, w);
  };
  // (of a square's baked lines, those no place has its own in the stead of: only where that place says so, `markSkip.baked`)
  const left = (m) => { const out = []; for (let i = 0; i + 5 < m.length; i += 6) if (!skip((m[i] + m[i + 2]) / 2, (m[i + 1] + m[i + 3]) / 2, m[i + 4])) out.push(m[i], m[i + 1], m[i + 2], m[i + 3], m[i + 4], m[i + 5]); return out; };
  let sink = null;                      // { key, a }: a map square's own roads walked as it loads (see build below)
  let level = 0;                        // of the road being walked: 1 on a bridge, -1 in a tunnel

  // walk a polyline and emit strokes [from, to] (metres along it), shifted sideways by "side"
  function strokes(pts, side, on, off, skip) {
    let total = 0;
    const len = [];
    for (let i = 0; i < pts.length - 1; i++) { len.push(Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])); total += len[i]; }
    if (total < skip * 2 + on) return;
    const at = (d, out) => {
      let i = 0;
      while (i < len.length - 1 && d > len[i]) d -= len[i++];
      const t = len[i] ? d / len[i] : 0, a = pts[i], b = pts[i + 1];
      const dx = (b[0] - a[0]) / (len[i] || 1), dz = (b[1] - a[1]) / (len[i] || 1);
      out[0] = a[0] + (b[0] - a[0]) * t - dz * side;
      out[1] = a[1] + (b[1] - a[1]) * t + dx * side;
    };
    const p = [0, 0], q = [0, 0];
    for (let d = skip; d + on <= total - skip; d += on + off) {
      at(d, p); at(d + on, q);
      put(p[0], p[1], q[0], q[1]);
    }
  }

  // solid edge lines on roads that a hand-made area flags with "edges" (src/world/lounapaint.js), left out where
  // another road's carriageway joins or crosses
  const edged = world.vectors.roads.filter((r) => r.edges && r.pts.length > 1);
  if (edged.length) {
    const DRIVE = new Set([...MAIN, 'Tänav', 'Ramp või ühenduste', 'Muu tee']), CELL = 25, grid = new Map();
    for (const q of world.vectors.roads) {
      if (!DRIVE.has(q.type)) continue;
      for (let i = 0; i < q.pts.length - 1; i++) {
        const [ax, az] = q.pts[i], [bx, bz] = q.pts[i + 1], pad = q.w / 2 + 1;
        for (let cx = Math.floor((Math.min(ax, bx) - pad) / CELL); cx <= Math.floor((Math.max(ax, bx) + pad) / CELL); cx++) {
          for (let cz = Math.floor((Math.min(az, bz) - pad) / CELL); cz <= Math.floor((Math.max(az, bz) + pad) / CELL); cz++) {
            const k = cx * 100003 + cz;
            let a = grid.get(k);
            if (!a) grid.set(k, (a = []));
            a.push(q, i);
          }
        }
      }
    }
    // is (x, z) on another road's carriageway? Pieces of the same road running the same way do not count.
    const onOther = (r, x, z, ux, uz) => {
      const a = grid.get(Math.floor(x / CELL) * 100003 + Math.floor(z / CELL));
      if (!a) return false;
      for (let k = 0; k < a.length; k += 2) {
        const q = a[k], i = a[k + 1];
        if (q === r) continue;
        const [ax, az] = q.pts[i], [bx, bz] = q.pts[i + 1], dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz;
        if (!l2) continue;
        const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2));
        if (Math.hypot(ax + dx * t - x, az + dz * t - z) >= q.w / 2 + 0.2) continue;
        if (q.name === r.name && Math.abs(q.w - r.w) < 0.05 && Math.abs((dx * ux + dz * uz) / Math.sqrt(l2)) > 0.9) continue;
        return true;
      }
      return false;
    };
    for (const r of edged) {
      level = r.e || 0;
      const off = r.w / 2 - (r.edgeIn ?? 0.45);
      // (edgeDash [on, off]: a broken edge line, as on the roads through Pirita's woods, src/world/tln/pirita.js;
      // the dashes run on from one piece of the road to the next)
      const [on, gap] = r.edgeDash || [0, 0];
      let walked = 0;
      for (let i = 0; i < r.pts.length - 1; i++) {
        const [ax, az] = r.pts[i], [bx, bz] = r.pts[i + 1], l = Math.hypot(bx - ax, bz - az);
        if (l < 0.05) continue;
        const ux = (bx - ax) / l, uz = (bz - az) / l, n = Math.max(1, Math.round(l / 4));
        const pieces = [];
        if (on) {
          for (let d = Math.ceil(walked / (on + gap)) * (on + gap) - walked - (on + gap); d < l; d += on + gap) {
            const t0 = Math.max(0, d), t1 = Math.min(l, d + on);
            if (t1 - t0 > 0.3) pieces.push([t0, t1]);
          }
        } else for (let j = 0; j < n; j++) pieces.push([l * j / n, l * (j + 1) / n]);
        walked += l;
        for (const [t0, t1] of pieces) {
          const tm = (t0 + t1) / 2;
          for (const side of [off, -off]) {
            const mx = ax + ux * tm - uz * side, mz = az + uz * tm + ux * side;
            if (onOther(r, mx, mz, ux, uz)) continue;
            if (r.edgeKeep && !r.edgeKeep(mx, mz)) continue;
            put(ax + ux * t0 - uz * side, az + uz * t0 + ux * side, ax + ux * t1 - uz * side, az + uz * t1 + ux * side);
          }
        }
      }
    }
  }

  // the usual lines of one road: a dashed centre line, or on four lanes a solid one with dashed lane lines either side
  function markRoad(r) {
    const main = MAIN.has(r.type);
    if (!main && r.type !== 'Tänav') return;
    if (r.nomark) return;                               // the real road has no lines here (src/world/lounapaint.js)
    if (r.s === 2 || r.s === 3) return;                 // gravel and dirt carry no paint
    if (r.w < (main ? 5.5 : 6.4) || r.pts.length < 2) return;
    level = r.e || 0;
    const only = r.markKeep || null;                      // its lines only where this says so: a hand-painted stretch takes over part of the road (src/world/raadistart.js)
    if (r.w >= 11.5) {
      keep = r.noCentre ? (x, z) => !r.noCentre(x, z) && (!only || only(x, z)) : only;  // a painted island instead (src/world/turupaint.js)
      if (r.yc) ink = -1;
      strokes(r.pts, 0, 4.5, 0, 10);                       // solid centre
      ink = 1;
      keep = only;
      strokes(r.pts, r.w / 4, DASH, GAP, 12);
      strokes(r.pts, -r.w / 4, DASH, GAP, 12);
    } else {
      keep = only;
      const [on, off] = r.dash || [DASH, GAP];             // dash: the road's own pattern (3 m and 9 m through Pirita's woods)
      if (r.yc && !r.mark) ink = -1;                      // yc: the line between opposing traffic is yellow (Finland, tools/fin/bake.py)
      strokes(r.pts, r.mark || 0, on, off, 9);            // mark: a lane line moved off the centre
      ink = 1;
    }
    keep = null;
  }
  for (const r of world.vectors.roads) markRoad(r);

  // lines an area draws itself, such as hatched islands: [x1, z1, x2, z2, ...] on the ground
  const extra = world.vectors.extraLines;
  if (extra) { level = 0; for (let i = 0; i + 3 < extra.length; i += 4) put(extra[i], extra[i + 1], extra[i + 2], extra[i + 3]); }
  // and any width on any level, [x1, z1, x2, z2, width, level, ...]: lines a place draws along its own roads, stop
  // lines, give-way lines (src/world/tln/pirita.js; level 1 on a bridge)
  const bars = world.vectors.extraBars;
  if (bars) for (let i = 0; i + 5 < bars.length; i += 6) { level = bars[i + 5]; put(bars[i], bars[i + 1], bars[i + 2], bars[i + 3], bars[i + 4]); }
  level = 0;
  for (const [k, a] of bySector) bySector.set(k, Float32Array.from(a));        // (kept for as long as the page: 4 bytes a number, not 8 and room to grow)

  const mat = new THREE.MeshLambertMaterial({ color: 0xdedbe6, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  // the yellow of a Finnish centre line, softened to the pastel world (the same kind of material: no program more)
  let matY = null;
  const yellow = () => (matY ||= new THREE.MeshLambertMaterial({ color: 0xe6cf78, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));

  // a square's lines, all of them: x1, z1, x2, z2, level, width (a yellow one's under 0), or null
  const linesOf = (sector) => {
    const key = `${sector.sx}_${sector.sz}`;
    let a = bySector.get(key);
    // a map square that brought its own roads (src/world/data.js, sv files): each road is in every square it crosses,
    // whole, so it is walked from its own start and only the strokes whose middle falls in this square are kept
    const own = sector.vec && sector.vec.roads;
    if (own && own.length) {
      sink = { key, a: a ? Array.from(a) : [] };
      for (const r of own) { level = r.e || 0; markRoad(r); }
      a = sink.a.length ? sink.a : null;
      sink = null; level = 0;
    }
    const baked = sector.vec && sector.vec.marks && (skip && skip.baked ? left(sector.vec.marks) : sector.vec.marks);  // lines baked for it
    if (baked && baked.length) a = a ? [...a, ...baked] : baked;
    const bm = sector.bm && sector.bm.marks;               // (Helsinki's zebras and stop lines, tools/hel/furniture.py: centimetres from the square's corner)
    if (bm && bm.length) {
      const had = a ? a.length : 0, m = bm.length / 5; let b = new Float32Array(m * 6);
      for (let i = 0, k = 0, j = 0; i < m; i++, k += 6, j += 5) {
        b[k] = sector.x0 + bm[j] / 100; b[k + 1] = sector.z0 + bm[j + 1] / 100; b[k + 2] = sector.x0 + bm[j + 2] / 100; b[k + 3] = sector.z0 + bm[j + 3] / 100; b[k + 5] = bm[j + 4] / 100;
      }
      if (skip && skip.baked) b = left(b);
      if (had) { const all = new Float32Array(had + b.length); all.set(a); all.set(b, had); a = all; } else a = b;
    }
    return a && a.length ? a : null;
  };
  // (clamped: a line stays on its sector's height grid)
  const topIn = (sector) => { const cl = (v, lo) => Math.min(Math.max(v, lo + 0.01), lo + S - 0.01); return (x, z, lv) => world.topAt(cl(x, sector.x0), cl(z, sector.z0), lv); };

  // build(sector) -> mesh or null
  const build = (sector, a = linesOf(sector)) => {
    if (!a) return null;
    const n = a.length / 6, top = topIn(sector);
    const pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), idx = new Uint32Array(n * 6);
    // white lines first, then the yellow ones (a negative width), each a group of the one piece
    let nw = 0;
    for (let i = 0; i < n; i++) if (a[i * 6 + 5] > 0) nw++;
    let iw = 0, iy = nw;
    for (let j = 0; j < n; j++) {
      const yl = a[j * 6 + 5] < 0, i = yl ? iy++ : iw++;
      const x1 = a[j * 6], z1 = a[j * 6 + 1], x2 = a[j * 6 + 2], z2 = a[j * 6 + 3], lv = a[j * 6 + 4], w = Math.abs(a[j * 6 + 5]);
      const l = Math.hypot(x2 - x1, z2 - z1) || 1, nx = -(z2 - z1) / l * w / 2, nz = (x2 - x1) / l * w / 2;
      const y1 = top(x1, z1, lv) + 0.06, y2 = top(x2, z2, lv) + 0.06;
      pos.set([x1 - nx, y1, z1 - nz, x1 + nx, y1, z1 + nz, x2 - nx, y2, z2 - nz, x2 + nx, y2, z2 + nz], i * 12);
      for (let k = 0; k < 4; k++) nor[i * 12 + k * 3 + 1] = 1;
      idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3], i * 6);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    let mesh;
    if (nw < n) {
      geo.addGroup(0, nw * 6, 0); geo.addGroup(nw * 6, (n - nw) * 6, 1);
      mesh = new THREE.Mesh(geo, [mat, yellow()]);
    } else mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    return mesh;
  };
  // (where a city's streets are worn, src/world/roadwear.js, the lines are rubbed thin under the wheels: src/world/wear/paint.js)
  build.steps = function* (sector) {
    const a = linesOf(sector);
    return a && sector.wear && world.wornLines ? yield* world.wornLines(sector, a, topIn(sector), () => jobs.late()) : build(sector, a);
  };
  return build;
}
