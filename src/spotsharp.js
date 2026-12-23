// Where a place makes frames late, the frame is drawn a little less sharp just before it the next time round (Martin, 23 Dec
// 2026, his pick of ten ideas: "Let the game learn on your first lap where frames run late, then lower the sharpness slightly
// just before that spot on the next lap"). The sharpness's own steps (src/dynres.js) answer late frames a second or two after
// they begin, which on a lap is behind the bend that made them, and are given back before the bend comes again: every lap paid
// for it anew. Here each 40 m of ground driven keeps how many of its frames came late, and which 40 m came after it, so any
// road driven twice the same way is known: a lap of any track, a stage, a street.
//
// A spot with a fifth of its frames late is drawn a tenth to a seventh less sharp the next time, from some two seconds
// before it until past it. That is judged as every step here is: a clean pass keeps it, three clean ones try a step back up, and
// a spot that is as late at the lower sharpness is given its sharpness back and never touched again.
// Nothing here draws or measures: frame() is told each frame and answers with the sharpness to stay under, 1 for none.
const CELL = 40;                // m of ground a spot is
const ROOM = 1500;              // spots kept: 60 km of road
const LOW = 0.75;               // never less sharp than this for a spot
const MANY = 0.2, SOME = 0.05;  // shares of a pass's frames late: a spot to learn, and a clean pass
const LEAD = 2, REST = 4;       // s ahead the sharpness is lowered; s without such a spot ahead before it is given back

export function createSpotSharp({ on = true } = {}) {
  const at = new Map();         // cell -> its place in the lists
  const need = new Float64Array(ROOM).fill(1), was = new Float32Array(ROOM), tries = new Uint8Array(ROOM), clean = new Uint8Array(ROOM), shut = new Uint8Array(ROOM), up = new Uint8Array(ROOM);
  const next = new Int16Array(ROOM).fill(-1), dx = new Float32Array(ROOM), dz = new Float32Array(ROOM);
  let used = 0, cur = -1, key = 0, n = 0, late = 0, low = 1, free = 1, px = NaN, pz = NaN, ex = 0, ez = 0, cap = 1, spots = 0, held = false;

  // the pass over a spot is done: what it showed. `held`: the spot before it on this pass was late or known;
  // `free`: the sharpness while nothing was asked for from here
  function judge(i, held) {
    if (n < 12 || shut[i] === 1) return;
    const share = late / n;
    if (need[i] === 1) {
      if (share >= MANY && late >= 5) { need[i] = Math.max(LOW, low - (share > 0.5 ? 0.15 : 0.1)); was[i] = share; tries[i] = 1; clean[i] = 0; spots++; }
      // (on time, but after a late spot and at a sharpness the steps of src/dynres.js had taken down there: a long bend's
      // second half. It is held as sharp as it was, and finds out by the clean passes below whether it needs that)
      else if (held && free < 0.97 && shut[i] === 0) { need[i] = Math.max(LOW, free); was[i] = 1; tries[i] = 0; clean[i] = 0; spots++; }
      return;
    }
    if (low > need[i] + 0.02) return;          // (not drawn at what it asked for: driven into from the side)
    if (share <= SOME) {
      // (three clean passes: a step back up, until one is late again)
      if (shut[i] === 0 && low > need[i] - 0.02 && ++clean[i] >= 3) { clean[i] = 0; need[i] = Math.min(1, need[i] + 0.05); if (need[i] > 0.97) { need[i] = 1; spots--; } else up[i] = 1; }
      return;
    }
    if (share < MANY) return;
    clean[i] = 0;
    if (up[i] === 1) { up[i] = 0; shut[i] = 2; }                                  // (the step up was one too many: what it had, for good)
    else if (tries[i] >= 2 && share > was[i] * 0.67) { need[i] = 1; shut[i] = 1; spots--; return; }       // (its pixels are not what makes it late)
    tries[i]++; need[i] = Math.max(LOW, Math.min(need[i], low) - 0.05);
  }
  // the least sharpness asked for within m metres along the way that was driven last time
  function ahead(i, m) {
    let c = need[i];
    for (let d = CELL / 2, j = next[i]; j >= 0 && d < m; d += CELL, j = next[j]) if (need[j] < c) c = need[j];
    return c;
  }
  return {
    get cap() { return cap; },
    get spots() { return spots; },
    get on() { return on; }, set on(v) { on = !!v; if (!on) cap = 1; },
    // the load changed (another graphics level): what was learnt at the one before says nothing about it
    forget() { at.clear(); need.fill(1); shut.fill(0); up.fill(0); next.fill(-1); used = spots = 0; cur = -1; key = NaN; cap = 1; held = false; },
    // (x, z): the car; v: its speed, m/s; state: 1 a late frame, 0 one on time, -1 not to be judged; scale: what it was drawn at
    frame(x, z, v, state, scale) {
      if (!on) return 1;
      if (!((x - px) ** 2 + (z - pz) ** 2 < 900)) { cur = -1; key = NaN; cap = 1; held = false; ex = x; ez = z; }       // (put somewhere else)
      px = x; pz = z;
      const k = (Math.floor(x / CELL) + 4096) * 8192 + Math.floor(z / CELL) + 4096;
      if (k !== key) {
        const gx = x - ex, gz = z - ez, l = Math.sqrt(gx * gx + gz * gz);
        // (a corner of a square clipped is no spot of its own: the one before goes on)
        if (l < 12 && cur >= 0) { if (state >= 0) { n++; late += state; } return cap; }
        let i = at.get(k);
        if (i === undefined && used < ROOM) { i = used++; at.set(k, i); dx[i] = gx / (l || 1); dz[i] = gz / (l || 1); }
        if (i !== undefined && l > 1 && dx[i] * gx + dz[i] * gz < 0.3 * l) {
          // (driven another way than it was learnt: another picture. Learnt anew, unless it holds something)
          if (need[i] < 1 || shut[i]) i = undefined; else { dx[i] = gx / l; dz[i] = gz / l; next[i] = -1; }
        }
        if (cur >= 0) { judge(cur, held); held = need[cur] < 1; if (i !== undefined && i !== cur) next[cur] = i; }
        cur = i ?? -1; key = k; ex = x; ez = z; n = late = 0; low = free = 1;
      }
      if (state >= 0) { n++; late += state; if (scale < low) low = scale; if (cap === 1 && scale < free) free = scale; }
      if (cur < 0) return cap = 1;
      const soon = ahead(cur, Math.max(CELL, v * LEAD));
      // (the least of a row of spots for all of it, and given back only when nothing asks for it for a while: each change
      // makes the frame's pictures anew)
      cap = soon < 1 ? Math.min(cap, soon) : cap < 1 && ahead(cur, Math.max(CELL, v * REST)) < 1 ? cap : 1;
      return cap;
    },
  };
}
