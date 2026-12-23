// Packs a painted page (RGBA, rows top to bottom) into BC1 (DXT1) blocks, or ETC2 for a phone's card, with its mipmaps, for src/world/packfront.js.
// The rows are stored bottom first, as a compressed picture is not turned over on its way to the card while a canvas
// is (flipY), so the page's uvs stay as they are. The mipmaps are averaged in linear light, as the card's own are for
// an sRGB picture. A level is made only while both sides are a multiple of 4 (see packfront.js).
// And paints the page first where the painters only noted down what is to be painted (`list`, src/world/paper.js); without
// `pack` (a card that reads neither kind) the painted page goes back as it is.
import { bc1, mipLevels } from './bc1.js';
import { etc2 } from './etc2.js';
import { replay } from './paper.js';

let sheet = null, ctx = null;                    // one canvas, used again: a phone's browser lets go of old ones late
const tiles = new Map();
function tile(k) {
  const t = tiles.get(k);
  if (!t.cv) { t.cv = new OffscreenCanvas(t.w, t.h); t.cv.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(t.data), t.w, t.h), 0, 0); t.data = null; }
  return t.cv;
}
function paint(list, w, h) {
  if (!sheet) { sheet = new OffscreenCanvas(w, h); ctx = sheet.getContext('2d', { willReadFrequently: true }); } else { sheet.width = w; sheet.height = h; }      // (a new size empties it)
  replay(ctx, list, tile);
}

self.onmessage = (e) => {
  const { id, w, h, kind, list, pack } = e.data;
  try {
    let { data } = e.data;
    for (const t of e.data.tiles || []) tiles.set(t.k, t);
    if (list) {
      paint(list, w, h);
      if (!pack) { const picture = sheet.transferToImageBitmap(); self.postMessage({ id, picture }, [picture]); return; }
      data = ctx.getImageData(0, 0, w, h).data.buffer;
    }
    const levels = mipLevels(new Uint8Array(data), w, h);
    const out = levels.map((l) => ({ width: l.w, height: l.h, data: (kind === 'etc2' ? etc2 : bc1)(l.px, l.w, l.h) }));
    self.postMessage({ id, levels: out }, out.map((l) => l.data.buffer));
  } catch (err) {
    self.postMessage({ id, error: String(err) });
  }
};
