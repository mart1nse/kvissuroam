// Solid things are drawn program by program.
//
// three.js draws them in the order their materials were made. A hand-built place makes its walls' material, its glass's,
// its signs' one after the other, the next place the same again, so the card was handed one program, then another, then
// the first again: 190 changes a frame for 76 programs by Tartu's department store (24 Dec 2026, an office laptop's frame
// looked at piece by piece). Each change is work twice over: on the page (the camera, the lights and the shadow are said
// again to the program that comes back) and in the browser's graphics process, which sets the whole card up anew, on a
// laptop's two cores the thread the page itself waits for. So all pieces of one program follow each other, by material
// within it, the near ones first within that, as before. What a place or a rule says of its order (renderOrder: the ground
// after the houses, the sky last) comes first, as ever; see-through things keep theirs, far to near.
//
// A program's place in the row is that of its oldest material, so the row stays as near as may be to the one before. Which
// program a material has is looked up a few materials a frame in turn (a map three.js keeps, too slow to ask inside a sort)
// and written on the material; one not looked up yet stands where it always did.
// (?draworder=0: the order materials were made in.)
import { askAfter } from './still.js';

const ON = !(typeof location !== 'undefined' && new URLSearchParams(location.search).get('draworder') === '0');

export function createDrawOrder(renderer, scene) {
  const bare = (o) => { if (o.count === 0 && o.frustumCulled === false && o.isInstancedMesh === true) askAfter(o); };
  if (!ON) return { note() {} };
  const oldest = new Map();                       // program -> the lowest id of a material seen with it
  let at = 0;
  renderer.setOpaqueSort(byProgram);
  const look = (m) => {
    const p = renderer.properties.get(m).currentProgram;
    if (!p) return;
    let first = oldest.get(p);
    if (first === undefined || m.id < first) { first = m.id; oldest.set(p, first); }
    if (m.drawnWith !== first) m.drawnWith = first;
  };
  return {
    // after the frame's drawing: the materials of the solid things it drew, those never looked at and `n` of the others
    // (and pieces of copies that were drawn empty: src/still.js)
    note(n = 40) {
      const lists = renderer.renderLists.get(scene, 0), list = lists.opaque, len = list.length;
      if (!len) return;
      for (let i = 0; i < len; i++) { const m = list[i].material; if (m.drawnWith === undefined) look(m); bare(list[i].object); }
      for (let i = 0; i < lists.transparent.length; i++) bare(lists.transparent[i].object);
      for (let i = 0; i < n; i++) { at = at + 1 >= len ? 0 : at + 1; look(list[at].material); }
    },
  };
}

export function byProgram(a, b) {
  if (a.groupOrder !== b.groupOrder) return a.groupOrder - b.groupOrder;
  if (a.renderOrder !== b.renderOrder) return a.renderOrder - b.renderOrder;
  const m = a.material, n = b.material;
  if (m !== n) {
    const p = m.drawnWith ?? m.id, q = n.drawnWith ?? n.id;
    return p !== q ? p - q : m.id - n.id;
  }
  if (a.materialVariant !== b.materialVariant) return a.materialVariant - b.materialVariant;
  return a.z !== b.z ? a.z - b.z : a.id - b.id;
}
