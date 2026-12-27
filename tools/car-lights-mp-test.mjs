// Other players' car lamps, as each player sees them (Martin, 26 Dec 2026: "add multiplayer tests too. How the new lights are shown etc etc").
// Run (after npm run build):  node tools/car-lights-mp-test.mjs [only=drive,look,phone,crowd,crowdPhone] [n=10,25] [port=<a running wrangler dev>] [shots=<dir>]
//   (starts wrangler dev on 8795 itself; half a minute for `drive`, three to four for each of the others)
// Real pages in the game's real room. One driver drives, brakes, stands and reverses on its own keys; the others look on.
//   drive   what goes over the wire: on the looker's page the driver's brake and reverse lamps go on and off with the driver's own, within 0.7 s (0.2 here as a rule), both ways
//   look    what a computer's picture shows of them: red behind, clearly brighter on the brakes, white in reverse, white head lamps from ahead, their light on the road
//           before the car, all of it gone with the slider at 0; far off and from its own side the lamps that face away are not drawn; a car that leaves takes its lamps along
//   phone   the same picture on a phone
//   crowd, crowdPhone   (Martin, 27 Dec 2026: "the multiplayer test with 10 and 25 cars") so many drivers in the room, in a column up the street before the looker, of every kind of car,
//           each braking and reversing on a clock of its own: every change of every car's lamps is seen, how much later, what so many lit cars cost the page a frame and the
//           card in drawings (against the same cars with their lamps off), no program made in a drawing, and in the picture a red pair behind every car in view
// Pictures are compared with the lamps on and off on the same view, so nothing else in it counts. Software drawing: a frame takes a second.
import { createRequire } from 'module';
import { spawn } from 'node:child_process';
import fs from 'node:fs';
const { chromium, devices } = createRequire(import.meta.url)('playwright');
const arg = Object.fromEntries(process.argv.slice(2).map((a) => a.split('=')));
const ONLY = (arg.only || 'drive,look,phone,crowd,crowdPhone').split(','), CITY = 'helsinki', PORT = +(arg.port || 8795), base = `http://127.0.0.1:${PORT}`;
// (a broad street with room before and behind: x, z, and the way the cars look)
const [X, Z, YAW] = { helsinki: [-615, 9521, 0.6] }[CITY];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
if (!arg.port) {
  const dev = spawn('npx', ['wrangler', 'dev', '--port', String(PORT), '--inspector-port', String(PORT + 1000), '--persist-to', `/tmp/car-lights-mp-${process.pid}`], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore', detached: true });
  process.on('exit', () => { try { process.kill(-dev.pid); } catch { /* gone */ } });
}
for (let t0 = Date.now(); ; await sleep(500)) {
  try { if ((await fetch(`${base}/api/online`)).ok) break; } catch { /* not yet */ }
  if (Date.now() - t0 > 180000) throw new Error('wrangler dev did not start');
}
let bad = 0;
const check = (name, ok, detail = '') => { if (!ok) bad++; console.log(`   ${ok ? 'ok   ' : 'FAIL '} ${name}${detail ? `  (${detail})` : ''}`); };
const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function open(name, car, { phone = false, draw = false } = {}) {
  const ctx = await b.newContext(phone ? { ...devices['iPhone 13 landscape'], deviceScaleFactor: 1 } : { viewport: { width: 640, height: 360 } });
  const p = await ctx.newPage();
  p.errs = []; p.on('pageerror', (e) => p.errs.push(e.message.slice(0, 200)));
  await p.addInitScript((n) => {
    localStorage.setItem('kvissuroam.name', n);
    // (nothing is drawn until __draw is set: so a driver drives, and a looker's page is ready, at a full rate; __drawn counts the frames that are)
    window.__drawn = 0;
    const iv = setInterval(() => { const r = window.__game?.renderer; if (!r || !__game.mode) return; clearInterval(iv); const was = r.render; r.render = function (...a) { if (window.__draw) { __drawn++; return was.apply(this, a); } }; }, 30);
  }, name);
  await p.goto(`${base}/?city=${CITY}&hidden=1&${draw ? 'gfx=high&dynres=0&hold=0' : 'q=low'}`, { timeout: 120000 });
  await p.waitForFunction(() => window.__game?.race?.() && __game.mode === 'menu', null, { timeout: 180000 });
  await p.evaluate((c) => { __game.setCar(c, true); __game.startDriving(); }, car);
  await p.waitForFunction(() => __game.mode === 'drive' && !__game.flying && __game.mp().online, null, { timeout: 180000 });
  return p;
}
const put = (p, ahead, side = 0, turn = 0) => p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 200); __game.place({ x, z, yaw }); },
  [X + Math.sin(YAW) * ahead + Math.cos(YAW) * side, Z - Math.cos(YAW) * ahead + Math.sin(YAW) * side, YAW + turn]);
const until = async (p, fn, a, ms = 30000) => { for (let t0 = Date.now(); Date.now() - t0 < ms; await sleep(100)) if (await p.evaluate(fn, a)) return true; return false; };
const idOf = (p) => p.evaluate(() => __game.mp().id);

console.log(`car lamps between players, ${CITY}`);
const pairs = ['drive', 'look', 'phone'].some((k) => ONLY.includes(k)), D = pairs ? await open('LampDriver', 'm3') : null, idD = D && await idOf(D);

if (ONLY.includes('drive')) {
  console.log('what goes over the wire');
  const A = await open('LampLooker', 'w201');
  await Promise.all([put(A, 0), put(D, 14)]);
  check('the looker has the driver', await until(A, (id) => !!__game.mp().bodies().find((r) => r.id === id), idD));
  const watch = (p, id) => p.evaluate((id) => { window.__log = []; let was = ''; window.__iv = setInterval(() => { const r = id === null ? __game.car : __game.mp().bodies().find((q) => q.id === id); if (!r) return; const s = `${id === null ? +(r.brake > 0) : +!!r.brake}${+!!r.reversing}`; if (s !== was) __log.push([Date.now(), was = s]); }, 15); }, id);
  await watch(A, idD); await watch(D, null);
  const lit = await A.evaluate(() => __game.carLights.count);
  await D.keyboard.down('ArrowUp'); await sleep(2500); await D.keyboard.up('ArrowUp'); await sleep(400);
  await D.keyboard.down('ArrowDown'); await sleep(5000); await D.keyboard.up('ArrowDown'); await sleep(300);
  await D.keyboard.down('ArrowUp'); await sleep(2500); await D.keyboard.up('ArrowUp'); await sleep(600);      // (it stays in reverse until the driver goes forward again)
  const own = await D.evaluate(() => { clearInterval(__iv); return __log; }), seen = await A.evaluate(() => { clearInterval(__iv); return __log; });
  for (const [what, k] of [['brake', 0], ['reverse', 1]]) {
    const first = (l, v) => { const i = l.findIndex((e) => e[1][k] === '1'); return v ? l[i]?.[0] : l.slice(i + 1).find((e) => e[1][k] === '0')?.[0]; };
    for (const v of [1, 0]) { const a = first(own, v), s = first(seen, v); check(`${what} lamps ${v ? 'on' : 'off'} as the driver's own`, a && s && s - a < 700 && s - a > -50, a && s ? `${s - a} ms later` : `own ${JSON.stringify(own.map((e) => e[1]))} seen ${JSON.stringify(seen.map((e) => e[1]))}`); }
  }
  check('the looker sees more lamps than its own two', lit > 2, String(lit));
  check('no errors', !A.errs.length && !D.errs.length, [...A.errs, ...D.errs].join(' | '));
  await A.context().close();
}

for (const kind of ['look', 'phone']) {
  if (!ONLY.includes(kind)) continue;
  console.log(kind === 'phone' ? "a phone's picture" : "a computer's picture");
  const phone = kind === 'phone', A = await open(phone ? 'LampPhone' : 'LampPicture', 'w201', { phone, draw: true });
  await A.addStyleTag({ content: '#hud, #touch, #getready { visibility: hidden !important; }' });
  // the driver's car held to a state (the record the lamps are laid from: how the state gets there is `drive`'s part)
  await A.evaluate((id) => {
    const L = __game.carLights, up = L.update;
    L.update = function (dt, car, model, others, ...rest) { const r = others.find((q) => q.id === id); if (r) { r.brake = window.__state === 'brake'; r.reversing = window.__state === 'reverse'; } return up.call(this, dt, car, model, others, ...rest); };
  }, idD);
  // the light its lamps add to the picture in a box of the car's own (m to its right, up, behind its middle, half as wide, half as high)
  const boxes = { rear: [0, 0.75, 2.2, 0.95, 0.35], front: [0, 0.65, -2.2, 0.95, 0.35], road: [0, 0.02, -7, 1.6, 0.1] };
  const shot = async (state, box, name) => {
    const pic = async (k) => {
      const f0 = await A.evaluate(([state, k]) => { __game.carLights.k = k; window.__state = state; window.__draw = true; return __drawn; }, [state, k]);
      await until(A, (f) => __drawn > f, f0 + 60, 90000);      // (some ten frames: the picture is built up over several)
      return (await A.screenshot({ type: 'png' })).toString('base64');
    };
    const on = await pic(1), off = await pic(0);
    if (arg.shots) { fs.mkdirSync(arg.shots, { recursive: true }); fs.writeFileSync(`${arg.shots}/${kind}-${name}.png`, Buffer.from(on, 'base64')); fs.writeFileSync(`${arg.shots}/${kind}-${name}-off.png`, Buffer.from(off, 'base64')); }
    return A.evaluate(async ([on, off, id, box]) => {
      const g = __game, r = g.mp().bodies().find((q) => q.id === id), c = g.camera, s = Math.sin(r.yaw), k = Math.cos(r.yaw), M = c.projectionMatrix.clone().multiply(c.matrixWorldInverse), V = c.position.clone();
      let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      for (const a of [-1, 1]) for (const u of [-1, 1]) {
        const x = box[0] + a * box[3], y = r.y + box[1] + u * box[4], z = box[2];
        V.set(r.x + k * x - s * z, y, r.z + s * x + k * z).applyMatrix4(M);
        const px = (V.x + 1) / 2 * innerWidth, py = (1 - V.y) / 2 * innerHeight; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);
      }
      const read = async (b64) => { const m = await createImageBitmap(await (await fetch(`data:image/png;base64,${b64}`)).blob()), cv = new OffscreenCanvas(m.width, m.height), q = cv.getContext('2d'); q.drawImage(m, 0, 0); return q.getImageData(Math.max(0, x0), Math.max(0, y0), Math.max(2, x1 - x0), Math.max(2, y1 - y0)).data; };
      const a = await read(on), z = await read(off), d = [0, 0, 0]; let most = [0, 0, 0], by = -1;
      for (let i = 0; i < a.length; i += 4) { const q = [a[i] - z[i], a[i + 1] - z[i + 1], a[i + 2] - z[i + 2]], sum = q[0] + q[1] + q[2]; for (let j = 0; j < 3; j++) d[j] += q[j]; if (sum > by) { by = sum; most = q; } }
      return { mean: d.map((v) => +(v / (a.length / 4)).toFixed(1)), most, size: [Math.round(x1 - x0), Math.round(y1 - y0)] };
    }, [on, off, idD, box]);
  };
  const say = (o) => `mean ${o.mean}, brightest ${o.most}, ${o.size.join(' by ')} pixels`;
  const stand = async (...at) => { await A.evaluate(() => { window.__draw = false; }); await put(D, ...at); await sleep(3500); };
  // (beside the looker's own car, or that would stand before it)
  await put(A, 0); await stand(7, -3.2);
  await until(A, (id) => { const r = __game.mp().bodies().find((q) => q.id === id); return r && __game.mp().remote(id)?.near; }, idD, 60000);
  await sleep(2000);
  check('the driver is there as a whole car', await A.evaluate((id) => !!__game.mp().remote(id)?.near, idD));
  const tail = await shot('stand', boxes.rear, 'tail'), brake = await shot('brake', boxes.rear, 'brake'), rev = await shot('reverse', boxes.rear, 'reverse');
  check('red behind, always on', tail.most[0] > 25 && tail.most[0] > 2 * tail.most[1], say(tail));
  check('brighter on the brakes', brake.mean[0] > tail.mean[0] * 1.3 && brake.most[0] > brake.most[1], say(brake));
  check('white in reverse', rev.mean[1] > tail.mean[1] + 0.5 && rev.mean[2] > tail.mean[2] + 0.5, say(rev));
  await stand(12, -3.2, Math.PI);
  const head = await shot('stand', boxes.front, 'head');
  check('white head lamps from ahead', head.most[1] > 40 && head.most[2] > 40, say(head));
  if (!phone || await A.evaluate(() => !!__game.look?.taa)) { const road = await shot('stand', boxes.road, 'road'); check('their light on the road before it', road.mean[0] + road.mean[1] + road.mean[2] > 6, say(road)); }
  const n1 = await A.evaluate(() => { __draw = false; __game.carLights.k = 1; return new Promise((r) => setTimeout(() => r(__game.carLights.count), 2500)); });
  await stand(900);
  const n2 = await A.evaluate(() => __game.carLights.count);
  check('a car far away takes its lamps along', n2 < n1, `${n1} sheets of light, then ${n2}`);
  check('no errors', !A.errs.length, A.errs.join(' | '));
  await A.context().close();
}
// ---- many of them: drivers without a page, each a socket of its own that sends its place ten times a second as a page does
const KINDS = ['m3', 'w201', 'impreza', 'f40', 'cgt', 'audi200', 'enyaq', 'passat', 'rav4', 'bz4x', 'crv', 'mazda6', 'focus', 'lfa', 'murcielago', 'gt3rs'];
class Driver {
  constructor(k) {
    this.k = k; this.row = k >> 1; this.side = k % 2 ? 1.9 : -1.9; this.ahead = 12 + this.row * 8.5; this.y = 0; this.log = []; this.was = ''; this.hold = null; this.id = null;
    this.ws = new WebSocket(`${base.replace('http', 'ws')}/api/ws?city=${CITY}`, { headers: { 'cf-connecting-ip': `10.2.${k >> 8}.${k & 255}` } });
    this.ws.onopen = () => { this.ws.send(JSON.stringify({ t: 'hello', b: 1, name: `Crowd${k}`, car: KINDS[k % KINDS.length] })); this.iv = setInterval(() => this.tell(), 100); this.pg = setInterval(() => this.ws.send('ping'), 20000); };
    this.ws.onmessage = (e) => { if (e.data === 'pong') return; const m = JSON.parse(e.data); if (m.t === 'welcome') { this.id = m.id; this.ws.send(JSON.stringify({ t: 'drv', on: 1 })); } };
  }
  // (it brakes for a second and more every four to six, and every third time stands in reverse for as long)
  state(t) { if (this.hold) return this.hold; const T = 4000 + (this.k * 337) % 2000, u = (t + this.k * 971) % (3 * T), i = Math.floor(u / T); return u - i * T < 1300 ? (i === 2 ? '01' : '10') : '00'; }
  tell() {
    if (this.ws.readyState !== 1) return;
    const now = Date.now(), s = this.state(now), x = X + Math.sin(YAW) * this.ahead + Math.cos(YAW) * this.side, z = Z - Math.cos(YAW) * this.ahead + Math.sin(YAW) * this.side;
    if (s !== this.was) this.log.push([now, this.was = s]);
    this.ws.send(JSON.stringify({ t: 's', p: [+x.toFixed(2), +z.toFixed(2), this.y, YAW, 0, 0, 0, 0, 0, +s[0], +s[1], 0, 0, 0, 900, 0, 0, 0, 0, 0, 4 | (1 << 14), now % 60000] }));
  }
  leave() { clearInterval(this.iv); clearInterval(this.pg); this.ws.close(); }
}
for (const kind of ['crowd', 'crowdPhone']) {
  if (!ONLY.includes(kind)) continue;
  const phone = kind === 'crowdPhone', A = await open(phone ? 'CrowdPhone' : 'CrowdLooker', 'w201', { phone, draw: true });
  await A.addStyleTag({ content: '#hud, #touch, #getready { visibility: hidden !important; }' });
  await put(A, 0);
  const cars = [];
  for (const n of String(arg.n || '10,25').split(',').map(Number)) {
    console.log(`${n} other cars, ${phone ? 'a phone' : 'a computer'}`);
    await A.evaluate(() => { window.__draw = false; });
    while (cars.length < n) cars.push(new Driver(cars.length));
    // (each stands on the ground as the looker's page has it)
    const ys = await A.evaluate((at) => at.map(([x, z]) => +__game.world.heightAt(x, z).toFixed(2)), cars.map((c) => [X + Math.sin(YAW) * c.ahead + Math.cos(YAW) * c.side, Z - Math.cos(YAW) * c.ahead + Math.sin(YAW) * c.side]));
    cars.forEach((c, i) => { c.y = ys[i]; c.hold = null; });
    check(`all ${n} are there`, await until(A, (n) => __game.mp().bodies().length >= n, n, 60000), String(await A.evaluate(() => __game.mp().bodies().length)));
    await sleep(8000);      // (their models)
    const ids = cars.map((c) => c.id);
    // every change of every car's lamps, as the looker's page has it, for 20 s; and what the lamps cost the page a frame
    await A.evaluate((ids) => {
      const L = __game.carLights, g = __game; L.k = 1; L.__up ||= L.update; window.__seen = ids.map(() => []); const was = ids.map(() => ''); window.__cost = [0, 0]; window.__js = [0, 0];
      L.update = function (...a) { const t = performance.now(); const r = L.__up.apply(this, a); __cost[0] += performance.now() - t; __cost[1]++; __js[0] += g.lastFrame.all; __js[1]++; return r; };
      window.__iv = setInterval(() => { for (const r of g.mp().bodies()) { const i = ids.indexOf(r.id); if (i < 0) continue; const s = `${+!!r.brake}${+!!r.reversing}`; if (s !== was[i]) __seen[i].push([Date.now(), was[i] = s]); } }, 15);
    }, ids);
    const t0 = Date.now(); await sleep(20000); const t1 = Date.now(); await sleep(900);
    const got = await A.evaluate(() => { clearInterval(__iv); return { seen: __seen, cost: __cost[0] / __cost[1], js: __js[0] / __js[1], lamps: __game.carLights.count, whole: __game.mp().bodies().filter((r) => __game.mp().remote(r.id)?.near).length }; });
    let told = 0, missed = 0; const late = [];
    cars.forEach((c, i) => { for (const [t, s] of c.log) { if (t < t0 + 300 || t > t1) continue; told++; const e = got.seen[i].find((q) => q[1] === s && q[0] >= t - 50 && q[0] < t + 1200); if (e) late.push(e[0] - t); else missed++; } });
    late.sort((a, b) => a - b);
    check('every change of their lamps is seen', !missed && told > n, `${told} changes, ${missed} missed; ${late[late.length >> 1]} ms later as a rule, ${late.at(-1)} at most`);
    check('within 0.7 s', late.at(-1) < 700);
    check('every car has its lamps', got.lamps >= 2 * Math.min(n, 60), `${got.lamps} sheets of light, ${got.whole} drawn as whole cars`);
    check('what they cost the page a frame', got.cost < 0.5, `${got.cost.toFixed(3)} ms of ${got.js.toFixed(1)}`);
    // the picture: all of them standing on their brakes, their lamps on and off
    cars.forEach((c) => { c.hold = '10'; }); await sleep(1500);
    const pic = async (k) => {
      const f0 = await A.evaluate((k) => { const g = __game; g.carLights.k = k; window.__draw = true; return __drawn; }, k);
      await until(A, (f) => __drawn > f, f0 + 30, 200000);      // (some five frames first: the picture is built up over several)
      const calls = await A.evaluate(async () => { const G = WebGL2RenderingContext.prototype, was = {}, c = window.__calls = { n: 0, progs: 0, lamps: 0 }, R = __game.renderer, rb = R.renderBufferDirect; R.renderBufferDirect = function (cam, sc, geo, mat, o, g) { if (o.name === "cars' lamps") c.lamps++; return rb.call(R, cam, sc, geo, mat, o, g); }; for (const m of ['drawElements', 'drawArrays', 'drawElementsInstanced', 'drawArraysInstanced']) { was[m] = G[m]; G[m] = function (...a) { c.n++; return was[m].apply(this, a); }; } was.linkProgram = G.linkProgram; G.linkProgram = function (p) { c.progs++; return was.linkProgram.call(this, p); }; const f = __drawn; const fr = __game.renderer.info.render.frame; await new Promise((r) => { const iv = setInterval(() => { if (__drawn > f + 24) { clearInterval(iv); r(); } }, 50); }); Object.assign(G, was); R.renderBufferDirect = rb; return { ...c, passes: __drawn - f, frames: __game.renderer.info.render.frame - fr }; });
      return [(await A.screenshot({ type: 'png' })).toString('base64'), calls];
    };
    const [on, c1] = await pic(1), [off, c0] = await pic(0);
    if (arg.shots) { fs.mkdirSync(arg.shots, { recursive: true }); fs.writeFileSync(`${arg.shots}/${kind}-${n}.png`, Buffer.from(on, 'base64')); fs.writeFileSync(`${arg.shots}/${kind}-${n}-off.png`, Buffer.from(off, 'base64')); }
    const lit = await A.evaluate(async ([on, off, ids]) => {
      const g = __game, cam = g.camera, M = cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse), V = cam.position.clone();
      const read = async (b64) => { const m = await createImageBitmap(await (await fetch(`data:image/png;base64,${b64}`)).blob()), cv = new OffscreenCanvas(m.width, m.height), q = cv.getContext('2d'); q.drawImage(m, 0, 0); return q.getImageData(0, 0, m.width, m.height); };
      const a = await read(on), z = await read(off), out = [];
      for (const r of g.mp().bodies()) {
        if (!ids.includes(r.id)) continue;
        const s = Math.sin(r.yaw), k = Math.cos(r.yaw); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
        for (const u of [-1.05, 1.05]) for (const h of [0.35, 1.25]) { V.set(r.x + k * u - s * 2.2, r.y + h, r.z + s * u + k * 2.2).applyMatrix4(M); const px = (V.x + 1) / 2 * a.width, py = (1 - V.y) / 2 * a.height; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py); }
        let best = 0; for (let y = Math.max(0, Math.floor(y0)); y <= Math.min(a.height - 1, y1); y++) for (let x = Math.max(0, Math.floor(x0)); x <= Math.min(a.width - 1, x1); x++) { const i = (y * a.width + x) * 4, red = (a.data[i] - z.data[i]) - Math.max(0, a.data[i + 1] - z.data[i + 1]); if (red > best) best = red; }
        out.push([Math.round(Math.hypot(r.x - cam.position.x, r.z - cam.position.z)), best, x1 > 0 && x0 < a.width]);
      }
      return out.sort((p, q) => p[0] - q[0]);
    }, [on, off, ids]);
    const near = lit.filter((l) => l[2]), red = near.filter((l) => l[1] > 25).length;
    check('red behind the cars in view', red >= near.length * 0.7, `${red} of ${near.length} (a car may stand before another): ${near.map((l) => `${l[0]} m +${l[1]}`).join(', ')}`);
    // (the scene's other drawings differ from frame to frame: the car's look round draws another side each)
    check('one drawing a pass at most for all their lamps', c1.lamps > 0 && c1.lamps <= c1.passes && !c0.lamps, `${c1.lamps} in ${c1.passes} passes, ${c0.lamps} with the lamps off; ${(c1.n / c1.passes).toFixed(1)} drawings a pass in all`);
    check('no program made in a drawing', !c1.progs && !c0.progs, `${c1.progs + c0.progs}`);
  }
  check('no errors', !A.errs.length, A.errs.join(' | '));
  await A.evaluate(() => { window.__draw = false; });
  cars.forEach((c) => c.leave());
  check('they take their lamps along', await until(A, () => __game.carLights.count <= 2 + __game.mp().bodies().length * 2 && __game.mp().bodies().length <= 1, null, 30000), String(await A.evaluate(() => __game.carLights.count)));
  await A.context().close();
}
await b.close();
console.log(bad ? `${bad} FAILED` : 'all good');
process.exit(bad ? 1 : 0);
