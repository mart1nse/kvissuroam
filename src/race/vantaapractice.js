// Vantaa's kart track is a practice track for now, as Tapa's autocross is (tapapractice.js; Martin, 26 Dec 2026: "you can keep the
// POI of vantaa circuit and you can keep the timing and even show result for like 5 sec, but it is not saved, hence show a note of
// Practice under the timing. currently remove vantaa track from the list of tracks in the garage and lap times board etc. we will
// get to it in some lagter phase"). While this is true: no card of it in any garage (trackpick.js), no tab, drift tab or record of it
// on LAP TIMES or in the pills (driftboards.js, recnote.js), no button of it on the driving screen; the lap's panel says PRACTICE, a
// lap's time and drift score stand for 5 s and are gone (rxlap.js `practice`, `brief`), and Helsinki's room takes none (worker/index.js).
// The map's star and H stay the ways to it. False: a timed track with its boards again, as it was from 24 to 26 Dec 2026.
export const VANTAA_PRACTICE = true;
