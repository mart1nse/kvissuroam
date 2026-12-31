// The KEYBOARD section of the options (desktop): every key the game answers to and what it does (Martin 27 Nov: "add
// an explainer of all keyboard buttons usable to options submenu"). Written from the code that listens to them:
// src/input.js (driving), the input.on(...) list and the garage's own keys in src/main.js, src/race/racemode.js (1, Esc
// on the race call), src/spectate.js (watching a player or a replay), src/drone.js (the drone), src/race/drag.js (the drag strip). A key added there gets a
// line here. What only some cars or ?drag=1 have is listed only then.
//   o: { wasd: WASD drives (the options' KEYS), manual: the MANUAL gearbox (the options' GEARBOX), drag: the drag strip is on, boost: the car has thrusters (BOOST and
//        the kickflip), fans: the car has suction fans, full: the browser can go full screen }
const k = (s) => s.split(' ').map((x) => `<kbd>${x}</kbd>`).join('');

export function keyListHtml(o) {
  const groups = [];
  // (the MANUAL gearbox: the pedal drives the way the lever is, the brake only brakes)
  const gas = o.manual ? 'gas, forward or back as the lever is' : 'gas', brake = o.manual ? 'brake' : 'brake; held at a stop, reverse';
  const lever = 'gear up / down: R, N, 1, 2 …; never changes by itself';
  const drive = o.wasd
    ? [['W ↑', gas], ['S ↓', brake], ['A D ← →', 'steer'], ['Space', 'handbrake'],
      ...(o.manual ? [['E Q', lever]] : []), ['B', 'look back while held'], ['Y Tab', 'road or gravel tyres']]
    : [['↑', gas], ['↓', brake], ['← →', 'steer'], ['Space', 'handbrake'],
      ['A Z', o.manual ? lever : 'one gear up / down by hand'], ['B', 'look back while held'], ['Y Tab', 'road or gravel tyres']];
  drive.push(['V', 'horn, as long as you hold it; players near you hear it too']);
  drive.push(['K', 'gearbox AUTOMATIC / MANUAL']);
  groups.push(['DRIVING', drive, o.manual ? `MANUAL gearbox (CONTROLS, GEARBOX)${o.wasd && o.boost ? '; this car stays automatic with WASD, Q is its THRUST' : ''}.`
    : o.wasd ? 'WASD drives with an automatic gearbox (CONTROLS, KEYS).' : '']);
  if (o.boost || o.fans) {
    const c = [];
    if (o.boost) c.push(['Shift Q', 'THRUST while held'], ['X', 'kickflip']);
    if (o.fans) c.push(['U', 'suction fans off / on']);
    groups.push(['THIS CAR', c]);
  }
  groups.push(['CAMERA', [
    ['C', o.cams ? 'the next view: chase, close, bonnet, bumper, overhead; from a side view, back to the view you had'
      : 'chase camera or overhead view; from a side view, back to the view you had'],
    ['5 6', 'side view from the left / the right; the same key again goes back'],
  ]]);
  groups.push(['DRONE', [
    [o.wasd ? '7' : '7 D', 'up from the car; the same key, C or Esc brings you back to it'],
    ['8', 'you drive the car and the drone follows with that shot; again, and you fly on from there'],
    ['9', 'the drone stays where it is and you drive, in its picture or out of it; again, and you fly on'],
    ['0', 'a scenic shot of where you are, found by itself, mostly through a long lens from far off; you drive in it. Again for another one'],
    [o.wasd ? 'W S' : '↑ ↓', 'fly forward / back'], [o.wasd ? 'A D' : '← →', 'turn'], ['1 2', 'up / down'], ['3 4', 'left / right without turning'],
  ], 'Drag the picture with the mouse to look around, scroll to zoom. The car brakes and waits; a lap ends, and there is no drone in a race.']);
  groups.push(['MOVING THE CAR', [
    ['R', 'back to the last spot (+5 s on a Majoraadi run)'],
    ['H', 'back to the start; at Majoraadi, the stage start'],
    ['Home', 'back to the start by the race track'],
  ]]);
  groups.push(['SCREENS', [
    ['M T', 'city map'], ['L', 'lap times'], ['O', 'options'], ['G', 'garage'],
    ['Esc', 'closes the open screen; on the road, the garage'], ['N', 'sound on / off'],
    ...(o.full ? [['F', 'full screen']] : []),
  ]]);
  groups.push(['RACE', [
    ['1', 'the race button: vote for a race, join it or leave it'],
    ['Esc', 'not interested, while a race calls you to its start'],
  ]]);
  if (o.drag) {
    groups.push(['DRAG STRIP', [
      [o.wasd ? 'E Q' : 'A Z', 'gear up / down'], ['P', 'practice run'], ['Backspace', 'leave the line'],
      ['R', 'back onto the line after a run'], ['Enter', `${o.drag === 'three' ? 'in a halo, the first of the three choices; ' : ''}REMATCH after a race of two; ACCEPT when asked for one`],
    ]]);
  }
  groups.push(['IN THE GARAGE', [
    ['← →', 'the next group of cars'], ['↑ ↓', 'the next car in the group'], ['Enter Space', 'DRIVE'],
    ['L', 'lap times'], ['G Esc', 'back to the car'],
  ]]);
  groups.push(['WATCHING A PLAYER', [['← →', 'the next player'], ['Esc', 'back to your car'], ['J', 'your car, stopped, just behind theirs'],
    ['Space', 'a replay: pause / play; once it has ended, again from the start'],
    ['← →', 'a replay: 5 s back / forward; held, it winds on']]]);
  return `<div class="keylist">${groups.map(([name, rows, note]) => `<h5>${name}</h5><dl>${rows.map(([keys, what]) => `<dt>${k(keys)}</dt><dd>${what}</dd>`).join('')}</dl>${note ? `<p>${note}</p>` : ''}`).join('')}</div>`;
}
