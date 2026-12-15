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
//   - which step of the car's look round it was (src/reflect.js: five looks and a step of writing them down, six
//     frames a round; the burst at 0:42 of the recording had one repeat every six frames exactly),
//   - whether it sent a picture or a piece of a model to the card,
//   - whether it drew something for the first time (a new program or picture inside the drawing),
// and counts by the minute of driving since the page started, so "the first lap" and "once I have driven a bit" can
// be told apart on the device they happen on. Nothing here changes what is drawn.
//
// `what` of a frame: bits 0 to 2 the look round's step done in it plus one (0: none), SENT, FIRST.
export const SENT = 8, FIRST = 16;
const N = 600;                  // frames kept: ten seconds on a 60 Hz screen
const LIMIT = 0.94;             // of a refresh: the rest is the browser's own, putting the page on the screen
const MINUTES = 30;

export function createCardFrames() {
  const ms = new Float32Array(N), what = new Uint8Array(N), late = new Uint8Array(N);
  let at = 0, have = 0, clock = 0;
  const minutes = [];           // by minute of driving: [frames, at the limit, sum of ms]
  const sum = new Float64Array(7), cnt = new Float64Array(7);   // by the look round's step (0: no step)
  // and the fences (src/quality.js): at which beginning after it a frame was found finished, the last N while driving
  const age = new Uint8Array(N), ageWhat = new Uint8Array(N);
  let ageAt = 0, ageHave = 0;
  const out = {
    // n: the frame was found finished at the nth frame's beginning after it (1: the next); w: what the frame did
    done(n, w, driving) {
      if (!driving) return;
      age[ageAt] = Math.min(255, n); ageWhat[ageAt] = w;
      ageAt = (ageAt + 1) % N; if (ageHave < N) ageHave++;
    },
    // of the frames kept: how many were finished by the next frame's beginning, one later, later still; and by the
    // look round's step (0: none) the share found finished later than most frames are
    get finished() {
      const by = [0, 0, 0], late = new Array(7).fill(0), cnt = new Array(7).fill(0);
      for (let i = 0; i < ageHave; i++) by[Math.min(2, age[i] - 1)]++;
      const usual = by[0] >= by[1] ? 1 : 2;
      for (let i = 0; i < ageHave; i++) { const s = ageWhat[i] & 7; cnt[s]++; if (age[i] > usual) late[s]++; }
      return { frames: ageHave, by, usual, late: late.map((v, s) => (cnt[s] ? Math.round(100 * v / cnt[s]) : null)) };
    },
    get finishedLine() {
      if (ageHave < 60) return '';
      const f = out.finished;
      const round = f.late.slice(1).every((v) => v != null) ? `; later than usual, % of the mirror's six frames ${f.late.slice(1).join(' ')}, of frames without ${f.late[0] ?? 0}` : '';
      return `of the last ${f.frames} frames the card had finished ${f.by[0]} by the next frame, ${f.by[1]} a frame later, ${f.by[2]} later still${round}`;
    },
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
    // the frames kept: how many, how many at the limit and what those did, the card's mean by the look round's step
    get last() {
      sum.fill(0); cnt.fill(0);
      let n = 0, sent = 0, first = 0, most = 0, total = 0;
      for (let i = 0; i < have; i++) {
        const s = what[i] & 7;
        sum[s] += ms[i]; cnt[s]++; total += ms[i];
        if (ms[i] > most) most = ms[i];
        if (!late[i]) continue;
        n++;
        if (what[i] & SENT) sent++;
        if (what[i] & FIRST) first++;
      }
      const steps = [];
      for (let s = 0; s < 7; s++) steps.push(cnt[s] ? +(sum[s] / cnt[s]).toFixed(2) : null);
      return { frames: have, late: n, sent, first, mean: have ? +(total / have).toFixed(2) : 0, most: +most.toFixed(1), steps };
    },
    // by minute of driving since the page started: [frames, at the limit, the card's mean ms]
    get minutes() { return minutes.map((m) => [m[0], m[1], +(m[2] / m[0]).toFixed(2)]); },
    // one line for the options window ('' while nothing is measured)
    get line() {
      if (have < 60) return '';
      const a = out.last;
      const round = a.steps.slice(1).every((v) => v != null) ? `, the mirror's six frames ${a.steps.slice(1).map((v) => v.toFixed(1)).join(' ')} ms` : '';
      const did = a.late ? ` (${[a.sent ? `${a.sent} sending` : '', a.first ? `${a.first} a first drawing` : ''].filter(Boolean).join(', ') || 'plain frames'})` : '';
      const mins = out.minutes;
      const shown = mins.length > 6 ? [...mins.slice(0, 4), null, ...mins.slice(-2)] : mins;
      const by = shown.map((m) => (m ? `${m[2].toFixed(1)}/${m[1]}` : '…')).join(', ');
      return `card at its limit in ${a.late} of the last ${a.frames} frames${did}, most ${a.most} ms${round} · by minute of driving, ms/frames at the limit: ${by}`;
    },
  };
  return out;
}
