// What a track's card in the garage says of its online race (Martin, 29 Dec 2026: "for the tracks that have racing option. perhaps show if there is a
// race ongoing or if the first racer has finished up to 5 min ago"). Read by the page of its own city's room and by the rooms for the other cities'
// pages (/api/online `live`; worker/index.js), so both say the same. No page in it: tools/race-end-test.mjs.
//   { k: 'on', n: how many, go: when the lights go out }   { k: 'won', name (none for a race of one), at: when the first one was home }   null: nothing
export const FRESH_MS = 5 * 60000;
// the track a city's online races are on, by its card's gid; its strip's races of two are 'drag'
export const raceGid = (city) => (city === 'tallinn' ? 'velo' : city === 'riga' ? 'rx' : 'toome');

const first = (racers) => racers.reduce((w, r) => (r.ms != null && (!w || r.ms < w.ms) ? r : w), null);
const won = (racers, go, closed, now) => {
  const w = first(racers), at = w && (go ? go + w.ms : closed);
  return w && now - at < FRESH_MS ? { k: 'won', ...(racers.length > 1 ? { name: w.name } : {}), at } : null;
};
// s: { on, tGreen, racers, last } (RaceDesk.view)
export function raceNews(s, now) {
  if (!s) return null;
  if (s.on) return won(s.racers, s.tGreen, now, now) || { k: 'on', n: s.racers.filter((r) => !r.out).length, go: s.tGreen };
  return s.last ? won(s.last.racers, s.last.go, s.last.at, now) : null;
}
// running: are two on a run against each other; e: the strip's last race of two (its history's entry, `at` when it began)
export function dragNews(running, e, now) {
  if (running) return { k: 'on', n: 2, go: 0 };
  const w = e?.k === 'd' && e.l.find((r) => r?.win), at = w && Date.parse(e.at) + (w.tot || 0) * 1000;
  return w && now - at < FRESH_MS ? { k: 'won', name: w.name, at } : null;
}
// the card's words at that moment: [what every card shows, whose name, the rest on the picked one], or null
export function raceWords(v, now) {
  if (!v) return null;
  if (v.k === 'on') return [now < v.go ? 'RACE STARTING' : 'RACE ON', '', `${v.n} driver${v.n === 1 ? '' : 's'}`];
  const min = Math.floor((now - v.at) / 60000);
  return now - v.at >= FRESH_MS ? null : [v.name ? 'RACE WON' : 'RACE OVER', v.name || '', min < 1 ? 'just now' : `${min} min ago`];
}
