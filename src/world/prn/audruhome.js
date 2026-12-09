// Audru's general spawn (Pärnu, ?audru=1; Martin 8 Dec 2026: "perhaps a new general spawn place for audru. you can get
// to the rallycross and the main track right away. lets add the pills for the two track from tallinn spawn with the
// arrows too"): on the tarmac where the rallycross's diagonal leaves the circuit, just off the circuit's edge, facing
// the gore between them (his screenshot of 12:21). The circuit goes on to the right, the rallycross's diagonal to the
// left. START, H and DRIVE put the car here; the AUDRU CIRCUIT and RALLYCROSS buttons still go to their own starts.
//
// Two floating neon pills over the two ways, as at Tallinn's spawn (src/world/tln/velodroom.js, the painter shared in
// src/world/neonpill.js): RALLYCROSS over the left, AUDRU CIRCUIT over the right, each with its arrow. One small picture
// (two 1024 x 256 rows, paintScale), two quads; built in a job once the car is within NEAR of the spawn.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';
import { paintPill, sharpSign } from '../neonpill.js';
import { pastel } from '../pastel.js';

// (the spot of 8 Dec: the pills and the spare spots are laid out from it)
const SPOT = { x: 231, z: 129, yaw: 2.45 };             // (yaw as main.js has it: atan2(forward x, -forward z))
const FX = Math.sin(SPOT.yaw), FZ = -Math.cos(SPOT.yaw), RX = -FZ, RZ = FX;
const at = (along, right) => [SPOT.x + FX * along + RX * right, SPOT.z + FZ * along + RZ * right];
// the car: 3 m further back and turned a touch more to the right (Martin 9 Dec 2026 17:00, "angle the car a touch more to
// the right and like 3m more back in the circuit spawn")
const BACK = 3, TURN = 0.08;
export const HOME = { x: +(SPOT.x - FX * BACK).toFixed(2), z: +(SPOT.z - FZ * BACK).toFixed(2), yaw: +(SPOT.yaw + TURN).toFixed(3) };

// More spots by it when the spawn is taken (startslots.js pick): [metres along, metres to the right], all on the
// tarmac of the diagonal's mouth off the circuit's own road (a wedge that widens ahead), facing the same way
const SLOT_AT = [[7, -3], [7, -7], [14, -2], [14, -6], [14, -10]];
export const HOME_SLOTS = SLOT_AT.map(([a, r]) => { const [x, z] = at(a, r); return { x, z, yaw: HOME.yaw }; });
// the ground round the spawn that counts as the start's own way out (src/race/startlane.js apron)
export const homeApron = (x, z) => Math.hypot(x - HOME.x, z - HOME.z) < 30;

const AL = 32, PH = 4.4, PW = PH * 4, LIFT = 4.5, NEAR = 600, OVER = 260;

function pillTexture() {
  const k = paintScale(), cv = document.createElement('canvas');
  cv.width = Math.round(1024 * k); cv.height = Math.round(512 * k);
  const g = cv.getContext('2d');
  g.scale(k, k);
  g.clearRect(0, 0, 1024, 512);
  // (with colour and light in their grounds, Martin 9 Dec 2026 17:00: "check the pills ... add soem color/light to the
  // backgrounds": painted outside the pastel rule, which had lifted the dark violet to a pale grey lilac; the logo's own
  // colours, as the LINNARING banners)
  const was = pastel.on;
  pastel.on = false;
  try {
    paintPill(g, 0, 1024, '#ff5fd6', 'RALLYCROSS', -0.35, 'R', 'HOTLAP', { bg: ['rgba(112,24,120,0.9)', 'rgba(46,14,96,0.9)'], light: '#ff8fe4' });          // (the diagonal goes off half left)
    paintPill(g, 256, 1024, '#53e6ff', 'AUDRU CIRCUIT', 0.6, 'L', 'HOTLAP', { bg: ['rgba(14,92,128,0.9)', 'rgba(30,22,96,0.9)'], light: '#7ff2ff' });        // (the circuit bends away to the right)
  } finally { pastel.on = was; }
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

export function createAudruHome(scene, world) {
  const group = still(new THREE.Group());
  group.name = 'audru spawn pills';
  scene.add(group);
  let built = false, mat = null;
  const px = SPOT.x + FX * AL, pz = SPOT.z + FZ * AL;
  function* build() {
    const tex = pillTexture();
    yield;
    // drawn over everything near the spawn (as Tallinn's: seen through the trees), in the scene's depth further off;
    // only their faces (from the rallycross behind them they read backwards)
    mat = sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: 0.02, depthTest: false, depthWrite: false, toneMapped: false, side: THREE.FrontSide }));
    const gap = 1.2;
    for (const [right, v0, v1] of [[-(PW / 2 + gap / 2), 0.5, 1], [PW / 2 + gap / 2, 0, 0.5]]) {
      const [x, z] = at(AL, right), y = world.heightAt(x, z) + LIFT + PH / 2;
      const g = new THREE.PlaneGeometry(PW, PH), uv = g.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setY(i, uv.getY(i) > 0.5 ? v1 : v0);
      g.rotateY(Math.atan2(-FX, -FZ)); g.translate(x, y, z);                 // (facing the spawn)
      const m = new THREE.Mesh(g, mat); m.matrixAutoUpdate = false; m.renderOrder = 20; m.name = 'audru spawn pill';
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
        if (mat) mat.depthTest = d > OVER;
        return;
      }
      if (d > NEAR || !world.ready(px, pz)) return;
      built = true;
      jobs.add(build, 'audru spawn pills');
    },
  };
}
