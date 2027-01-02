// LINNARING server: the static game is served as assets; this Worker answers /api/*.
//
// One Durable Object ("lobby") holds everyone who has the game open. Each browser keeps a
// WebSocket to it and sends its car's position about ten times a second while someone else is
// online; the lobby passes positions on to the others and announces joins, leaves and name
// changes. The sockets use the hibernation API, so an idle lobby costs nothing.
//
// Lap times live in the lobby's SQLite storage (table `laps`). GET /api/laps.csv downloads all
// of them; GET /api/board gives the best lap per car, all time and today (Tartu time). The times of
// the Raadi rally stage are kept in the same table (track 'raadi', Martin 23 Nov 2026) and go out in
// the same board, under `raadi`.
//
// Nobody logs in, so everything a browser sends is treated as hostile: see "Limits" and "Lap
// tickets" below for what keeps one visitor from spoiling the board, freezing the other players'
// games or using up the free plan's daily allowance.
import { DurableObject } from 'cloudflare:workers';
import { moved } from './moved.js';
export { Stats } from './stats.js';
import { CARS, carHidden } from '../src/cars/specs.js';
import { RaceDesk, SEEN_EARLY } from './race.js';
import { DragDesk } from './drag.js';
import { DRAG_TRACK, dragStripOf, stripDW, dragSeries } from '../src/race/dragrules.js';
import LAP from '../src/race/track.json';
import STAGE from '../src/race/raadi.json';
import { throughGate } from '../src/race/lapgates.js';
import { LAP_GATES, MAX_SKIPS, courseOf, raceCourseOf } from './follow.js';
import { ADJ, NOUN } from '../src/net/names.js';
import { badName } from './badnames.js';
import { milderIn, renameOld } from './oldnames.js';
import { cleanPlate, plateLetters } from '../src/net/plates.js';
import { carLimitsSteps, judgeDrive, OVER_MAX, GAS_OVER } from '../src/race/plausible.js';
import { OLD_PAGES_UNTIL, LIVE_FROM } from './cutover.js';
import { liveCheck, liveOk, LIVE_MS, LIVE_MIN, LIVE_MAX, LIVE_MISS } from './livecheck.js';
import { makeTops, addTop, newDay, topOf, placeOf } from './tops.js';
import { makeSum, addSum, sumView } from './lapsum.js';
import { stageCheck } from './stagecheck.js';
import { veloCheck } from './velocheck.js';
import { rxCheck, rxLoose, SM_CHECK, TAPA_CHECK, VANTAA_CHECK, VANAMOISA_CHECK, AHVRX_CHECK, BIKRX_CHECK, SPEED_CHECK } from './rxcheck.js';
import { SM_RULES, SM_LAP_MIN } from '../src/race/smrules.js';
import { TAPA_RX, TAPA_LAP_MIN } from '../src/race/taparules.js';
import { TAPA_PRACTICE } from '../src/race/tapapractice.js';
import { VANTAA_PRACTICE } from '../src/race/vantaapractice.js';
import { VANAMOISA_PRACTICE } from '../src/race/vanamoisapractice.js';
import { VANTAA_RX, VANTAA_LAP_MIN } from '../src/race/vantaarules.js';
import { VANTAA_LAP } from '../src/race/vantaalap.js';
import { VANAMOISA_RX, VANAMOISA_LAP_MIN } from '../src/race/vanamoisarules.js';
import { AHVRX_RX, AHVRX_LAP_MIN } from '../src/race/ahvrxrules.js';
import { BIKRX_RX, BIKRX_LAP_MIN, bikRxWay } from '../src/race/bikrxrules.js';
import { SPEED_TRACK, SPEED_RX, SPEED_LAP_MIN } from '../src/race/speedwayrules.js';
import { RX_TRACK, LAP_MIN_MS as RX_LAP_MIN, P as RX_P, FINISH_I as RX_FIN, CPS as RX_CPS } from '../src/race/rxrules.js';
import { VELO_TRACK, LAP_MIN_MS as VELO_MIN, toXZ as veloXZ, FIN_U, FIN_V0, FIN_V1, onOval as veloOval } from '../src/race/velorules.js';
import { SPLIT_KEY as STAGE_SPLITS } from '../src/race/raadirules.js';
import { ROOM_AT, alwaysJudged } from '../src/idlepark.js';
import { CRASH_PEN, crashesIn } from '../src/cars/crash.js';
import { cutPenIn } from '../src/race/piritacuts.js';
import { audruCuts } from '../src/race/audrucuts.js';
import { raplaLimits, dimsOf } from '../src/race/raplalimits.js';
import { ahvLimits } from '../src/race/ahvlimits.js';
import { thunderLimits } from '../src/race/thunderlimits.js';
import { bikLimits } from '../src/race/biklimits.js';
import { KUDOS_GAP_S, KUDOS_PAIR, KUDOS_KEEP, KUDOS_UNDO_S, kudosFrom, kudosFair, kudosLast } from '../src/net/kudosrules.js';
import { HORN_MAX, HORN_WINDOW_S, HORN_REACH } from '../src/net/hornrules.js';
import { LINE_TRACK, lineAll, lineStealth, lineHour, partHour, partS, LINES_MAX, lineWorth, PART_KINDS, DRAG_HOUR, DRAG_MAX, LINE_VELO, VELO_PART_S, VELO_HOUR, VELO_MAX, LINE_RX, RX_PART_S, RX_MIN, RX_HOUR, RX_MAX, LINE_SPEED, SPEED_HOUR, SPEED_MAX } from '../src/race/laplines.js';
import { JUMP_TRACK, JUMP_TOP, JUMP_SAMPLES, jumpRefused, jumpTopSpeed, jumpSpotGuess } from '../src/world/ermroof.js';
import { TLAP_TRACK, TLAP_TOP, TLAP_SAMPLES, towerLapRefused } from '../src/world/tln/towerrules.js';
import { driftOf, holdOf, DRIFT_TOP, DRIFT_LEAST, DRIFT_V } from '../src/race/driftscore.js';
const DRIFT_TYRES = ['road', 'gravel', 'road+gravel', 'gravel+road'];
import { driftSeen, seenOk, SEEN_MS, SEEN_MAX } from './driftcheck.js';
import { heldToLine, paceOf, LINE_ROOMS } from './seenline.js';
import { DriftRuns } from './driftruns.js';
import { RULES as AHV_RUNS } from '../src/race/ahvdriftrun.js';
import { RULES as BIK_RUNS } from '../src/race/bikdriftrun.js';
import { raceOn } from '../src/race/racelive.js';

// a stage run's split times (ms, as sent) against the drive's own (worker/stagecheck.js): the same lines, each
// within 0.6 s, the page's being up to the crashes' penalty seconds later (it counts them as they happen)
function splitsHold(sent, cp, drive, crashPen = 0) {
  let sp;
  try { sp = typeof sent === 'string' ? JSON.parse(sent) : sent; } catch { return false; }
  if (cp !== STAGE_SPLITS || !Array.isArray(drive) || !Array.isArray(sp) || sp.length !== drive.length) return false;
  return sp.every((v, k) => v - drive[k] >= -600 && v - drive[k] <= 600 + crashPen * 1000);
}

const TRACK = 'toomemagi';
const TOP_N = 10;                 // a lap among its car's ten best waits for its drive to be judged (wouldLead)
const TOP_DRIVES = 3;             // the drives kept of each car's best drivers on each track (top_drives)
const DRIVE_NEAR = 10 * 60000;    // ms from a lap's end within which its logged drive came (topDrivesMore)
// The shortest time believed on each circuit (driving time, penalty seconds left out). Until 25 Nov 2026 these were
// 60 s and 45 s, and a lap of 61 s posted by hand would have topped the board (security review: the record was
// 2:40.25). Raadi's stage, 1.73 km of gravel: 70 s is 89 km/h (the best on 1 Dec 2026: 1:40.95).
// A circuit's least time is 1.3 times its pace from its shape alone (tools/race/pace-geometric.mjs: every bend at
// 3 g, 342 km/h on the straights, nobody drives that). Until 1 Dec 2026 Toomemägi's was 2:00 and Pirita-Kose's 2:28 at
// the same average pace, and the Rocket's record had come down to 2:00.24 (Martin: "check that potential lap records
// are not limited by the allowed floor"): a quicker honest lap would have been dropped without a word. What holds a
// made-up fast lap off the board is not this but the rest: a lap among its car's ten best waits for its drive, which
// must pass the lap gates, the car check, the server's clock and the live check.
const LAP_MIN = { tartu: 90000, tallinn: 96000, parnu: 58800, rapla: 34800, hameenlinna: 60500, helsinki: 64000, riga: 61700 };     // Toomemägi 69.2 s, Pirita-Kose 73.9 s, Audru 45.2 s, Rapla's kart track 26.8 s from the shape alone (27.2 until its edges moved onto the white lines, 13 Dec)
// a lap or stage run timed by the server's clock is at least this long (each track's own least time is asked of the lap
// itself; 30 s until 1 Dec 2026, when the velodrome's laps of 11 to 20 s came)
const MARK_MIN = 5000;
// a lap's start mark taken from the page's own moment (lapMark's at): at most this long before it came (a mark held up
// on its way), or with a mark told again after a lost connection, this long (an hour, the longest lap); and a start
// told again within RE_SAME of the one the server has is that one
const START_LATE = 10000, START_RE = 3600000, RE_SAME = 5000;
const LIVE_KEEP = 5;              // a lap's seen places kept in storage every so many (10 s)
// the other circuits whose times are kept, with that shortest time
// (the Pirita velodrome's lap since 1 Dec 2026: 333 m round, the best about 11 s; src/race/velorules.js)
// (and the Audru rallycross's since 8 Dec 2026, Pärnu's room only: src/race/rxrules.js, about 1060 m, a lap over 30 s)
// a rallycross lap's tyres (src/race/rxlap.js tyresOf, 10 Dec 2026): always kept, road too, and both kinds when the
// other was on for more than 5 s ('road+gravel': mostly road); a page from before says none (null: not known)
const RX_TY = new Set(['road', 'gravel', 'road+gravel', 'gravel+road']);
const rxTyres = (t) => (RX_TY.has(t) ? t : null);
// the rooms whose track 'rx' is a course of their own: Audru's rallycross, Rapla's SUPERMOTO, Tapa's autocross (Tallinn's map),
// Vantaa's kart track (Helsinki's), Ahvenisto's rallycross (Hämeenlinna's), Biķernieki's (Riga's), the Vanamõisa ringrada (Tartu's)
const RX_ROOMS = new Set(['tartu', 'parnu', 'rapla', 'tallinn', 'helsinki', 'hameenlinna', 'riga']);
// (Tapa's autocross, Tallinn's, and Vantaa's kart track, Helsinki's, practice tracks for now: no lap of them is kept,
// src/race/tapapractice.js, vantaapractice.js; the Vanamõisa ringrada, Tartu's, vanamoisapractice.js)
const RX_PRACTICE = new Set([...(TAPA_PRACTICE ? ['tallinn'] : []), ...(VANTAA_PRACTICE ? ['helsinki'] : []), ...(VANAMOISA_PRACTICE ? ['tartu'] : [])]);
const STAGES = { raadi: 70000, [VELO_TRACK]: VELO_MIN, [RX_TRACK]: RX_LAP_MIN, [SPEED_TRACK]: SPEED_LAP_MIN };
// (the Biķernieki speedway, Riga's room alone, src/race/speedwayrules.js: a course of the rallycross's kind on a track name of its own)
const isCourse = (track) => track === RX_TRACK || track === SPEED_TRACK;
// New laps from one address in an hour, and laps under one name in a Tartu day (a ticket saved up for hours could
// post its laps all at once, 50 a request: thousands a minute from one script). A lap takes over 2 minutes, so one
// player drives under 30 an hour; this leaves room for a household or a classroom behind one address.
// (the velodrome's short laps are not counted against the day's: a page sends only its bests there, src/race/velolap.js)
const LAPS_IP_HOUR = 120, LAPS_NAME_DAY = 300;
// the velodrome's banking: a lap's sideways pull may be this share of the tyres' grip on the flat (src/race/plausible.js)
const VELO_GRIP_K = 2.4;
// A lap as the server's own clock timed it, from the page's marks at its start and finish (see lapMark), against
// the lap time the page gives: the server's may be this much shorter (a mark slow on its way) or longer (the same,
// and the 2 s of freezes a lap is forgiven: SLOW_FREE in src/race/race.js). Past that the lap was not driven in
// real time (slow motion: the game slows down under 20 frames a second, and the lap clock once slowed with it).
// How far the server's clock may be from a lap's time. More than the lap time is what slow motion looks like: 2 s
// the page's own clock may lose to slow frames (SLOW_FREE in src/race/race.js) and 1.5 s for the finish mark's way
// here. Less than the lap time is a start mark held up on its way: 1.5 s (5 s for an hour on 26 Nov 2026; Martin:
// "this back to 1.5s actually instead of 5").
const CLOCK_UNDER = 1500, CLOCK_OVER = 3500;
const cleanTrack = (s) => (typeof s === 'string' && Object.hasOwn(STAGES, s) ? s : TRACK);

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' },
});
const tartuDay = (d = new Date()) => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Tallinn' }).format(d);   // YYYY-MM-DD
// A driver name: no control characters or angle brackets, none of the invisible characters that
// reverse or hide text, at most two stacked accents on a letter, 20 characters.
const cleanName = (s) => String(s ?? '').normalize('NFC')
  .replace(/[\u0000-\u001f\u007f-\u009f<>­؜᠎​-‏‪-‮⁠-⁯﻿￹-￻]/g, '')
  .replace(/(\p{M}{2})\p{M}+/gu, '$1')
  .replace(/\s+/g, ' ').trim().slice(0, 20).trim();
// only cars the game has (anything else, such as "constructor", broke the other browsers)
// (a car not shown to anyone yet is no car here: not driven online, no laps of it on the board; SHOW_HIDDEN=1
// in a local test server's variables lets them in, for tools/rocket-online-test.mjs)
// (`city`: the room's. Finland's two take the cars FIN_CARS in specs.js names, none since 26 Dec 2026: nobody else
// comes there)
let showHidden = false;
const cleanCar = (s, city) => (typeof s === 'string' && Object.hasOwn(CARS, s) && (showHidden || !carHidden(s, city === 'hameenlinna' || city === 'helsinki')) ? s : '');
// A car this room still hides but a page drives (8 Dec 2026: the Murciélago's release; the new page was served some
// minutes before the room restarted on the new code, so the room took Martin's car for a 190E and refused his winning
// 11.572 at 197 km/h as too quick for one, NO WINNER): kept on the socket as `hc` beside the car the room took, so the
// drag strip judges the run by the car it was (worker/drag.js), off the board as a car not shown yet.
const hiddenCar = (s, city) => (typeof s === 'string' && Object.hasOwn(CARS, s) && !cleanCar(s, city) ? s : '');
const cleanWhere = (w) => (w === 'map' || w === 'garage' || w === 'away' || w === 'watch' ? w : '');
// whom a spectator watches (Martin, 2026-11-23): another player's id, short letters and digits only
// one received thumbs up: [sender id, their name then, when (ms)]; a bare id from pages before 24 Nov
const cleanKudo = (v) => {
  if (typeof v === 'string') { const id = cleanOn(v); return id ? [id, '', 0] : null; }
  if (!Array.isArray(v)) return null;
  const id = cleanOn(v[0]);
  return id ? [id, okName(v[1]), Number.isFinite(v[2]) ? Math.max(0, Math.floor(v[2])) : 0] : null;
};
// a name others may see: clean, and not a racist slur ('' if it is one, see badnames.js)
const okName = (s) => { const n = cleanName(s); return n && !badName(n) ? n : ''; };
// a number plate others may see, any country's (src/net/plates.js), and no swearing or slur in it, read as a name
// is, the letters alone too ('' if it is one: the player's car then keeps its own plate, and nobody is told)
const okPlate = (s) => { const p = cleanPlate(s); return p && !badName(p) && !badName(plateLetters(p)) ? p : ''; };
const cleanOn = (v) => (typeof v === 'string' && /^[\w-]{1,16}$/.test(v) ? v : '');

// ---- Limits
const MAX_SOCKETS = 100;          // everyone with the game open (150 until 2026-11-24: Martin capped online play at 100, about the most
                                  // one lobby carries smoothly); the next one is told FULL and drives offline until a place frees
const IDLE_MS = 30000;            // in the garage, the menu or another tab this long: gives up the place when the server is full (seats; 2 min until Martin 25 Nov)
// (25 Nov, ready for a surge of thousands at once, a Reddit post: far back in the queue a page asks only every 60 to
// 90 s, so 10,000 waiting are about 130 questions a second; the front asks every 4 to 6 s)
const QUEUE_FRESH = 150000;       // a waiting page that asked again within this long holds its place in the queue
const WAIT_GONE = 180000;          // quiet this long (no new question), a refused page gave up waiting
const WAIT_MAX = 50000;            // pages remembered as waiting
const MAX_SOCKETS_IP = 30;        // from one address (a household, a LAN party, a school or office behind one address: 12 until 2026-11-24)
// ... while there is room. Once the server is IP_TIGHT_AT full a new connection is let in only up to IP_TIGHT from its
// address (26 Nov 2026: one script could sit on 30 of the 100 places, four addresses on all of them). Those already
// in stay: a classroom that came early keeps its places.
const IP_TIGHT_AT = 0.8, IP_TIGHT = 8;
const MSG_WINDOW = 2000, MSG_MAX = 60;   // messages a socket may send in two seconds (the game sends 20)
// Messages other than positions and clock asks change something the others hear about or that is stored
// (car, name, where, driving, race votes and joins, thumbs up): each goes to everyone online, and a race one is
// written to storage too. The game sends a few a minute (a car pick waits till the browsing stops), so more than
// this in 15 s is a script, and the socket is shut (25 Nov: one socket could make 100 others hear 30 a second).
const LOUD_WINDOW = 15000, LOUD_MAX = 30;
const DAY = 86400000;
// Positions in bundles (Martin 2026-11-23, 22 online and more coming): a page that says so in its hello
// (b: 1) gets every other car's newest position in ONE message ten times a second, instead of one
// message per car per update. 22 players: 210 messages a second into each browser and 4,600 out of here
// become 10 and 220. Cars far from the receiving one go less often (they are a block on its horizon or an
// arrow on its map). Each entry carries how long ago its position came in, so the page puts it at its
// true moment and the car glides as smoothly as before. Pages from before this get single messages at once.
const TICK = 100;                                     // ms between bundles
const POSE_FAR = 600, POSE_FAR_MS = 300;              // further than this from the receiver: about 3 a second
const POSE_VFAR = 2000, POSE_VFAR_MS = 1000;          // and once a second this far
const POSE_KEEP = 5000;                               // a car that has not sent for this long is left out
// Positions that hang together (26 Nov 2026: a script could put a car that does not exist onto any free-roaming
// player at 540 km/h, and each page pushes its own car out of another's and takes a knock by the speed that car
// claims). A page moves its own car and the server cannot know where it really is, but it can hold each position
// against the one before:
//   a jump    further than V_MAX allows for the time between the two: the car just appeared there (R, the map, the
//             start, a made-up place), as it does with its first position and after a silence of GAP_MS. For
//             FRESH_MS it goes on to the others flagged as a car just put on the start is (64): every page passes
//             through such a car. A car may make JUMPS_MAX jumps at once and one more every JUMP_LEAK ms; past
//             that its positions are not passed on until it calms down.
//   its speed the speed a position claims is cut to what the car is seen to move at (from where it was half a
//             second ago to where it is, and a little more): a car standing beside another cannot claim to hit it
//             at 300.
// The time between two positions is the sender's own (each carries when it was taken: positions reach the server in
// bunches after a hiccup on the way, a tenth of a second apart in truth), as long as the sender's clock does not run
// ahead of the server's: how far ahead it has ever been is kept (top), and a stamp past that is not believed.
// V_MAX is for any car; one seen going over V_ASK has its own top speed looked up (carLimit: the game's physics,
// once per kind of car) and is held to TOP_K of that from then on.
const V_MAX = 116, STEP_ROOM = 1;                     // m/s (418 km/h; 110 until the Roadster Rocket, shown to nobody yet, was given its 405), and metres
const V_ASK = 45, V_TOP_K = 1.15, V_TOP_ROOM = 3;
const GAP_MS = 1500, FRESH_MS = 2000, FLAG_FRESH = 64;
const JMP_NEAR = 60;                                  // m from its last position a Rocket's kickflip may start ('jmp')
const JUMPS_MAX = 12, JUMP_LEAK = 5000;
const JUMP_REFUSED_KEEP = 40;      // refused ERM jumps kept with their replays (jump_refused)
const SPEED_K = 1.3, SPEED_ROOM = 4;                  // claimed speed: at most this share of the speed seen, plus m/s
const STAMP = 21;                                     // a position's slot for when it was taken (ms within the minute, the sender's clock)
// A car standing on the map with nobody at the controls, on a page from before the game sent such a car to the
// garage itself (src/idlepark.js, 25 Nov; those pages say i=1 as they connect and are not judged here). The pages
// left open for hours with a bus across the race road are exactly the ones that never reload (Martin's picture
// three hours after that rule). Its position says nobody is there: no throttle, no brake, wheels straight.
// After MAP_IDLE_MS of that the page's connection is closed as for an idle garage (4002) and it is kept out for
// MAP_OUT_MS, twice as long each time up to MAP_OUT_MAX. Back in, it has MAP_PROBE_MS to touch a pedal or the
// wheel: then it is as anyone again, otherwise out again. (MAP_IDLE_S and MAP_OUT_S on the Worker change the first two.)
// (26 Nov, Martin: with room on the server a car may stand on the map for as long as it likes, so more players are
// seen online. Such a page's car is judged only while the server is "tight", over ROOM_AT of its places taken, see
// room(); a bus always, tight or not. With room after LOOSE_MS: Martin 26 Nov, tabs left open for days hold an old
// version of the game while the server has changed.)
// The same LOOSE_MS for a page from before the game went offline by itself with nobody there (pages that do say
// r=1 as they connect): in the garage or another tab that long it gives up its place with room too (restOld).
const MAP_IDLE_MS = 180000, MAP_PROBE_MS = 20000, MAP_OUT_MS = 60000, MAP_OUT_MAX = 15 * 60000;
const LOOSE_MS = 20 * 60000;
// a thumbs up (src/net/kudosrules.js): one sender to one receiver once in 30 s and KUDOS_PAIR a day, at most 8 a
// minute from one sender, and from one internet address to one receiver KUDOS_ADDR an hour (several tabs or
// private windows, each a new player)
const KUDOS_GAP = KUDOS_GAP_S * 1000, KUDOS_MAX = 8, KUDOS_ADDR = KUDOS_PAIR * 2;
const BOARD_V = 7;                // raise when the stored lap board gets a new shape, so it is worked out afresh
// (7: the Audru rallycross's part, 8 Dec 2026)
// what drove a lap: keyboard, gamepad, steering wheel, touch screen. Laps from before this was kept
// have none and count as keyboard.
const INPUTS = ['kb', 'pad', 'wheel', 'touch'];
const cleanInp = (s) => (INPUTS.includes(s) ? s : null);
const DRAG_RP_WAIT = 10 * 60000;  // ms after a drag race its replay may still come (dragReplayTake)
const DRAG_RP_SAMPLES = 520;     // samples in one car's drag replay at most (2 s before green, 45 s after, 10 a second)
const DRAG_HIST = 30;           // drag races and practices kept for the strip's history (dragHist)

// A car's position as the other browsers get it: numbers only, within sane bounds. One word where
// a number belongs stopped every nearby player's picture, and a huge speed threw their cars away.
function cleanPose(p) {
  if (!Array.isArray(p) || p.length < 9 || p.length > 24) return null;
  const out = new Array(p.length);
  for (let i = 0; i < p.length; i++) {
    const v = p[i];
    if (typeof v !== 'number' || !Number.isFinite(v)) return null;
    // speed m/s, engine rpm, the flags (the gear in 16384-245760 since 9 Dec 2026: src/net/multiplayer.js gearOfPose), the rest
    const lim = i === 6 || i === 7 ? 150 : i === 14 ? 20000 : i === 20 ? 1 << 20 : 100000;
    out[i] = Math.max(-lim, Math.min(lim, v));
  }
  return out;
}

const b64 = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
const sameText = (a, b) => {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
};

// Lap tickets made in the Worker, signed like the lobby's own (Lobby.newTicket), the secret fetched once per isolate
// (each city's lobby has its own secret: the key of each, by the lobby's name)
const tkKeys = new Map();
const tkRate = new Map();
async function edgeTicket(env, ip, room) {
  const now = Date.now();
  let e = tkRate.get(ip);
  if (!e || now - e.t > 600000) { if (tkRate.size > 20000) tkRate.clear(); e = { t: now, n: 0 }; tkRate.set(ip, e); }
  if (++e.n > 30) return json({ error: 'too many requests' }, 429);
  let tkKey = tkKeys.get(room);
  if (!tkKey) {
    const secret = await env.LOBBY.get(env.LOBBY.idFromName(room)).ticketSecret();
    tkKey = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
    tkKeys.set(room, tkKey);
  }
  const body = `${now.toString(36)}.${crypto.randomUUID().replace(/-/g, '').slice(0, 16)}`;
  const sig = b64(await crypto.subtle.sign('HMAC', tkKey, new TextEncoder().encode(body))).slice(0, 27);
  return json({ key: `${body}.${sig}` });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (!url.pathname.startsWith('/api/')) {
      // the page itself never gets here (a static asset; index.html moves the old addresses on), but
      // other paths on the old address go to www.linnaring.com (worker/moved.js)
      const away = moved(req, url);
      if (away) return away;
      const res = env.ASSETS ? await env.ASSETS.fetch(req) : new Response('Not found', { status: 404 });
      // (a built file that is not here, another build's: a browser may not keep that answer, or it would keep it for the year that
      // public/_headers gives the files that are, and a later build may have the very same file again; the garage's pictures, an hour there, alike)
      if (res.status === 404 && /^\/(assets|garage)\//.test(url.pathname)) return new Response(res.body, { status: 404, headers: { 'cache-control': 'no-store' } });
      return res;
    }
    // The old kvissuroam.parttime.workers.dev address does not pass Cloudflare's rate-limit rule for
    // linnaring.com, so the game's server answers only there (25 Nov). Its page loads still move on to www.
    if (url.hostname.endsWith('.workers.dev')) return json({ error: 'moved to www.linnaring.com' }, 410);
    // Requests from one address are counted before they reach the lobby or the stats object, so a flood of
    // them costs only the Worker (the rate-limit binding in wrangler.jsonc; the lobby keeps its own finer limits)
    const ip = req.headers.get('cf-connecting-ip') || 'local';
    if (env.API_LIMIT) {
      try { if (!(await env.API_LIMIT.limit({ key: ip })).success) return json({ error: 'too many requests' }, 429); } catch { /* a limiter hiccup lets it through */ }
    }
    // the game only ever calls its own address: another website may not use a visitor's browser to
    // post laps or open sockets here
    const origin = req.headers.get('origin');
    if (origin) {
      let host = '';
      try { host = new URL(origin).host; } catch { /* not a URL */ }
      if (host !== url.host) return json({ error: 'forbidden' }, 403);
    }
    if (url.pathname === '/api/stats') {
      // anonymous game stats (worker/stats.js): their own object, so they never slow the lobby down.
      // The country Cloudflare sees the visitor in goes along; the address does not.
      const fwd = new Request(req);
      fwd.headers.set('x-country', String(req.cf?.country || ''));
      return env.STATS.get(env.STATS.idFromName('stats')).fetch(fwd);
    }
    // the city's lobby (src/city.js api(): ?city=tallinn on every call from a Tallinn page; Tartu's is 'lobby', as ever)
    // (Pärnu's, the Audru circuit, is 'parnu': Martin 5 Dec 2026; Rapla's kart track, 'rapla': 12 Dec, open to all since 19 Dec)
    const cityQ = url.searchParams.get('city');
    // (Hämeenlinna's, the Ahvenisto circuit, is 'hameenlinna': 20 Dec 2026, open to all since 26 Dec; 46.5 s from the shape alone since the lap goes straight through the apron, 21 Dec)
    const room = cityQ === 'tallinn' || cityQ === 'parnu' || cityQ === 'rapla' || cityQ === 'hameenlinna' || cityQ === 'helsinki' || cityQ === 'riga' ? cityQ : 'lobby';
    if (url.pathname === '/api/ticket') {
      try { return await edgeTicket(env, ip, room); } catch { tkKeys.delete(room); /* the lobby makes it then */ }
    }
    const stub = env.LOBBY.get(env.LOBBY.idFromName(room));
    // The lap board and the online list are the same for everyone: kept a few seconds in Cloudflare's cache at
    // each data centre, so thousands of pages opening at once (a surge, 25 Nov) ask the one lobby only now and
    // then. (The full list behind /stats' "more" too.)
    const rest = new URLSearchParams(url.search);
    rest.delete('city');
    const shared = req.method === 'GET' && (url.pathname === '/api/board' || url.pathname === '/api/online') && (rest.toString() === '' || rest.toString() === 'all=1');
    if (shared && typeof caches !== 'undefined') {
      const key = new Request(`${url.origin}${url.pathname}${url.search}`);
      try { const hit = await caches.default.match(key); if (hit) return hit; } catch { /* no cache here */ }
      const res = await stub.fetch(req);
      if (res.ok) {
        const body = await res.arrayBuffer(), headers = new Headers(res.headers);
        headers.set('cache-control', `public, max-age=${url.pathname === '/api/board' ? 5 : 10}`);
        const out = new Response(body, { status: res.status, headers });
        try { await caches.default.put(key, out.clone()); } catch { /* no cache here */ }
        return out;
      }
      return res;
    }
    return stub.fetch(req);
  },
};

// ---- Replays: unpacking and checking (the packing is in src/race/replay.js)
async function gunzip(bytes, max) {
  const reader = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')).getReader();
  const parts = [];
  let n = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    n += value.length;
    if (n > max) { reader.cancel(); throw new Error('too big'); }
    parts.push(value);
  }
  const all = new Uint8Array(n);
  let o = 0;
  for (const p of parts) { all.set(p, o); o += p.length; }
  return new TextDecoder().decode(all);
}
// the places a replay has to pass, in order, and how near: Toomemägi's checkpoints and hidden gates (the game's
// own, src/race/lapgates.js) and its start/finish line (the lap is flying: it starts and ends there); the Raadi
// stage's start, a point every 80 along it, its finish
const near = (i, P, r) => ({ x: P[i][0], z: P[i][1], r });
// (a point across the velodrome's track at u, on the home straight for u > 0 and the far one else)
const veloAt = (u, r) => { const [x, z] = veloXZ(u, Math.sign(u) * (FIN_V0 + FIN_V1) / 2); return { x, z, r }; };
const lapGatesOf = (lap, gates) => ({ first: near(0, lap.pts, 30), pass: [...gates, near(0, lap.pts, 30)] });
const GATES = {
  toomemagi: lapGatesOf(LAP, LAP_GATES),
  raadi: { first: near(STAGE.start, STAGE.pts, 30),
    pass: [...Array.from({ length: Math.floor((STAGE.finish - STAGE.start - 80) / 80) }, (_, k) => near(STAGE.start + 80 * (k + 1), STAGE.pts, STAGE.hw[STAGE.start + 80 * (k + 1)] + 45)), near(STAGE.finish, STAGE.pts, 30)] },
  // the velodrome: from its line round the far straight and back to the line (its own rules judge the way: velocheck.js)
  [VELO_TRACK]: { first: veloAt(FIN_U, 12), pass: [veloAt(-FIN_U, 20), veloAt(FIN_U, 12)] },
  // the Audru rallycross: from its finish line by its two checkpoints back to the line (its own rules judge the way:
  // worker/rxcheck.js)
  [RX_TRACK]: { first: near(RX_FIN, RX_P, 16), pass: [...RX_CPS.map((i) => near(i, RX_P, 25)), near(RX_FIN, RX_P, 16)] },
  [SPEED_TRACK]: { first: near(SPEED_RX.FINISH_I, SPEED_RX.P, 16), pass: [...SPEED_RX.CPS.map((i) => near(i, SPEED_RX.P, 25)), near(SPEED_RX.FINISH_I, SPEED_RX.P, 16)] },
};
// the move from (ax, az) to (bx, bz) through a gate: across the line of a lap gate, or within a circle
function thru(q, ax, az, bx, bz) {
  if (q.ax != null) return throughGate(q, ax, az, bx, bz);
  const dx = bx - ax, dz = bz - az;
  const t = Math.max(0, Math.min(1, ((q.x - ax) * dx + (q.z - az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(ax + dx * t - q.x, az + dz * t - q.z) < q.r;
}
// what is wrong with a replay's samples ('' for nothing): driving ms is the time without penalty seconds
// (drive: given the samples' places, xs, zs and heights ys, for the judging of the car itself: src/race/plausible.js)
function checkTrace(text, track, driving, drive = {}, gates = GATES) {
  const a = text.split(',').map(Number);
  const [v, f, ms, n] = a;
  if (v !== 1 || f !== 21 || !Number.isInteger(n) || a.length !== 4 + n * f || !a.every(Number.isInteger)) return 'shape';
  if (Math.abs(ms - driving) > 2) return 'time';
  if (Math.abs(n - (Math.ceil(ms / 100) + 1)) > 1) return 'samples';
  const g = gates[track];
  let x = 0, z = 0, y = 0, px = 0, pz = 0, gate = 0, hops = 0, fl = 0;
  const xs = drive.xs = new Float64Array(n), zs = drive.zs = new Float64Array(n), ys = drive.ys = new Float64Array(n);
  // (and how far the car is rolled over, rad: a car with thrusters that turns over in the air has flown a kickflip)
  const rolls = drive.roll = new Float64Array(n);
  let roll = 0;
  // (and the way it points, rad: Rapla's track limits go by where its four wheels are, src/race/raplalimits.js)
  const yaws = drive.yaws = new Float64Array(n);
  let yaw = 0;
  // (hard crashes into a wall, src/cars/crash.js: each is CRASH_PEN seconds in the lap's time)
  const flags = new Int32Array(n);
  for (let i = 0; i < n; i++) flags[i] = fl += a[4 + i * f + 20];
  drive.crashes = crashesIn(flags);
  for (let i = 0; i < n; i++) {
    x += a[4 + i * f] / 100; z += a[4 + i * f + 1] / 100; y += a[4 + i * f + 2] / 100; roll += a[4 + i * f + 5] / 1000; yaw += a[4 + i * f + 3] / 1000;
    xs[i] = x; zs[i] = z; ys[i] = y; rolls[i] = roll; yaws[i] = yaw;
    if (i === 0 && Math.hypot(x - g.first.x, z - g.first.z) > g.first.r) return 'start';
    if (i && Math.hypot(x - px, z - pz) > 12) {
      // R puts the car back on a spot it drove through at least 3 s before and the lap goes on (main.js
      // goLastSpot, race.js hopped): a jump back onto the trace's own earlier path is that, and passes no gate
      // (until 25 Nov such a lap's replay was refused as too fast, and its record could not be watched)
      let back = false;
      for (let j = 0; j < i - 20 && !back; j++) back = Math.hypot(xs[j] - x, zs[j] - z) < 8;
      if (!back || ++hops > 20) return 'speed';
      px = x; pz = z;
      continue;
    }
    // (on the line between two samples, as the game judges a frame: at 10 a second a fast car moves 8 m)
    // (one gate missed is forgiven when the next is passed, as in the game: running wide onto the grass)
    for (;;) {
      const last = (k) => k < g.pass.length - 1 || i > n - 4;
      if (i && g.pass[gate] && thru(g.pass[gate], px, pz, x, z) && last(gate)) gate++;
      else if (i && g.pass[gate + 1] && thru(g.pass[gate + 1], px, pz, x, z) && last(gate + 1)) gate += 2;
      else break;
    }
    if (i === 0 && Math.hypot(x - g.pass[0].x, z - g.pass[0].z) < g.pass[0].r) gate++;
    px = x; pz = z;
  }
  return gate < g.pass.length ? 'route' : '';
}

export class Lobby extends DurableObject {
  constructor(ctx, env) {
    if (env?.SHOW_HIDDEN === '1') showHidden = true;
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS laps (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      track TEXT NOT NULL, name TEXT NOT NULL, car TEXT NOT NULL, ms INTEGER NOT NULL,
      at TEXT NOT NULL, day TEXT NOT NULL)`);
    this.sql.exec('CREATE INDEX IF NOT EXISTS laps_car ON laps (track, car, ms)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS laps_name ON laps (name COLLATE NOCASE)');
    // checkpoint split times (JSON list of ms) and which checkpoints they belong to (the client's
    // CP_KEY), so a driver without a lap of their own can race the record's splits
    const cols = this.sql.exec('PRAGMA table_info(laps)').toArray().map((c) => c.name);
    if (!cols.includes('splits')) this.sql.exec('ALTER TABLE laps ADD COLUMN splits TEXT');
    if (!cols.includes('cp')) this.sql.exec('ALTER TABLE laps ADD COLUMN cp TEXT');
    // which lap ticket the lap came in on (see "Lap tickets"); laps from before tickets have none
    if (!cols.includes('sid')) this.sql.exec('ALTER TABLE laps ADD COLUMN sid TEXT');
    this.sql.exec('CREATE INDEX IF NOT EXISTS laps_sid ON laps (sid)');
    // what the lap was driven with (INPUTS); null on laps from before it was kept (keyboard)
    if (!cols.includes('inp')) this.sql.exec('ALTER TABLE laps ADD COLUMN inp TEXT');
    // the tyres the lap was driven on: 'gravel', or null for road tyres (and every lap from before 23 Nov 2026)
    if (!cols.includes('ty')) this.sql.exec('ALTER TABLE laps ADD COLUMN ty TEXT');
    // penalty seconds that are part of a stage time (Raadi: apex cut, wide entry, off the path); null without
    if (!cols.includes('pen')) this.sql.exec('ALTER TABLE laps ADD COLUMN pen INTEGER');
    // 1: a lap that would be its car's best (of all time or of today) waits here, off the board, until its replay has
    // come and held up (see "Replays"); null: on the board. (25 Nov 2026: before, the board believed any time.)
    // 2: taken off the board for good (a lap found to be driven in a tuned car): no replay brings it back.
    if (!cols.includes('hold')) this.sql.exec('ALTER TABLE laps ADD COLUMN hold INTEGER');
    // small values kept between wake-ups: the signing secret and the finished lap board
    this.sql.exec('CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT NOT NULL)');
    // the record lap of each car on each circuit as movement, to be watched (see "Replays"); one row a car and circuit
    this.sql.exec('CREATE TABLE IF NOT EXISTS replay_refused (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, track TEXT NOT NULL, car TEXT NOT NULL, ms INTEGER NOT NULL, name TEXT NOT NULL, why TEXT NOT NULL, bytes INTEGER NOT NULL)');
    // the drag strip's last races and practices (worker/drag.js close, dragHist): the DRAG_HIST newest, each as JSON
    this.sql.exec('CREATE TABLE IF NOT EXISTS drag_hist (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, data TEXT NOT NULL)');
    // each of those races' action replay (Martin 3 Dec 2026, a replay button on LAST DRAG RACES): the keys the race's
    // drivers were given to send it with, and once one of them has, the replay (dragReplayTake); goes with its race
    this.sql.exec('CREATE TABLE IF NOT EXISTS drag_rp (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, keys TEXT NOT NULL, data TEXT)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS replays (track TEXT NOT NULL, car TEXT NOT NULL, ms INTEGER NOT NULL, name TEXT NOT NULL, at TEXT NOT NULL, data BLOB NOT NULL, PRIMARY KEY (track, car))');
    // the drives of each car's three best drivers on each track (Martin 16 Dec 2026: "start recording top3 of all
    // records per track and per car ... just in case sth needs to be removed in the future"): one row a lap (lap: its
    // id in laps), the drive as its replay came. A drive that held up is kept while its lap is its driver's best in
    // that car and among the TOP_DRIVES best drivers' (keepTopDrive); a lap taken off the board (hold 2) keeps its
    // drive. So when a record is taken off, the lap that moves up has its drive here and can be watched as the record.
    const hadTop = this.sql.exec("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'top_drives'").toArray().length > 0;
    this.sql.exec('CREATE TABLE IF NOT EXISTS top_drives (lap INTEGER PRIMARY KEY, track TEXT NOT NULL, car TEXT NOT NULL, ms INTEGER NOT NULL, name TEXT NOT NULL, at TEXT NOT NULL, data BLOB NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS top_drives_car ON top_drives (track, car, ms)');
    // laps as the server's clock timed them (see lapMark): the start of the lap a page is on, by its ticket, and the
    // laps it finished with what the server measured
    // jumps off the ERM's roof (Martin 30 Nov 2026, src/world/ermroof.js): each name's longest, with its replay (the
    // run-up, the flight, the landing: a few KB). cm: centimetres along the ground; hold 2: taken off the board.
    this.sql.exec('CREATE TABLE IF NOT EXISTS jumps (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, car TEXT NOT NULL, cm INTEGER NOT NULL, air INTEGER NOT NULL, dr INTEGER NOT NULL, at TEXT NOT NULL, sid TEXT, ip TEXT, inp TEXT, hold INTEGER, data BLOB NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS jumps_name ON jumps (name COLLATE NOCASE)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS jumps_cm ON jumps (cm)');
    // (lx, lz: where it came down, the map's metres, for the mark on the ground under the longest; Martin 2 Dec 2026.
    // A jump from before then gets it worked out from its replay once, jumpSpots; 1e9 there: none could be)
    const jcols = this.sql.exec('PRAGMA table_info(jumps)').toArray().map((c) => c.name);
    if (!jcols.includes('lx')) { this.sql.exec('ALTER TABLE jumps ADD COLUMN lx REAL'); this.sql.exec('ALTER TABLE jumps ADD COLUMN lz REAL'); }
    // (bn: how often it bounced on the way, Martin 10 Dec 2026: BOING on the boards)
    if (!jcols.includes('bn')) this.sql.exec('ALTER TABLE jumps ADD COLUMN bn INTEGER');
    // the refused jumps' replays, the last JUMP_REFUSED_KEEP (until 10 Dec 2026 a refusal kept none, so a jump refused by
    // a rule that was wrong could not be looked at or put back): GET /api/jump?refused=all lists them, ?refused=<id> one
    this.sql.exec('CREATE TABLE IF NOT EXISTS jump_refused (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, name TEXT NOT NULL, car TEXT NOT NULL, cm INTEGER NOT NULL, why TEXT NOT NULL, meta TEXT NOT NULL, data BLOB NOT NULL)');
    // laps of the TV tower's terrace in Tallinn (Martin 1 Dec 2026, src/world/tln/towerrules.js): each name's best, with
    // its replay (data: gzipped as a lap's), hold as the laps' (2 takes one off the board)
    this.sql.exec('CREATE TABLE IF NOT EXISTS towerlaps (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, car TEXT NOT NULL, ms INTEGER NOT NULL, at TEXT NOT NULL, sid TEXT, ip TEXT, inp TEXT, hold INTEGER, data BLOB NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS towerlaps_name ON towerlaps (name COLLATE NOCASE)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS towerlaps_ms ON towerlaps (ms)');
    // Rapla's kart track: the drift scores of its timed laps (src/race/driftscore.js; Martin 14 Dec 2026), each name's
    // best with its drive, counted here from that drive (takeDrift). lap: the lap's row in laps
    this.sql.exec('CREATE TABLE IF NOT EXISTS driftlaps (id INTEGER PRIMARY KEY AUTOINCREMENT, lap INTEGER NOT NULL, name TEXT NOT NULL, car TEXT NOT NULL, pts INTEGER NOT NULL, ms INTEGER NOT NULL, at TEXT NOT NULL, sid TEXT, ip TEXT, inp TEXT, hold INTEGER, data BLOB NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS driftlaps_name ON driftlaps (name COLLATE NOCASE)');
    // (the lap's tyres as its page says: the kind on for 60 % of it, or both; rows from before take the lap's own)
    if (!this.sql.exec('PRAGMA table_info(driftlaps)').toArray().some((c) => c.name === 'ty')) this.sql.exec('ALTER TABLE driftlaps ADD COLUMN ty TEXT');
    this.sql.exec('CREATE INDEX IF NOT EXISTS driftlaps_pts ON driftlaps (pts)');
    this.sql.exec('CREATE TABLE IF NOT EXISTS lapmarks (sid TEXT PRIMARY KEY, t0 INTEGER NOT NULL)');
    if (!this.sql.exec('PRAGMA table_info(lapmarks)').toArray().some((c) => c.name === 'p0')) this.sql.exec('ALTER TABLE lapmarks ADD COLUMN p0 INTEGER');
    if (!this.sql.exec('PRAGMA table_info(lapmarks)').toArray().some((c) => c.name === 'pts')) this.sql.exec('ALTER TABLE lapmarks ADD COLUMN pts TEXT');
    this.sql.exec('CREATE TABLE IF NOT EXISTS lapseen (sid TEXT NOT NULL, ms INTEGER NOT NULL, took INTEGER NOT NULL, at INTEGER NOT NULL)');
    // how near play comes to each of the server's limits (margin(), GET /api/margins)
    this.sql.exec('CREATE TABLE IF NOT EXISTS margins (k TEXT NOT NULL, v REAL NOT NULL, at INTEGER NOT NULL)');
    this.sql.exec('CREATE INDEX IF NOT EXISTS lapseen_sid ON lapseen (sid, ms)');
    // (trail: where the car was seen during that lap, [tenths of a second after its start mark, x, z, ...]: livecheck.js)
    if (!this.sql.exec('PRAGMA table_info(lapseen)').toArray().some((c) => c.name === 'trail')) this.sql.exec('ALTER TABLE lapseen ADD COLUMN trail TEXT');
    // (fl: kickflips the car told of while the lap was on, see lapFlight)
    if (!this.sql.exec('PRAGMA table_info(lapseen)').toArray().some((c) => c.name === 'fl')) this.sql.exec('ALTER TABLE lapseen ADD COLUMN fl INTEGER');
    // (and how the car was seen turned along the lap, for Rapla's drift scores: worker/driftcheck.js)
    if (!this.sql.exec('PRAGMA table_info(lapseen)').toArray().some((c) => c.name === 'yaws')) this.sql.exec('ALTER TABLE lapseen ADD COLUMN yaws TEXT');
    // (and who finished it in what, as the server knew them there: a lap stands in no other car and under no other name in LINE_ROOMS;
    // and the page's own clock at each heading seen: seenline.js paceOf)
    for (const c of ['car', 'name', 'pace']) if (!this.sql.exec('PRAGMA table_info(lapseen)').toArray().some((k) => k.name === c)) this.sql.exec(`ALTER TABLE lapseen ADD COLUMN ${c} TEXT`);
    // the laps being driven now: sid -> { t0: the start mark, id: whose connection, last, pts } (lapPlace)
    this.trails = new Map(); this.trailAsked = new Set();
    this.seenClean = 0;
    // The stage's painted line was made from where the cars drove (26 Nov 2026, the runs kept in table `lines` from
    // the page's src/race/linelog.js). Martin at the launch, the same day: the logging goes, the line stays as it is.
    // Every run it held is in the project's raadi-lines/runs.ndjson (tools/race/raadi-lines.py reads it).
    this.sql.exec('DROP TABLE IF EXISTS lines');
    // Where the fast drivers go round Toomemägi (src/race/laplines.js; Martin 27 Nov 2026): a lap's drive, as its
    // replay is packed, for a lap within 5 % of its car's record; one row a lap (lap: its id in laps), nameless
    this.sql.exec('CREATE TABLE IF NOT EXISTS lap_lines (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, lap INTEGER NOT NULL UNIQUE, car TEXT NOT NULL, ms INTEGER NOT NULL, best INTEGER NOT NULL, n INTEGER NOT NULL, data BLOB NOT NULL)');
    // (part: why a lap given up ended, src/race/laplines.js PART_KINDS: its drive so far; none for a finished lap)
    if (!this.sql.exec('PRAGMA table_info(lap_lines)').toArray().some((c) => c.name === 'part')) this.sql.exec('ALTER TABLE lap_lines ADD COLUMN part TEXT');
    // (the track a drive is of when it is not the room's own lap: 'velo', the Pirita velodrome, since 5 Dec 2026)
    if (!this.sql.exec('PRAGMA table_info(lap_lines)').toArray().some((c) => c.name === 'track')) this.sql.exec('ALTER TABLE lap_lines ADD COLUMN track TEXT');
    this.trackN = null;           // velodrome and rallycross drives kept in lap_lines, by track
    this.lineN = null;            // drives kept in lap_lines
    // Drag runs' drives (src/race/laplines.js DRAG_HOUR, Martin 2 Dec 2026: the launches' tyre marks), nameless:
    // the car, the lane (0 right, 1 left), how long the drive is (ms), the run's figures as the page timed them (r, JSON)
    this.sql.exec('CREATE TABLE IF NOT EXISTS drag_lines (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, car TEXT NOT NULL, lane INTEGER NOT NULL, ms INTEGER NOT NULL, n INTEGER NOT NULL, r TEXT, data BLOB NOT NULL)');
    this.dragN = null;
    this.rpIndex = null;          // track -> { car: ms } of the replays kept (with the board)
    this.drvIndex = null;         // the kept drives of the three best drivers, by whose time it is -> the lap's id (driveOf)
    if (!hadTop) this.topDrivesFill();   // (after lap_lines is there: a new room has none yet)
    this.tops = null;             // the five best drivers per car, made when first asked for (worker/tops.js, topsNow)
    this.lapSum = null;           // the boards' laps in a few numbers for /stats, made with it (worker/lapsum.js, lapSummary)
    this.limits = new Map();      // car -> what it can do (a promise: see carLimit)
    this.limitNow = new Map();    // ... and the same once worked out (the race desk judges a finish without waiting)
    // One-off (Martin, 24 Nov 2026, there being no ADMIN_KEY): the 42 Toomemägi laps driven up Kroonuaia and back
    // (checkpoint 2 about 10 s early, the audi200 record's replay shows the route) and the replay of that record.
    // The new gates (src/race/lapgates.js) stop such laps; the lap board is made again from what is left.
    if (!this.meta('cleanup-2026-11-24')) {
      const CHEATS = [60, 138, 152, 363, 410, 413, 434, 437, 444, 504, 515, 519, 550, 602, 608, 617, 625, 635, 665, 681, 808, 819, 832, 846, 876, 892, 911, 942, 945, 949, 960, 964, 979, 998, 1001, 1002, 1018, 1025, 1028, 1054, 1069, 1120];
      for (const id of CHEATS) this.sql.exec("DELETE FROM laps WHERE id = ? AND track = 'toomemagi'", id);
      this.sql.exec("DELETE FROM replays WHERE track = 'toomemagi' AND car = 'audi200' AND ms = 168444");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-2026-11-24', '1');
    }
    // One-off (26 Nov 2026, a player's report to Martin: "look at the 200's best lap, somehow tuned"): two Audi 200
    // laps driven in a car with changed figures. 3351 (2:45.29, the record: its replay shows twice the car's pull at
    // every speed and 2.3 g in bends and under braking) and 3280 (2:47.96, the record before it: two parts of the lap
    // faster than any F40 has driven them, 5 s under the best of 635 laps in that car). Off the board, kept in the
    // table (hold 2); the record's replay goes. Drives are judged against the car from now on (src/race/plausible.js).
    if (!this.meta('cleanup-2026-11-26')) {
      this.sql.exec("UPDATE laps SET hold = 2 WHERE track = 'toomemagi' AND car = 'audi200' AND ((id = 3351 AND ms = 165288) OR (id = 3280 AND ms = 167961))");
      this.sql.exec("DELETE FROM replays WHERE track = 'toomemagi' AND car = 'audi200' AND ms = 165288");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-2026-11-26', '1');
    }
    // One-off (Martin, 26 Nov 2026, as the Majoraadi stage opened to everyone: "Delete all raadi lap times"): every
    // stage time kept so far was a test run while the stage was tried out behind ?raadi=1 (14 runs, a copy is in the
    // project's raadi-launch folder and in the nightly backup), and so are the stage records' replays. Only the
    // stage's: Toomemägi's laps and replays stay as they are. The board is made again from what is left.
    if (!this.meta('cleanup-raadi-launch')) {
      this.sql.exec("DELETE FROM laps WHERE track = 'raadi'");
      this.sql.exec("DELETE FROM replays WHERE track = 'raadi'");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-raadi-launch', '1');
    }
    // One-off (Martin, 27 Nov 2026, "Remove both Impreza runs"): Savage's two Majoraadi Impreza runs (1:35.15 and
    // 1:38.17) were driven with about 1.6 times the car's grip on gravel, which the car check let through until #842.
    // Off the board for good (hold 2, reversible), the record's drive dropped, the board made again.
    if (!this.meta('cleanup-2026-11-27')) {
      this.sql.exec("UPDATE laps SET hold = 2 WHERE track = 'raadi' AND car = 'impreza' AND ((id = 5628 AND ms = 98173) OR (id = 5629 AND ms = 95152))");
      this.sql.exec("DELETE FROM replays WHERE track = 'raadi' AND car = 'impreza' AND ms = 95152");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-2026-11-27', '1');
    }
    // keep-alive pings are answered without waking the object
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
    this.rl = new Map();          // rate limit counters (in memory: they only matter while it is busy)
    this.rate = new WeakMap();    // messages per socket
    this.cache = null;            // the lap board
    this.hmac = null;
    // Which city's lobby this is (src/city.js, Martin 28 Nov 2026): Tartu's ('lobby', every page without ?city=) or
    // Tallinn's ('tallinn'). Each keeps its own laps, races, board and online list in its own storage; Tallinn's circuit
    // is Pirita-Kose-Kloostrimetsa, kept under the same track name ('toomemagi') in its own tables, so everything that
    // judges a Toomemägi lap judges it the same way against its own lap (follow.js courseOf, the replay gates, the least
    // lap time LAP_MIN).
    this.city = !(env?.LOBBY && ctx.id) ? 'tartu' : env.LOBBY.idFromName('tallinn').equals(ctx.id) ? 'tallinn' : env.LOBBY.idFromName('parnu').equals(ctx.id) ? 'parnu' : env.LOBBY.idFromName('rapla').equals(ctx.id) ? 'rapla' : env.LOBBY.idFromName('hameenlinna').equals(ctx.id) ? 'hameenlinna' : env.LOBBY.idFromName('helsinki').equals(ctx.id) ? 'helsinki' : env.LOBBY.idFromName('riga').equals(ctx.id) ? 'riga' : 'tartu';
    this.course = courseOf(this.city);
    // (the lap its online races go round, where it is not that one: Riga's race on Biķernieki's rallycross track, Martin 27 Dec 2026)
    this.raceCourse = raceCourseOf(this.city);
    this.gates = this.city === 'tartu' ? GATES : { ...GATES, toomemagi: lapGatesOf(this.course.LAP, this.course.LAP_GATES) };
    // (Rapla's room: its track 'rx' is the SUPERMOTO gravel lap, src/race/smrules.js, 14 Dec 2026; its own gates, least lap and check)
    // (Tallinn's room: Tapa's autocross, src/race/taparules.js, 23 Dec 2026)
    // (Helsinki's: Vantaa's kart track, src/race/vantaarules.js, 24 Dec 2026)
    // (Hämeenlinna's: Ahvenisto's rallycross, src/race/ahvrxrules.js, 25 Dec 2026)
    const own = { tartu: { R: VANAMOISA_RX, min: VANAMOISA_LAP_MIN, check: VANAMOISA_CHECK }, rapla: { R: SM_RULES, min: SM_LAP_MIN, check: SM_CHECK }, tallinn: { R: TAPA_RX, min: TAPA_LAP_MIN, check: TAPA_CHECK }, helsinki: { R: VANTAA_RX, min: VANTAA_LAP_MIN, check: VANTAA_CHECK }, hameenlinna: { R: AHVRX_RX, min: AHVRX_LAP_MIN, check: AHVRX_CHECK }, riga: { R: BIKRX_RX, min: BIKRX_LAP_MIN, check: BIKRX_CHECK } }[this.city];
    if (own) this.gates[RX_TRACK] = { first: near(own.R.FINISH_I, own.R.P, 16), pass: [...own.R.CPS.map((i) => near(i, own.R.P, 25)), near(own.R.FINISH_I, own.R.P, 16)] };
    this.rxCheck = own?.check || { rxCheck, rxLoose };
    this.rxMin = own?.min || RX_LAP_MIN;
    this.lapMin = LAP_MIN[this.city];
    // the room's drift board (takeDrift below): the track whose laps are on it, and that lap's course; none in the others
    this.drift = { rapla: { track: TRACK, LAP: this.course.LAP }, ...(VANTAA_PRACTICE ? {} : { helsinki: { track: RX_TRACK, LAP: VANTAA_LAP } }) }[this.city] || null;
    // One-off (Martin, 14 Dec 2026, after watching BmwKätlin's Majoraadi Enyaq record: "definitely do not allow that cut
    // anymore and delete bmw kätlins laps w cutting"). From 7 Dec 14:24 UTC (run 19027) her stage runs left the gravel
    // after the third left-hander's bales and drove the next bow's chord over the grass, round the end of the tape, about
    // 2.3 s quicker (her split 1 to split 2 times fell that much in every car that afternoon, and all seven of her
    // record drives show the line): 72 runs up to 10 Dec (23679), seven of them records. Off the board (hold 2,
    // reversible), their record drives dropped, the board made again. Her runs before, and the one after that shows
    // the stage's own way (24158), stay. The rules judge that line since (src/race/raadirules.js WIDE_AT 187).
    if (this.city === 'tartu' && !this.meta('cleanup-2026-12-14')) {
      this.sql.exec("UPDATE laps SET hold = 2 WHERE track = 'raadi' AND name = 'BmwKätlin' AND id >= 19027 AND id <= 23679");
      this.sql.exec("DELETE FROM replays WHERE track = 'raadi' AND name = 'BmwKätlin'");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-2026-12-14', '1');
    }
    // One-off (Martin, 15 Dec 2026, of the ERM jump board's first place: "there is a place where the jump can be started
    // from halfway up ... you need to start upward momentum no earlier then lets say 75m? see the haisuloom record replay
    // 2K+ m"): HaisuloomOnTop's 2125 m (id 1257) was thrown 60 m up by the skylight at s 117, 286 m before the roof's
    // west edge, and the rules refuse that since ('early', src/world/ermroof.js). Off the board (hold 2, reversible).
    // None of the other 19 on the board then climbed before the last 75 m.
    if (this.city === 'tartu' && !this.meta('cleanup-2026-12-15-jump')) {
      this.sql.exec("UPDATE jumps SET hold = 2 WHERE id = 1257 AND cm = 212500");
      this.jtop = null;
      this.setMeta('cleanup-2026-12-15-jump', '1');
    }
    // One-off (Martin, 1 Dec 2026, at Tallinn's launch: "LETS LAUNCH TALLINN!! with one exception delete all the lap data
    // from tallinn laps except from the user 67"). Every time Tallinn's room kept before was a test while it was tried
    // out behind ?tln=1 (50 laps of Pirita-Kose and the velodrome: 48 of ElvaJonn's and 2 velodrome laps of 67's, 15
    // record drives and one terrace lap; a copy is in the project's tallinn-launch/backup-2026-12-01T1726 folder and on
    // lap-backups). What the player named 67 drove stays; the rest goes. Tallinn's room only; Tartu's stays as it is.
    if (this.city === 'tallinn' && !this.meta('cleanup-tallinn-launch')) {
      for (const t of ['laps', 'replays', 'towerlaps', 'jumps']) this.sql.exec(`DELETE FROM ${t} WHERE name <> '67'`);
      for (const t of ['lap_lines', 'replay_refused', 'lapseen', 'lapmarks']) this.sql.exec(`DELETE FROM ${t}`);
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-tallinn-launch', '1');
    }
    // One-off (Martin, 9 Dec 2026, at Pärnu's launch: "delete all audru cross and track lap times (they are only mine at
    // this point)"): every time Pärnu's room kept before was a test while it was tried out behind ?audru=1 (18 laps: 13 of
    // the Audru circuit and 4 of the rallycross of ElvaJonn's, one circuit lap of Johnson's, and their record drives; a
    // copy is in the project's parnu-launch folder and on lap-backups). Pärnu's room only. The logged drives behind the
    // worn lines (lap_lines) stay, as the drag strip's did at its launch: they are no times and carry no names.
    if (this.city === 'parnu' && !this.meta('cleanup-parnu-launch')) {
      for (const t of ['laps', 'replays', 'replay_refused', 'lapseen', 'lapmarks']) this.sql.exec(`DELETE FROM ${t}`);
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-parnu-launch', '1');
    }
    // One-off (Martin, 19 Dec 2026, at Rapla's launch: "delete all rapla records frmall players ... and lets switch rapla live
    // to all players"): every time Rapla's room kept before was a test while it was tried out behind ?rapla=1 (KART and
    // SUPERMOTO laps, their record drives and the drives kept of each car's best three, and the KART drift board; a copy
    // is in the project's rapla-launch folder). Rapla's room only. The logged drives behind the worn lines (lap_lines)
    // stay, as Pärnu's did: they are no times and carry no names.
    if (this.city === 'rapla' && !this.meta('cleanup-rapla-launch')) {
      for (const t of ['laps', 'replays', 'top_drives', 'driftlaps', 'replay_refused', 'lapseen', 'lapmarks']) this.sql.exec(`DELETE FROM ${t}`);
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-rapla-launch', '1');
      this.dtop = null;
    }
    // One-off (Martin, 10 Dec 2026, as rallycross laps began to keep their tyres, #1681: "on the lap times existing entries
    // of rallycross, you can add both tires for all ElvaJonn records ... up until, the ones which did not log yet"): his rx
    // laps from before carry no tyres (null); they are marked both kinds, gravel first. Pärnu's room only; nobody else's.
    if (this.city === 'parnu' && !this.meta('rx-tyres-elvajonn')) {
      this.sql.exec("UPDATE laps SET ty = 'gravel+road' WHERE track = 'rx' AND name = 'ElvaJonn' COLLATE NOCASE AND ty IS NULL");
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('rx-tyres-elvajonn', '1');
    }
    // One-off (Martin, 3 Dec 2026, as the drag strip opened to everyone: "Delete drag race lap data and history of drag
    // races and put drag live"): every drag time kept so far was a test run while the strip was tried out behind ?drag=1
    // (149 quarter miles of five drivers, the 30 LAST DRAG RACES and their 10 replays; a copy is in the project's
    // drag-launch/backup-2026-12-03 folder). Only the strip's: the other tracks' laps, replays and boards stay as they are.
    // The logged drives behind the strip's worn lanes and tyre marks (drag_lines) stay too: they are no times.
    if (!this.meta('cleanup-drag-launch')) {
      this.sql.exec("DELETE FROM laps WHERE track = 'drag'");
      this.sql.exec("DELETE FROM replays WHERE track = 'drag'");
      this.sql.exec('DELETE FROM drag_hist');
      this.sql.exec('DELETE FROM drag_rp');
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-drag-launch', '1');
    }
    // One-off (Martin, 26 Dec 2026, at Finland's launch: "switch all FIN=1 additions and the two finland cities live! ... clear best
    // scores/times for finland"): whatever Hämeenlinna's and Helsinki's rooms kept before was a test while they were tried out behind
    // ?fin=1 (the laps of Ahvenisto, its rallycross and Helsinki Thunder with their drives, Ahvenisto's drift runs, Malmi's drag races;
    // a copy is in the project's finland-launch folder). Those two rooms only. The logged drives behind the worn lines (lap_lines,
    // drag_lines) stay, as Pärnu's and Rapla's did: they are no times and carry no names.
    if ((this.city === 'hameenlinna' || this.city === 'helsinki') && !this.meta('cleanup-fin-launch')) {
      this.sql.exec('CREATE TABLE IF NOT EXISTS driftruns (id INTEGER PRIMARY KEY AUTOINCREMENT)');   // (Hämeenlinna's alone, worker/driftruns.js makes it; an empty one here is dropped again)
      for (const t of ['laps', 'replays', 'top_drives', 'driftlaps', 'replay_refused', 'lapseen', 'lapmarks', 'drag_hist', 'drag_rp']) this.sql.exec(`DELETE FROM ${t}`);
      this.sql.exec('DROP TABLE driftruns');
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-fin-launch', '1');
      this.dtop = null;
    }
    // One-off (Martin, 1 Jan 2027, of Riga, still hidden: "you can add all the times you find without veryfing at this point. we will anyway
    // flash it before launch"): every lap waiting for its drive there goes on the board, and every speedway lap that was logged for the worn
    // line while the room could not keep one (until that day), under the name its finish was seen with. No ticket is kept with those: one
    // would bar the earlier laps still waiting in the same browser. To be wiped at Riga's launch, as the other cities' were.
    if (this.city === 'riga' && !this.meta('riga-unchecked')) {
      this.sql.exec('UPDATE laps SET hold = NULL WHERE hold = 1');
      for (const d of this.sql.exec('SELECT at, car, ms FROM lap_lines WHERE track = ? AND part IS NULL ORDER BY id', SPEED_TRACK).toArray()) {
        if (this.sql.exec('SELECT 1 FROM laps WHERE track = ? AND car = ? AND ms = ?', SPEED_TRACK, d.car, d.ms).toArray().length) continue;
        const t = Date.parse(d.at);
        const who = this.sql.exec('SELECT name, ms FROM lapseen WHERE car = ? AND name IS NOT NULL AND ms <= ? AND (? - ms) % 1000 = 0 AND at BETWEEN ? AND ? ORDER BY ABS(at - ?) LIMIT 1', d.car, d.ms, d.ms, t - 120000, t + 120000, t).toArray()[0];
        const name = cleanName(who?.name);
        if (!name) continue;
        this.sql.exec('INSERT INTO laps (track, name, car, ms, at, day, ty, pen) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', SPEED_TRACK, name, d.car, d.ms, d.at, tartuDay(new Date(t)), 'gravel', Math.round((d.ms - who.ms) / 1000) || null);
      }
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('riga-unchecked', '1');
    }
    // One-off (Martin, 2 Jan 2027: "in bikernieki RX, delete only Juhannus laps"): that driver's three laps on the rallycross board,
    // nobody else's and none of theirs on the other tracks (a copy is in the project's riga/removed-laps folder; no drive was kept of any).
    if (this.city === 'riga' && !this.meta('cleanup-2027-01-02-rx')) {
      this.sql.exec("DELETE FROM laps WHERE track = ? AND name = 'Juhannus' AND id IN (25, 26, 28)", RX_TRACK);
      this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('cleanup-2027-01-02-rx', '1');
    }
    // One-off (Martin, 3 Dec 2026, "why dnf? i won"): honest quarter miles refused as "fast" after the strip opened,
    // read by the room's clock while the room stood still (src/race/dragrules.js SEEN_LAG). Each such time from the
    // launch on goes on the board as it was refused (its ET; reaction, splits and control not kept with a refusal),
    // and Martin's race against R2ssu, shown as NO WINNER, gets the figures his timeslip showed: he won.
    if (!this.meta('restore-drag-fast')) {
      const rows = this.sql.exec("SELECT at, car, ms, name FROM replay_refused WHERE track = ? AND why = 'drag: fast' AND at > '2026-12-03T19:20:00Z'", DRAG_TRACK).toArray();
      for (const r of rows) {
        if (!(r.ms > 0) || !cleanCar(r.car, this.city) || !r.name) continue;
        this.sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, inp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', DRAG_TRACK, r.name, r.car, r.ms, r.at, tartuDay(new Date(r.at)), '{}', null);
      }
      for (const h of this.sql.exec("SELECT id, data FROM drag_hist WHERE at = '2026-12-03T19:45:23.199Z'").toArray()) {
        let e;
        try { e = JSON.parse(h.data); } catch { continue; }
        const fix = { ElvaJonn: { rt: 0.03, et: 11.922, vq: 181, tot: 11.952, win: 1 }, R2ssu: { rt: 0.231, et: 12.407, vq: 193, tot: 12.638, win: 0 } };
        if (!Array.isArray(e.l) || !e.l.every((x) => x && fix[x.name])) continue;
        e.l = e.l.map((x) => ({ ...x, dnf: 0, nc: 0, ...fix[x.name] }));
        this.sql.exec('UPDATE drag_hist SET data = ? WHERE id = ?', JSON.stringify(e), h.id);
      }
      if (rows.length) this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('restore-drag-fast', '1');
    }
    // ... and again for those refused after that fix went live (#1393's 2 s was too little: the room stood still for up
    // to 5 s), with Ott's CGT 11.767 refused 'clock' through one of those stands.
    if (!this.meta('restore-drag-fast-2')) {
      const rows = this.sql.exec("SELECT at, car, ms, name FROM replay_refused WHERE track = ? AND at > '2026-12-03T19:59:00Z' AND (why = 'drag: fast' OR (why = 'drag: clock' AND at = '2026-12-03T20:07:32.537Z'))", DRAG_TRACK).toArray();
      for (const r of rows) {
        if (!(r.ms > 0) || !cleanCar(r.car, this.city) || !r.name) continue;
        this.sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, inp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', DRAG_TRACK, r.name, r.car, r.ms, r.at, tartuDay(new Date(r.at)), '{}', null);
      }
      if (rows.length) this.sql.exec("DELETE FROM meta WHERE k = 'board'");
      this.setMeta('restore-drag-fast-2', '1');
    }
    // One-off (Martin, 4 Dec 2026, "add replays to best drag times"): the races still on LAST DRAG RACES with a replay
    // give their cars' best quarter miles theirs (dragBestKeep), for the times driven before the best ones were kept.
    if (!this.meta('drag-best-rp')) {
      for (const r of this.sql.exec('SELECT id, data FROM drag_rp WHERE data IS NOT NULL ORDER BY id').toArray()) this.dragBestKeep(r.id, r.data);
      this.setMeta('drag-best-rp', '1');
    }
    if (!this.meta('top-drives-more')) {
      // (whatever an old row holds, the room opens: then only its replay is missing)
      try { this.topDrivesMore(); } catch (e) { console.log(`top-drives-more: ${e?.message}`); }
      this.setMeta('top-drives-more', '1');
    }
    this.race = new RaceDesk(this);   // the online race (worker/race.js)
    // One-off (Martin, 19 Dec 2026, of Rapla's race 4 that evening: "did elvajonn really win? put the track limits seconds
    // during a race on top of the finish time and change results accordingly"): races there charged no track limits until
    // then. The two who finished it drove its lap with 5 and 7 s of them (their race laps on the board, ids 200 and 204,
    // through the line at the very moments of their finishes); added to the results kept as the last race. The order
    // stands: ElvaJonn 2:27.7, Rahamees1 3:50.6. Only while that race is still the last one shown.
    if (this.city === 'rapla' && !this.meta('rapla-race4-limits')) {
      const last = this.race.s.last;
      if (last?.id === 4 && last.at === 1797707888445) {
        const add = { QeKSwIp7: 5, APgxi30a: 7 };
        for (const r of last.racers) if (r.ms != null && add[r.id] && !r.pa) { r.ms += add[r.id] * 1000; r.pa = add[r.id]; }
        this.race.save();
      }
      this.setMeta('rapla-race4-limits', '1');
    }
    this.drag = new DragDesk(this);   // the drag strip's two lanes (worker/drag.js)
    // Ahvenisto's drift runs, Hämeenlinna's room's, and Biķernieki's, Riga's (worker/driftruns.js; Martin, 25 Dec 2026, 1 Jan 2027)
    const runs = { hameenlinna: AHV_RUNS, riga: BIK_RUNS }[this.city];
    this.runs = runs ? new DriftRuns(this, { json, gunzip, cleanName, cleanCar, badName }, runs) : null;
    // One-off (Martin, 28 Dec 2026): the rude names already on the boards made milder (worker/oldnames.js)
    if (!this.meta('milder-names')) {
      try {
        renameOld(this.sql);
        if (this.race.s.last) { this.race.s.last = milderIn(this.race.s.last); this.race.save(); }
      } catch (e) { console.log(`milder-names: ${e?.message}`); }
      this.setMeta('milder-names', '1');
    }
    this.initPoses();
    this.initLoad();
  }

  // ---- Demand (Martin 2026-11-24: how many would play online if the cap let them): once a minute the lobby
  // tells the stats object how many are online and driving, how many pages are waiting outside (SERVER FULL,
  // still asking every 20 to 40 s), how many were turned away and how many got in after waiting. Kept in
  // memory only and sent from what already runs (the position bundles, sockets opening, messages), so it
  // never keeps the object awake on its own.
  initLoad() {
    this.waiting = new Map();     // page id (?w= on the socket address, else the address) -> { first, last } asked while full
    this.loadMin = 0;             // the minute last sent
    this.load = { ref: 0, away: 0, joined: 0, waitMs: 0 };
    this.ghostNew = new Set();    // stealth (?off=100) pages that said hello since the last minute sent, by id
    this.ghc = 0;                 // and their connections
  }
  // Stealth mode is open to anyone who reads the page's code (security review 25 Nov 2026). Martin: leave it, but
  // count how much it is used: connections, distinct pages (by player id) and minutes online, on /stats.
  ghostHello(id) {
    this.ghc++;
    if (this.ghostNew.size < 200) this.ghostNew.add(id);
  }
  waitKey(url, ip) {
    const w = url.searchParams.get('w');
    return typeof w === 'string' && /^[a-z0-9]{6,16}$/.test(w) ? `w|${w}` : `i|${ip}`;
  }
  // a page refused with SERVER FULL: a new waiting player unless it already asked within WAIT_GONE
  refused(key, now) {
    this.load.ref++;
    const e = this.waiting.get(key);
    if (e && now - e.last < WAIT_GONE) { e.last = now; return; }
    // (the Map keeps the order of first asking, which is the queue's order: one that gave up and came back is new)
    if (e) this.waiting.delete(key);
    if (this.waiting.size >= WAIT_MAX && now - (this.cleanAt || 0) > 10000) { this.cleanAt = now; this.waitClean(now); }
    if (this.waiting.size >= WAIT_MAX) return;
    this.waiting.set(key, { first: now, last: now });
    if (this.qc) this.qc.added++;            // (behind everyone in the queue worked out last)
    this.load.away++;
  }
  // a page that waited outside got its place
  admitted(key, now) {
    const e = this.waiting.get(key);
    if (!e) return;
    this.waiting.delete(key);
    this.qc = null;
    if (now - e.last < WAIT_GONE) { this.load.joined++; this.load.waitMs += now - e.first; }
  }
  waitClean(now) { for (const [k, e] of this.waiting) if (now - e.last >= WAIT_GONE) this.waiting.delete(k); }
  // The queue (Martin 25 Nov: "show in queue"): pages waiting outside, first come first, that asked again lately.
  // A freed place is kept for the front of it: a page that just opened waits its turn behind them.
  // Worked out at most once a second (and after someone got in): with thousands waiting each question would
  // otherwise walk the whole list. A page new to the queue is put at its end.
  queue(now) {
    if (this.qc && now - this.qc.at < 1000) return this.qc;
    const list = [];
    for (const [k, e] of this.waiting) if (now - e.last < QUEUE_FRESH) list.push(k);
    return (this.qc = { at: now, list, idx: new Map(list.map((k, i) => [k, i])), added: 0 });
  }
  loadTick(now = Date.now()) {
    const min = Math.floor(now / 60000);
    if (min === this.loadMin) return;
    this.loadMin = min;
    try { this.restOld(now); } catch (err) { console.error('restOld', err); }
    // (both cities' lobbies: Tallinn's minutes say so, worker/stats.js keeps them apart; Martin 1 Dec 2026)
    const st = this.env?.STATS;
    if (!st) return;
    this.waitClean(now);
    let on = 0, drv = 0;
    const seen = new Set(), ghosts = new Set(this.ghostNew);
    // the names driving on the map this minute, a Raadi stage run too, for the top drivers on /stats (Martin
    // 2026-11-26: "top 10 driving hours by player"; worker/stats.js addDrivers gives each name the minute)
    const drivers = [];
    let gh = 0;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment();
      if (!a?.id || seen.has(a.id) || !this.race.live(ws, a, now)) continue;
      seen.add(a.id);
      if (a.ghost) { gh++; if (ghosts.size < 200) ghosts.add(a.id); continue; }
      on++;
      if (a.drv) drv++;
      if (a.name && (a.drv || a.w === 'map') && drivers.length < 150) drivers.push(a.name);
    }
    const max = Math.max(1, Math.min(MAX_SOCKETS, Number(this.env?.MAX_ONLINE) || MAX_SOCKETS));
    const s = { v: 1, ...(this.city !== 'tartu' ? { city: this.city } : {}), t: now, on, drv, wait: this.waiting.size, cap: max, ...this.load, gh, ghc: this.ghc, ghIds: [...ghosts], drivers };
    this.load = { ref: 0, away: 0, joined: 0, waitMs: 0 };
    this.ghostNew = new Set(); this.ghc = 0;
    const p = st.get(st.idFromName('stats')).addLoad(s).catch(() => {});
    this.ctx.waitUntil?.(p);
  }

  // pages from before the game went offline by itself (no r=1): in the garage or another tab over LOOSE_MS, the
  // place is given up as an idle garage's is when the server is nearly full (4002: such a page joins again as
  // soon as it is back on the map). Once a minute, with the load figures.
  // (LOOSE_S on the Worker changes LOOSE_MS without a deploy)
  looseMs() { return (Number(this.env?.LOOSE_S) || LOOSE_MS / 1000) * 1000; }
  restOld(now) {
    const loose = this.looseMs();
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment();
      if (!a?.id || a.x || a.r || a.ghost || (a.w !== 'garage' && a.w !== 'away') || this.race.racing(a.id)) continue;
      if (now - (a.wt || a.at || now) > loose) this.release(ws, a, 4002, 'idle');
    }
  }

  // ---- Positions (see TICK): kept in memory only, they are stale a moment later anyway
  initPoses() {
    this.poses = new Map();       // player id -> { p, j: p as JSON, t: when it came in, n: how many so far, ws }
    this.bund = new WeakMap();    // socket -> takes bundles (from its hello; read from the attachment after a wake-up)
    this.sentTo = new WeakMap();  // socket -> Map(player id -> { n, t }): what that page has had of each car
    this.timer = 0;
    this.parked = new Map();      // page (as waitKey) -> { n: times put off the map, until: kept out till then, back: let in again at }
    this.idleAt = 0;              // when idleCars last looked
  }
  takesBundles(ws) {
    let b = this.bund.get(ws);
    if (b === undefined) { b = !!ws.deserializeAttachment()?.b; this.bund.set(ws, b); }
    return b;
  }
  // a car's new position: to older pages at once, to the others with the next bundle
  pose(ws, id, p) {
    const now = Date.now();
    // (a racer's lap is followed from these, as they came: worker/follow.js)
    try { this.race.seen(id, p, now); } catch (err) { console.error('follow', err); }
    // (a drag racer's place on the strip: worker/drag.js seen)
    this.drag.seen(id, p[0], p[1], now, p[STAMP]);
    const lost = p[STAMP + 1];
    if (p.length > STAMP + 1) p.length = STAMP + 1;          // (the page's lost time is for the race check only)
    let e = this.poses.get(id);
    // (act: when somebody was last at its controls, t0: on the map since; for idleCars)
    const act = p[12] > 0.02 || p[9] > 0 || Math.abs(p[8]) > 0.02;
    // does it hang together with the one before (see V_MAX)? fr: flagged until, st: the sender's time so far (s),
    // lead / top: how far its clock is ahead of ours and has ever been, ring: where it was lately [x, z, st, ...],
    // vo: the speed it is seen to move at (-1: not known yet)
    let jump = !e, fast = false, att;
    if (!e) this.poses.set(id, e = { p, j: '', t: now, n: 0, ws, t0: now, act: 0, fr: 0, jn: 0, jt: now, st: 0, lead: 0, top: 0, ring: [], vo: -1, car: (att = ws.deserializeAttachment())?.car, sid: att?.sid, vm: 0 });
    else {
      const dtA = Math.max(0, now - e.t) / 1000;
      let dt = dtA;
      if (dtA * 1000 > GAP_MS) jump = true;
      else if (p.length > STAMP && e.p.length > STAMP) {
        let ds = (((p[STAMP] - e.p[STAMP]) % 60000) + 60000) % 60000;
        if (ds > 30000) ds -= 60000;
        ds /= 1000;
        const lead = e.lead + ds - dtA;
        e.top -= 0.002 * dtA;                                    // (a clock that drifts is followed)
        // (in its first moments, flagged anyway, the clock is still being found: a first position that came late)
        if (ds >= 0 && (now < e.fr || lead <= e.top + 0.05)) { dt = ds; e.lead = lead; if (lead > e.top) e.top = lead; } else e.lead = e.top;
      }
      if (!jump) {
        // (over its own top speed but not over any car's: flagged, yet not counted as jumping about: a bus sent
        // flying by a knock is still a bus on its way)
        const d = Math.hypot(p[0] - e.p[0], p[1] - e.p[1]);
        jump = d > V_MAX * dt + STEP_ROOM;
        fast = !jump && e.vm > 0 && d > e.vm * dt + STEP_ROOM;
      }
      e.st += dt;
    }
    // (on a lap: where the car is, kept now and then for the judging of a record's drive: livecheck.js)
    if (e.sid) this.lapPlace(e.sid, p[0], p[1], now, id, p[3], p[STAMP], lost);
    if (e.sid) this.runs?.place(e.sid, p[0], p[1], p[3], now, id);
    if (jump) {
      e.jn = Math.max(0, e.jn - (now - e.jt) / JUMP_LEAK); e.jt = now;
      if (e.jn >= JUMPS_MAX) return;
      e.jn++;
      e.fr = now + FRESH_MS; e.ring.length = 0; e.vo = -1; e.lead = e.top = 0;
    } else if (fast) e.fr = now + FRESH_MS;
    if (now < e.fr && p.length > 20) p[20] = (p[20] | 0) | FLAG_FRESH;
    const r = e.ring;
    r.push(p[0], p[1], e.st);
    while (r.length > 6 && (r[5] <= e.st - 0.5 || r.length > 90)) r.splice(0, 3);
    if (e.st - r[2] >= 0.4) e.vo = Math.max(Math.hypot(p[0] - r[0], p[1] - r[1]) / (e.st - r[2]), e.vo * 0.85);
    if (e.vo > V_ASK && !e.vm) {
      // (fast: what can this car do? vm: -1 while it is worked out, then its limit)
      e.vm = -1;
      this.carLimit(e.car).then((lim) => { e.vm = lim ? Math.min(V_MAX, lim.top * V_TOP_K + V_TOP_ROOM) : 2 * V_MAX; }, () => { e.vm = V_MAX; });
    }
    if (e.vo >= 0) {
      const cap = e.vo * SPEED_K + SPEED_ROOM, v = Math.hypot(p[6], p[7]);
      if (v > cap) { p[6] = Math.round((p[6] * cap * 100) / v) / 100; p[7] = Math.round((p[7] * cap * 100) / v) / 100; }
    }
    const j = JSON.stringify(p);
    e.p = p; e.j = j; e.t = now; e.n++; e.ws = ws; if (act) e.act = now;
    let one = null;
    for (const o of this.ctx.getWebSockets()) {
      if (o === ws || this.takesBundles(o)) continue;
      one ??= `{"t":"s","id":"${id}","p":${j}}`;
      try { o.send(one); } catch { /* closing */ }
    }
    if (!this.timer) this.timer = setInterval(() => { try { this.bundle(); } catch (err) { console.error('bundle', err); } }, TICK);
  }
  // A clean quarter mile of the drag strip, as worker/drag.js took it (Martin 27 Nov 2026: its own tab on LAP TIMES,
  // "same logic as previous results"): on the board by its ET, the reaction and the splits kept beside it. Everyone
  // is sent the board only when it changed a car's best of all time or of today (a drag run takes 15 s, a lap 2 min).
  dragTime({ name, car, ip, inp, r }) {
    if (!cleanCar(car, this.city) || !name) return;
    if (this.over(`D|${ip}`, 240, 3600000)) return;       // (a household behind one address, a run every 15 s)
    const ms = Math.round(r.et * 1000), at = new Date().toISOString(), day = tartuDay();
    const sp = {};
    for (const k of ['rt', 't60', 't330', 't8', 't1000']) if (Number.isFinite(r[k])) sp[k] = Math.round(r[k] * 1000);
    for (const k of ['v8', 'vq']) if (Number.isFinite(r[k])) sp[k] = Math.round(r[k] * 10) / 10;
    const row = { track: DRAG_TRACK, name, car, ms, at, day, inp: cleanInp(inp), ty: null };
    this.sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, inp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', DRAG_TRACK, name, car, ms, at, day, JSON.stringify(sp), row.inp);
    const b = this.board(), part = b[DRAG_TRACK];
    const best = (list) => list.find((x) => x.car === car)?.ms ?? Infinity;
    const lead = ms < best(part.allTime) || ms < best(part.today);
    this.addToBoard(row);
    this.saveBoard();
    if (lead) this.broadcast({ t: 'board', board: this.board() });
  }
  // A drag race or practice over, as worker/drag.js judged it (Martin 2 Dec 2026: the strip's history, in the game view
  // and under the drag tab of LAP TIMES): the newest DRAG_HIST kept, and everyone told ('hist', a few hundred bytes a
  // race; a page that never opened the history only keeps the newest for its chip). Pages ask for the list when they
  // first open it (GET /api/draghist).
  // the other city's room, for a drag challenge across the cities (worker/drag.js cht, Martin 2 Dec 2026)
  // (three cities since Pärnu, 8 Dec 2026: the challenge says which city it goes to, and the room asked keeps which
  // it came from. One that does not say, a page or a room from before: the one other city there was, Tallinn from
  // Tartu and Tartu from the others.)
  otherLobby(city) {
    const c = city === 'tartu' || city === 'tallinn' || city === 'parnu' || city === 'rapla' || city === 'hameenlinna' || city === 'helsinki' || city === 'riga' ? city : this.city === 'tartu' ? 'tallinn' : 'tartu';
    return this.env?.LOBBY && c !== this.city ? this.env.LOBBY.get(this.env.LOBBY.idFromName(c === 'tartu' ? 'lobby' : c)) : null;
  }
  dragCall(k, me, name, city) { const o = this.otherLobby(city); return o ? o.dragAsk(k, me.name, me.car, name, this.city) : 'cannot'; }
  dragAnswer(k, ok, name, why, city) { this.otherLobby(city)?.dragAnswered(k, ok, name, why).catch(() => {}); }
  dragCancel(k, city) { this.otherLobby(city)?.dragCancelled(k).catch(() => {}); }
  // (called from another city's room)
  dragAsk(k, from, car, name, city) { return this.drag.ask(String(k), from, car, name, city); }
  dragAnswered(k, ok, name, why) { this.drag.answered(String(k), !!ok, name, why); }
  dragCancelled(k) { this.drag.cancelled(String(k)); }
  // (keys: one for each driver of it, to send its action replay with: dragReplayTake. Returns its id.)
  dragHist(e, keys = []) {
    // (a race of two: the running score of the two drivers' back-to-back races, src/race/dragrules.js dragSeries)
    if (e.k === 'd') {
      const recent = this.sql.exec('SELECT data FROM drag_hist ORDER BY id DESC LIMIT ?', DRAG_HIST).toArray().map((r) => { try { return JSON.parse(r.data); } catch { return null; } }).filter(Boolean);
      const sc = dragSeries(recent, e);
      if (sc) e = { ...e, sc };
    }
    const data = JSON.stringify(e);
    if (data.length > 4000) return null;
    this.sql.exec('INSERT INTO drag_hist (at, data) VALUES (?, ?)', e.at, data);
    const id = this.sql.exec('SELECT last_insert_rowid() AS id').one().id;
    this.sql.exec('DELETE FROM drag_hist WHERE id <= ?', id - DRAG_HIST);
    this.sql.exec('DELETE FROM drag_rp WHERE id <= ?', id - DRAG_HIST);
    if (keys.length) this.sql.exec('INSERT OR REPLACE INTO drag_rp (id, at, keys, data) VALUES (?, ?, ?, NULL)', id, Date.now(), keys.join(','));
    this.broadcast({ t: 'drag', op: 'hist', e: { id, ...e } });
    return id;
  }
  // (two on a run against each other just now)
  dragOn() { return this.drag.pairs.some((p) => p.l.every((l) => l?.run?.startsWith('d') && !l.kept)); }
  dragHistList() {
    const rp = new Set(this.sql.exec('SELECT id FROM drag_rp WHERE data IS NOT NULL').toArray().map((r) => r.id));
    return this.sql.exec('SELECT id, data FROM drag_hist ORDER BY id DESC LIMIT ?', DRAG_HIST).toArray().map((r) => {
      try { return { id: r.id, ...JSON.parse(r.data), ...(rp.has(r.id) ? { rp: 1 } : {}) }; } catch { return null; }
    }).filter(Boolean);
  }
  // A race's action replay from one of its drivers' pages (src/race/dragreplay.js, sent by main.js dragReplaySend): the
  // two cars from 2 s before green to past the line, as the page fitted them to the race's figures, each packed as a
  // record lap's replay is (src/race/replay.js pack, a few KB). The first of its drivers to send it is kept, with the key
  // the desk gave them when the race was judged (worker/drag.js close); every sample has to be on the strip.
  async dragReplayTake(req, ip) {
    if (this.over(`drp|${ip}`, 12, 60000)) return json({ error: 'too many requests' }, 429);
    const text = await req.text();
    if (text.length > 120000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const id = Math.round(Number(b?.id)), t0 = Number(b?.t0), la = b?.la;
    const z = (v) => typeof v === 'string' && v.length <= 50000 && /^H4sI[A-Za-z0-9+/]+=*$/.test(v);
    if (!(id > 0) || typeof b?.k !== 'string' || !Number.isFinite(t0) || t0 < -3 || t0 > 0 || (la !== 0 && la !== 1) || !z(b.a) || (b.b != null && !z(b.b))) return json({ error: 'invalid' }, 400);
    const row = this.sql.exec('SELECT at, keys, data FROM drag_rp WHERE id = ?', id).toArray()[0];
    if (!row || !row.keys.split(',').some((k) => k && sameText(k, b.k))) return json({ error: 'no such race' }, 404);
    if (row.data != null) return json({ ok: true, kept: false });
    if (Date.now() - row.at > DRAG_RP_WAIT) return json({ error: 'too late' }, 410);
    for (const v of [b.a, b.b]) {
      if (v == null) continue;
      let a;
      try { a = (await gunzip(Uint8Array.from(atob(v), (c) => c.charCodeAt(0)), 400000)).split(',').map(Number); } catch { return json({ error: 'invalid' }, 400); }
      const [ver, f, ms, n] = a;
      if (ver !== 1 || f !== 21 || !Number.isInteger(n) || n < 10 || n > DRAG_RP_SAMPLES || !Number.isFinite(ms) || Math.abs(ms - (n - 1) * 100) > 150 || a.length !== 4 + n * f || !a.every(Number.isInteger)) return json({ error: 'shape' }, 400);
      let x = 0, zz = 0;
      for (let i = 0; i < n; i++) {
        x += a[4 + i * f] / 100; zz += a[4 + i * f + 1] / 100;
        const [d, w] = stripDW(x, zz, dragStripOf(this.city));
        if (d < -120 || d > 1300 || Math.abs(w) > 60) return json({ error: 'off the strip' }, 400);
      }
    }
    const data = JSON.stringify({ t0, la, a: b.a, b: b.b || null });
    this.sql.exec('UPDATE drag_rp SET data = ? WHERE id = ? AND data IS NULL', data, id);
    this.broadcast({ t: 'drag', op: 'histrp', id });
    if (this.dragBestKeep(id, data)) this.broadcast({ t: 'board', board: this.board() });
    return json({ ok: true, kept: true });
  }
  // The best drag times' replays (Martin 4 Dec 2026: "add replays to best drag times"): a race's replay (above) whose
  // quarter mile is now its car's best on the board is kept with the board's replays too (replays, track 'drag', a few
  // KB a car), with the race's entry for its names and figures, so the ▶ stays on that time after the race has left
  // LAST DRAG RACES. The board offers it as a lap record's (board.rp.drag[car] = ms; GET /api/replay?track=drag).
  // And one of a car's three best drivers' best is kept as the laps' are (top_drives, 23 Dec 2026).
  // Returns true when one was kept.
  dragBestKeep(id, data) {
    let e;
    try { e = JSON.parse(this.sql.exec('SELECT data FROM drag_hist WHERE id = ?', id).toArray()[0]?.data); } catch { return false; }
    if (!Array.isArray(e?.l)) return false;
    let kept = false;
    for (const s of e.l) {
      if (!s || s.nc || s.dnf || !Number.isFinite(s.et) || !cleanCar(s.car, this.city) || !s.name) continue;
      const ms = Math.round(s.et * 1000);
      const lap = this.dragLap(s.car, ms, s.name);
      if (!lap) continue;
      const race = JSON.stringify({ ...JSON.parse(data), e });
      if (this.keepTopDrive(lap, DRAG_TRACK, s.car, ms, race)) kept = true;
      const best = this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL', DRAG_TRACK, s.car).one().m;
      const had = this.sql.exec('SELECT ms FROM replays WHERE track = ? AND car = ?', DRAG_TRACK, s.car).toArray()[0];
      if (best !== ms || (had && had.ms <= ms)) continue;
      this.sql.exec('INSERT OR REPLACE INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', DRAG_TRACK, s.car, ms, lap.name, lap.at, race);
      kept = true;
    }
    if (kept) this.rpIndex = this.drvIndex = null;
    return kept;
  }
  // the stored quarter mile of that very time (of two of a driver's alike the one topLaps names)
  dragLap(car, ms, name) {
    const l = this.sql.exec('SELECT id, name, at FROM laps WHERE track = ? AND car = ? AND ms = ? AND name = ? AND hold IS NULL ORDER BY id', DRAG_TRACK, car, ms, name).toArray();
    if (l.length < 2) return l[0];
    const ids = this.topLaps(DRAG_TRACK, car);
    return l.find((r) => ids.includes(r.id)) || l[0];
  }
  // a drag time the desk did not believe: kept with the refused replays (GET /api/replay?refused=1)
  dragRefused(me, r, why) {
    this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, 0)', new Date().toISOString(), DRAG_TRACK, me.car || '?', Math.round((r.et || 0) * 1000), me.name || '', `drag: ${why}`);
    this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
  }
  // a finish the race desk did not take (the car was not followed round the lap): kept with the refused replays,
  // so a racer who asks why can be told (GET /api/replay?refused=1)
  raceRefused(r, ms, why) {
    this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, 0)', new Date().toISOString(), TRACK, r.car || '?', ms || 0, r.name || '', `race: ${why}`);
    this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
  }
  // cars left standing on the map by pages that do not park them themselves (see MAP_IDLE_MS): every 5 s
  idleCars(now) {
    const idleMs = (Number(this.env?.MAP_IDLE_S) || MAP_IDLE_MS / 1000) * 1000, outMs = (Number(this.env?.MAP_OUT_S) || MAP_OUT_MS / 1000) * 1000;
    for (const [key, k] of this.parked) if (now > k.until + 3600000) this.parked.delete(key);
    // (also every 5 s while anyone drives: is the server tight? A socket gone silent changes that with no event)
    const tight = this.room();
    for (const [id, e] of this.poses) {
      const a = e.ws.deserializeAttachment();
      if (!a?.id || a.x || a.i || a.ghost) continue;
      if (this.race.racing(id)) { e.t0 = now; continue; }          // (from the count to the flag: as if just arrived)
      const wait = tight || alwaysJudged(a.car) ? idleMs : Math.max(idleMs, this.looseMs());   // (room on the server: longer)
      const key = a.pw ? `w|${a.pw}` : `i|${a.ip}`;
      let k = this.parked.get(key);
      if (k?.back && e.act > k.back) { this.parked.delete(key); k = null; }
      if (now - Math.max(e.act, e.t0, k?.back || 0) < (k?.back ? Math.min(MAP_PROBE_MS, wait) : wait)) continue;
      const n = (k?.n || 0) + 1;
      if (this.parked.size < 2000) this.parked.set(key, { n, until: now + Math.min(outMs * 2 ** (n - 1), MAP_OUT_MAX), back: 0 });
      this.release(e.ws, a, 4002, 'idle');
    }
  }
  dropPose(ws, id) {
    const e = id && this.poses.get(id);
    if (e && e.ws === ws) this.poses.delete(id);
  }
  bundle() {
    const now = Date.now();
    if (now - this.loadMin * 60000 >= 60000) this.loadTick(now);
    for (const [id, e] of this.poses) if (now - e.t > POSE_KEEP) this.poses.delete(id);
    if (!this.poses.size) { clearInterval(this.timer); this.timer = 0; return; }   // (nobody driving: the object may sleep)
    if (now - this.idleAt >= 5000) { this.idleAt = now; this.idleCars(now); }
    const own = new Map();
    for (const e of this.poses.values()) own.set(e.ws, e);
    const frag = new Map();
    for (const ws of this.ctx.getWebSockets()) {
      if (!this.takesBundles(ws)) continue;
      let sent = this.sentTo.get(ws);
      if (!sent) this.sentTo.set(ws, sent = new Map());
      // where this page's own car is (none: in the menu, the garage or watching someone: it gets everything)
      const me = own.get(ws), here = me && now - me.t < 2000 ? me.p : null;
      let out = '';
      for (const [id, e] of this.poses) {
        if (e.ws === ws) continue;
        const s = sent.get(id);
        if (s && s.n === e.n) continue;                 // nothing new from that car
        if (s && here) {
          const d = Math.hypot(e.p[0] - here[0], e.p[1] - here[1]);
          if (now - s.t < (d > POSE_VFAR ? POSE_VFAR_MS : d > POSE_FAR ? POSE_FAR_MS : 0)) continue;
        }
        if (s) { s.n = e.n; s.t = now; } else sent.set(id, { n: e.n, t: now });
        let f = frag.get(id);
        if (f === undefined) frag.set(id, f = `["${id}",${e.j},${now - e.t}]`);
        out += out ? `,${f}` : f;
      }
      if (sent.size > this.poses.size + 32) for (const id of sent.keys()) if (!this.poses.has(id)) sent.delete(id);
      if (out) try { ws.send(`{"t":"S","b":[${out}]}`); } catch { /* closing */ }
    }
  }

  async alarm() { this.race.alarm(); }

  // a race that closed (or start votes that lapsed) for the stats page: a call to the stats object,
  // not waited for, so a slow or failing stats object never holds the race up
  raceStat(r) {
    const st = this.env?.STATS;
    if (!st) return;
    const p = st.get(st.idFromName('stats')).addRace(this.city !== 'tartu' ? { ...r, city: this.city } : r).catch(() => {});
    this.ctx.waitUntil?.(p);
  }

  // a drag strip count (worker/drag.js stat) for the stats page, the same way
  dragStat(e) {
    const st = this.env?.STATS;
    if (!st) return;
    const p = st.get(st.idFromName('stats')).addDrag(this.city !== 'tartu' ? { ...e, city: this.city } : e).catch(() => {});
    this.ctx.waitUntil?.(p);
  }

  meta(k) { return this.sql.exec('SELECT v FROM meta WHERE k = ?', k).toArray()[0]?.v ?? null; }
  setMeta(k, v) { this.sql.exec('INSERT INTO meta (k, v) VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET v = excluded.v', k, v); }

  // true when `key` has been used more than `max` times within `ms`
  over(key, max, ms) {
    const now = Date.now();
    let e = this.rl.get(key);
    if (!e || now - e.t > ms) {
      if (this.rl.size > 4000) for (const [k, v] of this.rl) if (now - v.t > 600000) this.rl.delete(k);
      if (this.rl.size > 8000) this.rl.clear();
      e = { t: now, n: 0 }; this.rl.set(key, e);
    }
    return ++e.n > max;
  }

  // ---- Lap tickets
  // A lap time is only as honest as the browser that reports it, and there are no accounts. What
  // the server can know is when a browser first showed up: as the page opens it gets a signed
  // ticket holding that moment (/api/ticket, or with its first hello), and sends the ticket along
  // with every lap. A lap is stored only
  // if it began after its ticket was issued and after the ticket's previous lap ended, so a
  // ticket cannot report more lap time than has really passed. A forger now has to connect and
  // wait out each lap instead of posting any number of them in one request.
  async sign(text) {
    if (!this.hmac) {
      let secret = this.meta('secret');
      if (!secret) { secret = b64(crypto.getRandomValues(new Uint8Array(32))); this.setMeta('secret', secret); }
      this.hmac = await crypto.subtle.importKey('raw', new TextEncoder().encode(secret), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
    }
    return b64(await crypto.subtle.sign('HMAC', this.hmac, new TextEncoder().encode(text))).slice(0, 27);
  }
  // the signing secret, for the Worker in front (Durable Object RPC, no browser can call it): it hands out the
  // lap tickets itself, so a surge of pages opening does not each ask the lobby (25 Nov)
  async ticketSecret() {
    await this.sign('');
    return this.meta('secret');
  }
  async newTicket() {
    const body = `${Date.now().toString(36)}.${crypto.randomUUID().replace(/-/g, '').slice(0, 16)}`;
    return `${body}.${await this.sign(body)}`;
  }
  // { t0: when it was issued, sid } for a ticket of ours, else null
  async readTicket(k) {
    if (typeof k !== 'string' || k.length > 80) return null;
    const m = /^([0-9a-z]{6,12})\.([0-9a-f]{16})\.([\w-]{27})$/.exec(k);
    if (!m || !sameText(m[3], await this.sign(`${m[1]}.${m[2]}`))) return null;
    const t0 = parseInt(m[1], 36);
    return t0 > 0 && t0 <= Date.now() ? { t0, sid: m[2] } : null;
  }

  // (wn: how many spectators watch that player, told to everyone; whom a spectator watches is never told:
  // Martin 2026-11-23, spectating stays anonymous)
  players() {
    const out = [], wn = this.watchCounts();
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment();
      if (a?.id && !a.ghost) out.push({ id: a.id, name: a.name, car: a.car, ...(a.pl ? { pl: a.pl } : {}), ...(a.w ? { w: a.w } : {}), ...(wn.get(a.id) ? { wn: wn.get(a.id) } : {}), ...(a.kn ? { kn: a.kn, kf: a.kf } : {}), ...(a.dc ? { dg: 1 } : {}) });
    }
    return out;
  }

  // spectators per watched player id (except: a socket that is closing)
  watchCounts(except) {
    const n = new Map();
    for (const ws of this.ctx.getWebSockets()) {
      if (ws === except) continue;
      const a = ws.deserializeAttachment();
      if (a?.id && !a.ghost && a.w === 'watch' && a.on) n.set(a.on, (n.get(a.on) || 0) + 1);
    }
    return n;
  }
  // a lap's start, split, finish or end to the spectators of player id (see 'lt'), its fields checked
  lapTold(id, m) {
    const n = (v, max) => (Number.isFinite(v) && v >= 0 && v <= max ? Math.round(v) : undefined);
    if (!['s', 'c', 'f', 'x', 'n'].includes(m.e)) return;
    const out = { t: 'lt', id, e: m.e, s: n(m.s, 60000), ms: n(m.ms, 3600000) ?? 0, r: n(m.r, 3600000), i: n(m.i, 99), g: m.g === 1 ? 1 : undefined };
    if (Array.isArray(m.sp) && m.sp.length === 3) out.sp = [n(m.sp[0], 99) ?? 0, n(m.sp[1], 3600000) ?? 0, n(m.sp[2], 3600000) ?? 0];
    let s = null;
    for (const ws of this.ctx.getWebSockets()) {
      const a = ws.deserializeAttachment();
      if (!a?.id || a.w !== 'watch' || a.on !== id) continue;
      try { ws.send(s ||= JSON.stringify(out)); } catch { /* closing */ }
    }
  }
  // tell everyone the new spectator count of these players
  watchTold(ids, except) {
    const n = this.watchCounts(except);
    for (const id of new Set(ids)) if (id) this.broadcast({ t: 'wn', id, n: n.get(id) || 0 });
  }

  // Drop sockets that have gone silent: every browser pings each 25 s, so one that has neither
  // pinged nor said hello for 80 s is a dead connection (a phone that went to sleep, a lost
  // network) that would otherwise stay in everyone's player list.
  prune(except) {
    const now = Date.now(), gone = new Set();
    for (const ws of this.ctx.getWebSockets()) {
      if (ws === except) continue;
      const a = ws.deserializeAttachment();
      if (a?.x) continue;
      const ping = this.ctx.getWebSocketAutoResponseTimestamp(ws)?.getTime() || 0;
      if (Math.max(ping, a?.at || 0) > now - 80000) continue;
      this.release(ws, a, 1001, 'stale');
      gone.add(ws);
    }
    return gone;
  }

  // a socket closed by the server (gone silent, or idle in the garage while the server is full), told to the others
  release(ws, a, code, why) {
    try { ws.close(code, why); } catch { /* already closed */ }
    this.dropPose(ws, a?.id);
    this.shut(ws, a);
    if (a?.id && !a.ghost) { this.broadcast({ t: 'leave', id: a.id }, ws); this.race.gone(a, ws); this.drag.gone(a); if (a.on) this.watchTold([a.on], ws); }
  }
  // A socket the server has closed can stay in getWebSockets until the other end answers the close (never,
  // for a phone that lost its network). Marked x and stripped of its id, so it holds no place, is not
  // released twice (a second place given for one freed, 25 Nov) and its late close is no second "left".
  shut(ws, a) {
    try { ws.serializeAttachment({ at: a?.at || 0, ip: a?.ip, x: 1 }); } catch { /* gone */ }
  }

  // The places taken toward the cap (Martin 2026-11-24: SERVER FULL with about 60 drivers on the map). Not
  // counted: sockets gone silent (a phone asleep, a closed laptop: they were only dropped when somebody said
  // hello, so a newcomer was counted against them first) and ghosts. If that is still the cap, the player who
  // has sat longest in the garage, the menu or another tab (over IDLE_MS) gives up the place: their page
  // knows why (code 4002) and joins again as soon as it is back on the map.
  // pw: the page asking (its ?w=). Its own older socket is not counted against it once (Martin 25 Nov: a
  // phone whose network dropped came back to SERVER FULL, kept out by its own dead connection for 80 s,
  // and lost its race); the hello then closes that old one.
  seats(max, pw) {
    const gone = this.prune();
    const now = Date.now(), idleMs = (Number(this.env?.IDLE_S) || IDLE_MS / 1000) * 1000;   // (IDLE_S on the Worker changes it without a deploy)
    let n = 0, idle = null, idleAt = Infinity, own = false;
    this.ownSeat = false;
    for (const ws of this.ctx.getWebSockets()) {
      if (gone.has(ws)) continue;
      const a = ws.deserializeAttachment();
      if (a?.ghost || a?.x) continue;
      if (pw && a?.pw === pw && !own) { own = this.ownSeat = true; continue; }
      n++;
      if (!a?.id || (a.w !== 'garage' && a.w !== 'away') || this.race.racing(a.id)) continue;
      const since = a.wt || a.at || now;
      if (since < now - idleMs && since < idleAt) { idle = { ws, a }; idleAt = since; }
    }
    // (from 90 % of the cap, 90 of 100, not only when full: Martin 25 Nov, so a place is ready before anyone is
    // turned away; one released for each page that comes in, none while nobody new arrives)
    if (n >= Math.max(1, Math.ceil(max * 0.9)) && idle) { this.release(idle.ws, idle.a, 4002, 'idle'); n--; }
    return n;
  }

  // Is the server tight: more than ROOM_AT of its places taken (over 90 of 100, by MAX_ONLINE)? With room, a car
  // standing on the map with nobody at its controls is left there (Martin 26 Nov: more players seen online, no harm
  // in it); tight, the idle rule is on for everyone (src/idlepark.js on the page, idleCars here for the old pages).
  // Every page hears it with its welcome and whenever it changes ({ t: 'room', tight }). Counted as seats counts
  // (no ghosts, no closed sockets, none gone silent), without letting anyone go. `this.tight` is forgotten when the
  // object sleeps: the first look after that tells everyone once more.
  // except: a socket that is closing
  room(except) {
    const max = Math.max(1, Math.min(MAX_SOCKETS, Number(this.env?.MAX_ONLINE) || MAX_SOCKETS)), now = Date.now();
    let n = 0;
    for (const ws of this.ctx.getWebSockets()) {
      if (ws === except) continue;
      const a = ws.deserializeAttachment();
      if (a?.ghost || a?.x) continue;
      const ping = this.ctx.getWebSocketAutoResponseTimestamp(ws)?.getTime() || 0;
      if (Math.max(ping, a?.at || 0) > now - 80000) n++;
    }
    const tight = n > max * ROOM_AT;
    if (tight !== this.tight) { this.tight = tight; this.broadcast({ t: 'room', tight: tight ? 1 : 0 }, except); }
    return tight;
  }

  broadcast(msg, except) {
    const s = typeof msg === 'string' ? msg : JSON.stringify(msg);
    for (const ws of this.ctx.getWebSockets()) {
      if (ws === except) continue;
      try { ws.send(s); } catch { /* closing */ }
    }
  }

  // (on: the names online, lower case; worked out once for all the tries of a fresh name, 25 Nov: each try read
  // every socket, a surge of new visitors asks for thousands)
  nameTaken(name, on) {
    if (this.sql.exec('SELECT 1 FROM laps WHERE name = ? COLLATE NOCASE LIMIT 1', name).toArray().length) return true;
    on ??= new Set(this.players().map((p) => p.name.toLowerCase()));
    return on.has(name.toLowerCase());
  }

  // Is this name online already, under another player (Martin 3 Dec 2026: two "Kompott" drove at once)? Not
  // counted: ws itself, a socket of the same id (the same page come back), one the server has shut, a ghost.
  nameOnline(name, ws, id) {
    const n = name.toLowerCase();
    for (const o of this.ctx.getWebSockets()) {
      if (o === ws) continue;
      const a = o.deserializeAttachment();
      if (a?.id && !a.x && !a.ghost && a.id !== id && a.name && a.name.toLowerCase() === n) return true;
    }
    return false;
  }

  // the name a player drives under: the one asked for, or while somebody else online has it, the same with a
  // number after it (Kompott2), so the others never see two of one name. The page keeps the one asked for and
  // asks for it again on its next connection.
  freeName(name, ws, id) {
    if (!this.nameOnline(name, ws, id)) return name;
    for (let k = 2; k < 100; k++) {
      const n = `${name.slice(0, 20 - String(k).length).trim()}${k}`;
      if (!badName(n) && !this.nameOnline(n, ws, id)) return n;
    }
    return this.freshName();
  }

  freshName() {
    const on = new Set();
    for (const ws of this.ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a?.id && !a.ghost && a.name) on.add(a.name.toLowerCase()); }
    for (let k = 0; k < 200; k++) {
      const n = `${ADJ[Math.floor(Math.random() * ADJ.length)]}${NOUN[Math.floor(Math.random() * NOUN.length)]}${k < 100 ? '' : Math.floor(Math.random() * 90 + 10)}`;
      if (!this.nameTaken(n, on)) return n;
    }
    return `Driver${Math.floor(Math.random() * 900000 + 100000)}`;
  }

  // ---- The lap board
  // Worked out from the whole table once (and again after laps are deleted), then kept: each new
  // lap only updates it. It used to be worked out from every lap on every page load, which read
  // the table four times over and would have run into the daily allowance as the laps piled up.
  // one circuit's part of the board: the best per car of all time and of today, how many were driven, the
  // latest by anyone (newest first: the desktop board lists them) and every kind of control any was driven
  // with (the board only marks laps once there is more than one)
  boardOf(track, day) {
    const best = (where, ...args) => this.sql.exec(
      `SELECT car, name, MIN(ms) AS ms, at, inp, ty, pen FROM laps WHERE track = ? AND hold IS NULL ${where} GROUP BY car`, track, ...args).toArray();
    const count = this.sql.exec('SELECT COUNT(*) AS n FROM laps WHERE track = ? AND hold IS NULL', track).one().n;
    const recent = this.sql.exec('SELECT name, car, ms, at, inp, ty, pen FROM laps WHERE track = ? AND hold IS NULL ORDER BY at DESC, id DESC LIMIT 20', track).toArray();
    const inputs = this.sql.exec("SELECT DISTINCT COALESCE(inp, 'kb') AS k FROM laps WHERE track = ? AND hold IS NULL", track).toArray().map((r) => r.k);
    return { allTime: best(''), today: best('AND day = ?', day), laps: count, recent, inputs };
  }
  // Toomemägi's part is the board itself, as it always was (a page opened before a deploy still reads it);
  // each stage's part hangs under its name.
  rebuildBoard() {
    this.tops = null;              // (made again from the table when next asked for)
    this.lapSum = null; this.lapSumView = null;
    const day = tartuDay();
    // the fastest lap with split times per car and checkpoint layout: what a driver with no lap of
    // their own in that car compares their checkpoint times with
    // (a stage's split times too since 30 Nov 2026: its refs hang under its name)
    const refs = (track) => this.sql.exec(
      `SELECT car, cp, name, MIN(ms) AS ms, splits FROM laps WHERE track = ? AND hold IS NULL AND splits IS NOT NULL AND cp IS NOT NULL GROUP BY car, cp`, track)
      .toArray().map((r) => ({ ...r, splits: JSON.parse(r.splits) }));
    const b = { v: BOARD_V, track: TRACK, day, ...this.boardOf(TRACK, day), refs: refs(TRACK) };
    for (const t of Object.keys(STAGES)) b[t] = { ...this.boardOf(t, day), refs: refs(t) };
    b[DRAG_TRACK] = this.boardOf(DRAG_TRACK, day);         // (the drag strip's quarter miles, ET: worker/drag.js)
    return b;
  }
  saveBoard() { this.setMeta('board', JSON.stringify(this.cache)); }
  board() {
    if (!this.cache) {
      try { this.cache = JSON.parse(this.meta('board')); } catch { this.cache = null; }
      // (and one kept from before a track was added has no part for it: until 1 Jan 2027 every speedway lap in Riga failed on that, and the
      // laps behind it in the browser's queue with it)
      if (this.cache?.v !== BOARD_V || this.cache.track !== TRACK || [...Object.keys(STAGES), DRAG_TRACK].some((t) => !this.cache[t])) { this.cache = this.rebuildBoard(); this.saveBoard(); }
    }
    const day = tartuDay();
    if (this.cache.day !== day) {                                 // past midnight in Tartu
      this.cache.day = day; this.cache.today = [];
      for (const t of [...Object.keys(STAGES), DRAG_TRACK]) this.cache[t].today = [];
      this.saveBoard();
    }
    // which records can be watched: { toomemagi: { car: ms }, raadi: {...} } (a replay whose ms is no longer the
    // car's best is of an older record, and the board does not offer it)
    if (!this.rpIndex) {
      this.rpIndex = {};
      for (const r of this.sql.exec('SELECT track, car, ms FROM replays').toArray()) (this.rpIndex[r.track] ||= {})[r.car] = r.ms;
      // (a record whose own replay is not kept, as when the record above it was taken off and it moved up, can be
      // watched from the drives of the three best drivers: GET /api/replay serves it from there)
      const best = (t, car) => (t === TRACK ? this.cache : this.cache[t])?.allTime?.find((x) => x.car === car)?.ms;
      for (const r of this.sql.exec('SELECT DISTINCT track, car, ms FROM top_drives').toArray()) {
        const b = best(r.track, r.car);
        if (b === r.ms && this.rpIndex[r.track]?.[r.car] !== b) (this.rpIndex[r.track] ||= {})[r.car] = b;
      }
    }
    this.cache.rp = this.rpIndex;
    return this.cache;
  }
  // true when lap l would be its car's best on its circuit, of all time or of its day: such a lap goes on the
  // board only once its replay has held up (a car nobody has a time in yet counts too)
  wouldLead(l) {
    const b = this.board(), part = l.track === TRACK ? b : b[l.track];
    const beats = (list) => { const r = list.find((x) => x.car === l.car); return !r || l.ms < r.ms; };
    return beats(part.allTime) || (l.day === b.day && beats(part.today)) || this.inTopTen(l);
  }
  // ... or one of its car's ten best on that track (Martin 26 Nov: "start checking just in case top ten times per
  // car", for a board that may one day show ten a car): fewer than TOP_N laps on the board are faster, or it is
  // the driver's own best in that car and fewer than TOP_N other drivers have a faster one
  inTopTen(l) {
    const faster = this.sql.exec('SELECT COUNT(*) AS n FROM (SELECT 1 FROM laps WHERE track = ? AND car = ? AND hold IS NULL AND ms < ? LIMIT ?)', l.track, l.car, l.ms, TOP_N).one().n;
    if (faster < TOP_N) return true;
    const own = this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL AND name = ? COLLATE NOCASE', l.track, l.car, l.name).one().m;
    if (own != null && own <= l.ms) return false;
    const others = this.sql.exec('SELECT COUNT(DISTINCT name COLLATE NOCASE) AS n FROM laps WHERE track = ? AND car = ? AND hold IS NULL AND ms < ? AND name <> ? COLLATE NOCASE', l.track, l.car, l.ms, l.name).one().n;
    return others < TOP_N;
  }
  // a lap that has just been stored
  addToBoard(l) {
    const day = this.board().day, b = l.track === TRACK ? this.cache : this.cache[l.track];
    const faster = (list, same) => {
      const i = list.findIndex(same);
      if (i < 0) list.push(null);
      else if (list[i].ms <= l.ms) return null;
      return i < 0 ? list.length - 1 : i;
    };
    b.laps++;
    const row = { car: l.car, name: l.name, ms: l.ms, at: l.at, inp: l.inp, ty: l.ty, ...(l.pen ? { pen: l.pen } : {}) };
    b.recent.push(row);
    const k = l.inp || 'kb';
    if (!b.inputs.includes(k)) b.inputs.push(k);
    b.recent.sort((x, y) => (x.at < y.at ? 1 : x.at > y.at ? -1 : 0));
    b.recent.length = Math.min(b.recent.length, 20);
    let i = faster(b.allTime, (r) => r.car === l.car);
    if (i !== null) b.allTime[i] = row;
    if (l.day === day) { i = faster(b.today, (r) => r.car === l.car); if (i !== null) b.today[i] = row; }
    if (l.splits && l.cp) {
      i = faster(b.refs ||= [], (r) => r.car === l.car && r.cp === l.cp);
      if (i !== null) b.refs[i] = { car: l.car, cp: l.cp, name: l.name, ms: l.ms, splits: l.splits };
    }
    if (this.tops) { newDay(this.tops, day); addTop(this.tops, l); }
    if (this.lapSum) addSum(this.lapSum, l);
  }

  // The five best drivers per car on each circuit, of all time and of today (Martin 26 Nov 2026; worker/tops.js):
  // made from the laps on the board once, then each new one is added (addToBoard). The board's own lists stay one
  // lap a car, as every page is sent them on every new lap; these are asked for when LAP TIMES is open.
  topsNow() {
    const day = this.board().day;              // (moves the board on past midnight first)
    if (!this.tops) this.readBoardLaps(day);
    newDay(this.tops, day);
    return this.tops;
  }
  // every lap on the board read once, for whichever of the two is not made yet
  readBoardLaps(day) {
    const rows = this.sql.exec('SELECT track, car, name, ms, at, day, inp, ty, pen FROM laps WHERE hold IS NULL').toArray();
    if (!this.tops) this.tops = makeTops(rows, day);
    if (!this.lapSum) this.lapSum = makeSum(rows);
  }
  // The laps on the boards in a few numbers (worker/lapsum.js), for /stats: the stats object asks by RPC at most once a
  // minute, and the answer is kept a minute here too.
  lapSummary() {
    const day = this.board().day;
    if (!this.lapSum) this.readBoardLaps(day);
    if (!this.lapSumView || Date.now() - this.lapSumView.at > 60000) {
      const v = sumView(this.lapSum);
      // (Tallinn: the TV tower terrace's board too, each name's best lap there, under 'tower')
      if (this.city === 'tallinn') {
        const rows = this.sql.exec('SELECT car, name, ms, at, inp FROM towerlaps WHERE hold IS NULL').toArray().map((r) => ({ ...r, track: 'tower' }));
        if (rows.length) Object.assign(v, sumView(makeSum(rows)));
      }
      this.lapSumView = { at: Date.now(), v };
    }
    return this.lapSumView.v;
  }

  // ---- Replays (Martin 2026-11-24): the record lap of each car, as movement (src/race/replay.js). A browser sends
  // one only for a lap of its own that the board has as the car's record: the lap must be stored under the same
  // ticket, car and time, still be the car's best, and its samples must hold up: as many as the time takes, the
  // car never faster than 430 km/h between two, from the start line through every checkpoint in order to the
  // finish. A forger now has to make up a whole drive, not one number; and a record can be watched.
  // Since 25 Nov 2026 (security review: a lap of 61 s posted by hand would have topped the board) a lap that would be
  // its car's best of all time or of today is held off the board until this replay of it has held up; the lap answer
  // lists such laps under `hold`, and the page sends their replays at once.
  // Since 26 Nov 2026 (two Audi 200 records driven with the car's figures changed in the browser) the drive is also
  // held against the car: no more pull, grip or braking than the game's own physics gives it (src/race/plausible.js).

  // ---- Laps timed by the server (26 Nov 2026). The lap time is the page's own, by the game's clock, and the game
  // runs slower than real time when frames take over 50 ms: a page held under 20 frames a second drove its laps in
  // slow motion. So the page says, as it happens, when its lap timer starts and when a lap is finished (over its
  // connection, 'lm'; by POST /api/mark when it has none), and the server keeps how long that took by its own
  // clock. A lap that would be a car's best counts only if the two agree (lapClock). A drive that was not driven
  // but made up or copied has to be played out in real time for this, too.
  // (id: the connection the mark came over, none for a request; who: whose it is, { car, hc, name })
  lapMark(sid, e, ms, now = Date.now(), id = null, at = null, re = false, who = null) {
    if (!sid) return;
    if (e === 's') {
      // (at: when the lap started, by the server's clock as the page reckons it from its clock questions. A mark held
      // up on its way, by a stalled line or the server starting again after a deploy, is taken from then: 2 Dec 2026,
      // Kompott's velodrome record of 15.620 was refused as 13.787 by the server's clock, its start mark 1.8 s late.
      // Only ever earlier than now: an earlier start makes the lap longer by the server's clock, never shorter, so a
      // page cannot gain by it.)
      let t0 = now;
      if (Number.isFinite(at) && at < now && at >= now - (re ? START_RE : START_LATE)) t0 = Math.round(at);
      if (re) {
        // the page tells again, once its connection is back, of the lap it is on (2 Dec 2026: a deploy drops every
        // connection, and a start sent just then was lost: "clock: no marks"). The start the server has, if it is
        // this lap's, stays, taken back to the page's moment if that is earlier; else (none, or an older lap's,
        // given up since) this is the lap's start.
        const mk = this.sql.exec('SELECT t0 FROM lapmarks WHERE sid = ?', sid).toArray()[0];
        if (mk && Math.abs(mk.t0 - t0) < RE_SAME) {
          if (t0 < mk.t0) { this.sql.exec('UPDATE lapmarks SET t0 = ? WHERE sid = ?', t0, sid); this.trailFrom(sid, mk.t0, t0); }
          return;
        }
        this.sql.exec('INSERT INTO lapmarks (sid, t0) VALUES (?, ?) ON CONFLICT (sid) DO UPDATE SET p0 = NULL, t0 = excluded.t0, pts = NULL', sid, t0);
        this.trails.set(sid, { t0, id, last: 0, pts: [], prev: null, kept: 0 });
        const pe = id && this.poses.get(id);
        if (pe) pe.sid = sid;
        return;
      }
      // (p0: the lap before's start, while its finish has not come: see below)
      this.sql.exec('INSERT INTO lapmarks (sid, t0) VALUES (?, ?) ON CONFLICT (sid) DO UPDATE SET p0 = lapmarks.t0, t0 = excluded.t0, pts = NULL', sid, t0);
      const prev = this.trails.get(sid) || null;
      if (prev) prev.prev = null;                  // (one lap back only)
      this.trails.set(sid, { t0, id, last: 0, pts: [], prev, kept: 0 });
      const pe = id && this.poses.get(id);
      if (pe) pe.sid = sid;
      return;
    }
    if (e !== 'f') return;
    const mk = this.sql.exec('SELECT t0, p0, pts FROM lapmarks WHERE sid = ?', sid).toArray()[0];
    if (!mk?.t0) { this.trails.delete(sid); return; }
    let t0 = mk.t0, tr = this.trails.get(sid);
    // (the server started again during the lap, and its places since are not in memory: those kept, below)
    if (!tr || tr.t0 !== t0) tr = this.trailOf(mk);
    if (now - t0 < MARK_MIN && mk.p0) {
      // A finish that came just after the next lap's start: the two overtook each other on the way (two requests
      // sent in the same frame by a page with no connection, during a deploy or a lost line). It is the finish of
      // the lap before, and the lap just started keeps its start (2 Dec 2026: before, this finish took the new start
      // away, and the next lap, a velodrome's flying lap above all, had no marks: "clock: no marks").
      t0 = mk.p0;
      this.sql.exec('UPDATE lapmarks SET p0 = NULL WHERE sid = ?', sid);
      if (tr) { const prev = tr.prev; tr.prev = null; tr = prev; }
    } else {
      this.trails.delete(sid);
      this.sql.exec('DELETE FROM lapmarks WHERE sid = ?', sid);
    }
    ms = Math.round(Number(ms));
    if (!(ms >= MARK_MIN && ms <= 3600000)) return;
    this.sql.exec('INSERT INTO lapseen (sid, ms, took, at, car, name, pace, trail, fl, yaws) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', sid, ms, now - t0, now, who?.hc ? null : who?.car || null, who?.name || null, tr?.t0 === t0 && tr.pace?.length ? JSON.stringify(tr.pace) : null, tr?.t0 === t0 && tr.pts.length ? JSON.stringify(tr.pts) : null, tr?.t0 === t0 && tr.fl ? tr.fl : null, tr?.t0 === t0 && tr.ys?.length ? JSON.stringify(tr.ys) : null);
    if (now - this.seenClean > 3600000) {
      this.seenClean = now;
      this.sql.exec('DELETE FROM lapseen WHERE at < ?', now - 3 * DAY); this.sql.exec('DELETE FROM lapmarks WHERE t0 < ?', now - DAY); this.sql.exec('DELETE FROM margins WHERE at < ?', now - 3 * DAY);
      for (const [k, v] of this.trails) if (v.t0 < now - 3600000) this.trails.delete(k);
      this.trailAsked.clear();
    }
  }
  // the lap on now is given up (another car: the 'car' message): its start and its places go
  lapVoid(sid) {
    if (!sid) return;
    this.trails.delete(sid);
    this.sql.exec('DELETE FROM lapmarks WHERE sid = ?', sid);
  }
  // a lap's places as kept in lapmarks (the server started again during the lap: the trail in memory was lost)
  trailOf(mk) {
    let pts = [];
    try { pts = JSON.parse(mk.pts || '[]'); } catch { /* none */ }
    return { t0: mk.t0, id: null, last: 0, pts: Array.isArray(pts) ? pts : [], prev: null, kept: Array.isArray(pts) ? pts.length : 0 };
  }
  // a lap's start taken back from t0 to t1: its places so far are that much later into the lap
  trailFrom(sid, t0, t1) {
    const tr = this.trails.get(sid), d = Math.round((t0 - t1) / 100);
    if (!tr || tr.t0 !== t0) return;
    tr.t0 = t1;
    for (let i = 0; i < tr.pts.length; i += 3) tr.pts[i] += d;
    if (tr.ys) for (let i = 0; i < tr.ys.length; i += 4) tr.ys[i] += d;
    if (tr.kept) this.sql.exec('UPDATE lapmarks SET pts = ? WHERE sid = ?', JSON.stringify(tr.pts), sid);
  }
  // A Rocket told the others of a kickflip (the 'jmp' message) while its lap or stage run was on. The game allows
  // none then (src/main.js flipOff, and no BOOST either: "no flip when hotlap has started", Martin 26 Nov 2026), so the page is a changed
  // one: the lap is marked, and cannot become a record (lapClock). A flight begun before the start line is told
  // before the lap's start mark and is not counted; the game starts no lap while the car is in the air.
  lapFlight(sid, id) {
    const tr = sid && this.trails.get(sid);
    if (tr && (!tr.id || !id || tr.id === id)) tr.fl = (tr.fl || 0) + 1;
  }
  // Where a car on a lap is, as its positions come in (pose) or by a request from a page with no connection: one
  // place every LIVE_MS is kept from the lap's start mark to its finish, and goes into lapseen with the lap. After a
  // restart of the server the lap's start is found again in lapmarks, and the places go on from there.
  // (stamp, lost: when the page took that position by its own clock, and what its game has lost to long frames, both ms within the minute)
  // (yaw: the car's heading with a position; in Rapla one about every SEEN_MS is kept as well, for the drift scores:
  // worker/driftcheck.js. In memory only: a lap the server started again during has few, and its score is not kept.)
  lapPlace(sid, x, z, now = Date.now(), id = null, yaw = null, stamp = NaN, lost = NaN) {
    let tr = this.trails.get(sid);
    if (!tr) {
      if (this.trailAsked.has(sid)) return;
      this.trailAsked.add(sid);
      const mk = this.sql.exec('SELECT t0, pts FROM lapmarks WHERE sid = ?', sid).toArray()[0];
      if (!mk?.t0) return;
      this.trails.set(sid, tr = { ...this.trailOf(mk), id });
    }
    // (a second window of the same browser has the same ticket: only the connection the lap was started over counts)
    if (tr.id && id && tr.id !== id) return;
    paceOf(tr, stamp, lost);
    if ((this.drift || LINE_ROOMS.has(this.city)) && Number.isFinite(yaw) && Number.isFinite(x) && Number.isFinite(z) && now - (tr.lastY || 0) >= SEEN_MS && (tr.ys ||= []).length < 4 * SEEN_MAX) {
      tr.lastY = now;
      tr.ys.push(Math.round((now - tr.t0) / 100), Math.round(x * 10), Math.round(z * 10), Math.round(yaw * 1000));
      (tr.pace ||= []).push(tr.net == null ? null : Math.round(tr.net));
    }
    if (now - tr.last < LIVE_MS || tr.pts.length >= 3 * LIVE_MAX || !Number.isFinite(x) || !Number.isFinite(z)) return;
    tr.last = now;
    tr.pts.push(Math.round((now - tr.t0) / 100), Math.round(x), Math.round(z));
    // (kept in storage every LIVE_KEEP places too: a deploy starts the server again, and a lap's places in memory were
    // lost with it, so a lap finished just after one was refused, "the car was not seen driving the lap", 2 Dec 2026.
    // One small write a lapping car every 10 s.)
    if (tr.pts.length / 3 - tr.kept / 3 >= LIVE_KEEP) {
      tr.kept = tr.pts.length;
      this.sql.exec('UPDATE lapmarks SET pts = ? WHERE sid = ? AND t0 = ?', JSON.stringify(tr.pts), sid, tr.t0);
    }
  }
  // what is wrong with a lap's time by the server's clock ('' for nothing)
  // (drive: the lap's replay { xs, zs }, held against where the car was seen while it was driven: livecheck.js. A
  // lap the car was not seen on at all is from a page that does not send its places when alone, until those are
  // gone: cutover.js)
  // (line: { car, pen, penSeen } in a room of LINE_ROOMS, whose laps are held to the line their car was seen on: seenline.js)
  lapClock(sid, ms, drive = null, line = null) {
    const rows = this.sql.exec('SELECT took, trail, fl, yaws, car, pace FROM lapseen WHERE sid = ? AND ms = ?', sid, ms).toArray();
    const fit = rows.filter((r) => r.took >= ms - CLOCK_UNDER && r.took <= ms + CLOCK_OVER);
    if (fit.length && fit.every((r) => r.fl)) return `flight: ${fit[0].fl} kickflip${fit[0].fl > 1 ? 's' : ''} told of during the lap`;
    if (!fit.length) {
      if (rows.length) return `clock: took ${rows[0].took} ms by the server's clock`;
      // (no marks: a page from before they were sent, until those are gone: cutover.js)
      return Date.now() < OLD_PAGES_UNTIL ? '' : 'clock: no marks';
    }
    if (!drive) return '';
    let why = '';
    for (const r of fit) {
      let pts = [];
      try { pts = JSON.parse(r.trail || '[]'); } catch { /* none */ }
      const c = liveCheck(pts, drive.xs, drive.zs, r.took);
      if (c.n < LIVE_MIN) { if (Date.now() < LIVE_FROM) return ''; why ||= 'live: the car was not seen driving the lap'; continue; }
      this.margin('live', c.miss / c.n);
      if (liveOk(c)) {
        const off = !line ? '' : r.car && r.car !== line.car ? `line: driven in ${r.car}` : heldToLine(r, drive, line.penSeen, line.pen);
        if (!off) return '';
        why = off;
        continue;
      }
      why = `live: ${c.miss} of the ${c.n} places the car was seen at during the lap are not on its drive`;
    }
    return why;
  }

  // what a lap of this room is held to its seen line by (seenline.js), none outside LINE_ROOMS: its car, the penalty seconds in its time, and
  // those that places seen earn by the track's own limits
  checkOf(track) { return track === SPEED_TRACK ? SPEED_CHECK : this.rxCheck; }
  lineOf(car, track, pen) {
    if (!LINE_ROOMS.has(this.city) || !CARS[car] || (track !== TRACK && !isCourse(track))) return null;
    const dims = dimsOf(CARS[car]);
    return { car, pen, penSeen: (xs, zs, yaws) => (isCourse(track) ? this.checkOf(track).rxPen(xs, zs, yaws, dims) : (this.raplaLimits ||= (this.city === 'helsinki' ? thunderLimits : this.city === 'riga' ? bikLimits : ahvLimits)(this.course.LAP)).penIn(xs, zs, yaws, dims, 0.4)) };
  }

  // How near play comes to each of the server's limits (Martin 26 Nov 2026: "check other such places as well to make
  // sure nothing is dropped on the other side too heavily"): one figure for each thing judged, kept three days.
  // k: 'fin' the ms a racer's own finish time was before the server saw the car over the line (leeway SEEN_EARLY),
  // 'gaps' the gaps in a racer's positions that the lap was found again after (MAX_SKIPS), 'rcar' / 'car' the most
  // seconds a race lap / a record's drive was over one of its car's limits (OVER_MAX), 'gas' the share of a tank a
  // drive in a car with thrusters used over what the tank held (GAS_OVER), 'live' the share of the
  // places a car was seen at during a lap that were not on its drive (LIVE_MISS). The lap clock's own figures
  // are in lapseen already. Read by GET /api/margins and the nightly look at the boards (tools/board-audit.mjs).
  margin(k, v, now = Date.now()) {
    if (Number.isFinite(v)) this.sql.exec('INSERT INTO margins (k, v, at) VALUES (?, ?, ?)', k, v, now);
  }
  margins(now = Date.now()) {
    if (this.marginsOut && now - this.marginsOut.at < 60000) return this.marginsOut;
    const since = now - 3 * DAY;
    // n, the least and the most, the middle and the 1st and 99th of a hundred, and how many lie outside lo..hi
    const sum = (vs, lo, hi) => {
      vs.sort((a, b) => a - b);
      const n = vs.length, q = (f) => (n ? Math.round(vs[Math.min(n - 1, Math.floor(f * n))] * 100) / 100 : null);
      return { n, min: q(0), p1: q(0.01), p50: q(0.5), p99: q(0.99), max: n ? Math.round(vs[n - 1] * 100) / 100 : null, lo, hi, out: vs.filter((v) => v < lo || v > hi).length };
    };
    const kinds = { clock: sum(this.sql.exec('SELECT took - ms AS v FROM lapseen WHERE at >= ?', since).toArray().map((r) => r.v), -CLOCK_UNDER, CLOCK_OVER) };
    const by = {};
    for (const r of this.sql.exec('SELECT k, v FROM margins WHERE at >= ?', since).toArray()) (by[r.k] ||= []).push(r.v);
    const LIM = { fin: [-1e9, SEEN_EARLY], gaps: [0, MAX_SKIPS], rcar: [0, OVER_MAX], car: [0, OVER_MAX], live: [0, LIVE_MISS], gas: [0, GAS_OVER] };
    for (const k of Object.keys(LIM)) kinds[k] = sum(by[k] || [], ...LIM[k]);
    return (this.marginsOut = { at: now, since, kinds });
  }

  // What a car can do, measured on the game's physics the first time a replay of it comes (kept while this object
  // is awake). In slices of 150 steps with the event loop let in between: all at once it is 0.1 to 0.3 s in which
  // nobody's positions would go out.
  carLimit(car) {
    let p = this.limits.get(car);
    if (!p) {
      p = (async () => {
        const it = carLimitsSteps(CARS[car], 150);
        for (;;) {
          const r = it.next();
          if (r.done) return r.value;
          await new Promise((go) => setTimeout(go, 0));
        }
      })();
      p.then((lim) => this.limitNow.set(car, lim), () => this.limits.delete(car));
      this.limits.set(car, p);
    }
    return p;
  }

  // ---- Lap lines (src/race/laplines.js): POST /api/line { k: the lap's ticket, car, ms: its board time, z: its drive
  // packed as a replay }. Only for a lap the server has from that ticket, on the board, at most 5 % slower than its
  // car's best (20 % for a while, no Rocket: laplines.js lineWorth); one drive a lap. 410 once LINES_MAX are kept (the page then sends no more).
  linesKept() { return (this.lineN ??= this.sql.exec('SELECT COUNT(*) AS n FROM lap_lines WHERE track IS NULL').one().n); }
  // a drive's car: any of the game's cars; in Pärnu the hidden ones too (Martin's own test laps in the cars not shown yet,
  // ?off=100: 6 Dec 2026, "I am driving the new cars in audru ... do they log the tire data right?"). Drives are nameless
  // and only feed the painted racing line, never a board. Rapla's kart track the same (13 Dec 2026, laplines.js lineStealth)
  lineCar(s) { return lineStealth(this.city) && typeof s === 'string' && Object.hasOwn(CARS, s) ? s : cleanCar(s, this.city); }
  async takeLine(req, ip) {
    const text = await req.text();
    if (text.length > 300000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    if (b?.track === 'velo' || isCourse(b?.track)) return this.takeVelo(b, ip);
    if (this.linesKept() >= LINES_MAX) return json({ error: 'enough' }, 410);
    if (b?.track === 'raadi') return json({ error: 'gone' }, 410);   // (a page from before 26 Nov 19:20: its Raadi logging stops)
    if (this.city !== 'tartu' && !lineAll(this.city)) return json({ error: 'gone' }, 410);   // (Pirita-Kose's logging over, 2 Dec 2026: an older page stops)
    if (b?.part !== undefined) return this.takePart(b, ip);
    if (this.over(`ln|${ip}`, lineHour(this.city), 3600000)) return json({ error: 'too many requests' }, 429);   // (20 an hour; 120 of Rapla's short laps)
    const car = this.lineCar(b?.car), ms = Math.round(Number(b?.ms)), tk = await this.readTicket(b?.k);
    if (!car || !tk || !(ms >= this.lapMin && ms <= 900000) || typeof b?.z !== 'string' || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    const lap = this.sql.exec('SELECT id, pen, hold FROM laps WHERE sid = ? AND car = ? AND ms = ? AND track = ? LIMIT 1', tk.sid, car, ms, LINE_TRACK).toArray()[0];
    // (the drive is the lap's clock: its board time less its penalty seconds, the server's lap's or, for a lap the server
    // does not have, the page's own: Audru's corner cuts, src/race/audrucuts.js)
    const pen = lap ? lap.pen || 0 : Math.max(0, Math.min(600, Math.round(Number(b?.pen)) || 0));
    // (Tallinn, Martin 28 Nov 2026: "log all the time as my test runs only currently": every lap's drive, kept or not)
    const all = lineAll(this.city);                             // (and Pärnu's Audru circuit since 5 Dec 2026)
    if (lap?.hold === 2 || (!lap && !all)) return json({ error: 'no such lap' }, 400);
    const best = this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL', LINE_TRACK, car).one().m;
    if (!all && !lineWorth(ms, Math.min(best ?? ms, ms), car)) return json({ error: 'not fast enough' }, 400);
    if (lap && this.sql.exec('SELECT 1 FROM lap_lines WHERE lap = ?', lap.id).toArray().length) return json({ ok: true });
    // (the drive's own head: a replay of this lap's length, "1,21,<ms>,<n>")
    let bytes, n;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      const head = (await gunzip(bytes, 1500000)).slice(0, 40).split(',').map(Number);
      n = head[3];
      if (head[0] !== 1 || head[1] !== 21 || Math.abs(head[2] - (ms - pen * 1000)) > 1000 || !(n >= 100 && n <= 9001)) throw new Error('head');
    } catch { return json({ error: 'invalid' }, 400); }
    this.sql.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), lap ? lap.id : -(this.partAt = Math.max(Date.now(), (this.partAt || 0) + 1)), car, ms, Math.min(best ?? ms, ms), n, bytes);   // (lap below 0: a lap the server did not keep, by when its drive came)
    this.lineN++;
    return json({ ok: true });
  }
  // A Pirita-Kose lap given up (src/race/laplines.js PART_S, Martin 1 Dec 2026): { k, car, ms: how long it ran, part:
  // why it ended, z }. Tallinn only, a ticket of this room, at least PART_S seconds, PART_HOUR an hour from an address.
  // (The Audru circuit's since 5 Dec, and Rapla's kart track's since 13 Dec: from 5 s there, 120 an hour, laplines.js partS, partHour.)
  async takePart(b, ip) {
    if (!lineAll(this.city)) return json({ error: 'gone' }, 410);
    if (this.over(`lp|${ip}`, partHour(this.city), 3600000)) return json({ error: 'too many requests' }, 429);
    const car = this.lineCar(b?.car), ms = Math.round(Number(b?.ms)), tk = await this.readTicket(b?.k);
    if (!car || !tk || !PART_KINDS.includes(b.part) || !(ms >= partS(this.city) * 1000 - 200 && ms <= 900000) || typeof b?.z !== 'string' || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    let bytes, n;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      const head = (await gunzip(bytes, 1500000)).slice(0, 40).split(',').map(Number);
      n = head[3];
      if (head[0] !== 1 || head[1] !== 21 || Math.abs(head[2] - ms) > 1000 || !(n >= partS(this.city) * 10 - 2 && n <= 9001)) throw new Error('head');
    } catch { return json({ error: 'invalid' }, 400); }
    const best = this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL', LINE_TRACK, car).one().m;
    // (lap below 0 as a finished lap the server did not keep, by when it came; one apart from another that came the same moment)
    this.partAt = Math.max(Date.now(), (this.partAt || 0) + 1);
    this.sql.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data, part) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), -this.partAt, car, ms, best ?? 0, n, bytes, b.part);
    this.lineN++;
    return json({ ok: true });
  }
  // A velodrome lap's drive (src/race/laplines.js LINE_VELO, Martin 5 Dec 2026): { k, track: 'velo', car, ms, pen, z }
  // for a lap finished (ms: its board time, penalty seconds in; the drive is the lap's clock, ms - pen), or { k, track,
  // car, ms: how long it ran, part: why it ended, z } for one given up after VELO_PART_S seconds. Tallinn only, a ticket of
  // this room, VELO_HOUR an hour from an address, VELO_MAX kept; nameless, lap below 0 by when it came.
  // The Audru rallycross's the same (LINE_RX, Martin 7 Dec 2026), track 'rx', Pärnu only, hidden cars too (lineCar).
  // And the Biķernieki speedway's (LINE_SPEED, Martin 30 Dec 2026), track 'speed', Riga only.
  async takeVelo(b, ip) {
    const rx = isCourse(b.track), T = b.track === SPEED_TRACK ? { city: 'riga', on: LINE_SPEED, max: SPEED_MAX, hour: SPEED_HOUR, partS: RX_PART_S, min: SPEED_LAP_MIN, k: 'ls' } : rx ? { city: RX_ROOMS.has(this.city) ? this.city : 'parnu', on: LINE_RX, max: RX_MAX, hour: RX_HOUR, partS: RX_PART_S, min: this.city === 'parnu' ? RX_MIN : this.rxMin, k: 'lr' } : { city: 'tallinn', on: LINE_VELO, max: VELO_MAX, hour: VELO_HOUR, partS: VELO_PART_S, min: VELO_MIN, k: 'lv' };
    if (this.city !== T.city || !T.on) return json({ error: 'gone' }, 410);
    this.trackN ||= {};
    if ((this.trackN[b.track] ??= this.sql.exec('SELECT COUNT(*) AS n FROM lap_lines WHERE track = ?', b.track).one().n) >= T.max) return json({ error: 'enough' }, 410);
    if (this.over(`${T.k}|${ip}`, T.hour, 3600000)) return json({ error: 'too many requests' }, 429);
    const part = b.part !== undefined;
    const car = rx ? this.lineCar(b?.car) : cleanCar(b?.car, this.city), ms = Math.round(Number(b?.ms)), pen = part ? 0 : Math.round(Number(b?.pen) || 0), tk = await this.readTicket(b?.k);
    const minMs = part ? T.partS * 1000 - 200 : T.min;
    if (!car || !tk || (part && !PART_KINDS.includes(b.part)) || !(pen >= 0 && pen <= 120) || !(ms >= minMs && ms <= 900000) || typeof b?.z !== 'string' || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    let bytes, n;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      const head = (await gunzip(bytes, 1500000)).slice(0, 40).split(',').map(Number);
      n = head[3];
      if (head[0] !== 1 || head[1] !== 21 || Math.abs(head[2] - (ms - pen * 1000)) > 1000 || !(n >= (part ? T.partS * 10 - 2 : 40) && n <= 9001)) throw new Error('head');
    } catch { return json({ error: 'invalid' }, 400); }
    const best = this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL', b.track, car).one().m;
    this.partAt = Math.max(Date.now(), (this.partAt || 0) + 1);
    this.sql.exec('INSERT INTO lap_lines (at, lap, car, ms, best, n, data, part, track) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), -this.partAt, car, ms, best ?? 0, n, bytes, part ? b.part : null, b.track);
    this.trackN[b.track]++;
    return json({ ok: true });
  }
  // A drag run's drive (src/race/laplines.js DRAG_HOUR): { k, car, lane, ms: how long it ran, r: its figures, z }.
  // Tartu only (the strip is there), a ticket of this room, DRAG_HOUR an hour from an address, DRAG_MAX kept.
  async takeDrag(req, ip) {
    if (this.city !== 'tartu') return json({ error: 'gone' }, 410);
    if ((this.dragN ??= this.sql.exec('SELECT COUNT(*) AS n FROM drag_lines').one().n) >= DRAG_MAX) return json({ error: 'enough' }, 410);
    if (this.over(`dl|${ip}`, DRAG_HOUR, 3600000)) return json({ error: 'too many requests' }, 429);
    const text = await req.text();
    if (text.length > 120000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const car = cleanCar(b?.car, this.city), ms = Math.round(Number(b?.ms)), tk = await this.readTicket(b?.k);
    if (!car || !tk || (b.lane !== 0 && b.lane !== 1) || !(ms >= 400 && ms <= 130000) || typeof b?.z !== 'string' || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    let bytes, n;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      const head = (await gunzip(bytes, 600000)).slice(0, 40).split(',').map(Number);
      n = head[3];
      if (head[0] !== 1 || head[1] !== 21 || Math.abs(head[2] - ms) > 1000 || !(n >= 5 && n <= 1302)) throw new Error('head');
    } catch { return json({ error: 'invalid' }, 400); }
    const r = {};
    if (b.r && typeof b.r === 'object') for (const k of ['rt', 'et', 't60', 't330', 't8', 't1000', 'v8', 'vq', 'red', 'foul', 'dnf']) { const v = b.r[k]; if (Number.isFinite(v) && Math.abs(v) < 1000) r[k] = v; }
    this.sql.exec('INSERT INTO drag_lines (at, car, lane, ms, n, r, data) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), car, b.lane, ms, n, JSON.stringify(r), bytes);
    this.dragN++;
    return json({ ok: true });
  }
  // GET /api/draglines: how many are kept (and per car); ?after=<id>&limit=<n>: the drives after that id, oldest first,
  // each { id, at, car, lane, ms, n, r, z }
  readDrag(url) {
    const total = this.sql.exec('SELECT COUNT(*) AS n FROM drag_lines').one().n;
    if (!url.searchParams.has('after')) {
      const cars = Object.fromEntries(this.sql.exec('SELECT car, COUNT(*) AS n FROM drag_lines GROUP BY car').toArray().map((r) => [r.car, r.n]));
      const last = this.sql.exec('SELECT MAX(at) AS at FROM drag_lines').one().at || null;
      return json({ track: 'drag', total, max: DRAG_MAX, cars, last });
    }
    const after = Math.max(0, Math.round(Number(url.searchParams.get('after'))) || 0), limit = Math.max(1, Math.min(100, Math.round(Number(url.searchParams.get('limit'))) || 60));
    const rows = this.sql.exec('SELECT id, at, car, lane, ms, n, r, data FROM drag_lines WHERE id > ? ORDER BY id LIMIT ?', after, limit).toArray();
    return json({ track: 'drag', total, rows: rows.map((x) => {
      const u = new Uint8Array(x.data);
      let s = '';
      for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
      let r = null;
      try { r = JSON.parse(x.r); } catch { /* none */ }
      return { id: x.id, at: x.at, car: x.car, lane: x.lane, ms: x.ms, n: x.n, r, z: btoa(s) };
    }) });
  }
  // GET /api/lines: how many drives are kept (and per car); ?after=<id>&limit=<n>: the drives after that id, oldest
  // first, each { id, at, lap, car, ms, best, n, z }
  // ?track=velo: the Pirita velodrome's drives instead (Tallinn's room, since 5 Dec 2026); ?track=rx the Audru
  // rallycross's (Pärnu's room, since 7 Dec 2026); ?track=speed the Biķernieki speedway's (Riga's room)
  readLines(url) {
    const tq = url.searchParams.get('track'), own = tq === 'velo' || isCourse(tq) ? tq : null;
    const velo = !!own, W = own ? `track = '${own}'` : 'track IS NULL', track = own || LINE_TRACK;
    const total = velo ? this.sql.exec(`SELECT COUNT(*) AS n FROM lap_lines WHERE ${W}`).one().n : this.linesKept();
    if (!url.searchParams.has('after')) {
      const cars = Object.fromEntries(this.sql.exec(`SELECT car, COUNT(*) AS n FROM lap_lines WHERE ${W} GROUP BY car`).toArray().map((r) => [r.car, r.n]));
      const last = this.sql.exec(`SELECT MAX(at) AS at FROM lap_lines WHERE ${W}`).one().at || null;
      return json({ track, total, max: own === SPEED_TRACK ? SPEED_MAX : own === 'rx' ? RX_MAX : velo ? VELO_MAX : LINES_MAX, cars, last });
    }
    const after = Math.max(0, Math.round(Number(url.searchParams.get('after'))) || 0), limit = Math.max(1, Math.min(60, Math.round(Number(url.searchParams.get('limit'))) || 40));
    const rows = this.sql.exec(`SELECT id, at, lap, car, ms, best, n, data, part FROM lap_lines WHERE id > ? AND ${W} ORDER BY id LIMIT ?`, after, limit).toArray();
    return json({ track, total, rows: rows.map((r) => {
      const u = new Uint8Array(r.data);
      let s = '';
      for (let i = 0; i < u.length; i += 0x8000) s += String.fromCharCode.apply(null, u.subarray(i, i + 0x8000));
      return { id: r.id, at: r.at, lap: r.lap, car: r.car, ms: r.ms, best: r.best, n: r.n, ...(r.part ? { part: r.part } : {}), z: btoa(s) };
    }) });
  }

  // ---- The room's outright records, one a track over all cars (Martin 1 Dec 2026: a new record set in the other city
  // is shown in the room you are in, src/recnote.js). They go out with /api/online, which the other city's pages ask
  // for every 30 s already (src/race/board.js askOnline), so they cost no request of their own: a few short lines.
  outright() {
    const b = this.board(), out = {};
    const one = (r, v) => r && { name: r.name, car: r.car, at: r.at, ...v };
    const least = (list) => (list || []).reduce((m, r) => (!m || r.ms < m.ms ? r : m), null);
    const parts = { lap: b, ...Object.fromEntries(Object.keys(STAGES).map((t) => [t, b[t]])) };
    for (const [k, part] of Object.entries(parts)) { const r = least(part?.allTime); if (r) out[k] = one(r, { ms: r.ms }); }
    const j = this.city === 'tartu' ? this.jumpTop()[0] : null;
    if (j) out.jump = one(j, { m: j.m });
    const t = this.city === 'tallinn' ? this.towerTop()[0] : null;
    if (t) out.tower = one(t, { ms: t.ms });
    // (and Rapla's KART drift record, the drift board's top score: Martin 19 Dec 2026, "does rapla lap and drift record
    // broadcast work to other citys")
    const d = this.drift ? this.driftTop()[0] : null;
    if (d) out.drift = one(d, { pts: d.pts });
    // (and the last online race's winner, no record but told the same way: Martin 29 Dec 2026. Not the drag strips':
    // "less perhaps drag results")
    const w = this.race.won();
    if (w) out.race = w;
    return out;
  }

  // ---- The ERM jump board (src/world/ermjump.js, src/world/ermroof.js): each name's longest jump, the top JUMP_TOP
  jumpTop() {
    return (this.jtop ??= this.sql.exec('SELECT id, name, car, cm, at, inp, lx, lz, bn FROM jumps WHERE hold IS NULL ORDER BY cm DESC, id LIMIT ?', JUMP_TOP).toArray()
      .map((r) => ({ id: r.id, name: r.name, car: r.car, m: r.cm / 100, at: r.at, ...(r.inp ? { inp: r.inp } : {}), ...(r.lx !== null && Math.abs(r.lx) < 1e6 ? { lx: r.lx, lz: r.lz } : {}), ...(r.bn ? { bn: r.bn } : {}) })));
  }
  // a jump's replay as places: [xs, zs, ys, fl] (fl: the flags, each sample's), or a reason it is not one
  static jumpTrack(a) {
    const [v, f, , n] = a;
    if (v !== 1 || f !== 21 || !Number.isInteger(n) || n < 2 || n > JUMP_SAMPLES || a.length !== 4 + n * f || !a.every(Number.isInteger)) return null;
    const xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n), fl = new Int32Array(n);
    let x = 0, z = 0, y = 0, g = 0;
    for (let i = 0; i < n; i++) { x += a[4 + i * f] / 100; z += a[4 + i * f + 1] / 100; y += a[4 + i * f + 2] / 100; g += a[4 + i * f + 20]; xs[i] = x; zs[i] = z; ys[i] = y; fl[i] = g; }
    return [xs, zs, ys, fl];
  }
  // the board's jumps from before their spot was sent: where they came down, worked out once from their replays
  async jumpSpots() {
    await this.jumpReadmit();
    const rows = this.sql.exec('SELECT id, air, data FROM jumps WHERE hold IS NULL AND lx IS NULL ORDER BY cm DESC, id LIMIT ?', JUMP_TOP).toArray();
    if (!rows.length) return;
    for (const r of rows) {
      let at = null;
      try {
        const tr = Lobby.jumpTrack((await gunzip(new Uint8Array(r.data), 200000)).split(',').map(Number));
        if (tr) at = jumpSpotGuess(tr[0], tr[1], tr[2], r.air / 1000);
      } catch { /* not readable */ }
      this.sql.exec('UPDATE jumps SET lx = ?, lz = ? WHERE id = ?', at ? Math.round(at[0] * 10) / 10 : 1e9, at ? Math.round(at[1] * 10) / 10 : 1e9, r.id);
    }
    this.jtop = null;
  }
  // One-off (20 Dec 2026, Zuzapuza's 2370.6 m "did not record"): a Rocket thrown up by the bank west of Raadi rose 323 m
  // over its take-off where RISE_BOUNCE allowed 300 (pedepie's 1473.2 m that morning 303). The refused jumps kept with
  // their replays that were refused 'rise' are held to the rules again, and each that passes now goes on the board as
  // it would have when it was sent (a name's longest only).
  async jumpReadmit() {
    if (this.meta('readmit-jump-rise')) return;
    this.setMeta('readmit-jump-rise', '1');
    let put = 0;
    for (const r of this.sql.exec("SELECT id, at, name, car, cm, meta, data FROM jump_refused WHERE why = 'rise' ORDER BY id").toArray()) {
      try {
        const spec = CARS[r.car], b = JSON.parse(r.meta), bytes = new Uint8Array(r.data);
        if (!spec || badName(r.name)) continue;
        const tr = Lobby.jumpTrack((await gunzip(bytes, 200000)).split(',').map(Number));
        if (!tr) continue;
        const [xs, zs, ys] = tr;
        if (jumpRefused({ m: b.m, air: b.air, drop: b.drop, top: jumpTopSpeed(spec), i0: b.i0, i1: b.i1, lx: b.lx, lz: b.lz, bn: b.bn }, xs, zs, ys, !!spec.thrusters)) continue;
        const had = this.sql.exec('SELECT MAX(cm) AS cm FROM jumps WHERE name = ? COLLATE NOCASE AND hold IS NULL', r.name).one().cm;
        if (had != null && had >= r.cm) continue;
        const spot = b.lx != null ? [b.lx, b.lz] : jumpSpotGuess(xs, zs, ys, b.air);
        this.sql.exec('INSERT INTO jumps (name, car, cm, air, dr, at, sid, ip, inp, data, lx, lz, bn) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', r.name, r.car, r.cm, Math.round(b.air * 1000), Math.round(b.drop * 100), r.at, null, null,
          typeof b.inp === 'string' && /^[a-z]{1,12}$/.test(b.inp) ? b.inp : null, bytes, spot ? Math.round(spot[0] * 10) / 10 : 1e9, spot ? Math.round(spot[1] * 10) / 10 : 1e9, b.bn || null);
        this.sql.exec('DELETE FROM jumps WHERE name = ? COLLATE NOCASE AND cm < ? AND hold IS NULL', r.name, r.cm);
        put++;
      } catch { /* not readable */ }
    }
    if (!put) return;
    this.jtop = null;
    this.broadcast({ t: 'jb', top: this.jumpTop() });
  }
  // POST /api/jump { k, name, car, m, air, drop, i0, i1, inp?, z }: z the jump's replay packed as a lap's (gzipped,
  // base64), held against the roof and the figures (jumpRefused); a name's jump is kept only when it is that name's
  // longest. A car with thrusters is on it (Martin 1 Dec 2026, "enable tesla here"), its BOOST and FLIP in the air too since 2 Dec.
  async takeJump(req, ip) {
    if (this.over(`j|${ip}`, 12, 60000)) return json({ error: 'too many requests' }, 429);
    const text = await req.text();
    if (text.length > 60000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const name = cleanName(b?.name), car = cleanCar(b?.car, this.city), tk = await this.readTicket(b?.k);
    const m = Number(b?.m), air = Number(b?.air), drop = Number(b?.drop), bn = b?.bn == null ? 0 : Number(b.bn);
    if (!name || !car || !tk || typeof b?.z !== 'string' || b.z.length > 40000 || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    let bytes, a;
    const refuse = (why, n = 0) => {
      this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), JUMP_TRACK, car, Math.round(m * 100) || 0, name, `jump: ${why}`, n);
      this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
      if (bytes?.length) {
        const meta = JSON.stringify({ m, air, drop, bn, i0: b?.i0, i1: b?.i1, lx: b?.lx ?? null, lz: b?.lz ?? null, inp: typeof b?.inp === 'string' ? b.inp.slice(0, 12) : null });
        this.sql.exec('INSERT INTO jump_refused (at, name, car, cm, why, meta, data) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), name, car, Math.round(m * 100) || 0, why, meta, bytes);
        this.sql.exec('DELETE FROM jump_refused WHERE id <= (SELECT MAX(id) FROM jump_refused) - ?', JUMP_REFUSED_KEEP);
      }
      return json({ error: `jump refused: ${why}` }, 400);
    };
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      a = (await gunzip(bytes, 200000)).split(',').map(Number);
    } catch { return json({ error: 'invalid' }, 400); }
    const tr = Lobby.jumpTrack(a);
    if (!tr) return refuse('shape', bytes.length);
    const [xs, zs, ys] = tr;
    // (a Rocket's THRUST and FLIP are taken since Martin 2 Dec 2026, "let erm jump use thrust and jump aswell"; lx, lz
    // where it came down, from pages since then)
    const lx = b?.lx == null ? null : Number(b.lx), lz = b?.lz == null ? null : Number(b.lz);
    const why = jumpRefused({ m, air, drop, top: jumpTopSpeed(CARS[car]), i0: b?.i0, i1: b?.i1, lx, lz, bn }, xs, zs, ys, !!CARS[car].thrusters);
    if (why) return refuse(why, bytes.length);
    // (a name under a racist slur: answered as kept, and not kept)
    if (badName(name)) return json({ ok: true });
    const cm = Math.round(m * 100);
    const had = this.sql.exec('SELECT MAX(cm) AS cm FROM jumps WHERE name = ? COLLATE NOCASE AND hold IS NULL', name).one().cm;
    if (had != null && had >= cm) return json({ ok: true, kept: false });
    if (this.over(`J|${ip}`, 30, 3600000)) return json({ ok: true, kept: false });
    const inp = typeof b?.inp === 'string' && /^[a-z]{1,12}$/.test(b.inp) ? b.inp : null;
    const spot = lx !== null ? [lx, lz] : jumpSpotGuess(xs, zs, ys, air);
    this.sql.exec('INSERT INTO jumps (name, car, cm, air, dr, at, sid, ip, inp, data, lx, lz, bn) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', name, car, cm, Math.round(air * 1000), Math.round(drop * 100), new Date().toISOString(), tk.sid, ip, inp, bytes,
      spot ? Math.round(spot[0] * 10) / 10 : 1e9, spot ? Math.round(spot[1] * 10) / 10 : 1e9, bn || null);
    // (one line a name: the shorter ones of that name go, and the table keeps its longest 500 names)
    this.sql.exec('DELETE FROM jumps WHERE name = ? COLLATE NOCASE AND cm < ? AND hold IS NULL', name, cm);
    this.sql.exec('DELETE FROM jumps WHERE hold IS NULL AND id NOT IN (SELECT id FROM jumps WHERE hold IS NULL ORDER BY cm DESC LIMIT 500)');
    const before = JSON.stringify(this.jtop || null);
    this.jtop = null;
    const top = this.jumpTop();
    if (JSON.stringify(top) !== before) this.broadcast({ t: 'jb', top });
    return json({ ok: true, kept: true, place: top.findIndex((r) => r.name.toLowerCase() === name.toLowerCase()) + 1 || null });
  }

  // ---- The TV tower terrace's lap board (src/world/tln/towerlap.js, towerrules.js): each name's best lap, the top TLAP_TOP
  towerTop() {
    return (this.ttop ??= this.sql.exec('SELECT id, name, car, ms, at, inp FROM towerlaps WHERE hold IS NULL ORDER BY ms, id LIMIT ?', TLAP_TOP).toArray()
      .map((r) => ({ id: r.id, name: r.name, car: r.car, ms: r.ms, at: r.at, ...(r.inp ? { inp: r.inp } : {}) })));
  }
  // POST /api/towerlap { k, name, car, ms, inp?, z }: z the lap's replay packed as a lap's (gzipped, base64), from the
  // sample before its start to the one after its finish, held against the terrace and the time (towerLapRefused); a
  // name's lap is kept only when it is that name's best. Tallinn's room only (the tower is there).
  async takeTowerLap(req, ip) {
    if (this.city !== 'tallinn') return json({ error: 'no tower here' }, 404);
    if (this.over(`tl|${ip}`, 12, 60000)) return json({ error: 'too many requests' }, 429);
    const text = await req.text();
    if (text.length > 200000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const name = cleanName(b?.name), car = cleanCar(b?.car, this.city), tk = await this.readTicket(b?.k), ms = Math.round(Number(b?.ms));
    if (!name || !car || !tk || !Number.isFinite(ms) || typeof b?.z !== 'string' || b.z.length > 150000 || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    const refuse = (why, n = 0) => {
      this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), TLAP_TRACK, car, ms || 0, name, `towerlap: ${why}`, n);
      this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
      return json({ error: `lap refused: ${why}` }, 400);
    };
    let bytes, a;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      a = (await gunzip(bytes, 800000)).split(',').map(Number);
    } catch { return json({ error: 'invalid' }, 400); }
    const [v, f, , n] = a;
    if (v !== 1 || f !== 21 || !Number.isInteger(n) || n < 2 || n > TLAP_SAMPLES || a.length !== 4 + n * f || !a.every(Number.isInteger)) return refuse('shape', bytes.length);
    const xs = new Float64Array(n), zs = new Float64Array(n), ys = new Float64Array(n);
    let x = 0, z = 0, y = 0;
    for (let i = 0; i < n; i++) { x += a[4 + i * f] / 100; z += a[4 + i * f + 1] / 100; y += a[4 + i * f + 2] / 100; xs[i] = x; zs[i] = z; ys[i] = y; }
    const why = towerLapRefused({ ms, top: CARS[car].ref?.top }, xs, zs, ys);
    if (why) return refuse(why, bytes.length);
    // (a name under a racist slur: answered as kept, and not kept)
    if (badName(name)) return json({ ok: true });
    const had = this.sql.exec('SELECT MIN(ms) AS ms FROM towerlaps WHERE name = ? COLLATE NOCASE AND hold IS NULL', name).one().ms;
    if (had != null && had <= ms) return json({ ok: true, kept: false });
    if (this.over(`TL|${ip}`, 30, 3600000)) return json({ ok: true, kept: false });
    const inp = typeof b?.inp === 'string' && /^[a-z]{1,12}$/.test(b.inp) ? b.inp : null;
    this.sql.exec('INSERT INTO towerlaps (name, car, ms, at, sid, ip, inp, data) VALUES (?, ?, ?, ?, ?, ?, ?, ?)', name, car, ms, new Date().toISOString(), tk.sid, ip, inp, bytes);
    // (one line a name: the slower ones of that name go, and the table keeps its best 500 names)
    this.sql.exec('DELETE FROM towerlaps WHERE name = ? COLLATE NOCASE AND ms > ? AND hold IS NULL', name, ms);
    this.sql.exec('DELETE FROM towerlaps WHERE hold IS NULL AND id NOT IN (SELECT id FROM towerlaps WHERE hold IS NULL ORDER BY ms LIMIT 500)');
    const before = JSON.stringify(this.ttop || null);
    this.ttop = null;
    const top = this.towerTop();
    if (JSON.stringify(top) !== before) this.broadcast({ t: 'tb', top });
    return json({ ok: true, kept: true, place: top.findIndex((r) => r.name.toLowerCase() === name.toLowerCase()) + 1 || null });
  }

  // ---- The drift board of Rapla's KART and of Vantaa's kart track (src/race/driftscore.js; Martin 14 Dec 2026: "in lap times, if you choose rapla, also show
  // ther top 20 lap drift scores with replays"): each name's best lap in each car by its drift score (one a name until
  // Martin 19 Dec 2026: "if a driver does good scores in multiple cars, then allow other car results from that player in
  // too"), the top DRIFT_TOP
  driftTop() {
    return (this.dtop ??= this.sql.exec("SELECT d.id, d.name, d.car, d.pts, d.ms, d.at, d.inp, COALESCE(d.ty, l.ty, 'road') AS ty FROM driftlaps d LEFT JOIN laps l ON l.id = d.lap WHERE d.hold IS NULL ORDER BY d.pts DESC, d.id LIMIT ?", DRIFT_TOP).toArray()
      .map((r) => ({ id: r.id, name: r.name, car: r.car, pts: r.pts, ms: r.ms, at: r.at, ty: r.ty, ...(r.inp ? { inp: r.inp } : {}) })));
  }
  // The scoring changed (DRIFT_V in driftscore.js; 14 Dec 2026, the combo): each kept lap's score is counted again
  // from its drive, once, before the board is read or added to. A lap that no longer scores DRIFT_LEAST goes.
  driftRules() {
    if (!this.drift) return null;
    return (this.drules ??= (async () => {
      if (this.meta('drift-rules') === String(DRIFT_V)) return;
      for (const r of this.sql.exec('SELECT id, car, pts, data FROM driftlaps').toArray()) {
        let pts = -1;
        try {
          const a = (await gunzip(new Uint8Array(r.data), 2000000)).split(',').map(Number), f = a[1], n = a[3], data = new Int32Array(n * f);
          for (let i = 0; i < n; i++) for (let k = 0; k < f; k++) data[i * f + k] = a[4 + i * f + k] + (i ? data[(i - 1) * f + k] : 0);
          pts = driftOf(this.drift.LAP, data, n, f, dimsOf(CARS[r.car]), holdOf(CARS[r.car]));
        } catch (err) { console.error('drift recount', r.id, err); }
        if (pts < 0 || pts === r.pts) continue;
        if (pts < DRIFT_LEAST) this.sql.exec('DELETE FROM driftlaps WHERE id = ?', r.id);
        else this.sql.exec('UPDATE driftlaps SET pts = ? WHERE id = ?', pts, r.id);
      }
      this.setMeta('drift-rules', String(DRIFT_V));
      this.dtop = null;
    })().catch((err) => { console.error('drift recount', err); this.drules = null; }));
  }
  // POST /api/drift { k, car, ms, z }: a timed lap of the kart track the server has (the ticket's, in that car, of that
  // time), and z its drive packed as a replay's. The score is not sent: it is counted here from the drive, and the
  // drive is held to what a record's replay is (checkTrace: the lap's line, gates and time; the seconds of its
  // crashes; the car's own limits; the server's clock and the places the car was seen at). A name's lap is kept
  // only when it is that name's best. Rapla's room, and Helsinki's for Vantaa's kart track (this.drift), whose lap is held to
  // its own rules as a record's is.
  async takeDrift(req, ip) {
    const D = this.drift;
    if (!D) return json({ error: 'no drift board here' }, 404);
    if (this.over(`df|${ip}`, 12, 60000)) return json({ error: 'too many requests' }, 429);
    await this.driftRules();
    const text = await req.text();
    if (text.length > 400000) return json({ error: 'too big' }, 413);
    let b;
    try { b = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const car = cleanCar(b?.car, this.city), tk = await this.readTicket(b?.k), ms = Math.round(Number(b?.ms));
    if (!car || !tk || !(ms > 0) || typeof b?.z !== 'string' || !/^H4sI[A-Za-z0-9+/]+=*$/.test(b.z)) return json({ error: 'invalid' }, 400);
    const lap = this.sql.exec('SELECT id, name, at, pen, hold, inp FROM laps WHERE sid = ? AND car = ? AND ms = ? AND track = ? LIMIT 1', tk.sid, car, ms, D.track).toArray()[0];
    if (!lap || lap.hold === 2) return json({ error: 'no such lap' }, 400);
    if (this.sql.exec('SELECT 1 FROM driftlaps WHERE lap = ? LIMIT 1', lap.id).toArray().length) return json({ ok: true, kept: true });
    const refuse = (why, n = 0, told = why) => {
      this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), 'drift', car, ms, lap.name, why, n);
      this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
      return json({ error: `drift refused: ${told}` }, 400);
    };
    let bytes, why = '', told, pts = 0;
    try {
      bytes = Uint8Array.from(atob(b.z), (c) => c.charCodeAt(0));
      const raw = await gunzip(bytes, 2000000), drive = {};
      why = checkTrace(raw, D.track, ms - (lap.pen || 0) * 1000, drive, this.gates);
      if (!why && D.track === RX_TRACK) { const v = this.rxCheck.rxCheck(drive.xs, drive.zs, lap.pen || 0, drive.yaws, dimsOf(CARS[car])); if (v) { why = `rx: ${v}`; told = 'rx'; } }
      else if (!why && (drive.crashes || 0) * CRASH_PEN > (lap.pen || 0)) { why = `crash: the drive has ${drive.crashes} of them, its time ${lap.pen || 0} s of penalty`; told = 'crash'; }
      if (!why) {
        let lim = null;
        try { lim = await this.carLimit(car); } catch (err) { console.error('car limits', car, err); }
        const j = judgeDrive(drive.xs, drive.zs, drive.ys, lim, { roll: drive.roll, noGas: true });
        if (j.why) { why = `car: ${j.why} (s over: pull ${j.pull}, grip ${j.grip}, stop ${j.stop}, top ${j.top})`; told = 'car'; }
      }
      if (!why) { const c = this.lapClock(tk.sid, ms - (lap.pen || 0) * 1000, drive); if (c) { why = c; told = c.split(':')[0]; } }
      if (!why) {
        // (the samples as whole numbers again, each the sum of its changes: what the page counted from)
        const a = raw.split(',').map(Number), f = a[1], n = a[3], data = new Int32Array(n * f);
        for (let i = 0; i < n; i++) for (let k = 0; k < f; k++) data[i * f + k] = a[4 + i * f + k] + (i ? data[(i - 1) * f + k] : 0);
        pts = driftOf(D.LAP, data, n, f, dimsOf(CARS[car]), holdOf(CARS[car]));
        // and the car turned as the server saw it turned while the lap was driven (worker/driftcheck.js): of the
        // lap's rows by the server's clock, one whose headings the drive has
        if (pts >= DRIFT_LEAST) {
          const yaws = new Float64Array(n);
          for (let i = 0; i < n; i++) yaws[i] = data[i * f + 3] / 1000;
          const drv = ms - (lap.pen || 0) * 1000;
          const rows = this.sql.exec('SELECT took, yaws FROM lapseen WHERE sid = ? AND ms = ?', tk.sid, drv).toArray().filter((r) => r.took >= drv - CLOCK_UNDER && r.took <= drv + CLOCK_OVER);
          let c = null;
          for (const r of rows) {
            let seen = [];
            try { seen = JSON.parse(r.yaws || '[]'); } catch { /* none */ }
            c = driftSeen(seen, drive.xs, drive.zs, yaws, r.took);
            if (seenOk(c)) break;
          }
          if (!c || !seenOk(c)) { why = c ? `seen: ${c.miss} of the ${c.n} headings the car was seen with during the lap are not the drive's` : 'seen: no marks'; told = 'seen'; }
        }
      }
    } catch { why = 'unreadable'; }
    if (why) return refuse(why, bytes?.length || 0, told);
    if (pts < DRIFT_LEAST) return json({ ok: true, kept: false, pts });
    const had = this.sql.exec('SELECT MAX(pts) AS p FROM driftlaps WHERE name = ? COLLATE NOCASE AND car = ? AND hold IS NULL', lap.name, car).one().p;
    if (had != null && had >= pts) return json({ ok: true, kept: false, pts });
    if (this.over(`DF|${ip}`, 40, 3600000)) return json({ ok: true, kept: false, pts });
    const ty = DRIFT_TYRES.includes(b.ty) ? b.ty : null;
    this.sql.exec('INSERT INTO driftlaps (lap, name, car, pts, ms, at, sid, ip, inp, data, ty) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', lap.id, lap.name, car, pts, ms, lap.at, tk.sid, ip, lap.inp, bytes, ty);
    // (one line a name in each car: its lower ones in that car go, and the table keeps its best 500 lines)
    this.sql.exec('DELETE FROM driftlaps WHERE name = ? COLLATE NOCASE AND car = ? AND pts < ? AND hold IS NULL', lap.name, car, pts);
    this.sql.exec('DELETE FROM driftlaps WHERE hold IS NULL AND id NOT IN (SELECT id FROM driftlaps WHERE hold IS NULL ORDER BY pts DESC, id LIMIT 500)');
    const before = JSON.stringify(this.dtop || null);
    this.dtop = null;
    const top = this.driftTop();
    if (JSON.stringify(top) !== before) this.broadcast({ t: 'db', top });
    return json({ ok: true, kept: true, pts, place: top.findIndex((r) => r.car === car && r.name.toLowerCase() === lap.name.toLowerCase()) + 1 || null });
  }

  // the ids of the laps of the TOP_DRIVES best drivers in a car on a track (each driver's best, by name as the board)
  topLaps(track, car) {
    // (SQLite gives a MIN()'s own row for the plain column beside it)
    return this.sql.exec('SELECT id, MIN(ms) AS ms FROM laps WHERE track = ? AND car = ? AND hold IS NULL GROUP BY name COLLATE NOCASE ORDER BY ms, id LIMIT ?', track, car, TOP_DRIVES).toArray().map((r) => r.id);
  }
  // a drive that held up (takeReplay): kept if its lap is one of those, and the ones that are no longer go (but not
  // those of laps taken off the board, hold 2: what a lap was taken off for stays to be seen)
  // (true: kept)
  keepTopDrive(lap, track, car, ms, bytes) {
    const ids = this.topLaps(track, car), keep = ids.includes(lap.id);
    if (keep) this.sql.exec('INSERT OR REPLACE INTO top_drives (lap, track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?, ?)', lap.id, track, car, ms, lap.name, lap.at, bytes);
    this.sql.exec(`DELETE FROM top_drives WHERE track = ? AND car = ? AND lap NOT IN (${[0, ...ids].join(',')}) AND lap NOT IN (SELECT id FROM laps WHERE hold = 2)`, track, car);
    this.rpIndex = this.drvIndex = null;
    return keep;
  }
  // The three best drivers' drives, to be watched by everyone (Martin 23 Dec 2026: "start recording (and being able to
  // view by everyone) top3 times on every track fro every car"): the id of the lap whose drive is kept behind a time on
  // the lists of LAP TIMES (GET /api/top marks such a line with it as rp; GET /api/replay?lap= gives the drive), or none
  driveOf(track, car, r) {
    if (!this.drvIndex) {
      this.drvIndex = new Map();
      for (const d of this.sql.exec('SELECT lap, track, car, ms, name FROM top_drives').toArray()) this.drvIndex.set(`${d.track}|${d.car}|${d.ms}|${d.name.toLowerCase()}`, d.lap);
    }
    return this.drvIndex.get(`${track}|${car}|${r.ms}|${r.name.toLowerCase()}`);
  }
  // Once (23 Dec 2026), what else is still there of the laps among the three from before their drives were kept: the
  // velodrome's and the rallycross's logged drives (lap_lines), which carry no lap's id but came from the same page
  // right after the lap, so the one of that car and that very time (ms) within DRIVE_NEAR of its end is its drive;
  // and the drag strip's, from the best times' replays and the races still on LAST DRAG RACES.
  topDrivesMore() {
    const want = new Map(), have = new Set(this.sql.exec('SELECT lap FROM top_drives').toArray().map((r) => r.lap));
    for (const { track, car } of this.sql.exec('SELECT DISTINCT track, car FROM laps WHERE hold IS NULL AND track IN (?, ?)', VELO_TRACK, RX_TRACK).toArray()) {
      for (const id of this.topLaps(track, car)) {
        if (have.has(id)) continue;
        const l = this.sql.exec('SELECT id, track, car, name, ms, at FROM laps WHERE id = ?', id).one(), k = `${car}|${l.ms}`;
        want.set(k, [...(want.get(k) || []), l]);
      }
    }
    const put = 'INSERT OR REPLACE INTO top_drives (lap, track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?, ?)';
    // (the columns before the drive only: the table is some 200 MB with them)
    if (want.size) for (const r of this.sql.exec('SELECT id, at, car, ms FROM lap_lines').toArray()) {
      for (const l of want.get(`${r.car}|${r.ms}`) || []) {
        if (have.has(l.id) || Math.abs(Date.parse(r.at) - Date.parse(l.at)) > DRIVE_NEAR) continue;
        const d = this.sql.exec('SELECT track, part, data FROM lap_lines WHERE id = ?', r.id).one();
        if (d.track !== l.track || d.part) continue;
        this.sql.exec(put, l.id, l.track, l.car, l.ms, l.name, l.at, d.data);
        have.add(l.id);
      }
    }
    for (const r of this.sql.exec('SELECT car, ms, name, data FROM replays WHERE track = ?', DRAG_TRACK).toArray()) {
      const l = this.dragLap(r.car, r.ms, r.name);
      if (l) this.keepTopDrive(l, DRAG_TRACK, r.car, r.ms, r.data);
    }
    for (const r of this.sql.exec('SELECT id, data FROM drag_rp WHERE data IS NOT NULL ORDER BY id').toArray()) this.dragBestKeep(r.id, r.data);
    this.rpIndex = this.drvIndex = null;
  }
  // once, when the table is new (16 Dec 2026): the drives already kept of laps that are among the three now, the
  // records' replays (replays) and the fast laps' drives kept for the painted lines (lap_lines, same packing)
  topDrivesFill() {
    const pairs = this.sql.exec("SELECT DISTINCT track, car FROM laps WHERE hold IS NULL AND track <> ?", DRAG_TRACK).toArray();
    for (const { track, car } of pairs) {
      for (const id of this.topLaps(track, car)) {
        const l = this.sql.exec('SELECT id, name, ms, at FROM laps WHERE id = ?', id).one();
        const d = this.sql.exec('SELECT data FROM replays WHERE track = ? AND car = ? AND ms = ? AND name = ? COLLATE NOCASE', track, car, l.ms, l.name).toArray()[0]
          || this.sql.exec('SELECT data FROM lap_lines WHERE lap = ? AND ms = ? AND car = ?', id, l.ms, car).toArray()[0];
        if (d) this.sql.exec('INSERT OR REPLACE INTO top_drives (lap, track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?, ?)', id, track, car, l.ms, l.name, l.at, d.data);
      }
    }
  }

  async takeReplay(req, ip) {
    if (this.over(`r|${ip}`, 6, 60000)) return json({ error: 'too many requests' }, 429);
    const text = await req.text();
    if (text.length > 400000) return json({ error: 'too big' }, 413);
    let body;
    try { body = JSON.parse(text); } catch { return json({ error: 'bad json' }, 400); }
    const car = cleanCar(body?.car, this.city), track = cleanTrack(body?.track), ms = Math.round(Number(body?.ms));
    const tk = await this.readTicket(body?.k);
    const good = car && tk && ms > 0 && typeof body?.z === 'string';
    return this.judgeReplay(car, track, ms, good ? tk.sid : null, () => Uint8Array.from(atob(body.z), (c) => c.charCodeAt(0)));
  }
  // a stored lap's drive, judged, and the lap put on the board when it holds. packed(): its gzipped bytes; sid: the lap's ticket, null when what was sent is no replay
  async judgeReplay(car, track, ms, sid, packed) {
    // a refusal is kept (the last 50) so a record without a replay can be told why: GET /api/replay?refused=1
    // (told: what the page hears, when the list should say more than the sender is told)
    const refuse = (why, name = '', n = 0, told = why) => {
      this.sql.exec('INSERT INTO replay_refused (at, track, car, ms, name, why, bytes) VALUES (?, ?, ?, ?, ?, ?, ?)', new Date().toISOString(), track, car || '?', ms || 0, name, why, n);
      this.sql.exec('DELETE FROM replay_refused WHERE id <= (SELECT MAX(id) FROM replay_refused) - 50');
      return json({ error: told === 'invalid' || told === 'no such lap' || told === 'not the record' ? told : `replay refused: ${told}` }, 400);
    };
    if (!sid) return refuse('invalid');
    const lap = this.sql.exec('SELECT id, name, at, day, pen, hold, splits, cp, inp, ty FROM laps WHERE sid = ? AND car = ? AND ms = ? AND track = ? LIMIT 1', sid, car, ms, track).toArray()[0];
    if (!lap) return refuse('no such lap');
    if (lap.hold === 2) return refuse('not the record', lap.name);     // (taken off the board for good)
    // the best of the laps on the board (a held lap is not on it yet)
    const bestNow = () => this.sql.exec('SELECT MIN(ms) AS m FROM laps WHERE track = ? AND car = ? AND hold IS NULL', track, car).one().m;
    const hadNow = () => this.sql.exec('SELECT ms FROM replays WHERE track = ? AND car = ?', track, car).toArray()[0];
    let best = bestNow(), had = hadNow();
    if (!lap.hold && best !== ms) return refuse('not the record', lap.name);
    if (!lap.hold && had && had.ms <= ms) return json({ ok: true });  // (that record's replay came already)
    let bytes, why, told, launch = 0;
    try {
      bytes = packed();
      const drive = {}, where = {};
      why = checkTrace(await gunzip(bytes, 2000000), track, ms - (lap.pen || 0) * 1000, drive, this.gates);
      // the seconds for its hard crashes into walls must be in its time (the page adds them; one that left them out)
      // (not on the rallycross, whose lap adds none: a car thrown at its tyres is slowed by them)
      const crashPen = isCourse(track) ? 0 : (drive.crashes || 0) * CRASH_PEN;
      if (!why && crashPen > (lap.pen || 0)) { why = `crash: the drive has ${drive.crashes} of them, its time ${lap.pen || 0} s of penalty`; told = 'crash'; }
      // and on Tallinn's lap the seconds for its penalty corners (src/race/piritacuts.js; 0.4 m past the line here, so
      // a drive the page saw stay just inside is not refused over a centimetre)
      // (and the Audru circuit's bends, src/race/audrucuts.js: the car's middle over 1.5 m past a bend's inside line +2 s, over 2.5 m +5 s)
      const cutPen = why || track !== 'toomemagi' || !drive.xs ? 0
        : this.city === 'tallinn' ? cutPenIn(drive.xs, drive.zs, 0.4)
        : this.city === 'parnu' ? (this.audruCuts ||= audruCuts(this.course.LAP)).cutPenIn(drive.xs, drive.zs, 0.4)
        // (Rapla's kart track: all four wheels over 0.2 m past a white line +2 s, over 1.2 m +5 s, a bend's once: raplalimits.js)
        : this.city === 'rapla' && CARS[car] ? (this.raplaLimits ||= raplaLimits(this.course.LAP)).penIn(drive.xs, drive.zs, drive.yaws, dimsOf(CARS[car]), 0.4)
        // (the Ahvenisto circuit: the same, 0.3 m on a bend's inside and 1.5 m more on its outside: ahvlimits.js)
        : this.city === 'hameenlinna' && CARS[car] ? (this.raplaLimits ||= ahvLimits(this.course.LAP)).penIn(drive.xs, drive.zs, drive.yaws, dimsOf(CARS[car]), 0.4)
        // (and Helsinki's Thunder street circuit: thunderlimits.js)
        : this.city === 'helsinki' && CARS[car] ? (this.raplaLimits ||= thunderLimits(this.course.LAP)).penIn(drive.xs, drive.zs, drive.yaws, dimsOf(CARS[car]), 0.4)
        // (and Riga's Biķernieki circuit: biklimits.js)
        : this.city === 'riga' && CARS[car] ? (this.raplaLimits ||= bikLimits(this.course.LAP)).penIn(drive.xs, drive.zs, drive.yaws, dimsOf(CARS[car]), 0.4) : 0;
      if (!why && crashPen + cutPen > (lap.pen || 0)) { why = `cut: the drive has ${cutPen} s of corner cuts and ${drive.crashes || 0} crashes, its time ${lap.pen || 0} s of penalty`; told = 'cut'; }
      if (!why) {
        // the car itself: seconds of the drive over what this car can do (the list of refusals gets the figures,
        // the sender only that it was the car)
        // (if the limits cannot be worked out the drive is not judged: an honest record must not wait on a fault here)
        let lim = null;
        try { lim = await this.carLimit(car); } catch (err) { console.error('car limits', car, err); }
        // (a stage run: which of its places were on the gravel, from the stage's own rules; one the rules refuse
        // is refused for that below, and its car is judged as if all of it were tarmac)
        // (a car with thrusters has no BOOST on a timed lap or a stage run since Martin 27 Nov: judged by its motors
        // alone, noGas, and its start by what they do with the tank full, full.pull: the Rocket's leave a standstill
        // at 18 m/s2 on their launch suction, over the 14 any other car may)
        launch = lim?.full?.pull?.[0] || 0;
        if (track === 'raadi') stageCheck(drive.xs, drive.zs, (lap.pen || 0) - crashPen, launch, where);
        // (a rallycross lap: its places on the course's gravel, judged there as loose ground: worker/rxcheck.js)
        if (isCourse(track)) where.loose = this.checkOf(track).rxLoose(drive.xs, drive.zs);
        // (the velodrome's bends are banked: a car turns there far harder than its tyres would on the flat)
        const j = judgeDrive(drive.xs, drive.zs, drive.ys, lim, { roll: drive.roll, loose: where.loose, noGas: true, ...(track === VELO_TRACK ? { grip: VELO_GRIP_K } : {}) });
        if (lim) this.margin('car', Math.max(j.pull, j.grip, j.stop, j.top));
        // (a car with thrusters: the gas its drive used over what its tank held, as a share of a full tank, and
        // the seconds it was turning over in the air, which is a kickflip inside the lap)
        if (j.why) { why = `car: ${j.why} (s over: pull ${j.pull}, grip ${j.grip}, stop ${j.stop}, top ${j.top}${lim?.gas ? `; ${j.air} s of a kickflip` : ''})`; told = 'car'; }
      }
      // a stage run by the stage's own rules: its start, its way, its penalty seconds (worker/stagecheck.js)
      // a velodrome lap by its own rules: from the line round the oval, its penalty seconds (worker/velocheck.js)
      if (!why && track === VELO_TRACK) { const v = veloCheck(drive.xs, drive.zs, (lap.pen || 0) - crashPen); if (v) { why = `velo: ${v}`; told = 'velo'; } }
      // a rallycross lap by its own rules: from the line round the course, its corner cuts' seconds (worker/rxcheck.js)
      if (!why && isCourse(track)) { const v = this.checkOf(track).rxCheck(drive.xs, drive.zs, lap.pen || 0, drive.yaws, dimsOf(CARS[car])); if (v) { why = `rx: ${v}`; told = 'rx'; } }
      if (!why && track === 'raadi') { const st = stageCheck(drive.xs, drive.zs, (lap.pen || 0) - crashPen, launch); if (st) { why = `stage: ${st}`; told = 'stage'; } }
      // its split times as the drive has them (they are only what other drivers' deltas are against, so ones that do
      // not hold are dropped, not the run): within 0.6 s, and the seconds for its crashes may be in them
      if (!why && track === 'raadi' && lap.splits && !splitsHold(lap.splits, lap.cp, where.splits, crashPen)) {
        this.sql.exec('UPDATE laps SET splits = NULL, cp = NULL WHERE id = ?', lap.id);
        lap.splits = null; lap.cp = null;
      }
      // the lap by the server's own clock (a stage run: from its green light, without its penalty seconds)
      if (!why) { const c = this.lapClock(sid, ms - (lap.pen || 0) * 1000, drive, this.lineOf(car, track, lap.pen || 0)); if (c) { why = c; told = c.split(':')[0]; } }
    } catch { why = 'unreadable'; }
    if (why) return refuse(why, lap.name, bytes?.length || 0, told);
    // (the lap as it is now: this waited for the unpacking and perhaps the car's limits, and the same replay sent
    // twice at once must not put the lap on the board twice)
    lap.hold = this.sql.exec('SELECT hold FROM laps WHERE id = ?', lap.id).toArray()[0]?.hold;
    if (lap.hold === undefined || lap.hold === 2) return refuse('no such lap', lap.name);
    best = bestNow(); had = hadNow();
    const record = best == null || ms <= best;
    let ann = {};
    if (lap.hold) {
      // the held lap has its drive: it goes on the board now, and is told to everyone as a new lap would be
      this.sql.exec('UPDATE laps SET hold = NULL WHERE id = ?', lap.id);
      let splits = null;
      try { splits = lap.splits ? JSON.parse(lap.splits) : null; } catch { /* none */ }
      this.addToBoard({ track, name: lap.name, car, ms, at: lap.at, day: lap.day, splits, cp: lap.cp, inp: lap.inp, ty: lap.ty, pen: lap.pen });
      this.saveBoard();
      ann = track === TRACK ? { lap: { name: lap.name, car, ms } } : { run: { name: lap.name, car, ms, track } };
    }
    // (kept with the drives of the car's three best drivers when it is one of them)
    if (track !== DRAG_TRACK) this.keepTopDrive(lap, track, car, ms, bytes);
    // (kept as the car's record replay only when it is the record: a held lap may have been the best of its day only)
    if (record && !(had && had.ms <= ms)) {
      this.sql.exec('INSERT OR REPLACE INTO replays (track, car, ms, name, at, data) VALUES (?, ?, ?, ?, ?, ?)', track, car, ms, lap.name, lap.at, bytes);
      this.rpIndex = this.drvIndex = null;
    }
    this.broadcast({ t: 'board', board: this.board(), ...ann });
    return json({ ok: true });
  }

  async fetch(req) {
    const url = new URL(req.url);
    const path = url.pathname;
    const ip = req.headers.get('cf-connecting-ip') || 'local';
    const busy = () => json({ error: 'too many requests' }, 429);
    if (this.over(`a|${ip}`, 300, 60000)) return busy();

    if (path === '/api/ws') {
      if (req.headers.get('Upgrade') !== 'websocket') return new Response('Expected a WebSocket', { status: 426 });
      if (this.over(`c|${ip}`, 60, 300000)) return busy();
      // (a MAX_ONLINE variable on the Worker, set in the Cloudflare dashboard, overrides the cap without a deploy)
      const max = Math.max(1, Math.min(MAX_SOCKETS, Number(this.env?.MAX_ONLINE) || MAX_SOCKETS));
      const wk = this.waitKey(url, ip), now = Date.now();
      const pw = wk.startsWith('w|') ? wk.slice(2) : '';
      let q = this.queue(now);
      if (!q.idx.has(wk) && this.waiting.has(wk)) { this.qc = null; q = this.queue(now); }   // (joined it since)
      // a page whose idle car was put off the map (idleCars): kept out for a while, told as when the server is full
      // (no place in the queue: it asks again in a minute or so). A reload brings the game's own rule: let in.
      const pk = this.parked.get(wk), self = url.searchParams.get('i') === '1', rests = url.searchParams.get('r') === '1';
      if (pk && self) this.parked.delete(wk);
      else if (pk && now < pk.until) {
        const pair = new WebSocketPair();
        pair[1].accept();
        pair[1].send(JSON.stringify({ t: 'full', max, q: 0, qn: 0 }));
        pair[1].close(4001, 'full');
        return new Response(null, { status: 101, webSocket: pair[0] });
      } else if (pk) pk.back = now;
      const n = this.seats(max, pw), qi = q.idx.get(wk) ?? -1, free = max - n;
      // (its own connection coming back skips the queue: it had the place a moment ago)
      if (n >= max || (!this.ownSeat && (qi >= 0 ? qi >= free : q.list.length + q.added >= free))) {
        this.refused(wk, now);
        this.loadTick(now);
        this.room();                      // (seats may have dropped silent sockets)
        // full: a socket of its own (not one of the lobby's) that says so and closes, since a browser cannot
        // read why an upgrade was refused; the game then drives offline and asks again now and then
        const pair = new WebSocketPair();
        pair[1].accept();
        pair[1].send(JSON.stringify({ t: 'full', max, q: qi >= 0 ? qi + 1 : q.list.length + q.added, qn: q.list.length + q.added }));
        pair[1].close(4001, 'full');
        return new Response(null, { status: 101, webSocket: pair[0] });
      }
      let mine = 0;
      for (const ws of this.ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a?.ip === ip && !a.x) mine++; }
      if (mine >= (n >= max * IP_TIGHT_AT ? IP_TIGHT : MAX_SOCKETS_IP)) return busy();
      this.admitted(wk, now);
      this.loadTick(now);
      const pair = new WebSocketPair();
      this.ctx.acceptWebSocket(pair[1]);
      pair[1].serializeAttachment({ at: Date.now(), ip, ...(pw ? { pw } : {}), ...(self ? { i: 1 } : {}), ...(rests ? { r: 1 } : {}) });
      this.room();                        // (one more place taken: tight now?)
      return new Response(null, { status: 101, webSocket: pair[0] });
    }

    if (path === '/api/name') {
      // a default name nobody has finished a lap with (and nobody online is using)
      return json({ name: this.freshName() });
    }

    if (path === '/api/board') return json(this.board());
    if (path === '/api/top' && req.method === 'GET') {
      // LAP TIMES with a car opened: its five best drivers of all time and of today, on each circuit, and the place
      // the page's own best in each car would have among that car's drivers: ?me=<name>&toomemagi=car.ms,car.ms
      // &raadi=...&drag=... (the page's own laps; me's own times on the board do not count against them). Only read.
      // (rp on a line: its drive is kept and can be watched, GET /api/replay?lap=<rp>)
      if (this.over(`T|${ip}`, 40, 60000)) return busy();
      const t = this.topsNow(), me = cleanName(url.searchParams.get('me'));
      const out = { day: t.day };
      for (const track of [TRACK, ...Object.keys(STAGES), DRAG_TRACK]) {
        const cars = t.tracks[track] || {}, top = {}, place = {};
        for (const [car, c] of Object.entries(cars)) {
          if (!cleanCar(car, this.city)) continue;                    // (a car not shown to anyone yet)
          const seen = (list) => list.map((r) => { const rp = this.driveOf(track, car, r); return rp ? { ...r, rp } : r; });
          top[car] = { all: seen(topOf(c.all)), today: seen(topOf(c.today)), n: c.all.size };
        }
        for (const p of String(url.searchParams.get(track) || '').split(',').slice(0, 40)) {
          const [c0, m0] = p.split('.'), car = cleanCar(c0, this.city), ms = Number(m0);
          if (car && top[car] && Number.isInteger(ms) && ms > 0 && ms <= 3600000) place[car] = [placeOf(cars[car].all, me, ms), ms];
        }
        out[track] = { top, place };
      }
      return json(out);
    }

    if (path === '/api/online') {
      // who is online now, for the stats page (Martin 2026-11-22: "sometimes check out of curiosity"):
      // the names, cars and race places everyone in the game already sees, no ids or addresses.
      // Ghosts (stealth) and sockets silent for 80 s are left out, like in the game's own list.
      const now = Date.now(), race = this.race, seen = new Set(), players = [], at = {};
      // (?all=1: everyone, for /stats' "and 24 more" tapped open, Martin 25 Nov; the cap keeps it at about 100)
      const lim = url.searchParams.get('all') ? 200 : 60;
      const on = race.s.phase === 'on';
      for (const ws of this.ctx.getWebSockets()) {
        const a = ws.deserializeAttachment();
        if (!a?.id || a.ghost || seen.has(a.id) || !race.live(ws, a, now)) continue;
        seen.add(a.id);
        const r = on && race.s.racers.find((x) => x.id === a.id);
        const k = a.drv ? 'drv' : a.w === 'map' ? 'stage' : a.w === 'garage' || a.w === 'away' || a.w === 'watch' ? a.w : 'start';
        // on a timed lap now (Martin 1 Dec 2026: "add to driving if there is a hotlap ongoing. for both cities and specify
        // which one"): the hotlap flag (8) in the car's newest position, heard in the last 5 s, and where the car is, as the
        // game's own online list tags it (src/main.js hotTrack): Tallinn's velodrome oval or the Pirita-Kose lap, Tartu's
        // Toomemägi lap (a Majoraadi run has its own status). Not in an online race (its place shows there).
        const pe = a.drv && !r && this.poses.get(a.id), pp = pe && now - pe.t < 5000 && (pe.p[20] & 8) ? pe.p : null;
        const hot = !pp ? null : this.city === 'parnu' ? 'audru' : this.city === 'rapla' ? 'rapla' : this.city === 'hameenlinna' ? 'ahvenisto' : this.city === 'helsinki' ? (VANTAA_RX.inBox(pp[0], pp[1]) ? 'vantaa' : 'thunder') : this.city === 'riga' ? (SPEED_RX.inBox(pp[0], pp[1], 0) ? 'speedway' : bikRxWay(pp[0], pp[1], pp[3]) ? 'bikrx' : 'bikernieki') : this.city === 'tallinn' ? (veloOval(pp[0], pp[1]) ? 'velo' : TAPA_RX.inBox(pp[0], pp[1]) ? 'tapa' : 'pirita') : Math.hypot(pp[0] - 2660, pp[1] - 470) < 600 ? null : VANAMOISA_RX.inBox(pp[0], pp[1]) ? 'vanamoisa' : 'toome';
        // (at the Ülenurme drag strip: on a run or a line, or done with a run under a minute ago, one group at the top
        // under the Majoraadi runs, Martin 4 Dec 2026; worker/drag.js pool)
        const dp = !r && this.drag.pool(a, now);
        players.push({ name: a.name, car: a.car, drv: !!a.drv, at: k, since: a.at || now, race: r ? (r.ms != null ? 'fin' : r.out ? 'out' : 'in') : null, ...(hot && !dp ? { hot } : {}), ...(dp ? { drag: dp } : {}), ...(a.dc ? { dg: 1 } : {}) });
        if (hot && !dp) at.hot = (at.hot || 0) + 1;
        if (dp) at.drag = (at.drag || 0) + 1;
        // where the ones not driving are (Martin 25 Nov: 96 in the game, 54 driving: who are the rest?). On the
        // map and not driving: a Raadi stage run (not counted as driving for the race votes)
        at[k] = (at[k] || 0) + 1;
      }
      // (those on a Majoraadi run first, then the drivers, then the rest; Martin 26 Nov: "on stats page bring majoraadi
      // to the top", and the list is cut at 60, so the order is set here)
      const rank = (p) => (p.at === 'stage' ? 0 : p.drag ? 1 : p.drv ? 2 : 3);
      players.sort((x, y) => (rank(x) - rank(y)) || (x.since - y.since));
      const ph = race.phase(now);
      // (here: those the game counts as online, all but the ones away in a background tab, Martin 29 Nov)
      // (total and drv count everyone: the list shows the first 60, and the page once counted only those, 24 Nov)
      // pages waiting outside after SERVER FULL (asked again within WAIT_GONE), and the cap
      this.waitClean(now);
      const cap = Math.max(1, Math.min(MAX_SOCKETS, Number(this.env?.MAX_ONLINE) || MAX_SOCKETS));
      return json({ now, total: players.length, here: players.length - (at.away || 0), rec: this.outright(), drv: players.filter((p) => p.drv).length, at, waiting: this.waiting.size, queue: ((q) => q.list.length + q.added)(this.queue(now)), cap, players: players.slice(0, lim), more: Math.max(0, players.length - lim),
        // (what a race here says on its track's card in the other cities' garages, src/race/racelive.js)
        racing: { race: raceOn({ on }), drag: this.dragOn() },
        race: on ? { phase: ph, racers: race.s.racers.length, racing: race.active().filter((r) => r.ms == null).length, finished: race.finished().length, green: race.s.tGreen } : null });
    }

    if (path === '/api/ticket') {
      // the page asks for its lap ticket as soon as it opens, well before anyone can drive
      if (this.over(`t|${ip}`, 30, 600000)) return busy();
      return json({ key: await this.newTicket() });
    }

    if (path === '/api/lap' && req.method === 'POST') {
      // one lap {name, car, ms, k, ago, splits?, cp?, inp?, ty?, track?, pen?}, or a batch {laps: [...]} of laps a
      // browser kept and resends. track: 'raadi' for a time of the Raadi stage (none: a lap of Toomemägi), pen: the
      // penalty seconds in that time. k is the browser's lap ticket and ago how many ms ago the lap ended, by the
      // browser's own clock (so a wrong clock does not matter). A lap already stored (same ticket,
      // car and time) is not stored twice, so a browser can safely send again everything it has no
      // confirmation for.
      if (this.over(`l|${ip}`, 30, 60000)) return busy();
      let body;
      try { body = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
      const list = Array.isArray(body?.laps) ? body.laps.slice(0, 50) : [body];
      const now = Date.now();
      const added = [], ok = [], held = [], tickets = new Map();
      const heldOut = (car, ms, track) => held.push({ car, ms, ...(track !== TRACK ? { track } : {}) });
      for (const l of list) {
        const said = cleanName(l?.name), car = cleanCar(l?.car, this.city), ms = Math.round(Number(l?.ms)), track = cleanTrack(l?.track);
        // (penalty seconds: whole, and the driving itself must still be a believable time)
        // (a stage's own, and on any track CRASH_PEN for each hard crash into a wall: the replay is asked again)
        const pen = Number.isInteger(l?.pen) && l.pen > 0 && l.pen <= 600 ? l.pen : 0;
        if (!said || !car || !(ms - pen * 1000 >= (track === RX_TRACK ? this.rxMin : STAGES[track] || this.lapMin) && ms <= 3600000)) continue;
        // (a rallycross lap only in a room that has such a course)
        if ((track === RX_TRACK && !RX_ROOMS.has(this.city)) || (track === SPEED_TRACK && this.city !== 'riga')) continue;
        // (a practice track's, from a page opened before it was one: answered as saved, so it stops sending it, and not kept)
        if (track === RX_TRACK && RX_PRACTICE.has(this.city)) { ok.push(ms); continue; }
        // a time under a racist slur: answered as saved, so the browser stops sending it, and not kept
        if (badName(said)) { ok.push(ms); continue; }
        if (!tickets.has(l.k)) tickets.set(l.k, await this.readTicket(l.k));
        const tk = tickets.get(l.k);
        if (!tk) continue;
        // (in LINE_ROOMS a lap is its driver's as the server knew them at its finish, in the car they were in: seenline.js)
        const seen = LINE_ROOMS.has(this.city) ? this.sql.exec('SELECT car, name FROM lapseen WHERE sid = ? AND ms = ? ORDER BY at DESC LIMIT 1', tk.sid, ms - pen * 1000).toArray()[0] : null;
        if (seen?.car && seen.car !== car) { ok.push(ms); continue; }
        const name = cleanName(seen?.name) || said;
        const dup = this.sql.exec('SELECT hold FROM laps WHERE sid = ? AND car = ? AND ms = ? AND track = ? LIMIT 1', tk.sid, car, ms, track).toArray()[0];
        if (dup) { ok.push(ms); if (dup.hold) heldOut(car, ms, track); continue; }
        // when it was driven: it has to fit between the ticket being issued (or the ticket's last
        // lap ending) and now. 5 s of slack for the trip here. (Penalty seconds were not driven.)
        const ago = Number(l?.ago);
        const end = now - (ago > 0 ? ago : 0), start = end - (ms - pen * 1000);
        const last = this.sql.exec('SELECT at FROM laps WHERE sid = ? ORDER BY id DESC LIMIT 1', tk.sid).toArray()[0];
        if (!(ago <= 30 * DAY || !(ago > 0)) || start < tk.t0 - 5000 || (last && start < Date.parse(last.at) - 5000)) continue;
        // (enough new laps from this address this hour, or under this name today: not kept, and not sent again)
        if (this.over(`L|${ip}`, LAPS_IP_HOUR, 3600000)) { ok.push(ms); continue; }
        const at = new Date(end), day = tartuDay(at);
        if (this.sql.exec("SELECT COUNT(*) AS n FROM laps WHERE name = ? COLLATE NOCASE AND day = ? AND track NOT IN ('drag', ?, ?)", name, day, VELO_TRACK, SPEED_TRACK).one().n >= LAPS_NAME_DAY) { ok.push(ms); continue; }
        ok.push(ms);
        // split times: rising whole milliseconds inside the lap, with the checkpoint list they are for
        const sp = Array.isArray(l?.splits) && l.splits.length && l.splits.length <= 12 ? l.splits.map((v) => Math.round(Number(v))) : null;
        const cp = typeof l?.cp === 'string' && /^[0-9,]{1,80}$/.test(l.cp) ? l.cp : null;
        // (a lap of the circuit, or a stage run with its split lines' times: src/race/raadirules.js SPLITS)
        const good = (track === TRACK || STAGES[track]) && sp && cp && sp.length === cp.split(',').length && sp.every((v, k) => v > (k ? sp[k - 1] : 0) && v < ms);
        const row = { track, name, car, ms, at: at.toISOString(), day, splits: good ? sp : null, cp: good ? cp : null, inp: cleanInp(l?.inp), ty: isCourse(track) ? rxTyres(l?.ty) : l?.ty === 'gravel' ? 'gravel' : null, pen: pen || null };
        // a time that would be the car's best of all time or of today, or one of its ten best, waits for its replay (see "Replays")
        const hold = this.wouldLead(row) ? 1 : null;
        this.sql.exec('INSERT INTO laps (track, name, car, ms, at, day, splits, cp, sid, inp, ty, pen, hold) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
          track, name, car, ms, row.at, row.day, good ? JSON.stringify(sp) : null, row.cp, tk.sid, row.inp, row.ty, row.pen, hold);
        if (hold) {
          // (a lap sent late, its page long gone: its drive may be here already, logged for the worn line. It is judged as one the page sends)
          const d = isCourse(track) ? this.sql.exec('SELECT data FROM lap_lines WHERE track = ? AND car = ? AND ms = ? AND part IS NULL LIMIT 1', track, car, ms).toArray()[0] : null;
          if (!d || !(await this.judgeReplay(car, track, ms, tk.sid, () => new Uint8Array(d.data))).ok) {
            // (in Riga, until its launch, one that comes this late stands without its drive: see 'riga-unchecked')
            if (this.city !== 'riga' || !(ago > 600000)) { heldOut(car, ms, track); continue; }
            this.sql.exec('UPDATE laps SET hold = NULL WHERE sid = ? AND car = ? AND ms = ? AND track = ?', tk.sid, car, ms, track);
          } else continue;
        }
        this.addToBoard(row);
        added.push({ name, car, ms, track });
      }
      if (!ok.length) return json({ error: 'invalid lap' }, 400);
      const board = this.board();
      if (added.length) {
        this.saveBoard();
        // (a stage time goes out as `run`, not `lap`: a page opened before stage times were kept would
        // announce it as a lap record of Toomemägi)
        const lap = added.findLast((a) => a.track === TRACK), run = added.findLast((a) => a.track !== TRACK);
        this.broadcast({ t: 'board', board, ...(lap ? { lap: { name: lap.name, car: lap.car, ms: lap.ms } } : {}), ...(run ? { run } : {}) });
      }
      // (hold: the laps of this batch that wait for their replay; the page sends it, see sendReplays in multiplayer.js)
      return json({ ok: true, saved: ok, board, ...(held.length ? { hold: held } : {}) });
    }

    if (path === '/api/mark' && req.method === 'POST') {
      // a lap's start or finish from a page that has no connection to the lobby (the server full, or the
      // connection down for a moment): {k: its lap ticket, e: 's' | 'f', ms: the lap time at the finish}
      if (this.over(`m|${ip}`, 45, 60000)) return busy();
      let body;
      try { body = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
      const tk = await this.readTicket(body?.k);
      if (!tk) return json({ error: 'invalid' }, 400);
      // (e 'p': where its car is, every few seconds of a lap: lapPlace)
      if (body.e === 'p') this.lapPlace(tk.sid, Number(body.x), Number(body.z));
      else this.lapMark(tk.sid, body.e, body.ms, Date.now(), null, Number(body.at), body.re === 1);
      return json({ ok: true });
    }

    // (a Toomemägi lap's drive, src/race/laplines.js; a page from before 26 Nov 19:20 sending a Raadi run is told 410)
    if (path === '/api/line' && req.method === 'POST') return this.takeLine(req, ip);
    if (path === '/api/dragline' && req.method === 'POST') return this.takeDrag(req, ip);
    if (path === '/api/draglines') { if (this.over(`L|${ip}`, 40, 60000)) return busy(); return this.readDrag(url); }
    if (path === '/api/lines') { if (this.over(`L|${ip}`, 40, 60000)) return busy(); return this.readLines(url); }
    if (path === '/api/replay' && req.method === 'POST') return this.takeReplay(req, ip);
    if (path === '/api/jump' && req.method === 'POST') return this.takeJump(req, ip);
    if (path === '/api/dragreplay' && req.method === 'POST') return this.dragReplayTake(req, ip);
    if (path === '/api/dragreplay') {
      if (this.over(`drg|${ip}`, 30, 60000)) return busy();
      const id = Math.round(Number(url.searchParams.get('id')));
      const r = id > 0 && this.sql.exec('SELECT data FROM drag_rp WHERE id = ? AND data IS NOT NULL', id).toArray()[0];
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
    }
    if (path === '/api/draghist') { if (this.over(`dh|${ip}`, 30, 60000)) return busy(); return json({ list: this.dragHistList() }); }
    if (path === '/api/jumps') { if (this.over(`jb|${ip}`, 60, 60000)) return busy(); await this.jumpSpots(); return json({ top: this.jumpTop() }); }
    if (path === '/api/jump') {
      // a jump's replay: the gzipped samples as they came, whose it is and how far in headers
      if (this.over(`jr|${ip}`, 30, 60000)) return busy();
      // (?refused=all: the refused ones kept, newest first; ?refused=<id>: one's replay, as a kept one's, its figures in x-meta)
      const rf = url.searchParams.get('refused');
      if (rf === 'all') return json({ list: this.sql.exec('SELECT id, at, name, car, cm, why, meta FROM jump_refused ORDER BY id DESC').toArray().map((r) => ({ ...r, m: r.cm / 100, meta: JSON.parse(r.meta) })) });
      if (rf) {
        const r = this.sql.exec('SELECT name, car, cm, why, meta, data FROM jump_refused WHERE id = ?', Math.round(Number(rf)) || -1).toArray()[0];
        if (!r) return json({ error: 'no replay' }, 404);
        return new Response(r.data, { headers: { 'content-type': 'application/octet-stream', 'cache-control': 'no-store', 'x-cm': String(r.cm), 'x-car': r.car, 'x-name': encodeURIComponent(r.name), 'x-why': r.why, 'x-meta': r.meta } });
      }
      const id = Math.round(Number(url.searchParams.get('id')));
      const r = id > 0 && this.sql.exec('SELECT name, car, cm, data FROM jumps WHERE id = ? AND hold IS NULL', id).toArray()[0];
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': 'application/octet-stream', 'cache-control': 'no-store', 'x-cm': String(r.cm), 'x-car': r.car, 'x-name': encodeURIComponent(r.name) } });
    }
    if (path === '/api/towerlap' && req.method === 'POST') return this.takeTowerLap(req, ip);
    if (path === '/api/towerlaps') { if (this.over(`tlb|${ip}`, 60, 60000)) return busy(); return json({ top: this.city === 'tallinn' ? this.towerTop() : [] }); }
    if (path === '/api/towerlap') {
      // a terrace lap's replay: the gzipped samples as they came, whose it is and its time in headers
      if (this.over(`tlr|${ip}`, 30, 60000)) return busy();
      const id = Math.round(Number(url.searchParams.get('id')));
      const r = id > 0 && this.sql.exec('SELECT name, car, ms, data FROM towerlaps WHERE id = ? AND hold IS NULL', id).toArray()[0];
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': 'application/octet-stream', 'cache-control': 'no-store', 'x-ms': String(r.ms), 'x-car': r.car, 'x-name': encodeURIComponent(r.name) } });
    }
    // (Ahvenisto's drift runs: worker/driftruns.js)
    if (path === '/api/run' || path === '/api/runs') {
      if (!this.runs) return json({ error: 'no drift runs here' }, 404);
      if (req.method === 'POST') return this.runs.take(req, ip);
      if (this.over(`drb|${ip}`, 60, 60000)) return busy();
      if (path === '/api/run') return this.runs.replay(Math.round(Number(url.searchParams.get('id'))));
      await this.runs.rules();
      return json({ top: this.runs.top() });
    }
    if (path === '/api/drift' && req.method === 'POST') return this.takeDrift(req, ip);
    if (path === '/api/drifts') { if (this.over(`dfb|${ip}`, 60, 60000)) return busy(); await this.driftRules(); return json({ top: this.drift ? this.driftTop() : [] }); }
    if (path === '/api/drift') {
      // a drift lap's replay: the gzipped samples as they came, whose it is, its score and its time in headers
      if (this.over(`dfr|${ip}`, 30, 60000)) return busy();
      const id = Math.round(Number(url.searchParams.get('id')));
      const r = id > 0 && this.sql.exec('SELECT name, car, pts, ms, data FROM driftlaps WHERE id = ? AND hold IS NULL', id).toArray()[0];
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': 'application/octet-stream', 'cache-control': 'no-store', 'x-ms': String(r.ms), 'x-pts': String(r.pts), 'x-car': r.car, 'x-name': encodeURIComponent(r.name) } });
    }
    if (path === '/api/margins') { if (this.over(`M|${ip}`, 20, 60000)) return busy(); return json(this.margins()); }
    if (path === '/api/replay' && url.searchParams.get('refused')) {
      // (anyone may read the list, so a drive refused for the car says only that: with the seconds over each limit a
      // tuner could turn the figures down until they pass. The whole reason is shown to the ADMIN_KEY, sent as
      // "Authorization: Bearer <key>", and stays in the table.)
      const key = this.env.ADMIN_KEY, all = !!key && sameText(req.headers.get('authorization') || '', `Bearer ${key}`);
      const rows = this.sql.exec('SELECT at, track, car, ms, name, why, bytes FROM replay_refused ORDER BY id DESC').toArray();
      return json(all ? rows : rows.map((r) => (r.why.startsWith('car') ? { ...r, why: 'car' } : r.why.startsWith('race: car') ? { ...r, why: 'race: car' } : r)));
    }
    if (path === '/api/replay' && url.searchParams.get('track') === DRAG_TRACK) {
      // a best drag time's replay (dragBestKeep): the race's two cars and its entry on LAST DRAG RACES, as JSON
      if (this.over(`drg|${ip}`, 30, 60000)) return busy();
      const car = cleanCar(url.searchParams.get('car'), this.city);
      let r = car && this.sql.exec('SELECT ms, data FROM replays WHERE track = ? AND car = ?', DRAG_TRACK, car).toArray()[0];
      const want = car && this.board().rp?.[DRAG_TRACK]?.[car];      // (one that moved up: from the three best, as a lap's below)
      if (want != null && r?.ms !== want) r = this.sql.exec('SELECT ms, data FROM top_drives WHERE track = ? AND car = ? AND ms = ? ORDER BY lap LIMIT 1', DRAG_TRACK, car, want).toArray()[0] || r;
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-ms': String(r.ms) } });
    }
    if (path === '/api/replay') {
      // a record's replay: the gzipped samples as they came, with whose lap it is and its time in headers
      const track = cleanTrack(url.searchParams.get('track')), car = cleanCar(url.searchParams.get('car'), this.city);
      let r = car && this.sql.exec('SELECT ms, name, data FROM replays WHERE track = ? AND car = ?', track, car).toArray()[0];
      // (one of the three best drivers' drives when the record's own is not kept: see top_drives; ?lap= any of them)
      const want = car && this.board().rp?.[track]?.[car];
      if (car && want != null && r?.ms !== want) r = this.sql.exec('SELECT ms, name, data FROM top_drives WHERE track = ? AND car = ? AND ms = ? ORDER BY lap LIMIT 1', track, car, want).toArray()[0] || r;
      const lapId = Math.round(Number(url.searchParams.get('lap')));
      // (by lap: with its car, what drove it and its split times too, which the board has of the record's only; a drag
      // time's is its race as JSON, as the best one's above)
      if (lapId > 0) r = this.sql.exec('SELECT d.ms, d.name, d.track, d.car, d.data, l.inp, l.splits FROM top_drives d LEFT JOIN laps l ON l.id = d.lap WHERE d.lap = ?', lapId).toArray()[0];
      if (!r) return json({ error: 'no replay' }, 404);
      return new Response(r.data, { headers: { 'content-type': r.track === DRAG_TRACK ? 'application/json' : 'application/octet-stream', 'cache-control': 'no-store', 'x-ms': String(r.ms), 'x-name': encodeURIComponent(r.name),
        ...(r.car ? { 'x-car': r.car } : {}), ...(r.inp ? { 'x-inp': r.inp } : {}), ...(r.splits && r.track !== DRAG_TRACK ? { 'x-splits': r.splits } : {}) } });
    }

    if (path === '/api/laps.csv' || path === '/api/laps.json') {
      if (this.over(`d|${ip}`, 6, 60000)) return busy();
      // the .json is the complete record (the nightly backup saves it, see .github/workflows/backup-laps.yml)
      // (hold 1: a lap still waiting for its replay, or whose replay did not hold up: not on the board; 2: taken off it)
      if (path.endsWith('.json')) return json(this.sql.exec('SELECT id, track, name, car, ms, at, day, splits, cp, inp, ty, pen, hold FROM laps ORDER BY id').toArray());
      const rows = this.sql.exec("SELECT id, track, name, car, ms, at, COALESCE(inp, 'kb') AS input, COALESCE(ty, 'road') AS tyres, COALESCE(pen, 0) AS pen, COALESCE(hold, 0) AS held FROM laps ORDER BY id").toArray();
      // (a name that starts like a formula gets an apostrophe, so a spreadsheet shows it as text
      // instead of running it)
      const q = (v) => `"${String(v).replace(/^[=+\-@\t\r]/, "'$&").replace(/"/g, '""')}"`;
      const csv = ['track,driver,car,lap_ms,lap_time,date_utc,id,input,tyres,penalty_s,held']
        .concat(rows.map((r) => [r.track, q(r.name), r.car, r.ms, `${Math.floor(r.ms / 60000)}:${((r.ms % 60000) / 1000).toFixed(2).padStart(5, '0')}`, r.at, r.id, r.input, r.tyres, r.pen, r.held].join(',')))
        .join('\n');
      return new Response(csv, { headers: { 'content-type': 'text/csv; charset=utf-8', 'content-disposition': 'inline; filename="linnaring-laps.csv"', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' } });
    }

    if (path === '/api/admin/delete-laps' && req.method === 'POST') {
      // Remove laps: {ids: [...]} (the id column of laps.csv) or {name: "..."} for all laps under a
      // name. Works only once the Worker has a secret called ADMIN_KEY, sent as
      // "Authorization: Bearer <key>"; without the secret this address does not exist.
      const key = this.env.ADMIN_KEY;
      if (!key) return json({ error: 'not found' }, 404);
      if (this.over(`x|${ip}`, 5, 600000)) return busy();
      if (!sameText(req.headers.get('authorization') || '', `Bearer ${key}`)) return json({ error: 'forbidden' }, 403);
      let body;
      try { body = await req.json(); } catch { return json({ error: 'bad json' }, 400); }
      const before = this.sql.exec('SELECT COUNT(*) AS n FROM laps').one().n;
      if (Array.isArray(body?.ids)) for (const id of body.ids.slice(0, 500)) { if (Number.isInteger(id)) this.sql.exec('DELETE FROM laps WHERE id = ?', id); }
      else if (typeof body?.name === 'string' && body.name) this.sql.exec('DELETE FROM laps WHERE name = ? COLLATE NOCASE', body.name);
      else return json({ error: 'ids or name' }, 400);
      const deleted = before - this.sql.exec('SELECT COUNT(*) AS n FROM laps').one().n;
      this.cache = this.rebuildBoard(); this.saveBoard();
      if (deleted) this.broadcast({ t: 'board', board: this.cache });
      return json({ ok: true, deleted, board: this.cache });
    }

    return json({ error: 'not found' }, 404);
  }

  // a socket that sends far more than the game does: shut, once, and the others hear it left
  flood(ws, r) {
    r.shut = true;
    const a = ws.deserializeAttachment();
    try { ws.close(1008, 'too many messages'); } catch { /* already closed */ }
    if (a?.id) { this.dropPose(ws, a.id); if (!a.ghost) { this.broadcast({ t: 'leave', id: a.id }, ws); this.race.gone(a, ws); this.drag.gone(a); } this.shut(ws, a); }
  }

  async webSocketMessage(ws, raw) {
    if (typeof raw !== 'string' || raw.length > 2000) return;
    // (a drag racer's place, 30 times a second to the other driver: its own allowance, worker/drag.js)
    if (raw.startsWith('{"t":"dp"')) { this.drag.feed(ws, raw); return; }
    // a socket that talks far faster than the game does is shut
    const now = Date.now();
    let r = this.rate.get(ws);
    if (!r) { r = { t: now, n: 0, lt: now, ln: 0 }; this.rate.set(ws, r); }
    if (r.shut) return;
    if (now - r.t > MSG_WINDOW) { r.t = now; r.n = 0; }
    if (++r.n > MSG_MAX) { this.flood(ws, r); return; }
    if (now - this.loadMin * 60000 >= 60000) this.loadTick(now);
    let m;
    try { m = JSON.parse(raw); } catch { return; }
    if (!m || typeof m !== 'object') return;
    if (m.t !== 's' && m.t !== 'clock') {
      if (now - r.lt > LOUD_WINDOW) { r.lt = now; r.ln = 0; }
      if (++r.ln > LOUD_MAX) { this.flood(ws, r); return; }
    }
    let me = ws.deserializeAttachment();

    // A ghost (the game's stealth mode, ?off=100) hears everything but is never heard: it is left out
    // of the player list, its join and leave are not announced and nothing it sends is passed on.
    if (m.t === 's' && me?.id) {
      if (me.ghost) return;
      // position: checked, then passed on
      const p = cleanPose(m.p);
      if (p) this.pose(ws, me.id, p);
      return;
    }
    if (m.t === 'hello') {
      this.prune(ws);
      // the lap ticket: the one this browser already has (it reconnected), else a new one
      const ip = me?.ip || 'local';
      let key = (await this.readTicket(m.k)) ? m.k : null;
      if (!key && !this.over(`t|${ip}`, 30, 600000)) key = await this.newTicket();
      me = ws.deserializeAttachment();
      // A page keeps its id for as long as it is open, through lost connections and server restarts (a
      // deploy): the id comes from its lap ticket. Martin 2026-11-22: a reconnect in the middle of a race
      // gave him a new id, so his finish was not his and the race ran on to 7:00 with "1 RACING".
      const tk = key ? await this.readTicket(key) : null;
      let id = me?.id;
      if (!id && tk) id = (await this.sign(`id.${tk.sid}`)).slice(0, 8);
      if (!id) id = crypto.randomUUID().slice(0, 8);
      let was = me;                                // (what the drag strip kept on the old connection: challenges between cities)
      if (!me?.id) {
        // the same page's old connection, not closed yet: it is this one now. Same id: a lost connection
        // (quietly taken over). Same page id but another id: the tab was reloaded and its old socket lingers,
        // so the others hear it left (25 Nov: a reload showed the driver twice and held two places).
        for (const old of this.ctx.getWebSockets()) {
          if (old === ws) continue;
          const oa = old.deserializeAttachment();
          if (!oa || oa.x || !((oa.id && oa.id === id) || (me?.pw && oa.pw === me.pw))) continue;
          if (oa.id === id) { was = oa; this.dropPose(old, id); this.shut(old, oa); try { old.close(1000, 'reconnected'); } catch { /* already closed */ } }
          else this.release(old, oa, 1000, 'reconnected');
        }
      }
      // (a slur as a name: the others see the name this socket had, or a random one; the page is not told)
      // (once a ghost, always a ghost on this socket: a later hello cannot announce it)
      const ghost = !!m.ghost || !!me?.ghost;
      // (one somebody else online already drives under: with a number after it, and the page is told, see freeName)
      const want = okName(m.name) || me?.name || this.freshName();
      const name = ghost ? want : this.freeName(want, ws, id);
      const w = cleanWhere(m.w) || me?.w;
      const on = w === 'watch' ? cleanOn(m.on) || me?.on || '' : '';
      const b = m.b === 1 || !!me?.b;              // takes positions in bundles (see TICK)
      this.bund.set(ws, b);
      // thumbs up received today: the page's own count (kept in its browser till midnight, so a reload or a
      // lost connection keeps it), or what this socket had
      // (at most KUDOS_PAIR from any one player: a day saved before that rule, or by an old page, loses the rest)
      const { kn, kf } = (() => {
        const n = Math.max(me?.kn || 0, Number.isInteger(m.kn) ? Math.min(999, Math.max(0, m.kn)) : 0);
        return kudosFair(n, ((me?.kn || 0) >= n ? me?.kf : Array.isArray(m.kf) ? m.kf.map(cleanKudo).filter(Boolean).slice(-KUDOS_KEEP) : []) || []);
      })();
      // (the plate: the one sent, or the one this socket had; a page that sends none keeps its cars' own)
      const pl = 'pl' in m ? okPlate(m.pl) : me?.pl || '';
      const a = { id, name, car: cleanCar(m.car, this.city) || 'w201', ...(hiddenCar(m.car, this.city) ? { hc: m.car } : {}), at: Date.now(), ip, ...(pl ? { pl } : {}), ...(tk ? { sid: tk.sid } : {}), ...(me?.pw ? { pw: me.pw } : {}), ...(me?.i ? { i: 1 } : {}), ...(me?.r ? { r: 1 } : {}), ...(kn ? { kn, kf: kf || [] } : {}), ...(b ? { b: 1 } : {}), ...(ghost ? { ghost: true } : {}), ...(me?.drv ? { drv: true } : {}), ...(w ? { w, wt: w === me?.w && me?.wt ? me.wt : Date.now() } : {}), ...(on ? { on } : {}), ...(m.dg === 1 ? { dc: 1 } : {}) };
      ws.serializeAttachment(a);
      // (tight: the server over 90 % full, so a car left standing goes to the garage, see room())
      ws.send(JSON.stringify({ t: 'welcome', id, key, name, players: this.players().filter((p) => p.id !== id), wn: this.watchCounts().get(id) || 0, ...(this.room() ? { tight: 1 } : {}), board: this.board() }));
      if (!me?.id && ghost) this.ghostHello(id);
      if (!me?.id && !ghost) { this.broadcast({ t: 'join', id, name, car: a.car, ...(pl ? { pl } : {}), ...(w ? { w } : {}), ...(kn ? { kn, kf: a.kf } : {}), ...(a.dc ? { dg: 1 } : {}) }, ws); this.race.back(a); }
      // (a spectator back on: the count of whom they watch)
      if (!ghost && (me?.on || '') !== on) this.watchTold([me?.on, on]);
      this.race.sendTo(ws);
      this.drag.back(id, ws, was);
      this.drag.sendTo(ws);
      return;
    }
    if (!me?.id) return;
    if (this.race.message(ws, me, m)) return;
    if (this.drag.message(ws, me, m)) return;
    // a lap's start or finish, as it happens (see lapMark)
    if (m.t === 'lm') { this.lapMark(me.sid, m.e, m.ms, now, me.id, Number(m.at), m.re === 1, me); return; }
    // (a drift run's: worker/driftruns.js)
    if (m.t === 'dm') { if (this.runs && !me.ghost) { this.runs.mark(me.sid, m.e, m.ms, now, me.id, me); const pe = this.poses.get(me.id); if (pe && me.sid) pe.sid = me.sid; } return; }
    // the lap clock of a car on a timed lap, for those watching it as spectators and nobody else (Martin 11 Dec 2026:
    // "show also that players lap timer and splits"; src/net/multiplayer.js lapTell). Only passed on, never kept or judged.
    if (m.t === 'lt') { if (!me.ghost) this.lapTold(me.id, m); return; }
    if (m.t === 'name') {
      const name = okName(m.name);                                         // (a slur: silently not taken)
      if (!name || name === me.name || now - (me.nt || 0) < 1500) return;   // (and not a stream of renames)
      // (another player online has it: not taken, and the page is told, so its name box goes back)
      if (!me.ghost && this.nameOnline(name, ws, me.id)) { ws.send(JSON.stringify({ t: 'nametaken', name, keep: me.name })); return; }
      me.name = name; me.nt = now; ws.serializeAttachment(me);
      if (!me.ghost) { this.broadcast({ t: 'name', id: me.id, name }, ws); this.race.changed(me); }
    } else if (m.t === 'plate') {
      // a new number plate ('' for the car's own); a bad one is silently not taken, as a name is
      const pl = m.pl === '' ? '' : okPlate(m.pl);
      if ((!pl && m.pl !== '') || pl === (me.pl || '') || now - (me.pt || 0) < 1500) return;
      if (pl) me.pl = pl; else delete me.pl;
      me.pt = now; ws.serializeAttachment(me);
      if (!me.ghost) this.broadcast({ t: 'plate', id: me.id, pl }, ws);
    } else if (m.t === 'car') {
      const car = cleanCar(m.car, this.city), hc = hiddenCar(m.car, this.city);
      // (another car on a lap voids it: its start mark goes, so its finish is timed by nothing and no record can come
      // of it, "clock: no marks"; Martin 16 Dec 2026 "car change during hotlapping everywhere should void the lap". The
      // page gives the lap up itself too: this is for a page that would not)
      if ((car && car !== me.car) || hc !== (me.hc || '')) { this.lapVoid(me.sid); this.runs?.void(me.sid); }
      if (hc !== (me.hc || '')) { if (hc) me.hc = hc; else delete me.hc; ws.serializeAttachment(me); }
      if (!car || car === me.car) return;
      me.car = car; ws.serializeAttachment(me);
      { const e = this.poses.get(me.id); if (e) { e.car = car; e.vm = 0; } }        // (another car's top speed: pose)
      if (!me.ghost) { this.broadcast({ t: 'car', id: me.id, car }, ws); this.race.changed(me); }
    } else if (m.t === 'at') {
      // where a player is (map, garage, away in another tab), for the others' lists (Martin, 2026-11-23);
      // 'watch' with on: following another player's car as a spectator
      const w = cleanWhere(m.w), on = w === 'watch' ? cleanOn(m.on) : '';
      if (!w || (w === me.w && on === (me.on || ''))) return;
      const was = me.on, wasW = me.w;
      if (w !== me.w) me.wt = now;
      me.w = w; me.on = on || undefined; ws.serializeAttachment(me);
      if (!me.ghost) this.race.moved(me, wasW);
      // (everyone hears "watching", and the watched players' new counts, never who watches whom)
      if (!me.ghost) { this.broadcast({ t: 'at', id: me.id, w }, ws); if (was !== me.on) this.watchTold([was, me.on]); }
    } else if (m.t === 'ku') {
      // a thumbs up for another player (Martin, 2026-11-23): told to everyone, sender too, since all who are
      // near see it as a sign in the receiver's back window (src/kudos.js). Not from or to a ghost or oneself.
      // One player to the same player at most KUDOS_PAIR a day (Martin 2026-11-26: one filled another's bus window
      // with about 30), counted in the receiver's collection, which their page keeps through the day.
      const to = cleanOn(m.to);
      const rc = me.ghost || !to || to === me.id ? null : this.players().find((p) => p.id === to);
      if (!rc || kudosFrom(rc.kf, me.id, me.name) >= KUDOS_PAIR) return;
      if (this.over(`k|${me.id}`, KUDOS_MAX, 60000) || this.over(`k|${me.id}|${to}`, 1, KUDOS_GAP)) return;
      if (this.over(`ki|${me.ip}|${to}`, KUDOS_ADDR, 3600000)) return;
      // the receiver's count for this session and the last senders, for those who come later (src/kudos.js:
      // the small thumbs on that car's back window)
      for (const w of this.ctx.getWebSockets()) {
        const a = w.deserializeAttachment();
        if (a?.id !== to || a.ghost) continue;
        a.kn = (a.kn || 0) + 1; a.kf = [...(a.kf || []), [me.id, me.name, now]].slice(-KUDOS_KEEP);
        w.serializeAttachment(a);
      }
      this.broadcast({ t: 'ku', id: me.id, to });
    } else if (m.t === 'kx') {
      // a thumbs up taken back (Martin 2026-11-29: a tap on a player's car gives one, "tapping again removes it if
      // accidental", src/carlike.js): the sender's newest one in the receiver's collection, if under KUDOS_UNDO_S
      // old (a little more for the time on the way), told to everyone like 'ku'. The next one may go at once
      // (the 30 s between two is for the spam a take-back cannot make: the hourly count per address still holds)
      const to = cleanOn(m.to);
      if (me.ghost || !to || to === me.id || this.over(`kx|${me.id}`, KUDOS_MAX, 60000)) return;
      let done = false;
      for (const w of this.ctx.getWebSockets()) {
        const a = w.deserializeAttachment();
        if (a?.id !== to || a.ghost) continue;
        const i = kudosLast(a.kf, me.id, me.name, now, KUDOS_UNDO_S * 1000 + 10000);
        if (i < 0) continue;
        a.kf = a.kf.filter((_, j) => j !== i); a.kn = Math.max(0, (a.kn || 0) - 1);
        w.serializeAttachment(a);
        done = true;
      }
      if (!done) return;
      this.rl.delete(`k|${me.id}|${to}`);
      this.broadcast({ t: 'kx', id: me.id, to });
    } else if (m.t === 'hn' || m.t === 'hx') {
      // a horn (Martin, 30 Dec 2026: others hear it "but not too intrusively"): told only to those whose car is near, and
      // to whoever has none on the map (watching somebody: their page knows whether it is near). The page holds itself to
      // HORN_MAX; two more here, for messages that come in a bunch. (hx: they let go of the key)
      const at = this.poses.get(me.id);
      if (me.ghost || !at || at.ws !== ws || this.over(`${m.t}|${me.id}`, HORN_MAX + 2, HORN_WINDOW_S * 1000)) return;
      const cars = new Map(), s = JSON.stringify({ t: m.t, id: me.id });
      for (const e of this.poses.values()) cars.set(e.ws, e.p);
      for (const to of this.ctx.getWebSockets()) {
        const p = cars.get(to);
        if (to === ws || (p ? Math.hypot(p[0] - at.p[0], p[1] - at.p[1]) > HORN_REACH : to.deserializeAttachment()?.w !== 'watch')) continue;
        try { to.send(s); } catch { /* closing */ }
      }
    } else if (m.t === 'jmp') {
      // a Rocket's kickflip: the flight's plan (src/cars/thrust.js: 19 numbers) and the sender's clock at the
      // press, told to the others so that each flies that car along the same curve. A tank holds two.
      // (x: that flight ended early, against something in its way)
      if (me.ghost || me.car !== 'rocket') return;
      if (m.x === 1) { if (!this.over(`jx|${me.id}`, 4, 20000)) this.broadcast({ t: 'jmp', id: me.id, x: 1 }, ws); return; }
      if (!Array.isArray(m.p) || m.p.length !== 19) return;
      if (!m.p.every((v) => typeof v === 'number' && Number.isFinite(v) && Math.abs(v) <= 100000)) return;
      if (!Number.isInteger(m.c) || m.c < 0 || m.c >= 60000) return;
      if (this.over(`j|${me.id}`, 4, 20000)) return;
      // (the flight starts where the car is and no faster than a car goes: a made-up plan would show the others a
      // car in the air anywhere on the map for up to 16 s. JMP_NEAR: what a car covers between two positions, twice over)
      const at = this.poses.get(me.id);
      if (!at || Math.hypot(m.p[0] - at.p[0], m.p[1] - at.p[1]) > JMP_NEAR || Math.hypot(m.p[3], m.p[4]) > V_MAX) return;
      this.lapFlight(me.sid, me.id);
      this.broadcast({ t: 'jmp', id: me.id, p: m.p, c: m.c }, ws);
    }
  }

  async webSocketClose(ws) {
    const me = ws.deserializeAttachment();
    try { ws.close(); } catch { /* already closed */ }
    this.dropPose(ws, me?.id);
    if (me?.id && !me.ghost) { this.broadcast({ t: 'leave', id: me.id }, ws); this.race.gone(me, ws); this.drag.gone(me); if (me.on) this.watchTold([me.on], ws); }
    this.room(ws);                        // (a place freed: room again?)
  }

  async webSocketError(ws) {
    await this.webSocketClose(ws);
  }
}
