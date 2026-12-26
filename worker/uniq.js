// Different players on /stats (Martin 2026-11-29: "to stats also info on distinct players"), counted without
// keeping anyone. Each browser keeps one lasting random number (src/stats.js, localStorage kvissuroam.u) and every
// stats bundle carries only two small numbers made from it: a slot of 4096 (12 bits) and a rank of 1 to 32
// (how many zero bits lead the rest of the number; half of all browsers have 1, a quarter 2 ...). The server keeps,
// per day, per hour and per kind of play, the highest rank seen in each slot (a HyperLogLog sketch: 4 KB), and
// from those the number of different browsers is estimated, within about 1 % at today's numbers and 2 % at most.
// Sketches of several days or hours put together (the highest of each slot) count each browser once, so
// a 7 day or all time figure is the different players in that period, not a sum of days.
//
// No visitor can be found in them: thousands of browsers share each slot and the 16 bits say nothing of who.
// A browser with storage cleared, a private window and each device of one person count as new players.
// Anyone can post a bundle, as with the rest of the stats: a made-up one adds at most one player.

export const SLOTS = 4096;
export const BASE = ['all', 'drive', 'online', 'lap', 'race', 'stage'];
// and the same per city (Martin 2026-12-01, "make stats also reflect tallinn"), as 'tartu.drive', 'tallinn.lap' ...: counted
// from 1 Dec 2026 ~20:30 Tallinn time (the plain ones are all cities together, as ever); Pärnu's from its launch, 9 Dec 2026, Rapla's from its launch, 19 Dec 2026, Finland's two from theirs, 26 Dec 2026
export const UCITY = ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki'];
export const UMODES = [...BASE, ...UCITY.flatMap((c) => BASE.map((m) => `${c}.${m}`))];
const ZERO = 48;                    // stored as one character a slot: '0' empty, '1' rank 1 ... 'P' rank 32
const POW = Float64Array.from({ length: 34 }, (_, i) => 2 ** -i);

export const uniqEmpty = () => new Uint8Array(SLOTS);
export function uniqFrom(text) {
  const a = new Uint8Array(SLOTS);
  if (typeof text === 'string' && text.length === SLOTS) for (let i = 0; i < SLOTS; i++) { const v = text.charCodeAt(i) - ZERO; if (v > 0 && v <= 32) a[i] = v; }
  return a;
}
export const uniqText = (a) => String.fromCharCode(...a.map((v) => v + ZERO));
// the bundle's [slot, rank], or null
export function uniqSlot(u) {
  if (!Array.isArray(u) || u.length !== 2) return null;
  const [j, r] = u;
  return Number.isInteger(j) && j >= 0 && j < SLOTS && Number.isInteger(r) && r >= 1 && r <= 32 ? [j, r] : null;
}
// the kinds of play a bundle shows: it was open (all), drove, drove with others online, reached a Toomemägi lap's first
// checkpoint or finished one, was on the clock in an online race, started a Majoraadi run
export function uniqModes(b) {
  const pos = (v) => typeof v === 'number' && v > 0;
  const m = ['all'];
  if (pos(b.drive)) { m.push('drive'); if (b.mp === true) m.push('online'); }
  if (pos(b.laps?.cp1) || pos(b.laps?.finish)) m.push('lap');
  if (pos(b.runT?.race)) m.push('race');
  if (pos(b.stage?.start) || pos(b.runT?.stage)) m.push('stage');
  // (Pärnu's rallycross and Rapla's SUPERMOTO count as a timed lap, as their circuits' do)
  if (pos(b.tl?.['rx:start']) || pos(b.tl?.['rx:finish'])) { if (!m.includes('lap')) m.push('lap'); }
  const c = UCITY.includes(b.city) ? b.city : 'tartu';
  return [...m, ...m.map((x) => `${c}.${x}`)];
}
// the highest of each slot of b put into a
export function uniqMerge(a, b) { for (let i = 0; i < SLOTS; i++) if (b[i] > a[i]) a[i] = b[i]; return a; }
// how many different browsers a sketch saw
export function uniqCount(a) {
  let s = 0, z = 0;
  for (let i = 0; i < SLOTS; i++) { s += POW[a[i]]; if (!a[i]) z++; }
  if (z === SLOTS) return 0;
  const e = 0.7213 / (1 + 1.079 / SLOTS) * SLOTS * SLOTS / s;
  // (small numbers: from the empty slots, which is near exact)
  return Math.round(e <= 2.5 * SLOTS && z ? SLOTS * Math.log(SLOTS / z) : e);
}
