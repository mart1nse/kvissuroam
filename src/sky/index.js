// The new sky as src/main.js asks for it (src/city.js NEW_SKY): the sky itself, the clouds that stand in it and the scraps at the
// treetops, their pictures fetched and packed for the card on the side. A city that has it exports this from its src/cities/ file.
import { createRealSky, LAYERS } from './realsky.js';
import { createRealClouds } from './realclouds.js';
import { scud } from './scud.js';
import { skyPics, skyPicsKind } from './skypics.js';
import { createStyles, STYLES } from './styles.js';
import * as THREE from 'three';

export { createRealSky };
export { hazeBySun, HAZE_MEAN } from './haze.js';
export { skyPick, createSkyPill } from './skypill.js';

const DIR = `${import.meta.env.BASE_URL}data/sky/`;
const clear = () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return { value: t }; };

// send: a picture to the card (main.js sendTex); phone: the pictures at half size and fewer clouds; look: the style a page opens
// with and how much of the old sky's colours is in the evening (styles.js)
export function createNewSky(renderer, scene, { phone = false, send, look = {} }) {
  const clouds = createRealClouds(scene, { phone }), U = clouds.uniforms, L = LAYERS.uLay.value, end = phone ? '-s' : '';
  const pics = { tA: clear(), tB: clear(), tC: clear() };      // (one set for the clouds and the scraps)
  Object.assign(U, pics); Object.assign(clouds.mesh.material.uniforms, pics);
  if (phone) L.w = 0;
  let layers = false, was = 0;
  skyPicsKind(renderer);
  skyPics(`${DIR}layers${end}.bin`, (name, t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = phone ? 2 : 8; t.needsUpdate = true;
    send(t); LAYERS[name === 'L' ? 'tL' : 'tM'].value = t;
  }, () => { layers = true; });
  skyPics(`${DIR}clouds${end}.bin`, (name, t) => { t.anisotropy = 1; t.needsUpdate = true; send(t); pics[`t${name}`].value = t; }, (info) => { clouds.ready(info); });
  const want = { ccum: 0.7, calto: 0.62, ccir: 0.75, sky: 0, skyold: 0.6, ...look };
  // (what stands outside the sky and takes its colour from the style: main.js's `skyTonePut`, told by `tones` below)
  let told = null, again = null;
  const styles = createStyles({ style: want.sky, old: want.skyold, change: (t) => told?.(t), settled: () => again?.() });
  return {
    clouds, scud: scud(pics),
    // the look's values: how much cumulus, altocumulus and cirrus
    has: (k) => k in want, get: (k) => want[k],
    put(k, v) {
      if (k === 'sky' || k === 'skyold') { styles.set(k === 'sky' ? v : styles.style, k === 'skyold' ? v : styles.old, was > 0); want.sky = styles.style; want.skyold = styles.old; return; }
      want[k] = Math.min(1, Math.max(0, v)); if (k === 'ccum') clouds.amount = want.ccum; else if (k === 'calto') L.x = want.calto; else L.y = want.ccir;
    },
    // the styles' names, and who is told of their colours: change(tone) as they move, settled() when they stand
    names: STYLES.map((s) => s.name), styles,
    tones(change, settled) { told = change; again = settled; styles.tell(); },
    update(camera, elapsed, world, sky) {
      const dt = Math.min(0.1, Math.max(0, elapsed - was)); was = elapsed;
      if (layers && L.z < 1) L.z = Math.min(1, L.z + dt / 1.2);      // (the high clouds come in over a second)
      U.uAmber.value = sky.material.uniforms.uAmber.value;
      styles.step(dt);
      clouds.update(camera, elapsed, world);
    },
  };
}
