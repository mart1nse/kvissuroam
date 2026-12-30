// The new sky as src/main.js asks for it (src/city.js NEW_SKY): the sky itself, the clouds that stand in it and the scraps at the
// treetops, their pictures fetched and packed for the card on the side. A city that has it exports this from its src/cities/ file.
import { createRealSky, LAYERS } from './realsky.js';
import { createRealClouds } from './realclouds.js';
import { createGreatClouds, KINDS } from './greatclouds.js';
import { DREAM, VISION, GALAXY } from './dreamclouds.js';
import { STAR_CLOUDS, STAR_PICS } from './starclouds.js';
import { scud } from './scud.js';
import { skyPics, skyPicsKind, skyPacked } from './skypics.js';
import { createStyles, STYLES } from './styles.js';
import { createThemeLook } from './themes.js';
import { SKY_KEPT } from '../city.js';
import { jobs } from '../jobs.js';
import { packedSteps } from '../ktx2.js';
import * as THREE from 'three';

export { createRealSky };
export { hazeBySun, HAZE_MEAN } from './haze.js';
export { skyPick, skyList, skyKeep, skyTry, createSkyPill } from './skypill.js';

const DIR = `${import.meta.env.BASE_URL}data/sky/`;
const clear = () => { const t = new THREE.DataTexture(new Uint8Array(4), 1, 1); t.needsUpdate = true; return { value: t }; };

// send: a picture to the card (main.js sendTex); phone: the pictures at half size and fewer clouds; look: the style a page opens
// with and how much of the old sky's colours is in the evening (styles.js); fine: a computer with a card of its own, which has the galaxy's clouds twice
// as fine each way (`-l`, 50 MB on the card for 17: Martin, 30 Dec 2026, "make all it (so basically hole sky) sharper, with better reso")
export function createNewSky(renderer, scene, { phone = false, fine = false, send, look = {} }) {
  const clouds = createRealClouds(scene, { phone }), U = clouds.uniforms, L = LAYERS.uLay.value, end = phone ? '-s' : '';
  const pics = { tA: clear(), tB: clear(), tC: clear() };      // (one set for the clouds and the scraps)
  Object.assign(U, pics); Object.assign(clouds.mesh.material.uniforms, pics);
  if (phone) L.w = 0;
  let layers = false, was = 0;
  skyPicsKind(renderer);
  skyPics(`${DIR}layers${end}.bin`, (name, t) => {
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = phone ? 2 : 4; t.needsUpdate = true;      // (8 until 28 Dec 2026: a quarter of a point of 255 apart, a sixth of the sky's cost)
    send(t); LAYERS[name === 'L' ? 'tL' : 'tM'].value = t;
  }, () => { layers = true; });
  skyPics(`${DIR}clouds${end}.bin`, (name, t) => { t.anisotropy = 1; t.needsUpdate = true; send(t); pics[`t${name}`].value = t; }, (info) => { clouds.ready(info); });
  // (the great clouds' three pictures come last, 5 MB each on a computer's card: one after another in the queue, 2 MB a step while somebody drives)
  const great = createGreatClouds(scene), greatPics = [], G = great.uniforms;
  // (only once a style has any or somebody puts one in: Riga's galaxies have none, 17 MB of a computer's card and 4 of a phone's)
  let greats = false;
  const greatSoon = (want) => {
    if (greats || !(want || STYLES[styles.style].great.some((v, i) => i < KINDS.length && v > 0))) return;
    greats = true;
    skyPics(`${DIR}great${end}.bin`, (name, t) => { t.anisotropy = 1; t.needsUpdate = true; greatPics.push([name, t]); }, (info) => jobs.add(function* () {
      for (const [name, t] of greatPics.splice(0)) { if (jobs.live) yield* packedSteps(renderer, t); else send(t); G[`t${name}`].value = t; yield 'frame'; }
      great.ready(info);
    }, 'the great clouds'));
  };
  // (the dream clouds of Riga's skies out of this world, their mesh and three pictures: only once a style that has some is on. A page that never
  // sees one holds and fetches nothing of them)
  const sets = [['dream', DREAM, null], ['vision', VISION, null], ['galaxy', GALAXY, null]];      // (a set's name in a style and its file's, what stands in it, the mesh once there is one)
  const dreamSoon = () => {
    if (SKY_KEPT) return;
    for (const set of sets) {
      const [key, what] = set;
      if (set[2] || !STYLES[styles.style][key]) continue;
      const made = set[2] = createGreatClouds(scene, what), got = [], D = made.uniforms;
      skyPics(`${DIR}${key}${key === 'galaxy' && fine && skyPacked() ? '-l' : end}.bin`, (name, t) => { t.anisotropy = 1; t.needsUpdate = true; got.push([name, t]); }, (info) => jobs.add(function* () {
        for (const [name, t] of got.splice(0)) { if (jobs.live) yield* packedSteps(renderer, t); else send(t); D[`t${name}`].value = t; yield 'frame'; }
        made.ready(info);
      }, 'the dream clouds'));
      styles.tell();
    }
  };
  // (Riga's clouds of stars, two pictures of a megapixel: with the first style that has them; before the sky's drawing knows of them they are on the card)
  let stars = 0;
  const starsSoon = () => {
    if (stars || !STAR_CLOUDS || !(STYLES[styles.style].galaxy)) return;
    stars = 1;
    skyPics(`${DIR}stars${end}.bin`, (name, t) => { if (name === 'T') { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = phone ? 1 : 2; } else t.anisotropy = 1; t.needsUpdate = true; send(t); STAR_PICS[`t${name}`].value = t; }, () => { stars = 2; });
  };
  // (the moon's face, 60 KB, a third of a megabyte on the card: only once a style with a moon in the sun's place is on. It comes in with the disc
  // as it is; behind the loading bar on a page that opens with one)
  let moon = false;
  const moonSoon = () => {
    if (moon || SKY_KEPT || !(STYLES[styles.style].fxC?.[0] > 0)) return;
    moon = true;
    skyPics(`${DIR}moon${end}.bin`, (name, t) => { t.anisotropy = 1; t.needsUpdate = true; send(t); LAYERS.tN.value = t; LAYERS.uFace.value.x = 1; });
  };
  const kindOf = (k) => (k.startsWith('g_') ? KINDS.indexOf(k.slice(2)) : -1);      // (a slider each: g_storm, g_mares ...)
  const want = { ccum: SKY_KEPT ? 0.9 : 0.7, calto: L.x, ccir: L.y, sky: 0, skyold: 0.6, ...look };
  // (what stands outside the sky and takes its colour from the style: main.js's `skyTonePut`, told by `tones` below)
  // (for a place's own look, src/placelook.js: which style is on, whether it stands, and `leaving`, asked just before it changes)
  const styleNow = { list: STYLES, get at() { return styles; }, still: () => styles.still, leaving: null };
  let told = null, again = null, heaps = 1, theme = null;
  // (where the sky keeps its colour the clouds take theirs from the old sky's, and there is no other style to pick)
  if (SKY_KEPT) { want.sky = 0; want.skyold = 1; }
  const styles = createStyles({ style: want.sky, old: want.skyold, change: (t) => { KINDS.forEach((_, i) => great.put(i, t.great[i])); for (const [key, what, made] of sets) if (made) what.KINDS.forEach((_, i) => made.put(i, t[key][i])); clouds.amount = want.ccum * (heaps = t.great[KINDS.length]); told?.(t); }, settled: () => again?.() });
  moonSoon(); greatSoon(); dreamSoon(); starsSoon();
  return {
    clouds, great, scud: scud(pics),
    // the look's values: how much cumulus, altocumulus and cirrus
    has: (k) => (k in want && !(SKY_KEPT && k.startsWith('sky'))) || kindOf(k) >= 0, get: (k) => (kindOf(k) >= 0 ? great.get(kindOf(k)) : want[k]),
    put(k, v) {
      if (kindOf(k) >= 0) { if (v > 0) greatSoon(true); great.put(kindOf(k), v); return; }
      if (k === 'sky' || k === 'skyold') { const s = styles.style; if (k === 'sky' && Math.round(v) !== s) styleNow.leaving?.(); styles.set(k === 'sky' ? v : s, k === 'skyold' ? v : styles.old, was > 0); want.sky = styles.style; want.skyold = styles.old; moonSoon(); greatSoon(); dreamSoon(); starsSoon(); if (s !== styles.style) theme?.wear(styles.style, was > 0); return; }
      want[k] = Math.min(1, Math.max(0, v)); if (k === 'ccum') clouds.amount = want.ccum * heaps; else if (k === 'calto') L.x = want.calto; else L.y = want.ccir;
    },
    // the styles' names, and who is told of their colours: change(tone) as they move, settled() when they stand
    names: STYLES.map((s) => s.name), styles, styleNow,
    tones(change, settled) { told = change; again = settled; styles.tell(); },
    // what a style changes outside the sky (its `look`, themes.js): the page's values by name, to read and to put; hand(name): somebody puts one himself
    dress(get, put) { theme = createThemeLook(get, put); theme.wear(styles.style, false); if (STYLES[styles.style].look) styles.again(); },
    hand(name) { theme?.hand(name); },
    update(camera, elapsed, world, sky) {
      const dt = Math.min(0.1, Math.max(0, elapsed - was)); was = elapsed;
      if (layers && L.z < 1) L.z = Math.min(1, L.z + dt / 1.2);      // (the high clouds come in over a second)
      if (stars > 1 && STAR_PICS.uStars.value < 1) STAR_PICS.uStars.value = Math.min(1, STAR_PICS.uStars.value + dt / 3);
      U.uAmber.value = G.uAmber.value = sky.material.uniforms.uAmber.value;
      theme?.step(dt); styles.step(dt);
      clouds.update(camera, elapsed, world); great.update(camera, elapsed, world);
      for (const set of sets) if (set[2]) { set[2].uniforms.uAmber.value = U.uAmber.value; set[2].update(camera, elapsed, world); }
    },
  };
}
