// The town at the end of the city's road (src/city.js ATTACHED: Rõngu past Tartu's Valga maantee, Tapa past Tallinn's Narva maantee): its own lists, added to the
// city's as those come. Each is asked for only on a page that has the town; one that does not come leaves the city as it is.
import { ATTACHED, TOWN_DATA } from '../city.js';

// Where the city's road goes over into the town's, for the portal over it (portal.js): a point on the road's middle, the way to the
// town (radians, 0 north, clockwise), and what stands over it on each side: the town's name for who drives out, the city's for who drives back
export const JOIN = {
  rongu: { at: { x: -7172, z: 13096, yaw: 246.1 * Math.PI / 180 }, names: ['RÕNGU', 'TARTU'] },
  tapa: { at: { x: 11360, z: 1143.8, yaw: 93.6 * Math.PI / 180 }, names: ['TAPA', 'TALLINN'] },
};

const ask = (name) => fetch(`${TOWN_DATA}${name}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);

// with(city's list, a promise; the town's file; how the two are put together)
export function withTown(city, name, join) {
  if (!ATTACHED) return city;
  return Promise.all([city, ask(name)]).then(([c, t]) => (t ? join(c, t) : c));
}

// the whole map's water, walls, decks and wide areas (vectors.json; a square's roads come with the square, sv/)
export function townVectors(v, t) {
  for (const k of ['water', 'areas', 'walls', 'decks']) if (t[k] && t[k].length) v[k] = [...(v[k] || []), ...t[k]];
  return v;
}

// fuel.json and stores.json: { brands or texts, st } (a station says its brand by its place in the list)
export function townFuel(c, t) {
  if (!c) return t;
  const at = t.brands.map((b) => { const i = c.brands.indexOf(b); return i < 0 ? c.brands.push(b) - 1 : i; });
  return { ...c, st: [...c.st, ...t.st.map((s) => ({ ...s, b: at[s.b] }))] };
}
