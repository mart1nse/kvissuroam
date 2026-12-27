// Ways to pick a country and a city in the row view of the garage, a draft (&garage=2&pick=1 to 5; Martin 27 Dec 2026: "some more
// options in the city/country selection area"). 1 is the tabs on the panel's edge, drawn by index.js itself; the others are drawn here
// into the same panel: whatever has data-town or data-l is pressed as ever. The round button in the head goes from one to the next.
import './picks.css';
import * as WG from '../race/wheregeo.js';
import { CITY, COUNTRY, LANDS, TOWNS, flag, inCity, live, mainOf, psPic } from './data.js';

export const PICKS = ['Tabs on the edge', 'Countries on top', 'All cities at once', 'City pictures', 'Small map'];
const GEO = { ee: WG.EE, fi: WG.FI, lv: WG.LV }, BOX = { ee: [300, 436, 440, 440], fi: [212, 14, 440, 350], lv: [120, 900, 700, 440] }, ABOVE = { tartu: 1 };
const tracks = (c) => { const n = inCity(c).length; return `${n} track${n > 1 ? 's' : ''}`; };
const lands = (cc) => (LANDS.length > 1 ? `<div class="pf">${LANDS.map((l) => `<button data-l="${l}" class="${l === cc ? 'on' : ''}" style="--c:${COUNTRY[l].c}" aria-pressed="${l === cc}">${flag(l)}<b>${COUNTRY[l].name}</b></button>`).join('')}</div>` : '');
const town = (c, city, inner, cls) => `<button class="${cls} ${c === city ? 'on' : ''}" data-town="${c}" style="--c:${CITY[c].c}" aria-pressed="${c === city}">${inner}</button>`;
const name = (c) => `<b>${CITY[c].name}</b>`, facts = (c) => `<small><i>${tracks(c)}</i>${live(c)}</small>`;

function smallMap(cc, city) {
  const [x, y, w, h] = BOX[cc], k = w / 440;
  const dot = (c) => {
    const [a, b] = CITY[c].at, up = ABOVE[c] ? 52 * k : 0, wide = CITY[c].name.length * 21 + 34, on = c === city;
    // (a name that would run out of the panel begins further in)
    const left = Math.min(Math.max(up ? a - wide * k / 2 : a + 22 * k, x + 4), x + w - wide * k - 4);
    return `<g class="mt ${on ? 'on' : ''}" data-town="${c}" role="button" aria-label="${CITY[c].name}" style="--c:${CITY[c].c}"><circle class="ha" cx="${a}" cy="${b}" r="${26 * k}"/><circle cx="${a}" cy="${b}" r="${9 * k}"/><rect x="${left}" y="${b - up - 26 * k}" width="${wide * k}" height="${52 * k}" rx="${26 * k}"/><text x="${left + wide * k / 2}" y="${b - up + 10 * k}" font-size="${28 * k}">${CITY[c].name}</text></g>`;
  };
  return `<svg class="mm" viewBox="${x} ${y} ${w} ${h}" style="--c:${COUNTRY[cc].c}"><path d="${GEO[cc]}"/>${TOWNS[cc].map(dot).join('')}</svg>`;
}

// what lies in the panel for way n, with this country and city picked
export function pickPanel(n, cc, city) {
  if (n === 3) return LANDS.map((l) => `<div class="pl" style="--c:${COUNTRY[l].c}"><span class="pn">${flag(l)}<b>${COUNTRY[l].name}</b></span><div>${TOWNS[l].map((c) => town(c, city, name(c) + live(c), 'pc')).join('')}</div></div>`).join('');
  if (n === 4) return lands(cc) + TOWNS[cc].map((c) => town(c, city, `${psPic(mainOf(c))}<span class="ps"></span><span class="pt">${name(c)}${facts(c)}</span>`, 'pp')).join('');
  if (n === 5) return lands(cc) + smallMap(cc, city);
  return lands(cc) + TOWNS[cc].map((c) => town(c, city, name(c) + facts(c), 'pc')).join('');
}
