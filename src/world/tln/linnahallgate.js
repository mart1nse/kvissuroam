// The Linnahall spawn at the Mere puiestee junction (Martin, 1 Dec 2026: "add a new spawn place for linnahall. it is a
// bit back of linnahall on a junction and has two nice halo arrows. one points to LINNAHALL (the right one) and the other
// points to PAKS MARGAREETA AND OLD TOWN"). The map star there was taken off again the same day ("actually remove the lower linnahall spawn"); the two arrows stay: neon signs
// that float over the junction ahead of the car where it lands, high enough for a bus to pass under, glowing on their own
// (not lit, not softened to pastel: main.js leaves this place out of the pastel pass, as the velodrome's neon). One small
// canvas for both, two flat quads, built once when the car comes within 450 m.
import * as THREE from 'three';
import { jobs } from '../../jobs.js';
import { still } from '../../still.js';
import { paintScale } from '../paintscale.js';

// where the car lands and what it faces (the same as the spot's), the signs' distance ahead and their bottom's height
export const GATE = { x: -5276.0, z: 2251.0, to: [-5281.0, 2187.0] };
const AHEAD = 24, SIDE = 5.4, LIFT = 5.0;
const W = 1024, H = 512;                                                   // the canvas: the left sign above, the right below
const SW = 9.2, SH = 4.6;                                                  // a sign's size in metres

export function createLinnahallGate(scene, world) {
  const group = still(new THREE.Group());
  scene.add(group);

  function* build() {
    const k = paintScale(), cv = document.createElement('canvas');
    cv.width = Math.round(W * k); cv.height = Math.round(H * k);
    const g = cv.getContext('2d');
    g.scale(k, k);
    yield* paintSign(g, 0, -1, ['PAKS MARGAREETA', 'AND OLD TOWN'], '#5ff3ff', '#d9fdff');
    yield 'frame';
    yield* paintSign(g, H / 2, 1, ['LINNAHALL'], '#ff6ad5', '#ffe3f6');
    yield 'frame';
    const tex = new THREE.CanvasTexture(cv);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false, fog: false });
    // the car's heading, and across it to the right
    const dx = GATE.to[0] - GATE.x, dz = GATE.to[1] - GATE.z, L = Math.hypot(dx, dz), f = [dx / L, dz / L], r = [-f[1], f[0]];
    const yaw = Math.atan2(-f[0], -f[1]);                                  // (a plane's face to the car)
    for (const [side, v0] of [[-1, 0.5], [1, 0]]) {
      const geo = new THREE.PlaneGeometry(SW, SH);
      const uv = geo.attributes.uv;
      for (let i = 0; i < uv.count; i++) uv.setY(i, v0 + uv.getY(i) * 0.5);
      const m = new THREE.Mesh(geo, mat);
      const x = GATE.x + f[0] * AHEAD + r[0] * SIDE * side, z = GATE.z + f[1] * AHEAD + r[1] * SIDE * side;
      m.position.set(x, world.heightAt(x, z) + LIFT + SH / 2, z);
      // each turned a little towards the side it points to, as if hung over its own lane
      m.rotation.y = yaw - side * 0.18;
      m.renderOrder = 5;
      m.updateMatrix(); m.matrixAutoUpdate = false;
      group.add(m);
    }
    jobs.upload(tex);
  }

  let built = false;
  return {
    info: () => ({ built }),
    update(car) {
      if (built || !car || Math.hypot(car.x - GATE.x, car.z - GATE.z) > 450 || !world.ready(GATE.x, GATE.z)) return;
      built = true;
      jobs.add(build, 'linnahall gate');
    },
  };
}

// one sign in the band from y0 (H/2 high): a fat arrow pointing to `dir` (-1 left, 1 right) with its words beside it, in
// neon tubes: a wide soft halo, then the tube, then its hot white core
function* paintSign(g, y0, dir, lines, col, core) {
  const h = H / 2, cy = y0 + h / 2;
  const tip = dir < 0 ? 40 : W - 40, tail = dir < 0 ? 330 : W - 330, back = (tail - tip) * 0.42;
  const arrow = () => {
    g.beginPath();
    g.moveTo(tip, cy);
    g.lineTo(tip + back, cy - 92);
    g.lineTo(tip + back, cy - 40);
    g.lineTo(tail, cy - 40);
    g.lineTo(tail, cy + 40);
    g.lineTo(tip + back, cy + 40);
    g.lineTo(tip + back, cy + 92);
    g.closePath();
  };
  const tx = dir < 0 ? 360 : W - 360, size = lines.length > 1 ? 64 : 92;
  g.font = `800 ${size}px "Arial Black", "Helvetica Neue", Arial, sans-serif`;
  g.textAlign = dir < 0 ? 'left' : 'right'; g.textBaseline = 'middle';
  const words = (stroke) => lines.forEach((t, i) => {
    const y = cy + (i - (lines.length - 1) / 2) * (size * 1.18);
    const w = Math.min(W - 400, g.measureText(t).width);
    g.save(); g.translate(tx, y); g.scale(w / Math.max(1, g.measureText(t).width), 1);
    if (stroke) g.strokeText(t, 0, 0); else g.fillText(t, 0, 0);
    g.restore();
  });
  g.lineJoin = 'round';
  // the halo: the arrow drawn thick and blurred, the words with a tighter one (a wide halo over letters reads as a blur)
  for (const [blur, width, a] of [[44, 24, 0.5], [20, 13, 0.8]]) {
    g.shadowColor = col; g.shadowBlur = blur; g.strokeStyle = col; g.globalAlpha = a; g.lineWidth = width;
    arrow(); g.stroke();
  }
  g.shadowBlur = 16; g.globalAlpha = 0.9; g.lineWidth = 9; words(true);
  yield;
  g.shadowBlur = 10; g.globalAlpha = 1; g.lineWidth = 7; g.strokeStyle = col;
  arrow(); g.stroke();
  g.shadowBlur = 6; g.fillStyle = core; words(false);
  g.shadowBlur = 0; g.lineWidth = 2.5; g.strokeStyle = core;
  arrow(); g.stroke();
  // a faint glow inside the arrow
  g.globalAlpha = 0.16; g.fillStyle = col; arrow(); g.fill(); g.globalAlpha = 1;
}
