// The car's mirror written down a little a frame (src/reflect.js, `stage`):
//   node tools/mirror-levels-test.mjs [port=5198]        (dev server; about 4 minutes)
//
// Martin's Mac, 15 Dec 2026, the options window's line after each of three laps of Rapla: "the mirror's six frames 10.7
// 10.9 10.1 11.2 10.9 25.9 ms", and 38.7 for the sixth by the third lap. The round's sixth frame wrote every level of
// the environment the paint reads and took the graphics card two refreshes and more, ten times a second. Shared out
// over the round, every frame that wrote anything into the environment cost six milliseconds ("17.7 17.9 16.9 17.3
// 11.9 18.1"). Now the round is written into a second picture no frame reads, and the two change places at its end; and since
// 26 Dec 2026 a frame of the round either looks, or writes one look down, or writes a blurred level or two (`STEPS`).
// No graphics card here can say what a frame costs, so this holds what can be held: the environment a car standing
// still ends up with is the same picture written either way (?mirrorspread=0 the old way), level by level and face by
// face, after six rounds (each of the three pictures shown twice), with no graphics error; and a phone's lighter
// mirror goes round the same way. Both ways with the looks drawn at their full size and without the evening of their stepped edges:
// only the spread way has the half-size looks (since 15 Dec, so the two were some 4 % apart in contrast) and `evened`. Then
// those are switched on on the first page, one after the other: evening moves light along an edge and adds or takes little.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith(k + '=')); return a ? a.slice(k.length + 1) : d; };
const PORT = arg('port', '5198');
const bad = [];
const check = (ok, what) => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad.push(what); };

const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
async function run(spread, phone) {      // (a small window: the looks are the same size in any, and the frames between them come sooner)
  const p = await b.newPage(phone ? { viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 } : { viewport: { width: 480, height: 270 } });
  const errs = [];
  p.on('pageerror', (e) => errs.push(String(e)));
  // (no dust: it moves by the clock, and the two pages are not read at the same moment)
  await p.goto(`http://localhost:${PORT}/?audru=1&rapla=1&city=rapla&reflect=1&dust=0&mirrorspread=${spread ? 1 : 0}`, { timeout: 180000 });
  await p.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
  await p.waitForTimeout(2000);
  await p.evaluate((phone) => { const rf = __game.reflect; if (rf && !phone) { rf.even = false; rf.small = false; } __game.startDriving(); }, phone);
  // four rounds done and the fifth's looks drawn: the blurred levels of the fourth are written by then
  const round = (n) => p.waitForFunction((n) => __game.reflect && __game.reflect.rounds >= n && __game.reflect.step >= 5, n, { timeout: 240000, polling: 'raf' }).then(() => true, () => false);
  const read = () => p.evaluate(() => {
    const g = __game, R = g.renderer, gl = R.getContext(), rf = g.reflect;
    if (!rf) return null;
    const was = R.getRenderTarget(), size = rf.env.width, res = [];
    // (through three.js, which attaches the picture the scene reads now: the two change places every round)
    for (let lod = 0; lod < rf.env.texture.mipmaps.length - 1; lod++) for (let f = 0; f < 6; f++) {
      const s = size >> lod, px = new Float32Array(s * s * 4);
      R.setRenderTarget(rf.env, f, lod);
      gl.readPixels(0, 0, s, s, gl.RGBA, gl.FLOAT, px);
      // (the mean light and how far from it a pixel is, whole and with no pixel over `most`)
      const held = (most) => {
        let m = 0, e = 0;
        for (let i = 0; i < px.length; i += 4) m += Math.min(most, (px[i] + px[i + 1] + px[i + 2]) / 3);
        m /= s * s;
        for (let i = 0; i < px.length; i += 4) e += Math.abs(Math.min(most, (px[i] + px[i + 1] + px[i + 2]) / 3) - m);
        return { mean: m, dev: e / (s * s) };
      };
      res.push({ lod, f, ...held(Infinity), under4: held(4) });
    }
    R.setRenderTarget(was);
    return { size, rounds: rf.rounds, holds: rf.holds, stage: !!rf.stage, rest: !!rf.rest, glError: gl.getError(), res };
  });
  // (a phone's round is ten frames long, a small thing in each, where it was six until 26 Dec 2026: four rounds of it are as many as those six were)
  const went = await round(phone ? 4 : 6), r = await read();
  let half = null, ev = null, pk = null;
  if (spread && !phone) {
    await p.evaluate(() => { __game.reflect.small = true; });
    half = { went: await round(r.rounds + 5), ...await read() };
    await p.evaluate(() => { __game.reflect.even = true; });
    ev = { went: await round(half.rounds + 5), ...await read() };
    await p.evaluate(() => { __game.reflect.packed = true; });
    pk = { went: await round(ev.rounds + 5), steps: await p.evaluate(() => __game.reflect.steps), ...await read() };
    await p.evaluate(() => { __game.reflect.packed = false; });
    pk.back = await round(pk.rounds + 2) && await p.evaluate(() => __game.reflect.steps);
  }
  await p.close();
  return { went, errs, half, ev, pk, ...r };
}

const NAMES = ['right', 'left', 'up', 'down', 'behind', 'ahead'];
console.log('a computer, the writing down spread over the round');
const a = await run(true, false);
check(a.went && a.holds && a.stage && a.rest, `the mirror goes round and holds the place (${a.rounds} rounds, ${a.size} pixels, three pictures in turn)`);
check(a.glError === 0 && !a.errs.length, `no graphics error (${a.glError}) and no page error${a.errs.length ? ': ' + a.errs.slice(0, 2).join(' | ') : ''}`);
console.log('the same page writing every level in the sixth frame (?mirrorspread=0)');
const o = await run(false, false);
check(o.went && o.holds && !o.stage && o.glError === 0 && !o.errs.length, `it goes round too (${o.rounds} rounds, graphics error ${o.glError})`);
let worst = 0, worstAt = '', floor = 0, seen = 0;
for (let i = 0; i < (a.res?.length || 0); i++) {
  const x = a.res[i], y = o.res[i];
  // (the way straight down is the sky's dark floor: its sharp levels alike, its blurred ones no longer take the looks' lower rims)
  if (x.f === 3) { if (x.lod < 2) floor = Math.max(floor, Math.abs(x.mean - y.mean) / Math.max(0.005, y.mean)); continue; }
  const d = Math.max(Math.abs(x.mean - y.mean), Math.abs(x.dev - y.dev)) / Math.max(0.01, y.mean);
  if (d > worst) { worst = d; worstAt = `level ${x.lod} ${NAMES[x.f]}: ${x.mean.toFixed(4)} for ${y.mean.toFixed(4)}`; }
  if (y.dev > 0.02) seen++;
}
check(a.res?.length === o.res?.length && a.res.length >= 30, `every level and face read (${a.res?.length})`);
check(seen >= 15, `the place is in them, not the sky alone (${seen} with something to see)`);
check(worst < 0.02, `the two ways write the same light and the same contrast in the five ways looked (most apart ${(worst * 100).toFixed(2)} %, ${worstAt})`);
check(floor < 0.02, `and the same dark floor straight down in the sharp levels (${(floor * 100).toFixed(2)} % apart)`);
console.log('the looks\' stepped edges evened as they are written, on the first page');
let edges = 0, lamps = 0, blurred = 0;
const apart = (x, y) => Math.max(Math.abs(x.mean - y.mean), Math.abs(x.dev - y.dev)) / Math.max(0.01, y.mean);
for (let i = 0; i < (a.res?.length || 0); i++) {
  const x = a.ev.res[i], y = a.half.res[i];
  if (x.lod < 2) { edges = Math.max(edges, apart(x.under4, y.under4)); lamps = Math.max(lamps, apart(x, y)); } else blurred = Math.max(blurred, apart(x, y));
}
check(a.half.went && a.ev.went && a.ev.holds && a.ev.glError === 0, `it goes on round (${a.ev.rounds} rounds, graphics error ${a.ev.glError})`);
// (the clouds go on drifting between two reads of one page: with nothing switched the levels were 0.3 to 2.3 % apart. A lamp's own pixels are the ones the
// evening is for: a light tube is a pixel or two wide and up to 13 bright, and what is shared out along its edge as the screen shows it loses light. The
// brightest hundredth of the pixels at KART's start held 11 % of the light before and 8 after, so a whole level read 9 % less, on the live game of 26 Dec 2026
// as on the round of that day; with no pixel counted for more than 4 it is 1.5 to 3.
// Since 2 Jan 2027 an edge before the sky is no longer 1.4 times too bright: the evening had added 1 to 2 % of light to every level, and now holds it to half a percent.
// That false light had hidden some of the contrast it takes, so the limits went from 5 and 12 % to 7 and 14: 5.4 and 12.1 that day)
check(edges < 0.07, `the sharp levels hold nearly the light and the contrast they held, the lamps' own aside (${(edges * 100).toFixed(2)} % apart at most)`);
check(lamps < 0.14, `and with the lamps' (${(lamps * 100).toFixed(2)} %)`);
check(blurred < 0.04, `and the blurred ones what they held (${(blurred * 100).toFixed(2)} % apart)`);
console.log("the round's work in fewer frames (src/hold.js, on a card with no room), on the same page");
let packed = 0;
for (let i = 0; i < (a.res?.length || 0); i++) packed = Math.max(packed, apart(a.pk.res[i], a.ev.res[i]));
check(a.pk.went && a.pk.holds && a.pk.glError === 0 && a.pk.steps === 6 && a.pk.back === 15, `it goes round in ${a.pk.steps} frames, and in ${a.pk.back} again after (graphics error ${a.pk.glError})`);
check(packed < 0.05, `the same picture (${(packed * 100).toFixed(2)} % apart, the clouds' own drift in it)`);
console.log('a phone, its lighter mirror');
const ph = await run(true, true);
check(ph.went && ph.holds && ph.stage && ph.rest && ph.glError === 0 && !ph.errs.length, `it goes round and holds the place (${ph.rounds} rounds, ${ph.size} pixels, graphics error ${ph.glError}${ph.errs.length ? ', ' + ph.errs[0] : ''})`);
await b.close();
console.log(bad.length ? `\nFAILED\n${bad.map((x) => '  ' + x).join('\n')}` : '\nall ok');
process.exit(bad.length ? 1 : 0);
