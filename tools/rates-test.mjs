// All that goes by the frames' times, together, on made-up computers: AUTO's frame rate (src/pace.js), the sharpness steps
// (src/dynres.js), the hold (src/hold.js) and the check of the card's timer (src/cardtrust.js), wired as main.js wires them.
// No page.  node tools/rates-test.mjs   (2 s; `only=<part of a name>`, `log` for each step they take, `seed=<n>` other dice)
//
// Martin, 24 Dec 2026: "the auto frame rate dropped me to 30fps, however when switching to full it was actually fine. but it
// was so smoother to be honest. perhaps in more higher perf machines we could prioritize higher fps aswell? ... cannot come on
// the cost on hitchiness of course". So each computer has two figures to hold: the pictures a second, and the share of them that
// came at another pace than the pictures round them.
import { createPace } from '../src/pace.js';
import { createDynres } from '../src/dynres.js';
import { createHold } from '../src/hold.js';
import { createCardTrust } from '../src/cardtrust.js';
import { createStrain } from '../src/strain.js';
import { createGovernor } from '../src/quality.js';

const arg = (name) => process.argv.find((a) => a.startsWith(`${name}=`))?.slice(name.length + 1) || '';
const only = arg('only'), LOG = process.argv.includes('log'), SEED = +arg('seed') || 7;
let fails = 0;
const ok = (c, what) => { console.log(`${c ? 'ok  ' : 'FAIL'} ${what}`); if (!c) fails++; };
let seed = SEED;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
const about = (part) => { let s = 0; for (let i = 0; i < 6; i++) s += rnd(); return 1 + part * (s - 3) / 0.7; };        // (1, give or take the part)

const wasSo = process.argv.includes('old');
const GARAGE = 8000, STEADY = 23000;    // ms: the light picture of the garage, then driving; judged from 15 s after the start on
const STEPS = 5, UNSEEN = 3, STEP_GAIN = 0.03;      // the hold's steps before the sharpness, and what each takes off the card's work

// A computer. load(seconds): { js, geo, px }: the game's code a picture (ms), and the card's work at its full clock that does not and
// that does go by the pixels. timer: what the card's timer reads of each true millisecond (0: there is none). other(seconds): ms
// another program takes of the card a picture. The browser calls at the screen's refreshes, but not while the page's code runs or
// two pictures wait for the card; the card slows its clock until it is busy for four fifths of the time, as real ones do.
function computer({ hz = 60, load, timer = 1, other = null, sixty = true, android = false }) {
  const R = 1000 / hz, log = [], shown = [], flight = [], reads = [];
  const dynres = createDynres({ computer: sixty }), hold = createHold(timer ? STEPS : 0, null, timer ? UNSEEN : 0), trust = createCardTrust(), strain = createStrain();
  const pace = createPace({ saved: 'auto', store: false, computer: sixty, easier: () => dynres.helps, lighter: () => { const ch = !wasSo && gov?.lighter(5); if (ch) { note(`level ${ch.to + 1} (${ch.why})`); dynres.reset(); } return !!ch; } });
  // an Android phone: its graphics levels too, 8 of them, the pixels of each beside the top one's (1.5, 1.25, 1, 1 and 1 as sharp, shadows in the last)
  const LEVEL = [0.1, 0.12, 0.17, 0.25, 0.32, 0.4, 0.69, 1], gov = android ? createGovernor({ levels: 8, start: 7, slow: true, brisk: true }) : null;
  let t = 0, tick = 0, last = 0, started = 0, free = 0, clock = 1, busy = 0, busyAt = 0, rafMs = 1000 / 60, held = 0, paceWas = 0, meter = 16.7, peak = -1, mean = null;
  const note = (what) => log.push(`${((t - GARAGE) / 1000).toFixed(1)} s ${what}`);
  // (main.js: holdTo, sharpWaits, timerWrong, paceStepped, cardNow, ratesFrame)
  const holdTo = (m) => { if (m) { held = m.to; dynres.reset(); note(`hold ${m.to} (${m.why})`); } };
  const put = (s) => { if (s != null) note(`${Math.round(s * 100)} % sharp (${dynres.why})`); };
  const waits = () => timer > 0 && held < STEPS - 1 && !trust.wrong && !hold.outside && !hold.resting;
  function cardCame(ms) {
    if (trust.wrong && t > STEADY && sixty) strain.card(ms);
    if (trust.wrong || t < GARAGE) return;
    mean = mean == null ? ms : mean + (ms - mean) * 0.1;
    trust.card(ms); holdTo(hold.note(ms, meter)); peak = Math.max(peak, ms);
  }
  function told(ms, js, every, base) {
    if (trust.frame(ms, t > GARAGE)) { note(`timer wrong: ${trust.read.toFixed(1)} ms of ${trust.had.toFixed(1)}`); holdTo({ to: UNSEEN, why: 'timer' }); put(dynres.afresh('timer')); }
    const card = !timer || trust.wrong ? null : peak >= 0 ? peak : mean, per = pace.known ? pace.refresh : R, judged = t > STEADY;
    peak = -1;
    pace.frame(ms, js, card, judged, base);
    put(dynres.frame(ms, js, card, per * every, judged, per * (sixty ? every + 0.5 : every * 1.5), waits()));
    if (trust.wrong && sixty) {
      if (strain.frame(ms, judged && !(pace.extra > 0))) note(`strain ${strain.ratio.toFixed(2)}: ${strain.useless ? 'bought nothing' : strain.sharp}`);
      if (dynres.top !== strain.sharp) put(dynres.limit(strain.sharp, 'strain'));
    }
    if (pace.extra !== paceWas) { paceWas = pace.extra; note(`${Math.round(1000 / (pace.refresh * pace.every(base)))} a second (${pace.why})`); if (sixty) put(dynres.paced(pace.why, paceWas > 0)); }
  }
  function drive(seconds) {
    for (const end = t + seconds * 1000; t < end;) {
      t += R;
      while (flight.length && flight[0] <= t) flight.shift();
      while (reads.length && reads[0][0] <= t) cardCame(reads.shift()[1]);
      if (t < started || flight.length >= 2) continue;
      const ts = t + (rnd() - 0.5) * 0.6, gap = ts - tick, menu = t < GARAGE;
      tick = ts;
      if (gap > 2 && gap < 50) rafMs += (gap - rafMs) * 0.05;
      pace.tick(gap);
      const per = pace.known && !(wasSo && android) ? pace.refresh : rafMs, base = Math.max(1, Math.ceil((1000 / per - 5) / 90));
      const every = Math.max(pace.every(base), menu ? Math.round(33.3 / R) : 1);
      if (every > 1 && ts - last < per * (every - 0.5)) continue;
      const ms = ts - last, w = menu ? { js: 3, geo: 3, px: 5 } : load((t - GARAGE) / 1000);
      last = ts;
      const js = Math.max(0.5, w.js * about(0.05));
      const work = Math.max(0.5, (w.geo + w.px * (gov ? LEVEL[gov.level] : 1) * dynres.scale ** 2) * (1 - STEP_GAIN * held) * about(0.05)) + (other && !menu ? other((t - GARAGE) / 1000) : 0);
      started = t + js;
      free = Math.max(started, free) + work / clock;
      flight.push(free); busy += work / clock;
      if (timer) reads.push([free + R, work / clock * timer * about(0.03)]);
      if (t - busyAt > 100) {
        const want = Math.min(1, Math.max(0.45, clock * (busy / (t - busyAt)) / 0.8));
        clock += (want - clock) * (want > clock ? 0.5 : 0.15);
        busyAt = t; busy = 0;
      }
      meter += (ms - meter) * 0.1;
      if (gov && !menu) {
        const k = pace.known ? every / base : 1, ch = gov.feed(ms / k, null, k > 1 || dynres.scale < 1, k, pace.known ? 1000 / pace.refresh : 0, 0, js / k);
        if (ch) { note(`level ${ch.to + 1} (${ch.why})`); dynres.reset(); }
      }
      told(ms, js, every, base);
      if (t > STEADY) shown.push([t, ms, dynres.scale]);
    }
  }
  // how the last so many seconds were: pictures a second, the share of them at another pace than the pictures round them
  // (half a refresh and more longer or shorter), the mean sharpness
  function ran(seconds = 1e6) {
    const g = shown.filter((x) => x[0] > t - seconds * 1000), T = g.reduce((a, x) => a + x[1], 0);
    let uneven = 0, usual = R;
    g.forEach((x, i) => {
      if (i % 20 === 0) { const w = g.slice(Math.max(0, i - 30), i + 30).map((y) => y[1]).sort((a, b) => a - b); usual = w[w.length >> 1]; }
      if (Math.abs(x[1] - usual) > R * 0.5) uneven++;
    });
    return { fps: 1000 * g.length / T, uneven: 100 * uneven / g.length, sharp: g.reduce((a, x) => a + x[2] * x[1], 0) / T };
  }
  return { drive, ran, log, pace, dynres, hold, trust, strain, gov, R };
}

// one computer driven for so many seconds: what is asked of it, as { fps: [least, most], uneven: at most, sharp: at least }
function test(name, c, seconds, want, more = null) {
  if (only && !name.includes(only)) return;
  seed = SEED;
  const d = computer(c);
  d.drive(23 + seconds);
  const r = d.ran(), [lo, hi] = want.fps;
  ok(r.fps >= lo && r.fps <= hi && r.uneven <= want.uneven && r.sharp >= (want.sharp ?? 0), `${name}: ${r.fps.toFixed(1)} a second, ${r.uneven.toFixed(1)} % of the pictures uneven, ${Math.round(r.sharp * 100)} % sharp`);
  if (LOG) console.log(`       ${d.log.join('\n       ')}`);
  more?.(d);
}
const even = (js, geo, px) => () => ({ js, geo, px });
// a lap of 150 s: the card's work goes up and down round 75 % of a refresh, a heavy stretch of 15 s at some 120 %
const lap = (k) => (s) => { const u = (s % 150) / 150, w = k * (0.75 + 0.18 * Math.sin(u * 6.28 * 2 + 1) + 0.12 * Math.sin(u * 6.28 * 5) + (u > 0.4 && u < 0.5 ? 0.35 : 0)); return { js: 4, geo: 6 * w, px: 11 * w }; };
const spell = (s) => (s > 60 && s < 120 ? 14 : 0);

// 1. his Mac: the timer reads 1.4 times what there is. 60 a second in every city's lap, the timer found out in the first seconds
test('his Mac (timer 1.4 times too long), card at 84 %', { load: even(4.5, 5, 9), timer: 1.4 }, 300, { fps: [59.9, 60.1], uneven: 0.1, sharp: 1 }, (d) => ok(d.trust.wrong && d.pace.extra === 0, `  its timer left out of account (${d.trust.read.toFixed(1)} ms where there were ${d.trust.had.toFixed(1)})`));
test('his Mac, card at 105 %', { load: even(4.5, 6, 11.5), timer: 1.4 }, 300, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.9 });
test('his Mac on a lap at 90 % on average', { load: lap(1.2), timer: 1.4 }, 600, { fps: [58, 60.1], uneven: 2.5, sharp: 0.85 });
//    and one lap much heavier than the others, whose timer reads half as much again (Biķernieki, 29 Dec 2026): a tenth off the sharpness, no more
//    than 0.85, and back to full where the work gets light; a timer that does not follow the pixels gets its sharpness back
test('his Mac, a lap its timer reads half as much again', { load: even(4.5, 5.5, 11.5), timer: 1.65 }, 300, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.84 }, (d) => ok(d.strain.sharp < 1 && !d.strain.useless, `  ${Math.round(d.strain.sharp * 100)} % sharp, the timer at ${d.strain.ratio.toFixed(2)}`));
test('his Mac, that lap and then a light street', { load: (s) => (s < 120 ? { js: 4.5, geo: 5.5, px: 11.5 } : { js: 3, geo: 2, px: 4 }), timer: 1.65 }, 500, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.85 }, (d) => console.log(`       (at the end ${Math.round(d.dynres.scale * 100)} % sharp, the timer at ${d.strain.ratio.toFixed(2)})`));
// 2. a true timer is believed, and a card with less than a quarter of a refresh to spare holds 60 (the rule of "room" never let it back)
test('card at 40 %', { load: even(3, 2, 4) }, 200, { fps: [59.9, 60.1], uneven: 0.1, sharp: 1 }, (d) => ok(!d.trust.wrong, '  a true timer is believed'));
test('card at 85 %', { load: even(4, 5, 9) }, 200, { fps: [59.9, 60.1], uneven: 0.1, sharp: 1 }, (d) => ok(!d.trust.wrong, '  a true timer is believed'));
test('card at 125 %', { load: even(4, 7, 14) }, 300, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.7 }, (d) => ok(!d.trust.wrong, '  a true timer is believed'));
test('card at 125 %, not timed', { load: even(4, 7, 14), timer: 0 }, 300, { fps: [59, 60.1], uneven: 1.5, sharp: 0.7 });
// 3. a lap whose load goes up and down, one heavy stretch in it (32 a second for the visit from the first of them on, before)
test('a lap at 75 %', { load: lap(1) }, 600, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.8 });
test('a lap at 75 %, not timed', { load: lap(1), timer: 0 }, 600, { fps: [59, 60.1], uneven: 1.5, sharp: 0.9 });
test('a lap at 95 %', { load: lap(1.25) }, 600, { fps: [59, 60.1], uneven: 1, sharp: 0.7 });
// 4. another program takes the card for a minute: an even 30 meanwhile, 60 again by itself afterwards
for (const timer of [1, 0, 1.4]) test(`another program on the card for a minute (timer ${timer})`, { load: even(4, 4, 7), other: spell, timer }, 400, { fps: [50, 60.1], uneven: 2 }, (d) => {
  const r = d.ran(120);
  ok(r.fps > 59.9 && r.sharp === 1, `  the last two minutes: ${r.fps.toFixed(1)} a second, ${Math.round(r.sharp * 100)} % sharp`);
});
// 5. a computer too weak for 60 at any sharpness: an even 30, tried again ever more seldom, each try over in some seconds
test('card at 220 %', { load: even(6, 12, 25) }, 600, { fps: [29.5, 31.5], uneven: 2.5 }, (d) => ok(d.pace.tries >= 3 && d.pace.tries <= 5, `  ${d.pace.tries} tries in ten minutes`));
test('card at 220 %, not timed', { load: even(6, 12, 25), timer: 0 }, 600, { fps: [29.5, 31.5], uneven: 4 });
test('card at 300 %', { load: even(6, 17, 33) }, 600, { fps: [29, 31], uneven: 3 });
test("the game's own code takes 14 ms", { load: even(14, 4, 5) }, 300, { fps: [59.9, 60.1], uneven: 0.1, sharp: 1 });
test("the game's own code takes 19 ms", { load: even(19, 4, 5) }, 600, { fps: [29.5, 33], uneven: 3, sharp: 1 });
// 6. fast screens: every 2nd refresh, held as evenly
test('120 Hz screen, card at 125 % of 60 a second', { hz: 120, load: even(4, 7, 14) }, 300, { fps: [59.7, 60.1], uneven: 0.5, sharp: 0.7 });
test('120 Hz screen, card at 170 %, not timed', { hz: 120, load: even(4, 9, 19), timer: 0 }, 300, { fps: [39.5, 42], uneven: 5 }, (d) => ok(Math.abs(d.pace.refresh - d.R) < 0.1, `  the refresh is the screen's (${d.pace.refresh.toFixed(2)} ms), though no two calls come one apart`));
test('144 Hz screen, card at 150 % of 72', { hz: 144, load: even(4, 7, 14) }, 300, { fps: [71.5, 72.2], uneven: 1, sharp: 0.7 });
// 7. an iPhone (60 Hz, its card not timed; `old`: the phones' rules it had until 26 Dec 2026). Its game code 5 ms a picture, 9 in one of ten, and:
// a clearing of memory of 10 ms once a second, a street that builds itself (now and then a picture is late), a busy square
const phone = (more = () => 0, px = 5, town = 0) => (s) => ({ js: 4.5 + town + (rnd() < 0.12 ? 4.5 : 0) + (s % 1 < 0.017 ? 10 : 0) + more(s), geo: 4, px });
const street = (s) => (s % 40 < 6 && rnd() < 0.08 ? 9 : 0), square = (s) => (s > 40 && s < 62 ? 12 : 0);
const old = process.argv.includes('old');
test('an iPhone with room, streets building themselves', { load: phone(street), timer: 0, sixty: !old }, 400, { fps: [59, 60.1], uneven: 2, sharp: 0.95 });
test('an iPhone, a busy square for 20 s', { load: phone(square), timer: 0, sixty: !old }, 400, { fps: [54, 60.1], uneven: 4, sharp: 0.9 }, (d) => {
  const r = d.ran(240);
  ok(r.fps > 59 && r.sharp === 1, `  the last four minutes: ${r.fps.toFixed(1)} a second, ${Math.round(r.sharp * 100)} % sharp`);
});
test('an iPhone in a dense town, a busy square for 20 s', { load: phone(square, 5, 2.5), timer: 0, sixty: !old }, 400, { fps: [54, 60.1], uneven: 4, sharp: 0.9 });
test('an iPhone, a heavy lap', { load: (s) => { const l = lap(1.15)(s); return { ...l, js: phone()(s).js }; }, timer: 0, sixty: !old }, 600, { fps: [56, 60.1], uneven: 3, sharp: 0.85 });
test('an iPhone whose browser saves the battery, 30 a second', { hz: 30, load: phone(), timer: 0, sixty: !old }, 300, { fps: [29.9, 30.1], uneven: 0.5, sharp: 1 });
test('an iPhone too weak for 60', { load: phone(() => 0, 42), timer: 0, sixty: !old }, 600, { fps: [29.5, 36], uneven: 5 });
// 8. an Android phone on a 120 Hz screen (Martin, 26 Dec 2026, his Xiaomi at Ahvenisto: "Finished a drift lap in Xiaomi and started lagging": at 30 a second
// on the top level, the frame 75 % as sharp, one picture in six uneven): a level less and 40 a second. `old`: by the rules until that night
const xiaomi = (k, warm = 0) => (s) => { const w = k * (1 + warm * Math.min(1, s / 300)) * (0.9 + 0.12 * Math.sin(s / 9) + 0.08 * Math.sin(s / 3.1)); return { js: 7 * (1 + warm * Math.min(1, s / 300) * 0.4) + (rnd() < 0.1 ? 4 : 0), geo: 8 * w, px: 22 * w }; };
for (const [what, k, warm, want] of [['a light street', 0.45, 0, { fps: [59, 60.5], uneven: 3 }], ['a heavy lap', 1, 0, { fps: [38.5, 61], uneven: 6 }], ['a lap as it gets warm', 0.8, 0.6, { fps: [38.5, 61], uneven: 6 }], ['a square too heavy for it', 1.5, 0, { fps: [29, 61], uneven: 8 }]]) {
  test(`an Android phone, 120 Hz, ${what}`, { hz: 120, load: xiaomi(k, warm), timer: 0, sixty: false, android: true }, 600, want, (d) => { const r = d.ran(120); console.log(`       level ${d.gov.level + 1} of 8 at the end, its last two minutes ${r.fps.toFixed(1)} a second, ${r.uneven.toFixed(1)} % uneven, ${Math.round(r.sharp * 100)} % sharp`); });
}

console.log(fails ? `${fails} FAILED` : 'all passed');
process.exit(fails ? 1 : 0);
