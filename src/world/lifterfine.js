// The lifter of Jänese tänav as Blender made him (src/world/figure.js, tools/heroes; Martin, 26 Dec 2026), squatting as the plain one does (squatter.js, whose
// rep and whose clock these are): the same depth at the same moment, over the same bar. Local frame as there: he faces -z out of the rack's front, y up, metres.
import * as THREE from 'three';
import { Figure } from './figure.js';
import { depthAt } from './squatter.js';

// file: figureSteps('lifter'); bar: what lies on his back (a mesh, its own middle at 0,0,0)
export function lifterFine(file, bar, shadows) {
  const group = new THREE.Group(), man = new Figure(file, 1, shadows), { SHIN, THIGH, ANKLE } = man;
  group.add(man.mesh); if (bar) group.add(bar);
  const REST = man.SHOULDER + 0.048, BACK = 0.098;                 // the bar over his hips along the back, and behind them: on the muscle under his neck
  const hip = new THREE.Vector3(), barP = new THREE.Vector3(), lean = new THREE.Quaternion(), nod = new THREE.Quaternion(), foot = [-1, 1].map((s) => new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), -s * 0.3));
  const ankle = new THREE.Vector3(), pole = new THREE.Vector3(), hand = new THREE.Vector3(), back = new THREE.Vector3(), along = new THREE.Vector3(), X = new THREE.Vector3(1, 0, 0);
  function pose(p) {
    const a = 0.05 + p * 0.62, b = 0.07 + p * 1.58;
    hip.set(0, ANKLE + SHIN * Math.cos(a) + THIGH * Math.cos(b), -SHIN * Math.sin(a) + THIGH * Math.sin(b));
    // the back leans so that the bar stays over the middle of his feet
    let t = 0;
    for (let i = 0; i < 4; i++) t = Math.asin(Math.max(-1, Math.min(1, (hip.z + BACK * Math.cos(t) + 0.05) / REST)));
    lean.setFromAxisAngle(X, -t); nod.setFromAxisAngle(X, t * 0.72);
    man.body(hip, lean, nod, 0.85);
    barP.set(0, REST, BACK).applyQuaternion(lean).add(hip);
    if (bar) bar.position.copy(barP);
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1;
      ankle.set(s * 0.2, ANKLE, 0.02); pole.set(s * 0.5, 0.15, -1);
      man.leg(s, ankle, pole, foot[i]);
      // the hands close round the bar from behind, palms forwards; the elbows hang under it
      back.set(s * 0.12, -0.25, 1).applyQuaternion(lean).normalize();
      along.set(-s * 0.18, 1, 0.12).applyQuaternion(lean).normalize();
      hand.set(s * 0.46, barP.y, barP.z).addScaledVector(back, 0.026).addScaledVector(along, -0.026);
      pole.set(s * 0.25, -1, 0.35).applyQuaternion(lean);
      man.arm(s, hand, pole, back, along);
    }
    man.done();
  }
  let was = -1;
  function update(dt, at) { const p = depthAt(at); if (p !== was) pose(was = p); }
  pose(0);
  return { group, update, pose, man };
}
