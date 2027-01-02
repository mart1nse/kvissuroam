// Which city's world this page plays in (Martin, 28 Nov 2026: Tallinn, "build the new room (tln=1) with all of its
// logic"). Behind ?tln=1 until its launch, open to all since: the start screen offers the two cities, and picking
// Tallinn loads the page again as Tallinn (its own map in public/data/tln/, its own server room with its own lap times and races, and its
// own circuit: Pirita-Kose-Kloostrimetsa). With ?tln=0 every page is Tartu, as before the launch.
//
// The city a page is in comes from ?city=tallinn, or else from the last city picked in this browser (only with the
// choice of city on). Everything that differs between the cities asks here: the map files (DATA), the server room (api, wsCity),
// and whether Tartu's hand-built places, the Majoraadi stage and the drag strip are made at all (TARTU).
import './lighter.js';                         // (first of all: it may take parts of the look out of the address)
import './highword.js';                        // (before GRAPHICS is asked for: HIGH that did badly last time is AUTO again)
import { goPage } from './iphone.js';
import { COARSE_FILE, VEC_FILE, VEC_PACK } from './world/vecpack.js';
import { CHIP } from './chips.js';
import { TOUCH as TOUCH_PAGE } from './touch.js';
const q = new URLSearchParams(location.search);
const KEY = 'kvissuroam.city';
const stored = () => { try { return localStorage.getItem(KEY); } catch { return null; } };

// Tallinn opened to everyone at its launch (Martin, Dec 2026): the choice of city is on for every page, ?tln=0 is the
// off switch (a page of Tartu alone, as before the launch).
export const TLN_FLAG = q.get('tln') !== '0';

// Tallinn's launch started its boards clean (the Tallinn lobby's one-off cleanup-tallinn-launch in worker/index.js;
// the test laps before it are in the project's tallinn-launch folder). What this browser kept of Tallinn from before
// goes once, in both cities, so its own old bests do not stand beside the empty board and its queued test laps are not
// sent to the new one. (The player named 67 keeps theirs: Martin kept that name's laps on the board.)
const LAUNCH_KEY = 'kvissuroam.tallinnLaunch', LAUNCH = '1';
try {
  if (localStorage.getItem(LAUNCH_KEY) !== LAUNCH) {
    if (localStorage.getItem('kvissuroam.name') !== '67') for (const k of ['laps', 'pendingLaps', 'sentLaps', 'veloLaps', 'towerLap', 'towerJump']) localStorage.removeItem(`kvissuroam.${k}.tallinn`);
    localStorage.setItem(LAUNCH_KEY, LAUNCH);
  }
} catch { /* private mode: nothing kept */ }
// Pärnu, the third city (Martin 5 Dec 2026: "Add it as a 3rd city and the same flow of choosing track in garage ...
// Audru Circuit under city Pärnu ... under Audru=1"): the Audru circuit (Porsche Ring) on its own small map
// (public/data/prn/) with its own room, behind ?audru=1 until it opened to everyone at its launch (Martin 9 Dec 2026: "make
// all necessary additions to turn it live ... and put the version live!"). ?audru=0 is the off switch: a page of Tartu and
// Tallinn alone, as before the launch (?tln=0 switches off both other cities).
export const AUDRU_FLAG = TLN_FLAG && q.get('audru') !== '0';
// Pärnu's launch started its boards clean (the Pärnu room's one-off cleanup-parnu-launch in worker/index.js; the test laps
// before it are in the project's parnu-launch folder): this browser's own Pärnu bests and queued laps from before go once.
try {
  if (localStorage.getItem('kvissuroam.parnuLaunch') !== '1') {
    for (const k of ['laps', 'pendingLaps', 'sentLaps', 'rxLaps']) localStorage.removeItem(`kvissuroam.${k}.parnu`);
    localStorage.setItem('kvissuroam.parnuLaunch', '1');
  }
  // (and the Audru records a flagged page had seen before the launch's wipe: a new record slower than those would
  // never show as the other city's record pill, src/recnote.js)
  if (localStorage.getItem('kvissuroam.parnuRecSeen') !== '1') {
    localStorage.removeItem('kvissuroam.seenRecords.parnu');
    localStorage.setItem('kvissuroam.parnuRecSeen', '1');
  }
} catch { /* private mode: nothing kept */ }
// Rapla, the fourth city (Martin 12 Dec 2026: "rapla kardirada ... a new city rapla, add the roads of the city and
// buldings and then the kjardirada to the correct place"; he picked it behind &rapla=1): the EST1 Karting Rapla kart track at
// Ridaküla and the town (public/data/rpl/), its own room 'rapla'. Behind ?rapla=1 until it opened to everyone at its launch
// (Martin 19 Dec 2026: "delete all rapla records frmall players ... and lets switch rapla live to all players (w the rich
// look)"). ?rapla=0 is the off switch: a page of the three cities before it (?audru=0 or ?tln=0 switch it off too).
export const RAPLA_FLAG = AUDRU_FLAG && q.get('rapla') !== '0';
// Rapla's launch started its boards clean (the Rapla room's one-off cleanup-rapla-launch in worker/index.js; the test laps
// before it are in the project's rapla-launch folder): this browser's own Rapla bests, queued laps and the records it had
// seen from before go once.
try {
  if (localStorage.getItem('kvissuroam.raplaLaunch') !== '1') {
    for (const k of ['laps', 'pendingLaps', 'sentLaps', 'rxLaps', 'seenRecords']) localStorage.removeItem(`kvissuroam.${k}.rapla`);
    localStorage.setItem('kvissuroam.raplaLaunch', '1');
  }
} catch { /* private mode: nothing kept */ }
// Hämeenlinna, Finland, the fifth city and the first of another country (Martin 20 Dec 2026: "Let's go and start building
// ahvenisto and hämeenlinna ... Keep the new city hidden under fin=1 perhaps until we are satisfied with it"): the Ahvenisto
// circuit first (public/data/hml/, baked by tools/fin from the National Land Survey of Finland's open data), its own room
// 'hameenlinna'. Behind ?fin=1 until the evening of 26 Dec 2026, live for everyone since (Martin: "switch all FIN=1 additions and the
// two finland cities live! ... clear best scores/times for finland"), and with it Helsinki and whatever else waited behind that key.
// ?fin=0 is the off switch: a page of Estonia's four cities as it was before that evening.
export const FIN_FLAG = RAPLA_FLAG && q.get('fin') !== '0';
// Finland's launch started its boards clean (the two rooms' one-off cleanup-fin-launch in worker/index.js; what was driven before is in the
// project's finland-launch folder): this browser's own bests, queued laps, drift runs and the records it had seen there go once.
try {
  if (localStorage.getItem('kvissuroam.finLaunch') !== '1') {
    for (const c of ['hameenlinna', 'helsinki']) for (const k of ['laps', 'pendingLaps', 'sentLaps', 'rxLaps', 'driftRuns', 'seenRecords']) localStorage.removeItem(`kvissuroam.${k}.${c}`);
    localStorage.setItem('kvissuroam.finLaunch', '1');
  }
} catch { /* private mode: nothing kept */ }
// Helsinki with a part of Vantaa, the sixth city (Martin, 24 Dec 2026: "Start also work on a totalyl new city in finland:
// Helsinki. Under fin=1"): public/data/hel/, baked by tools/hel from the city's, the region's and the state's open data, its
// own room 'helsinki', the Helsinki Thunder street circuit of 1997 (lap id 'toome', as every city's) and Vantaa's kart track
// ('rx'). Live since the same evening.
// Riga, the seventh city and the first of Latvia (Martin, 24 Dec 2026: "lets broaden the map. Lets build Riga! New country and
// new city. Lets put it under riga=1"): public/data/riga/, baked by tools/riga, its own room 'riga', the Biķernieki circuit as
// its lap ('toome', as every city's). Behind a key of its own, ?riga=1: no other page lists it, counts it or can go there.
export const RIGA_FLAG = RAPLA_FLAG && q.get('riga') === '1';
// The garage of three countries (src/garagemap/; Martin, 26 Dec 2026: "put it behind fin=1 waiting for the live switch"): TRACKS,
// FREE ROAM and MAP with the countries as tabs. To launch it for everyone: `RAPLA_FLAG` alone here for the two keys. &garage=0 the garage of before.
export const GARAGE_MAP = (FIN_FLAG || RIGA_FLAG) && q.get('garage') !== '0';
const picked = TLN_FLAG ? (q.get('city') || stored()) : '';
export const CITY = picked === 'tallinn' ? 'tallinn' : picked === 'parnu' && AUDRU_FLAG ? 'parnu' : picked === 'rapla' && RAPLA_FLAG ? 'rapla' : picked === 'hameenlinna' && FIN_FLAG ? 'hameenlinna' : picked === 'helsinki' && FIN_FLAG ? 'helsinki' : picked === 'riga' && RIGA_FLAG ? 'riga' : 'tartu';
// The address stays plain (Martin, 1 Dec 2026, after the launch: "it adds these parts to the end. this is needed?"):
// the city a change of city put there, and the ?tln=1 of the time before the launch, come off once this browser
// remembers the city by itself, so www.linnaring.com is what shows, is shared and is bookmarked. A link with
// ?city=tallinn still opens Tallinn; where nothing can be kept (private mode) the address goes on carrying it.
try {
  if (q.get('tln') === '1' || (TLN_FLAG && q.has('city'))) {
    const u = new URL(location.href);
    if (u.searchParams.get('tln') === '1') u.searchParams.delete('tln');
    if (TLN_FLAG && u.searchParams.has('city')) {
      try { localStorage.setItem(KEY, CITY); } catch { /* kept in the address */ }
      if (stored() === CITY) u.searchParams.delete('city');
    }
    history.replaceState(history.state, '', u.pathname + u.search + u.hash);
  }
} catch { /* the address stays as it came */ }
export const TARTU = CITY === 'tartu';
export const TALLINN = CITY === 'tallinn';
export const PARNU = CITY === 'parnu';
export const RAPLA = CITY === 'rapla';
export const HML = CITY === 'hameenlinna';
export const HEL = CITY === 'helsinki';
export const RIGA = CITY === 'riga';
// (a city made with all of it from its first day, so there is no older look of it to keep: tools/hel, tools/riga)
export const BORN_NEW = HEL || RIGA;
// A computer that cannot carry the richer look (below) gets the page as it was, unless its address asks for ?rich=1 (Martin, 19 Dec 2026: "some
// older laptop user complains. was abel to play earlier, but now not": the browser's screen "has turned 3D graphics off
// for this page"). An old card that the look's programs and pictures overrun stops for a moment, the browser takes the
// page's 3D graphics away (`webglcontextlost`), the page loads again and overruns it again, and after a few such the
// browser refuses the site 3D graphics until it is restarted. So: two processor cores or 4 GB of memory or less, the
// extra low setup chosen or found slow last time (src/main.js `xlow`), or graphics lost while on screen or refused on
// this computer (`PLAIN_KEY`, set in src/main.js). Phones keep the look (they lose graphics in the background as a
// matter of course). Choosing GRAPHICS HIGH in the options forgets the mark.
export const PLAIN_KEY = 'kvissuroam.plainLook';
// The decision as a pure function of what the page knows (ChatGPT's dry plan of 21 Dec 2026, #2274: "Make saved Low honest
// ... Extract the plain-path decision into a pure function ... Match real browser state explicitly in tests"), so
// tools/plain-why-test.mjs holds every case. `webdriver` (a test browser) skips the stored marks unless the page asks
// `?realplain=1`: a test can then see the page a computer with GRAPHICS LOW saved really gets.
// `chip`: the graphics chip's kind (src/chips.js); `held`: this browser has held a level with the effects on a page with the richer
// look (24 Dec 2026, Martin: "a lot of people have regular work laptops ... smooth playin gis nr 1 priority"): built-in graphics of up to some
// 2015, a ThinkPad T440s's, get the lighter page from their first visit, not after one that crawled; what such a computer has shown it
// can carry it keeps, and MEDIUM or HIGH picked by hand is the player's word.
export function plainWhy({ rich = false, touch = false, webdriver = false, realPlain = false, mark = '', cores = 0, memory = 0, gfx = '', xlow = '', chip = '', held = false } = {}) {
  if (rich) return '';
  if (touch) return '';
  if (webdriver && !realPlain) return '';
  if (mark) return mark;
  if (gfx === 'high') return '';       // (the player's word, whatever is known of the computer; one that did badly is AUTO by the next visit: src/highword.js. 30 Dec 2026)
  if (cores > 0 && cores <= 2) return 'two processor cores';
  if (memory > 0 && memory <= 4) return `${memory} GB of memory`;
  if (gfx === 'low') return 'graphics set low';
  if (xlow) return 'slow last time';
  if (chip === 'old' && !held && (!gfx || gfx === 'auto')) return 'old graphics chip';
  return '';
}
// (the level AUTO last held here, src/quality.js: the fourth rung and up have the effects; `plain`: held on a page without the richer look;
// trees to 70 m in the ladder's name is a phone's ladder: a laptop with a touch screen had that one until 24 Dec 2026, src/touch.js)
export function heldBefore(saved) { try { const r = JSON.parse(saved || 'null'); return !!r && r.level >= 3 && !r.plain && !/\/70\/\d+$/.test(r.ladder || ''); } catch { return false; } }
const TOUCH = typeof matchMedia !== 'function' || TOUCH_PAGE;   // (as src/main.js isTouch: src/touch.js; a worker too)
export const OLD_CHIP = 'old graphics chip';
export const PLAIN_WHY = (() => {
  try {
    return plainWhy({
      rich: q.has('rich'), touch: TOUCH,
      webdriver: !!navigator.webdriver, realPlain: q.get('realplain') === '1' || q.has('chip'), mark: localStorage.getItem(PLAIN_KEY) || '',
      cores: navigator.hardwareConcurrency || 0, memory: navigator.deviceMemory || 0, gfx: localStorage.getItem('kvissuroam.gfx') || '', xlow: localStorage.getItem('kvissuroam.xlow') || '',
      chip: CHIP, held: heldBefore(localStorage.getItem('kvissuroam.gfxAuto3')),
    });
  } catch { return ''; }   // (no storage, or the car worker: nothing of the look there)
})();
// A computer that cannot carry the whole of the richer look has its light part (Martin, 28 Dec 2026, of ten ideas for "older office laptops": "i think all are good ideas. only is it
// possible to elave out riga"): the plain page's own city, its houses, trees and map as they are there, with the look's sky, haze, colours and finish over them, which weigh no more than what they
// hide. What was plain until then: over half of all visits on the office laptops of 2016 to 2021. The wholly plain page is left to the computers it was made for, whose graphics stopped under the
// look once (the mark), and to those with 4 GB of memory or less. `?lean=0` the plain page for all of them. Riga has it when its look is done: RIGA out of the line below.
export function leanFor(why) { return ['two processor cores', 'graphics set low', 'slow last time', 'old graphics chip'].includes(why); }
export const LEAN = leanFor(PLAIN_WHY) && !RIGA && q.get('lean') !== '0';
const RICH_PAGE = q.get('rich') !== '0' && (!PLAIN_WHY || LEAN);
// The cities made anew in Blender open to everyone one by one (Martin, 23 Dec 2026: "lets staert rolling out the belnderized
// cities one by one, which have been under fin = 1 so far. As Pärnu and Rapla are done, lets switch those new looks live to
// all!"). NEW_LOOK is every page of a city in LAUNCHED (Finland's two since 26 Dec 2026), and Riga's behind its own key. ?blender=0 on a
// page of a launched city is that city as it was before (the place, and the engine's ideas further down with it); taking a
// city out of the list does that for everyone. A computer that cannot carry the richer look (PLAIN_WHY) keeps the page as it
// was here too: it is the lighter one. Tartu since 24 Dec 2026 (Martin: "lets move this whoel tartu new revamp to live! include
// Rõngu then aswell"), Tallinn the same night ("launch tallinn new blendered look (under fin=1 until now) and
// launch also the tapa extension!"); OPENED is what such a city has for every page, a weak computer's too: the town at the end of its road.
const LAUNCHED = ['tartu', 'tallinn', 'parnu', 'rapla', 'hameenlinna', 'helsinki'];
const OPENED = LAUNCHED.includes(CITY) ? q.get('blender') !== '0' : RIGA;
export const NEW_LOOK = OPENED && (RIGA || !PLAIN_WHY);
// Toomemägi's remaster and with it all of Tartu's, every Tartu page's since 24 Dec 2026 (Martin 22 Dec 2026: "create new
// thread for non-live toomemägi improvements", of ChatGPT's plan in agents/from-chatgpt.md), free drive and timed laps
// alike; ?toome=0 is the city as it was with the engine's new ideas kept, ?blender=0 all as it was. Visual only on the laps:
// nothing a car touches, times or is judged by there changes under it (tools/toome-parity.mjs holds that).
export const TOOME_PREVIEW = TARTU && NEW_LOOK && q.get('toome') !== '0';
// (its houses are drawn as they stand there, and its kerbs and pavements measured, in the old centre, Karlova and round the
// lap first, then the whole town: HOUSE_SQUARES under this, src/world/tartu/houses.js)
// Pärnu's Blender revamp, every Pärnu page's since 23 Dec 2026 (Martin 22 Dec 2026: "start pärnu blender realism revamp aswell.
// put behind fin=1 ... in pärnu tackle all the track side boxes and whatever else was hand built. then move on to the city").
// Visual only at the circuit and its rallycross: nothing a car touches there changes (node tools/toome-parity.mjs lap=audru
// and lap=rx hold that). ?prnrev=0 is the town as it was with the engine's new ideas kept, ?blender=0 all as it was.
export const PRN_PREVIEW = PARNU && NEW_LOOK && q.get('prnrev') !== '0';
// (its houses are drawn as they stand there in the whole city, by Tartu's builder: src/world/tartu/houses.js, the files
// CITY=parnu python tools/tartu/houses.py makes; the few within 45 m of an Audru lap stay as they are, tools/tartu/frame.py)
// Rapla's town the same way and live since the same day (Martin, 22 Dec 2026: "first do the blender look for rapla city aswell",
// then "rapla actually track wise is currently pretty fine ... focus only on rapla city"); &rplrev=0 without. The town, and what
// stands round the two laps to look at: nothing a lap meets is changed (toome-parity lap=kart, lap=sm)
export const RPL_PREVIEW = RAPLA && NEW_LOOK && q.get('rplrev') !== '0';
const outOfKart = (key) => { const [x, z] = key.split('_').map(Number); return !(x >= 0 && x <= 1 && z >= -1 && z <= 1); };
// Tallinn's places made anew in Blender (Martin 22 Dec 2026: "start blender revamp also in tallinn", then "put tallinn revamp
// also behind fin=1"), every Tallinn page's since 24 Dec 2026 ("launch tallinn new blendered look (under fin=1 until now) and
// launch also the tapa extension!"); ?blender=0 is the city as it was. Visual only where a timed lap or a race runs (the
// velodrome, the Pirita-Kose circuit): what a car touches there is that page's (tools/tln-parity.mjs holds that).
export const TLN_PREVIEW = TALLINN && NEW_LOOK;
// (Tallinn's houses the same way, the whole city's and its villages': the houses by the Pirita-Kose lap are not in the files)
// (and all of Pärnu's and Tartu's: Martin, the evening of 22 Dec 2026, "feel free to tackle all the rest of the city too")
export const HOUSE_SQUARES = { has: RAPLA ? outOfKart : () => true };
// Helsinki, new from its first day (tools/hel): every page of it has what the other cities got as a remaster. ?blender=0 the plain map
export const HEL_PREVIEW = HEL && q.get('blender') !== '0';
// Riga the same (tools/riga)
export const RIGA_PREVIEW = RIGA && q.get('blender') !== '0';
export const NEW_PREVIEW = HEL_PREVIEW || RIGA_PREVIEW;     // (either of the two)
// The sights one drives into (27 Dec 2026, Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into"):
// src/world/<city>/halls.js, set down by src/world/tartu/halls.js. They stand where the city's places made in Blender do, whose doors are open for them.
export const DRIVE_IN = NEW_PREVIEW || HML || NEW_LOOK && q.get('blender') !== '0';
// What stands by the Pirita-Kose lap from Blender too (Martin, 27 Dec 2026: "add blendered look to all houses and objects around the pirita kose
// kloostrimetsa track now aswell ... make sure that tha track drives the same"): only what is drawn, never what a car meets. `&lapblend=0`: its objects as before
export const LAP_BLEND = TLN_PREVIEW && new URLSearchParams(location.search).get('lapblend') !== '0';
export const TOWN_PREVIEW = TOOME_PREVIEW || PRN_PREVIEW || TLN_PREVIEW || RPL_PREVIEW || NEW_PREVIEW;     // (a page with such houses, its files in TOWN_DIR)
// (painted house fronts with Blender's windows, doors and eaves set on them: src/world/relief.js, src/world/prn/frontfine.js)
export const FINE_FRONTS = PRN_PREVIEW || TLN_PREVIEW || RPL_PREVIEW || NEW_PREVIEW;
// (a town with its gardens' fences and plants too, src/world/townfine.js)
export const TOWN_FINE = PRN_PREVIEW || RPL_PREVIEW;
export const TOWN_DIR = PARNU || TALLINN || RAPLA || BORN_NEW ? 'town' : 'tartu';
// (a city whose own base map says what every metre of its ground is: pavements, cover and green by the square, src/world/tln/{pave,cover,green}file.js)
export const BASEMAP = TLN_PREVIEW || NEW_PREVIEW;
// Six ideas from a browser game he admired, Strada Passo Sera (Martin, 22 Dec 2026: "Do 1 2 5 6 7 8 ... under fin=1 so we could
// skip all these new updates to all cities plus the new all together once we feel it is ripe enough"): engine work that goes with
// NEW_LOOK, live where a city is launched and with ?fin=1 elsewhere, each with its own switch to compare with. CLAUDE.md has them.
//   CAR_SHADE   the soft shade under every car (src/cars/carshade.js; ?undercar=0 without)
export const CAR_SHADE = NEW_LOOK && q.get('undercar') !== '0';
//   BUILT_UP    the picture built up over several frames (src/temporal.js; ?taa=0 the frame as before), the corner shade and the light
//               between trees in it. A phone has it in Finland's cities, which were made and measured with it (what our car's lamps light on
//               the dark road is worked out in it), in Estonia's only when asked (?taa=1): its card draws more for it
export const BUILT_UP = NEW_LOOK && q.get('taa') !== '0' && (!TOUCH || RIGA || HML || HEL || q.get('taa') === '1');
//   CALM_SHADOW the sun's kept shadow drawn a share a frame, and phones' kept too (src/shadowcache.js; ?calmshadow=0 as before)
export const CALM_SHADOW = NEW_LOOK && q.get('calmshadow') !== '0';
//   GROUND_FEET shade, earth and long grass where things meet the ground (src/world/feet.js; ?feet=0 without)
export const GROUND_FEET = (NEW_LOOK || LEAN) && q.get('feet') !== '0';
//   SQUARE_WORKER a map square's roads and ground mask painted in a background worker (src/world/groundfar.js; ?bgsquares=0 without). A weak
//               computer's page too since 24 Dec 2026: the same picture to the pixel, and of all pages that one's processor has least to spare
export const SQUARE_WORKER = OPENED && q.get('bgsquares') !== '0';
// Tartu's first step towards it (Martin, 15 Dec 2026, of rolling the look out to other cities "perhaps with some
// modifications on the slider per each city", then "Let's go with tartu yep"): with ?rich=1 a Tartu page has the
// picture's finish and a haze of its own with its sky (src/main.js `LIGHT_LOOK`), nothing of the track's heavier parts
// (the mirror, the damp, the tarmac's gloss, the crowns). Since 18 Dec 2026 every Tartu page has it (Martin: "i think
// we're there. launch the rich look in trt and tln"); ?rich=0 is the page as it was.
// (a computer that cannot carry it, PLAIN_WHY above, gets the page as it was)
// The richer look (CLAUDE.md "The richer look, tried in Rapla"): a Rapla page has it (?rich=0 without), and a Pärnu page
// with ?rich=1, the Audru circuit's trial of it (Martin, 14 Dec 2026: "taking all the current features in rapla and also
// settings of the sliders and implementing them in some other track, perhaps starting from audru racetrack ... perhaps
// add a separate key to test it out?"). Pärnu is live: without the key nothing of it is there.
// Rapla is live with it since 19 Dec 2026 (Martin: "switch rapla live to all players (w the rich look)"); a computer that
// cannot carry the look (PLAIN_WHY above, as Tartu's and Tallinn's) gets the plain page there too, unless ?rich=1.
// Pärnu's the same since 20 Dec 2026 (Martin: "launch rich look to pärnu"): every Pärnu page has it, ?rich=0 without, a
// weak computer plain.
export const RICH_LOOK = (RAPLA || PARNU || HML || BORN_NEW) && RICH_PAGE;
export const RICH_AUDRU = PARNU && RICH_LOOK;
export const RICH_TARTU = TARTU && RICH_PAGE;
// Tallinn's the same (Martin, 15 Dec 2026 late: "in the way we have added the new look in tartu, add everything in the same
// way to tallinn too, with same parameters, etc. track specific stuff both for velodrome and pirita kose"): ?rich=1 on a
// Tallinn page is Tartu's look, Tartu's line of values, the racing line's gloss on the Pirita-Kose lap and the velodrome.
// Every Tallinn page has it since 18 Dec 2026, as Tartu's; ?rich=0 without. Code that is the same for both asks RICH_TOWN.
export const RICH_TALLINN = TALLINN && RICH_PAGE;
export const RICH_TOWN = RICH_TARTU || RICH_TALLINN;
// every city a page may be in or go to, in the order they are shown, and how each is written
export const CITIES = RAPLA_FLAG ? ['tartu', 'tallinn', 'parnu', 'rapla', ...(FIN_FLAG ? ['hameenlinna', 'helsinki'] : []), ...(RIGA_FLAG ? ['riga'] : [])] : AUDRU_FLAG ? ['tartu', 'tallinn', 'parnu'] : ['tartu', 'tallinn'];
export const NAMES = { tartu: 'TARTU', tallinn: 'TALLINN', parnu: 'PÄRNU', rapla: 'RAPLA', hameenlinna: 'HÄMEENLINNA', helsinki: 'HELSINKI', riga: 'RĪGA' };
export const SHORT = { tartu: 'TARTU', tallinn: 'TLN', parnu: 'PÄRNU', rapla: 'RAPLA', hameenlinna: 'HML', helsinki: 'HELSINKI', riga: 'RĪGA' };
export const TITLE = { tartu: 'Tartu', tallinn: 'Tallinn', parnu: 'Pärnu', rapla: 'Rapla', hameenlinna: 'Hämeenlinna', helsinki: 'Helsinki', riga: 'Rīga' };
export const CITY_NAME = NAMES[CITY];
// each city's country (Martin 20 Dec 2026: "as we will have a country dimension to the game now"): Estonia unless it says
// otherwise here. The garage's flags (src/race/trackpick.js) and the driving screen's city row (src/main.js) group by it.
export const COUNTRY_OF = { hameenlinna: 'fi', helsinki: 'fi', riga: 'lv' };
export const countryOf = (city) => COUNTRY_OF[city] || 'ee';
// The look built for Helsinki, tried in Finland's cities first (Martin, 24 Dec 2026: "photorealistic immersion, but still keepin a bit
// of an artsy-film like touch"): the sky with real clouds at their real heights (src/sky/), and the trees grown leaf by leaf by their
// kind (src/trees/). `?newlook=0` without either, `?newsky=0` and `?newtrees=0` without one of them. Riga has it from its
// first day (Martin, the same day: "llight falling through the trees in a dramatic way ... hazyenss, fogginess, but not too drastic").
// Estonia's cities had it with ?fin=1 alone for a day (Martin, the same day: "under fin=1, coudl you put the new realistic and more seehtorugh
// trees to estonian citys aswell? also replace the clouds with the new clouds ... lets use it then under fin=1 only for easy testing", and "sky
// color remains the same in estonia"): there the clouds stand before the sky those cities have, its colour, its haze and its light as they
// were (SKY_KEPT). Since 25 Dec 2026 the clouds and the sun's rays are every player's in a launched city (NEW_LOOK; Martin: "switch live the new
// clouds adn sun rays look in current live worlds, like tartu, tallinn and rapla"), and since the night after it the trees too (shown beside the painted
// ones: "trees ok yes to put live"). ?blender=0 and ?rich=0 are pages without all of it. Its code comes in a file of its own (src/cities/newlook.js), on such a page alone.
export const FIN_LOOK = !LEAN && (COUNTRY_OF[CITY] === 'fi' || RIGA || NEW_LOOK) && (RICH_LOOK || RICH_TOWN) && q.get('newlook') !== '0';
export const NEW_SKY = FIN_LOOK && q.get('newsky') !== '0';
export const SKY_KEPT = NEW_SKY && countryOf(CITY) === 'ee';
export const NEW_TREES = FIN_LOOK && q.get('newtrees') !== '0';
// The sun's rays made anew, src/rays/ (Martin, 24 Dec 2026, with a picture from Helsinki whose rays began in thin air and ended half way
// down: "feel free to have Creative freedom and revamp the sun rays as a whole ... when I drive under trees or near them I would like to
// see beautiful rays everywhere with nice shades too if possible on the ground ... start not from thin air"). Wherever the new clouds are, whichever trees
// stand there (shadePainted in src/trees/index.js gives the painted ones what they need). `?newrays=0` the sheets of light of before.
// (the light form of the look, LEAN, has their shade on the ground, the cars and the grass, out of the one picture of the crowns, and none of the rays in the air: a page
// without the sun's own shadow stood in full sun under its trees; 28 Dec 2026, of ten ideas for slower machines; `?leanshade=0`)
export const LEAN_SHADE = LEAN && q.get('leanshade') !== '0';
export const NEW_RAYS = (FIN_LOOK || LEAN_SHADE) && q.get('newrays') !== '0';
// The trees' shade ends in leaves, twigs and needles, not in a grey going from dark to light (Martin, 26 Dec 2026; src/world/leafedge.js). `?leafedge=0` as it was.
export const LEAF_EDGE = NEW_RAYS && !LEAN && !['leafedge', 'sheen', 'grit', 'treepic'].some((k) => q.get(k) === '0');      // (its leaves lie in the tarmac's stones' pile, and the ground tells them by the crowns' picture)
// What the northern lights do to the town under them (src/north/; Martin, 26 Dec 2026, of ten elements for "the nrothern light settings of
// hämeenlinna and helsinki": "Start builing, use blender. add also to the racetracks which might apply"): Finland's two cities. `?north=0` the sky alone, as it was.
export const NORTH = NEW_SKY && countryOf(CITY) === 'fi' && q.get('north') !== '0';
// What Finland's and Riga's pages got after the Estonian cities went live, brought to those four (Martin, 26 Dec 2026, of a table of all of it: "add the estinia additions currently
// under fin=1. we can then make a combo launch for new EE features + full finland launch at some point"): every page of those four since that launch, the evening of 26 Dec 2026, one switch for all of it. A page
// without it is what it was, to the byte it asks for: the code comes in a file of its own (src/cities/estonia.js, src/start.js). `?eemore=0` without (and ?fin=0).
export const EE_MORE = FIN_FLAG && NEW_LOOK && countryOf(CITY) === 'ee' && (RICH_LOOK || RICH_TOWN) && q.get('eemore') !== '0';
export const COUNTRY_NAMES = { ee: 'EESTI', fi: 'SUOMI', lv: 'LATVIJA' };
export const COUNTRY_TITLE = { ee: 'Estonia', fi: 'Finland', lv: 'Latvia' };
// The driving screen's online line and a phone's city row for many cities in several countries (src/citybar.js; Martin, 26 Dec 2026), live together
// with Finland. `?citybar=0` without (and ?fin=0).
export const CITY_BAR = FIN_FLAG && q.get('citybar') !== '0';
const DIR = { tartu: '', tallinn: 'tln/', parnu: 'prn/', rapla: 'rpl/', hameenlinna: 'hml/', helsinki: 'hel/', riga: 'riga/' };

// the folder of this city's baked map (tools/bake: CITY=tallinn writes public/data/tln/)
// (on the dev server, ?mapdir=name reads public/data/name/ instead: a test copy of a map, such as one cut into
// squares by tools/bake/split_sv.py)
const DEV_DIR = import.meta.env.DEV && /^[a-z0-9_-]+$/.test(q.get('mapdir') || '') ? q.get('mapdir') : null;
export const DATA = `${import.meta.env.BASE_URL}data/${DEV_DIR ? `${DEV_DIR}/` : DIR[CITY]}`;

// A town at the end of a city's own road, live with its city (Rõngu and Tapa since 24 Dec 2026; 23 Dec, Martin: "a tartu map extension idea ... create a "portal"
// (also visually cool ...) which takes you to just before rõngu on the same highway ... it can essentially just be dropped in the
// tartu map right next to tartu", then "the jump can just also be visual if the map is possible to attach right next to tartu"):
// Rõngu lies where Tartu's Valga maantee ended, moved there by the bake (tools/attach), so one drives straight in. Its new map
// squares lie among the city's (no other page's meta.json lists them); what is the whole map's is in the town's own folder,
// data/<town>/, and is read instead of the city's or added to it (src/world/attached.js). ?<town>=0 without. A weak computer has it
// too, with the plain page's houses: it loads as the car comes, and the others in the room drive there.
const TOWN_OF = { tartu: 'rongu', tallinn: 'tapa' };
export const ATTACHED = OPENED && !DEV_DIR && TOWN_OF[CITY] && q.get(TOWN_OF[CITY]) !== '0' ? TOWN_OF[CITY] : '';
export const RONGU = ATTACHED === 'rongu';
export const TAPA = ATTACHED === 'tapa';
// its autocross track's clay worn in, and our marks in it (src/world/tln/tapaclay.js; Martin, 30 Dec 2026); &tapaclay=0 without
export const CLAY = TAPA && q.get('tapaclay') !== '0';
// Vantaa's kart track beside the airport, the second timed track of Helsinki's map (Martin, 24 Dec 2026; src/world/hel/vantaa.js,
// tools/hel/vantaa/README.md): as hidden as the city is; ?vantaa=0 the city without it
export const VANTAA = HEL && q.get('vantaa') !== '0';
// The Vanamõisa ringrada, the road circuit of 1959 to 1965 east of Tartu on today's map (Martin, 2 Jan 2027; src/world/tartu/vanamoisa.js): ?vanamoisa=0 without it
export const VANAMOISA = TARTU && q.get('vanamoisa') !== '0';
export const TOWN_DATA = `${import.meta.env.BASE_URL}data/${ATTACHED}/`;
// (a page with gardens' fences and plants that come with the map squares, src/world/tln/greenfile.js: Tallinn's too, Rõngu's on Tartu's page,
// and since 24 Dec 2026 all of Tartu's own and its villages': Martin, "to everywhere in the map in tartu")
export const TOWN_GREEN = TOWN_FINE || TLN_PREVIEW || TOOME_PREVIEW || (RONGU && NEW_LOOK) || NEW_PREVIEW;

// an address of the game's server, in this city's room (worker/index.js: ?city=tallinn goes to the Tallinn lobby)
export function api(path) {
  return apiOf(CITY, path);
}

// The other city, seen from this one's garage (Martin 28 Nov 2026: "up until you click drive ... visually sort of the
// same ... laptimes also could be seen from both garages"): its lap board and online count are asked of its own room
// with plain requests, its saved laps are in this browser under its own keys. Nothing of its world is loaded.
// (OTHERS: every other city, three cities since Pärnu; OTHER, the first of them, is what a page of two cities knew)
export const OTHERS = CITIES.filter((c) => c !== CITY);
export const OTHER = OTHERS[0];
export function apiOf(city, path) { return city === 'tartu' ? path : `${path}${path.includes('?') ? '&' : '?'}city=${city}`; }
export const LAPS_KEY = { tartu: 'kvissuroam.laps', tallinn: 'kvissuroam.laps.tallinn', parnu: 'kvissuroam.laps.parnu', rapla: 'kvissuroam.laps.rapla', hameenlinna: 'kvissuroam.laps.hameenlinna', helsinki: 'kvissuroam.laps.helsinki', riga: 'kvissuroam.laps.riga' };
// its map's first files, fetched quietly once it is picked in the garage, so the load after DRIVE has them at hand
const fetched = new Set();
export function fetchAhead(city) {
  if (fetched.has(city) || city === CITY) return;
  fetched.add(city);
  const dir = `${import.meta.env.BASE_URL}data/${DIR[city] || ''}`;
  for (const f of ['meta.json', VEC_PACK ? VEC_FILE : 'vectors.json', VEC_PACK ? COARSE_FILE : 'coarse.bin', 'props.json', 'signs.json']) fetch(dir + f, { priority: 'low' }).then((r) => r.arrayBuffer()).catch(() => {});
}

// Remembered for the next visit; the page then loads again as that city (its world is another map).
// drive: straight onto the road there, no start screen (DRIVE in the garage with the other city's track picked, and
// the city button while driving): the loading screen says where to (index.html, ?go=1) and the car is put on the
// track's start (track: 'raadi' for the Majoraadi stage).
// at: a place to be put at instead of the track's start (FREE ROAM in the garage: 'x,z,the map spot's id', or 'drift').
export function goCity(city, { drive = false, track = '', dch = '', at = '' } = {}) {
  try { localStorage.setItem(KEY, city); } catch { /* private mode: the address carries it */ }
  const u = new URL(location.href);
  if (u.searchParams.get('tln') === '1') u.searchParams.delete('tln');
  u.searchParams.set('city', city);           // (the city picked: the start screen opens on its tracks, src/race/trackpick.js)
  u.searchParams.delete('track'); u.searchParams.delete('drive'); u.searchParams.delete('go');
  if (drive) { u.searchParams.set('go', '1'); u.searchParams.set('drive', '1'); }
  if (track) u.searchParams.set('track', track);
  // (a drag challenge from the other city taken: its key, said to this city's room on arrival, src/race/dragcall.js)
  u.searchParams.delete('dch');
  if (dch) u.searchParams.set('dch', dch);
  u.searchParams.delete('at');
  if (at) u.searchParams.set('at', at);
  goPage(u.toString());
}
