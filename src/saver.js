// Whether the browser itself holds the pictures back to save the battery.
//
// Martin, 24 Dec 2026: "A lot of people have regular work laptops ... smooth playin gis nr 1 priority". Off its charger such a
// laptop's browser may hand out 30 pictures a second whatever the page does (Chrome's Energy Saver, and others like it). To the game that
// looked like a slow computer: AUTO took the graphics down rung by rung for nothing, and the next visit began with the plainest page.
//
// Slow and held look the same while driving, so it is asked where the load can be taken away: in the garage, with nothing loading. If the
// browser's calls come 28 ms apart and more there, for a second and a half only every third of them draws; calls that still come as slowly
// after two that drew nothing are the browser's doing, not the graphics chip's. The level then stays where it is, and is climbed as at 60 a
// second, which comes back with the charger. (Unplugged in the middle of a drive: the governor's own way, `heldOut` in src/quality.js.)
//
// Pure logic: tools/saver-test.mjs drives it with made-up calls. `?saver=0`: never asked.
const SLOW = 28;               // ms between two calls: no laptop's screen is that slow by itself
const WATCH = 45;              // calls looked at before asking
const ASK = 12;                // calls after two idle ones that answer
const REST = 900;              // calls before it is asked again where the load was the reason
const QUICK = 22, FREE = 20;   // ms, and how many such calls say that the browser holds nothing any more

// told(fps): what the browser hands out at most has been found, or changed (0: the screen's own rate again)
export function createSaver({ told = null } = {}) {
  let fps = 0, n = 0, long = 0, sum = 0, asking = false, idle = 0, rest = 0, quick = 0;
  const start = () => { n = long = idle = 0; sum = 0; asking = false; };
  const say = (f) => { if (f !== fps) { fps = f; told?.(f); } };
  return {
    get fps() { return fps; },
    // while true only every third call is to draw
    get asking() { return asking; },
    // once a call of the browser's. gap: ms since its last one; calm: the garage stands, nothing loads, builds or is made ready; drew: that last call drew
    tick(gap, calm, drew) {
      if (fps) {
        quick = gap < QUICK ? quick + 1 : Math.max(0, quick - 0.2);
        if (quick >= FREE) { quick = 0; start(); say(0); }
        return;
      }
      if (rest > 0) rest--;
      if (!calm || gap > 200) { start(); return; }
      idle = drew ? 0 : idle + 1;
      if (asking) {
        if (idle < 2) return;
        n++; sum += gap; if (gap > SLOW) long++;
        if (n < ASK) return;
        const held = long >= n * 0.9, f = Math.round(1000 * n / sum);
        start();
        if (held) { quick = 0; say(f); } else rest = REST;
        return;
      }
      n++; if (gap > SLOW) long++;
      if (n < WATCH) return;
      const slow = long >= n * 0.9;
      start();
      asking = slow && rest <= 0;
    },
  };
}
