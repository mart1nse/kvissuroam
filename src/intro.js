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

// Drone shots behind the garage (Martin, 17 Dec 2026: "also change the own citys backgrounds some drone shots moving a
// bit, i think like it was earlier?"). The loop above flies 70 to 100 m up, and with the richer look's near haze that
// showed mostly haze. So a page picks one of its city's shots, low over a road or a track with the low sun ahead, and
// the drone drifts slowly forward along it and back (DRIFT m over DRIFT_S s), the view swaying a little: one spot, so
// nothing more is loaded while the garage is up. Each: [x, metres over the ground, z, then the point looked at the same
// way]. ?dshot=n picks one, ?drone=loop flies the old loop. The garage's still pictures of the other cities are taken
// from the first shot marked still (tools/menu-stills.mjs, public/menu-still*.jpg).
const DRONE_SHOTS = {
  tartu: [
    [1140.5, 14, 3292.6, 1209.9, 2, 3414.1],  // the Toomemägi lap past the painted blocks with the murals (still)
    [1584.1, 16, 3028, 1488.7, 2, 2925.6],      // the lap's start, up the street past the glass front
    [1410.7, 14, 3093.2, 1271.1, 2, 3082.4],  // the lap's hand-built fronts, the low sun through the trees ahead
    [918.3, 14, 2658.6, 1020.3, 2, 2562.8],  // a junction of the lap's painted fronts
  ],
  tallinn: [
    [1254.7, 14, -494.2, 1130.1, 2, -558],      // the Pirita-Kose lap in the Kloostrimetsa woods (still)
    [316.8, 16, 457.6, 341.7, 2, 319.8],        // the lap's Kose bend through the pines
    [-758.3, 25, 61.6, -1011.1, 0, -150.5],     // the velodrome, the sun ahead
  ],
  parnu: [
    [-110.6, 16, 169.4, -224.7, 2, 88.3],       // the Audru circuit's line and pits (still)
    [-44.9, 16, 522.1, 12.8, 2, 649.7],         // along the banners
  ],
  rapla: [
    [-38.2, 20, -138.5, 151.9, 0, 38.9],        // over the kart track's woods, the sun ahead (still)
    [7.4, 14, 74.9, 77.5, 2, 196],              // a hairpin with the light through the trees
    [141.8, 14, -126.4, 40.2, 2, -222.8],
  ],
  riga: [
    [7916.5, 14, -1115.7, 7835.4, 2, -1203.8],  // the Biķernieki circuit between its pines, the sun ahead (still)
    [7731, 14, -1297, 7677.8, 2, -1402.5],      // round towards the start straight
    [7567.8, 14, -1768.1, 7479.8, 2, -1849.7],  // the long straight out in the forest
  ],
};
const DRIFT = 36, DRIFT_S = 80, SWAY = 9, SWAY_S = 47;
export const droneShots = (city) => DRONE_SHOTS[city];

// ?stillcam=x,h,z,lx,lh,lz holds the drone at one spot, h metres over the ground, looking at lx, lz (lh over the
// ground there): how the garage's still pictures are taken (tools/menu-stills.mjs).
export function createIntro(world, { fixed = false, shot = null, cam = null, shots = null, pick = null, hold = false } = {}) {
  const ground = (x, z) => Math.max(world.meta.riverLevel ?? -2.5, world.coarseHeight(x, z));
  // a drone shot of this city's (not with ?fixedintro, which holds the old loop)
  const held = !!cam || hold;   // (?dhold: the shot at its start, unmoving, for the still pictures)
  if (!cam && !fixed && shots?.length) cam = shots[pick != null && shots[pick] ? pick : Math.floor(Math.random() * shots.length)];
  let t = held ? 0 : Math.random() * DRIFT_S;
  const ux = cam ? (cam[3] - cam[0]) / Math.hypot(cam[3] - cam[0], cam[5] - cam[2]) : 0, uz = cam ? (cam[5] - cam[2]) / Math.hypot(cam[3] - cam[0], cam[5] - cam[2]) : 0;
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
        if (!held) t += dt;
        const f = held ? 0 : (1 - Math.cos((t / DRIFT_S) * Math.PI * 2)) / 2 * DRIFT;   // forward and back again
        const w = held ? 0 : Math.sin((t / SWAY_S) * Math.PI * 2) * SWAY;               // the view swaying sideways
        const x = cam[0] + ux * f, z = cam[2] + uz * f;
        pos.set(x, ground(cam[0], cam[2]) + cam[1], z);                                  // (at the start's height: no bobbing over the trees)
        look.set(cam[3] + ux * f - uz * w, ground(cam[3], cam[5]) + cam[4], cam[5] + uz * f + ux * w);
        focus.x = (cam[0] + cam[3]) / 2 + ux * DRIFT / 2; focus.z = (cam[2] + cam[5]) / 2 + uz * DRIFT / 2;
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
    start() { if (cam) return { x: (cam[0] + cam[3]) / 2 + ux * DRIFT / 2, z: (cam[2] + cam[5]) / 2 + uz * DRIFT / 2 }; at(dist, p); at(dist + LOOK_AHEAD, q); return { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 }; },
  };
}
