// What stands along Riga's river and floats on it (Martin, 24 Dec 2026: "go for full realism with blender"): the granite and iron parapet of 11. novembra
// krastmala with its flights of steps, the railway bridge's five arches, the river boats, the canal's launches, the ship at the ferry terminal, the
// yacht harbours. Where each stands is river.json (tools/riga/river.py), what each looks like bake/river.bin and ships.bin (tools/riga/blender/river.py);
// copies of a model a square of ground, a simple form past some metres, nothing of it worked at in a frame. `&river=0` without.
import RIVER from './river.json';
import { RIGA_PREVIEW } from '../../city.js';
import { haze, still } from '../../still.js';
import { jobs } from '../../jobs.js';
import * as THREE from 'three';
import { bakedCopies, bakedModels } from '../tln/bake.js';
import { squares } from '../railkit.js';
import { planWorld } from '../placeplan.js';

const ON = RIGA_PREVIEW && typeof location !== 'undefined' && !/[?&]river=0/.test(location.search);
// (metres a kind is drawn within, a phone's; and where its simple form takes over)
const SMALL = { bay: [300, 190, 42, 22], block: [260, 170], steps: [330, 220], pontoon: [260, 170], canalboat: [240, 160, 50, 26], yacht: [330, 220, 60, 30], motorboat: [240, 150, 50, 26] };
const HUGE = { vansu: [1100, 760] };
const BIG = { dienvidu: [620, 420], candelabrum: [330, 220], arch: [640, 520], pier: [520, 420], oldpier: [420, 300], cruiser1: [420, 300], cruiser2: [420, 300], steamer: [420, 300], barge: [420, 300], ferry: [640, 520] };
const GROWN = { vansu: 2.8 };          // (a baked file reaches 109 m from its middle: tools/riga/blender/river.py)

export function riverWorld(world) {
  if (!ON) return;
  planWorld({}, RIVER.plan, world);
  // (the two pumping stations that stand inside the ends of Akmens tilts: not drawn, public/data/riga/walls.json by `underdecks.py houses`, and nothing to drive into)
  planWorld({}, { bridges: { free: [[335.4, 600.1, 48.7, 3.9, 2.2], [-40.3, 933.3, 58.8, 4.5, 3.5]], drop: [[486, 330, 594, 341, 606], [372, -47, 926, -34, 940]] } }, world);
  const L = RIVER.sink.map((l) => Float64Array.from(l));
  // (no tree of the map's comes up through a bridge: none stands under one, none so close beside it that its crown would go through the slab)
  const deck = (x, z) => world.deckUnder(x, z, 1e6) !== null, BY = 3;
  world.addClearing({ bushes: true, test: (x, z) => deck(x, z) || deck(x + BY, z) || deck(x - BY, z) || deck(x, z + BY) || deck(x, z - BY) });
  world.onSectorGround((s) => { for (let i = 0; i < L.length; i++) sink(s, L[i], world.meta.height); });
}

// the map's ground inside an outline [y, x, z, x, z ...] laid at y as its square comes: the steps go down there
function sink(s, l, { n, res, scale, offset }) {
  const H = s.H, m = l.length;
  if (!H || l[1] < s.x0 - 30 || l[1] > s.x0 + n * res + 30 || l[2] < s.z0 - 30 || l[2] > s.z0 + n * res + 30) return;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (let i = 1; i < m; i += 2) { x0 = Math.min(x0, l[i]); x1 = Math.max(x1, l[i]); z0 = Math.min(z0, l[i + 1]); z1 = Math.max(z1, l[i + 1]); }
  const raw = Math.round((l[0] - offset) / scale), c0 = Math.max(0, Math.ceil((x0 - s.x0) / res)), c1 = Math.min(n - 1, Math.floor((x1 - s.x0) / res));
  for (let r = Math.max(0, Math.ceil((z0 - s.z0) / res)), r1 = Math.min(n - 1, Math.floor((z1 - s.z0) / res)); r <= r1; r++) for (let c = c0; c <= c1; c++) {
    const x = s.x0 + c * res, z = s.z0 + r * res;
    let on = false;
    for (let i = 1, j = m - 2; i < m; j = i, i += 2) if (l[i + 1] > z !== l[j + 1] > z && x < ((l[j] - l[i]) * (z - l[i + 1])) / (l[j + 1] - l[i + 1]) + l[i]) on = !on;
    if (on && H[r * n + c] > raw) H[r * n + c] = raw;
  }
}

export function createRigaRiver(scene, world, { phone = false, shadows = true } = {}) {
  if (!ON) return null;
  const K = phone ? 1 : 0;
  let models = null, asked = false;
  const layer = (kinds, size, near, name) => {
    const cells = squares(scene, world, name, { size, near, far: near + 120, make: () => ({ by: {} }), build });
    function* build(c) {
      const group = still(new THREE.Group());
      group.name = name;
      for (const kind in c.by) {
        const l = c.by[kind], far = kinds[kind][2 + K], o = { shadows: shadows && kind !== 'yacht' && kind !== 'pontoon', name: kind }, fine = bakedCopies(models[kind], l, { ...o, within: far || kinds[kind][K] });
        for (const im of fine) { group.add(im); if (kind !== 'arch') haze.inAside(im, false); }
        if (far) for (const im of bakedCopies(models[`${kind}far`], l, { ...o, beyond: far, within: kinds[kind][K] })) { im.boundingSphere = fine[0].boundingSphere.clone(); haze.inAside(im, false); group.add(im); }     // (one ball for both, so one of the two is always drawn)
        if (jobs.late()) yield;
      }
      return group;
    }
    for (const kind in kinds) for (const [x, z, y, yaw, long = 1000] of RIVER.k[kind] || []) { const c = cells.at(x / 10, z / 10); (c.by[kind] ||= []).push([x / 10, y / 100, z / 10, yaw / 1000, null, long === 1000 ? GROWN[kind] || 1 : [long / 1000, 1, 1]]); }
    return cells;
  };
  const layers = [layer(SMALL, 160, phone ? 200 : 330, 'river'), layer(BIG, 320, phone ? 400 : 520, 'river, the big things'), layer(HUGE, 640, phone ? 700 : 1000, 'river, the great pylon')];
  return {
    update(car) {
      if (!car) return;
      if (!asked) { asked = true; jobs.add(function* () { const a = yield* bakedModels('river'), b = yield* bakedModels('ships'); models = { ...a, ...b }; for (const l of layers) l.again(); }, 'river'); }
      if (models) for (const l of layers) l.update(car);
    },
    info: () => layers.map((l) => l.info()),
  };
}
