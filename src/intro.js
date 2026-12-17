import * as THREE from 'three';
import { TALLINN, PARNU, RAPLA } from './city.js';

// Drone shot behind the opening menu: a slow closed loop along the Emajõgi through the city centre
// (past Kaarsild, along the river bend, back over the old town and Toomemägi). World x is east and
// z is south; each point is [x, z, height above the ground below].
const TARTU_PATH = [
  [1000, 1950, 85],     // over the river north-west of the centre, heading downstream into town
  [1330, 2330, 75],
  [1560, 2620, 65],     // Kaarsild
  [1820, 2800, 70],
  [2120, 2860, 75],     // river bend by Vabadussild
  [2330, 3080, 85],
  [2200, 3380, 95],
  [1800, 3300, 100],    // back west over the old town
  [1420, 3020, 95],     // Raekoja plats, Toomemägi on the left
  [1120, 2720, 95],
  [920, 2320, 95],
];
// Tallinn (src/city.js): up the Pirita river from the bridge by the yacht harbour, over the rowing reach and the
// Lükati bridge, north up Lükati tee and back west over the Kloostrimetsa pines, past the convent ruins
const TALLINN_PATH = [
  [-950, -250, 85],     // over Pirita tee by the bridge
  [-700, -130, 75],
  [-350, 60, 70],       // the river's wide reach
  [0, 210, 70],
  [300, 240, 75],
  [500, 290, 70],       // the Lükati bridge
  [850, 330, 75],
  [1150, 200, 85],
  [1200, -150, 95],     // up Lükati tee
  [1100, -450, 100],
  [700, -440, 100],     // back west over Kloostrimetsa tee and the pines
  [300, -450, 95],
  [-150, -560, 95],
  [-550, -560, 90],     // the convent
  [-850, -420, 90],
];
// Pärnu: a loop over the Audru circuit, the pit straight and the paddock in the middle of it
const PARNU_PATH = [
  [-330, 320, 80],      // over the west side, heading north
  [-360, -40, 70],      // the north-west hairpin
  [-120, -220, 75],
  [190, -230, 70],      // the top of the north loop
  [380, 90, 75],        // down the east straight
  [270, 420, 70],
  [40, 640, 75],        // the south loop
  [-170, 480, 70],
];
// Rapla: a tight loop round the kart track at Ridaküla (it is a kilometre round), so that the look ahead falls on it
const RAPLA_PATH = [
  [175, -20, 60],
  [141, 90, 52],
  [60, 135, 60],
  [-21, 90, 52],
  [-55, -20, 60],
  [-21, -130, 52],
  [60, -175, 60],
  [141, -130, 52],
];
const PATH = TALLINN ? TALLINN_PATH : PARNU ? PARNU_PATH : RAPLA ? RAPLA_PATH : TARTU_PATH;
const SPEED = 15;        // m/s along the loop
const LOOK_AHEAD = 150;  // metres ahead along the loop the camera looks at, down on the ground
// gentle climbs and dips on top of the path heights: [metres up/down, metres along the loop per wave]
const SWELL = [[26, 760], [11, 270]];

// ?fixedintro holds the drone still on one view: SHOTS are places along the loop, 0..1, to pick from
// (?shot= picks one). The phones' still menu picture was shot 0.3 taken this way until 17 Dec 2026 (?stillcam now).
const SHOTS = [0.1, 0.3, 0.4];   // Kaarsild, the river bend by Vabadussild, along the river past the centre

// ?stillcam=x,h,z,lx,lh,lz holds the drone at one spot, h metres over the ground, looking at lx, lz (lh over the
// ground there): how the garage's still pictures of the towns with the richer look are taken (public/menu-still*.jpg;
// tools/menu-stills.mjs), lower than the loop flies so the light through the trees shows.
export function createIntro(world, { fixed = false, shot = null, cam = null } = {}) {
  const ground = (x, z) => Math.max(world.meta.riverLevel ?? -2.5, world.coarseHeight(x, z));
  const curve = new THREE.CatmullRomCurve3(
    PATH.map(([x, z, h]) => new THREE.Vector3(x, ground(x, z) + h, z)), true, 'centripetal');
  const len = curve.getLength();
  // a different starting point and a different climb-and-dip pattern every time the game opens
  let dist = Math.random() * len;
  if (fixed) dist = (shot ?? SHOTS[Math.floor(Math.random() * SHOTS.length)]) * len;
  const phase = SWELL.map(() => Math.random() * Math.PI * 2);
  const swell = (d) => SWELL.reduce((h, [a, w], i) => h + a * Math.sin((d / w) * Math.PI * 2 + phase[i]), 0);
  const p = new THREE.Vector3(), q = new THREE.Vector3();
  const focus = { x: 0, z: 0 };

  function at(d, out) { return curve.getPointAt((((d / len) % 1) + 1) % 1, out); }

  return {
    fixed,
    // advance the drone and write where the camera is and what it looks at
    step(dt, pos, look) {
      if (cam) {
        pos.set(cam[0], ground(cam[0], cam[2]) + cam[1], cam[2]);
        look.set(cam[3], ground(cam[3], cam[5]) + cam[4], cam[5]);
        focus.x = (cam[0] + cam[3]) / 2; focus.z = (cam[2] + cam[5]) / 2;
        return focus;
      }
      if (!fixed) dist += dt * SPEED;
      at(dist, pos);
      if (!fixed) pos.y += swell(dist);
      at(dist + LOOK_AHEAD, q);
      look.set(q.x, ground(q.x, q.z) + 6, q.z);
      // keep at least 40 m over whatever is below (Toomemägi, the hospital blocks)
      pos.y = Math.max(pos.y, ground(pos.x, pos.z) + 40);
      focus.x = (pos.x + q.x) / 2; focus.z = (pos.z + q.z) / 2;
      return focus;
    },
    // the point to stream map sectors around before the drone gets there
    start() { if (cam) return { x: (cam[0] + cam[3]) / 2, z: (cam[2] + cam[5]) / 2 }; at(dist, p); at(dist + LOOK_AHEAD, q); return { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 }; },
  };
}
