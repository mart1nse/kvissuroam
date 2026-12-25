// The garage's car picker (Martin 6 Dec 2026, mockup 3g of /mnt/project-files/car-picker-concepts): on the left the
// picked car, big, with its year, name and three figures; on the right every car as a tile in three columns, in the
// order of its group, with group chips over them that show one group or ALL. A tile is the car's picture, its short
// name and one tight row of figures (kW, 0–100, top speed), each with a small bar against the best car here. The
// picker is lilac, the rest of the garage keeps its own look. Tapping a tile picks the car; the tiles scroll up and
// down (wheel, finger); the left and right keys step to the car before or after, up and down a row.
// The pictures are renders of the game's own car models (public/cars/: a small one for the tiles, a bigger one only
// for the picked car), loaded with the garage and let go with it.
import { CITY } from './city.js';
const BASE = import.meta.env.BASE_URL;
const HUE = { EVERYDAY: '#9dffd8', ELECTRIC: '#2ff3ff', PERFORMANCE: '#ff8fc4', 'LOCAL HEROES': '#ffd45e' };

// the bus wears its city's livery (src/cars/models/bus.js, buslivery.js): its picture and the line it says in each city,
// Tartu's red one where there is none here
const BUS = {
  tallinn: ['bus-tln', 'TLT line 38'], parnu: ['bus-prn', 'Pärnu line 6'], rapla: ['bus-rpl', 'GoBus line 37'],
  hameenlinna: ['bus-hml', 'Länsilinjat line 1'], helsinki: ['bus-hel', 'HSL line 55'], riga: ['bus-rig', 'Rīgas satiksme line 22'],
}[CITY];

export function createGarage({ root, cars, groups: defs, picked, onPick }) {
  const pic = (id, big) => `${BASE}cars/${big ? '' : 's/'}${id === 'bus' && BUS ? BUS[0] : id}.webp`;
  // the bars: how a car compares with the strongest, quickest and fastest car here
  const ids = defs.flatMap((d) => d.ids);
  const all = ids.map((id) => cars[id].ref);
  const secs = (r) => r.zeroTo100 ?? r.zeroTo50 * 2.4;         // (the bus only has a 0-50 time)
  const maxKw = Math.max(...all.map((r) => r.powerKw)), maxTop = Math.max(...all.map((r) => r.top)), minSecs = Math.min(...all.map(secs));
  const pct = (v) => `${Math.round(Math.max(0.06, Math.min(1, v)) * 100)}%`;
  const bars = (r) => [pct(r.powerKw / maxKw), pct(minSecs / secs(r)), pct(r.top / maxTop)];
  const groupOf = (id) => defs.find((d) => d.ids.includes(id))?.name;

  let current = picked;          // the car that DRIVE will start
  let shown = null;              // the group the chips show (null: ALL)
  root.innerHTML = `
    <div class="gpick gcol">
      <div class="gtop"><span class="gyr"></span><h3></h3><b class="gnote"></b></div>
      <div class="gimg"><img alt="" decoding="async"></div>
      <dl class="gfigs">${['POWER', '0–100', 'TOP'].map((t) => `<div><dt>${t}</dt><dd></dd><u><i></i></u></div>`).join('')}</dl>
    </div>
    <div class="glist gcol">
      <div class="gchips"><button class="gchip" data-g="">ALL ${ids.length}</button>${defs.map((d) => `<button class="gchip" data-g="${d.name}" style="--c:${HUE[d.name] || '#fff'}">${d.name}</button>`).join('')}</div>
      <div class="ggrid">${ids.map((id) => {
        const s = cars[id], r = s.ref, [p, a, t] = bars(r);
        return `<button class="gcell" data-id="${id}" data-g="${groupOf(id)}" title="${s.name}">
          <img src="${pic(id)}" alt="" loading="lazy" decoding="async">
          <span class="gtx"><b>${s.short || s.name}</b><span class="gmini">
            <span>${r.powerKw}<small>kW</small><u><i style="width:${p}"></i></u></span>
            <span>${r.zeroTo50 ?? r.zeroTo100}<small>s${r.zeroTo50 ? ' 0–50' : ''}</small><u><i style="width:${a}"></i></u></span>
            <span>${r.top}<small>km/h</small><u><i style="width:${t}"></i></u></span></span></span></button>`;
      }).join('')}</div>
    </div>`;
  const panel = root.querySelector('.gpick'), grid = root.querySelector('.ggrid');
  const img = panel.querySelector('img');
  const cells = new Map([...grid.children].map((c) => [c.dataset.id, c]));
  const chips = [...root.querySelectorAll('.gchip')];
  // (the row is never scrolled sideways or up as a whole; only the tiles scroll)
  root.addEventListener('scroll', () => { if (root.scrollTop || root.scrollLeft) root.scrollTop = root.scrollLeft = 0; }, { passive: true });

  for (const [id, c] of cells) c.addEventListener('click', () => pick(id));
  for (const c of chips) c.addEventListener('click', () => filter(c.dataset.g || null));

  // the picked car's panel: the small picture at once (it is the tile's, already loaded), the big one when it is in
  let face = null;
  function fill() {
    if (face === current || !cars[current]) return;
    face = current;
    const s = cars[current], r = s.ref, id = current;
    panel.querySelector('.gyr').textContent = s.year;
    panel.querySelector('h3').textContent = s.name;
    const note = panel.querySelector('.gnote');
    note.textContent = s.note || '';
    note.hidden = !s.note;
    panel.title = id === 'bus' && BUS ? s.blurb.replace('GoBus line 8', BUS[1]) : s.blurb;
    const [dl0, dl1, dl2] = panel.querySelectorAll('.gfigs > div');
    const b = bars(r);
    dl0.querySelector('dd').innerHTML = `${r.powerKw}<small>kW</small>`;
    dl1.querySelector('dt').textContent = r.zeroTo50 ? '0–50' : '0–100';
    dl1.querySelector('dd').innerHTML = `${r.zeroTo50 ?? r.zeroTo100}<small>s</small>`;
    dl2.querySelector('dd').innerHTML = `${r.top}<small>km/h</small>`;
    [dl0, dl1, dl2].forEach((d, k) => { d.querySelector('i').style.width = b[k]; });
    img.src = pic(id);
    const big = new Image();
    big.src = pic(id, true);
    big.decode().then(() => { if (face === id) img.src = big.src; }, () => {});
  }

  // which tiles show: one group's or all
  const visible = () => ids.filter((id) => !shown || groupOf(id) === shown);
  function filter(g) {
    shown = g && defs.some((d) => d.name === g) ? g : null;
    for (const c of chips) c.classList.toggle('on', (c.dataset.g || null) === shown);
    for (const c of cells.values()) c.hidden = !!shown && c.dataset.g !== shown;
    reveal(true);
  }

  // the picked tile into view: on a pick by key or by a car change elsewhere, and when the garage is laid out
  // (a row and a half above it where there is room, as the mockup; a tile in full view stays where it is)
  function reveal(force = false, smooth = false) {
    const c = cells.get(current);
    if (!c || c.hidden || !grid.clientHeight) return;
    const top = c.offsetTop - grid.offsetTop, h = c.offsetHeight;
    const pad = parseFloat(getComputedStyle(grid).paddingBottom) || 0;   // (the faded strip at the bottom)
    if (!force && top >= grid.scrollTop && top + h <= grid.scrollTop + grid.clientHeight - pad) return;
    const to = Math.max(0, Math.min(grid.scrollHeight - grid.clientHeight, top - h * 1.45));
    if (smooth) grid.scrollTo({ top: to, behavior: 'smooth' }); else grid.scrollTop = to;
  }

  function mark() {
    for (const [id, c] of cells) { const on = id === current; c.classList.toggle('sel', on); c.tabIndex = on ? 0 : -1; }
    fill();
  }
  function pick(id, smooth = true) {
    if (!cells.has(id)) return;
    if (id !== current) { current = id; mark(); onPick(id); }
    reveal(false, smooth);
  }
  // how many columns the tiles stand in (from the style sheet: three)
  const columns = () => getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length || 3;
  function move(d) {
    const v = visible();
    const i = v.indexOf(current);
    if (i < 0) return pick(v[0]);
    pick(v[Math.max(0, Math.min(v.length - 1, i + d))]);
  }

  let laid = false;
  // the car changed (or the menu was shown or resized)
  function sync(id = current) {
    if (cells.has(id) && id !== current) { current = id; mark(); }
    if (shown && cells.get(current)?.dataset.g !== shown) filter(null);
    if (!laid && grid.clientHeight) { laid = true; reveal(true); } else reveal();
  }
  if (typeof ResizeObserver === 'function') new ResizeObserver(() => { if (!grid.clientHeight) laid = false; sync(); }).observe(grid);
  filter(null);
  mark();
  sync();

  return {
    sync,
    // up and down a row, left and right the car before or after
    slide(d) { move(d * columns()); },
    step(d) { move(d); },
  };
}
