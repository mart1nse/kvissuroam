// The cars of the new garage: the row at its foot (index.js) and the page of all cars (Martin 26 Dec 2026: "lets use the
// initial cars but resize the large showroom car to be 1/4", "if you open the all cars part, then showroom option is on by default")
import { CITY as HERE_CITY } from '../city.js';
import { S, arrow, esc } from './data.js';
import { $, $$, CALM, clamp } from './kit.js';

const BASE = import.meta.env.BASE_URL;
// metres driven in each car in the week before 26 Dec 2026 (/stats): the row's order and the page's "Popular"
const WEEK = { gt3rs: 339596, rocket: 309730, focus: 264971, impreza: 245922, audi200: 206176, passat: 181118, w201: 146681, bus: 100392, murcielago: 93848, m3: 90792, f40: 50540, lfa: 35208, rav4: 28613, cgt: 27966, enyaq: 26690, mazda6: 26558, crv: 25338, bz4x: 22607, e61: 6320 };
const SUM = Object.values(WEEK).reduce((a, b) => a + b, 0), NEW = new Set(['e61']);
// (the bus in the livery of the city it is in: src/garage.js)
const BUS = { tallinn: 'bus-tln', parnu: 'bus-prn', rapla: 'bus-rpl', hameenlinna: 'bus-hml', helsinki: 'bus-hel', riga: 'bus-rig' }[HERE_CITY] || 'bus';
export const CAR = {}, POP = [];
let HP = 1, TOP = 1, QUICK = 1, GROUPS = [];
export function setCars(cars, groups) {
  GROUPS = groups;
  for (const g of groups) for (const id of g.ids) {
    const c = cars[id], r = c.ref;
    CAR[id] = { name: c.name, short: c.short, year: c.year, kw: r.powerKw, z: r.zeroTo100 ?? r.zeroTo50, z50: r.zeroTo100 === undefined, top: r.top };
    POP.push(id);
  }
  POP.sort((a, b) => (WEEK[b] || 0) - (WEEK[a] || 0));
  HP = Math.max(...POP.map((id) => CAR[id].kw)); TOP = Math.max(...POP.map((id) => CAR[id].top)); QUICK = Math.min(...POP.map((id) => secs(CAR[id])));
}
export const KINDS = () => GROUPS;
export const carPic = (id, big) => `${BASE}cars/${big ? '' : 's/'}${id === 'bus' ? BUS : id}.webp`;
// a car's three figures: what, how much, of what, and its bar in % (the bus has a 0-50 time only)
const secs = (c) => (c.z50 ? c.z * 2.4 : c.z);
export const carFigs = (id) => { const c = CAR[id]; return [['POWER', c.kw, 'kW', c.kw / HP * 100], [c.z50 ? '0–50' : '0–100', c.z, 's', QUICK / secs(c) * 100], ['TOP', c.top, 'km/h', c.top / TOP * 100]].map((l) => [l[0], l[1], l[2], clamp(l[3], 4, 100)]); };
// the cars this player has driven last, first in the row (kept in the browser as DRIVE is pressed)
const KEY = 'kvissuroam.mycars';
export const yours = () => { try { return (JSON.parse(localStorage.getItem(KEY)) || []).filter((id) => CAR[id]).slice(0, 4); } catch { return []; } };
export const drove = (id) => { try { localStorage.setItem(KEY, JSON.stringify([id, ...yours().filter((x) => x !== id)].slice(0, 4))); } catch { /* private mode */ } };
export const carRow = () => { const y = yours(), l = y.length ? y : [S.car]; return [...l, ...POP.filter((id) => !l.includes(id))]; };

const share = (id) => (WEEK[id] || 0) / SUM * 100, pct = (p) => (p >= 1 ? `${Math.round(p)} %` : 'under 1 %');
const VIEW = { order: 'pop', view: 'show' };
// every car the same modest size, the picked one with its figures in a panel of its own (Showroom) or in a bar below (All small)
export function carPage(root, { pick, done }) {
  root.className = 'gmcars c2';
  const max = share(POP[0]) || 1;
  const tile = (id) => { const c = CAR[id]; return `<button class="q" data-car="${id}" aria-label="${esc(c.name)}">${NEW.has(id) ? '<em>NEW</em>' : ''}<img src="${carPic(id)}" alt="" draggable="false"><b>${esc(c.short)}</b><small>${c.kw} kW · ${c.z} s</small><span class="qs" title="${pct(share(id))} of all driving"><i style="width:${Math.max(3, share(id) / max * 100)}%"></i></span></button>`; };
  const park = (ids) => (ids.length ? `<div class="qp"><span><b>Car park</b><small>rarely driven</small></span>${ids.map((id) => `<button class="q" data-car="${id}" aria-label="${esc(CAR[id].name)}"><img src="${carPic(id)}" alt="" draggable="false"><b>${esc(CAR[id].short)}</b></button>`).join('')}</div>` : '');
  const list = () => {
    // (the lower two kinds are twice as high: four cars there stand two by two)
    if (VIEW.order === 'type') return `<div class="qt">${GROUPS.map((g, i) => { const l = POP.filter((id) => g.ids.includes(id)), k = l.length > 5 ? 4 : i > 1 && l.length === 4 ? 2 : l.length; return `<section style="--k:${k};--r:${Math.ceil(l.length / k)}"><h3>${esc(g.name)}</h3><div class="qg">${l.map(tile).join('')}</div></section>`; }).join('')}</div>`;
    const all = [...new Set([...(VIEW.order === 'you' ? yours() : []), ...POP.slice(0, 11), ...POP.filter((id) => NEW.has(id)), ...POP])];
    return `<div class="qg six">${all.slice(0, 12).map(tile).join('')}</div>${park(all.slice(12))}`;
  };
  const stats = () => carFigs(S.car).map(([k, n, u, w]) => `<div class="qb"><small>${k}</small><b>${n} ${u}</b><span><i style="width:${w}%"></i></span></div>`).join('');
  const head = () => { const c = CAR[S.car]; return `<div class="qn"><h2 class="disp">${esc(c.name)}</h2><small>${c.year ? `${c.year} · ` : ''}${pct(share(S.car))} of all driving</small></div>`; };
  const mark = () => {
    $$('.q[data-car]', root).forEach((e) => e.classList.toggle('on', e.dataset.car === S.car)); const big = VIEW.view === 'show';
    $('.qbig', root).innerHTML = big ? `<img src="${carPic(S.car, 1)}" alt="" draggable="false">${head()}<div class="qbs">${stats()}</div><button class="cok" data-done>TAKE THIS CAR</button>` : '';
    $('.qf', root).innerHTML = big ? '' : `<img src="${carPic(S.car)}" alt="" draggable="false">${head()}${stats()}<button class="cok" data-done>TAKE THIS CAR</button>`;
  };
  const draw = () => {
    root.innerHTML = `<header class="qh"><button class="rnd" data-done aria-label="Back to the tracks">${arrow('l')}</button><div class="co">${[['pop', 'Popular'], ['you', 'Yours first'], ['type', 'By type']].map(([k, n]) => `<button class="pill ${VIEW.order === k ? 'on' : ''}" data-order="${k}">${n}</button>`).join('')}</div><div class="co qv">${[['show', 'Showroom'], ['small', 'All small']].map(([k, n]) => `<button class="pill ${VIEW.view === k ? 'on' : ''}" data-view="${k}">${n}</button>`).join('')}</div></header><div class="qm ${VIEW.view}"><aside class="qbig"></aside><div class="ql o-${VIEW.order}">${list()}</div></div><footer class="qf"></footer>`;
    mark();
  };
  const set = (id) => { pick(id); mark(); $('.q.on', root)?.scrollIntoView({ block: 'nearest', behavior: CALM.matches ? 'auto' : 'smooth' }); };
  root.onclick = (e) => {
    const q = (s) => e.target.closest(s), c = q('[data-car]'), o = q('[data-order]'), w = q('[data-view]');
    if (c) set(c.dataset.car); else if (o) { VIEW.order = o.dataset.order; draw(); } else if (w) { VIEW.view = w.dataset.view; draw(); } else if (q('[data-done]')) done();
  };
  draw();
  return {
    key(k) {
      if (k === 'Escape' || k === 'Enter' || k === ' ') { done(); return true; } if (!/^Arrow/.test(k)) return false;
      const l = $$('.q[data-car]', root), i = l.findIndex((e) => e.dataset.car === S.car);
      if (k === 'ArrowLeft' || k === 'ArrowRight') { set(l[clamp(i + (k === 'ArrowRight' ? 1 : -1), 0, l.length - 1)].dataset.car); return true; }
      const a = l[i].getBoundingClientRect(), d = k === 'ArrowDown' ? 1 : -1; let b = null, bd = 1e9;
      for (const e of l) { const r = e.getBoundingClientRect(), dy = (r.top + r.height / 2 - a.top - a.height / 2) * d; if (dy < a.height * .4) continue; const q = dy * 4 + Math.abs(r.left + r.width / 2 - a.left - a.width / 2); if (q < bd) { bd = q; b = e; } }
      if (b) set(b.dataset.car); return true;
    },
    off() { root.onclick = null; root.innerHTML = ''; },
  };
}
