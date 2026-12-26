// When a frame's building is done, and how much of it.
//
// Martin, 24 Dec 2026, of office laptops: "smooth playin gis nr 1 priority". While somebody drives, every frame does some milliseconds
// of building (the work queue of src/jobs.js, the warmer of src/warm.js). It stood between the game's own work and the drawing, so a frame that built
// something handed its picture to the graphics card 5 to 14 ms later than the one before it: on a laptop whose small chip needs most of a
// refresh for a picture, that picture was a refresh late each time building began, and the next one early as it ended. The page never saw it: its
// frames were asked for on time.
//
// Now the building comes once the browser has taken the frame (`createAfter`: a message the page posts to itself at the frame's end is
// handled after the picture has gone to the card and the screen), in the time that is left until the next one. The card works meanwhile.
// And it takes what is left of the frame, not a fixed third of it (`room`): a page whose own work fills the frame builds in small bites, so the frame
// after it is not late, and the bites grow with the time the oldest work has waited, so that a street is there when the car comes.
//
// Phones too since 26 Dec 2026 (an iPhone 13's player: "a bit of stutteriness"). In Safari's engine, on 600 m of the Toomemägi lap, a picture
// was handed over more than 12 ms into its refresh 2.4 times a second with the building before the drawing, 0.1 times with it after.
//
// Pure logic but for the message: tools/buildroom-test.mjs holds it. `?buildlast=0` the building before the drawing, as it was.

// `run` is called once after each ask(), when the browser is through with the frame that asked
export function createAfter(run) {
  const ch = new MessageChannel();
  ch.port1.onmessage = run;
  return { ask() { ch.port2.postMessage(0); } };
}

// The ms of building a frame may take. `share`: a frame's usual part (a third of it); `left`: what is left of the frame until the next
// picture is asked for; `waited`: how long the oldest work has waited (ms). Never more than the share, never less than a third of it, the
// whole share again once something has waited two seconds.
export function room(share, left, waited = 0) {
  const least = share * Math.min(1, 0.33 + Math.max(0, waited) / 3000);
  return Math.max(least, Math.min(share, left));
}

// Whose late picture it was. The screen asks for the next picture at its refresh, also while the building after this one still goes on, and the
// page is called once that is over. The time between two pictures, as the page is told it (`ts`), shows such a building not in the gap it began in
// but in the one after, beside a frame that did nothing long: what asks for a late frame's cause (src/hitches.js, the long freezes on /stats, AUTO's
// sharpness) looked at the wrong frame, and a place that took too long read as the browser's or the graphics card's doing. So the part of a
// building past the next refresh is told with the frame after it.
//   f               the last frame's figures: { js: all its work, build: the building in it (ms), bwhat: the building's longest job }
//   done(a, b, f)   the building after a picture went on from a to b, f has its ms and its job: what the frame before left over comes to it
//   asked(ts, f)    the next frame, asked for at ts: what came after that goes out of f and is kept (`ms`, `what`) for the frame that begins
export function createOwed() {
  let from = 0, to = 0;
  const o = {
    ms: 0, what: '',
    done(a, b, f) { from = a; to = b; if (o.ms > f.build) f.bwhat = o.what; f.build += o.ms; },
    asked(ts, f) {
      const over = Math.max(0, to - Math.max(ts, from));
      o.ms = over; o.what = over > 0 ? f.bwhat : ''; to = 0;
      if (over > 0) { f.build = Math.max(0, f.build - over); f.js = Math.max(0, f.js - over); }
    },
  };
  return o;
}

// Something a frame may do or leave to the next one: the scene drawn once more for the car's mirror (src/reflect.js) or the water's. On an office laptop's page
// a look of the car's mirror is 8 ms, and two in five of its late frames had one (the same day). It waits for a frame with room for it, `most` frames at the
// longest, so that it goes on where no frame has any.
//   waits(left)   left: what the frame has left (ms). True: not in this frame
//   took(ms)      what it took, once done; what it will take is the mean of the last few
export function createTurn(most = 6) {
  let n = 0;
  return {
    ms: 0, full: 0,          // (what it is thought to take; the frames that had no room for it)
    waits(left) { if (left < this.ms && n < most) { n++; this.full++; return true; } n = 0; return false; },
    took(ms) { this.ms += (ms - this.ms) * 0.2; },
  };
}

// what a frame keeps for the browser's own work after the page's: style, handing the picture over, a small clearing of memory (ms)
export const keep = (frameMs) => Math.max(1.5, frameMs * 0.12);
