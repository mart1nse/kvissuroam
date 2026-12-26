// The trial's sliders: ?tune=1 on a page with the richer look (Rapla) puts a small panel on the screen that moves the
// look's values while one drives, and writes them out as a line to send back (Martin, 14 Dec 2026, the day the look
// went to Rapla: "can the effects be even made stronger? ... also think of more options what would improve it"). What
// is right is a matter of his eye on his own screens, and this machine has no graphics card to show it as his do.
// Loaded only when asked for (main.js imports it then), so nobody else pays for it. The line it writes can be put in
// the address to see the same again (?set=glow:0.9,haze1:400), and goes into the look's defaults by hand (LOOKS in
// src/look.js, HAZE in src/main.js, SHEEN in src/world/terrain.js).
// A page with several skies has them on a line of its own over the rest, by name, there when the panel is folded too: a city's own
// themes (RIGA THEME; Martin, 25 Dec 2026: "Add a new slide for easier flicking between the new ones") or all of the styles; dragged,
// or its two ends' arrows pressed. The buttons 1 to 4 that stood beside the panel's name went the same day (he: "as these are not
// used"); a page still opens with one of those lines by ?opt=2 (LOOK_OPTS in src/main.js).
//
// Its sliders are its own, not the browser's: the page takes every finger's move for itself (no scrolling, no zoom:
// main.js), which would hold a browser's slider still on a phone.

// name, label, from, to, step, in groups of what does alike (Martin, 18 Dec 2026: "a logical ordering ... things are
// next to each other that do similar things"); a low screen shows six and the rest by dragging the list up by its
// labels, or by the wheel. A new value goes into its group, not at the end.
const ROWS = [
  // the picture: grade and glow
  ['curve', 'CONTRAST', 0, 0.9, 0.02],
  ['sat', 'COLOUR', 0.7, 1.5, 0.01],
  ['green', 'CALM THE GREEN', 0, 0.7, 0.02],
  ['vig', 'DARK CORNERS', 0, 1.4, 0.02],
  ['grain', 'GRAIN', 0, 0.08, 0.002],
  ['filmg', 'FILM GRAIN SHAPE', 0, 1, 0.05],
  ['fringe', 'LENS FRINGE', 0, 2, 0.05],
  ['halo', 'WARM RIM ROUND LIGHTS (HALATION)', 0, 2, 0.05],
  ['print', 'CINEMA PRINT COLOURS', 0, 1, 0.05],
  ['dusk', 'DUSK (DARKER SCENE)', 0, 0.95, 0.05],
  ['glow', 'GLOW', 0, 2, 0.05],
  ['knee', 'GLOW STARTS AT', 0.4, 1, 0.01],
  ['spread', 'GLOW WIDTH', 0, 1, 0.05],
  // lens and speed
  ['blur', 'SPEED BLUR', 0, 2, 0.05],
  ['dof', 'LENS BLUR', 0, 2, 0.05],
  ['lenstype', 'LENS TYPE (0 CREAMY, 1 SWIRL, 2 BUBBLES)', 0, 2, 1],
  ['btone', 'BLUR DARKER', 0, 1, 0.05],
  ['bgrain', 'BLUR GRAIN', 0, 4, 0.05],
  ['bgsize', 'BLUR GRAIN SIZE', 0.5, 6, 0.1],
  ['droad', 'ROAD KEPT SHARPER', 0, 6, 0.25],
  ['dahead', 'AHEAD KEPT SHARPER', 0, 1, 0.05],
  ['dside', 'SIDES BLURRED MORE', 0, 2, 0.05],
  ['lens', 'LENS STREAK', 0, 2, 0.05],
  // sun and sky
  ['sunh', 'SUN HEIGHT', 10, 70, 1],
  ['amber', 'SKY WARMTH (AMBER)', 0, 1, 0.05],
  ['cloud', 'CLOUD BAND', 0, 1.2, 0.05],
  ['lamps', 'STREET LAMPS', 0, 4, 0.1],
  ['skyold', 'OLD SKY COLOURS (STYLE 0)', 0, 1, 0.05],
  ['ccum', 'HEAPED CLOUDS (1 KM UP)', 0, 1, 0.05],
  ['calto', 'MEDIUM CLOUDS (3.6 KM UP)', 0, 1, 0.05],
  ['ccir', 'HIGH CLOUDS (8.5 KM UP)', 0, 1, 0.05],
  ['g_roll', 'ROLL CLOUDS (0.5 KM UP)', 0, 1, 0.05],
  ['g_storm', 'STORMS (TO 12 KM)', 0, 1, 0.05],
  ['g_mother', 'SUPERCELL (TO 12 KM)', 0, 1, 0.05],
  ['g_wave', 'BREAKING WAVES (3 KM UP)', 0, 1, 0.05],
  ['g_jelly', 'JELLYFISH CLOUDS (5 KM UP)', 0, 1, 0.05],
  ['g_mares', "MARES' TAILS (9 KM UP)", 0, 1, 0.05],
  ['g_nacre', 'MOTHER OF PEARL (20 KM UP)', 0, 1, 0.05],
  ['shaft', 'SUN SHAFTS', 0, 5, 0.05],
  ['srays', 'SUN RAYS (TREES ETC)', 0, 3, 0.05],
  ['crays', 'CLOUD SUN RAYS', 0, 3, 0.05],
  ['mrays', 'MIST SUN RAYS', 0, 3, 0.05],
  ['dapple', 'SUN DAPPLE (GROUND)', 0, 2, 0.05],
  ['cdapple', 'CAR SUN DAPPLE', 0, 2, 0.05],
  ['carao', 'CAR SHADING (CORNERS, ARCHES)', 0, 2, 0.05],
  ['carlow', 'CAR SHADING LOW PARTS (BUMPERS, SILLS)', 0, 4, 0.05],
  ['carshade', 'CAR SHADE DIM (TREES, BRIDGES)', 0, 2, 0.05],
  ['cshadow', 'SHADE UNDER CARS', 0, 1, 0.05],
  ['feet', "SHADE AT THINGS' FEET", 0, 1.5, 0.05],
  ['stone', 'STONE DEPTH (PAVING)', 0, 3, 0.05],
  ['corner', 'CORNER SHADE', 0, 2, 0.05],
  ['airsun', 'LIGHT BETWEEN TREES', 0, 4, 0.1],
  // haze and fog
  ['haze0', 'HAZE FROM (M)', 0, 200, 5],
  ['haze1', 'HAZE TO (M)', 80, 1500, 10],
  ['haze2', 'FAR TREES KEPT TO (M)', 0, 1500, 10],
  ['ftone', 'FAR ROWS HELD', 0, 0.95, 0.05],
  ['bhaze', 'BACK-SUN HAZE', 0, 2, 0.05],
  ['bcool', 'BACK-SUN HAZE COOL', 0, 1, 0.02],
  ['mist', 'FOG AROUND', 0, 0.8, 0.02],
  ['fdark', 'FOG DARKNESS', 0, 0.9, 0.05],
  ['fsat', 'FOG COLOUR (0 GREY)', 0, 1.5, 0.05],
  ['fgrain', 'FOG GRAIN', 0, 1, 0.05],
  ['fshadow', 'FOG SHADOWS', 0, 3, 0.05],
  ['fslit', 'FOG SHADOW LIGHT', 0, 1, 0.05],
  // low clouds
  ['lowc', 'LOW CLOUDS', 0, 3, 0.05],
  ['lowh', 'CLOUD HEIGHT', 5, 120, 1],
  ['lowt', 'CLOUD SEE-THROUGH', 0, 1, 0.05],
  ['lowsat', 'CLOUD COLOUR (0 GREY)', 0, 2.5, 0.05],
  ['cshade', 'CLOUD SHADOWS', 0, 2, 0.05],
  // low and medium mist
  ['gmist', 'LOW MIST', 0, 1, 0.05],
  ['gmsize', 'LOW MIST SIZE', 0.3, 3, 0.05],
  ['gmwide', 'LOW MIST WIDTH', 0.3, 4, 0.05],
  ['gmmid', 'MEDIUM MIST', 0, 1, 0.05],
  ['gmmidh', 'MEDIUM MIST FLOOR', 0, 20, 0.5],
  ['gmmidv', 'MEDIUM MIST HEIGHT MIX', 0, 1.2, 0.05],
  ['gmmidsz', 'MEDIUM MIST SIZE', 0.3, 3, 0.05],
  ['mdark', 'MIST DARKNESS', 0, 0.9, 0.05],
  ['msat', 'MIST COLOUR (0 GREY)', 0, 2.5, 0.05],
  // the car paint's mirror
  ['mirror', 'CAR PAINT MIRRORS', 0, 4, 0.1],
  ['rroad', 'REAR ROAD MIRROR', 0, 6, 0.1],
  ['sroad', 'SIDE ROAD MIRROR', 0, 6, 0.1],
  ['froad', 'FRONT ROAD MIRROR', 0, 6, 0.1],
  ['topsky', 'TOP SKY MIRROR', 0, 4, 0.05],
  // tarmac: sheen and thin mirror
  // the streets' wear, in the cities that have it (src/world/roadwear.js)
  ['rwear', 'WORN WHEEL TRACKS AND CRACKS', 0, 2, 0.05],
  ['rpaint', 'WORN ROAD PAINT', 0, 2, 0.05],
  ['gloss', 'ROAD SHEEN', 0, 5, 0.1],
  ['streak', 'SUN STREAK ON ROAD', 0, 3, 0.05],
  ['lgloss', 'SHEEN ON THE RACING LINE', 0, 1.5, 0.05],
  ['film', 'TARMAC MIRROR (THIN)', 0, 1, 0.05],
  ['drycap', 'DRY ROAD CAP', 0, 1, 0.05],
  ['line', 'MIRROR ON THE RACING LINE', 0, 2, 0.05],
  ['rough', 'MIRROR TEXTURE (STONES)', 0, 1, 0.05],
  ['patch', 'MIRROR PATCHINESS (BROAD)', 0, 1, 0.05],
  // water: damp tarmac, puddles, wet grass, gravel
  ['rain', 'STREETS WET AFTER RAIN', 0, 1.3, 0.05],
  // (Finland's two cities under the northern lights: src/north/, src/lamplight.js)
  ['nglow', 'NORTHERN LIGHT ON THE TOWN', 0, 2.5, 0.05],
  ['nwater', 'NORTHERN LIGHTS IN THE WATER', 0, 1, 0.05],
  ['deep', 'WIDE SHADE (STREETS, BARRIERS)', 0, 3, 0.05],
  ['edges', 'WORN EDGES', 0, 3, 0.05],
  ['soft', 'FAR SHADOWS SOFTER', 0, 2, 0.05],
  ['fall', 'STREETS DARKER BELOW', 0, 3, 0.05],
  ['nrails', 'SKY IN THE RAILS', 0, 2, 0.05],
  ['leafy', 'LAMPLIGHT THROUGH LEAVES', 0, 2, 0.05],
  ['clights', 'CAR LIGHTS', 0, 2, 0.05],
  ['wetk', 'WET STREETS MIRROR', 0, 3, 0.05],
  ['wets', 'WET STREETS: LONG LIGHTS', 0, 3, 0.05],
  ['wleaf', 'WET FALLEN LEAVES', 0, 3, 0.05],
  ['rwater', 'WATER IN THE WHEEL TRACKS', 0, 1, 0.05],
  ['litwin', 'LIT WINDOWS', 0, 1.5, 0.05],
  ['rooms', 'LIT WINDOWS (FINLAND)', 0, 1, 0.02],
  ['wear', 'WORN WALLS', 0, 2, 0.05],
  ['bow', 'RAINBOW', 0, 2, 0.05],
  // Riga's damp air (src/streetair.js); its steam and the mist on its water, Finland's too
  ['creep', 'CREEPING MIST', 0, 3, 0.05],
  ['airdeep', 'STREET FADES IN LAYERS', 0, 3, 0.05],
  ['airlight', 'LIGHT IN THE DAMP AIR', 0, 3, 0.05],
  ['carmist', 'CAR CUTS THE MIST', 0, 1, 0.05],
  ['roofmist', 'SCARVES OVER THE ROOFS', 0, 3, 0.05],
  ['steam', 'STEAM', 0, 2.5, 0.05],
  ['river', 'MIST ON THE WATER', 0, 2.5, 0.05],
  ['flood', 'FLOODLIGHTS', 0, 2.5, 0.05],
  ['damp', 'DAMP PATCHES (TARMAC)', 0, 1.5, 0.05],
  ['puddle', 'GRASS PUDDLES', 0, 1.5, 0.05],
  ['pudamt', 'GRASS PUDDLES (AMOUNT)', 0, 1, 0.05],
  ['dew', 'DAMP GRASS', 0, 1.5, 0.05],
  ['dewamt', 'DAMP GRASS (AMOUNT)', 0, 1, 0.05],
  ['gravel', 'DAMP GRAVEL (SUPERMOTO)', 0, 1.5, 0.05],
  ['gpatch', 'GRAVEL CHARACTER', 0, 2, 0.05],
  // windows
  ['glass', 'WINDOW MIRRORS', 0, 4, 0.05],
  ['glasso', 'OTHER GLASSY PARTS', 0, 4, 0.05],
  // trees
  ['tcon', 'TREE CONTRAST', 0.3, 1.5, 0.05],
  ['tsat', 'TREE COLOUR', 0, 1.5, 0.05],
  ['tfit', 'TREES IN THE AIR', 0, 0.6, 0.02],
  ['autumn', 'AUTUMN (GOLD LEAVES)', 0, 4, 0.05],
  ['bare', 'THINNER CROWNS', 0, 1.5, 0.05],
  // ground greenery
  ['wfloor', 'FLOOR TO THE TRACK', 0, 2, 0.05],
  ['mfloor', 'FIELD LITTER', 0, 2, 0.05],
  ['mgreen', 'MAJORAADI GREEN', 0, 1.5, 0.05],
  ['mvary', 'TURF VARIETY', 0, 1.5, 0.05],
  // in the air
  ['dust', 'DUST AMOUNT', 0, 4, 0.1],
  ['speck', 'DUST SIZE', 0.1, 1.5, 0.05],
  ['leaves', 'DRIFTING LEAVES', 0, 1, 0.05],
];

// get(name), put(name, value): the look's values by name (main.js's lookGet and lookPut; a value this page does not
// have reads undefined and gets no slider); phone: the panel in the middle of the bottom edge, folded (the thumbs have
// both sides), else down the right; skies: { names, list, label, keep }, the names of the look's `sky` by number, the numbers this page
// goes through, what their line is called, and keep(number), which writes the pick into the address
export function createTune({ get, put, phone = false, skies = null }) {
  const rows = ROWS.filter(([k]) => get(k) !== undefined);
  const sky = skies && get('sky') !== undefined ? skies : null;
  const first = Object.fromEntries((sky ? ['sky'] : []).concat(rows.map(([k]) => k)).map((k) => [k, get(k)]));
  const digits = (step) => (step >= 1 ? 0 : step >= 0.1 ? 1 : step >= 0.01 ? 2 : 3);

  const BACK = 'rgba(20,10,34,.8)';
  const box = document.createElement('div');
  box.id = 'tune';
  // (a phone: up from the middle of the bottom edge, its head lowest, where the folded panel hides nothing: the lap's
  // clock has the top's middle, the map, the buttons and the pedals the corners)
  box.style.cssText = `position:fixed;z-index:60;${phone ? 'bottom:8px;left:50%;transform:translateX(-50%);width:270px;max-height:calc(100% - 12px);flex-direction:column-reverse;' : 'top:150px;right:12px;width:250px;max-height:calc(100% - 420px);flex-direction:column;'}`
    + `min-height:26px;display:flex;background:${BACK};border-radius:14px;transition:background .15s;`
    + 'color:#fff;font-size:10px;letter-spacing:.1em;touch-action:none;user-select:none;-webkit-user-select:none;';
  const head = document.createElement('div');
  head.style.cssText = 'display:flex;align-items:center;gap:4px;padding:6px 10px;flex:none;';
  const DIM = 'rgba(47,243,255,.18)';
  const pill = `border:none;border-radius:999px;padding:4px 7px;font-size:9px;letter-spacing:.12em;color:#fff;background:${DIM};`;
  head.innerHTML = `<span style="color:#2ff3ff">LOOK</span>`
    + `<span style="flex:1"></span><button data-a="reset" style="${pill}">RESET</button><button data-a="copy" style="${pill}">COPY</button><button data-a="fold" style="${pill}">HIDE</button>`;
  const list = document.createElement('div');
  list.style.cssText = 'overflow:hidden;padding:0 10px 4px;flex:1 1 auto;min-height:0;';
  // (a mark down the list's right edge when there is more of it than shows)
  const mark = document.createElement('div');
  mark.style.cssText = 'position:absolute;right:3px;width:3px;border-radius:2px;background:rgba(47,243,255,.6);pointer-events:none;display:none;';
  const bar = () => {
    const all = list.scrollHeight, seen = list.clientHeight;
    mark.style.display = seen > 0 && all > seen + 2 ? '' : 'none';
    mark.style.top = `${list.offsetTop + list.scrollTop / all * seen}px`;
    mark.style.height = `${seen / all * seen}px`;
  };
  const line = document.createElement('div');
  line.dataset.line = '';
  // (its first three rows: with a hundred values the whole of it took a laptop's panel and left no room for the sliders; all of it where COPY
  // could not copy it and it is to be selected by hand)
  line.style.cssText = 'flex:none;margin:6px 10px;max-height:37px;overflow:hidden;font-size:9px;letter-spacing:.02em;line-height:1.35;color:#ffd9f4;word-break:break-word;user-select:text;-webkit-user-select:text;';
  // (the skies' line: over the list, not in it, so that it is there however far the list is dragged and when it is folded)
  const top = document.createElement('div');
  top.style.cssText = 'flex:none;padding:0 10px 4px;';
  if (!sky) top.style.display = 'none';
  box.append(head, top, list, line, mark);

  // (the line to send back: it is also what the address takes, ?set=glow:0.9,haze1:400)
  // (the sky before the rest: a theme's own values come with it, src/sky/themes.js, and the line's over them)
  const text = () => (sky ? `sky:${get('sky')},` : '') + rows.map(([k, , , , step]) => `${k}:${+(+get(k)).toFixed(digits(step))}`).join(',');
  const draws = [];
  const show = () => {
    for (const d of draws) d();
    line.textContent = text();
  };
  // a slider in `to`: from lo to hi by step, read and put by its own two functions, `say` what stands at its right
  function slider(to, label, lo, hi, step, read, write, say) {
    const row = document.createElement('div');
    row.style.cssText = 'padding:3px 0 2px;';
    row.innerHTML = `<div style="display:flex;justify-content:space-between;margin-bottom:2px"><span>${label}</span><span data-v style="color:#2ff3ff"></span></div>`
      + '<div data-t style="position:relative;height:16px;border-radius:999px;background:rgba(255,255,255,.14);overflow:hidden;cursor:pointer"><div data-f style="position:absolute;left:0;top:0;bottom:0;background:#ff2bd6;border-radius:999px"></div></div>';
    const track = row.querySelector('[data-t]'), fill = row.querySelector('[data-f]'), val = row.querySelector('[data-v]');
    draws.push(() => { const v = read(); fill.style.width = `${Math.min(100, Math.max(0, (v - lo) / (hi - lo) * 100))}%`; val.textContent = say(v); });
    const at = (e) => {
      const r = track.getBoundingClientRect();
      const v = lo + Math.min(1, Math.max(0, (e.clientX - r.left) / Math.max(1, r.width))) * (hi - lo);
      write(Math.round(v / step) * step);
      show();
    };
    // (while a slider is held the rest of the panel all but goes, so that what it changes is seen behind it)
    let held = false;
    const hold = (h) => {
      held = h;
      box.style.background = h ? 'rgba(20,10,34,.12)' : BACK;
      for (const el of [head, line, mark, ...top.children, ...list.children]) if (el !== row) el.style.opacity = h ? '0.1' : '';
    };
    track.addEventListener('pointerdown', (e) => { hold(true); track.setPointerCapture?.(e.pointerId); at(e); e.preventDefault(); e.stopPropagation(); });
    track.addEventListener('pointermove', (e) => { if (held) at(e); });
    for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) track.addEventListener(ev, () => { if (held) hold(false); });
    to.append(row);
    return track;
  }
  for (const [k, label, lo, hi, step] of rows) slider(list, label, lo, hi, step, () => +get(k), (v) => put(k, v), (v) => v.toFixed(digits(step)));
  const pick = (i) => { if (sky.list[i] !== get('sky')) { put('sky', sky.list[i]); skies.keep(sky.list[i]); } };
  if (sky) {
    // (a sky's own values come in over a second and a half, here and by the SKY pill, so what the sliders say is written again meanwhile)
    let seen = get('sky'), till = 0;
    setInterval(() => { if (get('sky') !== seen) { seen = get('sky'); till = performance.now() + 2500; } if (performance.now() < till) show(); }, 250);
    const n = sky.list.length, at = () => sky.list.indexOf(get('sky'));
    const track = slider(top, sky.label, 0, n - 1, 1, at, (i) => pick(i), (i) => sky.names[get('sky')] + (i < 0 ? '' : ` · ${i + 1}/${n}`));
    track.dataset.sky = '';
    track.style.height = phone ? '26px' : '20px';
    // (its stops, and at both ends an arrow to press for the one before and the next, round and round)
    for (let i = 1; i < n - 1; i++) { const d = document.createElement('div'); d.style.cssText = `position:absolute;top:35%;bottom:35%;width:2px;margin-left:-1px;left:${i / (n - 1) * 100}%;background:rgba(255,255,255,.5);pointer-events:none;`; track.append(d); }
    const wrap = document.createElement('div');
    wrap.style.cssText = 'display:flex;align-items:center;gap:6px;';
    track.replaceWith(wrap);
    track.style.flex = '1';
    const arrow = (t, d, say) => {
      const b = document.createElement('button');
      b.textContent = t; b.title = say; b.dataset.step = d;
      b.style.cssText = `${pill}flex:none;letter-spacing:0;font-size:12px;line-height:1;padding:${phone ? '7px 13px' : '4px 9px'};`;
      b.addEventListener('click', () => { b.blur(); pick((Math.max(0, at()) + d + n) % n); show(); });
      return b;
    };
    wrap.append(arrow('‹', -1, 'The one before'), track, arrow('›', 1, 'The next'));
  }
  // (a long list on a low screen: dragged up and down by its labels)
  let dragY = null;
  list.addEventListener('pointerdown', (e) => { if (!e.target.closest('[data-t]')) dragY = e.clientY + list.scrollTop; });
  list.addEventListener('pointermove', (e) => { if (dragY !== null) { list.scrollTop = dragY - e.clientY; bar(); } });
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) list.addEventListener(ev, () => { dragY = null; });
  list.addEventListener('wheel', (e) => { list.scrollTop += e.deltaY; bar(); e.stopPropagation(); }, { passive: true });
  addEventListener('resize', bar);

  let folded = false;
  const fold = (f) => {
    folded = f;
    list.style.display = line.style.display = f ? 'none' : '';
    for (const b of head.querySelectorAll('[data-a="reset"], [data-a="copy"]')) b.style.display = f ? 'none' : '';
    head.querySelector('[data-a="fold"]').textContent = f ? 'SHOW' : 'HIDE';
    box.style.width = f && !sky ? 'auto' : phone ? '270px' : '250px';
    bar();
  };
  head.addEventListener('click', (e) => {
    const a = e.target.closest('button')?.dataset.a;
    // (a button pressed would keep the keyboard: the next Space would press it again, and no key would reach the car)
    e.target.closest('button')?.blur();
    if (a === 'fold') fold(!folded);
    else if (a === 'reset') { for (const k in first) put(k, first[k]); if (sky) skies.keep(first.sky); show(); }
    else if (a === 'copy') {
      const t = text(), b = e.target.closest('button');
      (navigator.clipboard?.writeText(t) || Promise.reject()).then(() => { b.textContent = 'COPIED'; }, () => { b.textContent = 'SELECT IT'; line.style.maxHeight = 'none'; bar(); }).finally(() => setTimeout(() => { b.textContent = 'COPY'; }, 1400));
    }
    e.stopPropagation();
  });
  // (nothing done on the panel reaches the game under it)
  for (const ev of ['pointerdown', 'mousedown', 'touchstart', 'click', 'dblclick']) box.addEventListener(ev, (e) => e.stopPropagation());
  document.body.append(box);
  show();
  fold(phone);
  return { box, text, fold, show };
}
