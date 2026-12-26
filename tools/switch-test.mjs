// Moving between cities, rooms and tracks (Martin 29 Nov 2026: "see if anything breaks, something is taken with which
// shouldn't be"). One player is taken from each place it can be in (free driving, a timed lap, a Majoraadi run, a drag
// run, the garage, watching somebody, a race on its count, its grid and after the green) out by each way there is (the
// track buttons, H, R, a map jump, the garage's DRIVE with each track picked, another car, watching, the city button),
// with a second player in the room to see it from outside, and what is left afterwards is judged: one thing going on
// at a time, nothing of the place left on the screen, the car free to move, the other player seeing the same. Then the
// two cities (?tln=1): by the city button and by the garage, there and back several times, with what a page leaves
// in the browser for the next one (tyres, things knocked over, a lap waiting to be sent, the car). Then many rounds of
// all of it on one page, counting what the page holds (timers, listeners, sockets, page elements, the scene, pictures,
// memory) and how long the game's own share of a frame takes: nothing may grow by the round.
//   npm run build, then node tools/switch-test.mjs [only=inplace,race,finish,city,rounds] [rounds=7]
//   (only=inplace from=dragRun,watch by=pillRaadi,keyH: those places by those ways only; verbose=1 prints each pass)
//   (starts wrangler dev on 8793 itself; about an hour for all of it, the parts can be run one by one)
// What it caught when it was written is listed in the PR that added it; each has its own line below.
import { createRequire } from 'module';
import fs from 'fs';
import { gunzipSync } from 'node:zlib';
import { spawn } from 'node:child_process';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const ONLY = arg.only ? arg.only.split(',') : ['inplace', 'race', 'finish', 'city', 'rounds'];
const ROUNDS = +(arg.rounds || 7);
const PORT = +(arg.port || 8793), base = `http://127.0.0.1:${PORT}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

let dev = null;
if (!arg.port) {
  dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/switch-test-${process.pid}`],
    { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok }); if (!ok) console.log(`   FAIL  ${name}${detail ? `  (${detail})` : ''}`); else if (arg.verbose) console.log(`   ok    ${name}`); return !!ok; };

// what a page holds on to (counted from before its first script)
const probe = () => {
  const c = { to: new Set(), iv: new Set(), ls: 0, lsBy: {}, els: [], elOf: new WeakMap(), ws: new Set(), wsAll: 0, workers: 0 };
  const sT = window.setTimeout, cT = window.clearTimeout, sI = window.setInterval, cI = window.clearInterval;
  window.setTimeout = function (f, ms, ...a) { const id = sT.call(window, (...b) => { c.to.delete(id); return typeof f === 'function' ? f(...b) : undefined; }, ms, ...a); c.to.add(id); return id; };
  window.clearTimeout = function (id) { c.to.delete(id); return cT.call(window, id); };
  window.setInterval = function (f, ms, ...a) { const id = sI.call(window, f, ms, ...a); c.iv.add(id); return id; };
  window.clearInterval = function (id) { c.iv.delete(id); return cI.call(window, id); };
  const aE = EventTarget.prototype.addEventListener, rE = EventTarget.prototype.removeEventListener;
  const tag = (t) => (t === window ? 'window' : t === document ? 'document' : t instanceof Element ? (t.id ? '#' + t.id : t.tagName) : t?.constructor?.name || '?');
  // (listeners on the window, the document, sockets and the like are counted as they are added and taken off; those on
  // page elements only while the element is in the page: a list drawn again, or a canvas painted and let go, takes
  // its listeners with it)
  const rec = (t) => { let r = c.elOf.get(t); if (!r) { r = { n: 0, by: {}, ref: new WeakRef(t) }; c.elOf.set(t, r); c.els.push(r); } return r; };
  const note = (t, type, d) => {
    if (t instanceof Element) { const r = rec(t); r.n += d; r.by[type] = (r.by[type] || 0) + d; }
    else { c.ls += d; const k = `${tag(t)}:${type}`; c.lsBy[k] = (c.lsBy[k] || 0) + d; }
  };
  EventTarget.prototype.addEventListener = function (type, fn, o) { if (!(o && typeof o === 'object' && o.once)) note(this, type, 1); return aE.call(this, type, fn, o); };
  EventTarget.prototype.removeEventListener = function (type, fn, o) { note(this, type, -1); return rE.call(this, type, fn, o); };
  const inPage = () => { c.els = c.els.filter((r) => r.ref.deref()); return c.els.filter((r) => r.ref.deref().isConnected); };
  const WS = window.WebSocket;
  window.WebSocket = class extends WS { constructor(...a) { super(...a); c.wsAll++; c.ws.add(this); aE.call(this, 'close', () => c.ws.delete(this)); } };
  const W = window.Worker;
  window.Worker = class extends W { constructor(...a) { super(...a); c.workers++; } };
  window.__counts = () => ({ timeouts: c.to.size, intervals: c.iv.size, listeners: c.ls + inPage().reduce((n, r) => n + r.n, 0), sockets: [...c.ws].filter((w) => w.readyState <= 1).length, workers: c.workers, dom: document.getElementsByTagName('*').length });
  window.__lsBy = () => { const by = { ...c.lsBy }; for (const r of inPage()) for (const [type, n] of Object.entries(r.by)) { const k = `${tag(r.ref.deref())}:${type}`; by[k] = (by[k] || 0) + n; } return by; };
  // the game's own share of each frame (the tests draw nothing: the page's frame callback is the game's work)
  const raf = window.requestAnimationFrame, ft = window.__ft = [];
  window.requestAnimationFrame = function (f) { return raf.call(window, (t) => { const t0 = performance.now(); try { return f(t); } finally { ft.push(performance.now() - t0); if (ft.length > 4000) ft.splice(0, 2000); } }); };
  // was the "this game is open in another tab" question ever up
  window.__aside = 0;
  sI.call(window, () => { const el = document.querySelector('#othertab'); if (el && !el.classList.contains('hidden')) window.__aside++; }, 100);
  // no drawing: the walk needs the game's logic, and a computer without a graphics card draws two frames a second
  const iv = sI.call(window, () => { if (window.__game?.renderer && window.__game.mode) { window.__game.renderer.render = () => {}; cI.call(window, iv); } }, 30);
};
// what the game shows and has going just now
const snap = () => {
  const g = window.__game, vis = (el) => { if (!el) return false; const s = getComputedStyle(el); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false; const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const shown = [];
  for (const el of document.querySelectorAll('#hud > *, body > *')) { if (el.id && el.id !== 'hud' && vis(el)) shown.push(el.id); }
  const rm = g.raceMode?.(), st = g.stage?.(), dr = g.drag?.(), rc = g.race?.(), w = g.watch?.(), c = g.camera.position;
  return {
    mode: g.mode, car: g.car.spec.id, x: Math.round(g.car.x), z: Math.round(g.car.z), tyres: g.car.tyres, body: document.body.className.split(/\s+/).filter(Boolean).sort(), shown: shown.sort(),
    lap: !!rc?.running, stage: st?.phase ?? 'idle', drag: dr?.phase ?? 'off', dragHere: !!dr?.here, dragPin: !!dr?.pin,
    race: { ghost: !!rm?.ghost, holding: !!rm?.holding, pin: !!rm?.pin }, watch: !!w?.active, gridHold: !!g.car.gridHold, away: g.board?.()?.away?.city || null,
    cam: Math.round(Math.hypot(c.x - g.car.x, c.z - g.car.z)),
  };
};
const tell = (s) => `${s.mode} ${s.car} ${s.tyres} @${s.x},${s.z}${s.lap ? ' lap' : ''} stage:${s.stage} drag:${s.drag}${s.watch ? ' watching' : ''} race:${Object.entries(s.race).filter(([, v]) => v).map(([k]) => k).join('+') || '-'} | ${s.shown.join(' ')} | ${s.body.join(' ')}`;

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
// (?audru=0: the two cities this test was made for; Pärnu's trips are tools/parnu-city-test.mjs's, since its launch on 9 Dec 2026)
const Q = '?tln=1&audru=0&drag=1&q=low&trees=old&hidden=1';
const until = async (p, fn, ms = 60000, a) => { for (let t0 = Date.now(); Date.now() - t0 < ms; await sleep(150)) { try { if (await p.evaluate(fn, a)) return true; } catch { /* the page is changing */ } } return false; };
// (the place the car was put on has come: GETTING READY gone, its squares there)
const settle = async (p, ms = 1500) => { await sleep(300); await until(p, () => { const g = document.querySelector('#getready'); return (!g || !g.classList.contains('show')) && __game.world.ready(__game.car.x, __game.car.z); }, 90000); await sleep(ms); };
async function open(name, car, q = Q) {
  const ctx = await b.newContext({ viewport: { width: 1200, height: 700 } });
  const p = await ctx.newPage();
  p.errs = []; p.reqs = [];
  p.on('pageerror', (e) => p.errs.push(String(e.message).slice(0, 300)));
  p.on('request', (r) => { const u = new URL(r.url()); if (u.pathname.startsWith('/api/')) p.reqs.push(`${r.method()} ${u.pathname}${u.search}`); });
  await p.addInitScript((n) => { if (!localStorage.getItem('kvissuroam.name')) localStorage.setItem('kvissuroam.name', n); }, name);
  await p.addInitScript(probe);
  await p.goto(`${base}/${q ? `${q}&` : '?'}fin=0`, { timeout: 240000 });   // (fin=0: its four cities and the garage it presses)
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 300000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 240000 });
  return p;
}
const A = await open('SubjectA', 'impreza'), B = await open('HelperB', 'w201');
let idA = await A.evaluate(() => __game.mp().id);
let idB = await B.evaluate(() => __game.mp().id);
const drive = async () => { if (await A.evaluate(() => __game.mode === 'menu')) { await A.click('#drive'); await until(A, () => __game.mode === 'drive', 8000); } };
const garage = async () => { if (await A.evaluate(() => __game.mode === 'drive')) await A.keyboard.press('KeyG'); await until(A, () => __game.mode === 'menu', 5000); await sleep(500); };
const lapNear = (p) => p.evaluate(async () => { const T = __game.race().track, i = T.N - 12; await __game.dropAt(T.P[i][0], T.P[i][1]); });
// what the other player sees of ours
const seenByB = () => B.evaluate((id) => { const mp = __game.mp(), p = mp.poseOf(id); return p ? { x: Math.round(p[0]), z: Math.round(p[1]), racing: !!__game.raceMode().racing(id), lane: !!__game.drag()?.pairs?.some((p) => p.some((l) => l && l.id === id)) } : null; }, idA);
// does the car move when driven
const moves = async () => {
  const p0 = await A.evaluate(() => [__game.car.x, __game.car.z]);
  await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp');
  const p1 = await A.evaluate(() => [__game.car.x, __game.car.z]);
  return Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
};
// the ways out that are the same wherever one is
const ways = {
  async pillToome() { await drive(); await A.click('[data-act="track-toome"]'); },
  async pillRaadi() { await drive(); await A.click('[data-act="track-raadi"]'); },
  async pillDrag() { await drive(); await A.click('[data-act="track-drag"]'); },
  async keyH() { await drive(); await A.keyboard.press('KeyH'); },
  async keyR() { await drive(); await A.keyboard.press('KeyR'); },
  async mapFar() { await drive(); await A.evaluate(() => __game.dropAt(70, 0)); },
  async garageDrive() { await garage(); await A.click('#drive'); },
  async garageToome() { await garage(); await A.click('#trackpick [data-track="toome"]'); await sleep(300); await A.click('#drive'); },
  async garageRaadi() { await garage(); await A.click('#trackpick [data-track="raadi"]'); await sleep(300); await A.click('#drive'); },
  async garageDrag() { await garage(); await A.click('#trackpick [data-track="drag"]'); await sleep(300); await A.click('#drive'); },
  async carChange() { await garage(); await A.evaluate(() => __game.setCar(__game.car.spec.id === 'impreza' ? 'm3' : 'impreza')); await sleep(900); await A.click('#drive'); },
  async watchB() { await drive(); await A.evaluate((id) => __game.watch().start(id), idB); },
  // (JUMP TO PLAYER while watching, 29 Nov: watch B, then J; the car stands just behind B's and the watching ends)
  async jumpB() {
    await ways.watchB();
    await until(A, () => __game.watch().view && !document.querySelector('#watch .jump').classList.contains('off'), 30000);
    await A.keyboard.press('KeyJ');
  },
};

// ---------------------------------------------------------------- 1. every place by every way out, on one page
if (ONLY.includes('inplace')) {
  console.log('\nEVERY PLACE BY EVERY WAY OUT');
  const setup = {
    async free() { await drive(); await A.evaluate(() => __game.watch()?.stop()); await A.click('[data-act="track-toome"]'); await settle(A); },
    async lap() { await setup.free(); await lapNear(A); await settle(A, 500); await A.keyboard.down('ArrowUp'); const ok = await until(A, () => __game.race().running, 60000); await sleep(1500); await A.keyboard.up('ArrowUp'); return ok; },
    async stageCount() { await setup.free(); await A.click('[data-act="track-raadi"]'); await settle(A); return until(A, () => __game.stage().phase === 'count', 5000); },
    async stageRun() { await setup.stageCount(); await until(A, () => __game.stage().bales.built, 30000); await A.evaluate(() => { __game.stage().countLeft = 0.4; }); const ok = await until(A, () => __game.stage().phase === 'run', 30000); await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp'); return ok; },
    async dragLine() { await setup.free(); await A.click('[data-act="track-drag"]'); await settle(A); const ok = await until(A, () => __game.drag().phase === 'line', 5000); await sleep(1500); return ok; },
    async dragRun() {
      await setup.dragLine(); await A.keyboard.press('KeyP');
      await until(A, () => __game.drag().phase === 'tree' && performance.now() > __game.drag().go, 30000);
      await A.keyboard.down('ArrowUp'); await A.keyboard.press('KeyA');
      const ok = await until(A, () => __game.drag().phase === 'run', 8000);
      await sleep(2000); await A.keyboard.up('ArrowUp'); return ok;
    },
    async garage() { await setup.free(); await garage(); return true; },
    async watch() { await setup.free(); await A.evaluate((id) => __game.watch().start(id), idB); const ok = await until(A, () => __game.watch().active, 8000); await sleep(1500); return ok; },
  };
  await setup.free();
  const home = await A.evaluate(() => [__game.car.x, __game.car.z]);
  for (const s of Object.keys(setup)) {
    for (const w of Object.keys(ways)) {
      if ((arg.from && !arg.from.split(',').includes(s)) || (arg.by && !arg.by.split(',').includes(w))) continue;
      const e0 = A.errs.length, name = `${s} > ${w}`;
      if ((await setup[s]()) === false) { check(`${name}: the place was reached`, false); continue; }
      const car0 = await A.evaluate(() => __game.car.spec.id);
      await ways[w]();
      await settle(A, 1800);
      const a = await A.evaluate(snap);
      // (the other page's picture of us: given a few seconds to catch up, as far-off cars are sent three times a second)
      let seen = null;
      for (let t0 = Date.now(); Date.now() - t0 < 8000; await sleep(400)) { seen = await seenByB(); if (seen && (a.watch || Math.hypot(seen.x - a.x, seen.z - a.z) <= 40) && !seen.racing && !(a.drag === 'off' && seen.lane)) break; }
      const bad = [];
      const at = (x, z, r) => Math.hypot(a.x - x, a.z - z) < r;
      if (a.mode !== 'drive') bad.push('not driving');
      if ((a.stage === 'count' || a.stage === 'run') && a.drag !== 'off') bad.push('on the stage and the strip at once');
      if (a.lap && (a.stage === 'count' || a.stage === 'run' || a.drag !== 'off')) bad.push('a lap running elsewhere');
      if (a.watch && w !== 'watchB') bad.push('still watching');
      if (a.shown.includes('dragslip') && !a.dragHere) bad.push('the timeslip open away from the strip');
      if ((a.shown.includes('dragtree') || a.shown.includes('dragask')) && a.drag === 'off') bad.push('the strip\'s lights away from it');
      if ((a.stage === 'count' || a.stage === 'run') && a.tyres !== 'gravel') bad.push('road tyres on the stage');
      if (a.drag !== 'off' && a.tyres !== 'road') bad.push('gravel tyres on the strip');
      if (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid')) bad.push('race marks with no race');
      if (!a.watch && a.cam > 60) bad.push(`camera ${a.cam} m from the car`);
      if (w === 'pillToome' && !(at(home[0], home[1], 80) && a.stage === 'idle' && a.drag === 'off' && !a.lap)) bad.push('not at the Toomemägi start');
      if (w === 'pillRaadi' && a.stage !== 'count') bad.push('not on the Majoraadi line');
      if (w === 'pillDrag' && a.drag !== 'line') bad.push('not on the strip\'s line');
      // (the garage's DRIVE with the track one is at already picked leaves the car where it stands: a run the garage
      // ended stays ended, with its AGAIN button)
      if (w === 'garageRaadi' && a.stage === 'idle') bad.push('not at Majoraadi');
      if (w === 'garageDrag' && a.drag === 'off') bad.push('not at the strip');
      if (w === 'mapFar' && !(at(70, 0, 40) && a.stage === 'idle' && a.drag === 'off' && !a.lap)) bad.push('not where the map put it');
      if (w === 'carChange' && a.car === car0) bad.push('same car');
      if (w === 'watchB' && !a.watch) bad.push('not watching');
      if (!seen) bad.push('the other player does not see us');
      else {
        if (seen.racing) bad.push('the other player has us racing');
        if (a.drag === 'off' && seen.lane) bad.push('the other player has us in a lane');
        if (!a.watch && Math.hypot(seen.x - a.x, seen.z - a.z) > 40) bad.push('the other player has us elsewhere');
      }
      // (held on a line by its lights, or watching: the car is not meant to move)
      if (a.mode === 'drive' && !a.watch && a.stage !== 'count' && !a.dragPin) { const m = await moves(); if (m < 3) bad.push(`the car does not move (${m.toFixed(1)} m)`); }
      if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
      check(name, !bad.length, `${bad.join('; ')} :: ${tell(a)}`);
    }
  }
  // R on the strip's line stays on it (it used to put the car 150 m back up the road)
  await setup.dragLine();
  const d0 = await A.evaluate(() => [__game.car.x, __game.car.z]);
  await A.keyboard.press('KeyR'); await sleep(2500);
  const d1 = await A.evaluate(() => [__game.car.x, __game.car.z, __game.drag().phase]);
  check('R on the strip\'s line leaves the car on it', Math.hypot(d1[0] - d0[0], d1[1] - d0[1]) < 3 && d1[2] === 'line', `${d1}`);
  await setup.free();
}

// ---------------------------------------------------------------- 2. out of a race at each of its parts
const phase = (p) => p.evaluate(() => { const r = __game.raceMode().view(), t = __game.mp().serverNow(); return !r?.on ? 'idle' : t < r.tGrid ? 'count' : t < r.tGreen ? 'grid' : 'race'; });
const raceOf = (p, id) => p.evaluate((id) => { const r = __game.raceMode().view(); const x = r?.racers?.find((q) => q.id === id); return x ? (x.out ? `out:${x.out}` : x.ms != null ? 'finished' : 'in') : 'not in'; }, id);
async function endRace() {
  for (let k = 0; k < 60; k++) {
    if (await phase(B) === 'idle') return true;
    for (const p of [A, B]) await p.evaluate(() => { const r = __game.raceMode().view(), id = __game.mp().id; if (r?.on && r.racers.some((x) => x.id === id && !x.out && x.ms == null)) __game.mp().raceSend({ t: 'rj', on: 0 }); }).catch(() => {});
    await sleep(700);
  }
  return false;
}
async function toPhase(want) {
  await endRace();
  await drive();
  await A.evaluate(() => { if (__game.watch()?.active) __game.watch().stop(); });
  await A.click('[data-act="track-toome"]'); await B.click('[data-act="track-toome"]');
  await settle(A, 800);
  await until(B, () => __game.raceMode().view()?.vote?.kind === 'start', 20000);
  await A.keyboard.press('Digit1'); await sleep(400); await B.keyboard.press('Digit1');
  if (!(await until(A, () => __game.raceMode().view()?.on, 15000))) return false;
  if (want === 'count') { await sleep(800); return true; }
  if (want === 'grid') { const ok = await until(A, () => !!__game.raceMode().pin, 20000); await sleep(1500); return ok; }
  await until(A, () => __game.mp().serverNow() > __game.raceMode().view().tGreen + 600, 40000);
  await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp');
  return true;
}
if (ONLY.includes('race')) {
  console.log('\nOUT OF A RACE');
  // (who must be out afterwards; the rest may be either, and both pages must agree)
  const leaves = ['pillToome', 'pillRaadi', 'pillDrag', 'keyH', 'mapFar'];
  for (const ph of ['count', 'grid', 'race']) {
    for (const w of ['pillToome', 'pillRaadi', 'pillDrag', 'keyH', 'keyR', 'mapFar', 'garageDrive', 'garageRaadi', 'carChange', 'watchB', 'jumpB']) {
      const e0 = A.errs.length, name = `race ${ph} > ${w}`;
      if (!(await toPhase(ph))) { check(`${name}: the race began`, false); continue; }
      await ways[w]();
      await settle(A, 2500);
      const a = await A.evaluate(snap), mine = await raceOf(A, idA), theirs = await raceOf(B, idA);
      const out = mine !== 'in', bad = [];
      if (mine !== theirs) bad.push(`we say ${mine}, the other player says ${theirs}`);
      if (leaves.includes(w) && !out) bad.push('still in the race');
      if (out && (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid'))) bad.push('out of the race with its marks on');
      if (out && a.gridHold && a.stage !== 'count') bad.push('held on the grid');
      if (w === 'pillDrag' && a.drag !== 'line') bad.push('not on the strip\'s line');
      if (w === 'pillRaadi' && a.stage !== 'count') bad.push('not on the Majoraadi line');
      if (out && (a.stage === 'count' || a.stage === 'run' || a.drag !== 'off') && a.shown.includes('rlist')) bad.push('the race list open over another start line');
      if (a.watch) bad.push('watching');
      if (out && a.mode === 'drive' && a.stage !== 'count' && !a.dragPin) { const m = await moves(); if (m < 3) bad.push(`the car does not move (${m.toFixed(1)} m)`); }
      if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
      check(name, !bad.length, `${bad.join('; ')} :: ${mine} :: ${tell(a)}`);
    }
  }
  await endRace();
  await ways.pillToome(); await settle(A);
}

// ---------------------------------------------------------------- (arriving in the other city, used by 3 and 4)
const tln = (p) => p.evaluate(() => document.body.classList.contains('tln'));
const arrived = async (city) => {
  const ok = await until(A, (c) => window.__game?.race?.() && __game.mode === 'drive' && document.body.classList.contains('tln') === (c === 'tallinn') && __game.mp().online, 240000, city);
  await sleep(3000);
  if (ok) idA = await A.evaluate(() => __game.mp().id);
  return ok;
};
// (asked past the few seconds' cache the online list is kept in, worker/index.js: any other word in the address)
const rooms = async () => ({ tartu: (await (await fetch(`${base}/api/online?now=${Date.now()}`)).json()).total, tallinn: (await (await fetch(`${base}/api/online?city=tallinn&now=${Date.now()}`)).json()).total });
const who = async () => { const now = Date.now(), f = async (q) => (await (await fetch(`${base}/api/online?now=${now}${q}`)).json()).players.map((p) => `${p.name} ${p.at} ${Math.round((now - p.since) / 1000)}s`); return { tartu: await f(''), tallinn: await f('&city=tallinn') }; };
const cityCheck = async (name, city, e0, more = () => []) => {
  const ok = await arrived(city);
  if (!ok) { check(`${name}: arrived in ${city}`, false, await A.evaluate(() => `${location.search} ${window.__game?.mode}`).catch(() => 'page gone')); return null; }
  // (the room left behind lets its player go when the old page's socket closes: a few seconds are given, and what
  // is still there after them is named)
  const want = { tartu: city === 'tartu' ? 2 : 1, tallinn: city === 'tallinn' ? 1 : 0 };
  let r = await rooms();
  for (let t0 = Date.now(); (r.tartu !== want.tartu || r.tallinn !== want.tallinn) && Date.now() - t0 < 12000; await sleep(1000)) r = await rooms();
  // (come by the city button, the blur of the city left stays until this city's start is built, 17 s at most: #1153,
  // 30 Nov 2026. It is waited out here; what is judged is that it goes)
  await A.waitForFunction(() => !document.querySelector('#ghost, #cityfade') && !sessionStorage.getItem('kvissuroam.ghost'), null, { timeout: 30000 }).catch(() => {});
  const a = await A.evaluate(snap), x = await A.evaluate(() => ({ counts: __counts(), aside: window.__aside, ghost: !!sessionStorage.getItem('kvissuroam.ghost'), ghostEl: !!document.querySelector('#ghost, #cityfade'), ghosted: document.documentElement.classList.contains('ghosted'), url: location.search, on: !!__game.raceMode()?.view()?.on, knocked: __game.props().knockedCount() }));
  const bad = [];
  if (r.tartu !== want.tartu || r.tallinn !== want.tallinn) bad.push(`rooms ${JSON.stringify(r)}: ${JSON.stringify(await who())}`);
  if (x.counts.sockets !== 1) bad.push(`${x.counts.sockets} sockets open`);
  if (x.aside) bad.push('the other-tab question was shown');
  if (x.ghost || x.ghostEl || x.ghosted) bad.push('the copy of the old page (or its blur) is still there');
  if (/[?&](go|drive|track)=/.test(x.url)) bad.push(`address ${x.url}`);
  if (a.race.ghost || a.race.holding || a.race.pin || a.body.includes('racegrid') || a.body.includes('racelist')) bad.push('race marks came along');
  if (a.watch || a.lap) bad.push('a lap or a watch came along');
  bad.push(...more(a, x));
  if (A.errs.length > e0) bad.push(`page errors: ${A.errs.slice(e0).join(' | ')}`);
  check(name, !bad.length, `${bad.join('; ')} :: ${tell(a)}`);
  return a;
};
// ---------------------------------------------------------------- 3. after the finish of a race
if (ONLY.includes('finish')) {
  console.log('\nAFTER THE FINISH');
  // (a record lap of 26 Nov as it came from a player's browser, played in real time from the lights, as
  // tools/race-live-test.mjs does; the other racer stays on the grid and is put out for standing)
  const raw = gunzipSync(fs.readFileSync(new URL('./fixtures/replays/f40.gz', import.meta.url))).toString().split(',').map(Number);
  const pts = []; { let x = 0, z = 0; for (let i = 0; i < raw[3]; i++) { x += raw[4 + i * 21] / 100; z += raw[4 + i * 21 + 1] / 100; pts.push([+x.toFixed(2), +z.toFixed(2)]); } }
  await endRace(); await drive(); await A.click('[data-act="track-toome"]'); await settle(A);
  await garage(); await A.evaluate(() => __game.setCar('f40', true)); await sleep(1200); await A.click('#drive'); await until(A, () => __game.mode === 'drive', 8000);
  if (await toPhase('grid')) {
    await A.evaluate(({ pts }) => {
      const car = __game.car, rm = __game.raceMode();
      let path = null, t0 = 0, cur = null, yaw = car.yaw;
      const at = (t) => { const k = Math.min(path.length - 1.001, Math.max(0, t / 0.1)), i = Math.floor(k), f = k - i, a = path[i], q = path[i + 1]; const dx = q[0] - a[0], dz = q[1] - a[1]; return { x: a[0] + dx * f, z: a[1] + dz * f, yaw: Math.hypot(dx, dz) > 0.01 ? Math.atan2(dx, -dz) : null, v: Math.hypot(dx, dz) / 0.1 }; };
      const keys = ['x', 'z', 'yaw', 'vx', 'vy', 'yawRate'];
      const tick = () => {
        if (window.__playStop) { for (const k of keys) delete car[k]; Object.assign(car, { x: cur.x, z: cur.z, yaw, vx: 0, vy: 0, yawRate: 0 }); window.__playStop = 'done'; return; }
        requestAnimationFrame(tick);
        if (!path) {
          if (rm.pin) return;
          const g = [car.x, car.z], to = pts[0], L = Math.hypot(to[0] - g[0], to[1] - g[1]); path = [];
          for (let t = 0; ; t += 0.1) { const d = 3 * t * t; if (d >= L) break; path.push([g[0] + (to[0] - g[0]) * d / L, g[1] + (to[1] - g[1]) * d / L]); }
          path.push(...pts);
          const e = pts.at(-1), q = pts.at(-2);
          for (let i = 1; i <= 40; i++) path.push([e[0] + (e[0] - q[0]) * i, e[1] + (e[1] - q[1]) * i]);
          t0 = performance.now(); cur = at(0);
          const v = { x: () => cur.x, z: () => cur.z, yaw: () => yaw, vx: () => cur.v, vy: () => 0, yawRate: () => 0 };
          for (const k of keys) Object.defineProperty(car, k, { get: v[k], set() {}, configurable: true });
        }
        cur = at((performance.now() - t0) / 1000);
        if (cur.yaw != null) yaw = cur.yaw;
      };
      requestAnimationFrame(tick);
      // (a key now and then: a car nobody touches is parked)
      window.__playKeys = setInterval(() => { window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW' })); window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyW' })); }, 5000);
    }, { pts });
    const fin = await until(A, (id) => { const x = __game.raceMode().view()?.racers?.find((q) => q.id === id) || __game.raceMode().view()?.last?.racers?.find((q) => q.id === id); return x && (x.ms != null || x.out); }, 240000, idA);
    await A.evaluate(() => { window.__playStop = true; clearInterval(window.__playKeys); window.dispatchEvent(new KeyboardEvent('keyup', { code: 'KeyW' })); });
    await until(A, () => window.__playStop === 'done', 5000);
    const how = await A.evaluate((id) => { const v = __game.raceMode().view(), x = v?.racers?.find((q) => q.id === id) || v?.last?.racers?.find((q) => q.id === id); return x ? (x.ms != null ? `finished ${x.ms}` : `out:${x.out}`) : 'not in'; }, idA);
    if (check('the recorded lap was taken as a finish', fin && how.startsWith('finished'), how)) {
      await until(B, () => !__game.raceMode().view()?.on, 90000);
      await sleep(1500);
      const judge = async (name, more = () => []) => {
        await settle(A, 2000);
        const a = await A.evaluate(snap), bad = [];
        if (a.race.ghost || a.race.holding || a.race.pin || a.gridHold && a.stage !== 'count' || a.body.includes('racegrid')) bad.push('race marks after the race');
        if ((a.stage === 'count' || a.stage === 'run' || a.drag !== 'off') && (a.shown.includes('rlist') || a.body.includes('racelist'))) bad.push('the results open over another start line');
        if (a.mode === 'drive' && a.stage !== 'count' && !a.dragPin) { const m = await moves(); if (m < 3) bad.push(`the car does not move (${m.toFixed(1)} m)`); }
        bad.push(...more(a));
        check(name, !bad.length, `${bad.join('; ')} :: ${tell(a)}`);
      };
      const e0 = A.errs.length;
      await judge('after the finish: free to drive on', (a) => (a.shown.includes('rlist') ? [] : ['no results shown']));
      await A.click('[data-act="track-raadi"]'); await judge('after the finish > Majoraadi', (a) => (a.stage === 'count' && a.tyres === 'gravel' ? [] : ['not on the Majoraadi line']));
      await A.click('[data-act="track-drag"]'); await judge('after the finish > drag strip', (a) => (a.drag === 'line' ? [] : ['not on the strip\'s line']));
      await A.click('[data-act="track-toome"]'); await judge('after the finish > Toomemägi', (a) => (a.stage === 'idle' && a.drag === 'off' ? [] : ['not at Toomemägi']));
      check('after the finish: the next race can be voted', await until(B, () => __game.raceMode().view()?.vote?.kind === 'start', 30000));
      check('after the finish: no page errors', A.errs.length === e0, A.errs.slice(e0).join(' | '));
      const e1 = A.errs.length;
      await A.click('[data-act="city"]'); await sleep(600); try { await A.click('[data-act="city"]', { timeout: 2000 }); } catch { /* one tap was enough */ }
      await cityCheck('after the finish > city button > Tallinn', 'tallinn', e1, (a, x) => (x.on || a.shown.includes('rlist') ? ['Tartu\'s race or its results in Tallinn'] : []));
      await A.click('[data-act="city"]'); await arrived('tartu');
    }
  } else check('finish: a race began', false);
  await endRace();
}

// ---------------------------------------------------------------- 4. the two cities
if (ONLY.includes('city')) {
  console.log('\nTHE TWO CITIES');
  await ways.pillToome(); await settle(A);
  // from a Majoraadi run, on its gravel tyres, with things knocked over here and a lap waiting to be sent
  await A.click('[data-act="track-raadi"]'); await settle(A);
  await until(A, () => __game.stage().phase === 'count' && __game.stage().bales.built, 30000);
  await A.evaluate(() => { __game.stage().countLeft = 0.4; }); await until(A, () => __game.stage().phase === 'run', 30000);
  const fakeLap = JSON.stringify([{ car: 'impreza', ms: 123456, at: new Date().toISOString(), name: 'SubjectA', track: 'toomemagi' }]);
  await A.evaluate((lap) => { sessionStorage.setItem('streetlap.knocked', JSON.stringify({ '3_5:0': [0, 0, 0, 0, 0, 0, 1], '3_5:1': [0, 0, 0, 0, 0, 0, 1] })); localStorage.setItem('kvissuroam.pendingLaps', lap); }, fakeLap);
  let e0 = A.errs.length, r0 = A.reqs.length;
  const myCar = await A.evaluate(() => __game.car.spec.id);
  await A.click('[data-act="city"]');
  await cityCheck('Majoraadi run > city button > Tallinn', 'tallinn', e0, (a, x) => {
    const bad = [];
    if (a.tyres !== 'road') bad.push('Majoraadi\'s gravel tyres came along');
    if (a.car !== myCar) bad.push(`car ${a.car}, was ${myCar}`);
    if (x.knocked) bad.push(`${x.knocked} of Tartu's knocked-over things lie in Tallinn`);
    if (a.stage !== 'idle' || a.drag !== 'off') bad.push('a stage or the strip in Tallinn');
    return bad;
  });
  await sleep(4000);
  check('a lap waiting in Tartu is not sent to Tallinn\'s room', !A.reqs.slice(r0).some((q) => q.startsWith('POST /api/lap')) && (await A.evaluate(() => localStorage.getItem('kvissuroam.pendingLaps'))) === fakeLap, A.reqs.slice(r0).filter((q) => /lap/.test(q)).join(' '));
  check('Tallinn asks its own room for the lap ticket', A.reqs.slice(r0).some((q) => q.startsWith('GET /api/ticket?city=tallinn')) && !A.reqs.slice(r0).some((q) => q === 'GET /api/ticket'), A.reqs.slice(r0).filter((q) => /ticket/.test(q)).join(' '));
  // the garage with the other city's tracks up: Esc and G go back to the car, here
  for (const key of ['Escape', 'KeyG']) {
    await garage(); await A.click('.tcity [data-city="tartu"]'); await sleep(800);
    await A.keyboard.press(key); await sleep(3500);
    const s = await A.evaluate(() => ({ tln: document.body.classList.contains('tln'), mode: window.__game?.mode, away: __game.board().away?.city || null })).catch(() => null);
    check(`${key} in Tallinn's garage with Tartu's tracks up goes back to the car`, s && s.tln && s.mode === 'drive' && !s.away, JSON.stringify(s));
    if (!s) await arrived(await tln(A) ? 'tallinn' : 'tartu');
  }
  // by the garage to Majoraadi in Tartu (the old page's copy stays up through the load)
  e0 = A.errs.length; r0 = A.reqs.length;
  await garage(); await A.click('.tcity [data-city="tartu"]'); await sleep(800); await A.click('#trackpick [data-track="raadi"]'); await sleep(500); await A.click('#drive');
  await cityCheck('Tallinn garage > Majoraadi picked > DRIVE > Tartu', 'tartu', e0, (a) => (a.stage === 'count' && a.tyres === 'gravel' ? [] : ['not on the Majoraadi line on gravel tyres']));
  check('back in Tartu the waiting lap goes to Tartu\'s room', await until(A, () => !localStorage.getItem('kvissuroam.pendingLaps') || localStorage.getItem('kvissuroam.pendingLaps') === '[]', 15000) && A.reqs.slice(r0).some((q) => q === 'POST /api/lap'), A.reqs.slice(r0).filter((q) => /lap/.test(q)).join(' '));
  // (a page that came by the garage, left by the city button: the fade between pages is given up, and that is no error)
  e0 = A.errs.length;
  await A.click('[data-act="city"]');
  await cityCheck('came by the garage > city button > Tallinn', 'tallinn', e0);
  e0 = A.errs.length;
  await garage(); await A.click('.tcity [data-city="tartu"]'); await sleep(800); await A.click('#trackpick [data-track="toome"]'); await sleep(500); await A.click('#drive');
  await cityCheck('Tallinn garage > Toomemägi picked > DRIVE > Tartu', 'tartu', e0, (a) => (a.stage === 'idle' && a.tyres === 'road' ? [] : ['not at Toomemägi on road tyres']));
  // from the grid of a race: the room lets the racer go, the race does not come along
  if (await toPhase('grid')) {
    e0 = A.errs.length;
    const t0 = Date.now();
    await A.click('[data-act="city"]'); await sleep(600); try { await A.click('[data-act="city"]', { timeout: 3000 }); } catch { /* one tap was enough */ }
    const gone = await until(B, (id) => { const x = __game.raceMode().view()?.racers?.find((q) => q.id === id); return !x || !!x.out; }, 15000, idA);
    check('a racer who leaves for Tallinn from the grid is out of the race in Tartu within seconds', gone, `${Date.now() - t0} ms`);
    await cityCheck('race grid > city button > Tallinn', 'tallinn', e0, (a, x) => (x.on ? ['Tartu\'s race is on in Tallinn'] : []));
    await endRace();
  } else check('city: a race began for the leaving test', false);
  // there and back by the city button, several times
  for (let k = 0; k < 4; k++) {
    e0 = A.errs.length;
    const to = (await tln(A)) ? 'tartu' : 'tallinn';
    await A.click('[data-act="city"]');
    await cityCheck(`city button, trip ${k + 1} > ${to}`, to, e0, (a) => (a.car === myCar && a.tyres === 'road' ? [] : [`car ${a.car} on ${a.tyres} tyres`]));
  }
  if (await tln(A)) { await A.click('[data-act="city"]'); await arrived('tartu'); }
  // watching a player through their moves, until they leave for the other city
  await until(A, (id) => !!__game.mp().poseOf(id), 20000, idB); await sleep(1500);
  await A.evaluate((id) => __game.watch().start(id), idB);
  if (await until(A, () => __game.watch().active, 8000)) {
    const follows = async () => { await sleep(5000); return A.evaluate((id) => { const g = __game, q = g.mp().poseOf(id), c = g.camera.position; return !!g.watch().active && !!q && Math.hypot(c.x - q[0], c.z - q[1]) < 40; }, idB); };
    await B.click('[data-act="track-raadi"]'); check('watching: the watched player is followed to Majoraadi', await follows());
    await B.click('[data-act="track-drag"]'); check('watching: and to the drag strip', await follows());
    await B.click('[data-act="track-toome"]'); check('watching: and back to Toomemägi', await follows());
    const own = await A.evaluate(() => [__game.car.x, __game.car.z]);
    await B.click('[data-act="city"]');
    const ended = await until(A, () => !__game.watch().active, 20000);
    await sleep(1500);
    const a = await A.evaluate(snap);
    check('watching: ends when the watched player leaves for the other city, back in one\'s own car', ended && !a.watch && !a.body.includes('watching') && a.cam < 60 && Math.hypot(a.x - own[0], a.z - own[1]) < 5 && (await moves()) > 3, tell(a));
    // (the helper comes back for what follows)
    await until(B, () => window.__game?.mode === 'drive' && document.body.classList.contains('tln') && __game.mp().online, 240000);
    await B.click('[data-act="city"]');
    await until(B, () => window.__game?.mode === 'drive' && !document.body.classList.contains('tln') && __game.mp().online, 240000);
    idB = await B.evaluate(() => __game.mp().id);
    await B.click('[data-act="track-toome"]'); await sleep(3000);
  } else check('watching: began', false);
}

// ---------------------------------------------------------------- 5. many rounds on one page: nothing grows
if (ONLY.includes('rounds')) {
  console.log('\nMANY ROUNDS ON ONE PAGE');
  const sample = async (tag) => {
    await drive(); await A.click('[data-act="track-toome"]'); await settle(A, 2500);
    await A.evaluate(() => { window.gc && gc(); __ft.length = 0; });
    await A.keyboard.down('ArrowUp'); await sleep(6000); await A.keyboard.up('ArrowUp');   // the same 6 s off the start each time
    const r = await A.evaluate(() => {
      const g = __game, info = g.renderer.info, f = [...__ft].sort((a, b) => a - b);
      // (nothing is drawn here, so the card's own count of shapes stays empty: those the scene holds are counted)
      let objs = 0; const geos = new Set(), mats = new Set();
      g.scene.traverse((o) => { objs++; if (o.geometry) geos.add(o.geometry); for (const m of o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : []) mats.add(m); });
      return { ...__counts(), geometries: geos.size, materials: mats.size, pictures: info.memory.textures, sceneObjects: objs, heapMB: Math.round(performance.memory.usedJSHeapSize / 1e6), frameMs: +f[f.length >> 1].toFixed(2), frame95Ms: +f[Math.floor(f.length * 0.95)].toFixed(2) };
    });
    console.log(`   ${tag.padEnd(8)} ${Object.entries(r).map(([k, v]) => `${k} ${v}`).join(' · ')}`);
    await A.click('[data-act="track-toome"]'); await settle(A, 500);
    return r;
  };
  const rows = [];
  const e0 = A.errs.length;
  for (let k = 0; k <= ROUNDS; k++) {
    if (k) {
      // the Majoraadi stage: its count, a few seconds of its run
      await A.click('[data-act="track-raadi"]'); await settle(A);
      await until(A, () => __game.stage().phase === 'count' && __game.stage().bales.built, 30000);
      await A.evaluate(() => { __game.stage().countLeft = 0.4; }); await until(A, () => __game.stage().phase === 'run', 20000);
      await A.keyboard.down('ArrowUp'); await sleep(2500); await A.keyboard.up('ArrowUp');
      // the drag strip: a practice run
      await A.click('[data-act="track-drag"]'); await settle(A);
      await A.keyboard.press('KeyP'); await until(A, () => __game.drag().phase === 'tree' && performance.now() > __game.drag().go, 30000);
      await A.keyboard.down('ArrowUp'); await A.keyboard.press('KeyA'); await sleep(2500); await A.keyboard.up('ArrowUp');
      // the garage: another car, the lap times, DRIVE at Toomemägi
      await garage();
      await A.evaluate((k) => __game.setCar(['m3', 'impreza', 'f40', 'w201'][k % 4]), k); await sleep(1200);
      await A.keyboard.press('KeyL'); await sleep(500); await A.keyboard.press('KeyL'); await sleep(200);
      await A.click('#trackpick [data-track="toome"]'); await sleep(200); await A.click('#drive'); await until(A, () => __game.mode === 'drive', 8000); await settle(A);
      // a jump by the map, a look at the other player
      await A.evaluate(() => __game.dropAt(70, 0)); await settle(A);
      await A.evaluate((id) => __game.watch().start(id), idB); await sleep(2500); await A.evaluate(() => __game.watch().stop()); await settle(A, 500);
      // a race voted in, left on its grid by the Majoraadi button
      if (await toPhase('grid')) { await A.click('[data-act="track-raadi"]'); await settle(A, 500); await endRace(); }
      // a lap begun and left by H
      await lapNear(A); await settle(A, 500);
      await A.keyboard.down('ArrowUp'); await until(A, () => __game.race().running, 30000); await sleep(1500); await A.keyboard.up('ArrowUp');
      await A.keyboard.press('KeyH'); await settle(A, 500);
    }
    rows.push(await sample(k ? `round ${k}` : 'before'));
  }
  // (the first rounds bring places, shaders and the four cars of the garage's part, one a round, which then stay:
  // growth is judged from the fourth round on, per round, against what one more round could honestly add)
  const k0 = Math.min(4, rows.length - 2), from = rows[k0], last = rows.at(-1), n = Math.max(1, rows.length - 1 - k0);
  const per = (k) => (last[k] - from[k]) / n;
  const LIMIT = { timeouts: 1, intervals: 0.2, listeners: 2, dom: 4, geometries: 4, materials: 4, pictures: 2, sceneObjects: 8, heapMB: 12 };
  for (const [k, lim] of Object.entries(LIMIT)) check(`rounds: ${k} do not grow by the round`, per(k) <= lim, `${from[k]} after round ${k0}, ${last[k]} after round ${rows.length - 1}: ${per(k).toFixed(1)} a round, limit ${lim}`);
  check('rounds: one socket, no new workers', last.sockets === 1 && last.workers === from.workers, `sockets ${last.sockets}, workers ${from.workers} > ${last.workers}`);
  check('rounds: the game\'s share of a frame is no longer than at the start', last.frameMs <= Math.max(rows[0].frameMs * 1.35, rows[0].frameMs + 1.5), `${rows[0].frameMs} ms before, ${last.frameMs} ms after`);
  check('rounds: no page errors', A.errs.length === e0, A.errs.slice(e0).join(' | '));
  if (per('listeners') > 2) console.log('   listeners by place:', JSON.stringify(await A.evaluate(() => Object.entries(__lsBy()).filter(([, n]) => n > 6).sort((a, b) => b[1] - a[1]).slice(0, 20))));
}

// ---------------------------------------------------------------- the connection lost on the grid (last: the server goes)
if (ONLY.includes('race') && dev) {
  console.log('\nTHE CONNECTION LOST ON THE GRID');
  if (await toPhase('grid')) {
    const had = await A.evaluate(() => document.body.classList.contains('racegrid'));
    try { process.kill(-dev.pid); } catch { /* gone */ }
    const ok = await until(A, () => !__game.mp().online && !document.body.classList.contains('racegrid') && !document.body.classList.contains('racelist'), 30000);
    check('the grid\'s marks go from the page with the connection', had && ok, `on the grid ${had}, ${JSON.stringify(await A.evaluate(() => [__game.mp().online, document.body.className]))}`);
  } else check('offline: a race began', false);
}

const failed = results.filter((r) => !r.ok);
console.log(`\n${results.length - failed.length} of ${results.length} checks passed${failed.length ? `, ${failed.length} FAILED:\n${failed.map((f) => `  ${f.name}`).join('\n')}` : ''}`);
if (A.errs.length || B.errs.length) console.log('page errors over the whole run:', [...new Set([...A.errs, ...B.errs])]);
await b.close();
process.exit(failed.length ? 1 : 0);
