// The garage's WHERE TO? sheet (Martin 20 Dec 2026, of the country menu's mockups: "the map is a nice touch, definitely
// use that so you can pop it up if wanted", on computers and phones): a neon map of the countries with a dot for each
// city and how many are online there, and beside it every city with its tracks. A city or a track picked here is picked
// as on the garage's own city tabs and track cards (src/race/trackpick.js); nothing loads until DRIVE. Loaded only when
// the MAP button is first pressed (its outlines are 16 KB).
import { W, H, EE, FI, NEAR, SPOT, LV, LV_NEAR, LV_H } from './wheregeo.js';

// countries: [{ id, name, flag }], cities: [{ id, name, country, tracks: [{ id, name }] }]
// online(city): number | null; full(city): bool; view: the city shown in the garage; picked(city): its picked track's id
// onPick(city, track | null), onClose()
export function openWhere({ menu, countries, cities, online, full, view, picked, onPick, onClose }) {
  const box = document.createElement('div');
  box.id = 'where';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', 'Where to?');
  const n = (c) => (full(c) ? 'FULL' : online(c) ?? '–');
  const total = cities.reduce((s, c) => s + (online(c.id) || 0), 0);
  const dots = cities.filter((c) => SPOT[c.id]).map((c) => {
    const [x, y] = SPOT[c.id], on = c.id === view, left = c.id === 'parnu';     // (Pärnu's name to the left of its dot: the bay)
    return `<g class="wdot${on ? ' on' : ''}" data-wcity="${c.id}" transform="translate(${x} ${y})"><circle class="wg" r="30"/><circle r="13"/>`
      + `<text x="${left ? -26 : 26}" y="10" text-anchor="${left ? 'end' : 'start'}">${c.name}<tspan class="wn" dx="12">${n(c.id)}</tspan></text></g>`;
  }).join('');
  const has = (id) => countries.some((k) => k.id === id);
  const top = has('lv') && !has('fi') ? 380 : 0, low = has('lv') ? LV_H : H;      // (the box: as far down as Latvia with a city there, and from Estonia's coast on without Finland's)
  const label = (id, x, y, name) => `<text class="wland" x="${x}" y="${y}">${countries.find((k) => k.id === id) ? name : ''}</text>`;
  const rows = countries.map((k) => {
    const cs = cities.filter((c) => c.country === k.id);
    if (!cs.length) return '';
    const tracks = cs.reduce((s, c) => s + c.tracks.length, 0);
    return `<div class="wland2"><i class="gflag ${k.id}"></i><b>${k.name}</b><small>${cs.length} ${cs.length === 1 ? 'CITY' : 'CITIES'} · ${tracks} TRACK${tracks === 1 ? '' : 'S'}</small></div>`
      + cs.map((c) => `<div class="wcity${c.id === view ? ' on' : ''}${full(c.id) ? ' full' : ''}" data-wcity="${c.id}" role="button" tabindex="0"><b>${c.name}</b>`
        + `<span class="wtr">${c.tracks.map((t) => `<button data-wtrack="${t.id}" class="${c.id === view && t.id === picked(c.id) ? 'on' : ''}">${t.name}</button>`).join('')}</span>`
        + `<small>${full(c.id) ? 'SERVER FULL' : `${online(c.id) ?? '–'} ONLINE`}</small></div>`).join('');
  }).join('');
  box.innerHTML = `<div class="wsheet">
    <svg class="wmap" viewBox="0 ${top} ${W} ${low - top}" aria-hidden="true"><path class="wnear" d="${has('lv') ? LV_NEAR : NEAR}"/>${has('lv') ? `<path class="wlv" d="${LV}"/>` : ''}<path class="wfi" d="${FI}"/><path class="wee" d="${EE}"/>
      ${label('ee', 470, 640, 'EESTI')}${label('fi', 520, 210, 'SUOMI')}${label('lv', 520, 1120, 'LATVIJA')}<text class="wsea" x="150" y="420">GULF OF FINLAND</text>${dots}</svg>
    <div class="wside"><div class="whead"><b>WHERE TO?</b><small>${total} ONLINE IN ${cities.length} CITIES</small></div>
      <div class="wlist">${rows}</div>
      <div class="wfoot"><small>PICK A CITY, THEN ITS TRACK. NOTHING LOADS UNTIL YOU PRESS DRIVE.</small><button class="neon small" data-wclose>CLOSE</button></div></div>
  </div>`;
  menu.appendChild(box);
  const close = () => { box.remove(); removeEventListener('keydown', key, true); onClose?.(); };
  const key = (e) => { if (e.code === 'Escape') { e.stopImmediatePropagation(); e.preventDefault(); close(); } };
  addEventListener('keydown', key, true);
  box.addEventListener('click', (e) => {
    if (e.target === box || e.target.closest('[data-wclose]')) { close(); return; }
    const c = e.target.closest('[data-wcity]');
    if (!c) return;
    const t = e.target.closest('[data-wtrack]');
    onPick(c.dataset.wcity, t ? t.dataset.wtrack : null);
    close();
  });
  box.querySelector('[data-wclose]').focus({ preventScroll: true });
  return close;
}
