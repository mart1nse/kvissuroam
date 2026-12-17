// One KTX2 loader for the page (the ground photos, src/world/terrain.js, and the car bodies, src/cars/models/glbbody.js):
// three warns of several, each with workers of its own. The worker count is the most anyone asked for before the first
// file (the workers start then).
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader.js';

let loader = null, workers = 0;
export function sharedKtx2(renderer, want = 1) {
  if (!loader) {
    loader = new KTX2Loader().setTranscoderPath(`${import.meta.env.BASE_URL}basis/`);
    loader.detectSupport(renderer);
  }
  if (want > workers) { workers = want; loader.setWorkerLimit(want); }
  return loader;
}
