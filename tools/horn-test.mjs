// The horn (V, src/audio-horn.js, src/net/hornrules.js) between players, on the real page and in the real room.
// Run (after npm run build):  node --import ./tools/draw-nothing.mjs tools/horn-test.mjs [port=<a running wrangler dev>] [wav=<dir>]     (two minutes)
//   the server: near ones and those who watch hear it, those far off and a car off the map do not; a script that hammers it is held; nobody is shut for honking
//   two pages: a tap is short, a held key sounds as long for both, each press begins anew, others are told of HORN_MAX, not under the big map, none past HORN_HEAR
//   the sound: rendered, how loud ours is and how another's falls off; `wav` writes it down
import { createRequire } from 'module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import { HORN_MAX, HORN_HEAR, HORN_REACH, HORN_WINDOW_S, HORN_SHORT, HORN_LONG, createHornGate } from '../src/net/hornrules.js';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const PORT = +(arg.port || 8797), base = `http://127.0.0.1:${PORT}`, sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let bad = 0;
const check = (name, ok, more = '') => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${more !== '' ? `  (${more})` : ''}`); };

{ // the gate by itself: hammered 20 times a second for a minute
  const g = createHornGate(), got = [];
  for (let i = 0; i < 1200; i++) if (g(i / 20)) got.push(i / 20);
  const worst = Math.max(...got.map((t) => got.filter((u) => u >= t && u < t + HORN_WINDOW_S).length));
  check('a hammered key: never more than allowed', worst === HORN_MAX, `${got.length} in a minute`);
}
if (!arg.port) {
  const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/horn-test-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(300)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 120000) { console.log('FAIL wrangler dev did not start'); process.exit(1); }
}

// ---- the server, with bare sockets
const X = -240, Z = 10980;
function player(name, x, w = 'map') {
  return new Promise((done, fail) => {
    const ws = new WebSocket(`ws://127.0.0.1:${PORT}/api/ws`), me = { ws, name, horns: [], ends: [], shut: false };
    let iv = 0;
    ws.onerror = () => fail(new Error('socket'));
    ws.onclose = () => { me.shut = true; clearInterval(iv); };
    ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'hn') me.horns.push(m.id); if (m.t === 'hx') me.ends.push(m.id); if (m.t === 'welcome') { me.id = m.id; done(me); } };
    ws.onopen = () => {
      ws.send(JSON.stringify({ t: 'hello', name, car: 'm3', w, b: 1 }));
      const at = () => { if (ws.readyState !== 1) return; ws.send(x === null ? 'ping' : JSON.stringify({ t: 's', p: [x, Z, 40, 0, 0, 0, 0, 0, 0] })); };
      at(); iv = setInterval(at, 200);
    };
    me.honk = () => { ws.send('{"t":"hn"}'); ws.send('{"t":"hx"}'); };
  });
}
const server = (async () => {
  const [A, near, far, see, garage] = await Promise.all([player('HornA', X), player('HornNear', X + 60), player('HornFar', X + HORN_REACH + 300), player('HornSees', null, 'watch'), player('HornGarage', null, 'garage')]);
  await sleep(700);
  A.honk(); await sleep(500);
  check('server: heard near, and by who watches', near.horns.length === 1 && near.horns[0] === A.id && near.ends.length === 1 && near.ends[0] === A.id && see.horns.length === 1);
  check('server: not far off, in a garage, or by oneself', !far.horns.length && !garage.horns.length && !A.horns.length);
  garage.honk(); await sleep(400);
  check('server: a car off the map has no horn', near.horns.length === 1);
  for (let i = 0; i < 13; i++) A.honk();
  await sleep(500);
  check('server: a script is held', near.horns.length === HORN_MAX + 2 && near.ends.length === HORN_MAX + 2, `${near.horns.length} of 14`);
  check('server: nobody is shut for it', ![A, near, far, see, garage].some((p) => p.shut));
  for (const p of [A, near, far, see, garage]) p.ws.close();
})();

// ---- two pages
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name) {
  const p = await (await b.newContext({ viewport: { width: 640, height: 360 } })).newPage();
  p.errs = []; p.on('pageerror', (e) => p.errs.push(e.message.slice(0, 200)));
  await p.addInitScript((n) => {
    localStorage.setItem('kvissuroam.name', n);
    window.__beeps = []; // (each sawtooth: [begun, over], in the sound's own seconds)
    const P = OscillatorNode.prototype, start = P.start, stop = P.stop;
    P.start = function (t) { if (this.type === 'sawtooth') __beeps.push(this.__b = [t, 0]); return start.call(this, t); };
    P.stop = function (t) { if (this.__b) this.__b[1] = t; return stop.call(this, t); };
  }, name);
  await p.goto(`${base}/?city=tartu&hidden=1&q=low`, { timeout: 60000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 120000 });
  await p.evaluate(() => { __game.setCar('m3', true); __game.startDriving(); });
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online && !document.querySelector('#getready.show'), null, { timeout: 120000 });
  return p;
}
const [A, B] = await Promise.all([open('HornOne'), open('HornTwo')]);
const put = (p, x) => p.evaluate(async ([x, z]) => { await __game.world.loadAround(x, z, 200); __game.place({ x, z, yaw: 0 }); }, [x, Z]);
const count = (p) => p.evaluate(() => __beeps.length / 2), clear = () => Promise.all([A, B].map((p) => p.evaluate(() => { __beeps.length = 0; })));
const longs = (p) => p.evaluate(() => __beeps.filter((_, i) => !(i % 2)).map(([a, b]) => +(b - a).toFixed(2)));
const hold = async (ms) => { await B.keyboard.down('KeyV'); await sleep(ms); await B.keyboard.up('KeyV'); };
const near = (v, a, b) => v >= a && v <= b;
await Promise.all([put(A, X), put(B, X + 12)]);
const idB = await B.evaluate(() => __game.mp().id);
await A.waitForFunction((id) => __game.mp().bodies().some((r) => r.id === id) && !document.querySelector('#getready.show'), idB, { timeout: 30000 });
await B.waitForFunction(() => !document.querySelector('#getready.show'), null, { timeout: 30000 });
// (a page just begun may have no place for the other yet, or its sound still asleep: honk until the first one is through)
for (let i = 0; i < 6 && !await count(A); i++) { await hold(40); await sleep(1500); }
check('pages: both hear', await count(A) > 0 && await count(B) > 0);
await sleep(HORN_WINDOW_S * 1000); await clear();
await hold(40); await sleep(900);
let lb = await longs(B), la = await longs(A);
check('pages: a tap is short, here and there', lb.length === 1 && la.length === 1 && near(lb[0], HORN_SHORT, HORN_SHORT + 0.35) && near(la[0], HORN_SHORT, HORN_SHORT + 0.5), `${lb} and ${la} s`);
await clear(); await hold(2000); await sleep(600);
lb = await longs(B); la = await longs(A);
check('pages: held for 2 s it sounds as long, here and there', lb.length === 1 && la.length === 1 && near(lb[0], 1.9, 2.7) && near(la[0], 1.7, 2.9), `${lb} and ${la} s`);
await clear(); await hold(40); await sleep(100); await hold(40); await sleep(900);
const two = await B.evaluate(() => [__beeps[0], __beeps[2]]);
check('pages: pressed again before it ended, it is cut short and begins anew', await count(B) === 2 && await count(A) === 2 && two[0][1] - two[0][0] < HORN_SHORT && two[1][0] > two[0][0], JSON.stringify(await longs(B)));
await clear(); await hold(HORN_LONG * 1000 + 800); await sleep(300);
lb = await longs(B); la = await longs(A);
check('pages: never longer than HORN_LONG', near(lb[0], HORN_LONG, HORN_LONG + 0.3) && near(la[0], HORN_LONG, HORN_LONG + 0.3), `${lb} and ${la} s`);
await clear(); await B.keyboard.down('KeyV'); await sleep(900); await B.evaluate(() => window.dispatchEvent(new Event('blur'))); await sleep(500);
check('pages: let go as the window loses the keys', (await longs(B))[0] < 2 && (await longs(A))[0] < 2); await B.keyboard.up('KeyV');
await sleep(HORN_WINDOW_S * 1000); await clear();
for (let i = 0; i < 14; i++) { await B.keyboard.press('KeyV'); await sleep(60); }
await sleep(900);
check('pages: hammered, each press is heard by oneself, the others hear HORN_MAX', await count(B) === 14 && await count(A) === HORN_MAX && await B.evaluate(() => __game.mp().online), `${await count(B)} and ${await count(A)}`);
await sleep(HORN_WINDOW_S * 1000); await clear();
await B.keyboard.press('KeyM'); await sleep(500); await B.keyboard.press('KeyV'); await sleep(400);
check('pages: not under the big map', await count(B) === 0 && await count(A) === 0);
await B.keyboard.press('KeyM'); await sleep(300);
await put(B, X + HORN_HEAR + 60); await sleep(2500); await clear();
await B.keyboard.press('KeyV'); await sleep(700);
check('pages: far off, only the one who honks hears it', await count(B) === 1 && await count(A) === 0, `${await count(B)} and ${await count(A)}`);
check('pages: no errors', !A.errs.length && !B.errs.length, [...A.errs, ...B.errs].join(' | '));
await server;

// ---- the sound by itself: ours, another's at 10, 40 and 90 m, one after another
const src = fs.readFileSync(new URL('../src/audio-horn.js', import.meta.url), 'utf8').replace(/^import .*$/m, `const HORN_HEAR = ${HORN_HEAR}, HORN_LONG = ${HORN_LONG}, HORN_SHORT = ${HORN_SHORT};`).replace(/^export /gm, '');
const pcm = await A.evaluate(async (code) => {
  const createHorn = new Function(`${code}; return createHorn;`)();
  const sr = 44100, all = [];
  for (const d of [0, 10, 40, 90]) {
    const c = new OfflineAudioContext(1, sr, sr), h = createHorn();
    if (d) h.other(c, c.destination, null, 'a', 'm3', () => [d, 0, -0.6], { position: { x: 0, y: 0, z: 0 }, matrixWorld: { elements: [1, 0, 0] } }); else h.own(c, c.destination, 'm3');
    if (d) h.otherEnd(c, 'a'); else h.ownEnd(c);
    all.push(Array.from((await c.startRendering()).getChannelData(0)));
  }
  return all;
}, src);
const rms = pcm.map((x) => { const y = x.slice(0, 44100 * 0.6).filter((v) => Math.abs(v) > 1e-6); return Math.sqrt(y.reduce((s, v) => s + v * v, 0) / Math.max(1, y.length)); });
check('sound: ours not loud, theirs falling off', rms[0] > 0.02 && rms[0] < 0.08 && rms[1] < rms[0] && rms[2] < rms[1] * 0.6 && rms[3] < rms[2] * 0.6 && rms[3] > 0, rms.map((v) => v.toFixed(4)).join(', '));
check('sound: over by itself', pcm.every((x) => Math.abs(x.at(-1)) < 1e-4));
if (arg.wav) {
  const x = pcm.flat(), o = Buffer.alloc(44 + x.length * 2);
  o.write('RIFF', 0); o.writeUInt32LE(36 + x.length * 2, 4); o.write('WAVEfmt ', 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(1, 22); o.writeUInt32LE(44100, 24); o.writeUInt32LE(88200, 28); o.writeUInt16LE(2, 32); o.writeUInt16LE(16, 34); o.write('data', 36); o.writeUInt32LE(x.length * 2, 40);
  x.forEach((v, i) => o.writeInt16LE(Math.round(Math.max(-1, Math.min(1, v * 4)) * 32000), 44 + i * 2));
  fs.mkdirSync(arg.wav, { recursive: true }); fs.writeFileSync(`${arg.wav}/horn.wav`, o);
}
await b.close();
console.log(bad ? `horn test: ${bad} FAILED` : 'horn test: all ok');
process.exit(bad ? 1 : 0);
