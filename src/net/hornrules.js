// The horn's limits (Martin, 30 Dec 2026: "other shoudl hear it too but not too intrusively"), one place for the page and the server.
// One press is one short beep; a held key sounds no more than that, and somebody hammering it gets HORN_MAX of them in HORN_WINDOW s.
export const HORN_GAP_S = 0.4, HORN_MAX = 5, HORN_WINDOW_S = 12;
export const HORN_HEAR = 130;            // m from the ears: further off it is not heard
export const HORN_REACH = 700;           // m between the two cars: the server tells nobody further off (a drone's ears are up to 500 m from its car)

// may a horn sound now? (t in seconds) Our own: what is refused is not heard by us either, so what we hear is what they do
export function createHornGate() {
  const at = [];
  return (t) => {
    while (at.length && t - at[0] >= HORN_WINDOW_S) at.shift();
    if (at.length >= HORN_MAX || (at.length && t - at[at.length - 1] < HORN_GAP_S)) return false;
    at.push(t);
    return true;
  };
}
