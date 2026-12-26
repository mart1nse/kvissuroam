// A place that is still being built when the car is put across the map (Martin, 26 Dec 2026, with a recording of Ahvenisto's first climb:
// "drift marks layer floating in space"): the build waited on a picture, the map squares under it went, the picture came, and what was left
// of the build was laid on the coarse far ground, up to 1.9 m over the road. `jobs.add(fn, label, there)` sets such a job aside until its ground
// is back (src/jobs.js). This holds
//  jobs     the queue's own rules, without a page: aside, off the count of what is pending, on again where it stopped, in the garage too;
//  pages    each track that waits on a file, on its own page: the file is held back, the car put away and back, the build set aside meanwhile and
//           done after; at Ahvenisto the drift marks, the gravel's tracks and the halo's height over the road measured, at Malmi the start's rubber.
//   node --import ./tools/draw-nothing.mjs tools/ground-wait-test.mjs [port=5198] [only=jobs,ahvenisto,rapla,vantaa,malmi,tapa,velodrome] [phone=1]
//   (dev server; some 40 s a page)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const does = (k) => !arg.only || arg.only.split(',').includes(k);
let bad = 0;
const check = (ok, name, note = '') => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${note !== '' ? `  (${note})` : ''}`); if (!ok) bad++; };

if (does('jobs')) {
  const { jobs } = await import('../src/jobs.js');
  const made = (seen, wait) => function* () { for (let i = 0; i < 4; i++) { seen.push(i); if (i === 1) while (!wait.over) yield 'wait'; yield; } };
  for (const live of [true, false]) {
    const seen = [], wait = { over: false }, say = live ? 'driving' : 'in the garage';
    let ground = true;
    jobs.setLive(live);
    jobs.add(made(seen, wait), 'a place', () => ground);
    for (let k = 0; k < 5; k++) jobs.tick(50);
    check(seen.join() === '0,1' && jobs.pending === 1, `${say}: it waits in the queue for its picture`);
    ground = false; wait.over = true;
    for (let k = 0; k < 5; k++) jobs.tick(50);
    check(seen.join() === '0,1' && jobs.pending === 0 && jobs.aside.join() === 'a place', `${say}: its ground gone, it is set aside, and nothing waits for it`);
    jobs.finishPlaces(); if (!live) jobs.drain();
    check(seen.join() === '0,1', `${say}: nor is it done all the same by a jump`);
    ground = true;
    for (let k = 0; k < 8; k++) jobs.tick(50);
    check(seen.join() === '0,1,2,3' && jobs.pending === 0 && jobs.aside.length === 0, `${say}: its ground back, it goes on where it stopped`);
  }
  let ran = 0;
  jobs.setLive(true); const job = jobs.add(function* () { ran++; yield; }, 'called off', () => false);
  jobs.tick(50); job.cancel(); jobs.tick(50);
  check(ran === 0 && jobs.aside.length === 0, 'one that is called off while aside is gone');
  jobs.setLive(false);
}

const J = (p) => JSON.parse(readFileSync(new URL(`../src/race/${p}.json`, import.meta.url)));
const at = (p, k = 0) => J(p).pts[k];
// q: the page; hold: the file its build waits on; job: the build's name; by: where the car is put to start it; away: and across the map
const PAGES = {
  ahvenisto: { q: 'city=hameenlinna', hold: /drift-rubber\.webp/, job: 'ahvenisto circuit', by: [50, 36], away: [2600, 900] },
  rapla: { q: 'city=rapla', hold: /\.woff2/, job: 'rapla kart track', by: at('rapla'), away: [2600, 900] },
  vantaa: { q: 'city=helsinki', hold: /bake\/vantaa\.bin/, job: 'vantaa kart track', by: at('vantaa'), away: [0, 0] },
  malmi: { q: 'city=helsinki', hold: /malmi-rubber\.webp/, job: 'malmi drag', by: [5690, 583], away: [0, 0] },
  tapa: { q: 'city=tallinn', hold: /bake\/tapacross\.bin/, job: 'tapa autocross', by: at('tapacross'), away: [0, 0] },
  velodrome: { q: 'city=tallinn', hold: /bake\/velodrome\.bin/, job: 'velodroom', by: at('velopath'), away: [2600, 900] },
};
const pages = Object.keys(PAGES).filter(does);
if (pages.length) {
  const { chromium } = createRequire(import.meta.url)('playwright');
  const b = await chromium.launch();
  for (const name of pages) {
    const T = PAGES[name], p = await b.newPage({ viewport: { width: 844, height: 390 } });
    let go, asked = 0; const late = new Promise((f) => { go = f; });
    p.on('pageerror', (e) => check(false, `${name}: no error on the page`, e.message));
    await p.route('**/@vite/client', (r) => r.fulfill({ contentType: 'application/javascript', body: 'export const createHotContext=()=>({accept(){},dispose(){},on(){},prune(){},decline(){},invalidate(){},data:{}});export const injectQuery=(u)=>u;export const updateStyle=(i,c)=>{const s=document.createElement("style");s.textContent=c;document.head.append(s)};export const removeStyle=()=>{};' }));
    await p.route(T.hold, async (r) => { asked++; await late; await r.continue().catch(() => {}); });
    await p.goto(`http://127.0.0.1:${arg.port || 5198}/?drive&nointro&q=low&rich=0&cardonly=0&${T.q}${arg.phone ? '&touch=1' : ''}`, { timeout: 100000 });
    await p.waitForFunction(() => window.__game?.world && __game.car, null, { timeout: 100000 });
    const put = async ([x, z]) => { await p.evaluate(([x, z]) => __game.place({ x, z, yaw: 0 }), [x, z]); };
    const state = () => p.evaluate(([job]) => ({ queued: __game.jobs.labels.some((l) => l.startsWith(job)), aside: __game.jobs.aside.includes(job), n: __game.jobs.pending }), [T.job]);
    const until = async (f, ms) => { let s; for (const t0 = Date.now(); Date.now() - t0 < ms;) { s = await state(); if (f(s)) return s; await p.waitForTimeout(250); } return s; };
    const by = T.by;
    await put(by);
    let s = await until((q) => q.queued && asked, 40000);
    check(s.queued && asked > 0, `${name}: the build waits on its file`, `${asked} asked, ${JSON.stringify(s)}`);
    await put(T.away);
    s = await until((q) => q.aside, 20000);
    check(s.aside && !s.queued, `${name}: the car across the map: the build is set aside`, JSON.stringify(s));
    // (long enough for a build that is not set aside to lay the rest)
    go(); await p.waitForTimeout(name === 'ahvenisto' ? 12000 : 3000); s = await state();
    check(s.aside, `${name}: and stays so when the file is there`);
    await put(by); await p.waitForFunction(([x, z]) => __game.world.ready(x, z), by, { timeout: 40000 });      // (measured against the real ground, not the far one)
    s = await until((q) => !q.aside && !q.queued && !q.n, 60000);
    check(!s.aside && !s.queued, `${name}: back again: it is built to its end`, JSON.stringify(s));
    if (name === 'ahvenisto') {
      const got = await p.evaluate(() => {
        const o = {};
        __game.scene.traverse((m) => {
          const kind = /^ahvenisto (drift lines|rallycross tracks)/.exec(m.name)?.[1], a = m.geometry?.attributes.position;
          if (!kind || !a?.array?.length) return;
          const q = (o[kind] ||= { pieces: 0, lo: 1e9, hi: -1e9 }); q.pieces++;
          for (let k = 0; k < a.count; k += 3) { const y = a.getY(k), d = y - __game.world.floorAt(a.getX(k), a.getZ(k), y + 0.4); q.lo = Math.min(q.lo, d); q.hi = Math.max(q.hi, d); }
        });
        return o;
      });
      for (const kind of ['drift lines', 'rallycross tracks']) {
        const g = got[kind];
        check(g && g.lo > -0.05 && g.hi < 0.12, `ahvenisto: the ${kind} lie on the road`, g ? `${g.pieces} pieces, ${(g.lo * 100).toFixed(0)} to ${(g.hi * 100).toFixed(0)} cm over it` : 'none');
      }
    }
    if (name === 'malmi') {
      const g = await p.evaluate(() => {
        let q = null;
        __game.scene.traverse((m) => {
          const a = m.name === 'malmi drag rubber' && m.geometry.attributes.position;
          if (!a) return;
          q = { lo: 1e9, hi: -1e9 };
          for (let k = 0; k < a.count; k++) { const d = a.getY(k) - __game.world.heightAt(a.getX(k), a.getZ(k)); q.lo = Math.min(q.lo, d); q.hi = Math.max(q.hi, d); }
        });
        return q;
      });
      check(g && g.lo > -0.05 && g.hi < 0.12, 'malmi: the rubber at the start lies on the runway', g ? `${(g.lo * 100).toFixed(1)} to ${(g.hi * 100).toFixed(1)} cm over it` : 'none');
    }
    await p.close();
  }
  await b.close();
}
console.log(bad ? `${bad} FAILED` : 'all ok');
process.exit(bad ? 1 : 0);
