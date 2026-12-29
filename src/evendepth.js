// The sun's shadow is drawn with one and the same program for each kind of thing, whatever was drawn before it (29 Dec 2026).
//
// three.js draws every shadow without a cut-out by ONE depth material of its own and hands it each thing's picture and side in turn. Neither
// matters to such a shadow's program, yet a program is made for each (with a picture, with none, one side, two), and which of them is in
// use goes by whatever happened to be drawn when the pass last went from copies to plain shapes or back: it is not asked for anew in between.
// So a house, a wall or a car came to the card with another program than the one it was made ready with, at any moment of a drive, and
// a Mac's or an iPhone's card builds each such pair of a program and lists in the drawing itself (Martin's M3 Mac on Ahvenisto's rallycross: "abit
// hitchy"; three such moments on a flown lap, always two or three things in one frame).
// Now that material says it has no picture and shows its front to whoever asks but the card's own state, which culls by the true side. The shadow is
// the same. `?evendepth=0` without.
import * as THREE from 'three';

export const EVEN_DEPTH = !/[?&]evendepth=0/.test(typeof location !== 'undefined' ? location.search : '');
const mine = new WeakSet();
let culling = false;

export function evenDepth(m) {
  if (!EVEN_DEPTH || mine.has(m)) return m;
  mine.add(m);
  for (const k of ['map', 'alphaMap']) Object.defineProperty(m, k, { get: () => null, set() {}, configurable: true, enumerable: true });
  // (nor a cut-out: with no picture nothing of it is ever cut)
  Object.defineProperty(m, 'alphaTest', { get: () => 0, set() {}, configurable: true, enumerable: true });
  let side = m.side;
  Object.defineProperty(m, 'side', { get: () => (culling ? side : THREE.FrontSide), set(v) { side = v; }, configurable: true, enumerable: true });
  return m;
}

// make(): the renderer. three.js makes its depth material as it makes the renderer and shows it to nobody, so it is caught there
export function withEvenDepth(make) {
  if (!EVEN_DEPTH) return make();
  const P = THREE.Material.prototype, was = P.setValues;
  let own = null, renderer;
  P.setValues = function (v) { if (this.isMeshDepthMaterial) own ||= this; return was.call(this, v); };
  try { renderer = make(); } finally { P.setValues = was; }
  if (!own) { console.warn('evendepth: three.js no longer makes its depth material with the renderer'); return renderer; }
  evenDepth(own);
  const st = renderer.state, set = st.setMaterial;
  st.setMaterial = (m, cw) => {
    if (!mine.has(m)) return set.call(st, m, cw);
    culling = true;
    try { return set.call(st, m, cw); } finally { culling = false; }
  };
  return renderer;
}
