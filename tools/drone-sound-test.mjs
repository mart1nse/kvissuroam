// Our own car heard from the drone (src/audio-ear.js; Martin, 30 Dec 2026), by the numbers: a steady 1000 Hz tone for an engine, the real
// src/audio-space.js in Chromium's OfflineAudioContext. No dev server, no page of the game; some 10 seconds.
//   NODE_PATH=$(npm root -g) node tools/drone-sound-test.mjs
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const srv = createServer((q, r) => {
  if (q.url === '/') { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); return; }
  try { const b = readFileSync(resolve(root, '.' + q.url)); r.setHeader('content-type', 'text/javascript'); r.end(b); } catch { r.statusCode = 404; r.end(); }
});
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const browser = await createRequire(import.meta.url)('playwright').chromium.launch();
const page = await browser.newPage();
await page.goto(`http://127.0.0.1:${srv.address().port}/`);
const R = await page.evaluate(async () => {
  const { createSpace } = await import('/src/audio-space.js');
  const SR = 48000, F = 1000;
  // pose(t): { x, z, k, house } of the car (heading along +x), the camera at 0, 1.2, 0 looking up -z; mode: with the space's echoes or plain (an electric car, the lite sound)
  async function run(T, pose, plain = false) {
    const ctx = new OfflineAudioContext(2, T * SR, SR), sp = createSpace(ctx, ctx.destination);
    if (plain) sp.setOn(false, false);
    const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = F; g.gain.value = 0.05; o.connect(g).connect(sp.input); o.start();
    const cam = { position: { x: 0, y: 1.2, z: 0 }, matrixWorld: { elements: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1] } };
    const car = { x: 0, z: 0, y: 0, yaw: Math.PI / 2 };
    let house = false;
    // (the house: 20 m deep, between z -20 and -40)
    const world = { sdfAt: (x, z) => house ? Math.max(z + 20, -40 - z) : 12, sdfGrad: (x, z, q) => { q[0] = 0; q[1] = 1; return q; }, heightAt: () => 0 };
    const step = (t) => { const p = pose(t); car.x = p.x; car.z = p.z; house = !!p.house; const d = Math.hypot(p.x, p.z); sp.setFar(Math.min(1, Math.max(0, (d - 16) / 16))); sp.listen(p.k, world, car, cam); if (!plain) sp.update(world, car, cam, 1 / 60); };
    step(0);
    for (let i = 1; i < T * 60; i++) ctx.suspend(Math.round(i / 60 * SR / 128) * 128 / SR).then(() => { step(i / 60); ctx.resume(); });
    const b = await ctx.startRendering(), L = b.getChannelData(0), Rr = b.getChannelData(1);
    return {
      on: sp.ear.on,
      db: (a, z) => { let e = 0; for (let i = a * SR | 0; i < z * SR; i++) e += L[i] * L[i] + Rr[i] * Rr[i]; return 10 * Math.log10(e / ((z - a) * SR) + 1e-12); },
      side: (a, z) => { let l = 0, r = 0; for (let i = a * SR | 0; i < z * SR; i++) { l += L[i] ** 2; r += Rr[i] ** 2; } return 10 * Math.log10((r + 1e-12) / (l + 1e-12)); },
      hz: (a, z) => { let n = 0, first = 0, last = 0; for (let i = (a * SR | 0) + 1; i < z * SR; i++) { const p = L[i - 1] + Rr[i - 1], q = L[i] + Rr[i]; if (p < 0 && q >= 0) { const at = i - q / (q - p); if (!n) first = at; last = at; n++; } } return (n - 1) / (last - first) * SR; },
      step: (a, z) => { let m = 0; for (let i = (a * SR | 0) + 1; i < z * SR; i++) m = Math.max(m, Math.abs(L[i] - L[i - 1])); return m; },
    };
  }
  const by = (v, z = -6) => (t) => ({ x: (t - 4) * v, z, k: 1 });
  const [pass, chase, plain, back, cut, house, clear] = await Promise.all([run(8, by(40), true), run(3, () => ({ x: 0, z: -8, k: 0 }), true), run(3, () => ({ x: 0, z: -8, k: 1 }), true),
    run(4, (t) => ({ x: 0, z: -8, k: Math.max(0, Math.min(1, 2 - t)) }), true), run(4, (t) => ({ x: 0, z: t < 2 ? -20 : -200, k: 1 }), true),
    run(3, () => ({ x: 0, z: -70, k: 1, house: true }), true), run(3, () => ({ x: 0, z: -70, k: 1 }), true)]);
  const passHall = await run(8, by(40));
  return { come: pass.hz(1, 1.4), go: pass.hz(6.8, 7.2), far: pass.db(0.8, 1.2), near: pass.db(3.9, 4.2), away: pass.db(6.8, 7.2), left: pass.side(3, 3.4), right: pass.side(4.8, 5.2),
    chase: chase.db(1, 3), chaseOn: chase.on, there: plain.db(1, 3), backOn: back.on, backDb: back.db(3, 4), cutHz: [cut.hz(1.5, 1.9), cut.hz(2.3, 2.7)], cutStep: cut.step(1.9, 2.3), calm: cut.step(1, 1.9),
    house: house.db(1.5, 3), clear: clear.db(1.5, 3), wetFar: passHall.db(0.8, 1.2) - pass.db(0.8, 1.2), wetNear: passHall.db(3.9, 4.2) - pass.db(3.9, 4.2) };
});
await browser.close(); srv.close();
let bad = 0;
const check = (name, ok, note) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}  (${note})`); if (!ok) bad++; };
const f = (x) => x.toFixed(1);
check('coming at 144 km/h its note stands higher, by the speed of sound', Math.abs(R.come / 1000 - 1 / (1 - 40 / 343)) < 0.02, f(R.come));
check('going away lower', Math.abs(R.go / 1000 - 1 / (1 + 40 / 343)) < 0.02, f(R.go));
check('far off it is at least 12 dB under what it is going by', R.near - R.far > 12 && R.near - R.away > 12, `${f(R.far)}, ${f(R.near)}, ${f(R.away)} dB`);
check('it comes from the left and goes to the right', R.left < -3 && R.right > 3, `${f(R.left)}, ${f(R.right)} dB`);
check('8 m off it is about as loud as in the car\'s own view', Math.abs(R.there - R.chase) < 1.5, `${f(R.there)}, ${f(R.chase)} dB`);
check('nothing of it stands in the car\'s own view, nor after the way back', !R.chaseOn && !R.backOn && Math.abs(R.backDb - R.chase) < 0.05, `${f(R.backDb)}, ${f(R.chase)} dB`);
check('a cut of the picture bends no note and does not click', R.cutHz.every((h) => Math.abs(h - 1000) < 2) && R.cutStep < R.calm * 1.3, `${R.cutHz.map(f)}, ${R.cutStep.toFixed(4)} against ${R.calm.toFixed(4)}`);
check('behind a house it is quieter', R.clear - R.house > 5, `${f(R.clear)}, ${f(R.house)} dB`);
check('far off, in an open field too, there is more of the place in it than close by', R.wetFar > R.wetNear + 1, `${f(R.wetFar)}, ${f(R.wetNear)} dB`);
process.exit(bad ? 1 : 0);
