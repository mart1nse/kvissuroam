// What three.js last sent to each uniform of each program it keeps in a plain list, all of them made on one line of its code. One of them holds something that is
// no number, and from then on the browser makes every such list for anything at all: each number written into one is a small object of its own. A matrix sent is
// 16 of them. On a drive through Helsinki's centre that was a quarter of all the short-lived memory (65 of 282 KB a frame; every city the same way), and clearing such
// memory away is the longest stop left in a drive (27 Dec 2026). So the lists of numbers become lists of plain figures here: one frame in 120 looks at the programs it
// draws with, nothing in between. A new list is full of 0, which is what a uniform of a new program is. `?plainuniforms=0` without.
const SIZE = { 0x1406: 1, 0x8b50: 2, 0x8b51: 3, 0x8b52: 4, 0x8b5b: 9, 0x8b5c: 16 };       // (float, vec2, vec3, vec4, mat3, mat4)
const ON = typeof location === 'undefined' || !/[?&]plainuniforms=0/.test(location.search);

function mend(u) {
  if (u.seq) { for (const q of u.seq) mend(q); return; }         // (a struct's)
  const n = SIZE[u.type];
  // (a list of matrices or vectors (`size`) is as long as what was last sent: three.js compares the lengths first)
  if (!n || !Array.isArray(u.cache) || (u.size !== undefined && !u.cache.length)) return;
  const to = new Float64Array(u.size === undefined ? n : u.cache.length);
  for (let i = 0; i < u.cache.length; i++) { if (typeof u.cache[i] !== 'number') return; to[i] = u.cache[i]; }
  u.cache = to;
}

export function createPlainUniforms(renderer) {
  let frame = 0, was = null;
  const done = new WeakSet();
  const look = function (camera, scene, geometry, material, object, group) {
    was.call(renderer, camera, scene, geometry, material, object, group);
    const list = renderer.properties.get(material).uniformsList;
    if (!list || done.has(list)) return;
    done.add(list);
    for (const u of list) mend(u);
  };
  return {
    // once a frame, before or after its drawings
    frame() {
      if (!ON) return;
      if (was) { if (renderer.renderBufferDirect === look) renderer.renderBufferDirect = was; was = null; }
      if (++frame % 120 === 0) { was = renderer.renderBufferDirect; renderer.renderBufferDirect = look; }
    },
  };
}
