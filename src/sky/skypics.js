// The sky's pictures (the clouds' light and cover, the high layers): fetched, unpacked and packed for the card in a worker, and
// handed over one at a time. `skyPics(url, onPicture, onDone)`; a page whose browser has no worker or canvas there keeps a clear sky.
import * as THREE from 'three';

let worker = null, kind = '';
const asks = new Map();
export function skyPicsKind(renderer) {
  const has = (k) => renderer.extensions.has(k);
  kind = has('EXT_texture_compression_rgtc') ? 'bc5' : has('WEBGL_compressed_texture_etc') ? 'eac' : '';
}
// (whether this card takes them packed, a byte a dot: a picture of 16 megapixels is for such a card alone)
export const skyPacked = () => kind !== '';
function start() {
  worker = new Worker(new URL('./skypics.worker.js', import.meta.url), { type: 'module' });
  worker.onmessage = (e) => {
    const m = e.data, ask = asks.get(m.url);
    if (m.error) { console.warn('sky pictures:', m.error); asks.delete(m.url); return; }
    if (m.done) { asks.delete(m.url); ask?.done?.(m.info); if (!asks.size) { worker.terminate(); worker = null; } return; }
    const L = m.levels;
    const t = kind ? new THREE.CompressedTexture(L, L[0].width, L[0].height, kind === 'bc5' ? THREE.RED_GREEN_RGTC2_Format : THREE.RG11_EAC_Format, THREE.UnsignedByteType)
      : new THREE.DataTexture(L[0].data, L[0].width, L[0].height, THREE.RGFormat, THREE.UnsignedByteType);
    if (!kind) t.mipmaps = L;
    t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.flipY = false; t.unpackAlignment = 1;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
    t.name = `sky ${m.name}`;
    // (the page's copy goes once the card has it)
    t.onUpdate = () => { t.onUpdate = null; t.mipmaps = []; if (t.image?.data) t.image = { width: L[0].width, height: L[0].height, data: null }; t.source.dataReady = false; };
    ask?.pic(m.name, t, m.info);
  };
}
export function skyPics(url, pic, done) {
  if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined') return;
  try { if (!worker) start(); } catch (err) { console.warn('sky pictures: no worker', err); return; }
  asks.set(url, { pic, done });
  worker.postMessage({ url, kind });
}
