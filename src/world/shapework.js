// Asks the browser's other core for a shape (src/world/shapes.worker.js has the kinds; Martin, 22 Dec 2026: "smooth playing on a
// variety of devices"; `?shapework=0` the page makes them itself). In a queued job:
//   const a = askShape({ kind: 'pave', ... }, [buffers handed over]);
//   while (a.got === undefined) { yield 'wait'; waitedOut(a); }
//   const lists = a.got || (yield* theSameOnThePage());       // (null: no worker here, or it failed: the page's own way)
// Many may be asked for at once: they are made one after another there. A worker that fails or is silent for 20 s of frames is
// not asked again; one with nothing to do for half a minute goes, its memory with it.
const SILENT = 20000, IDLE = 30000;             // (ms)
const asked = new Map();
let worker = null, rest = 0, id = 0, off = typeof Worker === 'undefined' || (typeof location !== 'undefined' && /[?&]shapework=0/.test(location.search));
export const shapeWork = { get on() { return !off; }, done: 0, ms: 0, waited: 0, get waiting() { return asked.size; } };

function giveUp(why) {
  if (!off) console.warn('shape worker: the page makes its shapes itself from now on:', why);
  off = true;
  for (const a of asked.values()) a.got = null;
  asked.clear();
  worker?.terminate(); worker = null;
}
function start() {
  worker = new Worker(new URL('./shapes.worker.js', import.meta.url), { type: 'module' });
  worker.onerror = (e) => { e.preventDefault?.(); giveUp(e.message || 'error'); };
  worker.onmessage = ({ data }) => {
    const a = asked.get(data.id);
    asked.delete(data.id);
    if (data.err) { if (a) a.got = null; giveUp(data.err); return; }
    shapeWork.done++; shapeWork.ms += data.ms;
    if (a) { shapeWork.waited += performance.now() - a.t; a.got = data.got; }
    clearTimeout(rest);
    rest = setTimeout(() => { if (!asked.size) { worker?.terminate(); worker = null; } }, IDLE);
  };
}
export function askShape(q, transfer = []) {
  const a = { got: undefined, t: performance.now(), quiet: 0, last: 0, n: shapeWork.done };
  if (off) { a.got = null; return a; }
  try {
    if (!worker) start();
    q.id = ++id;
    asked.set(q.id, a);
    worker.postMessage(q, transfer);
  } catch (err) { giveUp(err); a.got = null; }
  return a;
}
// (asked every frame while waiting: only time in which frames ran and no other shape came counts, not a tab in the background)
export function waitedOut(a) {
  if (a.got !== undefined) return;
  const t = performance.now();
  if (a.n !== shapeWork.done) { a.n = shapeWork.done; a.quiet = 0; }
  a.quiet += Math.min(200, t - (a.last || t)); a.last = t;
  if (a.quiet > SILENT) { giveUp('no answer'); a.got = null; }
}
