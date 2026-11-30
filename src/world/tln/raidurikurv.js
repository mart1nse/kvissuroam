// The way out of the left bend on Kloostrimetsa tee before the Raiduri tee crossing (Martin, 28 Nov 2026, two marked
// air photos: "there is some room for outside going wide, perhaps lets detail that part a bit. lets add a kerb stone
// in the pink ... 5 sec cutting penalty for the yellow line crossing. also tyre barrier in blue. you can hit into
// them but quite a rough impact"). The outside there is a grass strip between Raiduri tee and the clinic's drive.
//  - a 20 cm kerb along the strip's road edge, hooked round its two ends (the lawn behind it raised to the stone)
//  - a wall of tyre stacks across the drive's mouth: solid, it stops a car dead (3 m further in from where it first
//    stood, Martin 29 Nov 2026)
//  - two of the padded concrete lamp posts that lean when hit (as at the Rummu corner) behind the kerb, on Martin's
//    two green marks of 29 Nov moved half a metre back from the road, and the lap's yellow tape from the tyre wall's
//    road end to the nearer post (breakable, laptape.js)
//  - the yellow line itself, and its 5 seconds, are in src/race/piritacuts.js (the page and the server share it)
// Nothing on the carriageway.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { raiduriEdge } from '../../race/piritacuts.js';
import { createKerb, shaped } from './kerb.js';
import { tyreStack, paintStacks, postObject, knockPosts } from './rummukurv.js';
import { lapTape } from './laptape.js';

const MID = [-318, -626];
const KERB = [[-335.5, -629.0], [-335.1, -624.8], [-333.6, raiduriEdge(-333.6)], [-305.8, raiduriEdge(-305.8)], [-304.9, -628.2], [-304.8, -631.5]];
// the blue line: across the mouth of the drive, 3 m further in (to the right as the lap comes) since 29 Nov
const TYRES = [[-304.3, -630.4], [-299.9, -635.6]];
// the posts: Martin's green marks (29 Nov, read off his picture from above: at the kerb's face) 0.5 m back from the
// road, then a metre further back again (his arrow, 29 Nov evening): 1.55 m behind the stone's face; the arm over the road
const POSTS = [-327.1, -309.8].map((x) => ({ x, z: raiduriEdge(x) - 1.55, yaw: -Math.PI / 2, tx: 0, tz: 0, hitT: -9, obj: null }));

export function createRaiduriKurv(scene, world, { wood = null } = {}) {
  const group = still(new THREE.Group());
  scene.add(group);
  const moving = new THREE.Group();          // the posts: they lean
  scene.add(moving);
  world.addSolids(POSTS.map((p) => ({ x: p.x, z: p.z, yaw: 0, hx: 0.17, hz: 0.17 })));
  // the tape: from a stake in the wall's first stack (at the road's end) to one inside the nearer post's padding
  const tape = lapTape(world, group, wood);
  const run = shaped(KERB, 0.7, 2);
  run.grass = true;
  // (20 cm, up from 15: "so it just ever so slightly upsets the car", Martin 29 Nov)
  const kerb = createKerb(world, group, [run], { H: 0.2, name: 'raiduri kerb' });
  // the tyre stacks, 0.66 m apart, and what stops the car: boxes half a metre thick behind the tyres' faces (a wall
  // as thin as the tyres lets a car through, see rummukurv.js)
  const [a, b] = TYRES, len = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / len, uz = (b[1] - a[1]) / len;
  const wall = [];
  for (let d = 0; d <= len + 0.01; d += 0.66) wall.push([a[0] + ux * d, a[1] + uz * d]);
  // (the road is to the wall's right as it runs east, the drive behind it to its left)
  world.addSolids([{ x: (a[0] + b[0]) / 2 + uz * 0.2, z: (a[1] + b[1]) / 2 - ux * 0.2, yaw: Math.atan2(-uz, ux), hx: len / 2 + 0.3, hz: 0.52 }]);
  let built = false, clock = 0, last = 0;
  return {
    kerbAt: kerb.kerbAt, wall, posts: POSTS, tape: tape.tape,
    update(car) {
      if (!car) return;
      const now = performance.now();
      clock += Math.min(0.1, (now - (last || now)) / 1000); last = now;
      kerb.update(car);
      tape.update(car);
      if (Math.hypot(car.x - MID[0], car.z - MID[1]) < 60) knockPosts(POSTS, car, clock);
      if (built || Math.hypot(car.x - MID[0], car.z - MID[1]) > 330 || !world.ready(MID[0], MID[1])) return;
      built = true;
      jobs.add(function* raiduriTyres() {
        const im = new THREE.InstancedMesh(tyreStack(), new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), wall.length);
        const m = new THREE.Matrix4(), q = new THREE.Quaternion(), p = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1), up = new THREE.Vector3(0, 1, 0);
        wall.forEach(([x, z], k) => {
          p.set(x, world.heightAt(x, z) - 0.02, z);
          q.setFromAxisAngle(up, k * 2.4);
          im.setMatrixAt(k, m.compose(p, q, s));
        });
        im.instanceMatrix.needsUpdate = true;
        paintStacks(im);
        im.computeBoundingSphere();
        im.castShadow = true;
        im.matrixAutoUpdate = false;
        yield;
        group.add(im);
        for (const p of POSTS) moving.add(postObject(world, p));
        const near = POSTS[1], end = wall[0];
        tape.build([Object.assign([[end[0], end[1]], [near.x, near.z]], { step: Math.hypot(near.x - end[0], near.z - end[1]) })]);
      }, 'raiduri tyres');
    },
  };
}
