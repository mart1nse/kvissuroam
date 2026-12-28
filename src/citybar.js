// The cities on the driving screen once there are many of them in several countries (Martin, 26 Dec 2026, with seven of them on: "longer list of
// cities. some alternative ideas", then of the clickable ideas "busy cities + countries, but: on phones reduce the online players part to: ONLINE
// TOTAL 50 TARTU 10 (tartu is then the city currently selected). on phones group the countries and cities to the upper line together in some clever
// way ... i do like the pink text though. on computer show ONLINE TOTAL 50 TARTU 10 and then max 3 cities more. keep the players list that goes up").
//   The online line     everybody, the city you drive in, and on a computer the three busiest others: a press on one of those and the list over it
//                       shows who is there with the way to go, a press on ONLINE TOTAL and everybody is back. The three have a row of their own
//                       under it (28 Dec: "group the online players town in two rows perhaps? so it does not go too wide"). On a phone your name and
//                       as many others as fit stand under it, down to GAS (Martin, the same night: "add my username back and in cases there is
//                       room, others too"), and a press on the line shows more of them. src/net/people.js draws and presses it.
//   A phone's city row  every country a flag, always in the same order. One of them is open and shows its cities; the others say only how many
//                       drive there. A press on a flag opens that one instead. (landRow and cityCounts in src/main.js) A computer's row is as it was.
// `CITY_BAR` in src/city.js is the switch (`?citybar=0`). Only words are made here, so `node tools/city-bar-test.mjs` asks the rules without a page.
import { CITY, CITIES, NAMES, TITLE, COUNTRY_NAMES, COUNTRY_TITLE, countryOf } from './city.js';

export const BUSIEST = 3;
// the other cities with somebody in them, the busiest first, in the cities' own order where they have as many. The one whose names are being
// read (`keep`) stays among them while anybody is there, whoever overtakes it meanwhile.
export function busiest(others, keep = null) {
  const l = others.filter((o) => o.n > 0).sort((a, b) => b.n - a.n || CITIES.indexOf(a.city) - CITIES.indexOf(b.city));
  const top = l.slice(0, BUSIEST), k = keep && !top.some((o) => o.city === keep) ? l.find((o) => o.city === keep) : null;
  if (k) top[top.length - 1] = k;
  return top;
}

// the online line: `here` how many in this city, `all` in all of them, `top` the others shown (none on a phone), `sel` the one whose names show
export function onlineLine({ here, all, top = [], sel = null, touch = false }) {
  const chip = (o) => `<b class="${o.city === sel ? 'on' : ''}" data-sel="${o.city}" title="Who is in ${TITLE[o.city]}">${NAMES[o.city]} <em>${o.n}</em></b>`;
  return `<b class="all" data-sel="" title="${touch ? 'Who is here' : 'Everybody online'}"><span><i>ONLINE </i>TOTAL <em>${all}</em></span><span class="mine">${NAMES[CITY]} <em>${here}</em></span></b>${top.length ? `<span class="others">${top.map(chip).join('')}</span>` : ''}`;
}

// a phone's city row with the country `open` showing its cities (the one you are in has its place in the online line)
export const LANDS = [...new Set(CITIES.map(countryOf))];
const away = (land) => CITIES.filter((c) => c !== CITY && countryOf(c) === land);
// (a country with no other city than yours has nothing to show: the first one that has)
export const firstLand = () => (away(countryOf(CITY)).length ? countryOf(CITY) : LANDS.find((l) => away(l).length));
export function landLine(open, cityBtn) {
  return LANDS.map((l) => {
    const cs = l === open ? away(l) : [];
    const flag = `<button data-act="land" data-land="${l}" class="city land" title="Cities in ${COUNTRY_TITLE[l]}" aria-label="${COUNTRY_NAMES[l]}"><i class="gflag ${l}"></i>${cs.length ? '' : `<b data-ln="${l}"></b>`}</button>`;
    return `<div class="cg${cs.length ? ' open' : ''}">${flag}${cs.map(cityBtn).join('')}</div>`;
  }).join('');
}
