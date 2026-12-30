// The horn's limits (Martin, 30 Dec 2026: "other shoudl hear it too but not too intrusively"), one place for the page and the server.
// It sounds as long as the key is held and begins anew at every press (he, that evening), HORN_LONG at most; our own always.
// The others are told of HORN_MAX of them in HORN_WINDOW s: each is two messages, and the room shuts a socket that sends over 30 such in 15 s.
export const HORN_SHORT = 0.5, HORN_LONG = 5;   // s: a tap, and the longest
export const HORN_MAX = 10, HORN_WINDOW_S = 15;
export const HORN_HEAR = 130;            // m from the ears: further off it is not heard
export const HORN_REACH = 700;           // m between the two cars: the server tells nobody further off (a drone's ears are up to 500 m from its car)

// are the others told of a horn begun now? (t in seconds)
export function createHornGate() {
  const at = [];
  return (t) => {
    while (at.length && t - at[0] >= HORN_WINDOW_S) at.shift();
    if (at.length >= HORN_MAX) return false;
    at.push(t);
    return true;
  };
}
