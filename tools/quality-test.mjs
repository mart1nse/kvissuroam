// Drives the graphics governor (src/quality.js) with made-up frame times and checks it settles
// without flicker: node tools/quality-test.mjs
import { createGovernor, createQuality, deviceLadder, LADDER, softLevel } from '../src/quality.js';

let failed = 0;
const check = (ok, msg) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${msg}`); if (!ok) failed++; };

// cost(level) -> frame ms; runs seconds of frames, returns the level history
function run(levels, start, cost, seconds, jitter = 0.5, gpuCost = null) {
  const g = createGovernor({ levels, start });
  const moves = [];
  let t = 0, seed = 1;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  while (t < seconds * 1000) {
    const ms = Math.max(1, cost(g.level, t) + (rnd() - 0.5) * 2 * jitter);
    t += ms;
    const ch = g.feed(ms, gpuCost ? gpuCost(g.level, t) : null);
    if (ch) moves.push({ t: Math.round(t / 1000), ...ch });
  }
  return { g, moves };
}
// a screen at hz with vsync: the frame takes the next whole refresh after the work
const vsync = (hz, work) => { const r = 1000 / hz; return Math.ceil(work / r - 1e-6) * r; };

const N = deviceLadder({ dpr: 2, shadow: 2048, trees: 150, load: 1000 }).length;
check(N === LADDER.length, `desktop 2x ladder has every rung (${N})`);
check(deviceLadder({ dpr: 1, shadow: 1024, trees: 70, load: 520 }).length < N, 'phone ladder merges rungs it cannot use');

// 1. fast machine at 60 Hz: never moves
{ const { moves } = run(N, N - 1, () => vsync(60, 9), 120); check(moves.length === 0, `fast machine stays on top (${moves.length} moves)`); }

// 2. slow GPU: work falls 30% per rung down; must come down to a rung that holds 60 and stay
{
  const work = (l) => 14 * 1.3 ** (l - 3);         // rung 3 and below hold 60 Hz
  const { g, moves } = run(N, N - 1, (l) => vsync(60, work(l)), 600);
  const late = moves.filter((m) => m.t >= 200).length;
  check(g.level >= 2 && g.level <= 3, `slow GPU settles on rung ${g.level} (moves: ${moves.map((m) => `${m.t}s ${m.from}->${m.to}`).join(', ')})`);
  // (a rung that failed is barred 1, 4 and then 15 minutes, never for the visit: one try and its fall in the last 400 s)
  check(late <= 2, `and stops moving but for one try after its bar (${late} moves after 200 s)`);
}

// 3. very slow (software rendering, 8 fps on top): drops fast, two rungs at a time
{
  const { g, moves } = run(N, N - 1, (l) => 125 * 0.75 ** (N - 1 - l), 120);
  check(moves[0]?.to === N - 3, 'very slow frames skip a rung');
  check(g.level <= 3, `software rendering reaches the bottom rungs (${g.level}) in 2 min`);   // (3: the same rung as 2 was before the extra low rung went in under it)
}

// 4. battery saver: 30 Hz whatever we do; must not stay low
{
  const { g, moves } = run(N, N - 1, () => vsync(30, 5), 600, 0.2);
  check(g.level >= N - 2, `30 Hz cap ends near the top (rung ${g.level}, ${moves.length} moves: ${moves.map((m) => `${m.t}s ${m.from}->${m.to} ${m.why}`).join(', ')})`);
}
// 4b. the battery saver is told to the player; when the charger goes in (recheck) a machine too slow for the
// top rung is free to step down again
{
  const work = (l) => 14 * 1.3 ** (l - 6);         // rung 6 and below hold 60 Hz
  const g = createGovernor({ levels: N, start: N - 1 });
  const moves = [];
  let t = 0;
  for (; t < 60000; t += 1000 / 30) g.feed(1000 / 30);
  check(g.capped > 28 && g.capped < 32 && g.level === N - 1, `30 Hz cap is reported, back on the top rung (${g.capped.toFixed(1)} fps, rung ${g.level})`);
  g.recheck();
  while (t < 300000) { const ms = vsync(60, work(g.level)); t += ms; const ch = g.feed(ms); if (ch) moves.push(`${Math.round(t / 1000)}s ${ch.from}->${ch.to} ${ch.why}`); }
  check(g.capped === 0 && g.level <= 6 && g.level >= 5, `cap gone with the charger in: settles on rung ${g.level} (${moves.join(', ')})`);
}

// 5. borderline: one rung up is just too slow; must not keep flickering
{
  const { moves } = run(N, 4, (l) => (l >= 5 ? 26 : 16.67), 900);
  const ups = moves.filter((m) => m.to > m.from).length;
  check(ups <= 3, `borderline rung tried at most three times in 15 min (${ups} tries)`);
}

// 6. 120 Hz screen, heavy top rung at 70 fps: fine, stays
{ const { moves } = run(N, N - 1, () => vsync(120, 13), 120); check(moves.length === 0, '70 fps on 120 Hz stays on top'); }

// 7. machine gets busy then free again (another app): goes down, comes back up later
{
  const { g, moves } = run(N, N - 1, (l, t) => (t > 30000 && t < 90000 ? vsync(60, 22 * 1.3 ** (l - (N - 1))) : vsync(60, 9)), 400);
  check(moves.some((m) => m.to < m.from) && g.level === N - 1, `recovers after a busy minute (rung ${g.level}, ${moves.length} moves)`);
}

// 8. hitches (streaming, GC) on a fast machine: no step down
{ const { moves } = run(N, N - 1, (l, t) => (Math.floor(t / 16.67) % 40 === 0 ? 120 : 16.67), 120); check(moves.length === 0, 'occasional long frames do not count'); }

// 9. the graphics card nearly full but keeping up (Martin's Chrome, 13.8 of 16.7 ms): stays on top
{ const { moves } = run(N, N - 1, () => 16.67, 300, 0.3, () => 13.8); check(moves.length === 0, 'card at 83% stays on top'); }

// 10. the card falls behind (after a tab switch): steps down until the card keeps up, then climbs back once the warm-up
// is over, and stays. A card at its limit while the frames still come at 60 moves no rung (19 Dec 2026: Martin's Mac's
// timer reads at its limit on smooth runs; the mirror and the sharpness steps answer that, src/hold.js, src/dynres.js)
{
  const card = (l, t) => 13.8 * 1.25 ** (l - (N - 1)) * (t < 20000 ? 1.5 : 1);
  const { g, moves } = run(N, N - 1, (l, t) => vsync(60, card(l, t)), 300, 0.3, card);
  const down = moves.filter((m) => m.to < m.from).length;
  check(down >= 1 && moves[0].t < 10, `steps down within seconds when the card falls behind (${moves.map((m) => `${m.t}s ${m.from}->${m.to} ${m.why}`).join(', ')})`);
  check(g.level === N - 1, `back on top after the warm-up (rung ${g.level})`);
  const ontime = run(N, N - 1, () => 16.67, 120, 0.3, () => 16.4);
  check(ontime.moves.length === 0, `a card timed at its limit with every frame on time moves no rung (${ontime.moves.length} moves)`);
}

// 11. a card that can't hold the top rung at all: settles one down, tries again only after its bar
{
  const card = (l) => 18 * 1.25 ** (l - (N - 1));
  const { g, moves } = run(N, N - 1, (l) => vsync(60, card(l)), 900, 0.3, card);
  check(g.level === N - 2 && moves.length <= 7, `card too slow for the top settles one down (rung ${g.level}, ${moves.length} moves)`);
}


// 12. the sharpest rungs (twice the pixels across) need the card well under its limit: Martin's MacBook, 26 Nov 2026,
// card 10 to 12 of 16.7 ms on the top rung with every frame on time, "stutters came back"; on MEDIUM "buttery smooth".
// (sharp: the top rung only, as on a 2x desktop ladder)
function runSharp(start, card, seconds = 300, timed = true) {
  const g = createGovernor({ levels: N, start, sharp: N - 1 });
  const moves = [];
  for (let t = 0; t < seconds * 1000; t += 16.67) { const ch = g.feed(16.67, timed ? card(g.level, t) : null); if (ch) moves.push(`${Math.round(t / 1000)}s ${ch.from}->${ch.to} ${ch.why}`); }
  return { g, moves };
}
{
  const mac = (l) => (l === N - 1 ? 11 : 7);
  const a = runSharp(N - 1, mac);
  // (55 % until 19 Dec 2026; 75 % since: his 11 of 16.7 ms is held, the mirror and the sharpness steps watch its late frames)
  check(a.g.level === N - 1 && a.moves.length === 1, `Mac at 11 of 16.7 ms: a start saved on the top rung begins one below and climbs back (rung ${a.g.level}; ${a.moves.join(', ')})`);
  const b = runSharp(N - 1, () => 5);
  check(b.g.level === N - 1 && b.moves.length === 1, `a card with room to spare climbs to the top rung and holds it (rung ${b.g.level}; ${b.moves.join(', ')})`);
  const c = runSharp(N - 1, () => 5, 300, false);
  check(c.g.level === N - 2 && c.moves.length === 0, `no card timer (Safari): not on the top rung (rung ${c.g.level})`);
  // a scene that grows heavier on the top rung (a crowd at a race finish): one step down, no flicker after
  const d = runSharp(N - 1, (l, t) => (l === N - 1 ? (t < 60000 ? 6 : 13.5) : t < 60000 ? 4 : 8.5));
  check(d.g.level === N - 2 && d.moves.length === 2 && /sharp$/.test(d.moves[1]), `the card climbs past 75% on the top rung: one rung down and stays (${d.moves.join(', ')})`);
}

// 12. the saved levels of a visit are there on every later visit, also the ones kept under the keys of
// before the extra low rung. (They were read from the old key once and never written under the new one:
// from the second visit on a phone had forgotten the level it must stay under after running out of
// memory, and an iPhone 13 reloaded itself drive after drive, 21 Nov 2026.)
{
  const mem = new Map();
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  // (this tab's own store: a page that died on screen and loads again in the same tab finds its mark there)
  const tab = new Map();
  globalThis.sessionStorage = { getItem: (k) => (tab.has(k) ? tab.get(k) : null), setItem: (k, v) => tab.set(k, String(v)), removeItem: (k) => tab.delete(k) };
  // (a computer's ladder with the rungs of less sharpness: its saved levels name it so, see 12b)
  const caps = { dpr: 1.5, shadow: 1024, trees: 70, load: 520 }, id = `${caps.dpr}/${caps.shadow}/${caps.trees}/${caps.load}/soft`;
  const hooks = () => ({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: {} }, sun: { shadow: { mapSize: { x: 0, set() {} }, map: null } }, quality: {}, setTrees() {} });
  const visit = () => { const q = createQuality(hooks(), caps, {}); mem.delete('kvissuroam.alive2'); tab.delete('kvissuroam.alive2'); return q; };     // (closed in the ordinary way: the mark of being on screen goes)
  mem.set('kvissuroam.gfxCap', JSON.stringify({ ladder: id, level: 2 }));
  mem.set('kvissuroam.gfxAuto2', JSON.stringify({ ladder: id, level: 1 }));
  const caps3 = [visit().cap, visit().cap, visit().cap];
  check(caps3.every((c) => c === 3), `a cap saved before the extra low rung holds on every later visit, one level up (${caps3.join(', ')})`);
  check(JSON.parse(mem.get('kvissuroam.gfxAuto3') || '{}').level === 2, `and so does the level the device held steady (${mem.get('kvissuroam.gfxAuto3')})`);
  // a page that died on screen: one level under where it died; again within half an hour: two under
  mem.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6 }));
  const a = visit().cap;
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 5 }));
  const b = visit().cap;
  check(a === 5 && b === 3, `a crash caps one level lower, a second one soon after two (${a}, ${b})`);
  // the clues the mark carried come out for the stats (24 Nov 2026), and an old mark without them still works
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 4, s: 700, heap: 520, tex: 260 }));
  const d = visit().death;
  check(d && d.level === 4 && d.s === 700 && d.heap === 520 && d.tex === 260 && d.cap === 2, `a death's clues reach the stats (${JSON.stringify(d)})`);
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: id, level: 5 }));
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 3 }));
  const d2 = visit().death;
  check(d2 && d2.s === null && d2.heap === null && d2.cap === 2, `an old mark without clues (${JSON.stringify(d2)})`);
  check(visit().death === null, 'no death after a visit that closed in the ordinary way');
  // a level picked by hand on an iPhone gives way to AUTO after a page that surely died on it (28 Dec 2026: five times in one morning on HIGH), and is there again when picked again
  const picked = (pick, mark, o = { phone: true, givesWay: true }) => {
    mem.clear(); tab.clear();
    const pid = `${caps.dpr}/${caps.shadow}/${caps.trees}/${caps.load}`;
    mem.set('kvissuroam.gfx', pick);
    if (mark) (mark.shared ? mem : tab).set('kvissuroam.alive2', JSON.stringify({ ladder: pid, level: 6, t: Date.now() - (mark.ago || 3000) }));
    const q = createQuality(hooks(), caps, o);
    mem.delete('kvissuroam.alive2'); tab.delete('kvissuroam.alive2');
    return q;
  };
  const high = picked('high', {});
  check(high.mode === 'auto' && high.gaveWay === 'high' && high.level <= high.cap && mem.get('kvissuroam.gfx') === 'auto', `iPhone: HIGH gives way to AUTO after a page that died on it (level ${high.level}, cap ${high.cap})`);
  high.setMode('high');
  check(high.mode === 'high' && mem.get('kvissuroam.gfx') === 'high', 'and can be picked again');
  check(picked('high', null).mode === 'high', 'HIGH stays HIGH after a page that closed in the ordinary way');
  check(picked('high', { shared: true, ago: 60000 }).mode === 'high' && picked('high', { ago: 5 * 60000 }).mode === 'high', 'and after a mark that may be a browser closed from the app switcher');
  // and a mark in the browser's store alone, found by a new tab, lowers nothing there: a browser closed from the app switcher leaves it (28 Dec 2026)
  const shut = picked('auto', { shared: true, ago: 60000 }), lostTab = picked('auto', { shared: true, ago: 60000 }, { phone: true });
  check(shut.cap === null && !shut.crashed && shut.death?.doubtful && lostTab.cap === 5 && lostTab.crashed, `iPhone: a mark found in a new tab is no crash (cap ${shut.cap}; a computer's still is, cap ${lostTab.cap})`);
  check(picked('auto', { ago: 5 * 60000 }).cap === 5, 'its own tab\'s is, however long it lay there');
  check(picked('low', {}).mode === 'low', 'LOW is under any cap and stays');
  check(picked('high', {}, { phone: true }).mode === 'high', 'other phones and computers keep what was picked');
  const lost = picked('high', null, { phone: true, givesWay: true, gone: { s: 20, clue: { level: 7, tex: 200 } } });
  check(lost.mode === 'auto' && lost.gaveWay === 'high', 'graphics taken away on screen count as such a page');
  mem.clear(); tab.clear();
  // another window of the game on screen beside this one (Martin's Mac, 26 Nov 2026): its mark in the browser's
  // store, written a moment ago, is no crash; one nobody has written for a minute is (a tab opened after a death);
  // a mark of the old kind, with no time, from another tab is not taken for one either
  mem.clear(); tab.clear();
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, t: Date.now() - 4000 }));
  const w = visit();
  check(w.death === null && w.cap === null, `a second window of the game on screen is no crash (${JSON.stringify(w.death)}, cap ${w.cap})`);
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, t: Date.now() - 60000 }));
  const o = visit();
  check(o.death && o.death.level === 6 && o.cap === 5, `a mark nobody wrote for a minute is a crash (${JSON.stringify(o.death)})`);
  mem.clear();
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6 }));
  check(visit().death === null, 'an old mark of another tab, with no time, is no crash');
  // and a visit on screen keeps both marks, the tab's and the browser's, with the time
  mem.clear(); tab.clear();
  createQuality(hooks(), caps, {});
  const both = [mem.get('kvissuroam.alive2'), tab.get('kvissuroam.alive2')].map((m) => JSON.parse(m || '{}'));
  check(both.every((m) => m.level >= 0 && m.t > 0), `a page on screen marks this tab and the browser (${JSON.stringify(both)})`);
  // a tab standing aside while another plays (src/onetab.js) draws no frames: it keeps no mark to go stale, and
  // marks again when it plays
  mem.clear(); tab.clear();
  const q = createQuality(hooks(), caps, {});
  q.setAside(true);
  check(!mem.get('kvissuroam.alive2') && !tab.get('kvissuroam.alive2'), 'a tab aside keeps no mark');
  q.setAside(false);
  check(!!mem.get('kvissuroam.alive2') && !!tab.get('kvissuroam.alive2'), 'and marks again when it plays');
  // Android (Martin 2026-11-28): a mark found only in the browser's store is Android closing the browser, not a crash;
  // one in this tab still is, on a page loaded again (`reloaded`, the last case here). iPhones and desktops as before.
  mem.clear(); tab.clear();
  const droid = (o) => { const q = createQuality(hooks(), caps, { android: true, reloaded: true, ...o }); mem.delete('kvissuroam.alive2'); tab.delete('kvissuroam.alive2'); return q; };
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 60000 }));
  const a1 = droid();
  check(a1.cap === null && !a1.crashed && a1.death?.doubtful, `Android: a mark left in the browser's store with 150 MB is no crash (cap ${a1.cap})`);
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 520, t: Date.now() - 60000 }));
  tab.set('kvissuroam.open', '1');
  const a2 = droid();
  check(a2.cap === null && !a2.crashed, `Android: nor with 520 MB held (cap ${a2.cap})`);
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 12000 }));
  tab.set('kvissuroam.open', '1');
  const a3 = droid();
  check(a3.cap === 5 && a3.crashed, `Android: a page that died and was loaded again in its own tab is (cap ${a3.cap})`);
  // (25 Dec 2026, Martin's Xiaomi: "i think i have not seen it close itself to be honest") all of that is there as well when
  // Chrome was stopped in the background and opened its tabs again within a minute and a half, but nobody loaded the page again
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 12000 }));
  tab.set('kvissuroam.open', '1');
  const a13 = droid({ reloaded: false });
  check(a13.cap === null && !a13.crashed && a13.death?.doubtful, `Android: Chrome stopped and opened again is no crash (cap ${a13.cap})`);
  // (20 Dec 2026) the same, but the tab's page had closed in the ordinary way (its `pagehide` took the open flag away):
  // Android's storage kept the mark, no crash
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 520, t: Date.now() - 12000 }));
  const a9 = droid();
  check(a9.cap === null && !a9.crashed && a9.death?.doubtful, `Android: a fresh heavy mark in a tab whose page closed is no crash (cap ${a9.cap})`);
  check(tab.get('kvissuroam.open') === '1', 'and the page marks its tab open');
  // a cap kept by one of Android's older rules is forgotten there, one written by today's is kept; not Android keeps both
  mem.clear(); tab.clear();
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: id, level: 2, t: 1, v: 3 }));
  const a10 = droid();
  check(a10.cap === null && !mem.get('kvissuroam.gfxCap2'), `Android: an old cap is forgotten (cap ${a10.cap})`);
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: id, level: 2, t: 1, v: 4 }));
  const a11 = droid();
  check(a11.cap === 2, `Android: a cap written since is kept (cap ${a11.cap})`);
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: id, level: 2, t: 1, v: 2 }));
  const a12 = visit();
  check(a12.cap === 2, `not Android: an old cap is kept (cap ${a12.cap})`);
  // (18 Dec 2026) a mark Android kept because it saved the removal too late: in this tab, but written minutes before
  // the start, or in a tab Chrome put away and opened again, is no crash; nor one with no time
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 5 * 60000 }));
  const a5 = droid();
  check(a5.cap === null && !a5.crashed && a5.death?.doubtful, `Android: this tab's mark written 5 min before is no crash (cap ${a5.cap})`);
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 12000 }));
  const a6 = droid({ discarded: true });
  check(a6.cap === null && !a6.crashed, `Android: nor in a tab Chrome put away (cap ${a6.cap})`);
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150 }));
  const a7 = droid();
  check(a7.cap === null && !a7.crashed, `Android: nor a mark with no time (cap ${a7.cap})`);
  mem.clear(); tab.clear();
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 520, t: Date.now() - 30 * 60000 }));
  const a8 = droid();
  check(a8.cap === null && !a8.crashed, `Android: a heavy mark half an hour old is no crash either (cap ${a8.cap})`);
  mem.clear(); tab.clear();
  mem.set('kvissuroam.alive2', JSON.stringify({ ladder: id, level: 6, heap: 150, t: Date.now() - 60000 }));
  const a4 = visit();
  check(a4.cap === 5, `not Android: the same mark still caps (cap ${a4.cap})`);
  // a page opened behind another tab was never on screen: no mark until somebody looks at it (25 Dec 2026)
  mem.clear(); tab.clear();
  const heard = {}, hear = (t, f) => { (heard[t] ||= []).push(f); }, say = (t) => { for (const f of heard[t] || []) f({}); };
  globalThis.document = { hidden: true, addEventListener: hear }; globalThis.addEventListener = hear;
  createQuality(hooks(), caps, {});
  say('pageshow');
  check(!mem.get('kvissuroam.alive2') && !tab.get('kvissuroam.alive2'), 'a page opened behind another tab leaves no mark');
  document.hidden = false; say('visibilitychange');
  check(!!mem.get('kvissuroam.alive2') && !!tab.get('kvissuroam.alive2'), 'and has one once it is looked at');
  document.hidden = true; say('visibilitychange');
  check(!mem.get('kvissuroam.alive2') && !tab.get('kvissuroam.alive2'), 'and none again in the background');
  delete globalThis.document; delete globalThis.addEventListener;
  // a phone seen for the first time starts on the 4th rung; with a saved level, there
  mem.clear(); tab.clear();
  const p1 = createQuality(hooks(), caps, { phone: true });
  check(p1.level === 3, `a new phone starts on the 4th rung (${p1.level})`);
  mem.delete('kvissuroam.alive2'); tab.delete('kvissuroam.alive2');
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: id.replace('/soft', ''), level: 6 }));
  const p2 = createQuality(hooks(), caps, { phone: true });
  check(p2.level === 6, `a phone with a steady level saved starts there (${p2.level})`);
  delete globalThis.localStorage; delete globalThis.sessionStorage;
}

// 12b. Sharpness first on a computer (Martin, 15 Dec 2026): under the sharpest rung at full sharpness two rungs at 92 and
// 85 %, everything under them at 85 % at most; a phone's ladder, its ids and its saved levels exactly as before (his
// son's iPhone 13 must not start reloading); a computer's saved levels moved to the same rung, never a heavier one.
{
  const ids = (c) => `${c.dpr}/${c.shadow}/${c.trees}/${c.load}`;
  const phoneCaps = [{ dpr: 1.5, shadow: 1024, trees: 70, load: 520, far: 2600 }, { dpr: 1, shadow: 1024, trees: 70, load: 520, far: 2600 }];
  const old = (c) => LADDER.map((r) => ({ dpr: Math.min(r.dpr, c.dpr), shadow: Math.min(r.shadow, c.shadow), trees: Math.min(r.trees, c.trees), load: Math.min(r.load, c.load), far: Math.min(r.far ?? Infinity, c.far) }))
    .filter((l, i, a) => i === 0 || JSON.stringify(l) !== JSON.stringify(a[i - 1]));
  const bare = (l) => JSON.stringify({ dpr: l.dpr, shadow: l.shadow, trees: l.trees, load: l.load, far: l.far });
  for (const c of phoneCaps) {
    const p = deviceLadder(c);
    check(p.map(bare).join() === old(c).map(bare).join(), `a phone's ladder is the one of before (${c.dpr}x: ${p.length} rungs)`);
  }
  const desk = { dpr: 1, shadow: 2048, trees: 150, load: 1000, far: 5200 };
  const d = deviceLadder(desk, { soft: true }), top = d.length - 1;
  check(d.length === old(desk).length + 2, `a 1x computer has two rungs more (${old(desk).length} -> ${d.length})`);
  check(d[top].dpr === 1 && d[top - 1].dpr === 0.92 && d[top - 2].dpr === 0.85 && bare({ ...d[top - 1], dpr: 1 }) === bare(d[top]) && bare({ ...d[top - 2], dpr: 1 }) === bare(d[top]),
    `its first two steps down give up sharpness alone (${d.slice(-3).map((l) => l.dpr).join(', ')})`);
  check(d.slice(0, top - 2).every((l) => l.dpr <= 0.85), 'and every rung under them is drawn at 85 % at most');
  check(d.every((l, i) => i === 0 || l.dpr >= d[i - 1].dpr && l.shadow >= d[i - 1].shadow && l.trees >= d[i - 1].trees && l.load >= d[i - 1].load), 'each rung up is no lighter in anything than the one under it');
  check(d.slice(top - 2).every((l) => l.fx === 1), 'the rungs of less sharpness keep every effect (fx 1)');
  const fxOld = deviceLadder(desk).map((l) => l.fx).join(), fxNew = deviceLadder(desk, { soft: true }).filter((l, i, a) => i < top - 2 || i === top).map((l) => l.fx).join();
  check(fxOld === fxNew, `each old rung keeps its effects (${fxNew})`);
  const ret = deviceLadder({ ...desk, dpr: 2 }, { soft: true });
  check(ret.map((l) => l.dpr).join() === '0.5,0.6,0.75,0.85,0.85,0.85,0.85,0.92,1,1.25,1.5,2', `a 2x computer: 2, 1.5, 1.25, 1, then 92 and 85 % (${ret.map((l) => l.dpr).join()})`);
  // every saved level of the ladder before is moved to a rung with the same settings at the same or less sharpness
  for (const c of [desk, { ...desk, dpr: 2 }, { ...desk, dpr: 1.25 }, { dpr: 1, shadow: 2048, trees: 70, load: 1000, far: 5200 }]) {
    const a = deviceLadder(c), b = deviceLadder(c, { soft: true });
    const bad = a.map((r, i) => [r, b[softLevel(c, i)]]).filter(([r, n]) => !n || n.dpr > r.dpr || n.shadow !== r.shadow || n.trees !== r.trees || n.load !== r.load);
    const order = a.map((_, i) => softLevel(c, i));
    check(!bad.length && order.every((x, i) => i === 0 || x > order[i - 1]) && order[a.length - 1] === b.length - 1, `${ids(c)}: old levels move to the same rung or the same at 85 % (${order.join(',')})`);
  }
  const mem = new Map(), tab = new Map();
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  globalThis.sessionStorage = { getItem: (k) => (tab.has(k) ? tab.get(k) : null), setItem: (k, v) => tab.set(k, String(v)), removeItem: (k) => tab.delete(k) };
  const hooks = () => ({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: {} }, sun: { shadow: { mapSize: { x: 0, set() {} }, map: null } }, quality: {}, setTrees() {} });
  const visit = (o = {}) => { const q = createQuality(hooks(), desk, o); mem.delete('kvissuroam.alive2'); tab.delete('kvissuroam.alive2'); return q; };
  const oid = ids(desk), oldTop = deviceLadder(desk).length - 1;
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: oid, level: oldTop }));
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: oid, level: 6, t: 1 }));
  const v1 = visit(), v2 = visit();
  check(v1.cap === softLevel(desk, 6) && v2.cap === v1.cap && d[v1.cap].dpr <= 1 && d[v1.cap].shadow === 2048 && d[v1.cap].trees === 100,
    `a computer's cap from before holds on this visit and the next, the same rung (${v1.cap}, ${v2.cap}: ${bare(d[v1.cap])})`);
  check(JSON.parse(mem.get('kvissuroam.gfxCap2')).ladder === `${oid}/soft` && JSON.parse(mem.get('kvissuroam.gfxAuto3')).level === top, `and both are written for the new ladder at once (${mem.get('kvissuroam.gfxCap2')}, ${mem.get('kvissuroam.gfxAuto3')})`);
  mem.clear(); tab.clear();
  tab.set('kvissuroam.alive2', JSON.stringify({ ladder: oid, level: oldTop }));
  const v3 = visit();
  check(v3.crashed && v3.cap === top - 1, `a page of before that died on screen at the top caps the next one under it (${v3.cap} of ${top})`);
  // a phone: its marks are of its own ladder, read as they are and never rewritten
  mem.clear(); tab.clear();
  const pc = phoneCaps[0], pid = ids(pc);
  mem.set('kvissuroam.gfxCap2', JSON.stringify({ ladder: pid, level: 4, t: 1 }));
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: pid, level: 3 }));
  const before = [mem.get('kvissuroam.gfxCap2'), mem.get('kvissuroam.gfxAuto3')].join();
  const ph = createQuality(hooks(), pc, { phone: true });
  check(ph.cap === 4 && ph.level === 3 && [mem.get('kvissuroam.gfxCap2'), mem.get('kvissuroam.gfxAuto3')].join() === before && ph.levels.length === deviceLadder(pc).length,
    `a phone's cap and level are read as they were and left as they were (cap ${ph.cap}, level ${ph.level})`);
  delete globalThis.localStorage; delete globalThis.sessionStorage;
}

// 14. phones climb one rung per 30 s of room at most (Martin 2026-11-28: raise carefully, not quickly)
{
  const g = createGovernor({ levels: 8, start: 3, slow: true });
  const ups = [];
  let t = 0;
  while (t < 200000) { t += 16.7; const ch = g.feed(16.7); if (ch) ups.push(Math.round(t / 1000)); }
  const gaps = ups.slice(1).map((u, i) => u - ups[i]);
  check(ups.length === 4 && ups[0] >= 30 && gaps.every((x) => x >= 29), `a phone climbs a rung per 30 s (${ups.join(', ')} s)`);
  const fast = createGovernor({ levels: 8, start: 3 });
  let t2 = 0, n = 0;
  while (t2 < 30000) { t2 += 16.7; if (fast.feed(16.7)) n++; }
  check(n === 4, `a desktop still climbs within seconds (${n} rungs in 30 s)`);
}

// 15. the rung that switches the shadows on waits for a moment when nobody watches the road (phones, 29 Nov 2026: a
// friend's iPhone 15 Pro Max met it 63 s into its first drive, 79 new shader programs there and then)
{
  let calm = false;
  const gate = (next, at) => !(next >= 5 && at < 5) || calm;      // (rung 5 and up: shadows)
  const g = createGovernor({ levels: 8, start: 3, slow: true, gate });
  let t = 0;
  const run = (ms) => { const moves = []; for (const end = t + ms; t < end; t += 16.7) { const ch = g.feed(16.7); if (ch) moves.push(ch.to); } return moves; };
  run(120000);
  check(g.level === 4 && g.eager, `a phone with room stops under the rung with shadows while driving (rung ${g.level}, waiting: ${g.eager})`);
  calm = true;
  const ch = g.take();
  check(ch?.to === 5 && g.level === 5 && !g.eager, `and takes it when the moment comes (rung ${g.level})`);
  calm = false;
  const up = run(70000);
  check(up.join() === '6,7', `the rungs above it are climbed as before, 30 s each (${up.join(', ')})`);
  // (too slow there: down at once, gate or not; and room again waits again)
  const g2 = createGovernor({ levels: 8, start: 5, slow: true, gate });
  let n = 0; for (let k = 0; k < 600 && g2.level >= 5; k++) { g2.feed(40); n++; }
  check(g2.level < 5, `a rung with shadows that is too slow is left at once (rung ${g2.level} after ${Math.round(n * 0.04)} s)`);
  check(g2.take() === null, 'nothing is taken when no rung is waiting');
}
// 15b. createQuality: a phone on AUTO holds the shadows back until `calm`, and the frames of the switch are not judged
{
  const mem = new Map();
  globalThis.localStorage = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  const caps = { dpr: 1.5, shadow: 1024, trees: 70, load: 520 };
  let calm = false, flips = 0;
  const shadowMap = { enabled: false }, sun = { castShadow: false, shadow: { mapSize: { x: 0, set(v) { this.x = v; } }, map: null } };
  Object.defineProperty(shadowMap, 'needsUpdate', { set() { flips++; } });
  const q = createQuality({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap }, sun, quality: {}, setTrees() {}, calm: () => calm }, caps, { phone: true });
  const first = q.levels.findIndex((l) => l.shadow > 0);
  for (let t = 0; t < 150000; t += 16.7) q.frame(16.7, 3);
  check(q.level === first - 1 && !shadowMap.enabled && q.eager, `a phone's AUTO waits under the shadows (level ${q.level + 1} of ${q.levels.length}, shadows ${shadowMap.enabled})`);
  calm = true;
  q.frame(16.7, 3);
  check(q.level === first && shadowMap.enabled, `GETTING READY or the garage: the rung is taken (level ${q.level + 1}, shadows ${shadowMap.enabled})`);
  // a desktop is not held back
  const sm2 = { enabled: true, needsUpdate: false };
  const d = createQuality({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: sm2 }, sun: { castShadow: true, shadow: { mapSize: { x: 0, set() {} }, map: null } }, quality: {}, setTrees() {}, calm: () => false }, { dpr: 1, shadow: 2048, trees: 150, load: 1000 }, {});
  mem.clear();
  check(d.level === d.levels.length - 1, `a desktop starts at the top as before (${d.level + 1} of ${d.levels.length})`);
  delete globalThis.localStorage;
}
// 15c. the shadow goes off without a program made anew (it rests), comes back the same way, and a computer that started
// without it waits for the garage, then starts with it the next time (22 Dec 2026)
{
  const mem = new Map();
  globalThis.localStorage = { getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  const caps = { dpr: 1, shadow: 2048, trees: 150, load: 1000 };
  let made = 0, calm = false;
  const page = (enabled) => {
    const sm = { enabled, autoUpdate: true, needsUpdate: false }, sun = { castShadow: enabled, shadow: { intensity: 1, mapSize: { x: 2048, set(v) { this.x = v; } }, map: null } };
    const q = createQuality({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: sm, compileAsync() { made++; return Promise.resolve(); } }, scene: { traverse() {} }, camera: {}, sun, quality: {}, setTrees() {}, calm: () => calm }, caps, {});
    return { q, sm, sun };
  };
  const a = page(true), first = a.q.levels.findIndex((l) => l.shadow > 0);
  a.q.setMode('low');
  check(a.q.rests && a.sun.shadow.intensity === 0 && a.sm.enabled && a.sun.castShadow && !a.sm.autoUpdate && made === 0, `LOW: the shadow rests, no program made (rests ${a.q.rests}, made ${made})`);
  a.q.setMode('high');
  check(!a.q.rests && a.sun.shadow.intensity === 1 && a.sm.autoUpdate && made === 0, `HIGH again: it is back, no program made (rests ${a.q.rests}, made ${made})`);
  mem.clear();
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: '1/2048/150/1000/soft', level: first - 1 }));
  const b = page(true);
  check(b.q.level === first - 1 && !b.sm.enabled, `a computer kept under the shadow starts without it (level ${b.q.level + 1}, shadows ${b.sm.enabled})`);
  for (let t = 0; t < 300000; t += 16.7) b.q.frame(16.7, 3);
  check(b.q.level === first - 1 && b.q.eager && made === 0, `with room it waits while driving (level ${b.q.level + 1}, waiting ${b.q.eager})`);
  const kept = JSON.parse(mem.get('kvissuroam.gfxAuto3'));
  check(kept.level === first, `and the next visit starts with the shadow (level ${kept.level + 1})`);
  calm = true; b.q.frame(16.7, 3); calm = false;
  check(b.q.level === first && made === 1, `in the garage it is taken (level ${b.q.level + 1})`);
  delete globalThis.localStorage;
}

// card hitches where the card is not timed (Martin's phone, 2 Dec 2026: 60 FPS, level 7 of 8, 53 card hitches in 5 min):
// three within 20 s take a rung down and bar it; two do not; never below rung 3
{
  const g = createGovernor({ levels: 8, start: 6, top: 6, slow: true });
  const frames = (s) => { let ch = null; for (let t = 0; t < s * 1000; t += 16.7) ch = g.feed(16.7) || ch; return ch; };
  frames(10);
  g.rough(); frames(8); g.rough(); frames(15);
  check(g.level === 6, `two card hitches 23 s apart do not move a rung (level ${g.level})`);
  g.rough(); frames(5); g.rough(); frames(5);
  const ch = g.rough();
  check(ch && ch.why === 'rough' && g.level === 5, `three within 20 s take a rung down (${ch ? `${ch.from}->${ch.to}` : 'none'})`);
  frames(100);
  check(g.level === 5, `the rung left is not climbed again within two minutes (level ${g.level})`);
  frames(120);
  check(g.level === 6, `after that, with room, it is tried again (level ${g.level})`);
  for (let k = 0; k < 3; k++) { frames(3); g.rough(); }
  frames(400);
  check(g.level === 5 && g.ceiling === 6, `a second time the rung is barred for longer, not for the visit (level ${g.level}, ceiling ${g.ceiling})`);
  frames(600);
  check(g.level === 6, `and tried again after 15 minutes at most (level ${g.level})`);
  const low = createGovernor({ levels: 8, start: 3, slow: true });
  for (let t = 0; t < 10000; t += 16.7) low.feed(16.7);
  for (let k = 0; k < 5; k++) low.rough();
  check(low.level === 3, `never below rung 3 for card hitches (level ${low.level})`);
}

// 16. an Android phone (brisk; Martin, 19 Dec 2026, his Xiaomi held at level 4 of 8 with its frames held to 60 a second
// on a 120 Hz screen: "would like android graphics to come higher on auto more quicker ... if I choose full it runs fine")
{
  // a rung per 12 s of room, not 30
  const g = createGovernor({ levels: 8, start: 3, slow: true, brisk: true });
  const ups = [];
  let t = 0;
  while (t < 60000) { t += 16.7; if (g.feed(16.7)) ups.push(Math.round(t / 1000)); }
  check(ups.length === 4 && ups[0] >= 12 && ups[0] <= 16, `an Android phone climbs a rung per 12 s or so (${ups.join(', ')} s)`);
  // frames held to 60 on a 120 Hz screen (every 2nd refresh), on time: climbs as FULL would; an iPhone does not
  const held = (brisk, ms) => {
    const h = createGovernor({ levels: 8, start: 3, slow: true, brisk });
    for (let t2 = 0; t2 < 6200; t2 += 8.34) h.feed(8.34, null, false);   // (a 120 Hz screen seen first)
    const at = h.level;
    for (let t2 = 0; t2 < 60000; t2 += ms) h.feed(ms / 2, null, true, 2);
    return [at, h.level];
  };
  const [a0, a1] = held(true, 16.68), [i0, i1] = held(false, 16.68);
  check(a1 > a0, `an Android phone held to 60 a second still climbs while the held frames keep 60 (${a0} -> ${a1})`);
  check(i1 === i0, `an iPhone held to 60 climbs nothing, as before (${i0} -> ${i1})`);
  // held frames that do not keep their rate (a third of them a refresh late: median 20.8 ms, 48 a second): nothing
  const h = createGovernor({ levels: 8, start: 3, slow: true, brisk: true });
  for (let t2 = 0; t2 < 6200; t2 += 8.34) h.feed(8.34);
  const from = h.level;
  for (let t2 = 0, n = 0; t2 < 60000; n++) { const ms = n % 3 === 0 ? 25 : 20.8; t2 += ms; h.feed(ms / 2, null, true, 2); }
  check(h.level <= from, `held frames that miss their rate climb nothing (${from} -> ${h.level})`);
  // a climb whose held frames then miss their rate goes back down and is barred
  {
    const c = createGovernor({ levels: 8, start: 3, slow: true, brisk: true });
    for (let t2 = 0; t2 < 6200; t2 += 8.34) c.feed(8.34);
    let up = null, back = null;
    for (let t2 = 0; t2 < 40000 && !back; t2 += 16.68) {
      const ms = up && c.level === up.to ? 25 : 16.68;
      const ch = c.feed(ms / 2, null, true, 2);
      if (ch && ch.to > ch.from) up = up || ch; else if (ch) back = ch;
    }
    check(up && back && back.to === up.from, `a rung whose held frames then miss is left again (${up ? `${up.from}->${up.to}` : '-'}, ${back ? `${back.from}->${back.to}` : 'stayed'})`);
  }
  // drawn less sharp (dynres) but at a full 60: climbs
  const d = createGovernor({ levels: 8, start: 3, slow: true, brisk: true });
  for (let t2 = 0; t2 < 30000; t2 += 16.7) d.feed(16.7, null, true, 1);
  check(d.level > 3, `an Android phone drawn less sharp at 60 a second climbs (level ${d.level})`);
  // card hitches: a rung down, barred a minute, never for the session
  const r = createGovernor({ levels: 8, start: 6, top: 6, slow: true, brisk: true });
  const frames = (s) => { for (let t2 = 0; t2 < s * 1000; t2 += 16.7) r.feed(16.7); };
  frames(10);
  for (let k = 0; k < 3; k++) { frames(2); r.rough(); }
  check(r.level === 5, `three card hitches take a rung down (level ${r.level})`);
  frames(70);
  check(r.level === 6, `and it is tried again after a minute (level ${r.level})`);
  for (let k = 0; k < 3; k++) { frames(2); r.rough(); }
  frames(70);
  for (let k = 0; k < 3; k++) { frames(2); r.rough(); }
  frames(200);
  check(r.ceiling === 6, `card hitches never bar a rung for the session on Android (ceiling ${r.ceiling})`);
  // hitches as many on the rung below within a minute: the step bought nothing, the rung is given back
  const b = createGovernor({ levels: 8, start: 6, top: 6, slow: true, brisk: true });
  for (let t2 = 0; t2 < 10000; t2 += 16.7) b.feed(16.7);
  for (let k = 0; k < 3; k++) { for (let t2 = 0; t2 < 2000; t2 += 16.7) b.feed(16.7); b.rough(); }
  const down = b.level;
  let back = null;
  for (let k = 0; k < 3; k++) { for (let t2 = 0; t2 < 3000; t2 += 16.7) b.feed(16.7); back = b.rough() || back; }
  check(down === 5 && back?.why === 'rough no gain' && b.level === 6, `a step down for card hitches that bought nothing is given back (${down} -> ${b.level}, ${back?.why})`);
  let again = null;
  for (let k = 0; k < 6; k++) { for (let t2 = 0; t2 < 3000; t2 += 16.7) b.feed(16.7); again = b.rough() || again; }
  check(!again && b.level === 6, `and card hitches move nothing for a while after (level ${b.level})`);
}

// 17. an Android phone on a fast screen keeps its detail for a steady 40 (Martin, 19 Dec 2026: "40-50 is something that is
// already fairly fine. i think perhaps make the high graphics a bit more prio even if you have to force to 40 fps")
{
  const run = (opts, ms, k, hz, secs) => {
    const g = createGovernor({ levels: 8, start: 5, top: 7, slow: true, ...opts });
    // (the lowest rung it went to: frames that do not speed up are put back after three steps, 'no gain')
    let low = g.level;
    for (let t = 0; t < secs * 1000; t += ms) { g.feed(ms / k, null, k > 1, k, hz); low = Math.min(low, g.level); }
    return low < 5 ? low : g.level;
  };
  check(run({ brisk: true }, 25, 1, 120, 30) === 5, 'an Android phone on a 120 Hz screen at 40 a second keeps its rung');
  check(run({ brisk: false }, 25, 1, 120, 30) < 5, 'an iPhone at 40 a second goes down, as before');
  check(run({ brisk: true }, 25, 1, 60, 30) < 5, 'an Android phone on a 60 Hz screen at 40 a second goes down, as before');
  check(run({ brisk: true }, 31, 1, 120, 30) < 5, 'an Android phone at 32 a second goes down');
  check(run({ brisk: true }, 25, 3, 120, 40) > 5, 'held to a steady 40 (every 3rd refresh) and keeping it, it climbs');
  check(run({ brisk: true }, 33.3, 3, 120, 30) < 5, 'held to 40 and not keeping it (30 a second), it goes down');
  check(run({ brisk: true }, 33.3, 4, 120, 40) === 5, 'held to 30 it climbs nothing, as before');
}

// 18. a level picked by hand that has run well is where AUTO starts (Martin, 19 Dec 2026: "When for some reason my graphics
// is on a low level and I switch to high and play a bit. Then switching to auto should reduce it only when some actual
// problems")
{
  const mem = new Map();
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  globalThis.sessionStorage = { getItem: () => null, setItem() {}, removeItem() {} };
  const hooks = () => ({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: {} }, sun: { shadow: { mapSize: { x: 0, set() {} }, map: null } }, quality: {}, setTrees() {} });
  const visit = (caps, low, opts = {}) => {
    mem.clear();
    const id = `${caps.dpr}/${caps.shadow}/${caps.trees}/${caps.load}${opts.phone ? '' : '/soft'}`;
    mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: id, level: low }));
    return createQuality(hooks(), caps, opts);
  };
  const drive = (q, secs, ms = 16.7, gpu = null) => { let ch = null; for (let t = 0; t < secs * 1000; t += ms) ch = q.frame(ms, 3, gpu) || ch; return ch; };
  for (const [name, caps, opts, gpu] of [['a 1x computer', { dpr: 1, shadow: 2048, trees: 150, load: 1000 }, {}, 8],
    ['a Retina Mac, card timed', { dpr: 2, shadow: 2048, trees: 150, load: 1000 }, {}, 11],
    ['a Retina Mac in Safari (card not timed)', { dpr: 2, shadow: 2048, trees: 150, load: 1000 }, {}, null],
    ['an Android phone', { dpr: 1.5, shadow: 1024, trees: 150, load: 520 }, { phone: true, android: true }, null]]) {
    const q = visit(caps, 1, opts), top = q.levels.length - 1;
    check(q.level === 1, `${name}: AUTO starts on the level it held last (${q.level + 1})`);
    q.setMode('high');
    drive(q, 30, 16.7, gpu);
    check(q.proof >= 20, `${name}: HIGH at a full 60 a second is proven (${q.proof} s)`);
    q.setMode('auto');
    check(q.level === top, `${name}: AUTO picked after it starts on HIGH's level (${q.level + 1} of ${top + 1})`);
    const ch = drive(q, 120, 16.7, gpu);
    check(q.level === top && !ch, `${name}: and keeps it while the frames keep up (${q.level + 1}${ch ? `, moved for ${ch.why}` : ''})`);
    drive(q, 20, 30, gpu);
    check(q.level < top, `${name}: and still steps down when the frames are slow (${q.level + 1})`);
  }
  // HIGH that did not run well, or for a moment only: AUTO as before
  {
    const caps = { dpr: 1, shadow: 2048, trees: 150, load: 1000 };
    const q = visit(caps, 1);
    q.setMode('high'); drive(q, 30, 30);
    check(q.proof === 0, `HIGH at 33 a second proves nothing (${q.proof} s)`);
    q.setMode('auto');
    check(q.level === 1, `and AUTO starts where it held last (${q.level + 1})`);
    const r = visit(caps, 1);
    r.setMode('high'); drive(r, 8);
    r.setMode('auto');
    check(r.level === 1, `HIGH for 8 s only: AUTO starts where it held last (${r.level + 1})`);
    // card hitches where the card is not timed take the proof away
    const s = visit(caps, 1);
    s.setMode('high'); drive(s, 18); s.rough(); drive(s, 1); s.rough(); drive(s, 1); s.rough(); drive(s, 4);
    check(s.proof < 20, `three card hitches in 20 s on HIGH: not proven (${s.proof} s)`);
    // a 120 Hz screen: HIGH drawn every refresh for a while, then every 2nd (src/highpace.js) with the card at 12 ms of 16.7
    const f = visit(caps, 1);
    f.setMode('high');
    for (let t = 0; t < 10000; t += 8.33) f.frame(8.33, 3, 6, 1, false, 120, 1);
    for (let t = 0; t < 30000; t += 16.7) f.frame(16.7, 3, 12, 1, false, 120, 2);
    check(f.proof >= 20, `120 Hz, HIGH every 2nd refresh with the card at 12 ms: proven, not judged against 8 ms (${f.proof} s)`);
    for (let t = 0; t < 10000; t += 33.3) f.frame(33.3, 3, 30, 1, false, 120, 2);
    check(f.proof === 0, `and frames that miss every 2nd refresh take the proof away (${f.proof} s)`);
  }
}

// 19. one slow visit does not lower where the next starts; two in a row do (Martin, 19 Dec 2026, "Do 1 to 4": one slow
// spell, a heavy place or another tab, made every later visit start low)
{
  const mem = new Map();
  globalThis.localStorage = { getItem: (k) => (mem.has(k) ? mem.get(k) : null), setItem: (k, v) => mem.set(k, String(v)), removeItem: (k) => mem.delete(k) };
  globalThis.sessionStorage = { getItem: () => null, setItem() {}, removeItem() {} };
  const caps = { dpr: 1, shadow: 2048, trees: 150, load: 1000 }, id = `${caps.dpr}/${caps.shadow}/${caps.trees}/${caps.load}/soft`;
  const hooks = () => ({ renderer: { getPixelRatio: () => 1, setPixelRatio() {}, shadowMap: {} }, sun: { shadow: { mapSize: { x: 0, set() {} }, map: null } }, quality: {}, setTrees() {} });
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: id, level: 8 }));
  const visit = (slow, secs) => {
    const q = createQuality(hooks(), caps, {});
    const first = q.level;
    for (let t = 0; t < secs * 1000;) { const ms = slow && q.level > 4 ? 16.7 + 4 * (q.level - 4) : 16.7; t += ms; q.frame(ms, 3, null); }
    return { first, last: q.level };
  };
  const v1 = visit(true, 300);
  check(v1.first === 8 && v1.last <= 5, `a slow visit goes down (${v1.first + 1} -> ${v1.last + 1})`);
  const v2 = visit(false, 10);
  check(v2.first === 8, `and the next visit still starts where it held before (${v2.first + 1})`);
  visit(true, 300);
  const v4 = visit(false, 10);
  check(v4.first <= 5, `two slow visits in a row: the next starts lower (${v4.first + 1})`);
  mem.set('kvissuroam.gfxAuto3', JSON.stringify({ ladder: id, level: 8 }));
  visit(true, 300); visit(false, 60);
  visit(true, 300);
  const v8 = visit(false, 10);
  check(v8.first >= 8, `a good visit between two slow ones forgets the first (${v8.first + 1})`);
}

process.exit(failed ? 1 : 0);
