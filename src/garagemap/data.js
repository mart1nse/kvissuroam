// What the new garage knows of the countries, cities, tracks and places (Martin 26 Dec 2026, "yep i think we have a winner":
// the City map garage; src/garagemap/index.js). What the game itself knows (records, your times, who is where) comes by HOOK.
import { CITIES } from '../city.js';
import { fmtTime, escapeHtml } from '../race/race.js';
import { DRAG_LANES } from '../race/trackpick.js';
import { VANAMOISA_PRACTICE } from '../race/vanamoisapractice.js';
import SHAPES from './shapes.json';

const BASE = import.meta.env.BASE_URL;
export const esc = escapeHtml;
// rec(t), mine(t): { ms, name, car } or null; on(city): how many are in its room, null while nobody knows; small: a phone, tight: one short of memory, calm: nothing fades or
// is painted again and again (row.css, its end)
export const HOOK = { rec: () => null, mine: () => null, on: () => null, race: () => false, small: false, tight: false, calm: false };

export const COUNTRY = { ee: { name: 'EESTI', en: 'Estonia', c: '#6fd6ff' }, fi: { name: 'SUOMI', en: 'Finland', c: '#8dffd0' }, lv: { name: 'LATVIJA', en: 'Latvia', c: '#ff9ecb' } };
// c: every city has a shade of its own within its country's colour. at: where it stands on the map of src/race/wheregeo.js
const EVERY = {
  riga: { name: 'RĪGA', cc: 'lv', c: '#ff9ecb', at: [334, 1064] }, tartu: { name: 'TARTU', cc: 'ee', c: '#66d0ff', at: [646, 730] }, parnu: { name: 'PÄRNU', cc: 'ee', c: '#5eeadd', at: [381, 728] }, rapla: { name: 'RAPLA', cc: 'ee', c: '#b0b2ff', at: [416, 583] },
  tallinn: { name: 'TALLINN', cc: 'ee', c: '#7fa0ff', at: [410, 482] }, helsinki: { name: 'HELSINKI', cc: 'fi', c: '#74f5c6', at: [433, 311] }, hameenlinna: { name: 'HÄMEENLINNA', cc: 'fi', c: '#aef5a4', at: [377, 118] },
};
export const CITY = Object.fromEntries(Object.entries(EVERY).filter(([c]) => CITIES.includes(c)));
export const ROUTE = Object.keys(CITY);
// the tracks: gid is the track's id in its city's room (src/race/trackpick.js); s: seconds the light takes round its outline
const LIST = {
  toome: { name: 'TOOMEMÄGI', city: 'tartu', gid: 'toome', km: 4.9, about: 'Old Town streets', s: 7 },
  raadi: { name: 'MAJORAADI', city: 'tartu', gid: 'raadi', km: 1.7, about: 'Rally stage', s: 5 },
  vanamoisa: { name: 'VANAMÕISA RINGRADA', short: 'VANAMÕISA', city: 'tartu', gid: 'rx', km: 4.34, about: 'Road circuit of 1959', s: 7 },
  drag: { name: 'ÜLENURME', city: 'tartu', gid: 'drag', km: .4, about: 'Drag strip', s: 3 },
  pirita: { name: 'PIRITA-KOSE', city: 'tallinn', gid: 'toome', km: 6.0, about: 'Pine wood circuit', s: 8 },
  velo: { name: 'VELODROME', city: 'tallinn', gid: 'velo', km: .33, about: 'Banked oval', s: 3 },
  audru: { name: 'AUDRU CIRCUIT', city: 'parnu', gid: 'toome', km: 3.2, about: 'Race circuit', s: 6, place: 'AUDRU' },
  audrurx: { name: 'AUDRU RALLYCROSS', city: 'parnu', gid: 'rx', km: 1.06, about: 'Gravel and tarmac', s: 3, place: 'AUDRU' },
  kart: { name: 'RAPLA KART', short: 'KART', city: 'rapla', gid: 'toome', km: 1.03, about: 'Kart track, drift', s: 4 },
  sm: { name: 'SUPERMOTO', city: 'rapla', gid: 'rx', km: .38, about: 'Loop with a bridge', s: 2 },
  ahvenisto: { name: 'AHVENISTO', city: 'hameenlinna', gid: 'toome', km: 2.8, about: 'Forest hill circuit', s: 6 },
  ahvrx: { name: 'AHVENISTO RALLYCROSS', city: 'hameenlinna', gid: 'rx', km: .89, about: 'Tarmac and gravel', s: 3, place: 'AHVENISTO' },
  ahvdrift: { name: 'AHVENISTO DRIFT', city: 'hameenlinna', gid: 'toome', drift: true, km: .7, about: 'Round the paddock', s: 3, place: 'AHVENISTO' },
  thunder: { name: 'HELSINKI THUNDER', short: 'THUNDER', city: 'helsinki', gid: 'toome', km: 3.0, about: '1997 street circuit', s: 6 },
  malmi: { name: 'MALMI DRAG', city: 'helsinki', gid: 'drag', km: .2, about: 'Drag strip', s: 2 },
  bikernieki: { name: 'BIKERNIEKI', city: 'riga', gid: 'toome', km: 3.7, about: 'Forest circuit', s: 6 },
  bikdrift: { name: 'BIKERNIEKI DRIFT', city: 'riga', gid: 'toome', drift: true, km: .47, about: 'Into the stadium loop', s: 3, place: 'BIKERNIEKI' },
  bikrx: { name: 'BIKERNIEKI RALLYCROSS', city: 'riga', gid: 'rx', km: 1.28, about: 'Online races, 1 lap', s: 3, place: 'BIKERNIEKI' },
  speedway: { name: 'BIKERNIEKI SPEEDWAY', short: 'SPEEDWAY', city: 'riga', gid: 'speed', km: .38, about: 'Shale oval', s: 2 },
};
export const T = Object.fromEntries(Object.entries(LIST).filter(([id, t]) => CITY[t.city] && !(id === 'vanamoisa' && VANAMOISA_PRACTICE)));
// what kind of track each is: a word and a small drawing
export const KIND = {
  street: ['Street circuit', 'M3 17V8L7 5V17M7 17V9H12V17M12 17V3H17V17M2 17H18'], circuit: ['Circuit', 'M5 5C9 1 13 4 11 8C10 10 17 8 17 13C17 18 9 17 6 16C2 15 1 9 5 5ZM8.6 3L10.4 6'],
  rally: ['Rally stage', 'M4 17C4 12 14 14 14 10C14 7 7 9 7 5M7 5V1.6L12.6 3.3L7 5'], drag: ['Drag strip', 'M6 17V6M14 17V6M3.4 8.6L6 5.4L8.6 8.6M11.4 8.6L14 5.4L16.6 8.6M3 2.4H17'],
  shale: ['Shale oval', 'M7 4H13A6 6 0 0 1 13 16H7A6 6 0 0 1 7 4ZM8 8H12A2 2 0 0 1 12 12H8A2 2 0 0 1 8 8Z'], oval: ['Banked oval', 'M7 4H13A6 6 0 0 1 13 16H7A6 6 0 0 1 7 4ZM8 8H12A2 2 0 0 1 12 12H8A2 2 0 0 1 8 8Z'], rx: ['Rallycross', 'M10 3H12A6.5 6.5 0 0 1 12 16H9M10 3H8M5 4.2L4 5.2M2.6 7.6L2.3 9.2M2.6 11.8L3.4 13.4M5 15.2L6.6 16'],
  kart: ['Kart and drift', 'M3 6V9M17 6V9M3 13V17M17 13V17M3 7.5H17M3 15H17M7 7.5L8 3H12L13 7.5M7 15V11H13V15'], sm: ['Gravel loop', 'M2 16C6 16 7 9 10 9C13 9 14 16 18 16M7 5.2A2 2 0 1 0 7 5.1M13 5.2A2 2 0 1 0 13 5.1M7 5.1L10 2.6L13 5.1'], drift: ['Drift', 'M3 17C4 11 7 8 12 7M7.6 17C8.4 13 10.4 11.4 13.6 10.8M11.4 3.6L17.4 5.8L16 11.6L10.6 9.4Z'],
};
export const KIND_OF = { toome: 'street', raadi: 'rally', vanamoisa: 'street', drag: 'drag', pirita: 'street', velo: 'oval', audru: 'circuit', audrurx: 'rx', kart: 'kart', sm: 'sm', thunder: 'street', malmi: 'drag', ahvenisto: 'circuit', ahvrx: 'rx', ahvdrift: 'drift', bikdrift: 'drift', bikernieki: 'circuit', bikrx: 'rx', speedway: 'shale' };
for (const id in T) { const t = T[id]; t.id = id; t.cc = CITY[t.city].cc; t.c = CITY[t.city].c; t.short ||= t.name; Object.assign(t, SHAPES[id]); }
export const ALL = ROUTE.flatMap((c) => Object.keys(T).filter((id) => T[id].city === c));
export const inCity = (c) => ALL.filter((id) => T[id].city === c);
// (a track this page does not offer, the drag strip on a phone, goes off every list)
export function keepTracks(ok) { for (let i = ALL.length - 1; i >= 0; i--) if (!ok(T[ALL[i]])) ALL.splice(i, 1); }
export const trackOf = (city, gid) => inCity(city).find((id) => T[id].gid === gid && !T[id].drift) || inCity(city)[0];
export const LANDS = ['ee', 'fi', 'lv'].filter((cc) => ROUTE.some((c) => CITY[c].cc === cc));
const only = (l) => l.filter((c) => CITY[c]);
export const TOWNS = { ee: only(['tartu', 'tallinn', 'parnu', 'rapla']), fi: only(['hameenlinna', 'helsinki']), lv: only(['riga']) };
// what is picked: the track, the place of free roam (free: DRIVE goes to it), the car, which of the three pages is up
export const S = { track: 'toome', free: false, spot: '', mode: 'tracks', car: '', took: false };

export const ico = (d) => `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="${d}"/></svg>`;
export const arrow = (d) => ico({ l: 'M13 3L6 10L13 17', r: 'M7 3L14 10L7 17', u: 'M3 13L10 6L17 13', d: 'M3 7L10 14L17 7' }[d]);
export const kindName = (id) => KIND[KIND_OF[id]][0], placeName = (t) => t.place || t.short;
export const kind = (id) => `<span class="ty">${ico(KIND[KIND_OF[id]][1])}<span>${kindName(id)}</span></span>`;
export const km = (t) => (t.km < 1 ? `${Math.round(t.km * 1000)} m` : `${t.km.toFixed(1)} km`);
export const flag = (cc) => `<i class="flag ${cc}" role="img" aria-label="${COUNTRY[cc].en}"></i>`;
// (a drag run's seconds and the velodrome's lap to the thousandth, as on their boards)
export const time = (t, ms) => (t.gid === 'drag' ? (ms / 1000).toFixed(3) : t.gid === 'velo' ? fmtTime(ms / 1000, 3) : fmtTime(ms / 1000));
// how many are in a city's room now, as words; written again every few seconds into whatever has data-on
export const onNow = (c) => HOOK.on(c), onText = (c) => { const n = onNow(c); return n ? `${n} online` : ''; };
// (a race on the card's track just now, and nothing where there is none; src/race/racelive.js)
export const raceText = (t) => (HOOK.race(t) ? 'Race on' : '');
// (and under how many are online in a city, while any of its tracks has one)
export const raceIn = (c) => (Object.values(T).some((t) => t.city === c && !t.drift && HOOK.race(t)) ? 'Race on' : '');
export const live = (c) => `<span class="live" data-on="${c}"></span>`;
export const pic = (name, cls = 'pic') => `<img class="${cls}" src="${BASE}garage/${name}.jpg" alt="" draggable="false">`;
export const src = (name) => `${BASE}garage/${name}.jpg`;

// ==== Free roam: no lap, no clock. Each city has its main place, the first one, and two to four more to start from ====
// [id, name, one line, x, z, the big map's own spot there where it has one] in the game's metres
const FREE = {
  tartu: [['raeplats', 'Town Hall Square', 'The heart of the Old Town', 1450, 2840, 'raekoda'], ['erm', 'National Museum', 'A runway, then up onto its roof', 2800, 1020, 'erm'], ['laululava', 'Song Festival Grounds', 'Drive in under the great arch', 240, 1990]],
  tallinn: [['oldtown', 'Town Hall Square', 'The heart of the Old Town', -5694, 2905, 'oldtown'], ['kadriorg', 'Kadriorg', 'The palace and its flower garden', -3060, 2790, 'kadriorg'], ['lennusadam', 'Seaplane Harbour', 'Old ships and the hangar by the sea', -6098, 1238, 'lennusadam'], ['linnahall', 'Linnahall', 'Up on the roof over the harbour', -5239, 1863, 'linnahall'], ['teletorn', 'TV Tower', 'A car lift up to the terrace', 2274, -1130, 'teletorn']],
  parnu: [['endla', 'Endla Theatre', 'The middle of the town', 2729, 1796, 'endla'], ['prnmud', 'Mud Baths', 'The garden on the way to the beach', 2726, 3051, 'prnmud'], ['gate', 'Tallinn Gate', 'Through the old town wall', 2645, 2233], ['beach', 'The beach', 'Rannahotell and the white sand', 3125, 3352]],
  rapla: [['raplakirik', 'Rapla Church', 'Two spires by the stone bridge', -2756, 1832, 'raplakirik'], ['kultuur', 'Culture Centre', 'The new central square', -2750, 2112], ['raplajaam', 'Railway station', 'The quiet end of the town', -562, 3344, 'raplajaam'], ['raplaloko', 'Steam engine', 'By the road to Tallinn', -2669, 1512, 'raplaloko']],
  helsinki: [['senaatintori', 'Senate Square', 'The Cathedral, its doors open', 372, 9972, 'senaatintori'], ['rautatientori', 'Central Station', 'Drive in, out to the trains', -214, 9826, 'rautatientori'], ['linnanmaki', 'Linnanmäki', 'The wooden coaster on its hill', -183, 7722, 'linnanmaki'], ['skywheel', 'SkyWheel', 'Drive on for a ride round', 798, 10275.8, 'skywheel'], ['stadion', 'Olympic Stadium', 'Lift up the tower, jump off with a parachute', -1000.9, 8071.6, 'stadion'], ['vantaakart', 'Vantaa kart track', 'By the airport, laps for practice', 86, -8312, 'vantaa']],
  hameenlinna: [['hmltori', 'Market Square', 'The round church, its doors open', 2530, 890, 'hmltori'], ['hmllinna', 'Häme Castle', 'The brick castle by the lake', 2311, 240, 'hmllinna'], ['hmlasema', 'Railway station', 'Drive in, out to the trains', 3248, 312, 'hmlasema'], ['vanaja', 'Vanaja works', 'Where the lorries were built', 5476, 2813, 'vanaja']],
  riga: [['melngalvji', 'House of the Blackheads', 'The heart of the Old Town', 472, 450, 'melngalvji'], ['brivibas', 'Freedom Monument', 'By the park and the Opera', 868, 40, 'brivibas'], ['tirgus', 'Central Market', 'The five great halls', 886, 796, 'tirgus'], ['gaisma', 'National Library', 'The Castle of Light over the river', -134, 1043, 'gaisma'], ['alberta', 'Alberta iela', 'The street of Art Nouveau', 745, -799, 'alberta']],
};
export const PL = {};
for (const c in CITY) FREE[c].forEach(([id, name, sub, x, z, star], i) => { PL[id] = { id, name, sub, x, z, star, city: c, cc: CITY[c].cc, c: CITY[c].c, main: !i }; });
export const spotsOf = (c) => FREE[c].map((p) => p[0]), mainOf = (c) => FREE[c][0][0];
// ==== Every city's last card among its tracks: one landmark to start from, no lap, no clock (Martin 27 Dec 2026: "aoways include in every city one
// free roam landmark", then "picks are good, just replace tartu with tartu raekoda"). One of the places above (id), its name as short as a narrow card asks ====
const MARK = {
  tartu: ['raeplats', 'TOWN HALL'], tallinn: ['teletorn', 'TV TOWER'], parnu: ['prnmud', 'MUD BATHS'], rapla: ['raplakirik', 'RAPLA CHURCH'], helsinki: ['senaatintori', 'CATHEDRAL'], hameenlinna: ['hmllinna', 'HÄME CASTLE'], riga: ['melngalvji', 'BLACKHEADS'],
};
export const markOf = (c) => MARK[c][0], markName = (c) => MARK[c][1];
const PIN = 'M10 18C6 13 4 10.6 4 7.6A6 6 0 0 1 16 7.6C16 10.6 14 13 10 18ZM10 5.6A2 2 0 1 0 10 9.6A2 2 0 1 0 10 5.6';
export const markKind = `<span class="ty">${ico(PIN)}<span>Free roam</span></span>`;
export const psPic = (id) => pic(`ps-${id}`, `pic pl-${id}`);

// a track's outline as SVG, north up
const PATHS = {};
export function outline(id, cls = '') {
  const t = T[id];
  // (a drag strip: the motorway sign's two lanes, as on its card of before; Martin 27 Dec 2026: "the good old autobahn shape instead of the line")
  const P = PATHS[id] ||= KIND_OF[id] === 'drag' ? { w: 800, h: 1000, d: DRAG_LANES, f: 'M78 860L722 860', run: ['M215 905L345 100', 'M585 905L455 100'] } : (() => {
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const [x, y] of t.pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const k = 880 / Math.max(x1 - x0, y1 - y0, 1), w = Math.max(120, (x1 - x0) * k + 120), h = (y1 - y0) * k + 120, X = (x) => (x - (x0 + x1) / 2) * k + w / 2, Y = (y) => (y - y0) * k + 60;
    // (a curve, bent at each point and through the middle between it and the next; Martin 31 Dec 2026: "track outlines are a bit not smooth in places".
    // The points themselves: tools/garage-shapes.mjs)
    const q = t.pts.map(([x, y]) => [X(x), Y(y)]), n = q.length, P1 = (p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`, mid = (i) => { const u = q[i], v = q[(i + 1) % n]; return P1([(u[0] + v[0]) / 2, (u[1] + v[1]) / 2]); };
    let d = `M${t.loop ? mid(n - 1) : P1(q[0])}`;
    for (let i = t.loop ? 0 : 1; i < (t.loop ? n : n - 1); i++) d += `Q${P1(q[i])} ${!t.loop && i === n - 2 ? P1(q[n - 1]) : mid(i)}`;
    if (t.loop) d += 'Z';
    const [a, b] = t.pts, l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l * 34, ny = (b[0] - a[0]) / l * 34;
    return { w, h, d, f: `M${(X(a[0]) - nx).toFixed(0)} ${(Y(a[1]) - ny).toFixed(0)}L${(X(a[0]) + nx).toFixed(0)} ${(Y(a[1]) + ny).toFixed(0)}` };
  })();
  return `<svg class="trk ${P.run ? 'strip ' : ''}${cls}" style="--c:${t.c};--s:${t.s}s" viewBox="0 0 ${P.w.toFixed(0)} ${P.h.toFixed(0)}" aria-hidden="true"><path class="h" d="${P.d}"/><path class="t" d="${P.d}"/><path class="m" d="${P.d}"/><path class="f" d="${P.f}"/>${(P.run || [P.d]).map((d, i) => `<path class="d" pathLength="1000" d="${d}"${i ? ` style="--s:${t.s * .93}s"` : ''}/>`).join('')}</svg>`;
}
