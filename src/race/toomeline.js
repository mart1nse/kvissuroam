// The Toomemägi lap's racing line, worn a little darker where the fast drivers really go, and a few skid marks where
// many of them slid (Martin 28 Nov 2026: "the darker ideal trajectory slight darkening makes sense? add also a bit of
// skid marks"). Made from the laps within 5 % of their car's record (20 % for 4 hours on 29 Nov; no Rocket) (src/race/laplines.js) by
// `python3 tools/race/lap-line-bake.py toome bake` into public/data/toome-line.json; drawn by src/race/lapline.js.
// The band takes the road to 0.7 of its colour at most (0.8 at first, 28 Nov: "slight"; Martin 29 Nov: "make the racing line
// darker"; Pirita's goes to 0.68).
// ?pline=0 leaves it out.
import * as THREE from 'three';
import LAP from './track.json';
import { DATA } from '../city.js';
import { still } from '../still.js';
import { createTrack } from './race.js';
import { createLapLine } from './lapline.js';

export function createToomeLine(scene, world) {
  const group = still(new THREE.Group());
  group.name = 'toome line';
  scene.add(group);
  const track = createTrack();
  // on the lap's carriageway (its half widths are kerb to kerb), margin metres in from the kerb when negative
  const onRoad = (x, z, margin) => { const n = track.nearest(x, z, -1, 12); return n.i >= 0 && n.d < track.HW[n.i] + margin; };
  return createLapLine(group, {
    lap: LAP, url: `${DATA}toome-line.json`, onRoad, label: 'toome line',
    y: (x, z) => world.topAt(x, z, 0),                     // (level 0: the road, under a bridge too)
    ready: (x, z) => world.ready(x, z),
    rubber: [0.7, 0.7, 0.72], tyre: [0.66, 0.66, 0.68],
  });
}
