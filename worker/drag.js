// The drag strip at Ülenurme (src/race/drag.js; tried out behind ?drag=1 from 27 Nov 2026): its two lanes, shared.
//
// A driver who pulls into a lane's box on the strip says so ('in'), and leaves it again ('out', also at the end
// of a run). Any number of races go on at once on the same two lanes (Martin 2 Dec 2026, "shared lanes, faded pairs"):
// each is a pair of lanes of its own, and each page draws the cars of the other pairs see-through. A driver who says
// 'in' joins the pair that has waited longest for somebody in that lane (a driver alone on the other line, not on a
// run, not kept for anyone), or starts a new pair (PAIRS_MAX at most). Everyone is told the pairs ('lanes', p), so the
// tree's pre-stage and stage lamps show. When both lanes of a pair are held and neither is on a run, its race of two
// starts by itself: 'go' with the moment of green on the server's clock (a little ahead, so that both pages have it
// before the first amber), told to everyone, so that whoever is near sees the tree run.
// A driver alone in their pair may PRACTICE: 'solo' with their own green, passed on the same way; a driver who pulls in
// meanwhile starts a pair of their own.
// Each runner sends their run's figures at its end ('end'), passed on to all as 'res': each page judges the race
// from the two runs (the first over the line, each by their own reaction and run; a red light loses).
// While the tree and the run are on, each sends its place on the strip about 30 times a second ('dp'), passed on
// at once to the other driver of the pair only (feed): their car is drawn where it is on the other screen, not 0.1 s late
// as the ordinary positions are. That stream has its own allowance and does not count against the socket's.
// Who holds a lane (and its run) is also written on that driver's socket (dl, dq: the pair, dr, da, dg, do, dw in its
// attachment), so a lobby woken from hibernation with its pages still connected has its pairs back; after a restart
// (every socket gone) the pages say 'in' again when they are on a line (on 'welcome').
// After a race of two either driver may ask the other for a rematch ('re'): passed on to that driver only, and only
// when they were the asker's last opponent here, at most one a few seconds; 'reno' takes their no back the same way.
// (The asker is back on their line by then; the other's yes is them pulling into their lane, and the race starts as any.)
// The other lane of the asker's pair is kept for the asked driver meanwhile (`wait`: until when), so nobody else pulls
// in opposite the asker before them.
// A challenge (Martin 2 Dec 2026: "add the challenge some player to a drag option"): 'ch' from the online list to one
// driver anywhere on the map, passed on to them only ('ch'); 'chok' their yes, 'chno' their no (or their page's own,
// when they are busy), 'chx' the asker taking it back. On a yes both lanes of a pair are kept for the two (a pair either
// already holds alone stays theirs, else a new one), both are told their lane ('chgo') and their pages put them on its
// line from wherever they are; the race of two starts as any, once both have said 'in'. Either on a run: 'chno' with
// why 'busy'; PAIRS_MAX pairs already: why 'strip' (full) to both, nobody moved. Only pages that can drive the strip say so in their hello (`dg`, kept on the socket as `dc`: `dg` there is a lane's green).
// Where each driver's car was on their run (seen, from the positions every page sends ten times a second; a page on
// the strip sends them when alone online too): a run's figures are held against it (src/race/dragrules.js seenRun,
// 2 Dec 2026, Martin: "find cheat/hacking ways of drag"). A car out of the stage beam before green is a red light
// whatever its page says, a run not seen at the quarter mile did not finish, one seen out of its lane fouled: the
// race of two's figures go on to the pages with that put right, and such a run, one not seen at all, or one faster
// than its car can go, does not go on the board.
// A clean quarter mile, practice or race, goes on the drag strip's board (the lobby's laps table, track 'drag'; Martin
// 27 Nov 2026) when it is a run this desk started for that socket, the server's own clock has run at least its
// R/T + ET since its green, and the car could have done it (src/race/dragrules.js).
// Every race of two and every practice that got to its figures is kept in the strip's history (Martin 2 Dec 2026: "see
// history of last drag races in some expandable form in the game view, like race results, and under drag lap times"):
// once both runs are in (or the race is given up: a driver gone, RUN_MAX), the server judges it as the pages do
// (dragWinner) and the lobby keeps it (worker/index.js dragHist, GET /api/draghist) and tells everyone ('hist').
// a race of two: green this long after both are in (+ up to RAND_MS), the first amber 1.5 s before it; was 2.6 s until 28 Nov,
// when the pages began to hold the start a few seconds over both cars first (src/race/drag.js HOLD_S)
const LEAD_MS = 7000;
const RAND_MS = 900;
const SOLO_MIN = 400, SOLO_MAX = 6000;     // a practice's green: this soon and no later
const FEED_MAX = 45;            // place messages a second a socket may send (it sends 30)
const CLOCK_SLACK = 1500;       // a run's figures may come this much before its R/T + ET after green has passed here (the page's estimate of this clock)
const CLOCK_OVER = 6500;        // ... and no later than this after it: a run's clock follows real time once it is 2 s behind (src/race/drag.js SLOW_FREE, 3 Dec 2026), and 1.5 s for the way here, and 3 s for the room standing still meanwhile (Ott's 11.767 refused 'clock' through one, 3 Dec 2026); a page in slow motion took a minute over a run it called 11.5 s
const TIME_MAX = 120000;        // and no later than this after green
// a lane on a run longer than this is freed (a page gone quiet): not before its figures could still come, since a page
// under 20 frames a second drives in slow motion (a quarter mile of 18 s took 87 s on a test machine, 27 Nov 2026,
// and its lane had been freed at 60 s with the run, so the time never reached the board)
const RUN_MAX = TIME_MAX + SOLO_MAX + 2000;
const RE_GAP = 4000;            // ms between one driver's rematch questions
const RE_KEEP = 32000;          // a lane kept for the one asked for a rematch this long (the question stands 30 s on the page)
const CH_GAP = 3000;            // ms between one driver's challenges
const CH_MAX = 32000;           // a challenge stands this long (30 s on the pages)
const CH_KEEP = 60000;          // the lanes kept for an accepted challenge's two drivers this long, while they get there
// A challenge to a driver in the other city (Martin 2 Dec 2026: "also show tallinn ones, because tallinn does not have
// the drag strip and they might want to drag still"): asked by name through that city's room (Lobby.dragCall), the
// page's own key `k` its name on both sides ('x:' + k as the id the pages see); on a yes their page comes over to this
// city and says 'chin' with k on its new connection, and the race of two starts as a challenge's does.
const AWAY_ASK = 32000;         // the question stands this long in the other city
const AWAY_COME = 150000;       // and a yes this long for its page to come over (a new page, the map to load)
const AWAY_K = /^[a-z0-9]{8,16}$/;
// A yes whose asker is on a run just then (Martin 28 Dec 2026: challenged from Malmi, said yes in Tartu, "went there and was not
// placed with the person. when i clicked wait for others, i was put together with the inital requestor": the asker, waiting on
// the line meanwhile, had been paired with somebody who pulled in). Nobody else is put with an asker any more once their
// challenge is taken, and where they are on a run all the same (one of their own, one begun before the yes) the two race next:
const DUE_KEEP = 150000;        // the race of the two stands this long (a run holds a lane RUN_MAX at most)
const DUE_REST = 5000;          // begins this long after the run is over: its figures are read first (at once for one back on the line)
const DUE_JUDGE = 15000;        // and this long after our own at most where the other lane's figures do not come
const DUE_GONE = 8000;          // a driver of it with no connection for this long is gone (a page is back within a few seconds)
const AWAY_MAX = 20000;         // a lane held while its car is this long away from its line (a page left, a socket kept open) is freed
const PTS_MAX = 1500 * 3;       // places of a run kept (150 s at ten a second)
// races on the strip at once, waiting pairs and pairs kept for a rematch or a challenge counted (each 'lanes' message
// lists them all, to everyone): 16 until 2 Dec 2026, when 30 racers in and out of races (tools/drag-crowd-test.mjs)
// found it full 13 times in a minute, as lone waiters and kept pairs take one each
export const PAIRS_MAX = 50;
const DONE_POOL = 60000;       // a driver whose run ended this recently is still in the drag group on /stats (pool)
const SWAP_KEEP = 15000;
// the garage from a race of two's start procedure (src/race/drag.js garage) is taken until this long before its green;
// later the race is on, and leaving it is leaving the run
const HOLD_LATE = 150;
const GARAGE_KEEP = 180000;     // a lane kept for one gone into the garage from the line (src/race/drag.js garage)        // a lane kept opposite one's last opponent while one's page moves over to it
// Cheats closed 2 Dec 2026 (Martin: "continue on hacking and cheat cases"; tools/drag-cheat-test.mjs):
// a room restarted (a deploy: every socket closed, the pairs and the runs forgotten) in the middle of a race: its two
// pages say 'back' with their run when they are welcomed again, this long after the room began at most (Martin 3 Dec
// 2026: TurboHedgehog's car vanished just before the finish, his figures never came and the race was in no history;
// the room had restarted for #1404 halfway down the strip)
const BACK_MS = 60000;
const OFF_MS = 5000;            // a race of two may be called off ('off': its page was on a practice run) only this soon after it was paired, well before its green
const IP_LANES = 8;             // lanes held from one address at once (a household, a LAN party): fifty bare sockets from two addresses filled the strip
const TOT_EPS = 0.0025;         // a run's total is its R/T + ET, to the rounding of the three figures
const LINE_D = [-9, 1.5];       // where a car's middle may first be heard on a run (its nose on the line: the longest car's middle 6 m back), m down the strip
// a place sent to the other driver of a race of two (feed): [d, w, v, acc, the server's clock, red, yaw] inside these
const FEED_LIM = [[-60, 1600], [-40, 40], [-30, 160], [-20, 20], null, [0, 1], [-3.2, 3.2]];
// figures the server does not believe: in a race of two such a run did not finish (it won on the pages before, with the history saying otherwise)
const NOT_BELIEVED = new Set(['clock', 'figures', 'et', 'trap', 'rt', 'splits', 'unseen', 'fast', 'start', 'total']);

import { dragRefused, dragWinner, DRAG_NO_CARS, dragStripOf, seenRun, stripDW, SEEN_MIN } from '../src/race/dragrules.js';

const INPS = ['kb', 'pad', 'wheel', 'touch'];
// the car a driver is on the strip in: the one the room took, or one it still hides that the page drives (`hc`, worker/
// index.js hiddenCar: a car's release, the new page served minutes before the room restarts on the new code; 8 Dec 2026,
// Martin's Murciélago run of 11.572 at 197 km/h, the race's winner, refused as too quick for the 190E the room had
// put him in, and the race shown as NO WINNER). Its run is judged by that car's own limits; it goes on no board.
const rides = (a) => (a && (a.hc || a.car)) || '';

export class DragDesk {
  constructor(lobby) {
    this.lobby = lobby;
    // the races on the strip: each a pair of lanes, [left's holder, right's], an entry { id, name, ws, run, at, go, opp, kept,
    // wait } or null (Martin 2 Dec 2026, "shared lanes, faded pairs": any number of pairs at once on the same two lanes)
    this.pairs = [];            // { q, l: [entry|null, entry|null] }
    this.q = 1;
    this.n = 0;
    this.rate = new WeakMap();
    this.last = new Map();      // id: the id of the last driver they raced, and when they last asked for a rematch { opp, re }
    this.ch = new Map();        // asker's id: their challenge standing { to, at }
    this.chAt = new Map();      // id: when they last challenged
    this.fin = new Map();       // id: the run they last ended or left (its figures are taken once, and not after leaving it)
    this.open = new Map();      // run: its history entry until its runs are in { at, k: 'd' race / 'p' practice, l: [slot, slot] }
    this.due = [];              // races of two still to come, one of the two on a run: { a, b (ids), an, bn (names), end, ran (who was on a run), ... } settle()
    this.offs = new Map();      // the key of a challenge taken and then called off by its asker: { name, why }, for the one who comes over all the same
    this.lost = new Map();      // id: a taken challenge (xa) of an asker whose connection went, for when their page is back
    this.born = Date.now();     // (a run told 'back' only this soon after: see BACK_MS)
    // (a challenge across the cities is kept on the sockets, as the room may restart while the other city's driver
    // makes up their mind or loads this city: xa on the asker's { k, name, at, ok }, xc on the one asked { k, at })
    // (woken from hibernation: the pairs as their sockets hold them, dq the pair, dl its lane)
    const byQ = new Map();
    for (const ws of lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { /* closing */ }
      if (!a?.id || a.x || (a.dl !== 1 && a.dl !== 2) || this.find(a.id)) continue;
      const q = a.dq || 0;
      let p = byQ.get(q);
      if (!p) { p = { q, l: [null, null] }; byQ.set(q, p); this.pairs.push(p); }
      if (p.l[a.dl - 1]) continue;
      p.l[a.dl - 1] = { id: a.id, name: a.name, ip: a.ip, ws, run: a.dr || '', at: a.da || Date.now(), go: a.dg || 0, opp: a.do || '', wait: a.dw || 0, ...(a.dk ? { gar: 1 } : {}), ...(a.ds ? { s: 1 } : {}) };
      this.q = Math.max(this.q, q + 1);
    }
  }
  // the strip of this room's city: Ülenurme's quarter mile, or Malmi's eighth in Helsinki's (src/race/dragrules.js, 26 Dec 2026)
  get strip() { return dragStripOf(this.lobby.city); }
  // one driver's place on the strip: { p: their pair, k: their lane, e: their entry }, or null
  find(id) {
    for (const p of this.pairs) for (let k = 0; k < 2; k++) if (p.l[k]?.id === id) return { p, k, e: p.l[k] };
    return null;
  }
  // a pair's holder written on their socket (dl: lane + 1, dq: the pair; nothing when they hold none)
  mark(ws) {
    if (!ws) return;
    try {
      const a = ws.deserializeAttachment();
      if (!a?.id) return;
      delete a.dl; delete a.dq; delete a.dr; delete a.da; delete a.dg; delete a.do; delete a.dw; delete a.dk; delete a.ds;
      const f = this.find(a.id);
      const l = f?.e;
      if (l && l.ws === ws) { a.dl = f.k + 1; a.dq = f.p.q; if (l.run) { a.dr = l.run; a.da = l.at; a.dg = l.go; } if (l.opp) a.do = l.opp; if (l.wait) { a.dw = l.wait; if (l.gar) a.dk = 1; } if (l.s) a.ds = 1; }
      ws.serializeAttachment(a);
    } catch { /* closing */ }
  }
  // a new pair, or null when there are PAIRS_MAX already
  make() {
    if (this.pairs.length >= PAIRS_MAX) return null;
    const p = { q: this.q++, l: [null, null] };
    this.pairs.push(p);
    return p;
  }
  // true for a driver whose opponent is on their way over from another city, or whose race with somebody is still to come (due):
  // nobody else is put opposite them, unless they ask for it themselves (RACE on a driver waiting)
  promised(e, now = Date.now()) {
    if (!e) return false;
    if (this.dueOf(e.id)) return true;
    try { const xa = e.ws?.deserializeAttachment()?.xa; return !!xa?.ok && now - xa.at < AWAY_COME; } catch { return false; }
  }
  dueOf(id) { return this.due.find((d) => d.a === id || d.b === id) || null; }
  // pairs with nobody in them go
  tidy() { this.pairs = this.pairs.filter((p) => p.l[0] || p.l[1]); }
  // a run's history entry begins (l: the lanes' holders, null for an empty lane)
  begin(run, now, k, l) {
    if (this.open.size > 50) this.open.clear();
    const car = (x) => { try { return rides(x.ws?.deserializeAttachment()); } catch { return ''; } };
    this.open.set(run, { at: now, k, l: l.map((x) => x && { id: x.id, name: x.name || '', car: car(x), r: null }) });
  }
  // its runs are in, or never will be: judged and kept
  close(run) {
    const h = this.open.get(run);
    if (!h) return;
    this.open.delete(run);
    const slots = h.l.filter(Boolean);
    // (every race of two and every practice started, for /stats: how each run ended, with no time kept beside a name)
    this.stat({ k: h.k === 'd' ? 'race' : 'prac', l: slots.map((s) => {
      const r = s.r;
      const o = { name: s.name, car: s.car, inp: s.inp || null, gone: r ? 0 : 1, red: r?.red ? 1 : 0, foul: r?.foul ? 1 : 0, dnf: !r || r.dnf ? 1 : 0, nc: s.nc ? 1 : 0 };
      for (const k of ['rt', 'et', 'vq']) o[k] = r && Number.isFinite(r[k]) ? r[k] : null;
      return o;
    }) });
    // (when each of them last ended a run (any run, given up too), on their socket for /stats' online list: Martin 4 Dec 2026, those drag
    // racing or done with a run under a minute ago are one drag group there, see pool())
    const t = Date.now();
    for (const s of slots) { const k = this.sock(s.id); if (k) { k.a.dd = t; try { k.ws.serializeAttachment(k.a); } catch { /* closing */ } } }
    // (a practice that never got to its figures, or did not finish, is no history: driven off, no start)
    if (h.k === 'p' && (!slots[0]?.r || slots[0].r.dnf)) return;
    const res = (s) => s.r || { dnf: 1 };
    const out = h.l.map((s) => {
      if (!s) return null;
      const r = res(s), nc = s.nc ? 1 : 0;
      const o = { name: s.name, car: s.car, inp: s.inp || null, red: r.red ? 1 : 0, foul: r.foul ? 1 : 0, dnf: r.dnf ? 1 : 0, nc };
      // (figures the server did not believe are not shown: the run counts as not finished)
      for (const k of ['rt', 'et', 'vq', 'tot']) o[k] = !nc && Number.isFinite(r[k]) ? r[k] : null;
      if (nc) o.dnf = 1;
      return o;
    });
    if (h.k === 'd' && out[0] && out[1]) {
      const w = dragWinner(out[0], out[1]);
      out[0].win = w > 0 ? 1 : 0; out[1].win = w < 0 ? 1 : 0;
      const won = out[w > 0 ? 0 : 1];
      if (w) this.stat({ k: 'win', car: won.car, red: out[w > 0 ? 1 : 0].red ? 1 : 0 });
    } else for (const o of out) if (o) o.win = !o.red && !o.foul && !o.dnf ? 1 : 0;
    // (each driver of it gets a key to send its action replay with, Martin 3 Dec 2026: the first one sent is kept for
    // the replay button on LAST DRAG RACES, worker/index.js dragReplayTake)
    // (a run with no finish too: what happened in it is worth a look, and the other lane's page has both cars)
    const drivers = h.l.filter(Boolean);
    const keys = drivers.map(() => crypto.randomUUID());
    const id = this.lobby.dragHist?.({ at: new Date(h.at).toISOString(), k: h.k, l: out }, keys);
    if (id) drivers.forEach((s, i) => this.to(s.id, { t: 'drag', op: 'rpk', run, id, k: keys[i] }));
  }
  // (w: kept for a driver on their way, after a challenge or a rematch question; s: theirs alone, for a PRACTICE RUN picked in the
  // start place at Malmi, so nobody is paired with them: Martin 26 Dec 2026; and for one whose opponent is
  // on their way, promised(), with u: 1)
  view() {
    const v = (l) => l && { id: l.id, name: l.name, run: l.run ? 1 : 0, ...(l.wait ? { w: 1, ...(l.gar ? { g: 1 } : {}) } : {}), ...(l.s ? { s: 1 } : !l.run && !l.wait && this.promised(l) ? { s: 1, u: 1 } : {}) };
    return { t: 'drag', op: 'lanes', p: this.pairs.map((p) => p.l.map(v)) };
  }
  tell() { this.match(Date.now()); this.lobby.broadcast(this.view()); }
  // two drivers alone in opposite lanes of two pairs (one's kept opponent never came, one's left): into one pair, the
  // one who waited longer staying, and their race starts
  match(now) {
    const free = new Set();     // (those who wait for whoever comes)
    for (const p of this.pairs) for (const e of p.l) if (e && !e.run && !e.wait && !e.s && !this.promised(e, now)) free.add(e);
    const lone = (p, k) => { const e = p.l[k]; return e && !p.l[1 - k] && free.has(e) ? e : null; };
    for (let i = 0; i < this.pairs.length; i++) {
      for (let j = i + 1; j < this.pairs.length; j++) {
        const P = this.pairs[i], Q = this.pairs[j];
        for (let k = 0; k < 2; k++) {
          const a = lone(P, k), b = lone(Q, 1 - k);
          if (!a || !b || a.id === b.id || a.avoid === b.id || b.avoid === a.id) continue;
          // (the newer one moves)
          const [to, from, kf] = a.at <= b.at ? [P, Q, 1 - k] : [Q, P, k];
          const e = from.l[kf];
          from.l[kf] = null; to.l[kf] = e;
          this.mark(e.ws);
          this.pair(to, now);
          this.tidy();
          return this.match(now);
        }
        // (both on the same line: at Malmi, where whoever waits is to be raced by whoever waits, the newer one is moved to the other)
        for (let k = 0; k < 2 && this.strip.any; k++) {
          const a = lone(P, k), b = lone(Q, k);
          if (!a || !b || a.id === b.id || a.avoid === b.id || b.avoid === a.id) continue;
          const [to, from] = a.at <= b.at ? [P, Q] : [Q, P];
          this.across(to, k, from.l[k], now);
          from.l[k] = null;
          this.tidy();
          return this.match(now);
        }
      }
    }
  }
  // a driver e moved over to the lane opposite the one waiting in lane k of pair p: that lane kept for them, their page told to move
  across(p, k, e, now) {
    p.l[1 - k] = { ...e, wait: now + SWAP_KEEP };
    this.mark(e.ws);
    this.swap(e.ws, 1 - k, p.l[k]);
  }
  sendTo(ws) { if (this.pairs.length) this.send(ws, this.view()); }
  // lanes on a run for too long are freed, and lanes kept for a driver who did not come
  sweep(now) {
    let changed = false;
    for (const p of this.pairs) {
      // (an opponent from another city who never came: the asker is anybody's again)
      for (const l of p.l) { const xa = l && this.xaOf(l); if (xa?.ok && now - xa.at >= AWAY_COME) { this.setA(l.ws, 'xa', null); changed = true; } }
      for (let k = 0; k < 2; k++) { const l = p.l[k]; if ((l?.run && now - l.at > RUN_MAX) || (l?.wait && now > l.wait)) { p.l[k] = null; this.mark(l.ws); changed = true; } }
    }
    if (changed) this.tidy();
    for (const [run, h] of this.open) if (now - h.at > RUN_MAX) this.close(run);
    if (this.due.length) changed = this.settle(now) || changed;
    return changed;
  }
  xaOf(e) { try { return e.ws?.deserializeAttachment()?.xa || null; } catch { return null; } }
  // A and B race next: one of them is on a run (or has only just ended one). Both told, `on` to the one who waits for the
  // other's run. False when either has such a race with somebody else already.
  owe(A, B, now) {
    const was = this.dueOf(A.a.id) || this.dueOf(B.a.id);
    if (was && !((was.a === A.a.id && was.b === B.a.id) || (was.a === B.a.id && was.b === A.a.id))) return false;
    if (!was) this.due.push({ a: A.a.id, b: B.a.id, an: A.a.name, bn: B.a.name, end: now + DUE_KEEP, ran: [A, B].filter((x) => this.running(x.a.id)).map((x) => x.a.id), free: 0, in: 0, miss: 0 });
    for (const [x, y] of [[A, B], [B, A]]) this.send(x.ws, { t: 'drag', op: 'chnext', id: y.a.id, name: y.a.name, ...(this.running(y.a.id) ? { on: 1 } : {}) });
    return true;
  }
  // such a race called off: the driver(s) other than `by` told why
  undo(d, by, why) {
    this.due = this.due.filter((x) => x !== d);
    for (const [x, y, nm] of [[d.a, d.b, d.bn], [d.b, d.a, d.an]]) if (x !== by) this.to(x, { t: 'drag', op: 'chno', id: y, name: nm, why });
  }
  // the races still to come whose drivers are free now: begun; those with a driver gone, or that stood too long: off
  settle(now) {
    let changed = false;
    for (const d of [...this.due]) {
      const A = this.sock(d.a), B = this.sock(d.b);
      if (!A || !B) {
        d.miss ||= now;
        if (now - d.miss > DUE_GONE) { this.undo(d, A ? d.b : d.a, 'gone'); changed = true; }
        continue;
      }
      d.miss = 0;
      if (now > d.end) { this.undo(d, '', 'busy'); changed = true; continue; }
      if (this.running(d.a) || this.running(d.b)) { d.free = d.in = 0; continue; }
      d.free ||= now;
      const open = [...this.open.values()].some((h) => h.l.some((s) => s && (s.id === d.a || s.id === d.b)));
      if (!open || now - d.free > DUE_JUDGE) d.in ||= now;
      // (back on a line already: they have seen what they wanted of it)
      const back = d.ran.length && d.ran.every((id) => { const f = this.find(id); return f && !f.e.wait; });
      if (!d.in || (now - d.in < DUE_REST && !back)) continue;
      this.due = this.due.filter((x) => x !== d);
      this.start(A, B, now);
      changed = true;
    }
    return changed;
  }
  // lane k of pair p kept for a driver on their way (a challenge's yes, a rematch question); false when it cannot be
  keep(p, k, s, until) {
    const l = p.l[k];
    if (l?.id === s.a.id) { if (l.wait) l.wait = Math.max(l.wait, until); return true; }
    if (l) return false;
    const f = this.find(s.a.id);
    if (f?.e.run) return false;
    if (f) { f.p.l[f.k] = null; this.tidy(); }
    p.l[k] = { id: s.a.id, name: s.a.name, ip: s.a.ip, ws: s.ws, run: '', at: Date.now(), go: 0, opp: '', wait: until };
    this.mark(s.ws);
    return true;
  }
  // one driver's socket and attachment by their id (not a ghost's)
  sock(id) {
    for (const ws of this.lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { continue; }
      if (a?.id === id && !a.ghost && !a.x) return { ws, a };
    }
    return null;
  }
  // which drag group a player online is in, for /stats' online list (Martin 4 Dec 2026: "show if they are draging or
  // finished draging until a minute ago to the same one drag pool"): 'race' on a race of two, 'prac' on a practice run,
  // 'line' on a line (or a lane kept for them while they are out driving to it), 'done' a run ended under DONE_POOL ago;
  // null for the rest (a lane kept while they sit in the garage is not drag racing)
  pool(a, now = Date.now()) {
    const f = a?.id && this.find(a.id);
    if (f && f.e.run) return f.e.run[0] === 'd' ? 'race' : 'prac';
    if (f && (!f.e.wait || a.drv)) return 'line';
    return a?.dd && now - a.dd < DONE_POOL ? 'done' : null;
  }
  // true while a driver is on a run (tree or strip)
  running(id) { return !!this.find(id)?.e.run; }
  // the pair for a race of a and b and its lanes: [pair, a's lane]. A pair either already holds alone (not on a run, the
  // other lane free or the other's) stays theirs; else a new one. null when there is no room for one more pair.
  plan(a, b) {
    for (const [x, y, flip] of [[a, b, false], [b, a, true]]) {
      const f = this.find(x);
      if (!f || f.e.run) continue;
      const o = f.p.l[1 - f.k];
      if (!o || o.id === y) return [f.p, flip ? 1 - f.k : f.k];
    }
    const p = this.make();
    return p && [p, 0];
  }
  // a challenge answered yes (or two drivers challenging each other): both lanes kept for the two and both told theirs
  start(A, B, now) {
    for (const x of [A, B]) this.ch.delete(x.a.id);
    const busy = [A, B].find((x) => this.running(x.a.id));
    if (busy && this.owe(A, B, now)) { this.tell(); return; }
    this.due = this.due.filter((d) => d.a !== A.a.id && d.a !== B.a.id && d.b !== A.a.id && d.b !== B.a.id);
    const pl = !busy && this.plan(A.a.id, B.a.id);
    if (!pl) {
      for (const [x, y] of [[A, B], [B, A]]) this.send(x.ws, { t: 'drag', op: 'chno', id: y.a.id, name: y.a.name, why: busy ? 'busy' : 'strip' });
      this.tidy();
      return;
    }
    // (other challenges to or from either of the two are off: they are racing)
    for (const [asker, c] of [...this.ch]) {
      if (c.to === A.a.id || c.to === B.a.id) { this.ch.delete(asker); this.to(asker, { t: 'drag', op: 'chno', id: c.to, why: 'busy' }); }
    }
    const [p, ka] = pl;
    // (each out of any other pair first: one place on the strip a driver)
    for (const [x, k] of [[A, ka], [B, 1 - ka]]) {
      const f = this.find(x.a.id);
      if (f && (f.p !== p || f.k !== k)) { f.p.l[f.k] = null; this.mark(f.e.ws); }
    }
    this.keep(p, ka, A, now + CH_KEEP); this.keep(p, 1 - ka, B, now + CH_KEEP);
    // (a race of two from here, whatever either had picked in the start place: a PRACTICE RUN not begun yet stayed `s`, and the
    // two stood opposite one another with no race. `ch`: the lane is kept for a challenge, see 'out')
    for (const e of p.l) if (e) { e.s = 0; e.ch = 1; this.mark(e.ws); }
    this.tidy();
    this.stat({ k: 'ask', a: 'chgo' });
    this.send(A.ws, { t: 'drag', op: 'chgo', id: B.a.id, name: B.a.name, l: ka });
    this.send(B.ws, { t: 'drag', op: 'chgo', id: A.a.id, name: A.a.name, l: 1 - ka });
    this.tell();
  }
  send(ws, m) { try { ws.send(JSON.stringify(m)); } catch { /* closing */ } }
  // a count for /stats (Martin 3 Dec 2026, "add drag race stats"): the lobby passes it on to worker/stats.js addDrag,
  // never waited for, so a slow or failing stats object never holds the strip up
  stat(e) { try { this.lobby.dragStat?.({ v: 1, ...e }); } catch { /* stats are never worth a run */ } }
  out(id) {
    const f = this.find(id);
    if (!f) return false;
    f.p.l[f.k] = null;
    this.mark(f.e.ws);
    this.tidy();
    return true;
  }
  // a challenge's lane given up before its driver stood on it: the other one, on their line or on the way to it, told
  stoodUp(me, why) {
    const f = this.find(me.id), o = f?.e.ch && f.e.wait ? f.p.l[1 - f.k] : null;
    if (o && !o.run) this.to(o.id, { t: 'drag', op: 'chno', id: me.id, name: me.name, why });
  }
  // our last opponent (and we theirs: nobody else raced since), on a line alone, idle, not kept for anyone: { p, k, e }
  partner(id) {
    const o = this.last.get(id)?.opp;
    if (!o || this.last.get(o)?.opp !== id) return null;
    const g = this.find(o);
    if (!g || g.e.run || g.e.wait || g.e.s || this.promised(g.e) || this.dueOf(id) || g.p.l[1 - g.k] || g.e.avoid === id) return null;
    return g;
  }
  // a page told to take lane l instead (its last opponent waits opposite): on the line in the wrong lane, it moves
  swap(ws, l, o) { this.send(ws, { t: 'drag', op: 'swap', l, id: o?.id || '', name: o?.name || '' }); }
  carOf(e) { try { return rides(e?.ws?.deserializeAttachment()); } catch { return ''; } }
  // lanes held from one address
  held(ip) { let n = 0; if (ip) for (const p of this.pairs) for (const l of p.l) if (l?.ip === ip) n++; return n; }
  // both lanes of a pair held and free: its race of two
  pair(p, now) {
    const [a, b] = p.l;
    if (!a || !b || a.run || b.run || a.wait || b.wait || a.s || b.s || a.id === b.id) return;
    // (a car changed for an electric one after taking the line holds no lane: off it, the other waits on)
    for (let k = 0; k < 2; k++) {
      if (!DRAG_NO_CARS.has(this.carOf(p.l[k]))) continue;
      const e = p.l[k];
      p.l[k] = null; this.mark(e.ws);
      this.send(e.ws, { t: 'drag', op: 'no', l: k });
      this.lobby.broadcast(this.view());
      return;
    }
    const run = `d${++this.n}${now % 100000}`, go = now + LEAD_MS + Math.round(Math.random() * RAND_MS);
    a.run = b.run = run; a.at = b.at = now; a.go = b.go = go; a.kept = b.kept = false; a.opp = b.id; b.opp = a.id;
    a.pts = b.pts = a.ps = b.ps = null;
    if (this.last.size > 500) this.last.clear();
    this.last.set(a.id, { opp: b.id, re: 0 }); this.last.set(b.id, { opp: a.id, re: 0 });
    this.mark(a.ws); this.mark(b.ws);
    this.begin(run, now, 'd', [a, b]);
    this.lobby.broadcast({ t: 'drag', op: 'go', run, go, l: [a.id, b.id], q: p.q });
  }
  // true when the message was a drag one
  message(ws, me, m) {
    if (m.t !== 'drag') return false;
    if (me.ghost) return true;
    const now = Date.now();
    let changed = this.sweep(now);
    if (m.op === 'in' && (m.l === 0 || m.l === 1)) {
      // (an electric car holds no lane: dragrules.js DRAG_NO_CARS)
      if (DRAG_NO_CARS.has(rides(me))) { this.send(ws, { t: 'drag', op: 'no', l: m.l }); return true; }
      let f = this.find(me.id);
      // (NEW OPPONENT: m.x, the last one, is not to be raced now)
      const avoid = typeof m.x === 'string' && m.x.length < 40 ? m.x : '';
      // (NEW OPPONENT pressed as the last one asked for a rematch, 3 Dec 2026 test flow F48: the lane kept for us
      // opposite them was taken and the two raced again; it is given up instead, as a no to the question)
      if (f && f.e.wait && avoid && f.p.l[1 - f.k]?.id === avoid) {
        f.p.l[f.k] = null; this.tidy(); changed = true;
        this.to(avoid, { t: 'drag', op: 'reno', id: me.id, name: me.name });
        f = null;
      }
      // (PRACTICE RUN picked in the start place: a pair of our own that nobody is put into)
      if (m.s === 1 && !f?.e.wait) {
        if (f?.e.s && f.k === m.l && !f.e.run && f.e.ws === ws) { if (changed) this.tell(); return true; }
        if (f) { if (f.e.run) this.quit(me.id); f.p.l[f.k] = null; this.mark(f.e.ws); this.tidy(); }
        const q = this.held(me.ip) >= IP_LANES ? null : this.make();
        if (!q) { this.send(ws, { t: 'drag', op: 'no', l: m.l, why: 'full' }); this.tell(); return true; }
        q.l[m.l] = { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '', s: 1 };
        this.mark(ws);
        this.tell();
        return true;
      }
      if (f && f.k === m.l && f.e.wait) {
        // (the driver a lane was kept for, there now: theirs, and the pair's race of two may start)
        f.e.wait = 0; f.e.gar = 0; f.e.ch = 0; f.e.ws = ws; f.e.at = now; f.e.away = 0;
        this.mark(ws);
        this.tell();
        this.pair(f.p, now);
        return true;
      }
      // (RACE on a driver waiting alone, from the live drag list, Martin 3 Dec 2026: src/race/draglive.js) their pair,
      // whatever pair we were in, as long as they still wait alone on the other line
      const to = typeof m.to === 'string' && m.to.length < 40 ? m.to : '';
      const tg = to && to !== me.id && !(f && f.e.wait) ? this.find(to) : null;
      if (tg && tg.k === 1 - m.l && !tg.e.run && !tg.e.wait && !tg.e.s && !this.promised(tg.e, now) && !tg.p.l[m.l] && tg.e.avoid !== me.id && tg.p !== f?.p) {
        if (f) { if (f.e.run) this.quit(me.id); f.p.l[f.k] = null; this.mark(f.e.ws); this.tidy(); }
        if (this.held(me.ip) >= IP_LANES) { this.send(ws, { t: 'drag', op: 'no', l: m.l, why: 'full' }); this.tell(); return true; }
        tg.p.l[m.l] = { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '' };
        this.mark(ws);
        this.tell();
        this.pair(tg.p, now);
        return true;
      }
      if (f && f.k === m.l && !f.e.run && f.e.ws === ws) {
        // (said again: after a reconnect, or as the page's own check; nothing changes)
        if (changed) this.tell();
        return true;
      }
      // (kept for us in the other lane, with the other one there or coming: that lane is ours, the page is moved to it)
      if (f && f.e.wait && f.p.l[1 - f.k]) { this.swap(ws, f.k, f.p.l[1 - f.k]); if (changed) this.tell(); return true; }
      // (off a run without its 'out' first: that run is over, its race judged without us)
      if (f) { if (f.e.run) this.quit(me.id); f.p.l[f.k] = null; this.mark(f.e.ws); this.tidy(); }
      // our last opponent waiting alone in this same lane (one pressed BACK TO THE LINE, the other REMATCH, which
      // takes the other lane: both ended up in the left lane, Martin 2 Dec 2026): the other lane of their pair, kept
      // for us, and the page moved there
      // (one whose opponent is on their way: a pair of their own, nobody put opposite)
      const own = this.promised({ id: me.id, ws }, now);
      const g = avoid || own ? null : this.partner(me.id);
      if (g && g.k === m.l) {
        g.p.l[1 - g.k] = { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '', wait: now + SWAP_KEEP };
        this.mark(ws);
        this.swap(ws, 1 - g.k, g.e);
        this.tell();
        return true;
      }
      // the pair that has waited longest for somebody in this lane: a driver alone on the other line, idle (our last
      // opponent first: both back on their lines after a race, they race again, 2 Dec 2026)
      let p = null;
      const was = this.last.get(me.id)?.opp, rank = (o) => (o.id === was ? -Infinity : o.at);
      for (const x of own ? [] : this.pairs) {
        const o = x.l[1 - m.l];
        if (x.l[m.l] || !o || o.run || o.wait || o.s || this.promised(o, now) || o.id === me.id || o.id === avoid || o.avoid === me.id) continue;
        if (!p || rank(o) < rank(p.l[1 - m.l])) p = x;
      }
      if (this.held(me.ip) >= IP_LANES) { this.send(ws, { t: 'drag', op: 'no', l: m.l, why: 'full' }); this.tell(); return true; }
      // (nobody opposite, but somebody waiting in this very lane, and the strip races whoever waits: we go to the other)
      if (!p && !own && this.strip.any) {
        for (const x of this.pairs) {
          const o = x.l[m.l];
          if (x.l[1 - m.l] || !o || o.run || o.wait || o.s || this.promised(o, now) || o.id === me.id || o.id === avoid || o.avoid === me.id) continue;
          if (!p || rank(o) < rank(p.l[m.l])) p = x;
        }
        if (p) {
          this.across(p, m.l, { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '', ...(avoid ? { avoid } : {}) }, now);
          this.tell();
          return true;
        }
      }
      p ||= this.make();
      if (!p) { this.send(ws, { t: 'drag', op: 'no', l: m.l, why: 'full' }); this.tell(); return true; }
      p.l[m.l] = { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '', ...(avoid ? { avoid } : {}) };
      this.mark(ws);
      this.tell();
      this.pair(p, now);
      return true;
    } else if (m.op === 'off' && typeof m.run === 'string' && m.run.startsWith('d')) {
      // (a race of two that our page could not join: it was off on a practice run already, its 'solo' a moment late,
      // 2 Dec 2026) called off: no history, the other back to waiting on their line, everyone told
      const f = this.find(me.id);
      // (only in its first seconds, before the tree: later it took a race the asker was losing out of the history, and
      // the other's clean time off the board)
      if (f?.e.run === m.run && now - f.e.at < OFF_MS) {
        const o = f.p.l[1 - f.k];
        this.open.delete(m.run);
        f.p.l[f.k] = null; this.mark(f.e.ws);
        if (o?.run === m.run) { o.run = ''; o.opp = ''; o.go = 0; o.at = now; o.kept = false; o.pts = o.ps = null; this.mark(o.ws); }
        this.tidy();
        this.lobby.broadcast({ t: 'drag', op: 'off', run: m.run, id: me.id });
        this.stat({ k: 'off' });
        changed = true;
      }
    } else if (m.op === 'back' && typeof m.run === 'string' && /^[dp]\d{1,16}$/.test(m.run) && (m.l === 0 || m.l === 1) && Number.isFinite(m.go)) {
      changed = this.resume(ws, me, m, now) || changed;
    } else if (m.op === 'hold') {
      // (into the garage from the line: the lane kept for us, no race starts until we are back with 'in', Martin 2 Dec 2026)
      const f = this.find(me.id);
      if (f && !f.e.run && (f.e.ws === ws || f.e.wait)) { f.e.ws = ws; f.e.wait = now + GARAGE_KEEP; f.e.gar = 1; this.mark(ws); changed = true; }
      else if (f && f.e.run && f.e.ws === ws && typeof m.run === 'string' && m.run === f.e.run && m.run.startsWith('d')) {
        // (in a race of two's start procedure, Martin 4 Dec 2026: "if i agree rematch then allow me to change car until
        // lights out") before green: the race called off with no history, both lanes kept, the other back to waiting on
        // their line; our 'in' when we are back starts it again. After it: the run left, as 'out'.
        const o = f.p.l[1 - f.k];
        if (now < f.e.go - HOLD_LATE && o?.run === m.run) {
          this.open.delete(m.run);
          const e = f.e;
          e.run = ''; e.opp = ''; e.go = 0; e.at = now; e.kept = false; e.pts = e.ps = null; e.wait = now + GARAGE_KEEP; e.gar = 1;
          o.run = ''; o.opp = ''; o.go = 0; o.at = now; o.kept = false; o.pts = o.ps = null;
          this.mark(e.ws); this.mark(o.ws);
          this.lobby.broadcast({ t: 'drag', op: 'off', run: m.run, id: me.id, why: 'garage' });
          this.stat({ k: 'off' });
        } else { this.quit(me.id); this.out(me.id); }
        changed = true;
      }
    } else if (m.op === 'out') {
      this.stoodUp(me, m.why === 'busy' ? 'busy' : 'left');
      this.quit(me.id);
      changed = this.out(me.id) || changed;
    } else if (m.op === 'solo' && Number.isFinite(m.go)) {
      const f = this.find(me.id), l = f?.e;
      // (alone in the pair: a driver kept for the other lane comes first)
      if (l && !l.run && !l.wait && !f.p.l[1 - f.k] && !DRAG_NO_CARS.has(rides(me))) {
        const go = Math.max(now + SOLO_MIN, Math.min(now + SOLO_MAX, Math.round(m.go)));
        l.run = `p${++this.n}${now % 100000}`; l.at = now; l.go = go; l.kept = false; l.opp = ''; l.pts = l.ps = null;
        this.mark(ws);
        const ids = [null, null];
        ids[f.k] = me.id;
        this.begin(l.run, now, 'p', f.k === 0 ? [l, null] : [null, l]);
        this.lobby.broadcast({ t: 'drag', op: 'go', run: l.run, go, l: ids, q: f.p.q });
        changed = true;
      }
    } else if (m.op === 'last' && typeof m.id === 'string' && m.id.length < 40 && m.id !== me.id) {
      // (whom the page last raced, told again after a restart of the room (a deploy): kept only in memory here, it was
      // gone, and a REMATCH asked then went nowhere while the asker's panel waited on, Martin 3 Dec 2026: "elvajonn asked
      // for rematch and it shows it is waiting for rematch, but hondajee did not get the request". Only when the room
      // has no word of its own; a rematch on such a word alone needs the other page to have said the same of us)
      if (!this.last.has(me.id)) { if (this.last.size > 500) this.last.clear(); this.last.set(me.id, { opp: m.id, re: 0, said: 1 }); }
    } else if ((m.op === 're' || m.op === 'reno') && typeof m.id === 'string') {
      const l = this.last.get(me.id);
      const mutual = l && l.opp === m.id && (!l.said || this.last.get(m.id)?.opp === me.id);
      // (a rematch the room cannot pass on: the asker told at once, and their page asks it as a challenge instead)
      if (m.op === 're' && !mutual && m.id.length < 40) this.send(ws, { t: 'drag', op: 'reno', id: m.id, why: 'lost' });
      // (one whose next race is with somebody else, a challenge's: the asker told, no lane kept)
      const tk = m.op === 're' && mutual && this.find(m.id);
      if (m.op === 're' && mutual && (this.dueOf(m.id) || this.dueOf(me.id) || (tk && !tk.e.run && this.promised(tk.e, now)))) { this.send(ws, { t: 'drag', op: 'reno', id: m.id, name: this.sock(m.id)?.a.name || '', why: 'next' }); }
      else if (mutual && (m.op === 'reno' || now - l.re > RE_GAP)) {
        if (m.op === 're') {
          l.re = now;
          this.stat({ k: 'ask', a: 're' });
          // (the asker's lane, m.l, and the other kept for the one asked in the same pair, so nobody else pulls in
          // opposite the asker before they answer)
          const o = this.sock(m.id), k = m.l === 0 || m.l === 1 ? m.l : -1;
          const g = o && this.partner(me.id);
          if (g && g.e.id === m.id) {
            // (they are on a line already, alone, whatever they pressed: the asker kept opposite them, moved there if
            // need be, and the race starts once the asker says 'in' there)
            const f = this.find(me.id);
            if (f && f.p !== g.p) { f.p.l[f.k] = null; this.mark(f.e.ws); }
            if (!f || f.p !== g.p) {
              g.p.l[1 - g.k] = { id: me.id, name: me.name, ip: me.ip, ws, run: '', at: now, go: 0, opp: '', wait: now + RE_KEEP };
              this.mark(ws);
              this.tidy();
              changed = true;
            }
            if (k !== 1 - g.k) this.swap(ws, 1 - g.k, g.e);
          } else if (o && k >= 0 && !this.find(m.id)) {
            const f = this.find(me.id);
            let p = f && !f.e.run && f.k === k && !f.p.l[1 - k] ? f.p : null;
            if (!p && !f?.e.run) { p = this.make(); if (p) { if (f) { f.p.l[f.k] = null; this.mark(f.e.ws); } this.keep(p, k, { ws, a: me }, now + RE_KEEP); } }
            if (p) { this.keep(p, 1 - k, o, now + RE_KEEP); this.tidy(); changed = true; }
          }
        } else {
          // (their no: the lane kept for them is free again)
          const f = this.find(me.id);
          if (f?.e.wait) { f.p.l[f.k] = null; this.mark(f.e.ws); this.tidy(); changed = true; }
        }
        this.to(m.id, { t: 'drag', op: m.op, id: me.id, name: me.name });
      }
    } else if (m.op === 'ch' && typeof m.id === 'string' && m.id !== me.id) {
      // a challenge to one driver
      if (now - (this.chAt.get(me.id) || 0) < CH_GAP) return true;
      if (this.chAt.size > 500) this.chAt.clear();
      this.chAt.set(me.id, now);
      const o = this.sock(m.id);
      if (!o || !o.a.dc || !me.dc) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o?.a.name || '', why: o ? 'cannot' : 'gone' }); return true; }
      // (an electric car holds no lane: the one asked in one is told so; the asker's own page does not ask from one)
      if (DRAG_NO_CARS.has(rides(o.a)) || DRAG_NO_CARS.has(rides(me))) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o.a.name, why: 'car' }); return true; }
      // (either on a run: not now; the strip itself is never in use, every race its own pair)
      if (this.running(me.id) || this.running(m.id)) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o.a.name, why: 'busy' }); return true; }
      // (they challenged us a moment ago: a yes from both)
      const back = this.ch.get(m.id);
      if (back?.to === me.id && now - back.at < CH_MAX) { this.start(o, { ws, a: me }, now); return true; }
      // (one standing challenge an asker: a new one takes the last back)
      const was = this.ch.get(me.id);
      if (was && was.to !== m.id) this.to(was.to, { t: 'drag', op: 'chx', id: me.id });
      this.ch.set(me.id, { to: m.id, at: now });
      this.send(o.ws, { t: 'drag', op: 'ch', id: me.id, name: me.name, car: rides(me) });
      this.stat({ k: 'ask', a: 'ch' });
    } else if ((m.op === 'chok' || m.op === 'chno') && typeof m.id === 'string' && !m.id.startsWith('x:')) {
      const c = this.ch.get(m.id);
      const fresh = c?.to === me.id && now - c.at < CH_MAX;
      if (m.op === 'chno') {
        if (fresh) { this.ch.delete(m.id); this.to(m.id, { t: 'drag', op: 'chno', id: me.id, name: me.name, why: m.why === 'busy' ? 'busy' : 'no' }); }
      } else {
        const o = fresh && this.sock(m.id);
        if (!o) { this.ch.delete(m.id); this.send(ws, { t: 'drag', op: 'chno', id: m.id, why: 'gone' }); }
        else this.start(o, { ws, a: me }, now);
      }
    } else if (m.op === 'cht' && typeof m.name === 'string' && typeof m.k === 'string' && AWAY_K.test(m.k)) {
      // our driver challenges one in another city, by name (city: which, since there are two others with Pärnu, 8 Dec
      // 2026; a page from before says none and means the one there was, Lobby.otherLobby)
      const id = `x:${m.k}`, name = m.name.slice(0, 40), city = typeof m.city === 'string' ? m.city.slice(0, 12) : '';
      if (now - (this.chAt.get(me.id) || 0) < CH_GAP) return true;
      this.chAt.set(me.id, now);
      if (!me.dc || !this.lobby.dragCall) { this.send(ws, { t: 'drag', op: 'chno', id, name, why: 'cannot' }); return true; }
      if (DRAG_NO_CARS.has(rides(me))) { this.send(ws, { t: 'drag', op: 'chno', id, name, why: 'car' }); return true; }
      if (this.running(me.id)) { this.send(ws, { t: 'drag', op: 'chno', id, name, why: 'busy' }); return true; }
      if (me.xa && !me.xa.ok) this.lobby.dragCancel?.(me.xa.k, me.xa.city);      // (one at a time: a new one takes the last back)
      this.setA(ws, 'xa', { k: m.k, name, at: now, ok: 0, city });
      Promise.resolve(this.lobby.dragCall(m.k, me, name, city)).then((r) => r, () => 'cannot').then((r) => {
        if (r === 'sent') { this.stat({ k: 'ask', a: 'cht' }); return; }
        if (this.askerOf(m.k)) this.setA(ws, 'xa', null);
        this.send(ws, { t: 'drag', op: 'chno', id, name, why: r === 'gone' || r === 'busy' ? r : 'cannot' });
      });
    } else if (m.op === 'chin' && typeof m.k === 'string' && AWAY_K.test(m.k)) {
      // a driver come over from the other city after their yes: the race of two with the one who asked
      const A = this.askerOf(m.k);
      if (!A?.a.xa.ok || now - A.a.xa.at > AWAY_COME || A.a.id === me.id) {
        const off = this.offs.get(m.k);
        this.send(ws, { t: 'drag', op: 'chno', id: `x:${m.k}`, name: off?.name || '', why: off?.why || 'gone' });
        return true;
      }
      this.setA(A.ws, 'xa', null);
      A.a = A.ws.deserializeAttachment();
      if (DRAG_NO_CARS.has(rides(me))) { this.send(ws, { t: 'drag', op: 'chno', id: A.a.id, name: A.a.name, why: 'car' }); this.send(A.ws, { t: 'drag', op: 'chno', id: `x:${m.k}`, name: me.name, why: 'car' }); return true; }
      this.start(A, { ws, a: me }, now);
    } else if ((m.op === 'chok' || m.op === 'chno') && typeof m.id === 'string' && m.id.startsWith('x:')) {
      // our driver's answer to the other city's challenge
      if (me.xc?.k === m.id.slice(2)) { this.setA(ws, 'xc', null); this.lobby.dragAnswer?.(me.xc.k, m.op === 'chok', me.name, m.why === 'busy' ? 'busy' : 'no', me.xc.city); }
    } else if (m.op === 'chx' && typeof m.id === 'string' && m.id.startsWith('x:')) {
      // our driver takes back their challenge to one in the other city
      if (me.xa?.k === m.id.slice(2)) {
        this.setA(ws, 'xa', null);
        if (!me.xa.ok) this.lobby.dragCancel?.(me.xa.k, me.xa.city);
        else { this.offNote(me.xa.k, me.name, 'back'); changed = true; }      // (they are on their way: told when they are here)
      }
    } else if (m.op === 'chx' && typeof m.id === 'string') {
      // (the race that was to come next, left by one of the two)
      const d = this.dueOf(me.id);
      if (d && (d.a === m.id || d.b === m.id)) { this.undo(d, me.id, 'back'); changed = true; }
      const c = this.ch.get(me.id);
      if (c?.to === m.id) { this.ch.delete(me.id); this.to(m.id, { t: 'drag', op: 'chx', id: me.id }); }
    } else if (m.op === 'end' && typeof m.run === 'string' && m.run.length < 24 && m.r && typeof m.r === 'object') {
      const r = {};
      for (const k of ['rt', 'et', 't60', 't330', 't8', 't1000', 'v8', 'vq', 'tot', 'wq', 'yq']) { const v = m.r[k]; r[k] = Number.isFinite(v) && Math.abs(v) < 1000 ? v : null; }
      for (const k of ['red', 'foul', 'dnf']) r[k] = m.r[k] ? 1 : 0;
      const f = this.find(me.id), l = f && f.e.ws === ws && f.e.run === m.run ? f.e : null;
      // (once a run: not a second time, and not for a run they left or that was judged without them)
      if (l ? l.kept : this.fin.get(me.id) === m.run) return true;
      // (what the server saw of it: a red light, no finish or out of lane by the car's places, whatever the page said)
      // (a run told 'back' after a restart: the room heard only its end, so it is not held against those places, and it
      // goes on no board, 'back' below; the race of two is judged by its figures as the pages have them)
      const sv = l?.go && !l.back ? seenRun(l.pts || [], f.k, rides(me), l.ps, this.strip) : null;
      if (sv && sv.n >= SEEN_MIN) {
        if (sv.red) r.red = 1;
        if (!sv.reach) { r.dnf = 1; r.tot = null; }
        if (sv.out) r.foul = 1;
      }
      // (the total is the reaction and the run, nothing else: a made-up one won the race on both pages)
      const sum = Number.isFinite(r.rt) && Number.isFinite(r.et) ? r.rt + r.et : null;
      const badTot = r.tot != null && (sum == null || Math.abs(r.tot - sum) > TOT_EPS);
      if (r.dnf || sum == null) r.tot = null;
      else if (badTot || r.tot == null) r.tot = Math.round(sum * 1000) / 1000;
      // the board: once a run, one this desk started for this socket, not sooner after its green than it took
      let why = null;
      if (l && l.go) {
        l.kept = true;
        if (this.fin.size > 500) this.fin.clear();
        this.fin.set(me.id, m.run);
        const took = now - l.go, need = ((r.rt ?? 0) + (r.et ?? 0)) * 1000;
        // (the car's middle first heard on the line: a run begun down the strip is no quarter mile)
        const d0 = sv && sv.n >= SEEN_MIN ? l.pts[1] : null;
        // (a run given up before it began, no R/T and no ET (pulled out of the box under the tree): no finish, not a
        // clock the server doubts; it was 'clock' and NOT COUNTED, g00ga's side of that same race on 8 Dec 2026)
        const none = r.dnf && r.rt == null && r.et == null;
        why = !none && (took < need - CLOCK_SLACK || took > TIME_MAX || (!r.dnf && Number.isFinite(r.et) && took > need + CLOCK_OVER)) ? 'clock' : DRAG_NO_CARS.has(rides(me)) ? 'car' : dragRefused(rides(me), r, this.strip)
          || (!sv ? 'back' : sv.n < SEEN_MIN ? 'unseen' : sv.fast ? 'fast' : d0 < LINE_D[0] || d0 > LINE_D[1] ? 'start' : null)
          || (me.hc ? 'car' : null);
        // (a race of two: figures the server does not believe are no finish on the pages too, as in the history)
        const not = NOT_BELIEVED.has(why) || DRAG_NO_CARS.has(rides(me));
        if (m.run.startsWith('d') && not) { r.dnf = 1; r.tot = null; }
        // (nb: a page whose address changes how the car drives keeps its times to itself in Finland, src/race/driftboards.js)
        if (!why) { if (!m.nb) this.lobby.dragTime?.({ name: me.name, car: me.car, ip: me.ip, inp: m.inp, r }); }
        else if (why !== 'not clean') this.lobby.dragRefused?.({ ...me, car: rides(me) }, r, why);
        if (why !== 'not clean') this.stat(!why ? { k: 'board' } : { k: 'ref', why });
      }
      // (a race of two's figures to both pages: each judges the race from the two runs)
      if (m.run.startsWith('d')) this.lobby.broadcast({ t: 'drag', op: 'res', id: me.id, run: m.run, r });
      // (the history: this driver's run in its entry, once; a time the board refused shows as not counted, and a
      // run that is not the one this desk started for this socket gets nothing)
      const h = l ? this.open.get(m.run) : null, s = h?.l.find((x) => x && x.id === me.id && !x.r);
      if (s) {
        s.r = r; s.car = rides(me) || s.car; s.inp = INPS.includes(m.inp) ? m.inp : null;
        s.nc = !!why && why !== 'not clean' && why !== 'car' && why !== 'back';
        if (h.l.every((x) => !x || x.r)) this.close(m.run);
      }
    }
    if (changed) this.tell();
    return true;
  }
  // A page on a run (the tree, the strip, or just past the line with its figures not yet taken) welcomed again: the
  // room restarted meanwhile and forgot the pair, the run and its history entry. They are put back as the page tells
  // them (its lane, the run's name and green, its opponent), so the other driver's place feed, both runs' figures
  // ('res') and the race's history entry come as if nothing had happened. Only in the room's first BACK_MS, for a
  // driver holding no lane, a run not already ended here, a green that could be this run's; the opponent's pair is
  // joined when they are back already. True when the pairs changed.
  resume(ws, me, m, now) {
    if (this.find(me.id) || now - this.born > BACK_MS || this.fin.get(me.id) === m.run || DRAG_NO_CARS.has(rides(me))) return false;
    const go = Math.round(m.go);
    if (go > now + LEAD_MS + RAND_MS + 1000 || now - go > TIME_MAX) return false;
    const race = m.run[0] === 'd';
    const opp = race && typeof m.opp === 'string' && m.opp && m.opp.length < 40 && m.opp !== me.id ? m.opp : '';
    if (race && !opp) return false;
    const g = opp ? this.find(opp) : null;
    // (the opponent back already with the same run, in the other lane: their pair; else a pair of our own)
    let p = g && g.e.run === m.run && g.e.opp === me.id && g.k === 1 - m.l && !g.p.l[m.l] ? g.p : null;
    if (!p) p = this.make();
    if (!p) return false;
    p.l[m.l] = { id: me.id, name: me.name, ip: me.ip, ws, run: m.run, at: now, go, opp, kept: false, back: 1, pts: null, ps: null };
    this.mark(ws);
    let h = this.open.get(m.run);
    if (!h) {
      if (this.open.size > 50) this.open.clear();
      h = { at: go - LEAD_MS, k: race ? 'd' : 'p', l: [null, null] };
      // (the opponent's slot from the start: one run in first does not close the race on its own)
      if (opp) { const o = this.sock(opp); h.l[1 - m.l] = { id: opp, name: String(m.on || o?.a.name || '').slice(0, 40), car: o?.a.car || '', r: null }; }
      this.open.set(m.run, h);
    }
    if (!h.l[m.l]) h.l[m.l] = { id: me.id, name: me.name || '', car: rides(me) || '', r: null };
    this.stat({ k: 'back' });
    return true;
  }
  // a place on the strip, 30 times a second, from a driver on a race of two: on to the other driver at once
  feed(ws, raw) {
    const me = ws.deserializeAttachment();
    if (!me?.id || me.ghost) return;
    const now = Date.now();
    let r = this.rate.get(ws);
    if (!r) { r = { t: now, n: 0 }; this.rate.set(ws, r); }
    if (now - r.t > 1000) { r.t = now; r.n = 0; }
    if (++r.n > FEED_MAX) return;
    const f = this.find(me.id);
    if (!f?.e.opp) return;
    // (the other driver of the same pair only)
    const o = f.p.l[1 - f.k];
    if (!o?.ws || o.id !== f.e.opp) return;
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    const a = m?.a;
    if (!Array.isArray(a) || a.length > 7 || !a.every((v, i) => typeof v === 'number' && Number.isFinite(v) && (!FEED_LIM[i] || (v >= FEED_LIM[i][0] && v <= FEED_LIM[i][1])))) return;
    try { o.ws.send(JSON.stringify({ t: 'dp', id: me.id, a })); } catch { /* closing */ }
  }
  // a car's place, as it came (every position of every car: worker/index.js pose): kept for a run, and a lane held
  // by a car gone away from its line freed
  // stamp: when the page took that place (ms within the minute, its own clock: worker/index.js STAMP), for how fast
  // the car went between places that came in bunches (seenRun)
  seen(id, x, z, now = Date.now(), stamp) {
    if (!this.pairs.length && !this.due.length) return;
    // (kept lanes run out, and runs gone quiet are freed, with nobody saying anything: once a second here)
    if (now - (this.swept || 0) > 1000) { this.swept = now; if (this.sweep(now)) this.tell(); }
    const f = this.find(id);
    if (!f) return;
    const l = f.e, k = f.k;
    const [d, w] = stripDW(x, z, this.strip);
    if (l.run && l.go) {
      l.pts ||= [];
      if (l.pts.length < PTS_MAX) {
        l.pts.push(Math.round(now - l.go) / 1000, Math.round(d * 10) / 10, Math.round(w * 10) / 10);
        // (the page's clock beside it, from the run's first place: ms within the minute unwrapped; none, none kept)
        if (!Number.isFinite(stamp)) l.ps = false;
        else if (l.ps !== false) {
          if (!l.ps) { l.ps = [0]; l.sp = stamp; l.su = 0; } else {
            let ds = (((stamp - l.sp) % 60000) + 60000) % 60000;
            if (ds > 30000) ds -= 60000;
            l.su += ds; l.sp = stamp; l.ps.push(l.su / 1000);
          }
        }
      }
    } else if (!l.run && !l.wait) {
      if (Math.abs(d) < 40 && Math.abs(w - this.strip.lanes[k]) < 20) l.away = 0;
      else if (!l.away) l.away = now;
      else if (now - l.away > AWAY_MAX) { f.p.l[k] = null; this.mark(l.ws); this.tidy(); this.tell(); }
    }
  }
  // a message to one driver, by their id
  to(id, msg) {
    const s = JSON.stringify(msg);
    for (const ws of this.lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { continue; }
      if (a?.id === id && !a.ghost) { try { ws.send(s); } catch { /* closing */ } }
    }
  }
  // a driver gone, or off their line, in the middle of a run (its figures go before 'out' at a run's end): theirs never
  // comes, and the race is judged with what is in
  quit(id) {
    const run = this.find(id)?.e.run;
    if (run) { if (this.fin.size > 500) this.fin.clear(); this.fin.set(id, run); }
    for (const [run, h] of this.open) {
      const s = h.l.find((x) => x && x.id === id && !x.r);
      if (s) { s.r = { dnf: 1 }; if (h.l.every((x) => !x || x.r)) this.close(run); }
    }
  }
  gone(me) {
    if (!me?.id) return;
    this.stoodUp(me, 'gone');
    this.quit(me.id);
    // (their challenges: off, the other side told)
    for (const [asker, c] of [...this.ch]) {
      if (asker === me.id) { this.ch.delete(asker); this.to(c.to, { t: 'drag', op: 'chx', id: me.id }); }
      else if (c.to === me.id) { this.ch.delete(asker); this.to(asker, { t: 'drag', op: 'chno', id: me.id, name: me.name, why: 'gone' }); }
    }
    // (and those across the cities: theirs off, the other city told; a question to them from there answered as gone)
    if (me.xa && !me.xa.ok) this.lobby.dragCancel?.(me.xa.k, me.xa.city);
    // (taken already, its driver on the way here: they are told who is gone; and ours again if the page is back on a new
    // connection, back() below)
    if (me.xa?.ok) { this.offNote(me.xa.k, me.name, 'gone'); if (this.lost.size > 200) this.lost.clear(); this.lost.set(me.id, me.xa); }
    if (me.xc && Date.now() - me.xc.at < AWAY_ASK) this.lobby.dragAnswer?.(me.xc.k, false, me.name, 'gone', me.xc.city);
    if (this.out(me.id)) this.tell();
  }
  // another city's room: its driver's question to ours (Lobby.dragAsk), 'sent' or why not
  // (city: the asker's, where the answer goes and where our driver is asked to; a room from before Pärnu says none)
  ask(k, from, car, name, city) {
    const fromCity = city === 'tartu' || city === 'tallinn' || city === 'parnu' || city === 'rapla' || city === 'hameenlinna' || city === 'helsinki' || city === 'riga' ? city : this.lobby.city === 'tartu' ? 'tallinn' : 'tartu';
    const want = String(name).toLowerCase();
    let o = null;
    for (const ws of this.lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { /* closing */ }
      if (!a?.id || a.ghost || String(a.name || '').toLowerCase() !== want) continue;
      o = { ws, a };
      if (a.dc) break;
    }
    if (!o) return 'gone';
    if (!o.a.dc) return 'cannot';
    if (this.running(o.a.id)) return 'busy';
    if (o.a.xc && Date.now() - o.a.xc.at < AWAY_ASK) return 'busy';
    this.setA(o.ws, 'xc', { k, at: Date.now(), city: fromCity });
    this.send(o.ws, { t: 'drag', op: 'ch', id: `x:${k}`, name: String(from).slice(0, 40), car: String(car || ''), city: fromCity });   // (the asker's city)
    return 'sent';
  }
  // the other city's answer to our driver's question: a yes, and they are on their way; else why not
  answered(k, ok, name, why) {
    const A = this.askerOf(k);
    if (!A || A.a.xa.ok) return;
    const id = `x:${k}`, nm = String(name || A.a.xa.name).slice(0, 40);
    // (from here nobody else is put opposite our driver: everyone's list says so)
    if (ok) { this.setA(A.ws, 'xa', { ...A.a.xa, ok: 1, at: Date.now() }); this.send(A.ws, { t: 'drag', op: 'chway', id, name: nm }); if (this.find(A.a.id)) this.tell(); }
    else { this.setA(A.ws, 'xa', null); this.send(A.ws, { t: 'drag', op: 'chno', id, name: nm, why: why === 'busy' || why === 'gone' ? why : 'no' }); }
  }
  // the other city's question to ours taken back
  cancelled(k) {
    for (const [ws, a] of this.socks()) if (a.xc?.k === k) { this.setA(ws, 'xc', null); this.send(ws, { t: 'drag', op: 'chx', id: `x:${k}` }); }
  }
  // the sockets and their attachments (not ghosts')
  *socks() {
    for (const ws of this.lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { continue; }
      if (a?.id && !a.ghost && !a.x) yield [ws, a];
    }
  }
  // the one whose challenge to the other city has key k: { ws, a }
  askerOf(k) { for (const [ws, a] of this.socks()) if (a.xa?.k === k) return { ws, a }; return null; }
  // one field of a socket's attachment (null: off)
  setA(ws, f, v) {
    try { const a = ws.deserializeAttachment(); if (!a?.id) return; if (v == null) delete a[f]; else a[f] = v; ws.serializeAttachment(a); } catch { /* closing */ }
  }
  // why a challenge with key k that was taken is off, for its driver, on the way here (chin)
  offNote(k, name, why) { if (this.offs.size > 200) this.offs.clear(); this.offs.set(k, { name, why }); }
  // the same page on a new connection (a lost one taken over): its lane follows it, and its challenges to and from other
  // cities, which are kept on the socket (`was`: the old one's attachment, or this one's before its hello. They were lost with
  // it: the asker's phone changed cells while the other loaded the city, and the other was told they were gone)
  back(id, ws, was = null) {
    const xa = was?.xa || this.lost.get(id), xc = was?.xc, now = Date.now();
    this.lost.delete(id);
    if (xa && now - xa.at < (xa.ok ? AWAY_COME : AWAY_ASK)) { this.setA(ws, 'xa', xa); if (this.offs.get(xa.k)?.why === 'gone') this.offs.delete(xa.k); }
    if (xc && now - xc.at < AWAY_ASK) this.setA(ws, 'xc', xc);
    const f = this.find(id);
    if (f) { f.e.ws = ws; this.mark(ws); }
    // (and the race that comes next: a page forgets it when it comes online)
    const d = this.dueOf(id), o = d && (d.a === id ? d.b : d.a);
    if (d) this.send(ws, { t: 'drag', op: 'chnext', id: o, name: d.a === id ? d.bn : d.an, ...(this.running(o) ? { on: 1 } : {}) });
  }
}
