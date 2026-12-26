// The trams' tunnel by the airport, under Suur-Soojamae and the railway (26 Dec 2026): its two mouths and the walls of the cut that comes up from it to the
// street. The ground there is a map square's own, which can hold no hole: at each mouth it ends in a bank as steep as it can be (tools/tln/railground.py
// dug both), so what stands before that bank is a concrete face with a dark opening, and a tram goes into the dark. Between the mouths the ground is whole
// and hides it. One merged piece, built when the car comes within 420 m.
import * as THREE from 'three';
import { Parts } from '../../race/landmarks.js';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { grainy, metreUV } from '../grain.js';
import { setHouseColours } from '../streetkit.js';

// a mouth: its middle, the way out of it (1: towards larger z), the rails' height there, the opening's half width and height, how far its face goes to each side, how
// deep the slab over the bank behind it is
const MOUTHS = [
  { x: -2615.0, z: 4445.4, out: -1, y: 37.1, half: 4.1, high: 5.0, left: 10.5, right: 7.6, top: 45.0, deep: 9 },
  { x: -2612.8, z: 4578.3, out: 1, y: 39.2, half: 3.75, high: 4.75, left: 5.2, right: 6.6, top: 44.75, deep: 5 },
];
// the cut's two walls from the southern mouth on, where the street's own height is reached: [x, z0, z1]
const WALLS = [[-2617.1, 4578, 4676], [-2608.5, 4578, 4676]], STEP = 7;
// the map's "house" before the northern mouth: the frame of the new railway's platforms, which the scan took for a block of 10 m right across the tracks
const FRAME = { base: 3579, x: -2619, z: 4433.5, hx: 33, hz: 15.5 };
const GREY = 0xb9b4bd, DARK = 0x0b090e, CAP = 0xd3ccd6, RAIL = 0x8d8798, LAMP = 0xfff0cf;

export function createTramTunnel(scene, world, { shadows = true } = {}) {
  let built = false;
  const F = FRAME, SX = Math.floor((F.x + 800) / 640), SZ = Math.floor((F.z + 800) / 640);
  setHouseColours(world.walls, `${SX}_${SZ}`, SX * 640 - 800, SZ * 640 - 800, [{ base: F.base, x: F.x, z: F.z, reach: 55, hide: true }]);
  world.dropRoofs([{ base: F.base, x0: F.x - F.hx, x1: F.x + F.hx, z0: F.z - F.hz, z1: F.z + F.hz }]);
  world.addFree([{ x: F.x, z: F.z, yaw: 0, hx: F.hx, hz: F.hz }]);
  const solids = [];
  for (const m of MOUTHS) solids.push({ x: m.x + (m.right - m.left) / 2, z: m.z - m.out * 0.2, yaw: 0, hx: (m.left + m.right) / 2, hz: 0.25 });
  for (const [x, a, b] of WALLS) solids.push({ x, z: (a + b) / 2, yaw: 0, hx: 0.2, hz: (b - a) / 2 });
  world.addSolids(solids);

  function* build() {
    const p = new Parts();
    for (const m of MOUTHS) {
      const x0 = m.x - m.left, x1 = m.x + m.right, a = m.x - m.half, b = m.x + m.half, foot = m.y - 0.6, lip = m.y + m.high, mid = (x0 + x1) / 2, back = m.z - m.out * m.deep / 2;
      // the face: a pier on each side, the beam over the opening, its cap; the slab behind it as far as the bank reaches the street's height
      p.box(a - x0, m.top - foot, 0.5, GREY, (x0 + a) / 2, (m.top + foot) / 2, m.z - m.out * 0.25);
      p.box(x1 - b, m.top - foot, 0.5, GREY, (b + x1) / 2, (m.top + foot) / 2, m.z - m.out * 0.25);
      p.box(b - a, m.top - lip, 0.5, GREY, m.x, (m.top + lip) / 2, m.z - m.out * 0.25);
      p.box(x1 - x0 + 0.3, 0.16, 0.7, CAP, mid, m.top + 0.08, m.z - m.out * 0.25);
      p.box(x1 - x0, 0.4, m.deep, GREY, mid, m.top - 0.25, back);
      for (const x of [x0 + 0.2, x1 - 0.2]) p.box(0.4, m.top - foot, m.deep, GREY, x, (m.top + foot) / 2 - 0.05, back);
      // the opening: first the tube's own walls a little way in, then the dark; a lit strip under its roof
      p.box(b - a, m.high + 0.6, 0.06, DARK, m.x, lip - (m.high + 0.6) / 2, m.z - m.out * 0.9);
      for (const x of [a, b]) p.box(0.06, m.high + 0.6, 0.9, 0x4a4550, x, lip - (m.high + 0.6) / 2, m.z - m.out * 0.5);
      p.box(b - a, 0.06, 0.9, 0x4a4550, m.x, lip, m.z - m.out * 0.5);
      for (const x of [a + 0.5, b - 0.5]) p.box(0.18, 0.09, 0.5, LAMP, x, lip - 0.08, m.z - m.out * 0.6);
      // the railing over it
      for (let x = x0 + 0.3; x <= x1 - 0.2; x += 1.6) p.box(0.06, 1.0, 0.06, RAIL, x, m.top + 0.66, m.z - m.out * 0.25);
      for (const y of [0.62, 1.14]) p.box(x1 - x0 - 0.4, 0.05, 0.05, RAIL, mid, m.top + y, m.z - m.out * 0.25);
      yield;
    }
    for (const [x, z0, z1] of WALLS) {
      const side = x < -2612 ? -1.2 : 1.2;
      for (let z = z0; z < z1 - 0.1; z += STEP) {
        const e = Math.min(z1, z + STEP), m = (z + e) / 2, L = e - z, low = Math.min(world.heightAt(-2612.8, z), world.heightAt(-2612.8, e)) - 0.5;
        const top = Math.max(world.heightAt(x + side, z), world.heightAt(x + side, m), world.heightAt(x + side, e)) + 0.25;
        p.box(0.4, top - low, L - 0.03, GREY, x, (top + low) / 2, m);
        p.box(0.52, 0.12, L - 0.02, CAP, x, top + 0.06, m);
        for (const q of [z + 0.4, m, e - 0.4]) p.box(0.06, 0.95, 0.06, RAIL, x, top + 0.55, q);
        for (const y of [0.55, 1.02]) p.box(0.05, 0.05, L, RAIL, x, top + y, m);
        if (jobs.late()) yield;
      }
    }
    const mesh = yield* p.meshSteps(grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'concrete'));
    metreUV(mesh.geometry, 'concrete');
    mesh.name = 'tram tunnel'; mesh.castShadow = shadows; mesh.receiveShadow = shadows; mesh.userData.within = 420;
    const group = still(new THREE.Group());
    group.add(mesh); scene.add(group);
  }

  return {
    update(car) {
      if (built || (car.x + 2612) ** 2 + (car.z - 4540) ** 2 > 420 * 420) return;
      built = true;
      jobs.add(build, 'tram tunnel');
    },
  };
}
