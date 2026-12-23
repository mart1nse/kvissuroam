// A phone that has been seen to tire is eased before it does (Martin, 23 Dec 2026, his pick of ten ideas: "Settle a phone on a
// steady frame rate before it heats up and slows down"). A phone's processor and card run at full speed only until they are
// warm: some minutes into a drive the same frames take half as long again, and AUTO, which climbs for as long as there is
// room, has by then taken all of it. No browser says how warm a phone is, so it is read off what happens: a phone that kept
// its rate for a minute and a half and after two and a half minutes of driving misses it for most of 40 s, or keeps it only by
// what the sharpness's steps give up, with no change of graphics level to blame, has tired. When that was is kept in the browser (`kvissuroam.tired`: seconds driven; under 0
// when one visit alone has said so, as a heavy street reads the same), and once two visits have said it the phone is eased at
// six tenths of that time, before it is warm:
//  - ease 1: the frame a tenth less sharp in width (a fifth fewer pixels for the card), no graphics level climbed any more,
//    and on a screen of 100 Hz and more the steady frame rate (src/pace.js) steps in after two missing windows, not five (a
//    60 Hz screen's next even rate is 30, which is felt more than a frame less sharp, so there it steps in as late as ever);
//  - ease 2, for a phone that tires all the same: 85 %, and on a screen of 100 Hz and more a steady 40 at once.
// It is eased in the visit it is seen in too. A visit that goes on half as long again without tiring forgets a time one
// visit had said, and moves one that two had later by a quarter (past half an hour it is forgotten). A phone that never
// tires is never eased.
// Pure logic: tools/cool-test.mjs drives it with a phone that warms up.
const KEY = 'kvissuroam.tired';
const WIN = 5;                  // s of frames a window
const FIT = 18, BAD = 6, OF = 8;       // clean windows before it can tire; missing ones of the last so many that say it has
const EARLY = 150;              // s driven before it can tire
const AHEAD = 0.6, FORGET = 1800;

export function createCool({ saved = undefined, store = true } = {}) {
  const read = () => { try { return +localStorage.getItem(KEY) || 0; } catch { return 0; } };
  const keep = (v) => { known = v; if (store) try { if (v) localStorage.setItem(KEY, String(Math.round(v))); else localStorage.removeItem(KEY); } catch { /* private mode */ } };
  let known = saved ?? (store ? read() : 0);
  if (!(Math.abs(known) >= 60 && Math.abs(known) <= FORGET)) known = 0;
  const before = known;         // what earlier visits said
  let t = 0, w = 0, n = 0, late = 0, clean = 0, ease = 0, last = 0, longer = false, times = 0;
  return {
    get ease() { return ease; }, get known() { return known; }, get driven() { return t; }, get times() { return times; },
    // the most the frame may be of its full sharpness
    get sharp() { return ease === 0 ? 1 : ease === 1 ? 0.9 : 0.85; },
    // ms: a drawn frame's length; longest: the longest it is meant to stay on the screen (its refreshes); judged: driving,
    // nothing special; moved: the graphics level changed; given: the sharpness's steps (src/dynres.js) or the steady rate
    // have taken something off already, which is how a phone tires with the frames still on time. True when the ease changed.
    frame(ms, longest, judged, moved = false, given = false) {
      if (moved) { w = n = late = 0; last = 0; }
      if (!judged || !(ms > 0) || ms > 1000) return false;
      t += ms / 1000; w += ms / 1000; n++;
      if (ms > longest * 1.45) late++;
      const was = ease;
      if (before > 0 && ease === 0 && t >= known * AHEAD) ease = 1;
      if (w >= WIN) {
        const bad = given || late >= n * 0.1;
        w = n = late = 0;
        if (!bad) clean++;
        last = (last << 1 | (bad ? 1 : 0)) & (1 << OF) - 1;
        let b = 0; for (let i = last; i; i &= i - 1) b++;
        if (b >= BAD && clean >= FIT && t >= EARLY && ease < 2) {
          if (!times) keep((before ? 1 : -1) * Math.max(60, Math.min(FORGET, before > 0 && ease ? before * 0.75 : before ? Math.min(Math.abs(before), t) : t)));
          ease++; times++; last = 0;
        } else if (before && !longer && !times && t > Math.abs(before) * 1.5) { longer = true; keep(before < 0 || before * 1.25 > FORGET ? 0 : before * 1.25); }
      }
      return ease !== was;
    },
  };
}
