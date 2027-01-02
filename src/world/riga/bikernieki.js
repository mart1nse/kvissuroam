// The Biķernieki circuit in Riga's pine forest (?riga=1&city=riga, src/city.js; Martin, 24 Dec 2026: "create the bikernieki racing track.
// attaching two inboard videos, go frame by frame to add all the details in blender, as much as you can see"): the High Speed Ring both
// recordings are of, 3,654 m driven clockwise. Its ground (real heights and tilts, the forest tree by tree, what a wheel is on) is in the
// map's squares and its course is src/race/bikernieki.json (tools/riga/bikernieki/README.md). Here is what lies and stands there: each wall,
// fence, kerb and bed of gravel where the plan has it (bikernieki-plan.json). Nobody stands there: no people, his rule for tracks.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { nearby } from '../../still.js';
import { askBake, bakedBytes } from '../tln/bake.js';
import { tallGrass } from '../rpl/tallgrass.js';
import { createLapLine } from '../../race/lapline.js';
import { createShelf } from '../shelf.js';
import LAP from '../../race/bikernieki.json';
import RALLY from '../../race/bikrx.json';
import { DATA, RICH_LOOK } from '../../city.js';
import { at, border, BOX, CIRCUIT, find, half, HEIGHTS, HW, inBox, inRing, L, N, P, R, RX, RXT, RZ } from './biktrack.js';
import { exactEdge } from './bikedge.js';
import { wornBed } from './bikrxmarks.js';
import { rxGround, rxLines, rxWorld } from './bikrx.js';
import { kerbBumps, kerbHeight, kerbMeshes, KERBS, kerbRuns } from './bikkerbs.js';
import { lines } from './biklines.js';
import { sides } from './biksides.js';
import { DRIFT_LINES, driftRubber } from '../driftrubber.js';
import DRIFT_COURSE from './bikernieki-drift.json';
import { plants } from './bikplants.js';
import { bikStacks, createBikTyres } from './biktyres.js';
import { RX_RISE } from './bikrxrise.js';
import { createBikMarbles } from './bikmarbles.js';
import { bikGives } from './bikbays.js';
import { bikSwitch, createBikSwitch } from './bikswitch.js';
import { createBikGives } from './bikgive.js';
import { createSand, SAND_FEEL } from './biksand.js';
import { SURFACE, surfaceArea } from '../data.js';
import PLAN from './bikernieki-plan.json';
import { FIRM } from './bikloose.js';
import ALL from './bikplan.js';                        // (with what stands beside the rallycross track)

const NEAR = 500;                                     // m past the lap's box: built as the car comes this near
const GRASS_PIC = { url: `${DATA}bikernieki-grass.jpg`, x0: BOX[0], z0: BOX[1], res: 2 };      // (tools/riga/bikernieki/paint.py)
const boxed = (r) => { let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity; for (const [x, z] of r) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); } return [x0, z0, x1, z1, r]; };
const HARD = [...PLAN.areas.paved, ...PLAN.areas.gravel].map(boxed);
const onRing = (list, x, z) => { for (let i = 0; i < list.length; i++) { const b = list[i]; if (x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3] && inRing(b[4], x, z)) return true; } return false; };

// ---- before the map squares load (src/world/riga/world.js)
// its tarmac's shades (roadtex.js: how light, warm or cool, what kind): coarse, old and pinkish pale, newer pieces blue grey, all of it dark enough
const TONE = { old: [160, 131, 44], new: [122, 121, 68], dark: [112, 123, 68], pale: [176, 129, 44], setts: [150, 128, 255] };
const LAID = { fresh: [140, 122, 68], old: [160, 131, 44], pink: [164, 138, 44], patch: [132, 123, 68], worn: [146, 126, 34] };
// (a mend of pale grey-green concrete, as along many an inside kerb: a survey patch with a dark under 0, the paler the further under)
const mint = (dark) => `rgb(${Math.round(Math.min(192, 172 - 28 * dark))},102,68)`;
const tone = ([l, w, k], dark = 0) => `rgb(${Math.round(l * (1 - 0.35 * dark))},${w},${k})`;
const LOOP = [140, 122, 68];
surfaceArea(DRIFT_COURSE.gone, SURFACE.GRASS); surfaceArea(DRIFT_COURSE.pad, SURFACE.PAVED);
export function bikWorld(world) {
  const v = world.vectors, areas = (v.areas ||= []), over = (v.overPaint ||= []), tones = (v.toneOver ||= []);
  // (the drift course's square and loop, tarmac since 2026: before, a wheel was on the map's old lawn there; under both tracks' own)
  over.push({ outer: DRIFT_COURSE.gone, cover: '#000' });                // (an old road out of the loop, lawn behind its wall)
  areas.push({ t: 1, outer: DRIFT_COURSE.pad, holes: [] }); over.push({ outer: DRIFT_COURSE.pad, cover: '#f00' }); tones.push({ outer: DRIFT_COURSE.pad, tone: tone(LOOP) });
  rxGround(v);                                                      // (the rallycross track's tarmac, under the circuit's own where they share it)
  const course = { outer: L, holes: [R.slice().reverse()] };       // (driven clockwise: its left border is the outer one)
  PLAN.areas.paved.forEach((outer, i) => { areas.push({ t: 1, outer, holes: [] }); over.push({ outer, cover: '#f00' }); tones.push({ outer, tone: tone(TONE[PLAN.tones[i]] || TONE.old) }); });
  areas.push({ t: 1, ...course });
  for (const outer of PLAN.areas.gravel) { over.push({ outer, cover: '#00f' }); tones.push({ outer, tone: 'rgb(208,130,0)' }); }          // (cream pebbles: src/world/terrain.js reads how light the tone is)
  // (painted 0.3 m past its white lines and under the whole of each kerb: the ground's program lays grass over the last half metre of tarmac beside
  // a lawn, and it lay green on the road along the lines and on the road's side of the kerbs. Only the look: a wheel's ground is exactEdge below)
  const wide = (side) => P.map((p, i) => border(i * 2, side, 0.3).slice(0, 2));
  over.push({ outer: wide(-1), holes: [wide(1).reverse()], cover: '#f00' });
  for (const K of KERBS) {                                            // (both tracks')
    const a = [], b = [], d = Math.max(0, K.begins - 0.1), e = K.ends + 0.1;
    for (let j = 0; ; j = Math.min(K.n, j + 4)) { a.push([K.X[j] + K.OX[j] * d, K.Z[j] + K.OZ[j] * d]); b.push([K.X[j] + K.OX[j] * e, K.Z[j] + K.OZ[j] * e]); if (j === K.n) break; }
    over.push({ outer: [...a, ...b.reverse()], cover: '#f00' });
  }
  tones.push({ ...course, tone: tone([152, 128, 44]) });
  for (const [m0, m1, q0, q1, look, dark] of PLAN.tarmac) {
    if (!LAID[look]) continue;
    const a = [], b = [], n = Math.max(1, Math.ceil((m1 - m0) / 4));
    for (let k = 0; k <= n; k++) { const m = m0 + ((m1 - m0) * k) / n, w = half(m) + 0.1; a.push(at(m, Math.max(-w, q0)).slice(0, 2)); b.push(at(m, Math.min(w, q1)).slice(0, 2)); }
    tones.push({ outer: [...a, ...b.reverse()], tone: look === 'patch' && dark < 0 ? mint(dark) : tone(LAID[look], dark) });
  }
  // (none of the map's own lines on it: the white ones here are the plan's)
  const was = v.markSkip;
  v.markSkip = (x, z, level) => (inBox(x, z) && (find(x, z).out < 0.7 || onRing(HARD, x, z))) || inRing(DRIFT_COURSE.pad, x, z) || (was ? was(x, z, level) : false);
  v.markSkip.baked = true;
  world.addClearing({ bushes: true, test: (x, z) => inBox(x, z) && (find(x, z).out < 1.2 || onRing(HARD, x, z) || inRing(DRIFT_COURSE.pad, x, z)) });
  const paved = HARD.slice(0, PLAN.areas.paved.length);             // (where the pit lane, a link road or the paddock joins the track the map answers)
  exactEdge(world, CIRCUIT, kerbRuns(), (x, z) => onRing(paved, x, z) || inRing(DRIFT_COURSE.pad, x, z));
  rxWorld(world, (x, z) => find(x, z).out < 0.02 || onRing(paved, x, z) || inRing(DRIFT_COURSE.pad, x, z));
  // (loose sand and pebbles hold a wheel and lie in soft waves: biksand.js; the wide old fields the rallycross's loop runs through are grass by now)
  if (SAND_FEEL) world.verge = createSand([...PLAN.areas.gravel, ...PLAN.areas.sand.filter((r) => !RALLY.pts.some(([x, z]) => inRing(r, x, z)))], (x, z) => world.surfaceAt(x, z) === SURFACE.GRAVEL);
  kerbBumps(world);
  world.addSolids(FIRM.map(([x, z, yaw, hx, hz, tall]) => ({ x, z, yaw, hx, hz, tall })));
  bikGives(world);
  bikStacks(world);                                                        // (after those: a stack sent rolling stops at them)
  bikSwitch(world);
}

export function createBikernieki(scene, world, { shadows = true, phone = false, sun = null } = {}) {
  const group = nearby(new THREE.Group());
  group.name = 'bikernieki';
  scene.add(group);
  // (the far squares are not in the page yet as it is built: the ground beside the lap is a small file of its own, tools/riga/bikernieki/ground.py)
  let land = null;
  const h = (x, z) => {
    if (world.ready(x, z)) return world.heightAt(x, z);
    if (land !== null) {
      const { H, x0, z0, nx, nz, res } = land, c = Math.floor((x - x0) / res), r = Math.floor((z - z0) / res), i = r * nx + c;
      if (c >= 0 && r >= 0 && c < nx - 1 && r < nz - 1 && H[i] && H[i + 1] && H[i + nx] && H[i + nx + 1]) {
        const u = (x - x0) / res - c, v = (z - z0) / res - r;
        return ((H[i] * (1 - u) + H[i + 1] * u) * (1 - v) + (H[i + nx] * (1 - u) + H[i + nx + 1] * u) * v) * land.step + land.off + kerbNear(x, z);
      }
    }
    const { i } = find(x, z);
    return i < 0 ? world.heightAt(x, z) : HEIGHTS[i];                      // (never without a height)
  };
  // (the map's heights carry the kerbs that world.addBump put there, the file's do not)
  const by = (out) => out > -0.6 && out < 3, kerbNear = (x, z) => (by(find(x, z).out) || by(RXT.find(x, z).out) ? kerbHeight(x, z) : 0);
  const bare = (x, z) => h(x, z) - kerbNear(x, z);
  const gives = createBikGives(world, { phone, shadows }), tyres = createBikTyres(world, { phone, shadows });
  const moving = createBikSwitch(scene, world, { mend: tyres.mendOne });
  let built = false, done = false;
  function* build() {
    askBake('bikernieki-ground');
    const buf = yield* bakedBytes('bikernieki-ground');
    if (buf) { const [x0, z0, nx, nz, res, step, off] = new Float32Array(buf, 0, 8); land = { H: new Uint16Array(buf, 32), x0, z0, nx, nz, res, step, off }; }
    const on = createShelf(group, phone);          // (a phone's many small lists on shared ones: src/world/shelf.js)
    yield* lines(on, h, { phone });
    yield* rxLines(on, h, { phone, made: moving.blacks });
    yield* wornBed(on, world, h, { phone });
    yield* kerbMeshes(on, bare, { phone });
    // (the drift course's black: tools/riga/bikernieki/drift/rubber.py)
    if (DRIFT_LINES) yield* driftRubber(on, { mid: DRIFT_COURSE.mid, long: 560, wide: 22, name: 'bikernieki drift lines', top: bare, strong: moving.black, made: moving.blacks });
    yield* on.flush();
    yield* sides(on, bare, { phone, shadows, own: [tyres, gives], world, sets: moving.groups });
    yield* on.flush();
    yield* plants(on, bare, { phone, shadows });
    // the verges' own blades from the tarmac or a kerb's back out, mown short; none on what is paved, gravel or bare
    if (RICH_LOOK) {
      const back = { 1: new Float32Array(N).fill(0.2), '-1': new Float32Array(N).fill(0.2) }, no = [...HARD, ...[...PLAN.areas.sand, ...PLAN.areas.earth, ...PLAN.areas.dust].map(boxed)];
      for (const K of KERBS) if (K.T === CIRCUIT) for (let i = Math.floor(K.from / 2); i <= Math.ceil(K.to / 2); i++) { const k = ((i % N) + N) % N; back[K.side][k] = Math.max(back[K.side][k], K.ends + 0.08); }
      yield* tallGrass(on, world, { P, HW, NORM: P.map((p, i) => [RX[i], RZ[i]]), N }, (side, s) => back[side][((Math.round(s) % N) + N) % N], {
        phone, thin: 1, pic: GRASS_PIC, tone: 1, tip: 0.4, tall: 0.34, tint: [0.42, 0.5, 0.24, 0.6], own: true, y: h, bandOk: (x, z) => find(x, z).out > 0 && RXT.find(x, z).out > 1 && !onRing(no, x, z) });
    }
    yield* on.flush();
    land = null;
    done = true;
  }
  const near = (car) => inBox(car.x, car.z, NEAR);
  // the racing line, darker where the cars go, their tyre marks and the tarmac's sealed cracks (tools/riga/bikernieki/line.py; ?pline=0 without)
  const worn = /[?&]pline=0/.test(location.search) ? null : createLapLine(group, {
    lap: LAP, url: `${DATA}bikernieki-line.json`, label: 'bikernieki line', y: (x, z) => world.heightAt(x, z), ready: (x, z) => world.ready(x, z),
    share: (x, z) => { const { out } = find(x, z); return out < 0 ? 1 : out < 1 ? 1 - out : 0; }, soil: () => 0, rubber: [0.36, 0.41, 0.52], tyre: [0.36, 0.4, 0.5], core: 1, blot: 0.5, drop: Infinity,
  });
  // (and the rallycross track's: tools/riga/bikernieki/rx/line.py)
  const wornRx = worn && createLapLine(group, {
    lap: RALLY, url: `${DATA}bikrx-line.json`, label: 'bikernieki rallycross line', y: (x, z) => world.heightAt(x, z), ready: (x, z) => world.ready(x, z),
    share: (x, z) => { const { out } = RXT.find(x, z); return out < 0 ? 1 : out < 1 ? 1 - out : 0; }, soil: () => 0, rubber: [0.4, 0.42, 0.5], tyre: [0.36, 0.4, 0.5], core: 1, blot: 0.6, drop: Infinity,
  });
  const marbles = worn && createBikMarbles(group, world, { phone, sun });          // (it asks the worn lines where nothing lies)
  return {
    group,
    get rxOn() { return RX_RISE.on; },            // (our car is on the rallycross's way)
    // once a frame: round whom the loose rubber is drawn, our own car or null, the others'
    drive(round, own, dt, others) { if (marbles && round && near(round)) marbles.drive(round, own, dt, others); },
    info: () => ({ built, done, marbles: marbles?.info(), runs: ALL.runs.length, things: ALL.things.length, solids: ALL.solids.length, tyres: tyres.info(), gives: gives.info(), sets: moving.info() }),
    // (is: { lap, run }, what of its walls stands now: bikswitch.js)
    tick(car, dt, sound, own, is) { tyres.tick(car, dt, sound, own, is.run || is.drift); if (done) moving.step(dt, car, own, is); gives.tick(dt); },
    look(at, dt, own) { tyres.look(at, dt); if (done) moving.step(dt, at, own, { lap: !at.lap || at.lap === 'toomemagi', run: at.lap === 'driftrun', met: false }); },
    mend: tyres.mend,
    update(car) {
      if (worn && car && near(car)) { worn.update(car); if (RXT.inBox(car.x, car.z, NEAR)) wornRx.update(car); if (done && worn.loaded() && (wornRx.loaded() || !RXT.inBox(car.x, car.z, NEAR))) marbles?.update(car); }
      if (built || !car || !near(car) || !world.ready(car.x, car.z)) return;
      built = true;
      jobs.add(build, 'bikernieki');
    },
  };
}
