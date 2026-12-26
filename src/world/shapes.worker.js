// Shapes made on the browser's other core (src/world/shapework.js asks): numbers in, lists of numbers out. What is made here has
// a file of its own that knows neither three.js nor the page, so the page can make the same where a worker cannot.
import { ShapeUtils } from 'three/src/extras/ShapeUtils.js';
import { wholeTile } from './tln/pavetile.js';
import { wholeWear } from './wear/shape.js';

const KINDS = {
  pave: (q) => wholeTile(q, ShapeUtils.triangulateShape),
  wear: wholeWear,
};
// every list in an answer goes over whole, not copied
function lists(o, out) {
  for (const k in o) { const v = o[k]; if (ArrayBuffer.isView(v)) out.push(v.buffer); else if (v && typeof v === 'object' && !Array.isArray(v)) lists(v, out); }
  return out;
}
self.onmessage = ({ data: q }) => {
  const t = performance.now();
  try {
    const got = KINDS[q.kind](q);
    self.postMessage({ id: q.id, got, ms: performance.now() - t }, lists(got, []));
  } catch (err) { self.postMessage({ id: q.id, err: String(err?.stack || err) }); }
};
