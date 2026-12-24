// One KTX2 loader for the page (the ground photos, src/world/terrain.js, and the car bodies, src/cars/models/glbbody.js):
// three warns of several, each with workers of its own. The worker count is the most anyone asked for before the first
// file (the workers start then).
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';
import { jobs } from './jobs.js';

let loader = null, workers = 0;
// the page's loader if somebody made it already (the ground's photos do, as the page starts), else null
export const ktx2Ready = () => loader;
export function sharedKtx2(renderer, want = 1) {
  if (!loader) {
    loader = new KTX2Loader().setTranscoderPath(`${import.meta.env.BASE_URL}basis/`);
    loader.detectSupport(renderer);
  }
  if (want > workers) { workers = want; loader.setWorkerLimit(want); }
  return loader;
}

// A big packed picture to the graphics card in steps of some 2 MB, for a queued job: `yield* packedSteps(renderer, tex)`. The far
// ground's photo is 22 MB with its smaller copies, and in one go it was a step of 71 ms on the way out of the garage
// (23 Dec 2026). three.js makes the room for it and takes no data (`dataReady`); the rows are then written here. A picture
// that is not packed on this card (no format here for it) goes whole, as before, and so does any while nobody drives.
// (the formats as the card has them for a picture in sRGB: BC1, BC3, BC7, ETC2 with and without alpha, ASTC 4 x 4)
const SRGB_OF = { 33776: 35916, 33777: 35917, 33779: 35919, 36492: 36493, 37492: 37493, 37496: 37497, 37808: 37840 };
// (two channels of plain numbers, the sky's: BC5, EAC)
const RG = new Set([36285, 37490]);
export function* packedSteps(renderer, tex, bytes = 2e6) {
  const F = !tex.isCompressedTexture ? 0 : tex.colorSpace === 'srgb' ? SRGB_OF[tex.format] : RG.has(tex.format) ? tex.format : 0, L = tex.mipmaps;
  if (!F || !L.length || L[0].data.byteLength < bytes || !jobs.live) { jobs.upload(tex); return; }
  const gl = renderer.getContext(), sent = tex.onUpdate;
  tex.onUpdate = null; tex.source.dataReady = false;
  jobs.upload(tex);
  tex.source.dataReady = true;
  const id = renderer.properties.get(tex).__webglTexture;
  let n = 0;
  for (let i = 0; i < L.length; i++) {
    const m = L[i], rows = Math.ceil(m.height / 4), row = m.data.byteLength / rows, many = Math.max(1, Math.floor(bytes / row));
    for (let y = 0; y < rows; y += many) {
      const to = Math.min(rows, y + many);
      if (n && n + (to - y) * row > bytes) { yield 'frame'; n = 0; }
      renderer.state.bindTexture(gl.TEXTURE_2D, id);
      gl.compressedTexSubImage2D(gl.TEXTURE_2D, i, 0, y * 4, m.width, Math.min(m.height, to * 4) - y * 4, F, m.data.subarray(y * row, to * row));
      n += (to - y) * row;
    }
  }
  renderer.state.unbindTexture();
  sent?.(tex);
}
