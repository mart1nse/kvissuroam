// Work that can wait a few frames. Building a hand-made street, the pieces of a loaded map square, a
// painted house front: each used to be done in one go the moment it was wanted, and the game stood still
// for as long as it took (0.1 to 0.4 s a time on a fast machine, up to a second on a phone in the centre,
// Martin 20 Nov). Here such work is cut into steps, and each frame only does as many as fit in a few
// milliseconds.
//
// A job is a generator function: every `yield` is a place where it may stop until the next frame
// (`yield 'frame'` before a step that is long by its nature: that one starts a frame of its own). A plain
// function is a job of one step. While the queue is not live (the loading screen, the menu, a jump across
// the map: nobody is watching the road), a job runs at once and to its end, exactly as before.
// `yield 'wait'`: the job waits on something that comes with time (a font, a picture, a map square on its way). Run at
// once it would spin on that yield and hold the page, and what it waits for could not come meanwhile: Audru's
// circuit waited so on its banners' font in the garage, 12 s with the garage on screen and no click answered
// (Martin 9 Dec 2026: "a blankish background with buttons unclickable for a few seconds"). Such a job goes into the
// queue there and goes on a step a frame until it is done, live or not.
// `jobs.add(fn, label, there)`: a job that reads the ground's heights and waits on something. While it waits the car may be
// put across the map and its map squares go; the picture came, the build went on, and `heightAt` answered from the coarse far
// ground: Ahvenisto's drift marks lay up to 1.9 m over the road for the rest of the visit (Martin, 26 Dec 2026: "marks layer floating
// in space"). So before each step `there()` is asked whether that ground is in. Where it is not, the job is set aside, out of the
// queue (nothing waits for it, GETTING READY neither), and goes on where it stopped once the ground is back.
import { pastel } from './world/pastel.js';

const queue = [], aside = [];               // aside: jobs whose ground is not there now (`there` above)
let live = false, restUntil = 0, uploader = null, card = null, doubles = 0, sent = 0, stepAt = Infinity;
let top = '', topMs = 0;                    // the longest step of the last tick and its job's label (for the hitch account)   // stepAt: when the step now running began (Infinity outside the queue)
const slow = [];                            // the last steps that took over 20 ms: [label, step, ms] (for looking into pauses)
const STEP = 5;                             // ms: a step's usual length (`late`)
let stepMs = STEP;
const now = () => performance.now();
const GEN = Object.getPrototypeOf(function* () {}).constructor;

// How long nothing is done after a long step. Falling behind (a fast drive through the centre queues more than
// gets done) shortens it: work that has waited over 2 s gets a third of the pause, over 5 s none, so that
// houses do not turn up late for the sake of smoothness.
function pause(t) {
  while (queue.length && queue[0].done) queue.shift();
  const waited = queue.length ? t - queue[0].t : 0;
  return waited > 5000 ? 0 : waited > 2000 ? 30 : 90;
}
// is the job's ground gone? Then it is set aside (the caller has taken it off the queue)
function lost(job) {
  if (!job.there || job.there()) return false;
  aside.push(job);
  return true;
}
// those whose ground is back go on
function back() {
  for (let i = aside.length - 1; i >= 0; i--) {
    const job = aside[i];
    if (!job.done && !job.there()) continue;
    aside.splice(i, 1);
    if (!job.done) { job.t = now(); queue.push(job); }
  }
}
function finish(job) {
  const was = pastel.on;
  pastel.on = job.pastel;
  try {
    for (;;) {
      if (lost(job)) return;
      const r = job.it.next();
      if (r.done) break;
      if (r.value === 'wait') { queue.push(job); return; }      // (on with the queue: see 'wait' above)
    }
  } catch (err) { console.error(err); } finally { pastel.on = was; }
  job.done = true;
}

export const jobs = {
  // queue a job; returns a handle: { done, cancel() }. there(): is the ground it stands on in? (see the head)
  add(fn, label = '', there = null) {
    // (the same function while it still waits or runs: not again. A place whose `built` flag was set only
    // inside its build was queued anew every frame until the queue reached it, and then built that many
    // times over: Katoliku nine times in a test drive as an old computer, 21 Nov 2026. `doubles` counts
    // them for the perf check.)
    if (live) for (const q of queue) if (q.fn === fn && !q.done) { doubles++; if (doubles === 1) console.warn('queued twice:', label); return q; }
    const job = { fn, it: fn instanceof GEN ? fn() : (function* () { fn(); })(), done: false, label, there, n: 0, t: now(), pastel: pastel.on,   // (pastel: queued by a place whose paint goes pastel, src/world/pastel.js)
      place: this.place, cancel() { this.done = true; } };
    if (live) queue.push(job); else finish(job);
    return job;
  },
  // a generator's steps all at once, where the work cannot wait; gives what it returns
  run(gen) { let r; do r = gen.next(); while (!r.done); return r.value; },
  // each frame: steps until `budget` ms have gone. After a step that took long by itself, nothing for a
  // moment, so that long steps come as single late frames with smooth driving between and not as a freeze.
  // `long`: what counts as a long step (a slow machine's frames are long anyway: main.js passes a share of
  // the frame time). `hurry`: the work has fallen far behind (see `waited`), so no rest after a long step,
  // the budget is used up: an old computer otherwise did one step every other frame and drove through an
  // empty city for minutes (Martin's 2019 MacBook Air, 21 Nov 2026).
  // `fine`: a step ends with the budget (`late` below), not 5 ms after it began, where the caller has worked out what a frame has left
  // (src/buildroom.js): a budget of 3 ms was 3 ms and then a whole step of 5 more.
  tick(budget = 4, long = 12, hurry = false, fine = false) {
    const t0 = now(), waits = new Set();
    sent = 0; top = ''; topMs = 0; stepMs = STEP;
    if (aside.length) back();
    if (t0 < restUntil && !hurry) return;
    while (queue.length) {
      const job = queue[0];
      if (job.done || lost(job)) { queue.shift(); continue; }
      if (waits.has(job)) break;                 // (round the queue once: every job left waits on something)
      const s0 = stepAt = now();
      if (fine) stepMs = Math.max(1, Math.min(STEP, budget - (s0 - t0)));
      job.n++;
      let fresh = false;
      pastel.on = job.pastel;
      let wait = false;
      try { const r = job.it.next(); if (r.done) { job.done = true; queue.shift(); } else { fresh = r.value === 'frame'; wait = r.value === 'wait'; } } catch (err) { console.error(err); job.done = true; queue.shift(); } finally { pastel.on = false; }
      stepAt = Infinity;
      const t = now();
      if (t - s0 > topMs) { topMs = t - s0; top = job.label; }
      if (t - s0 > 20) { slow.push([job.label, job.n, Math.round(t - s0)]); if (slow.length > 150) slow.shift(); }
      // (still waiting: to the back of the queue, and asked again next frame; the work behind it goes on meanwhile)
      // (its time in the queue counted from now: a wait on a font is not work fallen behind, see `waited`)
      if (wait) { queue.shift(); queue.push(job); waits.add(job); job.t = t; }
      if (t - s0 > long && !hurry) { restUntil = t + pause(t); break; }
      if (t - t0 >= budget) break;
      // `yield 'frame'`: the job's next step is a long one by its nature (a big wall to paint, a picture to
      // send to the graphics card), so it is not started on top of what this frame has done already. The
      // steps before it used to fill the frame's few milliseconds, and the long one then ran in the same
      // frame: 5 ms and 10 ms are a late frame, 10 ms by itself is not.
      if (fresh && t - t0 > 1 && !hurry) break;
      // a step that sent a picture to the graphics card is the frame's last: the call itself returns in no
      // time on a real card, which takes the picture in while the next frame is drawn, so two or three used to
      // go in one frame whatever the code meant (a map square's photo, mask and cover: 2.5 megapixels at once)
      if (sent && !hurry) break;
    }
  },
  // Has the step now running taken over `ms`? For long loops inside a job: `if (jobs.late()) yield;` after
  // every so many rows or items. A fixed number of rows a step is the right length on one machine only: the
  // ground mask of a map square was two steps of 10 to 15 ms on a fast processor and of 100 to 150 ms on a
  // 2019 MacBook Air, each a freeze there (Martin, 21 Nov 2026). Outside the queue (the menu, a jump across
  // the map, a job run to its end) it is never late, so nothing stops.
  late(ms = stepMs) { return now() - stepAt > ms; },
  // something long ran outside the queue (a place built itself): the queue rests as after a long step
  rest() { const t = now(); restUntil = Math.max(restUntil, t + pause(t)); },
  get resting() { return now() < restUntil; },
  get pending() { return queue.length; },
  // how long the oldest piece of queued work has been waiting, in ms (0 with nothing queued)
  get waited() { while (queue.length && queue[0].done) queue.shift(); return queue.length ? now() - queue[0].t : 0; },
  get live() { return live; },
  get slow() { return slow; },
  // the labels of the jobs whose ground is not in now
  get aside() { return aside.map((j) => j.label); },
  // the label of the longest step of the last tick ('' if none ran): what a hitch named "building" was
  get top() { return top; },
  get doubles() { return doubles; },
  // something slow outside the queue (the warmer sending a big picture), for the same list
  note(label, ms) { slow.push([label, 0, ms]); if (slow.length > 150) slow.shift(); },
  get first() { return queue.find((j) => !j.done)?.label || ''; },     // (what it is at)
  get labels() { return queue.map((j) => j.label + (j.done ? ' (done)' : '') + ' ' + j.n); },
  // live while somebody is driving and watching; switching it off finishes everything queued at once
  setLive(v) {
    if (live === v) return;
    live = v;
    if (!v) this.drain();
  },
  // (a job that waits on something ('wait') goes back into the queue: once round, not round and round)
  drain() { if (aside.length) back(); for (const job of queue.splice(0)) if (!job.done) finish(job); },
  // A hand-made place is queued once the map squares under it are in (`place`: set by main.js while it asks the places).
  // When the car is then put across the map, those squares go, and a place still waiting its turn would be laid on the
  // coarse ground, up to metres off, for the rest of the visit (Baeri's paving in a test, 23 Dec 2026). So such builds are done
  // first, under GETTING READY. One that waits on something ('wait') stays in the queue.
  place: false,
  finishPlaces() {
    for (const job of queue.filter((q) => q.place && !q.done && (!q.there || q.there()))) {
      const was = pastel.on;
      pastel.on = job.pastel;
      try { let r; do r = job.it.next(); while (!r.done && r.value !== 'wait'); job.done = r.done; } catch (err) { console.error(err); job.done = true; } finally { pastel.on = was; }
    }
  },
  // sending a picture to the graphics card ahead of the frame that first shows it (set by main.js)
  setUploader(f, r = null) { uploader = f; card = r; },
  upload(tex) { if (uploader && live) { sent += (tex.image?.width || 0) * (tex.image?.height || 0) || 1; try { uploader(tex); } catch (err) { console.warn(err); } } },
  // (a small picture that many places share, sent as soon as it is there, while nobody drives too: what is built behind the
  // loading bar over 400 m from the start sends nothing ahead, and Tallinn's glass towers' windows went up in the drawing that
  // first showed them, 23 Dec 2026. Never a page of one place's own: a phone's card has no room for all of them)
  sendNow(tex) { if (uploader) try { uploader(tex); } catch (err) { console.warn(err); } },
  // a big picture (an ImageBitmap without smaller copies), some rows a frame while somebody drives: `yield* jobs.uploadSteps(tex)`. The light of a big hall
  // (src/world/halllight.js, 1536 px) was 2.4 megapixels in one frame on the way past Tartu's Kvartal (28 Dec 2026); a megapixel a
  // step since 2 Jan 2027, as much as the ground's photos: with 1.2 two halls were four of the lap's ten heavy frames
  *uploadSteps(tex, px = 1.05e6) {
    const im = tex.image, W = im?.width || 0, H = im?.height || 0;
    if (!live || !card || W * H <= px) { if (live) this.upload(tex); else this.sendNow(tex); return; }
    const done = tex.onUpdate, gl = card.getContext(), st = card.state, many = Math.max(1, Math.floor(px / W));
    tex.onUpdate = null; tex.source.dataReady = false;      // (three.js makes the room for it and sends nothing)
    this.sendNow(tex);
    tex.source.dataReady = true;
    const id = card.properties.get(tex).__webglTexture;
    for (let y = 0; y < H; y += many) {
      if (y) yield 'frame';
      const h = Math.min(many, H - y);
      st.bindTexture(gl.TEXTURE_2D, id);
      st.pixelStorei(gl.UNPACK_ALIGNMENT, tex.unpackAlignment);
      st.pixelStorei(gl.UNPACK_SKIP_ROWS, y);
      gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, W, h, gl.RGBA, gl.UNSIGNED_BYTE, im);
      st.pixelStorei(gl.UNPACK_SKIP_ROWS, 0);
      sent += W * h;
    }
    st.unbindTexture();
    done?.(tex);
  },
  // pixels the queue has sent to the graphics card in this frame (the warmer then sends none of its own)
  get sentPx() { return sent; },
  // something else sent this much in this frame (another player's car on its way to the card, main.js): counted
  // with the queue's own, so the warmer sends no picture on top of it
  tell(px) { sent += px || 1; },
};
