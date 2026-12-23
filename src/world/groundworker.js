// Paints a map square's ground pictures away from the page: its roads (the strokes roadtex.js noted down, strokes.js) and its mask
// (groundmask.js). Asked by groundfar.js; an answer is three pictures handed over whole, nothing copied.
import { replay } from './strokes.js';
import { wholeMask } from './groundmask.js';

const kept = {};                                 // one canvas a size, used again: a phone's browser lets go of old ones late
function canvas(n, q) {
  const cv = kept[n] ??= new OffscreenCanvas(n, n), ctx = cv.getContext('2d', { willReadFrequently: true }), k = n / q.S;
  ctx.setTransform(k, 0, 0, k, -q.x0 * k, -q.z0 * k);       // (as roadtex.js `canvas`)
  ctx.globalCompositeOperation = 'source-over';
  ctx.lineCap = ctx.lineJoin = 'round';
  return [cv, ctx];
}
onmessage = ({ data: q }) => {
  try {
    const t0 = performance.now();
    const n = q.size, k = n / q.S;
    const [cv, ctx] = canvas(n, q);
    replay(ctx, q.cover);
    const img = ctx.getImageData(0, 0, n, n).data;
    const px = wholeMask(q, (i, j) => img[(Math.floor((j + 0.5) * k) * n + Math.floor((i + 0.5) * k)) * 4] > 90);
    const cover = cv.transferToImageBitmap();
    const [tv, tctx] = canvas(n / 2, q);
    replay(tctx, q.tone);
    const tone = tv.transferToImageBitmap();
    postMessage({ id: q.id, px, cover, tone, ms: performance.now() - t0 }, [px.buffer, cover, tone]);
  } catch (err) { postMessage({ id: q.id, err: String(err?.stack || err) }); }
};
