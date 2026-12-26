// The sacks round the Pirita-Kose lap's trees (tln/treebags.js) are built with the map squares, by code every city has; their Blender shape
// comes in a file of Tallinn's (tln/lapshapes.js), a little later or a little sooner than the first squares. This is where the two meet: the
// meshes that stand already take the new shape's lists, those built later begin with it.
let fine = null;
const standing = [];
export function bagShape(geo) {
  fine = geo;
  for (const r of standing.splice(0)) { const im = r.deref(); if (im) { im.geometry = geo; im.computeBoundingSphere(); } }
}
export const bagGeometry = () => fine;
export function bagWaits(im) { if (!fine) standing.push(new WeakRef(im)); }
