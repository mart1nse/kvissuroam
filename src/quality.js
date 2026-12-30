// Graphics quality that follows the frame rate the player actually gets.
//
// The game measures every frame. When the typical frame (the median of a two second window) stays
// slow, the graphics step one rung down a ladder: sharpness (pixel ratio) first, then the leafy tree
// distance, the shadow map, how far the city streams in, and at the bottom a softer, lower
// resolution picture, and under that an extra low rung for old computers and slow phones (half
// sharpness, a short view into the haze, fewer streets loaded; Martin's ThinkPad T440s of 2013 ran the
// old bottom rung at 18 FPS, 21 Nov 2026). When the frame rate has room to spare for a while, it tries one rung up, and if
// that rung drops it straight back down, the rung is barred for a growing time (twice: for the
// session), so it never flickers between two settings. Where the browser lets us time the graphics
// card, a card close to its limit counts as slow even at a full 60 FPS (frames then queue up and the
// picture lags behind the keys), and a rung is only climbed when the card has room for it.
//
// The sharpest rungs (twice the pixels across, `sharp` below) ask more: the browser and the system then put a picture
// of four times the pixels on the screen every refresh, work the card's timer does not see. Martin's MacBook,
// 26 Nov 2026: at that sharpness, with the card at 10 to 12 of its 16.7 ms and every frame on time by the page's
// clock, "stutters came back"; on MEDIUM "buttery smooth" (at lunch, on the rung below, it was smooth too). So such a
// rung is held only while the card stays under 75% of the frame (55% until 19 Dec 2026), climbed to only when it is
// expected under 65%,
// and not held where the card cannot be timed (Safari: "also very laggy" at that sharpness).
//
// The levels are plain numbers; createQuality() applies them to the renderer, the sun and the trees. The governor is
// pure logic so tools/quality-test.mjs can drive it with made-up frame times.

// Rungs from the bottom (0) to the top. Every rung is a whole setting; the device caps (phones, a
// 1x screen) are applied on top, and rungs that come out the same are merged.
// (far: how far the camera sees, in metres; only the extra low rung pulls it in, the haze with it)
import { onePassOf } from './still.js';
import { rungCost } from './chips.js';
import { onLeave } from './iphone.js';
// (0.55 and 0.45 until 19 Dec 2026, from that MacBook of 26 Nov. Since then the car's mirror and the frame's sharpness give way
// a step at a time while the card's frames land at its limit (src/hold.js, src/dynres.js), and Martin asked AUTO to go down
// only for real problems: "switching to auto should reduce it only when some actual problems", then of a review of every
// trigger "Do 1 to 4")
const SHARP_HOLD = 0.75, SHARP_CLIMB = 0.65;    // the card's share of the frame on the sharpest rungs (see above)
// a rung barred after it failed to hold waits this long at most (it was barred for the session after a second failure;
// one bad stretch, a heavy place or another app, then kept a visit below a level the device runs well at)
const BAR_MAX = 15 * 60000;
// card hitches where the card is not timed (see rough() in createGovernor): this many within this many ms of frames move
// a rung down, never below this rung
// the steady rate an Android phone on a fast screen keeps its detail for (see `forty` in the governor)
const FORTY = 40;
// (?shadowrest=0 the old way: the programs made anew without the shadow, for a comparison)
const REST = !/[?&]shadowrest=0/.test(typeof location !== 'undefined' ? location.search : '');
const ROUGH_N = 3, ROUGH_SPAN = 20000, ROUGH_LOW = 3;
export const LADDER = [
  { dpr: 0.5,  shadow: 0,    trees: 40,  load: 340, far: 1500 },
  { dpr: 0.6,  shadow: 0,    trees: 45,  load: 420 },
  { dpr: 0.75, shadow: 0,    trees: 50,  load: 480 },
  { dpr: 0.9,  shadow: 0,    trees: 60,  load: 560 },
  { dpr: 1,    shadow: 0,    trees: 70,  load: 640 },
  { dpr: 1,    shadow: 1024, trees: 80,  load: 760 },
  { dpr: 1,    shadow: 2048, trees: 100, load: 880 },
  { dpr: 1.25, shadow: 2048, trees: 120, load: 1000 },
  { dpr: 1.5,  shadow: 2048, trees: 150, load: 1000 },
  { dpr: 2,    shadow: 2048, trees: 150, load: 1000 },
];

// The rungs this device can use: each value capped by what the device starts with, duplicates merged.
// Each rung also says how much of the effects it keeps (`fx`, read by applyFx in src/main.js): 1 at full sharpness
// (the device's own, or 1 where that is more), 0.6 at 0.9 of it, 0.35 below.
// soft: a computer gives up sharpness before anything else at full sharpness (Martin, 15 Dec 2026: "whatever we can
// do to improve performance on older machines ... incorporate it into one of the stepped levels going down", and of
// the car's and the tarmac's mirror "keep at lower levels with lower quality"). Under the sharpest rung at full
// sharpness come two rungs the same but for the frame drawn 92 % and 85 % as sharp, and every rung under those
// is drawn at 85 % at most, so the shadows, the tree distance and the mirror go only after the sharpness has. A phone's
// ladder is as it was (its top rungs are already its sharpness: 1.5, 1.25, 1), and so are its saved levels.
export const SOFT = [0.92, 0.85];
export function deviceLadder(caps, { soft = false } = {}) {
  const out = [];
  const topDpr = Math.min(LADDER[LADDER.length - 1].dpr, caps.dpr);
  const full = Math.min(1, topDpr);
  for (const r of LADDER) {
    const l = {
      dpr: Math.min(r.dpr, caps.dpr),
      shadow: Math.min(r.shadow, caps.shadow),
      trees: Math.min(r.trees, caps.trees),
      load: Math.min(r.load, caps.load),
      far: Math.min(r.far ?? Infinity, caps.far ?? Infinity),
    };
    l.fx = l.dpr >= full ? 1 : l.dpr >= 0.9 ? 0.6 : 0.35;
    const p = out[out.length - 1];
    if (p && p.dpr === l.dpr && p.shadow === l.shadow && p.trees === l.trees && p.load === l.load && p.far === l.far) continue;
    out.push(l);
  }
  if (!soft) return out;
  // the sharpest rung drawn at full sharpness, and the two rungs of less sharpness under it
  const t = out.findLastIndex((l) => l.dpr === full);
  if (t < 0) return out;
  const low = full * SOFT[SOFT.length - 1];
  for (let i = 0; i < t; i++) if (out[i].dpr > low) out[i].dpr = low;
  out.splice(t, 0, ...SOFT.slice().reverse().map((k) => ({ ...out[t], dpr: full * k })));
  // (a rung that comes out the same as the one over it after that: dropped, the one over it kept)
  for (let i = out.length - 2; i >= 0; i--) {
    const a = out[i], b = out[i + 1];
    if (a.dpr === b.dpr && a.shadow === b.shadow && a.trees === b.trees && a.load === b.load && a.far === b.far) out.splice(i, 1);
  }
  return out;
}
// The rung of the ladder without the soft rungs (as computers had it until 15 Dec 2026) that a saved level of that
// ladder is in the ladder with them: the same rung where it is there, else the rung at its place under the soft ones
// (the same settings drawn at 85 %: lighter, never heavier, so a level a computer had to stay under stays safe).
export function softLevel(caps, level) {
  const a = deviceLadder(caps), b = deviceLadder(caps, { soft: true });
  const r = a[Math.max(0, Math.min(a.length - 1, level))];
  const same = (l) => l.shadow === r.shadow && l.trees === r.trees && l.load === r.load && l.far === r.far;
  const exact = b.findIndex((l) => l.dpr === r.dpr && same(l));
  if (exact >= 0) return exact;
  const at = b.findIndex((l) => same(l) && l.dpr <= r.dpr);
  return at >= 0 ? at : Math.min(level, b.length - 1);
}

// The governor. feed(ms) once per drawn frame with that frame's length; it returns the new level
// index when it decides to move, else -1. hold(s) pauses judging (after a change, a tab switch).
// sharp: the first of the sharpest rungs (see above), or levels when there is none
// slow: climb one rung per 30 s of room at most (phones, Martin 2026-11-28: low detail is preferred, and any
// raising must be careful, not quick)
// brisk: an Android phone (Martin, 19 Dec 2026, his Xiaomi at level 4 of 8 with frames held to 60 a second: "would like
// android graphics to come higher on auto more quicker. I don't know why it went down but if I choose full it runs fine"):
// a rung per 12 s of room, not 30; frames held to a steady rate (src/pace.js) or drawn less sharp (src/dynres.js) still
// climb when the held frames keep 57 a second and more, as FULL's frames would (held, the governor climbed nothing, and
// pace waits for room the climbing would show: neither moved, for a whole visit); and card hitches (rough) bar the rung
// left for a minute only, never for the session, and a step down for them that bought nothing is given back
// gate(next, level): may the rung `next` be climbed to now? A rung the gate keeps shut is remembered (`eager`) for as
// long as there is room for it, and take() climbs to it when the caller says the moment has come (see `calm` below).
// rest(): true while no rung is to be climbed (a phone that tires, src/cool.js)
// proven: a rung the player has just driven on by choice (HIGH, MEDIUM, LOW) with the frames keeping up (see `proof` in
// createQuality), -1 for none. AUTO picked after that starts on it, and leaves it only for what is wrong in the frames
// themselves: no step down from a sharpest rung only for being one (Martin, 19 Dec 2026: "when for some reason my graphics
// is on a low level and I switch to high and play a bit. Then switching to auto should reduce it only when some actual
// problems")
// Office laptops (Martin, 24 Dec 2026: "A lot of people have regular work laptops ... smooth playin gis nr 1 priority"):
// cost: what each rung asks of the card against the others, as far as its settings say (src/chips.js rungCost): how much heavier
// the next rung is until it has been seen (one figure, 1.4, for all of them before: 1.56 and 1.03 are neighbours down there)
// early: the share of a refresh the next rung may take of the card in the first minute. A laptop's processor and its built-in graphics
// run half a minute faster than they can go on (Intel's short boost), so a small chip climbs later, and where the card is not timed slower
// thin(level): true where the rung under this one takes nothing but sharpness, which the game's own code gains nothing by
export function createGovernor({ levels, start = levels - 1, top = levels - 1, sharp = levels, slow = false, brisk = false, gate = null, proven = -1, pin = false, rest = null, cost = null, early = 0.9, thin = null }) {
  const WINDOW = 2000;              // ms of frames per verdict
  // (a start on a sharpest rung begins one below it, and climbs when the card shows room; a proven rung is started on)
  let level = proven >= 0 ? Math.max(0, Math.min(levels - 1, top, proven))
    : Math.max(0, Math.min(levels - 1, top, start, sharp > 0 ? sharp - 1 : levels));
  let ceiling = Math.max(0, Math.min(levels - 1, top));   // highest rung allowed (lowered by rungs that failed, or by a crash)
  // lowest rung allowed (raised when stepping down did not help); pin: the level is the player's pick, and the governor only
  // gives its verdicts (`bad`), moving nothing: a step it took would change nothing, and it would read that as no gain
  let floor = pin ? level : 0;
  let buf = [], sum = 0, gbuf = [], jbuf = [];
  const ratio = new Array(levels).fill(0);   // how much more a rung costs the graphics card than the one below (seen when stepping down)
  let holdMs = 4000;               // the first seconds compile shaders and stream the city: ignore
  let lowRun = 0, highRun = 0, flat = 0;
  let bestFps = 60;                // the screen's rate as far as we know: 60 Hz, or faster once seen, or the cap found below
  let lastUp = -1e9, clock = 0, before = 0, beforeGpu = 0, judgeAfter = false, preFlat = level, stepFrom = level;
  const fails = new Array(levels).fill(0), barredUntil = new Array(levels).fill(0);
  let fps = 0;
  let capFps = 0;                  // the rate the browser or the system holds the game at, once found (see 'no gain')
  let eager = -1;                  // the rung there is room for that the gate keeps shut (-1: none)
  let paced = false;               // the frames are held to a steady rate (src/pace.js): no climbing meanwhile
  let hzWin = 0;                   // (brisk) the screen's refresh last told
  let kWin = 1;                    // (brisk) the most refreshes a picture was held for in this window (1: not held)
  let windows = 0, bad = false;
  let baseNow = 0;                 // (pinned) the refreshes a picture is drawn every, as the screen and the level give it    // verdicts given, and whether the last one found the frames slow or the card busy

  function move(to, why) {
    const from = level;
    level = to;
    eager = -1;
    buf = []; sum = 0; gbuf = []; jbuf = []; lowRun = 0; highRun = 0;
    holdMs = 2500;                 // shader rebuilds and new shadow maps take a moment
    if (to > from) lastUp = clock;
    return { from, to, why };
  }

  // gpu: the graphics card's ms per frame (median of the window), or null where it can't be measured.
  // A card that needs more than the screen's frame time still lets the browser ask for frames at the
  // full rate: the frames queue up and the picture lags behind the keys, at a steady 60 FPS. So a
  // card close to its limit counts as slow too, and a rung is only climbed when the card has room for it.
  // js: what the game's own code took of nine frames in ten at most (0: not known)
  function verdict(median, spread, gpu, k = 1, hz = 0, js = 0) {
    fps = 1000 / median;
    windows++; bad = false;
    eager = -1;
    // the cap has gone (the charger was plugged in, the battery saver switched off): judge freely again
    if (capFps && fps > capFps * 1.25) { capFps = 0; floor = 0; }
    if (fps > bestFps) bestFps = Math.min(240, fps);
    // (pinned: the rate the level is drawn at is the screen's every `base`th refresh, which GRAPHICS HIGH changes on a fast
    // screen as the device holds it (src/highpace.js): judged against that, not against the fastest rate seen, or HIGH
    // dropped to every 2nd refresh of a 120 Hz screen read as a card far over its 8 ms)
    if (pin && hz > 0 && baseNow > 0) bestFps = Math.min(240, hz / baseNow);
    const downAt = Math.min(42, bestFps * 0.72), upAt = Math.min(57, bestFps * 0.93);
    const budget = 1000 / bestFps, load = gpu == null ? null : gpu / budget;
    // was the last step down worth it? A 30 Hz cap or a busy CPU does not speed up with fewer pixels
    if (judgeAfter) {
      judgeAfter = false;
      const gpuGain = gpu != null && beforeGpu > 0 && gpu < beforeGpu * 0.92;
      // (a browser that saves the battery hands out 30 pictures a second whatever the game does, Chrome's Energy Saver and Edge's
      // efficiency mode on a laptop off its charger. Where the card is timed its time falls with every rung, which passed for
      // a gain: the level sank to the bottom and stayed there, and the next visit began with the plainest page, 24 Dec 2026.
      // Frames as even as before and exactly as long, with neither the card nor the game's code filling them, are held from outside)
      const heldOut = gpuGain && spread < 4 && Math.abs(fps / before - 1) < 0.03 && beforeGpu < 600 / before && js < 0.6 * median;
      if (gpu != null && beforeGpu > 0) {
        const steps = stepFrom - level, r = Math.min(3, Math.max(1, beforeGpu / gpu)) ** (1 / Math.max(1, steps));
        for (let k = level + 1; k <= stepFrom; k++) ratio[k] = r;
      }
      if (fps < before * 1.08 && spread < 4 && (!gpuGain || heldOut)) {
        if (++flat >= 3 || (heldOut && level <= floor)) {      // (and at the bottom, with no third step to take)
          // three steps down bought nothing: the frame rate is capped elsewhere (a 30 Hz battery saver,
          // a busy CPU). Put them back, stop going down, and judge against this rate from now on.
          flat = 0;
          floor = preFlat;
          bestFps = fps;
          capFps = fps;
          return move(preFlat, 'no gain');
        }
      } else { flat = 0; preFlat = level; }
    }
    // (the card near its limit counts only while the frames are missing the screen's rate too: Martin's Mac's card timer
    // reads at its limit on smooth runs (15 Dec 2026), and a card at its limit with the frames on time is the mirror's and
    // the sharpness steps' to answer (src/hold.js, src/dynres.js), not a rung's. Until 19 Dec 2026 it counted at 60 FPS.)
    const gpuBusy = load != null && load > 0.95 && fps < upAt;
    // (a sharpest rung with the card over 55%, or not timed: one rung down, not judged as a slow frame rate)
    if (level >= sharp && level > floor && level > proven && fps >= downAt && !gpuBusy && (load == null || load > SHARP_HOLD)) {
      highRun = 0;
      if (++lowRun >= 2) return move(level - 1, 'sharp');
      return null;
    }
    // (brisk, held: a rung just climbed to whose held frames no longer keep their rate could not hold, though the frames'
    // time as at the faster rate says nothing; without this the steady rate would give the next refresh up for it)
    // (forty: an Android phone on a fast screen whose card cannot be timed keeps its detail down to 40 a second, which the
    // steady rate holds on such a screen, every third refresh; Martin, 19 Dec 2026: "40-50 is something that is already
    // fairly fine. i think perhaps make the high graphics a bit more prio even if you have to force to 40 fps": a rung
    // goes down only when the frames do not keep 36, and a rung is climbed while the held frames keep their rate)
    const real = 1000 / (median * k), held = paced && k > 1 && hz > 0 ? hz / (k * Math.max(1, Math.round(hz / bestFps))) : bestFps / k;
    const forty = brisk && gpu == null && hz >= 100 && (!paced || held >= FORTY - 4);
    const heldMiss = brisk && paced && gpu == null && k > 1 && clock - lastUp < 12000 && real < Math.min(upAt, held * 0.9);
    const slowNow = forty ? real < FORTY - 4 : fps < downAt;
    bad = slowNow || gpuBusy;
    if (slowNow || gpuBusy || heldMiss) {
      highRun = 0;
      lowRun++;
      const bad = (forty ? real < (FORTY - 4) * 0.6 : fps < downAt * 0.6) || (gpuBusy && load > 1.6);   // very slow: act on one window and skip a rung
      if ((lowRun >= 2 || bad) && level > floor) {
        // (the game's own code fills the frame and the card stands idle: a rung that only takes sharpness is gone past)
        let to = level - (bad ? 2 : 1);
        if (thin && js > 0.6 * median && gpu != null && gpu < 0.6 * median) while (to > floor && thin(to + 1)) to--;
        if (clock - lastUp < 12000) {
          // the rung we just climbed to could not hold: bar it, longer each time, for good after two
          fails[level]++;
          barredUntil[level] = clock + Math.min(BAR_MAX, 60000 * 4 ** (fails[level] - 1));
        }
        before = fps; beforeGpu = gpu ?? 0; stepFrom = level; judgeAfter = true;
        if (flat === 0) preFlat = level;
        return move(Math.max(floor, to), 'slow');
      }
    } else if (fps >= upAt && (!paced || (brisk && gpu == null && real >= Math.min(upAt, forty ? held * 0.95 : upAt)))) {
      lowRun = 0;
      highRun++;
      const next = level + 1;
      // room on the card for the next rung: this rung's time grown by what the step cost last time
      // (or by 1.4 when that is not known yet) must stay under 90% of the frame time
      // (held at 30 from outside: room as at 60, which the frames go back to with the charger in)
      const more = ratio[next] || (cost && next < sharp && next < levels ? Math.min(1.9, Math.max(1.1, cost[next] / cost[level])) : 1.4);
      const cardRoom = next >= sharp ? load != null && gpu * more < budget * SHARP_CLIMB
        : load == null || next >= levels || gpu * more < Math.min(budget, capFps ? 1000 / 60 : budget) * (clock < 60000 ? early : 0.9);
      const soon = early < 0.9 && load == null ? 5 : 2;
      // the first minute (a fresh start, or AUTO picked again) climbs after 4 s with room, later after 6 s, or 8 s to a
      // rung that has failed to hold before (Martin, 15 Dec 2026: "something could be done bringing level back more
      // quickly if no actual issues")
      if (highRun >= (slow ? (brisk ? 6 : 15) : clock < 60000 ? soon : fails[next] ? 4 : 3) && next <= ceiling && clock >= barredUntil[next] && cardRoom && !rest?.()) {
        if (gate && !gate(next, level)) { eager = next; return null; }
        flat = 0;
        return move(next, 'room');
      }
    } else { lowRun = 0; highRun = 0; }
    return null;
  }

  // Card hitches where the card cannot be timed (phones, Safari). The frame rate's median says nothing of them: a phone
  // at 60 FPS by every window, level 7 of 8 through the Kloostrimetsa woods on the Pirita lap (Martin, 2 Dec 2026), read
  // 62 hitches in 5 minutes, 53 of them "graphics card or browser", longest 75 ms, and AUTO never moved. Three such
  // hitches within 20 s of driving on a rung take it one rung down (not below ROUGH_LOW), and the rung left is barred
  // as a rung that could not hold: two minutes, longer each time, for the session after the second.
  let roughAt = [];
  // (brisk: the rung left for card hitches, and when; hitches as many on the rung below within a minute bought nothing:
  // the rung is given back and card hitches move nothing for five minutes, ten the next time)
  let roughFrom = -1, roughDownAt = -1e9, roughQuietUntil = 0, roughQuiet = 300000;
  function rough() {
    roughAt.push(clock);
    while (roughAt.length && clock - roughAt[0] > ROUGH_SPAN) roughAt.shift();
    if (roughAt.length < ROUGH_N || holdMs > 0) return null;
    if (brisk && clock < roughQuietUntil) return null;
    if (brisk && roughFrom === level + 1 && clock - roughDownAt < 60000) {
      roughAt = []; roughFrom = -1;
      roughQuietUntil = clock + roughQuiet; roughQuiet *= 2;
      fails[level + 1] = Math.max(0, fails[level + 1] - 1); barredUntil[level + 1] = 0;
      flat = 0; preFlat = level + 1; judgeAfter = false;
      return move(level + 1, 'rough no gain');
    }
    if (level <= Math.max(floor, ROUGH_LOW)) return null;
    roughAt = [];
    if (brisk) {
      fails[level]++;
      barredUntil[level] = clock + 60000;
      roughFrom = level; roughDownAt = clock;
      flat = 0; preFlat = level - 1; judgeAfter = false;
      return move(level - 1, 'rough');
    }
    fails[level]++;
    barredUntil[level] = clock + Math.min(BAR_MAX, 120000 * 4 ** (fails[level] - 1));
    flat = 0; preFlat = level - 1; judgeAfter = false;
    return move(level - 1, 'rough');
  }

  return {
    // a hitch the graphics card (or the browser) caused, where the card is not timed: { from, to, why } when it moves
    rough() { return rough(); },
    get level() { return level; }, get fps() { return fps; }, get windows() { return windows; }, get bad() { return bad; }, get ceiling() { return ceiling; }, get floor() { return floor; },
    // the frame rate something outside the game holds it at (a browser's or phone's battery saver gives
    // 30), found when three steps down in detail did not speed it up; 0 when there is no such cap
    get capped() { return capFps; },
    // a rung less so that the frames keep 40 a second and need not go to 30 (src/pace.js `lighter`; an Android phone): not under `least`, and
    // barred as a rung that could not hold. { from, to, why } or null
    lighter(least = 0) {
      if (pin || level <= Math.max(floor, least)) return null;
      fails[level]++;
      barredUntil[level] = clock + Math.min(BAR_MAX, 120000 * 4 ** (fails[level] - 1));
      flat = 0; preFlat = level - 1; judgeAfter = false;
      return move(level - 1, 'for 40 a second');
    },
    // a rung with room for it is waiting behind the gate; take(): climb to it now ({ from, to, why } or null)
    get eager() { return eager >= 0; },
    take() { if (eager < 0) return null; flat = 0; return move(eager, 'room'); },
    // what holds the frame rate may have changed (the charger went in or out): forget the cap and judge afresh
    recheck() { if (!capFps) return; capFps = 0; floor = 0; bestFps = 60; flat = 0; lowRun = highRun = 0; },
    // the browser hands out this many pictures a second at most, as seen where nothing was drawn (src/saver.js; 0: the screen's own)
    heldTo(f) { if (pin) return; if (!f) { this.recheck(); return; } capFps = bestFps = f; flat = 0; lowRun = highRun = 0; judgeAfter = false; },
    hold(s) { holdMs = Math.max(holdMs, s * 1000); buf = []; sum = 0; gbuf = []; jbuf = []; },
    // ms: the frame's length; gpuMs: the graphics card's time for it if known.
    // Returns { from, to, why } when the level changes.
    // pace: the frames are held to a steady rate slower than the screen's (src/pace.js), ms and gpuMs then given as at
    // the screen's own rate: a rung that cannot hold even the steady rate still goes down, nothing goes up
    // k: (brisk) the refreshes each picture is held for, so the held frames' own rate can be judged
    // hz: (brisk) the screen's refresh as the steady rate counts it (0: not known)
    // base: (pinned) the refreshes the screen and the level give each picture (0: not known)
    // jsMs: what the game's own code took of the frame (0: not known)
    feed(ms, gpuMs = null, pace = false, k = 1, hz = 0, base = 0, jsMs = 0) {
      if (hz > 0) hzWin = hz;
      if (base > 0) baseNow = base;
      paced = pace;
      if (k > kWin) kWin = k;
      // (brisk: the clock and the windows go by the time that passed, not by the frames' time as at the faster rate, so
      // held to every 2nd refresh a rung still waits 12 s, not 24)
      const real = brisk && k > 1 ? ms * k : ms;
      clock += real;
      if (!(ms > 0)) return null;
      if (holdMs > 0) { holdMs -= real; return null; }
      if (ms > 1000) { buf = []; sum = 0; jbuf = []; return null; }   // a stall (tab, debugger): not a frame rate
      buf.push(ms); sum += real;
      if (jsMs > 0) jbuf.push(jsMs);
      if (gpuMs > 0 && gpuMs < 1000) gbuf.push(gpuMs);
      if (sum < WINDOW) return null;
      const s = buf.slice().sort((a, b) => a - b);
      const median = s[s.length >> 1];
      const spread = s[Math.floor(s.length * 0.9)] - s[Math.floor(s.length * 0.1)];
      let gpu = null;
      if (gbuf.length >= buf.length / 4) { gbuf.sort((a, b) => a - b); gpu = gbuf[gbuf.length >> 1]; }
      const kw = kWin, js = jbuf.length ? jbuf.sort((a, b) => a - b)[Math.floor(jbuf.length * 0.9)] : 0;
      buf = []; sum = 0; gbuf = []; jbuf = []; kWin = 1;
      return verdict(median, spread, gpu, kw, hzWin, js);
    },
  };
}

// (what the browser's WebGL really runs on, and what chip that is: src/chips.js)
export { probeGpu } from './chips.js';

// Why this desktop should start with the phones' lighter setup (small pictures, a still picture behind
// the opening menu, fewer and simpler parked cars), or '' for a computer that can take the full game.
// Only what the browser tells before anything is drawn: no graphics card in use, little memory
// (deviceMemory: Chrome and Edge only, in steps up to 8 GB), or one or two processor cores.
export function weakDesktop(gpu, nav = navigator) {
  if (gpu.software) return 'graphics card not in use';
  if (nav.deviceMemory > 0 && nav.deviceMemory <= 4) return `${nav.deviceMemory} GB of memory`;
  if (nav.hardwareConcurrency > 0 && nav.hardwareConcurrency <= 2) return `${nav.hardwareConcurrency} processor cores`;
  return '';
}

// How long the graphics card takes to draw a frame, where the browser allows measuring it
// (EXT_disjoint_timer_query_webgl2: desktop Chrome and Edge; Safari and Firefox usually hide it).
// begin() / end() around renderer.render; ms is a running average, or null when not measurable.
export function createGpuTimer(gl) {
  const ext = gl && gl.getExtension('EXT_disjoint_timer_query_webgl2');
  // each(ms, what): every frame's own time as it comes back, with what end() was told of that frame (src/cardframes.js)
  const out = { ms: null, available: !!ext, each: null, begin() { return false; }, end() {} };
  if (!ext) return out;
  const free = [], pending = [], told = [];
  let open = null;
  // (true: the drawing from here to end() is timed)
  out.begin = () => {
    if (open || pending.length > 4) return false;    // results come a few frames late; don't pile up
    open = free.pop() || gl.createQuery();
    gl.beginQuery(ext.TIME_ELAPSED_EXT, open);
    return true;
  };
  out.end = (what = 0) => {
    if (open) { gl.endQuery(ext.TIME_ELAPSED_EXT); pending.push(open); told.push(what); open = null; }
    while (pending.length && gl.getQueryParameter(pending[0], gl.QUERY_RESULT_AVAILABLE)) {
      const q = pending.shift(), what = told.shift();
      const ns = gl.getQueryParameter(q, gl.QUERY_RESULT);
      free.push(q);
      if (gl.getParameter(ext.GPU_DISJOINT_EXT)) continue;   // the clock jumped: result is junk
      const ms = ns / 1e6;
      if (what < 128) out.ms = out.ms == null ? ms : out.ms + (ms - out.ms) * 0.1;      // (a drawing marked over that is no frame: START in src/cardframes.js)
      if (out.each) out.each(ms, what);
    }
  };
  return out;
}

// (gfxAuto3, gfxCap2, alive2: level numbers count from the extra low rung added 21 Nov 2026; what the keys
// before it hold is read once, one level up)
// How far the picture is behind the game. The browser hands the drawing calls of a frame to the graphics
// card and goes on; a card (or a processor feeding it) that cannot keep up works through a growing queue,
// and what is on the screen is then older than what the game is doing: at the worst, after DRIVE on an old
// computer, an empty picture for many seconds while the game already drives (Martin's 2019 MacBook Air,
// 21 Nov 2026). A marker goes in after each frame's calls; `behind` is how long the oldest marker the card
// has not reached yet has been waiting (0 when it keeps up), `ms` how long the last one took.
export function createLag(gl) {
  const out = { ms: 0, behind: 0, available: !!(gl && gl.fenceSync), mark() {}, poll() {} };
  if (!out.available) return out;
  const open = [];
  out.mark = () => {
    if (open.length >= 12) return;
    const sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    if (!sync) return;
    open.push({ sync, t: performance.now() });
    gl.flush();
  };
  // (a marker's state only changes between frames, so this is asked once a frame)
  // (26 Nov 2026: for a day this also counted the pictures finished a screen refresh later than the one before,
  // "picture held back" in the options, and AUTO trimmed the sharpness while they kept coming. Live, the trim
  // changed nothing on 265 of the 334 desktops it was tried on, Martin's among them: the count followed when the
  // marker was read, not the graphics card's load. Both were taken out again. What a picture's own time on the
  // way to the screen is, the page cannot see.)
  out.poll = () => {
    const t = performance.now();
    while (open.length && gl.getSyncParameter(open[0].sync, gl.SYNC_STATUS) === gl.SIGNALED) {
      const o = open.shift();
      gl.deleteSync(o.sync);
      out.ms = t - o.t;
    }
    out.behind = open.length ? t - open[0].t : 0;
  };
  return out;
}

const KEY = 'kvissuroam.gfx', AUTOKEY = 'kvissuroam.gfxAuto3', OLD = { 'kvissuroam.gfxAuto3': 'kvissuroam.gfxAuto2', 'kvissuroam.gfxCap2': 'kvissuroam.gfxCap', 'kvissuroam.alive2': 'kvissuroam.alive' };
export const MODES = ['auto', 'high', 'medium', 'low'];

// Applies levels to the running game. hooks: { renderer, sun, scene, camera, quality, setTrees(m) }.
// caps: the device's top settings. opts: { software, locked (fixed by ?q=low), headless (no auto) }.
export function createQuality(hooks, caps, opts = {}) {
  // (a computer's ladder has the rungs of less sharpness, a phone's not: see deviceLadder)
  const soft = !opts.phone;
  const levels = deviceLadder(caps, { soft });
  // the sharpest rungs, nearly twice the pixels across (a Retina screen's): see SHARP_HOLD
  const sharp = ((k) => (k < 0 ? levels.length : k))(levels.findIndex((l) => l.dpr >= 1.75));
  const top = levels.length - 1;
  const fixed = { high: top, medium: Math.min(top, Math.max(0, levels.findIndex((l) => l.shadow > 0 && l.shadow < 2048))) , low: 0 };
  if (fixed.medium <= 0) fixed.medium = Math.round(top / 2);
  const store = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  const read = (k) => { try { return localStorage.getItem(k); } catch { return null; } };
  // a saved { ladder, level }: from its key, or once from the key of before the extra low rung (one level up).
  // `keep`: what came from the old key is written under the new one there and then. Without that the old
  // one was taken away and nothing put in its place, so the second visit after the extra low rung arrived
  // (21 Nov 2026) had forgotten both the level a device runs well at and the level a phone must stay under
  // after running out of memory: an iPhone 13 went back to the top level and reloaded itself drive after
  // drive, one level lower each time.
  const readLevel = (k, keep = false) => {
    try {
      const now = JSON.parse(read(k) || 'null');
      if (now) return now;
      const old = JSON.parse(read(OLD[k]) || 'null');
      if (!old) return null;
      localStorage.removeItem(OLD[k]);
      if (!(old.level >= 0)) return null;
      const moved = { ...old, level: old.level + 1 };
      if (keep) store(k, JSON.stringify(moved));
      return moved;
    } catch { return null; }
  };
  // (a computer's saved levels of the ladder before the rungs of less sharpness, 15 Dec 2026, name that ladder: each is
  // moved to the same rung of this one when it is read, and written so at once where it is kept, as the keys of before
  // the extra low rung are above. The same rung, or the same settings drawn at 85 %: a level a computer had to stay
  // under after the game closed itself is never made heavier by it.)
  const baseId = `${caps.dpr}/${caps.shadow}/${caps.trees}/${caps.load}`;
  const ladderId = soft ? `${baseId}/soft` : baseId;
  const carry = (rec, k = null) => {
    if (!soft || !rec || rec.ladder !== baseId || !(rec.level >= 0)) return rec;
    const moved = { ...rec, ladder: ladderId, level: softLevel(caps, rec.level) };
    if (k) store(k, JSON.stringify(moved));
    return moved;
  };

  let mode = MODES.includes(read(KEY)) ? read(KEY) : 'auto';
  if (opts.locked) mode = 'locked';
  // Start where this browser held steady last time, so a slow machine is not slow again for the first
  // minute. What is saved is the highest level that held 30 s without stepping down, not the last
  // one: a slow spell (a tab or app switch, a heavy corner) must not make the next visit start low.
  // Only a level kept lower for two minutes running replaces it.
  // A phone or tablet seen for the first time starts on the 4th rung and works its way up, 30 s a rung (Martin
  // 2026-11-28, from the logs of 24 to 28 Nov: 534 iPhones died within their first minute on screen, most on the
  // top two rungs, where a new device used to start).
  let start = top;
  // (slow: visits in a row so far whose level AUTO kept under the saved one for two minutes, and the lowest it kept, `low`)
  let slowRec = { slow: 0, low: -1 };
  // A computer seen for the first time has held no level yet, so the first one it holds is kept whatever it is (24 Dec 2026, Martin:
  // "a lot of people have regular work laptops"). The top it started on counted as held until then, and a slow computer's second
  // visit began at the top again: two visits, each with half a minute of coming down, before the third started right.
  let fresh = false;
  try {
    const saved = carry(readLevel(AUTOKEY, true), AUTOKEY);
    if (saved && saved.ladder === ladderId && saved.slow > 0) slowRec = { slow: saved.slow, low: saved.low ?? -1 };
    if (saved && saved.ladder === ladderId && saved.level >= 0) start = Math.min(top, saved.level);
    else if (opts.phone) start = Math.min(start, 3);
    else fresh = true;
  } catch {}
  // (a computer seen for the first time: where a graphics chip like its own can hold 60 a second, `opts.first`, src/chips.js)
  if (fresh && opts.first) start = Math.max(0, Math.min(start, opts.first(levels)));
  if (opts.software) start = Math.min(start, 2);
  const auto = !opts.headless;

  // Crash guard. A phone that runs out of memory kills the page and reloads it, with no warning the
  // page can catch. So while the game is on screen it keeps a mark saying so (with its level), and
  // takes it away when it is hidden or closed. A mark still there at the next start means the page
  // died on screen: auto then keeps at least one level below that one (fewer streamed streets, smaller
  // shadow map), lower again after another crash. After 10 minutes on screen at that cap without a
  // crash, the next visit may go one level higher again.
  // The mark is kept twice: for this tab (sessionStorage, which a tab keeps when it loads again after its
  // page died) and for the browser (localStorage, for a death found only in a tab opened afterwards). The
  // browser's is shared by every tab and window, so a second window of the game, on screen beside this one,
  // left it there too (Martin's Mac, 26 Nov 2026: each start beside another window of the game was taken
  // for a crash, two levels down each time, until the game sat at the bottom level with light mode and the
  // simple ground). So the browser's mark counts only once nobody has written it for 25 s (a page on screen
  // writes it every 10 s); this tab's own counts at once.
  const ALIVE = 'kvissuroam.alive2', CAPKEY = 'kvissuroam.gfxCap2', OPEN = 'kvissuroam.open';
  const CAP_V = 4;                 // (raised whenever Android's rule below changes: a cap kept by an older one goes there)
  const sess = () => { try { return typeof sessionStorage === 'undefined' ? null : sessionStorage; } catch { return null; } };
  let cap = top, crashed = false, death = null, gaveWay = '';
  try {
    let c = carry(readLevel(CAPKEY, true), CAPKEY);
    const oldDroid = (opts.android ?? (typeof navigator !== 'undefined' && /Android/.test(navigator.userAgent || ''))) && !(c?.v >= CAP_V);
    if (c && oldDroid) { try { localStorage.removeItem(CAPKEY); } catch {} c = null; }
    else if (c && c.ladder === ladderId && c.level >= 0) cap = Math.min(top, c.level);
    let alive = null, ownTab = false;
    try { alive = carry(JSON.parse(sess()?.getItem(ALIVE) || 'null')); ownTab = !!alive; } catch {}
    if (!alive) { const shared = carry(readLevel(ALIVE)); if (shared && shared.t > 0 && Date.now() - shared.t > 25000) alive = shared; }
    // (an iPhone whose graphics were taken away while somebody looked, src/gfxloss.js: the card's side of the page was thrown out for what it
    // held, and the page loaded itself again without this mark, 24 Dec 2026)
    const gone = opts.gone?.clue;
    if (!alive && gone?.level >= 0 && !opts.gone.away) { alive = { ladder: ladderId, level: gone.level, s: opts.gone.s, tex: gone.tex, t: Date.now(), clue: gone }; ownTab = true; }
    // Android: a mark left only in the browser's storage, with the scripts holding under 400 MB, is not taken
    // for a crash (Martin 2026-11-28). The logs of 24 to 28 Nov: of 457 such "deaths" on 8 GB Android phones
    // 95% were found in a new tab, not in the tab reloading itself as it does after running out of memory, 83%
    // under 200 MB, 45 already on the lowest rung. Android stops Chrome in the background before the removal of
    // the mark is saved, and the cap then took the detail away for nothing. A page that reloads in its own tab still
    // counts; iPhones and desktops keep the rule as it was.
    // And since 18 Dec 2026 (Martin's Xiaomi, kept at 3 of 8 "after the game closed itself", with no page ever seen
    // to close on any Android phone he has used): Android saves storage to disk a few seconds late, and a phone that
    // stops Chrome in the background (Xiaomi's, Samsung's) loses the removal of the mark in this tab's store too, so a
    // tab Chrome opened again later still found its own mark. A page that dies on screen is opened again within
    // moments (it reloads, or its sad tab is tapped), and its mark was written at most 10 s before it died: on
    // Android a mark counts only when it was written under 90 s ago, and never in a tab Chrome itself put away
    // (`document.wasDiscarded`).
    // And since 20 Dec 2026 (his Xiaomi again, "kept at 5 or lower after the game closed itself": "On android i have
    // never seen the game close itself"): a page that dies on screen never gets its `pagehide`, so this tab's OPEN flag,
    // set at the start and taken away only by `pagehide` (not by hiding the page, as the mark is), is still there when
    // it loads again. /stats of 16 to 20 Dec: of 109 Android "deaths" 108 came to a tab whose page had closed in the
    // ordinary way (the stats' own flag of the same kind gone). On Android a mark counts only with that flag there,
    // and a cap kept from before these rules is forgotten (`CAP_V`): nearly all of those were Android's storage.
    // And since 25 Dec 2026 (his Xiaomi once more, "kept at 6 or lower": "i think i have not seen it close itself to be
    // honest"): when Chrome itself is stopped, swiped away or by the phone, and opened again within that minute and a half,
    // no `pagehide` ever ran and the mark's removal is not saved yet, so all of that is there too. Tried in a real browser:
    // stopped 1 and 12 s after the game was put in the background, and the page still found its mark and its flag. What
    // tells the two apart is how the page came to be loaded: one that died in front of somebody leaves the browser's "Aw,
    // Snap!", whose button loads the page again (`reload`); a browser that opens its tabs again goes back to it
    // (`back_forward`), and a new tab goes there (`navigate`). On Android a mark counts only on a page loaded again.
    let open = false;
    try { open = sess()?.getItem(OPEN) === '1'; } catch {}
    const android = opts.android ?? (typeof navigator !== 'undefined' && /Android/.test(navigator.userAgent || ''));
    const discarded = opts.discarded ?? (typeof document !== 'undefined' && !!document.wasDiscarded);
    const recent = alive?.t > 0 && Date.now() - alive.t < 90000;
    const reloaded = opts.reloaded ?? (typeof performance !== 'undefined' && performance.getEntriesByType?.('navigation')[0]?.type === 'reload');
    // On an iPhone or iPad (`opts.givesWay`) a mark found in another tab than its own is no crash since 28 Dec 2026: in three days such marks came to 8 in
    // 210 visits of the older iPhones and to 11 in 343 of the newer, about the same share whatever memory the phone has, while pages that loaded again in
    // their own tab came to 20 and 16. So they are a browser closed from the app switcher, and the cap took the detail away for nothing.
    const doubtful = android ? !(ownTab && open && recent && reloaded && !discarded) : !!opts.givesWay && !ownTab;
    if (alive && alive.ladder === ladderId && alive.level >= 0 && !opts.headless && doubtful) {
      death = { level: alive.level, cap, s: alive.s ?? null, heap: alive.heap ?? null, tex: alive.tex ?? null, clue: alive.clue || null, doubtful: true };
      console.info(`The last visit's mark was left at level ${alive.level + 1}, most likely by the browser being closed: not taken for a crash`);
    } else if (alive && alive.ladder === ladderId && alive.level >= 0 && !opts.headless) {
      crashed = true;
      // (two levels down when the last one was under half an hour ago: a phone far above what its memory
      // holds otherwise needs a crash for every level on the way down)
      const again = c && Date.now() - (c.t || 0) < 30 * 60e3;
      cap = Math.max(0, Math.min(cap, alive.level - (again ? 2 : 1)));
      // what the mark said about the moment it was last written, for the stats (Martin 2026-11-24: does a
      // strong phone that lands at the bottom really run out of memory, or is the page killed for
      // something else? Only logged for now; the cap above is the same either way.)
      death = { level: alive.level, cap, s: alive.s ?? null, heap: alive.heap ?? null, tex: alive.tex ?? null, clue: alive.clue || null };
      store(CAPKEY, JSON.stringify({ ladder: ladderId, level: cap, t: Date.now(), v: CAP_V }));
      // A level picked by hand over that cap gives way to AUTO where the browser throws pages out for what they hold (`opts.givesWay`: an iPhone, an iPad), and only after a
      // death that is sure: this tab's own mark, fresh. The cap holds AUTO alone, so a page on HIGH that was thrown out opened on HIGH again: five times in one morning on one
      // iPhone 13 (28 Dec 2026). It says so (src/main.js), and HIGH picked again is HIGH again
      if (opts.givesWay && ownTab && recent && fixed[mode] > cap) { gaveWay = mode; mode = 'auto'; store(KEY, mode); }
      console.warn(`The last visit ended on screen at level ${alive.level + 1} (out of memory?): auto graphics stay at ${cap + 1} or lower`);
    }
  } catch {}
  start = Math.min(start, cap);
  // The mark also carries clues to why a page might die on screen, written again every 10 s on screen:
  // seconds on screen this visit, the script memory in MB (Chrome only, and rough: Chrome rounds it and
  // renews it only now and then) and how many pictures the game holds on the graphics card.
  let onScreenMs = 0, clueMs = 0;
  const clue = () => {
    const m = typeof performance !== 'undefined' && performance.memory;
    const heap = m && m.usedJSHeapSize > 0 ? Math.round(m.usedJSHeapSize / 1e6) : null;
    const tex = hooks.renderer?.info?.memory?.textures ?? null;
    let more = null;
    try { more = opts.clue?.(); } catch { /* the page is still starting: nothing to say yet */ }
    return { s: Math.round(onScreenMs / 1000), heap, tex, ...(more ? { clue: more } : null) };
  };
  // (a tab standing aside while another plays, src/onetab.js, draws no frames to keep its mark fresh: it keeps none,
  // or a game opened beside it 25 s on would take the stale mark for a page that died on screen)
  // (nor for 20 s once this page is to give way to another of ours, `onLeave` in src/iphone.js: on a slow line it stands until that one comes)
  let aside = false, left = -Infinity;
  const markAlive = () => {
    if (opts.headless || current < 0 || aside || performance.now() - left < 20000) return;
    const m = JSON.stringify({ ladder: ladderId, level: current, ...clue(), t: Date.now() });
    store(ALIVE, m);
    try { sess()?.setItem(ALIVE, m); } catch {}
  };
  const markGone = () => { try { localStorage.removeItem(ALIVE); } catch {} try { sess()?.removeItem(ALIVE); } catch {} };
  const markOpen = (on) => { if (opts.headless) return; try { on ? sess()?.setItem(OPEN, '1') : sess()?.removeItem(OPEN); } catch {} };
  markOpen(true);
  if (typeof document !== 'undefined') {
    document.addEventListener('visibilitychange', () => (document.hidden ? markGone() : markAlive()));
    addEventListener('pagehide', () => { markGone(); markOpen(false); });
    onLeave(() => { left = performance.now(); markGone(); markOpen(false); });
    // (a page opened behind another tab, or whose loading ended with the game already in the background, is not on screen:
    // its mark stayed there until somebody looked, and another tab of the game took it for a page that had died)
    addEventListener('pageshow', () => { markOpen(true); if (!document.hidden) markAlive(); });
  }
  let capMs = 0;                   // time on screen at the cap this visit (lifts it by one for the next)

  // Phones and tablets: the rung that switches the sun's shadow on is climbed to only where nobody is watching the
  // road (hooks.calm(): the garage, GETTING READY after the car was put somewhere). Since 28 Nov 2026 a phone seen
  // for the first time starts on the 4th rung and climbs one in 30 s, so every able phone met the shadow rung a
  // minute into its first drive: a friend's iPhone 15 Pro Max, 29 Nov, "quite a lot of stutters", 34 hitches in 65 s
  // of driving, the longest 727 ms, read on the rung with shadows it had just reached. The switch gives nearly
  // every surface in sight a new shader program (79 at the lap's start), and an iPhone waits for each one where it
  // is first used: one after another ahead of the switch (see setShadows), every one of them a frame late.
  // Computers too since 22 Dec 2026 (the players' own figures of 19 to 22 Dec, /stats: of the freezes of 1 s and more on
  // computers half came at the two levels the shadow goes on and off between, in every city; a computer whose browser builds
  // its programs one after another stood still for seconds). A shadow that only rests (`rest` below) comes back at any time.
  const gate = hooks.calm ? (next, at) => resting || !(levels[next].shadow > 0 && !(levels[at].shadow > 0)) || !!hooks.calm() : null;
  const brisk = !!opts.phone && !!(opts.android ?? (typeof navigator !== 'undefined' && /Android/.test(navigator.userAgent || '')));
  let spare = false;               // a phone that tires (src/cool.js): no rung is climbed any more this visit
  // (a computer: what the rungs' own settings say of their weight, and which take sharpness alone; `careful`: a small graphics chip)
  const plainer = (i) => i > 0 && ['shadow', 'trees', 'load', 'far', 'fx'].every((k) => levels[i][k] === levels[i - 1][k]);
  const govBy = { levels: levels.length, top: cap, sharp, slow: !!opts.phone, brisk, gate, rest: () => spare,
    ...(opts.phone ? null : { cost: levels.map(rungCost), thin: plainer, early: opts.careful ? 0.72 : 0.9 }) };
  let gov = createGovernor({ ...govBy, start });
  let outside = 0;                 // the pictures a second the browser hands out at most (heldTo below; 0: the screen's own)
  // the readout: averages, plus the frames that came more than half again later than the screen's
  // rate in the last two seconds (stutter the average hides) and the longest of them
  const meter = { frame: 16.7, js: 0, late: 0, worst: 0 };
  let win = [], winMs = 0;
  let current = -1, stableMs = 0, savedLevel = start, heldBest = -1, eagerMs = 0, listeners = [];
  // How the level picked by hand (HIGH, MEDIUM, LOW) has run while driving: the seconds of the governor's verdicts in which
  // the frames kept up and the card had room, at that level, and the card hitches where it cannot be timed. Two slow
  // windows in a row (as the governor steps down on) or three card hitches within 20 s start it again. AUTO picked after
  // PROOF_MS of it starts on that level (see `proven` in createGovernor), not on the level AUTO last held: a device AUTO
  // had kept low for a spell (a hot corner, another tab, a battery saver since gone) went straight back down to it.
  const PROOF_MS = 20000;
  const proof = { level: -1, ms: 0, badRun: 0, rough: [] };
  const prove = (ok, clock) => {
    if (proof.level !== current) { proof.level = current; proof.ms = 0; proof.badRun = 0; proof.rough = []; }
    if (ok) { proof.badRun = 0; proof.ms += clock; } else if (++proof.badRun >= 2) proof.ms = 0;
  };
  let warmFor = null, booted = false;              // the shadow setting being prepared in the background, if any
  let warmMs = 0;                                  // and for how long it has been (ms of frames)
  let flipMs = 0;                                  // ms of frames left in which the switch just made still settles

  // Turning the sun's shadow on or off changes the shader of nearly every material, and building them
  // all at once stalls the game for a moment (half a second on a phone). So the shaders for the new
  // setting are compiled first, in the background where the browser can (KHR_parallel_shader_compile),
  // and the switch is made once they are ready.
  const flip = (want) => { const { renderer, sun } = hooks; renderer.shadowMap.enabled = want; sun.castShadow = want; renderer.shadowMap.needsUpdate = true; };
  // And off it goes without any program at all (22 Dec 2026): a page that has the sun's shadow in its programs keeps them, and
  // under the rung that has it the shadow RESTS: its pass is not drawn, its strength is 0, and three's own shadow lines
  // leave at once on that (`shadowIntensity` in src/main.js: a uniform, so the card skips the reads), as do the lines of
  // our own that read the shadow's picture (`rests`, asked in src/main.js). The way down was the worse half of the switch:
  // it comes to a computer or a phone that is already too slow, out on the road, and was 86 new programs in one frame
  // at Rapla's start (tools/shadow-rest-test.mjs). The next visit starts on the lower rung, without the shadow's lines.
  let resting = false;
  function rest(on) {
    if (resting === on) return;
    const { renderer, sun } = hooks;
    resting = on; sun.shadow.intensity = on ? 0 : 1;
    renderer.shadowMap.autoUpdate = !on; renderer.shadowMap.needsUpdate = !on;
  }
  function setShadows(want) {
    const { renderer, sun, scene, camera } = hooks;
    if (!scene || !camera || !booted || !renderer.compileAsync) { flip(want); return; }
    if (warmFor === want) return;
    warmFor = want; warmMs = 0;
    const was = renderer.shadowMap.enabled;
    // Compiling for the other setting leaves every material on its new program. Those the sun lights go back to the
    // one in use at their next drawing (the lights are seen to have changed back); the unlit ones (signs, glass,
    // lamps, the sky) stayed on the new one, whose first use then came in the next picture, all of them in one frame
    // (15 at the lap's start: a stop of 0.6 s where each takes 40 ms). So they are put back on the program they had.
    const unlit = [];
    try {
      scene.traverse((o) => {
        if (!o.material) return;
        for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
          const mp = m && renderer.properties.get(m);
          if (mp && mp.currentProgram && !mp.needsLights) unlit.push(mp, mp.currentProgram);
        }
      });
    } catch { unlit.length = 0; }
    let ready;
    onePassOf(scene);                        // (see-through sheets in one go first: the program built is the one drawn)
    let shade = [];
    // (with the sun's shadow coming on: the shadow pass's own programs too, hooks.shadows: src/warm.js shadowPrograms)
    try { renderer.shadowMap.enabled = want; sun.castShadow = want; ready = renderer.compileAsync(scene, camera); if (want && hooks.shadows) shade = hooks.shadows([scene]); }
    catch { ready = Promise.resolve(); }
    finally {
      renderer.shadowMap.enabled = was; sun.castShadow = was;
      for (let i = 0; i < unlit.length; i += 2) if (unlit[i].currentProgram !== unlit[i + 1]) { unlit[i].currentProgram = unlit[i + 1]; unlit[i].uniformsList = null; }
    }
    // (then the new programs' first use, a program a frame, before the switch: on an iPhone compiling only
    // asks for them, and the wait for all of them came in the first frame with the new setting; see firstUse
    // in src/warm.js)
    ready.catch(() => {}).then(() => (warmFor === want && hooks.firstUse ? hooks.firstUse(scene) : null)).catch(() => {})
      .then(() => (warmFor === want && hooks.firstUse && shade.length ? hooks.firstUse(new Set(shade)) : null)).catch(() => {}).then(() => {
      if (warmFor !== want) return;
      warmFor = null;
      // (the first pictures with the sun's shadow build the shadow pass's own programs and the shadow map: a
      // second in which the switch still counts as going on, GETTING READY with it)
      if ((levels[current].shadow > 0) === want && renderer.shadowMap.enabled !== want) { flip(want); flipMs = 1000; }
    });
  }

  function apply(i) {
    const l = levels[i], { renderer, sun, quality } = hooks;
    if (i === current) return;
    current = i;
    if (typeof document === 'undefined' || !document.hidden) markAlive();
    // (the canvas itself may be sharper than the frame drawn, stretched by the picture's finish: src/look.js)
    const dpr = hooks.canvasDpr ? hooks.canvasDpr(l.dpr) : l.dpr;
    if (renderer.getPixelRatio() !== dpr) renderer.setPixelRatio(dpr);
    const want = l.shadow > 0;
    if (want && sun.shadow.mapSize.x !== l.shadow) {
      sun.shadow.mapSize.set(l.shadow, l.shadow);
      if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
    }
    if (renderer.shadowMap.enabled && booted && REST) rest(!want);
    else if (renderer.shadowMap.enabled !== want) setShadows(want);
    hooks.setTrees(l.trees);
    hooks.setFar?.(l.far);
    quality.loadRadius = l.load;
    for (const f of listeners) f();
  }

  // (a level picked by hand: the governor watches the frames at that level, never climbing past it nor leaving it for being
  // a sharpest rung, so its verdicts are about the level in use and lose no windows to rungs it would try; see `proof`)
  const watchFixed = (m) => createGovernor({ levels: levels.length, start: fixed[m], top: fixed[m], sharp, slow: !!opts.phone, brisk, proven: fixed[m], pin: true });
  if (fixed[mode] != null) gov = watchFixed(mode);
  // The level the next visit starts on. The highest that held 30 s raises it at once. A level kept lower for two minutes
  // lowers it only when the visit before was held low too (Martin, 19 Dec 2026, "Do 1 to 4" of a review of what lowers
  // AUTO: one slow spell, a heavy place or another tab, made every later visit start low), and then to the higher of the
  // two visits' levels; a visit that holds the saved level forgets the slow one before it.
  let slowNoted = false;
  const saveLevel = (level, extra = null) => store(AUTOKEY, JSON.stringify({ ladder: ladderId, level, ...(opts.plain ? { plain: 1 } : null), ...extra }));      // (plain: held on the lighter page, heldBefore in src/city.js)
  function keepLevel() {
    if (fresh && heldBest >= 0) { fresh = false; savedLevel = heldBest; saveLevel(heldBest); return; }
    if (heldBest > savedLevel) { savedLevel = heldBest; slowRec = { slow: 0, low: -1 }; slowNoted = true; saveLevel(heldBest); return; }
    if (slowRec.slow > 0 && heldBest >= savedLevel && !slowNoted) { slowRec = { slow: 0, low: -1 }; slowNoted = true; saveLevel(savedLevel); return; }
    if (!(stableMs > 120000 && current < savedLevel) || slowNoted) return;
    slowNoted = true;
    if (slowRec.slow >= 1) { savedLevel = Math.max(current, slowRec.low); slowRec = { slow: 0, low: -1 }; saveLevel(savedLevel); }
    else { slowRec = { slow: 1, low: current }; saveLevel(savedLevel, slowRec); }
  }
  const levelFor = (m) => (m === 'auto' ? gov.level : m === 'locked' ? -1 : fixed[m]);
  if (mode !== 'locked') apply(mode === 'auto' && auto ? gov.level : mode === 'auto' ? top : fixed[mode]);
  booted = true;

  return {
    levels, get level() { return current; }, get mode() { return mode; }, get fps() { return gov.fps; }, meter,
    get auto() { return mode === 'auto' && auto; }, get cap() { return cap < top ? cap : null; }, crashed, death, gaveWay,
    get capped() { return mode === 'auto' && auto ? gov.capped : 0; },
    // the shaders of another shadow setting are being made ready (see setShadows); and: the rung with shadows is
    // waiting for a moment when nobody watches the road (see `gate`)
    get switching() { return warmFor !== null || flipMs > 0; },
    // the sun's shadow is in the programs but not drawn nor read (see `rest`): a reader of its picture asks this as well
    get rests() { return resting; },
    get eager() { return mode === 'auto' && auto && gov.eager; },
    onChange(f) { listeners.push(f); },
    // pause judging for s seconds (coming back to the tab, a jump across the map)
    hold(s) { gov.hold(s); },
    // this tab stands aside for another one (src/onetab.js), or plays again
    setAside(b) {
      aside = !!b;
      if (aside) markGone(); else if (typeof document === 'undefined' || !document.hidden) markAlive();
    },
    recheck() { gov.recheck(); },
    // the browser hands out this many pictures a second at most, to save the battery (src/saver.js; 0: no more): the level neither
    // sinks for it nor counts it as slow
    heldTo(f) { if (f === outside) return; outside = f; gov.heldTo(f); },
    // the governor's last verdict: the frames came slowly, or the card was at its limit
    get slow() { return gov.bad; },
    // a computer's first visit, on AUTO, that has held no level yet; seed(level): begin on this one instead (the start weighed on
    // the card behind the loading bar, src/startweigh.js), true when that is another level
    get fresh() { return fresh && heldBest < 0 && mode === 'auto' && auto; },
    seed(level) {
      const to = Math.max(0, Math.min(cap, level));
      if (!(fresh && heldBest < 0 && mode === 'auto' && auto) || to === current) return false;
      savedLevel = to;
      gov = createGovernor({ ...govBy, start: to });
      if (outside) gov.heldTo(outside);
      apply(gov.level); stableMs = 0;
      return true;
    },
    get spare() { return spare; }, set spare(v) { spare = !!v; },
    // ms: the frame's length; jsMs: how much of it the game's own code took (the rest is the
    // browser and the graphics card), kept as a running average for the readout
    // k: the frames are held to a steady rate, k times the refreshes the screen and the level would give them (src/pace.js):
    // the governor judges them as at that faster rate, and climbs no rung meanwhile
    // held: the frame is drawn less sharp for the card's sake (src/dynres.js): no rung is climbed meanwhile either
    // base: the refreshes the screen and the level give each picture before any steady rate (src/highpace.js on HIGH)
    frame(ms, jsMs = 0, gpuMs = null, k = 1, held = false, hz = 0, base = 0) {
      if (ms > 0 && ms < 1000) {
        meter.frame += (ms - meter.frame) * 0.05; meter.js += (jsMs - meter.js) * 0.05;
        onScreenMs += ms;
        // (an iPhone's every second for its first two minutes, where most of its pages die: what was going on just then, src/stats.js)
        if ((clueMs += ms) >= (opts.clue && onScreenMs < 120000 ? 1000 : 10000) && (typeof document === 'undefined' || !document.hidden)) { clueMs = 0; markAlive(); }
        win.push(ms); winMs += ms;
        if (winMs >= 2000) {
          const s = win.slice().sort((a, b) => a - b), base = s[s.length >> 2];
          meter.late = win.filter((x) => x > base * 1.5).length;
          meter.worst = s[s.length - 1];
          win = []; winMs = 0;
        }
      }
      const gms = k > 1 ? ms / k : ms, ggpu = k > 1 && gpuMs != null ? gpuMs / k : gpuMs;
      if (mode !== 'auto' || !auto) {   // (still measures, for the readout, and for how the level picked runs: see `proof`)
        if (mode === 'locked') return null;
        const w = gov.windows;
        gov.feed(gms, ggpu, k > 1 || held, k, hz, base);
        if (gov.windows !== w && warmFor === null && flipMs <= 0) prove(!gov.bad, 2000);
        if (flipMs > 0) flipMs -= Math.min(ms, 100);
        return null;
      }
      // (the frames in which a shadow setting's shaders are made ready are not a frame rate to judge: the rung
      // just climbed to was taken for a slow one, two rungs down and barred for a minute; 30 s at most)
      if (warmFor !== null && (warmMs += ms) < 30000) gov.hold(2.5);
      if (flipMs > 0) flipMs -= Math.min(ms, 100);
      let ch = gov.feed(gms, ggpu, k > 1 || held, k, hz, 0, k > 1 ? jsMs / k : jsMs);
      if (!ch && gate && gov.eager && hooks.calm()) ch = gov.take();
      if (ch) { apply(ch.to); stableMs = 0; return ch; }
      stableMs += ms;
      if (cap < top && current === cap && ms < 1000 && (capMs += ms) > 600000) {
        capMs = -Infinity;           // once per visit
        store(CAPKEY, JSON.stringify({ ladder: ladderId, level: cap + 1, v: CAP_V }));
      }
      if (stableMs > 30000 && current > heldBest) heldBest = current;
      // (a computer that had room for the rung with the shadow for half a minute and met no moment to take it: the next
      // visit starts on it, its programs made behind the loading bar)
      if (!opts.phone && gov.eager && (eagerMs += ms) > 30000) heldBest = Math.max(heldBest, Math.min(cap, current + 1));
      keepLevel();
      return null;
    },
    // a hitch while driving that the page did not cause (src/hitches.js 'card'); gpuMs: the card's time when it can be
    // timed, and then the frame rate's verdicts already see the card. Returns the change, if any.
    rough(gpuMs = null) {
      if (gpuMs != null || warmFor !== null || flipMs > 0) return null;
      if (mode !== 'auto' || !auto) {
        // (a level picked by hand: card hitches where the card cannot be timed count against its proof, as they would
        // take AUTO's rung down)
        if (mode === 'locked') return null;
        const t = onScreenMs;
        proof.rough.push(t);
        while (proof.rough.length && t - proof.rough[0] > ROUGH_SPAN) proof.rough.shift();
        if (proof.rough.length >= ROUGH_N) { proof.rough = []; proof.ms = 0; }
        return null;
      }
      const ch = gov.rough();
      if (ch) { apply(ch.to); stableMs = 0; }
      return ch;
    },
    // (src/pace.js) a level less, the sun's shadow kept, so that an Android phone keeps 40 a second: true when there was one to give
    lighter() {
      if (mode !== 'auto' || !auto || !brisk || warmFor !== null || flipMs > 0) return false;
      const ch = gov.lighter(Math.max(0, levels.findIndex((l) => l.shadow > 0)));
      if (ch) { apply(ch.to); stableMs = 0; }
      return !!ch;
    },
    // seconds the level picked by hand has run well (for the readout and the tests)
    get proof() { return mode !== 'auto' && proof.level === current ? Math.round(proof.ms / 1000) : 0; },
    setMode(m) {
      if (!MODES.includes(m) || mode === 'locked') return;
      const was = mode;
      mode = m;
      store(KEY, m);
      if (m === 'auto') {
        const proven = was !== 'auto' && proof.level === current && proof.ms >= PROOF_MS ? Math.min(current, cap) : -1;
        gov = createGovernor({ ...govBy, start: Math.max(heldBest, savedLevel), proven });
        if (outside) gov.heldTo(outside);
        // (and the level it proved is the one the next visit starts on, as one AUTO held itself)
        if (proven > savedLevel) { savedLevel = proven; heldBest = Math.max(heldBest, proven); slowRec = { slow: 0, low: -1 }; saveLevel(proven); }
      }
      else gov = watchFixed(m);
      proof.level = -1;
      apply(m === 'auto' ? (auto ? gov.level : top) : levelFor(m));
    },
  };
}
