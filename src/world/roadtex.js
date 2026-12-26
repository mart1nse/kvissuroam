// Per-sector road textures, painted from the road centre lines and paved-area outlines instead of
// the 1 m surface grid, so that road edges are as straight as the roads are.
//   cover: R hard paving (asphalt, stone), G streets that have a kerb, B gravel and dirt roads
//   tone:  R brightness and G warmth of the road in the aerial photo, B stone paving (setts); on a street's tarmac B and R's last
//          two bits say which way it runs (MENDS below), or which years it is of (YEARS below), or that it is one even shade (EVEN below)
// A gravel road up to RUTTED wide is painted in B as a slope across it, 1 on the centre line, 0.5 at the
// edge, falling on for a little way outside it: the shader reads from it how far from the middle a point is
// and lays wheel tracks there (one pair on a road one car wide, a fainter pair in each lane on a wider one).
// Its width is written in the tone's B (2 x metres, below the values that mean setts).
import * as THREE from 'three';
import { BORN_NEW, CITY, EE_MORE, HEL, HML, RAPLA, RIGA } from '../city.js';
import { parts } from '../cities/parts.js';
import { isFlat, ringBox, ringPath } from './rings.js';
import { Strokes, outline, roadLine } from './strokes.js';
import { KINDS, LAID, settKind, settWay, squareCode } from './settkinds.js';
import { OTHER, LOOSE, EARTH, STONES, HANDS, FLOOR } from './tln/coverfile.js';

const KERBED = new Set(['Tänav', 'Põhimaantee', 'Tugimaantee', 'Kõrvalmaantee', 'Ramp või ühenduste']);
// (Hämeenlinna's kerbs are stones of their own, on the streets that have one: src/world/hml/walks.js; `?walks=0` painted)
export const PAINTED = !HML || /[?&]walks=0/.test(typeof location === 'undefined' ? '' : location.search);
const STREET = new Set([...KERBED, 'Muu tee']);    // (the roads a base map's carriageways stand for)
// (a street with the painted kerb along its edge: green laid with its tarmac, and the line where that green ends)
// (`bareStreet`, src/world/wear/bare.js: where the edges of tarmac are broken in Estonia's cities, none is painted)
const greenKerb = (r) => PAINTED && KERBED.has(r.type) && r.w >= 4.5 && !r.noKerb && !(EE_MORE && parts[CITY]?.bareStreet?.(r));
// The ground up to a measured kerb line's stones (Tartu's, Pärnu's; src/world/hml/walks.js): the tarmac brought to the stone where
// the map's is short of it, and the green of the street beside it too, so that its painted kerb lies under the stone and
// not a second time out on the tarmac. How far that green is out from each point, square to the stone, is looked for; none
// within 7 m (a yard's way in, a car park) and only tarmac is laid there.
const OUT = [0.2, 0.9, 1.6, 2.4, 3.2, 4.2, 5.4, 7];
const inStreet = (x, z, roads, boxes) => {
  for (const r of roads) {
    const h = r.w / 2, b = boxes.get(r), P = r.pts;
    if (x < b[0] - h || x > b[2] + h || z < b[1] - h || z > b[3] + h) continue;
    for (let i = 1; i < P.length; i++) {
      const ax = P[i - 1][0], az = P[i - 1][1], dx = P[i][0] - ax, dz = P[i][1] - az;
      const u = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))), ex = ax + dx * u - x, ez = az + dz * u - z;
      if (ex * ex + ez * ez < h * h) return true;
    }
  }
  return false;
};
function toTheStone(ctx, L, i, roads, boxes) {
  const { x, z, mx, mz, m } = L, a = L.from[i], n = L.from[i + 1] - a, out = [];
  for (let j = a; j < a + n; j++) {
    let d = 0;
    for (const o of OUT) if (inStreet(x[j] - mx[j] * m * o, z[j] - mz[j] * m * o, roads, boxes)) { d = Math.max(1.6, o + 0.8); break; }
    out.push(d);
  }
  const strip = (from, to, far) => {
    ctx.beginPath();
    for (let j = from; j <= to; j++) ctx.lineTo(x[a + j] + mx[a + j] * m * 0.65, z[a + j] + mz[a + j] * m * 0.65);
    for (let j = to; j >= from; j--) ctx.lineTo(x[a + j] - mx[a + j] * m * far(j), z[a + j] - mz[a + j] * m * far(j));
    ctx.closePath();
    ctx.fill();
  };
  ctx.fillStyle = '#f00';
  strip(0, n - 1, (j) => out[j] || 2.6);
  ctx.fillStyle = '#ff0';
  for (let j = 0; j < n; j++) {
    if (!out[j]) continue;
    const from = j;
    while (j + 1 < n && out[j + 1]) j++;
    if (j > from) strip(from, j, (k) => out[k]);
  }
}
const TONE0 = RIGA ? [150, 138] : [183, 136];     // a typical street in the photo (Tartu's; Riga's is darker, so its yards were paler than its streets): brightness, 128 + (red - blue)
const DIRT_TONE = 8;                         // tone red on a bare earth road (anything paved is far brighter)
const PAVER_TONE = 60;                       // tone red of a yard laid in paving stones (with the setts' blue, TLN_STONE in terrain.js)
const LAWN = '#001400', LAWN_BY_HAND = '#000c00';      // cover where the city's map has green (terrain.js reads it as lawn; no street's green is under 0.3), and
                                             // where that is a hand-made place's, whose own paving stays
// (what lies under a bridge, carried across from both its sides: tools/hel/under.py, kinds of its own in the same file)
const BELOW = { 8: '#000', 9: '#00f', 13: '#ff4c00', 14: LAWN };
// (Helsinki's stone paths and forecourts lie beside its streets' own pavements: hard ground, or their stones never showed)
const UNDER = { [OTHER]: '#000', [HANDS]: LAWN_BY_HAND, [FLOOR]: '#ff4c00', ...(HEL ? { [STONES]: '#ff4c00' } : {}) };
// The way a street of tarmac runs, for the mended patches the ground's program lays along it (Martin, 24 Dec 2026, of patches lying
// across a road in zigzags: "regarding such squarey patches in tarmac"; terrain.js, `mend`): half a turn in 48 steps, the quarter of
// a step in the last two bits of the tone's red, the rest in its blue as 1 to 12, or 13 to 24 where its stones are small (EVEN below),
// which is nothing to whatever else reads it on tarmac (hand-laid begins at 38, setts at 100). The program reads it at one texel, not between two. Finland has no such patches; `?mends=0` none.
const MENDS = !HML && !HEL && !(typeof location !== 'undefined' && /[?&]mends=0/.test(location.search));
const mended = (r) => MENDS && !r.s && !r.tone && !r.e && r.w >= 4 && STREET.has(r.type);
// Streets are laid in different years (Martin, 24 Dec 2026: "in some parts the tarmac is a bit fresher and darker. bring perhaps some
// variety into the tarmac colors"): one street in five was laid anew not long ago, near black, one in six is old and worn pale, whole
// from one junction to the next, a street's neighbouring pieces mostly alike; and on every third piece a stretch of 12 to 50 m, of the whole
// width or one lane, was opened and laid again. In the tone, over the photo's own: red how light, green how warm, blue `NEW` or
// `OLD`, which the ground's program knows as tarmac with a tone of its own (terrain.js, `own`: 38 to 87; 60 to 80 freshly laid, 44 old
// and worn). `?years=0` without. A place that knows better paints its own with `toneOver`, over this.
const NEW = 68, OLD = 44;
const YEARS = !(typeof location !== 'undefined' && /[?&](years|grit)=0/.test(location.search));
const chance = (a, b, c) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263) ^ Math.imul(c | 0, 1274126177); h = Math.imul(h ^ (h >>> 13), 1103515245); h = Math.imul(h ^ (h >>> 16), 2246822519); return ((h ^ (h >>> 15)) >>> 0) / 4294967296; };
const nameSum = (s) => { let h = 7; for (let i = 0; i < s.length; i++) h = Math.imul(h, 31) + s.charCodeAt(i) | 0; return h; };
const fresh = (u) => `rgb(${Math.round(98 + 26 * u)},${Math.round(121 + 6 * u)},${NEW})`, worn = (u) => `rgb(${Math.round((RIGA ? 132 : 198) + 16 * u)},${Math.round(135 + 9 * u)},${OLD})`;
// (tarmac streets of the map's own, no bridge, nothing with a tone somebody gave it)
const dated = (r) => YEARS && !r.s && !r.tone && !r.e && r.w >= 4 && STREET.has(r.type);
// And some parts of a city are laid alike (the same day, of those: "Perhaps in some cases make the color more unified in some city
// parts. A bit less patchiness on some streets. Also try a bit smaller stone size in some cases?"). What made a street patchy was
// the photo itself: each piece of it from one junction to the next has the mean of its own few dots, the shade of trees and
// parked cars with it, a sixth apart from its neighbours'. So: in about half of the city, in parts of some 600 m (`broad`), nearly every
// street is one even shade that only drifts over the kilometres, and one in six is new; elsewhere three streets in ten are even by
// their name, end to end, and the rest keep their years and stretches, the photo's shades drawn half way together. The ground's
// program leaves its own ages, wear, cracks and mended patches off an even street but for a little.
// And small stones, two thirds of the others: on most streets of one lane each way, on a few of the wide ones, on all that is newly laid
// and on Rapla's kart track. In the tone's blue: 25 small stones, 28 even and small, 34 even. `?evenroads=0` without all of it.
const EVEN = YEARS && !(typeof location !== 'undefined' && /[?&]evenroads=0/.test(location.search));
const broad = (x, z, m, s) => {
  const i = Math.floor(x / m), j = Math.floor(z / m), u = x / m - i, v = z / m - j, a = u * u * (3 - 2 * u), b = v * v * (3 - 2 * v);
  const p = chance(i, j, s) * (1 - a) + chance(i + 1, j, s) * a, q = chance(i, j + 1, s) * (1 - a) + chance(i + 1, j + 1, s) * a;
  return p + (q - p) * b;
};
const RUTTED = 8.6;                          // gravel roads up to this wide (ETAK) get wheel tracks (one car wide: up to 4.6)

// gravel roads that keep no painted wheel tracks of their own (the Raadi rally stage lays its own along the racing line)
let unrutted = () => false;
export function setUnrutted(fn) { unrutted = fn; }

export function createRoadPainter(world, size) {
  const S = world.meta.sector.size, G0 = world.meta.sector.grid0;
  const bySector = new Map();
  const add = (kind, item, x0, z0, x1, z1) => {
    const m = 12;
    for (let sz = Math.floor((z0 - m - G0) / S); sz <= Math.floor((z1 + m - G0) / S); sz++) {
      for (let sx = Math.floor((x0 - m - G0) / S); sx <= Math.floor((x1 + m - G0) / S); sx++) {
        const k = `${sx}_${sz}`;
        let e = bySector.get(k);
        if (!e) bySector.set(k, (e = { roads: [], areas: [], over: [], tone: [], spans: [] }));
        e[kind].push(item);
      }
    }
  };
  const boxes = new WeakMap();
  const box = ringBox;
  // (Riga: what runs on a bridge is on its top alone, and the ground under it is painted as any other, by the outlines of what lies there: tools/riga/underdecks.py)
  for (const r of world.vectors.roads) if (r.pts.length > 1 && r.s !== 4 && !(RIGA && r.e === 1)) add('roads', r, ...box(r.pts));
  for (const a of world.vectors.areas || []) if (a.t !== 4) add('areas', a, ...box(a.outer));
  // hand-made places that set the cover themselves, painted over everything else (src/race/lai.js)
  for (const a of world.vectors.overPaint || []) add('over', a, ...box(a.outer));
  // hand-made road tones, painted over the photo's (src/race/jakobilai.js): { outer, tone: 'rgb(lum, warm, 0)' }
  for (const a of world.vectors.toneOver || []) add('tone', a, ...box(a.outer));
  // spans over land (tools/bake/under_decks.py): the ground under them is land, the road on top is not painted
  // there (their tops are drawn as asphalt of their own, src/world/terrain.js); the roads under them are
  for (const d of world.decks || []) {
    if (!d.land || RIGA) continue;
    const L = [], R = [];
    for (let i = 0; i < d.pts.length; i++) {
      const P = d.pts, a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, P.length - 1)];
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, hw = (d.ws ? d.ws[i] : d.hw) + 0.5;
      L.push([P[i][0] - (dz / l) * hw, P[i][1] + (dx / l) * hw]);
      R.push([P[i][0] + (dz / l) * hw, P[i][1] - (dx / l) * hw]);
    }
    // (ends: metres at each end that stand on the slope behind an abutment. The road's paint goes on under them, or its edge's
    // spilt sand and grass lay in a pale band across the tarmac where the deck begins: src/world/hml/ahvenisto.js)
    if (d.ends) for (const Q of [L, R]) for (const [i, j] of [[0, 1], [Q.length - 1, Q.length - 2]]) { const l = Math.hypot(Q[j][0] - Q[i][0], Q[j][1] - Q[i][1]) || 1, f = d.ends / l; Q[i] = [Q[i][0] + (Q[j][0] - Q[i][0]) * f, Q[i][1] + (Q[j][1] - Q[i][1]) * f]; }
    const outer = [...L, ...R.reverse()];
    const bx = box(outer);
    add('spans', { outer, bx }, ...bx);
  }
  for (const e of bySector.values()) e.roads.sort((p, q) => p.w - q.w);         // wide roads are painted last

  const toneOf = (c, stone) => {
    if (!c) return `rgb(${RIGA && !stone ? 100 : TONE0[0]},${TONE0[1]},${stone ? 255 : 0})`;
    let lum = Math.round((c[0] + c[1] + c[2]) / 3);
    if (RIGA && !stone) lum = Math.round(Math.max(88, Math.min(116, 100 + 0.3 * (lum - 150))));       // (car parks and yards as dark as its streets: they stood near white in the sun)
    const warm = Math.max(0, Math.min(255, 128 + (c[0] - c[2])));
    return `rgb(${lum},${warm},${stone ? 255 : 0})`;
  };
  const flat = (pts) => { const a = new Float32Array(pts.length * 2); for (let i = 0; i < pts.length; i++) { a[i * 2] = pts[i][0]; a[i * 2 + 1] = pts[i][1]; } return a; };
  // (a street that ends at a wall, a tunnel's front in tools/hel/tunnels.py, ends straight across, not in half a disc)
  const stroke = (ctx, r) => { line(ctx, r.pts); if (r.butt) ctx.lineCap = 'butt'; ctx.stroke(); if (r.butt) ctx.lineCap = 'round'; };
  const line = (ctx, pts) => { if (ctx.road) ctx.road(pts); else roadLine(ctx, flat(pts), 0, pts.length); };
  // (an outline kept as one list of numbers, whole: strokes.js; one of points, a hand-made place's, a point at a time)
  const path = (ctx, r) => { if (ctx.outline && isFlat(r)) ctx.outline(r, 1, 0, 0); else ringPath(ctx, r); };
  const scaled = (ctx, q, k, x0, z0) => { if (ctx.outline) ctx.outline(q, k, x0, z0); else outline(ctx, q, 0, q.length >> 1, k, x0, z0); };
  const shape = (ctx, a, s) => { ctx.beginPath(); for (const q of a.rings) scaled(ctx, q, 0.1, s.x0, s.z0); };      // (a shape of coverfile.js)
  const ring = (ctx, a) => {
    ctx.beginPath();
    path(ctx, a.outer);
    if (a.holes) for (const r of a.holes) path(ctx, r);
  };
  const page = (n, s) => {
    const cv = document.createElement('canvas');
    cv.width = cv.height = n;
    const ctx = cv.getContext('2d', { willReadFrequently: true });
    const k = n / S;
    ctx.setTransform(k, 0, 0, k, -s.x0 * k, -s.z0 * k);
    ctx.lineCap = ctx.lineJoin = 'round';
    return [cv, ctx];
  };
  const texture = (cv, mips) => {
    const t = new THREE.CanvasTexture(cv);
    t.flipY = false;
    t.generateMipmaps = mips;
    t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
    t.magFilter = THREE.LinearFilter;
    return t;
  };

  // Setts laid in rows across the street (Tallinn behind ?fin=1, TLN_STONE in terrain.js): the way a street runs in the
  // tone's green, which says the photo's warmth on tarmac, half a turn over its 255 steps
  const laidTone = (dx, dz) => `rgb(${TONE0[0]},${Math.round(((Math.atan2(dz, dx) / Math.PI + 1) % 1) * 255)},255)`;
  // (and where no two streets of stone are alike, settkinds.js: which kind in the blue, and in the red how far a point is from the street's middle,
  // -7 to 7 m, which is what the ground's program lays the wheels' tracks by)
  const middleTone = (ctx, ax, az, bx, bz, code, g) => {
    const a = g / 255 * Math.PI, l = Math.hypot(bx - ax, bz - az) || 1, k = Math.sin(a) * (bz - az) + Math.cos(a) * (bx - ax) < 0 ? -7 / l : 7 / l, nx = (bz - az) * k, nz = (ax - bx) * k, mx = (ax + bx) / 2, mz = (az + bz) / 2;
    const t = ctx.createLinearGradient(mx - nx, mz - nz, mx + nx, mz + nz);
    t.addColorStop(0, `rgb(116,${g},${code})`); t.addColorStop(1, `rgb(255,${g},${code})`);
    return t;
  };
  // (a square of setts: rows along its longest side. q: its corners, k metres each step)
  const squareTone = (q, k, x0, z0) => {
    let far = 0, dx = 0, dz = 1, cx = 0, cz = 0, area = 0;
    for (let i = 0, n = q.length, j = n - 2; i < n; j = i, i += 2) {
      const ex = q[i] - q[j], ez = q[i + 1] - q[j + 1], l = ex * ex + ez * ez;
      if (l > far) { far = l; dx = ex; dz = ez; }
      cx += q[i]; cz += q[i + 1]; area += q[j] * q[i + 1] - q[i] * q[j + 1];
    }
    const n = q.length / 2;
    return `rgb(255,${Math.round(((Math.atan2(dz, dx) / Math.PI + 1.5) % 1) * 255)},${squareCode(x0 + cx * k / n, z0 + cz * k / n, Math.abs(area) * k * k / 2)})`;
  };
  const wayOf = (a, b) => Math.round((Math.atan2(b[1] - a[1], b[0] - a[0]) / Math.PI + 1) * 48) % 48;
  const wayTone = (p, way) => `rgb(${Math.min(63, Math.round((p.lum - (way & 3)) / 4)) * 4 + (way & 3)},${p.warm},${1 + (way >> 2) + (p.small ? 12 : 0)})`;
  // how a street is laid (EVEN above), worked out once a road: { lum, warm, tone, yard, even, fresh: all of it new, small }
  const plans = new WeakMap();
  const plan = (r) => {
    let p = plans.get(r);
    if (p) return p;
    const c = r.c, m = r.pts[r.pts.length >> 1], id = nameSum(r.name || ''), yard = !r.name && r.type === 'Muu tee';         // (a way in, or a circuit: its own photo's)
    p = { lum: c ? Math.round((c[0] + c[1] + c[2]) / 3) : TONE0[0], warm: c ? Math.max(0, Math.min(255, 128 + (c[0] - c[2]))) : TONE0[1], tone: '', yard, even: false, fresh: false, small: false };
    if (EVEN && dated(r)) {
      const alike = !yard && broad(m[0], m[1], 620, 21) > 0.5;
      p.even = alike ? !r.name || chance(id, 1, 2) < 0.82 : !!r.name && chance(id, 1, 2) < 0.3;
      p.fresh = alike && !p.even;
      p.small = yard ? RAPLA : r.name ? chance(id, 5, 6) < (r.w < 9 ? 0.7 : 0.25) : alike && broad(m[0], m[1], 700, 24) < (r.w < 9 ? 0.6 : 0.35);
      if (p.even) { p.lum = Math.round((RIGA ? 100 : 138) + (RIGA ? 20 : 40) * broad(m[0], m[1], 900, 22) + 8 * chance(id, 7, 8)); p.warm = Math.round(130 + 5 * broad(m[0], m[1], 900, 23)); }
      else if (RIGA) p.lum = Math.round(Math.max(104, Math.min(134, TONE0[0] - 30 + 0.35 * (p.lum - 150))));       // (darker by a fifth than the other cities' under its light sky; its 18 thousand ways through yards too, which the photo has from near black under trees to white)
      else if (!yard) p.lum = Math.round(Math.max(142, Math.min(206, 178 + 0.5 * (p.lum - 178))));
    }
    p.tone = `rgb(${p.lum},${p.warm},${p.even ? (p.small ? 28 : 34) : p.small ? 25 : 0})`;
    plans.set(r, p);
    return p;
  };
  // a line from `m` metres in from its start (the way back: from its end), or nothing
  const from = (P, m) => {
    for (let i = 0; i + 1 < P.length; i++) {
      const [ax, az] = P[i], [bx, bz] = P[i + 1], l = Math.hypot(bx - ax, bz - az);
      if (l > m) return [[ax + (bx - ax) * m / l, az + (bz - az) * m / l], ...P.slice(i + 1)];
      m -= l;
    }
    return [];
  };
  // (a stroke for each run of a road's pieces that go the same way, over the road's own; how many. Not the last 7 m at either
  // end, a junction, where a side street's line runs on to the middle of the road it joins. `over`: how much wider than the
  // street, so that no dot under it is only half the street's way: a phone's are 2.5 m)
  const ways = (ctx, r, over) => {
    const P = from(from(r.pts, 7).reverse(), 7), q = plan(r);
    let n = 0;
    ctx.save();
    ctx.lineWidth = r.w + over; ctx.lineCap = 'butt';
    for (let i = 0; i + 1 < P.length; n++) {
      const way = wayOf(P[i], P[i + 1]);
      ctx.strokeStyle = wayTone(q, way);
      ctx.beginPath(); ctx.moveTo(P[i][0], P[i][1]);
      do { i++; ctx.lineTo(P[i][0], P[i][1]); } while (i + 1 < P.length && wayOf(P[i], P[i + 1]) === way);
      ctx.stroke();
    }
    ctx.restore();
    return n;
  };
  // (a piece of a road's line, from `a` to `b` metres along it, `off` metres to its right)
  const piece = (ctx, P, a, b, off) => {
    ctx.beginPath();
    let s = 0, on = false;
    for (let i = 0; i + 1 < P.length && s < b; i++) {
      const [ax, az] = P[i], [bx, bz] = P[i + 1], dx = bx - ax, dz = bz - az, l = Math.sqrt(dx * dx + dz * dz);
      if (l > 0.01 && s + l > a) {
        const u = Math.max(0, a - s) / l, v = Math.min(l, b - s) / l, nx = -dz / l * off, nz = dx / l * off;
        if (!on) { ctx.moveTo(ax + dx * u + nx, az + dz * u + nz); on = true; } else if (off) ctx.lineTo(ax + dx * u + nx, az + dz * u + nz);
        ctx.lineTo(ax + dx * v + nx, az + dz * v + nz);
      }
      s += l;
    }
    if (on) ctx.stroke();
  };
  // (the years of the streets of a square, YEARS above, over all its roads' own tones. A piece ends straight across the street, short of
  // a wider or a crossing one by half that one's width, and goes on into the next piece of its own street without a gap)
  const joints = (roads) => {
    const at = new Map(), key = (p) => Math.round(p[0] * 2) * 4194304 + Math.round(p[1] * 2);
    for (const r of roads) if (!r.s && r.w >= 3 && STREET.has(r.type)) for (const p of [r.pts[0], r.pts[r.pts.length - 1]]) { const k = key(p), l = at.get(k); if (l) l.push(r); else at.set(k, [r]); }
    return (r, p) => { let n = 0, w = 0; for (const o of at.get(key(p)) || []) if (o !== r) { n++; w = Math.max(w, o.w); } return n > 1 || w > r.w + 1.5 ? w / 2 + 1.5 : n ? -0.4 : 0; };
  };
  const years = (ctx, r, short) => {
    const P = r.pts, m = P[P.length >> 1], id = nameSum(r.name || ''), cx = Math.floor(m[0] / 380), cz = Math.floor(m[1] / 380), px = Math.round(P[0][0] * 2), pz = Math.round(P[0][1] * 2);
    let L = 0, n = 0;
    for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
    const a = short(r, P[0]), b = L - short(r, P[P.length - 1]);
    if (b - a < 8) return 0;
    ctx.lineCap = 'butt';
    // the street's own year (and until its colours were drawn together here and there a piece of it left out)
    const { fresh: all, yard } = plan(r), calm = EVEN && !yard, u = r.name && (calm || chance(px, pz, 3) > 0.15) ? chance(id, cx, cz) : 1, was = all || u < 0.2 ? 1 : u < 0.36 ? 2 : 0;
    if (was) { ctx.lineWidth = r.w + 2.5; ctx.strokeStyle = was === 1 ? fresh(chance(id, cx, cz + 7)) : worn(chance(id, cx, cz + 7)); piece(ctx, P, a, b, 0); n++; }
    // and a stretch opened since
    if (!all && b - a > 26 && chance(px, pz, 11) < (calm ? 0.2 : 0.34)) {
      const l = Math.min(b - a - 8, (calm ? 20 : 12) + 38 * chance(px, pz, 12)), s = a + 4 + (b - a - 8 - l) * chance(px, pz, 13), side = r.w < 5.5 || chance(px, pz, 14) < 0.45 ? 0 : chance(px, pz, 15) < 0.5 ? 1 : -1, w = r.w + 2.5;
      ctx.lineWidth = side ? w / 2 : w; ctx.strokeStyle = was === 1 && chance(px, pz, 16) < 0.5 ? worn(0.2) : fresh(chance(px, pz, 17));
      piece(ctx, P, s, s + l, side * w / 4); n++;
    }
    return n;
  };
  const laid = (ctx, r, w) => {
    ctx.save();
    ctx.lineWidth = w; ctx.lineCap = 'butt';
    for (let i = 0; i + 1 < r.pts.length; i++) {
      const [ax, az] = r.pts[i], [bx, bz] = r.pts[i + 1], l = Math.hypot(bx - ax, bz - az);
      if (l < 0.5) continue;
      const kx = (bx - ax) / l * Math.min(1.5, l), kz = (bz - az) / l * Math.min(1.5, l);        // (a little over its ends: no gap outside a bend)
      ctx.strokeStyle = KINDS ? middleTone(ctx, ax, az, bx, bz, settKind(r).code, settWay(world.vectors.roads, r, ax, az, bx, bz)) : laidTone(bx - ax, bz - az);
      ctx.beginPath(); ctx.moveTo(ax - kx, az - kz); ctx.lineTo(bx + kx, bz + kz); ctx.stroke();
    }
    ctx.restore();
  };

  // paint(sector) -> { cover, tone, hard(i, j) } ; hard: is cell (i, j) of the 1 m surface grid on a painted road
  // In steps (see ../jobs.js). The browser only notes what is drawn on a canvas and paints it when the picture
  // is first read: for a square of the centre that was 50 ms in one go. Reading one pixel after every few
  // dozen strokes makes it paint that much, and each `yield` is then a place to stop until the next frame.
  const BATCH = 12;      // (36 until 21 Nov 2026: a batch was up to 0.1 s on a slow computer)
  // (`noted`: nothing is painted here, the strokes are noted down for the background worker, strokes.js: { cover, tone })
  function* steps(s, noted = false) {
    const canvas = noted ? () => [null, new Strokes()] : page;
    let drawn = 0;
    const due = (ctx, k = 1) => { if ((drawn += k) < BATCH) return false; drawn = 0; ctx.getImageData(0, 0, 1, 1); return true; };
    let e = bySector.get(`${s.sx}_${s.sz}`) || { roads: [], areas: [], over: [], tone: [], spans: [] };
    // a map square that brought its own roads and areas (src/world/data.js, sv files): wide roads painted last
    if (s.vec && (s.vec.roads.length || s.vec.areas.length)) {
      e = { ...e, roads: [...e.roads, ...s.vec.roads.filter((r) => r.pts.length > 1 && r.s !== 4)].sort((p, q) => p.w - q.w), areas: [...e.areas, ...s.vec.areas.filter((a) => a.t !== 4)] };
    }
    // (a square with the city's own base map, src/world/data.js bm files: its streets are painted from that, below,
    // and the ones drawn from the national road lines inside it are left out; paths and squares stay)
    // (a square the base map covers only in part, at the city's edge, says where: `cov`, rings as the shapes')
    const bm = s.bm && s.bm.drive ? s.bm : null;
    const inCov = (x, z) => {
      let inside = false;
      for (const q of bm.cov) {
        for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2) {
          const xi = s.x0 + q[i] / 10, zi = s.z0 + q[i + 1] / 10, xj = s.x0 + q[j] / 10, zj = s.z0 + q[j + 1] / 10;
          if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
        }
      }
      return inside;
    };
    const byBm = bm ? (r) => STREET.has(r.type) && (!bm.cov || r.pts.every((p) => inCov(p[0], p[1]))) : () => false;
    const [cv, ctx] = canvas(size, s);
    ctx.fillStyle = '#000';
    ctx.fillRect(s.x0, s.z0, S, S);
    ctx.globalCompositeOperation = 'lighter';
    ctx.fillStyle = '#f00';
    for (const a of e.areas) { ring(ctx, a); ctx.fill('evenodd'); if (due(ctx)) yield; }
    for (const r of e.roads) {
      if (r.s === 2 || r.s === 3 || byBm(r)) continue;
      ctx.strokeStyle = greenKerb(r) ? '#ff0' : '#f00';   // (noKerb: a road through woods, its asphalt ends in sand)
      ctx.lineWidth = r.w;
      stroke(ctx, r);
      if (due(ctx)) yield;
    }
    if (e.spans.length) {
      ctx.save();
      ctx.beginPath();
      for (const a of e.spans) { ctx.moveTo(a.outer[0][0], a.outer[0][1]); for (const p of a.outer) ctx.lineTo(p[0], p[1]); ctx.closePath(); }
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = '#000';
      ctx.fill('nonzero');
      ctx.clip('nonzero');
      ctx.globalCompositeOperation = 'lighter';
      // (only the roads that come near a span: a few a sector, each a stroke like any other)
      const r0 = 20;
      const near = (b) => e.spans.some((a) => b[0] < a.bx[2] + r0 && b[2] > a.bx[0] - r0 && b[1] < a.bx[3] + r0 && b[3] > a.bx[1] - r0);
      for (const r of e.roads) {
        if (r.s === 2 || r.s === 3 || r.e === 1) continue;
        let b = boxes.get(r);
        if (!b) boxes.set(r, (b = box(r.pts)));
        if (!near(b)) continue;
        ctx.strokeStyle = greenKerb(r) ? '#ff0' : '#f00';
        ctx.lineWidth = r.w;
        line(ctx, r.pts);
        ctx.stroke();
        if (due(ctx)) yield;
      }
      // (and a road below that is an area, not a line: Ahvenisto's lap under its own bridge, tools/fin/ahvenisto-bridge.py)
      for (const a of e.areas) if (a.under) { ring(ctx, a); ctx.fillStyle = '#f00'; ctx.fill('evenodd'); }
      ctx.restore();
    }
    // gravel and dirt: the larger value where two meet ('lighten' keeps R and G as they are)
    ctx.globalCompositeOperation = 'lighten';
    for (const r of e.roads) {
      if (r.s !== 2 && r.s !== 3) continue;
      line(ctx, r.pts);
      if (r.w > RUTTED || unrutted(r)) { ctx.strokeStyle = '#00f'; ctx.lineWidth = r.w; ctx.stroke(); if (due(ctx)) yield; continue; }
      // the slope, in bands about 0.35 m apart (narrowest last), each the value at its middle: across the
      // road, and two bands outside it so that the edge (0.5) falls in the right place
      const h = r.w / 2, n = Math.max(2, Math.round(h / 0.35)), step = h / n;
      for (let i = -2; i < n; i++) {
        const d = h - i * step;
        ctx.strokeStyle = `rgb(0,0,${Math.round(255 * Math.max(0, 1 - (d - step / 2) / r.w))})`;
        ctx.lineWidth = 2 * d;
        ctx.stroke();
      }
      if (due(ctx, n + 2)) yield;
    }
    // (no gravel under the tarmac: 'lighten' kept a gravel road's blue where it runs under or across a paved road, and
    // the edges' blending, terrain.js EDGE_BLEND, reads that blue at 1.2 and 2.4 m and spilt sand and gravel over
    // the tarmac there; Martin, 18 Dec 2026, Pirita-Kose: "more patches of gravel to the roads". The paved shapes
    // near a gravel road again, in 'darken' with yellow: R and G as they are, B gone)
    const grav = [];
    for (const r of e.roads) {
      if (r.s !== 2 && r.s !== 3) continue;
      let b = boxes.get(r);
      if (!b) boxes.set(r, (b = box(r.pts)));
      grav.push([b[0] - r.w, b[1] - r.w, b[2] + r.w, b[3] + r.w]);
    }
    if (grav.length) {
      ctx.globalCompositeOperation = 'darken';
      ctx.fillStyle = ctx.strokeStyle = '#ff0';
      const nearG = (b, m) => grav.some((g) => b[0] - m < g[2] && b[2] + m > g[0] && b[1] - m < g[3] && b[3] + m > g[1]);
      for (const a of e.areas) {
        let b = boxes.get(a);
        if (!b) boxes.set(a, (b = box(a.outer)));
        if (!nearG(b, 0)) continue;
        ring(ctx, a); ctx.fill('evenodd'); if (due(ctx)) yield;
      }
      for (const r of e.roads) {
        if (r.s === 2 || r.s === 3 || byBm(r)) continue;
        let b = boxes.get(r);
        if (!b) boxes.set(r, (b = box(r.pts)));
        if (!nearG(b, r.w)) continue;
        ctx.lineWidth = r.w;
        line(ctx, r.pts);
        ctx.stroke();
        if (due(ctx)) yield;
      }
    }
    // (the stones of a raised kerb, Hämeenlinna's; Tartu's and Pärnu's: toTheStone: a green band along them keeps the grass off the tarmac's edge there and
    // lays the gutter, FIN_STREET in src/world/terrain.js)
    const raised = world.kerbLines?.(s);
    if (raised) {
      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = '#0f0';
      ctx.lineWidth = 1.3;
      const { x, z, mx, mz, m, from, boxes: bx, laid } = raised;
      const kerbed = laid ? e.roads.filter((r) => r.s !== 2 && r.s !== 3 && !byBm(r) && greenKerb(r)) : null;
      if (kerbed) for (const r of kerbed) if (!boxes.has(r)) boxes.set(r, box(r.pts));
      for (let i = 0; i + 1 < from.length; i++) {
        if (bx[i * 4] > s.x0 + S + 2 || bx[i * 4 + 2] < s.x0 - 2 || bx[i * 4 + 1] > s.z0 + S + 2 || bx[i * 4 + 3] < s.z0 - 2) continue;
        if (laid) { toTheStone(ctx, raised, i, kerbed, boxes); if (due(ctx)) yield; continue; }
        ctx.beginPath();
        for (let j = from[i]; j < from[i + 1]; j++) ctx.lineTo(x[j], z[j]);
        ctx.stroke();
        if (due(ctx)) yield;
      }
    }
    ctx.globalCompositeOperation = 'source-over';
    if (bm) {
      // the base map: lawns, verges and houses cleared of any road paint, then the carriageways and the drivable
      // areas joining them as streets with a kerb along their edge. Each a single shape, one fill; not under a span
      // over land (its road is painted on the span's top, and the road under it above).
      ctx.save();
      ctx.beginPath();
      ctx.rect(s.x0 - 4, s.z0 - 4, S + 8, S + 8);
      for (const a of e.spans) { ctx.moveTo(a.outer[0][0], a.outer[0][1]); for (const p of a.outer) ctx.lineTo(p[0], p[1]); ctx.closePath(); }
      ctx.clip('evenodd');
      // (with the pavements' own kerbstones, src/world/tln/pave.js, no kerb is painted: the green under what the line is
      // drawn at, enough to keep the verge's grass off the road's edge)
      // (with the square's ground told by the city's map, src/world/tln/coverfile.js, what is known to be green has a green of
      // its own, far under any street's: the ground's program lays lawn there whatever the photo's colour; and the gravel
      // and earth ones of the drivable yards are that, not tarmac)
      const known = s.cover ? s.cover.shapes : null;
      for (const [part, col] of [['beside', known ? LAWN : '#000'], ['drive', s.pave ? '#ff4c00' : '#ff0']]) {
        if (!bm[part]) continue;
        ctx.beginPath();
        for (const q of bm[part]) scaled(ctx, q, 0.1, s.x0, s.z0);
        ctx.fillStyle = col;
        ctx.fill('evenodd');
        if (due(ctx, BATCH)) yield;
        if (known && part === 'beside') {
          for (const a of known) if (UNDER[a.kind]) { shape(ctx, a, s); ctx.fillStyle = UNDER[a.kind]; ctx.fill('evenodd'); if (due(ctx, BATCH)) yield; }
        }
      }
      if (known) for (const a of known) {
        if (a.kind !== LOOSE && a.kind !== EARTH) continue;
        shape(ctx, a, s);
        ctx.fillStyle = '#00f';
        ctx.fill('evenodd');
        if (due(ctx, BATCH)) yield;
        // (a gravel road's own slope from its middle, for its wheel tracks, laid over that again)
        ctx.save();
        ctx.clip('evenodd');
        for (const r of e.roads) {
          if ((r.s !== 2 && r.s !== 3) || r.w > RUTTED || unrutted(r)) continue;
          const h = r.w / 2, n = Math.max(2, Math.round(h / 0.35)), step = h / n;
          line(ctx, r.pts);
          for (let i = 1; i < n; i++) {
            const d = h - i * step, v = 1 - (d - step / 2) / r.w;
            if (v < 0.62) continue;
            ctx.strokeStyle = `rgb(0,0,${Math.round(255 * v)})`;
            ctx.lineWidth = 2 * d;
            ctx.stroke();
          }
          if (due(ctx, n)) yield;
        }
        ctx.restore();
      }
      ctx.restore();
      if (known) for (const a of known) if (BELOW[a.kind]) { shape(ctx, a, s); ctx.fillStyle = BELOW[a.kind]; ctx.fill('evenodd'); if (due(ctx, BATCH)) yield; }
    }
    // (an area with `op` is laid by that compositing: 'lighten' raises a channel and keeps what is already more, as the
    // rallycross's own tarmac mark under the map's tarmac and gravel does, src/world/prn/rallycross.js)
    for (const a of e.over) { ctx.fillStyle = a.cover; if (a.op) ctx.globalCompositeOperation = a.op; ring(ctx, a); ctx.fill('evenodd'); if (a.op) ctx.globalCompositeOperation = 'source-over'; if (due(ctx)) yield; }
    ctx.getImageData(0, 0, 1, 1); drawn = 0;
    yield;
    const n2 = size / 2;
    const [tv, tctx] = canvas(n2, s);
    tctx.fillStyle = toneOf(null, false);
    tctx.fillRect(s.x0, s.z0, S, S);
    // (bare earth roads are marked by a near-black red in the tone: the ground shader draws them as darker
    // soil, Martin 2026-11-23: "Dirt (bare earth) should then be darker than gravel")
    for (const r of e.roads) {
      const ruts = r.w <= RUTTED && !unrutted(r);
      if ((r.s !== 2 && r.s !== 3) || (!ruts && r.s !== 3)) continue;
      tctx.strokeStyle = `rgb(${r.s === 3 ? DIRT_TONE : TONE0[0]},${TONE0[1]},${ruts ? Math.round(r.w * 2) : 0})`;
      tctx.lineWidth = r.w + 6;
      line(tctx, r.pts);
      tctx.stroke();
      if (due(tctx)) yield;
    }
    for (const a of e.areas) { tctx.fillStyle = KINDS && a.t === 2 ? squareTone(isFlat(a.outer) ? a.outer : flat(a.outer), 1, 0, 0) : toneOf(a.c, a.t === 2); ring(tctx, a); tctx.fill('evenodd'); if (due(tctx)) yield; }
    // (Riga's earth yards reach a little further in the tone than in the cover, whose pixels are half as big: a pale rim of gravel lay round each)
    if (RIGA && s.cover) for (const a of s.cover.shapes) if (a.kind === EARTH) {
      shape(tctx, a, s);
      tctx.strokeStyle = `rgb(${DIRT_TONE},${TONE0[1]},0)`; tctx.lineWidth = 3 * S / n2;
      tctx.stroke();
      if (due(tctx, 4)) yield;
    }
    // (where a bridge's top is tarmac by itself, terrain.js, the road on it has no tone to give: it lay as a darker band over the
    // street below, Martin, 24 Dec 2026. Its own way past the bridge's ends keeps it)
    let toned = e.roads;
    if (BORN_NEW && e.spans.length) {
      toned = e.roads.filter((r) => r.e !== 1);
      for (const r of e.roads) {
        if (r.e !== 1 || r.s) continue;
        tctx.strokeStyle = r.tone || (dated(r) ? plan(r).tone : toneOf(r.c, false));
        tctx.lineWidth = r.w + 2.5;
        line(tctx, r.pts);
        tctx.stroke();
        if (due(tctx)) yield;
      }
      tctx.fillStyle = toneOf(null, false);
      tctx.beginPath();
      for (const a of e.spans) { tctx.moveTo(a.outer[0][0], a.outer[0][1]); for (const p of a.outer) tctx.lineTo(p[0], p[1]); tctx.closePath(); }
      tctx.fill('nonzero');
    }
    for (const r of toned) {
      if (r.s === 2 || r.s === 3) continue;
      if (LAID && r.s === 1) { if (!s.pave) { laid(tctx, r, r.w + 2.5); if (due(tctx)) yield; } continue; }
      const street = dated(r), even = street && plan(r).even;
      tctx.strokeStyle = r.tone || (street ? plan(r).tone : toneOf(r.c, r.s === 1));           // (tone: a road's own, 'rgb(lum, warm, fine)', src/world/tln/pirita.js)
      tctx.lineWidth = r.w + 2.5;
      stroke(tctx, r);
      if (due(tctx, mended(r) && !even ? 1 + ways(tctx, r, Math.max(2.5, 1.5 * S / n2)) : 1)) yield;
    }
    if (YEARS) {
      const short = joints(e.roads);
      tctx.save();
      for (const r of toned) if (dated(r) && !plan(r).even && due(tctx, 1 + years(tctx, r, short))) yield;
      tctx.restore();
    }
    // (streets and squares laid in stone, by the city's base map: src/world/tln/pavefile.js)
    if (s.pave && s.pave.stone.length) {
      tctx.beginPath();
      for (const q of s.pave.stone) scaled(tctx, q, 0.02, s.x0, s.z0);
      tctx.fillStyle = laidTone(0, 1);
      tctx.fill('evenodd');
      if (due(tctx, BATCH)) yield;
      // (each street's setts in rows across it, not across the map)
      tctx.save();
      tctx.clip('evenodd');
      if (KINDS) for (const q of s.pave.stone) {
        if (q.length < 8) continue;
        tctx.beginPath(); scaled(tctx, q, 0.02, s.x0, s.z0);
        tctx.fillStyle = squareTone(q, 0.02, s.x0, s.z0); tctx.fill();
        if (due(tctx)) yield;
      }
      for (const r of e.roads) if (r.w >= 3 && STREET.has(r.type)) { laid(tctx, r, r.w + 11); if (due(tctx)) yield; }
      tctx.restore();
    }
    // (yards of paving stones, each along its own long side, and earth ones: src/world/tln/coverfile.js)
    if (s.cover) for (const a of s.cover.shapes) {
      if (a.kind !== STONES && a.kind !== EARTH) continue;
      shape(tctx, a, s);
      tctx.fillStyle = a.kind === STONES ? `rgb(${PAVER_TONE},${a.way},255)` : `rgb(${DIRT_TONE},${TONE0[1]},0)`;
      tctx.fill('evenodd');
      if (due(tctx, 4)) yield;
    }
    for (const a of e.tone) { tctx.fillStyle = a.tone; ring(tctx, a); tctx.fill(); if (due(tctx)) yield; }
    if (noted) return { cover: ctx.list(), tone: tctx.list() };
    tctx.getImageData(0, 0, 1, 1);
    yield;
    const img = ctx.getImageData(0, 0, size, size).data;
    const k = size / S;
    return {
      cover: texture(cv, true), tone: texture(tv, false),
      hard: (i, j) => img[(Math.floor((j + 0.5) * k) * size + Math.floor((i + 0.5) * k)) * 4] > 90,
    };
  }
  const paint = (s) => { const it = steps(s); let r; do r = it.next(); while (!r.done); return r.value; };
  paint.steps = steps;
  return paint;
}
