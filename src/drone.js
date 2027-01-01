// The drone (Martin, 29 Dec 2026: "pressing D makes the cam go up, like half the wasy of the overhead cam but tilted a bit more to the front. the car
// shoudl still be visible ... the controls control the drone. left or right button turns the drone left or right. up and down buttons are for forward and
// backward movement ... only for desktop. button to get back to my car, for instance C takes you back and D takes you back", then "are we using 1 and 2
// anywhere? perhaps use those for up and down movmement").
//
// 7 sends it up behind the car (30 Dec 2026: he, "have an option for drone shot and dron fix toggle to be near each other", then of 7 and 8, beside the side views' 5 and 6: "ok, yes7 and
// 8"; D until then, O and P for two hours), and 7, C or Esc bring the view back. 8 fixes its shot ("once i have found a very nice angle of the car, then perhaps i could fix the cam in its place with a button and
// take over the controls of the car"): the drone then goes along with the car from where it hangs, the car is driven, and 8 has the drone back. The car brakes by itself and stands,
// seen by the others as ever; no lap or race knows of the drone. A computer's alone. What of the game follows it, not the car, asks `body` (a stand-in with
// a car's fields, at the ground under the drone; null while it is not flying): the map round it, the places, the minimap, the shadows.
// 9 leaves it standing in the air where it hangs, as on a tripod ("for 9: if i drive the car, the drone shots stays where i put it and i can drive around in the frame or outside of it"): the
// car is driven, `body` then stands some way before the camera, where it looks, and never moves. And D is 7's twin again where the arrows drive ("still add the option to open drone view from D aswell").
// 0 finds a camera for itself (31 Dec 2026; "clicking 0 puts you in drone mode that is locked and car is freely drivable in that scene"): the best picture there is round the car, mostly a long
// lens from far off (src/scenic.js), left standing as 9's; 0 again is another one. The car brakes for the dark moment it takes, a lap goes on.
// tools/drone-test.mjs holds the rules.
import { setText } from './settext.js';
import { createScout } from './scenic.js';

const UP = 15, BACK = 17, TILT = -0.42;     // m over and behind the car as it goes up, and how far it looks down (rad)
const SLOW = 13, FAST = 30, FAST_AT = 45;   // m/s near the ground, and from this height (m)
const RISE = 9;                             // m/s up and down
const TURN = 1.35;                          // rad/s
const EASE = 2.8, TURN_EASE = 5;            // how briskly it comes up to speed and stops (1/s)
const OVER = 1.3;                           // m it keeps over what is under it
const HIGH = 80;                            // m over the ground, at most
const REACH = 500, EDGE = 60;               // m from the car, at most, and the way over which it slows down to that
const GLIDE = 0.9;                          // s from the car's view to the drone's, and back when it is near
const NEAR = 70;                            // m from the car: from further off the view goes dark and is back at the car
const DARK = 0.25, LIGHT = 0.45;            // s of that
const SKIN = 0.9;                           // m it keeps from a wall
const DRAG = 0.0032;                        // rad a pixel of a mouse drag
// The lens (he, the same evening: "perhaps scroll zooms in and out? liek telezoom optics to wide lens"): how many times nearer than the drone's own view of
// 55 degrees. From some 84 degrees to 1.2 (50 times: he, 30 Dec 2026, "allow to zoom in more in the drone shot, like to 50x"; 5 before). Past CALM it also flies and climbs the
// slower the longer the lens, or what it looks at is out of the picture at a touch.
const FOV = 55;
export const T0 = Math.tan(FOV * Math.PI / 360);
const WIDE = 0.58, TELE = 50, CALM = 5, NOTCH = 0.002, LENS_EASE = 9;
// And a long one has a little lens blur (he, a minute on: "telephoto can have a bit of lens blur too"): sharp where it looks, soft before and behind that
const BLUR = 0.95, BLUR_FROM = 1.4, BLUR_ALL = 4, SEES = 400;
// The fixed shot: no further off than this (m; the map is loaded round the car, and the lens makes the car as large as it was), and how briskly it swings round as the car's
// way turns, rises over what comes between it and the car or comes in, and goes back out (1/s)
const FIX_FAR = 150, SWING = 1.7, WAY = 0.6, CLOSER = 4, WIDER = 0.9, RISES = [0, 0.12, 0.25, 0.4, 0.6], FIX_WIDE = 0.5;
// The camera left standing: from nearer than this the way back to the car is a cut with the car driven on; from further off it waits, dark, until what stands near the car is there (m).
// What is fine near the view is laid round a point before it, as far off as the lens and what it looks at ask, this much at most (m)
const CUT = 200, AHEAD = 200;
const EARS = !/[?&]dronesound=0/.test(globalThis.location?.search || '');
const LOW_TILT = -1.45, HIGH_TILT = 0.35;

const KEYS = { ArrowUp: 'ahead', ArrowDown: 'back', ArrowLeft: 'left', ArrowRight: 'right', Digit1: 'up', Numpad1: 'up', Digit2: 'down', Numpad2: 'down',
  Digit3: 'west', Numpad3: 'west', Digit4: 'east', Numpad4: 'east' };      // (to its own left and right without turning: he, 30 Dec 2026, "could 3 and 4 move left and right (not turn but move)")
const WASD = { KeyW: 'ahead', KeyS: 'back', KeyA: 'left', KeyD: 'right' };
// (keys that would do something to the car or to the view meanwhile)
const REST = new Set(['Space', 'KeyB', 'KeyA', 'KeyZ', 'KeyX', 'KeyY', 'Tab', 'KeyU', 'KeyK', 'KeyQ', 'KeyE', 'KeyW', 'KeyS', 'ShiftLeft', 'ShiftRight', 'Digit5', 'Digit6', 'Numpad5', 'Numpad6', 'Backspace', 'KeyD', 'KeyV']);
const smooth = (t) => t * t * (3 - 2 * t);

// o: { root: the HUD, canvas, input, busy(): a screen lies over the road, may(): whether it can go up now (says why itself), started(), landed(),
//      shot(): whether a fixed shot may be taken up from the car now, note(text): a line on the screen, fade(0..1): the view's darkness, settle(): what stands near the car is made again, which is waited for while settling() }
export function createDrone(o) {
  const held = { ahead: 0, back: 0, left: 0, right: 0, up: 0, down: 0, west: 0, east: 0 };
  // (what holds the car meanwhile: its brake, then its handbrake)
  const hold = { up: 0, down: 0, left: 0, right: 0, steer: 0, handbrake: 0, look: 0, boost: 0, flip: 0, steerDirect: false };
  const aim = { x: 0, y: 0, z: 0 };         // the ground some way before it, for the sun's shadow
  const grad = [0, 0];
  let state = '';                           // '' not flying, 'up' coming from the car's view, 'fly', 'home' gliding back, 'dark' going dark on the way back,
                                            // 'back' at the car again, dark until what stands near it is there,
                                            // 'fix' the car is driven and the drone goes along, 'spot' it is driven and the drone stays, 'off' gliding back from either,
                                            // 'cut' dark on the way to another place of its own (`next`: what it is there)
  let mix = 0, t = 0, light = 0, seen = 0;                          // (seen: how much the picture is the drone's just now)
  let x = 0, y = 0, z = 0, yaw = 0, tilt = TILT, vx = 0, vz = 0, vy = 0, vYaw = 0, ground = 0;
  let world = null, body = null, shown = 0, pad = null;
  let lens = 1, lensTo = 1;                  // as it stands, and as the wheel asks
  let sight = 40, sightTo = 40, sightIn = 0, laidIn = 0;      // how far off it is sharp, where that goes to, and the frames until it is looked for again (and until what is laid round the picture is)
  // the fixed shot, as it was taken: from the car, along its way and across it, over it, which way it looks against that way, its tilt, lens and distance; and as it stands now
  let shot = null, head = 0, wayX = 0, wayZ = 0, far = 0, rise = 0, lift = 0, wantFar = 0, wantRise = 0, seenIn = 0, roof = 0;
  let spot = null, ahead0 = 0, stood = false, freeCar = false;      // the camera left standing last: its place and look; how far before it `body` is; leaving it, and with the car driven meanwhile
  let next = '', put0 = null, there = false;                         // 'cut': what comes after it, what sets that up, and whether that is done
  let gx = 0, gy = 0, gz = 0, gyaw = 0, gtilt = 0, glide = 0;        // RESET from near: how far off it still is, and how much of that is left (1 to 0)
  let scout = null, search = null, scene = null;                     // 0's: who looks for it, the search while it goes, the shot as found
  let tries = 0;                                                     // how often one has turned out to be hidden, in this press
  let told = false;                                                  // what its keys are, said once a visit
  let mine = null;                                                   // the place 9 left the camera at last (0's are not kept)
  let el = null, elZ = null, elH = null, elD = null, wasdShown = null;

  const free = () => { for (const k in held) held[k] = 0; };

  function panel(on) {
    if (on && !el) {
      el = document.createElement('div');
      el.id = 'drone';
      el.innerHTML = '<div class="who"><b>DRONE</b><span><i class="h">0</i> M UP</span><span><i class="d">0</i> M TO YOUR CAR</span><span><i class="z">1.0</i>×</span><button type="button" class="re" tabindex="-1" title="Back to where the drone starts">RESET</button></div>'
        + '<div class="hint"><span><kbd class="mv">↑ ↓</kbd>FLY</span><span><kbd class="tn">← →</kbd>TURN</span><span><kbd>1</kbd>UP</span><span><kbd>2</kbd>DOWN</span><span><kbd>3 4</kbd>LEFT, RIGHT</span><span><kbd>MOUSE</kbd>DRAG TO LOOK</span><span><kbd>SCROLL</kbd>ZOOM</span><span><kbd>8</kbd>DRIVE, IT FOLLOWS</span><span><kbd>9</kbd>DRIVE, IT STAYS</span><span><kbd>0</kbd>SCENIC SHOT</span><span><kbd>7</kbd>BACK TO YOUR CAR</span></div>';
      o.root.appendChild(el);
      const re = el.querySelector('.re');
      re.addEventListener('pointerdown', (e) => e.preventDefault());       // (the keys stay the page's)
      re.addEventListener('click', () => { re.blur(); if (state === 'fly' && !o.busy()) asked = 3; });
      elH = el.querySelector('.h'); elZ = el.querySelector('.z'); elD = el.querySelector('.d');
    }
    if (on && wasdShown !== o.input.wasd) {
      wasdShown = o.input.wasd;
      el.querySelector('.mv').textContent = wasdShown ? 'W S' : '↑ ↓';
      el.querySelector('.tn').textContent = wasdShown ? 'A D' : '← →';
    }
    if (el) el.classList.toggle('hidden', !on);
    document.body.classList.toggle('droning', on);
  }

  // What it must stay over at a point, asked from height h: the ground, water, and any deck or roof that is under it.
  function under(px, pz, h) {
    const g = world.groundAt(px, pz, h - 1.5, h - 0.4), w = world.surfaceAt(px, pz) === 4 && world.waterLevelAt ? world.waterLevelAt(px, pz) : -1e9;
    return g > w ? g : w;
  }
  // Whether a house, a wall or the map's edge stands there. (A house whose roof is not worked out yet counts as one.)
  function stands(px, pz, h) {
    if (!world.ready(px, pz)) return true;
    if (world.sdfAt(px, pz) > SKIN) return false;
    if (world.roofSoon(px, pz) === undefined) return true;
    return h < world.wallTop(px, pz, h) + 0.7;
  }

  // How far it is to the first house or ground in the middle of its picture (m); a car there is `sharpen`'s
  function looksAt() {
    const c = Math.cos(tilt), dx = Math.sin(yaw) * c, dy = Math.sin(tilt), dz = -Math.cos(yaw) * c;
    for (let d = 3; d < SEES; d *= 1.07) {
      const px = x + dx * d, py = y + dy * d, pz = z + dz * d;
      if (py < world.heightAt(px, pz) || (world.ready(px, pz) && stands(px, pz, py))) return d;
    }
    return SEES;
  }

  const standIn = (car) => Object.assign({}, car, { vx: 0, vy: 0, yawRate: 0, hit: 0, car0x: car.x, car0z: car.z, airborne: false, inWater: false, tipped: false, crash: null, mark: '#2ff3ff' });

  // where it begins: over and behind the car
  function first(car, way) {
    yaw = way; tilt = TILT;
    // (as far behind as nothing stands there: right over the car at the least, which is in the open or it could not go up)
    let back = BACK;
    y = car.y + UP;
    const sx = Math.sin(yaw), sz = -Math.cos(yaw);
    while (back > 5 && stands(car.x - sx * back, car.z - sz * back, y)) back -= 3;
    x = car.x - sx * back; z = car.z - sz * back;
    tilt = Math.min(TILT, 0.36 - Math.atan2(UP, back));      // (nearer, it looks down more: the car stays in the picture)
    ground = under(x, z, y);
    y = Math.max(y, ground + 6);
  }
  function start(w, car, camYaw) {
    if (state || !o.may()) return;
    world = w;
    first(car, camYaw);
    vx = vy = vz = vYaw = 0;
    body = standIn(car);
    lens = lensTo = 1; sight = sightTo = 40; sightIn = 0;
    if (light > 0) o.fade(0);
    state = 'up'; mix = t = light = shown = glide = 0; stood = freeCar = false; pad = null;
    follow();
    free();
    panel(true);
    o.started();
  }
  // Back to the car. now: at once, for whatever puts the car or the view elsewhere.
  function land(now = false) {
    if (!state) return;
    free();
    if (now) { done(); return; }
    if (state === 'off' || state === 'home' || state === 'dark' || state === 'back' || state === 'cut') return;
    if (state === 'fix') { state = 'off'; stood = false; return; }
    if (state === 'spot') {
      const d = Math.sqrt((x - body.car0x) ** 2 + (z - body.car0z) ** 2);
      stood = true;
      if (d < NEAR) { state = 'off'; body = null; } else { state = 'dark'; t = 0; freeCar = d < CUT; }
      return;
    }
    const d = Math.sqrt((x - body.car0x) ** 2 + (z - body.car0z) ** 2);
    if (d < NEAR) state = 'home'; else { state = 'dark'; t = 0; }
    panel(false);
  }
  const fixed = () => state === 'fix' || state === 'spot' || state === 'off';

  // ---- the fixed shot
  function fix(car, topY) {
    if (state !== 'fly' && state !== 'spot') return;
    const s = Math.sin(car.yaw), c = Math.cos(car.yaw), dx = x - car.x, dz = z - car.z;
    shot = { on: dx * s - dz * c, side: dx * c + dz * s, up: y - topY, yaw: yaw - car.yaw, tilt, lens: lensTo, dist: Math.max(3, Math.sqrt(dx * dx + dz * dz + (y - topY) * (y - topY))) };
    free(); panel(false);
    body = null; pad = null; dragId = -1; shown = 0; vx = vy = vz = vYaw = 0;
    state = 'fix'; along(car);
    o.note('THE DRONE FOLLOWS, DRIVE · 8 MOVES IT AGAIN · 9 LEAVES IT THERE · 7 BACK TO YOUR CAR');
  }
  function along(car) {
    head = car.yaw; wayX = Math.sin(head); wayZ = -Math.cos(head);
    far = shot.dist; wantFar = Math.min(far, FIX_FAR); rise = lift = wantRise = roof = 0; seenIn = 0;
  }
  // from the car, as it was fixed last
  function again(w, car) {
    if (state || !shot || !o.shot()) return;
    if (light > 0) o.fade(0);
    world = w; state = 'fix'; mix = light = glide = 0; stood = false; lens = lensTo = shot.lens; sight = sightTo = shot.dist; sightIn = 0;
    along(car); far = wantFar;
  }
  // the drone flies again from where the shot hangs, the car brakes
  function release(car) {
    if (!o.may()) return;
    body = standIn(car);
    if (state === 'fix') { lens = Math.max(WIDE, lens * far / shot.dist); lensTo = lens; }
    stood = false;
    ground = under(x, z, y); mix = 1; state = 'fly';
    follow(); free(); panel(true);
    o.started();
  }
  // ---- the camera left standing
  function leave(car) {
    if (state === 'fix') { if (roof > 0.3) return; lens = lensTo = Math.max(FIX_WIDE, lens * far / shot.dist); }
    else if (state !== 'fly') return;
    if (glide > 0) { const k = smooth(glide); x += gx * k; y += gy * k; z += gz * k; yaw += gyaw * k; tilt += gtilt * k; glide = 0; }
    mine = spot = { x, y, z, yaw, tilt, lens: lensTo };
    stand(car); mix = 1;
    o.note('THE DRONE STAYS HERE, DRIVE · 9 MOVES IT AGAIN · 8 LETS IT FOLLOW · 0 A SCENIC SHOT · 7 BACK TO YOUR CAR');
  }
  // What a long lens is sharp at (Martin, 1 Jan 2027: "shift focus to car being in ther frame. even if it is not my own"): a car that is driven, anywhere in the
  // picture, ours or somebody's, the one nearer its middle, ours and the one it is at already a little before the rest; else a parked one right in the middle;
  // else what stands there. None that a house or a hill hides. Looked for every eighth frame, and followed in each.
  let sharp = null;
  const picks = [];
  const farOff = (c) => Math.sqrt((c.x - x) ** 2 + (c.y + 0.7 - y) ** 2 + (c.z - z) ** 2);
  // (how far from the picture's middle, 1 its edge; 9 out of it, or too small there to matter)
  function offMiddle(c, t, aspect) {
    const dx = c.x - x, dy = c.y + 0.7 - y, dz = c.z - z, sy = Math.sin(yaw), cy = Math.cos(yaw), st = Math.sin(tilt), ct = Math.cos(tilt);
    const on = (dx * sy - dz * cy) * ct + dy * st;
    if (on < 3 || 1.4 < on * t * 0.02) return 9;
    const a = Math.abs(dx * cy + dz * sy) / (on * t * aspect), b = Math.abs(dy * ct - (dx * sy - dz * cy) * st) / (on * t);
    return a > 1 || b > 1 ? 9 : Math.max(a, b);
  }
  function inSight(c) {
    const all = farOff(c), dx = (c.x - x) / all, dy = (c.y + 0.7 - y) / all, dz = (c.z - z) / all;
    for (let d = 3; d < all - 3; d = Math.min(d * 1.07, d + 6)) {
      const px = x + dx * d, py = y + dy * d, pz = z + dz * d;
      if (py < world.heightAt(px, pz) || (world.ready(px, pz) && stands(px, pz, py))) return false;
    }
    return true;
  }
  function sharpest(car, camera) {
    const t = Math.tan(camera.fov * Math.PI / 360), was = sharp;
    picks.length = 0;
    const see = (c, off) => { if (off < 9) picks.push({ c, off: off - (c === was ? 0.2 : 0) }); };
    see(car, offMiddle(car, t, camera.aspect) - 0.35);
    for (const c of o.cars?.() || []) see(c, offMiddle(c, t, camera.aspect));
    for (const c of o.parked?.() || []) { const off = offMiddle(c, t, camera.aspect); if (off < 0.3) see(c, off + 2); }
    picks.sort((a, b) => a.off - b.off);
    for (let i = 0; i < picks.length && i < 4; i++) if (inSight(picks[i].c)) return picks[i].c;
    return null;
  }
  function sharpen(car, camera) {
    if (lens <= BLUR_FROM) { sharp = null; return; }
    if (--sightIn <= 0) { sightIn = 8; sharp = sharpest(car, camera); if (!sharp) sightTo = looksAt(); }
    if (sharp) sightTo = farOff(sharp);
  }
  function stand(car) {
    free(); panel(false);
    ({ x, y, z, yaw, tilt } = spot);
    pad = null; dragId = -1; shown = 0; vx = vy = vz = vYaw = 0; stood = freeCar = false;
    body = standIn(car); state = 'spot'; ahead0 = 0; sightIn = laidIn = 0;
    before();
  }
  // What it looks at stands still: the point the fine things are laid round is set once, and again only as the lens has made it another
  function before() {
    let d = Math.min(AHEAD, 40 * Math.pow(Math.max(1, lens), 0.8), Math.max(6, looksAt() * Math.cos(tilt)));
    while (d > 5 && !world.ready(x + Math.sin(yaw) * d, z - Math.cos(yaw) * d)) d /= 2;
    if (Math.abs(d - ahead0) < 0.3 * ahead0) return;
    ahead0 = d;
    body.x = aim.x = x + Math.sin(yaw) * d; body.z = aim.z = z - Math.cos(yaw) * d;
    body.y = aim.y = world.heightAt(body.x, body.z); body.yaw = yaw;
  }
  // from the car, where it was left last
  function backTo(w, car) {
    if (state || !mine || !o.shot()) return;
    spot = mine;
    const d = Math.sqrt((spot.x - car.x) ** 2 + (spot.z - car.z) ** 2);
    if (d > REACH) { o.note('YOUR CAMERA IS TOO FAR FROM HERE'); return; }
    if (light > 0) o.fade(0);
    world = w; light = glide = 0; lens = lensTo = spot.lens; sight = sightTo = Math.max(3, d);
    if (d < NEAR) { mix = 0; stand(car); } else cut('spot', () => { mix = 1; stand(car); });
  }
  // 0: the best picture round the car, from the car or from any shot
  function scenic(w, car) {
    if ((state && state !== 'fly' && state !== 'fix' && state !== 'spot') || !o.scene()) return;
    if (!state) { world = w; if (light > 0) o.fade(0); light = 0; }
    scout ||= createScout({ world, t0: T0, sun: o.sun, sees: o.sees, marks: o.marks, probe: o.probe });
    search = null; scene = null; tries = 0; panel(false);
    cut('spot', () => {
      // (looked for in the dark, once the car stands or nearly, or it would be a picture of where it was)
      if (!search) { if (car.vx * car.vx + car.vy * car.vy > 4 && t < 4 && !car.airborne) return false; search = scout.find(car); }
      const until = performance.now() + 14;
      let r;
      do r = search.next(); while (!r.done && r.value !== 'frame' && performance.now() < until);
      if (!r.done) return false;
      search = null; scene = spot = r.value;
      lens = lensTo = spot.lens; glide = 0; mix = 1; sight = sightTo = Math.max(3, spot.dist);
      stand(car);
      return true;
    });
  }
  // dark, then somewhere else, seen once what stands there is made
  function cut(to, set) { state = 'cut'; if (to !== 'spot') scene = null; next = to; put0 = set; there = false; t = 0; free(); }
  // RESET: where it began, over and behind the car, with its first look and lens
  function reset(car) {
    const again = () => { first(car, car.yaw); vx = vy = vz = vYaw = 0; lensTo = 1; follow(); };
    if ((x - car.x) ** 2 + (z - car.z) ** 2 > NEAR * NEAR) { cut('fly', () => { again(); lens = 1; glide = 0; }); return; }
    const k = glide > 0 ? smooth(glide) : 0, a = x + gx * k, b = y + gy * k, c = z + gz * k, d = yaw + gyaw * k, e = tilt + gtilt * k;
    again();
    gx = a - x; gy = b - y; gz = c - z; gyaw = Math.atan2(Math.sin(d - yaw), Math.cos(d - yaw)); gtilt = e - tilt; glide = 1;
  }
  // How far from the car, on the way out to the shot's place at this much more height, nothing stands between them (m)
  function clearTo(car, ax, az, el, full) {
    const c = Math.cos(el), sy = Math.sin(el);
    for (let d = 3.5; d < full + 1; d *= 1.07) {
      const px = car.x + ax * c * d, pz = car.z + az * c * d, py = car.y + 1 + sy * d;
      if (!world.ready(px, pz) || py < world.heightAt(px, pz) + 0.3) return d / 1.12;
      if (world.sdfAt(px, pz) < 0.6 && world.roofSoon(px, pz) !== undefined && py < world.wallTop(px, pz, py) + 0.7) return d / 1.12;
    }
    return full;
  }
  function hang(dt, car, topY) {
    // the car's way, evened: a slide or a donut does not whirl the view round, and backing up does not turn it
    const v = Math.sqrt(car.vx * car.vx + car.vy * car.vy), s = Math.sin(car.yaw), c = Math.cos(car.yaw);
    if (v > 1) {
      const g = (car.vx < -0.5 ? -1 : 1) / v, k = (1 - Math.exp(-dt / WAY)) * Math.min(1, v / 5);
      wayX += ((s * car.vx + c * car.vy) * g - wayX) * k; wayZ += ((-c * car.vx + s * car.vy) * g - wayZ) * k;
    }
    let d = Math.atan2(wayX, -wayZ) - head;
    d = Math.atan2(Math.sin(d), Math.cos(d));
    head += d * (1 - Math.exp(-SWING * Math.min(1, wayX * wayX + wayZ * wayZ) * dt));
    const hs = Math.sin(head), hc = Math.cos(head);
    let ax = hs * shot.on + hc * shot.side, az = -hc * shot.on + hs * shot.side;
    const flat = Math.sqrt(ax * ax + az * az), full = Math.min(shot.dist, FIX_FAR), el0 = Math.atan2(shot.up, flat);
    if (flat > 0.5) { ax /= flat; az /= flat; } else { ax = -hs; az = hc; }
    if (--seenIn <= 0) {
      seenIn = 4;
      let best = -1;
      for (const r of RISES) {
        if (r && el0 + r > 1.45) break;
        const f = clearTo(car, ax, az, el0 + r, full), worth = f / (1 + r);
        if (worth > best) { best = worth; wantFar = Math.max(4, f); wantRise = r; }
        if (f >= full) break;
      }
    }
    const kf = 1 - Math.exp(-(wantFar < far ? CLOSER : WIDER) * dt);
    far += (wantFar - far) * kf; rise += (wantRise - rise) * (1 - Math.exp(-(wantRise > rise ? CLOSER : WIDER) * dt));
    const el = el0 + rise, ce = Math.cos(el) * far;
    x = car.x + ax * ce; z = car.z + az * ce; y = topY + Math.sin(el) * far;
    // (over the ground there: eased, as that is rougher than the road)
    const g = world.heightAt(x, z), need = Math.max(0, g + 0.9 - y);
    lift += (need - lift) * (1 - Math.exp(-8 * dt));
    y = Math.max(y + lift, g + 0.4);
    yaw = head + shot.yaw; tilt = shot.tilt - rise;
    // (under a roof, in a hall or a tunnel, it is the car's own view)
    roof += ((world.ceilAt(car.x, car.z, car.y + 0.3) < Infinity || !o.open() ? 1 : 0) - roof) * (1 - Math.exp(-5 * dt));
  }

  function done(lit = 0) {
    const was = fixed();
    state = ''; body = null; mix = glide = seen = 0; light = lit; stood = freeCar = false;
    panel(false);
    if (!was) o.landed();
  }

  // (gliding home the stand-in is at the car already: the small things near it, parked cars, litter, fences, are laid again on the way, not after it)
  function follow() {
    const home = state === 'home';
    body.x = home ? body.car0x : x; body.z = home ? body.car0z : z; body.yaw = yaw; body.y = world.heightAt(body.x, body.z);
    const f = Math.min(35, 12 + (y - ground));
    aim.x = x + Math.sin(yaw) * f; aim.z = z - Math.cos(yaw) * f; aim.y = home ? ground : body.y;
  }

  function move(dt, car) {
    const still = state !== 'fly' && state !== 'up' || o.busy(), p = pad;
    const ahead = still ? 0 : held.ahead - held.back + (p ? p.up - p.down : 0), turn = still ? 0 : held.right - held.left + (p ? p.right - p.left : 0);
    const rise = still ? 0 : held.up - held.down + (p ? p.boost - p.handbrake : 0);
    const e = 1 - Math.exp(-EASE * dt), h = y - ground, calm = Math.max(1, lens / CALM);
    vYaw += (turn * TURN / Math.max(1, lens) - vYaw) * (1 - Math.exp(-TURN_EASE * dt));
    yaw += vYaw * dt;
    if (yaw > Math.PI) yaw -= 2 * Math.PI; else if (yaw < -Math.PI) yaw += 2 * Math.PI;
    // (forward and sideways at once is no faster than either; sideways the picture itself goes by, so a long lens slows that as much as it brings things near)
    let s = Math.max(-1, Math.min(1, ahead)), q = still ? 0 : held.east - held.west;
    const pace = (SLOW + (FAST - SLOW) * Math.min(1, Math.max(0, h / FAST_AT))) / Math.max(1, Math.sqrt(s * s + q * q));
    s *= pace / Math.sqrt(calm); q *= pace / calm;
    vx += (Math.sin(yaw) * s + Math.cos(yaw) * q - vx) * e;
    vz += (-Math.cos(yaw) * s + Math.sin(yaw) * q - vz) * e;
    vy += (Math.max(-1, Math.min(1, rise)) * RISE / calm - vy) * (1 - Math.exp(-4 * dt));
    // (its reach: what takes it further from the car fades out before the end of it)
    const ox = x - car.x, oz = z - car.z, od = Math.sqrt(ox * ox + oz * oz);
    if (od > REACH - EDGE) {
      const out = (vx * ox + vz * oz) / od;
      if (out > 0) { const cut = out * Math.min(1, (od - REACH + EDGE) / EDGE); vx -= ox / od * cut; vz -= oz / od * cut; }
    }
    // along the ground: round a wall, not through it
    let nx = x + vx * dt, nz = z + vz * dt;
    if (stands(nx, nz, y)) {
      world.sdfGrad(nx, nz, grad);
      const into = vx * grad[0] + vz * grad[1];
      if (into < 0) { vx -= grad[0] * into; vz -= grad[1] * into; }
      nx = x + vx * dt; nz = z + vz * dt;
      if (stands(nx, nz, y)) {
        // (in a corner it stands; one that is in a wall already, as a square has just come in round it, may leave)
        if (stands(x, z, y) && world.ready(x, z)) { y += 6 * dt; world.sdfGrad(x, z, grad); nx = x + grad[0] * 3 * dt; nz = z + grad[1] * 3 * dt; }
        else { vx = vz = 0; nx = x; nz = z; }
      }
    }
    x = nx; z = nz;
    // up and down: under a ceiling, over the ground and whatever roof or bridge is below
    const was = under(x, z, y);
    let ny = y + vy * dt;
    if (ny > y && (under(x, z, ny) > was + 0.5 || ny > world.ceilAt(x, z, y) - 0.7)) { ny = y; vy = 0; }
    if (ny < y && stands(x, z, ny) && !stands(x, z, y)) { ny = y; vy = 0; }
    ground = was;
    const low = ground + OVER, top = world.heightAt(x, z) + HIGH;
    if (ny > top) { ny = Math.max(top, y - RISE * dt); if (vy > 0) vy = 0; }
    if (ny < low) { ny = Math.max(ny + (low - ny) * (1 - Math.exp(-10 * dt)), ground + 0.6); if (vy < 0) vy = 0; }
    y = ny;
  }

  // ---- the keys, before the car's own (a listener on the way down to the page; whatever counts keys as somebody being there still hears them)
  const isUp = (c) => c === 'Digit7' || c === 'Numpad7' || (c === 'KeyD' && !o.input.wasd), isFix = (c) => c === 'Digit8' || c === 'Numpad8', isStay = (c) => c === 'Digit9' || c === 'Numpad9', isScene = (c) => c === 'Digit0' || c === 'Numpad0';
  let asked = 0;        // (8 is 1, 9 is 2, RESET 3, 0 is 4: done in the next frame, with the car and its height at hand)
  addEventListener('keydown', (e) => {
    if (!state || e.metaKey || e.altKey || e.ctrlKey || o.busy()) return;
    if (e.target?.closest?.('input, textarea, select, [contenteditable]')) return;
    const c = e.code;
    // (a fixed shot: the car has every key but the drone's own)
    if (fixed()) {
      if (c === 'Digit5' || c === 'Digit6' || c === 'Numpad5' || c === 'Numpad6') { land(true); return; }
      if (!isUp(c) && !isFix(c) && !isStay(c) && !isScene(c) && c !== 'KeyC' && c !== 'Escape') return;
      if (!e.repeat) { if (!isFix(c) && !isStay(c) && !isScene(c)) land(); else if (state !== 'off') asked = isFix(c) ? 1 : isStay(c) ? 2 : 4; }
      e.preventDefault(); e.stopPropagation();
      return;
    }
    const k = KEYS[c] || (o.input.wasd ? WASD[c] : undefined);
    if (k) held[k] = 1;
    else if (isFix(c) || isStay(c) || isScene(c)) { if (!e.repeat && state === 'fly') asked = isFix(c) ? 1 : isStay(c) ? 2 : 4; }
    else if (isUp(c) || c === 'KeyC' || c === 'Escape') { if (!e.repeat) land(); }
    else if (!REST.has(c)) return;
    e.preventDefault(); e.stopPropagation();
  }, true);
  addEventListener('keyup', (e) => { const k = KEYS[e.code] || WASD[e.code]; if (k) held[k] = 0; }, true);
  addEventListener('blur', free);

  // ---- the mouse: a drag on the picture turns it and tilts it (and is no click on what lies there)
  let dragId = -1, mx = 0, my = 0, gone = 0;
  o.canvas.addEventListener('pointerdown', (e) => { gone = 0; if (state === 'fly' && e.button === 0) { dragId = e.pointerId; mx = e.clientX; my = e.clientY; } });
  addEventListener('pointermove', (e) => {
    if (e.pointerId !== dragId || state !== 'fly') return;
    const dx = e.clientX - mx, dy = e.clientY - my;
    mx = e.clientX; my = e.clientY; gone += Math.abs(dx) + Math.abs(dy);
    const k = DRAG / Math.max(1, lens);       // (through a long lens it turns as much slower as things are nearer)
    yaw += dx * k;
    tilt = Math.max(LOW_TILT, Math.min(HIGH_TILT, tilt - dy * k));
  });
  // (a wheel counts in pixels, lines or pages; a touchpad's pinch comes as small steps with ctrl)
  o.canvas.addEventListener('wheel', (e) => {
    if (state !== 'fly' && state !== 'up' && state !== 'fix' && state !== 'spot' || o.busy()) return;
    e.preventDefault();
    const d = Math.max(-240, Math.min(240, e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 300 : 1) * (e.ctrlKey ? 6 : 1)));
    lensTo = Math.max(WIDE, Math.min(TELE, lensTo * Math.exp(-d * NOTCH)));
  }, { passive: false });
  const letGo = (e) => { if (e.pointerId === dragId) dragId = -1; };
  addEventListener('pointerup', letGo);
  addEventListener('pointercancel', letGo);
  o.canvas.addEventListener('click', (e) => { if (gone > 6) { gone = 0; e.stopImmediatePropagation(); e.preventDefault(); } }, true);

  function put(camera, look, k, zoom) {
    seen = k;
    const P = camera.position, g = glide > 0 ? smooth(glide) : 0;
    return aimAt(camera, P, look, k, zoom, x + gx * g, y + gy * g, z + gz * g, yaw + gyaw * g, tilt + gtilt * g);
  }
  function aimAt(camera, P, look, k, zoom, x, y, z, yaw, tilt) {
    const c = Math.cos(tilt) * 20;
    P.x += (x - P.x) * k; P.y += (y - P.y) * k; P.z += (z - P.z) * k;
    look.x += (x + Math.sin(yaw) * c - look.x) * k; look.y += (y + Math.sin(tilt) * 20 - look.y) * k; look.z += (z - Math.cos(yaw) * c - look.z) * k;
    camera.fov += (Math.atan(T0 / zoom) * 360 / Math.PI - camera.fov) * k;
    return k > 0.001;
  }

  return {
    start, land, again, backTo, scenic,
    get on() { return state !== ''; },
    // flying, its keys its own; false while the shot is fixed and the car is driven
    get flying() { return state !== '' && !fixed() && !(state === 'dark' && freeCar); },
    // left standing: the car is driven, anywhere
    get stays() { return state === 'spot'; },
    get spot() { return mine; },
    // 0's shot, for tests
    get scene() { return scene; },
    // the shot fixed last in this visit, if any
    get shot() { return shot; },
    get back() { return state === 'back'; },
    get body() { return body; },
    get aim() { return aim; },
    get mix() { return mix; },
    // how much what is heard is heard from up here (src/audio-ear.js); ?dronesound=0 as in the car, wherever it flies
    get ears() { return !EARS || state === '' || state === 'back' ? 0 : seen; },
    // the long lens's blur just now, and how far off it is sharp
    get tele() { return state === '' || state === 'back' || (state === 'cut' && !there) ? 0 : BLUR * smooth(mix) * smooth(Math.min(1, Math.max(0, (lens - BLUR_FROM) / (BLUR_ALL - BLUR_FROM)))); },
    get sight() { return sight; },
    get sharp() { return sharp; },             // (the car it is sharp at, null: none)
    // m from the car (0 while it is not flying)
    get away() { return shown; },
    get pose() { return { state, lens, x, y, z, yaw, tilt, ground, vx, vy, vz }; },      // (for tests)
    // What drives the car this frame while it flies: nobody, it brakes and stands. A controller's stick and pedals fly the drone.
    drives(ctl, isPad, car) {
      pad = isPad ? ctl : null;
      const roll = car.vx > 1.5;
      hold.down = roll ? 1 : 0; hold.handbrake = roll ? 0 : 1;
      return hold;
    },
    // Each frame, after the car's own view is worked out: the drone moves, and the camera goes to it, or on its way there or back.
    // Returns whether it placed the camera.
    // topY: the car's height as the car's own view has it, evened.
    frame(dt, rawDt, car, camera, look, topY) {
      if (!state) {
        if (light > 0) { light = Math.max(0, light - rawDt / LIGHT); o.fade(smooth(light)); }
        return false;
      }
      if (state === 'back') {        // (the car's own view, dark; the car stands until it is seen)
        o.fade(1);
        if (!o.settling()) { state = ''; light = 1; }
        return false;
      }
      if (light > 0 && state !== 'dark' && state !== 'cut') { light = Math.max(0, light - rawDt / LIGHT); o.fade(smooth(light)); }
      if (state === 'cut') {
        t += rawDt;
        if (t < DARK + 0.05) { o.fade(Math.min(1, t / DARK)); if (!body) return false; }
        else {
          o.fade(1);
          if (!there) {
            if (put0() === false) { if (!body) return false; return put(camera, look, 1, lens); }
            there = true; state = 'cut'; o.settle();
          } else if (!o.settling() && (world.ready(x, z) || t > 8)) {
            if (scene && tries < 3 && scout.hidden(scene)) { tries++; there = false; return put(camera, look, 1, lens); }
            state = next; light = 1; if (scene && !told) { told = true; o.note('DRIVE, THE CAMERA STAYS · 0 ANOTHER SHOT · 9 MOVES IT · 7 BACK TO YOUR CAR'); } }
          // (the car may have rolled on a little: it stands in the picture where it was meant to)
          if (scene && there && state === 'cut') { scout.aim(scene, car); yaw = scene.yaw; tilt = scene.tilt; }
        }
        return put(camera, look, 1, lens);
      }
      if (asked) {
        const k = asked; asked = 0;
        if (k === 4) { scenic(world, car); if (state === 'cut') return body ? put(camera, look, 1, lens) : false; }
        else if (k === 3) { if (state === 'fly') reset(car); }
        else if (state === 'fly') { if (k === 1) fix(car, topY); else leave(car); }
        else if (state === 'fix') { if (k === 1) release(car); else leave(car); }
        else if (state === 'spot') { if (k === 1) fix(car, topY); else release(car); }
      }
      if (state === 'spot' || (state === 'off' && stood) || (state === 'dark' && stood)) {
        lens *= Math.pow(lensTo / lens, 1 - Math.exp(-LENS_EASE * rawDt));
        sharpen(car, camera);
        if (--laidIn <= 0) {
          laidIn = 8;
          if (state === 'spot') { spot.lens = lensTo; if (Math.abs(lens / lensTo - 1) < 0.02) before(); }
        }
        sight *= Math.pow(sightTo / sight, 1 - Math.exp(-5 * rawDt));
        if (state === 'spot') { body.car0x = car.x; body.car0z = car.z; mix = Math.min(1, mix + rawDt / GLIDE); }
        else if (state === 'off') { mix -= rawDt / GLIDE; if (mix <= 0) { done(); return false; } }
        else {
          t += rawDt; o.fade(Math.min(1, t / DARK));
          if (t >= DARK + 0.05) { const wait = !freeCar; done(1); camera.fov = FOV; if (wait) { state = 'back'; o.settle(); } return false; }
        }
        return put(camera, look, smooth(mix), lens);
      }
      if (fixed()) {
        hang(dt, car, topY);
        lens *= Math.pow(lensTo / lens, 1 - Math.exp(-LENS_EASE * rawDt));
        shot.lens = lensTo;
        sharpen(car, camera);
        sight *= Math.pow(sightTo / sight, 1 - Math.exp(-5 * rawDt));
        mix = state === 'fix' ? Math.min(1, mix + rawDt / GLIDE) : mix - rawDt / GLIDE;
        if (mix <= 0 && state === 'off') { done(); return false; }
        if (o.input.state.look) { seen = 0; return false; }        // (B held: the car's own look back)
        return put(camera, look, smooth(mix) * (1 - smooth(Math.min(1, Math.max(0, roof)))), Math.max(FIX_WIDE, lens * far / shot.dist));
      }
      if (glide > 0) glide = Math.max(0, glide - rawDt / GLIDE);
      body.car0x = car.x; body.car0z = car.z;
      move(dt, car);
      follow();
      const ax = x - car.x, az = z - car.z;
      shown = Math.sqrt(ax * ax + az * az);
      setText(elH, String(Math.max(0, Math.round(y - ground))));
      lens *= Math.pow(lensTo / lens, 1 - Math.exp(-LENS_EASE * rawDt));
      sharpen(car, camera);
      sight *= Math.pow(sightTo / sight, 1 - Math.exp(-5 * rawDt));
      setText(elZ, lens.toFixed(lens < 9.95 ? 1 : 0));
      setText(elD, String(Math.round(shown)));
      if (state === 'up') { mix = Math.min(1, mix + rawDt / GLIDE); if (mix >= 1) state = 'fly'; }
      else if (state === 'home') { mix -= rawDt / GLIDE; if (mix <= 0) { done(); return false; } }
      else if (state === 'dark') { t += rawDt; o.fade(Math.min(1, t / DARK)); if (t >= DARK + 0.05) { done(1); camera.fov = FOV; state = 'back'; shown = 0; o.settle(); return false; } }
      return put(camera, look, smooth(mix), lens);
    },
  };
}
