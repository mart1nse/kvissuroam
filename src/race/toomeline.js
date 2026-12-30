// The Toomemägi lap's racing line, worn a little darker where the fast drivers really go, and a few skid marks where
// many of them slid (Martin 28 Nov 2026: "the darker ideal trajectory slight darkening makes sense? add also a bit of
// skid marks"). Made from the laps within 5 % of their car's record (20 % for 4 hours on 29 Nov; no Rocket) (src/race/laplines.js) by
// `python3 tools/race/lap-line-bake.py toome bake` into public/data/toome-line.json; drawn by src/race/lapline.js.
// The band takes the road to 0.7 of its colour at most (0.8 at first, 28 Nov: "slight"; Martin 29 Nov: "make the racing line
// darker"; Pirita's goes to 0.68).
// Five of its braking zones and corners are worn more, with braking marks where the logged drives really brake (Martin 30 Dec
// 2026: "a bit of darkness wear to some braking zones and corners"): ZONES in lap-line-bake.py, then `... toome zones` (a
// minute). What is worn more there is only drawn so (`more` in the JSON): the line's shine and the loose rubber stay.
// ?pline=0 leaves it out.
import * as THREE from 'three';
import LAP from './track.json';
import { DATA } from '../city.js';
import { still } from '../still.js';
import { createLapLine } from './lapline.js';
import { groundLook, LOOK } from '../world/groundlook.js';

export function createToomeLine(scene, world, { keep = null } = {}) {
  const group = still(new THREE.Group());
  group.name = 'toome line';
  scene.add(group);
  // Where the wear shows: on hard ground wherever the fast laps went, not only between the lap's kerbs (Martin 29 Nov
  // 2026: "check if painted parts like start tiles and küüni tiles etc and sidewalks also get the darkened part? also
  // places where it is ok to cut, like going up from Kroonuaia to Jakobi, the inside"). What a hand-built place laid
  // there (src/world/groundlook.js, as the tyre marks read it), else the map's own ground; tarmac, paving and tiles
  // take it as rubber, setts a little less (the joints); where a cut corner's wheels run over grass, gravel or dirt it
  // is worn soil instead, lighter (the bake counts no wear where the whole car was off hard ground). Four points half a metre apart, so its edge is soft, not the 1 m grid's steps.
  const GRID = [LOOK.GRASS, LOOK.PAVED, LOOK.GRAVEL, LOOK.DIRT, 0];
  const look = (x, z) => groundLook(x, z) || GRID[world.surfaceAt(x, z)] || 0;
  // (the four looks are read once for both: share(x, z) is always asked first, then soil at the same point)
  let lx = NaN, lz = NaN, h = 0, g = 0;
  const read = (x, z) => {
    if (x === lx && z === lz) return;
    lx = x; lz = z; h = 0; g = 0;
    for (let k = 0; k < 4; k++) {
      const l = look(x + (k & 1 ? 0.25 : -0.25), z + (k & 2 ? 0.25 : -0.25));
      if (l === LOOK.PAVED) h += 0.25; else if (l === LOOK.SETTS) h += 0.2125; else if (l === LOOK.GRASS || l === LOOK.GRAVEL || l === LOOK.DIRT) g += 0.25;
    }
  };
  const share = (x, z) => { read(x, z); return h; };
  const soil = (x, z) => { read(x, z); return g; };
  const line = createLapLine(group, {
    lap: LAP, url: `${DATA}toome-line.json`, share, soil, label: 'toome line',
    y: (x, z) => world.topAt(x, z, 0),                     // (level 0: the road, under a bridge too)
    ready: (x, z) => world.ready(x, z), keep,
    // (Martin 29 Nov: "a touch darker": the middle, where most drives run, to 0.6; core 2 keeps its edges as they were)
    rubber: [0.6, 0.6, 0.62], tyre: [0.66, 0.66, 0.68], core: 2.0,
    // (over laid paving's polygon offset: Uueturu's diamond tiles, -4, hid the band and marks in patches along the street)
    offset: -7,
  });
  line.ground = (x, z) => [groundLook(x, z), world.surfaceAt(x, z), share(x, z), soil(x, z)];      // (for the tests: what is laid where)
  return line;
}
