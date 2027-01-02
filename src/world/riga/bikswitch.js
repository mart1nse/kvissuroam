// What of Biķernieki's walls comes and goes (Martin, 1 Jan 2027: "the drift track shoudl be open by defaul. as it most likely overlaps with RX, then perhaps some
// creativity needed on how to and when change the track frunitture to be event specific"). Nothing asks which track is meant: as with the rallycross's stacks
// (bikrxrise.js) the way one drives says it, and the sets of pieces (bikplan.js) come up out of the ground or go down into it.
//   rx     while a car is on the rallycross's way
//   pit    while a lap of the circuit is timed: the start straight has its wall on the inside again, and nobody drives into the loop
//   crowd  while neither is: the drift's day, which is how the place stands for whoever just comes by
//   loop   while a drift run has the course to itself and has turned into the loop
// What is half up stops nobody, and nothing comes up under or right beside a car (KEEP_OFF).
import * as THREE from 'three';
import { SETS } from './bikplan.js';
import { RX_RISE } from './bikrxrise.js';

const DEEP = { pit: 3.7 }, DEEP0 = 1.75, PACE = 2.2, KEEP_OFF = 3.4, LATER = 12;      // m down (the circuit's has a tall fence); sets a second; m; s after the build that a set that is down is still drawn (under the ground), so its lists go to the card quietly
const named = (l) => l.map(([x, z, yaw, hx, hz, tall]) => ({ x, z, yaw, hx, hz, tall }));
const beside = (s, x, z) => { const c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = x - s.x, dz = z - s.z, u = Math.max(0, Math.abs(dx * c - dz * n) - s.hx), v = Math.max(0, Math.abs(dx * n + dz * c) - s.hz); return u * u + v * v; };

// before the map loads: what each set is made of for a car (world.bikGives: bikbays.js's, called before)
export function bikSwitch(world) {
  const sets = {};
  for (const k in SETS) {
    const runs = (world.bikGives || []).filter((r) => r.set === k);
    sets[k] = { up: 0, solid: false, boxes: [...named(SETS[k]), ...runs.flatMap((r) => r.ramps)], walls: runs.map((r) => r.W), snags: runs.flatMap((r) => r.poles.map((p) => p.snag)), group: null };
  }
  for (const S of Object.values(sets)) { S.solid = true; world.addSolids(S.boxes); solid(world, S, false); }
  world.bikSets = sets;
  return sets;
}
function solid(world, S, on) {
  if (S.solid === on) return;
  S.solid = on;
  if (on) world.addSolids(S.boxes); else world.removeSolids(S.boxes);
  for (const W of S.walls) W.off = !on;
  for (const q of S.snags) q.off = !on;
}

export function createBikSwitch(scene, world, { mend = () => {} } = {}) {
  const sets = world.bikSets, need = { rx: false, pit: false, crowd: false, loop: false };
  let shown = 0;
  for (const k in sets) {
    const g = sets[k].group = new THREE.Group();
    g.name = `bikernieki set ${k}`; g.position.y = -(DEEP[k] || DEEP0); g.userData.noGroupCull = true;
    scene.add(g);
  }
  return {
    groups: Object.fromEntries(Object.entries(sets).map(([k, S]) => [k, S.group])),
    info: () => Object.fromEntries(Object.entries(sets).map(([k, S]) => [k, +S.up.toFixed(2)])),
    // once a frame. at: whoever is looked at; own: our own car; lap: a lap of the circuit is timed (or watched), run: a drift run has the loop to itself
    // (or is watched); met: false while another car is watched, when none of it is solid, as our own car may stand parked there
    step(dt, at, own, { lap, run, met = true }) {
      shown += dt;
      need.rx = RX_RISE.on && !lap; need.pit = lap; need.crowd = !lap && !RX_RISE.on; need.loop = run && need.crowd;
      for (const k in sets) {
        const S = sets[k];
        let to = need[k] ? 1 : 0;
        if (to > S.up && met) for (let i = 0; i < S.boxes.length; i++) if (beside(S.boxes[i], own.x, own.z) < KEEP_OFF * KEEP_OFF) { to = S.up > 0.5 ? S.up : 0; break; }
        if (S.up !== to) {
          const was = S.up;
          S.up = to > was ? Math.min(to, was + dt * PACE) : Math.max(to, was - dt * PACE);
          S.group.position.y = -(DEEP[k] || DEEP0) * (1 - S.up) ** 2;
          if (S.up === 0 && S.walls.length) for (const W of S.walls) mend(W);
        }
        solid(world, S, met && S.up > 0.5);
        S.group.visible = S.up > 0 || shown < LATER;
      }
    },
  };
}
