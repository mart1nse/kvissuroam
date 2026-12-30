// The pictures a frame is drawn through, kept by size (Martin, 30 Dec 2026, his Xiaomi round Biķernieki: "hitches mainly in the beginning but some later on", the longest 200 ms, "the
// sharpness changed").
//
// A step of the sharpness (src/dynres.js, src/spotsharp.js) gives the frame's picture and the dozen small ones worked out from it another size, and three.js throws a picture away and
// makes it anew for that: 14 of them with their framebuffers in one frame, on a phone's card a stop. A lap goes up and down the same three or four sizes over and over. So what a size
// was drawn into is set aside when the size changes and taken up again when it comes back: nothing made, nothing thrown away. Only so many sizes (`keep`): a phone's whole set is some 7 MB.
//
// `sizeTo(target, w, h)` in the place of `target.setSize(w, h)`, for whatever follows the frame's size. What stood in the picture is old then, as it was nothing before: a pass that keeps
// its result over the frames begins anew at a new size, as ever. `?sizekeep=0` as before. `node tools/sized-test.mjs`.
let props = null, most = 0, age = 0, lost = 0;
const aside = new WeakMap();         // target -> [{ w, h, age, lost, rt, tex: [...], depth, depthProps }]

export function sizedBy(renderer, keep) {
  props = renderer.properties; most = keep;
  // (graphics lost: nothing that was set aside is there any more)
  renderer.domElement.addEventListener('webglcontextlost', () => { lost++; });
}

const take = (o) => { const p = { ...props.get(o) }; props.remove(o); return p; };
const give = (o, p) => { Object.assign(props.get(o), p); };

function measure(t, w, h) {
  t.width = w; t.height = h;
  for (const x of t.textures) { x.image.width = w; x.image.height = h; }
  t.viewport.set(0, 0, w, h); t.scissor.set(0, 0, w, h);
}
function setAside(t) {
  const e = { w: t.width, h: t.height, age: ++age, lost, rt: take(t), tex: t.textures.map(take), depth: t.depthTexture };
  // (its depths are a texture of their own, one for each size: three.js would fill the one it has anew)
  if (e.depth) { const d = e.depth.clone(); d.image = { width: 4, height: 4, depth: 1 }; t.depthTexture = d; }
  return e;
}
function takeUp(t, e) {
  if (e.depth) t.depthTexture = e.depth;
  measure(t, e.w, e.h);
  give(t, e.rt); t.textures.forEach((x, i) => give(x, e.tex[i]));
}
// what was set aside for a target thrown away: all of it, or all but the newest `n`
function drop(t, list, n = 0) {
  list.sort((a, b) => b.age - a.age);
  if (list.length <= n) return;
  const w = t.width, h = t.height, has = props.get(t).__webglFramebuffer !== undefined, now = has ? setAside(t) : null, d = t.depthTexture;
  while (list.length > n) {
    const e = list.pop();
    if (e.lost !== lost) continue;
    // (three.js stops listening for a target's end once it has been thrown away: it goes on for the next size)
    const heard = t._listeners?.dispose?.slice();
    takeUp(t, e); t.dispose();
    if (heard) t._listeners.dispose = heard;
  }
  if (now) takeUp(t, now); else { if (d) t.depthTexture = d; measure(t, w, h); }
}

export function sizeTo(t, w, h) {
  if (t.width === w && t.height === h) return;
  let list = aside.get(t);
  if (!props || !most || props.get(t).__webglFramebuffer === undefined) {
    // (never drawn into at this size: only its measure changes, or what was set aside for the new one comes)
    const e = props && list?.findIndex((x) => x.w === w && x.h === h && x.lost === lost);
    if (e >= 0) takeUp(t, list.splice(e, 1)[0]); else t.setSize(w, h);
    return;
  }
  if (!list) aside.set(t, list = []);
  const now = setAside(t), i = list.findIndex((x) => x.w === w && x.h === h && x.lost === lost);
  if (i >= 0) takeUp(t, list.splice(i, 1)[0]); else measure(t, w, h);
  list.push(now);
  if (list.length > most) drop(t, list, most);
}
// a target made another way (its samples, say): nothing of the old kind is left
export function unsize(t) { const list = aside.get(t); if (list && props) drop(t, list); t.dispose(); }
