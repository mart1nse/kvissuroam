// Unpacks a tree's file (tools/trees/build.py: four grey pictures and the tree's lists) and packs the pictures two and two for the
// graphics card (src/sky/rgpack.js), off the page. The leaves' cover keeps its share in the smaller copies: averaged as it is, a leaf
// among gaps falls under the cut a few copies down and the crown thins to its stems.
import '../surefetch.js';
import { packPair, plainPair } from '../sky/rgpack.js';

async function grey(blob) {
  const bmp = await createImageBitmap(blob), w = bmp.width, h = bmp.height;
  const cv = new OffscreenCanvas(w, h), g = cv.getContext('2d', { willReadFrequently: true });
  g.drawImage(bmp, 0, 0); bmp.close();
  const px = g.getImageData(0, 0, w, h).data, out = new Uint8Array(w * h);
  for (let i = 0; i < out.length; i++) out[i] = px[i * 4];
  return { w, h, v: out };
}
const CUT = 112;                       // (of 255: the programs cut there, src/trees/skin.js)
// how much of the leaves' part (its left three quarters) is over the cut
function share(v, w, h, k) {
  const W = (w * 0.75) | 0, cut = CUT / k; let n = 0;
  for (let y = 0; y < h; y++) for (let i = y * w, e = i + W; i < e; i++) if (v[i] > cut) n++;
  return n / (W * h);
}
function keepCover(v, w, h, want) {
  let lo = 0.6, hi = 3;
  for (let i = 0; i < 9; i++) { const m = (lo + hi) / 2; if (share(v, w, h, m) < want) lo = m; else hi = m; }
  const k = (lo + hi) / 2, W = (w * 0.75) | 0;
  for (let y = 0; y < h; y++) for (let i = y * w, e = i + W; i < e; i++) v[i] = Math.min(255, v[i] * k);
}

self.onmessage = async (e) => {
  const { url, kind } = e.data;
  try {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`${url}: ${r.status}`);
    const buf = await r.arrayBuffer(), n = new DataView(buf).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n)));
    let at = 4 + n;
    const blobs = head.pics.map((size) => { const b = new Blob([new Uint8Array(buf, at, size)], { type: 'image/webp' }); at += size; return b; });
    const lists = {};
    for (const k in head.mesh) { lists[k] = buf.slice(at, at + head.mesh[k][0]); at += head.mesh[k][0]; }
    if (!blobs.length) { delete head.pics; self.postMessage({ url, head, lists }, Object.values(lists)); return; }      // (an open form of a kind: that kind's own pictures)
    const [cover, light, tone, tilt] = await Promise.all(blobs.map(grey)), pack = kind ? packPair : plainPair;
    if (head.plain) {                  // (the old trees' bark, tools/trees/oldbark.py: two pairs with no leaves in them)
      const a = pack(cover.v, light.v, cover.w, cover.h, kind), b = pack(tone.v, tilt.v, tone.w, tone.h, kind);
      self.postMessage({ url, head: { size: cover.h }, a, b }, [...a.map((l) => l.data.buffer), ...b.map((l) => l.data.buffer)]); return;
    }
    const want = share(cover.v, cover.w, cover.h, 1);
    const a = pack(cover.v, light.v, cover.w, cover.h, kind, (v, _, w, h) => keepCover(v, w, h, want)), b = pack(tone.v, tilt.v, tone.w, tone.h, kind);
    delete head.pics;
    self.postMessage({ url, head, lists, a, b }, [...Object.values(lists), ...a.map((l) => l.data.buffer), ...b.map((l) => l.data.buffer)]);
  } catch (err) { self.postMessage({ url, error: String(err) }); }
};
