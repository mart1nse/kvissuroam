// The man who puts the last boards on the terrace behind Elva 35b (Martin, 27 Dec 2026: "a 40 year old 180cm tall man, atheltic but lean, making the last
// finishing touches of building it"). Made in Blender (`builder` in tools/heroes/blender/people.py, nobody's likeness; his drill `drill` in gear.py) and moved here
// by figure.js: on one knee at the edge where the last two rows are still missing (WORK in tools/tartu/blender/elva/terrass.py), he drives three screws, sits up,
// looks along the boards and over to the hot tub, and bends down again. What he does goes by the clock, so everybody sees the same. Local frame: he faces -z, y up,
// the boards at y = 0. Nothing of him is worked out while the camera is far off or turned away; no car gets onto the terrace (the boxes in elva35b.js).
import * as THREE from 'three';
import { Figure } from './figure.js';
import { heroFile, heroGear, gearMesh, alive } from './heroes.js';
import { liftClock } from './regulars.js';

const SEEN = 130;                                             // m: past that he is not drawn (the house stands before him from the street)
const REACH = 0.63, SCREWS = [0.27, 0.11, -0.05];              // how far before his hips the screws go in, and how far to his right
const DRILL = 2.4, STEP = 0.9, RISE = 1.4, LOOK = 6.2;         // s: a screw, on to the next one, up or down, looking
const DOWN = 3 * DRILL + 2 * STEP, ROUND = DOWN + 2 * RISE + LOOK;
const ease = (x) => { const v = Math.min(1, Math.max(0, x)); return v * v * (3 - 2 * v); };

// for a build in the work queue: null where he cannot be had
export function* builderSteps(scene, shadows) {
  const file = yield* heroFile('builder', shadows), gear = file && (yield* heroGear());
  if (!gear) return null;
  const group = new THREE.Group(), man = new Figure(file, 1, shadows), drill = gearMesh(gear, [['drill', null]], shadows), { SHIN, THIGH, HIP, SOLE, ANKLE } = man;
  man.mesh.userData.within = SEEN; drill.userData.within = 45;
  group.add(man.mesh, drill); group.name = 'elva builder';
  const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), v = () => new THREE.Vector3(), q = () => new THREE.Quaternion();
  const hip = v(), hand = v(), pole = v(), back = v(), along = v(), ankle = v(), lean = q(), nod = q(), turn = q(), hold = q(), tuck = q().setFromAxisAngle(X, -1.25), flat = q().setFromAxisAngle(Y, 0.16), toes = q().setFromAxisAngle(X, -0.1), under = q().setFromAxisAngle(X, -Math.PI / 2), rest = q().setFromAxisAngle(X, -0.75);
  const knee = SHIN * 0.98;
  function pose(t) {
    t %= ROUND;
    // how far down he is bent, which screw, how deep it is
    let down = 1, side = SCREWS[2], deep = 0, up = 0, looks = 0;
    if (t < DOWN) {
      const n = Math.min(2, Math.floor(t / (DRILL + STEP))), u = t - n * (DRILL + STEP), go = n < 2 ? ease((u - DRILL) / STEP) : 0;
      side = SCREWS[n] + (go ? (SCREWS[n + 1] - SCREWS[n]) * go : 0);
      deep = u < DRILL ? ease(u / DRILL) : 1 - go; up = u > DRILL ? Math.sin(Math.PI * go) * 0.09 : 0;
    } else {
      const u = t - DOWN;
      down = 1 - ease(u / RISE) + ease((u - RISE - LOOK) / RISE);
      deep = u < RISE ? 1 - ease(u / 0.4) : 0; side = u < RISE ? SCREWS[2] : SCREWS[0]; looks = u - RISE;
    }
    const busy = t < DOWN && up === 0 && deep > 0.02 && deep < 0.98, shake = busy ? Math.sin(t * 173) * 0.0012 : 0, breath = Math.sin(t * 1.7) * 0.004;
    hip.set(0, THIGH + 0.075 - 0.05 * down, 0.05 + 0.13 * down);
    lean.setFromAxisAngle(X, -(0.08 + 0.92 * down) + breath); turn.setFromAxisAngle(Y, (-side * 0.5 + 0.1) * down); lean.premultiply(turn);
    // up: along the boards to his left, then to the tub on his right
    const far = looks > 0 && looks < LOOK ? ease(looks / 1.2) * ease((LOOK - looks) / 0.9) : 0, way = far * (0.75 - 1.4 * ease((looks - 2.6) / 1.1));
    nod.setFromAxisAngle(X, -0.12 - 0.12 * far * (way > 0 ? 1 : 0.2) + 0.02 * down); turn.setFromAxisAngle(Y, way); nod.premultiply(turn);
    man.body(hip, lean, nod, 0.6);
    // on his right knee, the toes tucked under; the left foot stands before him
    ankle.set(HIP + 0.05, 0.05 + SOLE * 0.72, 0.02 + knee); pole.set(0.1, -1, -0.8); man.leg(1, ankle, pole, tuck, toes);
    ankle.set(-HIP - 0.1, ANKLE, -0.3); pole.set(-0.32, 0.5, -1); man.leg(-1, ankle, pole, flat);
    // the drill upright over the screw, or on his thigh; the hand is where its grip is
    hold.slerpQuaternions(rest, under, ease(down * 1.25 - 0.1));
    hand.set(0.2 + (side - 0.2) * down, 0.5 + (0.252 - 0.04 * deep + up - 0.5) * down + shake, -0.2 + (0.2 - REACH + 0.082) * down);
    along.set(0, -0.12, -1).applyQuaternion(hold).normalize(); back.set(1, 0, 0.08).applyQuaternion(hold).normalize(); pole.set(0.85, 0.15, 0.6);
    man.arm(1, hand, pole, back, along);
    man.grip(1, -0.026, drill.position); drill.quaternion.copy(hold);
    // the left hand holds the board down, or lies on his knee
    hand.set(-0.2 - 0.02 * down, 0.56 + (0.032 - 0.56) * down, -0.33 - 0.27 * down); along.set(0.25 * down, -0.35 + 0.2 * down, -1).normalize(); back.set(-0.15, 1, 0).normalize(); pole.set(-1, 0.25, 0.4);
    man.arm(-1, hand, pole, back, along);
    man.done();
  }
  alive(group);
  let was = -1e9;
  pose(0);
  return {
    group, man, pose, ROUND,
    update(camera) {
      const d = Math.hypot(camera.position.x - group.position.x, camera.position.y - group.position.y, camera.position.z - group.position.z);
      if (d > SEEN) return;
      man.far(d);
      const t = liftClock();
      if (d > 45 && t - was < 0.05 && t >= was) return;          // (from there some 20 poses a second are plenty)
      pose(was = t);
    },
  };
}
