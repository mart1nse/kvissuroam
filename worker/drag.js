// The drag strip at Ülenurme (src/race/drag.js; tried out behind ?drag=1 from 27 Nov 2026): its two lanes.
//
// A driver who pulls into a lane's box on the strip says so ('in'), and leaves it again ('out', also at the end
// of a run). Everyone is told who holds which lane ('lanes'), so a taken lane's box does not take a second car
// and the tree's pre-stage and stage lamps show for it. When both lanes are held and neither is on a run, the
// race of two starts by itself: 'go' with the moment of green on the server's clock (a little ahead, so that
// both pages have it before the first amber), told to everyone, so that whoever is near sees the tree run.
// A driver on the line alone may PRACTICE: 'solo' with their own green, passed on the same way, and their lane
// is busy until they are done.
// Each runner sends their run's figures at its end ('end'), passed on to all as 'res': each page judges the race
// from the two runs (the first over the line, each by their own reaction and run; a red light loses).
// While the tree and the run are on, each sends its place on the strip about 30 times a second ('dp'), passed on
// at once to the other driver only (feed): their car is drawn where it is on the other screen, not 0.1 s late as
// the ordinary positions are. That stream has its own allowance and does not count against the socket's.
// Who holds a lane (and its run) is also written on that driver's socket (dl, dr, da, dg, do in its attachment), so a
// lobby woken from hibernation with its pages still connected has its lanes back; after a restart (every socket gone)
// the pages say 'in' again when they are on a line (on 'welcome').
// After a race of two either driver may ask the other for a rematch ('re'): passed on to that driver only, and only
// when they were the asker's last opponent here, at most one a few seconds; 'reno' takes their no back the same way.
// (The asker is back on their line by then; the other's yes is them pulling into their lane, and the race starts as any.)
// The free lane is kept for the asked driver meanwhile (`wait`: until when), so a third car cannot pull in before them.
// A challenge (Martin 2 Dec 2026: "add the challenge some player to a drag option"): 'ch' from the online list to one
// driver anywhere on the map, passed on to them only ('ch'); 'chok' their yes, 'chno' their no (or their page's own,
// when they are busy), 'chx' the asker taking it back. On a yes both lanes are kept for the two (a lane either already
// holds stays theirs), both are told their lane ('chgo') and their pages put them on its line from wherever they
// are; the race of two starts as any, once both have said 'in'. A strip in use by anyone else: 'chno' with why
// 'strip' to both, nobody moved. Only pages that can drive the strip say so in their hello (`dg`, kept on the socket as `dc`: `dg` there is a lane's green).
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
const AWAY_MAX = 20000;         // a lane held while its car is this long away from its line (a page left, a socket kept open) is freed
const PTS_MAX = 1500 * 3;       // places of a run kept (150 s at ten a second)

import { dragRefused, dragWinner, DRAG_NO_CARS, seenRun, stripDW, SEEN_MIN, DRAG_LANES } from '../src/race/dragrules.js';

const INPS = ['kb', 'pad', 'wheel', 'touch'];

export class DragDesk {
  constructor(lobby) {
    this.lobby = lobby;
    this.lanes = [null, null];  // { id, name, ws, run, at, go, opp, kept }
    this.n = 0;
    this.rate = new WeakMap();
    this.last = new Map();      // id: the id of the last driver they raced, and when they last asked for a rematch { opp, re }
    this.ch = new Map();        // asker's id: their challenge standing { to, at }
    this.chAt = new Map();      // id: when they last challenged
    this.open = new Map();      // run: its history entry until its runs are in { at, k: 'd' race / 'p' practice, l: [slot, slot] }
    // (woken from hibernation: the lanes as their sockets hold them)
    for (const ws of lobby.ctx?.getWebSockets?.() || []) {
      let a = null;
      try { a = ws.deserializeAttachment(); } catch { /* closing */ }
      if (a?.id && !a.x && (a.dl === 1 || a.dl === 2) && !this.lanes[a.dl - 1]) this.lanes[a.dl - 1] = { id: a.id, name: a.name, ws, run: a.dr || '', at: a.da || Date.now(), go: a.dg || 0, opp: a.do || '', wait: a.dw || 0 };
    }
  }
  // a lane's holder written on their socket (k: the lane, or -1 for none)
  mark(ws, k) {
    if (!ws) return;
    try {
      const a = ws.deserializeAttachment();
      if (!a?.id) return;
      const l = this.lanes[k];
      delete a.dl; delete a.dr; delete a.da; delete a.dg; delete a.do; delete a.dw;
      if (l && l.ws === ws) { a.dl = k + 1; if (l.run) { a.dr = l.run; a.da = l.at; a.dg = l.go; } if (l.opp) a.do = l.opp; if (l.wait) a.dw = l.wait; }
      ws.serializeAttachment(a);
    } catch { /* closing */ }
  }
  // a run's history entry begins (l: the lanes' holders, null for an empty lane)
  begin(run, now, k, l) {
    if (this.open.size > 50) this.open.clear();
    const car = (x) => { try { return x.ws?.deserializeAttachment()?.car || ''; } catch { return ''; } };
    this.open.set(run, { at: now, k, l: l.map((x) => x && { id: x.id, name: x.name || '', car: car(x), r: null }) });
  }
  // its runs are in, or never will be: judged and kept
  close(run) {
    const h = this.open.get(run);
    if (!h) return;
    this.open.delete(run);
    const slots = h.l.filter(Boolean);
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
    } else for (const o of out) if (o) o.win = !o.red && !o.foul && !o.dnf ? 1 : 0;
    this.lobby.dragHist?.({ at: new Date(h.at).toISOString(), k: h.k, l: out });
  }
  // (w: kept for a driver on their way, after a challenge or a rematch question)
  view() { return this.lanes.map((l) => l && { id: l.id, name: l.name, run: l.run ? 1 : 0, ...(l.wait ? { w: 1 } : {}) }); }
  tell() { this.lobby.broadcast({ t: 'drag', op: 'lanes', l: this.view() }); }
  sendTo(ws) { if (this.lanes.some(Boolean)) try { ws.send(JSON.stringify({ t: 'drag', op: 'lanes', l: this.view() })); } catch { /* closing */ } }
  // lanes on a run for too long are freed, and lanes kept for a driver who did not come
  sweep(now) {
    let changed = false;
    for (let k = 0; k < 2; k++) { const l = this.lanes[k]; if ((l?.run && now - l.at > RUN_MAX) || (l?.wait && now > l.wait)) { this.lanes[k] = null; this.mark(l.ws, -1); changed = true; } }
    for (const [run, h] of this.open) if (now - h.at > RUN_MAX) this.close(run);
    return changed;
  }
  // a lane kept for a driver on their way (a challenge's yes, a rematch question); true when it was not theirs already
  keep(k, s, until) {
    const l = this.lanes[k];
    if (l?.id === s.a.id) { if (l.wait) l.wait = Math.max(l.wait, until); return false; }
    this.lanes[k] = { id: s.a.id, name: s.a.name, ws: s.ws, run: '', at: Date.now(), go: 0, opp: '', wait: until };
    this.mark(s.ws, k);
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
  // the lanes for a race of a and b: [a's, b's], a lane either holds (not on a run) staying theirs; null when anyone
  // else holds one, or either is on a run
  plan(a, b) {
    const ok = (l) => !l || ((l.id === a || l.id === b) && !l.run);
    if (!ok(this.lanes[0]) || !ok(this.lanes[1])) return null;
    const ka = this.lanes[0]?.id === a ? 0 : this.lanes[1]?.id === a ? 1 : this.lanes[0]?.id === b ? 1 : this.lanes[1]?.id === b ? 0 : 0;
    return [ka, 1 - ka];
  }
  // a challenge answered yes (or two drivers challenging each other): both lanes kept for the two and both told theirs
  start(A, B, now) {
    const pl = this.plan(A.a.id, B.a.id);
    for (const [x, y] of [[A, B], [B, A]]) this.ch.delete(x.a.id);
    if (!pl) {
      for (const [x, y] of [[A, B], [B, A]]) this.send(x.ws, { t: 'drag', op: 'chno', id: y.a.id, name: y.a.name, why: 'strip' });
      return;
    }
    // (other challenges to or from either of the two are off: they are racing)
    for (const [asker, c] of [...this.ch]) {
      if (c.to === A.a.id || c.to === B.a.id) { this.ch.delete(asker); this.to(asker, { t: 'drag', op: 'chno', id: c.to, why: 'busy' }); }
    }
    this.keep(pl[0], A, now + CH_KEEP); this.keep(pl[1], B, now + CH_KEEP);
    this.send(A.ws, { t: 'drag', op: 'chgo', id: B.a.id, name: B.a.name, l: pl[0] });
    this.send(B.ws, { t: 'drag', op: 'chgo', id: A.a.id, name: A.a.name, l: pl[1] });
    this.tell();
  }
  send(ws, m) { try { ws.send(JSON.stringify(m)); } catch { /* closing */ } }
  out(id) {
    let changed = false;
    for (let k = 0; k < 2; k++) { const l = this.lanes[k]; if (l?.id === id) { this.lanes[k] = null; this.mark(l.ws, -1); changed = true; } }
    return changed;
  }
  // both lanes held and free: the race of two
  pair(now) {
    const [a, b] = this.lanes;
    if (!a || !b || a.run || b.run || a.wait || b.wait || a.id === b.id) return;
    const run = `d${++this.n}${now % 100000}`, go = now + LEAD_MS + Math.round(Math.random() * RAND_MS);
    a.run = b.run = run; a.at = b.at = now; a.go = b.go = go; a.kept = b.kept = false; a.opp = b.id; b.opp = a.id;
    if (this.last.size > 500) this.last.clear();
    this.last.set(a.id, { opp: b.id, re: 0 }); this.last.set(b.id, { opp: a.id, re: 0 });
    this.mark(a.ws, 0); this.mark(b.ws, 1);
    this.begin(run, now, 'd', [a, b]);
    this.lobby.broadcast({ t: 'drag', op: 'go', run, go, l: [a.id, b.id] });
  }
  // true when the message was a drag one
  message(ws, me, m) {
    if (m.t !== 'drag') return false;
    if (me.ghost) return true;
    const now = Date.now();
    let changed = this.sweep(now);
    if (m.op === 'in' && (m.l === 0 || m.l === 1)) {
      const held = this.lanes[m.l];
      // (an electric car holds no lane: dragrules.js DRAG_NO_CARS)
      if (DRAG_NO_CARS.has(me.car)) { try { ws.send(JSON.stringify({ t: 'drag', op: 'no', l: m.l })); } catch { /* closing */ } return true; }
      if (held && held.id !== me.id) { try { ws.send(JSON.stringify({ t: 'drag', op: 'no', l: m.l })); } catch { /* closing */ } }
      else if (held && held.wait) {
        // (the driver a lane was kept for, there now: theirs, and the race of two may start)
        held.wait = 0; held.ws = ws; held.at = now;
        this.mark(ws, m.l);
        this.tell();
        this.pair(now);
        return true;
      } else if (held && !held.run && held.ws === ws) {
        // (said again: after a reconnect, or as the page's own check; nothing changes)
        if (changed) this.tell();
        return true;
      } else {
        this.out(me.id);
        this.lanes[m.l] = { id: me.id, name: me.name, ws, run: '', at: now, go: 0, opp: '' };
        this.mark(ws, m.l);
        this.tell();
        this.pair(now);
        return true;
      }
    } else if (m.op === 'out') {
      this.quit(me.id);
      changed = this.out(me.id) || changed;
    } else if (m.op === 'solo' && Number.isFinite(m.go)) {
      const k = this.lanes.findIndex((l) => l?.id === me.id);
      const l = this.lanes[k];
      if (l && !l.run) {
        const go = Math.max(now + SOLO_MIN, Math.min(now + SOLO_MAX, Math.round(m.go)));
        l.run = `p${++this.n}${now % 100000}`; l.at = now; l.go = go; l.kept = false; l.opp = '';
        this.mark(ws, k);
        const ids = [null, null];
        ids[k] = me.id;
        this.begin(l.run, now, 'p', k === 0 ? [l, null] : [null, l]);
        this.lobby.broadcast({ t: 'drag', op: 'go', run: l.run, go, l: ids });
        changed = true;
      }
    } else if ((m.op === 're' || m.op === 'reno') && typeof m.id === 'string') {
      const l = this.last.get(me.id);
      if (l && l.opp === m.id && (m.op === 'reno' || now - l.re > RE_GAP)) {
        if (m.op === 're') {
          l.re = now;
          // (the asker's lane, l, and the other kept for the one asked, so a third car cannot pull in before they answer)
          const o = this.sock(m.id), k = m.l === 0 || m.l === 1 ? m.l : -1;
          if (o && k >= 0 && (!this.lanes[k] || this.lanes[k].id === me.id) && !this.lanes[1 - k]) {
            if (!this.lanes[k]) this.keep(k, { ws, a: me }, now + RE_KEEP);
            this.keep(1 - k, o, now + RE_KEEP);
            changed = true;
          }
        } else {
          // (their no: the lane kept for them is free again)
          for (let k = 0; k < 2; k++) { const x = this.lanes[k]; if (x?.id === me.id && x.wait) { this.lanes[k] = null; this.mark(x.ws, -1); changed = true; } }
        }
        this.to(m.id, { t: 'drag', op: m.op, id: me.id, name: me.name });
      }
    } else if (m.op === 'ch' && typeof m.id === 'string' && m.id !== me.id) {
      // a challenge to one driver
      if (now - (this.chAt.get(me.id) || 0) < CH_GAP) return true;
      if (this.chAt.size > 500) this.chAt.clear();
      this.chAt.set(me.id, now);
      const o = this.sock(m.id);
      if (!o || !o.a.dc || !me.dc) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o?.a.name || '', why: 'cannot' }); return true; }
      // (an electric car holds no lane: the one asked in one is told so; the asker's own page does not ask from one)
      if (DRAG_NO_CARS.has(o.a.car) || DRAG_NO_CARS.has(me.car)) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o.a.name, why: 'car' }); return true; }
      if (!this.plan(me.id, m.id)) { this.send(ws, { t: 'drag', op: 'chno', id: m.id, name: o.a.name, why: 'strip' }); return true; }
      // (they challenged us a moment ago: a yes from both)
      const back = this.ch.get(m.id);
      if (back?.to === me.id && now - back.at < CH_MAX) { this.start(o, { ws, a: me }, now); return true; }
      // (one standing challenge an asker: a new one takes the last back)
      const was = this.ch.get(me.id);
      if (was && was.to !== m.id) this.to(was.to, { t: 'drag', op: 'chx', id: me.id });
      this.ch.set(me.id, { to: m.id, at: now });
      this.send(o.ws, { t: 'drag', op: 'ch', id: me.id, name: me.name, car: me.car });
    } else if ((m.op === 'chok' || m.op === 'chno') && typeof m.id === 'string') {
      const c = this.ch.get(m.id);
      const fresh = c?.to === me.id && now - c.at < CH_MAX;
      if (m.op === 'chno') {
        if (fresh) { this.ch.delete(m.id); this.to(m.id, { t: 'drag', op: 'chno', id: me.id, name: me.name, why: m.why === 'busy' ? 'busy' : 'no' }); }
      } else {
        const o = fresh && this.sock(m.id);
        if (!o) { this.ch.delete(m.id); this.send(ws, { t: 'drag', op: 'chno', id: m.id, why: 'gone' }); }
        else this.start(o, { ws, a: me }, now);
      }
    } else if (m.op === 'chx' && typeof m.id === 'string') {
      const c = this.ch.get(me.id);
      if (c?.to === m.id) { this.ch.delete(me.id); this.to(m.id, { t: 'drag', op: 'chx', id: me.id }); }
    } else if (m.op === 'end' && typeof m.run === 'string' && m.run.length < 24 && m.r && typeof m.r === 'object') {
      const r = {};
      for (const k of ['rt', 'et', 't60', 't330', 't8', 't1000', 'v8', 'vq', 'tot']) { const v = m.r[k]; r[k] = Number.isFinite(v) && Math.abs(v) < 1000 ? v : null; }
      for (const k of ['red', 'foul', 'dnf']) r[k] = m.r[k] ? 1 : 0;
      const k = this.lanes.findIndex((x) => x?.ws === ws && x.run === m.run), l = this.lanes[k];
      // (what the server saw of it: a red light, no finish or out of lane by the car's places, whatever the page said)
      const sv = l?.go ? seenRun(l.pts || [], k, me.car) : null;
      if (sv && sv.n >= SEEN_MIN) {
        if (sv.red) r.red = 1;
        if (!sv.reach) { r.dnf = 1; r.tot = null; }
        if (sv.out) r.foul = 1;
      }
      // (a race of two's figures to both pages: each judges the race from the two runs)
      if (m.run.startsWith('d')) this.lobby.broadcast({ t: 'drag', op: 'res', id: me.id, run: m.run, r });
      // the board: once a run, one this desk started for this socket, not sooner after its green than it took
      let why = null;
      if (l && l.go && !l.kept) {
        l.kept = true;
        const took = now - l.go, need = ((r.rt ?? 0) + (r.et ?? 0)) * 1000;
        why = took < need - CLOCK_SLACK || took > TIME_MAX ? 'clock' : dragRefused(me.car, r)
          || (sv.n < SEEN_MIN ? 'unseen' : sv.fast ? 'fast' : null);
        if (!why) this.lobby.dragTime?.({ name: me.name, car: me.car, ip: me.ip, inp: m.inp, r });
        else if (why !== 'not clean') this.lobby.dragRefused?.(me, r, why);
      }
      // (the history: this driver's run in its entry, once; a time the board refused shows as not counted, and a
      // run that is not the one this desk started for this socket gets nothing)
      const h = l ? this.open.get(m.run) : null, s = h?.l.find((x) => x && x.id === me.id && !x.r);
      if (s) {
        s.r = r; s.car = me.car || s.car; s.inp = INPS.includes(m.inp) ? m.inp : null;
        s.nc = !!why && why !== 'not clean' && why !== 'car';
        if (h.l.every((x) => !x || x.r)) this.close(m.run);
      }
    }
    if (changed) this.tell();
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
    const l = this.lanes.find((x) => x?.id === me.id);
    if (!l?.opp) return;
    const o = this.lanes.find((x) => x?.id === l.opp);
    if (!o?.ws) return;
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    const a = m?.a;
    if (!Array.isArray(a) || a.length > 6 || !a.every((v) => typeof v === 'number' && Number.isFinite(v))) return;
    try { o.ws.send(JSON.stringify({ t: 'dp', id: me.id, a })); } catch { /* closing */ }
  }
  // a car's place, as it came (every position of every car: worker/index.js pose): kept for a run, and a lane held
  // by a car gone away from its line freed
  seen(id, x, z, now = Date.now()) {
    for (let k = 0; k < 2; k++) {
      const l = this.lanes[k];
      if (!l || l.id !== id) continue;
      const [d, w] = stripDW(x, z);
      if (l.run && l.go) {
        l.pts ||= [];
        if (l.pts.length < PTS_MAX) l.pts.push(Math.round(now - l.go) / 1000, Math.round(d * 10) / 10, Math.round(w * 10) / 10);
      } else if (!l.run && !l.wait) {
        if (Math.abs(d) < 40 && Math.abs(w - DRAG_LANES[k]) < 20) l.away = 0;
        else if (!l.away) l.away = now;
        else if (now - l.away > AWAY_MAX) { this.lanes[k] = null; this.mark(l.ws, -1); this.tell(); }
      }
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
    for (const [run, h] of this.open) {
      const s = h.l.find((x) => x && x.id === id && !x.r);
      if (s) { s.r = { dnf: 1 }; if (h.l.every((x) => !x || x.r)) this.close(run); }
    }
  }
  gone(me) {
    if (!me?.id) return;
    this.quit(me.id);
    // (their challenges: off, the other side told)
    for (const [asker, c] of [...this.ch]) {
      if (asker === me.id) { this.ch.delete(asker); this.to(c.to, { t: 'drag', op: 'chx', id: me.id }); }
      else if (c.to === me.id) { this.ch.delete(asker); this.to(asker, { t: 'drag', op: 'chno', id: me.id, name: me.name, why: 'gone' }); }
    }
    if (this.out(me.id)) this.tell();
  }
  // the same page on a new connection (a lost one taken over): its lane follows it
  back(id, ws) { for (let k = 0; k < 2; k++) { const l = this.lanes[k]; if (l?.id === id) { l.ws = ws; this.mark(ws, k); } } }
}
