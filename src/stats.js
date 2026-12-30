// Anonymous game stats (see worker/stats.js for what the server keeps, and /stats for the page).
//
// The game counts a few things as it runs (seconds in the menu and driving, km, cars, laps, where on
// the map, frame rate ...) and sends what changed every five minutes and when the page is hidden or
// closed. Nothing identifies the player: no name, no ID, no cookie. Only on www.linnaring.com, and
// never from the automated test runs; ?stats=1 sends from any address (for trying it locally).
// To count different players (Martin 2026-11-29) the browser keeps one random number and each bundle carries
// only a slot of 4096 and a small rank made from it (`u`), shared with thousands of others: see worker/uniq.js.

import { CITY } from './city.js';
import { SCREEN, IOS_BROWSER, IPHONE, NEW_IPHONE, IOS, onLeave } from './iphone.js';

const HEAT = 250;                // heat map squares, metres (the same as HEAT in worker/stats.js)

const params = new URLSearchParams(location.search);
// (never in stealth mode, ?off=100: see net/stealth.js)
// (and none from a city still hidden behind its key: Riga behind ?riga=1, 24 Dec 2026. But an iPhone's page of it that died leaves its one line, which names neither: `dtx`, 30 Dec 2026)
const counts = params.get('off') !== '100' && (params.get('stats') === '1' || (location.hostname === 'www.linnaring.com' && !navigator.webdriver && params.get('stats') !== '0'));
const on = CITY !== 'riga' && counts;
const EVERY = 300000;

const fresh = () => ({ v: 1, menu: 0, drive: 0, km: 0, car: {}, inp: {}, view: {}, gfx: {}, fps: {}, heat: {}, laps: {}, quit: {}, lapCar: {}, lapTry: {}, smash: {}, misc: {}, trouble: {}, death: {}, dth: {}, frz: {}, frw: {}, hit: {}, hitT: {}, stage: {}, stageCar: {}, runT: {}, runKm: {}, ad: {}, tl: {}, tlCar: {}, wgt: {}, chip: {}, err: [] });
let b = fresh();

// this browser's [slot, rank] for the different players count (worker/uniq.js): from a lasting random number, which
// itself never leaves the browser. Storage blocked: a new number each visit (each counts as a new player).
const uslot = !on ? null : (() => {
  let v = '';
  try { v = localStorage.getItem('kvissuroam.u') || ''; } catch { /* storage blocked */ }
  if (!/^[0-9a-f]{16}$/.test(v)) {
    const a = new Uint32Array(2);
    try { crypto.getRandomValues(a); } catch { a[0] = Math.random() * 2 ** 32; a[1] = Math.random() * 2 ** 32; }
    v = [...a].map((x) => x.toString(16).padStart(8, '0')).join('');
    try { localStorage.setItem('kvissuroam.u', v); } catch { /* storage blocked */ }
  }
  return [parseInt(v.slice(0, 8), 16) >>> 20, Math.min(32, Math.clz32(parseInt(v.slice(8), 16)) + 1)];
})();
// Where this visit came from (Martin 2026-12-01: Cloudflare's own count saw 6 visits in a day of over a thousand):
// the site that linked here, by its name only ('google', 'facebook.com' ...), or 'direct'. A shared link's ?utm_source=
// or ?ref= wins. Arriving through the bare linnaring.com, the referrer it had comes along (index.html, __arrivedRef).
const APPS = { 'com.google.android.gm': 'gmail', 'com.google.android.googlequicksearchbox': 'google', 'org.telegram.messenger': 'telegram', 'com.whatsapp': 'whatsapp', 'com.discord': 'discord', 'com.reddit.frontpage': 'reddit.com' };
function source() {
  const clean = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9.-]/g, '').replace(/^[.-]+/, '').slice(0, 40);
  const tag = clean(params.get('utm_source') || params.get('ref'));
  if (tag) return tag;
  let host = clean(window.__arrivedRef);
  if (!host) {
    try { host = new URL(document.referrer).hostname.toLowerCase(); } catch { return 'direct'; }
  }
  if (APPS[host]) return APPS[host];
  if (/^(com|org)\.facebook\./.test(host) || /^com\.instagram\./.test(host)) return host.includes('instagram') ? 'instagram.com' : 'facebook.com';
  host = host.replace(/^(www\d?|m|l|lm|mobile|out|old|new)\./, '');
  if (!host || /(^|\.)linnaring\.com$|\.workers\.dev$|^localhost$/.test(host)) return 'direct';
  if (/(^|\.)google\.[a-z.]+$/.test(host)) return 'google';
  if (/(^|\.)bing\.com$/.test(host)) return 'bing';
  if (/(^|\.)(fb\.com|facebook\.com|messenger\.com)$/.test(host)) return 'facebook.com';
  if (host === 't.co' || host === 'twitter.com') return 'x.com';
  return clean(host) || 'direct';
}

let chip = '';                   // which kind of graphics chip a computer has (src/chips.js): old, office, newer, other, software; a phone: iph, iphn, ipad, andr
let first = null, sent = 0, loadMs = 0, loaded = false, drove = false, peak = 0, lapCp = -1, dev = '', wallAt = 0, perfAt = 0, driveAt = 0, frzN = 0, hitN = 0, onStage = false, lvl;
const once = new Set();
const errSeen = new Set();

const inc = (o, k, v = 1) => { o[k] = (o[k] || 0) + v; };

function device(isTouch) {
  const ua = navigator.userAgent;
  const os = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? 'iOS'
    : /Android/.test(ua) ? 'Android' : /CrOS/.test(ua) ? 'ChromeOS' : /Windows/.test(ua) ? 'Windows'
    : /Macintosh|Mac OS X/.test(ua) ? 'macOS' : /Linux/.test(ua) ? 'Linux' : 'other';
  const br = /SamsungBrowser/.test(ua) ? 'Samsung' : /Edg\//.test(ua) ? 'Edge' : /OPR\/|Opera/.test(ua) ? 'Opera'
    : /Firefox|FxiOS/.test(ua) ? 'Firefox' : /Chrome|CriOS/.test(ua) ? 'Chrome' : /Safari/.test(ua) ? 'Safari' : 'other';
  const short = Math.min(screen.width, screen.height);
  const dev = !isTouch ? 'desktop' : short >= 600 ? 'tablet' : 'phone';
  const l = (navigator.language || '').slice(0, 2).toLowerCase();
  const lang = ['et', 'en', 'ru', 'fi', 'lv', 'de'].includes(l) ? l : 'other';
  return { dev, os, br, lang };
}

// An iPhone's or iPad's page that died on screen, or whose graphics were taken away there (src/gfxloss.js), in its own words of a second
// before (24 Dec 2026, Martin: "review the start as well, the chrome crashe issues on iPhone 13"; src/main.js deathClue): the screen, the browser,
// the system, the lighter start's step (src/early.js), how much less of the look and how many pages of the game the tab had held in one go, from two on (src/lighter.js; `c`: this one in a
// process of its own, src/iphone.js), where it was (or how many seconds after DRIVE), how many others were online and how many of their kinds of car drawn whole, and what it was building
// (`what`: the page, its graphics, or a page found gone in a new tab, which is as a rule a browser closed by hand)
function deathLine(death, gone) {
  const lost = !!gone && !gone.away, last = lost ? gone.clue : death?.clue, what = lost ? 'card' : death?.doubtful ? 'tab' : 'page';
  if (!last) return '';
  const at = typeof last.at === 'number' ? ['0-5', '5-10', '10-20', '20-40', '40-90', '90+'][[5, 10, 20, 40, 90, Infinity].findIndex((x) => last.at < x)] : last.at === 'garage' && last.g != null ? (last.g < 0 ? 'back' : `garage${last.g < 10 ? 0 : last.g < 60 ? 10 : 60}`) : last.at || '?';
  const v = (/Version\/(\d+)/.exec(navigator.userAgent) || / OS (\d+)_/.exec(navigator.userAgent) || [0, '?'])[1];
  const o = last.o == null ? '?' : last.o < 1 ? '0' : last.o < 5 ? '1-4' : last.o < 15 ? '5-14' : '15+';
  return [SCREEN, IOS_BROWSER, `v${v}`, `e${last.e ?? '?'}${last.l ? `l${last.l}` : ''}${last.n > 1 ? `n${Math.min(9, last.n)}${last.c ? 'c' : ''}` : ''}`, what, at, `o${o}`, `k${Math.min(9, last.k ?? 0)}`, String(last.w || '-').replace(/[^\w -]/g, '').slice(0, 30) || '-'].join('|');
}

const empty = (o) => !first && !o.menu && !o.drive && !o.err.length
  && ['laps', 'smash', 'misc', 'death', 'dth', 'frz', 'frw', 'stage', 'ad', 'tl', 'wgt'].every((k) => !Object.keys(o[k]).length)
  && !(loadMs && !once.has('load')) && !(loaded && !once.has('loaded')) && !(drove && !once.has('drove'));

function send(leaving = false, closing = false) {
  if (window.__turning) return;      // (off to the turned page, which counts this visit: src/turn.js)
  if (!on) return;      // (Rapla's pages counted from its launch, 19 Dec 2026, as Pärnu's from 9 Dec)
  // a lap still running as the page closes was given up
  if (closing && lapCp >= 0) { stats.lap('quit', lapCp); lapCp = -1; }
  if (closing && onStage) { inc(b.stage, 'x:quit'); onStage = false; }
  if (empty(b)) return;
  const out = b;
  b = fresh();
  if (first) { out.first = first; }
  if (loadMs && !once.has('load')) { out.load = loadMs; }
  if (loaded && !once.has('loaded')) out.loaded = true;
  if (drove && !once.has('drove')) out.drove = true;
  if (peak) out.peak = peak;
  out.dev = dev;
  out.u = uslot;
  // Tallinn's bundles are kept apart on the server (worker/stats.js; Martin 1 Dec 2026, "make stats also reflect
  // tallinn"): its lap is Pirita-Kose and its map squares are another map's. Tartu's carry no city, as before.
  if (CITY !== 'tartu') out.city = CITY;      // ('tallinn'; 'parnu', counted since its launch on 9 Dec 2026; 'rapla' since 19 Dec)
  out.km = Math.round(out.km * 100) / 100;
  for (const k of ['menu', 'drive']) out[k] = Math.round(out[k] * 10) / 10;
  for (const k of ['car', 'inp', 'view', 'gfx', 'fps', 'heat', 'hitT', 'runT', 'ad', 'chip']) for (const [kk, v] of Object.entries(out[k])) out[k][kk] = Math.round(v * 10) / 10;
  for (const [kk, v] of Object.entries(out.runKm)) out.runKm[kk] = Math.round(v * 100) / 100;
  const body = JSON.stringify(out);
  sent = performance.now();
  const ok = () => {
    first = null;
    if (out.load) once.add('load');
    if (out.loaded) once.add('loaded');
    if (out.drove) once.add('drove');
  };
  // (keepalive lets the last bundle go out as the page closes)
  try {
    fetch('/api/stats', { method: 'POST', body, keepalive: leaving && body.length < 60000, headers: { 'content-type': 'application/json' } })
      .then((r) => { if (r.ok) ok(); else if (r.status !== 429 && r.status !== 400) putBack(out); }, () => putBack(out));
    if (leaving) ok();     // (the page may be gone before the answer comes)
  } catch { putBack(out); }
}
// a bundle that did not get through goes out with the next one
function putBack(o) {
  for (const k of ['menu', 'drive', 'km']) b[k] += o[k] || 0;
  for (const k of ['car', 'inp', 'view', 'gfx', 'fps', 'heat', 'laps', 'quit', 'lapCar', 'lapTry', 'smash', 'misc', 'trouble', 'death', 'dth', 'frz', 'frw', 'hit', 'hitT', 'stage', 'stageCar', 'runT', 'runKm', 'ad', 'wgt', 'chip', 'tl', 'tlCar']) for (const [kk, v] of Object.entries(o[k] || {})) inc(b[k], kk, v);
  b.err.push(...(o.err || []));
  if (o.mp) b.mp = true;
}

// ---- What a freeze was (Martin 2026-11-24: 41 in 100 phone drivers froze for 1 s or more, and the test
// drives, headless on a fast machine, never see over 0.1 s). For each felt freeze of 1 s or more (up to 8 a
// visit) the bundle's `frz` counts a few plain facts, each as "device:kind:value", so /stats can show what
// most freezes had in common:
//   why  game:build | game:draw | game:other  the game's own frame code took most of the gap (queued building,
//                                             handing the picture to the graphics card, the rest)
//        page:<what>                          the page's thread was busy outside the game's frame: loading
//                                             callbacks, network, garbage collection (Chrome names the caller)
//        paint                                the page's thread was free and still no picture came: the
//                                             graphics card (or the phone itself) held it
//   new  shaders | pictures | none            what the frame before the gap sent to the graphics card first
//   kpc  yes | no                           the browser can build shaders aside and say when they are done
//   gc   yes                                  script memory fell by over 30 MB across the gap (Chrome only)
//   os, mem (GB), lvl (graphics level), on (others online), t (since DRIVE), len, do (free, hotlap, race,
//   stage), kmh, at (the 250 m square)
// The page's thread is watched by a timer every 100 ms that does nothing but note the time: a gap between
// its ticks as long as the freeze means the thread was busy. Nothing of it runs while stats are off.
// And in one line what each one was (`frw`, from 23 Dec 2026; Martin, of the optimizations to pick from: "2", name the
// cause of each long freeze on /stats): "device|system|what|before|length". What: the queue's job or the program or the
// call that took it, in the game's own words (`whatWas`); before: what had happened in the 3 s before it, noted as it
// happens (`mark`: a jump, the graphics level, new programs, another car to the card, back from another window).
const marks = new Map();        // what happened -> when it last did
const words = (v, n) => String(v || '').replace(/[^A-Za-z ,:'-]+/g, ' ').replace(/ +/g, ' ').trim().slice(0, n).trim();      // (no figures: the same cause is one line)
function whatWas(why, f) {
  const card = f.progs > 0 ? `new shaders ${words((f.pnames || '').split(',')[0], 30)}`.trim() : f.sized > 0 ? 'the sharpness changed' : f.tex > 0 ? 'new pictures' : f.car ? "another player's car" : '';
  if (why === 'game:build') return `building: ${words(f.bwhat, 48) || 'unnamed'}`;
  if (why === 'game:draw') return `drawing: ${card || 'nothing new'}`;
  if (why === 'game:other') return f.net > f.js * 0.4 ? 'game code: messages from other players' : 'game code';
  return why === 'page' ? '' : `graphics card: ${card || 'nothing new'}`;
}
if (on) document.addEventListener('visibilitychange', () => { if (!document.hidden) marks.set('back from another window', performance.now()); });

const beat = new Float64Array(64);
let beatI = 0;
if (on) setInterval(() => { beat[beatI++ & 63] = performance.now(); }, 100);
// the longest stretch with no tick between a and b (a and b count as ticks: the frames around the gap)
function beatGap(a, b) {
  const t = [];
  for (const x of beat) if (x > a && x < b) t.push(x);
  t.sort((p, q) => p - q);
  let prev = a, most = 0;
  for (const x of [...t, b]) { most = Math.max(most, x - prev); prev = x; }
  return most;
}
// Chrome 123 and later: the long animation frames and which script call took them (no names of the game's
// own functions survive the build, but the kind of call does: a fetch's answer, a worker's message ...)
// (the observer hears of a long frame a moment after it, so the freeze is written down a second later)
const loaf = [];
let loafObs = null;
const keep = (l) => { for (const e of l) { loaf.push(e); if (loaf.length > 30) loaf.shift(); } };
if (on) try {
  loafObs = new PerformanceObserver((l) => keep(l.getEntries()));
  loafObs.observe({ type: 'long-animation-frame', buffered: false });
} catch { loafObs = null; /* not this browser */ }
function caller(a, b) {
  if (loafObs) keep(loafObs.takeRecords());
  let best = null;
  for (const e of loaf) {
    if (e.startTime + e.duration < a || e.startTime > b) continue;
    for (const sc of e.scripts || []) if (sc.invoker !== 'FrameRequestCallback' && (!best || sc.duration > best.duration)) best = sc;
  }
  if (!best || best.duration < 200) return '?';
  const inv = String(best.invoker || '');
  // (a URL says only "a script file": keep the kind of call)
  const name = /^https?:/.test(inv) ? best.invokerType : inv;
  return String(name || best.invokerType || '?').replace(/[^A-Za-z0-9._:-]/g, '').slice(0, 40) || '?';
}
const bucket = (v, cuts, names) => { for (let i = 0; i < cuts.length; i++) if (v < cuts[i]) return names[i]; return names[cuts.length]; };
function freeze(s, ms) {
  const f = s.fz || {}, from = s.from || 0, now = performance.now();
  const busy = beatGap(from, now);
  let why;
  if (f.js >= ms * 0.5) why = f.build >= f.draw && f.build >= f.js * 0.4 ? 'game:build' : f.draw >= f.js * 0.4 ? 'game:draw' : 'game:other';
  else if (busy >= Math.max(400, ms * 0.5)) why = 'page';
  else why = 'paint';
  const heap = performance.memory?.usedJSHeapSize;
  const os = first?.os || device(true).os;
  const dm = navigator.deviceMemory > 0 ? String(navigator.deviceMemory) : '?';
  const since = driveAt ? (now - driveAt) / 1000 : 0;
  const facts = {
    why,
    new: f.progs > 0 ? 'shaders' : f.tex > 0 ? 'pictures' : 'none',
    kpc: f.kpc ? 'yes' : 'no',
    os, mem: dm, lvl: String(s.gfx ?? '?'),
    on: bucket(s.others || 0, [1, 10, 30], ['0', '1-9', '10-29', '30+']),
    t: bucket(since, [30, 120, 600], ['<30s', '30s-2m', '2-10m', '10m+']),
    len: bucket(ms / 1000, [3, 10], ['1-3s', '3-10s', '10s+']),
    do: s.doing || 'free',
    kmh: bucket(s.kmh || 0, [5, 50], ['<5', '5-50', '50+']),
    at: `${Math.floor(s.x / HEAT)},${Math.floor(s.z / HEAT)}`,
  };
  if (heap && f.heap && f.heap - heap > 30e6) facts.gc = 'yes';
  const before = [...marks].filter(([, t]) => t > from - 3000 && t < now - 1).map(([k]) => k).sort().slice(0, 3).join(', '), was = whatWas(why, f);      // (now: the frame's figures are written over by the next)
  setTimeout(() => {
    const call = why === 'page' ? caller(from, now) : '';
    if (call) facts.why = `page:${call}`;
    inc(b.frw, `${dev || 'other'}|${os}|${was || `page: ${facts.gc ? 'script memory cleared' : words(call, 40) || 'unknown'}`}|${before}|${facts.len}`);
    for (const [k, v] of Object.entries(facts)) inc(b.frz, `${dev || 'other'}:${k}:${v}`);
  }, 1000);
}

// ---- Short hitches while driving (src/hitches.js; Martin 2026-11-25: stutters with 85 to 95 online that the
// frame times on his screen did not show, and that no headless test drive can feel). Each late frame while
// plain driving (up to 60 a visit) counts as "device:kind:value" in the bundle's `hit`:
//   why  build | draw | online | game | card | page:net | page:car | page:sound   what the frame before was busy with
//   new  shaders | pictures | car | none      what that frame sent to the graphics card first
//   aft  level | size | first | shadow | water | sent | none   for a `card` one: what the card had been given in the three frames before
//   len (ms), on (others online), t (since DRIVE or since the car was last put somewhere)
// and `hitT` the seconds of such driving per "device:others online", so /stats can say hitches per 10 minutes
// alone and in a crowd. `hitT`'s "device:uneven" is the part of those seconds with an uneven frame rate (four
// or more of the last 120 frames late: not counted as single hitches since 26 Nov 2026).
const crowd = (n) => bucket(n || 0, [1, 10, 30, 60], ['0', '1-9', '10-29', '30-59', '60+']);
function hitch(h) {
  const d = dev || 'other';
  if (hitN++ >= 60) return;
  stats.chip('h'); stats.chip(`h:${String(h.why).slice(0, 4)}`);
  const facts = {
    why: h.why, new: h.news, on: crowd(h.others),
    len: bucket(h.ms, [50, 100, 250], ['<50', '50-100', '100-250', '250+']),
    t: bucket(h.since, [30, 120, 600], ['<30s', '30s-2m', '2-10m', '10m+']),
  };
  if (h.aft) facts.aft = h.aft;
  for (const [k, v] of Object.entries(facts)) inc(b.hit, `${d}:${k}:${v}`);
}

let fpsT = 0, fpsN = 0;
export const stats = {
  on,
  // a short hitch while driving (src/hitches.js)
  hitch(h) { if (on) try { hitch(h); } catch { /* never in the way of the game */ } },
  // once, at the start: what kind of device this is
  start({ isTouch, lite, software, death, gone = null, kind = '', plain = false, lean = false }) {
    if (!on) {
      const line = counts && IOS ? deathLine(death, gone) : '';
      if (line) fetch('/api/stats', { method: 'POST', body: JSON.stringify({ v: 1, dtx: { [line]: 1 } }), headers: { 'content-type': 'application/json' } }).catch(() => {});
      return;
    }
    let ret = false, crash = '';
    try {
      ret = !!(localStorage.getItem('kvissuroam.name') || localStorage.getItem('kvissuroam.car'));
      // The page was open in this tab and never closed properly: it crashed, and this is the page
      // loading again (a phone out of memory reloads it by itself; after a desktop's "Aw, Snap" the
      // player reloads it). The flag says where the game was then: loading, garage or driving.
      const was = sessionStorage.getItem('kvissuroam.alive');
      crash = was === '1' ? 'drive' : ['load', 'menu', 'drive'].includes(was) ? was : '';
    } catch { /* storage blocked */ }
    let src = 'direct';
    try { src = source(); } catch { /* never in the way */ }
    first = { ...device(isTouch), ret, crash, lite: !!lite, sw: !!software, src };
    dev = first.dev;
    chip = dev !== 'desktop' ? (IPHONE ? (NEW_IPHONE ? 'iphn' : 'iph') : IOS ? 'ipad' : 'andr') : software ? 'software' : kind || 'other';
    this.chip('n'); if (plain) this.chip('plain'); if (lean) this.chip('lean');
    // The graphics crash guard found that the last visit died on screen (src/quality.js): one line of
    // clues, so /stats can tell a phone out of memory from a page killed for something else (Martin
    // 2026-11-24). 'tab': the guard saw it but this tab did not (opened afresh after the death, or after a browser that was only closed: src/quality.js);
    // 'card': not the page but its graphics were taken away, and it loaded itself again (src/gfxloss.js; in with 'tab' until 28 Dec 2026).
    const lost = !!gone && !gone.away;
    if (death) {
      const dm = navigator.deviceMemory > 0 ? String(navigator.deviceMemory) : '?';
      const t = death.s == null ? '?' : death.s < 60 ? '<1' : death.s < 300 ? '1-5' : death.s < 900 ? '5-15' : '15+';
      const h = death.heap == null ? '?' : death.heap < 200 ? '<200' : death.heap < 400 ? '200-400' : death.heap < 700 ? '400-700' : '700+';
      const x = death.tex == null ? '?' : death.tex < 150 ? '<150' : death.tex < 300 ? '150-300' : death.tex < 500 ? '300-500' : '500+';
      // (and on an iPhone or iPad the screen's size and the browser, to tell the older iPhones from the newer and Safari
      // from Chrome: Martin, 19 Dec 2026, src/iphone.js)
      const ios = first.os === 'iOS' ? ['s' + SCREEN, IOS_BROWSER] : [];
      inc(b.death, [first.dev, first.os, `m${dm}`, `L${death.level + 1}`, `c${death.cap + 1}`, lost ? 'card' : crash || 'tab', `t${t}`, `h${h}`, `x${x}`, ...ios].join('|'));
    }
    const line = first.os === 'iOS' ? deathLine(death, gone) : '';
    if (line) inc(b.dth, line);
    this.phase('load');
    addEventListener('error', (e) => this.error(`${e.message || 'error'}${e.filename ? ` @ ${e.filename}:${e.lineno}` : ''}`));
    addEventListener('unhandledrejection', (e) => this.error(`promise: ${e.reason?.message || e.reason}`));
    const closed = () => { try { sessionStorage.removeItem('kvissuroam.alive'); } catch {} };
    addEventListener('pagehide', () => { closed(); send(true, true); });
    onLeave(closed);
    document.addEventListener('visibilitychange', () => { if (document.hidden) send(true); });
    setTimeout(() => send(), 20000);
    setInterval(() => { if (!document.hidden && performance.now() - sent > EVERY - 1000) send(); }, 30000);
  },
  // where the game is, kept in the tab for the crash check above (cleared when the page closes properly)
  phase(p) { if (on) try { sessionStorage.setItem('kvissuroam.alive', p); } catch {} },
  ready() { if (on && !loaded) { loaded = true; loadMs = Math.round(performance.now()); this.phase('menu'); } },
  drive() {
    if (!on) return;
    inc(b.misc, 'drives');
    drove = true;
    driveAt = performance.now();
    this.phase('drive');
  },
  // something went wrong: glLost (the browser took the 3D picture away), frz1 and frz3 (froze 1 or 3 s while driving)
  trouble(k) { if (on) inc(b.trouble, k); },
  // the effect weigh's quiet run behind a computer's loading bar (src/weigh.js, quietWeigh in main.js): for each effect
  // weighed the card's ms with everything on and with it off, and one more weigh, by the system and the rung's fx
  weigh(items, fx) {
    if (!on) return;
    const os = device(false).os;
    for (const r of items) {
      if (r.failed || !(r.base > 0) || !(r.off > 0) || !/^[a-z]{2,10}$/.test(r.id)) continue;
      const k = `${os}|f${fx}|${r.id}`;
      inc(b.wgt, `${k}|on`, Math.round(r.base * 10) / 10); inc(b.wgt, `${k}|off`, Math.round(r.off * 10) / 10); inc(b.wgt, `${k}|n`);
    }
  },
  // The computers by the kind of graphics chip in them (`chip`, from 24 Dec 2026; Martin: "A lot of people have regular work laptops ...
  // check the profile of such regular office laptops"), so /stats can say how the game runs on a 2013 ThinkPad's chip and on a newer Dell's: `n` visits,
  // `plain` those with the lighter page, <a frame rate> and `l<level>` seconds driven, `h` short hitches, `z` freezes of 1 s and more, `w` and `wn` the start
  // weighed on the card (src/startweigh.js: the sum of its ms a megapixel of the plainest frame, and how many), `sv` visits whose browser holds
  // the pictures back to save the battery (src/saver.js). The kind alone, never the chip's name.
  // And the phones (26 Dec 2026, Martin, of an iPhone 13's player: "a bit of stutteriness"; until then one figure stood for all phones): `iph` the
  // iPhones up to the 14, `iphn` the newer (src/iphone.js), `ipad`, `andr` the rest. With `uv` the seconds of an uneven frame rate, `held` those in which AUTO
  // held a steadier, slower one (src/pace.js), `h:<why>` the short hitches by what the page was busy with (the first four letters).
  chip(k, v = 1) { if (on && chip) inc(b.chip, `${chip}|${k}`, v); },
  count(k, n = 1) { if (on) inc(b.misc, k, n); },
  // something that happens as one drives, for a freeze that comes within 3 s of it (`frw` above)
  mark(k) { if (on) marks.set(k, performance.now()); },
  // an advert in the world seen (src/adviews.js), by its id: 'wb:v' a view, 'wb:s' seconds on screen, 'wb:u' the first view of
  // a visit, 'wb:c' a tap that opened its site
  ad(k, n = 1) { if (on) inc(b.ad, k, n); },
  smash(k, n = 1) { if (on && n > 0) inc(b.smash, k, n); },
  // The Toomemägi lap (src/race/race.js onEvent, through main.js). In the bundle's `laps`: start (the lap clock started
  // at the line on Küüni), finish, missed (over the line with a checkpoint missed), off and cut (the lap's rules: off the
  // track; a short cut or the wrong way), jump (the car moved in one go: START or H, the map, the garage), reset
  // (another car, or watching someone), quit (the page closed mid-lap); `lapCar` the finishes per car; `quit` how many
  // checkpoints a lap ended without a finish had passed. From 27 Nov 2026 (Martin: the Majoraadi stage's kind of counts
  // for the lap too): cp1 (a lap reached its first checkpoint) with `lapTry` the same per car (and <car>:f its finishes,
  // so the two start together and a car's finish rate holds over any period), j:<why> beside each jump
  // (home: START, H or the TOOMEMÄGI button; map; garage; other), r (R in a lap: it goes on from the spot) and crash
  // (a hard crash in a lap, +5 s). extra: the car for finish and cp1, else the checkpoints passed.
  lap(k, extra, why) {
    if (!on) return;
    inc(b.laps, k);
    if (k === 'finish' && extra) { inc(b.lapCar, extra); inc(b.lapTry, `${extra}:f`); }
    if (k === 'cp1' && extra) inc(b.lapTry, extra);
    if (k === 'jump' && why) inc(b.laps, `j:${why}`);
    if ((k === 'off' || k === 'cut' || k === 'jump' || k === 'reset' || k === 'quit') && extra != null) inc(b.quit, String(Math.min(6, extra)));
  },
  // The Majoraadi stage (src/race/raadi.js onRun; Martin 2026-11-26, at its launch: "Make sure stats start coming
  // through"). In the bundle's `stage`: line (put on the start line, the lights counting), start (green), finish,
  // x:<why> for a run that ended without a finish (the stage's rules: cut, off, wrong, corner; the player: garage,
  // race, moved (the map, a jump), restart (H or the pill: back on the line), quit (the page closed); lights: left
  // before green), reset (R in a run), crash (a hard crash in a run), and for each finished run its tyres
  // (ty:gravel, ty:road) and penalty seconds in steps (pen:0, pen:1-4, pen:5-9, pen:10+); `stageCar` the finishes
  // per car. The times themselves are on the lap board.
  stage(k, x) {
    if (!on) return;
    try {
      // (back on the line in the middle of a run, H or the pill: that run was given up for a new one)
      if (k === 'line' && onStage) { inc(b.stage, 'x:restart'); onStage = false; }
      if (k === 'line' || k === 'reset' || k === 'crash') { inc(b.stage, k); return; }
      if (k === 'start') { inc(b.stage, 'start'); onStage = true; return; }
      if (k === 'finish') {
        onStage = false;
        inc(b.stage, 'finish');
        if (x?.car) inc(b.stageCar, x.car);
        inc(b.stage, `ty:${x?.ty === 'gravel' ? 'gravel' : 'road'}`);
        const p = x?.pen || 0;
        inc(b.stage, `pen:${p <= 0 ? '0' : p < 5 ? '1-4' : p < 10 ? '5-9' : '10+'}`);
        return;
      }
      if (k === 'cancel') {
        const w = String(x || '');
        const why = !onStage ? 'lights' : /SHORT CUT/.test(w) ? 'cut' : /OFF THE STAGE/.test(w) ? 'off' : /WRONG WAY/.test(w) ? 'wrong'
          : /MISSED A CORNER/.test(w) ? 'corner' : /GARAGE/.test(w) ? 'garage' : /RACE/.test(w) ? 'race' : 'moved';
        onStage = false;
        inc(b.stage, `x:${why}`);
      }
    } catch { /* never in the way of the game */ }
  },
  // Tallinn's two short laps (Martin 1 Dec 2026): the velodrome (src/race/velolap.js) and the TV tower's terrace
  // (src/world/towerlift.js). In the bundle's `tl`: velo:start (a lap clock started on the line), velo:finish,
  // velo:x (a lap cancelled by its rules), velo:pen (a lap given penalty seconds), tower:start, tower:finish; `tlCar`
  // the finishes per "velo:<car>" and "tower:<car>". Pärnu's Audru rallycross the same as rx:... (9 Dec 2026, its launch).
  short(track, k, car) {
    if (!on) return;
    inc(b.tl, `${track}:${k}`);
    if (k === 'finish' && car) inc(b.tlCar, `${track}:${car}`);
  },
  error(msg) {
    if (!on || errSeen.size >= 10) return;
    const m = String(msg).slice(0, 200);
    if (errSeen.has(m)) return;
    if (!errSeen.size) inc(b.trouble, 'err');     // (visits with an error)
    errSeen.add(m);
    b.err.push(m);
  },
  // every frame. s: { mode, dt, raw, felt, car, x, z, kmh, inp, view, gfx, others, lapCp, from, fz, doing, run }
  // (from: when the frame before began; fz: what that frame did, see freeze() above; doing: free, hotlap, race, stage;
  // run: what is on the clock, '' for nothing: stage (a Majoraadi run from green), lap (a Toomemägi lap), race (a lap of
  // an online race), whose seconds and km go into `runT` and `runKm`, from 27 Nov 2026: Martin, "add hours and km driven")
  // (lapCp: checkpoints passed on the running lap, -1 when no lap is running)
  frame(s) {
    if (!on || document.hidden) return;
    lapCp = s.lapCp ?? -1;
    // (the frame's real length: the game's own step is capped, which would undercount slow devices)
    const dt = Math.min(s.raw, 1);
    // A freeze a player feels: one picture took 1 s (3 s) or more while driving, the window in front and
    // nothing else going on (felt: see quietAt in main.js; not the garage, GETTING READY, a map jump, the
    // map or options open). Counted once a visit: the page shows visits that drove with such a freeze.
    // (Until 23 Nov 2026 every frame of 3 s anywhere but the loading screen was counted, as "stall": the
    // garage's first pictures, GETTING READY and other windows in front made most of them.)
    // The game's clock and the wall clock drifting apart over a frame: a computer that slept, not a freeze.
    const wall = Date.now(), now = performance.now(), drift = Math.abs((wall - wallAt) - (now - perfAt));
    wallAt = wall; perfAt = now;
    if (s.felt && s.raw >= 1 && s.raw < 60 && drift < 500) {
      for (const [k, t] of [['frz1', 1], ['frz3', 3]]) if (s.raw >= t && !once.has(k)) { once.add(k); inc(b.trouble, k); }
      this.chip('z');
      if (frzN < 8) { frzN++; try { freeze(s, s.raw * 1000); } catch { /* never in the way of the game */ } }
    }
    if (s.fz) {
      if (s.fz.progs > 0) marks.set('new shaders', s.from);
      if (s.fz.tex > 3) marks.set('new pictures', s.from);
      if (s.fz.car) marks.set("another player's car to the card", s.from);
      if (s.gfx !== lvl) { if (lvl !== undefined) marks.set(s.gfx > lvl ? 'graphics level up' : 'graphics level down', now); lvl = s.gfx; }
    }
    if (s.mode === 'menu') { b.menu += dt; return; }
    if (s.mode !== 'drive') return;
    b.drive += dt;
    if (s.felt && s.raw < 1) inc(b.hitT, `${dev || 'other'}:${crowd(s.others)}`, dt);
    if (s.felt && s.raw < 1 && s.uneven) inc(b.hitT, `${dev || 'other'}:uneven`, dt);
    inc(b.car, s.car, dt);
    inc(b.inp, s.inp, dt);
    inc(b.view, s.view, dt);
    inc(b.gfx, String(s.gfx), dt);
    inc(b.heat, `${Math.floor(s.x / HEAT)},${Math.floor(s.z / HEAT)}`, dt);
    b.km += s.kmh / 3600 * dt;
    if (s.run) { inc(b.runT, s.run, dt); inc(b.runKm, s.run, s.kmh / 3600 * dt); }
    for (const v of [100, 150, 200, 250]) if (s.kmh >= v && !once.has(`v${v}`)) { once.add(`v${v}`); inc(b.misc, `speed${v}`); }
    if (s.others > 0) {
      b.mp = true;          // (this bundle drove with others online: the different players online)
      peak = Math.max(peak, s.others + 1);
      if (!once.has('mp')) { once.add('mp'); inc(b.misc, 'mp'); }
    }
    // frame rate, judged a second at a time
    fpsT += dt; fpsN++;
    if (fpsT >= 1) {
      const f = fpsN / fpsT;
      const step = f < 20 ? '<20' : f < 30 ? '20-30' : f < 45 ? '30-45' : f < 58 ? '45-60' : '60+';
      inc(b.fps, step, fpsT);
      if (chip) { this.chip(step, fpsT); this.chip(`l${s.gfx}`, fpsT); if (s.felt && s.uneven) this.chip('uv', fpsT); if (s.held) this.chip('held', fpsT); }
      fpsT = 0; fpsN = 0;
    }
  },
};
