// The inside of the left from Kose tee onto Lükati tee (Martin, 28 Nov 2026, with Street View shots at 64 and 25
// Kose tee: "add 2-3 trees and some bush into the corner, but leave roughly 2m from apex"). The map's own trees
// begin 16 m back from the corner, so the grass triangle could be driven straight over.
// 29 Nov 2026, a red line on a picture of the game: "remove the trees and bushes currently set on the asphalt part ...
// add a 1m gravel part into the inside of the corner. apex 1m and tapering to no gravel 10m before and after apex".
// His line is the asphalt's edge on the air photo (EDGE below, traced on it at 3 px a metre: the corner is far rounder
// and further in than the lap's glowing edge, which keeps to the lap line). Up to it the ground is asphalt, to be driven
// on; beyond it a strip of gravel, 1 m wide at the apex and none 10 m along the edge either way, then the grass. The two
// trees and two bushes that stood on the asphalt are gone, one bush moved back off the gravel; one tree and five bushes
// are left in the grass. Nothing on the asphalt or the gravel.
// 30 Nov 2026: "there are 4 bushes inside of the corner which is prime cutting area. if you touch those bushes make the
// car jump up somewhat", and "also the tree that is closest to the apex. draw a yellow line 45 degrees with the road to
// onside of the forest" (a blue line on a picture, from that tree into the woods). The bushes, and the ground round the
// tree's trunk, throw a car up as it meets them (src/cars/bushhop.js; the trunk itself is solid as ever), and the
// spectators' yellow tape (laptape.js, breakable) runs on stakes from the tree into the woods, halfway between the
// two roads' ways.
import * as THREE from 'three';
import LAP from '../../race/pirita.json';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { TALLINN } from '../../city.js';
import { surfaceArea, SURFACE } from '../data.js';
import { leafyPlants } from '../streetkit.js';
import { KOSE_IN } from '../../race/piritaedge.js';
import { addHopBushes } from '../../cars/bushhop.js';
import { KOSE_TAPE_DIR } from '../../race/piritacuts.js';
import { lapTape } from './laptape.js';
import { lapShapes } from './lapshapes.js';

const APEX = [304.7, 491.7];                                              // the corner, for when to build
const TREES = [[296.5, 487.5, 11, 6]];                                     // [x, z, height, crown]
const SHRUBS = [[300.0, 485.3, 3.2, 2.0], [298.4, 484.4, 3.4, 2.2], [302.0, 483.0, 3.2, 2.1], [305.0, 478.0, 2.8, 1.8], [293.6, 486.6, 2.8, 1.7]];   // [x, z, width, height]

// the asphalt's inside edge, from Lükati tee (north) round to Kose tee (west), where it meets the lap's own edge
// (KOSE_IN in src/race/piritaedge.js: the lap's pink glow follows it too)
const EDGE_PTS = KOSE_IN.edge;
const APEX_AT = [303.4, 485.7];                // the apex: the edge's point furthest into the corner
// the tape: from the tree into the woods, along the line halfway between Kose tee's way in and Lükati tee's way out
// (45 degrees from each), stakes 6.5 m apart. Going through the bushes costs 5 s on a lap, crossing the tape's line
// inside the tree 20 s (src/race/piritacuts.js, KOSE_BUSHES and KOSE_TAPE: keep them with these).
const TAPE = [1, 7.5, 14, 20.5].map((d) => [TREES[0][0] + KOSE_TAPE_DIR[0] * d, TREES[0][1] + KOSE_TAPE_DIR[1] * d]);
const GRAVEL_W = 1, GRAVEL_RUN = 10;           // m wide at the apex, m along the edge to none either way
const LAP_SPAN = [364, 394];                   // lap points from Kose tee round to Lükati tee, past both ends of the edge

// the edge every half metre (Catmull-Rom through the traced points), each [x, z, metres along, out x, out z], `out`
// pointing into the grass
function edgeLine() {
  const E = EDGE_PTS, pts = [];
  for (let k = 0; k < E.length - 1; k++) {
    const p0 = E[Math.max(0, k - 1)], p1 = E[k], p2 = E[k + 1], p3 = E[Math.min(E.length - 1, k + 2)];
    const n = Math.max(1, Math.round(Math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 0.5));
    for (let j = 0; j < n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t;
      const f = (a, b, c, d) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (3 * b - a - 3 * c + d) * t3);
      pts.push([f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  pts.push(E[E.length - 1].slice());
  let s = 0;
  return pts.map((p, k) => {
    if (k) s += Math.hypot(p[0] - pts[k - 1][0], p[1] - pts[k - 1][1]);
    const a = pts[Math.max(0, k - 1)], b = pts[Math.min(pts.length - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    return [p[0], p[1], s, -(b[1] - a[1]) / l, (b[0] - a[0]) / l];
  });
}
const EDGE = edgeLine();
// what throws a car up: each bush (a circle a little inside its leaves) and a ring round the tree's trunk, none of it
// within HOP_CLEAR of the asphalt's edge (Martin, 2 Dec 2026: "check actually that within 1m from the edge of the
// tarmac there are no lumps"; the tree's 1.3 m ring came to 0.3 m from it, so a car with its wheels on the asphalt
// was thrown)
const HOP_CLEAR = 1;
const edgeDist = (x, z) => EDGE.reduce((m, e) => Math.min(m, Math.hypot(e[0] - x, e[1] - z)), Infinity);
const hopR = (x, z, r) => Math.max(0, Math.min(r, edgeDist(x, z) - HOP_CLEAR));
const HOPS = [...SHRUBS.map(([x, z, w, h]) => [x, z, hopR(x, z, w * 0.42), h]), ...TREES.map(([x, z]) => [x, z, hopR(x, z, 1.3), 3])]
  .filter((b) => b[2] > 0.2);
const APEX_S = EDGE.reduce((m, e) => (Math.hypot(e[0] - APEX_AT[0], e[1] - APEX_AT[1]) < Math.hypot(m[0] - APEX_AT[0], m[1] - APEX_AT[1]) ? e : m))[2];
const gravelW = (s) => GRAVEL_W * Math.max(0, 1 - Math.abs(s - APEX_S) / GRAVEL_RUN);

// the asphalt: from the edge to the lap's middle line, all round the corner
const ASPHALT = [...EDGE.map((e) => [e[0], e[1]]), ...LAP.pts.slice(LAP_SPAN[0], LAP_SPAN[1] + 1)];
// the gravel: out from the edge by its width, a hair onto the asphalt so that no grass shows between
const GRAVEL = (() => {
  const run = EDGE.filter((e) => Math.abs(e[2] - APEX_S) <= GRAVEL_RUN);
  return [...run.map(([x, z, , ox, oz]) => [x - ox * 0.05, z - oz * 0.05]), ...run.slice().reverse().map(([x, z, s, ox, oz]) => [x + ox * gravelW(s), z + oz * gravelW(s)])];
})();
// (for the tyres and the sound: the map's 1 m surface cells, before the map squares load)
if (TALLINN) { surfaceArea(ASPHALT, SURFACE.PAVED); surfaceArea(GRAVEL, SURFACE.GRAVEL); }

// the ground's paint (src/world/roadtex.js): asphalt up to the edge, the gravel strip over it
export function koseKurvVectors(vectors) {
  const over = (vectors.overPaint ||= []);
  over.push({ cover: '#f00', outer: ASPHALT.map(([x, z]) => [x, z]) });
  over.push({ cover: 'rgb(0,0,255)', outer: GRAVEL.map(([x, z]) => [x, z]) });
}
// (for tests: the edge, the gravel's width along it)
export const koseKurvEdge = { EDGE, APEX_S, gravelW, edgeDist, HOPS, HOP_CLEAR };

export function createKoseKurv(scene, world, { shadows = true, wood = null } = {}) {
  world.addTrees(TREES.map(([x, z, h, c]) => [x, z, h, c, 0]));
  addHopBushes(world, HOPS);
  const group = still(new THREE.Group());
  scene.add(group);
  const tape = lapTape(world, group, wood);
  let built = false;
  return {
    hops: HOPS, tape: TAPE, tapeObj: tape,
    update(car) {
      tape.update(car);
      if (built || !car || Math.hypot(car.x - APEX[0], car.z - APEX[1]) > 330 || !world.ready(APEX[0], APEX[1])) return;
      built = true;
      jobs.add(function* koseKurv() {
        yield 'frame';
        const leafy = leafyPlants(group, shadows);
        if (!leafy.ok) return;
        SHRUBS.forEach(([x, z, w, h], k) => leafy.bush(x, world.heightAt(x, z) - 0.05, z, w, h, k * 1.9, [0.78 + (k % 3) * 0.07, 0.9 + (k % 2) * 0.06, 0.8 + (k % 4) * 0.04]));
        leafy.finish();
        yield;
        tape.build([TAPE], (yield* lapShapes())?.stake);
      }, 'kose kurv');
    },
  };
}
