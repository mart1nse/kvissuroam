// Unpacks a file of the sky's pictures (tools/sky/pack.py: grey pictures one after another, a list of them at its head) and packs
// them two and two for the graphics card (rgpack.js). Nothing of it is done on the page.
import '../surefetch.js';
import { packPair, plainPair } from './rgpack.js';

async function grey(blob) {
  const bmp = await createImageBitmap(blob), w = bmp.width, h = bmp.height;
  const cv = new OffscreenCanvas(w, h), g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(bmp, 0, 0); bmp.close();
  const px = g.getImageData(0, 0, w, h).data, out = new Uint8Array(w * h);
  for (let i = 0; i < out.length; i++) out[i] = px[i * 4];
  return { w, h, v: out };
}

self.onmessage = async (e) => {
  const { url, kind } = e.data;
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${url}: ${r.status}`);
    const buf = await r.arrayBuffer(), n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n)));
    let at = 4 + n;
    const pics = {};
    for (const [name, size] of head.pics) { pics[name] = new Blob([new Uint8Array(buf, at, size)], { type: 'image/webp' }); at += size; }
    for (const [name, a, b] of head.pairs) {
      const [p, q] = [await grey(pics[a]), await grey(pics[b])];
      const levels = (kind ? packPair : plainPair)(p.v, q.v, p.w, p.h, kind);
      self.postMessage({ url, name, levels, info: head.info }, levels.map((l) => l.data.buffer));
    }
    self.postMessage({ url, done: true, info: head.info });
  } catch (err) { self.postMessage({ url, error: String(err) }); }
};
