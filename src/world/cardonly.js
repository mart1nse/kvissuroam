// Models whose own copy the page lets go once the graphics card has them (phones; Martin, 10 Dec 2026: his son's
// iPhone 13 reloading on the Toomemägi lap).
//
// three.js keeps every model's corners, normals and triangle lists in the page after sending them to the graphics
// card, so a model is held twice. An emulated iPhone 13 on a timed lap of Toomemägi held about 420 MB of the page's
// own memory and 490 MB on the card (tools/phone-lap-memory.cjs track=toome): the lap folds round Tartu's centre, so
// everything near it stays. For a model that never changes once built and that nothing reads back (the map squares'
// houses, the far ground, the lap's kerbs) the page's copy is dropped as soon as it is on the card, as
// src/world/parked.js and src/race/lapline.js already do for their own.
//
// Only for such models: one whose corners are changed later, read again (a click on it, a copy made of it), or that
// is thrown away and shown again, must not come here (three.js would have nothing to send it from). Its bounds are
// worked out first, for the culling that would otherwise read the corners later.
// (?cardonly=0: kept, for comparing)
import * as THREE from 'three';

let on = false;
export function setCardOnly(v) { on = !!v && new URLSearchParams(location.search).get('cardonly') !== '0'; }
// (a place that rests while the car is far, src/world/farplace.js, puts the numbers aside as they go: a Blob, which the
// browser keeps outside the page's memory, to have something to send the card again)
const aside = new WeakMap();                     // list -> { of: its kind, blob }
export function keepAside(geo) { for (const a of [...Object.values(geo.attributes), geo.index]) { const l = a && (a.isInterleavedBufferAttribute ? a.data : a); if (l && !aside.has(l)) aside.set(l, { of: null, blob: null }); } }
export const asideOf = (l) => aside.get(l);
export function letGo() {
  const k = aside.get(this);
  if (k && k.blob === null && this.array) { k.of = this.array.constructor; k.blob = new Blob([this.array]); }
  gone(this);
}
// (what sort of numbers they were stays known: src/firstdraw.js)
export function gone(l) { if (l.array) l.madeOf = l.array.constructor; l.array = null; }
// (index false: its triangle list is shared with other models and stays)
export function cardOnly(geo, { index = true } = {}) {
  if (!on || !geo?.attributes?.position) return geo;
  if (!geo.boundingSphere) geo.computeBoundingSphere();
  if (!geo.boundingBox) geo.computeBoundingBox();
  for (const a of [...Object.values(geo.attributes), index ? geo.index : null]) if (a) (a.isInterleavedBufferAttribute ? a.data : a).onUpload(letGo);
  return geo;
}
// Three byte figures a corner (a normal, a colour) laid out four bytes apart, `list` with four a corner: Apple's cards (Metal)
// take no list whose steps are not a multiple of 4 bytes, so the browser rewrote each such list into another one on the
// card, in the first drawing that used it (22 Dec 2026, Pärnu's optimization). The attribute has three figures, so no program
// knows (three.js makes another one for a colour of four).
export const bytes3 = (list) => new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(list, 4), 3, 0, true);
// The same for pieces nobody has looked at one by one (the merged boxes and tubes of Tartu's hand-made places, `Parts` in
// src/race/landmarks.js): let go as each list is sent, its bounds worked out then, unless the piece says by then that it is
// read or bent later (`geo.userData.keep`, a shelter's frame, or corners marked as written again).
export function cardOnlyLater(geo) {
  if (!on || !geo?.attributes?.position) return geo;
  const pos = geo.attributes.position, stays = () => geo.userData.keep || pos.usage !== THREE.StaticDrawUsage;
  pos.onUpload(function () {
    if (stays()) return;
    if (!geo.boundingSphere) geo.computeBoundingSphere();
    if (!geo.boundingBox) geo.computeBoundingBox();
    gone(this);
  });
  for (const k in geo.attributes) if (k !== 'position') { const a = geo.attributes[k]; (a.isInterleavedBufferAttribute ? a.data : a).onUpload(function () { if (!stays()) gone(this); }); }
  return geo;
}
// Only some of a model's lists, by name: one whose corners are written again later while the rest never is (the
// roadside props' merged pieces, src/world/props.js: a knocked prop is cut out by moving its corners, its normals,
// colours and picture places stay as sent; the night of 19 Dec 2026, an iPhone's page in Tartu's centre held 24 MB of
// those pieces, two thirds of it these lists).
export function cardOnlyAttrs(geo, names) {
  if (!on || !geo?.attributes) return geo;
  for (const n of names) { const a = geo.attributes[n]; if (a) (a.isInterleavedBufferAttribute ? a.data : a).onUpload(letGo); }
  return geo;
}
// (and the list of triangles, where no other code reads it)
export function cardOnlyIndex(geo) { if (on && geo?.index) geo.index.onUpload(letGo); return geo; }
// A picture made as plain numbers on the page (a DataTexture: the trees' pictures, 2 MB a species, 12.6 MB on a Tartu
// page) is held twice the same way: its numbers are let go once sent. Only one that is never sent again.
export function cardOnlyData(tex) {
  if (!on || !(tex?.isDataTexture || tex?.isDataArrayTexture) || !tex.image?.data) return tex;
  tex.onUpdate = () => { tex.onUpdate = null; tex.image.data = null; };
  return tex;
}
// The same for a picture that comes with its own smaller copies as plain or packed numbers (the trees' leaves and bark: 9 MB of a phone's
// page in Helsinki, 27 Dec 2026).
export function cardOnlyLevels(tex) {
  tex.onUpdate = () => { tex.onUpdate = null; if (!on) return; for (const m of tex.mipmaps) m.data = null; if (tex.image?.data) tex.image.data = null; };
  return tex;
}
// A packed picture whose levels the page has let go once they were on the card (the ground's photos, the painted fronts, a car's
// body): thrown away since, there is nothing left to send of it.
export const levelsGone = (tex) => !!tex?.isCompressedTexture && tex.mipmaps[0]?.data === null;
// A ground photo unpacked for the graphics card ahead of time (createImageBitmap, src/world/terrain.js) is held twice the
// same way, 4 MB a tile, in memory the browser counts and the page's own figures do not: let go once it has been sent.
export function cardOnlyPhoto(tex) {
  if (!on || typeof tex?.image?.close !== 'function') return tex;
  tex.onUpdate = () => { tex.onUpdate = null; try { tex.image.close(); } catch { /* gone already */ } };
  return tex;
}
