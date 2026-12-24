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
// Pure logic but for the message: tools/buildroom-test.mjs holds it. `?buildlast=0` the building before the drawing, as it was (and as phones have it).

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

// what a frame keeps for the browser's own work after the page's: style, handing the picture over, a small clearing of memory (ms)
export const keep = (frameMs) => Math.max(1.5, frameMs * 0.12);
