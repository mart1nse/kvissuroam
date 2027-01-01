// The garage of three countries (GARAGE_MAP in src/city.js, src/garagemap/): what is picked there is where DRIVE goes.
// Run with the dev server on 5198, nothing drawn:
//   node --import ./tools/draw-nothing.mjs tools/garage-map-test.mjs [port=5198] [only=picks,race,mark,place,trip,other,malmi,riga,bikdrift,phone,still,plain]
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => (process.argv.find((a) => a.startsWith(k + '=')) || '').slice(k.length + 1) || d;
const base = `http://127.0.0.1:${arg('port', '5198')}`, only = arg('only', 'picks,race,mark,place,trip,other,malmi,riga,bikdrift,phone,still,plain').split(',');
const browser = await chromium.launch();
let bad = 0;
const fail = (m) => { bad++; console.log('  FAIL', m); }, ok = (yes, m) => (yes ? console.log('  ok  ', m) : fail(m));
const until = (p, fn, arg, ms = 90000) => p.waitForFunction(fn, arg, { timeout: ms, polling: 150 }).then(() => true, () => false);
const PIXEL = 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36';
const IPHONE = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/130.0.6723.90 Mobile/15E148 Safari/604.1';
const page = async (q, phone, userAgent = PIXEL, first = null) => {
  const c = await browser.newContext(phone ? { viewport: { width: phone[0], height: phone[1] }, hasTouch: true, isMobile: true, userAgent } : { viewport: { width: 1440, height: 900 } });
  if (first) await first(c);
  const p = await c.newPage();
  p.on('pageerror', (e) => fail(`page error: ${e.message}`));
  await p.goto(`${base}/?${q}&gfx=low`, { timeout: 90000 });
  await until(p, () => window.__game?.mode === 'menu' && document.querySelector('#loading').classList.contains('hidden'), null, 150000);
  return p;
};
const word = (p) => p.evaluate(() => document.querySelector('#drive b').textContent.trim());
const on = (p) => p.evaluate(() => ({ track: document.querySelector('#gmap .rc.on')?.dataset.track, mark: document.querySelector('#gmap .rc.on')?.dataset.mark, spot: document.querySelector('#gmap .pin.on')?.dataset.spot, mode: document.querySelector('#gmap .mb.on')?.dataset.mode, land: document.querySelector('#gmap .pf .on')?.dataset.l }));
// (DRIVE's own bar is still up when the game already says drive: a player can do nothing before it has gone)
const onRoad = (p, ms = 90000) => until(p, () => window.__game?.mode === 'drive' && !document.querySelector('#drive').classList.contains('going') && document.querySelector('#menu').classList.contains('hidden'), null, ms);
const near = (x, z, r) => ({ x, z, r });
const drives = (p, at) => until(p, ({ x, z, r }) => window.__game?.mode === 'drive' && Math.hypot(__game.car.x - x, __game.car.z - z) < r, at, 200000);
const where = (p) => p.evaluate(() => [Math.round(__game.car.x), Math.round(__game.car.z), __game.mode].join());

// (Martin, 28 Dec 2026: "clicked continue and it started loading again. just for a quick trip to the garage")
if (only.includes('trip')) {
  console.log('a quick trip to the garage from Häme Castle, reached straight from the start');
  const p = await page('city=hameenlinna');
  await p.click('#gmap [data-mark]'); await p.waitForTimeout(400); await p.click('#drive');
  ok(await onRoad(p), 'at the castle');
  for (const s of [1, 5]) {
    await p.waitForTimeout(s * 1000); await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu'); await p.waitForTimeout(1200);
    const t = Date.now(), a = (await where(p)).replace('menu', 'drive');
    await p.click('#drive'); await onRoad(p);
    const ms = Date.now() - t;
    ok(ms < 2500 && (await where(p)) === a, `CONTINUE after ${s} s there: on the road in ${ms} ms, the car where it was`);
  }
  ok(await p.evaluate(() => __game.jobs.pending === 0), 'and nothing waits in the queue for good');
  await p.context().close();
}

if (only.includes('picks')) {
  console.log('picks, keys and the way back (Tartu, a computer)');
  const p = await page('city=tartu&fin=1&riga=1');
  await p.waitForSelector('#gmap .rc');
  ok((await on(p)).track === 'toome' && (await p.locator('#gmap .rc').count()) === 4 && (await p.locator('#gmap .r2ct [data-town]').count()) === 4, 'opens on the city\'s own track, its three and the landmark in the row and the country\'s four cities beside them');
  ok(await p.evaluate(() => { document.activeElement?.blur(); return getComputedStyle(document.querySelector('#cards')).display === 'none'; }), 'the garage of before is not seen');
  await p.click('#gmap [data-town=parnu]'); ok((await on(p)).track === 'audru', 'a city pressed brings its tracks'); await p.click('#gmap [data-town=tartu]'); ok((await on(p)).track === 'toome', 'and back');
  await p.click('#gmap [data-l=lv]'); ok((await on(p)).track === 'bikernieki', 'Latvia picks its track');
  await p.click('#gmap [data-l=ee]');
  await p.keyboard.press('ArrowDown'); ok((await on(p)).land === 'fi', 'the arrow down goes to the next country');
  await p.keyboard.press('f'); ok((await on(p)).mode === 'free', 'F is free roam');
  ok(await until(p, () => document.querySelector('#gmap .pin.on')), 'the town map stands with its places');
  await p.keyboard.press('m'); ok((await on(p)).mode === 'map', 'M is the map');
  await p.keyboard.press('Escape'); await p.keyboard.press('Escape'); await p.keyboard.press('Escape'); ok((await on(p)).mode === 'tracks', 'Esc goes back to the tracks');
  await p.click('#gmap [data-l=ee]'); await p.click('#gmap [data-town=tartu]');
  await p.click('#gmap .kp'); ok(await p.locator('#gmap .gmcars').isVisible(), 'all cars open');
  await p.click('#gmap .gmcars [data-car=f40]'); await p.click('#gmap .gmcars [data-done]');
  ok(await until(p, () => localStorage && document.querySelector('#gmap .rk.on')?.dataset.six === 'f40'), 'the car picked there is the one in the row');
  // (a real press where the box is seen: the logo lay over it from 26 to 27 Dec 2026 and nobody on a computer could change a name)
  await p.click('#drivername', { timeout: 5000 }).catch(() => {}); await p.keyboard.press('Control+A'); await p.keyboard.type('Famg Test'); await p.keyboard.press('Enter');
  ok(await p.evaluate(() => localStorage['kvissuroam.name'] === 'Famg Test' && window.__game.mode === 'menu') && (await on(p)).mode === 'tracks', 'the name can be pressed and typed over, its letters no keys of the garage');
  await p.click('#gmap [data-track=toome]');
  const s = await p.evaluate(() => [__game.car.x, __game.car.z]);
  await p.click('#drive');
  ok(await onRoad(p), 'DRIVE drives');
  ok(await p.evaluate(() => __game.car.spec.id === 'f40' || __game.carId === 'f40' || /f40/.test(JSON.stringify(Object.keys(__game.car.spec)) + __game.car.spec.name.toLowerCase())), 'in the car picked');
  ok((await p.evaluate(([x, z]) => Math.hypot(__game.car.x - x, __game.car.z - z), s)) < 60, 'from the lap\'s start');
  await p.evaluate(() => { __game.car.x += 9; });
  const a = await where(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  ok(/CONTINUE/.test(await word(p)), `back in the garage nothing is picked: ${await word(p)}`);
  await p.keyboard.press('Enter'); await onRoad(p);
  const b = await where(p), d = (u, w) => Math.hypot(u.split(',')[0] - w.split(',')[0], u.split(',')[1] - w.split(',')[1]);
  ok(d(a, b) < 15, `CONTINUE leaves the car where it was: ${a} and ${b}`);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-track=raadi]'); ok(/^DRIVE/.test(await word(p)), 'a track picked: DRIVE');
  await p.click('#drive');
  ok(await until(p, ([x, z]) => __game.mode === 'drive' && Math.hypot(__game.car.x - x, __game.car.z - z) > 300, b.split(',').map(Number), 60000), 'Majoraadi goes to its stage');
  await p.context().close();
}
// (Martin, 29 Dec 2026: "a text ... saying "Race ongoing" and no more details. if race is not on, nothing is shown", and on the city pictures "3 online and then red dot "race on"", that
// evening under it, the picked track's in its lower right corner, all of them "Race on")
if (only.includes('race')) {
  console.log('an online race on its track\'s card');
  const room = { tartu: { race: true, drag: true }, tallinn: { race: true, drag: false }, parnu: { race: false, drag: false } };
  for (const [size, phone] of [['1440x900', null], ['844x390', [844, 390]], ['800x304', [800, 304]]]) {
    const p = await page('city=rapla', phone, PIXEL, (c) => c.route(/\/api\/online/, (r) => { const c = new URL(r.request().url()).searchParams.get('city') || 'tartu'; return r.fulfill({ json: { now: Date.now(), total: 23, here: 23, players: [], racing: room[c] } }); }));
    const said = () => p.evaluate(() => Object.fromEntries([...document.querySelectorAll('#gmap [data-race]')].map((e) => [e.dataset.race, e.offsetWidth ? e.innerText : ''])));
    const fits = () => p.evaluate(() => [...document.querySelectorAll('#gmap [data-race]')].filter((e) => e.textContent).every((e) => { const a = e.getBoundingClientRect(), b = e.closest('.rc').getBoundingClientRect(), k = e.nextElementSibling, own = e.closest('.on') && innerHeight > 330 ? [...e.closest('.rc').querySelectorAll('.rcx small, .rcx > b, .fig b')].every((x) => { const w = document.createRange(); w.selectNodeContents(x); const o = (x.className === 'who' ? x : w).getBoundingClientRect(); return !o.width || o.right <= a.left || o.bottom <= a.top + 1 || o.top >= a.bottom - 1; }) && b.right - a.right < 40 && b.bottom - a.bottom < 40 : a.bottom <= k.getBoundingClientRect().top + 1; return own && a.left >= b.left && a.right <= b.right && a.top >= b.top && a.bottom <= b.bottom && getComputedStyle(e).font === getComputedStyle(k).font; }));
    const town = async (c) => { await p.evaluate((c) => document.querySelector(`#gmap [data-town=${c}]`).click(), c); await p.waitForTimeout(500); };
    ok(Object.values(await said()).every((x) => !x), `${size}: no race, nothing on the card`);
    await town('tartu'); ok(await until(p, () => document.querySelector('[data-race=toome]')?.textContent, null, 8000), 'the race of another city is there');
    let a = await said(); ok(a.toome === 'Race on' && a.drag === 'Race on' && !a.raadi, `Tartu: ${JSON.stringify(a)}`); ok(await fits(), 'over its kind or in the picked one\'s corner, over nothing else, in the same letters');
    if (arg('shots')) await p.screenshot({ path: `${arg('shots')}/on-${size}.png` });
    // (with a record, a time of one's own and the longest of names there)
    await p.evaluate(() => { const f = document.querySelector('#gmap .rc.on .rcf'); f.innerHTML = '<span class="fig"><small>RECORD</small><b>2:48.888</b></span><span class="fig"><small>YOU</small><b>2:58.888</b></span>'; f.parentNode.querySelector('.who')?.remove(); f.insertAdjacentHTML('afterend', '<small class="who">WWWWWWWWWWWW · Murciélago</small>'); });
    ok(await fits(), 'beside a record and one\'s own time too'); if (arg('shots')) await p.screenshot({ path: `${arg('shots')}/rec-${size}.png` });
    const on = await p.evaluate(() => [...document.querySelectorAll('#gmap [data-racing]')].map((e) => { const r = e.closest('.pp').getBoundingClientRect(), a = e.getBoundingClientRect(), l = e.previousElementSibling.getBoundingClientRect(); return [e.dataset.racing, e.offsetWidth ? e.innerText : '', !e.offsetWidth || (Math.abs(a.left - l.left) < 1 && a.top >= l.bottom - 1 && a.bottom <= r.bottom && e.closest('.pt').getBoundingClientRect().top >= r.top), Math.round((r.bottom - a.bottom) * 10) / 10]; }));
    ok(on.map((x) => x[1]).join() === 'Race on,Race on,,' && on.every((x) => x[2]), `under how many are online in the city: ${JSON.stringify(on)}`);
    await town('parnu'); ok(Object.values(await said()).every((x) => !x), 'Pärnu has none: nothing');
    await town('tallinn'); a = await said(); ok(a.velo && !a.pirita, `Tallinn's races are the velodrome's: ${JSON.stringify(a)}`);
    await p.context().close();
  }
}

if (only.includes('mark')) {
  console.log('each city\'s landmark, the last card among its tracks');
  const p = await page('city=tartu&fin=1&riga=1');
  for (const [l, c, id] of [['fi', 'hameenlinna', 'hmllinna'], ['fi', 'helsinki', 'senaatintori'], ['lv', 'riga', 'melngalvji'], ['ee', 'tallinn', 'teletorn'], ['ee', 'parnu', 'prnmud'], ['ee', 'rapla', 'raplakirik'], ['ee', 'tartu', 'raeplats']]) {
    await p.click(`#gmap [data-l=${l}]`); if (await p.locator(`#gmap .r2ct [data-town=${c}]`).count()) await p.click(`#gmap .r2ct [data-town=${c}]`);
    const last = await p.evaluate(() => [...document.querySelectorAll('#gmap .rc')].pop().dataset.mark); await p.click(`#gmap [data-mark=${id}]`);
    const o = await on(p); ok(last === id && o.mark === id && o.mode === 'tracks' && (await p.locator('#gmap .rc.on').count()) === 1, `${c}: ${last}, ${(await p.evaluate(() => document.querySelector('#drive').innerText)).replace(/\s+/g, ' ')}`);
  }
  ok(!/no clock/i.test(await p.evaluate(() => document.querySelector('#gmap').textContent)), 'no card speaks of a clock it has not');
  await p.keyboard.press('ArrowLeft'); const l = await on(p); await p.keyboard.press('ArrowRight'); ok(l.track && (await on(p)).mark === 'raeplats', `the arrows go from it to ${l.track} and back`);
  await p.click('#drive'); ok(await drives(p, near(1441, 2834, 90)), `the car stands at Tartu's town hall: ${await where(p)}`); await onRoad(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-track=toome]'); await p.click('#drive'); ok(await until(p, () => __game.mode === 'drive' && Math.hypot(__game.car.x - 1441, __game.car.z - 2834) > 200, null, 60000), `a track picked after it goes to its start: ${await where(p)}`); await onRoad(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-town=parnu]'); await p.click('#gmap [data-mark=prnmud]'); await p.click('#drive');
  ok(await p.waitForURL(/city=parnu/, { waitUntil: 'commit', timeout: 60000 }).then(() => true, () => false) && await drives(p, near(2726, 3051, 120)), `another city's: the car stands at the Mud Baths: ${await where(p)}`);
  await p.context().close();
}
if (only.includes('place')) {
  console.log('a place of free roam in the same city');
  const p = await page('city=tartu&fin=1&riga=1');
  await p.click('#gmap [data-mode=free]'); await until(p, () => document.querySelector('#gmap .pin'));
  await p.keyboard.press('ArrowRight');
  ok((await on(p)).spot === 'erm' && /DRIVE/.test(await word(p)), `the next place: ${(await on(p)).spot}, ${await word(p)}`);
  await p.click('#drive');
  ok(await drives(p, near(3426, 749, 90)), `the car stands on its runway: ${await where(p)}`); await onRoad(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-track=toome]'); await p.click('#drive');
  ok(await until(p, () => __game.mode === 'drive' && Math.hypot(__game.car.x - 2800, __game.car.z - 1020) > 800, null, 60000), 'the lap picked after it goes to its start');
  await p.context().close();
}
if (only.includes('other')) {
  console.log('a place and the drift course in another city');
  const p = await page('city=rapla&fin=1&riga=1');
  await p.click('#gmap [data-mode=free]'); await p.click('#gmap .r2ct [data-town=parnu]'); await until(p, () => document.querySelector('#gmap .pin.on')?.dataset.spot === 'endla');
  await p.click('#drive');
  ok(await p.waitForURL(/city=parnu/, { waitUntil: 'commit', timeout: 60000 }).then(() => true, () => false), 'the page goes to Pärnu');
  ok(await drives(p, near(2729, 1796, 90)), `and stands at the theatre: ${await where(p)}`); await onRoad(p);
  ok(!(await p.evaluate(() => new URLSearchParams(location.search).has('at'))), 'the place is not kept in the address');
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-l=fi]'); await p.click('#gmap [data-town=hameenlinna]'); await p.click('#gmap [data-track=ahvdrift]'); await p.click('#drive');
  ok(await p.waitForURL(/city=hameenlinna/, { waitUntil: 'commit', timeout: 60000 }).then(() => true, () => false), 'the page goes to Hämeenlinna');
  ok(await until(p, () => window.__game?.mode === 'drive', null, 200000), `and drives: ${await where(p)}`);
  await p.waitForTimeout(1500);
  ok(await p.evaluate(() => Math.hypot(__game.car.x, __game.car.z) < 400), `on the drift course: ${await where(p)}`);
  await p.context().close();
}
if (only.includes('bikdrift')) {
  console.log('Biķernieki\'s drift course: from another city, and back to the circuit');
  const spawn = near(7894.8, -1932.1, 30), p = await page('city=rapla&fin=1&riga=1');
  await p.click('#gmap [data-l=lv]'); await p.click('#gmap [data-track=bikdrift]');
  ok(await p.evaluate(() => /Six zones/.test(document.querySelector('#gmap').textContent)), 'its card says six zones'); await p.click('#drive');
  ok(await p.waitForURL(/city=riga/, { waitUntil: 'commit', timeout: 60000 }).then(() => true, () => false), 'the page goes to Riga');
  ok(await drives(p, spawn), `and stands at the circuit's start: ${await where(p)}`);
  ok(await until(p, () => __game.driftRuns().armed && document.querySelector('#lap').classList.contains('run'), null, 8000), 'with the run\'s box open');
  await p.keyboard.press('h'); ok(await until(p, () => __game.driftRuns().armed, null, 8000), 'H stays on the drift run');
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu'); await p.click('#gmap [data-track=bikernieki]'); await p.click('#drive');
  ok(await until(p, () => __game.mode === 'drive' && !__game.driftRuns().armed), 'the circuit picked after it: a lap, no run asked for');
  await p.context().close();
}
if (only.includes('malmi')) {
  console.log('Malmi\'s drag strip: from another city, and to and from the circuit in its own');
  const line = near(5685, 619, 60), p = await page('city=rapla&fin=1');
  await p.click('#gmap [data-l=fi]'); await p.click('#gmap [data-town=helsinki]'); await p.click('#gmap [data-track=malmi]');
  ok((await on(p)).track === 'malmi', 'the card is picked among Helsinki\'s'); await p.click('#drive');
  ok(await p.waitForURL(/city=helsinki/, { waitUntil: 'commit', timeout: 60000 }).then(() => true, () => false), 'the page goes to Helsinki');
  ok(await drives(p, line), `and stands on the strip: ${await where(p)}`); await onRoad(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  ok(await p.evaluate(() => document.body.classList.contains('gm')), 'G at once after a trip: the new garage, never the one of before');
  ok(await until(p, () => document.querySelector('#gmap .rc.on')?.dataset.track === 'malmi', null, 3000), 'the garage has it picked still');
  await p.click('#gmap [data-track=thunder]'); await p.click('#drive');
  ok(await until(p, ({ x, z }) => __game.mode === 'drive' && Math.hypot(__game.car.x - x, __game.car.z - z) > 2000, line), `Thunder picked there goes to the circuit: ${await where(p)}`); await onRoad(p);
  await p.keyboard.press('g'); await until(p, () => __game.mode === 'menu');
  await p.click('#gmap [data-track=malmi]'); await p.click('#drive');
  ok(await drives(p, line), `and Malmi from the circuit to the strip: ${await where(p)}`);
  await p.context().close();
}
if (only.includes('riga')) {
  console.log('without its own key Latvia is nowhere');
  const p = await page('city=tartu&fin=1');
  for (const m of ['tracks', 'free', 'map']) {
    await p.click(`#gmap [data-mode=${m}]`); await p.waitForTimeout(600);
    const t = await p.evaluate(() => document.querySelector('#gmap').innerHTML.match(/latvij|r[iī]ga|bi[kķ]er|data-l="lv"|\ball 7/i)?.[0] || '');
    ok(!t, `${m}: ${t || 'nothing of it'}`);
  }
  await p.context().close();
}
if (only.includes('phone')) {
  for (const s of [[844, 390], [800, 304]]) {
    console.log('a phone', s.join(' x '));
    const p = await page('city=tartu&fin=1&riga=1', s);
    // (a real finger, not a scroll by script: every element has touch-action none but what says otherwise)
    const cdp = await p.context().newCDPSession(p), now = () => p.evaluate(() => { const k = document.querySelector('#gmap .ks'), r = k.getBoundingClientRect(); return { at: k.scrollLeft, car: document.querySelector('#gmap .r2cars').dataset.now, x: r.right - 40, y: r.top + r.height / 2 }; });
    const a = await now(), finger = (type, x) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: x === undefined ? [] : [{ x, y: a.y }] });
    await finger('touchStart', a.x); await finger('touchMove', a.x - 9); await p.waitForTimeout(120); const at = (await now()).at - a.at; ok(Math.abs(at - 9) < 2, `the row is where the finger is after 9 px: ${at.toFixed(1)}`);
    for (let i = 1; i <= 12; i++) { await finger('touchMove', a.x - i * 12); await p.waitForTimeout(16); } await finger('touchEnd'); await p.waitForTimeout(700);
    const b = await now(); ok(b.at > a.at + 60 && b.car === a.car, `a finger scrolls the cars and picks none: ${Math.round(a.at)} to ${Math.round(b.at)}`);
    await p.touchscreen.tap(a.x - 80, a.y); await p.waitForTimeout(500);
    const d = await now(); ok(d.car !== b.car && d.at > 60, `a tap picks one and the row stays: ${d.car}, ${Math.round(d.at)}`);
    ok(await p.evaluate(() => { const w = (s) => document.querySelector(s).getBoundingClientRect(), k = w('#gmap .kp'), o = w('#gmap .ks .rk'); return k.width > o.width * 1.3 && k.height > o.height * 2; }), 'the car picked stands large');
    ok(await p.evaluate(() => { const w = (q) => document.querySelector(q).getBoundingClientRect(), d = w('#drive'), k = w('#kofi'); return Math.abs(d.width - k.width) < 1 && Math.abs(d.height - k.height) < 1 && k.top > d.bottom && k.left === d.left && /^SUPPORT/.test(document.querySelector('#kofi').innerText.trim()) && !document.querySelector('#tyrebtn').offsetWidth; }), 'SUPPORT under DRIVE, as large, and no tyre button');
    ok(await p.evaluate(() => { const b = (q) => document.querySelector(q).getBoundingClientRect(); return Math.abs(b('#gmap .r2ct').bottom - b('#gmap .rc.on').bottom) < 1.5 && b('#drive').top - b('#gmap .r2ct').bottom > 5; }), 'the cities end level with the track picked, a gap over DRIVE');
    for (const [how, sel] of [['tracks'], ['free roam', '[data-mode=free]'], ['map', '[data-mode=map]']]) {
      if (sel) { await p.tap(`#gmap ${sel}`); await p.waitForTimeout(500); }
      const out = await p.evaluate(() => { const W = innerWidth, H = innerHeight, l = []; for (const e of document.querySelectorAll('#gmap .mb, #gmap .pf button, #drive, #driver, #boardbtn, #kofi, #gmap .kp, #gmap .r2ct .pp, #gmap .rc')) { const r = e.getBoundingClientRect(); if (r.width && (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1 || r.height < 24)) l.push(`${e.id || e.className} ${[r.left, r.top, r.right, r.bottom].map(Math.round)}`); } return l; });
      ok(!out.length, `${how}: every button on the screen ${out.join(' | ')}`);
    }
    await p.context().close();
  }
}
// (28 Dec 2026: whatever fades, blurs or is painted by itself on this page is paid by the part of an iPhone that draws the 3D, which it ends at some 300 MB)
if (only.includes('still')) {
  console.log("an iPhone's garage lies still");
  const p = await page('city=tartu', [844, 390], IPHONE);
  // (what moves on the page: the dots round the picked track, anything else by its name)
  const moves = () => p.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect?.target?.closest('#gmap')).map((a) => { const e = a.effect.target; return e.closest('.lapl') ? 'dot' : `${e.id || e.className} ${a.animationName || a.transitionProperty}`; }));
  const still = async (what, dots) => { const now = await moves(), else_ = now.filter((m) => m !== 'dot'); ok(!else_.length && (now.length > 0) === dots, `${what}: ${now.length - else_.length} dots move and nothing else ${else_.slice(0, 4).join(', ')}`); };
  await p.waitForTimeout(800); await still('as it opens', true);
  for (const [what, sel, dots] of [['another track', '.rc:not(.on)[data-track]', true], ['another city', '.r2ct .pp:not(.on)', true], ['another car', '.ks .rk:not(.on)', true], ['free roam', '[data-mode=free]', false], ['the tracks again', '[data-mode=tracks]', true]]) {
    await p.tap(`#gmap ${sel}`); await p.waitForTimeout(120); await still(what, dots); await p.waitForTimeout(500);
  }
  await p.tap('#drive'); ok(await onRoad(p), 'on the road'); await still('driving', false);
  await p.context().close();
}
if (only.includes('plain')) {
  for (const q of ['city=tartu&fin=0', 'city=tartu&fin=1&garage=0']) {
    console.log('the garage of before:', q);
    const p = await page(q);
    await p.waitForTimeout(500);
    ok(await p.evaluate(() => !document.querySelector('#gmap') && !document.body.classList.contains('gm') && document.querySelector('#cards').getBoundingClientRect().height > 40 && !performance.getEntriesByType('resource').some((r) => /garagemap\/|\/garage\/(m|t|ps|pl)-/.test(r.name))), 'as it was, and none of the new files asked for');
    await p.context().close();
  }
}
await browser.close();
console.log(bad ? `${bad} FAILED` : 'all well');
process.exit(bad ? 1 : 0);
