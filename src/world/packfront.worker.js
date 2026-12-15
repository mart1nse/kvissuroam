// Packs a painted page (RGBA, rows top to bottom) into BC1 (DXT1) blocks with its mipmaps, for src/world/packfront.js.
// The rows are stored bottom first, as a compressed picture is not turned over on its way to the card while a canvas
// is (flipY), so the page's uvs stay as they are. The mipmaps are averaged in linear light, as the card's own are for
// an sRGB picture. A level is made only while both sides are a multiple of 4 (see packfront.js).
import { bc1, mipLevels } from './bc1.js';

self.onmessage = (e) => {
  const { id, w, h, data } = e.data;
  try {
    const levels = mipLevels(new Uint8Array(data), w, h);
    const out = levels.map((l) => ({ width: l.w, height: l.h, data: bc1(l.px, l.w, l.h) }));
    self.postMessage({ id, levels: out }, out.map((l) => l.data.buffer));
  } catch (err) {
    self.postMessage({ id, error: String(err) });
  }
};
