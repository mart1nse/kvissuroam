// When a rallycross lap reminds its driver of the other tyres (Martin 10 Dec 2026: "make the tire icon pulsating ... if i am not using tarmac tires on
// tarmac and gravel tires on gravel", and after 2 s "a quick notification that disappears in 5s ... also the opposite"). Only the rule: what it shows is
// tyreNag's in src/main.js. `node tools/tyre-pill-test.mjs` drives the laps of every city with it.
//
// The wish follows the ground under the car: tarmac wants road tyres, gravel gravel tyres; grass, dirt and water keep the last one. A new wish holds 0.35 s
// first, so the blends and a wheel over a border do not flicker it. A track may leave one of the two unasked (`never`): the car is on that ground all the
// same, so the other one's wish ends there. (Until 29 Dec 2026 such ground counted as none at all, and Ahvenisto's long tarmac, with road tyres on, said
// "On gravel" all the way: Martin, "do they come up in the logical secitons when driving rallycross".) And the note waits until the car is on the ground
// it names: beside the gravel, on the grass, "On gravel" is not true.
const HOLD = 350, AFTER = 2000;

export function createTyreNag() {
  let ground = null, since = 0, nag = null, due = 0;
  // what: null, or the tyres wanted (the icon pulses); say: true in the one frame in which the note is due; gone: the wish has just changed
  const out = { nag: null, say: false, changed: false };
  return {
    // now: ms; on: a lap runs; surf: the class under the car (1 paved, 2 gravel); tyres: 'road' or 'gravel' as they are on; never: the tyres not asked for here
    step(now, on, surf, tyres, never = null) {
      const s = surf === 1 ? 'road' : surf === 2 ? 'gravel' : null;
      let moved = false;
      if (!on) { ground = null; since = 0; }
      else if (!ground || !s || s === ground) { ground ||= s; since = 0; }
      else if (!since) since = now;
      else if (now - since > HOLD) { ground = s; since = 0; moved = true; }
      const want = ground && ground !== tyres && ground !== never ? ground : null;
      out.changed = want !== nag;
      // (counted from the car reaching the new ground, the hold in it)
      if (out.changed) { nag = want; due = want ? now - (moved ? HOLD : 0) + AFTER : 0; }
      out.nag = nag;
      out.say = !!due && now >= due && s === nag;
      if (out.say) due = 0;
      return out;
    },
  };
}
