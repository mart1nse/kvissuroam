// Loads the baked map data and answers "what is under this point" queries.
// The map is cut into square sectors that are streamed in around the car.

import { OLD_TREES, GREAT_R, greatAt } from '../trees/kinds.js';
import { overSquares } from './oversquares.js';
import { jobs } from '../jobs.js';
import { topAt } from '../cars/tops.js';
import { ATTACHED, BORN_NEW, DATA, RIGA, TARTU, TOWN_DATA, TOWN_GREEN } from '../city.js';
import { townVectors, withTown } from './attached.js';
import { askPave } from './tln/pavefile.js';
import { askCover, mendSurfaces } from './tln/coverfile.js';
import { packAreas } from './rings.js';
import { COARSE_FILE, VEC_FILE, VEC_PACK, decodeCoarse, decodeVectors } from './vecpack.js';
const BASE = DATA;              // (this city's map: src/city.js)
// (eight squares round Kvissentali have hedges and fences of the map's own, half-metre lumps and boards: where Tartu's are measured and
// Blender's, src/world/prn/yards.js, those stand there instead)
const OLD_LOWS = !(TARTU && TOWN_GREEN);

// A map file that stops coming is asked for again (Martin, 16 Dec 2026: "the initial game loading screen sometimes get
// stuck with no progress"). A request can hang with no answer and no error (a connection gone quiet after the phone
// was away, a stream the browser keeps waiting on), and the loading waited on it for good: the start watch in
// index.html said so after 45 s. Nothing for STALL_MS, from the asking or from the last piece of it: that request is
// dropped and the file asked for again, up to three times. A slow line is no stall: every piece that comes counts.
const STALL_MS = 12000, TRIES = 3;
async function fetchSure(name, base = BASE) {
  for (let i = 1; ; i++) {
    const stop = new AbortController();
    let timer = 0;
    const poke = () => { clearTimeout(timer); timer = setTimeout(() => stop.abort(), STALL_MS); };
    try {
      poke();
      const r = await fetch(base + name, { signal: stop.signal });
      if (!r.ok) throw Object.assign(new Error(`Failed to load ${name}`), { final: true });
      if (!r.body?.getReader) { poke(); const buf = await r.arrayBuffer(); return buf; }
      const rd = r.body.getReader(), parts = [];
      let n = 0;
      for (;;) {
        poke();
        const { done, value } = await rd.read();
        if (done) break;
        parts.push(value); n += value.byteLength;
      }
      const out = new Uint8Array(n);
      for (let o = 0, k = 0; k < parts.length; o += parts[k].byteLength, k++) out.set(parts[k], o);
      return out.buffer;
    } catch (err) {
      if (err.final || i >= TRIES) throw err;
      console.warn(`${name}: ${stop.signal.aborted ? 'no answer' : err.message}, asking again`);
    } finally { clearTimeout(timer); }
  }
}

async function fetchBuf(name, base) {
  const buf = await fetchSure(name, base);
  const u8 = new Uint8Array(buf, 0, Math.min(2, buf.byteLength));
  if (u8[0] === 0x1f && u8[1] === 0x8b) {       // gzip that the server did not unpack for us
    const stream = new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'));
    return new Response(stream).arrayBuffer();
  }
  return buf;
}

async function fetchJson(name, base) {
  return JSON.parse(new TextDecoder().decode(await fetchSure(name, base)));
}

// (the whole map's roads, water and areas: the packed file, a half to two fifths of the JSON's size over the wire, or the JSON)
async function fetchVectors() {
  if (VEC_PACK) {
    try { return decodeVectors(await fetchBuf(VEC_FILE)); } catch (err) { console.warn(err); }
  }
  return fetchJson('vectors.json');
}

// (and the far ground's heights; WHOLE: a page with a town at the end of the city's road has the whole map's own files from there)
const WHOLE = ATTACHED ? TOWN_DATA : BASE;
async function fetchCoarse() {
  if (VEC_PACK) {
    try { return decodeCoarse(await fetchBuf(COARSE_FILE, WHOLE)); } catch (err) { console.warn(err); }
  }
  return new Uint16Array(await fetchBuf('coarse.bin', WHOLE));
}

export const SURFACE = { GRASS: 0, PAVED: 1, GRAVEL: 2, DIRT: 3, WATER: 4 };

// Strips of ground whose surface differs from the baked grid (a path the map lacks): stamped into each
// sector's grid as it loads. Call before the world is loaded.
const strips = [];
export function surfaceStrip(pts, hw, code) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  strips.push({ pts, hw, code, x0: x0 - hw, x1: x1 + hw, z0: z0 - hw, z1: z1 + hw });
}
// the same for a patch of ground given by its outline (the widenings of a gravel path at a junction)
export function surfaceArea(outer, code) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of outer) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  strips.push({ outer, code, x0, x1, z0, z1 });
}
// (Each piece of a strip looks only at the metres beside it, and an outline's crossings are worked out once a row: the whole
// strip asked at every metre of its box was 30 ms in one go as a square with a long path came in by the Pirita-Kose lap, 24 Dec
// 2026. The metres it changes are the same ones.)
const crossings = [];
function stampStrips(s, sn, sres) {
  const S = s.S;
  for (const t of strips) {
    if (t.x1 < s.x0 || t.x0 > s.x1 || t.z1 < s.z0 || t.z0 > s.z1) continue;
    const c0 = Math.max(0, Math.floor((t.x0 - s.x0) / sres)), c1 = Math.min(sn - 1, Math.floor((t.x1 - s.x0) / sres));
    const r0 = Math.max(0, Math.floor((t.z0 - s.z0) / sres)), r1 = Math.min(sn - 1, Math.floor((t.z1 - s.z0) / sres));
    if (t.outer) { stampArea(s, t, c0, c1, r0, r1, sn, sres); continue; }
    for (let i = 0; i < t.pts.length - 1; i++) {
      const a = t.pts[i], b = t.pts[i + 1], ax = a[0], az = a[1], dx = b[0] - ax, dz = b[1] - az, long = dx * dx + dz * dz || 1;
      const ca = Math.max(c0, Math.floor((Math.min(ax, b[0]) - t.hw - s.x0) / sres) - 1), cb = Math.min(c1, Math.floor((Math.max(ax, b[0]) + t.hw - s.x0) / sres) + 1);
      const ra = Math.max(r0, Math.floor((Math.min(az, b[1]) - t.hw - s.z0) / sres) - 1), rb = Math.min(r1, Math.floor((Math.max(az, b[1]) + t.hw - s.z0) / sres) + 1);
      for (let r = ra; r <= rb; r++) for (let c = ca; c <= cb; c++) {
        if (S[r * sn + c] === SURFACE.WATER) continue;
        const x = s.x0 + (c + 0.5) * sres, z = s.z0 + (r + 0.5) * sres;
        const k = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / long));
        if (Math.hypot(x - ax - dx * k, z - az - dz * k) <= t.hw) S[r * sn + c] = t.code;
      }
    }
  }
}
function stampArea(s, t, c0, c1, r0, r1, sn, sres) {
  const S = s.S, q = t.outer;
  for (let r = r0; r <= r1; r++) {
    const z = s.z0 + (r + 0.5) * sres;
    let n = 0;
    for (let i = 0, j = q.length - 1; i < q.length; j = i++) {
      if ((q[i][1] > z) !== (q[j][1] > z)) crossings[n++] = ((q[j][0] - q[i][0]) * (z - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0];
    }
    if (n === 0) continue;
    for (let c = c0; c <= c1; c++) {
      if (S[r * sn + c] === SURFACE.WATER) continue;
      const x = s.x0 + (c + 0.5) * sres;
      let inside = false;
      for (let k = 0; k < n; k++) if (x < crossings[k]) inside = !inside;
      if (inside) S[r * sn + c] = t.code;
    }
  }
}

// a map square's own vectors as the rest of the page expects them: roads and areas as in vectors.json, each road
// whole and with an id (the same road is in every square it crosses; its lines are walked from its own start,
// src/world/roads.js), any lines baked for it as the flat [x1, z1, x2, z2, level, width, ...] of roads.js, props as
// props.json's sector lists, signs as { list, texts }, wall colours as walls.json's, lids and grates as marks.json's
// holes [kind, x, z, yaw, ...] (src/world/tln/centremarks.js), what its houses are built of as facades.json's (centre.js). (Water stays in vectors.json:
// the sea, lakes and streams are few, and the water's surface and level are made once for the whole map.)
// Riga's bridges: how far to its side a station's line across leans at a bend (the tangent of half the turn, over 0 where it turns to the pieces' own left). Null: a straight one.
function mitres(P) {
  const k = new Float64Array(P.length);
  let any = false;
  for (let i = 1; i < P.length - 1; i++) {
    const ax = P[i][0] - P[i - 1][0], az = P[i][1] - P[i - 1][1], bx = P[i + 1][0] - P[i][0], bz = P[i + 1][1] - P[i][1];
    const l = Math.sqrt((ax * ax + az * az) * (bx * bx + bz * bz)), c = (ax * bx + az * bz) / l;
    if (!(c < 0.9995) || c < -0.2) continue;              // (under 2 degrees nobody feels it; a hairpin has no such line)
    k[i] = (ax * bz - az * bx) / l / (1 + c);
    any = true;
  }
  return any ? k : null;
}

function sectorVec(v) {
  return {
    roads: v.roads || [], areas: packAreas(v.areas || []),
    marks: v.marks ? Float32Array.from(v.marks) : null,
    props: v.props || null, signs: v.signs || null, colours: v.colours || null, holes: v.holes || null, facades: v.facades || null,
  };
}

export async function loadWorldData(onProgress = () => {}) {
  let done = 0;
  const tick = (p) => p.then((v) => { onProgress(++done / 4); return v; });
  const [meta, C, vectors, walls] = await Promise.all([
    tick(fetchJson('meta.json', WHOLE)), tick(fetchCoarse()), tick(withTown(fetchVectors(), 'vectors.json', townVectors)),
    tick(fetchJson('walls.json').catch(() => null)),       // real wall colours, optional
  ]);
  packAreas(vectors.areas ||= []);                         // (their outlines as numbers, not a list a point: rings.js)

  const co = meta.coarse;
  const S = meta.sector.size, G0 = meta.sector.grid0;
  const hn = meta.height.n, hres = meta.height.res;
  const hs = meta.height.scale, hoff = meta.height.offset;
  const sn = meta.surface.n, sres = meta.surface.res;
  const dn = meta.sdf.n, dres = meta.sdf.res;
  const dmin = meta.sdf.min, dspan = meta.sdf.max - meta.sdf.min;

  const key = (sx, sz) => (sx + 512) * 4096 + (sz + 512);
  const sectors = new Map();
  for (const [sx, sz, div] of meta.sector.list) {
    const x0 = G0 + sx * S, z0 = G0 + sz * S;
    sectors.set(key(sx, sz), { sx, sz, div, x0, z0, x1: x0 + S, z1: z0 + S, state: 'idle', d: 0 });
  }
  const onLoad = [], onUnload = [], onAsk = [], onGround = [];
  let last = null, loading = 0, upIn = 0, upX = 1e9, upZ = 1e9, upR = 0, upK = 0, upA = null;    // (up...: what `update` was last asked)
  // Map squares that bring their own roads, paved areas, road markings, props, signs and wall colours
  // (sv/{sx}_{sz}.json, the Tallinn suburbs ring, 28 Nov 2026): so that what the page holds grows with the squares
  // round the car and not with the map. They are kept on the square (s.vec) while it is loaded and dropped with it;
  // whatever reads the whole map's vectors.json at start reads these as the squares come (roadtex.js, roads.js,
  // props.js, signs.js, scenery.js wall colours, the minimap).
  const SV = new Set(meta.sector.sv || []);
  // (squares the city's old edge ran through, made again with the town past it: tools/attach/publish.py)
  const OWN = new Set(ATTACHED ? meta.sector.own || [] : []);
  const OWNSV = new Set(ATTACHED ? meta.sector.ownsv || [] : []);          // (and those whose roads are: the city's own and the town's in one)
  // Map squares with the city's own base map of their streets (bm/{sx}_{sz}.json, Tallinn's centre, 1 Dec 2026,
  // tools/tln/basemap.py): the carriageways' real outline, painted in place of the national road lines'
  // (src/world/roadtex.js). Kept on the square (s.bm) while it is loaded and dropped with it.
  const BM = new Set(meta.sector.bm || []);
  const vecSectors = new Set();

  function find(x, z) {
    if (last !== null && x >= last.x0 && x < last.x1 && z >= last.z0 && z < last.z1) return last;
    const s = sectors.get(key(Math.floor((x - G0) / S), Math.floor((z - G0) / S)));
    if (s !== undefined && s.state === 'ready') { last = s; return s; }
    return null;
  }

  // How high the houses stand, for a car in the air (a Rocket's kickflip, src/cars/thrust.js: the distance field
  // below knows where a wall is, not how tall, and a garden wall is in it like a block of flats). A coarse grid
  // over a sector, each square holding the top of the building triangles that lie over it, made the first time a
  // flight comes near a wall there (a square of the centre: about a millisecond).
  const RC = 4, RM = 8;      // metres to a square; squares of margin round the sector, for a house standing across its edge
  const RN = Math.ceil(S / RC) + 2 * RM;
  // Houses whose map block is drawn again by hand with no roof where the map has one (a roofless ruin, 29 Nov 2026:
  // the Pirita convent): their triangles are left out of both roof grids, so a car comes down inside them and not
  // on a roof nobody sees. { base, x0, z0, x1, z1 }: the block's base (cm, as in the sector file) and a box in game
  // x, z its triangles' middles are in (dropRoofs); test(x, z), where it is given, says whether that middle counts.
  const noRoofs = [];
  // (the ones in sector s, in the file's units: 5 cm from the square's corner)
  function noRoofIn(s) {
    const out = [];
    for (const e of noRoofs) {
      if (e.x1 < s.x0 - S || e.x0 > s.x0 + 2 * S || e.z1 < s.z0 - S || e.z0 > s.z0 + 2 * S) continue;
      out.push([e.base, (e.x0 - s.x0) * 20, (e.z0 - s.z0) * 20, (e.x1 - s.x0) * 20, (e.z1 - s.z0) * 20, e.test ? (mx, mz) => e.test(s.x0 + mx * 0.05, s.z0 + mz * 0.05) : null]);
    }
    return out;
  }
  const noRoofHit = (list, base, mx, mz) => {
    for (let k = 0; k < list.length; k++) { const e = list[k]; if (e[0] === base && mx > e[1] && mx < e[3] && mz > e[2] && mz < e[4] && (e[5] === null || e[5](mx, mz))) return true; }
    return false;
  };
  function roofGrid(s) {
    if (!s.roofs) for (const it = roofGridSteps(s, () => false); !it.next().done;);
    return s.roofs;
  }
  // (in steps ahead of the first who asks, `roofSteps` below: an Old Town square's took 60 to 90 ms of one frame, 23 Dec 2026)
  function* roofGridSteps(s, late) {
    if (s.roofs) return;
    const known = noRoofs.length, top = new Float32Array(RN * RN).fill(-1e9), b = s.buildings;
    if (b && b.nv) {
      const pq = b.skin ? b.skin.pq : new Int16Array(b.buf.slice(b.offset, b.offset + b.nv * 6));
      const drop = noRoofIn(s), bases = drop.length ? new DataView(b.buf, b.offset + b.nv * 13, b.nv * 2) : null;
      for (let t = 0; t + 2 < b.nv; t += 384) {
        if (late(3)) { yield; if (s.roofs || s.buildings !== b || noRoofs.length !== known) return; }
        roofGridPart(pq, bases, drop, top, t, Math.min(b.nv - 2, t + 384));
      }
    }
    s.roofs = top;
  }
  function roofGridPart(pq, bases, drop, top, t0, t1) {
    for (let t = t0; t < t1; t += 3) {
      const a = t * 3;
      if (bases && noRoofHit(drop, bases.getInt16(t * 2, true), (pq[a] + pq[a + 3] + pq[a + 6]) / 3, (pq[a + 2] + pq[a + 5] + pq[a + 8]) / 3)) continue;
      const ax = pq[a] * 0.05, az = pq[a + 2] * 0.05, ux = pq[a + 3] * 0.05 - ax, uz = pq[a + 5] * 0.05 - az, vx = pq[a + 6] * 0.05 - ax, vz = pq[a + 8] * 0.05 - az;
      const y = Math.max(pq[a + 1], pq[a + 4], pq[a + 7]) * 0.01;
      // (points over the triangle no further apart than half a square)
      const n = Math.max(1, Math.ceil(Math.max(Math.abs(ux), Math.abs(uz), Math.abs(vx), Math.abs(vz)) / (RC / 2)));
      for (let i = 0; i <= n; i++) for (let j = 0; i + j <= n; j++) {
        const c = Math.floor((ax + (ux * i + vx * j) / n) / RC) + RM, r = Math.floor((az + (uz * i + vz * j) / n) / RC) + RM;
        if (c >= 0 && r >= 0 && c < RN && r < RN && y > top[r * RN + c]) top[r * RN + c] = y;
      }
    }
  }
  const roofIn = (s, x, z) => {
    if (s === undefined || s.state !== 'ready') return -1e9;
    const c = Math.floor((x - s.x0) / RC) + RM, r = Math.floor((z - s.z0) / RC) + RM;
    return c >= 0 && r >= 0 && c < RN && r < RN ? roofGrid(s)[r * RN + c] : -1e9;
  };

  // The roofs themselves, for a car that comes down on one or drives over one (Martin, 26 Nov 2026: "free room
  // over those buildings, taking into account the slopes of their roofs, so a car could drive onto it in case of
  // a jump from another building or the new jump"). The map's houses are solids with their real roof planes; the
  // triangles that face up (no steeper than about 75 degrees, as the bake's roofs are) are kept per sector in a
  // bucket grid, as they are in the file (x and z in 5 cm from the sector's corner, y in cm), made the first time
  // a car is up at roof height there and dropped with the sector. Nothing is drawn and no picture is made.
  const QC = 8, QM = 4;      // metres to a square; squares of margin (a house stands in one sector's file and can reach into the next)
  const QN = Math.ceil(S / QC) + 2 * QM;
  const NO_ROOFS = { dv: null, start: new Uint32Array(QN * QN + 1), refs: new Uint16Array(0) };
  const YARD_UP = 1.5, YARD_MIN = 80;     // a roof within this of its house's foot (m) is a floor; with this much of it (m2) a yard to drive in
  // (made in the work queue, a millisecond or two of work for a busy square, asked for as soon as a car is up at
  // roof height in the square or within reach of it; `now`: the car is at a house this moment, the rest of the
  // work is done at once)
  function roofTris(s, now) {
    if (s.rtris) return s.rtris;
    const b = s.buildings;
    if (!b || b.nv < 3) return (s.rtris = NO_ROOFS);
    if (!s.rjob) { const it = s.rjob = roofBuild(s, b); jobs.add(function* () { yield* it; }, 'roofs'); }
    if (!s.rtris && now) for (const it = s.rjob; !it.next().done;);
    return s.rtris;
  }
  function* roofBuild(s, b) {
    const n = Math.floor(b.nv / 3);
    const gone = () => s.buildings !== b || s.rtris;          // (the square was dropped, or made at once meanwhile)
    if (gone()) return;
    const nq = new Int8Array(b.buf, b.offset + b.nv * 6, b.nv * 3);
    // (the triangles stay in the sector's file: the grid holds their numbers there)
    const dv = new DataView(b.buf, b.offset, b.nv * 6), base = new DataView(b.buf, b.offset + b.nv * 13, b.nv * 2);
    // facing up (the normal's y over 0.25, as the bake's roofs are): 1; and down at the foot of its house, a
    // terrace or the floor of a yard: 2, with how much of that each house has (houses are told apart by the height
    // of their foot, as the scenery tells them)
    const up = new Uint8Array(n), floors = new Map(), drop = noRoofIn(s);
    let m = 0;
    for (let t = 0; t < n; t++) {
      if ((t & 4095) === 4095 && jobs.late(2)) { yield; if (gone()) return; }
      if (nq[t * 9 + 1] < 32) continue;
      const o = t * 18, foot = base.getInt16(t * 6, true);
      if (drop.length && noRoofHit(drop, foot, (dv.getInt16(o, true) + dv.getInt16(o + 6, true) + dv.getInt16(o + 12, true)) / 3, (dv.getInt16(o + 4, true) + dv.getInt16(o + 10, true) + dv.getInt16(o + 16, true)) / 3)) continue;
      up[t] = 1; m++;
      if (Math.max(dv.getInt16(o + 2, true), dv.getInt16(o + 8, true), dv.getInt16(o + 14, true)) > foot + YARD_UP * 100) continue;
      const ax = dv.getInt16(o, true), az = dv.getInt16(o + 4, true);
      const area = Math.abs((dv.getInt16(o + 6, true) - ax) * (dv.getInt16(o + 16, true) - az) - (dv.getInt16(o + 12, true) - ax) * (dv.getInt16(o + 10, true) - az)) * 0.00125;
      up[t] = 2; floors.set(foot, (floors.get(foot) || 0) + area);
    }
    // (a floor too small to drive on is no roof at all: roofOver puts a lid on the well)
    for (let t = 0; t < n; t++) if (up[t] === 2 && floors.get(base.getInt16(t * 6, true)) < YARD_MIN) { up[t] = 0; m--; }
    if (m === 0) return (s.rtris = NO_ROOFS);
    const count = new Uint32Array(QN * QN + 1);
    const box = new Uint8Array(m * 4), which = new Uint32Array(m);
    const cell = (v) => Math.max(0, Math.min(QN - 1, Math.floor(v * 0.05 / QC) + QM));
    m = 0;
    for (let t = 0; t < n; t++) {
      if ((t & 4095) === 4095 && jobs.late(2)) { yield; if (gone()) return; }
      if (up[t] === 0) continue;
      const o = t * 18;
      const ax = dv.getInt16(o, true), az = dv.getInt16(o + 4, true), bx = dv.getInt16(o + 6, true), bz = dv.getInt16(o + 10, true), cx = dv.getInt16(o + 12, true), cz = dv.getInt16(o + 16, true);
      const c0 = cell(Math.min(ax, bx, cx)), c1 = cell(Math.max(ax, bx, cx)), r0 = cell(Math.min(az, bz, cz)), r1 = cell(Math.max(az, bz, cz));
      box[m * 4] = c0; box[m * 4 + 1] = c1; box[m * 4 + 2] = r0; box[m * 4 + 3] = r1; which[m++] = t;
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) count[r * QN + c + 1]++;
    }
    for (let i = 0; i < QN * QN; i++) count[i + 1] += count[i];
    const refs = n < 65536 ? new Uint16Array(count[QN * QN]) : new Uint32Array(count[QN * QN]), at = count.slice(0, QN * QN);
    if (jobs.late(2)) { yield; if (gone()) return; }
    for (let k = 0; k < m; k++) {
      for (let r = box[k * 4 + 2]; r <= box[k * 4 + 3]; r++) for (let c = box[k * 4]; c <= box[k * 4 + 1]; c++) refs[at[r * QN + c]++] = which[k];
    }
    s.rtris = { dv, start: count, refs };
  }
  // the highest roof of sector s's houses over the point that is below yMax; -Infinity where there is none
  function roofIn2(s, x, z, yMax) {
    if (s === undefined || s.state !== 'ready') return -Infinity;
    const c = Math.floor((x - s.x0) / QC) + QM, r = Math.floor((z - s.z0) / QC) + QM;
    if (c < 0 || r < 0 || c >= QN || r >= QN) return -Infinity;
    // (not made yet: asked for once a car is up at roof height here, groundAt, and needed at once only next to a
    // wall; a bridge's deck is at roof height all its length with no house near)
    let g = s.rtris;
    if (!g) {
      if (!roofMake) return -Infinity;
      const near = sdfNear(x, z) < 1;
      if (!near && !roofAhead) return -Infinity;
      g = roofTris(s, near);
      if (!g) return -Infinity;
    }
    const i = r * QN + c, e = g.start[i + 1];
    let k = g.start[i], best = -Infinity;
    if (k === e) return best;
    const dv = g.dv, px = (x - s.x0) * 20, pz = (z - s.z0) * 20;
    for (; k < e; k++) {
      const o = g.refs[k] * 18;
      const ax = dv.getInt16(o, true), az = dv.getInt16(o + 4, true), bx = dv.getInt16(o + 6, true), bz = dv.getInt16(o + 10, true), cx = dv.getInt16(o + 12, true), cz = dv.getInt16(o + 16, true);
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (d === 0) continue;
      const u = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / d, v = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / d;
      // (a hair over the sides: no crack between two triangles for a wheel to fall into)
      if (u < -0.004 || v < -0.004 || u + v > 1.004) continue;
      const y = (u * dv.getInt16(o + 2, true) + v * dv.getInt16(o + 8, true) + (1 - u - v) * dv.getInt16(o + 14, true)) * 0.01;
      if (y < yMax && y > best) best = y;
    }
    return best;
  }
  // the top of the roofs of sector s that reach into the grid square the point is in
  function roofCell(s, x, z) {
    if (s === undefined || s.state !== 'ready' || !s.rtris) return -Infinity;
    const c = Math.floor((x - s.x0) / QC) + QM, r = Math.floor((z - s.z0) / QC) + QM;
    if (c < 0 || r < 0 || c >= QN || r >= QN) return -Infinity;
    const g = s.rtris, i = r * QN + c;
    let best = -Infinity;
    for (let k = g.start[i], e = g.start[i + 1]; k < e; k++) {
      const o = g.refs[k] * 18, y = Math.max(g.dv.getInt16(o + 2, true), g.dv.getInt16(o + 8, true), g.dv.getInt16(o + 14, true)) * 0.01;
      if (y > best) best = y;
    }
    return best;
  }
  // What a car can stand on over a house, below yMax. The roof, as roofTop has it; but a place deep inside a
  // house's outline with no roof over it (a light well a few metres across that the distance field has as house,
  // with no floor in the map or one too small to drive on, roofTris: a car that fell in stood inside the walls
  // and was let out through them) is closed with a lid as high as the roofs round it. A yard with a floor of
  // YARD_MIN and more (a terrace, a deck over a cellar) is left open: a car comes down into it and drives there,
  // the houses round it its walls (physics.js: inside).
  function roofOver(x, z, yMax) {
    const r = roofTop(x, z, yMax);
    if (r > -1e8 || sdfNear(x, z) > -0.75) return r;
    const sx = Math.floor((x - G0) / S), sz = Math.floor((z - G0) / S);
    let lid = roofCell(sectors.get(key(sx, sz)), x, z);
    const lx = x - G0 - sx * S, lz = z - G0 - sz * S, m = QM * QC;
    const dx = lx < m ? -1 : lx > S - m ? 1 : 0, dz = lz < m ? -1 : lz > S - m ? 1 : 0;
    if (dx) lid = Math.max(lid, roofCell(sectors.get(key(sx + dx, sz)), x, z));
    if (dz) lid = Math.max(lid, roofCell(sectors.get(key(sx, sz + dz)), x, z));
    if (dx && dz) lid = Math.max(lid, roofCell(sectors.get(key(sx + dx, sz + dz)), x, z));
    return lid < yMax ? lid : r;
  }
  function roofTop(x, z, yMax) {
    const sx = Math.floor((x - G0) / S), sz = Math.floor((z - G0) / S);
    let y = roofIn2(sectors.get(key(sx, sz)), x, z, yMax);
    const lx = x - G0 - sx * S, lz = z - G0 - sz * S, m = QM * QC;
    const dx = lx < m ? -1 : lx > S - m ? 1 : 0, dz = lz < m ? -1 : lz > S - m ? 1 : 0;
    if (dx) y = Math.max(y, roofIn2(sectors.get(key(sx + dx, sz)), x, z, yMax));
    if (dz) y = Math.max(y, roofIn2(sectors.get(key(sx, sz + dz)), x, z, yMax));
    if (dx && dz) y = Math.max(y, roofIn2(sectors.get(key(sx + dx, sz + dz)), x, z, yMax));
    return y;
  }

  // a bucket grid over a sector's trees, built the first time a car comes near
  const TC = 16;
  function trunkGrid(s) {
    if (s.tgrid) return s.tgrid;
    const rec = s.trees, n = rec.length / 6, nc = Math.ceil(S / TC);
    const heads = new Int32Array(nc * nc).fill(-1), next = new Int32Array(n);
    for (let i = 0; i < n; i++) {
      const c = Math.min(nc - 1, Math.max(0, Math.floor((rec[i * 6] - s.x0) / TC)));
      const r = Math.min(nc - 1, Math.max(0, Math.floor((rec[i * 6 + 2] - s.z0) / TC)));
      next[i] = heads[r * nc + c]; heads[r * nc + c] = i;
    }
    return (s.tgrid = { nc, heads, next });
  }

  function load(s) {
    s.state = 'loading';
    loading++;
    const vp = SV.has(`${s.sx}_${s.sz}`) ? fetchJson(`sv/${s.sx}_${s.sz}.json`, OWNSV.has(`${s.sx}_${s.sz}`) ? WHOLE : BASE).catch((err) => { console.warn(err); return null; }) : null;
    const bp = BM.has(`${s.sx}_${s.sz}`) ? fetchJson(`bm/${s.sx}_${s.sz}.json`).catch((err) => { console.warn(err); return null; }) : null;
    s.promise = Promise.all([fetchBuf(`sec/${s.sx}_${s.sz}.kvs`, OWN.has(`${s.sx}_${s.sz}`) ? WHOLE : BASE), vp, bp, askPave(s.sx, s.sz), bp && askCover(s.sx, s.sz), ...onAsk.map((f) => f(s))]).then(([buf, vec, bm, pave, cover]) => {
      s.pave = pave;                                    // (its pavements and stone streets, behind ?fin=1: src/world/tln/pavefile.js)
      s.vec = vec ? sectorVec(vec) : null;
      // (its shapes kept as 16-bit numbers: a phone's script engine holds a plain array's number in 8 bytes)
      if (bm) for (const k of ['drive', 'beside', 'cov']) if (bm[k]) bm[k] = bm[k].map((q) => Int16Array.from(q));
      s.bm = bm || null;
      const head = new Uint32Array(buf, 0, 8);
      const nv = head[4], nt = head[5], nb = head[6], nf = head[7];
      let o = 32;
      s.H = new Uint16Array(buf, o, hn * hn); o += hn * hn * 2;       // (the file's own numbers, not a copy: 0.2 MB a square less)
      decksOver.again(); bumpsOver.again();
      s.S = new Uint8Array(buf, o, sn * sn); o += sn * sn;
      if ((s.cover = cover)) mendSurfaces(s.S, cover);        // (its metres as the city's map has them, behind ?fin=1: src/world/tln/coverfile.js)
      if (strips.length) stampStrips(s, sn, sres);
      s.D = new Uint8Array(buf, o, dn * dn); o += dn * dn;
      s.buildings = { nv, buf, offset: o };
      if (wallMoves.length) moveWalls(s, buf, o, nv);
      o += nv * 15;
      s.trees = new Float32Array(buf.slice(o, o + nt * 24)); o += nt * 24;
      s.bushes = new Uint16Array(OLD_LOWS ? buf.slice(o, o + nb * 6) : 0); o += nb * 6;      // ix, iz, height dm
      if (bushAdds.size) addBushesTo(s);
      s.fences = new Uint16Array(OLD_LOWS ? buf.slice(o, o + nf * 6) : 0);                    // ix, iz, height dm | angle << 8
      let freed = 0;
      const done = function* () {
        const had = solids.slice(), rev = solidRev;
        for (let i = 0; i < had.length; i++) { stamp(s, had[i]); if (jobs.late()) yield; }
        for (const f of onGround) { if (jobs.late(2)) yield; const more = f(s); if (more?.next) yield* more; }      // (one that takes steps is a generator)
        if (jobs.late(2)) yield;
        // (what came or went between these steps: ground freed, solids added, a shelter's back crashed through)
        if (frees.length > freed) { carve(s, frees.slice(freed)); for (const b of solids) stamp(s, b); }
        if (rev !== solidRev) {
          const was = new Set(had), now = new Set(solids);
          for (const b of solids) if (!was.has(b)) stamp(s, b);
          putBack(s, had.filter((b) => !now.has(b)));
        }
        if (s.vec) vecSectors.add(s);
        s.state = 'ready';
        loading--;
        for (const f of onLoad) f(s);
      };
      // freed ground before the solids (hand-made walls are written in after), in the work queue: one long box
      // (ERM's) was a 65 to 95 ms stand-still as its map square came in on Narva mnt (22 Nov). The square stays
      // 'loading' meanwhile, as it was while its file came.
      // A tree's trunk is baked into the field as well: where a map tree was moved or cleared away the field is
      // freed round the spot it stood on (Vallikraavi, 24 Nov: the trunk of a tree moved behind the fence stayed
      // in front of it as an invisible post, the physics only leaves the field out round the trunks it knows of)
      // (all of it in the queue since 22 Dec 2026: the trees cleared and the solids written in were 20 ms in one go as a square
      // came in on the Toomemägi lap)
      return new Promise((resolve) => jobs.add(function* () {
        const gone = [];                                  // map trees moved or cleared away: [x, z, height] where they stood
        if (treeMoves.length) moveTrees(s, gone);
        if (clearings.length) { if (jobs.late()) yield; s.trees = yield* clearTrees(s, s.trees, gone); }
        if (jobs.late()) yield;
        if (treeAdds.length) addTreesTo(s);               // after the clearings: planted trees stay
        const stumps = gone.map(([x, z, h]) => { const r = Math.min(0.45, Math.max(0.14, 0.035 * h)) + 0.15; return { x, z, yaw: 0, hx: r, hz: r }; });
        if (stumps.length) yield* carveSteps(s, stumps, stumps, STUMP_R);
        freed = frees.length;
        if (frees.some((b) => touches(s, b))) yield* carveSteps(s, frees);
        yield* done();
        resolve();
      }, 'carve'));
    }, (err) => { loading--; s.state = 'failed'; s.askAt = performance.now() + 10000; console.warn(err); });
    return s.promise;
  }

  // Walls of the map's houses moved a little (a passage between two houses that the model has narrower than it is:
  // Lai 30's gate to its yard, src/world/laifronts.js laiGap): { sec, base, a: [x, z], b: [x, z], reach, by: [dx, dz] },
  // every corner of that base within reach (m) of the line a-b moved by `by`. Written into the square's file as it
  // loads, so the drawn house, its painted front (houseskin.js wallPlanes) and its roof for a car (roofGrid) all have
  // it; the obstacle field is the baked one, so the ground given up is freed with addFree as well.
  const wallMoves = [];
  function moveWalls(s, buf, o, nv) {
    const key = `${s.sx}_${s.sz}`, dv = new DataView(buf);
    for (const m of wallMoves) {
      if (m.sec !== key) continue;
      const ax = m.a[0] - s.x0, az = m.a[1] - s.z0, ex = m.b[0] - m.a[0], ez = m.b[1] - m.a[1], l2 = ex * ex + ez * ez || 1;
      for (let v = 0; v < nv; v++) {
        if (dv.getInt16(o + nv * 13 + v * 2, true) !== m.base) continue;
        const p = o + v * 6, x = dv.getInt16(p, true) * 0.05, z = dv.getInt16(p + 4, true) * 0.05;
        const k = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / l2));
        if (Math.hypot(x - ax - ex * k, z - az - ez * k) > m.reach) continue;
        dv.setInt16(p, Math.round((x + m.by[0]) * 20), true);
        dv.setInt16(p + 4, Math.round((z + m.by[1]) * 20), true);
      }
    }
  }

  // Hand-made places that move map trees ((x, z) => [x, z] or null): applied as a sector loads, the tree
  // set on the ground of its new spot
  const treeMoves = [];
  function moveTrees(s, gone) {
    const rec = s.trees, H = s.H;
    for (let i = 0; i < rec.length; i += 6) {
      for (const f of treeMoves) {
        const to = f(rec[i], rec[i + 2]);
        if (!to) continue;
        let fx = Math.min(Math.max((to[0] - s.x0) / hres, 0), hn - 1.001), fz = Math.min(Math.max((to[1] - s.z0) / hres, 0), hn - 1.001);
        const c = Math.floor(fx), r = Math.floor(fz), k = r * hn + c;
        fx -= c; fz -= r;
        const y = ((H[k] * (1 - fx) + H[k + 1] * fx) * (1 - fz) + (H[k + hn] * (1 - fx) + H[k + hn + 1] * fx) * fz) * hs + hoff;
        gone.push([rec[i], rec[i + 2], rec[i + 3]]);
        rec[i] = to[0]; rec[i + 1] += y - (rec[i + 1]); rec[i + 2] = to[1];
        break;
      }
    }
  }

  // Hand-placed trees (street rows the map has no trees for): [x, z, height, crown, type], set on the ground
  const treeAdds = [];
  function addTreesTo(s) {
    const add = treeAdds.filter(([x, z]) => x >= s.x0 && x < s.x1 && z >= s.z0 && z < s.z1);
    if (!add.length) return;
    const H = s.H, out = new Float32Array(s.trees.length + add.length * 6);
    out.set(s.trees);
    let i = s.trees.length;
    for (const [x, z, height, crown, type = 0] of add) {
      let fx = Math.min(Math.max((x - s.x0) / hres, 0), hn - 1.001), fz = Math.min(Math.max((z - s.z0) / hres, 0), hn - 1.001);
      const c = Math.floor(fx), r = Math.floor(fz), k = r * hn + c;
      fx -= c; fz -= r;
      const y = ((H[k] * (1 - fx) + H[k + 1] * fx) * (1 - fz) + (H[k + hn] * (1 - fx) + H[k + hn + 1] * fx) * fz) * hs + hoff;
      out[i++] = x; out[i++] = y; out[i++] = z; out[i++] = height; out[i++] = crown; out[i++] = type;
    }
    s.trees = out;
  }

  // Hand-placed bushes and hedges (Tallinn's centre has no laser-scan bushes: src/world/tln/centre.js), [x, z, height],
  // kept by map square and added to its cells as it loads
  const bushAdds = new Map();
  function addBushesTo(s) {
    const add = bushAdds.get(`${s.sx}_${s.sz}`);
    if (!add) return;
    const res = meta.lowres || 0.5, out = new Uint16Array(s.bushes.length + add.length);
    out.set(s.bushes);
    let i = s.bushes.length;
    for (let k = 0; k < add.length; k += 3) {
      if (clearings.some((c) => c.bushes && (typeof c.bushes === 'function' ? c.bushes(add[k], add[k + 1]) : c.test(add[k], add[k + 1])))) continue;   // (a garden laid out by hand)
      out[i++] = Math.max(0, Math.floor((add[k] - s.x0) / res)); out[i++] = Math.max(0, Math.floor((add[k + 1] - s.z0) / res)); out[i++] = Math.min(255, Math.round(add[k + 2] * 10));
    }
    s.bushes = i === out.length ? out : out.slice(0, i);
  }

  // Rectangles kept free of trees (hand-made places such as the Toome tennis courts): { x0, z0, x1, z1 }
  const clearings = [];
  // (a few hundred trees a step: a wooded square of 4,000 against some dozen places' own tests was 25 ms in one go by Tartu's Valga mnt, 24 Dec 2026)
  function* clearTrees(s, rec, gone) {
    const before = gone.length;
    for (;;) {
      const n = clearings.length, near = clearings.filter((c) => !(c.x1 < s.x0 - 60 || c.x0 > s.x1 + 60 || c.z1 < s.z0 - 60 || c.z0 > s.z1 + 60));      // (one with a test of its own has no box: always asked)
      if (!near.length) return rec;
      const keep = new Float32Array(rec.length);
      let kept = 0;
      for (let i = 0; i < rec.length; i += 1200) {
        kept = clearSome(rec, i, Math.min(rec.length, i + 1200), near, keep, kept, gone);
        if (jobs.late()) yield;
      }
      if (clearings.length === n) return kept === rec.length ? rec : keep.slice(0, kept);
      gone.length = before;                                // (a place cleared some more meanwhile)
    }
  }
  function clearSome(rec, from, to, near, keep, kept, gone) {
    for (let i = from; i < to; i += 6) {
      const x = rec[i], z = rec[i + 2];
      let off = false;
      for (let j = 0; j < near.length && !off; j++) { const c = near[j]; off = c.test ? c.test(x, z) : x > c.x0 && x < c.x1 && z > c.z0 && z < c.z1; }
      if (off) gone.push([x, z, rec[i + 3]]); else for (let k = 0; k < 6; k++) keep[kept++] = rec[i + k];
    }
    return kept;
  }

  // Extra solid boxes added at run time (parked cars, kiosks): written into the obstacle distance field
  // of every sector they touch, now and whenever that sector loads again. b: { x, z, yaw, hx, hz }
  const solids = [];
  let solidRev = 0;                                  // (counts what is added and taken away: a square whose load stops between its steps looks)

  // The thin ones among them (guard rails, lane dividers, walls between carriageways, kiosks) and the map's
  // own walls also collide as exact boxes (world.solidsNear): the 0.5 m distance field blurs anything less
  // than a metre or so thick, so a car could slip half way through one and then be pushed both ways at once
  // and not get free (Martin, 21 Nov: as it did with tree trunks before they became exact circles). Kept in
  // a bucket grid of 8 m cells; a box is in every cell its outline's bounding square touches.
  const EXACT_MAX = 1.0;                             // m: boxes no thicker than twice this collide exactly
  const XC = 8, exGrid = new Map();
  const stoneGrid = new Map(), STONE_MAX = 1.8;      // (stones: by the cell their middle is in; none wider than this)
  let stoneCount = 0;
  const xkey = (c, r) => (c + 32768) * 65536 + (r + 32768);
  function exCells(b, fn) {
    const c = Math.abs(Math.cos(b.yaw)), sn = Math.abs(Math.sin(b.yaw));
    const ax = b.hx * c + b.hz * sn, az = b.hx * sn + b.hz * c;
    const c0 = Math.floor((b.x - ax) / XC), c1 = Math.floor((b.x + ax) / XC);
    const r0 = Math.floor((b.z - az) / XC), r1 = Math.floor((b.z + az) / XC);
    for (let r = r0; r <= r1; r++) for (let col = c0; col <= c1; col++) fn(xkey(col, r));
  }
  function exAdd(b) {
    if ((Math.min(b.hx, b.hz) > EXACT_MAX && b.low === undefined) || b.hx <= 0 || b.hz <= 0) return;     // (a box with a low side is always exact: the field has no height)
    exCells(b, (k) => { let a = exGrid.get(k); if (!a) exGrid.set(k, (a = [])); a.push(b); });
  }
  function exRemove(b) {
    exCells(b, (k) => {
      const a = exGrid.get(k), i = a ? a.indexOf(b) : -1;
      if (i < 0) return;
      a.splice(i, 1);
      if (!a.length) exGrid.delete(k);
    });
  }
  // the map's walls (vectors.json, baked into the field as lines 0.3 m either side) as boxes of up to 3 m,
  // made the first time a car asks (after the hand-built places have edited the list); pieces in ground a
  // place freed of the map's obstacles are left out, as the field leaves them out
  let mapWalls = null;
  function makeMapWalls() {
    mapWalls = [];
    for (const w of world.vectors.walls || []) {
      for (let i = 0; i < w.length - 1; i++) {
        const a = w[i], b = w[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz);
        if (l < 0.05) continue;
        const n = Math.ceil(l / 3), ux = dx / l, uz = dz / l, yaw = Math.atan2(-uz, ux);
        for (let k = 0; k < n; k++) {
          // (the first and last piece of a segment reach 0.3 m past its ends, as the line's round caps do)
          const t0 = (k / n) * l - (k === 0 ? 0.3 : 0), t1 = ((k + 1) / n) * l + (k === n - 1 ? 0.3 : 0), t = (t0 + t1) / 2;
          const box = { x: a[0] + ux * t, z: a[1] + uz * t, yaw, hx: (t1 - t0) / 2, hz: 0.3, map: true, tall: 2 };
          if (frees.some((f) => inBox(f, box.x, box.z))) continue;
          mapWalls.push(box);
          exAdd(box);
        }
      }
    }
  }
  let exStamp = 0;
  function stamp(s, b) {
    if (b.low !== undefined) return;          // (up over a street that passes under it: met as an exact box, by height)
    const out = dspan + dmin, round = b.hx + b.hz + out;      // (a city's thousands of them are asked about each square that comes: most are told by this)
    if (b.x + round < s.x0 || b.x - round > s.x1 || b.z + round < s.z0 || b.z - round > s.z1) return;
    const c = Math.cos(b.yaw), sn = Math.sin(b.yaw);
    // (the square round the turned box, not round the circle it fits in: a wall along the map's grid is a few rows of cells)
    const ex = Math.abs(c) * b.hx + Math.abs(sn) * b.hz + out, ez = Math.abs(sn) * b.hx + Math.abs(c) * b.hz + out;
    if (b.x + ex < s.x0 || b.x - ex > s.x1 || b.z + ez < s.z0 || b.z - ez > s.z1) return;
    const c0 = Math.max(0, Math.floor((b.x - ex - s.x0) / dres)), c1 = Math.min(dn - 1, Math.ceil((b.x + ex - s.x0) / dres));
    const r0 = Math.max(0, Math.floor((b.z - ez - s.z0) / dres)), r1 = Math.min(dn - 1, Math.ceil((b.z + ez - s.z0) / dres));
    const D = s.D;
    // a box that may be taken away again (the back of a bus shelter a car crashes through) keeps the
    // field as it was under it, per sector
    if (b.removable && !(s.kept && s.kept.has(b))) {
      const w = c1 - c0 + 1, keep = new Uint8Array(w * (r1 - r0 + 1));
      for (let r = r0; r <= r1; r++) keep.set(D.subarray(r * dn + c0, r * dn + c1 + 1), (r - r0) * w);
      (s.kept ||= new Map()).set(b, { r0, r1, c0, c1, keep });
    }
    // (cells further from the box than the field reaches are passed over, and the distance is a plain
    // square root: a hand-built place's hundred boxes were 20 ms in one go, 100 ms on a slow computer)
    const far = dmin + dspan;
    for (let r = r0; r <= r1; r++) {
      for (let col = c0; col <= c1; col++) {
        const px = s.x0 + col * dres - b.x, pz = s.z0 + r * dres - b.z;
        const qx = Math.abs(px * c - pz * sn) - b.hx, qz = Math.abs(px * sn + pz * c) - b.hz;
        if (qx >= far || qz >= far) continue;
        const ox = qx > 0 ? qx : 0, oz = qz > 0 ? qz : 0;
        const d = Math.sqrt(ox * ox + oz * oz) + Math.min(Math.max(qx, qz), 0);
        const v = Math.max(0, Math.min(255, Math.round(((d - dmin) / dspan) * 255)));
        const i = r * dn + col;
        if (v < D[i]) D[i] = v;
      }
    }
  }

  // the field under boxes that went (removable ones, already off the list) put back in a square, and the solids still there
  // that reach into it written in again
  function putBack(s, list) {
    if (!s.kept || !list.length) return;
    let touched = false;
    for (const b of [...list].reverse()) {
      const k = s.kept.get(b);
      if (!k) continue;
      const w = k.c1 - k.c0 + 1;
      for (let r = k.r0; r <= k.r1; r++) s.D.set(k.keep.subarray((r - k.r0) * w, (r - k.r0 + 1) * w), r * dn + k.c0);
      s.kept.delete(b);
      touched = true;
    }
    if (!touched) return;
    for (const b of solids) {
      const near = list.some((o) => Math.hypot(b.x - o.x, b.z - o.z) < Math.hypot(b.hx, b.hz) + Math.hypot(o.hx, o.hz) + 2 * (dspan + dmin));
      if (near) stamp(s, b);
    }
  }

  // Ground freed of the map's baked obstacles: a hand-built house whose walls stand inside the map's
  // footprint (the footprint stuck out past them as an invisible wall). Obstacle cells inside a free box
  // are dropped and the field around it is worked out again from the obstacles that stay; the house's
  // own walls then come back as solids. b: { x, z, yaw, hx, hz } like a solid.
  const frees = [];
  const FREE_R = 6;                                  // m: how far round a freed box the field is redone
  const STUMP_R = 2;                                 // (round the spot a moved or cleared map tree stood on)
  const inBox = (b, x, z) => {
    if (b._c === undefined) { b._c = Math.cos(b.yaw); b._s = Math.sin(b.yaw); }
    const c = b._c, sn = b._s, px = x - b.x, pz = z - b.z;
    return Math.abs(px * c - pz * sn) <= b.hx && Math.abs(px * sn + pz * c) <= b.hz;
  };
  // half the sides of the square round a turned box, along x and along z
  const boxReach = (b) => { const c = Math.abs(Math.cos(b.yaw)), sn = Math.abs(Math.sin(b.yaw)); return [c * b.hx + sn * b.hz, sn * b.hx + c * b.hz]; };
  // does free box b reach into sector s (with the FREE_R round it)?
  const touches = (s, b) => { const [ex, ez] = boxReach(b); return !(b.x + ex + FREE_R < s.x0 || b.x - ex - FREE_R > s.x1 || b.z + ez + FREE_R < s.z0 || b.z - ez - FREE_R > s.z1); };
  function carve(s, list) { const it = carveSteps(s, list); while (!it.next().done); }
  // free ground of the map's baked obstacles in these boxes (world.addFree), a generator for the work queue
  function* addFreeSteps(list) {
    if (!list.length) return;
    frees.push(...list);
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const f of list) {
      const [ex, ez] = boxReach(f);
      x0 = Math.min(x0, f.x - ex); x1 = Math.max(x1, f.x + ex); z0 = Math.min(z0, f.z - ez); z1 = Math.max(z1, f.z + ez);
    }
    if (mapWalls) mapWalls = mapWalls.filter((b) => (b.x >= x0 && b.x <= x1 && b.z >= z0 && b.z <= z1 && list.some((f) => inBox(f, b.x, b.z)) ? (exRemove(b), false) : true));
    // (the field is redone up to FREE_R round each box, carveSteps: a solid whose stamp reaches into that is written in again)
    const R = FREE_R + 2 * dres, near = [];
    for (const b of solids) {
      const reach = Math.hypot(b.hx, b.hz) + dspan + dmin;
      if (b.x + reach >= x0 - R && b.x - reach <= x1 + R && b.z + reach >= z0 - R && b.z - reach <= z1 + R) near.push(b);
    }
    // (a square that loads meanwhile is carved by its own load: frees has the list already)
    for (const s of [...sectors.values()]) {
      if (s.state !== 'ready' || !list.some((f) => touches(s, f))) continue;
      yield* carveSteps(s, list);
      if (s.state !== 'ready') continue;
      for (const b of near) stamp(s, b);
      if (jobs.late()) yield;
    }
  }
  // (a generator: `yield` where the work queue may stop until the next frame)
  // (pool: every free box that drops obstacle cells; R: how far round each box of list the field is redone)
  function* carveSteps(s, list, pool = frees, R = FREE_R) {
    const D = s.D, solid = Math.floor(((0 - dmin) / dspan) * 255);   // D at or below this: inside an obstacle
    const rc = Math.ceil(R / dres) + 2;
    for (const b of list) {
      // the window: the square round the turned box and FREE_R more (past that the field is as it was), not the
      // circle round it (Narva mnt, 22 Nov: ERM's long box made a 384 m window and a 65 to 95 ms sector load)
      const [ex, ez] = boxReach(b), rx = ex + R, rz = ez + R;
      if (b.x + rx < s.x0 || b.x - rx > s.x1 || b.z + rz < s.z0 || b.z - rz > s.z1) continue;
      const c0 = Math.max(0, Math.floor((b.x - rx - s.x0) / dres)), c1 = Math.min(dn - 1, Math.ceil((b.x + rx - s.x0) / dres));
      const r0 = Math.max(0, Math.floor((b.z - rz - s.z0) / dres)), r1 = Math.min(dn - 1, Math.ceil((b.z + rz - s.z0) / dres));
      // the obstacle cells that stay (outside every free box), in and round the window
      const R0 = Math.max(0, r0 - rc), R1 = Math.min(dn - 1, r1 + rc), C0 = Math.max(0, c0 - rc), C1 = Math.min(dn - 1, c1 + rc);
      const wx0 = s.x0 + C0 * dres, wx1 = s.x0 + C1 * dres, wz0 = s.z0 + R0 * dres, wz1 = s.z0 + R1 * dres;
      const near = pool.filter((f) => { const [fx, fz] = boxReach(f); return f.x + fx >= wx0 && f.x - fx <= wx1 && f.z + fz >= wz0 && f.z - fz <= wz1; });
      const w = C1 - C0 + 1, keep = new Uint8Array(w * (R1 - R0 + 1));
      for (let r = R0; r <= R1; r++) for (let c = C0; c <= C1; c++) {
        if (D[r * dn + c] > solid) continue;
        const x = s.x0 + c * dres, z = s.z0 + r * dres;
        let freed = false;
        for (let q = 0; q < near.length; q++) if (inBox(near[q], x, z)) { freed = true; break; }
        if (!freed) keep[(r - R0) * w + c - C0] = 1;
        if (c === C1 && jobs.late()) yield;
      }
      // distance to the nearest of them: two sweeps that pass on the nearest cell found so far (dead reckoning)
      const n = keep.length, px = new Int16Array(n).fill(-1), pz = new Int16Array(n), d2 = new Float32Array(n).fill(Infinity);
      for (let k = 0; k < n; k++) if (keep[k]) { px[k] = k % w; pz[k] = (k / w) | 0; d2[k] = 0; }
      const H = R1 - R0 + 1;
      const look = (k, c, r, kk) => {
        if (px[kk] < 0) return;
        const dx = c - px[kk], dz = r - pz[kk], e = dx * dx + dz * dz;
        if (e < d2[k]) { d2[k] = e; px[k] = px[kk]; pz[k] = pz[kk]; }
      };
      for (let r = 0; r < H; r++) {
        for (let c = 0; c < w; c++) {
          const k = r * w + c;
          if (c > 0) look(k, c, r, k - 1);
          if (r > 0) { look(k, c, r, k - w); if (c > 0) look(k, c, r, k - w - 1); if (c < w - 1) look(k, c, r, k - w + 1); }
        }
        if (jobs.late()) yield;
      }
      for (let r = H - 1; r >= 0; r--) {
        for (let c = w - 1; c >= 0; c--) {
          const k = r * w + c;
          if (c < w - 1) look(k, c, r, k + 1);
          if (r < H - 1) { look(k, c, r, k + w); if (c < w - 1) look(k, c, r, k + w + 1); if (c > 0) look(k, c, r, k + w - 1); }
        }
        if (jobs.late()) yield;
      }
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const k = (r - R0) * w + c - C0, i = r * dn + c;
        if (keep[k]) continue;                                            // an obstacle that stays: as it was
        // the face of an obstacle cell is taken half a cell out from its centre; past FREE_R the old value stands
        // unless it was nearer (it saw what was taken away)
        const e = Math.sqrt(d2[k]) * dres - dres / 2;
        const d = e >= R ? Math.max(R, dmin + (D[i] / 255) * dspan) : Math.max(dres / 2, e);
        D[i] = Math.max(0, Math.min(255, Math.round(((d - dmin) / dspan) * 255)));
        if (c === c1 && jobs.late()) yield;
      }
    }
  }

  // Walls that only stop what is below their top (a terrace's retaining wall: a car on the pavement runs into
  // it, a car on the terrace drives off over it): boxes { x, z, yaw, hx, hz, top } facing the street on their
  // local -z side. A car meets one while its body is more than 30 cm below the top and its middle is not past the
  // wall's back, and is put back out on the street side; one only just below the top (dropping off the terrace
  // over the wall) is eased out rather than thrown.
  // `room`: a wall of a house one drives about in (src/world/tartu/halls.js): of those the one the car is deepest in counts, not the first that is
  // met (27 Dec 2026: in a corner the wall a car slid along hid the one before it, and it went out through that).
  const LEDGE_R = 4;        // m: the widest anybody asks with
  const ledges = [], ledgesOver = overSquares(ledges, (b, o) => { const m = b.reach + LEDGE_R; o[0] = b.x - m; o[1] = b.z - m; o[2] = b.x + m; o[3] = b.z + m; });
  function ledgePush(x, z, y, r, out) {
    const over = r <= LEDGE_R ? ledgesOver(x, z) : ledges;
    let most = 0;
    for (let i = 0; i < over.length; i++) {
      const b = over[i];
      if (y > b.top + 0.1 || y < b.low || Math.abs(x - b.x) > b.reach + r || Math.abs(z - b.z) > b.reach + r) continue;
      const c = Math.cos(b.yaw), sn = Math.sin(b.yaw), dx = x - b.x, dz = z - b.z;
      const al = dx * c - dz * sn, ac = dx * sn + dz * c;              // along the box's x, along its z
      if (Math.abs(al) > b.hx + r * 0.7 || ac > b.hz) continue;
      const pen = ac + b.hz - b.dent + r - b.snug;
      if (pen <= 0) continue;
      const by = y > b.top - 0.6 ? Math.min(pen, 0.06) : pen;
      if (b.room && by <= most) continue;
      out[0] = -sn; out[1] = -c; out[2] = by; out[3] = b.k;
      if (!b.room) return true;
      most = by;
    }
    return most > 0;
  }

  function unload(s) {
    for (const f of onUnload) f(s);
    vecSectors.delete(s);
    s.vec = null;
    s.bm = null;
    s.pave = s.cover = null;
    if (last === s) last = null;
    s.H = s.S = s.D = s.buildings = s.trees = s.bushes = s.fences = s.tgrid = s.kept = s.roofs = s.rtris = s.rjob = null;
    s.state = 'idle';
  }

  // ---- decks: ribbons above the height field (overpass spans, lids over tunnels). See tools/bake/terrain.py
  const decks = (vectors.decks || []).map((d) => {
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const p of d.pts) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); z0 = Math.min(z0, p[1]); z1 = Math.max(z1, p[1]); }
    const m = (d.ws ? Math.max(...d.ws) : d.hw) + 2;
    // ws: half width at each station where it varies; rs: which sides have a railing at each station (1 left, 2 right); fw: its footways' widths, left and right
    // ri: how far inside its edge a car's side is held (a bridge with its own sides may set more, src/world/tln/lukati.js);
    // os: its railings and lamps are drawn by whoever set it (decks.js leaves them out); nr: the same, but its piers kept
    // (the Pirita bridge, src/world/tln/piritasild.js)
    return { kind: d.k, hw: d.hw, pts: d.pts, ws: d.ws || null, rs: d.rs || null, wall: d.wall || 0, pr: d.pr || null, rail: d.rail || null, w: d.w || 0, land: d.land || 0, fw: d.fw || null, b: d.b || '', name: d.n || '', tube: d.tube || 0, ri: 0.25, os: 0, nr: 0, mk: RIGA ? mitres(d.pts) : null, x0: x0 - m, z0: z0 - m, x1: x1 + m, z1: z1 + m, whole: (BORN_NEW && !RIGA) || d.wh === 1, wedges: [], corners: null };
  });
  // whole: a wheel stands on it as it is drawn (onWhole): all of a city made since, and in Tartu and Tallinn those not by a timed lap (tools/bake/lids.py).
  // (Riga's bridges have a way of their own past a piece's end: onNext, mitres)
  for (const d of decks) if (d.whole) wedgesOf(d);
  function wedgesOf(d) {
    const P = d.pts, n = P.length, E = new Float64Array(n * 4), wide = (i) => (d.ws ? d.ws[i] : d.hw), long = (i) => Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]);
    for (let i = 0; i < n; i++) {                          // (its corners as decks.js draws them)
      const a = P[Math.max(i - 1, 0)], b = P[Math.min(i + 1, n - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * wide(i), nz = (b[0] - a[0]) / l * wide(i);
      E[i * 4] = P[i][0] + nx; E[i * 4 + 1] = P[i][1] + nz; E[i * 4 + 2] = P[i][0] - nx; E[i * 4 + 3] = P[i][1] - nz;
    }
    const at = new Set();
    for (let i = 1; i < n - 1; i++) {
      const p = long(i - 1), q = long(i), c = ((P[i][0] - P[i - 1][0]) * (P[i + 1][0] - P[i][0]) + (P[i][1] - P[i - 1][1]) * (P[i + 1][1] - P[i][1])) / (p * q || 1);
      const reach = wide(i) * Math.sqrt(Math.max(0, 1 - c) / Math.max(0.05, 1 + c));                 // (hw times the tangent of half the bend)
      if (reach > 0.18 * p || reach > 0.18 * q) { at.add(i - 1); at.add(i); }
    }
    d.wedges = [...at]; d.corners = at.size ? E : null;
  }
  const hit = { y: 0, lat: 0, nx: 0, nz: 0, deck: null, seg: 0, hw: 0 };
  const cand = { y: 0, lat: 0, nx: 0, nz: 0, seg: 0, hw: 0 };
  // Whether the point lies on piece i of a deck too, or on what follows it (its half widths W, or hw all along).
  function onNext(P, W, hw, i, x, z) {
    const a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz);
    const s = ((x - a[0]) * dx + (z - a[1]) * dz) / l, lat = Math.abs((z - a[1]) * dx - (x - a[0]) * dz) / l;
    return s > -(l < 12.49 ? 2.5 : 0.2 * l) && (s < l || i < P.length - 2) && lat < (W ? Math.min(W[i], W[i + 1]) : hw);
  }
  // Where deck d is over the point: fills "cand" and returns true.
  // (Riga, whose bridges have a station every 6 to 12 m: a point past a piece's end that is on the next piece's own length is that one's, or a
  // sloping deck is level for a fifth of each piece and then a step of up to 30 cm; and a ramp that goes round over itself has two heights at a
  // point: the one under yMax. tools/riga/bridgecheck.py. The other cities' records were driven as it is without.)
  function onDeck(d, x, z, yMax) {
    if (d.whole) return onWhole(d, x, z);
    const P = d.pts, W = d.ws;
    for (let i = 0; i < P.length - 1; i++) {
      const a = P[i], b = P[i + 1];
      const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz;
      let t = ((x - a[0]) * dx + (z - a[1]) * dz) / l2;
      const wedge = RIGA && l2 < 156 ? 2.5 / Math.sqrt(l2) : 0.2;        // (how far past a piece's end its corner on the outside of a bend goes: 2.5 m in Riga, whose pieces are of 2 to 12 m)
      if (t < -wedge || t > 1 + wedge) continue;
      if (RIGA && t > 1 && i < P.length - 2 && (x - b[0]) * (P[i + 2][0] - b[0]) + (z - b[1]) * (P[i + 2][1] - b[1]) >= 0) continue;
      if (RIGA && t < 0 && i > 0 && (x - a[0]) * (a[0] - P[i - 1][0]) + (z - a[1]) * (a[1] - P[i - 1][1]) <= 0) continue;
      const l = Math.sqrt(l2), nx = -dz / l, nz = dx / l;
      const lat = (x - a[0]) * nx + (z - a[1]) * nz;
      const tc = t < 0 ? 0 : t > 1 ? 1 : t;
      const hw = W ? W[i] + (W[i + 1] - W[i]) * tc : d.hw;           // a deck can change width along its length
      if (lat < -hw || lat > hw) continue;
      if ((t < 0 && i > 0) || (t > 1 && i < P.length - 2)) { if (t < -wedge || t > 1 + wedge) continue; }     // on the outside of a bend no segment has it squarely
      else if (t < -0.15 || t > 1.15) continue;              // (a hand's breadth past the end: the next deck starts there)
      t = tc;
      // (Riga: at a bend two pieces meet on the line that halves it, as they are drawn, or a wide sloping bridge had a step of 5 to 20 cm there on its inner side)
      const K = d.mk;
      if (K && (K[i] !== 0 || K[i + 1] !== 0)) {
        const s = l - lat * (K[i] + K[i + 1]);
        if (s > 0.2 * l) {
          t = ((x - a[0]) * dx + (z - a[1]) * dz) / l;
          t = (t - lat * K[i]) / s;
          if (t > 1 && i < P.length - 2 && onNext(P, W, d.hw, i + 1, x, z)) continue;
          t = t < 0 ? 0 : t > 1 ? 1 : t;
        }
      }
      // heights run from the left edge to the right edge of the deck
      const m = a.length - 3, f = Math.min(m - 1e-6, ((hw - lat) / (2 * hw)) * m), j = 2 + Math.floor(f), u = f - Math.floor(f);
      const ya = a[j] + (a[j + 1] - a[j]) * u, yb = b[j] + (b[j + 1] - b[j]) * u;
      if (RIGA && ya + (yb - ya) * t >= yMax) continue;
      cand.y = ya + (yb - ya) * t; cand.lat = lat; cand.nx = nx; cand.nz = nz; cand.seg = i; cand.hw = hw;
      return true;
    }
    return false;
  }
  // The same in the cities made since and away from the older ones' laps (whose bridges are as they were driven), as the bridge is drawn: the segment that has the point
  // squarely, before one that only reaches it past its own end. Each reached a fifth of its length into the next one at its own end's height, so
  // a 12 m piece on a slope of 4 % ended in a step of 10 cm: 3,700 of over 3 cm on Helsinki's bridges, and a lip before many a bridge's end.
  function onWhole(d, x, z) {
    const P = d.pts, W = d.ws, n = P.length - 1;
    let seg = -1, past = 0, t0 = 0;                                      // (what reaches the point past its end, and how far on the last one had it)
    for (let i = 0; i < n; i++) {
      const a = P[i], b = P[i + 1];
      const dx = b[0] - a[0], dz = b[1] - a[1], l2 = dx * dx + dz * dz;
      const t = ((x - a[0]) * dx + (z - a[1]) * dz) / l2;
      if (seg === i - 1 && past > 0 && t >= 0 && seg !== n - 1) seg = -1;    // (not on the outside of the bend between the two)
      if (t >= -0.2 && t <= 1.2) {
        const l = Math.sqrt(l2), lat = ((z - a[1]) * dx - (x - a[0]) * dz) / l, tc = t < 0 ? 0 : t > 1 ? 1 : t;
        const hw = W ? W[i] + (W[i + 1] - W[i]) * tc : d.hw;
        if (lat >= -hw && lat <= hw) {
          if (t === tc) return deckTop(d, i, t, lat, hw, -dz / l, dx / l);
          if (seg < 0 && (t < 0 ? (i ? t0 > 1 : t >= -0.15) : i < n - 1 || t <= 1.15)) { seg = i; past = t < 0 ? -1 : 1; }
        }
      }
      t0 = t;
    }
    if (seg < 0) return d.wedges.length !== 0 && onWedge(d, x, z);
    const a = P[seg], b = P[seg + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.sqrt(dx * dx + dz * dz), t = past < 0 ? 0 : 1;
    return deckTop(d, seg, t, ((z - a[1]) * dx - (x - a[0]) * dz) / l, W ? W[seg + t] : d.hw, -dz / l, dx / l);
  }
  function deckTop(d, i, t, lat, hw, nx, nz) {
    const a = d.pts[i], b = d.pts[i + 1];
    const m = a.length - 3, f = Math.min(m - 1e-6, ((hw - lat) / (2 * hw)) * m), j = 2 + Math.floor(f), u = f - Math.floor(f);
    const ya = a[j] + (a[j + 1] - a[j]) * u, yb = b[j] + (b[j + 1] - b[j]) * u;
    cand.y = ya + (yb - ya) * t; cand.lat = lat; cand.nx = nx; cand.nz = nz; cand.seg = i; cand.hw = hw;
    return true;
  }
  // A bridge as wide as Helsinki's streets has metres on the outside of a bend that no segment has squarely, and a wheel fell through the
  // tarmac drawn there. Where that is, its segments are asked by their drawn corners too.
  function onWedge(d, x, z) {
    const P = d.pts, W = d.ws, E = d.corners;
    for (let k = 0; k < d.wedges.length; k++) {
      const i = d.wedges[k], e = i * 4, a = P[i], b = P[i + 1];
      // how far on between its two ends, each a line from corner to corner, then how far across from the left
      const ax = E[e + 2] - E[e], az = E[e + 3] - E[e + 1], bx = E[e + 6] - E[e + 4], bz = E[e + 7] - E[e + 5];
      const p = ((x - E[e]) * az - (z - E[e + 1]) * ax) / Math.sqrt(ax * ax + az * az), q = ((x - E[e + 4]) * bz - (z - E[e + 5]) * bx) / Math.sqrt(bx * bx + bz * bz);
      const s = p - q, t = p / s;
      if (s === 0 || !(t >= 0 && t <= 1)) continue;
      const lx = E[e] + (E[e + 4] - E[e]) * t, lz = E[e + 1] + (E[e + 5] - E[e + 1]) * t, rx = E[e + 2] + (E[e + 6] - E[e + 2]) * t - lx, rz = E[e + 3] + (E[e + 7] - E[e + 3]) * t - lz;
      const f = ((x - lx) * rx + (z - lz) * rz) / (rx * rx + rz * rz);
      if (!(f >= 0 && f <= 1)) continue;
      const m = a.length - 3, g = Math.min(m - 1e-6, f * m), j = 2 + Math.floor(g), u = g - Math.floor(g);
      const ya = a[j] + (a[j + 1] - a[j]) * u, yb = b[j] + (b[j + 1] - b[j]) * u, l = Math.sqrt(rx * rx + rz * rz);
      cand.y = ya + (yb - ya) * t; cand.hw = W ? W[i] + (W[i + 1] - W[i]) * t : d.hw; cand.lat = cand.hw * (1 - 2 * f); cand.nx = -rx / l; cand.nz = -rz / l; cand.seg = i;
      return true;
    }
    return false;
  }
  // (each list by the squares of ground its boxes lie over: oversquares.js. Looked up again as a square of the map comes, for a
  // place may have changed a deck's box before that)
  const decksOver = overSquares(decks);
  // The deck over the point, if any: fills "hit" and returns true. Decks can be stacked (a viaduct over
  // the lid of a tunnel), so of those over the point it is the highest one that is below yMax; with
  // low set (and the terrain height t), spans with room to drive under do not count.
  function deckAt(x, z, yMax = Infinity, low = false, t = 0) {
    const over = decksOver(x, z);
    let found = false;
    for (let k = 0; k < over.length; k++) {
      const d = over[k];
      if (x < d.x0 || x > d.x1 || z < d.z0 || z > d.z1) continue;
      if (!onDeck(d, x, z, yMax) || cand.y >= yMax || (found && cand.y <= hit.y)) continue;
      if (low && d.kind === 1 && cand.y - t > 1.5 && !(RIGA && d.wall)) continue;          // (Riga's highways on dams: no road under them, so their lines and lamps are up there)
      hit.y = cand.y; hit.lat = cand.lat; hit.nx = cand.nx; hit.nz = cand.nz; hit.seg = cand.seg; hit.hw = cand.hw; hit.deck = d;
      found = true;
    }
    return found;
  }
  const UNDER = 1.1;        // a car lower than this below a deck is on the ground under it (1.5 m with what the physics adds)
  const TREE_FREE = 3, TREE_PART = 0.3;
  const NO_ROOF = 2.2;       // m: how tall a fence, a garden wall or a parked car is taken to be by a car in the air
  const ROOF_UP = 0.9;      // a car asking from this far over the ground can be on a roof (the physics asks from 0.4 over its wheels)
  const ROOF_MAKE = 1.6;    // ...and from this far its map square's roofs are put in their grid when it is at a house (a car that hops on the street asks too)
  const ROOF_AHEAD = 3;     // ...and from this far, in the work queue ahead of need, wherever it is in the square
  let roofMake = true, roofAhead = false, roofAsked = false;
  const tops = new Map();      // vehicles a car can stand on (setTops)
  let topCount = 0;

  // Piers under the long spans: [x, z, along x, along z, half width across, top, half thickness along, give]. Only a car
  // below the deck meets them. give: metres of the car's own margin (the radius it is asked with) taken back, so a thin
  // leg stops a car's side where it is drawn (Rapla's supermoto pylons)
  const PIER_HALF = 0.45;
  // (looked up by the square they stand in: Helsinki's meets, walls and rides have a thousand posts, and every question went over them all)
  const piers = [], piersOver = overSquares(piers, (p, o) => { const m = p[4] + 4; o[0] = p[0] - m; o[1] = p[1] - m; o[2] = p[0] + m; o[3] = p[1] + m; });
  for (const d of decks) {
    for (const [px, pz, n] of d.pr || []) {
      const P = d.pts;
      let k = 0, best = Infinity;
      for (let i = 0; i < P.length; i++) { const q = Math.hypot(P[i][0] - px, P[i][1] - pz); if (q < best) { best = q; k = i; } }
      const a = P[Math.max(k - 1, 0)], b = P[Math.min(k + 1, P.length - 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      const ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, half = (d.ws ? d.ws[k] : d.hw) * (RIGA && d.wall ? 1 : 0.8), top = Math.min(P[k][2], P[k][P[k].length - 1]);
      if (!n) piers.push([px, pz, ux, uz, half, top, PIER_HALF, 0]);
      // (n: a row of so many columns across, each met by itself: src/world/riga/bridgelook.js draws them)
      else for (let j = 0; j < n; j++) { const o = n > 1 ? ((2 * j) / (n - 1) - 1) * (half - PIER_HALF) : 0; piers.push([px - uz * o, pz + ux * o, ux, uz, PIER_HALF, top, PIER_HALF, 0]); }
    }
  }
  function pierPush(x, z, y, r, out) {
    const over = piersOver(x, z);
    for (let k = 0; k < over.length; k++) {
      const p = over[k];
      if (Math.abs(x - p[0]) > p[4] + 4 || Math.abs(z - p[1]) > p[4] + 4 || y > p[5] - UNDER) continue;
      const dx = x - p[0], dz = z - p[1];
      const al = dx * p[2] + dz * p[3], ac = -dx * p[3] + dz * p[2];          // along the bridge, across it
      const qa = Math.abs(al) - p[6], qc = Math.abs(ac) - p[4];
      const dist = Math.hypot(Math.max(qa, 0), Math.max(qc, 0)) + Math.min(Math.max(qa, qc), 0) + p[7];
      if (dist >= r) continue;
      // out through the nearer face
      let na, nc;
      if (qa > 0 || qc > 0) { na = Math.max(qa, 0) * Math.sign(al); nc = Math.max(qc, 0) * Math.sign(ac); const l = Math.hypot(na, nc) || 1; na /= l; nc /= l; }
      else if (qa > qc) { na = Math.sign(al) || 1; nc = 0; } else { na = 0; nc = Math.sign(ac) || 1; }
      out[0] = na * p[2] - nc * p[3]; out[1] = na * p[3] + nc * p[2]; out[2] = r - dist; out[3] = p[8] || 0;
      return true;
    }
    return false;
  }

  // Places where every obstacle reads a little nearer than baked (see addGrow): { x0, z0, x1, z1, by, edge }
  const grows = [];
  function growAt(x, z) {
    let g = 0;
    for (let k = 0; k < grows.length; k++) {
      const b = grows[k];
      if (x <= b.x0 || x >= b.x1 || z <= b.z0 || z >= b.z1) continue;
      // full inside, easing to nothing over the last metre to the rectangle's sides (no step for the gradient)
      const t = Math.min(x - b.x0, b.x1 - x, z - b.z0, b.z1 - z) / b.edge;
      g += t >= 1 ? b.by : b.by * t * t * (3 - 2 * t);
    }
    return g;
  }

  const bumps = [], bumpsOver = overSquares(bumps);
  // (kerbs: leave out the shapes marked noKerb, ground dug or raised in steps too tall to be a kerb, such as a
  // tunnel's floor under a deck (src/world/tln/velodroom.js): a car on the deck over it meets no kerb there, and one
  // down in it meets the sides as it meets a trench in the map's own ground)
  function bumpAt(x, z, kerbs = false) {
    const over = bumpsOver(x, z);
    let h = 0;
    for (let k = 0; k < over.length; k++) {
      const b = over[k];
      if (kerbs && b.noKerb) continue;
      if (x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) h += b.at(x, z);
    }
    return h;
  }

  // Hand-built roofs a car can drive on (ERM, 23 Nov): { x0, z0, x1, z1, at(x, z) -> top, or -Infinity where
  // there is none }. Like a deck: a car up level with one (or above it) stands on it, one well below it is on the
  // ground under it.
  const slabs = [], slabsOver = overSquares(slabs), ceilings = [];
  let ceilClose = 1;                             // (of the last ceiling found)
  function slabAt(x, z, yMax) {
    let y = -Infinity;
    const over = slabsOver(x, z);
    for (let k = 0; k < over.length; k++) {
      const b = over[k];
      if (x < b.x0 || x > b.x1 || z < b.z0 || z > b.z1) continue;
      const t = b.at(x, z);
      if (t < yMax && t > y) y = t;
    }
    return y;
  }

  const rectDist = (s, x, z) => Math.hypot(Math.max(s.x0 - x, 0, x - s.x1), Math.max(s.z0 - z, 0, z - s.z1));
  // (a square kept by `hold` in update: { x, z, r } or a list of such, an entry null)
  const held = (s, hold) => {
    if (!hold) return false;
    if (!Array.isArray(hold)) return rectDist(s, hold.x, hold.z) < hold.r;
    for (let k = 0; k < hold.length; k++) { const h = hold[k]; if (h && rectDist(s, h.x, h.z) < h.r) return true; }
    return false;
  };
  let sdfNear = () => 12;
  const ring = meta.boundary;
  function inMap(x, z) {
    let inside = false;
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const a = ring[i], b = ring[j];
      if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) inside = !inside;
    }
    return inside;
  }
  const tmpN = [0, 0];

  const world = {
    meta, vectors, walls, sectors, coarse: C, decks,
    squareAt: find,    // the map square a point lies in, once it is loaded; null until then
    onRoof: false,
    topHit: null,      // the vehicle whose top groundAt last gave (see setTops)
    onSectorLoad(f) { onLoad.push(f); },
    // (those that level the square's own heights, s.H: before the square is ready, in steps, so nobody stands on the ground as it was)
    onSectorGround(f) { onGround.push(f); },
    // f(s): a promise of what the square is not ready without (its kerbs: src/world/hml/walks.js), asked with its own file
    onSectorAsk(f) { onAsk.push(f); },
    onSectorUnload(f) { onUnload.push(f); },
    pending: () => loading,
    // the loaded map squares that brought their own vectors (see SV above)
    vecSectors: () => vecSectors,

    // Keep trees out of a rectangle in sectors loaded from now on (call before the sectors load).
    // (a house one drives into stands there: its own old garden beds go too)
    cleared: (x, z) => clearings.some((c) => c.bushes === true && c.test?.(x, z)),
    addClearing(r) { clearings.push(r); },          // { x0, z0, x1, z1 }, or { test(x, z) } for any shape ({ test, bushes: true }: the hand-placed bushes too; bushes: f(x, z) for its own test)
    // Move walls of the map's houses (see moveWalls; call before the sectors load).
    addWallMove(m) { wallMoves.push(m); },
    // Move map trees: f(x, z) returns the new [x, z] or null (call before the sectors load).
    addTreeMove(f) { treeMoves.push(f); },
    // Plant trees: [[x, z, height, crown, type]] (call before the sectors load).
    addTrees(list) { treeAdds.push(...list); },
    // Plant bushes: [[x, z, height]] (call before the sectors load).
    addBushes(list) {
      const S = meta.sector.size, G0 = meta.sector.grid0;
      const flat = typeof list[0] === 'number';                 // [[x, z, h], ...] or flat [x, z, h, ...]
      for (let i = 0; i < list.length; i += flat ? 3 : 1) {
        const x = flat ? list[i] : list[i][0], z = flat ? list[i + 1] : list[i][1], h = flat ? list[i + 2] : list[i][2];
        const k = `${Math.floor((x - G0) / S)}_${Math.floor((z - G0) / S)}`;
        let a = bushAdds.get(k);
        if (!a) bushAdds.set(k, (a = []));
        a.push(x, z, h);
      }
    },

    // Make boxes solid for the cars ({ x, z, yaw, hx, hz }: centre, rotation of the local x axis, half sizes; `high`: a barrier whose shadow a
    // street lamp throws, that tall, src/lamplight.js: it says nothing to a car).
    addSolids(list) {
      solidRev++;
      solids.push(...list);
      for (const b of list) exAdd(b);
      for (const s of sectors.values()) if (s.state === 'ready') for (const b of list) stamp(s, b);
    },
    // the same in steps, from a build in the work queue: `yield* world.addSolidsSteps(list)`. A place's two hundred boxes were 40 ms
    // in one go on an old laptop (24 Dec 2026). The exact ones stop a car at once; a square that comes in meanwhile writes them all in itself
    *addSolidsSteps(list) {
      solidRev++;
      solids.push(...list);
      for (const b of list) exAdd(b);
      for (const s of [...sectors.values()]) for (let i = 0; i < list.length && s.state === 'ready'; i++) { stamp(s, list[i]); if ((i & 3) === 3 && jobs.late()) yield; }
    },
    // Stones the cars feel as shapes (src/cars/stones.js): each { x, z, a, b, cs, sn, h, gy }, a dome on an
    // ellipse of half axes a, b turned by (cs, sn), h high at its rim's top scale, on ground at height gy.
    addStones(list) {
      for (const st of list) {
        const k = xkey(Math.floor(st.x / XC), Math.floor(st.z / XC));
        let a = stoneGrid.get(k);
        if (!a) stoneGrid.set(k, (a = []));
        a.push(st);
      }
      stoneCount += list.length;
    },
    get stoneCount() { return stoneCount; },
    // The stones that come within reach of (x, z), into out.
    stonesNear(x, z, reach, out) {
      out.length = 0;
      if (stoneCount === 0) return out;
      const R = reach + STONE_MAX;
      const c0 = Math.floor((x - R) / XC), c1 = Math.floor((x + R) / XC), r0 = Math.floor((z - R) / XC), r1 = Math.floor((z + R) / XC);
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const a = stoneGrid.get(xkey(c, r));
        if (a === undefined) continue;
        for (let i = 0; i < a.length; i++) { const st = a[i]; if (Math.abs(st.x - x) <= R && Math.abs(st.z - z) <= R) out.push(st); }
      }
      return out;
    },
    // Walls that only stop cars below their top (see ledgePush).
    // Make obstacles in a rectangle reach out by metres further (a house that cars should keep a little
    // further from than its baked footprint): { x0, z0, x1, z1, by, edge = 1 }.
    addGrow(r) { grows.push({ edge: 1, ...r }); },
    // (`low`: and only cars above that, as the TV tower lift's sides up at the terrace: src/world/towerlift.js)
    // (`give(ledge, speed, overlap, dt)`: a barrier that gives, src/world/tln/lukati.js: a car closing on it at that
    // speed (m/s) and that far into its face presses the face back; it sets ledge.dent (m) and returns null (a hard
    // wall after all) or { depth, dv, hit }: how far the car is still put back, how much of its speed into the barrier
    // this step takes off, and how hard a knock that was (car.hit). Such a ledge is kept as it was passed, so its own
    // code sees the dent. `snug`: how much nearer than the usual quarter metre a car's side comes to its face)
    addLedges(list) {
      for (const b of list) {
        const q = b.give ? b : { ...b };
        if (q.low === undefined) q.low = -Infinity;
        q.reach = Math.hypot(b.hx, b.hz); q.dent = q.dent || 0; q.snug = q.snug || 0;
        q.k = ledges.length;
        ledges.push(q);
      }
    },
    // More piers (a bridge a place adds itself, src/world/rpl/supermoto.js): [x, z, across-its-thin-side x, z, half length, top,
    // half thickness (0.45), give (0)]
    addPiers(list) { for (const p of list) piers.push([p[0], p[1], p[2], p[3], p[4], p[5], p[6] ?? PIER_HALF, p[7] ?? 0, p[8] ?? 0]); },
    ledgeGive(k, v, pen, dt) { const b = ledges[k]; return b && b.give ? b.give(b, v, pen, dt) : null; },
    // A circle of radius r round (x, z), at height y, against those walls: writes the push direction and depth to
    // out[0..2], the wall's number to out[3], and returns true.
    ledgePush(x, z, y, r, out) { return ledges.length !== 0 && ledgePush(x, z, y, r, out); },
    // Free ground of the map's baked obstacles in these boxes ({ x, z, yaw, hx, hz }), now and whenever a
    // sector loads again; the solids are written in again after. For hand-built houses whose walls stand
    // inside the map's footprint: free the strip between, and add the house's walls with addSolids.
    // (only the map squares the boxes reach, and only the solids that reach the ground carved: the TV tower's ring of
    // 48 boxes in Tallinn, built while driving, re-stamped every solid into every loaded square, 95 to 120 ms in one
    // step, the Pirita lap's longest hitch of 30 Nov 2026. Built while driving: `yield* world.addFreeSteps(list)` in a job)
    addFree(list) { const it = addFreeSteps(list); while (!it.next().done); },
    addFreeSteps,
    // Take away boxes added with removable: true: the field under each is put back as it was, and
    // the solids still there that reach into it are written in again. That is for what breaks once. Walls that come and go have a
    // `low` side instead (-1e4: down to the ground and under it): they are met as exact boxes alone and never are in the field, which
    // keeps whatever is neither, an unseen wall where one stood (2 Jan 2027, Biķernieki's start straight).
    removeSolids(list) {
      solidRev++;
      for (const b of list) { const k = solids.indexOf(b); if (k >= 0) { solids.splice(k, 1); exRemove(b); } }
      for (const s of sectors.values()) if (s.state === 'ready') putBack(s, list);
    },

    // Start loading sectors within rLoad of the point, drop those beyond rKeep
    // (but never those within hold.r of hold, e.g. the parked car while the intro drone flies elsewhere; hold can be
    // a list of such, an entry null: the Majoraadi stage's squares while it is built behind the loading bar too).
    // along: [[x, z], ...] or null, more points treated as the first one (the Majoraadi stage's line: what any spot of
    // it would load is loaded and kept; s.d stays the distance from x, z). keepOnly: the points only keep what a drive
    // along them loaded (a hotlap of the Pirita-Kose lap, main.js groundHold: the first lap loads the map as any drive
    // does, and from the second on nothing is let go and loaded again, Martin 1 Dec 2026)
    // ahead: { n, xz } points the car will be at in the next seconds (Hämeenlinna, ChatGPT's plan of 21 Dec 2026, #2274:
    // "Predict the next turn without expanding memory"): the same squares load and go as before, only their order changes,
    // a square near a point ahead coming before one as near behind the car (80 m of its own distance kept first)
    // too: { x, z, r } a second place that is loaded as well (the car, while the view stands elsewhere: src/drone.js)
    update(x, z, rLoad, rKeep, hold = null, along = null, keepOnly = false, ahead = null, too = null) {
      // (some 800 squares in Helsinki, two figures written on each: every fourth frame does, as a square is 128 m wide and more, and at
      // once where the place asked about has gone 8 m or another rule asks; 27 Dec 2026)
      if (--upIn > 0 && Math.abs(x - upX) + Math.abs(z - upZ) < 8 && Math.abs(upR - rLoad) < 20 && Math.abs(upK - rKeep) < 20 && upA === along) return;
      upIn = 4; upX = x; upZ = z; upR = rLoad; upK = rKeep; upA = along;
      const want = [];
      for (const s of sectors.values()) {
        s.d = rectDist(s, x, z);
        if (ahead && ahead.n) {
          let ad = Infinity;
          for (let i = 0; i < ahead.n; i++) { const e = rectDist(s, ahead.xz[2 * i], ahead.xz[2 * i + 1]); if (e < ad) ad = e; }
          s.pri = s.d < 80 ? s.d : Math.max(80, Math.min(s.d, 80 + ad));
        } else s.pri = s.d;
        if (along && s.alongFor !== along) { s.alongFor = along; s.alongD = Math.min(...along.map(([px, pz]) => rectDist(s, px, pz))); }
        let d = along && !keepOnly ? Math.min(s.d, s.alongD) : s.d;
        if (too !== null) { const e = rectDist(s, too.x, too.z); if (e < too.r) { d = 0; s.pri = Math.min(s.pri, e); } else if (e < too.r + 200) d = Math.min(d, rKeep); }
        // (its roofs for a car made in the queue before the car stands at a wall there, which made them at once: 60 ms by
        // Vabaduse väljak's houses, 23 Dec 2026)
        if (s.state === 'ready' && s.d < 60 && !s.rtris && !s.rjob && s.buildings) roofTris(s, false);
        if ((s.state === 'idle' || (s.state === 'failed' && performance.now() > s.askAt)) && d < rLoad) want.push(s);      // (one that did not come: again after 10 s)
        else if (s.state === 'ready' && d > rKeep && !held(s, hold) && !(keepOnly && along && s.alongD < rLoad)) unload(s);
      }
      want.sort((a, b) => a.pri - b.pri || a.d - b.d);
      for (const s of want) { if (loading >= 3) break; load(s); }
    },

    // Load everything within r of the point and wait for it.
    loadAround(x, z, r) {
      const jobs = [];
      for (const s of sectors.values()) {
        if (rectDist(s, x, z) >= r) continue;
        if (s.state === 'idle' || s.state === 'failed') jobs.push(load(s));
        else if (s.state === 'loading') jobs.push(s.promise);
      }
      return Promise.all(jobs);
    },

    // A loaded map square by its number, null while it is on its way: what came with it lies on it (src/world/roadwear.js).
    squareOf(sx, sz) { const s = sectors.get(key(sx, sz)); return s !== undefined && s.state === 'ready' ? s : null; },
    // A square's pavements (src/world/tln/pave.js): undefined while the square is not in.
    paveOf(sx, sz) {
      const s = sectors.get(key(sx, sz));
      // (not before the square's ground is whole: a jump across the map does what the places queue at once, and a tile laid while its square was still
      // on its way took the far ground's heights, a pavement 30 cm over the street on Alberta iela; 25 Dec 2026)
      return s === undefined || s.state === 'failed' ? null : s.state === 'ready' ? s.pave || null : undefined;
    },

    // True when the ground under the point is available in full detail (or never will be).
    ready(x, z) {
      if (find(x, z) !== null) return true;
      const s = sectors.get(key(Math.floor((x - G0) / S), Math.floor((z - G0) / S)));
      return s === undefined || s.state === 'failed';
    },

    coarseHeight(x, z) {
      let fx = (Math.max(co.x0, Math.min(co.x1, x)) - co.x0) / co.res;
      let fz = (Math.max(co.z0, Math.min(co.z1, z)) - co.z0) / co.res;
      let c = Math.floor(fx), r = Math.floor(fz);
      if (c >= co.nx - 1) c = co.nx - 2;
      if (r >= co.nz - 1) r = co.nz - 2;
      fx -= c; fz -= r;
      const i = r * co.nx + c;
      const a = C[i], b = C[i + 1], d = C[i + co.nx], e = C[i + co.nx + 1];
      return ((a * (1 - fx) + b * fx) * (1 - fz) + (d * (1 - fx) + e * fx) * fz) * hs + hoff;
    },

    // Terrain height (river bed included) at world x,z.
    heightAt(x, z) {
      const s = find(x, z);
      if (s === null) return this.coarseHeight(x, z);
      let fx = (x - s.x0) / hres, fz = (z - s.z0) / hres;
      let c = Math.floor(fx), r = Math.floor(fz);
      if (c >= hn - 1) c = hn - 2;
      if (r >= hn - 1) r = hn - 2;
      fx -= c; fz -= r;
      const H = s.H, i = r * hn + c;
      const a = H[i], b = H[i + 1], d = H[i + hn], e = H[i + hn + 1];
      const h = ((a * (1 - fx) + b * fx) * (1 - fz) + (d * (1 - fx) + e * fx) * fz) * hs + hoff;
      return bumps.length === 0 ? h : h + bumpAt(x, z);
    },

    // The map's own heights alone, no raised shape of any kind on them (for a shape that works its rise out from them: src/world/hel/tunnels.js)
    rawAt(x, z) {
      const s = find(x, z);
      if (s === null) return this.coarseHeight(x, z);
      const fx = (x - s.x0) / hres, fz = (z - s.z0) / hres, c = Math.min(hn - 2, Math.floor(fx)), r = Math.min(hn - 2, Math.floor(fz)), H = s.H, i = r * hn + c, u = fx - c, v = fz - r;
      return ((H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + hn] * (1 - u) + H[i + hn + 1] * u) * v) * hs + hoff;
    },

    // How far the ground as a phone draws it, from every `step`th of its points, stands over that sheet: 0 where it does not, or where its square is not in
    drawnOver(x, z, step) {
      const s = find(x, z);
      if (s === null) return 0;
      const fx = (x - s.x0) / hres, fz = (z - s.z0) / hres, c = Math.min(hn - 2, Math.floor(fx)), r = Math.min(hn - 2, Math.floor(fz)), H = s.H, i = r * hn + c, u = fx - c, v = fz - r;
      const h = (H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + hn] * (1 - u) + H[i + hn + 1] * u) * v;
      const C = Math.min(hn - 1 - step, c - (c % step)), R = Math.min(hn - 1 - step, r - (r % step)), k = R * hn + C, a = (fx - C) / step, b = (fz - R) / step, A = H[k], B = H[k + step], D = H[k + step * hn], E = H[k + step * hn + step];
      return Math.max(0, (a + b <= 1 ? A + (B - A) * a + (D - A) * b : E + (D - E) * (1 - a) + (B - E) * (1 - b)) - h) * hs;      // (the two triangles of indexFor, src/world/terrain.js)
    },

    // The same without the kerbs, what they stand on: heightAt less kerbAt, neither of them asked (a square's walks are laid by
    // tens of thousands of such points)
    bareAt(x, z) {
      const s = find(x, z);
      if (s === null) return this.coarseHeight(x, z);
      let fx = (x - s.x0) / hres, fz = (z - s.z0) / hres;
      let c = Math.floor(fx), r = Math.floor(fz);
      if (c >= hn - 1) c = hn - 2;
      if (r >= hn - 1) r = hn - 2;
      fx -= c; fz -= r;
      const H = s.H, i = r * hn + c;
      let h = ((H[i] * (1 - fx) + H[i + 1] * fx) * (1 - fz) + (H[i + hn] * (1 - fx) + H[i + hn + 1] * fx) * fz) * hs + hoff;
      if (bumps.length === 0) return h;
      const over = bumpsOver(x, z);
      for (let k = 0; k < over.length; k++) { const b = over[k]; if (b.noKerb && x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) h += b.at(x, z); }
      return h;
    },

    // Small raised shapes on top of the height field (kerbs finer than its 2 m grid): each is
    // { x0, z0, x1, z1, at(x, z) -> metres }.
    addBump(b) { bumps.push(b); },
    // A ceiling over drivable ground below it, for the camera (a tunnel under a deck: src/world/tln/velodroom.js):
    // { x0, z0, x1, z1, at(x, z, y) -> its height over a point at height y, or Infinity where there is none }.
    // (close: how much of a tunnel's shorter distance the camera takes there, 1 unless it says so: a wide hall needs little of it)
    addCeiling(b) { ceilings.push(b); },
    ceilClose: () => ceilClose,
    // The lowest ceiling over (x, z) above height y, Infinity where there is none.
    ceilAt(x, z, y) {
      let c = Infinity;
      for (let k = 0; k < ceilings.length; k++) {
        const b = ceilings[k];
        if (x < b.x0 || x > b.x1 || z < b.z0 || z > b.z1) continue;
        const t = b.at(x, z, y);
        if (t > y && t < c) { c = t; ceilClose = b.close ?? 1; }
      }
      return c;
    },
    // Whether a point stands in a hall whose light is baked, the shade of its nooks with it (`lit` of its ceiling: src/world/tartu/halls.js)
    litRoom(x, y, z) {
      for (let k = 0; k < ceilings.length; k++) { const b = ceilings[k]; if (b.lit && x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1 && b.at(x, z, y) < Infinity) return true; }
      return false;
    },
    // The height of the ceiling over a point in any building one drives into (`lit`, or `indoor` of its ceiling), 0 where it is in none: src/cars/roomlight.js
    roomOver(x, y, z) {
      for (let k = 0; k < ceilings.length; k++) { const b = ceilings[k]; if ((b.lit || b.indoor) && x >= b.x0 && x <= b.x1 && z >= b.z0 && z <= b.z1) { const c = b.at(x, z, y); if (c < Infinity) return c; } }
      return 0;
    },
    // A drivable roof (see slabs): { x0, z0, x1, z1, at(x, z) }.
    addSlab(b) { slabs.push(b); },
    // Leave a house's roofs out of the roof grids (see noRoofs): [{ base, x0, z0, x1, z1, test }]. A square whose grids
    // are made already gets them made again.
    dropRoofs(list) {
      noRoofs.push(...list);
      for (const s of sectors.values()) { s.roofs = null; if (s.rtris) s.rtris = s.rjob = null; }
    },
    // The ground alone (no kerb) of a square stretch of a loaded map square, its heights as the map has them: { H, hs, hoff },
    // H row by row from (x, z), a node each 2 m, both ends in. null where it is not in, or a raised shape that is ground (a
    // mound, `noKerb`) stands on it: then heightAt less kerbAt says what is there. (clearOf(x, z, size): one that is all over the
    // map says so of a square it has nothing in: Helsinki's quays, src/world/hel/quays.js.)
    groundOf(x, z, size) {
      const s = find(x, z), n = size / hres + 1, i0 = s === null ? 0 : (x - s.x0) / hres, j0 = s === null ? 0 : (z - s.z0) / hres;
      if (s === null || n % 1 !== 0 || i0 % 1 !== 0 || j0 % 1 !== 0 || i0 + n > hn || j0 + n > hn) return null;
      for (let k = 0; k < bumps.length; k++) { const b = bumps[k]; if (b.noKerb && b.x0 < x + size && b.x1 > x && b.z0 < z + size && b.z1 > z && !b.clearOf?.(x, z, size)) return null; }
      const H = new Uint16Array(n * n);
      for (let j = 0; j < n; j++) H.set(s.H.subarray((j0 + j) * hn + i0, (j0 + j) * hn + i0 + n), j * n);
      return { H, hs, hoff };
    },
    // How much those raised shapes add at the point: the physics feels a kerb as a step by it.
    kerbAt(x, z) { return bumps.length === 0 ? 0 : bumpAt(x, z, true); },
    // The raised ground of those shapes that draw it as ground (a bump with top(x0, z0, size, out)
    // pushes triangles [x, y, z, ...] in that square), for the ground tiles to draw with their own look.
    // (a bump marked smooth, a rounded shape such as the Audru rallycross's earth banks, after the others, from
    // out.smoothFrom: the tiles give its triangles shared normals, not flat facets)
    // (in steps, one shape after another: a tile on the Toomemägi lap with 4,000 of their triangles held a frame for 33 ms,
    // 22 Dec 2026; a shape whose top is a generator takes steps of its own)
    *bumpTops(x0, z0, size) {
      const out = [];
      let sm = null;
      for (const b of bumps) if (b.top && !(b.x1 < x0 || b.x0 > x0 + size || b.z1 < z0 || b.z0 > z0 + size)) { const more = b.top(x0, z0, size, b.smooth ? (sm ||= []) : out); if (more?.next) yield* more; if (jobs.late()) yield; }
      if (sm?.length) { out.smoothFrom = out.length; for (let i = 0; i < sm.length; i++) out.push(sm[i]); }
      return out.length ? out : null;
    },

    // What a car at height y stands on: a deck or a roof when it is level with one, the terrain otherwise.
    // yRoof: the houses' roofs count below this height (the physics gives each wheel its own: what the wheel
    // is over, or what it was on a step ago carried on; a roof whose wall it stands at does not)
    // (onRoof is set when the answer is a roof: the physics clears it before asking for a car's wheels)
    groundAt(x, z, y, yAsk) {
      const yRoof = yAsk ?? y + UNDER;
      let t = this.heightAt(x, z);
      if (slabs.length !== 0) { const r = slabAt(x, z, y + UNDER); if (r > t) t = r; }
      // (a house's roof, for a car that is up over the ground: one driving along the street never asks)
      // (the roofs' grid is asked for ahead of need, roofTris, when the car is well up in the air, over a bridge's
      // deck too and not on it; a wheel over a bank or the wall of a quay is not that)
      const deck = decks.length !== 0 && deckAt(x, z, y + UNDER) ? hit.y : -Infinity;
      if (y - t > ROOF_UP) { roofMake = y - t > ROOF_MAKE; roofAhead = y - t > ROOF_AHEAD && y - deck > ROOF_AHEAD; const r = roofOver(x, z, yRoof); roofMake = true; roofAhead = false; if (r > t) { t = r; this.onRoof = true; } }
      if (deck > t) t = deck;
      // (another vehicle's top, src/cars/tops.js: below the height the physics gives each wheel, or for anyone else
      // asking from that height or over it; a car beside one on the street, or a look along the road from the
      // camera, does not stand on it)
      if (topCount !== 0) {
        const yMax = yAsk ?? y;
        for (const list of tops.values()) for (let i = 0; i < list.length; i++) {
          const v = list[i];
          if (Math.abs(x - v.x) > v.hl + v.hw || Math.abs(z - v.z) > v.hl + v.hw) continue;
          const h = topAt(v, x, z);
          if (h > t && h < yMax) { t = h; this.onRoof = true; this.topHit = v; }
        }
      }
      return t;
    },
    // Vehicles a car can come down on, from one source (the parked cars, the other players): a list of
    // { x, z, y, yaw, hl, hw, h, bus, dx, dz, dyaw }, the ones near the car, given anew each frame; dx, dz, dyaw how far
    // each moved since the last frame, so that a car standing on one is carried with it (src/cars/tops.js).
    setTops(from, list) {
      if (list.length) tops.set(from, list); else tops.delete(from);
      topCount = 0;
      for (const l of tops.values()) topCount += l.length;
    },
    // The same without the houses' roofs: what a fence, a barrier or a parked car at the point stands on.
    floorAt(x, z, y) {
      let t = this.heightAt(x, z);
      if (slabs.length !== 0) { const r = slabAt(x, z, y + UNDER); if (r > t) t = r; }
      if (decks.length === 0 || !deckAt(x, z, y + UNDER)) return t;
      return hit.y > t ? hit.y : t;
    },

    // Topmost surface for something drawn along a road. level: 1 on a bridge, -1 in a tunnel, 0 otherwise.
    topAt(x, z, level = 0) {
      const t = this.heightAt(x, z);
      if (level < 0 || decks.length === 0 || !deckAt(x, z, Infinity, level < 1, t)) return t;     // level 0: the road under a bridge
      return Math.max(t, hit.y);
    },

    // The deck a car at height y is on at the point, or null.
    deckUnder(x, z, y) { return decks.length !== 0 && deckAt(x, z, y + UNDER) ? hit.deck : null; },
    // A bridge's piers alone (a car's nose and tail on the ground: physics.js pierEnds)
    pierAt(x, z, y, r, out) { return piers.length !== 0 && pierPush(x, z, y, r, out); },
    // Railing of a bridge span: when a car at height y is against it, writes the push direction and
    // depth to out[0..2] and returns true. With only (a deck, from deckUnder): the railings of that deck alone,
    // for a car's nose and tail, which are held in by the railing of the deck its middle is on and not drawn in
    // by the next deck's as they reach over to it.
    railPush(x, z, y, halfWidth, out, only) {
      out[3] = 0;                                    // (how much a railing scrubs a car that rubs along it: a deck's `scrub`)
      if (piers.length !== 0 && pierPush(x, z, y, halfWidth + 0.25, out)) return true;
      if (decks.length === 0 || !deckAt(x, z, y + UNDER)) return false;
      const d = hit.deck;
      if (only !== undefined && d !== only) return false;
      // (a railing as high as it is drawn, where a deck says so: a car asked from over its top flies over it, Rapla's
      // supermoto bridge; elsewhere a railing holds a car at any height over the deck)
      if (d.railH !== undefined && y - hit.y > d.railH) return false;
      const sgn = hit.lat > 0 ? -1 : 1;
      if (d.rs !== null) { if (!(d.rs[hit.seg] & d.rs[hit.seg + 1] & (hit.lat > 0 ? 1 : 2))) return false; }
      else if (d.rail === null || hit.seg < d.rail[0] || hit.seg >= d.rail[1]) return false;
      const lim = Math.max(0.2, hit.hw - (d.ri === undefined ? 0.25 : d.ri) - halfWidth);
      const over = Math.abs(hit.lat) - lim;
      if (over <= 0) return false;
      out[0] = hit.nx * sgn; out[1] = hit.nz * sgn; out[2] = over; out[3] = d.scrub || 0;
      return true;
    },

    // Surface class under the point. With y (a car's height), a bridge deck it is level with counts as paved.
    surfaceAt(x, z, y) {
      if (y !== undefined && decks.length !== 0 && deckAt(x, z, y + UNDER) && hit.y > this.heightAt(x, z) + 0.3) return SURFACE.PAVED;
      if (y !== undefined && slabs.length !== 0 && slabAt(x, z, y + UNDER) > this.heightAt(x, z) + 0.3) return SURFACE.PAVED;
      if (y !== undefined && y - this.heightAt(x, z) > ROOF_UP && roofOver(x, z, y + UNDER) > this.heightAt(x, z) + 0.3) return SURFACE.PAVED;
      // (a vehicle top marked paved: the TV tower lift's platform, src/world/towerlift.js)
      if (y !== undefined && topCount !== 0) {
        for (const list of tops.values()) for (let i = 0; i < list.length; i++) {
          const v = list[i];
          if (!v.paved || Math.abs(x - v.x) > v.hl + v.hw || Math.abs(z - v.z) > v.hl + v.hw) continue;
          const h = topAt(v, x, z);
          if (h <= y + 0.1 && h > y - 1.2) return SURFACE.PAVED;
        }
      }
      const s = find(x, z);
      if (s === null) return SURFACE.GRASS;
      let c = Math.floor((x - s.x0) / sres), r = Math.floor((z - s.z0) / sres);
      if (c >= sn) c = sn - 1;
      if (r >= sn) r = sn - 1;
      return s.S[r * sn + c];
    },

    // The ground over a grid of nc x nc square cells `cell` metres wide from (x0, z0), row by row (z) into out
    // (Uint8Array): 1 where a road (paved or gravel) or water is found at any of 2 x 2 points in the cell, 255 where
    // no loaded map square says, 0 otherwise. Rows r0 to r1 - 1 (all by default). For the trees' depth from the road
    // (scenery.js treeDepths).
    openGround(x0, z0, cell, nc, out, r0 = 0, r1 = nc) {
      const q = cell / 4;
      for (let r = r0; r < r1; r++) for (let c = 0; c < nc; c++) {
        let v = 0;
        for (let k = 0; k < 4 && v !== 1; k++) {
          const x = x0 + c * cell + q * (k & 1 ? 3 : 1), z = z0 + r * cell + q * (k & 2 ? 3 : 1);
          const s = find(x, z);
          if (s === null || !s.S) { v = 255; continue; }
          let cc = Math.floor((x - s.x0) / sres), rr = Math.floor((z - s.z0) / sres);
          if (cc >= sn) cc = sn - 1;
          if (rr >= sn) rr = sn - 1;
          const k2 = s.S[rr * sn + cc];
          if (k2 === SURFACE.PAVED || k2 === SURFACE.GRAVEL || k2 === SURFACE.WATER) v = 1;
        }
        out[r * nc + c] = v;
      }
      return out;
    },

    // Calls fn(sector, i) for every tree of the loaded map squares standing in the box x0..x1, z0..z1.
    treesIn(x0, z0, x1, z1, fn) {
      for (let sx = Math.floor((x0 - G0) / S); sx <= Math.floor((x1 - G0) / S); sx++) for (let sz = Math.floor((z0 - G0) / S); sz <= Math.floor((z1 - G0) / S); sz++) {
        const s = sectors.get(key(sx, sz));
        if (s === undefined || s.state !== 'ready' || !s.trees) continue;
        const rec = s.trees, n = rec.length / 6;
        for (let i = 0; i < n; i++) {
          const x = rec[i * 6], z = rec[i * 6 + 2];
          if (x >= x0 && x < x1 && z >= z0 && z < z1) fn(s, i);
        }
      }
    },

    // Calls fn(sector, i) for every tree within reach of (x, z); tree i is sector.trees[i * 6 ...].
    treesNear(x, z, reach, fn) {
      const sx0 = Math.floor((x - reach - G0) / S), sx1 = Math.floor((x + reach - G0) / S);
      const sz0 = Math.floor((z - reach - G0) / S), sz1 = Math.floor((z + reach - G0) / S);
      for (let sx = sx0; sx <= sx1; sx++) for (let sz = sz0; sz <= sz1; sz++) {
        const s = sectors.get(key(sx, sz));
        if (s === undefined || s.state !== 'ready' || !s.trees) continue;
        const g = trunkGrid(s), rec = s.trees;
        const c0 = Math.max(0, Math.floor((x - reach - s.x0) / TC)), c1 = Math.min(g.nc - 1, Math.floor((x + reach - s.x0) / TC));
        const r0 = Math.max(0, Math.floor((z - reach - s.z0) / TC)), r1 = Math.min(g.nc - 1, Math.floor((z + reach - s.z0) / TC));
        for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
          for (let i = g.heads[r * g.nc + c]; i >= 0; i = g.next[i]) {
            const dx = rec[i * 6] - x, dz = rec[i * 6 + 2] - z;
            if (dx * dx + dz * dz <= reach * reach) fn(s, i);
          }
        }
      }
    },

    // Tree trunks within reach of (x, z), written to out as flat [x, z, radius, ...]. The physics
    // collides with them as exact circles: the 0.5 m distance field is too coarse for something
    // as thin as a trunk, and a car that got half way past one could not get free again.
    // With tops (an array): how high each is solid, as heights are. A tree is a post up to where its crown
    // thins out, some metres from its top (Martin, 26 Nov 2026: "trees from some metres from the top, it should be
    // possible to fly through them"): the top TREE_FREE of it, or the top TREE_PART of a tall one, is leaves and
    // twigs a car in the air goes through; never more than half a small tree.
    trunksNear(x, z, reach, out, tops) {
      out.length = 0;
      if (tops) tops.length = 0;
      const sx0 = Math.floor((x - reach - G0) / S), sx1 = Math.floor((x + reach - G0) / S);
      const sz0 = Math.floor((z - reach - G0) / S), sz1 = Math.floor((z + reach - G0) / S);
      for (let sx = sx0; sx <= sx1; sx++) for (let sz = sz0; sz <= sz1; sz++) {
        const s = sectors.get(key(sx, sz));
        if (s === undefined || s.state !== 'ready' || !s.trees) continue;
        const g = trunkGrid(s), rec = s.trees;
        const c0 = Math.max(0, Math.floor((x - reach - s.x0) / TC)), c1 = Math.min(g.nc - 1, Math.floor((x + reach - s.x0) / TC));
        const r0 = Math.max(0, Math.floor((z - reach - s.z0) / TC)), r1 = Math.min(g.nc - 1, Math.floor((z + reach - s.z0) / TC));
        for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
          for (let i = g.heads[r * g.nc + c]; i >= 0; i = g.next[i]) {
            const tx = rec[i * 6], tz = rec[i * 6 + 2];
            if (Math.abs(tx - x) > reach || Math.abs(tz - z) > reach) continue;
            const h = rec[i * 6 + 3];
            out.push(tx, tz, OLD_TREES && greatAt(tx, tz) ? GREAT_R : Math.min(0.45, Math.max(0.14, 0.035 * h)));   // as baked (tools/bake/surface.py trunk)
            if (tops) tops.push(rec[i * 6 + 1] + Math.max(h * 0.5, h - Math.max(TREE_FREE, h * TREE_PART)));
          }
        }
      }
      return out;
    },

    // The thin solid boxes ({ x, z, yaw, hx, hz }, see EXACT_MAX) that come within reach of (x, z), into out.
    // The physics collides with them as exact boxes and leaves the distance field out right next to them.
    solidsNear(x, z, reach, out) {
      out.length = 0;
      if (mapWalls === null) makeMapWalls();
      const st = ++exStamp;
      const c0 = Math.floor((x - reach) / XC), c1 = Math.floor((x + reach) / XC);
      const r0 = Math.floor((z - reach) / XC), r1 = Math.floor((z + reach) / XC);
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
        const a = exGrid.get(xkey(c, r));
        if (a === undefined) continue;
        for (let i = 0; i < a.length; i++) {
          const b = a[i];
          if (b._xq === st) continue;
          b._xq = st;
          // (a rough first cut: the box's centre within reach plus its half diagonal)
          const R = reach + b.hx + b.hz;
          if (Math.abs(b.x - x) > R || Math.abs(b.z - z) > R) continue;
          out.push(b);
        }
      }
      return out;
    },

    // Gets the squares within r of a point ready for `roofAt`, in steps: `yield* world.roofSteps(x, z, r)` in a queued job that
    // is about to ask for many places.
    *roofSteps(x, z, r) {
      const m = r + RM * RC;
      for (let i = Math.floor((x - m - G0) / S); i <= Math.floor((x + m - G0) / S); i++) for (let j = Math.floor((z - m - G0) / S); j <= Math.floor((z + m - G0) / S); j++) {
        const s = sectors.get(key(i, j));
        if (s !== undefined && s.state === 'ready' && !s.roofs) { yield* roofGridSteps(s, jobs.late); if (jobs.late()) yield; }
      }
    },
    // The same for `roofTop`, a square's roofs triangle by triangle. The first who asks beside a wall has them made; over a hall that is open
    // below (`addFree`) no wall is near, and what stands on such a roof asks this first.
    *roofTopSteps(x, z) {
      const s = sectors.get(key(Math.floor((x - G0) / S), Math.floor((z - G0) / S)));
      if (s === undefined || s.state !== 'ready' || roofTris(s, false)) return;
      while (!s.rtris && s.state === 'ready') yield 'wait';
    },
    // The top of the houses at a point (m, as heights are; far below the ground where no house stands within a
    // couple of metres): what a car in the air has to be above to pass over the wall the distance field has there.
    roofAt(x, z) {
      const sx = Math.floor((x - G0) / S), sz = Math.floor((z - G0) / S);
      let y = roofIn(sectors.get(key(sx, sz)), x, z);
      // (near the square's edge: the next square's houses may stand across it)
      const lx = x - G0 - sx * S, lz = z - G0 - sz * S, m = RM * RC;
      const dx = lx < m ? -1 : lx > S - m ? 1 : 0, dz = lz < m ? -1 : lz > S - m ? 1 : 0;
      if (dx) y = Math.max(y, roofIn(sectors.get(key(sx + dx, sz)), x, z));
      if (dz) y = Math.max(y, roofIn(sectors.get(key(sx, sz + dz)), x, z));
      if (dx && dz) y = Math.max(y, roofIn(sectors.get(key(sx + dx, sz + dz)), x, z));
      return y;
    },

    // The same for who asks every frame and can wait: undefined while a table it needs is not made yet (it is asked for).
    roofSoon(x, z) {
      const m = RM * RC;
      for (let i = Math.floor((x - m - G0) / S), i1 = Math.floor((x + m - G0) / S); i <= i1; i++) for (let j = Math.floor((z - m - G0) / S), j1 = Math.floor((z + m - G0) / S); j <= j1; j++) {
        const s = sectors.get(key(i, j));
        if (s === undefined || s.state !== 'ready' || s.roofs) continue;
        if (!roofAsked) { roofAsked = true; const steps = this.roofSteps(x, z, 0); jobs.add(function* () { yield* steps; roofAsked = false; }, 'roofs'); }
        return undefined;
      }
      return this.roofAt(x, z);
    },
    // The highest roof of the map's houses over the point that is below yMax (-Infinity: none there).
    roofTop(x, z, yMax = Infinity) { return roofOver(x, z, yMax); },
    // The top of a solid box (addSolids) for a car asking at height y: NO_ROOF over what it stands on, or its own
    // height where it has one (b.tall).
    solidTop(b, y) { return this.floorAt(b.x, b.z, y) + (b.tall ?? NO_ROOF); },
    // How high what the distance field has at the point stands, for a car asking at height y: the roof over it or
    // just inside the wall it is at; for a house with no roof plane there (a spire) the top of its walls; for
    // something thin with no roof at all (a fence, a garden wall, a parked car) NO_ROOF over what it stands on;
    // Infinity for the map's edge. A car whose wheels are above that passes over.
    wallTop(x, z, y) {
      let r = roofOver(x, z, Infinity);
      if (r > -1e8) return r;
      const d = this.sdfAt(x, z);
      this.sdfGrad(x, z, tmpN);
      if (d > -0.5) {
        const qx = x - tmpN[0] * (d + 0.5), qz = z - tmpN[1] * (d + 0.5);
        r = roofOver(qx, qz, Infinity);
        if (r > -1e8) return r;
      }
      // (no roof: a house with only walls there, the top of them; else something of no great height, unless it
      // is the map's edge)
      if (d <= -0.5) { r = this.roofAt(x, z); if (r > -1e8) return r; }
      const e = Math.max(d, 0) + 2;
      if (d <= -1.5 && !inMap(x - tmpN[0] * e, z - tmpN[1] * e)) return Infinity;
      // (under a bridge's deck well over the ground: it stands on the ground, not on the deck)
      const f = this.floorAt(x, z, y), g = this.heightAt(x, z);
      return (f - g > 2.5 ? g : f) + NO_ROOF;
    },

    sdfAt(x, z) {
      const s = find(x, z);
      if (s === null) return 12;
      let fx = (x - s.x0) / dres, fz = (z - s.z0) / dres;
      let c = Math.floor(fx), r = Math.floor(fz);
      if (c >= dn - 1) c = dn - 2;
      if (r >= dn - 1) r = dn - 2;
      fx -= c; fz -= r;
      const D = s.D, i = r * dn + c;
      const v = (D[i] * (1 - fx) + D[i + 1] * fx) * (1 - fz) + (D[i + dn] * (1 - fx) + D[i + dn + 1] * fx) * fz;
      return dmin + (v / 255) * dspan - (grows.length ? growAt(x, z) : 0);
    },

    // Outward direction from the nearest obstacle (unit vector written to out[0..1]).
    sdfGrad(x, z, out) {
      const e = 0.35;
      const gx = this.sdfAt(x + e, z) - this.sdfAt(x - e, z);
      const gz = this.sdfAt(x, z + e) - this.sdfAt(x, z - e);
      const l = Math.hypot(gx, gz);
      if (l < 1e-6) { out[0] = 0; out[1] = 0; return out; }
      out[0] = gx / l; out[1] = gz / l;
      return out;
    },
  };
  sdfNear = (x, z) => world.sdfAt(x, z);
  // The retaining walls of ramps are solid for everything, above and below (the obstacle field is flat).
  const wallBoxes = [], wallLedges = [];
  for (const d of decks) {
    if (!d.wall || !d.rs) continue;
    const P = d.pts;
    for (let i = 0; i < P.length - 1; i++) {
      for (const [bit, sg] of [[1, 1], [2, -1]]) {
        if (!(d.rs[i] & d.rs[i + 1] & bit)) continue;
        const a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
        const hw = (d.ws ? (d.ws[i] + d.ws[i + 1]) / 2 : d.hw) * sg;
        const box = { x: (a[0] + b[0]) / 2 - (dz / l) * hw, z: (a[1] + b[1]) / 2 + (dx / l) * hw, yaw: Math.atan2(-dz, dx), hx: l / 2 + 0.15, hz: 0.2 };
        // (Riga's ramps lie beside, over and under one another: a dam's wall stops who is beside the dam, not who drives on another deck over it)
        if (RIGA) { box.yaw += bit === 1 ? Math.PI : 0; box.top = Math.min(...a.slice(2), ...b.slice(2)) - 0.5; wallLedges.push(box); } else wallBoxes.push(box);
      }
    }
  }
  // (a street tunnel of Riga's, tools/riga/tubes.py: its walls inside, `tube` m to each side of its middle, for who is in it, and the parapets over its two mouths for who is on top)
  for (const d of RIGA ? decks : []) {
    if (!d.tube) continue;
    const P = d.pts, e = P.length - 1, mid = 2 + ((P[0].length - 2) >> 1);
    for (let i = 0; i < e; i++) {
      const a = P[i], b = P[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
      for (const sg of [1, -1]) wallLedges.push({ x: (a[0] + b[0]) / 2 - (dz / l) * (d.tube + 0.3) * sg, z: (a[1] + b[1]) / 2 + (dx / l) * (d.tube + 0.3) * sg, yaw: Math.atan2(-dz, dx) + (sg > 0 ? 0 : Math.PI), hx: l / 2 + 0.15, hz: 0.3, top: Math.min(a[mid], b[mid]) - 0.8 });
      for (const [p, sg] of [...(i === 0 ? [[a, 1]] : []), ...(i === e - 1 ? [[b, -1]] : [])]) wallLedges.push({ x: p[0], z: p[1], yaw: Math.atan2(-dx * sg, -dz * sg), hx: Math.min(d.hw, d.tube + 3.2), hz: 0.15, low: p[mid] - 0.6, top: p[mid] + 0.85 });
    }
  }
  if (wallBoxes.length) world.addSolids(wallBoxes);
  if (wallLedges.length) world.addLedges(wallLedges);
  return world;
}
