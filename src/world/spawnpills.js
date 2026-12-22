// Floating neon pills over a city's general spawn, one over each way to a track (Tallinn's first, src/world/tln/velodroom.js;
// the painter in src/world/neonpill.js). Pärnu's over the Audru junction (src/world/prn/audruhome.js), Rapla's before KART's
// last corner (src/world/rpl/home.js; Martin 19 Dec 2026: "add the spawn track direction hoverpills too. left arrow kart,
// straight arrow supermoto").
//
// spot: { x, z, yaw } the pills are laid out from (yaw as main.js has it: atan2(forward x, -forward z)); ahead: metres in
// front of it; pills: two of { col, name, turn, sun }, the left one first (turn: the arrow from straight on, + to the
// right; sun: the end the sun is in, 'L' or 'R', the arrow in the other). One small picture (two 1024 x 256 rows,
// paintScale), two quads; built in a job once the car is within NEAR of them.
import * as THREE from 'three';
import { jobs } from '../jobs.js';
import { still } from '../still.js';
import { paintScale } from './paintscale.js';
import { paintPill, sharpSign, signOver } from './neonpill.js';
import { pastel } from './pastel.js';

const PH = 4.4, PW = PH * 4, LIFT = 4.5, NEAR = 600, OVER = 260, GAP = 1.2;

function pillTexture(pills) {
  const k = paintScale(), cv = document.createElement('canvas');
  cv.width = Math.round(1024 * k); cv.height = Math.round(512 * k);
  const g = cv.getContext('2d');
  g.scale(k, k);
  g.clearRect(0, 0, 1024, 512);
  // (the ground as Tallinn's pills', the dark see-through violet: Martin 9 Dec 2026 17:22, "pärnu two track pills. use the
  // same design as in tallinn ... the background color", after a round with coloured lit grounds. Painted outside the
  // pastel rule, as Tallinn's are (built outside a place's update there), which here lifted the violet to a pale lilac)
  const was = pastel.on;
  pastel.on = false;
  try {
    pills.forEach((p, i) => paintPill(g, i * 256, 1024, p.col, p.name, p.turn, p.sun));
  } finally { pastel.on = was; }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export function createSpawnPills(scene, world, { spot, ahead, pills, label }) {
  const FX = Math.sin(spot.yaw), FZ = -Math.cos(spot.yaw), RX = -FZ, RZ = FX;
  const at = (along, right) => [spot.x + FX * along + RX * right, spot.z + FZ * along + RZ * right];
  const group = still(new THREE.Group());
  group.name = label;
  scene.add(group);
  let built = false, mat = null;
  const [px, pz] = at(ahead, 0);
  function* build() {
    const tex = pillTexture(pills);
    yield;
    // drawn over everything near the spawn (as Tallinn's: seen through the trees), in the scene's depth further off;
    // only their faces (from behind they read backwards)
    mat = sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.02, depthTest: false, depthWrite: false, toneMapped: false, side: THREE.FrontSide }));
    signOver(mat, true);
    // (the first row is the canvas's top, v 0.5 to 1: the left pill)
    for (const [right, v0, v1] of [[-(PW / 2 + GAP / 2), 0.5, 1], [PW / 2 + GAP / 2, 0, 0.5]]) {
      const [x, z] = at(ahead, right), y = world.heightAt(x, z) + LIFT + PH / 2;
      const g = new THREE.PlaneGeometry(PW, PH), uv = g.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setY(i, uv.getY(i) > 0.5 ? v1 : v0);
      g.rotateY(Math.atan2(-FX, -FZ)); g.translate(x, y, z);                 // (facing the spawn)
      const m = new THREE.Mesh(g, mat); m.matrixAutoUpdate = false; m.renderOrder = 20; m.name = label;
      group.add(m);
    }
  }
  return {
    info: () => ({ built, pills: group.children.length }),
    update(car) {
      if (!car) return;
      const d = Math.hypot(car.x - px, car.z - pz);
      if (built) {
        group.visible = d < 1500;
        if (mat) signOver(mat, d <= OVER);
        return;
      }
      if (d > NEAR || !world.ready(px, pz)) return;
      built = true;
      jobs.add(build, label);
    },
  };
}
