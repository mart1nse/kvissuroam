// Where Riga steams after rain (Martin, 26 Dec 2026: "17 (BIG YES, try to add ato as many places as possible)"), for src/world/steam.js:
//   covers and drains    where street photographs showed them, the whole city's (public/data/riga/covers, a file a map square, tools/riga/covers.py)
//   chimneys             the houses' own (their recipes' list, src/world/tartu/houses.js): half of the old houses', a warm evening's fires
//   vents                a kitchen behind one shop front in three
//   halls, stalls        the Central Market's five ridges, its kiosks' flues, the fish smokers' and the soup kitchens' of its lanes
// and whatever a place adds of its own: `steamAt([[x, y, z, 'stall', strength], ...])` when its file loads or as it is built.
// Nothing of it lies inside a house, on a kerb's edge or in the water, and no cover or drain on grass, gravel or earth (tools/north/covers-paved.py); its height is asked once, as it first comes near.
import { jobs } from '../../jobs.js';
import { KIND } from '../steam.js';
import { SURFACE } from '../data.js';

const S = 640, G0 = -800, MID = 320, SC = 80;
const OFF = [0.42, 0, -0.42, 0, 0.42];      // (a point 0.42 m to each side: x, z by one step)
const own = [];
export function steamAt(list) { for (const [x, y, z, kind, k = 1] of list) own.push(x, y, z, KIND[kind], k); }

// the market: a hall's middle at its canal end, the way it runs (degrees), its ridge (m), how long (tools/riga/blender/tirgus1.py to 3.py)
for (const [x, z, deg, y, l] of [[896.86, 884.91, -29.06, 26.0, 75], [943.26, 858.79, -30.39, 26.0, 75], [987.83, 831.98, -33.6, 25.9, 75], [1032.19, 799.89, -36.91, 26.1, 75], [1079.65, 785.66, -127.07, 23.2, 92]]) {
  const a = deg * Math.PI / 180;
  for (const f of [0.14, 0.38, 0.62, 0.86]) steamAt([[x - Math.sin(a) * l * f, y, z + Math.cos(a) * l * f, 'hall', 0.75 + 0.25 * Math.sin(f * 40 + x)]]);
}
// (its kiosks' flues, their middles and ridges: tirgus5.py; and the stoves in the lane of stalls, tirgus4.py)
steamAt([[1134.8, 8.9, 816.8], [1121.4, 8.95, 830.7], [1112.4, 9.3, 811.7], [1107.4, 8.4, 829.0], [1063.5, 8.1, 804.2], [1079.6, 8.05, 826.0], [1092.5, 8.05, 843.2], [1082.9, 7.95, 796.9],
  [996.5, 7.7, 939.6], [1018.0, 7.7, 926.5], [1041.0, 7.7, 910.2], [1063.0, 7.7, 895.5], [972.6, 7.5, 932.2]].map(([x, y, z]) => [x, y, z, 'stall', 1]));

export function createSteamPlaces(world, { houses = null, base = '/data/riga', wind = [0.824, 0.566] } = {}) {
  // a square's covers and drains, as its file has them: null until it is here
  const files = new Map();
  function covers(key) {
    let f = files.get(key);
    if (!f) {
      files.set(key, (f = { L: null, done: false }));
      fetch(`${base}/covers/${key}.bin`).then((r) => (r.ok && !/html/.test(r.headers.get('content-type') || '') ? r.arrayBuffer() : null)).then((b) => { if (b) f.L = new Uint16Array(b); }).catch(() => {})
        .finally(() => { f.done = true; if (f.L) places.came?.(); });
    }
    return f;
  }
  const squares = new Map();       // a square's places, once worked out: x, y, z, kind, strength, room
  const hash = (x, z) => { const h = Math.sin(x * 127.1 + z * 311.7) * 43758.5453; return h - Math.floor(h); };
  // how freely a plume may lean down the wind there: 0 where a wall stands within its way
  const room = (x, z, m) => { const d = world.sdfAt(x + wind[0] * m, z + wind[1] * m), e = world.sdfAt(x + wind[0] * m * 0.5, z + wind[1] * m * 0.5); return d < 0.3 || e < 0.3 ? 0.15 : 1; };
  // a cover lies whole on the street or whole on the walk: put aside where a kerb runs under it; null where there is no place
  function settle(x, z, drain) {
    for (let k = 0; k < 9; k++) {
      const a = k * 0.785, r = k ? 0.9 : 0, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r;
      if (world.sdfAt(px, pz) < (drain ? 0.4 : 0.6) || world.surfaceAt(px, pz) !== SURFACE.PAVED) continue;
      const g = world.heightAt(px, pz);
      let even = true;
      for (let i = 0; i < 4 && even; i++) if (Math.abs(world.heightAt(px + OFF[i], pz + OFF[i + 1]) - g) > 0.05) even = false;
      if (even || (drain && k === 8)) return [px, g, pz];
    }
    return null;
  }
  // (one in four steams well, the most of them hardly: a row of plumes all alike reads as a row of posts)
  const much = (h) => 0.16 + 0.90 * h * h * (0.4 + 0.6 * h);
  function* square(s, key) {
    const out = [], shops = [], c = covers(key), L = c.L;
    if (L) for (let i = 1; i < L.length; i += 2) {
      if (jobs.late()) yield;
      const x = s.x0 + L[i] * 0.01, z = s.z0 + L[i + 1] * 0.01, drain = i > L[0] * 2, at = settle(x, z, drain);
      if (at) out.push(at[0], at[1], at[2], drain ? KIND.drain : KIND.cover, much(hash(x, z)), room(at[0], at[2], 1.2));
    }
    const f = houses?.has?.(key) ? houses.ask(key) : null, D = f?.D;
    if (D && f.own) {
      const C = D.c16;
      for (let i = 0; i < D.chims; i++) {
        if (jobs.late()) yield;
        const h = C[i * 8], x = s.x0 + MID + C[i * 8 + 1] / SC, z = s.z0 + MID + C[i * 8 + 2] / SC, r = hash(h * 0.37 + s.x0, z);
        if (f.own[h] || r > 0.7) continue;
        out.push(x, (D.h16[h * 4] + C[i * 8 + 4]) * 0.01 + 0.35, z, KIND.chimney, 0.6 + 0.6 * r, 1);
      }
      for (let w = 0; w < D.walls; w++) {
        if ((D.w8[w * 5 + 3] & 7) !== 4 && !((D.w8[w * 5 + 3] & 4) && (D.w8[w * 5 + 3] & 3) !== 3)) continue;
        if (jobs.late()) yield;
        const a = w * 7, ax = s.x0 + MID + D.w16[a] / SC, az = s.z0 + MID + D.w16[a + 1] / SC, dx = (D.w16[a + 2] - D.w16[a]) / SC, dz = (D.w16[a + 3] - D.w16[a + 1]) / SC, l = Math.sqrt(dx * dx + dz * dz), r = hash(ax, az);
        if (f.own[D.w16[a + 5]] || l < 5) continue;
        if (r < 0.75) { const sx = ax + dx * 0.5 - (dz / l) * 0.9, sz = az + dz * 0.5 + (dx / l) * 0.9; shops.push(sx, world.heightAt(sx, sz) + 1.7, sz); }
        if (r > 0.34) continue;
        const u = 0.12 + 0.76 * (r / 0.34), x = ax + dx * u - (dz / l) * 0.35, z = az + dz * u + (dx / l) * 0.35;
        out.push(x, world.heightAt(x, z) + 2.75, z, KIND.vent, 0.8, room(x, z, 0.9));
      }
    }
    return { P: Float32Array.from(out), shops: Float32Array.from(shops), whole: c.done && (!houses || !houses.has?.(key) || !!f?.done) };
  }
  world.onSectorUnload((s) => { const k = `${s.sx}_${s.sz}`; squares.delete(k); files.delete(k); });
  const places = {
    came: null,
    *ask(x, z, r, put) {
      for (let i = 0; i < own.length; i += 5) put(own[i], own[i + 1], own[i + 2], own[i + 3], own[i + 4], 1);
      const near = [...world.sectors.values()].filter((s) => s.state === 'ready' && Math.abs(s.x0 + MID - x) < MID + r && Math.abs(s.z0 + MID - z) < MID + r);
      for (const s of near) {
        const key = `${s.sx}_${s.sz}`;
        let q = squares.get(key);
        if (!q || !q.whole) { q = yield* square(s, key); squares.set(key, q); }
        const P = q.P;
        for (let i = 0; i < P.length; i += 6) { put(P[i], P[i + 1], P[i + 2], P[i + 3], P[i + 4], P[i + 5]); if ((i & 511) === 0 && jobs.late()) yield; }
      }
    },
    // the covers and drains themselves near a point, for what draws them on the ground: put(x, y, z, drain)
    irons(x, z, r, put) { for (const q of squares.values()) { const P = q.P; for (let i = 0; i < P.length; i += 6) if (P[i + 3] < 2 && Math.abs(P[i] - x) < r && Math.abs(P[i + 2] - z) < r) put(P[i], P[i + 1], P[i + 2], P[i + 3] === 1); } },
  };
  // the three lit shop fronts nearest a point (x, y, z and how strongly each shows, 12 figures into `to`): one that is about to give its place to a
  // nearer one has faded by then
  const best = new Float64Array(4), who = new Float32Array(12);
  places.shops = (x, z, reach, to) => {
    best.fill(reach * reach);
    for (const [key, q] of squares) {
      const s = q.shops, sx = +key.split('_')[0];
      if (!s.length || Math.abs(sx * S + G0 + MID - x) > MID + reach) continue;
      for (let i = 0; i < s.length; i += 3) {
        const d = (s[i] - x) ** 2 + (s[i + 2] - z) ** 2;
        if (d >= best[3]) continue;
        let k = 3;
        while (k > 0 && best[k - 1] > d) { best[k] = best[k - 1]; who.copyWithin(k * 3, k * 3 - 3, k * 3); k--; }
        best[k] = d; who[k * 3] = s[i]; who[k * 3 + 1] = s[i + 1]; who[k * 3 + 2] = s[i + 2];
      }
    }
    const edge = Math.sqrt(best[3]);
    for (let k = 0; k < 3; k++) {
      const t = Math.min(1, Math.max(0, (edge - Math.sqrt(best[k])) / (0.35 * edge)));
      to[k * 4] = who[k * 3]; to[k * 4 + 1] = who[k * 3 + 1]; to[k * 4 + 2] = who[k * 3 + 2]; to[k * 4 + 3] = best[k] < reach * reach ? t * t * (3 - 2 * t) : 0;
    }
  };
  return places;
}
