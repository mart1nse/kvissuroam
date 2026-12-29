// Whether an online race is going on, for its track's card in the garage (Martin, 29 Dec 2026: "a text ... saying "Race ongoing" and no more details. if race
// is not on, nothing is shown"). Read by the page of its own city's room and by the rooms for the other cities' pages (/api/online `racing`;
// worker/index.js), so both say the same. No page in it: tools/race-end-test.mjs.
// The track a city's online races are on, by its card's gid; its strip's races of two are 'drag'.
export const raceGid = (city) => (city === 'tallinn' ? 'velo' : city === 'riga' ? 'rx' : 'toome');
// a race is on from its grid until its last racer is home or out. s: { on } (RaceDesk.view)
export const raceOn = (s) => !!s?.on;
