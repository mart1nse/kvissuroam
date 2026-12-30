// The picture's finish (src/look.js) on every way a frame is drawn:
//   node tools/look-test.mjs [port=5198] [only=tartu,tuned]        (dev server; about 5 minutes)
//
// Martin, 14 Dec 2026, minutes after the finish went to Rapla: "whoopsie, black screen". The frame's own picture had an
// edge-smoothed buffer of one format and a texture of another, which a graphics card refuses to resolve, so on every
// desktop with a graphics card the finish put a black frame on the screen. Nothing here had seen it: this machine draws
// in software, and the game gives software drawing no edge smoothing, so all the pictures were taken on the other path.
// `?aatest` gives the software machine edge smoothing, and this test draws each path and looks at what came out:
//   plain     a desktop without edge smoothing (an old computer, software drawing)
//   smoothed  a desktop with it (?aatest): every desktop with a graphics card
//   phone     a phone, the frame drawn smaller and stretched by the finish
//   elsewhere the finish tried in another city (?look=1 in Tartu's plain page, ?rich=0), smoothed
//   audru     the whole look at the Audru circuit (?rich=1 on a Pärnu page), smoothed and as a phone; and Pärnu without it
//   tartu     the look's light part in Tartu (?rich=1 on a Tartu page: the finish and a town's haze), smoothed and as a phone
//   tallinn   the same in Tallinn (?rich=1 on a Tallinn page), smoothed and as a phone
//   builtUp   the picture built up over several frames (src/temporal.js): a Rapla and a Pärnu computer, and phones that ask for it
//   rays      the sun's rays through the crowns (src/rays/, Finland's cities and Riga), on a tree-lined street of Helsinki that looks into the
//             sun: built up, with the frame's own edge smoothing (its depths resolved, which the rays stop at) and as a phone
//             (under the evening sky: the northern lights Helsinki opens with since 25 Dec 2026 have little sun to light the air with)
//   north     Helsinki's harbour and Hämeenlinna's square under the northern lights (src/north/): the lights in the water, the lamps' light
//             through the trees laid on where the frame is built up (src/lamplight.js), and as a phone, which has none of the lamps'; and the
//             ground before our car, which its own lamps light on each of them, and what shows of their light in thick air (src/cars/carlights.js)
//   rain      Riga after rain (the sky it opens with): the wet streets' mirror and the lamps' streaks (src/wetmirror.js), and as a phone
//   estonia   Tartu, Tallinn, Pärnu and Rapla with what is not live there yet (?fin=1, EE_MORE in src/city.js); in Rapla what our car's lamps light
//   without   the same Rapla page without the finish (?look=0), smoothed: what the others are held against
//   tuned     the trial's sliders, a numbered option and single values from the address
//             (?tune=1&opt=2&set=glow:1.5,haze1:300,streak:2.5,blur:1.2), then each numbered option put on in place
// Held for each: the screen shows a picture (its mean brightness and contrast, the HUD hidden: a black frame reads 3 and
// 2), about as bright as the page without the finish, no graphics error, the frame's picture has the samples the path
// should give it, and the finish added its own five programs and no more (a material given a second program for the
// frame's picture would be a hitch at its first drawing, and dozens of programs here). The streaks of speed: none with
// the car standing, some as soon as the camera moves at 100 km/h (`window.__flow`, m/s), and a picture then too.
// Run it after any change to src/look.js, to a render target, or to how the scene reaches the screen (`drawScene`).
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const PORT = arg('port', '5198');
const RAPLA = 'audru=1&rapla=1&city=rapla';
// (a computer's page of the four Estonian cities builds its picture up over several frames since 23 Dec 2026, src/temporal.js, without edge
// smoothing of the frame's own: the cases `builtUp`. The others draw a frame as every phone does: &taa=0)
const CASES = [
  // name, query, phone, look on, samples the frame's picture should have
  ['without', `${RAPLA}&look=0&aatest`, false, false, null],
  ['plain', `${RAPLA}&taa=0`, false, true, 0],
  ['smoothed', `${RAPLA}&taa=0&aatest`, false, true, 4],   // (no patchy fog: its clouds drift by the clock, and the check compares pictures seconds apart)
  ['phone', RAPLA, true, true, 0],
  ['elsewhere', 'look=1&rich=0&taa=0&aatest', false, true, 4],
  // (the Audru circuit's whole look, ?rich=1 on a Pärnu page from 14 Dec 2026, every Pärnu page's since 20 Dec; and one with ?rich=0)
  ['audru', 'audru=1&city=parnu&rich=1&taa=0&aatest', false, true, 4],
  ['audruPhone', 'audru=1&city=parnu&rich=1', true, true, 0],
  ['parnu', 'audru=1&city=parnu&rich=0&aatest', false, false, null],
  // (Tartu's trial of the look's light part, ?rich=1 on a Tartu page, 15 Dec 2026: the finish and a town's haze, no mirror)
  ['tartu', 'city=tartu&rich=1&taa=0&aatest', false, true, 4],
  ['tartuPhone', 'city=tartu&rich=1', true, true, 0],
  // (and Tallinn's, the same look, ?rich=1 on a Tallinn page, 15 Dec 2026 late)
  ['tallinn', 'city=tallinn&rich=1&taa=0&aatest', false, true, 4],
  ['tallinnPhone', 'city=tallinn&rich=1', true, true, 0],
  // (the picture built up over several frames: a computer's page of a launched city, src/city.js LAUNCHED; a phone's only when asked)
  ['builtUp', `${RAPLA}&aatest`, false, true, 0, true],
  ['builtUpAudru', 'audru=1&city=parnu&aatest', false, true, 0, true],
  ['builtUpTartu', 'city=tartu&aatest', false, true, 0, true],
  ['builtUpTallinn', 'city=tallinn&aatest', false, true, 0, true],
  ['builtUpPhone', 'city=tartu&rich=1&taa=1', true, true, 0, true],
  ['builtUpAsked', `${RAPLA}&taa=1`, true, true, 0, true],
  ['rays', 'city=helsinki&fin=1&sky=evening&aatest', false, true, 0, true],
  ['raysSmoothed', 'city=helsinki&fin=1&sky=evening&taa=0&aatest', false, true, 4],
  ['raysPhone', 'city=helsinki&fin=1&sky=evening', true, true, 0, true],
  // (Helsinki's harbour under the northern lights: the water that mirrors them, the lamps' light laid on, src/north/, src/lamplight.js)
  ['north', 'city=helsinki&fin=1&here=515,10190,0&aatest', false, true, 0, true],
  ['northPhone', 'city=helsinki&fin=1&here=515,10190,0', true, true, 0, true],
  ['northHml', 'city=hameenlinna&fin=1&here=2560,935,0&aatest', false, true, 0, true],
  ['riga', 'city=riga&riga=1&aatest&sky=milky+way', false, true, 0, true],
  ['rigaPhone', 'city=riga&riga=1&sky=milky+way', true, true, 0, true],
  ['rain', 'city=riga&riga=1&aatest', false, true, 0, true],        // (the wet streets' own mirror: src/wetmirror.js)
  ['rainPhone', 'city=riga&riga=1', true, true, 0, true],
  // (Estonia's cities with what is not live there yet, EE_MORE in src/city.js: all that the ground's program and the finish read there, and Rapla's head lights on the road)
  ['estonia', 'city=tartu&fin=1&here=1362,2665,0.33&aatest', false, true, 0, true],
  ['estoniaTallinn', 'city=tallinn&fin=1&here=-5434,3010,4.7&aatest', false, true, 0, true],
  ['estoniaParnu', 'city=parnu&fin=1&here=3205,2094,4.7&aatest', false, true, 0, true],
  ['estoniaRapla', 'city=rapla&fin=1&here=58.8,91.9,0.23&aatest', false, true, 0, true],
  ['tuned', `${RAPLA}&taa=0&aatest&tune=1&opt=2&set=glow:1.5,haze1:300,streak:2.5,blur:1.2,nonsense:4`, false, true, 4],
];
// the look's values by name (the sliders' rows), and option 2 as it stands in src/main.js (LOOK_OPTS)
const NAMES = ['glow', 'blur', 'dof', 'lenstype', 'btone', 'bgrain', 'droad', 'haze1', 'haze2', 'streak', 'gloss', 'mirror', 'damp', 'puddle', 'pudamt', 'gravel', 'film', 'line', 'rough', 'patch', 'dew', 'dewamt', 'dusk', 'shaft', 'lens', 'cloud', 'amber', 'mist', 'fdark', 'fgrain', 'dust', 'speck', 'leaves', 'curve', 'sat', 'vig', 'haze0', 'knee', 'spread', 'green', 'grain'];
const OPT2 = { curve: 0.56, sat: 0.9, green: 0.3, vig: 1.4, grain: 0.012, dusk: 0.5, glow: 0, knee: 0.9, spread: 0, blur: 0.9, dof: 0.35, lenstype: 0, btone: 0.45, bgrain: 1, bgsize: 1, droad: 3.5, dahead: 0.6, dside: 0.5, lens: 0, sunh: 23, amber: 0.5, cloud: 1, shaft: 3.8, srays: 2.55, crays: 1.05, mrays: 3, dapple: 1, cdapple: 0.85, haze0: 0, haze1: 200, haze2: 380, ftone: 0.8, bhaze: 0.9, bcool: 0.12, mist: 0.04, fdark: 0.35, fsat: 1.1, fgrain: 0.05, fshadow: 0, fslit: 0.2, lowc: 3, lowh: 15, lowt: 0.75, lowsat: 1.15, cshade: 1, gmist: 0.25, gmsize: 2.05, gmwide: 4, gmmid: 0.15, gmmidh: 5, gmmidv: 1.15, gmmidsz: 3, mdark: 0.3, msat: 1.25, mirror: 2.5, rroad: 1.5, sroad: 2.8, froad: 3.2, topsky: 1.5, gloss: 0.2, streak: 1.2, lgloss: 0.85, film: 1, line: 0.1, rough: 1, patch: 0.85, damp: 0.5, puddle: 1.5, pudamt: 1, dew: 1.4, dewamt: 0.65, gravel: 0.65, gpatch: 0.35, tcon: 1, tsat: 1, tfit: 0.02, autumn: 1.45, bare: 1.3, wfloor: 1, mfloor: 1.05, dust: 1.3, speck: 0.1, leaves: 1 };
// (option 1: the values as the code has them; a Rapla page opens with option 2 since 14 Dec 2026, LOOK_START)
// the fog's end on a page with a place's haze: the haze's end, or with far trees kept (haze2 past haze1) whole metres
// to there with the thick part's end as the share after the point (fitFar in src/main.js; up to a quarter further
// for a camera with the sun at its back)
const hazeAt = (far, h1, h2) => (h2 > h1 ? Math.abs(Math.floor(far) - h2) < 1.5 && (far % 1) * Math.floor(far) > h1 - 3 && (far % 1) * Math.floor(far) < Math.min(h2 * 0.96, h1 * 1.25) + 3 : Math.abs(far - h1) < 1);
const OPT1 = { dof: 0, lenstype: 0, btone: 0, bgrain: 0, droad: 2, glow: 0.9, blur: 0.6, haze1: 420, haze2: 0, streak: 1, gloss: 1.7, mirror: 2, damp: 1, puddle: 1, gravel: 0.8, film: 0.3, line: 1, rough: 0, patch: 0, dew: 0.5, dewamt: 1, pudamt: 1, dusk: 0, shaft: 0.8, lens: 0.5, cloud: 0.7, amber: 0.35, mist: 0, fdark: 0, fgrain: 0, dust: 1, speck: 0.35, leaves: 1, curve: 0.4, sat: 1.08, vig: 0.6, haze0: 12, knee: 0.72, spread: 0.7, green: 0.34, grain: 0.026 };
const alike = (a, b) => NAMES.every((k) => Math.abs(a[k] - b[k]) < 1e-6);

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const reader = await b.newPage();            // (a page of its own to read the pictures' pixels on)
await reader.goto('about:blank');
const bad = [], out = {};
const check = (name, ok, what) => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad.push(`${name}: ${what}`); };
// (only=tartu,tuned: those cases alone)
const ONLY = arg('only', '') ? arg('only', '').split(',') : null;
for (const [name, q, phone, on, samples, built] of CASES.filter(([n]) => !ONLY || ONLY.includes(n))) {
  const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 1280, height: 720 } });
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  p.on('console', (m) => { if (m.type() === 'error' && /shader|WebGL|THREE/i.test(m.text())) errs.push(m.text().slice(0, 300)); });
  await p.goto(`http://127.0.0.1:${PORT}/?drive&nointro&${q}`);
  await p.waitForFunction(() => window.__game?.world && window.__game.car, null, { timeout: 240000 });
  await p.waitForTimeout(15000);
  // (what is built by the work queue a while after start, the undergrowth and its young trees, is in before programs are counted)
  await p.waitForFunction(() => !__game.rplGreen?.() || __game.rplGreen().info().built, null, { timeout: 60000 }).catch(() => {});
  // (and for the three that are held against each other, until the place has made its own programs, parked cars and all: on a slow machine those
  // came while the finish was being tried and were taken for its own, 26 Dec 2026)
  if (['without', 'plain', 'smoothed'].includes(name)) await p.evaluate(async () => {
    const made = __game.renderer.info.programs, t0 = performance.now();
    for (let n = 0, since = t0; performance.now() - since < 25000 && performance.now() - t0 < 150000;) {
      await new Promise((r) => setTimeout(r, 500));
      if (made.length !== n) { n = made.length; since = performance.now(); }
    }
  });
  await p.waitForTimeout(3000);
  // (the HUD out of the picture, as tools/rapla-look-shots.mjs)
  await p.evaluate(() => document.querySelectorAll('body *').forEach((e) => { if (e.tagName === 'CANVAS' ? e.width < innerWidth : !e.querySelector('canvas')) e.style.visibility = 'hidden'; }));
  await p.waitForTimeout(3000);
  const r = await p.evaluate((names) => {
    const g = __game, gl = g.renderer.getContext(), f = g.look?.frame;
    // (how many pictures the greediest program reads: a graphics card takes 16, this machine 32 and says nothing)
    const PICS = [gl.SAMPLER_2D, gl.SAMPLER_CUBE, gl.SAMPLER_3D, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_CUBE_SHADOW];
    let pictures = 0;
    for (const q of g.renderer.info.programs) { let n = 0; for (let i = gl.getProgramParameter(q.program, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const u = gl.getActiveUniform(q.program, i); if (PICS.includes(u.type)) n += u.size; } pictures = Math.max(pictures, n); }
    return { pictures, look: !!g.look, samples: f ? f.samples : null, frame: f ? [f.width, f.height] : null, canvas: [g.renderer.domElement.width, g.renderer.domElement.height], programs: g.renderer.info.programs.length, mirrors: g.reflect ? { on: g.reflect.on, rounds: g.reflect.rounds, holds: g.reflect.holds } : null, glError: gl.getError(), values: Object.fromEntries(names.map((k) => [k, g.lookGet(k)])) };
  }, NAMES);
  const png = (await p.screenshot({ timeout: 180000 })).toString('base64');
  const read = (b64) => reader.evaluate(async (b64) => {
    const img = new Image();
    img.src = `data:image/png;base64,${b64}`;
    await img.decode();
    const c = document.createElement('canvas');
    c.width = 160; c.height = 90;
    const x = c.getContext('2d');
    x.drawImage(img, 0, 0, 160, 90);
    const d = x.getImageData(0, 0, 160, 90).data;
    let s = 0, s2 = 0;
    const n = d.length / 4;
    for (let i = 0; i < d.length; i += 4) { const l = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; s += l; s2 += l * l; }
    return { mean: s / n, dev: Math.sqrt(Math.max(0, s2 / n - (s / n) ** 2)) };
  }, b64);
  const pic = await read(png);
  // (a computer's mirror goes four rounds a second since its fade, fifteen frames a round: in software that is many
  // seconds, so its rounds are asked again after the picture, which is taken at the same time on the page as ever)
  if (r.mirrors) {
    await p.waitForFunction(() => !__game.reflect.on || __game.reflect.rounds > 0, null, { timeout: 90000 }).catch(() => {});
    r.mirrors = await p.evaluate(() => ({ on: __game.reflect.on, rounds: __game.reflect.rounds, holds: __game.reflect.holds }));
  }
  out[name] = { ...r, ...pic };
  // (and once with the look's dark corners off, to be held against the page without the finish at the end: Rapla's VIGNETTE is 1.4, which takes 23 of 92)
  if (name === 'plain' || name === 'smoothed') {
    const vig = await p.evaluate(() => { const v = __game.lookGet('vig'); __game.look.set({ vig: 0 }); return v; });
    await p.waitForTimeout(5000);
    out[name].flat = (await read((await p.screenshot({ timeout: 180000 })).toString('base64'))).mean;
    // (and once straight to the screen: every program that drew into the frame's picture is the screen's own, or it would be made anew here.
    // The page without the finish says no more how many are its own for `plain`: with edge smoothing leaves have programs of their own, COVER_FADE)
    out[name].anew = await p.evaluate(async (vig) => {
      const made = __game.renderer.info.programs, wait = (ms) => new Promise((r) => setTimeout(r, ms));
      __game.look.set({ vig });
      const n = made.length;
      __game.look.on = false; await wait(5000);
      const more = made.length - n;
      __game.look.on = true; await wait(3000);
      return more;
    }, vig);
  }
  // the car's paint mirroring the place (src/reflect.js): every city's page with the richer look, so all but ?rich=0 (a phone's lighter, on the rungs with the shadow), its looks round the car going
  // (they are drawn into a picture marked as the frame's own is, so the same lost frame would be theirs)
  if ((/rapla=1/.test(q) && !/rich=0/.test(q)) || /rich=1/.test(q) || (/city=(parnu|tartu|tallinn|rapla|helsinki|hameenlinna|riga)/.test(q) && !/rich=0/.test(q))) check(name, phone ? !!r.mirrors : !!r.mirrors && r.mirrors.on && r.mirrors.holds && r.mirrors.rounds > 0, phone ? `a phone has its lighter looks round the car (${r.mirrors?.on ? `on, ${r.mirrors.rounds} so far` : 'off on this rung'})` : `the paint mirrors the place (${r.mirrors?.rounds} looks round the car so far)`);
  else check(name, !r.mirrors, 'no looks round the car for its paint here');
  console.log(`${name}: brightness ${pic.mean.toFixed(1)}, contrast ${pic.dev.toFixed(1)}, ${r.programs} programs, frame ${r.frame ? `${r.frame.join(' x ')} with ${r.samples} samples` : 'straight to the screen'}, canvas ${r.canvas.join(' x ')}`);
  check(name, r.look === on, `the finish is ${on ? 'on' : 'off'}`);
  // (contrast over 20: a black or blank frame reads under 5; Tallinn's view, fogged and in the trees' shade through the fog
  // since 16 Dec, reads 24 to 25)
  check(name, pic.mean > 40 && pic.dev > 20, `the screen shows a picture (brightness ${pic.mean.toFixed(1)} over 40, contrast ${pic.dev.toFixed(1)} over 20)`);
  check(name, r.glError === 0, `no graphics error (${r.glError})`);
  check(name, r.pictures <= 16, `no program reads more pictures than a card takes (${r.pictures} of 16)`);
  check(name, !errs.length, `no page or shader errors${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
  if (built) {
    // (on, its kept picture the canvas's size, and the frame drawn at 75 % for a while: the kept picture stands, no program more)
    await p.waitForTimeout(6000);
    const t = await p.evaluate(async () => {
      const g = __game, L = g.look, size = () => { const i = L.temporal.texture.image; return [i.width, i.height]; }, was = size();
      g.drawScene();      // (a frame before counting: something the page was about to let in is not this check's)
      const had = new Set(g.renderer.info.programs);
      L.scale = 0.75; g.drawScene(); g.drawScene();
      const small = [L.frame.width, L.frame.height], then = size(); L.scale = 1; g.drawScene();
      return { on: L.taa, was, then, small, more: g.renderer.info.programs.filter((p) => !had.has(p)).map((p) => p.name || p.type), gl: g.renderer.getContext().getError() };
    });
    check(name, t.on && t.was.join() === r.canvas.join() && t.then.join() === t.was.join() && t.small[0] < t.was[0] && !t.more.length && !t.gl, `the picture built up at the canvas's size (${t.was.join(' x ')}), and with the frame at 75 % (${t.small.join(' x ')}; ${t.more.length} programs more${t.more.length ? ': ' + t.more.join(', ') : ''}, graphics error ${t.gl})`);
  } else if (on) check(name, !(await p.evaluate(() => __game.look.taa)), 'the picture not built up over several frames here');
  if (on) check(name, r.samples === samples, `the frame's picture has ${samples} samples (${r.samples})`);
  if (on) {
    // the streaks of speed: none standing, some at 100 km/h, and the frame still a picture
    const rest = await p.evaluate(() => __game.look.flowing);
    check(name, rest === 0, `no streaks of speed with the car standing (${rest})`);
    await p.evaluate(() => { window.__flow = 27.8; });
    const moving = await p.waitForFunction(() => __game.look.flowing > 0, null, { timeout: 90000 }).then(() => true, () => false);
    await p.waitForTimeout(2500);
    const m = await p.evaluate(() => ({ flowing: __game.look.flowing, glError: __game.renderer.getContext().getError() }));
    const mp = await read((await p.screenshot({ timeout: 180000 })).toString('base64'));
    check(name, moving && m.flowing > 0.005, `streaks at 100 km/h (${(m.flowing * 100).toFixed(1)} % of the screen's height each way)`);
    check(name, mp.mean > 40 && mp.dev > 20 && m.glError === 0 && !errs.length, `and a picture with them (brightness ${mp.mean.toFixed(1)}, contrast ${mp.dev.toFixed(1)}, graphics error ${m.glError})`);
    await p.evaluate(() => { window.__flow = 0; });
  }
  if (name.startsWith('rays')) {
    // light in the air under the trees with the rays, none of it without, and nothing made for either
    await p.evaluate(async () => { await __game.world.loadAround(-1613, 8361, 300); __game.place({ x: -1613, z: 8361, yaw: -0.873 }); });
    await p.waitForTimeout(20000);
    const lit = async (v) => {
      await p.evaluate((v) => __game.lookPut('srays', v), v);
      await p.waitForTimeout(phone ? 5000 : 9000);
      return { ...(await read((await p.screenshot({ timeout: 180000 })).toString('base64'))), ...(await p.evaluate(() => { const g = __game, gl = g.renderer.getContext(); return { passes: g.renderer.info.programs.filter((q) => gl.getShaderSource(q.fragmentShader)?.includes('vec3 sunRays(')).length, gl: gl.getError(), k: g.look.rays }; })) };
    };
    const on1 = await lit(2.75), off = await lit(0), on2 = await lit(2.75), more = (on1.mean + on2.mean) / 2 - off.mean;
    check(name, on1.k > 0.5 && off.k === 0 && more > 1.5, `the sun's rays light the air (brightness ${on1.mean.toFixed(1)} and ${on2.mean.toFixed(1)} with them, ${off.mean.toFixed(1)} without)`);
    check(name, on1.passes === 1 && on2.passes === 1 && !on1.gl && !off.gl && !on2.gl && !errs.length, `one program for them all, no error (${on1.passes} and ${on2.passes}, graphics errors ${on1.gl} ${off.gl} ${on2.gl}${errs.length ? ', ' + errs.slice(0, 2).join(' | ') : ''})`);
    if (built) {
      // and it stands still while the car does: each frame is drawn a fraction of a pixel aside, so what one frame works out along the edges of the
      // leaves blinks, and what the finish is given is that light kept over the frames (24 Dec 2026, `RAYS_KEPT` in src/rays/light.js)
      const [now, kept] = await p.evaluate(async () => {
        const L = __game.look.light, R = __game.renderer, W = L.now.width, H = L.now.height, seen = [[], []];
        const half = (h) => ((h >> 10) & 31 ? 2 ** (((h >> 10) & 31) - 15) * (1 + (h & 1023) / 1024) : (h & 1023) * 2 ** -24);
        for (let f = 0; f < 9; f++) {
          const at = R.info.render.frame;
          while (R.info.render.frame === at) await new Promise((ok) => requestAnimationFrame(ok));
          [L.now, L.kept].forEach((t, i) => {
            const fine = t.texture.type === 1016, px = fine ? new Uint16Array(W * H * 4) : new Uint8Array(W * H * 4), light = new Float32Array(W * H);
            R.readRenderTargetPixels(t, 0, 0, W, H, px);
            for (let k = 0; k < light.length; k++) light[k] = (fine ? half(px[k * 4]) : px[k * 4] / 255) ** 2 * 1020;
            seen[i].push(light);
          });
        }
        return seen.map((s) => { let sum = 0; for (let f = 1; f < s.length - 1; f++) for (let k = 0; k < W * H; k++) sum += Math.abs(2 * s[f][k] - s[f - 1][k] - s[f + 1][k]) / 2; return sum / (s.length - 2) / (W * H); });
      });
      check(name, kept < now / 3, `the light stands still with the car (it goes back and forth by ${kept.toFixed(2)} of 255 from frame to frame, one frame's own by ${now.toFixed(2)})`);
    }
  }
  if (name.startsWith('north') || name === 'estoniaRapla') {
    // the cars' lamps (src/cars/carlights.js): the ground 10 to 17 m before our car lighter with them than without, by one program each
    const clip = await p.evaluate(() => {
      const g = __game, c = g.car, at = (d) => { const x = c.x + Math.sin(c.yaw) * d, z = c.z - Math.cos(c.yaw) * d, v = g.camera.position.clone().set(x, g.world.heightAt(x, z), z).project(g.camera); return [(v.x + 1) / 2 * innerWidth, (1 - v.y) / 2 * innerHeight]; };
      const [x, y] = at(17), low = at(10)[1];
      return { x: Math.round(x - innerWidth / 30), y: Math.round(y), width: Math.round(innerWidth / 15), height: Math.max(4, Math.round(low - y)) };
    });
    const road = async (v) => {
      await p.evaluate((v) => __game.lookPut('clights', v), v);
      await p.waitForTimeout(phone ? 5000 : 9000);
      return (await read((await p.screenshot({ timeout: 180000, clip })).toString('base64'))).mean;
    };
    // (without the northern lights' own light on the town, which comes and goes meanwhile by as much as the lamps give; and with the lamps before and after, against without between;
    // at 3.5 of the slider, as an eye behind the car is given three tenths of their light since 27 Dec 2026)
    const glow = await p.evaluate(() => { const v = __game.lookGet('nglow'); if (v > 0) __game.lookPut('nglow', 0); return v; });
    const lit = await road(3.5), dark = await road(0), again = await road(3.5);
    await p.evaluate(() => __game.lookPut('clights', 1));
    await p.evaluate((v) => { if (v > 0) __game.lookPut('nglow', v); }, glow);
    // (their two programs alone are counted: the place goes on making its own meanwhile, parked cars and all)
    const more = await p.evaluate(() => { const g = __game, gl = g.renderer.getContext(), of = (text) => g.renderer.info.programs.filter((q) => gl.getShaderSource(q.fragmentShader)?.includes(text)).length; return [of('vec3 beam(int'), of('varying vec2 vGlow'), gl.getError(), g.carLights.count]; });
    check(name, (lit + again) / 2 > dark * 1.08, `our car's lamps light the ground before it (brightness ${lit.toFixed(1)} and ${again.toFixed(1)} with them, ${dark.toFixed(1)} without)`);
    check(name, more[0] === 1 && more[1] === 1 && !more[2] && more[3] > 0 && !errs.length, `one program that lays their light on (${more[0]}) and one for the lamps (${more[1]}), graphics error ${more[2]}, ${more[3]} lamps drawn`);
    // and what shows of it in the air (CAR_AIR there): in clear air two beams, dark between them, and an even glow round the car where something hangs in it (a bank of the test's own, src/thickair.js), in the light
    // worked out small, by the one program that light has
    const air = async (v, thick) => {
      await p.evaluate(async ([v, thick]) => {
        const { thickens } = await import('/src/thickair.js');
        if (window.__thick === undefined) thickens(() => window.__thick);
        window.__thick = thick; __game.lookPut('clrays', v);
      }, [v, thick]);
      await p.waitForTimeout(phone ? 4000 : 7000);
      return p.evaluate(async () => {
        const { thickAt } = await import('/src/thickair.js'), c = __game.car, by = (d) => thickAt(c.x + Math.sin(c.yaw) * d, c.y + 0.7, c.z - Math.cos(c.yaw) * d), there = by(c.halfLen + 2.6) + by(-c.halfLen - 0.7);
        const g = __game, t = g.look.light.now, R = g.renderer, gl = R.getContext(), W = t.width, H = t.height, fine = t.texture.type === 1016, px = fine ? new Uint16Array(W * H * 4) : new Uint8Array(W * H * 4);
        const half = (h) => ((h >> 10) & 31 ? 2 ** (((h >> 10) & 31) - 15) * (1 + (h & 1023) / 1024) : (h & 1023) * 2 ** -24);
        R.readRenderTargetPixels(t, 0, 0, W, H, px);
        let sum = 0;
        for (let i = 0; i < px.length; i += 4) sum += (fine ? half(px[i]) : px[i] / 255) ** 2 * 1020;
        // (the light 8 m before the car, just over its roof, where the left beam, the middle and the right beam are)
        const f = g.carLights.beam(''), s = Math.sin(c.yaw), k = Math.cos(c.yaw), D = f[4] + 8, out = f[7] + 0.6;
        const spots = [-out, 0, out].map((r) => {
          const x = c.x + s * D + k * r, z = c.z - k * D + s * r, v = g.camera.position.clone().set(x, g.world.heightAt(x, z) + 0.05, z).project(g.camera), X = Math.floor((v.x + 1) / 2 * W), Y = Math.floor((v.y + 1) / 2 * H);
          let q = 0;
          for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let j = 0, i = ((Y + b) * W + X + a) * 4; j < 3; j++) q += (fine ? half(px[i + j]) : px[i + j] / 255) ** 2 * 1020 / 27;
          return q;
        });
        return { mean: sum / (W * H), there, spots, on: g.look.carAir, programs: R.info.programs.filter((q) => gl.getShaderSource(q.fragmentShader)?.includes('void lampAir(')).length, gl: gl.getError() };
      });
    };
    // (against the same clear air without them, or Rapla's sun rays are counted with them; at 1.5 of the slider: an eye behind the car is given that much less of the beams since the evening of 27 Dec 2026)
    const plain = await air(0, 0), clear = await air(1.5, 0), some = await air(1, 1), none = await air(0, 1), back = await air(1, 1);
    const [l, m, r] = clear.spots.map((v, i) => v - plain.spots[i]);
    check(name, clear.on > 0 && Math.min(l, r) > 2 && Math.min(l, r) > 1.25 * m, `two beams in clear air, dark between them (${l.toFixed(1)} and ${r.toFixed(1)} of 255, ${m.toFixed(1)} in the middle)`);
    check(name, some.on > 0 && none.on === 0 && Math.min(some.mean, back.mean) > Math.max(none.mean, clear.there > 0 ? 0 : clear.mean) + 0.2, `a glow of it where the air is thick (${some.mean.toFixed(2)} and ${back.mean.toFixed(2)} of 255 on the whole with it, ${none.mean.toFixed(2)} without)`);
    check(name, some.programs === 1 && back.programs === 1 && !back.gl && !errs.length, `by the one program of the light there is (${some.programs} and ${back.programs}, graphics error ${back.gl})`);
  }
  if (name === 'smoothed') {
    // the frame held less sharp for a card at its limit (src/hold.js, the finish's `shrink`): the frame's picture 85 % of
    // the canvas each way with its edge smoothing, the screen's picture as it was, no new program, and back again
    // (against the picture right before: the lens's exposure for an open sun, LENS in src/look.js, eases by the clock and
    // has moved since the first picture, at this machine's two frames a second for some seconds yet)
    await p.waitForTimeout(12000);
    const before = await read((await p.screenshot({ timeout: 180000 })).toString('base64'));
    const sized = (w) => p.waitForFunction((w) => __game.look.frame.width === w, w, { timeout: 90000 }).then(() => true, () => false);
    await p.evaluate(() => { __game.look.shrink = 1 / 0.85; });
    const small = Math.round(r.canvas[0] * 0.85);
    const got = await sized(small);
    await p.waitForTimeout(4000);
    const h = await p.evaluate(() => ({ frame: [__game.look.frame.width, __game.look.frame.height], samples: __game.look.frame.samples, programs: __game.renderer.info.programs.length, glError: __game.renderer.getContext().getError() }));
    const hp = await read((await p.screenshot({ timeout: 180000 })).toString('base64'));
    check(name, got && h.samples === samples, `held less sharp: the frame ${h.frame.join(' x ')} for a canvas of ${r.canvas.join(' x ')}, ${h.samples} samples`);
    check(name, Math.abs(hp.mean - before.mean) < 0.06 * before.mean && Math.abs(hp.dev - before.dev) < 0.12 * before.dev && h.glError === 0, `and the screen's picture as it was (brightness ${hp.mean.toFixed(1)} for ${before.mean.toFixed(1)}, contrast ${hp.dev.toFixed(1)} for ${before.dev.toFixed(1)}, graphics error ${h.glError})`);
    check(name, h.programs === r.programs, `no new program for it (${h.programs} for ${r.programs})`);
    await p.evaluate(() => { __game.look.shrink = 1; });
    check(name, await sized(r.canvas[0]), 'and as sharp as the canvas again when given back');
    // the sharpness in small steps (src/dynres.js, the finish's `scale`): 75 % of the width, stretched sharply
    // (against a picture right before it too: the page's own picture drifts by a tenth over half a minute at this
    // machine's pace, the lens easing and the fog's clouds and their shadows moving)
    const before75 = await read((await p.screenshot({ timeout: 180000 })).toString('base64'));
    await p.evaluate(() => { __game.look.scale = 0.75; });
    const got75 = await sized(Math.round(r.canvas[0] * 0.75));
    await p.waitForTimeout(4000);
    const s75 = await p.evaluate(() => ({ programs: __game.renderer.info.programs.length, glError: __game.renderer.getContext().getError() }));
    const sp = await read((await p.screenshot({ timeout: 180000 })).toString('base64'));
    check(name, got75 && Math.abs(sp.mean - before75.mean) < 0.06 * before75.mean && Math.abs(sp.dev - before75.dev) < 0.12 * before75.dev && s75.glError === 0 && s75.programs === r.programs, `the frame at 75 % stretched: the picture as it was (brightness ${sp.mean.toFixed(1)} for ${before75.mean.toFixed(1)}, contrast ${sp.dev.toFixed(1)} for ${before75.dev.toFixed(1)}, ${s75.programs} programs, graphics error ${s75.glError})`);
    await p.evaluate(() => { __game.look.scale = 1; });
    check(name, await sized(r.canvas[0]), 'and full again');
    check(name, !errs.length, `no page or shader errors after it${errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''}`);
  }
  if (name === 'plain') check(name, alike(r.values, OPT2), `a Rapla page opens with option 2 (glow ${r.values.glow}, mirror ${r.values.mirror}, haze from ${r.values.haze0} m)`);
  if (name === 'tuned') {
    // the address's values arrived, an unknown name is left alone, and the sliders stand for every value with the line to send back
    const t = await p.evaluate(() => {
      const g = __game, box = document.querySelector('#tune');
      return { glow: g.lookGet('glow'), haze1: g.lookGet('haze1'), streak: g.lookGet('streak'), blur: g.lookGet('blur'), none: g.lookGet('nonsense'), fogFar: g.scene.fog.far, rows: box ? box.querySelectorAll('[data-t]').length : 0, line: box ? box.querySelector('[data-line]').textContent : '' };
    });
    check(name, t.glow === 1.5 && t.haze1 === 300 && t.streak === 2.5 && t.blur === 1.2 && t.none === undefined, `the address's values are the look's (glow ${t.glow}, haze to ${t.haze1} m, streak ${t.streak}, blur ${t.blur})`);
    check(name, r.values.knee === OPT2.knee && r.values.sat === OPT2.sat && r.values.green === OPT2.green && r.values.grain === OPT2.grain, `under them the address's option 2 (glow from ${r.values.knee}, colour ${r.values.sat}, green ${r.values.green}, grain ${r.values.grain})`);
    // (option 2 keeps the far trees to 450 m since 15 Dec: the fog's end is that, the thick part's end the address's 300)
    check(name, hazeAt(t.fogFar, 300, OPT2.haze2), `the haze ends where it was put (${Math.round(t.fogFar)} m, thick to ${Math.round((t.fogFar % 1) * Math.floor(t.fogFar))} m)`);
    // (ten of them the new sky's own since 25 Dec 2026: the three heights of cloud and the great ones)
    check(name, t.rows === 102 && /glow:1\.5,/.test(t.line) && /haze1:300/.test(t.line), `the sliders are there, ${t.rows} of 102, with the line to send back (${t.line.slice(0, 40)}...)`);
    // the numbered options (?opt=N; the panel's buttons for them went on 25 Dec 2026, Martin: "these are not used"): 1 puts the defaults (the
    // plain page's), 2 the option, and the haze follows
    const opt = (n) => p.evaluate((n) => __game.lookOpt(n), n);
    const now = () => p.evaluate((names) => ({ buttons: document.querySelectorAll('#tune [data-o]').length, values: Object.fromEntries(names.map((k) => [k, __game.lookGet(k)])), fogFar: __game.scene.fog.far }), NAMES);
    const settled = () => p.waitForFunction(() => Math.abs(__game.scene.fog.far - __game.lookGet('haze1')) < 1, null, { timeout: 60000 }).catch(() => {});
    await opt(1); await settled();
    const o1 = await now();
    check(name, !o1.buttons, 'no numbered buttons on the panel');
    check(name, alike(o1.values, OPT1) && Math.abs(o1.fogFar - OPT1.haze1) < 1, `option 1 puts the defaults (haze to ${Math.round(o1.fogFar)} m, glow from ${o1.values.knee})`);
    await opt(2); await settled();
    const o2 = await now();
    check(name, alike(o2.values, OPT2) && hazeAt(o2.fogFar, OPT2.haze1, OPT2.haze2), `option 2 puts its own (haze to ${Math.round(o2.fogFar)} m, glow from ${o2.values.knee})`);
  }
  await p.close();
}
// against the page without the finish: as bright (the grade and glow move the mean a little, a lost frame all of it), and
// six programs more (the fifth: the lens's one pixel; the sixth the light added worked out small, LIGHT), and three more for the bodies of cloud (src/cloudvol.js: the march,
// its smoothing and the sheet that lays them into the scene) on a computer's page with low clouds
for (const name of ['plain', 'smoothed']) {
  const a = out[name], w = out.without;
  if (!a || !w) continue;
  check(name, Math.abs(a.flat - w.mean) < 0.25 * w.mean, `about as bright as without the finish, its dark corners off (${a.flat.toFixed(1)} against ${w.mean.toFixed(1)})`);
  check(name, a.anew <= 1, `the scene drawn into the frame's picture by the screen's own programs (${a.anew} made anew straight to the screen, 1 at most)`);
  if (name === 'smoothed') check(name, a.programs - w.programs >= 5 && a.programs - w.programs <= 9, `the finish's own programs and no more (${a.programs - w.programs} more than without, 6 its own and 3 the clouds')`);
}
await b.close();
console.log(bad.length ? `\n${bad.length} FAILED:\n  ${bad.join('\n  ')}` : '\nall as it should be');
process.exit(bad.length ? 1 : 0);
