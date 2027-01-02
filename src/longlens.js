// How far off a car seems through the drone's long lens (src/drone.js; Martin, 1 Jan 2027: "when I have the long lens on on my drone shot, then make the
// cars have theyr correct look earlier instead of the boxy one. but only in this drone look fro videos etc"). Cars go over to plainer forms by their metres from
// the camera, and eight times nearer in the picture a car 200 m off is as large as one at 25. So what picks a car's form asks `asSeen`: the metres over the
// lens, for what stands in the picture or just beside it; the plain metres for all else, and everywhere without the drone.
const V = { on: false, k: 1, x: 0, y: 0, z: 0, fx: 0, fy: 0, fz: -1, c: 1, s: 0 };
const OFF = typeof location !== 'undefined' && new URLSearchParams(location.search).get('longlens') === '0';      // (?longlens=0: the plain metres, to compare)
const BY = 1.12, EDGE = 1.25, ROOM = 8;      // (a lens under that is none; how much wider than the picture, and m beside it: a car is ready as it comes in)

// once a frame: the camera, how many times nearer than the drone's own view it brings things is worked out from its angle (t0: that view's)
export function longLens(camera, on, t0) {
  const t = on && !OFF ? Math.tan(camera.fov * Math.PI / 360) : t0;
  V.k = t0 / t; V.on = V.k > BY;
  if (!V.on) return;
  const e = camera.matrixWorld.elements, a = Math.atan(t * Math.sqrt(1 + camera.aspect * camera.aspect) * EDGE);
  V.x = e[12]; V.y = e[13]; V.z = e[14]; V.fx = -e[8]; V.fy = -e[9]; V.fz = -e[10]; V.c = Math.cos(a); V.s = Math.sin(a);
}
export const lensOn = () => V.on;
// d: its metres from the camera
export function asSeen(x, y, z, d) {
  if (!V.on) return d;
  const dx = x - V.x, dy = y - V.y, dz = z - V.z, on = dx * V.fx + dy * V.fy + dz * V.fz;
  if (on <= 0) return d;
  const off = Math.sqrt(Math.max(0, dx * dx + dy * dy + dz * dz - on * on));
  return off * V.c - on * V.s < ROOM ? d / V.k : d;      // (how far outside the cone of the picture)
}

// Where the low and the medium mist lie while it is on (src/world/groundmist.js): round what it is sharp at, `d` m off, in a box of theirs or, for a wide
// picture, one twice as large. Not where that is so near that the mist round the camera reaches it. (?lensmist=0 without)
export const lensMist = { on: false, x: 0, z: 0, boxes: 1 };
const DRY = OFF || (typeof location !== 'undefined' && new URLSearchParams(location.search).get('lensmist') === '0');
export function lensMistAt(camera, d) {
  const M = lensMist;
  M.on = V.on && !DRY && V.k > (M.on ? 1.4 : 1.6) && d > (M.on ? 42 : 52);
  if (!M.on) return;
  M.x = V.x + V.fx * Math.min(d, 400); M.z = V.z + V.fz * Math.min(d, 400);
  const w = 2 * d * Math.tan(camera.fov * Math.PI / 360) * camera.aspect;
  M.boxes = w > (M.boxes > 1 ? 60 : 75) ? 2 : 1;
}
