// Where the fast drivers go round Toomemägi (Martin, 27 Nov 2026: "start logging trajectories (for darker asphalt
// area across racing line) and skid marks (for adding also skidmarks to main places) of faster players in toomemäe.
// log the top 5% from the lap record only. you dont even have to collect everything").
//
// Nothing new is written down while driving: every timed lap already keeps its drive for a replay
// (src/race/replay.js: place, heading, speed, steering, each axle's slide and rub, the ground, ten times a second of
// the lap clock: the same values the other players' screens lay this car's skid marks from). A lap whose time is
// within LINE_SHARE of its car's record on the board sends that drive, packed as a replay is (20 to 40 KB), once
// the server has the lap (src/net/multiplayer.js sendReplays). The server keeps it nameless beside the lap's id
// (worker/index.js, table lap_lines), at most LINES_MAX, and gives the rows back through GET /api/lines.
// Tallinn's Pirita-Kose lap (Martin 28 Nov 2026: "start loggin trajectory and skid marks of pirita track. log all the time
// as my test runs only currently"): every lap's drive goes to Tallinn's own lobby, kept or not (GET /api/lines?city=tallinn).
// The painted band and the lasting marks are made from them later; nothing in the game reads them yet.

export const LINE_TRACK = 'toomemagi';
export const LINE_SHARE = 1.05;            // a lap at most 5 % slower than its car's record
// a wider net for a while (Martin 29 Nov 2026: "log for 4 hours all the laps that are within 20% of the record. however
// exclude all laps from tesla"), for a darker band from more laps; then back to LINE_SHARE
export const LINE_WIDE = { share: 1.2, until: Date.parse('2026-11-29T11:30:00Z') };
export const LINE_SKIP = new Set(['rocket']);   // (the Tesla Roadster Rocket: its laps are not the others' line)
// Laps given up on Pirita-Kose (off the track, a short cut, a jump, another car) send their drive so far too (Martin 1 Dec
// 2026: "log pirita trajectori info from non completed laps, i am the only one driving and we need as much test data as
// possible currently"): Tallinn only, once at least PART_S seconds of it were driven, at most PART_HOUR an hour from an
// address (the server's own count, apart from the finished laps')
export const PART_S = 15;
export const PART_HOUR = 30;
export const PART_KINDS = ['off', 'cut', 'jump', 'reset'];
// Pirita-Kose's logging is over (Martin 2 Dec 2026, after a day of Tallinn's players: "we now have had production data on
// the racing line ... then we can perhaps disable the logging?"): 762 drives went into the line (tools/race/lap-line-bake.py
// pirita). Tallinn's pages send nothing (finished or given up), and the server answers an older page 410, which stops it.
export const LINE_TALLINN = false;
// The Audru circuit (Pärnu, behind ?audru=1; Martin 5 Dec 2026: "also start logging tire marks"): as Pirita-Kose's was
// while only he drove there, every lap's drive, kept on the board or not, and the laps given up, to Pärnu's own
// lobby (GET /api/lines?city=parnu; `CITY=parnu node tools/race/lap-lines.mjs fetch`). false ends it as Tallinn's ended.
export const LINE_PARNU = true;
// The Pirita velodrome (Tallinn, track 'velo'; Martin 5 Dec 2026: "yes add logging to velodrome", for its skid marks and
// worn line later): every velodrome lap's drive, hotlap or race lap, kept on the board or not, and the laps given up
// once VELO_PART_S seconds were driven (a lap is 11 to 23 s), to Tallinn's lobby beside Pirita-Kose's old drives,
// marked track 'velo' (GET /api/lines?city=tallinn&track=velo; `CITY=tallinn TRACK=velo node tools/race/lap-lines.mjs
// fetch`). A race's penalty loop is left out of the drive, its time too (src/race/velolap.js, replay.js skip), so a lap
// with loops is logged as the car drove the oval. VELO_HOUR drives an hour from an address, VELO_MAX kept (5 to 9 KB
// each); false ends it as Tallinn's Pirita-Kose logging ended.
// Over since 8 Dec 2026 (Martin: "line logging is not needed anymore"): 472 of the 534 drives logged by 6 Dec went into
// the velodrome's line (tools/race/lap-line-bake.py velo). The pages send nothing, the server answers an older page 410.
export const LINE_VELO = false;
export const VELO_PART_S = 3;
export const VELO_HOUR = 300;
export const VELO_MAX = 30000;
// The Audru rallycross (Pärnu, track 'rx'; Martin 7 Dec 2026: "Start logging the ideal line too", for its racing line
// later): as the velodrome's, every lap's drive and the laps given up once RX_PART_S seconds were driven (a lap is
// 45 to 80 s), to Pärnu's lobby marked track 'rx' (GET /api/lines?city=parnu&track=rx; `CITY=parnu TRACK=rx node
// tools/race/lap-lines.mjs fetch`). Stealth pages too, as the circuit's in Pärnu (his own drives in the hidden cars).
// RX_MIN: the least lap the server takes (rxrules.js LAP_MIN_MS); RX_HOUR drives an hour from an address, RX_MAX kept
// (25 to 45 KB each). false ends it.
export const LINE_RX = true;
export const RX_PART_S = 5;
export const RX_MIN = 30000;
export const RX_HOUR = 120;
export const RX_MAX = 20000;
// The Biķernieki speedway (Riga, track 'speed'; Martin 30 Dec 2026: "does it log laps too? make it record them perhaps"): as the
// rallycross's, every lap's drive and the laps given up, to Riga's lobby marked 'speed' (GET /api/lines?city=riga&track=speed;
// `CITY=riga TRACK=speed node tools/race/lap-lines.mjs fetch`). A lap is some 30 s, 6 to 10 KB. false ends it.
export const LINE_SPEED = true;
export const SPEED_HOUR = 300;
export const SPEED_MAX = 20000;
// Rapla's kart track (behind ?rapla=1; Martin 13 Dec 2026: "oh start logging the line too"): as the Audru circuit's, every
// lap's drive, kept on the board or not, and the laps given up, to Rapla's own lobby (GET /api/lines?city=rapla;
// `CITY=rapla node tools/race/lap-lines.mjs fetch`), from stealth pages and in the hidden cars too. A lap there is 35 to
// 90 s, a third of the others', so a lap given up counts from RAPLA_PART_S seconds of it and an address may send
// RAPLA_HOUR finished laps and as many given up in an hour (lineHour, partHour, partS below). false ends it.
export const LINE_RAPLA = true;
export const RAPLA_PART_S = 5;
export const RAPLA_HOUR = 120;
// The Ahvenisto circuit (Hämeenlinna, behind ?fin=1; 21 Dec 2026, from the new-track lessons: "start logging laps early"
// so its worn line can be baked): as the Audru circuit's, to Hämeenlinna's own lobby (GET /api/lines?city=hameenlinna).
export const LINE_HML = true;
// Helsinki's circuits the same (behind ?fin=1 too, 24 Dec 2026)
export const LINE_HEL = true;
// and Riga's (behind ?riga=1, 24 Dec 2026)
export const LINE_RIGA = true;
// a city where every lap's drive and the laps given up are logged
export const lineAll = (city) => (city === 'tallinn' ? LINE_TALLINN : city === 'parnu' ? LINE_PARNU : city === 'rapla' ? LINE_RAPLA : city === 'hameenlinna' ? LINE_HML : city === 'helsinki' ? LINE_HEL : city === 'riga' ? LINE_RIGA : false);
// there: the seconds of a lap given up from which its drive is sent, the finished laps' drives and the given up laps'
// an address may send in an hour, and whether a stealth page (?off=100, the hidden cars) sends its drives too
export const partS = (city) => (city === 'rapla' ? RAPLA_PART_S : PART_S);
export const lineHour = (city) => (city === 'rapla' ? RAPLA_HOUR : 20);
export const partHour = (city) => (city === 'rapla' ? RAPLA_HOUR : PART_HOUR);
export const lineStealth = (city) => city === 'parnu' || city === 'rapla' || city === 'riga';
// Drag launches at Ülenurme (Martin 2 Dec 2026: "start logging drag tire marks"): every run from the clutch drop
// to the finish (or where it ended) goes as a replay-packed drive to Tartu's lobby (table drag_lines, GET
// /api/draglines), DRAG_HOUR an hour from an address, at most DRAG_MAX kept; for laying the launches' rubber from later
export const DRAG_HOUR = 60;
export const DRAG_MAX = 4000;
export const LINES_MAX = 4000;             // drives kept at most (35 to 40 KB each: about 150 MB); then the server says 410 and pages stop

// a lap of ms (its board time, penalty seconds in) in car is worth keeping, its car's record being best (ms), or none
export const lineWorth = (ms, best, car, now = Date.now()) => !LINE_SKIP.has(car) && Number.isFinite(ms) && Number.isFinite(best) && best > 0
  && ms <= best * (now < LINE_WIDE.until ? LINE_WIDE.share : LINE_SHARE);
