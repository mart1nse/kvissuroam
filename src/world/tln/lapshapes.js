// What stands beside the Pirita-Kose lap, as Blender made it (tools/tln/blender/pirita.py, one file of 47 KB; Martin, 27 Dec 2026: "add
// blendered look to all houses and objects around the pirita kose kloostrimetsa track now aswell"): the sacks round the trees, the tape's
// stakes, a stack of tyres seen from near, the padded posts, the bridge's bollards. Only shapes: where each stands, what a car meets of it and
// how it gives is what it was, so the lap drives the same (node tools/tln-parity.mjs area=lap).
// The file is asked for with the page, and a place's queued job waits for it: const S = yield* lapShapes(); S is null on a page without
// LAP_BLEND or if the file did not come, and the place then builds its plain shape.
import * as THREE from 'three';
import { LAP_BLEND } from '../../city.js';
import { TOUCH } from '../../touch.js';
import { jobs } from '../../jobs.js';
import { askBake, bakedModels } from './bake.js';
import { bagShape } from '../treebagshape.js';

let got, reading = false;
if (LAP_BLEND) askBake('pirita'); else got = null;

export function* lapShapes() {
  while (reading) yield 'wait';
  if (got !== undefined) return got;
  reading = true;
  const M = yield* bakedModels('pirita');
  got = null;
  if (M) {
    got = { post: M.post };
    for (const k of ['sacks', 'stake', 'tyres', 'bollard']) got[k] = M[k][0].geo;
    // (which tyre of the stack a corner is on: tyrewear.js leans and paints by it)
    const p = got.tyres.attributes.position, tier = new Float32Array(p.count);
    for (let i = 0; i < p.count; i++) tier[i] = Math.min(4, Math.floor(p.getY(i) / 0.2 + 1e-3));
    got.tyres.setAttribute('aTier', new THREE.BufferAttribute(tier, 1));
    bagShape(got.sacks);
  }
  reading = false;
  return got;
}
// (the sacks stand round trees of map squares that are in before any of the lap's places is built)
if (LAP_BLEND) jobs.add(lapShapes, 'pirita shapes');

// how many stacks round the car are drawn fine, and how near (m)
export const FINE_STACKS = TOUCH ? 16 : 40, FINE_NEAR = TOUCH ? 15 : 26;
