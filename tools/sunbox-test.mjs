// Where the box of the sun's shadow stands (src/sunbox.js), without a page:
//   node tools/sunbox-test.mjs [log]        (a second)
//
// Martin, 26 Dec 2026, driving round Helsinki: "perhaps a bit of stutteriness aswell when driving around". The kept shadow was drawn
// again in three frames of every four at 130 km/h, because its box stepped nine times a second. This drives made-up cars at
// 20 to 340 km/h, straight, through bends, over crests and sliding, with the kept shadow of src/shadowcache.js played by a few
// lines (a new box shows some frames after it was begun), and holds what must be so whatever the numbers in there:
//   - the box steps seldom: under three times a second at 130 km/h, and hardly at all in the town;
//   - what shows never reaches outside the picture that is read, and goes along evenly: no standing still and no jump;
//   - a step is whole pixels of the picture across and up it, so nothing that stood in both boxes moves by a part of one;
//   - a jump across the map says so, a car that stands moves nothing, and the two older ways stay what they were.
import * as THREE from 'three';
import { createSunBox, sunWinLines, SUN_WIN } from '../src/sunbox.js';
const LOG = process.argv.includes('log');
let bad = 0;
const check = (ok, what) => { console.log(`  ${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) bad++; };

const SIZE = 140, PIXELS = 2048, WAY = new THREE.Vector3(-170, 190, 130);
function light() {
  const sun = new THREE.DirectionalLight();
  Object.assign(sun.shadow.camera, { left: -SIZE / 2, right: SIZE / 2, top: SIZE / 2, bottom: -SIZE / 2 });
  sun.shadow.mapSize.set(PIXELS, PIXELS);
  return sun;
}
const Z = WAY.clone().normalize(), X = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), Z).normalize(), Y = new THREE.Vector3().crossVectors(Z, X);

// drives for some seconds; how: { kmh, turn (degrees a second), hill (m up and down), slide (degrees the camera looks aside), fps, parts, keep, steps, refresh (s; the kept part drawn again anyway) }
function drive(how, secs = 20) {
  const { kmh = 130, turn = 0, hill = 0, slide = 0, fps = 60, parts = 3, keep = true, steps = false, refresh = 0.5, from = 0 } = how;
  const sun = light(), box = createSunBox(sun, { keep, steps, parts }), cam = new THREE.PerspectiveCamera(), p = new THREE.Vector3(), T = sun.target.position;
  const at = new THREE.Vector3(), nextAt = new THREE.Vector3(), mid = new THREE.Vector3(), was = new THREE.Vector3(), last = new THREE.Vector3(), step = new THREE.Vector3();
  let left = -1, dirty = false, since = 0, yaw = from, begun = 0, shares = 0, edge = 0, uneven = 0, off = 0, leaps = 0, first = true;
  const dt = 1 / fps, v = kmh / 3.6, n = Math.round(secs * fps);
  for (let i = 0; i < n; i++) {
    yaw += turn * Math.PI / 180 * dt;
    p.x += Math.sin(yaw) * v * dt; p.z -= Math.cos(yaw) * v * dt; p.y = hill * Math.sin(i * dt * 0.8);
    cam.rotation.set(-0.12, -yaw - slide * Math.PI / 180, 0, 'YXZ'); cam.updateMatrixWorld();
    last.copy(T);
    const moved = box.moved, leapt = box.place(p, cam, WAY, dt);
    if (i === 0) { at.copy(T); nextAt.copy(T); } else if (leapt) { leaps++; at.copy(T); left = -1; dirty = false; }
    // the kept shadow (src/shadowcache.js, arm and drawShare)
    since += dt;
    if (left < 0 && since >= refresh) { box.ahead(); dirty = true; }
    else if ((left < 0 ? at : nextAt).distanceToSquared(T) > 1e-4) dirty = true;
    if (dirty && left < 0) { nextAt.copy(T); left = parts; dirty = false; begun++; }
    if (left > 0) { shares++; if (--left === 0) { at.copy(nextAt); left = -1; since = 0; } }
    if (box.moved > moved && i > 0 && keep) { step.copy(T).sub(last); for (const w of [X, Y]) { const k = step.dot(w) / (SIZE / PIXELS); off = Math.max(off, Math.abs(k - Math.round(k))); } }
    box.shown(at);
    edge = Math.max(edge, Math.abs(SUN_WIN.x - 0.5) + SUN_WIN.z, Math.abs(SUN_WIN.y - 0.5) + SUN_WIN.z);
    // the middle of what shows, on the map: it goes on by the car's way each frame (and what the hill lifts)
    mid.copy(at).addScaledVector(X, (SUN_WIN.x - 0.5) * SIZE).addScaledVector(Y, (SUN_WIN.y - 0.5) * SIZE);
    if (!first) { const dx = mid.dot(X) - was.dot(X), dy = mid.dot(Y) - was.dot(Y), go = Math.hypot(dx, dy); if (i > fps * 2) uneven = Math.max(uneven, Math.abs(go - drive.go)); drive.go = go; } else drive.go = 0;
    was.copy(mid); first = false;
  }
  const r = { steps: box.moved / secs, begun: begun / secs, share: shares / n, edge, uneven, off, leaps, reach: box.reach };
  if (LOG) console.log('     ', JSON.stringify(how), JSON.stringify(r, (k, x) => typeof x === 'number' ? +x.toFixed(4) : x));
  return r;
}

console.log('how often the box steps and the kept shadow is drawn, a computer (three shares), nothing being built');
const quiet = { refresh: 2 };
const t130 = drive({ kmh: 130, ...quiet }), t50 = drive({ kmh: 50, ...quiet }), t0 = drive({ kmh: 0, ...quiet }), t300 = drive({ kmh: 300, ...quiet });
check(t130.steps < 3 && t130.share < 0.16, `130 km/h: ${t130.steps.toFixed(1)} steps a second, a share of the shadow in ${(t130.share * 100).toFixed(0)} % of the frames`);
check(t50.steps < 1.4 && t50.share < 0.08, `50 km/h: ${t50.steps.toFixed(1)} steps a second, ${(t50.share * 100).toFixed(0)} % of the frames`);
check(t300.steps < 8 && t300.share < 0.4, `300 km/h: ${t300.steps.toFixed(1)} steps a second, ${(t300.share * 100).toFixed(0)} % of the frames`);
check(t0.steps * 20 <= 1, `a car that stands: ${(t0.steps * 20 - 1).toFixed(0)} steps in 20 s after the first`);
const old = drive({ kmh: 130, steps: true, ...quiet });
check(old.share > 0.4 && old.edge === 0.5 && old.off < 0.01, `the way it was (?sunbox=0): ${old.steps.toFixed(1)} steps a second, ${(old.share * 100).toFixed(0)} % of the frames, all of the box showing`);

console.log('what shows, whichever way and however fast');
let worst = { edge: 0, uneven: 0, off: 0 }, n = 0, leaps = 0, where = '';
for (const parts of [1, 2, 3]) for (const fps of [30, 60, 120]) for (const kmh of [20, 90, 170, 260, 340]) for (const from of [0, 0.7, 1.9, 3.3, 5.1]) for (const how of [{}, { turn: 40 }, { turn: -25, slide: 35 }, { hill: 14 }]) {
  const r = drive({ kmh, from, parts, fps, ...how }, 6); n++; leaps += r.leaps;
  if (r.uneven * fps > worst.uneven) where = JSON.stringify({ kmh, from: +from.toFixed(1), parts, fps, ...how });
  worst = { edge: Math.max(worst.edge, r.edge), uneven: Math.max(worst.uneven, r.uneven * fps), off: Math.max(worst.off, r.off) };
}
check(worst.edge <= 0.5 + 1e-9, `${n} drives: never outside the picture that is read (${(worst.edge * SIZE).toFixed(2)} m of ${SIZE / 2} at most)`);
check(worst.uneven < 1.5, `it goes along evenly: ${worst.uneven.toFixed(2)} m a second more or less from one frame to the next at most ${where}`);
check(worst.off < 0.01, `every step whole pixels of the picture (${worst.off.toFixed(4)} of one off at most)`);
check(leaps === 0, `no drive is taken for a jump (${leaps})`);

console.log('a jump, a standing car, the ways without a kept shadow');
{
  const sun = light(), box = createSunBox(sun, { parts: 3 }), cam = new THREE.PerspectiveCamera(), p = new THREE.Vector3(10, 3, 20);
  cam.updateMatrixWorld();
  const one = box.place(p, cam, WAY, 1 / 60), t0 = sun.target.position.clone();
  p.set(900, 12, -400);
  const two = box.place(p, cam, WAY, 1 / 60);
  check(!one && two, 'the first place is no jump, one of 900 m is');
  check(sun.target.position.distanceTo(p) < 13 && t0.distanceTo(new THREE.Vector3(10, 3, 20)) < 13, `the box stands there at once (${sun.target.position.distanceTo(p).toFixed(1)} m ahead)`);
  // where the sun's line through the box's middle meets the ground: the trees whose shade falls into the box are looked for round it
  const k = (sun.target.position.y - 12) / Z.y;
  check(Math.hypot(sun.target.position.x - Z.x * k - box.mid.x, sun.target.position.z - Z.z * k - box.mid.z) < 1e-6, 'the box says where its middle meets the ground');
  // a car that has stopped: the next drawing of the kept part brings the box over it, and then nothing moves any more
  for (let i = 0; i < 200; i++) { p.x += 0.5; box.place(p, cam, WAY, 1 / 60); }
  for (let i = 0; i < 120; i++) box.place(p, cam, WAY, 1 / 60);
  box.ahead(); box.shown(sun.target.position);
  check(Math.abs(SUN_WIN.x - 0.5) * SIZE < 3.1 && Math.abs(SUN_WIN.y - 0.5) * SIZE < 3.1 && !box.ahead(), `standing, the box comes over it with the next drawing (${(Math.abs(SUN_WIN.x - 0.5) * SIZE).toFixed(2)} m off)`);
}
const every = drive({ keep: false, parts: 1, kmh: 60 });
check(every.edge === 0.5 && every.steps > 55 && every.reach === 70, `with no kept shadow the box goes along each frame and all of it shows (${every.steps.toFixed(0)} a second)`);

console.log('three.js\'s own shadow lines');
sunWinLines();
const C = THREE.ShaderChunk.shadowmap_pars_fragment;
check(/uniform vec4 uSunWin/.test(C) && /shadowCoord\.xyz \/= shadowCoord\.w;\s+if \( sunWinIn\( shadowCoord\.xy \) <= 0\.0 \) return 1\.0;/.test(C) && /if \( shadowIntensity <= 0\.0 \) return 1\.0;/.test(C) && /shadowIntensity \* smoothstep/.test(C), 'the soft edge and the two early ways out stand in them');
check(THREE.ShaderLib.standard.uniforms.uSunWin?.value === SUN_WIN && THREE.ShaderLib.lambert.uniforms.uSunWin?.value === SUN_WIN && THREE.UniformsLib.lights.uSunWin.value === SUN_WIN, 'every lit material reads the one set of figures');

console.log(bad ? `\n${bad} failed` : '\nall ok');
process.exit(bad ? 1 : 0);
