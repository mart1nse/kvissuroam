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
let on = false;
export function setCardOnly(v) { on = !!v && new URLSearchParams(location.search).get('cardonly') !== '0'; }
function letGo() { this.array = null; }
// (index false: its triangle list is shared with other models and stays)
export function cardOnly(geo, { index = true } = {}) {
  if (!on || !geo?.attributes?.position) return geo;
  if (!geo.boundingSphere) geo.computeBoundingSphere();
  if (!geo.boundingBox) geo.computeBoundingBox();
  for (const a of [...Object.values(geo.attributes), index ? geo.index : null]) if (a && !a.isInterleavedBufferAttribute) a.onUpload(letGo);
  return geo;
}
// A ground photo unpacked for the graphics card ahead of time (createImageBitmap, src/world/terrain.js) is held twice the
// same way, 4 MB a tile, in memory the browser counts and the page's own figures do not: let go once it has been sent.
export function cardOnlyPhoto(tex) {
  if (!on || typeof tex?.image?.close !== 'function') return tex;
  tex.onUpdate = () => { tex.onUpdate = null; try { tex.image.close(); } catch { /* gone already */ } };
  return tex;
}
