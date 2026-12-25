// A theme: a style of the sky (styles.js) that wears a look of its own as well, the few values of the picture, the light and the
// ground that belong to it (`look` in its line there, by the names src/main.js's lookGet and lookPut know them). Riga's five (Martin,
// 25 Dec 2026: "Let's try all? Add a new slide for easier flicking between the new ones").
//
// The page's own value of whatever a theme takes hold of is kept, and comes back with the next style that says nothing of it; so a
// theme changes nothing for good, and a value set by hand (a slider, ?set=) stands until the next style that names it. They go from
// one to the next with the sky, over its second and a half: numbers alone, no program, picture or drawing more.
import { EASE, STYLES } from './styles.js';

// (changed in one go half way: the sun's height drops the picture of the crowns the rays and the shade are read from, src/rays/canopy.js)
const WHOLE = new Set(['sunh']);

// get(name), put(name, value): the page's look; one that it does not have reads undefined and is left alone
export function createThemeLook(get, put) {
  const kept = new Map(), moves = [];       // the page's own values; [name, from, to, a list to write into or null, whether the page has it again at the end]
  let k = 1, mine = false;
  const copy = (v) => (Array.isArray(v) ? v.slice() : v);
  const write = (name, v) => { mine = true; try { put(name, v); } finally { mine = false; } };
  const done = () => { for (const m of moves) if (m[4]) kept.delete(m[0]); moves.length = 0; };
  function aim(name, to, back) {
    const from = copy(get(name));
    if (from === undefined || from === null) return;
    if (!back && !kept.has(name)) kept.set(name, copy(from));
    moves.push([name, from, copy(to), Array.isArray(to) ? to.slice() : null, back]);
  }
  const at = (e, was) => {
    for (const [name, a, b, list] of moves) {
      if (list) { for (let i = 0; i < b.length; i++) list[i] = a[i] + (b[i] - a[i]) * e; write(name, list); }
      else if (!WHOLE.has(name)) write(name, a + (b - a) * e);
      else if (was < 0.5 && e >= 0.5) write(name, b);
    }
  };
  return {
    // the look of style number `s`: soft with the sky's own change, else at once
    wear(s, soft) {
      const look = STYLES[s].look || {};
      moves.length = 0;
      for (const name of kept.keys()) if (!(name in look)) aim(name, kept.get(name), true);
      for (const name in look) aim(name, look[name], false);
      k = 0;
      if (!soft) { k = 1; at(1, 0); done(); }
    },
    // somebody sets a value by hand: it is let go of here
    hand(name) { if (!mine && moves.length) for (let i = moves.length - 1; i >= 0; i--) if (moves[i][0] === name) { if (moves[i][4]) kept.delete(name); moves.splice(i, 1); } },
    // once a frame, before the sky's own step
    step(dt) {
      if (k >= 1) return;
      const was = k * k * (3 - 2 * k);
      k = Math.min(1, k + dt / EASE);
      at(k * k * (3 - 2 * k), was);
      if (k >= 1) done();
    },
  };
}
