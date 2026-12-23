// The kart track's tyres, the paintball field's stacks and the karts from Blender (tools/tln/blender/fk.py, the file fkthings;
// Martin, 22 Dec 2026: "go over all the POI points and all what has been created by hand previously"), as copies near the car.
// - The tyre piles along the track, some 600: the nearest ones (within REACH, ROOM of them at most) stand as Blender's over the plain
//   ones, which lie wholly inside them, stay as they are and cast the shadows; which are the nearest is looked at every STEP metres.
// - The stacks and the karts are few and stand together: Blender's within NEAR of them, the plain ones beyond.
import * as THREE from 'three';
import { haze } from '../../still.js';
import { bakedCopies, bakedModels, bakeMat } from './bake.js';

const REACH = 45, STEP = 6, NEAR = 70;                 // m
const _m = new THREE.Matrix4(), _p = new THREE.Vector3(), _q = new THREE.Quaternion(), _s = new THREE.Vector3(1, 1, 1), UP = new THREE.Vector3(0, 1, 0);

// lists of [x, y, z, yaw, height's share, colour]; a job's part, giving { update(car) } or null should the file not come
export function* createFkCopies(group, { tyres, stacks, karts, oldStacks, oldKarts, phone, shadows }) {
  const M = yield* bakedModels('fkthings');
  if (!M) return null;
  // the stacks: as many tyres as the plain one is high; the karts
  const swap = function* (sets, old) {
    const ball = new THREE.Sphere();
    old.forEach((im, i) => { im.computeBoundingSphere(); if (i) ball.union(im.boundingSphere); else ball.copy(im.boundingSphere); });
    const within = phone ? 30 : NEAR;
    for (const [parts, list] of sets) {
      if (!list.length) continue;
      for (const im of bakedCopies(parts, list, { shadows, within, name: 'fk' })) { im.boundingSphere = ball.clone(); haze.inAside(im, false); group.add(im); yield; }
    }
    for (const im of old) { im.boundingSphere = ball.clone(); im.userData.beyond = within; }
  };
  const n = (t) => Math.min(6, Math.max(4, Math.round(t[4] * 2)));
  yield* swap([4, 5, 6].map((k) => [M[`stack${k}`], stacks.filter((t) => n(t) === k).map(([x, y, z, yaw, , c]) => [x, y, z, yaw, c])]), oldStacks);
  yield* swap([[M.kart, karts.map(([x, y, z, yaw]) => [x, y, z, yaw])]], oldKarts);

  // the piles: a piece of copies a kind (two tyres, one), written again as the car goes
  const kinds = [['pile2', phone ? 26 : 110], ['pile1', phone ? 12 : 45]].map(([name, room], one) => {
    const [{ part, geo }] = M[name];
    const im = new THREE.InstancedMesh(geo, bakeMat(part, ' copies coloured'), room);
    im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    im.setColorAt(0, new THREE.Color(1, 1, 1)); im.instanceColor.setUsage(THREE.DynamicDrawUsage);
    im.count = 0; im.receiveShadow = true; im.matrixAutoUpdate = false; im.name = `fk ${name}`;
    im.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1);
    im.userData.shadowStill = true; im.userData.ahead = true;
    haze.inAside(im, false);
    group.add(im);
    return { im, room, all: tyres.filter((t) => (t[4] < 0.8) === !!one), at: [] };
  });
  const reach = phone ? 24 : REACH;
  let lx = 1e9, lz = 1e9;
  const far = (t) => { const dx = t[0] - lx, dz = t[2] - lz; return dx * dx + dz * dz; };
  return {
    update(car) {
      const dx = car.x - lx, dz = car.z - lz;
      if (dx * dx + dz * dz < STEP * STEP) return;
      lx = car.x; lz = car.z;
      for (const K of kinds) {
        const near = K.at;
        near.length = 0;
        for (let i = 0; i < K.all.length; i++) if (far(K.all[i]) < reach * reach) near.push(K.all[i]);
        if (near.length > K.room) near.sort((a, b) => far(a) - far(b));
        const m = Math.min(near.length, K.room);
        for (let i = 0; i < m; i++) {
          const [x, y, z, yaw, , c] = near[i];
          K.im.setMatrixAt(i, _m.compose(_p.set(x, y, z), _q.setFromAxisAngle(UP, yaw), _s));
          K.im.setColorAt(i, c);
        }
        if (!m && !K.im.count) continue;
        K.im.count = m; K.im.visible = m > 0;
        K.im.instanceMatrix.needsUpdate = true; K.im.instanceColor.needsUpdate = true;
        K.im.boundingSphere.center.set(lx, near[0] ? near[0][1] : 0, lz); K.im.boundingSphere.radius = reach + 2;
      }
    },
  };
}
