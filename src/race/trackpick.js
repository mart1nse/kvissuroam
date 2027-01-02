// The start screen's track picker (Martin's plan of 23 Nov 2026; for everyone since the Raadi stage opened on 26 Nov):
// a card per circuit in place of the Toomemägi outline. Each shows the circuit's outline, its length and surface in
// one word; the picked one is bigger and shows the record and your best. On phones a row of pills under the
// logo. DRIVE then starts at the picked circuit (main.js); the line under DRIVE says which.
// Each outline is drawn as the old Toomemägi map was (src/race/outline.js: a thin neon tube, the start line
// across it) with its bright dot and tail going round, Raadi's from the start to the finish and again
// (Martin 23 Nov: "the same old animation should be there going through the lap ... also the raadi one").
import { TOOME as TRACK, PIRITA, AUDRU, RAPLA_LAP, AHVENISTO, THUNDER, BIKERNIEKI } from './circuit.js';
import RX from './audrurx.json';
import SM from './raplasm.json';
import TAPA_LINE from './tapaline.json';
import SPEED_LINE from './speedline.json';
import VANTAA_LINE from './vantaaline.json';
import VANAMOISA_LINE from './vanamoisaline.json';
import AHVRX_LINE from './ahvrxline.json';
import BIKRX_LINE from './bikrxline.json';
import { TAPA_PRACTICE } from './tapapractice.js';
import { VANTAA_PRACTICE } from './vantaapractice.js';
import { VANAMOISA_PRACTICE } from './vanamoisapractice.js';
import { TALLINN, PARNU, RAPLA, HML, HEL, RIGA, TAPA, VANTAA, VANAMOISA, TLN_FLAG, AUDRU_FLAG, RAPLA_FLAG, FIN_FLAG, RIGA_FLAG, CITY, countryOf, COUNTRY_NAMES } from '../city.js';
import { stagePath, STAGE_KM } from './stagepath.js';
import { fmtTime, escapeHtml } from './race.js';
import { IN as V_IN, OUT as V_OUT, se as vSe, toXZ as vXZ, FIN_U, FIN_V0, FIN_V1 } from './velorules.js';
import HEIGHTS from './heights.json';


// a circuit's outline as SVG path data, north up, in a box `size` across
// (sfm: half the start line's length, m: 34 on a circuit, the velodrome's across its track)
function loopPath(pts, size = 1000, pad = 60, step = 3, close = true, sfm = 34) {
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
  const k = (size - pad * 2) / Math.max(x1 - x0, z1 - z0);
  let d = '';
  for (let i = 0; i < pts.length; i += step) d += `${i ? 'L' : 'M'}${((pts[i][0] - x0) * k + pad).toFixed(1)} ${((pts[i][1] - z0) * k + pad).toFixed(1)}`;
  // the start and finish line, across the track
  const [ax, az] = pts[0], [bx, bz] = pts[6], l = Math.hypot(bx - ax, bz - az) || 1, nx = -(bz - az) / l * sfm * k, nz = (bx - ax) / l * sfm * k;
  const sx = (ax - x0) * k + pad, sz = (az - z0) * k + pad;
  return { d: d + (close ? 'Z' : ''), w: ((x1 - x0) * k + pad * 2).toFixed(1), h: ((z1 - z0) * k + pad * 2).toFixed(1), sf: [sx - nx, sz - nz, sx + nx, sz + nz].map((v) => v.toFixed(1)) };
}
const TAIL = 70;               // length of the dot's tail, in thousandths of the way round

const toome = loopPath(TRACK.pts);
const raadi = stagePath();
// Tallinn's circuit (src/city.js): its card there, and its outline on the TALLINN card of the choice of city (?tln=1)
const pirita = TLN_FLAG ? loopPath(PIRITA.pts) : null;
// Pärnu's (?audru=1, Martin 5 Dec 2026)
const audru = AUDRU_FLAG ? loopPath(AUDRU.pts, 1000, 60, 2) : null;
// ... and its rallycross (Martin 7 Dec 2026), from its finish line (the start line drawn across the first point)
const rxPath = AUDRU_FLAG ? loopPath([...RX.pts.slice(RX.finish), ...RX.pts.slice(0, RX.finish)], 1000, 60, 2, true, 10) : null;
// Rapla's kart track (?rapla=1, Martin 12 Dec 2026), its start line across the grid straight (a kart track is narrow: a short line)
const rapla = RAPLA_FLAG ? loopPath(RAPLA_LAP.pts, 1000, 60, 1, true, 16) : null;
// ... and its SUPERMOTO gravel lap (Martin 14 Dec 2026), from its timing line
const smPath = RAPLA_FLAG ? loopPath([...SM.pts.slice(SM.finish), ...SM.pts.slice(0, SM.finish)], 1000, 60, 1, true, 10) : null;
// Hämeenlinna's Ahvenisto circuit (?fin=1, 20 Dec 2026): the lap crosses itself, the upper road over the lower one
const ahvenisto = FIN_FLAG ? loopPath(AHVENISTO.pts, 1000, 60, 2) : null;
// and its rallycross (Martin 25 Dec 2026), from the line the two share
const ahvRx = FIN_FLAG ? loopPath(AHVRX_LINE.pts, 1000, 60, 1, true, 14) : null;
// Helsinki's Thunder street circuit in Sörnäinen (?fin=1, Martin 24 Dec 2026)
const thunder = FIN_FLAG ? loopPath(THUNDER.pts, 1000, 60, 2) : null;
// and Vantaa's kart track beside the airport, on the same city's map (Martin 24 Dec 2026), from its line on
const vantaa = FIN_FLAG ? loopPath(VANTAA_LINE.pts, 1000, 60, 1, true, 14) : null;
// Riga's Biķernieki circuit in its forest (?riga=1, Martin 24 Dec 2026)
const bikernieki = RIGA_FLAG ? loopPath(BIKERNIEKI.pts, 1000, 60, 2) : null;
// and its rallycross inside it (Martin 27 Dec 2026), from the line the two share
const bikRx = RIGA_FLAG ? loopPath(BIKRX_LINE.pts, 1000, 60, 1, true, 14) : null;
// and the speedway oval beside its start straight (Martin 27 Dec 2026), from its line on
const speedway = RIGA_FLAG ? loopPath(SPEED_LINE.pts, 1000, 60, 1, true, 9) : null;
// Tapa's autocross track, at the end of Tallinn's Narva maantee (TAPA in src/city.js; Martin 23 Dec 2026), from its line on
const tapa = TAPA ? loopPath(TAPA_LINE.pts, 1000, 60, 1, true, 12) : null;
// and the Vanamõisa ringrada, the road circuit of 1959 east of Tartu (Martin 2 Jan 2027), from its line on
const vanamoisa = loopPath(VANAMOISA_LINE.pts, 1000, 60, 1, true, 30);
// the small marks used beside a lap in the lists (as big as the controller marks)
// (a drift board's tab, Ahvenisto's DRIFT button: two lines of tyres)
export const DRIFT_ICON = '<svg class="trk ej" viewBox="0 0 1000 1000" role="img" aria-label="DRIFT"><title>DRIFT</title><path d="M100 880Q160 300 880 160M240 900Q300 480 900 330"/></svg>';
export const TRACK_ICON = {
  speed: speedway ? `<svg class="trk" viewBox="0 0 ${speedway.w} ${speedway.h}" role="img" aria-label="SPEEDWAY"><title>SPEEDWAY</title><path d="${speedway.d}"/></svg>` : '',
  // (in Tallinn the circuit's id stays 'toome': src/race/circuit.js)
  toome: RIGA ? `<svg class="trk" viewBox="0 0 ${bikernieki.w} ${bikernieki.h}" role="img" aria-label="BIKERNIEKI"><title>BIKERNIEKI</title><path d="${bikernieki.d}"/></svg>`
    : HEL ? `<svg class="trk" viewBox="0 0 ${thunder.w} ${thunder.h}" role="img" aria-label="HELSINKI THUNDER"><title>HELSINKI THUNDER</title><path d="${thunder.d}"/></svg>`
    : HML ? `<svg class="trk" viewBox="0 0 ${ahvenisto.w} ${ahvenisto.h}" role="img" aria-label="AHVENISTO"><title>AHVENISTO</title><path d="${ahvenisto.d}"/></svg>`
    : RAPLA ? `<svg class="trk" viewBox="0 0 ${rapla.w} ${rapla.h}" role="img" aria-label="KART"><title>KART</title><path d="${rapla.d}"/></svg>`
    : PARNU ? `<svg class="trk" viewBox="0 0 ${audru.w} ${audru.h}" role="img" aria-label="AUDRU CIRCUIT"><title>AUDRU CIRCUIT</title><path d="${audru.d}"/></svg>`
    : TALLINN ? `<svg class="trk" viewBox="0 0 ${pirita.w} ${pirita.h}" role="img" aria-label="PIRITA-KOSE"><title>PIRITA-KOSE</title><path d="${pirita.d}"/></svg>`
    : `<svg class="trk" viewBox="0 0 ${toome.w} ${toome.h}" role="img" aria-label="TOOMEMÄGI"><title>TOOMEMÄGI</title><path d="${toome.d}"/></svg>`,
  raadi: `<svg class="trk rd" viewBox="0 0 ${raadi.w} ${raadi.h}" role="img" aria-label="MAJORAADI"><title>MAJORAADI</title><path d="${raadi.d}"/></svg>`,
  // (the drag strip: its quarter mile, the start line across its foot)
  // (the Pirita velodrome's oval, Tallinn: src/race/velolap.js)
  rx: VANAMOISA ? `<svg class="trk" viewBox="0 0 ${vanamoisa.w} ${vanamoisa.h}" role="img" aria-label="VANAMÕISA"><title>VANAMÕISA</title><path d="${vanamoisa.d}"/></svg>`
    : TAPA ? `<svg class="trk" viewBox="0 0 ${tapa.w} ${tapa.h}" role="img" aria-label="TAPA"><title>TAPA</title><path d="${tapa.d}"/></svg>`
    : VANTAA ? `<svg class="trk" viewBox="0 0 ${vantaa.w} ${vantaa.h}" role="img" aria-label="VANTAA KART"><title>VANTAA KART</title><path d="${vantaa.d}"/></svg>`
    : RIGA && bikRx ? `<svg class="trk" viewBox="0 0 ${bikRx.w} ${bikRx.h}" role="img" aria-label="RALLYCROSS"><title>RALLYCROSS</title><path d="${bikRx.d}"/></svg>`
    : HML && ahvRx ? `<svg class="trk" viewBox="0 0 ${ahvRx.w} ${ahvRx.h}" role="img" aria-label="RALLYCROSS"><title>RALLYCROSS</title><path d="${ahvRx.d}"/></svg>`
    : RAPLA && smPath ? `<svg class="trk" viewBox="0 0 ${smPath.w} ${smPath.h}" role="img" aria-label="SUPERMOTO"><title>SUPERMOTO</title><path d="${smPath.d}"/></svg>`
    : rxPath ? `<svg class="trk" viewBox="0 0 ${rxPath.w} ${rxPath.h}" role="img" aria-label="RALLYCROSS"><title>RALLYCROSS</title><path d="${rxPath.d}"/></svg>` : '',
  velo: '<svg class="trk vl" viewBox="0 0 1000 1000" role="img" aria-label="VELODROME"><title>VELODROME</title><path d="M330 220H670A280 280 0 0 1 670 780H330A280 280 0 0 1 330 220Z"/></svg>',
  drag: `<svg class="trk dg" viewBox="0 0 1000 1000" role="img" aria-label="${HEL ? 'MALMI DRAG' : 'ÜLENURME'}"><title>${HEL ? 'MALMI DRAG' : 'ÜLENURME'}</title><path d="M500 940L500 60M330 940H670"/></svg>`,
};

// (The stage is MAJORAADI to the players since 26 Nov 2026, Martin: "rename raadi to majoraadi all across (except the
// flag to test it)". Its id, the server's track name, saved times and the ?raadi=1 / ?track=raadi links stay 'raadi'.)
const TOOME_CARD = { id: 'toome', name: 'TOOMEMÄGI', km: (TRACK.length / 1000).toFixed(1), surface: 'ASPHALT', meta: 'OLD TOWN · START ON KÜÜNI', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: toome, loop: true, secs: 7 };
const RAADI_CARD = { id: 'raadi', name: 'MAJORAADI', km: STAGE_KM, surface: 'GRAVEL', meta: 'RALLY ESTONIA SS16', modes: [['', 'RALLY STAGE']], path: raadi, secs: 5 };
// Tartu's road circuit of 1959 to 1965 (Martin 2 Jan 2027: "lets call it vanamõisa ringrada"), the room's track 'rx': DRIVE with it picked puts the car on its start straight
export const VANAMOISA_CARD = !VANAMOISA_PRACTICE && (CITY !== 'tartu' || VANAMOISA) && { id: 'rx', name: 'VANAMÕISA', rows: ['VANAMÕISA', 'RINGRADA'], km: (VANAMOISA_LINE.length / 1000).toFixed(2), surface: 'ASPHALT', meta: 'THE ROAD CIRCUIT OF 1959', where: 'in Tartu, round the Vanamõisa ringrada', modes: [['', 'TIME ATTACK']], path: vanamoisa, loop: true, secs: 7 };
// Tallinn's one circuit (Martin 28 Nov 2026), under Toomemägi's id; the dot takes as long a lap as Toomemägi's per km.
// Its card's title is the whole name in two rows (rows; Martin 30 Nov: "PIRITA-KOSE- / KLOOSTRIMETSA"); name stays short.
const PIRITA_CARD = TLN_FLAG && { id: 'toome', name: 'PIRITA-KOSE', rows: ['PIRITA-KOSE-', 'KLOOSTRIMETSA'], km: (PIRITA.length / 1000).toFixed(1), surface: 'ASPHALT', meta: 'START ON RUMMU TEE', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: pirita, loop: true, secs: 8 };
// The Pirita velodrome (Martin 1 Dec 2026: "perhaps pirita velodroom warrants its own track card in the tallinn page in
// garage?"): its oval's middle line from the finish line the way the laps go, a lap of the dot ~3 s; times to the
// thousandth as on its board. DRIVE with it picked puts the car on its back straight (main.js goVelo).
const veloPath = () => {
  const t0 = Math.atan2((FIN_V0 + FIN_V1) / 2, FIN_U), pts = [];
  for (let i = 0; i <= 240; i++) {
    const t = t0 - (i / 240) * Math.PI * 2, r = (vSe(t, V_IN) + vSe(t, V_OUT)) / 2;
    pts.push(vXZ(r * Math.cos(t), r * Math.sin(t)));
  }
  return loopPath(pts, 1000, 60, 1, true, 9);
};
const VELO_CARD = TLN_FLAG && { id: 'velo', name: 'VELODROME', rows: ['PIRITA', 'VELODROME'], km: '0.333', surface: 'CONCRETE', meta: 'BANKED OVAL', modes: [['', 'TIME ATTACK']], path: veloPath(), loop: true, secs: 3, fmt: (ms) => fmtTime(ms / 1000, 3) };
// Tapa's autocross (Martin 23 Dec 2026), Tallinn's room's track 'rx': DRIVE with it picked puts the car on its start straight
export const TAPA_CARD = !TAPA_PRACTICE && tapa && { id: 'rx', name: 'TAPA', rows: ['TAPA', 'AUTOCROSS'], km: (TAPA_LINE.length / 1000).toFixed(2), surface: 'CLAY', meta: 'THE 2023 COURSE · BANKS AND A JUMP', modes: [['', 'TIME ATTACK']], path: tapa, loop: true, secs: 4 };
// Pärnu's one circuit (?audru=1): the Audru circuit, Porsche Ring, under Toomemägi's id as Pirita-Kose is
const AUDRU_CARD = AUDRU_FLAG && { id: 'toome', name: 'AUDRU CIRCUIT', rows: ['AUDRU', 'CIRCUIT'], km: (AUDRU.length / 1000).toFixed(1), surface: 'ASPHALT', meta: 'PAPSAARE · START ON THE PIT STRAIGHT', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: audru, loop: true, secs: 6 };
// and its rallycross (Martin 8 Dec 2026: "add rallycross to the pärnu garage section as an additional card"): DRIVE with
// it picked puts the car on the gravel before its finish line, gravel tyres on (main.js goRx); the dot goes round as fast as on the circuit's card
const RX_CARD = AUDRU_FLAG && { id: 'rx', name: 'RALLYCROSS', rows: ['AUDRU', 'RALLYCROSS'], km: (RX.pts.length / 1000).toFixed(2), surface: 'GRAVEL', meta: 'GRAVEL AND TARMAC · FLYING LAPS', modes: [['', 'TIME ATTACK']], path: rxPath, loop: true, secs: 3 };
// Rapla's one track (?rapla=1): the EST1 Karting kart track at Ridaküla, under Toomemägi's id as the other cities' circuits are;
// a lap of the dot as long per km as Audru's (a kart track's 1 km is slow: it takes 4 s)
const RAPLA_CARD = RAPLA_FLAG && { id: 'toome', name: 'KART', rows: ['RAPLA', 'KART'], km: (RAPLA_LAP.length / 1000).toFixed(2), surface: 'ASPHALT', meta: 'RIDAKÜLA · KART TRACK', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK'], ['drift', 'DRIFT']], drift: true, path: rapla, loop: true, secs: 4 };
// and the SUPERMOTO gravel lap beside it (Martin 14 Dec 2026: "lets kall the mnain circuit just KART and the graverl one
// SUPERMOTO"), Rapla's room's track 'rx' as the rallycross is Pärnu's: DRIVE with it picked puts the car on its bridge
const SM_CARD = RAPLA_FLAG && { id: 'rx', name: 'SUPERMOTO', rows: ['RAPLA', 'SUPERMOTO'], km: (SM.length / 1000).toFixed(2), surface: 'GRAVEL', meta: 'GRAVEL LOOP AND BRIDGE · FLYING LAPS', modes: [['', 'TIME ATTACK']], path: smPath, loop: true, secs: 2 };
// Hämeenlinna's one track (?fin=1): the Ahvenisto circuit as it was measured, under Toomemägi's id as every city's circuit
const AHVENISTO_CARD = FIN_FLAG && { id: 'toome', name: 'AHVENISTO', rows: ['AHVENISTO', 'CIRCUIT'], km: (AHVENISTO.length / 1000).toFixed(2), surface: 'ASPHALT', meta: 'HÄMEENLINNA · 32 M OF HEIGHT', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: ahvenisto, loop: true, secs: 6 };
// and its rallycross, the room's track 'rx', over the same line (Martin 25 Dec 2026)
export const AHVRX_MODEL = AHVRX_LINE.model;      // (whose 3D model the course is made after: its licence asks for his name)
const AHVRX_CARD = FIN_FLAG && { id: 'rx', name: 'RALLYCROSS', rows: ['AHVENISTO', 'RALLYCROSS'], km: (AHVRX_LINE.length / 1000).toFixed(2), surface: 'GRAVEL', meta: 'TARMAC AND GRAVEL · FLYING LAPS', modes: [['', 'TIME ATTACK']], path: ahvRx, loop: true, secs: 3 };
// Helsinki's (?fin=1): the street circuit of the 1997 touring and GT races, under Toomemägi's id as every city's circuit
const THUNDER_CARD = FIN_FLAG && { id: 'toome', name: 'HELSINKI THUNDER', rows: ['HELSINKI', 'THUNDER'], km: (THUNDER.length / 1000).toFixed(1), surface: 'ASPHALT', meta: 'SÖRNÄINEN · THE 1997 STREET CIRCUIT', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: thunder, loop: true, secs: 6 };
// and its second track, Vantaa's kart track beside the airport (Martin 24 Dec 2026), the room's track 'rx': with Rapla's drift score
// (no card while it is a practice track: vantaapractice.js)
const VANTAA_CARD = !VANTAA_PRACTICE && FIN_FLAG && { id: 'rx', name: 'VANTAA KART', rows: ['VANTAA', 'KART'], km: (VANTAA_LINE.length / 1000).toFixed(2), surface: 'ASPHALT', meta: 'BY THE AIRPORT · KART TRACK', modes: [['', 'TIME ATTACK'], ['drift', 'DRIFT']], drift: true, path: vantaa, loop: true, secs: 4 };
// Riga's (?riga=1): the Biķernieki circuit (in capitals without the ķ: the game's display letters have none)
const BIKERNIEKI_CARD = RIGA_FLAG && { id: 'toome', name: 'BIKERNIEKI', km: (BIKERNIEKI.length / 1000).toFixed(1), surface: 'ASPHALT', meta: 'RĪGA · THE FOREST CIRCUIT', modes: [['', 'TIME ATTACK']], path: bikernieki, loop: true, secs: 6 };
// and its rallycross, the room's track 'rx', which has Riga's online races (Martin 27 Dec 2026: "shift the race part of bikernieki to this smaller track")
const BIKRX_CARD = RIGA_FLAG && { id: 'rx', name: 'RALLYCROSS', rows: ['BIKERNIEKI', 'RALLYCROSS'], km: (BIKRX_LINE.length / 1000).toFixed(2), surface: 'TARMAC · GRAVEL', meta: 'TARMAC AND PACKED GRAVEL · RACES OF 1 LAP', modes: [['race', 'ONLINE RACES'], ['', 'TIME ATTACK']], path: bikRx, loop: true, secs: 3 };
// and its speedway: Riga's room's track 'speed', laps alone
export const SPEED_CARD = RIGA_FLAG && { id: 'speed', name: 'SPEEDWAY', rows: ['BIKERNIEKI', 'SPEEDWAY'], km: (SPEED_LINE.length / 1000).toFixed(2), surface: 'SHALE', meta: 'SHALE OVAL · FLYING LAPS', modes: [['', 'TIME ATTACK']], path: speedway, loop: true, secs: 2 };
export const TRACKS = RIGA ? [BIKERNIEKI_CARD, BIKRX_CARD, SPEED_CARD] : HEL ? [THUNDER_CARD, ...(VANTAA && VANTAA_CARD ? [VANTAA_CARD] : [])] : HML ? [AHVENISTO_CARD, AHVRX_CARD] : TALLINN ? [PIRITA_CARD, VELO_CARD, ...(TAPA && TAPA_CARD ? [TAPA_CARD] : [])] : PARNU ? [AUDRU_CARD, RX_CARD] : RAPLA ? [RAPLA_CARD, SM_CARD] : [TOOME_CARD, RAADI_CARD, ...(VANAMOISA_CARD ? [VANAMOISA_CARD] : [])];
// each city's cards: the other city's are shown in this one's garage too (Martin 28 Nov 2026, see createTrackPicker)
export const CITY_TRACKS = { tartu: [TOOME_CARD, RAADI_CARD, ...(VANAMOISA_CARD ? [VANAMOISA_CARD] : [])], tallinn: PIRITA_CARD ? [PIRITA_CARD, VELO_CARD, ...(TAPA_CARD ? [TAPA_CARD] : [])] : [], parnu: AUDRU_CARD ? [AUDRU_CARD, RX_CARD] : [], rapla: RAPLA_CARD ? [RAPLA_CARD, SM_CARD] : [], hameenlinna: AHVENISTO_CARD ? [AHVENISTO_CARD, AHVRX_CARD] : [], helsinki: THUNDER_CARD ? [THUNDER_CARD, ...(VANTAA_CARD ? [VANTAA_CARD] : [])] : [], riga: BIKERNIEKI_CARD ? [BIKERNIEKI_CARD, BIKRX_CARD, SPEED_CARD] : [] };

// The choice of city (?tln=1, Martin 28 Nov 2026: "opening with this flag will instead of the track options, show two
// cities, when clicking on tartu you see the current options and when clicking on tallinna you see the pirita kose
// kloostrimetsa racetrack option"). A card a city, drawn as the track cards are, with its circuits' names. Either
// city's card shows its tracks, with no reload (Martin 28 Nov: "you are on the tartu garage, go to the city selector,
// choose tallinn, then you can already choose pirita kose etc and clicking drive shows you a loading screen"): the
// other city's cards carry its records, asked of its own room (board.js), and DRIVE then loads the page again there
// and puts the car on the picked track's start (main.js startDriving, src/city.js goCity). A page opened with ?city=
// in its address opens on its tracks; a small pill before them goes back to the cities.
// Since later that day the two cities are a toggle before the tracks, there all the time, and the page opens on its
// own city's tracks (Martin 28 Nov: "perhaps instead of the back pill, just all the time show the tallinn tartu
// toggle?"). The cards of the cities are not shown any more.
const CITIES = TLN_FLAG ? [
  { id: 'tartu', name: 'TARTU', meta: 'TOOMEMÄGI · MAJORAADI', modes: [['race', '2 CIRCUITS']], path: toome, secs: 7 },
  { id: 'tallinn', name: 'TALLINN', meta: 'PIRITA-KOSE', modes: [['race', 'NEW CIRCUIT']], path: pirita, secs: 8 },
  ...(AUDRU_FLAG ? [{ id: 'parnu', name: 'PÄRNU', meta: 'AUDRU CIRCUIT', modes: [['race', 'NEW CIRCUIT']], path: audru, secs: 6 }] : []),
  ...(RAPLA_FLAG ? [{ id: 'rapla', name: 'RAPLA', meta: 'KART TRACK', modes: [['race', 'NEW TRACK']], path: rapla, secs: 4 }] : []),
  ...(FIN_FLAG ? [{ id: 'hameenlinna', name: 'HÄMEENLINNA', meta: 'AHVENISTO', modes: [['race', 'NEW CIRCUIT']], path: ahvenisto, secs: 6 },
    { id: 'helsinki', name: 'HELSINKI', meta: 'HELSINKI THUNDER', modes: [['race', 'NEW CIRCUIT']], path: thunder, secs: 6 }] : []),
  ...(RIGA_FLAG ? [{ id: 'riga', name: 'RĪGA', meta: 'BIKERNIEKI', modes: [['race', 'NEW CIRCUIT']], path: bikernieki, secs: 6 }] : []),
] : [];

// The country over the cities (Martin 20 Dec 2026, of a garage with Finland's Hämeenlinna to come: "as we will have a
// country dimension to the game now ... perhaps on the left near the city selectors there will also be a country one?
// switching countries then should show the cities on nearly their usual spot"). A city's country is Estonia unless it
// says otherwise here; the flags show only once two countries have cities (until then the top line is as it was).
export const COUNTRIES = [{ id: 'ee', name: COUNTRY_NAMES.ee }, { id: 'fi', name: COUNTRY_NAMES.fi }, { id: 'lv', name: COUNTRY_NAMES.lv }].filter((k) => CITIES.some((c) => countryOf(c.id) === k.id));
// (the new top line, the WHERE TO? map and the picked card's TOP 5 live since Finland launched with them, ?fin=0 without:
// Martin 20 Dec 2026, "make this stay behind fin=1 ... when launching finland ... the garage and city will go live together")
// (and behind ?riga=1, which brings Latvia)
const GNEW = FIN_FLAG || RIGA_FLAG;
// (the MAP button: a folded map with a pin, drawn as the rest of the garage's marks)
const MAP_ICON = '<svg viewBox="0 0 36 36" aria-hidden="true"><path class="fold" d="M4 11l10-4 12 4 10-4v22l-10 4-12-4-10 4z M14 7v22 M26 11v22"/>'
  + '<path class="pin" d="M26 3c-3.6 0-6 2.6-6 5.8 0 4.2 6 10.2 6 10.2s6-6 6-10.2C32 5.6 29.6 3 26 3z"/><circle cx="26" cy="8.8" r="2"/></svg>';
// a lap's height along it (src/race/heights.json, tools/track-heights.mjs: 64 points from the start, metres over its
// lowest) as a filled line under the picked card's top five
function profile(h) {
  if (!h) return '';
  const top = Math.max(...h), k = top > 0 ? 34 / Math.max(top, 6) : 0, n = h.length - 1;
  let d = '';
  for (let i = 0; i <= n; i++) d += `${i ? 'L' : 'M'}${(i * 200 / n).toFixed(1)} ${(38 - h[i] * k).toFixed(1)}`;
  return `<span class="gprof"><svg viewBox="0 0 200 40" preserveAspectRatio="none" aria-hidden="true"><path class="ga" d="${d}L200 40L0 40Z"/><path class="gl" d="${d}"/></svg>`
    + `<small>HEIGHT ON THE LAP · ${Math.round(top)} M</small></span>`;
}

// The drag strip at Ülenurme (?drag=1, desktop only, Martin 27 Nov 2026: "ÜLENURME TOOMEMÄE MAJORAADI, toomemäe in
// the center and default pick"): a card left of Toomemägi. Its outline is the quarter mile seen from the start line,
// two wide lanes running away into the distance as on the motorway sign without its bridge (Martin 28 Nov: "two wide
// lines going in to the perspective ... still neon and still highlighting two cars going at it"), the start line
// across both. A car in each lane: off the line together, the left one quicker away, the right one through first by
// a nose, both smaller as they go, then a rest at the end.
export const DRAG_LANES = 'M50 950L365 950L383 70L318 70Z M435 950L750 950L482 70L417 70Z';
// (a car: its light and a streak behind it, turned along its lane and shrinking with the distance; keyTimes / keySplines
// for both its move and its size, so the two keep together)
function dragCar(cls, path, end, spline, secs) {
  const keys = `keyTimes="0;${end};1" keySplines="${spline};0 0 1 1"`;
  // (the streak grows as the car gets going and goes out once it is through)
  const streak = `<animateTransform attributeName="transform" type="scale" values="0.2 1;1 1;1 1;0 1;0 1" keyTimes="0;0.3;${end};${end + 0.06};1" dur="${secs}s" repeatCount="indefinite"/>`;
  return `<g class="dot ${cls}"><animateMotion rotate="auto" keyPoints="0;1;1" calcMode="spline" ${keys} dur="${secs}s" repeatCount="indefinite" path="${path}"/>`
    + `<g><animateTransform attributeName="transform" type="scale" values="1;0.3;0.3" calcMode="spline" ${keys} dur="${secs}s" repeatCount="indefinite"/>`
    + `<polygon class="streak" points="0,-27 -240,0 0,27">${streak}</polygon><circle r="74" class="glow"/><circle r="30"/></g></g>`;
}
const DRAG_PATH = { w: '800', h: '1000', draw: (secs) => `<svg viewBox="0 0 800 1000" aria-hidden="true"><path class="lane" d="${DRAG_LANES}"/>`
    + `<path class="halo" d="${DRAG_LANES}"/><path class="tube" d="${DRAG_LANES}"/><path class="core" d="${DRAG_LANES}"/><line class="sf" x1="78" y1="860" x2="722" y2="860"/>`
    + dragCar('a', 'M222 860L342 120', 0.75, '0.4 0.08 0.75 0.75', secs)
    + dragCar('b', 'M578 860L458 120', 0.735, '0.55 0.02 0.7 0.68', secs) + '</svg>' };
// (the same two lanes, still, as the drag strip's small mark on its pill in the driving screen's track bar, main.js)
export const DRAG_MARK = `<svg class="trk dg" viewBox="0 0 800 1000" aria-hidden="true"><path d="${DRAG_LANES} M78 860H722"/></svg>`;
export const DRAG_CARD = { id: 'drag', name: 'ÜLENURME', km: '0.4', surface: 'ASPHALT', meta: 'DRAG STRIP · 1/4 MILE', modes: [['race', 'DRAG RACE'], ['', 'PRACTICE']], path: DRAG_PATH, secs: 3.6,
  // (a drag strip's time is seconds and thousandths, not a lap's minutes)
  fmt: (ms) => (ms / 1000).toFixed(3) };
// Each city's drag strip as its tab on LAP TIMES says it, here and seen from the other cities (Martin 26 Dec 2026, of Malmi's in
// Helsinki: "actually add then to the lap times part the malmi drag too"). where: under the tab seen from another city, for a strip
// that is no card in the garage
export const DRAG_CARDS = {
  tartu: { ...DRAG_CARD, dist: '1/4 MILE', runs: (n) => `${n} clean quarter mile${n === 1 ? '' : 's'} at Ülenurme`,
    none: 'No drag races yet: pull into a lane at Ülenurme, and race whoever takes the other one.' },
  helsinki: { ...DRAG_CARD, name: 'MALMI DRAG', km: '0.2', meta: 'DRAG STRIP · 1/8 MILE', dist: '1/8 MILE', runs: (n) => `${n} clean eighth mile${n === 1 ? '' : 's'} on Malmi's runway`,
    where: 'in Helsinki, on the old airfield at Malmi', none: 'No drag races yet: drive into a halo by the gate on Malmi\'s runway.' },
};

// A fresh page always opens with Toomemägi picked (Martin 23 Nov: the last pick is not remembered); a link
// with ?track=raadi opens with that one (?track=drag with the drag strip's card there).
export function pickedTrack(drag = false) {
  const t = new URLSearchParams(location.search).get('track');
  return TRACKS.some((x) => x.id === t) || (drag && t === 'drag') ? t : 'toome';
}

// record(id): the best time of all { ms, name, car } or null; mine(id): this player's best { ms } or null;
// drag: the drag strip's card too, first in the row
// recordOf(city, id), mineOf(city, id): the same of the other city's tracks; online(city): how many are online there
// (null: not known); onView(city): the city whose tracks are shown changed; onCount(): ask again how many are online
// dragAway(city): that city's cards seen from another's garage have its drag strip's too, as at home (?drag=1 in the address
// is kept by the city change: Martin 2 Dec, "if i have chosen drag=1 then when navigating to tartu, the ülenurme track card is not shown")
// top(city, id): the track's five quickest drivers [{ ms, name, car }], shown on the picked card on a computer
export function createTrackPicker({ after, record, mine, onOpenBoard, onPick, drag = false, dragAway = () => false, recordOf = null, mineOf = null, online = null, full = null, onView = null, onCities = null, onCount = null, drift = null, top = null }) {
  // (Ülenurme's strip first in its city's row, as it always was; Malmi's after Helsinki's circuit)
  const strip = (city, l) => (!DRAG_CARDS[city] ? l : city === 'tartu' ? [DRAG_CARD, ...l] : [...l, DRAG_CARDS[city]]);
  const own = drag ? strip(CITY, TRACKS) : TRACKS;
  const cardsOf = (city) => (city === CITY ? own : dragAway(city) ? strip(city, CITY_TRACKS[city]) : CITY_TRACKS[city]);
  let view = CITY, awayPick = 'toome';           // the city whose tracks are shown, and the track picked of the other city's
  let picked = pickedTrack(drag);
  // The garage's top line (Martin 20 Dec 2026: "quite a lot of room left and right the linnaring logo ... shove the
  // linnaring logo to the left and use that new freed space on both platforms"): the logo with its line under it on the
  // left, then the countries' flags, the city tabs and the MAP button that opens WHERE TO? (src/race/wheremap.js)
  const menu = after.parentNode, logo = menu.querySelector('.logo');
  const head = GNEW ? document.createElement('div') : null;
  const nav = document.createElement('div');
  nav.className = 'gnav';
  if (GNEW) {
    document.body.classList.add('gnew');
    head.id = 'ghead';
    const brand = document.createElement('div');
    brand.className = 'gbrand';
    (logo || after).before(head);
    if (logo) brand.append(logo);
    brand.append(after);
    head.append(brand, nav);
    // (its line without "the circuit", centred under the logo: Martin 20 Dec 2026)
    after.innerHTML = 'Time-attack<i class="dot"></i>Race others<i class="dot"></i>Roam freely';
  }
  const el = document.createElement('div');
  el.id = 'trackpick';
  el.setAttribute('role', 'radiogroup');
  el.setAttribute('aria-label', 'Track');
  (head || after).after(el);
  let shown = '', navShown = '';
  const lastIn = {};                                // (the city last shown in each country, for its flag)
  // a card's outline: the tube, the start line across a lap (a start mark on a stage), the dot and its tail going round
  // (t.secs a time; p.draw: a card drawn its own way, the drag strip's)
  function outline(t) {
    const p = t.path;
    if (p.draw) return p.draw(t.secs);               // (the drag strip's own picture: two lanes and two cars)
    const tail = `<path d="${p.d}" class="tail" pathLength="1000" stroke-dasharray="${TAIL} ${1000 - TAIL}"><animate attributeName="stroke-dashoffset" from="${TAIL}" to="${TAIL - 1000}" dur="${t.secs}s" repeatCount="indefinite"/></path>`
        + `<g class="dot"><circle r="44" class="glow"/><circle r="19"/><animateMotion dur="${t.secs}s" repeatCount="indefinite" path="${p.d}"/></g>`;
    const sf = p.start ? `<circle class="sf" cx="${p.start[0]}" cy="${p.start[1]}" r="9"/>` : `<line class="sf" x1="${p.sf[0]}" y1="${p.sf[1]}" x2="${p.sf[2]}" y2="${p.sf[3]}"/>`;
    return `<svg viewBox="0 0 ${p.w} ${p.h}" aria-hidden="true"><path class="halo" d="${p.d}"/><path class="tube" d="${p.d}"/><path class="core" d="${p.d}"/>${sf}${tail}</svg>`;
  }
  // (Rapla's KART card: the drift record and your best drift under the lap's, in the drift pill's colours; Martin 19 Dec
  // 2026, the card's tags "online races, time attack, drift". drift(): { top: { pts, name } | null, mine: points })
  const fmtPts = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, '\u2009');
  function driftRow() {
    const d = drift?.();
    if (!d) return '';
    const r = d.top;
    return `<em class="dr">DRIFT</em><span class="dr">${r ? `<b>${fmtPts(r.pts)}</b><small>${escapeHtml(r.name || '')}${d.mine ? ` · YOU ${fmtPts(d.mine)}` : ''}</small>` : d.mine ? `<small>YOU ${fmtPts(d.mine)}</small>` : '<small>NO SCORE YET</small>'}</span>`;
  }
  // the top line's flags, city tabs (the shown city's country's) and MAP button
  function navHtml() {
    const land = countryOf(view);
    lastIn[land] = view;
    const flags = COUNTRIES.length > 1 ? `<span class="gflags" role="radiogroup" aria-label="Country">${COUNTRIES.map((k) => `<button class="${k.id === land ? 'on' : ''}" data-country="${k.id}" role="radio" aria-checked="${k.id === land}">`
      + `<i class="gflag ${k.id}"></i><span class="gft"><b>${k.name}</b><small data-cn="${k.id}"></small></span></button>`).join('')}</span><i class="gsep"></i>` : '';
    const tabs = CITIES.length ? `<span class="tcity" role="radiogroup" aria-label="City">${CITIES.filter((c) => countryOf(c.id) === land).map((c) => `<button class="${c.id === view ? 'on' : ''}" data-city="${c.id}" role="radio" aria-checked="${c.id === view}"><b>${c.name}</b><small data-n="${c.id}"></small></button>`).join('')}</span>` : '';
    return flags + tabs + (CITIES.length ? `<button class="gmap" data-gmap aria-label="Map of the cities">${MAP_ICON}<span>MAP</span></button>` : '');
  }
  // (the picked card's right side on a computer: the track's top five and its height along the lap)
  function board(t, fmt) {
    if (!top) return '';
    const rows = top(view, t.id) || [];
    return `<span class="gtop"><em>${escapeHtml(t.name)} · TOP 5</em><span class="gtl">${rows.length ? rows.map((r, i) => `<span><i>${i + 1}</i><b>${escapeHtml(r.name || '')}</b><small>${escapeHtml(r.car || '')}</small><u>${fmt(r.ms)}</u></span>`).join('') : '<small class="gnone">NO TIMES YET</small>'}</span>`
      + `${profile(HEIGHTS[`${view}:${t.id}`])}</span>`;
  }
  function render() {
    // (the cities: this one lit, as a picked track is)
    const away = view !== CITY, cards = cardsOf(view), sel = away ? awayPick : picked;
    const nh = GNEW ? navHtml() : '';
    if (nh !== navShown) { navShown = nh; nav.innerHTML = nh; }
    const html = (!GNEW && TLN_FLAG ? `<span class="tcity" role="radiogroup" aria-label="City">${CITIES.map((c) => `<button class="${c.id === view ? 'on' : ''}" data-city="${c.id}" role="radio" aria-checked="${c.id === view}"><b>${c.name}</b><small data-n="${c.id}"></small></button>`).join('')}</span>` : '') + cards.map((t) => {
      const on = t.id === sel, r = away ? recordOf?.(view, t.id) : record(t.id), m = !on ? null : away ? mineOf?.(view, t.id) : mine?.(t.id), fmt = t.fmt || ((ms) => fmtTime(ms / 1000));
      return `<button class="tcard${on ? ' on' : ''}" data-track="${t.id}" role="radio" aria-checked="${on}">
        <span class="in">${outline(t)}
        <span class="tx">${t.rows ? `<b class="nm two">${t.rows.map((w) => `<span>${w}</span>`).join('')}</b>` : `<b class="nm">${t.name}</b>`}<small class="meta">${t.km} KM · <i>${t.surface}</i>${on ? `<u style="text-decoration:none"> · ${t.meta}</u>` : ''}</small>
        <span class="modes">${t.modes.map(([c, w]) => `<i class="${c}">${w}</i>`).join('')}</span>
        <span class="dl"><em>RECORD</em><span>${r ? `<b>${fmt(r.ms)}</b>${on ? `<small>${escapeHtml(r.name || '')}${r.car ? ` · ${escapeHtml(r.car)}` : ''}</small>` : ''}` : '<small>NO TIME YET</small>'}</span>
        ${on ? `<em>YOUR BEST</em><span>${m ? `<b>${fmt(m.ms)}</b>` : '<small>–</small>'}</span>` : ''}${on && t.drift ? driftRow() : ''}</span>
        </span>${on && GNEW ? board(t, fmt) : ''}</span>
      </button>`;
    }).join('');
    if (html !== shown) { shown = html; el.innerHTML = html; fit(); }
    counts();
  }
  // a name (and its KM · SURFACE line) too long for its card gets smaller letters instead of being cut or running into
  // the next card (Martin 3 Dec 2026, a phone: ÜLENURM, TOOMEMÄGI over MAJORAADI's card, GRAV). Measured against the
  // card's inner right edge, again when the row changes size and when the fonts have come; the line's extra words on a
  // picked card (· OLD TOWN · ...) are left out of the measure and may still end in "…" as before.
  // (a phone's short row has each card as a pill with name and line side by side: there the two shrink together)
  const fitRO = window.ResizeObserver ? new ResizeObserver(() => fit()) : null;
  let fitSeen = null;
  function fit() {
    if (!el.offsetParent) return;
    const cards = [...el.querySelectorAll('.tcard')];
    if (fitRO && fitSeen !== cards[0]) { fitSeen = cards[0]; fitRO.disconnect(); fitRO.observe(el); for (const c of cards) fitRO.observe(c); }
    for (const t of el.querySelectorAll('.tcard .tx, .tcard .nm, .tcard .meta')) if (t.style.fontSize) t.style.fontSize = '';
    const shrink = (t, right, floor) => {
      const u = t.querySelector('u'), w = t.scrollWidth - (u ? u.offsetWidth : 0), room = right - t.getBoundingClientRect().left;
      if (room > 0 && w > room + .5) t.style.fontSize = `${(parseFloat(getComputedStyle(t).fontSize) * Math.max(floor, room / w) * .97).toFixed(2)}px`;
    };
    for (const c of cards) {
      const r = c.getBoundingClientRect(), tx = c.querySelector('.tx');
      if (!r.width || !tx) continue;
      const right = Math.min(r.right - parseFloat(getComputedStyle(c).paddingRight || 0), document.documentElement.clientWidth - 6);   // (a card that runs past the screen's edge: the words stay on it)
      if (getComputedStyle(tx).flexDirection === 'row') shrink(tx, right, .6);
      else for (const t of c.querySelectorAll('.nm, .meta')) shrink(t, right, t.classList.contains('nm') ? .5 : .6);
    }
  }
  document.fonts?.ready.then(() => fit());
  // how many are online in each city, under its name on the city buttons (Martin 29 Nov 2026: "bigger letters: the
  // city, smaller letter below online x", then "online: X", both cities): written into the buttons, not into the html compared above, so
  // a new count does not draw the cards again (and start their dots' laps over)
  function counts() {
    for (const s of nav.querySelectorAll('[data-cn]')) {
      const n = CITIES.filter((c) => countryOf(c.id) === s.dataset.cn).reduce((a, c) => a + (online?.(c.id) || 0), 0), t = `ONLINE: ${n}`;
      if (s.textContent !== t) s.textContent = t;
    }
    for (const s of (GNEW ? nav : el).querySelectorAll('.tcity [data-n]')) {
      // (a full room says so instead, on a warm red, so a newcomer picks the other city: Martin 2 Dec 2026)
      const f = !!full?.(s.dataset.n), n = online?.(s.dataset.n), t = f ? 'SERVER FULL' : `ONLINE: ${n != null ? n : '–'}`;
      if (s.textContent !== t) s.textContent = t;
      s.parentNode.classList.toggle('full', f);
    }
  }
  // a city shown (a tab, a flag, the map), and with it its track picked (the map's track chips)
  function showCity(city, track = null) {
    if (city !== view) {
      view = city;
      if (!cardsOf(view).some((x) => x.id === awayPick)) awayPick = 'toome';       // (three cities: a track the last one had and this has not)
    }
    if (track && cardsOf(view).some((x) => x.id === track)) {
      if (view !== CITY) awayPick = track;
      else if (track !== picked) { picked = track; render(); onView?.(view); onPick?.(picked); return; }
    }
    render();
    onView?.(view);
  }
  let whereOpen = false;
  function openMap(btn) {
    if (whereOpen) return;
    whereOpen = true;
    import('./wheremap.js').then(({ openWhere }) => openWhere({
      menu, countries: COUNTRIES, cities: CITIES.map((c) => ({ id: c.id, name: c.name, country: countryOf(c.id), tracks: cardsOf(c.id).map((t) => ({ id: t.id, name: t.name })) })),
      online: (c) => online?.(c) ?? null, full: (c) => !!full?.(c), view, picked: (c) => (c === CITY ? picked : c === view ? awayPick : 'toome'),
      onPick: (c, t) => showCity(c, t), onClose: () => { whereOpen = false; btn?.focus({ preventScroll: true }); },
    })).catch(() => { whereOpen = false; });
  }
  nav.addEventListener('click', (e) => {
    const m = e.target.closest('[data-gmap]');
    if (m) { m.blur(); openMap(m); return; }
    const f = e.target.closest('[data-country]');
    if (f) {
      f.blur();
      const land = f.dataset.country;
      if (land === countryOf(view)) return;
      showCity(lastIn[land] || (countryOf(CITY) === land ? CITY : CITIES.find((c) => countryOf(c.id) === land)?.id));
      return;
    }
    const c = e.target.closest('[data-city]');
    if (c) { c.blur(); if (c.dataset.city !== view) showCity(c.dataset.city); }
  });
  el.addEventListener('click', (e) => {
    const c = e.target.closest('[data-city]');
    if (c) { c.blur(); if (c.dataset.city !== view) showCity(c.dataset.city); return; }
    const b = e.target.closest('[data-track]');
    if (!b) return;
    b.blur();
    if (b.dataset.track === (view !== CITY ? awayPick : picked)) return;          // (a click only picks: the lap times are on their own button, Martin 23 Nov)
    if (view !== CITY) { awayPick = b.dataset.track; render(); onView?.(view); return; }
    picked = b.dataset.track;
    render();
    onPick?.(picked);
  });
  render();
  // (the other city's records and how many are online there, for its side of the toggle)
  if (TLN_FLAG) setTimeout(() => onCities?.(), 0);
  // (and kept fresh while the garage shows: this city's from the players in the room, the other's asked of its room
  // at most every 30 s, board.js askOnline)
  if (TLN_FLAG) setInterval(() => { if (!document.hidden && el.offsetParent) { onCount?.(); counts(); if (!GNEW) align(); } }, 3000);
  // (the live garage's city column, without ?fin=1: its left side in line with the car picker below, its picked car's
  // panel since 6 Dec; Martin 29 Nov 2026, "the city selector to lock in with the left hand side of the first car
  // selector". The car row is centred and stops growing on a wide screen, so where that column starts is measured, when
  // the garage or the car row changes size, and handed to the style sheet as --city-x (its width as --city-w); the
  // scroll of the car row on a phone does not count)
  let alignX = null, alignW = null, watched = null;
  function align() {
    const g = document.querySelector('#cards > .gcol');
    if (TLN_FLAG && g && watched !== g && window.ResizeObserver) { watched = g; new ResizeObserver(() => align()).observe(g); }
    if (!g || !el.offsetParent) return;
    const x = Math.max(0, Math.round(g.getBoundingClientRect().left + g.parentElement.scrollLeft - el.getBoundingClientRect().left));
    const w = el.querySelector('.tcity')?.offsetWidth || 0;   // (and its width, for the empty piece at the row's other end)
    if (x !== alignX || w !== alignW) { alignX = x; alignW = w; el.style.setProperty('--city-x', `${x}px`); el.style.setProperty('--city-w', `${w}px`); }
  }
  if (TLN_FLAG && !GNEW) { if (window.ResizeObserver) new ResizeObserver(() => align()).observe(el); requestAnimationFrame(align); }
  // (the garage opens on the track the car is at, Martin 26 Nov: the TOOMEMÄGI button or H, then the garage and
  // DRIVE, took the car back to Raadi because the picker still said Raadi. Not a pick: no tyres change.)
  function follow(id) { if (id !== picked) { picked = id; render(); } }
  // (back on this city's own tracks: the car drove on here with the other city's still shown, main.js startDriving)
  function home() { if (view !== CITY) { view = CITY; render(); onView?.(view); } }
  // away: the other city's track picked here, { city, track, name } (null: this city's tracks are the ones shown)
  return { get picked() { return picked; }, get view() { return view; }, get away() { const t = view !== CITY && (cardsOf(view).find((x) => x.id === awayPick) || cardsOf(view)[0]); return t ? { city: view, track: t.id, name: t.name } : null; }, pick: showCity, has: (c, t) => cardsOf(c).some((x) => x.id === t), follow, home, render, fit, el, head };
}
