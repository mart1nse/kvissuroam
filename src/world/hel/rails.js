// Helsinki's railway, the metro where it is above ground, and the tram lines with their wires (tools/hel/rails.py -> public/data/hel/rails.json,
// OpenStreetMap's tracks and the city's register of what each lies in; Martin, 24 Dec 2026: "Build a realistic city ... correct").
// In squares of CELL m that come as the car comes near and go when it has left, a merged piece a kind each, as Tapa's (src/world/tapa/rails.js):
//   the railway   its beds one see-through strip with a painted picture, the rails themselves near; masts, portals and wire; its bridges
//   the trams     a strip a track laid flush in the street, one picture for asphalt, setts, grass and cast concrete with the grooved rails in it (a strip
//                 with its picture's smaller copies does not blink as thin lines do); near the car the rails' heads in steel over it; the wire, the
//                 wires across the street that hold it, from house to house or from poles
// A car meets the masts, the poles and the bridges' piers, and is carried by the railway's own bridges (one drivable shape for all of them,
// looked up by squares); tracks are for the eye, and flat where they lie in a street.
import * as THREE from 'three';
import { CITY, DATA, NORTH, RIGA, TALLINN } from '../../city.js';
import { parts } from '../../cities/parts.js';
import { still } from '../../still.js';
import { jobs } from '../../jobs.js';
import { warm } from '../../warm.js';
import { bakeMat } from '../tln/bake.js';
import { cardOnly } from '../cardonly.js';
import { cutOut } from '../loosecut.js';
import { poleShaft } from '../props.js';
import { thinFade } from '../thinfade.js';
import { RAIN, rainDark, dappleTop } from '../terrain.js';
import { wetTop, keepWet } from '../wettop.js';
import { LEAF_TOP, underLeaves } from '../leaftop.js';
import { STONE_3D, stoneTop } from '../stone3d.js';
import { bedPicture, CLAY, FOOT, lin, RUST, shape, squares, STEEL, strip, ZINC, ZINC_DARK } from '../railkit.js';

const CELL = 160, HEAD = 0.17;                                    // (a rail's top over the railway's ground)
// (a rail's middle and a strip's edge from the track's middle: the railway's, the trams'; Riga's trams run on the railway's gauge, Tallinn's on 1067 mm)
const GAUGE = 0.76, HALF = 1.8, SMALL = RIGA ? 0.76 : TALLINN ? 0.567 : 0.5, SHALF = RIGA ? 1.62 : 1.35;
const SPAN = TALLINN ? 2.4 : 1.9;      // (how far a tram's own bridge reaches to each side: Tallinn's two tracks lie 4.2 to 4.7 m apart, and nothing may lie open between them)
const REACH = RIGA ? [-11200, 14100, -13000, 13400] : TALLINN ? [-14600, 4800, -800, 14400] : [-8800, 10600, -13000, 13400];      // (the box all its own bridges lie in)
const WIRE = 5.6, HUNG = 7.05;
const MAIN = 1, YARD = 2, ASPHALT = 4, BALLAST = 8, DECK = 16;
const SLAB = lin(0xb9b1ab), SLAB_DARK = lin(0x9a928e), RAILING = lin(0x6f7c80), POLE = lin(0x8d9894), POLE_FOOT = lin(0x7a8380), WORN = lin(0xc6c3c4);
const LIFT = 0.018;                                                // (a tram's strip over the street)

export function createRails(scene, world, { phone = false, shadows = true, when = null } = {}) {
  const NEAR = phone ? 200 : 330, FAR = NEAR + 120;
  let R = null, asked = false, lifted = false, bed = null, street = null, streetHigh = null, _bed = null, _street = null, _steel = null, _wire = null, _shade = null;
  const cells = squares(scene, world, `${CITY} rails`, { size: CELL, near: NEAR, far: FAR, build, leave: (c) => { if (c.said) { c.said = false; world.giveWay(`rails ${c.x0} ${c.z0}`); } }, make: () => ({ runs: [], masts: [], wire: [], across: [], lamps: [], poles: [], decks: [], solid: false }) }), cell = cells.at;

  // the file's lists as typed ones, and which square has what: a track's steps by their middles, the rest by its place
  let tracksSoFar = 0;
  function track(t, k) {
    const n = (t.length - 1) / 2, x = new Float32Array(n), z = new Float32Array(n), s = new Float32Array(n);
    let a = 0, b = 0;
    for (let i = 0; i < n; i++) {
      a += t[1 + 2 * i]; b += t[2 + 2 * i]; x[i] = a / 10; z[i] = b / 10;
      if (i) { const dx = x[i] - x[i - 1], dz = z[i] - z[i - 1]; s[i] = s[i - 1] + Math.sqrt(dx * dx + dz * dz); }
    }
    // (off: whole lengths of the picture further on, so no two tracks beside each other have their patches side by side;
    // `k`: how far its own strip stands over the street, cm in base 36 every 2 m: tools/tln/railpave.mjs)
    return { off: (tracksSoFar++ * 13) % 97, kind: t[0] & 15, deck: (t[0] & DECK) !== 0, x, z, s, long: s[n - 1], own: null, up: k ? Uint8Array.from(k, (c) => parseInt(c, 36)) : null };
  }
  const STEP = 4;
  function runs(T) {
    const m = Math.max(1, Math.ceil(T.long / STEP)), n = T.x.length;
    let run = null, i = 0;
    for (let k = 0; k < m; k++) {
      const q = Math.min(T.long, (k + 0.5) * STEP);
      while (i + 2 < n && T.s[i + 1] < q) i++;
      const f = (q - T.s[i]) / (T.s[i + 1] - T.s[i] || 1), c = cell(T.x[i] + (T.x[i + 1] - T.x[i]) * f, T.z[i] + (T.z[i + 1] - T.z[i]) * f);
      if (!run || run.c !== c) c.runs.push(run = { c, T, a: k * STEP, b: 0 });
      run.b = Math.min(T.long, (k + 1) * STEP);
    }
  }
  const many = function* (list, f) { for (let i = 0; i < list.length; i++) { f(list[i]); if ((i & 31) === 31 && jobs.late()) yield; } };
  function* load() {
    let d;
    fetch(`${DATA}rails.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { d = j; }, () => { d = null; });
    while (d === undefined) yield 'wait';
    if (!d) return;
    const tracks = [];
    yield* many(d.t, (t) => tracks.push(track(t, d.k?.[tracks.length])));
    lifted = !!d.k;
    yield* many(d.b, ([t, a, b, rail, legs, ...y]) => {
      const T = tracks[t], D = { T, a: a / 10, b: b / 10, rail, legs: legs.map((s) => s / 10), y: Float32Array.from(y, (v) => v / 100) };
      (T.own ||= []).push(D);
      const p = at(T, (D.a + D.b) / 2); D.x = p.x; D.z = p.z;
      cell(p.x, p.z).decks.push(D); carry(D);
    });
    yield* many(tracks, runs);
    yield* many(d.m, ([x, z, w, y, lo, hi, own]) => cell(x / 10, z / 10).masts.push({ x: x / 10, z: z / 10, w: w / 1000, y: y / 100, lo: lo / 10, hi: hi === null ? null : hi / 10, own: own.map((o) => o / 10) }));
    // (a length of wire: its two ends, 1 the railway's, with the one it hangs from)
    // (a tram's that ends in a tunnel's mouth hangs under its ceiling there)
    const hung = (x, z, y, big) => { const f = big ? undefined : world.tramTunnel?.(x, z); return f === undefined ? y : f + 3.8; };
    const wire = (big) => ([x, z, y, a, b, h, ...low]) => cell((x + a / 2) / 10, (z + b / 2) / 10).wire.push([x / 10, hung(x / 10, z / 10, y / 100, big), z / 10, (x + a) / 10, hung((x + a) / 10, (z + b) / 10, (y + h) / 100, big), (z + b) / 10, big, ...low]);
    yield* many(d.c, wire(1));
    yield* many(d.s, wire(0));
    if (d.u) yield* many(d.u, wire(2));                // (Riga's trolleybuses: two of them, 0.6 m apart)
    yield* many(d.h, (h) => cell((h[0] + h[3]) / 20, (h[1] + h[4]) / 20).across.push([h[0] / 10, h[2] / 100, h[1] / 10, h[3] / 10, h[5] / 100, h[4] / 10]));
    yield* many(d.p, (p) => cell(p[0] / 10, p[1] / 10).poles.push([p[0] / 10, p[1] / 10, p[2] / 100, p[3], (p[4] || 0) / 1000, (p[5] || 0) / 10]));
    if (RIGA) {                                        // (its lamps on wires from house to house, furniture.py's: x, z, the street's way, half the wire's length)
      d = undefined;
      fetch(`${DATA}wires.json`).then((r) => (r.ok ? r.json() : null)).then((j) => { d = j; }, () => { d = null; });
      while (d === undefined) yield 'wait';
      if (d) yield* many(d.l, (l) => cell(l[0] / 10, l[1] / 10).lamps.push(l));
    }
    d = null;
    bed = yield* bedPicture(phone ? 256 : 512);
    [street, streetHigh] = yield* streetPicture(phone ? 256 : 512);
    world.addSlab({ x0: REACH[0], x1: REACH[1], z0: REACH[2], z1: REACH[3], at: onDeck });
    R = tracks; cells.again();
    if (NORTH) underLeaves(steelMat());
    if (NORTH || RAIN) for (const m of [streetMat(), steelMat()]) warm.soon(m, { shadows });      // (their programs as the city starts, not as the first track comes near)
    if (RIGA || NORTH) warm.soon(wireMat(), { shadows: false, bare: true });      // (and the wires' over them)
  }

  // where along a track, with its way there
  const P = { x: 0, z: 0, tx: 1, tz: 0 };
  function at(T, s, from = 0) {
    let i = from;
    while (i + 2 < T.s.length && T.s[i + 1] < s) i++;
    const L = T.s[i + 1] - T.s[i] || 1, f = (s - T.s[i]) / L;
    P.x = T.x[i] + (T.x[i + 1] - T.x[i]) * f; P.z = T.z[i] + (T.z[i + 1] - T.z[i]) * f;
    P.tx = (T.x[i + 1] - T.x[i]) / L; P.tz = (T.z[i + 1] - T.z[i]) / L; P.i = i;
    return P;
  }
  // (a bridge says its ends in tenths of a metre: the track that ends with it may be some centimetres longer, and lay down the bank there)
  const deckOf = (T, s) => { if (T.own) for (let i = 0; i < T.own.length; i++) { const D = T.own[i]; if (s >= D.a - 0.06 && s <= D.b + 0.06) return D; } return null; };
  const deckY = (D, s) => { const n = D.y.length - 1, f = Math.max(0, Math.min(n, (s - D.a) / (D.b - D.a || 1) * n)), i = Math.min(n - 1, Math.floor(f)); return D.y[i] + (D.y[i + 1] - D.y[i]) * (f - i); };

  // the railway's own bridges carry a car: which stand over a square of 32 m
  const over = new Map();
  function carry(D) {
    const seen = new Set();
    for (let s = D.a; s < D.b + 8; s += 8) {
      const p = at(D.T, Math.min(s, D.b));
      for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) seen.add(Math.floor((p.x + 3 * a) / 32) * 4096 + Math.floor((p.z + 3 * b) / 32));
    }
    for (const k of seen) { const l = over.get(k); if (l) l.push(D); else over.set(k, [D]); }
  }
  function onDeck(x, z) {
    const l = over.get(Math.floor(x / 32) * 4096 + Math.floor(z / 32));
    if (l === undefined) return -Infinity;
    let top = -Infinity;
    for (let k = 0; k < l.length; k++) {
      const D = l[k], T = D.T, half = T.kind < ASPHALT ? 2.3 : SPAN;
      for (let i = 0; i + 1 < T.x.length; i++) {
        if (T.s[i + 1] < D.a || T.s[i] > D.b) continue;
        const ux = T.x[i + 1] - T.x[i], uz = T.z[i + 1] - T.z[i], L = T.s[i + 1] - T.s[i] || 1, q = ((x - T.x[i]) * ux + (z - T.z[i]) * uz) / (L * L);
        if (q < 0 || q > 1) continue;
        const o = ((x - T.x[i]) * -uz + (z - T.z[i]) * ux) / L, s = T.s[i] + q * L;
        if (o < -half || o > half || s < D.a || s > D.b) continue;
        const y = deckY(D, s);
        if (y > top) top = y;
      }
    }
    return top;
  }

  function* build(c) {
    const group = still(new THREE.Group());
    group.name = `${CITY} rails`;
    const B = strip(), S = strip(), iron = strip(), steel = strip(), poles = strip(), deck = strip(), wire = [];
    for (const r of c.runs) { if (r.T.kind < ASPHALT || r.T.kind === BALLAST) lay(r, B, iron); else flush(r, S, steel); if (jobs.late()) yield; }
    for (const m of c.masts) { support(m, poles); if (jobs.late()) yield; }
    const own = [];
    for (const p of c.poles) { const a = poles.i.length; pole(p, poles, wire); if (p[3] !== 2) own.push([p, a, poles.i.length - a]); if (jobs.late()) yield; }
    for (const D of c.decks) { bridge(D, deck); if (jobs.late()) yield; }
    for (const w of c.wire) { if (w[6] === 1) hang(w, wire); else if (w[6]) twin(w, wire); else sagging(w, 0.12, 3, wire); }
    for (const w of c.across) sagging(w, 0.35, 4, wire);
    for (const l of c.lamps) lampWire(l, wire);
    yield;
    const { x0, z0 } = c;
    const put = (m, within) => { m.position.set(x0, 0, z0); m.userData.within = within; m.userData.ahead = true; m.name = `${CITY} rails`; group.add(m); };
    const solid = (T, mat, within, cast, uv = false, cut = false) => {
      if (!T.i.length) return null;
      const m = new THREE.Mesh(shape(T, x0, z0, uv, cut), mat);
      m.receiveShadow = shadows; m.castShadow = cast && shadows; put(m, within);
      return m;
    };
    solid(B, bedMat(), phone ? 190 : 310, false, true); yield;
    solid(S, streetMat(), phone ? 170 : 300, false, true); yield;
    solid(iron, bakeMat('paint'), phone ? 45 : 100, false); yield;
    solid(steel, steelMat(), phone ? 40 : 90, false); yield;
    const up = solid(poles, bakeMat('paint'), phone ? 190 : 320, true, false, own.length > 0); yield;
    if (own.length && world.giveWay) { world.giveWay(`rails ${x0} ${z0}`, own.map((o) => loosePole(up, ...o))); c.said = true; }
    solid(deck, bakeMat('concrete'), FAR, true); yield;
    if (wire.length) {
      const g = new THREE.BufferGeometry(), p = new Float32Array(wire.length);
      for (let i = 0; i < p.length; i += 3) { p[i] = wire[i] - x0; p[i + 1] = wire[i + 1]; p[i + 2] = wire[i + 2] - z0; }
      g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.computeBoundingSphere(); cardOnly(g);
      put(new THREE.LineSegments(g, wireMat()), phone ? 90 : 170);
      if (NORTH && shadows) { yield; put(wireShade(wire, x0, z0), 95); }
    }
    if (!c.solid) { c.solid = true; yield* stop(c); }
    return group;
  }

  // what of a square stops a car, said once
  function* stop(c) {
    const list = [];
    for (const M of c.masts) for (const o of M.hi === null ? [M.lo] : [M.lo, M.hi]) list.push({ x: M.x - Math.sin(M.w) * o, z: M.z + Math.cos(M.w) * o, yaw: -M.w, hx: 0.22, hz: 0.22 });
    if (!world.giveWay) for (const [x, z, , kind] of c.poles) if (kind !== 2) list.push({ x, z, yaw: 0, hx: 0.13, hz: 0.13 });
    if (list.length) yield* world.addSolidsSteps(list);
    const legs = [];
    for (const D of c.decks) for (const s of D.legs) { const p = at(D.T, s); legs.push([p.x, p.z, p.tx, p.tz, 1.35, deckY(D, s) - 1, 0.45]); }
    if (legs.length) world.addPiers(legs);
  }

  function bedMat() {
    if (!_bed) { _bed = new THREE.MeshLambertMaterial({ map: bed, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); _bed.userData.shared = true; underLeaves(_bed); }
    return _bed;
  }
  function streetMat() {
    if (!_street) { _street = new THREE.MeshLambertMaterial({ map: street, vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }); _street.userData.shared = true;
      if (RAIN) { _street.onBeforeCompile = (sh) => wetTop(sh, 0.34, phone); _street.customProgramCacheKey = () => 'wet track'; }
      if (RAIN) keepWet(_street);
      if (NORTH) { const { railMirror } = parts[CITY]; _street.onBeforeCompile = (sh) => railMirror(sh, { at: SMALL, half: SHALF }); _street.customProgramCacheKey = () => 'track that mirrors the sky'; }
      if (STONE_3D) {                    // (its setts stand up out of their joints, the rails out of their groove: src/world/stone3d.js)
        const had = _street.onBeforeCompile, key = _street.customProgramCacheKey(), px = streetHigh.image.width, long = streetHigh.image.height;
        _street.onBeforeCompile = (sh, r) => {
          sh.uniforms.uHigh = { value: streetHigh };
          stoneTop(sh, {
            px: [4 * px, long], uv: 'vMapUv', head: 'uniform sampler2D uHigh;\nfloat tkTar = 0.0;', first: PATCHED, deep: '(vMapUv.x > 0.25 && vMapUv.x < 0.5 ? 0.036 * (1.0 - tkTar) : 0.0)', hold: 'stU.x = clamp(stU.x, 0.2505, 0.4995);',
            read: (uv, lod) => `textureLod(uHigh, (${uv}) * vec2(4.0, 1.0) - vec2(1.0, 0.0), ${lod}).r`, plain: 'texture2D(map, stU)', use: 'diffuseColor *= vec4(stT.rgb * 1.14, stT.a); if (tkTar > 0.0) diffuseColor = mix(diffuseColor, vec4(vec3(0.088, 0.085, 0.088) * (0.8 + 1.1 * stT.g), 1.0), tkTar);',
          });
          had.call(_street, sh, r);
          if (!LEAF_TOP) dappleTop(sh);               // (lit as the road it lies in: that takes more of the light where shade lies round a spot)
        };
        _street.customProgramCacheKey = () => `${key} with depth`;
      }
      underLeaves(_street); }
    return _street;
  }
  // (after rain the rails are the brightest thing in the street: a kind of their own there, the plain line's program)
  function steelMat() {
    if (NORTH && !_steel) {
      _steel = thinFade(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); _steel.userData.shared = true;
      const fade = _steel.onBeforeCompile, { railMirror } = parts[CITY];
      _steel.onBeforeCompile = (sh, r) => { fade.call(_steel, sh, r); railMirror(sh); }; _steel.customProgramCacheKey = () => 'rails that mirror the sky';
    }
    if (!RAIN) return _steel || bakeMat('line');
    if (!_steel) { _steel = rainDark(thinFade(new THREE.MeshLambertMaterial({ vertexColors: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })), -0.9); _steel.userData.shared = true; }
    return _steel;
  }
  // The wires' shadows on the road (Martin, 26 Dec 2026, of the light and shade under the northern lights: "do all 1-9"): a line casts none in three.js, and
  // 2 cm of wire would be a third of a texel of the moon's picture. So in the shadow pass alone each length is two crossed strips of 9 cm, still, kept with the
  // rest that stands still (src/shadowcache.js)
  function wireShade(wire, x0, z0) {
    const n = wire.length / 6, p = new Float32Array(n * 24), I = n * 8 > 65535 ? new Uint32Array(n * 12) : new Uint16Array(n * 12), W = 0.045;
    for (let k = 0, o = 0, q = 0; k < n; k++) {
      const w = k * 6, dx = wire[w + 3] - wire[w], dz = wire[w + 5] - wire[w + 2], l = Math.sqrt(dx * dx + dz * dz) || 1, ax = -dz / l * W, az = dx / l * W, v = o / 3;
      for (let e = 0; e < 2; e++) for (let c = 0; c < 4; c++, o += 3) {
        const f = c & 2 ? -1 : 1, i = w + (c & 1) * 3;
        p[o] = wire[i] - x0 + (e ? 0 : ax * f); p[o + 1] = wire[i + 1] + (e ? W * f : 0); p[o + 2] = wire[i + 2] - z0 + (e ? 0 : az * f);
      }
      for (let e = 0; e < 8; e += 4) { I[q++] = v + e; I[q++] = v + e + 1; I[q++] = v + e + 2; I[q++] = v + e + 1; I[q++] = v + e + 3; I[q++] = v + e + 2; }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(I, 1)); g.computeBoundingSphere(); cardOnly(g);
    if (!_shade) { _shade = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }); _shade.userData.shared = true; }
    const m = new THREE.Mesh(g, _shade);
    m.castShadow = true; m.userData.shadowOnly = true;
    return m;
  }
  function wireMat() { if (!_wire) { _wire = new THREE.LineBasicMaterial({ color: 0x4c4a58, transparent: true, opacity: 0.7 }); if (RIGA) thinFade(_wire); _wire.userData.shared = true; } return _wire; }

  // how high what a track lies on is at a point beside it: its own bridge, a street's bridge, or the ground
  // (a tram's track ends some way inside Eliel Saarisen tie's tunnel, on its floor, where the tunnel's own rails go on)
  // (the pavements come nearer the car than the rails do, so where a file says how far a tram's strip is raised its word counts, not what is laid by then)
  const upAt = (T, s) => { if (T.up === null) return 0; const n = T.up.length - 1, f = Math.max(0, Math.min(n, s / T.long * n)), i = Math.min(n - 1, Math.floor(f)); return (T.up[i] + (T.up[i + 1] - T.up[i]) * (f - i)) / 100; };
  const under = (T, D, s, x, z) => (D ? deckY(D, s) : T.deck ? world.topAt(x, z, 1) : (T.kind >= ASPHALT && world.tramTunnel?.(x, z)) || (lifted ? world.bareAt(x, z) + upAt(T, s) : world.heightAt(x, z)));

  // a length of the railway: its bed (the picture's left half a main line's, its right half a yard's) and its two rails; the trams' on ballast are the
  // same, narrower: their sleepers are as much shorter as their gauge is
  function lay({ T, a, b }, B, iron) {
    const k = T.kind === BALLAST && !RIGA ? SMALL / GAUGE : 1, gauge = GAUGE * k, u0 = T.kind === YARD ? 0.504 : 0.004, uw = 0.492;
    const n = Math.max(1, Math.round((b - a) / STEP));
    let i = 0, had = null;
    for (let e = 0; e <= n; e++) {
      const s = a + (b - a) * e / n, p = at(T, s, i), { x, z, tx, tz } = p, nx = -tz, nz = tx, D = deckOf(T, s);
      i = p.i;
      // (the ground under each rail, evened along the track: it has the map's 2 m grid in it)
      let l = 0, r = 0;
      for (let q = -1; q <= 1; q++) { l += under(T, D, s, x + tx * 2 * q - nx * gauge, z + tz * 2 * q - nz * gauge) / 3; r += under(T, D, s, x + tx * 2 * q + nx * gauge, z + tz * 2 * q + nz * gauge) / 3; }
      const h = (l + r) / 2, slope = Math.max(-0.1, Math.min(0.1, (r - l) / (2 * gauge))), y = (o, up) => h + slope * o + up, now = [B.n, iron.n], v = s / 4.8;
      for (const [o, up] of [[-HALF, -0.05], [-1.35, 0.07], [1.35, 0.07], [HALF, -0.05]]) B.add(x + nx * o * k, y(o * k, up), z + nz * o * k, 0, 1, 0, 1, 1, 1, u0 + uw * (o + HALF) / (2 * HALF), v);
      for (const o of [-gauge, gauge]) for (const [d, up, m, c] of [[-0.036, -0.04, -1, RUST], [-0.036, HEAD, -1, RUST], [-0.036, HEAD, 0, STEEL], [0.036, HEAD, 0, STEEL], [0.036, HEAD, 1, RUST], [0.036, -0.04, 1, RUST]]) iron.add(x + nx * (o + d), y(o, up), z + nz * (o + d), m ? nx * m : 0, m ? 0 : 1, m ? nz * m : 0, ...c);
      if (had) {
        for (let g = 0; g < 3; g++) B.i.push(had[0] + g, had[0] + g + 1, now[0] + g, had[0] + g + 1, now[0] + g + 1, now[0] + g);
        for (let q = 0; q < 2; q++) for (const g of [0, 2, 4]) { const m = had[1] + q * 6 + g, w = now[1] + q * 6 + g; iron.i.push(m, m + 1, w, m + 1, w + 1, w); }
      }
      had = now;
    }
  }

  // a length of a tram's track, flush in the street: the strip on the street's own ground at five places across it, every 2 m; the rails' heads over it
  const CROSS = [-SHALF, -SMALL, 0, SMALL, SHALF];
  function flush({ T, a, b }, S, steel) {
    const u0 = (T.kind - ASPHALT) / 4 + 0.002, uw = 0.246, n = Math.max(1, Math.round((b - a) / 2));
    let i = 0, had = null;
    for (let e = 0; e <= n; e++) {
      const s = a + (b - a) * e / n, p = at(T, s, i), { x, z, tx, tz } = p, nx = -tz, nz = tx, D = deckOf(T, s), now = [S.n, steel.n], v = s / 4.8 + T.off;
      i = p.i;
      let l = 0, r = 0;
      for (let q = 0; q < 5; q++) {
        const o = CROSS[q], px = x + nx * o, pz = z + nz * o, y = under(T, D, s, px, pz) + LIFT;
        if (q === 1) l = y; else if (q === 3) r = y;
        S.add(px, y, pz, 0, 1, 0, 1, 1, 1, u0 + uw * (o + SHALF) / (2 * SHALF), v);
      }
      for (const [o, y] of [[-SMALL, l], [SMALL, r]]) for (const d of [-0.028, 0.028]) steel.add(x + nx * (o + d), y + 0.006, z + nz * (o + d), 0, 1, 0, ...WORN);
      if (had) {
        for (let g = 0; g < 4; g++) S.i.push(had[0] + g, had[0] + g + 1, now[0] + g, had[0] + g + 1, now[0] + g + 1, now[0] + g);
        for (const g of [0, 2]) steel.i.push(had[1] + g, had[1] + g + 1, now[1] + g, had[1] + g + 1, now[1] + g + 1, now[1] + g);
      }
      had = now;
    }
  }

  // a bridge of the railway's own: a slab with a raised edge, a railing on the side where no other track lies, its piers and its ends' walls
  // (16: level with the street's own bridge on both sides of it, so a slab with nothing over its top)
  function bridge(D, S) {
    const T = D.T, edge = D.rail & 16 ? -0.02 : 0.28, half = T.kind < ASPHALT ? 2.3 : SPAN, thick = D.b - D.a > 26 ? 1.25 : 0.7, brim = D.rail & 16 ? SLAB_DARK : SLAB, n = Math.max(1, Math.round((D.b - D.a) / 6));
    const quad = (a, b, c, d, nx, ny, nz, col) => { const k = S.n; for (const q of [a, b, c, d]) S.add(q[0], q[1], q[2], nx, ny, nz, col[0], col[1], col[2]); S.i.push(k, k + 1, k + 2, k, k + 2, k + 3); };
    let had = null;
    for (let e = 0; e <= n; e++) {
      const s = D.a + (D.b - D.a) * e / n, p = at(T, s), nx = -p.tz, nz = p.tx, y = deckY(D, s), q = (o, up) => [p.x + nx * o, y + up, p.z + nz * o];
      const now = { nx, nz, tl: q(-half, edge), tr: q(half, edge), il: q(-half + 0.3, edge), ir: q(half - 0.3, edge), fl: q(-half + 0.3, -0.02), fr: q(half - 0.3, -0.02), bl: q(-half, -thick), br: q(half, -thick), q };
      if (had) {
        const h = had, m = now;
        quad(h.fl, h.fr, m.fr, m.fl, 0, 1, 0, SLAB_DARK);
        quad(h.br, h.bl, m.bl, m.br, 0, -1, 0, SLAB_DARK);
        quad(h.tl, m.tl, m.bl, h.bl, -nx, 0, -nz, SLAB); quad(m.tr, h.tr, h.br, m.br, nx, 0, nz, SLAB);
        quad(h.tl, h.il, m.il, m.tl, 0, 1, 0, brim); quad(h.ir, h.tr, m.tr, m.ir, 0, 1, 0, brim);
        if (edge > 0) { quad(h.il, h.fl, m.fl, m.il, nx, 0, nz, SLAB); quad(h.fr, h.ir, m.ir, m.fr, -nx, 0, -nz, SLAB); }
        for (const [bit, w] of [[1, -1], [2, 1]]) if (D.rail & bit) {
          for (const up of [0.75, 1.3]) S.bar(h.q(w * (half - 0.12), up), m.q(w * (half - 0.12), up), 0.03, RAILING);
          S.bar(m.q(w * (half - 0.12), 0.25), m.q(w * (half - 0.12), 1.3), 0.035, RAILING);
        }
      }
      had = now;
    }
    const block = (s, along, wide, top) => {
      const p = at(T, s), nx = -p.tz, nz = p.tx, { tx, tz, x, z } = p, foot = world.heightAt(x, z) - 0.6;
      if (top - foot < 1.2) return;
      const c = (a, o, y) => [x + tx * a * along + nx * o * wide, y, z + tz * a * along + nz * o * wide];
      quad(c(1, -1, top), c(1, 1, top), c(1, 1, foot), c(1, -1, foot), tx, 0, tz, SLAB_DARK); quad(c(-1, 1, top), c(-1, -1, top), c(-1, -1, foot), c(-1, 1, foot), -tx, 0, -tz, SLAB_DARK);
      quad(c(1, 1, top), c(-1, 1, top), c(-1, 1, foot), c(1, 1, foot), nx, 0, nz, SLAB_DARK); quad(c(-1, -1, top), c(1, -1, top), c(1, -1, foot), c(-1, -1, foot), -nx, 0, -nz, SLAB_DARK);
    };
    if (!(D.rail & 4)) block(D.a + 0.4, 0.4, half, deckY(D, D.a) - thick + 0.02);      // (4, 8: it goes on as another bridge there, so no wall down to the ground)
    if (!(D.rail & 8)) block(D.b - 0.4, 0.4, half, deckY(D, D.b) - thick + 0.02);
    for (const s of D.legs) block(s, 0.45, 1.35, deckY(D, s) - thick + 0.02);
  }

  // a mast with its arm, or a portal over some tracks with a post at each side
  function support({ x, z, w, y, lo, hi, own }, S) {
    const tx = Math.cos(w), tz = Math.sin(w), nx = -tz, nz = tx, Q = (o, up, along = 0) => [x + nx * o + tx * along, up, z + nz * o + tz * along], G = (o) => world.heightAt(x + nx * o, z + nz * o);
    const y0 = y + HEAD, bar = S.bar;
    const mast = (o, top) => { const g = G(o); bar(Q(o, g - 0.6), Q(o, g + 0.28), 0.36, FOOT); bar(Q(o, g + 0.2, -0.09), Q(o, top, -0.09), 0.035, ZINC); bar(Q(o, g + 0.2, 0.09), Q(o, top, 0.09), 0.035, ZINC); bar(Q(o, g + 0.2), Q(o, top), 0.075, ZINC_DARK); };
    const arm = (o, q) => {
      const s = Math.sign(q - o) || 1, e = q + s * 0.1, u = (v) => y0 + v;
      bar(Q(o + s * 0.1, u(HUNG - 0.05)), Q(o + s * 0.45, u(HUNG - 0.05)), 0.055, CLAY); bar(Q(o + s * 0.45, u(HUNG - 0.05)), Q(e, u(HUNG)), 0.024, ZINC);
      bar(Q(o + s * 0.1, u(5.95)), Q(o + s * 0.45, u(6.05)), 0.055, CLAY); bar(Q(o + s * 0.45, u(6.05)), Q(q - s * 0.25, u(HUNG - 0.06)), 0.024, ZINC);
      const m = o + (q - o) * 0.5; bar(Q(m, u(6.05 + (HUNG - 6.1) * 0.42)), Q(q + s * 0.55, u(6.0)), 0.018, ZINC); bar(Q(q + s * 0.55, u(6.0)), Q(q, u(WIRE + 0.03)), 0.013, ZINC_DARK);
    };
    if (hi === null) { mast(lo, y0 + 7.9); arm(lo, own[0]); return; }
    const top = y0 + 8.7, low = top - 0.62, n = Math.max(4, Math.round((hi - lo) / 1.6));
    mast(lo, top + 0.1); mast(hi, top + 0.1);
    for (const e of [-0.2, 0.2]) { bar(Q(lo, top, e), Q(hi, top, e), 0.03, ZINC); bar(Q(lo, low, e), Q(hi, low, e), 0.03, ZINC); }
    for (let i = 0; i < n; i++) { const a = lo + (hi - lo) * i / n, b = lo + (hi - lo) * (i + 1) / n, e = i % 2 ? 0.2 : -0.2; bar(Q(a, i % 2 ? top : low, e), Q(b, i % 2 ? low : top, -e), 0.018, ZINC_DARK); }
    for (const q of own) { const o = q + (q - lo > hi - q ? -1 : 1) * 1.9; bar(Q(o, low), Q(o, y0 + 5.7), 0.05, ZINC); arm(o, q); }
  }

  // where such a pole's foot is (on a bridge it stands in the deck, 6.9 m under its top, not on the sea's floor)
  const deckPole = (x, z, top) => world.heightAt(x, z) < top - 9.5;
  // and a car knocks it over (src/world/props.js: Martin, 30 Dec 2026, of these: "a few fairly heavy posts that dont move in riga"); the wires stay up
  function loosePole(mesh, [x, z, top, kind, way, reach], first, count) {
    const up = deckPole(x, z, top), y = up ? top - 6.9 : world.heightAt(x, z), h = top - y, arm = kind === 1;
    // (the pole's own frame has its arm along +z)
    let sh = null;
    return { ...cutOut([[mesh, [first, count], true]], x, y, z), make: undefined, id: `w:${x}_${z}`, x, y, z, up, cs: arm ? Math.sin(way) : 1, sn: arm ? Math.cos(way) : 0, mass: 230, reach: 0.15, stands: [0.12, h], get sh() { return (sh ||= poleShaft(h, arm ? reach : 0)); } };
  }
  // a tram's pole: a round one with a collar; with an arm of its own over the tracks and the stay that holds it
  function pole([x, z, top, kind, way, reach], S, wire) {
    const g = deckPole(x, z, top) ? top - 7.2 : world.heightAt(x, z) - 0.3;
    if (kind !== 2) { tube(S, x, z, g, g + 1.5, 0.135, 0.125, POLE_FOOT); tube(S, x, z, g + 1.5, top, 0.105, 0.075, POLE); tube(S, x, z, top, top + 0.12, 0.09, 0.03, POLE_FOOT); }
    if (!kind) return;
    const c = Math.cos(way), s = Math.sin(way), Q = (r, y) => [x + c * r, y, z + s * r], y = top - 0.9;
    S.bar(Q(0.05, y), Q(reach + 0.4, y + 0.12), 0.032, POLE);
    S.bar(Q(0.05, top - 0.1), Q(reach * 0.72, y + 0.12), 0.012, ZINC_DARK);
    wire.push(...Q(reach, y + 0.1), ...Q(reach, y - 0.5));
  }
  function tube(S, x, z, y0, y1, r0, r1, col) {
    const k = S.n, N = 7;
    for (let i = 0; i <= N; i++) { const a = i / N * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); S.add(x + c * r0, y0, z + s * r0, c, 0, s, ...col); S.add(x + c * r1, y1, z + s * r1, c, 0, s, ...col); }
    for (let i = 0; i < N; i++) { const a = k + 2 * i; S.i.push(a, a + 1, a + 3, a, a + 3, a + 2); }
  }

  // a wire that sags by a share of its length's hundredth, in n straight lengths
  function sagging([x0, y0, z0, x1, y1, z1], share, n, out) {
    const L = Math.sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2), sag = share * Math.min(1, L / 30);
    let a = [x0, y0, z0];
    for (let i = 1; i <= n; i++) { const f = i / n, b = [x0 + (x1 - x0) * f, y0 + (y1 - y0) * f - sag * 4 * f * (1 - f), z0 + (z1 - z0) * f]; out.push(...a, ...b); a = b; }
  }
  // (a lamp's: from one wall down to it and up to the other)
  function lampWire([x, z, way, half], out) {
    const a = way * Math.PI / 180, X = x / 10, Z = z / 10, dx = Math.cos(a) * half / 10, dz = Math.sin(a) * half / 10, y = world.heightAt(X, Z);
    for (const s of [-1, 1]) sagging([X + s * dx, y + 8.35, Z + s * dz, X, y + 7.48, Z], 0.12, 2, out);
  }
  function twin([x0, y0, z0, x1, y1, z1], out) {
    const L = Math.sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2) || 1, nx = -(z1 - z0) / L * 0.3, nz = (x1 - x0) / L * 0.3;
    for (const o of [-1, 1]) sagging([x0 + o * nx, y0, z0 + o * nz, x1 + o * nx, y1, z1 + o * nz], 0.12, 2, out);
  }
  // the railway's: the one over the rails, the one it hangs from, five thin ones between them
  // (under one of Riga's low bridges a short length of them, which says itself how high each hangs over the rail at its two ends, in cm: both, then both)
  function hang([x0, a, z0, x1, b, z1, , u0, u1, w0, w1], out) {
    if (u0 !== undefined) { const e = a + HEAD, f = b + HEAD; out.push(x0, e + w0 / 100, z0, x1, f + w1 / 100, z1, x0, e + u0 / 100, z0, x1, f + u1 / 100, z1, x0, e + u0 / 100, z0, x0, e + w0 / 100, z0); return; }
    const L = Math.sqrt((x1 - x0) ** 2 + (z1 - z0) ** 2), sag = Math.min(1.15, L * L / 3000), q = (f, y) => [x0 + (x1 - x0) * f, a + (b - a) * f + HEAD + y, z0 + (z1 - z0) * f], up = (f) => HUNG - sag * 4 * f * (1 - f);
    out.push(...q(0, WIRE), ...q(1, WIRE));
    for (let i = 0; i < 6; i++) out.push(...q(i / 6, up(i / 6)), ...q((i + 1) / 6, up((i + 1) / 6)));
    for (let i = 1; i < 6; i++) out.push(...q(i / 6, up(i / 6)), ...q(i / 6, WIRE));
  }

  return {
    update(car) {
      if (!car) return;
      if (!asked && (!when || when(car.x, car.z))) { asked = true; jobs.add(function* () { yield* load(); }, `${CITY} rails`); }
      if (R) cells.update(car);
    },
    info: () => ({ ...cells.info(), tracks: R && R.length }),
  };
}

// Where the stones between two rails were taken up and never laid again: a rough black patch of tarmac (Martin, 26 Dec 2026, with a photo of one: "somen
// repaired patches"), one in six stretches of 17 m; and a stretch is a little lighter or darker than the next. By the way along the track alone: no list of them
const PATCHED = `if (vMapUv.x > 0.25 && vMapUv.x < 0.5) {
          float tkX = fract((vMapUv.x - 0.002) * 4.0) * ${(2 * SHALF / 0.984).toFixed(4)} - ${SHALF.toFixed(3)}, tkY = vMapUv.y * 4.8, tkI = floor(tkY / 17.0), tkH = fract(sin(tkI * 78.233 + 3.1) * 43758.5453);
          if (tkH < 0.17) {
            float tkA = fract(tkH * 91.7), tkB = fract(tkH * 371.3);
            float tkD = max(abs(tkY - (tkI + 0.5) * 17.0 - (tkA - 0.5) * 8.0) - 0.45 - 1.7 * tkB * tkB, abs(tkX) - ${(SMALL - 0.10).toFixed(3)}) + 0.030 * sin(tkX * 21.0 + tkI) + 0.024 * sin(tkX * 57.0 - tkY * 13.0) + 0.018 * sin(tkY * 41.0);
            tkTar = 1.0 - smoothstep(-0.012, 0.012 + fwidth(tkY), tkD);
          }
        }`;

// The trams' one picture: four strips side by side, each 2.7 m across and 4.8 m along, the two grooved rails 1 m apart in all of them: asphalt (see-through
// but for the rails, the bitumen poured beside them and a paler patch between), granite setts, grass and cast concrete.
function* streetPicture(N) {
  const W = 2 * N, H = N, cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d'), im = g.createImageData(W, H), D = im.data, one = W / 4, px = 2 * SHALF / one, py = 4.8 / H;
  let seed = 97;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, NB = 32, blot = new Float32Array(NB * NB), fine = new Float32Array(4096);
  for (let i = 0; i < blot.length; i++) blot[i] = rnd();
  for (let i = 0; i < 4096; i++) fine[i] = rnd();
  // (a soft noise that repeats every 4.8 m along: y in whole parts of the picture)
  const soft = (x, y, ky) => { const a = ((x % NB) + NB) % NB, b = (y * ky % ky + ky) % ky, i = Math.floor(a), j = Math.floor(b), f = a - i, h = b - j, F = f * f * (3 - 2 * f), K = h * h * (3 - 2 * h), q = (m, n) => blot[(n % ky) * NB + (m % NB)]; return (q(i, j) * (1 - F) + q(i + 1, j) * F) * (1 - K) + (q(i, j + 1) * (1 - F) + q(i + 1, j + 1) * F) * K; };
  // (setts: rows across the track 0.15 m deep, each stone some 0.2 m wide, every row's stones set off from the last's)
  const ROWS = 32, deep = 4.8 / ROWS;
  function sett(x, y, out) {
    const r = Math.floor(y / deep), o = fine[(r * 13) & 4095] * 0.2, X = (x + 1.6 + o) / 0.205, c = Math.floor(X), id = (r * 97 + c * 31) & 4095, w = 0.085 * (fine[id] - 0.5), e = Math.min((X - c) * 0.205, (1 - X + c) * 0.205), f = Math.min(y - r * deep, (r + 1) * deep - y) + w * 0.04;
    out.edge = Math.min(e, f); out.id = id;
    return out;
  }
  // (the same with depth, as such a street is laid: long blocks in rows along the outside of each rail, stones across between the rails and beyond them, no two
  // rows of a width, all of it hewn by hand; half: a stone's half length and depth, m: a point's place from its middle)
  const LONG = SMALL > 0.6 ? 1 : 0, OUT = [0.050, 0.205, 0.345];
  const at = (r) => { const k = ((r % ROWS) + ROWS) % ROWS; return r * deep + 0.045 * (fine[(k * 29 + 5) & 4095] - 0.5); };
  function laid(x, y, out) {
    const rail = Math.abs(x) - SMALL, s = x < 0 ? 1 : 0;
    let mx, my, hx, hy, id;
    const along = LONG && rail < 0 && rail > -0.245 ? 2 : rail > 0 && rail < OUT[2] ? (rail < OUT[1] ? 0 : 1) : -1;
    if (along >= 0) {
      const a = along === 2 ? -0.245 : OUT[along], b = along === 2 ? -0.100 : OUT[along + 1], n = 14, one_ = 4.8 / n, u = y / one_ + 0.37 * along + 0.21 * s, edge = (k) => k + 0.42 * (fine[(((k % n) + n) % n * 17 + along * 211 + s * 97) & 4095] - 0.5);
      let c = Math.floor(u); if (u < edge(c)) c--; else if (u >= edge(c + 1)) c++;
      const e0 = edge(c), e1 = edge(c + 1);
      mx = rail - (a + b) / 2; hx = (b - a) / 2; my = (u - (e0 + e1) / 2) * one_; hy = (e1 - e0) / 2 * one_; id = (((c % n) + n) % n * 37 + along * 1301 + s * 733 + 11) & 4095;
    } else {
      const Y = y + (rail < 0 ? 0.035 * (1 - x * x / (SMALL * SMALL)) : 0.012 * Math.sin(x * 9)) + (s ? 0.04 : 0) * (rail > 0 ? 1 : 0);
      let r = Math.floor(Y / deep); if (Y < at(r)) r--; else if (Y >= at(r + 1)) r++;
      const k = ((r % ROWS) + ROWS) % ROWS, wide = 0.165 + 0.085 * fine[(k * 41) & 4095], X = (x + 1.7 + fine[(k * 13) & 4095] * 0.2) / wide, c = Math.floor(X), y0 = at(r), y1 = at(r + 1);
      mx = (X - c - 0.5) * wide; hx = wide / 2; my = Y - (y0 + y1) / 2; hy = (y1 - y0) / 2; id = (k * 97 + c * 31 + 7) & 4095;
    }
    const f = fine[id], t = (fine[(id * 5) & 4095] - 0.5) * 0.12, a = mx - t * my, b = my + t * mx, R = 0.026, gap = 0.006 + 0.010 * f, dx = Math.max(0, Math.abs(a) - hx + gap + R), dy = Math.max(0, Math.abs(b) - hy + gap + R);
    out.edge = dx > 0 || dy > 0 ? R - Math.sqrt(dx * dx + dy * dy) : R + Math.min(hx - gap - R - Math.abs(a), hy - gap - R - Math.abs(b)); out.id = id; out.round = (a * a) / (hx * hx) + (b * b) / (hy * hy);
    return out;
  }
  // (granite: greys, some pink, a few dark red and near black: the setts' own, setts.js)
  const GRANITE = [[148, 142, 135], [139, 141, 146], [143, 140, 139], [134, 137, 142], [146, 140, 133], [170, 166, 161], [163, 143, 137], [158, 138, 131], [138, 114, 109], [118, 119, 124], [122, 121, 122], [141, 141, 143]];
  const st = { edge: 0, id: 0, round: 0 }, high = STONE_3D ? new Uint8Array(one * H) : null;      // (how high each point of the setts stands, 255 a rail's head)
  function row(j) {
    for (let i = 0; i < W; i++) {
      const kind = Math.floor(i / one), x = ((i % one) + 0.5) * px - SHALF, y = (j + 0.5) * py, Y = y / 4.8, ax = Math.abs(x), big = soft(x * 2 + kind * 7, Y, 6), mid = soft(x * 9 + kind * 11, Y, 24), t = fine[(i * 131 + j * 71 + ((i * j) & 255)) & 4095], rail = ax - SMALL;       // (rail: over 0 outside the track, under 0 between the rails)
      let r, gr, b, al = 1;
      if (kind === 0) {
        const k = 0.92 + 0.1 * big + 0.12 * (t - 0.5); r = 132 * k; gr = 127 * k; b = 134 * k;
        al = (ax < SMALL ? 0.34 : 0.34 * Math.max(0, 1 - (ax - SMALL) / (0.42 + 0.25 * big))) * (0.55 + 0.75 * big);
      } else if (kind === 1 && high) {
        laid(x, y, st);
        const q = Math.min(1, Math.max(0, st.edge / 0.010)), c = GRANITE[Math.floor(fine[(st.id * 7 + 3) & 4095] * GRANITE.length)], k = (0.82 + 0.24 * fine[(st.id * 19) & 4095]) * (1.03 - 0.10 * st.round) * (0.90 + 0.2 * mid) * (1 + 0.12 * (t - 0.5)), j_ = 62 + 26 * big;
        r = j_ + 4 + (c[0] * k - j_ - 4) * q; gr = j_ + (c[1] * k - j_) * q; b = j_ - 3 + (c[2] * k - j_ + 3) * q;
        al = Math.min(1, Math.max(0, (SHALF - 0.03 - 0.14 * fine[(st.id * 3) & 4095] - ax) / 0.03));
      } else if (kind === 1) {
        sett(x, y, st);
        const q = Math.min(1, Math.max(0, (st.edge - 0.006) / 0.016)), tone = 0.84 + 0.26 * fine[(st.id * 7) & 4095], warm = fine[(st.id * 19) & 4095], dome = 0.86 + 0.14 * Math.min(1, st.edge / 0.05);
        const k = tone * dome * (0.92 + 0.16 * mid) * (1 + 0.08 * (t - 0.5));
        r = (96 + (150 + 16 * warm - 96) * q) * (q > 0 ? k : 1); gr = (88 + (142 + 4 * warm - 88) * q) * (q > 0 ? k : 1); b = (86 + (146 - 8 * warm - 86) * q) * (q > 0 ? k : 1);
        al = Math.min(1, Math.max(0, (SHALF - 0.03 - 0.09 * fine[(st.id * 3) & 4095] - ax) / 0.04));
      } else if (kind === 2) {
        const blade = soft(x * 26, Y, 32) * 0.5 + t * 0.5, k = 0.7 + 0.5 * blade + 0.16 * (big - 0.5), dry = Math.max(0, mid - 0.55) * 1.4;
        r = (104 + 44 * dry) * k; gr = (128 + 14 * dry) * k; b = (78 + 14 * dry) * k;
        al = Math.min(1, Math.max(0, (SHALF - 0.02 - 0.16 * mid - ax) / 0.07));
        const strip_ = Math.min(1, Math.max(0, (0.135 - Math.abs(rail)) / 0.02)); r += (92 - r) * strip_ * 0.85; gr += (88 - gr) * strip_ * 0.85; b += (90 - b) * strip_ * 0.85;      // (the rubber beside the rails)
      } else {
        const k = 0.94 + 0.09 * big + 0.07 * (mid - 0.5) + 0.05 * (t - 0.5), seam = Math.min(1, Math.min(y, 4.8 - y) / 0.012) * Math.min(1, Math.abs(ax - SHALF + 0.21) / 0.01); r = 178 * k; gr = 172 * k; b = 170 * k;
        r *= 0.72 + 0.28 * seam; gr *= 0.72 + 0.28 * seam; b *= 0.72 + 0.28 * seam;
        al = Math.min(1, Math.max(0, (SHALF - 0.04 - ax) / 0.03));
      }
      // the rail: its head 5.6 cm, the groove inside it 4 cm, the lip; what was poured beside it
      const poured = kind === 2 ? 0 : kind === 1 && high ? Math.min(1, Math.max(0, (0.072 - Math.abs(rail + 0.031)) / 0.012)) : Math.min(1, Math.max(0, (0.115 - Math.abs(rail + 0.012)) / 0.02));
      if (poured > 0) { const a = poured * (kind === 1 ? 0.55 : 0.72); r += (84 - r) * a; gr += (80 - gr) * a; b += (86 - b) * a; al = Math.max(al, 0.85 * poured); }
      if (rail > -0.028 && rail < 0.03) { const k = 0.94 + 0.1 * mid; r = 186 * k; gr = 183 * k; b = 187 * k; al = 1; }
      else if (rail > -0.074 && rail <= -0.028) { r = 52; gr = 49; b = 54; al = 1; }
      else if (rail > -0.092 && rail <= -0.074) { r = 128; gr = 118; b = 116; al = 1; }
      if (high && kind === 1) {
        const k = Math.min(1, Math.max(0, 1 - st.edge / 0.028)), stone_ = st.edge < 0 ? 0 : (1 - k * k) * (0.74 + 0.18 * fine[(st.id * 23) & 4095] - 0.09 * st.round);
        high[(H - 1 - j) * one + (i % one)] = 255 * (rail > -0.028 && rail < 0.03 ? 1 : rail > -0.074 && rail <= -0.028 ? 0 : rail > -0.092 && rail <= -0.074 ? 0.92 : stone_ + (0.72 - stone_) * poured);
      }
      const q = (j * W + i) * 4; D[q] = r; D[q + 1] = gr; D[q + 2] = b; D[q + 3] = 255 * al;
    }
  }
  for (let j = 0; j < H; j++) { row(j); if (jobs.late()) yield; }
  yield;
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(cv);
  t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.name = `${CITY} tram tracks`;
  yield 'frame';
  jobs.upload(t);
  yield;
  if (!high) return [t, null];
  const h = new THREE.DataTexture(high, one, H, THREE.RedFormat);
  h.wrapT = THREE.RepeatWrapping; h.magFilter = THREE.LinearFilter; h.minFilter = THREE.LinearMipmapLinearFilter; h.generateMipmaps = true; h.unpackAlignment = 1; h.name = `${CITY} tram setts' height`; h.needsUpdate = true;
  jobs.upload(h);
  yield;
  return [t, h];
}
