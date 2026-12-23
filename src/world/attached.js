// The town at the end of the city's road (src/city.js ATTACHED: Rõngu past Tartu's Valga maantee, Tapa past Tallinn's Narva maantee): its own lists, added to the
// city's as those come. Each is asked for only on a page that has the town; one that does not come leaves the city as it is.
import { ATTACHED, TOWN_DATA } from '../city.js';

// Where the city's road goes over into the town's, for the portal over it (portal.js): a point on the road's middle, the way to the
// town (radians, 0 north, clockwise), and what stands over it on each side: the town's name for who drives out, the city's for who drives back
export const JOIN = {
  rongu: { at: { x: -7172, z: 13096, yaw: 246.1 * Math.PI / 180 }, names: ['RÕNGU', 'TARTU'] },
  tapa: { at: { x: 11360, z: 1143.8, yaw: 93.6 * Math.PI / 180 }, names: ['TAPA', 'TALLINN'] },
};

// The town's stars on the city's big map, as src/world/spots.js has the city's own (Martin, 23 Dec 2026: "also create poi rõngu pagar"):
// on the highway before the junction, the bakery's red roof ahead on the left. (He, the same night: "add poi to tallinn/tapa map: raudteejaam and
// autocross": the station from the car park at its end; the autocross track's is src/cities/tapa.js)
const STARS = {
  rongu: [{ id: 'rongupagar', name: 'Rõngu Pagar', sub: 'The bakery in Rõngu', x: -8363.6, z: 14171.5, to: [-8380.9, 14196.2] }],
  tapa: [{ id: 'tapajaam', name: 'Tapa Station', sub: 'Tapa · raudteejaam', x: 15719.5, z: 2474.5, to: [15658.9, 2448.2] }],
};
export const townSpots = () => ((ATTACHED && STARS[ATTACHED]) || []).map((s) => ({ ...s, yaw: Math.atan2(s.to[0] - s.x, s.z - s.to[1]), img: `${import.meta.env.BASE_URL}spots/${s.id}.webp` }));

// The portal's line on the big map and the small round one (Martin, 23 Dec 2026: "add a portal line to teh map where it transitions"): neon
// across the road where the city's ground ends and the town's begins, in the portal's own pink and cyan. Drawn with the map's middle on
// the portal and turned the road's way: `half` its half length, `wide` its width, in whatever the map draws in
export const PORTAL = ATTACHED && !/[?&]portal=0/.test(typeof location === 'undefined' ? '' : location.search) ? JOIN[ATTACHED] || null : null;
export function portalLine(ctx, half, wide) {
  ctx.lineCap = 'round';
  for (const [w, pink, cyan] of [[3.4, 'rgba(255,43,214,.28)', 'rgba(47,243,255,.28)'], [1.7, '#ff2bd6', '#2ff3ff'], [0.6, '#fff', '#fff']]) {
    ctx.lineWidth = wide * w;
    for (const [side, c] of [[1, pink], [-1, cyan]]) {          // (pink on the town's side, cyan on the city's)
      const y = -side * wide * 0.95;
      ctx.strokeStyle = c;
      ctx.beginPath(); ctx.moveTo(-half, y); ctx.lineTo(half, y); ctx.stroke();
    }
  }
}

const ask = (name) => fetch(`${TOWN_DATA}${name}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);

// with(city's list, a promise; the town's file; how the two are put together)
export function withTown(city, name, join) {
  if (!ATTACHED) return city;
  return Promise.all([city, ask(name)]).then(([c, t]) => (t ? join(c, t) : c));
}

// the whole map's water, walls, decks and wide areas (vectors.json; a square's roads come with the square, sv/), and the city's own road
// on the way there as wide as it is: `instead` names the city's pieces it takes the place of, `open` the box whose roads have no
// painted kerb then (tools/attach/highways.py)
export function townVectors(v, t) {
  const gone = (t.instead || []).map((q) => q.join());
  if (gone.length) v.roads = [...v.roads.filter((r) => !gone.includes([r.name, r.w, ...r.pts[0], ...r.pts[r.pts.length - 1]].join())), ...t.roads];
  const o = t.open;
  if (o && o.length) for (const r of v.roads) if (r.type !== 'Põhimaantee' && r.pts[0][0] > o[0] && r.pts[0][0] < o[2] && r.pts[0][1] > o[1] && r.pts[0][1] < o[3]) r.noKerb = 1;
  for (const k of ['water', 'areas', 'walls', 'decks']) if (t[k] && t[k].length) v[k] = [...(v[k] || []), ...t[k]];
  return v;
}

// fuel.json and stores.json: { brands or texts, st } (a station says its brand by its place in the list)
export function townFuel(c, t) {
  if (!c) return t;
  const at = t.brands.map((b) => { const i = c.brands.indexOf(b); return i < 0 ? c.brands.push(b) - 1 : i; });
  return { ...c, st: [...c.st, ...t.st.map((s) => ({ ...s, b: at[s.b] }))] };
}
