// Game stats: anonymous daily totals of how LINNARING is played (Martin's ask, 2026-11-20).
//
// Each open game sends a small bundle (POST /api/stats) about every five minutes and when it is
// closed or hidden: what changed since its last bundle (seconds driven, km, laps, cars, where on the
// map ...) and, in its first bundle only, what kind of device it is. Nothing is kept per visitor:
// the bundle is added into one row of totals for the day (Tartu time) and then forgotten, so there
// are no names, addresses, cookies or IDs to keep or leak. GET /api/stats?days=30 gives the totals
// of the last days added together, for the open page at /stats (public/stats.html).
// Each bundle also goes into a row of totals for its hour (UTC), kept two days, so that
// GET /api/stats?hours=24 gives a rolling last 24 hours (Martin 2026-11-24: "24 h", not since midnight).
//
// The one place with names is the top drivers (Martin 2026-11-26: "top 10 driving hours by player"): the online
// lobby, which already shows everyone's driver name in the game, says once a minute who is driving on the map,
// and each gets that minute under the name (see addDrivers below). No bundle from a browser carries a name.
//
// Different players (Martin 2026-11-29) are counted apart, in sketches that keep no one: see worker/uniq.js.
//
// Tallinn (Martin 2026-12-01, "make stats also reflect tallinn"): a Tallinn page's bundles say `city: 'tallinn'`, and
// Tallinn's lobby tells its minutes and races the same way. Everything of Tallinn goes into the row's `tln`, a row of
// its own shape, so its Pirita-Kose laps never mix with Toomemägi's and its map squares with Tartu's; the top level of
// a row is Tartu. GET ?city=tartu|tallinn answers for one city; without it the two are added together (`cityView`),
// with the tracks of each city apart under `split`. Rows from before 1 Dec 2026 ~20:30 Tallinn time have Tallinn's
// test drives (and its first launch hour) in Tartu's figures.
// Pärnu (Martin 9 Dec 2026, at its launch: "make all necessary additions to turn it live (plus also stats)") the same way
// under the row's `prn`: its Audru circuit lap under the laps' keys, its rallycross as `tl` rx:..., counted from its launch.
// Rapla (Martin 19 Dec 2026, at its launch: "lets switch rapla live to all players") under `rpl`: its KART lap under the
// laps' keys, its SUPERMOTO lap as `tl` rx:... (the room's second track is 'rx' there too), counted from its launch.
// Hämeenlinna and Helsinki (Martin 26 Dec 2026, at Finland's launch: "switch all FIN=1 additions and the two finland cities live!")
// under `hml` and `hel`: the Ahvenisto and Helsinki Thunder laps under the laps' keys, Ahvenisto's rallycross as `tl` rx:..., Malmi's
// eighth mile as `drag` (in Helsinki's own part alone: never added to Tartu's quarter miles), counted from that launch.
//
// One bundle is one row written, far inside the free plan's 100,000 a day. Everything in a bundle is
// checked against fixed lists and limits, because anyone can post one: a made-up bundle can at worst
// add a few minutes to a day's totals.
import { DurableObject } from 'cloudflare:workers';
import { CARS } from '../src/cars/specs.js';
import { UMODES, BASE, uniqSlot, uniqModes, uniqFrom, uniqText, uniqMerge, uniqCount, uniqEmpty } from './uniq.js';

export const HEAT = 250;                       // heat map squares, metres
const KEEP_DAYS = 400;
const KEEP_HOURS = 48;
const HOUR = 3600000;
const hourKey = (t = Date.now()) => new Date(Math.floor(t / HOUR) * HOUR).toISOString().slice(0, 13);   // '2026-11-24T08', UTC
const tartuDay = (d = new Date()) => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Tallinn' }).format(d);
const tartuHour = (d = new Date()) => +new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Tallinn', hour: '2-digit', hourCycle: 'h23' }).format(d);

const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...extra },
});

// what each part of a bundle may hold: allowed keys and the most one bundle may add to one key
const LIST = (...k) => (s) => k.includes(s);
const SEC = 400, KM = 60, N = 40;
const FIRST = {
  dev: LIST('desktop', 'phone', 'tablet'),
  os: LIST('Windows', 'macOS', 'iOS', 'Android', 'Linux', 'ChromeOS', 'other'),
  br: LIST('Chrome', 'Safari', 'Firefox', 'Edge', 'Samsung', 'Opera', 'other'),
  lang: LIST('et', 'en', 'ru', 'fi', 'lv', 'de', 'other'),
};
const DEATH = /^\d{3,4}x\d{3,4}\|(safari|chrome|other)\|v(\?|\d{1,3})\|e(\?|[0-2])(l[12])?(n[2-9]c?)?\|(page|card|tab)\|(\?|load|garage(0|10|60)?|back|bar|0-5|5-10|10-20|20-40|40-90|90\+)\|o(\?|0|1-4|5-14|15\+)\|k\d\|[\w -]{1,30}$/;
const MAPS = {
  car: [(k) => Object.hasOwn(CARS, k), SEC],
  inp: [LIST('kb', 'pad', 'wheel', 'touch'), SEC],
  view: [LIST('chase', 'close', 'bonnet', 'bumper', 'drone'), SEC],
  gfx: [(k) => /^(1[0-5]|[0-9])$/.test(k), SEC],
  fps: [LIST('<20', '20-30', '30-45', '45-60', '60+'), SEC],
  heat: [(k) => /^-?\d{1,3},-?\d{1,3}$/.test(k), SEC],
  // the Toomemägi lap (src/stats.js lap()); from 27 Nov 2026 also cp1 (reached the first checkpoint), r (R in a lap),
  // crash (a hard crash in a lap) and why a jump ended a lap (j:home START or H, j:map, j:garage, j:other)
  laps: [LIST('start', 'finish', 'missed', 'off', 'cut', 'jump', 'reset', 'quit', 'cp1', 'r', 'crash', 'j:home', 'j:map', 'j:garage', 'j:other'), N],
  quit: [LIST('0', '1', '2', '3', '4', '5', '6', '7'), N],         // checkpoints passed when a lap was given up
  lapCar: [(k) => Object.hasOwn(CARS, k), N],                  // finished laps per car
  // laps per car that reached the first checkpoint, and <car>:f those finished (both from 27 Nov 2026)
  lapTry: [(k) => Object.hasOwn(CARS, k.endsWith(':f') ? k.slice(0, -2) : k), N],
  // seconds and km on the clock (27 Nov 2026 on): lap a city's circuit lap (Toomemägi, Pirita-Kose, Audru), race a lap
  // of an online race, stage a Majoraadi run, velo the velodrome, rx the Audru rallycross, tower the TV tower's terrace
  // (from 10 Dec 2026)
  runT: [LIST('lap', 'race', 'stage', 'velo', 'rx', 'tower'), SEC],
  runKm: [LIST('lap', 'race', 'stage', 'velo', 'rx', 'tower'), KM],
  smash: [LIST('prop', 'glass'), 200],
  // a page that died on screen, found by the graphics crash guard: device|os|memory GB|level|cap after|
  // where (load, menu, drive; tab: a new tab; card: its graphics alone were taken away)|time on screen|script memory MB|pictures on the card (src/stats.js)
  death: [(k) => /^(desktop|phone|tablet)\|(Windows|macOS|iOS|Android|Linux|ChromeOS|other)\|m(\?|0\.25|0\.5|1|2|4|8|16|32)\|L\d{1,2}\|c\d{1,2}\|(load|menu|drive|tab|card)\|t(\?|<1|1-5|5-15|15\+)\|h(\?|<200|200-400|400-700|700\+)\|x(\?|<150|150-300|300-500|500\+)(\|s\d{3,4}x\d{3,4}\|(safari|chrome|other))?$/.test(k), 2],
  // an iPhone's or iPad's page that died on screen (card: its graphics were taken away there; tab: found gone in a new tab, a browser closed by hand as a rule), by what it noted a
  // second before (src/stats.js start(), from 24 Dec 2026): screen|browser|system|lighter start's step, less of the look, the tab's pages (c: this one in a process of its own)|page, card or tab|where (the garage by how
  // long it had stood, 0 to 10 s, to 60 and over; back: after a drive) or seconds after DRIVE|others
  // online|their kinds of car drawn whole|what was being built
  dth: [(k) => DEATH.test(k), 2],
  // the same line from a page of a city still behind its key, kept apart and shown nowhere: it names neither the city nor what was built there (hiddenAt in src/main.js, 30 Dec 2026)
  dtx: [(k) => DEATH.test(k), 2],
  // what each freeze of 1 s or more while driving had going on (src/stats.js freeze()): "device:kind:value"
  frz: [(k) => /^(desktop|phone|tablet|other):(why:(game:(build|draw|other)|page:[A-Za-z0-9._:-]{1,40}|paint)|new:(shaders|pictures|none)|kpc:(yes|no)|gc:yes|os:(Windows|macOS|iOS|Android|Linux|ChromeOS|other)|mem:(\?|0\.25|0\.5|1|2|4|8|16|32)|lvl:(\?|1[0-5]|[0-9])|on:(0|1-9|10-29|30\+)|t:(<30s|30s-2m|2-10m|10m\+)|len:(1-3s|3-10s|10s\+)|do:(free|hotlap|race|stage)|kmh:(<5|5-50|50\+)|at:-?\d{1,3},-?\d{1,3})$/.test(k), 8],
  // and what each of them was, in one line: "device|system|what|before|length" (src/stats.js whatWas(), from 23 Dec 2026)
  frw: [(k) => /^(desktop|phone|tablet|other)\|(Windows|macOS|iOS|Android|Linux|ChromeOS|other)\|(building|drawing|page|graphics card|game code)[A-Za-z ,:'-]{0,60}\|[A-Za-z ,'-]{0,110}\|(1-3s|3-10s|10s\+)$/.test(k), 8],
  // short hitches while driving and what each had going on, and the seconds driven per crowd (src/stats.js hitch())
  hit: [(k) => /^(desktop|phone|tablet|other):(why:(build|draw|online|game|card|page:(net|car))|new:(shaders|pictures|car|none)|aft:(level|size|first|shadow|water|sent|none)|len:(<50|50-100|100-250|250\+)|on:(0|1-9|10-29|30-59|60\+)|t:(<30s|30s-2m|2-10m|10m\+)|pace:(0|1-9|10-29|30-59|60\+)|trim:(0|1|2|3|off))$/.test(k), 400],
  hitT: [(k) => /^(desktop|phone|tablet|other):(0|1-9|10-29|30-59|60\+|uneven)$/.test(k), SEC],
  misc: [LIST('drives', 'water', 'roof', 'mapjump', 'watchjump', 'garage', 'idle', 'glLost', 'speed100', 'speed150', 'speed200', 'speed250', 'mp', 'tabs', 'silent'), N],
  // the Majoraadi stage (src/stats.js stage(), from its launch on 26 Nov 2026): put on the line, started, finished,
  // why a run ended without a finish, R hops and crashes in runs, and the finished runs' tyres and penalty seconds
  stage: [LIST('line', 'start', 'finish', 'reset', 'crash', 'x:cut', 'x:off', 'x:wrong', 'x:corner', 'x:garage', 'x:race', 'x:moved', 'x:restart', 'x:quit', 'x:lights',
    'ty:gravel', 'ty:road', 'pen:0', 'pen:1-4', 'pen:5-9', 'pen:10+'), N],
  stageCar: [(k) => Object.hasOwn(CARS, k), N],               // finished stage runs per car
  // the adverts in the world (src/adviews.js, from 27 Nov 2026), by id: wb the Winbaum roof sign, an the Anderson's
  // hologram, tp the TOREPOOD banner on Tasku (its taps: every TOREPOOD poster), da the Anderson's banner on the drag
  // strip's start arch (from 4 Dec 2026), aa the Anderson's banners round the Audru circuit in Pärnu (from 9 Dec 2026). v views, s seconds on screen, u visits
  // that saw it, c taps that opened its site; views, seconds and taps also go per Tartu hour into adH (/ads, /winbaum)
  ad: [(k) => AD_KEY.test(k), SEC],
  // Tallinn's two short laps (src/stats.js short(), from 1 Dec 2026): the velodrome and the TV tower's terrace; and
  // Pärnu's Audru rallycross lap (from its launch, 9 Dec 2026)
  tl: [LIST('velo:start', 'velo:finish', 'velo:x', 'velo:pen', 'tower:start', 'tower:finish', 'rx:start', 'rx:finish', 'rx:x', 'rx:pen'), N],
  tlCar: [(k) => /^(velo|tower|rx):/.test(k) && Object.hasOwn(CARS, k.slice(k.indexOf(':') + 1)), N],
  // what an effect costs players' graphics cards (src/weigh.js, the quiet run behind a computer's loading bar, from
  // 20 Dec 2026): "os|f<the rung's fx>|<effect>|on" the card's ms a frame with everything on, "|off" with that effect
  // off, "|n" how many weighs; the cost is (on - off) / n
  wgt: [(k) => /^(Windows|macOS|Linux|ChromeOS|other)\|f(1|0\.6|0\.35)\|[a-z]{2,10}\|(on|off|n)$/.test(k), 200],
  // the computers by the kind of graphics chip in them (src/stats.js chip(), src/chips.js; from 24 Dec 2026): "<kind>|n" visits, "|plain" those with
  // the lighter page, "|lean" those of them with the look's light form (28 Dec 2026), "|<frame rate>" and "|l<level>" seconds driven, "|h" short hitches, "|z" freezes of 1 s and more, "|w" and "|wn" the start weighed on the
  // card (the sum of its ms a megapixel, and how many), "|sv" visits whose browser holds the pictures back to save the battery; phones since 26 Dec 2026 (iPhones up
  // to the 14, newer ones, iPads, the rest), "|uv" seconds of an uneven frame rate, "|held" at AUTO's slower steady one, "|h:<why>" the hitches by their cause
  chip: [(k) => /^(old|office|newer|other|software|iph|iphn|ipad|andr)\|(n|plain|lean|h|h:(buil|draw|onli|game|card|page)|uv|held|z|w|wn|sv|<20|20-30|30-45|45-60|60\+|l(1[0-5]|\d))$/.test(k), SEC],
};
const TIMES = { menu: SEC, drive: SEC, km: KM };
const ADS = ['wb', 'an', 'tp', 'da', 'aa', 'ht'];
const AD_KEY = /^(wb|an|tp|da|aa|ht):(v|s|u|c)$/;

// each other city's part of a stored row (the top level is Tartu)
export const SUB = { tallinn: 'tln', parnu: 'prn', rapla: 'rpl', hameenlinna: 'hml', helsinki: 'hel' };
// (a city the stats do not know yet, one still hidden behind its key as Riga behind ?riga=1, is
// counted nowhere: its figures went into Tartu's otherwise)
export const HIDDEN = (city) => !!city && city !== 'tartu' && !Object.hasOwn(SUB, city);
const sub = (t, city) => (Object.hasOwn(SUB, city) ? (t[SUB[city]] ||= {}) : HIDDEN(city) ? {} : t);

// keep the numbers in a bundle sane: v rounded, between 0 and max
const num = (v, max, dp = 0) => {
  if (typeof v !== 'number' || !Number.isFinite(v) || v <= 0) return 0;
  const f = 10 ** dp;
  return Math.round(Math.min(v, max) * f) / f;
};
const add = (o, k, v) => { if (v) o[k] = Math.round(((o[k] || 0) + v) * 1000) / 1000; };
const cleanErr = (s) => String(s).replace(/[\u0000-\u001f<>]/g, ' ').replace(/https?:\/\/[^\s)]+\/([^/\s)?#]+)(\?[^\s)]*)?/g, '$1').slice(0, 160).trim();

// Adds one bundle b into the day's totals t (both plain objects). Returns false if b is no bundle.
export function addBundle(t, b, { country = '', hour = 0 } = {}) {
  if (!b || typeof b !== 'object' || b.v !== 1) return false;
  const top = t;
  t = sub(t, b.city);
  for (const [k, max] of Object.entries(TIMES)) add(t, k, num(b[k], max, k === 'km' ? 2 : 1));
  for (const [name, [ok, max]] of Object.entries(MAPS)) {
    const src = b[name];
    if (!src || typeof src !== 'object' || Array.isArray(src)) continue;
    // (adverts into the row's top whatever the city: /ads and /andersons read them there)
    const dst = name === 'ad' ? (top.ad ||= {}) : (t[name] ||= {});
    let n = 0;
    for (const [k, v] of Object.entries(src)) {
      if (++n > 120) break;
      if (!ok(k)) continue;
      if (name === 'heat' && !dst[k] && Object.keys(dst).length >= 4000) continue;
      if ((name === 'death' || name === 'dth' || name === 'dtx') && !dst[k] && Object.keys(dst).length >= 300) continue;
      if (name === 'wgt' && !dst[k] && Object.keys(dst).length >= 600) continue;
      if (name === 'frz' && !dst[k] && Object.keys(dst).length >= 1500) continue;
      if (name === 'frw' && !dst[k] && Object.keys(dst).length >= 500) continue;
      add(dst, k, num(v, max, 1));
    }
  }
  if (b.ad && typeof b.ad === 'object' && !Array.isArray(b.ad)) {
    for (const id of ADS) for (const k of ['v', 's', 'c']) { const v = num(b.ad[`${id}:${k}`], SEC, 1); if (v) add((top.adH ||= {}), `${id}:${k}:${hour}`, v); }
  }
  if (typeof b.peak === 'number') t.peak = Math.max(t.peak || 0, num(b.peak, 150));
  // trouble per kind of device (crashes, freezes, lost 3D picture, errors): kept as "phone:stall"
  const dev = FIRST.dev(b.dev) ? b.dev : 'other';
  const tr = b.trouble;
  if (tr && typeof tr === 'object' && !Array.isArray(tr)) {
    for (const k of ['glLost', 'stall', 'frz1', 'frz3', 'err', 'cap', 'vpWide', 'nan', 'carhide', 'barsAway', 'barsKept', 'turned']) { const v = num(tr[k], N); if (v) add((t.trouble ||= {}), `${dev}:${k}`, v); }
  }
  // the seconds driven per kind of device (every bundle names its device), for the Devices card on /stats
  // (Martin 2026-11-25: devices by time spent driving, not only by visits)
  const drv = num(b.drive, SEC, 1);
  if (drv) add((t.driveBy ||= {}), dev, drv);
  if (b.loaded === true) { add(t, 'loaded', 1); add((t.loadedBy ||= {}), dev, 1); }
  if (b.drove === true) add((t.droveBy ||= {}), dev, 1);
  if (b.drove === true) add(t, 'drove', 1);
  if (Array.isArray(b.err)) {
    const e = (t.err ||= {});
    for (const m of b.err.slice(0, 5)) {
      if (typeof m !== 'string' || !m) continue;
      const k = cleanErr(m);
      if (k && (e[k] || Object.keys(e).length < 100)) add(e, k, 1);
    }
  }
  const f = b.first;
  if (f && typeof f === 'object') {
    add(t, 'sessions', 1);
    for (const [k, ok] of Object.entries(FIRST)) add((t[k] ||= {}), ok(f[k]) ? f[k] : 'other', 1);
    add((t.ret ||= {}), f.ret === true ? 'back' : 'new', 1);
    // where the visit came from (src/stats.js source(), from 1 Dec 2026): a site's name or 'direct'; at most 200 a day
    if (typeof f.src === 'string') {
      const src = /^[a-z0-9][a-z0-9.-]{0,39}$/.test(f.src) ? f.src : 'other', r = (t.src ||= {});
      add(r, r[src] || Object.keys(r).length < 200 ? src : 'other', 1);
    }
    if (/^[A-Z]{2}$/.test(country)) add((t.country ||= {}), country, 1);
    add((t.hour ||= {}), String(hour), 1);
    // a crash found as the page loaded again, and where the game was then (true: from the first version)
    const crash = f.crash === true ? 'drive' : ['load', 'menu', 'drive'].includes(f.crash) ? f.crash : '';
    if (crash) { add(t, 'crash', 1); add((t.trouble ||= {}), `${FIRST.dev(f.dev) ? f.dev : 'other'}:crash-${crash}`, 1); }
    if (f.lite === true) add(t, 'lite', 1);
    if (f.sw === true) add(t, 'sw', 1);
  }
  if (typeof b.load === 'number' && b.load > 0) {
    const s = b.load / 1000;
    add((t.load ||= {}), s < 5 ? '<5' : s < 10 ? '5-10' : s < 20 ? '10-20' : s < 40 ? '20-40' : '40+', 1);
  }
  return true;
}

// One online race, or start votes that lapsed, added into the day's totals t.race (Martin 2026-11-22).
// It comes from the lobby (worker/race.js), never from a browser: a race's cars, finish times and
// why racers dropped out, without names. Finish times are the browsers' own, like lap times.
const RACE_OUT = ['off', 'cut', 'jump', 'car', 'start', 'map', 'left', 'time', 'quit', 'restart', 'still', 'idle', 'velo'];
const RACE_END = ['done', 'time', 'restart', 'empty'];
export const raceSize = (n) => (n <= 3 ? String(n) : n <= 5 ? '4-5' : n <= 9 ? '6-9' : '10+');
export function addRace(t, r, now = Date.now()) {
  if (!r || typeof r !== 'object' || r.v !== 1) return false;
  t = sub(t, r.city);
  const R = (t.race ||= {});
  const v = r.votes && typeof r.votes === 'object' ? r.votes : {};
  for (const k of ['start', 'restart', 'lapsed']) { const n = num(v[k], 200); if (n) add((R.votes ||= {}), k, n); }
  if (r.ran === false) add(R, 'cancel', 1);
  if (r.ran !== true || !Array.isArray(r.racers) || !r.racers.length) return true;
  const rs = r.racers.slice(0, 30);
  add(R, 'n', 1);
  add(R, 'racers', rs.length);
  add((R.size ||= {}), raceSize(rs.length), 1);
  add((R.end ||= {}), RACE_END.includes(r.end) ? r.end : 'done', 1);
  const at = typeof r.at === 'number' && Math.abs(r.at - now) < 86400000 ? new Date(r.at) : new Date(now);
  add((R.hour ||= {}), String(tartuHour(at)), 1);
  let win = null;
  for (const x of rs) {
    if (!x || typeof x !== 'object') continue;
    const car = Object.hasOwn(CARS, x.car) ? x.car : null;
    if (car) add((R.car ||= {}), car, 1);
    if (x.late) add(R, 'late', 1);
    const ms = typeof x.ms === 'number' && x.ms >= 30000 && x.ms <= 420000 ? Math.round(x.ms) : null;
    if (ms != null) {
      add(R, 'fin', 1);
      if (x.late) add(R, 'lateFin', 1);
      if (car) {
        add((R.carFin ||= {}), car, 1);
        const best = (t.raceBest ||= {});
        if (!best[car] || ms < best[car]) best[car] = ms;
      }
      if (!win || ms < win.ms) win = { ms, car };
    } else add((R.out ||= {}), RACE_OUT.includes(x.out) ? x.out : 'quit', 1);
  }
  if (win) {
    add(R, 'wins', 1);
    add(R, 'winMs', win.ms);
    if (win.car) add((R.carWin ||= {}), win.car, 1);
  }
  return true;
}

// The drag strip at Ülenurme (Martin 3 Dec 2026, "add drag race stats"): every race of two and every practice the strip's
// desk started, how each run ended, the cars, the board's takes and refusals (by why), challenges and rematches, into
// the day's totals t.drag. It comes from the lobby (worker/drag.js stat), never from a browser. The driver names of a
// period are only counted (t.dragWho, a name once a row; the answer gives their number, see dragView), and each car's
// best ET of the period is kept in t.dragBest. Counted from the evening of 3 Dec 2026 (the strip went live that day).
const DRAG_ASK = ['ch', 'cht', 'chgo', 're'];
const DRAG_END = ['fin', 'red', 'foul', 'dnf', 'nc', 'gone'];
const DRAG_WHO_MAX = 3000;
export function addDrag(t, e, now = Date.now()) {
  if (!e || typeof e !== 'object' || e.v !== 1) return false;
  t = sub(t, e.city);
  const D = (t.drag ||= {});
  const car = (c) => (typeof c === 'string' && Object.hasOwn(CARS, c) ? c : null);
  if (e.k === 'off') add(D, 'off', 1);
  else if (e.k === 'back') add(D, 'back', 1);           // (a run told again after the room restarted mid-race, worker/drag.js resume)
  else if (e.k === 'board') add(D, 'board', 1);
  else if (e.k === 'ref') add((D.ref ||= {}), typeof e.why === 'string' && /^[a-z]{1,12}$/.test(e.why) ? e.why : 'other', 1);
  else if (e.k === 'ask') { if (!DRAG_ASK.includes(e.a)) return false; add((D.ask ||= {}), e.a, 1); }
  else if (e.k === 'win') {
    const c = car(e.car);
    if (c) add((D.carWin ||= {}), c, 1);
    if (e.red) add(D, 'winRed', 1);
  } else if (e.k === 'race' || e.k === 'prac') {
    const race = e.k === 'race', l = Array.isArray(e.l) ? e.l.slice(0, 2).filter((x) => x && typeof x === 'object') : [];
    if (!l.length) return false;
    add(D, race ? 'races' : 'prac', 1);
    add((D.hour ||= {}), String(tartuHour(new Date(now))), 1);
    const who = (t.dragWho ||= {});
    for (const x of l) {
      const c = car(x.car), p = race ? 'r:' : 'p:';
      add(D, 'runs', 1);
      const end = x.gone ? 'gone' : x.nc ? 'nc' : x.red ? 'red' : x.foul ? 'foul' : x.dnf ? 'dnf' : 'fin';
      add((D.end ||= {}), p + end, 1);
      if (c) add((D.car ||= {}), c, 1);
      if (['kb', 'pad', 'wheel', 'touch'].includes(x.inp)) add((D.inp ||= {}), x.inp, 1);
      const n = typeof x.name === 'string' ? x.name.trim().toLowerCase().slice(0, 40) : '';
      if (n && (who[n] || Object.keys(who).length < DRAG_WHO_MAX)) who[n] = 1;
      // reaction times of the runs not jumped (a red light's is below zero), and the finished runs' figures
      const rt = typeof x.rt === 'number' && x.rt >= 0 && x.rt < 5 ? x.rt : null;
      if (rt != null && !x.red) { add(D, 'rtSum', rt); add(D, 'rtN', 1); if (rt < 0.5) add(D, 'rtFast', 1); }
      const et = typeof x.et === 'number' && x.et > 4 && x.et < 120 ? x.et : null;
      if (end === 'fin' && et != null) {
        add(D, 'fin', 1);
        add(D, 'etSum', et);
        if (c) {
          add((D.carFin ||= {}), c, 1);
          const best = (t.dragBest ||= {}), ms = Math.round(et * 1000);
          if (!best[c] || ms < best[c]) best[c] = ms;
          const vq = typeof x.vq === 'number' && x.vq > 0 && x.vq < 600 ? Math.round(x.vq * 10) / 10 : 0;
          const top = (t.dragTrap ||= {});
          if (vq && (!top[c] || vq > top[c])) top[c] = vq;
        }
      }
    }
  } else return false;
  return true;
}
// a period's drag figures as the page gets them: the driver names only as their number
export const dragView = (t) => {
  if (!t || !t.dragWho) return t;
  const { dragWho, ...rest } = t;
  return { ...rest, dragDrivers: Object.keys(dragWho).length };
};

// One minute of the online lobby (worker/index.js loadTick, Martin 2026-11-24: how many would play online
// if the cap let them in): online, of them driving, pages waiting outside after SERVER FULL, and since the
// last minute the refusals, new players turned away, and those who got in after waiting (and how long).
// Kept in t.load as sums over the minutes sampled plus the highest minute; averages divide the sums by
// the minutes of the period (a minute without a sample had nobody driving and nobody waiting).
const LOAD_SUM = ['on', 'drv', 'wait', 'ref', 'away', 'joined', 'waitMs'];
export function addLoad(t, s, both = null) {
  if (!s || typeof s !== 'object' || s.v !== 1) return false;
  // (the two lobbies' minute added together, when both have told it: the most online at once in both cities)
  if (both) { const B = (t.both ||= {}); for (const k of ['on', 'drv', 'wait', 'tot']) B[k + 'Max'] = Math.max(B[k + 'Max'] || 0, num(both[k], 10000)); }
  t = sub(t, s.city);
  const L = (t.load ||= {});
  const v = {};
  for (const k of LOAD_SUM) v[k] = num(s[k], k === 'waitMs' ? 86400000 : k === 'ref' ? 100000 : 5000);
  v.tot = v.on + v.wait;
  add(L, 'min', 1);
  for (const k of LOAD_SUM) add(L, k, v[k]);
  if (v.wait || v.ref) add(L, 'full', 1);
  for (const k of ['on', 'drv', 'wait', 'tot']) L[k + 'Max'] = Math.max(L[k + 'Max'] || 0, v[k]);
  if (typeof s.t === 'number') L.t0 = Math.min(L.t0 || Infinity, Math.floor(s.t / 60000) * 60000);
  const cap = num(s.cap, 1000);
  if (cap) L.cap = cap;
  // stealth mode (?off=100, worker/index.js ghostHello): minutes online summed, connections, the most at once, and
  // which pages (player ids, kept per day and hour only to count them; the answer gives the count, never the ids)
  const gh = num(s.gh, 5000), ghc = num(s.ghc, 5000);
  if (gh) { add(L, 'gh', gh); L.ghMax = Math.max(L.ghMax || 0, gh); }
  if (ghc) add(L, 'ghc', ghc);
  if (Array.isArray(s.ghIds)) {
    const ids = (t.ghostIds ||= {});
    for (const id of s.ghIds.slice(0, 200)) if (typeof id === 'string' && /^[\w-]{1,16}$/.test(id) && (ids[id] || Object.keys(ids).length < 1000)) ids[id] = 1;
  }
  return true;
}
const mergeLoad = (d, s) => {
  for (const [k, v] of Object.entries(s)) {
    if (typeof v !== 'number') continue;
    if (k.endsWith('Max')) d[k] = Math.max(d[k] || 0, v);
    else if (k === 't0') d.t0 = Math.min(d.t0 || Infinity, v);
    else if (k === 'cap') d.cap = v;
    else add(d, k, v);
  }
};
// the minutes of a period [from, to) that the load counts cover (none before its first sample)
export const loadSpan = (L, from, to) => (L?.t0 ? Math.max(1, Math.round((to - Math.max(from, L.t0)) / 60000)) : 0);
// when a Tartu day starts (epoch ms)
export const tartuStart = (day) => { const t = Date.parse(day + 'T00:00:00Z'); return t - tartuHour(new Date(t)) * HOUR; };
// the load figures the page shows: averages over the period and the highest minute
export function loadView(L, span) {
  if (!L?.min || !span) return null;
  const avg = (k) => Math.round((L[k] || 0) / span * 10) / 10;
  return {
    min: L.min, span, cap: L.cap || 0,
    on: avg('on'), drv: avg('drv'), wait: avg('wait'), tot: Math.round(((L.on || 0) + (L.wait || 0)) / span * 10) / 10,
    onMax: L.onMax || 0, drvMax: L.drvMax || 0, waitMax: L.waitMax || 0, totMax: L.totMax || 0,
    ref: L.ref || 0, away: L.away || 0, joined: L.joined || 0, waitAvg: L.joined ? Math.round(L.waitMs / L.joined / 1000) : 0,
    full: L.full || 0,          // minutes with somebody waiting outside
    gh: avg('gh'), ghMax: L.ghMax || 0, ghMin: L.gh || 0, ghc: L.ghc || 0,   // stealth: on average, most at once, minutes, connections
  };
}

// ---- Top drivers (Martin 2026-11-26: "to stats top 10 driving hours by player"). The stats bundles carry no
// names, so this comes from the online lobby (worker/index.js loadTick): once a minute it names who is driving
// on the map (not ghosts), and each name gets 60 s. So it is time driven online under a driver name: a rename
// starts a new line, two players with one name share a line, and driving offline (server full, no connection)
// is not in it. Kept apart from the totals, one row per Tartu day and one per UTC hour (two days), each a list
// of [name, seconds], so a minute costs two rows written however many are driving. Names are told apart
// without regard to capitals and shown as last written.
export const DRIVERS_DAY = 5000, DRIVERS_HOUR = 1500;      // the most names kept per day and per hour
const cleanDriver = (s) => (typeof s === 'string' ? s.replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 20) : '');
const MIN_KEY = { tallinn: 'mt', parnu: 'mp', rapla: 'mr', hameenlinna: 'mh', helsinki: 'me' }, MIN_KEYS = ['m', ...Object.values(MIN_KEY)];
// a stored row -> { m: the minute last counted, mt: Tallinn's lobby's, mp: Pärnu's (MIN_KEY), map: name in small letters -> [name, seconds] }
// (the names of both cities share the list: time driven online under a name, in either city)
export function driversFrom(text) {
  const t = { ...Object.fromEntries(MIN_KEYS.map((k) => [k, 0])), map: new Map() };
  try {
    const o = JSON.parse(text);
    for (const k of MIN_KEYS) t[k] = Number(o[k]) || 0;
    for (const e of o.d) if (Array.isArray(e) && typeof e[0] === 'string' && e[0] && e[1] > 0) t.map.set(e[0].toLowerCase(), [e[0], e[1]]);
  } catch { /* nothing kept yet */ }
  return t;
}
export const driversText = (t) => JSON.stringify({ m: t.m, ...Object.fromEntries(MIN_KEYS.filter((k) => k !== 'm' && t[k]).map((k) => [k, t[k]])), d: [...t.map.values()] });
// one minute (min: minutes since 1970) of the names driving. False when nothing changed: nobody driving, or a
// minute already counted (after a deploy the lobby starts its minutes afresh and would count one twice).
export function addDrivers(t, names, min, max, city = 'tartu') {
  const mk = MIN_KEY[city] || 'm';
  if (!Array.isArray(names) || !(min > t[mk])) return false;
  const seen = new Set();
  for (const raw of names.slice(0, 200)) {
    const n = cleanDriver(raw), k = n.toLowerCase();
    if (!n || seen.has(k)) continue;
    const e = t.map.get(k);
    if (e) { e[0] = n; e[1] += 60; } else if (t.map.size < max) t.map.set(k, [n, 60]); else continue;
    seen.add(k);
  }
  if (!seen.size) return false;
  t[mk] = min;
  return true;
}
// several rows (oldest first) added together: how many names drove, and the n with the most time
export function topDrivers(rows, n = 10) {
  const all = new Map();
  for (const t of rows) for (const [k, [name, sec]] of t.map) { const e = all.get(k); if (e) { e.name = name; e.sec += sec; } else all.set(k, { name, sec }); }
  return { n: all.size, top: [...all.values()].sort((a, b) => b.sec - a.sec).slice(0, n) };
}

// several days' totals added together
export function sumDays(rows) {
  const out = {};
  const merge = (dst, src) => {
    for (const [k, v] of Object.entries(src)) {
      if (v == null) continue;                    // (left out on purpose: `cityView` takes Malmi's runs out of the sum so)
      if (k === 'peak') dst.peak = Math.max(dst.peak || 0, v);
      else if (k === 'load') mergeLoad((dst.load ||= {}), v);
      else if (k === 'both') { const b = (dst.both ||= {}); for (const [kk, x] of Object.entries(v)) b[kk] = Math.max(b[kk] || 0, x); }
      else if (k === 'raceBest') { const b = (dst.raceBest ||= {}); for (const [c, ms] of Object.entries(v)) if (!b[c] || ms < b[c]) b[c] = ms; }
      else if (k === 'dragBest') { const b = (dst.dragBest ||= {}); for (const [c, ms] of Object.entries(v)) if (!b[c] || ms < b[c]) b[c] = ms; }
      else if (k === 'dragTrap') { const b = (dst.dragTrap ||= {}); for (const [c, x] of Object.entries(v)) if (!b[c] || x > b[c]) b[c] = x; }
      else if (k === 'dragWho') { const b = (dst.dragWho ||= {}); for (const n of Object.keys(v)) b[n] = 1; }
      else if (typeof v === 'number') add(dst, k, v);
      else if (v && typeof v === 'object') merge((dst[k] ||= {}), v);
    }
  };
  for (const r of rows) merge(out, r);
  return out;
}

// ---- One city's figures of a stored row (see the top of this file): Tartu is the row without `tln`, Tallinn its `tln`,
// and both the two added together, with the most online at once in both cities from `both` (the two lobbies' same minute)
export const CITIES = ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki'];
// the first Tartu day and UTC hour wholly counted per city (the deploy of 1 Dec 2026 evening): before them Tartu's different
// players are the plain count, which had the few Tallinn players of its first hours in it
const SPLIT_DAY = '2026-12-02', SPLIT_HOUR = '2026-12-01T21';
export function cityView(d, city) {
  if (Object.hasOwn(SUB, city)) return d[SUB[city]] || {};
  const { tln, prn, rpl, hml, hel, both, ...tartu } = d;
  if (city === 'tartu') return tartu;
  // (map squares are each city's own map's: all together keep Tartu's, the others' are on their own views)
  const away = (x) => x && { ...x, heat: undefined, frz: x.frz && Object.fromEntries(Object.entries(x.frz).filter(([k]) => !k.includes(':at:'))) };
  // (Malmi's strip is an eighth of a mile: its runs and best times stay in Helsinki's own figures)
  const v = sumDays([tartu, away(tln), away(prn), away(rpl), away(hml), hel && { ...away(hel), drag: undefined, dragBest: undefined, dragTrap: undefined, dragWho: undefined }].filter(Boolean));
  if (both && v.load) for (const [k, x] of Object.entries(both)) v.load[k] = Math.max(v.load[k] || 0, x);
  return v;
}
// what of a city's totals the page needs for that city's own cards when both are shown together: its tracks, its races
// and its headline figures (the map squares, devices and the rest are left out)
const SPLIT_KEYS = ['sessions', 'loaded', 'drove', 'drive', 'km', 'peak', 'laps', 'quit', 'lapCar', 'lapTry', 'runT', 'runKm', 'stage', 'stageCar', 'race', 'raceBest', 'tl', 'tlCar', 'misc', 'drag', 'dragBest', 'dragTrap', 'dragWho'];
export const splitOf = (t) => dragView(Object.fromEntries(SPLIT_KEYS.filter((k) => t[k] != null).map((k) => [k, t[k]])));
// a day's or an hour's figures for the page's columns
export const colOf = (v) => ({ sessions: v.sessions || 0, drove: v.drove || 0, drive: v.drive || 0, km: v.km || 0, laps: v.laps?.finish || 0, ls: v.laps?.start || 0, stage: v.stage?.finish || 0, races: v.race?.n || 0,
  velo: v.tl?.['velo:finish'] || 0, tower: v.tl?.['tower:finish'] || 0, rx: v.tl?.['rx:finish'] || 0, drag: v.drag?.runs || 0 });
const cityOf = (s) => (CITIES.includes(s) ? s : 'all');
// a day's figures on every timed track for the hotlapping card's columns per day (Martin 10 Dec 2026, the 7-day tabs and
// over: "one column per day"): [time on the lap clock s, km, laps or runs started, finished] per track, the page's HL ids
// (the drag strip: its clean quarter miles' time and distance); a track with nothing that day is left out
const HL_OF = {
  tartu: (v) => ({ toome: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], stage: [v.runT?.stage, v.runKm?.stage, v.stage?.start, v.stage?.finish],
    drag: [v.drag?.etSum, (v.drag?.fin || 0) * 0.402336, v.drag?.runs, v.drag?.fin] }),
  tallinn: (v) => ({ pirita: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], velo: [v.runT?.velo, v.runKm?.velo, v.tl?.['velo:start'], v.tl?.['velo:finish']] }),
  parnu: (v) => ({ audru: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], rx: [v.runT?.rx, v.runKm?.rx, v.tl?.['rx:start'], v.tl?.['rx:finish']] }),
  rapla: (v) => ({ kart: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], sm: [v.runT?.rx, v.runKm?.rx, v.tl?.['rx:start'], v.tl?.['rx:finish']] }),
  hameenlinna: (v) => ({ ahvenisto: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], ahvrx: [v.runT?.rx, v.runKm?.rx, v.tl?.['rx:start'], v.tl?.['rx:finish']] }),
  helsinki: (v) => ({ thunder: [v.runT?.lap, v.runKm?.lap, v.laps?.start, v.laps?.finish], malmi: [v.drag?.etSum, (v.drag?.fin || 0) * 0.201168, v.drag?.runs, v.drag?.fin] }),
};
export function hlOf(data, city) {
  const out = {};
  for (const c of city === 'all' ? CITIES : [city]) {
    for (const [id, f] of Object.entries(HL_OF[c](cityView(data, c)))) {
      const v = [Math.round(f[0] || 0), Math.round((f[1] || 0) * 10) / 10, f[2] || 0, f[3] || 0];
      if (v.some((x) => x > 0)) out[id] = v;
    }
  }
  return out;
}

export class Stats extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS days (day TEXT PRIMARY KEY, data TEXT NOT NULL)');
    const fresh = !this.sql.exec("SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'hours'").toArray().length;
    this.sql.exec('CREATE TABLE IF NOT EXISTS hours (hour TEXT PRIMARY KEY, data TEXT NOT NULL)');
    if (fresh) {
      // the hours start now: today's totals so far count as the hour of Tartu midnight, so the
      // 24 h view is whole from the first day and they leave it 24 h after that midnight
      const now = Date.now();
      const row = this.sql.exec('SELECT data FROM days WHERE day = ?', tartuDay(new Date(now))).toArray()[0];
      if (row) this.sql.exec('INSERT INTO hours (hour, data) VALUES (?, ?)', hourKey(Math.floor(now / HOUR) * HOUR - tartuHour(new Date(now)) * HOUR), row.data);
    }
    // the top drivers' rows (see addDrivers above)
    this.sql.exec('CREATE TABLE IF NOT EXISTS drive_days (day TEXT PRIMARY KEY, data TEXT NOT NULL)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS drive_hours (hour TEXT PRIMARY KEY, data TEXT NOT NULL)');
    this.drv = {};                // table -> { key, t } kept in memory between minutes
    // the different players' sketches (worker/uniq.js), one row each: 'd|<Tartu day>|<mode>' and 'h|<UTC hour>|<mode>'
    this.sql.exec('CREATE TABLE IF NOT EXISTS uniq (k TEXT PRIMARY KEY, data TEXT NOT NULL)');
    this.sk = new Map();          // the current day's and hour's sketches kept in memory
    this.uDay = this.uHour = '';
    this.today = null;            // { day, data } kept in memory between bundles
    this.thisHour = null;         // { hour, data }, the same for the hour
    this.rl = new Map();
    this.cache = new Map();       // GET answers, a minute each
  }

  over(key, max, ms) {
    const now = Date.now();
    let r = this.rl.get(key);
    if (!r || now - r.t > ms) { r = { t: now, n: 0 }; this.rl.set(key, r); }
    if (this.rl.size > 5000) for (const [k, v] of this.rl) if (now - v.t > ms) this.rl.delete(k);
    return ++r.n > max;
  }

  dayRow(day) {
    if (this.today?.day !== day) {
      const row = this.sql.exec('SELECT data FROM days WHERE day = ?', day).toArray()[0];
      let data = {};
      try { data = row ? JSON.parse(row.data) : {}; } catch { /* start the day afresh */ }
      this.today = { day, data };
      // a new day: forget days older than KEEP_DAYS
      const old = tartuDay(new Date(Date.now() - KEEP_DAYS * 86400000));
      this.sql.exec('DELETE FROM days WHERE day < ?', old);
    }
    return this.today;
  }

  hourRow(hour) {
    if (this.thisHour?.hour !== hour) {
      const row = this.sql.exec('SELECT data FROM hours WHERE hour = ?', hour).toArray()[0];
      let data = {};
      try { data = row ? JSON.parse(row.data) : {}; } catch { /* start the hour afresh */ }
      this.thisHour = { hour, data };
      this.sql.exec('DELETE FROM hours WHERE hour < ?', hourKey(Date.now() - KEEP_HOURS * HOUR));
    }
    return this.thisHour;
  }

  // adds into the day's and the hour's totals and writes both rows: add(data) returns false for no bundle
  addNow(fn, now = new Date()) {
    const t = this.dayRow(tartuDay(now));
    if (!fn(t.data)) return false;
    const h = this.hourRow(hourKey(now.getTime()));
    fn(h.data);
    this.sql.exec('INSERT INTO days (day, data) VALUES (?, ?) ON CONFLICT (day) DO UPDATE SET data = excluded.data', t.day, JSON.stringify(t.data));
    this.sql.exec('INSERT INTO hours (hour, data) VALUES (?, ?) ON CONFLICT (hour) DO UPDATE SET data = excluded.data', h.hour, JSON.stringify(h.data));
    return true;
  }

  // a race from the lobby (worker/index.js raceStat): Durable Object RPC, so no browser can call it
  addRace(r) {
    if (!this.addNow((d) => addRace(d, r))) return false;
    this.cache.clear();
    return true;
  }

  // a drag strip count from the lobby (worker/index.js dragStat): RPC like addRace
  addDrag(e) {
    if (!this.addNow((d) => addDrag(d, e))) return false;
    this.cache.clear();
    return true;
  }

  // a minute of the online lobby (worker/index.js loadTick): RPC like addRace
  addLoad(s) {
    const now = typeof s?.t === 'number' && Math.abs(s.t - Date.now()) < 300000 ? new Date(s.t) : new Date();
    if (HIDDEN(s?.city)) return true;
    const city = CITIES.includes(s?.city) ? s.city : 'tartu';
    // (the names driving this minute: never in the way of the load counts)
    try { if (Array.isArray(s?.drivers) && s.drivers.length) this.addDrivers(s.drivers, now, city); } catch (err) { console.error('drivers', err); }
    // the two cities' lobbies each tell their minute: kept here a minute, so the second of a minute adds the first to itself
    // for the most online at once in both (kept in memory only: a minute lost to a restart is counted city by city)
    const min = Math.floor(now.getTime() / 60000), me = { min, on: s?.on, drv: s?.drv, wait: s?.wait, tot: (Number(s?.on) || 0) + (Number(s?.wait) || 0) };
    // (three cities since Pärnu: every lobby that has told this minute, added up; the last to tell it has them all)
    (this.lastMin ||= {})[city] = me;
    const same = Object.values(this.lastMin).filter((x) => x.min === min);
    const both = same.length > 1 ? Object.fromEntries(['on', 'drv', 'wait', 'tot'].map((k) => [k, same.reduce((a, x) => a + (Number(x[k]) || 0), 0)])) : null;
    return this.addNow((d) => addLoad(d, s, both), now);
  }

  // the top drivers' row of a day or an hour, kept in memory while it is the current one
  driveRow(table, col, key, keepFrom) {
    let c = this.drv[table];
    if (c?.key !== key) {
      const row = this.sql.exec(`SELECT data FROM ${table} WHERE ${col} = ?`, key).toArray()[0];
      c = this.drv[table] = { key, t: driversFrom(row?.data) };
      this.sql.exec(`DELETE FROM ${table} WHERE ${col} < ?`, keepFrom);
    }
    return c;
  }
  addDrivers(names, now = new Date(), city = 'tartu') {
    const min = Math.floor(now.getTime() / 60000);
    const d = this.driveRow('drive_days', 'day', tartuDay(now), tartuDay(new Date(Date.now() - KEEP_DAYS * 86400000)));
    if (addDrivers(d.t, names, min, DRIVERS_DAY, city)) this.sql.exec('INSERT INTO drive_days (day, data) VALUES (?, ?) ON CONFLICT (day) DO UPDATE SET data = excluded.data', d.key, driversText(d.t));
    const h = this.driveRow('drive_hours', 'hour', hourKey(now.getTime()), hourKey(Date.now() - KEEP_HOURS * HOUR));
    if (addDrivers(h.t, names, min, DRIVERS_HOUR, city)) this.sql.exec('INSERT INTO drive_hours (hour, data) VALUES (?, ?) ON CONFLICT (hour) DO UPDATE SET data = excluded.data', h.key, driversText(h.t));
  }
  // the top 10 of the rows from a day or an hour on, and how many names drove in each of those days or hours (`per`)
  topDrivers(table, col, from) {
    const rows = this.sql.exec(`SELECT ${col} AS k, data FROM ${table} WHERE ${col} >= ? ORDER BY ${col}`, from).toArray().map((r) => ({ k: r.k, t: driversFrom(r.data) }));
    return { ...topDrivers(rows.map((r) => r.t)), per: Object.fromEntries(rows.map((r) => [r.k, r.t.map.size])) };
  }

  // A bundle's browser into the different players' sketches of its day and hour, for each kind of play it shows. A row is
  // written only when a slot's rank rises: about once a day and once an hour for each browser and kind, not every bundle.
  addUniq(b, now = new Date()) {
    const s = uniqSlot(b?.u);
    if (!s) return;
    const [j, r] = s, day = tartuDay(now), hour = hourKey(now.getTime());
    if (this.uDay !== day) { this.uDay = day; this.sql.exec("DELETE FROM uniq WHERE k >= 'd|' AND k < ?", 'd|' + tartuDay(new Date(now.getTime() - KEEP_DAYS * 86400000))); }
    if (this.uHour !== hour) { this.uHour = hour; this.sql.exec("DELETE FROM uniq WHERE k >= 'h|' AND k < ?", 'h|' + hourKey(now.getTime() - KEEP_HOURS * HOUR)); }
    for (const m of uniqModes(b)) for (const k of [`d|${day}|${m}`, `h|${hour}|${m}`]) {
      let a = this.sk.get(k);
      if (!a) {
        a = uniqFrom(this.sql.exec('SELECT data FROM uniq WHERE k = ?', k).toArray()[0]?.data);
        this.sk.set(k, a);
        while (this.sk.size > 80) this.sk.delete(this.sk.keys().next().value);
      }
      if (a[j] >= r) continue;
      a[j] = r;
      this.sql.exec('INSERT INTO uniq (k, data) VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET data = excluded.data', k, uniqText(a));
    }
  }
  // The different players of the days ('d') or hours ('h') from `from` on: per day or hour ({ mode: players }), over the
  // whole period (each browser once), the days or hours added up (for "came on so many days"), and the first one counted.
  // city: 'tartu' or 'tallinn' for one city's own sketches (worker/uniq.js, from 1 Dec 2026), the answer under the plain
  // names; Tartu's days and hours from before they were counted apart use the plain ones (Tallinn was not open then)
  players(p, from, city = 'all') {
    const per = {}, tot = {}, rows = new Map();
    let first = null;
    for (const row of this.sql.exec('SELECT k, data FROM uniq WHERE k >= ? AND k < ? ORDER BY k', `${p}|${from}`, `${p}}`).toArray()) {
      const [, at, m] = row.k.split('|');
      if (UMODES.includes(m)) (rows.get(at) || rows.set(at, {}).get(at))[m] = row.data;
    }
    for (const [at, ms] of rows) {
      const pre = city === 'all' || (city === 'tartu' && at < (p === 'd' ? SPLIT_DAY : SPLIT_HOUR)) ? '' : `${city}.`;
      for (const m of BASE) {
        if (ms[pre + m] == null) continue;
        const a = uniqFrom(ms[pre + m]);
        (per[at] ||= {})[m] = uniqCount(a);
        uniqMerge((tot[m] ||= uniqEmpty()), a);
        if (!first || at < first) first = at;
      }
    }
    const n = Object.fromEntries(Object.entries(tot).map(([m, a]) => [m, uniqCount(a)]));
    const sum = Object.values(per).reduce((t, x) => t + (x.all || 0), 0);
    return { per, out: { n, sum, from: first } };
  }

  // The laps on the lap boards, all time (Martin 27 Nov 2026, the Toomemägi lap on /stats): the lobby keeps a summary
  // of them (worker/lapsum.js) and is asked for it at most once a minute; a lobby that does not answer leaves it out.
  // (city: Tartu's lobby 'lobby', or Tallinn's 'tallinn': its Pirita-Kose lap under 'toomemagi', 'velo', and the terrace 'tower')
  async lapBoard(city = 'tartu') {
    const lb = this.env?.LOBBY;
    if (!lb) return null;
    const c = (this.boardSum ||= {})[city];
    if (c && Date.now() - c.at < 60000) return c.v;
    try {
      const v = await lb.get(lb.idFromName(city === 'tartu' ? 'lobby' : city)).lapSummary();
      this.boardSum[city] = { at: Date.now(), v };
      return v;
    } catch (err) {
      console.error('lap summary', city, err);
      return c?.v ?? null;
    }
  }
  // the boards the answer for a city needs: board (Tartu's), boardTln (Tallinn's), boardPrn (Pärnu's: the Audru circuit
  // under 'toomemagi', the rallycross under 'rx')
  async boards(city) {
    const want = (c) => (city === 'all' || city === c ? this.lapBoard(c) : null);
    const [a, b, c, d, e, f] = await Promise.all(CITIES.map(want));
    return { board: a, boardTln: b, boardPrn: c, boardRpl: d, boardHml: e, boardHel: f };
  }

  async fetch(req) {
    const url = new URL(req.url);
    const ip = req.headers.get('cf-connecting-ip') || 'local';
    if (req.method === 'POST') {
      // a game sends one bundle every five minutes; a household or a classroom shares an address
      if (this.over(`p|${ip}`, 60, 600000)) return json({ error: 'too many requests' }, 429);
      const text = await req.text();
      if (text.length > 16000) return json({ error: 'too big' }, 413);
      let b;
      try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
      // (Pärnu's pages were behind ?audru=1 from 5 Dec 2026 and counted only for their Anderson's banners; since its
      // launch on 9 Dec 2026 they are counted under `prn` as Tallinn's are under `tln`. Adverts go to the row's top
      // whatever the city, for /ads and /andersons)
      const now = new Date();
      const opt = { country: req.headers.get('x-country') || '', hour: tartuHour(now) };
      if (!this.addNow((d) => addBundle(d, b, opt), now)) return json({ error: 'bad bundle' }, 400);
      try { this.addUniq(b, now); } catch (err) { console.error('uniq', err); }
      return json({ ok: true });
    }
    if (req.method === 'GET') {
      if (this.over(`g|${ip}`, 60, 60000)) return json({ error: 'too many requests' }, 429);
      // The script errors are not on /stats (Martin 2026-11-24: "not needed there"): ?errors=1 gives only them,
      // for the unlisted page /stats-errors; the stats answer leaves them out
      const errs = !!url.searchParams.get('errors');
      const answer = (body) => {
        if (errs) {
          const e = Object.entries(body.total.err || {}).sort((a, b) => b[1] - a[1]).slice(0, 100);
          return json({ days: body.days, hours: body.hours, from: body.from, to: body.to, visits: body.total.sessions || 0, err: e });
        }
        // (stealth pages: how many different ones, not which)
        const { err, ghostIds, ...total } = body.total;
        return json({ ...body, total: dragView({ ...total, ghosts: Object.keys(ghostIds || {}).length }) });
      };
      if (url.searchParams.get('ads')) {
        // the adverts' pages /ads and /winbaum (public/ads.html, winbaum.html): per day each advert's views, seconds on
        // screen, visits that saw it, taps, and views/seconds/taps per Tartu hour, with the day's lap starts (each drives
        // past the Winbaum sign: its estimate before the counter, 27 Nov 2026), and the last 24 hours hour by hour
        const hit = this.cache.get('ads');
        if (hit && Date.now() - hit.at < 60000) return json(hit.body);
        const now = Date.now();
        const parse = (t) => { try { return JSON.parse(t); } catch { return {}; } };
        const hourly = (d, id, k) => Array.from({ length: 24 }, (_, h) => Math.round(d.adH?.[`${id}:${k}:${h}`] || 0));
        const one = (d, id) => ({ v: d.ad?.[`${id}:v`] || 0, s: Math.round(d.ad?.[`${id}:s`] || 0), u: d.ad?.[`${id}:u`] || 0, c: d.ad?.[`${id}:c`] || 0 });
        const days = this.sql.exec('SELECT day, data FROM days ORDER BY day').toArray().map((r) => {
          const d = parse(r.data);
          return { day: r.day, ls: d.laps?.start || 0, drove: d.drove || 0,
            ads: Object.fromEntries(ADS.map((id) => [id, { ...one(d, id), h: hourly(d, id, 'v'), hs: hourly(d, id, 's'), hc: hourly(d, id, 'c') }])) };
        });
        const from = hourKey(now - 23 * HOUR);
        const hours = this.sql.exec('SELECT hour, data FROM hours WHERE hour >= ? ORDER BY hour', from).toArray().map((r) => {
          const d = parse(r.data);
          return { at: Date.parse(r.hour + ':00:00Z'), ls: d.laps?.start || 0, ads: Object.fromEntries(ADS.map((id) => [id, one(d, id)])) };
        });
        const counted = Object.fromEntries(ADS.map((id) => [id, days.find((d) => d.ads[id].v > 0)?.day || null]));
        const body = { to: new Date(now).toISOString(), today: tartuDay(), counted, days, hours };
        this.cache.set('ads', { at: now, body });
        return json(body);
      }
      // one city's figures, or both added together (see cityView)
      const city = cityOf(url.searchParams.get('city'));
      const view = (data) => cityView(data, city);
      // both cities: each city's own tracks, headline figures and players apart, for their own cards and the By city card
      const split = (datas, p, from, loadOf) => city !== 'all' ? undefined : Object.fromEntries(CITIES.map((c) => {
        const tc = sumDays(datas.map((x) => cityView(x, c)));
        return [c, { ...splitOf(tc), players: this.players(p, from, c).out, load: loadOf(tc.load) }];
      }));
      // all cities: Tallinn's and Pärnu's map squares for the map card's own city buttons (Martin 1 Dec 2026: one combined page)
      const heatOf = (datas, k) => (city !== 'all' ? undefined : sumDays(datas.map((x) => ({ heat: x[k]?.heat || {} }))).heat || {});
      const heats = (datas) => ({ heatTln: heatOf(datas, 'tln'), heatPrn: heatOf(datas, 'prn'), heatRpl: heatOf(datas, 'rpl'), heatHml: heatOf(datas, 'hml'), heatHel: heatOf(datas, 'hel') });
      // (all cities: a row's columns of each city beside the sum)
      const parts = (data) => (city !== 'all' ? {} : Object.fromEntries(Object.values(SUB).filter((k) => data[k]).map((k) => [k, colOf(data[k])])));
      if (url.searchParams.get('hours')) {
        // the last 24 hours: this hour so far and the 23 before it
        const hit = this.cache.get('h24|' + city);
        if (hit && Date.now() - hit.at < 60000) return answer(hit.body);
        const from = hourKey(Date.now() - 23 * HOUR);
        const now = Date.now();
        const hrs = this.sql.exec('SELECT hour, data FROM hours WHERE hour >= ? ORDER BY hour', from).toArray()
          .map((r) => { try { return { hour: r.hour, data: JSON.parse(r.data) }; } catch { return { hour: r.hour, data: {} }; } });
        const views = hrs.map((r) => view(r.data));
        const names = Object.fromEntries(Object.entries(CARS).map(([id, c]) => [id, c.short || c.name || id]));
        const total = sumDays(views);
        const t0 = Date.parse(from + ':00:00Z');
        // online demand hour by hour (the hour starts as a UTC hour; the page shows it in Tartu time)
        const hourly = hrs.map((r, i) => [r, views[i]]).filter(([, v]) => v.load).map(([r, v]) => {
          const a = Date.parse(r.hour + ':00:00Z');
          return { at: a, ...loadView(v.load, loadSpan(v.load, a, Math.min(now, a + HOUR))) };
        });
        // visits hour by hour, the 24 h tab's columns (the other tabs have them per day); both cities: Tallinn's part too
        const pl = this.players('h', from, city), drivers = this.topDrivers('drive_hours', 'hour', from);
        const visits = hrs.map((r, i) => ({ at: Date.parse(r.hour + ':00:00Z'), u: pl.per[r.hour] || {}, dn: drivers.per[r.hour] || 0, ...colOf(views[i]), ...parts(r.data) }));
        const body = { days: 1, hours: 24, city, from: from + ':00Z', to: new Date(now).toISOString(), heat: HEAT, total, daily: [], names,
          load: loadView(total.load, loadSpan(total.load, t0, now)), hourly, visits, players: pl.out, drivers: { n: drivers.n, top: drivers.top },
          split: split(hrs.map((r) => r.data), 'h', from, (L) => loadView(L, loadSpan(L, t0, now))), ...heats(hrs.map((r) => r.data)), ...(await this.boards(city)) };
        this.cache.set('h24|' + city, { at: Date.now(), body });
        return answer(body);
      }
      // days=all: every day kept, from the first (the stats began on 20 Nov 2026; Martin 27 Nov: "all time")
      const all = url.searchParams.get('days') === 'all';
      const first = all ? this.sql.exec('SELECT MIN(day) AS d FROM days').one().d : null;
      const days = all && first ? Math.max(1, Math.round((tartuStart(tartuDay()) - tartuStart(first)) / 86400000) + 1)
        : Math.max(1, Math.min(KEEP_DAYS, parseInt(url.searchParams.get('days'), 10) || 30));
      const key = (all ? 'all' : days) + '|' + city;
      const hit = this.cache.get(key);
      if (hit && Date.now() - hit.at < 60000) return answer(hit.body);
      const from = all && first ? first : tartuDay(new Date(Date.now() - (days - 1) * 86400000));
      const rows = this.sql.exec('SELECT day, data FROM days WHERE day >= ? ORDER BY day', from).toArray()
        .map((r) => { try { return { day: r.day, data: JSON.parse(r.data) }; } catch { return { day: r.day, data: {} }; } });
      const now = Date.now();
      const pl = this.players('d', from, city), drivers = this.topDrivers('drive_days', 'day', from);
      const daySpan = (day, L) => { const a = tartuStart(day); return loadSpan(L, a, Math.min(now, a + 86400000)); };
      const views = rows.map((r) => view(r.data));
      const daily = rows.map((r, i) => {
        const v = views[i], lv = loadView(v.load, daySpan(r.day, v.load));
        return { day: r.day, u: pl.per[r.day] || {}, dn: drivers.per[r.day] || 0, ...colOf(v), peak: v.peak || 0, ...parts(r.data), hl: hlOf(r.data, city),
          load: lv && { on: lv.on, onMax: lv.onMax, wait: lv.wait, waitMax: lv.waitMax, tot: lv.tot, totMax: lv.totMax, away: lv.away } };
      });
      const names = Object.fromEntries(Object.entries(CARS).map(([id, c]) => [id, c.short || c.name || id]));
      const total = sumDays(views);
      const span = (L) => loadView(L, loadSpan(L, tartuStart(from), now));
      const body = { days, ...(all ? { all: true } : {}), city, from, to: tartuDay(), heat: HEAT, total, daily, names, load: span(total.load),
        players: pl.out, drivers: { n: drivers.n, top: drivers.top }, split: split(rows.map((r) => r.data), 'd', from, span), ...heats(rows.map((r) => r.data)), ...(await this.boards(city)) };
      this.cache.set(key, { at: Date.now(), body });
      return answer(body);
    }
    return json({ error: 'not found' }, 404);
  }
}
