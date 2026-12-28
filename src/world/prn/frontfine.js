// Blender-made windows, doors and edges on the painted house fronts of the Pärnu preview (?city=parnu&fin=1; Martin, 22 Dec
// 2026: "house fronts, real color, texture, 3d depth etc etc"). A front is a picture on the map's own wall (houseskin.js);
// its painters note where each window, door, belt and shop pane is (relief.js), and here every one of them gets the parts of
// tools/prn/blender/fronts.py: the pane, its sash, the casing, a sill and a head, a door's leaves, frame, light and steps,
// eaves with their gutter or a moulded cornice, belts, corner boards, downpipes. What a painter says of a window (its bars,
// its surround, its colours) picks the parts, so a house built after a photo keeps the photo's windows. All of a street's
// parts are one material, merged a square of CELL metres at a time: whole within NEAR metres, their fronts alone to FAR,
// the picture by itself past that. A phone has the simple form alone, nearer.
// Nothing here is solid or known to the world.
import * as THREE from 'three';
import { askPage, bakedPage, pageMaterial, createLay } from './blend.js';
import { NEAR_REACH } from '../nearreach.js';

const CELL = 40, NEAR = 48, FAR = 150, FAR_PHONE = 70;
const UW = 1.2, UT = 1.6;                                    // the opening the window's parts are made for
const NEAR_ONLY = ['pclip', 'plate', 'boxm'], NOTHING = { P: new Int16Array(0), N: new Int8Array(0), T: new Uint16Array(0), I: new Uint16Array(0), q: 1, n: 0 };      // (parts of a few cm: none of them in the simple form)
let mat = null;
const phone = () => matchMedia('(pointer: coarse)').matches;

const _c = new THREE.Color(), GREY = new THREE.Color(0xd6d5d3), tints = new Map();
// what the parts' light grey is multiplied by for a colour as a painter writes it (they are softened already)
function toned(css) {
  let t = tints.get(css);
  if (!t) { _c.set(css); tints.set(css, t = [Math.min(1, _c.r / GREY.r), Math.min(1, _c.g / GREY.g), Math.min(1, _c.b / GREY.b)]); }
  return t;
}
const hash = (a, b) => { const v = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); };

// A part laid to an opening w by h: what lies within `e` of an edge keeps its size, the middle is drawn out; past the edge
// (a casing's margin) `m` times as far, `mf` at the foot. The sizes go by 5 cm, so a street's windows share a few dozen.
function fit(page, name, w, h, { L = UW, T = UT, e = 0.085, m = 1, mf = m, flip = false } = {}) {
  const wi = Math.max(0.3, Math.round(w * 20) / 20), hi = Math.max(0.3, Math.round(h * 20) / 20);
  const as = `${name}@${wi},${hi},${m.toFixed(1)},${mf.toFixed(1)}${flip ? 'f' : ''}`;
  if (page.units.has(as)) return as;
  const lay = (v, l, to, lo, up) => (v < 0 ? v * lo : v > l ? to + (v - l) * up : v < e ? v : v > l - e ? to - (l - v) : l > 2 * e ? e + (v - e) * (to - 2 * e) / (l - 2 * e) : v);
  for (const far of ['', '.lo']) {
    const u = page.units.get(name + far);
    if (!u) continue;
    const F = new Float32Array(u.P.length), P = new Int16Array(u.P.length), N = flip ? u.N.slice() : u.N, I = flip ? u.I.slice() : u.I;
    let far_ = 0.01;
    for (let k = 0; k < P.length; k += 3) {
      const x = lay(u.P[k] * u.q, L, wi, m, m);
      F[k] = flip ? wi - x : x; F[k + 1] = lay(u.P[k + 1] * u.q, T, hi, mf, m); F[k + 2] = u.P[k + 2] * u.q;
      far_ = Math.max(far_, Math.abs(F[k]), Math.abs(F[k + 1]), Math.abs(F[k + 2]));
    }
    const q = far_ / 32000;
    for (let k = 0; k < P.length; k++) P[k] = Math.round(F[k] / q);
    if (flip) { for (let k = 0; k < N.length; k += 4) N[k] = -N[k]; for (let k = 0; k < I.length; k += 3) { const t = I[k]; I[k] = I[k + 1]; I[k + 1] = t; } }
    page.units.set(as + far, { ...u, P, N, I, q });
  }
  return as;
}

// The same for a round part (r 0.6 round 0,0): inside its rim it is drawn out from the middle, the rim and what lies past
// it (a casing's ring, `m` times as wide) keep their widths.
const UR = 0.6;
function fitRound(page, name, r, { e = 0.085, m = 1 } = {}) {
  const ri = Math.max(0.15, Math.round(r * 40) / 40), as = `${name}@r${ri},${m.toFixed(1)}`;
  if (page.units.has(as)) return as;
  for (const far of ['', '.lo']) {
    const u = page.units.get(name + far);
    if (!u) continue;
    const F = new Float32Array(u.P.length), P = new Int16Array(u.P.length), rim = Math.min(e, ri * 0.5);
    let far_ = 0.01;
    for (let k = 0; k < P.length; k += 3) {
      const x = u.P[k] * u.q, y = u.P[k + 1] * u.q, d = Math.hypot(x, y), to = d > UR ? ri + (d - UR) * m : d > UR - e ? ri - (UR - d) * rim / e : d * (ri - rim) / (UR - e), g = d > 1e-5 ? to / d : 1;
      F[k] = x * g; F[k + 1] = y * g; F[k + 2] = u.P[k + 2] * u.q;
      far_ = Math.max(far_, Math.abs(F[k]), Math.abs(F[k + 1]), Math.abs(F[k + 2]));
    }
    const q = far_ / 32000;
    for (let k = 0; k < P.length; k++) P[k] = Math.round(F[k] / q);
    page.units.set(as + far, { ...u, P, q });
  }
  return as;
}

// Arched and round openings, told from the painters' own strokes: a half circle on a stroke of its width and colour, or a
// whole one, a pane's blue-grey (or a door's brown) inside a paler one. Each { x, y (its middle: an arch's spring line), r,
// ya (an arch's foot), sc (what is round it), m (how wide), kind }: 'win', 'door', 'gate' (a way through), 'eye' (round).
const paint = (css) => {
  if (typeof css !== 'string' || css[0] !== '#') return '';
  const v = _c.set(css).getHex(), r = v >> 16, g = (v >> 8) & 255, b = v & 255, l = 0.3 * r + 0.59 * g + 0.11 * b;
  return l > 148 ? 'pale' : r > b * 1.2 && l < 130 ? 'wood' : b >= g - 14 && b >= r - 14 && b - r < 70 && l < 135 ? 'glass' : '';
};
export function openingsOf(R) {
  if (R.openings) return R.openings;
  const S = [], out = R.openings = [];
  for (const [x, y, r, col, a0, a1] of R.arcs) {
    const half = Math.abs(a0 - Math.PI) < 0.01 && Math.abs(a1 - 2 * Math.PI) < 0.01;
    if (!half && a1 - a0 < 6.2) continue;
    const foot = half ? R.strokes.find((q) => q[4] === col && Math.abs(q[0] - x + r) < 0.04 && Math.abs(q[2] - x - r) < 0.04 && Math.abs(q[3] - y) < 0.06) : null;
    if (!half || foot) S.push({ x, y, r, ya: foot ? foot[1] : y - r, half, col, is: paint(col) });
  }
  for (const s of S) {
    if ((s.is !== 'glass' && s.is !== 'wood') || s.r < (s.half ? 0.28 : 0.2) || (!s.half && s.is === 'wood')) continue;
    const near = (q) => q !== s && q.half === s.half && Math.abs(q.x - s.x) < 0.06 && Math.abs(q.y - s.y) < 0.3;
    if (S.some((q) => near(q) && q.r < s.r && (q.is === 'glass' || q.is === 'wood'))) continue;
    const round = S.filter((q) => near(q) && q.r > s.r && q.r < s.r + 0.5 && q.is !== 'glass' && q.is !== 'wood').sort((a, b) => a.r - b.r)[0];
    if (!s.half && !round) continue;                          // (a disc by itself is a lamp or a sign)
    out.push({ x: s.x, y: s.y, r: s.r, ya: s.ya, col: s.col, sc: round ? round.col : null, m: round ? round.r - s.r : 0, kind: !s.half ? 'eye' : s.ya > 1.3 ? 'win' : s.is === 'wood' ? 'door' : s.r > 1.2 && s.ya < 0.6 ? 'gate' : 'win' });
  }
  return out;
}

// Panes a painter drew with its plain strokes, not as windows (the hotels' ribbons, the malls' glass, a glazed way in): a
// blue-grey stroke of a pane's height with nothing written on it, not under a later stroke, and not part of a window,
// a door or a shop's pane already noted. They are added to the wall's own, a long one in lengths of some 3.6 m.
const kinds = new Map();
const kindOf = (css) => { let k = kinds.get(css); if (k === undefined) { k = paint(css); if (kinds.size < 4000) kinds.set(css, k); } return k; };
const share = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1])) / ((a[2] - a[0]) * (a[3] - a[1]));      // how much of a lies in b
// The strokes as plain lists, and what later strokes leave of pane s, stroke i: false for nothing worth a pane, else in
// HID how many smaller panes lie on it and how much of it is painted over.
const HID = { inner: 0, gone: 0 };
function boxesOf(S) {
  const at = new Float64Array(S.length * 4), glass = new Uint8Array(S.length);
  for (let j = 0; j < S.length; j++) { for (let k = 0; k < 4; k++) at[j * 4 + k] = S[j][k]; glass[j] = kindOf(S[j][4]) === 'glass' ? 1 : 0; }
  return { at, glass, n: S.length };
}
function leftOf(s, i, { at, glass, n }) {
  const x0 = s[0], x1 = s[2];
  let y0 = s[1], y1 = s[3], inner = 0, gone = 0;
  // (a rail or a band painted over its foot or its head: the pane is what is left between)
  for (let j = i + 1, o = j * 4; j < n; j++, o += 4) {
    if (glass[j] || at[o] > x0 + 0.05 || at[o + 2] < x1 - 0.05 || at[o + 1] >= y1 || at[o + 3] <= y0) continue;
    if (at[o + 1] <= y0 + 0.05) y0 = Math.min(y1, at[o + 3]); else if (at[o + 3] >= y1 - 0.05) y1 = Math.max(y0, at[o + 1]);
  }
  s[1] = y0; s[3] = y1;
  if (y1 - y0 < 0.5) return false;
  const area = (x1 - x0) * (y1 - y0);
  for (let j = i + 1, o = j * 4; j < n; j++, o += 4) {
    const w = Math.min(x1, at[o + 2]) - Math.max(x0, at[o]), h = Math.min(y1, at[o + 3]) - Math.max(y0, at[o + 1]);
    if (!(w > 0 && h > 0)) continue;
    if (!glass[j]) gone += w * h / area;
    else if (w * h / ((at[o + 2] - at[o]) * (at[o + 3] - at[o + 1])) > 0.9 && w * h / area < 0.6) inner++;
  }
  HID.inner = inner; HID.gone = gone;
  return true;
}
// (in steps: a hotel's wall has some hundred panes and thousands of strokes to hold each against, 50 ms of a frame in one go)
function panesOf(R) { for (const step of paneSteps(R, () => false)) void step; }
export function* paneSteps(R, late) {
  if (R.paned) return;                                        // (R.panes: glass a painter drew itself, src/world/laifronts.js)
  R.paned = true;
  const S = R.strokes.filter((q) => typeof q[4] !== 'string' || !q[4].startsWith('rgba')), G = [];      // (a wash covers nothing)
  for (let i = 0; i < S.length; i++) { const s = S[i], h = s[3] - s[1]; if (h > 0.55 && h < 3.5 && kindOf(s[4]) === 'glass') G.push([s.slice(), i]); }
  if (!G.length) return;
  const had = [...R.wins.map((w) => [w.x0, w.ya, w.x1, w.yb]), ...R.shops.map((w) => [w.x0, w.y0, w.x1, w.y1]), ...R.doors.map((d) => [d.x0, d.y0 || 0, d.x1, d.h]), ...openingsOf(R).map((o) => [o.x - o.r, o.ya, o.x + o.r, o.y + o.r])], out = [];
  const B = boxesOf(S);
  for (const [s, i] of G) {
    if (late()) yield;
    if (had.some((q) => share(s, q) > 0.2 || share(q, s) > 0.5) || R.texts.some((t) => t[0] < s[2] && t[2] > s[0] && t[1] < s[3] && t[3] > s[1])) continue;
    if (!leftOf(s, i, B)) continue;
    if (HID.inner > 1 || HID.gone > 0.45 || out.some((q) => share(s, q) > 0.5)) continue;
    out.push(s);
  }
  if (out.length) { found.walls++; found.panes += out.length; }
  for (const [x0, ya, x1, yb, col] of out) {
    const wide = x1 - x0;
    if (ya < 0.35 && yb > 1.9 && yb < 2.7 && wide < 2.2 && wide > 0.7) { R.doors.push({ x0, x1, h: yb, y0: Math.max(0, ya), col: '#4b5158', frame: '#5a6067', light: 0, panels: 1 }); continue; }
    const c = Math.max(1, Math.round(wide / 3.6));
    for (let k = 0; k < c; k++) R.wins.push({ x0: x0 + (wide * k) / c, x1: x0 + (wide * (k + 1)) / c, ya, yb, frame: wide < 2 ? '#dfe1de' : '#565c63', bars: Math.max(0, Math.round(wide / c / 1.5) - 1), rails: 0, T: false, lit: 0, surround: 0, sill: ya > 0.6 ? 0.06 : 0, hood: 0, hid: false, glass: col, cut: 1 });
  }
}

// a painted cell's notes for a piece of wall k times as long (cellKit, handbuilt.js): what is painted moves along it
export function wider(R, k) {
  panesOf(R);
  const each = (l) => l.map((q) => ({ ...q, x0: q.x0 * k, x1: q.x1 * k }));
  return { ...R, wins: each(R.wins), doors: each(R.doors), shops: each(R.shops), openings: openingsOf(R).map((q) => ({ ...q, x: q.x * k })) };
}

// which sash a painted window has
function sashOf(w, wide, old, flat) {
  if (w.T) return wide < 0.72 ? 's0r' : old ? 'sTb' : 'sT';
  if (w.bars >= 2) return 's2';
  if (w.bars === 1) return w.rails ? 's1r' : flat && wide > 1.3 ? 'sm' : 's1';
  return w.rails ? 's0r' : 's0';
}

// a painted pane half behind the next part of the house: the longest piece of it that has the wall under it
function seen(w, face) {
  const N = 12, y = (w.ya + w.yb) / 2, d = (w.x1 - w.x0) / N;
  let a = 0, b = 0, from = -1;
  for (let k = 0; k <= N; k++) {
    if (k < N && face(w.x0 + (k + 0.5) * d, y) !== null) { if (from < 0) from = k; continue; }
    if (from >= 0 && k - from > b - a) { a = from; b = k; }
    from = -1;
  }
  return b - a === N ? w : { ...w, x0: w.x0 + a * d, x1: w.x0 + b * d, bars: Math.max(0, Math.round((b - a) * d / 1.5) - 1) };
}
// (what panesOf found so far, for the pictures' tool)
export const found = { panes: 0, walls: 0 };
export function askFronts() { askPage('fronts'); }

// fronts: relief.js's list, each with its wall W and the house's spec beside
export function* layFronts(group, fronts, late) {
  const page = yield* bakedPage('fronts');
  if (!page) return;
  const small = phone();
  mat ||= pageMaterial(page, { shine: !small });
  for (const n of NEAR_ONLY) if (!page.units.has(`${n}.lo`)) page.units.set(`${n}.lo`, NOTHING);
  const lay = createLay(page, { cell: CELL, near: NEAR, name: 'fronts' });
  // a house whose glass is mostly in broad panes is a modern one: thin even frames, a tin edge to its flat roof
  const glass = new Map();
  for (const f of fronts) {
    const spec = f.spec, R = f.relief;
    if (!spec || spec.kind !== undefined || R.wood) continue;
    yield* paneSteps(R, late);
    const g = glass.get(f.of || spec) || [0, 0];
    for (const w of [...R.wins, ...R.shops]) if (w.hid !== true) { const l = w.x1 - w.x0; g[1] += l; if (l > 2.2) g[0] += l; }
    glass.set(f.of || spec, g);
    if (late()) yield;
  }
  for (const f of fronts) {
    const { spec = {}, W, relief: R } = f, yaw = Math.atan2(f.nx, f.nz), n = [f.nx, f.nz], seed = Math.abs(Math.round((f.x * 3.1 + f.z * 7.7)));
    const wood = spec.kind === 'wood' || (spec.kind === undefined && R.wood), broad = spec.kind === undefined && !R.wood ? glass.get(f.of || spec) : undefined, flat = spec.kind === 'smooth' || (broad !== undefined && broad[0] > broad[1] * 0.4), raised = W.foot > 1.6, old = wood && seed % 3 !== 0, carved = spec.generic && wood ? seed % 4 : 0;
    const wall = typeof spec.wall === 'string' ? spec.wall : spec.wall ? `rgb(${spec.wall.map(Math.round).join()})` : R.wall || '#c8c8c8', crown = R.belts.filter((b) => b.y1 > W.eaves - 0.25).pop(), trim = crown ? crown.col : f.trim;
    const at = (s, out) => [f.x + f.ux * s + f.nx * out, f.z + f.uz * s + f.nz * out];
    const face = (s, y) => { const p = f.lay ? f.lay.at(s, y) : null; return p ? p[0] * s + p[1] * y + p[2] : null; };
    const high = (s, y) => f.y + (f.lay ? f.lay.y(s, y) : y);
    const put = (unit, s, y, out, t = 1, o) => { const [x, z] = at(s, out); lay.put(unit, x, y, z, yaw, t, o); };
    const run = (unit, s0, s1, y0, y1, out, t = 1, o = {}) => lay.stretch(unit, at(s0, out), at(s1, out), y0, y1, n, n, t, { len: 1, ...o });

    yield* paneSteps(R, late);
    // arched and round ones: the upright part as any window, a half round head on its spring line
    const doors = R.doors.slice();
    for (const a of openingsOf(R)) {
      if (a.x - a.r < -0.01 || a.x + a.r > f.len + 0.01) continue;
      const o = face(a.x, a.y);
      if (o === null) continue;
      const out = o + 0.004, y = high(a.x, a.y), t = a.sc ? toned(a.sc) : toned(wall), white = toned(a.sc && paint(a.sc) === 'pale' ? a.sc : '#e9e5dc'), m = Math.max(0.5, Math.min(3.2, (a.m || 0.06) / 0.1)), at0 = a.x - a.r, wide = a.r * 2;
      if (a.kind === 'eye') {
        put(fitRound(page, 'rpane', a.r), a.x, y, out + 0.008); put(fitRound(page, a.r < 0.45 ? 'rsash1' : 'rsash', a.r), a.x, y, out, white); put(fitRound(page, 'roundc', a.r, { m }), a.x, y, out, t);
        if (late()) yield;
        continue;
      }
      put(fitRound(page, 'archc', a.r, { m }), a.x, y, out, t);
      if (a.m > 0.1 && a.r > 0.55) put('keys', a.x, y + a.r, out, t);
      if (a.kind === 'door') { doors.push({ x0: at0, x1: a.x + a.r, h: a.y, y0: a.ya < 0.25 ? 0 : a.ya, col: a.col, frame: a.sc || a.col, light: 0, panels: 3, arch: a.r }); continue; }
      const foot = high(a.x, a.ya), h = y - foot;
      put(fit(page, 'cplastu', wide, h, { m, mf: m * 0.6 }), at0, foot, out, t);
      if (a.kind === 'gate') continue;
      const k = Math.floor(hash(a.x + f.x, a.ya) * 1.99);
      put(fitRound(page, 'apane', a.r), a.x, y, out + 0.008); put(fitRound(page, a.r < 0.45 ? 'asmall' : 'ahead', a.r), a.x, y, out, white);
      put(fit(page, `pane${3 + k}`, wide, h, { e: 0 }), at0, foot, out + 0.008); put(fit(page, wide < 0.8 ? 's0' : wide > 2 ? 's2' : 's1', wide, h), at0, foot, out, white);
      for (let n = Math.round(h / 0.95), j = 1; j < n; j++) run('tbar', at0 + 0.05, a.x + a.r - 0.05, foot + (h * j) / n, foot + (h * j) / n, out, white);
      if (a.ya > 0.7) run(spec.kind === 'stone' ? 'sills' : 'sill', at0 - a.m - 0.06, a.x + a.r + a.m + 0.06, foot + 0.005, foot + 0.005, out, spec.kind === 'stone' ? t : 1);
      if (late()) yield;
    }
    // the windows
    for (const w0 of R.wins) {
      const w = w0.cut && f.lay ? seen(w0, face) : w0;
      const wide = w.x1 - w.x0, tall = w.yb - w.ya, mid = (w.x0 + w.x1) / 2;
      if (w.hid === true || w.x0 < -0.01 || w.x1 > f.len + 0.01 || wide < 0.34 || tall < 0.34) continue;
      const o = face(mid, (w.ya + w.yb) / 2);
      if (f.lay && (o === null || (wide > 2.3 && (face(w.x0 + 0.15, (w.ya + w.yb) / 2) === null || face(w.x1 - 0.15, (w.ya + w.yb) / 2) === null)))) continue;
      const out = (o || 0) + 0.004, y = high(mid, w.ya), h = high(mid, w.yb) - y, r = hash(mid + f.x, w.ya + f.z), frame = toned(w.frame), sc = w.sc ? toned(w.sc) : frame;
      const big = wide > 2.3 && w.bars > 0;
      put(fit(page, w.lit ? 'panel' : `pane${Math.floor(r * 5.99)}`, wide, h, { e: 0 }), w.x0, y, out + 0.008);
      if (big) {                                              // a broad one: a thin frame, its uprights by the metre
        put(fit(page, 'sshop', wide, h, { L: 2.4, T: 2.2 }), w.x0, y, out, frame);
        for (let k = 1; k <= Math.min(9, w.bars); k++) put('smull', w.x0 + (wide * k) / (w.bars + 1), y, out, frame, { sy: h / 2.2 });
      } else put(fit(page, sashOf(w, wide, old, flat), wide, h), w.x0, y, out, frame);
      const m = Math.max(0.45, Math.min(2.6, (w.surround || 0.055) / 0.1));
      put(fit(page, w.surround ? (wood ? (seed % 5 < 3 ? 'cflat' : 'cmould') : 'cplast') : 'cplast', wide, h, { m, mf: m * 0.6 }), w.x0, y, out, w.surround ? sc : toned(wall));
      const mm = (w.surround || 0.055) + 0.03;
      if (w.sill) run(spec.kind === 'stone' ? 'sills' : 'sill', w.x0 - mm, w.x1 + mm, y + 0.005, y + 0.005, out, spec.kind === 'stone' ? sc : 1);
      const top = y + h + (w.surround || 0.055);
      if (w.hood || (carved === 1 && !raised)) run('hood', w.x0 - mm - 0.05, w.x1 + mm + 0.05, top, top, out, sc);
      else if (carved > 1 && wide < 1.4 && !raised && w.ya < 3) put(fit(page, carved === 2 ? 'lace' : 'ped', wide, UT, { e: 0 }), w.x0, top - (carved === 2 ? 0.05 : 0), out, sc);
      if (late()) yield;
    }
    // the shops' panes
    for (const s of R.shops) {
      const wide = s.x1 - s.x0, o = face((s.x0 + s.x1) / 2, (s.y0 + s.y1) / 2), y = high((s.x0 + s.x1) / 2, s.y0), h = high((s.x0 + s.x1) / 2, s.y1) - y, t = toned(s.frame || '#3f454c');
      if (o === null || wide < 0.6) continue;
      put(fit(page, `shop${Math.floor(hash(s.x0, f.x) * 2.99)}`, wide, h, { L: 2.4, T: 2.2, e: 0 }), s.x0, y, o + 0.012);
      put(fit(page, 'sshop', wide, h, { L: 2.4, T: 2.2 }), s.x0, y, o + 0.004, t);
      for (let k = 1; k <= (s.bars || 0); k++) put('smull', s.x0 + (wide * k) / (s.bars + 1), y, o + 0.004, t, { sy: h / 2.2 });
      if (s.awning !== undefined) {
        const L = Math.max(1, Math.round((wide + 0.2) * 4) / 4), a = (s.x0 + s.x1 - L) / 2, u = `awn${s.awning % 3}`;
        run(u, a, a + L, y + h - 0.05, y + h - 0.05, o + 0.02); for (const e of [a + 0.03, a + L - 0.03]) put('awna', e, y + h - 0.05, o + 0.02);
      }
      if (late()) yield;
    }
    // the doors
    const gaps = [];
    for (const d of doors) {
      if (raised || d.x0 < 0 || d.x1 > f.len) continue;
      const wide = d.x1 - d.x0, mid = (d.x0 + d.x1) / 2, o = face(mid, 1.0);
      if (o === null) continue;
      // (a front is drawn out downwards where its wall goes deeper than its picture: the door stands on the street's height)
      const ground = f.ground ? f.ground(...at(mid, 0.5)) : null, foot = high(mid, d.y0 || 0), y = ground === null ? foot : Math.max(foot, Math.min(ground + 0.12, high(mid, d.h) - 1.9)), high_ = high(mid, d.h) - y;
      const two = wide > 1.25, lw = two ? wide / 2 : wide, glazed = d.light > 0.75 || d.panels === 1, over = !d.arch && (d.light > 0 && d.light <= 0.75 || high_ > 2.6) ? Math.max(d.light > 0.75 ? 0 : d.light, high_ - 2.3) : 0, lh = high_ - (over ? over + 0.05 : 0);
      const t = toned(d.col), fr = toned(d.frame), unit = glazed ? 'dglass' : 'dleaf', b = o + 0.006, big = { L: 1, T: 2.1, e: 0.13 };
      put(fit(page, unit, lw, lh, { ...big, flip: two }), d.x0, y, b, t);
      if (two) put(fit(page, unit, lw, lh, big), d.x0 + lw, y, b, t);
      if (over) put(fit(page, 'dlight', wide, over, { L: 1, T: 0.35, e: 0.02 }), d.x0, y + lh + 0.05, b, fr);
      put('djamb', d.x0, y, b, fr, { sy: high_ / 2.1 }); put(fit(page, 'djamb', 0.3, 2.1, { L: 0, T: 2.1, e: 0, flip: true }), d.x1 - 0.3, y, b, fr, { sy: high_ / 2.1 });
      if (d.arch) put(fitRound(page, 'awood', d.arch), mid, y + high_, b, t); else run('dhead', d.x0 - 0.12, d.x1 + 0.12, y + high_, y + high_, b, fr);
      const up = ground === null ? 1 : Math.max(1, Math.min(5, Math.ceil((y - ground - 0.03) / 0.15)));
      for (let k = 0; k < up; k++) run('dstep', d.x0 - 0.15, d.x1 + 0.15, y - 0.15 * (k + 1), y - 0.15 * (k + 1), o + 0.02 + 0.3 * k);
      const free = (s) => !R.wins.some((w) => w.hid !== true && w.ya < 2.4 && w.x0 - 0.3 < s && w.x1 + 0.3 > s) && !R.shops.some((w) => w.x0 - 0.3 < s && w.x1 + 0.3 > s) && s > 0.3 && s < f.len - 0.3;
      if (!d.arch && (d.canopy || (spec.generic && seed % 3 === 1))) put(flat ? 'dslab' : 'dhood', mid, y + high_ + (flat ? 0.25 : 0.18), o, flat ? 1 : fr);
      const l = d.x1 + 0.42, r = d.x0 - 0.42;
      if (free(l)) put('lamp', l, y + 2.05, o + 0.01);
      if (free(r)) { put('plate', r, y + 1.95, o + 0.005); if (wood) put('boxm', r, y + 1.3, o + 0.005, [0.75 + 0.25 * hash(seed, 1), 0.75 + 0.25 * hash(seed, 2), 0.75 + 0.25 * hash(seed, 3)]); }
      gaps.push([d.x0 - 0.13, d.x1 + 0.13]);
      if (late()) yield;
    }
    // belts, the plinth's drip, corner boards (each cut where the wall steps)
    const along = (s0, s1, y, each) => {
      const k = Math.max(1, Math.ceil((s1 - s0) / 0.6)); let from = s0, on = face(s0 + (s1 - s0) / k / 2, y);
      for (let j = 1; j <= k; j++) {
        const s = s0 + ((s1 - s0) * j) / k, next = j < k ? face(s + (s1 - s0) / k / 2, y) : null;
        if (j < k && next !== null && on !== null && Math.abs(next - on) < 0.02) continue;
        if (on !== null && s - from > 0.05) each(from, s, on);
        from = s; on = next;
      }
    };
    for (const b of R.belts) if (b.y1 < W.eaves - 0.25 && spec.belts !== false) along(0, f.len, (b.y0 + b.y1) / 2, (a, e, o) => Math.abs(high(a, b.y0) - high(e, b.y0)) < 0.04 * (e - a) + 0.02 && run('belt', a, e, high((a + e) / 2, b.y0), high((a + e) / 2, b.y0), o, toned(b.col), { sy: (b.y1 - b.y0) / 0.14 }));
    const pl = R.plinth || (spec.plinth?.h ?? 0);
    if (!raised && !flat && pl > 0.2 && spec.kind !== 'stone') {
      let s = 0;
      for (const [a, b] of [...gaps.sort((p, q) => p[0] - q[0]), [f.len, f.len]]) { if (a - s > 0.2) along(s, a, pl, (p, q, o) => run('drip', p, q, high((p + q) / 2, pl), high((p + q) / 2, pl), o)); s = Math.max(s, b); }
    }
    if (wood && spec.corners !== false && !R.plain) {
      const y0 = raised ? W.foot : pl, y1 = W.eaves - 0.1, cw = spec.corners || 0.14, t = toned(trim);
      if (y1 - y0 > 1) for (const s of [0, f.len - cw]) { const o = face(s + cw / 2, (y0 + y1) / 2); if (o !== null) put('cboard', s, high(s, y0), o + 0.003, t, { sy: y1 - y0 }); }
    }
    // the upper edge: eaves and gutter, a cornice, a gable's boards, a flat roof's tin
    if (f.line?.length && spec.eaves !== false) {
      const t = toned(trim), unit = wood ? 'eave' : flat ? 'cap' : 'corn', reach = unit === 'eave' ? 0.34 : unit === 'corn' ? 0.225 : 0.05;
      const ends = [turnOf(fronts, f, 0), turnOf(fronts, f, 1)];
      for (let k = 1; k < f.line.length; k++) {
        const [s0, y0] = f.line[k - 1], [s1, y1] = f.line[k], ds = s1 - s0;
        if (ds < 0.25 || Math.abs(y1 - y0) > ds * 2.2 || Math.min(y0, y1) < 2.4) continue;
        const on = (k) => face(s0 + ds * k, y0 + (y1 - y0) * k - 0.3), o = on(0.5) ?? 0, level = Math.abs(y1 - y0) < 0.06 * ds + 0.03;
        if (f.lay && [0.2, 0.5, 0.8].some((k) => on(k) === null)) continue;      // (no wall there: the line goes over the gap between two parts of the house)
        if (!level) { if (!flat) run('rakeb', s0, s1, f.y + y0, f.y + y1, o, t); continue; }
        const a = k === 1 ? s0 - ends[0] * reach : s0, b = k === f.line.length - 1 ? s1 + ends[1] * reach : s1;
        run(unit, a, b, f.y + y0, f.y + y1, o, unit === 'eave' || unit === 'corn' ? t : 1);
        if (unit === 'eave' && k === 1 && ends[0] >= 0) put('eavec', a, f.y + y0, o, t);
        if (unit === 'corn' && k === 1 && ends[0] === 0) put('cornc', a, f.y + y0, o, t);
        if (unit !== 'cap' && !raised && ds > 4 && y0 > 2.6) {              // down from the gutter to the ground
          for (const s of ds > 18 ? [s0 + 0.26, s1 - 0.26] : [(seed & 1 ? s0 + 0.26 : s1 - 0.26)]) {
            const p = face(s, y0 / 2) ?? o, top = f.y + y0 - 0.1, foot = high(s, 0) + 0.12, len = top - 0.56 - foot - 0.45;
            if (R.wins.some((w) => w.x0 - 0.1 < s && w.x1 + 0.1 > s) || gaps.some((g) => g[0] < s && g[1] > s) || len < 0.5) continue;
            put('pbend', s, top, p); put('pipe', s, foot + 0.45, p, 1, { sy: len }); put('pshoe', s, foot, p);
            for (let y = foot + 0.7; y < top - 0.6; y += 2.1) put('pclip', s, y, p);
          }
        }
        if (late()) yield;
      }
    }
    if (late()) yield;
  }
  for (const m of yield* lay.meshes(mat, small ? { simple: true, within: FAR_PHONE * NEAR_REACH } : {})) {
    if (!small) { if (m.userData.beyond !== undefined) m.userData.within = FAR; else m.userData.within ||= NEAR; }
    group.add(m);
    yield;
  }
}

// what a wall's upper edge does at its end (0 its left one, 1 its right one): 1 round a corner that stands out, -1 into one,
// 0 nothing of this house there (it is closed off)
function turnOf(fronts, f, end) {
  const s = end ? f.len : 0, x = f.x + f.ux * s, z = f.z + f.uz * s, dx = end ? f.ux : -f.ux, dz = end ? f.uz : -f.uz;
  for (const g of fronts) {
    if (g === f) continue;
    for (const e of [0, g.len]) {
      if (Math.abs(g.x + g.ux * e - x) > 0.45 || Math.abs(g.z + g.uz * e - z) > 0.45) continue;
      const k = g.nx * dx + g.nz * dz;
      return k > 0.5 ? 1 : k < -0.5 ? -1 : 0;
    }
  }
  return 0;
}
