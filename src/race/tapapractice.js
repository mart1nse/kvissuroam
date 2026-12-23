// Tapa's autocross is a practice track for now (Martin, 24 Dec 2026: "lets currently remove autocross from the garage menu as a
// separate track. keep the timing, but show that it is practice mode and do not save lap times as of yet"). While this is true:
// no card of it in any garage and no tab on LAP TIMES (trackpick.js, board.js), the lap's panel says PRACTICE and its laps are
// this visit's alone, neither kept in the browser nor sent (rxlap.js `practice`), and Tallinn's room takes none (worker/index.js).
// The TAPA button, the map's star and H stay. False: the lap is a timed track like the others, its records judged by the same
// rules the page has (worker/rxcheck.js). A file of its own: the course beside it is 80 KB that only Tapa's pages need.
export const TAPA_PRACTICE = true;
