// A new outright record set in the other city, shown in the room you are in (Martin 1 Dec 2026): a small pill,
// "TALLINN · VELODROME RECORD 0:15.462 BY ELVAJONN", no button. Outright records only (one a track over all cars),
// not anybody's own best. The records come with the other city's /api/online answer, which the page asks for every
// 30 s anyway (src/race/board.js askOnline, worker/index.js outright): no request of its own.
// Quiet while the player is on a clock of their own (a lap, a stage run, a race, the velodrome, the terrace, the ERM
// roof): a record that comes then waits, the newest a track, and shows once the player is free, unless it is old by then.
// And who won an online race there (Martin 29 Dec 2026: "are race win results also broadcasted to other cities? ... worth
// a shot"): "TARTU · TOOMEMÄGI RACE WON BY ELVAJONN" (no count, no car: "perhaps just like this"), from the same answer (`rec.race`, worker/race.js won), races
// of two and more, the newest a city and only while it is a few minutes old. No drag races.
// Light: one small element made at the first record, text and a class changed, the fading done by CSS.
import { badName } from '../worker/badnames.js';
import { TAPA_PRACTICE } from './race/tapapractice.js';
import { VANTAA_PRACTICE } from './race/vantaapractice.js';
import { VANAMOISA_PRACTICE } from './race/vanamoisapractice.js';
import { fmtTime } from './race/race.js';

const SHOW_MS = 5200;                    // in view this long, then fades (.5 s, style.css)
const FRESH_MS = 15 * 60000;             // a record set longer ago than this is not news (a page opened late)
const RACE_MS = 5 * 60000;               // a race won longer ago than this is not news, waiting for the player included
const WAIT_MS = 10 * 60000;              // waiting for the player to be free at most this long
const GAP_MS = 1200;                     // between two records shown one after the other

// each city's tracks as its room names them: what the pill calls them and how their figure reads
const TRACKS = {
  tartu: { lap: 'TOOMEMÄGI', raadi: 'MAJORAADI', ...(VANAMOISA_PRACTICE ? {} : { rx: 'VANAMÕISA RINGRADA' }), jump: 'ERM JUMP' },
  tallinn: { lap: 'PIRITA-KOSE', velo: 'VELODROME', tower: 'TV TOWER TERRACE', ...(TAPA_PRACTICE ? {} : { rx: 'TAPA AUTOCROSS' }) },
  parnu: { lap: 'AUDRU CIRCUIT', rx: 'AUDRU RALLYCROSS' }, // (?audru=0: Pärnu's room is not asked at all)
  rapla: { lap: 'RAPLA KART', rx: 'RAPLA SUPERMOTO', drift: 'RAPLA KART DRIFT' }, // (live since 19 Dec 2026; ?rapla=0 off)
  hameenlinna: { lap: 'AHVENISTO', rx: 'AHVENISTO RALLYCROSS' }, // (Finland's two, live since 26 Dec 2026)
  helsinki: { lap: 'HELSINKI THUNDER', ...(VANTAA_PRACTICE ? {} : { rx: 'VANTAA KART', drift: 'VANTAA KART DRIFT' }) },
  riga: { lap: 'BIKERNIEKI', rx: 'BIKERNIEKI RALLYCROSS', speed: 'BIKERNIEKI SPEEDWAY' }, // (?riga=1 alone)
};
// where each city's online races are driven (worker/race.js course)
const RACES = { tartu: 'TOOMEMÄGI', tallinn: 'VELODROME', parnu: 'AUDRU', rapla: 'KART', hameenlinna: 'AHVENISTO', helsinki: 'THUNDER', riga: 'BIKERNIEKI RALLYCROSS' };
const CITY_WORD = { tartu: 'TARTU', tallinn: 'TALLINN', parnu: 'PÄRNU', rapla: 'RAPLA', hameenlinna: 'HÄMEENLINNA', helsinki: 'HELSINKI', riga: 'RĪGA' };
const figure = (track, r) => (track === 'drift' ? `${r.pts.toLocaleString('en-US')} PTS` : track === 'jump' ? `${r.m.toFixed(1)} M` : track === 'tower' ? `${(r.ms / 1000).toFixed(2)} S` : fmtTime(r.ms / 1000, track === 'velo' ? 3 : 2));
// (a jump is better longer, a drift score higher, all else quicker)
const value = (track, r) => (track === 'jump' ? -r.m : track === 'drift' ? -r.pts : r.ms);
const key = (city) => `kvissuroam.seenRecords.${city}`;

export function createRecNote(parent, { cars = {}, busy = () => false } = {}) {
  let el = null, cityEl = null, whatEl = null, timeEl = null, byEl = null, whoEl = null, carEl = null, on = false, offAt = 0, timer = 0;
  const off = () => { clearTimeout(timer); if (on) { on = false; el.classList.remove('on'); offAt = performance.now(); } };
  const queue = new Map();               // `${city}|${track}` -> { city, track, r, since }
  const seen = {};
  const load = (city) => {
    if (!seen[city]) { try { seen[city] = JSON.parse(localStorage.getItem(key(city))) || {}; } catch { seen[city] = {}; } }
    return seen[city];
  };
  function show({ city, track, r }) {
    if (!el) {
      el = document.createElement('div');
      el.id = 'recnote';
      el.innerHTML = '<b class="c"></b><span class="w"></span><b class="t"></b><span class="by">BY </span><b class="n"></b><small></small>';
      [cityEl, whatEl, timeEl, byEl, whoEl, carEl] = ['.c', '.w', '.t', '.by', '.n', 'small'].map((s) => el.querySelector(s));
      parent.appendChild(el);
    }
    cityEl.textContent = CITY_WORD[city] || city.toUpperCase();
    const won = track === 'race';
    whatEl.textContent = won ? `${RACES[city]} RACE` : `${TRACKS[city][track]} RECORD`;
    timeEl.textContent = won ? '' : figure(track, r);
    byEl.textContent = won ? ' WON BY ' : 'BY ';
    whoEl.textContent = r.name.toUpperCase();
    carEl.textContent = !won && cars[r.car]?.short ? ` · ${cars[r.car].short}` : '';
    // (high up, just under the lap clock's lines, out of the way of the road ahead: Martin 1 Dec 2026, "move higher
    // away from sight a bit". Measured once as it shows, under whichever clock panel is up)
    // (on a computer below a message that shows there already, src/hud.js toast)
    let top = 0;
    for (const p of document.querySelectorAll(`#lap, #stage, #velo, #drag, #rxlap${document.body.classList.contains('touch') ? '' : ', #toast.show'}`)) {
      if (!p.offsetParent) continue;
      const r = p.getBoundingClientRect();
      if (r.height > 0 && r.left < innerWidth / 2 && r.right > innerWidth / 2) top = Math.max(top, r.bottom);
    }
    // (and under the row of track and city buttons where it reaches in under the pill: on a Pärnu phone the rallycross
    // clock is a line shorter and the row a button longer, and the pill lay over the city buttons, 8 Dec 2026)
    const tp = document.querySelector('#trackpills');
    if (top && tp?.offsetParent) {
      const r = tp.getBoundingClientRect(), half = (el.getBoundingClientRect().width || innerWidth * 0.46) / 2;
      if (r.height > 0 && r.left < innerWidth / 2 + half && r.right > innerWidth / 2 - half && r.top < top + 20) top = Math.max(top, r.bottom);
    }
    el.style.top = top ? `${Math.round(top + 2)}px` : '';
    on = true;
    clearTimeout(timer);
    timer = setTimeout(off, SHOW_MS);
    // (the class a frame later, so the fade in runs without making the page lay itself out at once)
    requestAnimationFrame(() => on && el.classList.add('on'));
  }
  return {
    // the other city's records as its room sent them: { lap: {ms, name, car, at}, velo: ..., jump: {m, ...} }
    see(city, rec) {
      const names = TRACKS[city];
      if (!names) return;
      const was = load(city), now = Date.now();
      let changed = false;
      for (const track of Object.keys(names)) {
        const r = rec[track];
        const ok = r && typeof r.name === 'string' && (track === 'jump' ? Number.isFinite(r.m) && r.m > 0 : track === 'drift' ? Number.isInteger(r.pts) && r.pts > 0 : Number.isFinite(r.ms) && r.ms > 0);
        if (!ok) continue;
        const v = value(track, r), had = was[track];
        if (had === v) continue;
        was[track] = v; changed = true;
        const at = Date.parse(r.at);
        // (a better one than the last seen here, or the first one seen, set just now)
        if ((had == null || v < had) && Number.isFinite(at) && now - at < FRESH_MS && !badName(r.name)) queue.set(`${city}|${track}`, { city, track, r, since: performance.now() });
      }
      // (the last race's winner: a race is told once, known by when it ended)
      const w = rec.race, ended = w && typeof w.name === 'string' && w.n >= 2 ? Date.parse(w.at) : NaN;
      if (Number.isFinite(ended) && was.race !== ended) {
        was.race = ended; changed = true;
        if (now - ended < RACE_MS && !badName(w.name)) queue.set(`${city}|race`, { city, track: 'race', r: w, since: performance.now(), until: ended + RACE_MS });
      }
      if (changed) { try { localStorage.setItem(key(city), JSON.stringify(was)); } catch { /* private window */ } }
    },
    // every couple of seconds while driving (main.js cityCounts): the next one waiting shows when the player is free
    // (and the one showing goes at once when a lap or a run starts)
    tick() {
      const t = performance.now(), b = busy();
      if (b) off();
      if (b || on || !queue.size || t - offAt < GAP_MS) return;
      for (const [k, q] of queue) {
        queue.delete(k);
        if (t - q.since < WAIT_MS && !(Date.now() > q.until)) { show(q); return; }
      }
    },
    // (the page left the road: the garage, a jump across the map)
    hide: off,
    // (for the test: what waits)
    get waiting() { return queue.size; },
  };
}
