// The Anderson's boards round the Helsinki Thunder circuit open the taproom's page (Martin, 24 Dec 2026: "replace all the warsteiner logos with
// andersons logos. with link to the page"): a short press on one that does not move, as on Audru's banners. The boards are merged with
// all others of their stretch and a phone's page lets go of their shapes, so a press asks a list of flat rectangles, one a board
// (thunder.js `adBoards`), and only while something is pressed or a mouse moves.
import * as THREE from 'three';
import { tapOver } from './thundertap.js';

export const ANDERSONS_URL = 'https://andersonbeer.com/', REACH = 140;
// each model's face: half its width, its foot and its top, how far it stands before its own middle (things.py: onwall, hung, standing, band)
export const FACE = { wanders: [2.35, 0.09, 1.05, 0.03], wsmall: [1.1, 0.09, 1.05, 0.03], handers: [3.1, 1.62, 2.81, -0.38], sanders: [3, 0.5, 1.65, 0], banders: [3.9, 5.15, 6.65, 1.175] };
for (const n of Object.keys(FACE)) FACE[`${n}G`] = FACE[n];                        // (the same ones in teal: `inTurn` in thunderplan.js)

// boards: [name, x, y, z, yaw] each. The nearest one a ray meets from its front within REACH, or null
export function boardOn(ray, boards) {
  const o = ray.origin, d = ray.direction;
  let best = null, near = REACH;
  for (const b of boards) {
    const [w, y0, y1, out] = FACE[b[0]], c = Math.cos(b[4]), s = Math.sin(b[4]);
    // (a model's u runs along (c, -s), its front looks against v = (s, c))
    const dv = d.x * s + d.z * c, ov = (o.x - b[1]) * s + (o.z - b[3]) * c + out;
    if (dv < 0.02 || ov > 0) continue;
    const t = -ov / dv;
    if (t > near) continue;
    const u = (o.x + d.x * t - b[1]) * c - (o.z + d.z * t - b[3]) * s, y = o.y + d.y * t - b[2];
    if (u > -w && u < w && y > y0 && y < y1) { near = t; best = b; }
  }
  return best;
}

// is any of them on screen: its middle in the picture, within REACH, the camera before its face (src/adviews.js, every frame of a drive)
const mid = new THREE.Vector3();
export function boardSeen(boards, camera) {
  const cx = camera.position.x, cz = camera.position.z;
  for (let i = 0; i < boards.length; i++) {
    const b = boards[i], dx = cx - b[1], dz = cz - b[3];
    if (dx * dx + dz * dz > REACH * REACH || dx * Math.sin(b[4]) + dz * Math.cos(b[4]) >= 0) continue;
    const f = FACE[b[0]];
    mid.set(b[1], b[2] + (f[1] + f[2]) / 2, b[3]).project(camera);
    if (mid.z > -1 && mid.z < 1 && Math.abs(mid.x) < 1 && Math.abs(mid.y) < 1) return true;
  }
  return false;
}

export function bindThunderAds(getBoards, camera, el, open) {
  const caster = new THREE.Raycaster(), ndc = new THREE.Vector2();
  const hit = (x, y) => {
    const boards = getBoards();
    if (!boards?.length) return -1;
    const r = el.getBoundingClientRect();
    ndc.set(((x - r.left) / r.width) * 2 - 1, -((y - r.top) / r.height) * 2 + 1);
    caster.setFromCamera(ndc, camera);
    return boards.indexOf(boardOn(caster.ray, boards));
  };
  let down = null, asked = 0, mine = false;                                // (mine: the pointer cursor is ours to take away)
  el.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; }, { passive: true });
  el.addEventListener('click', (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 12 || performance.now() - down.t > 800) return;
    if (hit(e.clientX, e.clientY) >= 0) open(ANDERSONS_URL);
  });
  el.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    const now = performance.now();
    if (now - asked < 120) return;
    asked = now;
    const id = hit(e.clientX, e.clientY), on = id >= 0;
    tapOver(id);                                                           // (its corner comes up: thundertap.js)
    if (on) el.style.cursor = 'pointer';
    else if (mine) el.style.cursor = '';
    mine = on;
  }, { passive: true });
}
