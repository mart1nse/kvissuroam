// The Vanamõisa ringrada is a practice track for now, as Tapa's autocross is (tapapractice.js; Martin, 2 Jan 2027: "don't put the
// track on the maps and leaderboards yet, just practice mode"). While this is true: no card of it in any garage (trackpick.js,
// garagemap/data.js), no tab on LAP TIMES or record pill (board.js, recnote.js), no star on the big map (main.js SPOTS) and no line of
// it on either map (strokeFar); the lap's panel says PRACTICE and its laps are this visit's alone, neither kept in the browser nor sent
// (rxlap.js `practice`), and Tartu's room takes none (worker/index.js). The VANAMÕISA button on the driving screen and H there stay the
// ways to it. False: a timed track with its boards, cards, star and line. A file of its own: the rules beside it hold the whole course.
export const VANAMOISA_PRACTICE = true;
