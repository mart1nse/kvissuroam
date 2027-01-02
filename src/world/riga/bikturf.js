// The picture everything on the banks inside the rallycross track's bends lies in: lorry tyres' tread and side walls, turf, its ragged edge over the field, tufts and hanging grass, each
// modelled and rendered by Blender (tools/riga/bikernieki/blender/rxturf.py; Martin, 29 Dec 2026: "a bit omre realism if at all possible ... the tires, the grass ontop of it, make it look
// real and the transition over to the field"). One paint for all of it, so a bay of tyres, earth and grass is one drawing.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { DATA } from '../../city.js';
import { leafPicture } from '../leafpic.js';
import { ownPicture } from '../tln/bake.js';
import { oneGo } from '../../still.js';

const NOR = THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0');      // (a blade is lit alike from both its sides)

export const askTurf = (phone) => atlas('rxturf', [1.4, 1.42, 1.4], phone);
// (and what stands beside both tracks: cloth, worn paint, zinc, old boards, flags: blender/gear.py; a corner's colour paints it)
export const askGear = (phone) => atlas('bikgear', [1.25, 1.25, 1.25], phone, 'rxgear');
// (and the drift loop's long concrete wall, from nearly clean to black with rubber, and what lies heaped at its foot: blender/loopmarks.py)
export const askLoop = (phone) => atlas('bikloop', [1.35, 1.35, 1.35], phone);

// The fence on that wall: a tile of chain link, and a twisted rope of wire over a pipe, each in the middle of a clear band. Laid on by how much of a dot they cover, from the card's own
// smaller copies, so far off they are a thin veil: cut out, or as shapes, wires of a few millimetres would blink
export function* askWire(phone) {
  for (const w of ['bikwire', 'bikrope'].map((n) => want(n))) {
    const t = yield* came(w, phone);
    if (t) ownPicture(w.n, () => { const m = new THREE.MeshLambertMaterial({ vertexColors: true, map: t, transparent: true, depthWrite: false, side: THREE.DoubleSide }); oneGo(m); return m; });
    yield;
  }
}
// what is sprayed on the loop's tarmac (bikrx.js lays it); half as fine on a phone
export const askSpray = (phone) => came(want('bikspray', phone ? { resizeWidth: 512, resizeHeight: 256, resizeQuality: 'medium' } : null), phone);

// a picture with a clear ground, asked for at once and waited for; null if it did not come
function want(n, size = null) {
  const w = { n, img: undefined };
  fetch(`${DATA}bake/${n}.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(r.status)))).then((b) => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none', ...size }))
    .then((img) => { w.img = img; }, (e) => { w.img = null; console.warn(n, e.message || e); });
  return w;
}
function* came(w, phone) {
  while (w.img === undefined) yield 'wait';
  if (!w.img) return null;
  const t = new THREE.Texture(w.img);
  t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; if (w.n === 'bikwire') t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = phone ? 2 : 8; t.name = w.n; t.needsUpdate = true;
  jobs.upload(t);
  yield;
  return t;
}

function* atlas(name, light, phone, part = name) {
  const got = { map: null, nor: null, wait: 2 }, end = (e) => { got.wait--; if (e) console.warn(name, e.message || e); };
  leafPicture(`${DATA}bake/${name}.webp`, 1024, 2048, phone).then((t) => { got.map = t; end(); }, end);
  // (how the tread, the letters, the turf, a fold stand up: a computer's)
  if (phone) got.wait--;
  else fetch(`${DATA}bake/${name}-n.webp`).then((r) => (r.ok ? r.blob() : Promise.reject(new Error(r.status)))).then((b) => createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))
    .then((img) => { const t = new THREE.Texture(img); t.flipY = false; t.needsUpdate = true; got.nor = t; end(); }, end);
  while (got.wait) yield 'wait';
  if (!got.map) return;
  for (const t of [got.map, got.nor]) if (t) { t.wrapS = THREE.RepeatWrapping; t.anisotropy = phone ? 2 : 8; t.name = name; yield 'frame'; jobs.upload(t); yield; }
  ownPicture(part, () => {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, map: got.map, normalMap: got.nor, color: new THREE.Color(...light), alphaTest: 0.42, side: THREE.DoubleSide });
    m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', NOR); };
    m.customProgramCacheKey = () => 'rxturf';                              // (one program for both)
    return m;
  });
}
