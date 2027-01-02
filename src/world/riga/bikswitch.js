// What of Biķernieki's walls comes and goes (Martin, 1 Jan 2027: "the drift track shoudl be open by defaul. as it most likely overlaps with RX, then perhaps some
// creativity needed on how to and when change the track frunitture to be event specific"). Nothing asks which track is meant: as with the rallycross's stacks
// (bikrxrise.js) the way one drives says it, and the sets of pieces (bikplan.js) come up out of the ground or go down into it.
//   rx     while a car is on the rallycross's way
//   norx   while none is
//   pit    while a lap of the circuit is timed: the start straight has its wall on the inside again, and nobody drives into the loop
//   crowd  while neither is: the drift's day, which is how the place stands for whoever just comes by
//   loop   while a drift run has the course to itself and has turned into the loop
// What is half up stops nobody, and nothing comes up under or right beside a car (KEEP_OFF): a set on its way up goes down again there, it never waits half way.
// They take half a second over it, but for a car that was put there (RX_RISE.cut: a spawn, the portal, a race's grid): that one finds its own track standing, and
// nobody saw the other one go.
// A car meets them as exact boxes alone, by their `low` side: what goes into the map's field of distances stays there (src/world/data.js, addSolids), and until
// 2 Jan 2027 each set that had been up once left an unseen wall for good (Martin: "invisibel barrier here when going on hot lap").
// The black of the drift's tyres goes with them: none of it lies on the road for the rallycross (Martin, 2 Jan 2027: "it seems to still have some parts of the
// drift layout"), fading over a second as the halos do.
import * as THREE from 'three';
import { SETS } from './bikplan.js';
import { FIRM_OF } from './bikloose.js';
import { RX_RISE } from './bikrxrise.js';

const DEEP = { rx: 3.7, pit: 3.7, loop: 3.7, norx: 7 }, DEEP0 = 1.75, PACE = 2.2, KEEP_OFF = 3.4, STANDS = 0.85, LATER = 12;      // m down (the circuit's, the rallycross's and the loop's have a tall fence, the drift's crowd a stand with a roof); sets a second; m; from here on it stops a car (a hand's breadth under its place); s after the build that a set that is down is still drawn (under the ground), so its lists go to the card quietly
const named = (l) => l.map(([x, z, yaw, hx, hz, tall]) => ({ x, z, yaw, hx, hz, tall }));
const beside = (s, x, z) => { const c = Math.cos(s.yaw), n = Math.sin(s.yaw), dx = x - s.x, dz = z - s.z, u = Math.max(0, Math.abs(dx * c - dz * n) - s.hx), v = Math.max(0, Math.abs(dx * n + dz * c) - s.hz); return u * u + v * v; };

// before the map loads: what each set is made of for a car (world.bikGives: bikbays.js's, called before)
export function bikSwitch(world) {
  const sets = {};
  for (const k in SETS) {
    const runs = (world.bikGives || []).filter((r) => r.set === k);
    sets[k] = { up: 0, solid: false, boxes: [...named(FIRM_OF[k]), ...runs.flatMap((r) => r.ramps)].map((b) => ({ ...b, low: -1e4 })), near: [...named(SETS[k]), ...runs.flatMap((r) => r.ramps)], walls: runs.map((r) => r.W), snags: runs.flatMap((r) => r.poles.map((p) => p.snag)), group: null };
  }
  for (const S of Object.values(sets)) { S.solid = true; world.addSolids(S.boxes); solid(world, S, false); }
  world.bikSets = sets;
  return sets;
}
function solid(world, S, on) {
  if (S.solid === on) return;
  S.solid = on;
  if (on) world.addSolids(S.boxes); else world.removeSolids(S.boxes);
  for (const W of S.walls) W.off = !on;
  for (const q of S.snags) q.off = !on;
}

export function createBikSwitch(scene, world, { mend = () => {} } = {}) {
  const sets = world.bikSets, need = { rx: false, norx: false, pit: false, crowd: false, loop: false };
  const black = { value: 1 }, blacks = [];      // (src/world/driftrubber.js's `strong` and its pieces; and the event's sprayed lines, bikrx.js, by their opacity)
  let shown = 0, first = true;
  for (const k in sets) {
    const g = sets[k].group = new THREE.Group();
    g.name = `bikernieki set ${k}`; g.position.y = -(DEEP[k] || DEEP0); g.userData.noGroupCull = true; g.userData.given = [];
    scene.add(g);
  }
  return {
    black, blacks,
    groups: Object.fromEntries(Object.entries(sets).map(([k, S]) => [k, S.group])),
    info: () => Object.fromEntries([...Object.entries(sets).map(([k, S]) => [k, +S.up.toFixed(2)]), ['black', +black.value.toFixed(2)]]),
    // once a frame. at: whoever is looked at; own: our own car; lap: a lap of the circuit is timed (or watched), run: a drift run has the loop to itself
    // (or is watched); met: false while another car is watched, when none of it is solid, as our own car may stand parked there
    step(dt, at, own, { lap, run, met = true }) {
      const cut = first || RX_RISE.cut, start = first;
      shown += dt; first = false;
      need.rx = RX_RISE.on && !lap; need.norx = !need.rx; need.pit = lap; need.crowd = !lap && !RX_RISE.on; need.loop = run && need.crowd;
      for (const k in sets) {
        const S = sets[k];
        let to = need[k] ? 1 : 0;
        if (to > S.up && met && !(start && k === 'norx')) for (let i = 0; i < S.near.length; i++) if (beside(S.near[i], own.x, own.z) < KEEP_OFF * KEEP_OFF) { to = 0; break; }
        if (S.up !== to) {
          const was = S.up;
          S.up = cut ? to : to > was ? Math.min(to, was + dt * PACE) : Math.max(to, was - dt * PACE);
          S.group.position.y = -(DEEP[k] || DEEP0) * (1 - S.up) ** 2;
          if (S.up === 0 && S.walls.length) for (const W of S.walls) mend(W);
        }
        solid(world, S, met && S.up >= STANDS);
        S.group.visible = S.up > 0 || shown < LATER;
        // (what of it a car may knock over, biksides.js: as the rest of it, and what was knocked over lies there again the next time)
        for (const rec of S.group.userData.given) { rec.off = !S.solid; rec.group.visible = S.group.visible; rec.group.position.y = S.group.position.y; }
      }
      const dark = need.rx ? 0 : 1;
      if (black.value !== dark) black.value = cut ? dark : dark ? Math.min(1, black.value + dt) : Math.max(0, black.value - dt);
      for (let i = 0; i < blacks.length; i++) { const b = blacks[i]; b.visible = black.value > 0 || shown < LATER; if (b.userData.fades) b.material.opacity = black.value; }
    },
  };
}
