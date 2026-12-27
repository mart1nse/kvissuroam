// Where a city steams, for src/world/steam.js, and where its covers and drains lie, for src/world/irons.js (Martin, 26 Dec 2026, of Helsinki and Hämeenlinna
// under the northern lights: "i especially like 5 (if we have info on the drains and street sewage top caps opoenings etc)"):
//   covers and drains    where street photographs showed them, and by rule on the streets nobody photographed: a file a map square in <base>/covers
//                        (tools/riga/covers.py, any city's; tools/north/covers-clear.py takes them off the race tracks)
//   chimneys             the houses' own: their recipes' list (src/world/tartu/houses.js), or what `chimneys(sector, put)` says (Hämeenlinna's)
//   vents                a kitchen behind one shop front in three
//   own                  a place's by hand: [x, y, z, 'hall', strength, metres up], y left out (null) where it goes by the ground under it
// Nothing of it lies inside a house, on a kerb's edge or in the water, and no cover or drain on grass, gravel or earth (tools/north/covers-paved.py); a square's heights are asked once, as it first comes near.
// (Riga's, src/world/riga/steamplaces.js, was the first; this one knows no city.)
import { jobs } from '../jobs.js';
import { KIND } from './steam.js';
import { SURFACE } from './data.js';

const S = 640, MID = 320, SC = 80;
const OFF = [0.42, 0, -0.42, 0, 0.42];      // (a point 0.42 m to each side: x, z by one step)

// share: how many of the chimneys smoke (1 all)
export function createSteamPlaces(world, { houses = null, chimneys = null, base, own = [], share = 0.7, wind = [0.824, 0.566] } = {}) {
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
    if (world.deckUnder(x, z, 1e4)) return null;      // (on a bridge or under one: the photographs do not say which)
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
  function* square(s, key) {
    const out = [], c = covers(key), L = c.L;
    if (L) for (let i = 1; i < L.length; i += 2) {
      if (jobs.late()) yield;
      const x = s.x0 + L[i] * 0.01, z = s.z0 + L[i + 1] * 0.01, drain = i > L[0] * 2, at = settle(x, z, drain);
      if (at) out.push(at[0], at[1], at[2], drain ? KIND.drain : KIND.cover, 0.45 + 0.55 * hash(x, z), room(at[0], at[2], 1.2));
    }
    const lids = out.length;
    const f = houses?.has?.(key) ? houses.ask(key) : null, D = f?.D;
    if (D && f.own) {
      const C = D.c16;
      for (let i = 0; i < D.chims; i++) {
        if (jobs.late()) yield;
        const h = C[i * 8], x = s.x0 + MID + C[i * 8 + 1] / SC, z = s.z0 + MID + C[i * 8 + 2] / SC, r = hash(h * 0.37 + s.x0, z);
        if (f.own[h] || r > share) continue;
        out.push(x, (D.h16[h * 4] + C[i * 8 + 4]) * 0.01 + 0.35, z, KIND.chimney, 0.6 + 0.6 * r, 1);
      }
      for (let w = 0; w < D.walls; w++) {
        if ((D.w8[w * 5 + 3] & 7) !== 4 && !((D.w8[w * 5 + 3] & 4) && (D.w8[w * 5 + 3] & 3) !== 3)) continue;
        if (jobs.late()) yield;
        const a = w * 7, ax = s.x0 + MID + D.w16[a] / SC, az = s.z0 + MID + D.w16[a + 1] / SC, dx = (D.w16[a + 2] - D.w16[a]) / SC, dz = (D.w16[a + 3] - D.w16[a + 1]) / SC, l = Math.sqrt(dx * dx + dz * dz), r = hash(ax, az);
        if (f.own[D.w16[a + 5]] || l < 5 || r > 0.34) continue;
        const u = 0.12 + 0.76 * (r / 0.34), x = ax + dx * u - (dz / l) * 0.35, z = az + dz * u + (dx / l) * 0.35;
        out.push(x, world.heightAt(x, z) + 2.75, z, KIND.vent, 0.8, room(x, z, 0.9));
      }
    }
    if (chimneys) yield* chimneys(s, (x, y, z) => { const r = hash(x, z); if (r < share) out.push(x, y + 0.3, z, KIND.chimney, 0.6 + 0.6 * r, 1); });
    for (const [x, y, z, kind, k = 1, up = 0] of own) {
      if (x < s.x0 || x >= s.x0 + S || z < s.z0 || z >= s.z0 + S) continue;
      if (jobs.late()) yield;
      out.push(x, y ?? world.heightAt(x, z) + up, z, KIND[kind], k, y == null && !up ? room(x, z, 1.2) : 1);
    }
    return { P: Float32Array.from(out), lids, whole: c.done && (!houses || !houses.has?.(key) || !!f?.done) };
  }
  world.onSectorUnload((s) => { const k = `${s.sx}_${s.sz}`; squares.delete(k); files.delete(k); });
  const places = {
    came: null,
    *ask(x, z, r, put) {
      const near = [...world.sectors.values()].filter((s) => s.state === 'ready' && Math.abs(s.x0 + MID - x) < MID + r && Math.abs(s.z0 + MID - z) < MID + r);
      for (const s of near) {
        const key = `${s.sx}_${s.sz}`;
        let q = squares.get(key);
        if (!q || !q.whole) { q = yield* square(s, key); squares.set(key, q); }
        const P = q.P;
        for (let i = 0; i < P.length; i += 6) { put(P[i], P[i + 1], P[i + 2], P[i + 3], P[i + 4], P[i + 5]); if ((i & 511) === 0 && jobs.late()) yield; }
      }
    },
    // the covers and drains themselves near a point, for what draws them on the ground: put(x, y, z, drain) (a place's `own` have theirs already)
    irons(x, z, r, put) {
      for (const q of squares.values()) { const P = q.P; for (let i = 0; i < q.lids; i += 6) if (Math.abs(P[i] - x) < r && Math.abs(P[i + 2] - z) < r) put(P[i], P[i + 1], P[i + 2], P[i + 3] === KIND.drain); }
    },
  };
  return places;
}
