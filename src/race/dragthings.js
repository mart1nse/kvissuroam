// What stands on and beside the drag strip at Ülenurme as Blender made it (tools/tartu/blender/dragstrip.py; Martin, 28 Dec
// 2026: "perhaps revamp ülenurma drag strip tarmac its lines and other items with blender and make it a notch nicer"): the
// start arch, the christmas tree, the cones, the fence, the feather flags, the tents, the finish's posts. Only what is drawn:
// where each stands, what a car meets of it, the lamps, the boards and the banner are src/race/dragstrip.js's, which builds its
// plain shapes should the file not come. With the runway of src/world/runwayfine.js (`?runway=0` neither).
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { loadUnits, tinted } from '../world/blenderkit.js';
import { grainy, metreUV } from '../world/grain.js';
import { RUNWAY_FINE } from '../world/runwayfine.js';
import { roundAll } from '../still.js';
import { cardOnly } from '../world/cardonly.js';

const URL_ = '/data/tartu/bake/dragstrip.bin';

// in a queued build: the pieces, or null where the plain shapes are to stand
export function* dragThings(D, h, phone) {
  if (!RUNWAY_FINE) return null;
  let file;
  loadUnits(URL_).then((f) => { file = f; });
  for (const t0 = performance.now(); file === undefined && performance.now() - t0 < 20000;) yield 'wait';
  return file ? things(file, D, h, phone) : null;
}

function things(file, D, h, phone) {
  const mat = grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'render');
  const plain = new THREE.MeshLambertMaterial({ vertexColors: true });
  // the ways a unit looks: at the cars on the line (its u to their right), or along the strip (its u down it)
  const CARS = Math.atan2(-D.U[0], -D.U[1]), ALONG = Math.atan2(D.V[0], D.V[1]);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), at = new THREE.Vector3();
  const stand = (d, w, yaw) => { const [x, z] = D.at(d, w); return m4.compose(at.set(x, h(x, z), z), q.setFromAxisAngle(up, yaw), one); };
  const unit = (name, tint = null) => tinted(file, name, Object.fromEntries(Object.keys(file.head.units[name].pieces).map((p) => [p, tint?.[p] ?? 0xffffff])));
  let gathered = [];
  return {
    CARS, ALONG,
    put(name, d, w, yaw, tint) { gathered.push(unit(name, tint).applyMatrix4(stand(d, w, yaw))); },
    // what was put since the last time, as one piece
    mesh(name, within) {
      const g = mergeGeometries(gathered);
      for (const x of gathered) x.dispose();
      gathered = [];
      metreUV(g, 'render');
      const m = new THREE.Mesh(cardOnly(g), mat);
      m.name = name; m.receiveShadow = true;
      if (within) m.userData.within = within;
      return m;
    },
    // the start arch, in the frame of arch.js (its z the way the cars go)
    arch: () => new THREE.Mesh(cardOnly(metreUV(unit('arch').rotateY(Math.PI), 'render')), mat),
    cone: () => [unit('cone'), plain],
    // copies of one unit at many places, in pieces of `n` along the strip
    copies(name, spots, n, yaw, within) {
      const g = unit(name), out = [];
      for (let i = 0; i < spots.length; i += n) {
        const part = spots.slice(i, i + n), im = new THREE.InstancedMesh(g, plain, part.length);
        part.forEach(([d, w], k) => im.setMatrixAt(k, stand(d, w, yaw)));
        roundAll(im, 0);
        im.receiveShadow = true;
        im.userData.within = phone ? within / 2 : within;
        out.push(im);
      }
      return out;
    },
  };
}

// ---- cloth with a picture on it: f(s, t) with s and t from 0 to 1 -> [d, w, y over the ground at d0], in the cell of the boards' picture
export function cloth(out, D, h, [d0, w0], f, ns, nt, cell) {
  const [x0, z0] = D.at(d0, w0), g = h(x0, z0), n = out.pos.length / 3;
  for (let j = 0; j <= nt; j++) for (let i = 0; i <= ns; i++) {
    const [d, w, y, u = i / ns, v = j / nt] = f(i / ns, j / nt), [x, z] = D.at(d, w);
    out.pos.push(x, g + y, z);
    out.uv.push(cell[0] + (cell[2] - cell[0]) * u, cell[1] + (cell[3] - cell[1]) * v);
  }
  for (let j = 0; j < nt; j++) for (let i = 0; i < ns; i++) { const a = n + j * (ns + 1) + i, b = a + ns + 1; out.idx.push(a, a + 1, b, b, a + 1, b + 1); }
}
// a banner 3.4 m long tied to the fence's panel from d on: drawn up at its five ties, loose along its foot
export const bannerAt = (d, w, k) => (s, t) => {
  const pull = Math.abs(Math.sin(Math.PI * (s * 3.4 + 0.13) / 0.78));
  return [d + 3.45 - 3.4 * s, w - 0.045 - (1 - t) * 0.03 * Math.sin(s * 9 + k) * Math.sin(Math.PI * Math.min(1, s * 4, (1 - s) * 4) / 2), 0.25 + 0.93 * t - 0.022 * pull * t + 0.012 * (1 - t) * Math.sin(s * 14 + 2 * k)];
};
// a feather flag's sail: its leading edge along the pole's own bend (`bend` and `feather` in dragstrip.py), full of wind
export const sailAt = (d, w, k) => (s, t) => {
  const b = Math.max(0, (t - 0.72) / 0.28), lead = 0.86 * b ** 2.1 + 0.012, y = 1.32 + 3.28 * t - 0.16 * b ** 3, x = lead + (0.9 - lead) * s;
  return [d + x, w + 0.1 * Math.sin(2.6 * x + 1.7 * t + k) * x / 0.9 + 0.03 * Math.sin(9 * x + 3 * t + k) * s, y + 0.34 * s * (1 - t) ** 2 - 0.04 * s * t, 1 - x / 0.92, (y + 0.34 * s * (1 - t) ** 2 - 1.3) / 3.32];
};
