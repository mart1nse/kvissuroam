// Frames the graphics card had no time for.
//
// Martin, 15 Dec 2026, his Mac at GRAPHICS HIGH in Rapla, a screen recording with the options window open: "when
// coming to the computer, refreshing the page and starting new laps, there are some stutters during the first lap
// or so ... once I have driven a bit then it is fine and even the next refresh it is fine". Counted frame by frame
// in the recording: the screen showed a frame twice 257 times in 92 s, each time for one refresh more and never
// longer, in bursts where every other frame was shown twice, while the options window beside it read "late frames
// 0/2 s, longest 18 ms" all the way, graphics card 12.1 to 16.7 of 16.7 ms.
//
// So the page handed every frame over on time and the card finished some of them after the screen's refresh. The
// hitch account (src/hitches.js) only knows when the page was asked for a frame, and the card's time in the
// options window is an average: neither sees a frame that took the card 17 ms among frames of 14. This keeps the
// card's time of every frame where the browser lets it be measured (the card timer of src/quality.js), with what
// that frame did besides the picture itself:
//   - what of the car's look round it did (src/reflect.js: a look, a look turned to light, or some of the blurred levels, one of
//     them a frame; the burst at 0:42 of the recording had one repeat every six frames exactly, as many as a round had then),
//   - whether it sent a picture or a piece of a model to the card,
//   - whether it drew something for the first time (a new program or picture inside the drawing),
// and counts by the minute of driving since the page started, so "the first lap" and "once I have driven a bit" can
// be told apart on the device they happen on. Nothing here changes what is drawn.
//
// `what` of a frame: bits 0 to 2 what it did of the look round (0 nothing, 1 a look, 2 a look's face written, 3 blurred levels), SENT, FIRST, SHADOW (the sun's
// kept shadow drawn whole again in it: src/shadowcache.js, every half second or a step of its box; 20 Dec 2026, an
// outside review: the one heavy thing the line did not name), WATER (the water's true mirror drawn in it).
export const SENT = 8, FIRST = 16, SHADOW = 32, WATER = 64;
// (not a frame at all but one of the views a first visit's start is weighed by, src/startweigh.js, its number over START)
export const START = 128;
// (for the account of hitches alone, src/hitches.js, never noted here: the frame's sharpness changed, the graphics level did)
export const SIZE = 256, LEVEL = 512;
const N = 600;                  // frames kept: ten seconds on a 60 Hz screen
const LIMIT = 0.94;             // of a refresh: the rest is the browser's own, putting the page on the screen
const MINUTES = 30;

export function createCardFrames() {
  const ms = new Float32Array(N), what = new Uint8Array(N), late = new Uint8Array(N);
  let at = 0, have = 0, clock = 0;
  const minutes = [];           // by minute of driving: [frames, at the limit, sum of ms]
  const sum = new Float64Array(8), cnt = new Float64Array(8);   // by what the frame did of the look round (0: nothing)
  const out = {
    // t: the card's ms for a frame; w: what the frame did; refresh: the screen's ms a frame; driving: counted or not
    note(t, w, refresh, driving) {
      if (!(t > 0) || !(t < 1000) || !(refresh > 0) || !driving) return;
      const l = t > refresh * LIMIT ? 1 : 0;
      ms[at] = t; what[at] = w; late[at] = l;
      at = (at + 1) % N; if (have < N) have++;
      const k = Math.min(MINUTES - 1, Math.floor(clock / 60000));
      const m = minutes[k] || (minutes[k] = [0, 0, 0]);
      m[0]++; m[1] += l; m[2] += t;
      clock += refresh;
    },
    // the frames kept: how many, how many at the limit and what those did, the card's mean by what a frame did of the look round
    get last() {
      sum.fill(0); cnt.fill(0);
      let n = 0, sent = 0, first = 0, most = 0, total = 0, shadow = 0, water = 0, shN = 0, shMs = 0, wN = 0, wMs = 0;
      for (let i = 0; i < have; i++) {
        const s = what[i] & 7;
        sum[s] += ms[i]; cnt[s]++; total += ms[i];
        if (what[i] & SHADOW) { shN++; shMs += ms[i]; }
        if (what[i] & WATER) { wN++; wMs += ms[i]; }
        if (ms[i] > most) most = ms[i];
        if (!late[i]) continue;
        n++;
        if (what[i] & SENT) sent++;
        if (what[i] & FIRST) first++;
        if (what[i] & SHADOW) shadow++;
        if (what[i] & WATER) water++;
      }
      const steps = [];
      for (let s = 0; s < 4; s++) steps.push(cnt[s] ? +(sum[s] / cnt[s]).toFixed(2) : null);
      return { frames: have, late: n, sent, first, shadow, water, mean: have ? +(total / have).toFixed(2) : 0, most: +most.toFixed(1), steps,
        shadowMs: shN ? +(shMs / shN).toFixed(2) : null, waterMs: wN ? +(wMs / wN).toFixed(2) : null };
    },
    // by minute of driving since the page started: [frames, at the limit, the card's mean ms]
    get minutes() { return minutes.map((m) => [m[0], m[1], +(m[2] / m[0]).toFixed(2)]); },
    // one line for the options window ('' while nothing is measured)
    get line() {
      if (have < 60) return '';
      const a = out.last;
      const round = a.steps[1] != null && a.steps[2] != null ? `, with the car's mirror ${['none', 'a look', 'a look written', 'blurred levels'].map((n, i) => (a.steps[i] == null ? '' : `${n} ${a.steps[i].toFixed(1)}`)).filter(Boolean).join(', ')} ms` : '';
      const did = a.late ? ` (${[a.sent ? `${a.sent} sending` : '', a.first ? `${a.first} a first drawing` : '', a.shadow ? `${a.shadow} the shadow drawn whole` : '', a.water ? `${a.water} the water's mirror` : ''].filter(Boolean).join(', ') || 'plain frames'})` : '';
      const heavy = [a.shadowMs != null ? `the shadow drawn whole ${a.shadowMs.toFixed(1)} ms` : '', a.waterMs != null ? `the water's mirror ${a.waterMs.toFixed(1)} ms` : ''].filter(Boolean).join(', ');
      const mins = out.minutes;
      const shown = mins.length > 6 ? [...mins.slice(0, 4), null, ...mins.slice(-2)] : mins;
      const by = shown.map((m) => (m ? `${m[2].toFixed(1)}/${m[1]}` : '…')).join(', ');
      return `card at its limit in ${a.late} of the last ${a.frames} frames${did}, most ${a.most} ms${round}${heavy ? `, ${heavy}` : ''} · by minute of driving, ms/frames at the limit: ${by}`;
    },
  };
  return out;
}
