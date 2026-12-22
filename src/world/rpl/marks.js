// Rapla's landmarks as Blender made them (tools/rpl/blender/landmarks.py, measured on the laser flight and street photographs;
// Martin, 22 Dec 2026: "do the blender look for rapla city aswell"). A page with RPL_PREVIEW alone (?city=rapla&fin=1); set down
// by src/world/tartu/landmarks.js. What stops a car at them is centre.js's and the map's, as on the plain page.
// a, b: the front's ends, a to the left as seen from the street; y: where the model's y 0 stands.
const about = (x, z, tx, tz, half) => ({ a: [x - tx * half, z - tz * half], b: [x + tx * half, z + tz * half] });
export const MARKS = [
  // the church of Mary Magdalene with its churchyard's wall, gates and memorial: its front looks west, 1.4 degrees off
  { file: 'kirik', ...about(-2743.8, 1751.78, 0.0245, 0.9997, 11), y: 63.4, near: 640 },
];
// The churchyard's wall is one line round the yard on the map; to the street Blender's stands (the church's file), so the map's
// is drawn on the other three sides, from the one end of Blender's to the other. (What a car meets stays the map's own line.)
export const churchyardWall = (walls) => walls.map((w) => (w.length > 10 && Math.hypot(w[0][0] + 2763.8, w[0][1] - 1751.8) < 2
  ? [[-2757.7, 1778.2], [-2755.9, 1790.1], [-2682.3, 1788.4], [-2683.4, 1719.1], [-2757.1, 1720.7], [-2763.9, 1726.2]] : w));
