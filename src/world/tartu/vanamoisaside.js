// What stands beside the Vanamõisa ringrada, as the newsreel of the first races has it (tools/tartu/blender/vanamoisa.py the shapes, tools/tartu/vanamoisa/side.py
// where each stands and which are guessed): young trees cut back and limewashed, bare poles with loudspeakers, wire poles, the white gate and plank edge of the
// pits, the bends' names, straw, the banner over the line. One merged piece a kind of distance and a stretch of the lap. All of it gives way to a car, as heavy
// as it is (`world.giveWay`, src/world/props.js); the judges' stand alone stays where it is.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { loadUnits, tinted } from '../blenderkit.js';
import { cardOnly } from '../cardonly.js';
import { grainy, metreUV } from '../grain.js';
import { cutOut } from '../loosecut.js';
import { slimColours, slimNormals } from '../slim.js';
import PLAN from './vanamoisaplan.js';

const FILE = '/data/tartu/bake/vanamoisa.bin';
// kg, half the width of the foot a car runs into (m), and where the feet stand for what is long: [along it, through it, half a width]
const post = (kg, r) => ({ kg, r });
const row = (kg, r, l) => ({ kg, r, feet: l.map((u) => [u, 0, r]) });
const board = row(38, 0.07, [-0.9, 0.9]);
const LOOSE = {
  pole: post(190, 0.13), tallpole: post(260, 0.15), wirepole: post(230, 0.14), pollard: post(150, 0.12), boxpost: post(36, 0.08), stone: post(70, 0.1),
  horn: row(170, 0.13, [0, 2.1]), gate: row(46, 0.07, [-1.5, 0, 1.5]), plank: row(52, 0.07, [-1.9, 0, 1.9]), bales: row(85, 0.3, [-1, -0.5, 0, 0.5, 1]),
  linna: board, jurioo: board, povvatu: board, vana: board, cloth: row(230, 0.13, [-5.6, 5.6]),
};
const SMALL = new Set(['bales', 'stone', 'plank', 'boxpost']);       // (drawn only from near)
const STAND = { hx: 1.95, hz: 1.2 };

let file;
export const askSide = () => { if (file === undefined) { file = null; loadUnits(FILE).then((f) => { file = f || false; }); } };
const shapes = new Map();
function shape(name) {
  let s = shapes.get(name);
  if (s) return s;
  const u = file.head.units[name];
  if (!u) { console.warn('vanamõisa: no shape', name); return null; }
  const geo = tinted(file, name, Object.fromEntries(Object.keys(u.pieces).map((p) => [p, 0xffffff])));
  metreUV(geo, 'render');
  geo.computeBoundingBox();
  const { min, max } = geo.boundingBox;
  shapes.set(name, (s = { geo, box: [min.x, min.y, min.z, max.x, max.y, max.z] }));
  return s;
}
let mat;

// one stretch of the lap, from metre a to b, in a queued build
export function* sideThings(group, world, h, a, b, { shadows = true, phone = false } = {}) {
  askSide();
  while (file === null) yield 'wait';
  if (!file) return;
  mat ||= grainy(new THREE.MeshLambertMaterial({ vertexColors: true }), 'render');
  for (const small of [false, true]) {
    const mine = PLAN.filter((t) => t[4] >= a && t[4] < b && SMALL.has(t[0]) === small);
    if (!mine.length) continue;
    const [ox, oz] = [mine[0][1], mine[0][2]], oy = h(ox, oz), geos = [], put = [];
    let n = 0;
    for (const t of mine) {
      const s = shape(t[0]);
      if (!s) continue;
      // (the lowest of its own feet: nothing of it hangs over the falling ground beside the road)
      const [name, x, z, yaw] = t, cs = Math.cos(yaw), sn = Math.sin(yaw);
      let y = h(x, z);
      for (const [u] of LOOSE[name]?.feet || []) y = Math.min(y, h(x + cs * u, z - sn * u));
      const g = s.geo.clone().rotateY(yaw).translate(x - ox, y - oy, z - oz);
      geos.push(g);
      put.push([t, y, n, g.index.count, s.box]);
      n += g.index.count;
      yield;
    }
    yield 'frame';
    const g = mergeGeometries(geos);
    for (const e of geos) e.dispose();
    slimNormals(g); slimColours(g);
    const m = new THREE.Mesh(cardOnly(g, { index: false }), mat);
    m.name = small ? 'vanamõisa straw' : 'vanamõisa trackside';
    m.position.set(ox, oy, oz);
    m.castShadow = shadows; m.receiveShadow = true;
    m.userData.within = small ? (phone ? 110 : 190) : (phone ? 260 : 420);
    group.add(m);
    yield;
    const gives = [], firm = [];
    for (const [[name, x, z, yaw], y, first, many, box] of put) {
      const l = LOOSE[name], cs = Math.cos(yaw), sn = Math.sin(yaw);
      if (!l) firm.push({ x, z, yaw, ...STAND });
      else if (!world.giveWay) for (const [u] of l.feet || [[0]]) firm.push({ x: x + cs * u, z: z - sn * u, yaw, hx: l.r, hz: l.r });
      else {
        const long = box[4] > 3 && box[4] > 3 * Math.max(box[3] - box[0], box[5] - box[2]) ? box[4] : 0;
        const feel = [];
        if (!long) for (const u of [box[0], box[3]]) for (const q of [Math.max(0, box[1]), box[4]]) for (const v of [box[2], box[5]]) feel.push([u, q, v]);
        gives.push({ id: `v:${name}_${x}_${z}`, x, y, z, cs, sn, mass: l.kg, reach: l.r, span: l.feet, stands: [Math.max(0.1, l.r), box[4]], long, feel: long ? undefined : feel, ...cutOut([[m, [first, many]]], x, y, z, box) });
      }
    }
    if (firm.length) yield* world.addSolidsSteps(firm);
    if (gives.length) world.giveWay(`vanamõisa ${a} ${small}`, gives);
    yield;
  }
}
