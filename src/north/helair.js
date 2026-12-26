// What steams in Helsinki beside its covers, drains and chimneys, and where low mist lies: src/north/air.js draws it, src/cities/helsinki.js hands it over.
import { DATA } from '../city.js';
import { createNorthAir } from './air.js';
import { iron } from '../world/hel/thunderwear.js';

// Helsinki Thunder's own lids and grates (tools/hel/thunder/blender/marks.py): the lids all, a grate in two, thinner than a street's, as cars go through it
function thunder() {
  const out = [];
  let k = 0;
  for (const { tile, x, z } of iron()) {
    if (/^lid/.test(tile)) out.push([x, null, z, 'cover', 0.75]);
    else if (/^grate/.test(tile) && k++ % 2) out.push([x, null, z, 'drain', 0.8]);
  }
  return out;
}
// (Vantaa's kart track lies in a hollow of its wood)
const HOLLOWS = [[92, -8298, 150, 0.45]];

export const createAmbience = (scene, page) => createNorthAir(scene, page, { base: DATA.replace(/\/$/, ''), own: thunder(), hollows: HOLLOWS });
