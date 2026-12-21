// What Hämeenlinna's houses are built of (21 Dec 2026): the building register's facade material per house
// (tools/fin/facades.py -> facades.json: wood, brick, glass), for the building shader (src/world/scenery.js
// setFacades), as Tallinn's centre (src/world/tln/centre.js). Per map square the points on a 32 m grid, so a house
// finds its own in a few looks; facadeIn is Tallinn's.
import { facadeIn } from '../tln/centre.js';

const FCELL = 32;
export async function hmlFacades(DATA) {
  let data = null;
  try { data = await (await fetch(`${DATA}facades.json`)).json(); } catch { data = null; }
  const cache = new Map();
  const grid = (sx, sz) => {
    const key = `${sx}_${sz}`;
    if (cache.has(key)) return cache.get(key);
    const L = data && data[key];
    let g = null;
    if (L) {
      g = new Map();
      for (let i = 0; i < L.length; i += 4) {
        const c = Math.floor(L[i] / FCELL) + ',' + Math.floor(L[i + 1] / FCELL);
        let a = g.get(c);
        if (!a) g.set(c, (a = []));
        a.push(L[i], L[i + 1], L[i + 2], L[i + 3]);
      }
    }
    cache.set(key, g);
    return g;
  };
  return [grid, facadeIn];
}
