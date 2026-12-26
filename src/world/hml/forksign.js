// The sign over the fork at the foot of Ahvenisto's climb down (Martin, 26 Dec 2026: "whn you doa circuit lap and come down after the first right hnader,
// then perhaps show some sign halo above that left is dirft and straight is circiut? show a few pills/options"): left into the paddock's loop is the drift course,
// straight on the circuit. It floats over the road where the two part, faces the cars that come down to it, comes in as they come out of the first bend and goes
// once they have chosen. In the colours of the glowing edges it points along (drifthalo.js; the circuit's cyan). `?forksign=1` one pill for both ways,
// `2` a pill over each road, `3` the fork itself in lines of light, `0` none.
import * as THREE from 'three';
import { fader } from '../../race/fade.js';
import { paintScale } from '../paintscale.js';
import { paintPill, sharpSign, signOver } from '../neonpill.js';
import { pastel } from '../pastel.js';

const KIND = +(/[?&]forksign=(\d)/.exec(location.search)?.[1] ?? 1);
const DRIFT = '#ff7a52', CIRCUIT = '#35dcff', FONT = 'italic 800 {}px "Avenir Next", "Futura", "Trebuchet MS", sans-serif';
const FROM = [10.6, 100], NOSE = [-3.6, 65.2];          // where the cars come from, the point between the two roads
// what is hung up: [m to the right of the nose, m further on, over the road (its foot), wide, high, its part of the picture (rows of 256)]
const HUNG = { 1: [[0.6, 0, 5, 20, 5, 0, 1]], 2: [[-7.4, 1.5, 4.9, 14, 3.5, 0, 1], [7.6, -1.5, 4.9, 14, 3.5, 1, 1]], 3: [[0.4, 0, 4, 14.5, 10.9, 0, 3]] };

const glow = (g, col, draw) => { for (const [blur, cc, w] of [[22, col, 1], [0, 'rgba(255,255,255,0.94)', 0.42]]) { g.shadowColor = col; g.shadowBlur = blur * g.getTransform().a; g.strokeStyle = g.fillStyle = cc; draw(w); } g.shadowBlur = 0; };
const word = (g, col, text, x, y, px, align = 'center') => { g.font = FONT.replace('{}', px); g.textAlign = align; g.textBaseline = 'middle'; g.shadowColor = col; g.shadowBlur = 16 * g.getTransform().a; g.fillStyle = col; g.fillText(text, x + 2, y + 2); g.shadowBlur = 0; g.fillStyle = 'rgba(255,255,255,0.94)'; g.fillText(text, x, y); };
// an arrow of light: a line through points, a head at its end
function arrow(g, col, pts, wide) {
  g.lineCap = g.lineJoin = 'round';
  glow(g, col, (k) => {
    g.lineWidth = wide * k; g.beginPath(); g.moveTo(...pts[0]);
    if (pts.length === 4) g.bezierCurveTo(...pts[1], ...pts[2], ...pts[3]); else for (const p of pts.slice(1)) g.lineTo(...p);
    const [bx, by] = pts[pts.length - 1], [ax, ay] = pts[pts.length - 2], l = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / l, uy = (by - ay) / l, h = wide * 2.3;
    g.moveTo(bx - ux * h - uy * h, by - uy * h + ux * h); g.lineTo(bx, by); g.lineTo(bx - ux * h + uy * h, by - uy * h - ux * h); g.stroke();
  });
}
const PAINT = {
  1(g) {
    const m = 10, r = 118; g.beginPath(); g.roundRect(m, m, 1024 - 2 * m, 256 - 2 * m, r);
    const bg = g.createLinearGradient(0, 0, 0, 256); bg.addColorStop(0, 'rgba(36,22,70,0.86)'); bg.addColorStop(1, 'rgba(52,26,82,0.86)'); g.fillStyle = bg; g.fill();
    // (each half's own light along its rim)
    for (const [x, col] of [[0, DRIFT], [512, CIRCUIT]]) { g.save(); g.beginPath(); g.rect(x, 0, 512, 256); g.clip(); g.beginPath(); g.roundRect(m + 5, m + 5, 1014 - 2 * m, 246 - 2 * m, r - 5); g.strokeStyle = col; g.lineWidth = 6; g.shadowColor = col; g.shadowBlur = 14 * g.getTransform().a; g.stroke(); g.restore(); }
    g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(510, 58, 4, 140);
    arrow(g, DRIFT, [[158, 188], [158, 120], [140, 96], [78, 96]], 17); word(g, DRIFT, 'DRIFT', 330, 132, 98);
    word(g, CIRCUIT, 'CIRCUIT', 712, 132, 82); arrow(g, CIRCUIT, [[944, 190], [944, 74]], 17);
  },
  2(g) { paintPill(g, 0, 1024, DRIFT, 'DRIFT', -1.15, 'R', 'TURN LEFT'); paintPill(g, 256, 1024, CIRCUIT, 'CIRCUIT', 0, 'L', 'STRAIGHT ON'); },
  3(g) {
    arrow(g, DRIFT, [[560, 740], [560, 470], [470, 400], [236, 372]], 30); arrow(g, CIRCUIT, [[640, 740], [640, 250]], 30);
    word(g, DRIFT, 'DRIFT', 226, 250, 132); word(g, CIRCUIT, 'CIRCUIT', 640, 120, 132);
  },
};

export const FORK_SIGN = !!HUNG[KIND];

// (built in a queued job, so the warmer makes its program and sends its picture before it is ever seen)
export function createForkSign(world) {
  const hung = HUNG[KIND], rows = KIND === 3 ? 3 : KIND, fade = fader(0.45);
  let mesh = null, drawn = false;
  return {
    show(on) {
      if (!mesh) return;
      const f = fade(on);
      mesh.material.opacity = f; mesh.visible = f > 0 || !drawn;
    },
    *build(group) {
      const k = paintScale(), cv = document.createElement('canvas'), was = pastel.on;
      cv.width = Math.round(1024 * k); cv.height = Math.round(256 * rows * k);
      const g = cv.getContext('2d'); g.scale(k, k);
      pastel.on = false; try { PAINT[KIND](g); } finally { pastel.on = was; }
      yield;
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
      const mat = sharpSign(new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity: 0, alphaTest: 0.02, depthWrite: false, toneMapped: false, side: THREE.FrontSide }));
      signOver(mat, false);
      const dx = NOSE[0] - FROM[0], dz = NOSE[1] - FROM[1], l = Math.hypot(dx, dz), fx = dx / l, fz = dz / l, pos = [], uv = [], idx = [];
      for (const [right, on, up, w, h, row, n] of hung) {
        const x = NOSE[0] - fz * right + fx * on, z = NOSE[1] + fx * right + fz * on, y = world.heightAt(x, z) + up, o = pos.length / 3, rx = -fz * w / 2, rz = fx * w / 2;
        pos.push(x - rx, y, z - rz, x + rx, y, z + rz, x + rx, y + h, z + rz, x - rx, y + h, z - rz);
        const v1 = 1 - row / rows, v0 = v1 - n / rows; uv.push(0, v0, 1, v0, 1, v1, 0, v1); idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
      }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
      mesh = new THREE.Mesh(geo, mat); mesh.name = 'ahvenisto fork sign'; mesh.renderOrder = 20; mesh.matrixAutoUpdate = false; mesh.onAfterRender = () => { drawn = true; };
      group.add(mesh);
    },
  };
}
