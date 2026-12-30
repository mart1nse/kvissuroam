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
// The rest is in six groups that fold by their names, shut at first, which are open kept in the browser; the name of the group one is in stays at
// the list's top, to fold it from wherever one is. The box over them finds sliders by the beginnings of words (`words` below): while something is
// typed only what it finds is there, each under its group's name, which pressed opens that whole group. Enter gives the keys back to the car, Escape
// empties the box too.
//
// Its sliders are its own, not the browser's: the page takes every finger's move for itself (no scrolling, no zoom:
// main.js), which would hold a browser's slider still on a phone.

// The groups that fold (Martin, 26 Dec 2026: "put them into roughly 5-6 collapsale logical groups for eassier navigation with a searchbox on
// top"), each with a few small headings in it; a slider: name, label, from, to, step and the words the search box finds it by beside its label
// and its name; and, where each stop is a kind and no amount, what each is called. A new value goes into the part it belongs to, not at the end (tools/tune-test.mjs: none twice, none without a home).
export const GROUPS = [
  ['PICTURE AND LENS', [
    ['COLOUR', [
      ['curve', 'CONTRAST', 0, 0.9, 0.02],
      ['sat', 'COLOUR', 0.7, 1.5, 0.01, 'saturation'],
      ['green', 'CALM THE GREEN', 0, 0.7, 0.02, 'saturation'],
      ['print', 'CINEMA PRINT COLOURS', 0, 1, 0.05, 'film'],
      ['dusk', 'DUSK (DARKER SCENE)', 0, 0.95, 0.05, 'night brightness exposure'],
    ]],
    ['GRAIN AND CORNERS', [
      ['vig', 'DARK CORNERS', 0, 1.4, 0.02, 'vignette edges'],
      ['grain', 'GRAIN', 0, 0.08, 0.002],
      ['filmg', 'FILM GRAIN SHAPE', 0, 1, 0.05],
      ['fringe', 'LENS FRINGE', 0, 2, 0.05, 'chromatic'],
    ]],
    ['GLOW', [
      ['glow', 'GLOW', 0, 2, 0.05, 'bloom'],
      ['knee', 'GLOW STARTS AT', 0.4, 1, 0.01],
      ['spread', 'GLOW WIDTH', 0, 1, 0.05, 'bloom'],
      ['halo', 'WARM RIM ROUND LIGHTS (HALATION)', 0, 2, 0.05, 'film'],
      ['lens', 'LENS STREAK', 0, 2, 0.05, 'flare'],
    ]],
    ['BLUR', [
      ['blur', 'SPEED BLUR', 0, 2, 0.05, 'motion'],
      ['dof', 'LENS BLUR', 0, 2, 0.05, 'depth focus'],
      ['lenstype', 'LENS TYPE (0 CREAMY, 1 SWIRL, 2 BUBBLES)', 0, 2, 1],
      ['btone', 'BLUR DARKER', 0, 1, 0.05],
      ['bgrain', 'BLUR GRAIN', 0, 4, 0.05],
      ['bgsize', 'BLUR GRAIN SIZE', 0.5, 6, 0.1],
      ['droad', 'ROAD KEPT SHARPER', 0, 6, 0.25, 'blur focus'],
      ['dahead', 'AHEAD KEPT SHARPER', 0, 1, 0.05, 'blur focus'],
      ['dside', 'SIDES BLURRED MORE', 0, 2, 0.05, 'focus'],
    ]],
  ]],
  ['SKY, SUN AND CLOUDS', [
    ['SKY', [
      ['amber', 'SKY WARMTH (AMBER)', 0, 1, 0.05, 'colour orange'],
      ['cloud', 'CLOUD BAND', 0, 1.2, 0.05, 'evening'],
      ['skyold', 'OLD SKY COLOURS (STYLE 0)', 0, 1, 0.05],
      ['bow', 'RAINBOW', 0, 2, 0.05],
      ['moonf', "MOON'S SEAS AND HILLS", 0, 1.5, 0.05, 'face disc patches craters oceans'],
      ['moonn', 'NORTHERN LIGHTS BEFORE THE MOON', 0, 1.8, 0.05, 'aurora veil disc front'],
    ]],
    ['SUN AND ITS RAYS', [
      ['sunh', 'SUN HEIGHT', 10, 70, 1, 'shadows'],
      ['shaft', 'SUN SHAFTS', 0, 5, 0.05, 'god light'],
      ['srays', 'SUN RAYS (TREES ETC)', 0, 3, 0.05, 'light'],
      ['crays', 'CLOUD SUN RAYS', 0, 3, 0.05, 'light'],
      ['mrays', 'MIST SUN RAYS', 0, 3, 0.05, 'light'],
      ['airsun', 'LIGHT BETWEEN TREES', 0, 4, 0.1],
    ]],
    ['LOW CLOUDS', [
      ['lowc', 'LOW CLOUDS', 0, 3, 0.05],
      ['lowh', 'CLOUD HEIGHT', 5, 120, 1, 'low'],
      ['lowt', 'CLOUD SEE-THROUGH', 0, 1, 0.05, 'transparency'],
      ['lowsat', 'CLOUD COLOUR (0 GREY)', 0, 2.5, 0.05, 'saturation grey'],
    ]],
    ['CLOUDS BY THEIR HEIGHT', [
      ['g_roll', 'ROLL CLOUDS (0.5 KM UP)', 0, 1, 0.05],
      ['ccum', 'HEAPED CLOUDS (1 KM UP)', 0, 1, 0.05],
      ['g_wave', 'BREAKING WAVES (3 KM UP)', 0, 1, 0.05],
      ['calto', 'MEDIUM CLOUDS (3.6 KM UP)', 0, 1, 0.05],
      ['g_jelly', 'JELLYFISH CLOUDS (5 KM UP)', 0, 1, 0.05],
      ['ccir', 'HIGH CLOUDS (8.5 KM UP)', 0, 1, 0.05],
      ['g_mares', "MARES' TAILS (9 KM UP)", 0, 1, 0.05],
      ['g_storm', 'STORMS (TO 12 KM)', 0, 1, 0.05],
      ['g_mother', 'SUPERCELL (TO 12 KM)', 0, 1, 0.05],
      ['g_nacre', 'MOTHER OF PEARL (20 KM UP)', 0, 1, 0.05],
    ]],
  ]],
  ['FOG, MIST AND STEAM', [
    ['HAZE', [
      ['haze0', 'HAZE FROM (M)', 0, 400, 5, 'distance'],
      ['haze1', 'HAZE TO (M)', 80, 1500, 10, 'distance view reach'],
      ['haze2', 'FAR TREES KEPT TO (M)', 0, 1500, 10, 'distance view reach'],
      ['ftone', 'FAR ROWS HELD', 0, 0.95, 0.05, 'trees woods distance'],
      ['bhaze', 'BACK-SUN HAZE', 0, 2, 0.05],
      ['bcool', 'BACK-SUN HAZE COOL', 0, 1, 0.02],
    ]],
    ['FOG', [
      ['mist', 'FOG AROUND', 0, 0.8, 0.02],
      ['fdark', 'FOG DARKNESS', 0, 0.9, 0.05, 'brightness'],
      ['fsat', 'FOG COLOUR (0 GREY)', 0, 1.5, 0.05, 'saturation'],
      ['fgrain', 'FOG GRAIN', 0, 1, 0.05],
      ['fshadow', 'FOG SHADOWS', 0, 3, 0.05],
      ['fslit', 'FOG SHADOW LIGHT', 0, 1, 0.05],
    ]],
    ['LOW AND MEDIUM MIST', [
      ['gmist', 'LOW MIST', 0, 1, 0.05],
      ['gmsize', 'LOW MIST SIZE', 0.3, 3, 0.05],
      ['gmwide', 'LOW MIST WIDTH', 0.3, 4, 0.05],
      ['gmmid', 'MEDIUM MIST', 0, 1, 0.05],
      ['gmmidh', 'MEDIUM MIST FLOOR', 0, 20, 0.5],
      ['gmmidv', 'MEDIUM MIST HEIGHT MIX', 0, 1.2, 0.05],
      ['gmmidsz', 'MEDIUM MIST SIZE', 0.3, 3, 0.05],
      ['mdark', 'MIST DARKNESS', 0, 0.9, 0.05, 'brightness'],
      ['msat', 'MIST COLOUR (0 GREY)', 0, 2.5, 0.05, 'saturation'],
    ]],
    ['DAMP AIR AND STEAM', [
      ['creep', 'CREEPING MIST', 0, 3, 0.05, 'fog'],
      ['airdeep', 'STREET FADES IN LAYERS', 0, 3, 0.05, 'fog mist air'],
      ['airlight', 'LIGHT IN THE DAMP AIR', 0, 3, 0.05, 'lamps fog mist'],
      ['carmist', 'CAR CUTS THE MIST', 0, 1, 0.05],
      ['roofmist', 'SCARVES OVER THE ROOFS', 0, 3, 0.05, 'mist fog houses'],
      ['river', 'MIST ON THE WATER', 0, 2.5, 0.05, 'fog sea'],
      ['steam', 'STEAM', 0, 2.5, 0.05, 'covers drains chimneys smoke'],
    ]],
  ]],
  ['LIGHT, SHADE AND HOUSES', [
    ['LAMPS AND LIT WINDOWS', [
      ['lamps', 'STREET LAMPS', 0, 4, 0.1, 'night light'],
      ['leafy', 'LAMPLIGHT THROUGH LEAVES', 0, 2, 0.05, 'trees shadows'],
      ['litwin', 'LIT WINDOWS', 0, 1.5, 0.05, 'houses rooms night'],
      ['rooms', 'LIT WINDOWS (FINLAND)', 0, 1, 0.02, 'houses night'],
      ['flood', 'FLOODLIGHTS', 0, 2.5, 0.05, 'light landmarks night'],
      ['nglow', 'NORTHERN LIGHT ON THE TOWN', 0, 2.5, 0.05, 'aurora houses'],
    ]],
    ['SUN PATCHES AND SHADE', [
      ['dapple', 'SUN DAPPLE (GROUND)', 0, 2, 0.05, 'shadows leaves trees'],
      ['cshade', 'CLOUD SHADOWS', 0, 2, 0.05, 'ground'],
      ['corner', 'CORNER SHADE', 0, 2, 0.05, 'dark ambient'],
      ['feet', "SHADE AT THINGS' FEET", 0, 1.5, 0.05, 'dirt dark'],
      ['deep', 'WIDE SHADE (STREETS, BARRIERS)', 0, 3, 0.05, 'dark corner'],
      ['fall', 'STREETS DARKER BELOW', 0, 3, 0.05, 'shade houses'],
      ['soft', 'FAR SHADOWS SOFTER', 0, 2, 0.05, 'shade moon'],
    ]],
    ['HOUSES', [
      ['glass', 'WINDOW MIRRORS', 0, 4, 0.05, 'houses reflection'],
      ['glasso', 'OTHER GLASSY PARTS', 0, 4, 0.05, 'houses mirrors reflection'],
      ['along', 'WALLS NOT FLAT', 0, 3, 0.05, 'houses shade tone facade'],
      ['wear', 'WORN WALLS', 0, 2, 0.05, 'houses dirt old'],
      ['edges', 'WORN EDGES', 0, 3, 0.05, 'kerbs houses'],
    ]],
  ]],
  ['CAR, ROAD AND WATER', [
    ["THE CAR'S MIRROR", [
      ['mirror', 'CAR PAINT MIRRORS', 0, 4, 0.1, 'reflection'],
      ['rroad', 'REAR ROAD MIRROR', 0, 6, 0.1, 'car paint back reflection'],
      ['sroad', 'SIDE ROAD MIRROR', 0, 6, 0.1, 'car paint reflection'],
      ['froad', 'FRONT ROAD MIRROR', 0, 6, 0.1, 'car paint reflection'],
      ['topsky', 'TOP SKY MIRROR', 0, 4, 0.05, 'car paint roof bonnet reflection'],
    ]],
    ["THE CAR'S LIGHT AND SHADE", [
      ['clights', 'CAR LIGHTS', 0, 2, 0.05, 'headlights brake lamps'],
      ['clworld', 'LAMPS ON THE WORLD', 0, 2, 0.05, 'headlights front lights mirror walls windows signs shadows'],
      ['clstone', 'STONES IN CAR LIGHT', 0, 2, 0.05, 'headlights grain grainy stones tarmac road light'],
      ['clrays', 'CAR LIGHT BEAMS', 0, 3, 0.05, 'headlights brake lamps rays glow air fog mist dust leaves smoke'],
      ['cdapple', 'CAR SUN DAPPLE', 0, 2, 0.05, 'shadows paint'],
      ['cshadow', 'SHADE UNDER CARS', 0, 1, 0.05, 'cars shadow tyres'],
      ['carao', 'CAR SHADING (CORNERS, ARCHES)', 0, 2, 0.05, 'dark ambient'],
      ['carlow', 'CAR SHADING LOW PARTS (BUMPERS, SILLS)', 0, 4, 0.05, 'dark ambient'],
      ['carshade', 'CAR SHADE DIM (TREES, BRIDGES)', 0, 2, 0.05, 'dark'],
    ]],
    ['ROAD', [
      ['gloss', 'ROAD SHEEN', 0, 5, 0.1, 'tarmac asphalt mirror'],
      ['streak', 'SUN STREAK ON ROAD', 0, 3, 0.05, 'tarmac gloss light'],
      ['moonc', 'MOON SHINE', 0, 5, 1, 'road colour reflection streak silver blue green violet copper', ['A · WARM CREAM', 'B · SILVER', 'C · SILVER, BLUE', 'D · SILVER, GREEN', 'E · ROSE, VIOLET', 'F · COPPER']],
      ['lgloss', 'SHEEN ON THE RACING LINE', 0, 1.5, 0.05, 'tarmac road gloss race track'],
      ['film', 'TARMAC MIRROR (THIN)', 0, 1, 0.05, 'road asphalt reflection wet'],
      ['pfilm', 'PAVING MIRROR (THIN)', 0, 3, 0.05, 'pavement setts slabs tiles stones reflection'],
      ['line', 'MIRROR ON THE RACING LINE', 0, 2, 0.05, 'road tarmac race track'],
      ['rough', 'MIRROR TEXTURE (STONES)', 0, 1, 0.05, 'road tarmac grit'],
      ['patch', 'MIRROR PATCHINESS (BROAD)', 0, 1, 0.05, 'road tarmac'],
      ['drycap', 'DRY ROAD CAP', 0, 1, 0.05, 'tarmac mirror'],
      ['stone', 'STONE DEPTH (PAVING)', 0, 3, 0.05, 'setts cobbles tiles pavement'],
      ['rwear', 'WORN WHEEL TRACKS AND CRACKS', 0, 2, 0.05, 'road tarmac asphalt ruts street'],
      ['rpaint', 'WORN ROAD PAINT', 0, 2, 0.05, 'lines markings crossings street'],
      ['rwater', 'WATER IN THE WHEEL TRACKS', 0, 1, 0.05, 'rain wet road puddles riga'],
      ['gravel', 'DAMP GRAVEL (SUPERMOTO)', 0, 1.5, 0.05, 'wet'],
      ['gpatch', 'GRAVEL CHARACTER', 0, 2, 0.05, 'road patches'],
      ['nrails', 'SKY IN THE RAILS', 0, 2, 0.05, 'tram train mirror reflection aurora'],
    ]],
    ['WET STREETS AND WATER', [
      ['rain', 'STREETS WET AFTER RAIN', 0, 1.3, 0.05, 'puddles damp road tarmac'],
      ['wetk', 'WET STREETS MIRROR', 0, 3, 0.05, 'reflection rain road puddles'],
      ['wets', 'WET STREETS: LONG LIGHTS', 0, 3, 0.05, 'lamps streaks rain reflection'],
      ['wleaf', 'WET FALLEN LEAVES', 0, 3, 0.05, 'ground rain'],
      ['damp', 'DAMP PATCHES (TARMAC)', 0, 1.5, 0.05, 'wet road puddles'],
      ['nwater', 'NORTHERN LIGHTS IN THE WATER', 0, 1, 0.05, 'aurora mirror reflection sea river'],
    ]],
  ]],
  ['TREES, GRASS AND GROUND', [
    ['TREES', [
      ['tcon', 'TREE CONTRAST', 0.3, 1.5, 0.05, 'shadows'],
      ['tsat', 'TREE COLOUR', 0, 1.5, 0.05, 'saturation green'],
      ['tfit', 'TREES IN THE AIR', 0, 0.6, 0.02, 'haze veil'],
      ['autumn', 'AUTUMN (GOLD LEAVES)', 0, 4, 0.05, 'trees yellow'],
      ['bare', 'THINNER CROWNS', 0, 1.5, 0.05, 'trees leaves'],
    ]],
    ['GRASS AND GROUND', [
      ['mgreen', 'MAJORAADI GREEN', 0, 1.5, 0.05, 'grass gravel road'],
      ['mvary', 'TURF VARIETY', 0, 1.5, 0.05, 'grass colour'],
      ['dew', 'DAMP GRASS', 0, 1.5, 0.05, 'wet mirror lawn'],
      ['dewamt', 'DAMP GRASS (AMOUNT)', 0, 1, 0.05, 'wet lawn'],
      ['puddle', 'GRASS PUDDLES', 0, 1.5, 0.05, 'wet water mirror'],
      ['pudamt', 'GRASS PUDDLES (AMOUNT)', 0, 1, 0.05, 'wet water'],
      ['wfloor', 'FLOOR TO THE TRACK', 0, 2, 0.05, 'woods forest undergrowth litter'],
      ['mfloor', 'FIELD LITTER', 0, 2, 0.05, 'grass'],
    ]],
    ['IN THE AIR', [
      ['leaves', 'DRIFTING LEAVES', 0, 1, 0.05, 'trees falling autumn'],
      ['dust', 'DUST AMOUNT', 0, 4, 0.1, 'air sun'],
      ['speck', 'DUST SIZE', 0.1, 1.5, 0.05, 'air'],
    ]],
  ]],
];

const ROWS = GROUPS.flatMap(([, parts]) => parts.flatMap(([, rows]) => rows));

// What the search box finds: the sliders with a word that begins as each typed one does, in the label, the name or the words beside them; where none
// has, all of a part (WET STREETS AND WATER) or a group of that name.
const words = (t) => t.toLowerCase().split(/[^a-z0-9]+/).filter(Boolean);
const begins = (typed, t) => { const has = words(t); return typed.every((w) => has.some((h) => h.startsWith(w))); };
export function search(typed) {
  const q = words(typed);
  const pick = (name) => new Set(GROUPS.flatMap(([g, parts]) => parts.flatMap(([p, rows]) => rows.filter((r) => begins(q, name(r, p, g))).map((r) => r[0]))));
  for (const name of [(r) => `${r[1]} ${r[0]} ${r[5] || ''}`, (r, p) => p, (r, p, g) => g]) { const found = pick(name); if (found.size) return found; }
  return new Set();
}

// get(name), put(name, value): the look's values by name (main.js's lookGet and lookPut; a value this page does not
// have reads undefined and gets no slider); phone: the panel in the middle of the bottom edge, folded (the thumbs have
// both sides), else down the right; skies: { names, list, label, keep }, the names of the look's `sky` by number, the numbers this page
// goes through, what their line is called, and keep(number), which writes the pick into the address
// base(name): the page's own value of what a place wears a look of its own over (src/placelook.js), again(): the place takes all of it back
export function createTune({ get, put, base = get, again = null, phone = false, skies = null }) {
  const rows = ROWS.filter(([k]) => get(k) !== undefined);
  const sky = skies && get('sky') !== undefined ? skies : null;
  const first = Object.fromEntries((sky ? ['sky'] : []).concat(rows.map(([k]) => k)).map((k) => [k, base(k)]));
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
  // (the search box; its text can be typed on an iPhone only where it can be selected)
  const seek = document.createElement('div');
  seek.style.cssText = `position:relative;flex:none;margin:${phone ? 9 : 0}px 10px 6px;`;
  seek.innerHTML = `<style>#tune [data-q]::placeholder{color:rgba(255,255,255,.65)}</style><input data-q type="text" placeholder="SEARCH" aria-label="Search the sliders" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="search" maxlength="40" style="width:100%;padding:${phone ? '6px 30px 6px 11px' : '5px 28px 5px 11px'};border:1px solid rgba(47,243,255,.35);border-radius:999px;outline:none;background:rgba(255,255,255,.08);color:#fff;font:inherit;font-size:11px;letter-spacing:.08em;user-select:text;-webkit-user-select:text">`
    + '<button data-x title="Empty the search box" style="position:absolute;right:2px;top:0;bottom:0;width:26px;border:none;background:none;color:#fff;font-size:15px;line-height:1;padding:0;cursor:pointer;display:none">×</button>';
  const find = seek.querySelector('[data-q]'), empty = seek.querySelector('[data-x]');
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
  // could not copy it and it is to be selected by hand; a phone, a hand's breadth high, shows it only then)
  let wanted = !phone;
  line.style.cssText = 'flex:none;margin:6px 10px;max-height:37px;overflow:hidden;font-size:9px;letter-spacing:.02em;line-height:1.35;color:#ffd9f4;word-break:break-word;user-select:text;-webkit-user-select:text;';
  // (the skies' line: over the list, not in it, so that it is there however far the list is dragged and when it is folded)
  const top = document.createElement('div');
  top.style.cssText = 'flex:none;padding:0 10px 4px;';
  if (!sky) top.style.display = 'none';
  // (a phone's panel stands on its head: there the search box comes after the list to be over it)
  box.append(head, top, ...(phone ? [list, seek] : [seek, list]), line, mark);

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
      for (const el of [head, seek, line, mark, ...top.children, ...list.querySelectorAll('[data-g], [data-p], [data-k]')]) if (el !== row) el.style.opacity = h ? '0.1' : '';
    };
    track.addEventListener('pointerdown', (e) => { hold(true); track.setPointerCapture?.(e.pointerId); at(e); e.preventDefault(); e.stopPropagation(); });
    track.addEventListener('pointermove', (e) => { if (held) at(e); });
    for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) track.addEventListener(ev, () => { if (held) hold(false); });
    to.append(row);
    return track;
  }

  // the groups, each a name to press and under it its parts with their sliders; what this page has none of is left out
  const OPEN = 'kvissuroam.tuneopen';
  let open = new Set();
  try { open = new Set((localStorage.getItem(OPEN) || '').split('|').filter(Boolean)); } catch {}
  const here = new Set(rows.map(([k]) => k)), groups = [];
  const div = (to, css) => { const d = document.createElement('div'); d.style.cssText = css; to.append(d); return d; };
  for (const [name, all] of GROUPS) {
    const some = all.map(([p, rs]) => [p, rs.filter(([k]) => here.has(k))]).filter(([, rs]) => rs.length);
    if (!some.length) continue;
    const el = div(list, '');
    const cap = div(el, `position:sticky;top:0;z-index:1;display:flex;align-items:center;gap:6px;margin:0 -4px 2px;padding:${phone ? 8 : 5}px 6px ${phone ? 8 : 5}px 8px;border-radius:8px;background:rgb(45,25,72);color:#ff9fd0;cursor:pointer;`);
    cap.dataset.g = name;
    cap.innerHTML = `<span style="flex:1">${name}</span><span data-n style="color:#2ff3ff"></span><span data-c style="width:6px;height:6px;margin:0 3px;border:solid #ff9fd0;border-width:0 2px 2px 0"></span>`;
    const body = div(el, 'padding-bottom:6px;');
    const parts = some.map(([p, rs]) => {
      const title = div(body, 'padding:7px 0 1px;font-size:9px;letter-spacing:.16em;color:rgba(255,255,255,.55);');
      title.textContent = p; title.dataset.p = '';
      return { title, rows: rs.map(([k, label, lo, hi, step, , says]) => { const r = slider(body, label, lo, hi, step, () => +get(k), (v) => put(k, v), (v) => (says ? says[Math.round(v)] : v.toFixed(digits(step)))).parentElement; r.dataset.k = k; return [k, r]; }) };
    });
    groups.push({ name, el, cap, body, parts });
  }
  const none = div(list, 'display:none;padding:8px 0 6px;line-height:1.5;color:#ffd9f4;');
  const asked = () => (words(find.value).length ? find.value : '');
  // (what of the list shows: the open groups, or while something is typed what it finds)
  const lay = () => {
    const q = asked(), all = q ? search(q) : null, found = all && new Set([...all].filter((k) => here.has(k)));
    for (const g of groups) {
      let n = 0;
      for (const p of g.parts) {
        for (const [k, r] of p.rows) { const on = !found || found.has(k); r.style.display = on ? '' : 'none'; if (on) n++; }
        p.title.style.display = found ? 'none' : '';
      }
      const up = found ? n > 0 : open.has(g.name);
      g.el.style.display = found && !n ? 'none' : '';
      g.body.style.display = up ? '' : 'none';
      g.cap.querySelector('[data-n]').textContent = n;
      g.cap.querySelector('[data-c]').style.transform = up ? 'translateY(2px) rotate(-135deg)' : 'translateY(-2px) rotate(45deg)';
    }
    // (a value of another city's pages has no slider here: said, not only nothing shown)
    none.style.display = found && !found.size ? '' : 'none';
    if (found && !found.size) none.textContent = all.size ? `NOT ON THIS CITY'S PAGE: ${ROWS.filter(([k]) => all.has(k)).map(([, label]) => label).slice(0, 6).join(', ')}` : 'NOTHING BY THAT NAME';
    empty.style.display = find.value ? '' : 'none';
    bar();
  };
  const topOf = (g) => g.el.offsetTop - list.offsetTop;
  let dragged = false;      // (the list pulled up or down by a group's name: no press of it)
  list.addEventListener('click', (e) => {
    const g = groups.find((it) => it.cap.contains(e.target));
    if (!g || dragged) return;
    const was = !asked() && open.has(g.name);
    if (was) open.delete(g.name); else open.add(g.name);
    try { localStorage.setItem(OPEN, [...open].join('|')); } catch {}
    find.value = '';
    lay();
    list.scrollTop = was ? Math.min(list.scrollTop, topOf(g)) : topOf(g);
    bar();
  });
  const typed = () => { lay(); list.scrollTop = 0; bar(); };
  find.addEventListener('input', typed);
  // (what is typed is not the car's; a key let go still is, or one held as the box was pressed would drive on)
  find.addEventListener('keydown', (e) => {
    e.stopPropagation();
    if (e.key === 'Escape' && find.value) { find.value = ''; typed(); }
    if (e.key === 'Enter' || e.key === 'Escape') { e.preventDefault(); find.blur(); }
  });
  empty.addEventListener('click', () => { empty.blur(); find.value = ''; typed(); });
  // (a press anywhere else gives the keys back to the car: a slider's own press would leave them here)
  addEventListener('pointerdown', (e) => { if (e.target !== find) find.blur(); }, true);
  // (a phone's keyboard takes the lower half of the screen: the panel is at the top while one types, and goes back once the press that ended it is over)
  let back = 0;
  const lift = (up) => {
    if (!phone) return;
    box.style.top = up ? '8px' : ''; box.style.bottom = up ? 'auto' : '8px';
    line.style.display = up || folded || !wanted ? 'none' : '';
    bar();
  };
  find.addEventListener('focus', () => { clearTimeout(back); find.style.borderColor = '#2ff3ff'; lift(true); });
  find.addEventListener('blur', () => { find.style.borderColor = 'rgba(47,243,255,.35)'; clearTimeout(back); back = setTimeout(lift, 300, false); });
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
  let dragY = null, downY = 0;
  list.addEventListener('pointerdown', (e) => { dragged = false; downY = e.clientY; if (!e.target.closest('[data-t]')) dragY = e.clientY + list.scrollTop; });
  list.addEventListener('pointermove', (e) => { if (dragY !== null) { if (Math.abs(e.clientY - downY) > 6) dragged = true; list.scrollTop = dragY - e.clientY; bar(); } });
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) list.addEventListener(ev, () => { dragY = null; });
  list.addEventListener('wheel', (e) => { list.scrollTop += e.deltaY; bar(); e.stopPropagation(); }, { passive: true });
  addEventListener('resize', bar);

  let folded = false;
  const fold = (f) => {
    folded = f;
    list.style.display = seek.style.display = f ? 'none' : '';
    line.style.display = f || !wanted ? 'none' : '';
    if (f) { find.blur(); lift(false); }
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
    else if (a === 'reset') { for (const k in first) put(k, first[k]); again?.(); if (sky) skies.keep(first.sky); show(); }
    else if (a === 'copy') {
      const t = text(), b = e.target.closest('button');
      (navigator.clipboard?.writeText(t) || Promise.reject()).then(() => { b.textContent = 'COPIED'; }, () => { b.textContent = 'SELECT IT'; wanted = true; line.style.display = ''; line.style.maxHeight = 'none'; bar(); }).finally(() => setTimeout(() => { b.textContent = 'COPY'; }, 1400));
    }
    e.stopPropagation();
  });
  // (nothing done on the panel reaches the game under it)
  for (const ev of ['pointerdown', 'mousedown', 'touchstart', 'click', 'dblclick']) box.addEventListener(ev, (e) => e.stopPropagation());
  document.body.append(box);
  show();
  lay();
  fold(phone);
  return { box, text, fold, show };
}
