// A look of a place's own inside a city that has another (Biķernieki in Riga: src/world/riga/biklook.js): a sliders' line (?tune=1) worn by where
// the view is, blended from the page's own values into it over some way as one drives, at once after a jump, whose screen covers it.
// - Numbers alone, put through main.js's lookPut: no program, picture or drawing. A line may not switch anything on that has one of its own.
// - The page's own values are read as the view comes in and put back as it goes; what the two have alike is never touched.
// - It is worn over the skies named in `skies` (a style's name: the values that stay that sky's own, or null) alone: another theme is the same
//   everywhere, and has the page's own values back first.
// - A value somebody sets himself there (a slider, ?set=) is let go of: `free`. `again` takes all of them back.
const STEP = 1 / 200;                    // (a share this small is not seen; so a car that stands or crawls puts nothing)
const WHOLE = new Set(['sunh']);         // (changed in one go half way, as in src/sky/themes.js)

// get, put: the page's look by name; at(x, z): how much of the line, 0 to 1; sky, styles: src/sky/index.js's; leave: names not to touch;
// told(): it stands again after a change
export function createPlaceLook({ line, at, get, put, styles, skies, leave = null, told = null }) {
  const want = line.split(',').map((s) => s.split(':')).map(([k, v]) => [k, +v]).filter(([k]) => !leave?.has(k));
  const worn = new Map(Object.entries(skies).map(([name, keeps]) => [styles.list.findIndex((s) => s.name === name), keeps])), freed = new Set();
  let own = null, k = 0;                 // ([name, the page's own, the line's] while any of it is worn; how much of it is)
  const write = (to) => {
    const half = (k < 0.5) !== (to < 0.5);
    k = to;
    for (const [name, a, b] of own) if (!WHOLE.has(name)) put(name, k >= 1 ? b : k <= 0 ? a : a + (b - a) * k); else if (half) put(name, k < 0.5 ? a : b);
  };
  const off = () => { if (!own) return; write(0); own = null; told?.(); };
  return {
    // once a frame, before the haze is placed; (x, z): what the view goes with
    frame(x, z) {
      const keeps = worn.get(styles.at.style);
      if (keeps === undefined || !styles.still()) return;
      const to = at(x, z);
      if (to === k || (to > 0 && to < 1 && Math.abs(to - k) < STEP)) return;
      if (to <= 0) { off(); return; }
      if (!own) own = want.filter(([name, v]) => !freed.has(name) && !keeps?.has(name) && typeof get(name) === 'number' && Math.abs(get(name) - v) > 1e-4).map(([name, v]) => [name, get(name), v]);
      write(to);
      if (to >= 1) told?.();
    },
    off,
    free(name) { freed.add(name); if (own) own = own.filter((o) => o[0] !== name); },
    again() { off(); freed.clear(); },
    // the page's own value of a name, whatever is worn here now
    base: (name) => own?.find((o) => o[0] === name)?.[1] ?? get(name),
    get share() { return k; },
  };
}
