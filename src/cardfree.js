// What went to the graphics card ahead of its first drawing leaves it as its shape is thrown away (27 Dec 2026, found while
// testing Riga as an iPhone: 100 MB of a phone's card after a round of the town, in every city).
//
// three.js frees a shape's lists on the card when the shape is disposed, but it only listens for that from the shape's first
// drawing on. The warmer, a jump and the start send lists ahead (sendBuffer in src/main.js), and much of a street is taken
// down again before the camera ever turned to it: nobody freed those, and they lay on the card until the browser's garbage
// collector came round to them, which Safari's does seldom. So a shape (or a piece of copies, for its own two lists) that is
// sent ahead is listened to from then on, by three.js's own way of freeing.
// (?freeahead=0: as before, for comparing)
const ON = new URLSearchParams(location.search).get('freeahead') !== '0';

let own = null, info = null;            // three.js's own listener, taken from a shape it has drawn; its count of shapes

function offCard(e) {
  const it = e.target;
  it.removeEventListener('dispose', offCard);
  if (!own) return;
  const index = it.isInstancedMesh ? null : it.index;
  const attributes = it.isInstancedMesh ? { at: it.instanceMatrix } : it.attributes;
  if (it.isInstancedMesh && it.instanceColor) attributes.colour = it.instanceColor;
  // (as a shape of its own that three.js never counted. A list that is off the card already is passed by)
  own({ target: { id: -1, index, attributes, removeEventListener() {} } });
  info.memory.geometries++;
}

// `it`, a shape or a piece of copies, has had a list sent before three.js has drawn it (main.js), or drawn with it by somebody else (the houses in the
// sun's picture of the crowns, src/rays/canopy.js)
export function sentAhead(it) { if (ON && it) it.addEventListener('dispose', offCard); }
// `standIn`: a shape that was drawn just now
export function learnFrom(standIn, renderer) { if (!own) { own = standIn._listeners?.dispose?.[0] || null; info = renderer.info; } }
// whether three.js has drawn this shape
export const drawn = (g) => !!g._listeners?.dispose?.some((f) => (own ? f === own : f !== offCard));
