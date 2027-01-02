// The page's first script: the city it is in, that city's own code, then the game (22 Dec 2026, Martin: "a thorough
// performance, hitch, smoothness, memory etc optimization in each city"). Every page used to load the hand-made places
// of all the cities in one file of 7 MB, 2.5 over the wire, to read, keep and never run most of it. Now a city's places
// are a file of their own (src/cities/), and a page asks for its own city's alone. The game's file is on its way
// meanwhile (tools/vite-preload.mjs puts it in the page's head), so nothing waits for the other.
import './surefetch.js';
import { onItsSide } from './turn.js';
import { lastPage } from './lighter.js';
import { IOS, liveHere } from './iphone.js';
import { CITY, TAPA, FIN_LOOK, LEAN_SHADE, EE_MORE } from './city.js';
import { parts } from './cities/parts.js';

const LOAD = {
  tartu: () => import('./cities/tartu.js'),
  tallinn: () => import('./cities/tallinn.js'),
  parnu: () => import('./cities/parnu.js'),
  rapla: () => import('./cities/rapla.js'),
  hameenlinna: () => import('./cities/hameenlinna.js'),
  helsinki: () => import('./cities/helsinki.js'),
  riga: () => import('./cities/riga.js'),
};
// (a file that did not come, on a bad line, is asked for once more; then the loading screen says so and offers TRY AGAIN.
// The three browsers' words for it; anything else is the game's own error, which index.html looks after)
const LOST = /dynamically imported module|importing a module script failed/i;
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
async function sure(get) {
  for (let left = 1; ; left--) {
    try { return await get(); } catch (err) {
      if (!LOST.test(err?.message)) throw err;
      if (!left) window.__loadFail?.('The game is not coming: no answer from the server. Check the connection and try again.');
      if (!left) throw err;
      await wait(1500);
    }
  }
}
(async () => {
  if (window.__page?.leaving) return;      // (on to the other address, for a process of its own: the first script of index.html)
  if (IOS && !window.__turning && !(await lastPage())) return;      // (whether the tab's last page died: src/lighter.js. Not by a page that is on its way onto its side, src/turn.js)
  await onItsSide();      // (an iPhone held upright: src/turn.js)
  liveHere();
  const look = FIN_LOOK ? sure(() => import('./cities/newlook.js')) : LEAN_SHADE ? sure(() => import('./cities/leanshade.js')) : null;      // (the new sky and trees, src/sky/ and src/trees/)
  const more = EE_MORE ? sure(() => import('./cities/estonia.js')) : null;      // (what the four Estonian cities got later, behind ?fin=1)
  parts[CITY] = await sure(LOAD[CITY]);
  if (look) parts[CITY] = { ...parts[CITY], ...(await look) };
  if (more) parts[CITY] = { ...parts[CITY], ...(await more) };
  if (TAPA) parts.tapa = await sure(() => import('./cities/tapa.js'));     // (its autocross track, attached to Tallinn's map)
  await sure(() => import('./main.js'));
})();
